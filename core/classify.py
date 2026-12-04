"""
core/classify.py

Automatische Einstufung jedes Kandidaten in drei Stufen - statt eines
Zahlenreglers, bei dem niemand weiß, was "73" bedeutet:

    confirmed  "Belegt verwaist"
               Es gibt einen konkreten Beleg für einen Überrest (Paketprotokoll
               belegt die Deinstallation, ein Starter zeigt auf ein
               nicht mehr vorhandenes Programm, oder Konfigurationsdateien
               nennen Systempfade, die es nicht mehr gibt) UND nichts
               deutet auf aktuelle Nutzung hin.

    likely     "Wahrscheinlich verwaist"
               Kein harter Beleg, aber auch kein ähnlicher Name unter den
               installierten Programmen, nicht kürzlich verändert, nicht
               in Benutzung.

    unclear    "Unklar"
               Widersprüchliche Hinweise: kürzlich verändert, nach der
               Deinstallation noch verändert, ähnlicher Name zu einem
               installierten Programm, läuft gerade, oder aktiver Starter.

Die Einstufung nutzt den Score aus dem Matcher (inkl. Paketprotokoll und
Änderungsdatum aus core/evidence.py) und ergänzt Prüfungen, die nur für
die verbleibenden Kandidaten sinnvoll und bezahlbar sind: laufende
Prozesse, Starter-Dateien und Verweise in Konfigurationsdateien.
"""

from __future__ import annotations

import os
import re
import time
from pathlib import Path
from typing import List, Optional, Set

from core.evidence import (
    TAG_CHANGED_AFTER,
    TAG_IN_USE,
    TAG_LAUNCHER_ALIVE,
    TAG_LAUNCHER_DANGLING,
    TAG_PATHS_MISSING,
    TAG_RECENT,
    TAG_REMOVED,
    TAG_CONTAINER_REMOVED,
    REMOVED_MIN_SCORE,
    REMOVED_APPLIES_BELOW,
    normalize,
)
from core.launchers import LauncherIndex
from core.models import ScanResult
from core.verify import CONTENT_SUFFIXES, MAX_CONTENT_BYTES, collect_system_references


TIER_CONFIRMED = "confirmed"
TIER_LIKELY = "likely"
TIER_UNCLEAR = "unclear"

TIER_RANK = {
    TIER_CONFIRMED: 2,
    TIER_LIKELY: 1,
    TIER_UNCLEAR: 0,
}

TIER_LABELS = {
    TIER_CONFIRMED: "Belegt verwaist",
    TIER_LIKELY: "Wahrscheinlich",
    TIER_UNCLEAR: "Unklar",
}

TIER_DESCRIPTIONS = {
    TIER_CONFIRMED: (
        "Konkreter Beleg für einen Überrest (Deinstallation im Paketprotokoll, "
        "Flatpak-/Snap-App nicht mehr installiert, Starter ohne Programm oder "
        "fehlende Systempfade), keine Hinweise auf Nutzung."
    ),
    TIER_LIKELY: (
        "Kein ähnlich benanntes installiertes Programm, nicht kürzlich verändert, "
        "nicht in Benutzung - aber ohne harten Beleg."
    ),
    TIER_UNCLEAR: (
        "Widersprüchliche Hinweise: kürzlich verändert, ähnlicher Name zu einem "
        "installierten Programm, läuft gerade oder hat einen aktiven Starter."
    ),
}

# Auswahlfeld "Anzeigen": Schlüssel -> (Text, kleinster sichtbarer Rang)
VIEW_LEVELS = {
    "confirmed": ("Nur belegte Überreste", TIER_RANK[TIER_CONFIRMED]),
    "likely": ("Belegte + wahrscheinliche", TIER_RANK[TIER_LIKELY]),
    "all": ("Alle Kandidaten", TIER_RANK[TIER_UNCLEAR]),
}

DEFAULT_VIEW = "likely"

# Schwellen der Einstufung (Score kommt aus Matcher + Evidence)
LIKELY_MIN_SCORE = 80
CONFIRMED_MIN_SCORE = 90
STRONG_BUT_SIMILAR_MIN_SCORE = 50   # starker Beleg, aber sehr ähnlicher Name: höchstens "wahrscheinlich"
RECENT_UNCLEAR_DAYS = 30            # so kürzlich verändert -> "unklar"
MISSING_PATHS_RATIO = 0.5           # ab diesem Anteil fehlender Systempfade zählt es als Beleg

# Begrenzungen der Inhaltsprüfung (läuft für jeden Kandidaten, muss schnell bleiben)
LIGHT_MAX_FILES = 150
LIGHT_MAX_DEPTH = 3
LIGHT_MAX_ENTRIES = 3000
LIGHT_TIME_BUDGET = 1.5


# -----------------------------
# Running processes (snapshot once per scan)
# -----------------------------

class ProcessSnapshot:
    """
    Einmalige Momentaufnahme der laufenden Prozesse DES BENUTZERS:
    Prozessnamen sowie Arbeitsordner, Programmdateien und offene Dateien
    unterhalb des Home-Ordners. Fremde Prozesse sind nicht lesbar und
    werden übersprungen.
    """

    def __init__(self, time_budget: float = 3.0, home: Path | None = None):

        self.names: dict[str, str] = {}
        self.paths: List[tuple[str, str]] = []
        self.available = False

        self._home = str(home or Path.home())

        self._load(time_budget)

    def _load(self, time_budget: float) -> None:

        proc = Path("/proc")

        if not proc.is_dir():
            return

        start = time.time()

        try:
            entries = [e for e in proc.iterdir() if e.name.isdigit()]
        except OSError:
            return

        self.available = True

        for entry in entries:

            if time.time() - start > time_budget:
                break

            try:
                comm = (entry / "comm").read_text(errors="ignore").strip()
            except OSError:
                continue

            label = f"PID {entry.name} ({comm})"

            if comm:
                self.names.setdefault(normalize(comm), label)

            for link in ("exe", "cwd"):

                try:
                    target = os.readlink(entry / link)
                except OSError:
                    continue

                if link == "exe":
                    self.names.setdefault(normalize(Path(target).name), label)

                if target.startswith(self._home):
                    self.paths.append((target, label))

            try:
                for fd in (entry / "fd").iterdir():

                    try:
                        target = os.readlink(fd)
                    except OSError:
                        continue

                    if target.startswith(self._home):
                        self.paths.append((target, label))

            except OSError:
                pass

    def in_use(self, path: Path, name_norm: str) -> Optional[str]:
        """Beschreibung des benutzenden Prozesses oder None."""

        own = str(path)

        for target, label in self.paths:

            if target == own or target.startswith(own + os.sep):
                return f"{label} nutzt Dateien in diesem Ordner"

        label = self.names.get(name_norm)

        if label:
            return f"{label} läuft mit diesem Namen"

        return None


# -----------------------------
# Light content scan
# -----------------------------

def light_content_files(path: Path) -> List[Path]:
    """
    Sammelt höchstens LIGHT_MAX_FILES kleine Textdateien (Tiefe <= 3) -
    begrenzt in Anzahl, Einträgen und Zeit, damit der Scan schnell bleibt.
    """

    files: List[Path] = []

    try:
        if not path.is_dir():

            if path.suffix.lower() in CONTENT_SUFFIXES and path.stat().st_size <= MAX_CONTENT_BYTES:
                files.append(path)

            return files
    except OSError:
        return files

    start = time.time()
    visited = 0
    stack = [(path, 0)]

    while stack:

        directory, depth = stack.pop()

        try:
            with os.scandir(directory) as it:
                entries = list(it)
        except OSError:
            continue

        for entry in entries:

            visited += 1

            if (
                visited > LIGHT_MAX_ENTRIES
                or len(files) >= LIGHT_MAX_FILES
                or time.time() - start > LIGHT_TIME_BUDGET
            ):
                return files

            try:

                if entry.is_symlink():
                    continue

                if entry.is_dir(follow_symlinks=False):

                    if depth < LIGHT_MAX_DEPTH:
                        stack.append((Path(entry.path), depth + 1))

                    continue

                suffix = Path(entry.name).suffix.lower()

                if suffix in CONTENT_SUFFIXES:

                    st = entry.stat(follow_symlinks=False)

                    if 0 < st.st_size <= MAX_CONTENT_BYTES:
                        files.append(Path(entry.path))

            except OSError:
                continue

    return files


# -----------------------------
# Classifier
# -----------------------------

def _recent_days(result: ScanResult) -> Optional[int]:

    for tag in result.tags:

        if tag.startswith(TAG_RECENT):

            m = re.match(r"(\d+)", tag[len(TAG_RECENT):])

            if m:
                return int(m.group(1))

    return None


class Classifier:

    def __init__(
        self,
        processes: ProcessSnapshot | None = None,
        launchers: LauncherIndex | None = None,
    ):

        self.processes = processes if processes is not None else ProcessSnapshot()
        self.launchers = launchers if launchers is not None else LauncherIndex()

    # -------------------------

    def classify(self, result: ScanResult) -> ScanResult:
        """Setzt result.tier (und ggf. weitere Tags/Score) und gibt das Ergebnis zurück."""

        name_norm = normalize(result.path.name)

        # 1. Wird gerade benutzt? -> unklar
        use = self.processes.in_use(result.path, name_norm)

        if use:
            result.tags.append(f"{TAG_IN_USE}{use}")
            result.tier = TIER_UNCLEAR
            return result

        alive = self.launchers.alive_for(name_norm)

        if alive:
            result.tags.append(f"{TAG_LAUNCHER_ALIVE}{alive[0].label}")
            result.tier = TIER_UNCLEAR
            return result

        # 2. Kürzlich verändert / nach Deinstallation noch verändert -> unklar
        recent = _recent_days(result)

        if TAG_CHANGED_AFTER in result.tags or (recent is not None and recent <= RECENT_UNCLEAR_DAYS):
            result.tier = TIER_UNCLEAR
            return result

        # 3. Konkrete Belege für einen Überrest sammeln
        strong = any(
            t.startswith(TAG_REMOVED) or t.startswith(TAG_CONTAINER_REMOVED)
            for t in result.tags
        )

        dangling = self.launchers.dangling_for(name_norm)

        if dangling:

            result.tags.append(f"{TAG_LAUNCHER_DANGLING}{dangling[0].label}")
            strong = True

            if result.score_hint >= REMOVED_APPLIES_BELOW:
                result.score_hint = max(result.score_hint, REMOVED_MIN_SCORE)

        if not strong and result.score_hint >= LIKELY_MIN_SCORE:

            # nur für Kandidaten, die sonst "wahrscheinlich" wären: Config-Dateien
            # nach Verweisen auf nicht mehr vorhandene Systempfade durchsuchen
            refs = collect_system_references(light_content_files(result.path), str(result.path))

            if refs:

                missing = [p for p, exists in refs.items() if not exists]

                if missing and len(missing) / len(refs) >= MISSING_PATHS_RATIO:
                    result.tags.append(f"{TAG_PATHS_MISSING}{len(missing)} von {len(refs)}")
                    strong = True

        # 4. Stufe festlegen
        score = result.score_hint

        if strong and score >= CONFIRMED_MIN_SCORE:
            result.tier = TIER_CONFIRMED
        elif strong and score >= STRONG_BUT_SIMILAR_MIN_SCORE:
            result.tier = TIER_LIKELY
        elif score >= LIKELY_MIN_SCORE:
            result.tier = TIER_LIKELY
        else:
            result.tier = TIER_UNCLEAR

        return result

    # -------------------------

    def classify_all(self, results: List[ScanResult]) -> List[ScanResult]:

        for r in results:
            self.classify(r)

        return results


# -----------------------------
# Sorting
# -----------------------------

def sort_key(result: ScanResult):
    """Stufe absteigend, dann Score, dann belegte Überreste, dann Größe."""

    size = result.metadata.size_bytes if result.metadata else 0
    removed = 1 if any(t.startswith(TAG_REMOVED) or t.startswith(TAG_CONTAINER_REMOVED) for t in result.tags) else 0

    return (
        TIER_RANK.get(result.tier, 0),
        result.score_hint,
        removed,
        size,
    )


def sort_results(results: List[ScanResult]) -> List[ScanResult]:

    results.sort(key=sort_key, reverse=True)

    return results

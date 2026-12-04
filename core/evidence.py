"""
core/evidence.py

Zusatzindizien, die den reinen Namensvergleich des Matchers ergänzen.

1. PAKETPROTOKOLL der Distribution
   Die Paketverwaltung protokolliert jede Installation und Entfernung:

       Arch      /var/log/pacman.log
       Debian    /var/log/dpkg.log (und rotierte Dateien, auch .gz)
       SUSE      /var/log/zypp/history
       Fedora    /var/log/dnf.rpm.log (dnf5: /var/log/dnf5.log)

   Gehört ein Ordnername zu einem Paket, das laut Log zuletzt ENTFERNT
   wurde und heute nicht mehr installiert ist, ist das ein direkter Beleg
   für einen Überrest - kein Raten über Namensähnlichkeit.

2. ÄNDERUNGSDATUM
   Ein Ordner, in den kürzlich geschrieben wurde, wird vermutlich noch
   von irgendetwas benutzt (zum Beispiel einem von Hand installierten
   Programm, das der Matcher nicht kennt). Sein Score wird abgewertet.
   Ausnahme: Das Paketprotokoll belegt die Entfernung und der Ordner wurde
   seitdem nicht mehr verändert - dann ist die junge Änderung nur das
   letzte Lebenszeichen des Programms vor der Deinstallation.

Beides wirkt AUSSCHLIESSLICH auf Einträge, die der Matcher nicht
bereits sicher einem installierten Programm zugeordnet hat (Score 0
bleibt Score 0 und wird gar nicht erst angezeigt).
"""

from __future__ import annotations

import calendar
import gzip
import re
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from core import distro

from core.metadata import last_modified
from core.models import ScanResult
from core.log import get_logger

log = get_logger(__name__)


PACMAN_LOG = Path("/var/log/pacman.log")

# Beispiele:
#   [2026-09-14T10:22:01+0200] [ALPM] removed vlc (3.0.21-1)
#   [2019-01-02 10:22] [ALPM] installed foo (1.0-1)
_LOG_LINE = re.compile(
    r"^\[([^\]]+)\]\s+\[ALPM\]\s+"
    r"(installed|removed|upgraded|downgraded|reinstalled)\s+(\S+)\s+\("
)

_TIMESTAMP = re.compile(
    r"(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?"
)

# Pakete heißen oft "foo-bin" / "foo-git", während der Ordner nur "foo" heißt
_PACKAGE_SUFFIXES = (
    "", "bin", "git", "appimage", "nightly", "beta", "stable", "dev", "bin32",
)

# Score-Anpassungen
REMOVED_MIN_SCORE = 90          # Entfernung laut Log belegt -> mindestens
REMOVED_APPLIES_BELOW = 51      # ... aber nur wenn der Score nicht schon sehr niedrig ist
                                # (sehr ähnlicher Name = evtl. umbenanntes Paket)
RECENT_PENALTIES = (            # (max. Alter in Tagen, Abzug)
    (7, 40),
    (30, 25),
    (90, 10),
)
SLACK_SECONDS = 86400           # Toleranz beim Vergleich Entfernung <-> Änderung

TAG_REMOVED = "entfernt:"
TAG_UNCHANGED = "seit-Entfernung-unverändert"
TAG_CHANGED_AFTER = "nach-Entfernung-verändert"
TAG_RECENT = "kürzlich-geändert:"

# vom Classifier (core/classify.py) vergebene Tags
TAG_LAUNCHER_DANGLING = "starter-ohne-programm:"
TAG_LAUNCHER_ALIVE = "starter-aktiv:"
TAG_PATHS_MISSING = "systempfade-fehlen:"
TAG_IN_USE = "in-benutzung:"
TAG_SYSTEM_FOLDER = "systemordner"

# vom Matcher vergeben: Datenordner einer Flatpak-/Snap-App, die nicht mehr installiert ist
TAG_CONTAINER_REMOVED = "app-nicht-installiert:"


def normalize(name: str) -> str:
    return (
        name.lower()
        .replace("-", "")
        .replace("_", "")
        .replace(".", "")
        .replace(" ", "")
    )


# KDE-Programme (und einige andere) legen ihre Dateien als "<programm>rc"
# bzw. "<programm>staterc" ab, zum Beispiel kjotsrc oder kjotsstaterc.
# Längere Endung zuerst, sonst bliebe bei "kjotsstaterc" ein "kjotssta" übrig.
RC_SUFFIXES = ("staterc", "rc")
RC_MIN_BASE_LENGTH = 3


def strip_rc_suffix(name_norm: str) -> Optional[str]:
    """
    "kjotsstaterc" -> "kjots", "katevirc" -> "katevi" (nur wenn die Endung
    passt und der Rest mindestens RC_MIN_BASE_LENGTH Zeichen lang ist).
    Liefert None, wenn der Name keine solche Endung hat.
    """

    for suffix in RC_SUFFIXES:

        if name_norm.endswith(suffix):

            base = name_norm[: -len(suffix)]

            if len(base) >= RC_MIN_BASE_LENGTH:
                return base

    return None


# -----------------------------
# Pacman log
# -----------------------------

@dataclass(slots=True)
class PackageEvent:

    package: str        # Originalname laut Log
    action: str         # installed / removed / upgraded / ...
    timestamp: float    # Unix-Zeit (lokale Zeit des Logeintrags)

    @property
    def date(self) -> str:
        return datetime.fromtimestamp(self.timestamp).strftime("%Y-%m-%d")


def _parse_timestamp(text: str) -> Optional[float]:
    """
    Zeitstempel eines Logeintrags als Unix-Zeit. Endet er auf "Z" (UTC, wie
    im dnf-Log), wird er als UTC gelesen, sonst als lokale Zeit.
    """

    m = _TIMESTAMP.search(text)

    if not m:
        return None

    year, month, day, hour, minute, second = m.groups()

    try:
        moment = datetime(
            int(year), int(month), int(day),
            int(hour), int(minute), int(second or 0)
        )

        if text.strip().endswith("Z"):
            return float(calendar.timegm(moment.timetuple()))

        return moment.timestamp()

    except (ValueError, OverflowError, OSError):
        return None


# Ein Parser macht aus einer Logzeile (Zeitstempel, Aktion, Paketname) oder None.
# Aktionen sind vereinheitlicht: installed / removed / upgraded / ...
LogParser = Callable[[str], Optional[Tuple[float, str, str]]]


def parse_pacman_line(line: str) -> Optional[Tuple[float, str, str]]:

    m = _LOG_LINE.match(line)

    if not m:
        return None

    ts = _parse_timestamp(m.group(1))

    if ts is None:
        return None

    return ts, m.group(2), m.group(3)


# Beispiel: 2026-03-05 10:22:01 remove vlc:amd64 3.0.20-1 <none>
_DPKG_LINE = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (install|upgrade|remove|purge) (\S+) "
)

_DPKG_ACTIONS = {"install": "installed", "upgrade": "upgraded", "remove": "removed", "purge": "removed"}


def parse_dpkg_line(line: str) -> Optional[Tuple[float, str, str]]:

    m = _DPKG_LINE.match(line)

    if not m:
        return None

    ts = _parse_timestamp(m.group(1))

    if ts is None:
        return None

    return ts, _DPKG_ACTIONS[m.group(2)], m.group(3).split(":", 1)[0]


# Beispiel: 2026-03-05 10:22:01|remove |gimp|2.10.32-1.1|x86_64|root@localhost|
_ZYPP_ACTIONS = {"install": "installed", "remove": "removed"}


def parse_zypp_line(line: str) -> Optional[Tuple[float, str, str]]:

    if not line or line.startswith("#"):
        return None

    parts = line.split("|")

    if len(parts) < 3:
        return None

    action = _ZYPP_ACTIONS.get(parts[1].strip())

    if action is None:
        return None

    ts = _parse_timestamp(parts[0])

    if ts is None or not parts[2].strip():
        return None

    return ts, action, parts[2].strip()


# Beispiel: 2026-03-05T10:22:01Z SUBDEBUG Erased: vlc-1:3.0.20-1.fc40.x86_64
_DNF_LINE = re.compile(
    r"^(\S+)\s+\w+\s+(Installed|Install|Erased|Erase|Removed|Upgraded|Upgrade):\s+(\S+)"
)

_DNF_ACTIONS = {
    "Installed": "installed", "Install": "installed",
    "Erased": "removed", "Erase": "removed", "Removed": "removed",
    "Upgraded": "upgraded", "Upgrade": "upgraded",
}

# Name-Version-Release.Architektur -> Name
_NEVRA_TAIL = re.compile(r"-[^-]+-[^-]+\.[^.\-]+$")


def parse_dnf_line(line: str) -> Optional[Tuple[float, str, str]]:

    m = _DNF_LINE.match(line)

    if not m:
        return None

    ts = _parse_timestamp(m.group(1))

    if ts is None:
        return None

    return ts, _DNF_ACTIONS[m.group(2)], _NEVRA_TAIL.sub("", m.group(3))


class PackageHistory:
    """
    Liest das Paketprotokoll der Distribution einmal ein und merkt sich pro
    Paket alle Ereignisse in zeitlicher Reihenfolge. Sind die Logdateien nicht
    vorhanden oder nicht lesbar, ist `available` False und alle Abfragen
    liefern "nichts bekannt" - das Programm funktioniert dann wie bisher nur
    mit dem Namensvergleich.
    """

    def __init__(
        self,
        paths: Sequence[Path | str] = (),
        parser: LogParser = parse_pacman_line,
        label: str = "Paketprotokoll",
    ):

        self.paths = [Path(p) for p in paths]
        # für Meldungen ("... nicht gefunden"): die Hauptdatei
        self.path = self.paths[0] if self.paths else Path("")
        self.parser = parser
        self.label = label
        self.available = False
        self._events: Dict[str, List[PackageEvent]] = {}

        self._load()

    @staticmethod
    def _read(path: Path) -> str:

        if path.suffix == ".gz":
            with gzip.open(path, "rt", encoding="utf-8", errors="ignore") as handle:
                return handle.read()

        return path.read_text(encoding="utf-8", errors="ignore")

    def _load(self) -> None:

        for path in self.paths:

            try:
                text = self._read(path)
            except Exception as exc:
                log.debug("%s nicht lesbar: %s (%s)", self.label, path, exc)
                continue

            self.available = True

            for line in text.splitlines():

                parsed = self.parser(line)

                if parsed is None:
                    continue

                ts, action, package = parsed

                self._events.setdefault(normalize(package), []).append(
                    PackageEvent(package=package, action=action, timestamp=ts)
                )

        # mehrere (rotierte) Dateien: Reihenfolge nach Zeit, nicht nach Datei
        for events in self._events.values():
            events.sort(key=lambda e: e.timestamp)

    # -------------------------

    @staticmethod
    def _candidates(name_norm: str) -> List[str]:
        """
        Mögliche Paketnamen zu einem Ordner-/Dateinamen: der Name selbst und,
        bei KDE-artigen Dateien, der Name ohne "rc"/"staterc" - jeweils auch
        mit Paket-Endungen wie -bin oder -git.
        """

        bases = [name_norm]

        stripped = strip_rc_suffix(name_norm)

        if stripped:
            bases.append(stripped)

        return [base + suffix for base in bases for suffix in _PACKAGE_SUFFIXES]

    def events_for(self, name_norm: str) -> List[PackageEvent]:
        """Alle Ereignisse zu einem Ordnernamen (inkl. -bin/-git-Varianten)."""

        found: List[PackageEvent] = []

        for candidate in self._candidates(name_norm):
            found.extend(self._events.get(candidate, []))

        found.sort(key=lambda e: e.timestamp)

        return found

    def removal_for(self, name_norm: str, installed: Set[str]) -> Optional[PackageEvent]:
        """
        Liefert das Entfernen-Ereignis, wenn ein Paket dieses Namens
        zuletzt entfernt wurde und heute nicht mehr installiert ist.
        """

        best: Optional[PackageEvent] = None

        for candidate in self._candidates(name_norm):

            events = self._events.get(candidate)

            if not events:
                continue

            if candidate in installed:
                continue

            last = events[-1]

            if last.action != "removed":
                continue

            if best is None or last.timestamp > best.timestamp:
                best = last

        return best


class PacmanHistory(PackageHistory):
    """/var/log/pacman.log (Arch). Beibehalten für bestehenden Code und Tests."""

    def __init__(self, path: Path | str = PACMAN_LOG):

        super().__init__([path], parse_pacman_line, LOG_LABELS[distro.ARCH])


# Name des Protokolls in Meldungen (Eigennamen, werden nicht übersetzt)
LOG_LABELS = {
    distro.ARCH: "Pacman-Log",
    distro.DEBIAN: "dpkg-Log",
    distro.SUSE: "zypp-Verlauf",
    distro.FEDORA: "dnf-Log",
}

GENERIC_LABEL = "Paketprotokoll"


def log_label(family: Optional[str] = None) -> str:
    """Bezeichnung des Paketprotokolls dieser Distribution für Meldungen."""

    return LOG_LABELS.get(family or distro.current().family, GENERIC_LABEL)


def _logs(root: Path, *patterns: str) -> List[Path]:
    """Alle passenden Logdateien (Hauptdatei zuerst, dann rotierte), ohne Doppelte."""

    found: List[Path] = []

    for pattern in patterns:

        for path in sorted(root.glob(pattern)):

            if path not in found and path.is_file():
                found.append(path)

    return found


def default_history(family: Optional[str] = None, log_root: Path | str = Path("/var/log")) -> PackageHistory:
    """
    Paketprotokoll der Distributionsfamilie. Bei unbekannter Familie oder
    fehlenden Dateien ist `available` False (kein Beleg, aber auch kein Fehler).
    """

    family = family or distro.current().family
    root = Path(log_root)
    label = log_label(family)

    if family == distro.ARCH:
        return PackageHistory([root / "pacman.log"], parse_pacman_line, label)

    if family == distro.DEBIAN:
        return PackageHistory(
            _logs(root, "dpkg.log", "dpkg.log.*") or [root / "dpkg.log"], parse_dpkg_line, label
        )

    if family == distro.SUSE:
        return PackageHistory(
            _logs(root, "zypp/history", "zypp/history*") or [root / "zypp/history"], parse_zypp_line, label
        )

    if family == distro.FEDORA:
        return PackageHistory(
            _logs(root, "dnf.rpm.log", "dnf.rpm.log*", "dnf5.log", "dnf5.log*") or [root / "dnf.rpm.log"],
            parse_dnf_line,
            label,
        )

    return PackageHistory([], parse_pacman_line, label)


# -----------------------------
# Evidence engine
# -----------------------------

class EvidenceEngine:

    def __init__(
        self,
        installed: Iterable[str],
        history: PackageHistory | None = None,
        now: float | None = None,
    ):

        self.installed: Set[str] = {normalize(p) for p in installed}
        self.history = history if history is not None else default_history()
        self.now = now if now is not None else time.time()

    # -------------------------

    def apply(self, result: ScanResult) -> ScanResult:
        """
        Passt score_hint und tags eines Matcher-Ergebnisses an.
        Einträge mit Score 0 (sicher installiert) bleiben unberührt.
        """

        if result.score_hint <= 0:
            return result

        name_norm = normalize(result.path.name)

        modified = last_modified(result.metadata) if result.metadata else None

        removal = None

        if self.history.available:
            removal = self.history.removal_for(name_norm, self.installed)

        penalty = 0

        # --- Paketprotokoll ---------------------------------------
        if removal is not None:

            result.tags.append(f"{TAG_REMOVED}{removal.package} ({removal.date})")

            if result.score_hint < REMOVED_APPLIES_BELOW:
                # sehr ähnlicher Name zu einem installierten Paket: könnte
                # ein umbenanntes Paket sein - Score nicht anheben
                pass
            else:
                result.score_hint = max(result.score_hint, REMOVED_MIN_SCORE)

            if modified is not None:

                if modified <= removal.timestamp + SLACK_SECONDS:
                    result.tags.append(TAG_UNCHANGED)
                    return result

                result.tags.append(TAG_CHANGED_AFTER)

        # --- Änderungsdatum ---------------------------------------
        if modified is not None and modified > 0:

            age_days = max(0.0, (self.now - modified) / 86400)

            for max_age, cut in RECENT_PENALTIES:

                if age_days <= max_age:
                    penalty = cut
                    result.tags.append(f"{TAG_RECENT}{int(age_days)}T")
                    break

        if penalty:
            result.score_hint = max(1, result.score_hint - penalty)

        return result

    # -------------------------

    @staticmethod
    def has_removal_evidence(result: ScanResult) -> bool:

        return any(t.startswith(TAG_REMOVED) for t in result.tags)

    def sort_key(self, result: ScanResult):
        """Score absteigend, bei Gleichstand zuerst belegte Überreste, dann Größe."""

        size = result.metadata.size_bytes if result.metadata else 0

        return (
            result.score_hint,
            1 if self.has_removal_evidence(result) else 0,
            size,
        )

    def sort(self, results: List[ScanResult]) -> List[ScanResult]:

        results.sort(key=self.sort_key, reverse=True)

        return results


def describe_tag(tag: str) -> str:
    """Lesbare Erklärung eines Tags für Detailansicht und Prüf-Dialog (in der gewählten Sprache)."""

    from core.i18n import tr

    if tag.startswith(TAG_REMOVED):
        return tr("Laut {log} deinstalliert: {value}", log=log_label(), value=tag[len(TAG_REMOVED):])

    if tag == TAG_UNCHANGED:
        return tr("Seit der Deinstallation nicht mehr verändert")

    if tag == TAG_CHANGED_AFTER:
        return tr("Nach der Deinstallation noch verändert - wird eventuell weiter benutzt")

    if tag.startswith(TAG_RECENT):
        return tr("Zuletzt vor {value} Tag(en) verändert - Score abgewertet", value=tag[len(TAG_RECENT):-1])

    if tag.startswith(TAG_LAUNCHER_DANGLING):
        return tr("Starter-Datei zeigt auf ein nicht mehr vorhandenes Programm: {value}",
                  value=tag[len(TAG_LAUNCHER_DANGLING):])

    if tag.startswith(TAG_LAUNCHER_ALIVE):
        return tr("Starter-Datei mit vorhandenem Programm (Autostart/Dienst): {value}",
                  value=tag[len(TAG_LAUNCHER_ALIVE):])

    if tag.startswith(TAG_PATHS_MISSING):
        return tr("Konfigurationsdateien nennen Systempfade, die nicht mehr existieren ({value})",
                  value=tag[len(TAG_PATHS_MISSING):])

    if tag.startswith(TAG_IN_USE):
        return tr("Wird gerade benutzt: {value}", value=tag[len(TAG_IN_USE):])

    if tag == TAG_SYSTEM_FOLDER:
        return tr("Bekannter System-/Desktop-Ordner")

    if tag.startswith(TAG_CONTAINER_REMOVED):
        return tr("{kind}-App ist nicht mehr installiert - übrig gebliebene Daten",
                  kind=tag[len(TAG_CONTAINER_REMOVED):])

    if tag.startswith("fuzzy:"):
        return tr("Name ist zu {value} % ähnlich zu einem installierten Paket", value=tag[6:])

    if tag.startswith("substring:"):
        return tr("Name enthält/ist enthalten in: {value}", value=tag[10:])

    if tag.startswith("vendor:"):
        return tr("Hersteller-Ordner von: {value}", value=tag[7:])

    return tag

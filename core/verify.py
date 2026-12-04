"""
core/verify.py

Einzelprüfung eines Scan-Ergebnisses: sammelt zu EINEM Ordner alle
Hinweise, die sich automatisch prüfen lassen, und fasst sie lesbar
zusammen. Das ersetzt die manuelle Prüfung im Terminal
(Paketabfrage, Paketprotokoll, which, ls -la ...).

Die Prüfung ist bewusst teurer als der Scan (sie liest Dateiinhalte und
durchsucht laufende Prozesse) und wird deshalb nur auf Anforderung für
einen einzelnen Eintrag ausgeführt - in der GUI in einem Hintergrund-
Thread.

Bewertungsstufen eines Hinweises (Finding.level):

    inuse_hard   - starker Beleg, dass der Eintrag noch gebraucht wird
    inuse_soft   - schwächerer Hinweis auf aktuelle Nutzung
    orphan_strong- starker Beleg für einen Überrest
    orphan_weak  - schwächerer Hinweis auf einen Überrest
    info         - nur zur Kenntnis
"""

from __future__ import annotations

import os
import re
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from core.evidence import SLACK_SECONDS, PackageHistory, default_history, normalize
from core.i18n import tr
from core.packages import PackageManager, native_package_names, run
from core.log import get_logger

log = get_logger(__name__)


# -----------------------------
# Data model
# -----------------------------

@dataclass(slots=True)
class Finding:

    level: str
    title: str
    detail: str = ""


@dataclass(slots=True)
class VerifyReport:

    path: Path
    findings: List[Finding] = field(default_factory=list)
    verdict: str = ""
    verdict_level: str = "unclear"   # keep / orphan_strong / orphan_weak / unclear

    def add(self, level: str, title: str, detail: str = "") -> None:

        self.findings.append(Finding(level, title, detail))

    def by_level(self, *levels: str) -> List[Finding]:

        return [f for f in self.findings if f.level in levels]


# -----------------------------
# Limits (the check must stay fast and bounded)
# -----------------------------

MAX_WALK_FILES = 100_000
WALK_TIME_BUDGET = 8.0          # seconds
MAX_CONTENT_FILES = 150
MAX_CONTENT_BYTES = 64 * 1024
CONTENT_MAX_DEPTH = 3
PROC_TIME_BUDGET = 3.0

CONTENT_SUFFIXES = {
    ".conf", ".cfg", ".ini", ".json", ".toml", ".yaml", ".yml", ".xml",
    ".desktop", ".service", ".sh", ".rc", ".properties", ".txt", "",
}

# Verweise auf Systempfade, z. B. /usr/bin/foo oder /opt/foo/bar
_SYSTEM_PATH = re.compile(
    r"(?<![\w./~-])(/(?:usr|opt|bin|sbin|lib|lib64|etc)/[A-Za-z0-9_./+@-]*[A-Za-z0-9_+@-])"
)


# -----------------------------
# Helpers
# -----------------------------

def _human_size(n: int) -> str:

    size = float(n)

    for unit in ("B", "KB", "MB", "GB", "TB"):

        if size < 1024 or unit == "TB":
            return f"{size:.1f} {unit}"

        size /= 1024

    return f"{size:.1f} TB"


def _fmt_date(ts: float) -> str:

    return time.strftime("%Y-%m-%d", time.localtime(ts))


def _ago(ts: float, now: float) -> str:

    days = int(max(0, now - ts) // 86400)

    if days <= 0:
        return tr("heute")
    if days == 1:
        return tr("gestern")
    if days < 30:
        return tr("vor {n} Tagen", n=days)
    if days < 365:
        months = days // 30
        return tr("vor {n} Monat" if months == 1 else "vor {n} Monaten", n=months)

    years = days // 365

    return tr("vor {n} Jahr" if years == 1 else "vor {n} Jahren", n=years)


@dataclass(slots=True)
class FolderStats:

    size: int = 0
    files: int = 0
    newest_ts: float = 0.0
    newest_file: Optional[Path] = None
    child_sizes: Dict[str, int] = field(default_factory=dict)
    content_files: List[Path] = field(default_factory=list)
    truncated: bool = False


def _walk_folder(path: Path) -> FolderStats:
    """Ein einziger Durchlauf: Größe, neueste Datei, größte Unterordner, Textdateien."""

    stats = FolderStats()

    if not path.is_dir():

        try:
            st = path.stat()
        except OSError:
            return stats

        stats.size = st.st_size
        stats.files = 1
        stats.newest_ts = st.st_mtime
        stats.newest_file = path

        if path.suffix.lower() in CONTENT_SUFFIXES and st.st_size <= MAX_CONTENT_BYTES:
            stats.content_files.append(path)

        return stats

    start = time.time()
    base_depth = len(path.parts)

    for root, dirs, files in os.walk(path):

        root_path = Path(root)
        depth = len(root_path.parts) - base_depth

        if depth == 0:
            child_key_for = lambda f: f
        else:
            top = root_path.parts[base_depth]
            child_key_for = lambda f, top=top: top

        for name in files:

            fp = root_path / name

            try:
                st = fp.lstat()
            except OSError:
                continue

            stats.files += 1
            stats.size += st.st_size

            key = child_key_for(name)
            stats.child_sizes[key] = stats.child_sizes.get(key, 0) + st.st_size

            if st.st_mtime > stats.newest_ts:
                stats.newest_ts = st.st_mtime
                stats.newest_file = fp

            if (
                len(stats.content_files) < MAX_CONTENT_FILES
                and depth <= CONTENT_MAX_DEPTH
                and st.st_size <= MAX_CONTENT_BYTES
                and st.st_size > 0
                and Path(name).suffix.lower() in CONTENT_SUFFIXES
            ):
                stats.content_files.append(fp)

        if stats.files >= MAX_WALK_FILES or time.time() - start > WALK_TIME_BUDGET:
            stats.truncated = True
            break

    return stats


# -----------------------------
# Individual checks
# -----------------------------

def _check_packages(report: VerifyReport, name: str, norm: str) -> None:

    tool, lines = native_package_names()

    if not lines:
        report.add(
            "info",
            tr("Paketverwaltung nicht verfügbar"),
            tr(
                "Die Paketliste der Distribution ({tool}) konnte nicht gelesen werden oder ist leer (nicht unterstützte Distribution?).",
                tool=tool or "-",
            ),
        )
        return

    exact = [p for p in lines if normalize(p) == norm]

    if exact:
        report.add(
            "inuse_hard",
            tr("Installiertes Paket mit diesem Namen"),
            ", ".join(exact),
        )

    similar = sorted(
        {
            p for p in lines
            if p not in exact
            and len(norm) >= 4
            and (norm in normalize(p) or (len(normalize(p)) >= 4 and normalize(p) in norm))
        }
    )

    if similar:
        shown = ", ".join(similar[:8]) + (" ..." if len(similar) > 8 else "")
        report.add(
            "inuse_soft",
            tr("Ähnlich benannte installierte Pakete"),
            tr("{shown} - der Ordner könnte zu einem davon gehören.", shown=shown),
        )

    if not exact and not similar:
        report.add("orphan_weak", tr("Kein installiertes Paket mit diesem oder ähnlichem Namen"))


def _check_flatpak_snap(report: VerifyReport, norm: str) -> None:

    if shutil.which("flatpak"):

        apps = run(["flatpak", "list", "--app", "--columns=application"])

        hits = [
            a.strip() for a in apps
            if a.strip() and norm in {normalize(part) for part in a.strip().split(".")} | {normalize(a.strip())}
        ]

        if hits:
            report.add("inuse_hard", tr("Flatpak-App installiert"), ", ".join(hits))

    if shutil.which("snap"):

        lines = run(["snap", "list"])[1:]

        hits = [ln.split()[0] for ln in lines if ln.strip() and normalize(ln.split()[0]) == norm]

        if hits:
            report.add("inuse_hard", tr("Snap-Paket installiert"), ", ".join(hits))


def _check_executable(report: VerifyReport, name: str, norm: str) -> None:

    for candidate in {name, name.lower()}:

        found = shutil.which(candidate)

        if found:
            report.add("inuse_hard", tr("Ausführbares Programm im PATH"), found)
            return

    # normalisierter Vergleich (z. B. Ordner "Foo-Bar" <-> Programm "foobar")
    for directory in os.environ.get("PATH", "").split(os.pathsep):

        if not directory:
            continue

        try:
            for entry in Path(directory).iterdir():
                if normalize(entry.name) == norm and entry.is_file() and os.access(entry, os.X_OK):
                    report.add("inuse_hard", tr("Ausführbares Programm im PATH"), str(entry))
                    return
        except OSError:
            continue


def _check_appimage(report: VerifyReport, norm: str) -> None:
    """Gibt es eine AppImage-Datei mit diesem Namen (in den üblichen Ordnern)?"""

    from core.system_index import scan_appimages

    try:
        from core.config import ConfigLoader

        extra = ConfigLoader().load().appimage_dirs
    except Exception as exc:
        log.warning("appimage_dirs aus der Konfiguration nicht lesbar: %s", exc)
        extra = []

    found = scan_appimages(extra)

    if norm in found:
        report.add("inuse_hard", tr("AppImage-Datei vorhanden"), found[norm])


def _check_container(report: VerifyReport, path: Path, norm: str) -> None:
    """Liegt der Ordner in ~/.var/app (Flatpak) oder ~/snap? Dann zählt die exakte App-ID bzw. der Snap-Name."""

    home = Path.home()

    if path.parent == home / ".var" / "app":
        kind, where = "Flatpak", "~/.var/app"
    elif path.parent == home / "snap":
        kind, where = "Snap", "~/snap"
    else:
        return

    sources = PackageManager().load()

    if kind == "Flatpak":
        state, installed = sources.flatpak_state, sources.flatpak_ids
    else:
        state, installed = sources.snap_state, sources.snap

    if state == "error":
        report.add("info", tr("{kind}: Abfrage der installierten Apps fehlgeschlagen", kind=kind))
    elif state == "absent":
        report.add(
            "orphan_weak",
            tr("{kind} ist auf diesem System nicht installiert", kind=kind),
            tr("Der Ordner liegt in {where}, die zugehörige App ist aber nicht installiert.", where=where),
        )
    elif norm not in installed:
        report.add(
            "orphan_strong",
            tr("{kind}: App ist nicht (mehr) installiert", kind=kind),
            tr("Der Ordner liegt in {where}, die zugehörige App ist aber nicht installiert.", where=where),
        )


def _check_desktop(report: VerifyReport, norm: str) -> None:

    from core.system_index import _application_dirs

    exact: List[str] = []
    partial: List[str] = []

    for directory in _application_dirs():

        try:
            entries = list(directory.glob("*.desktop"))
        except OSError:
            continue

        for entry in entries:

            stem = normalize(entry.stem)

            if stem == norm or norm in {normalize(p) for p in entry.stem.split(".")}:
                exact.append(str(entry))
            elif len(norm) >= 5 and (norm in stem or (len(stem) >= 5 and stem in norm)):
                partial.append(str(entry))

    if exact:
        report.add("inuse_hard", tr("Desktop-Eintrag (Startmenü) vorhanden"), "\n".join(exact[:5]))
    elif partial:
        report.add("inuse_soft", tr("Ähnlich benannter Desktop-Eintrag"), "\n".join(partial[:5]))


def _check_history(report: VerifyReport, norm: str, history: PackageHistory, installed: set) -> None:

    if not history.available:
        report.add("info", tr("{log} nicht lesbar", log=history.label), tr("{path} wurde nicht gefunden oder ist nicht lesbar.", path=history.path))
        return

    events = history.events_for(norm)

    if not events:
        report.add(
            "info",
            tr("Im {log} kein Paket dieses Namens", log=history.label),
            tr("Das Programm wurde entweder nie über die Paketverwaltung installiert oder das Log reicht nicht so weit zurück."),
        )
        return

    first, last = events[0], events[-1]

    lines = [
        tr("Erste Installation: {date} ({package})", date=first.date, package=first.package),
        tr("Letztes Ereignis: {action} am {date} ({package})", action=last.action, date=last.date, package=last.package),
    ]

    removal = history.removal_for(norm, installed)

    if removal is not None:
        report.add(
            "orphan_strong",
            tr("Laut {log} am {date} deinstalliert", log=history.label, date=removal.date),
            "\n".join(lines) + "\n" + tr("Das Paket ist heute nicht mehr installiert."),
        )
    else:
        report.add("info", tr("Paket im {log} gefunden", log=history.label), "\n".join(lines))


def _check_folder(
    report: VerifyReport,
    path: Path,
    stats: FolderStats,
    now: float,
    removal_ts: Optional[float] = None,
) -> None:

    if stats.files == 0:
        report.add("info", tr("Ordner ist leer oder nicht lesbar"))
        return

    summary = tr("{files} Dateien, {size}", files=stats.files, size=_human_size(stats.size))

    if stats.truncated:
        summary += tr(" (Prüfung nach Limit abgebrochen - Werte unvollständig)")

    report.add("info", tr("Inhalt"), summary)

    # größte Einträge
    top = sorted(stats.child_sizes.items(), key=lambda kv: kv[1], reverse=True)[:5]

    if top and path.is_dir():
        report.add(
            "info",
            tr("Größte Einträge"),
            "\n".join(f"{_human_size(sz)}  {name}" for name, sz in top),
        )

    # letzte Änderung
    if stats.newest_ts > 0:

        age_days = (now - stats.newest_ts) / 86400
        newest_name = ""

        if stats.newest_file is not None:

            try:
                newest_name = str(stats.newest_file.relative_to(path))
            except ValueError:
                newest_name = stats.newest_file.name

        detail = f"{_fmt_date(stats.newest_ts)} ({_ago(stats.newest_ts, now)})"

        if newest_name and newest_name != ".":
            detail += "\n" + tr("Neueste Datei: {name}", name=newest_name)

        if removal_ts is not None and stats.newest_ts <= removal_ts + SLACK_SECONDS:
            # Das Paketprotokoll belegt die Deinstallation und der Ordner wurde
            # danach nicht mehr angefasst: die letzte Änderung ist nur das
            # letzte Lebenszeichen des Programms.
            report.add(
                "orphan_weak",
                tr("Seit der Deinstallation nicht mehr verändert"),
                detail,
            )
        elif removal_ts is not None:
            report.add(
                "inuse_soft",
                tr("Nach der Deinstallation noch verändert - wird eventuell weiter benutzt"),
                detail,
            )
        elif age_days <= 30:
            report.add("inuse_soft", tr("Kürzlich verändert"), detail)
        elif age_days >= 180:
            report.add("orphan_weak", tr("Seit mehr als einem halben Jahr unverändert"), detail)
        else:
            report.add("info", tr("Letzte Änderung"), detail)


def collect_system_references(content_files, own: str) -> Dict[str, bool]:
    """
    Liest Textdateien und sammelt die darin genannten Systempfade
    (/usr/..., /opt/..., /etc/... ...). Ergebnis: {pfad: existiert}.
    Pfade innerhalb des geprüften Ordners selbst (`own`) werden ignoriert.
    """

    referenced: Dict[str, bool] = {}

    for fp in content_files:

        try:
            with open(fp, "rb") as handle:
                data = handle.read(MAX_CONTENT_BYTES)
        except OSError:
            continue

        if b"\0" in data[:2048]:
            continue  # Binärdatei

        text = data.decode("utf-8", errors="ignore")

        for m in _SYSTEM_PATH.finditer(text):

            ref = m.group(1)

            if ref.startswith(own) or len(ref) < 8:
                continue

            if ref not in referenced:
                referenced[ref] = os.path.exists(ref)

        if len(referenced) >= 200:
            break

    return referenced


def _check_references(report: VerifyReport, path: Path, stats: FolderStats) -> None:
    """Config-Dateien verweisen oft auf Systempfade des Programms (/usr/bin/foo, /opt/foo ...)."""

    referenced = collect_system_references(stats.content_files, str(path))

    if not referenced:
        return

    missing = sorted(p for p, exists in referenced.items() if not exists)

    if missing:
        shown = "\n".join(missing[:6]) + ("\n" + tr("... und {n} weitere", n=len(missing) - 6) if len(missing) > 6 else "")
        report.add(
            "orphan_strong",
            tr("{missing} von {total} in den Dateien genannten Systempfaden existieren nicht mehr",
               missing=len(missing), total=len(referenced)),
            shown,
        )
    else:
        report.add(
            "info",
            tr("Dateien nennen {n} Systempfade - alle vorhanden", n=len(referenced)),
            tr("Das ist neutral: Vorhandene Systempfade sagen nichts darüber, ob das Programm selbst noch installiert ist."),
        )


def _check_processes(report: VerifyReport, path: Path, norm: str) -> None:
    """Läuft gerade ein Prozess mit diesem Namen oder mit Dateien/Arbeitsordner in diesem Ordner?"""

    proc = Path("/proc")

    if not proc.is_dir():
        return

    own = str(path)
    start = time.time()
    hits: List[str] = []

    try:
        entries = [e for e in proc.iterdir() if e.name.isdigit()]
    except OSError:
        return

    for entry in entries:

        if time.time() - start > PROC_TIME_BUDGET:
            break

        pid = entry.name
        reason = ""

        try:
            comm = (entry / "comm").read_text(errors="ignore").strip()
        except OSError:
            continue

        if normalize(comm) == norm:
            reason = tr("Prozessname {comm}", comm=comm)

        if not reason:
            try:
                exe = os.readlink(entry / "exe")
                if normalize(Path(exe).name) == norm or exe.startswith(own):
                    reason = tr("Programm {exe}", exe=exe)
            except OSError:
                pass

        if not reason:
            try:
                cwd = os.readlink(entry / "cwd")
                if cwd == own or cwd.startswith(own + os.sep):
                    reason = tr("Arbeitsordner {cwd}", cwd=cwd)
            except OSError:
                pass

        if not reason:
            try:
                for fd in (entry / "fd").iterdir():
                    try:
                        target = os.readlink(fd)
                    except OSError:
                        continue
                    if target == own or target.startswith(own + os.sep):
                        reason = tr("hat Datei offen: {target}", target=target)
                        break
            except OSError:
                pass

        if reason:
            hits.append(f"PID {pid} ({comm}): {reason}")

        if len(hits) >= 5:
            break

    if hits:
        report.add("inuse_hard", tr("Wird gerade von einem laufenden Prozess benutzt"), "\n".join(hits))


# -----------------------------
# Verdict
# -----------------------------

def _verdict(report: VerifyReport) -> None:

    hard_use = report.by_level("inuse_hard")
    soft_use = report.by_level("inuse_soft")
    strong = report.by_level("orphan_strong")
    weak = report.by_level("orphan_weak")

    if hard_use:
        report.verdict_level = "keep"
        report.verdict = (
tr("Eher behalten: Es gibt Belege, dass der Eintrag noch zu einem installierten oder laufenden Programm gehört.")
        )
    elif strong and not soft_use:
        report.verdict_level = "orphan_strong"
        report.verdict = (
tr("Spricht stark für einen Überrest: Es gibt konkrete Belege für eine Deinstallation oder fehlende Systempfade, und nichts deutet auf aktuelle Nutzung hin.")
        )
    elif strong and soft_use:
        report.verdict_level = "unclear"
        report.verdict = (
tr("Gemischt: Belege für einen Überrest, aber auch Hinweise auf aktuelle Nutzung (zum Beispiel nach der Deinstallation oder kürzlich verändert). Inhalt vor dem Löschen ansehen.")
        )
    elif weak and not soft_use:
        report.verdict_level = "orphan_weak"
        report.verdict = (
tr("Spricht eher für einen Überrest, aber nur durch schwache Hinweise (kein passendes Paket, lange unverändert). Inhalt vor dem Löschen ansehen.")
        )
    else:
        report.verdict_level = "unclear"
        report.verdict = (
tr("Unklar: Die automatischen Prüfungen ergeben kein eindeutiges Bild. Sieh dir den Inhalt an, bevor du etwas löschst.")
        )


# -----------------------------
# Entry point
# -----------------------------

def verify(
    path: Path | str,
    history: PackageHistory | None = None,
    now: float | None = None,
) -> VerifyReport:
    """
    Prüft einen einzelnen Eintrag und liefert einen VerifyReport.
    Alle Teilprüfungen sind fehlertolerant: scheitert eine, werden die
    übrigen trotzdem ausgeführt.
    """

    path = Path(path)
    now = now if now is not None else time.time()

    name = path.name
    norm = normalize(name)

    report = VerifyReport(path=path)

    history = history if history is not None else default_history()

    installed = {normalize(p) for p in (native_package_names()[1] or [])}

    checks = [
        lambda: _check_packages(report, name, norm),
        lambda: _check_flatpak_snap(report, norm),
        lambda: _check_executable(report, name, norm),
        lambda: _check_appimage(report, norm),
        lambda: _check_container(report, path, norm),
        lambda: _check_desktop(report, norm),
        lambda: _check_history(report, norm, history, installed),
    ]

    for check in checks:

        try:
            check()
        except Exception as exc:
            log.warning("Prüfung fehlgeschlagen (%s)", path, exc_info=True)
            report.add("info", tr("Teilprüfung fehlgeschlagen"), str(exc))

    try:
        stats = _walk_folder(path)

        removal = history.removal_for(norm, installed) if history.available else None

        _check_folder(
            report, path, stats, now,
            removal_ts=removal.timestamp if removal else None,
        )
        _check_references(report, path, stats)
    except Exception as exc:
        log.warning("Prüfung fehlgeschlagen (%s)", path, exc_info=True)
        report.add("info", tr("Inhaltsprüfung fehlgeschlagen"), str(exc))

    try:
        _check_processes(report, path, norm)
    except Exception as exc:
        log.warning("Prüfung fehlgeschlagen (%s)", path, exc_info=True)
        report.add("info", tr("Prozessprüfung fehlgeschlagen"), str(exc))

    _verdict(report)

    return report


# -----------------------------
# Plain-text rendering (for --verify on the console)
# -----------------------------

LEVEL_LABELS = {
    "inuse_hard": "[dagegen] ",
    "inuse_soft": "[eher dagegen] ",
    "orphan_strong": "[dafür] ",
    "orphan_weak": "[eher dafür] ",
    "info": "[Info] ",
}


def format_text(report: VerifyReport) -> str:

    out = [tr("Prüfung: {path}", path=report.path), ""]

    for f in report.findings:

        label = LEVEL_LABELS.get(f.level, "")
        out.append(f"{tr(label) if label else ''}{f.title}")

        if f.detail:
            out.extend("      " + line for line in f.detail.splitlines())

    out.append("")
    out.append(tr("Einschätzung: {verdict}", verdict=report.verdict))

    return "\n".join(out)

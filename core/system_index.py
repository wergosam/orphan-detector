"""
core/system_index.py

Builds the auxiliary lookup data the Matcher needs beyond installed
packages: desktop-entry names, executables found on PATH, and
package aliases derived from .desktop files.

Without this, a package like "code" never gets credit for a
"~/.config/Code" directory, because the folder name and the
package name don't match 1:1. Parsing .desktop files' Exec= line
lets us recover that link.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

from core.xdg import xdg
from core.launchers import exec_target_state
from core.log import get_logger

log = get_logger(__name__)


APPLICATION_DIRS = [
    Path("/usr/share/applications"),
    Path("/usr/local/share/applications"),
    Path("/var/lib/flatpak/exports/share/applications"),
]

NAME_LINE = re.compile(r"^Name\s*=\s*(.+)$", re.MULTILINE)
EXEC_LINE = re.compile(r"^Exec\s*=\s*(.+)$", re.MULTILINE)
TRYEXEC_LINE = re.compile(r"^TryExec\s*=\s*(.+)$", re.MULTILINE)


def normalize(name: str) -> str:

    return (
        name.lower()
        .replace("-", "")
        .replace("_", "")
        .replace(".", "")
        .replace(" ", "")
    )


# -----------------------------
# Desktop entries
# -----------------------------

def _application_dirs() -> List[Path]:

    dirs = list(APPLICATION_DIRS)

    dirs.append(xdg.directories().applications)

    dirs.append(
        Path.home() / ".local/share/flatpak/exports/share/applications"
    )

    seen = set()
    result = []

    for d in dirs:

        if d.exists() and d not in seen:
            seen.add(d)
            result.append(d)

    return result


def _exec_binary(exec_line: str) -> str:
    """
    Extracts the real binary name from a .desktop Exec= line,
    stripping field codes (%f, %u, ...), arguments and quoting.
    """

    exec_line = exec_line.strip()

    if not exec_line:
        return ""

    token = exec_line.split()[0].strip('"')

    return Path(token).name


def scan_desktop_entries() -> Tuple[Set[str], Dict[str, List[str]]]:
    """
    Returns:
        desktop_names: normalized set of desktop-entry names and
                        filename stems, for direct matching.
        aliases: {binary_name: [alternate_names]} so a package's
                  binary name can be linked back to how its config
                  folder is actually named on disk.
    """

    desktop_names: Set[str] = set()
    aliases: Dict[str, List[str]] = {}

    for directory in _application_dirs():

        try:
            entries = list(directory.glob("*.desktop"))
        except Exception as exc:
            log.debug("Systemindex: übersprungen (%s)", exc)
            continue

        for entry in entries:

            try:
                text = entry.read_text(encoding="utf-8", errors="ignore")
            except Exception as exc:
                log.debug("Systemindex: übersprungen (%s)", exc)
                continue

            exec_match = TRYEXEC_LINE.search(text) or EXEC_LINE.search(text)

            # Starter, dessen Programm nicht mehr existiert (Überrest einer
            # Deinstallation): zählt NICHT als Beleg für ein installiertes
            # Programm. Nicht sicher beurteilbare Ziele zählen weiter.
            if exec_match and exec_target_state(exec_match.group(1)) is False:
                continue

            stem = normalize(entry.stem)
            desktop_names.add(stem)

            name_match = NAME_LINE.search(text)
            display_name = normalize(name_match.group(1)) if name_match else ""

            if display_name:
                desktop_names.add(display_name)

            if not exec_match:
                continue

            binary = normalize(_exec_binary(exec_match.group(1)))

            if not binary:
                continue

            variants = {stem, display_name} - {"", binary}

            existing = aliases.setdefault(binary, [])

            for variant in variants:

                if variant not in existing:
                    existing.append(variant)

    return desktop_names, aliases


# -----------------------------
# Executables on PATH
# -----------------------------

def scan_executables() -> Set[str]:
    """
    Collects normalized names of every executable file found on PATH.
    """

    executables: Set[str] = set()

    path_env = os.environ.get("PATH", "")

    for directory in path_env.split(os.pathsep):

        if not directory:
            continue

        path = Path(directory)

        try:
            entries = list(path.iterdir())
        except Exception as exc:
            log.debug("Systemindex: übersprungen (%s)", exc)
            continue

        for entry in entries:

            try:

                if entry.is_file() and os.access(entry, os.X_OK):
                    executables.add(normalize(entry.name))

            except Exception as exc:
                log.debug("Systemindex: übersprungen (%s)", exc)
                continue

    return executables


# -----------------------------
# AppImages
# -----------------------------

# Übliche Ablageorte für AppImage-Dateien. AppImages sind portable Programme
# ohne Paketverwaltung: sie stehen weder in pacman noch im PATH, ihre
# Einstellungen liegen aber ganz normal in ~/.config. Ohne diese Erkennung
# würden die Daten jedes AppImages als "verwaist" erscheinen.
APPIMAGE_DEFAULT_DIRS = [
    "~/Applications",
    "~/AppImages",
    "~/Apps",
    "~/applications",
    "~/Downloads",
    "~/Desktop",
    "~/bin",
    "~/.local/bin",
    "~/.local/share/AppImages",
    "/opt",
]

APPIMAGE_SUFFIX = re.compile(r"\.appimage(\.zs)?$", re.IGNORECASE)

# Ab hier beginnt bei Dateinamen wie "Foo-1.2.3-x86_64.AppImage" der
# Versions-/Architekturteil
_VERSION_CUT = re.compile(r"[-_. ](?:v?\d|x86|amd64|aarch64|arm64|i386|i686|linux)", re.IGNORECASE)

APPIMAGE_MAX_ENTRIES_PER_DIR = 5000


def appimage_names(filename: str) -> Set[str]:
    """
    "Foo-Bar-1.2.3-x86_64.AppImage" -> {"foobar123x8664", "foobar"}
    (normalisierter ganzer Name und Name ohne Versions-/Architekturteil).
    """

    stem = APPIMAGE_SUFFIX.sub("", filename)

    names = {normalize(stem)}

    m = _VERSION_CUT.search(stem)

    if m and m.start() >= 2:
        names.add(normalize(stem[: m.start()]))

    return {n for n in names if n}


def _appimage_dirs(extra: Optional[Iterable[str]] = None) -> List[Path]:

    candidates = list(APPIMAGE_DEFAULT_DIRS)

    # AppImageLauncher: Zielordner aus der eigenen Konfiguration
    cfg = Path.home() / ".config" / "appimagelauncher.cfg"

    try:
        for line in cfg.read_text(encoding="utf-8", errors="ignore").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "destination" and value.strip():
                candidates.append(value.strip())
    except OSError:
        pass

    if extra:
        candidates.extend(extra)

    seen: Set[Path] = set()
    result: List[Path] = []

    for raw in candidates:

        try:
            path = Path(raw).expanduser()
        except Exception as exc:
            log.debug("Systemindex: übersprungen (%s)", exc)
            continue

        if path.is_dir() and path not in seen:
            seen.add(path)
            result.append(path)

    return result


def scan_appimages(extra_dirs: Optional[Iterable[str]] = None) -> Dict[str, str]:
    """
    Sucht AppImage-Dateien in den üblichen Ordnern (eine Ebene tief in
    Unterordnern) und liefert {normalisierter Name: Pfad der Datei}.
    """

    found: Dict[str, str] = {}

    for directory in _appimage_dirs(extra_dirs):

        pending: List[Tuple[Path, int]] = [(directory, 0)]

        while pending:

            current, depth = pending.pop()

            try:
                entries = list(current.iterdir())[:APPIMAGE_MAX_ENTRIES_PER_DIR]
            except OSError:
                continue

            for entry in entries:

                try:

                    if entry.is_dir() and not entry.is_symlink():
                        if depth < 1:
                            pending.append((entry, depth + 1))
                        continue

                    if APPIMAGE_SUFFIX.search(entry.name) and entry.is_file():
                        for name in appimage_names(entry.name):
                            found.setdefault(name, str(entry))

                except OSError:
                    continue

    return found


# -----------------------------
# Convenience entry point
# -----------------------------

def build_system_index() -> Tuple[Set[str], Set[str], Dict[str, List[str]]]:
    """
    Returns (desktop_names, executables, aliases), ready to be
    passed straight into core.matcher.Matcher.

    Vorhandene AppImage-Dateien zählen wie ausführbare Programme.
    """

    desktop_names, aliases = scan_desktop_entries()
    executables = scan_executables()

    try:
        from core.config import ConfigLoader

        extra = ConfigLoader().load().appimage_dirs
    except Exception as exc:
        log.warning("appimage_dirs aus der Konfiguration nicht lesbar: %s", exc)
        extra = []

    executables |= set(scan_appimages(extra))

    return desktop_names, executables, aliases

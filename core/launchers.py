"""
core/launchers.py

Starter-Einträge als Beleg für "Programm noch da" bzw. "Programm weg".

Programme hinterlassen oft kleine Starter-Dateien in deinem Home-Ordner:

    ~/.config/autostart/*.desktop        Autostart beim Anmelden
    ~/.local/share/applications/*.desktop  Startmenü-Einträge
    ~/.config/systemd/user/*.service     systemd-User-Dienste

Jeder Starter nennt das Programm, das er startet (Exec=/ExecStart=).
Existiert dieses Programm nicht mehr, ist der Starter selbst ein Überrest
und belegt zugleich, dass das Programm deinstalliert wurde. Existiert es,
ist das ein Beleg, dass der gleichnamige Ordner noch gebraucht wird.

Die Prüfung ist bewusst vorsichtig: Kann nicht sicher beurteilt werden, ob
das Ziel existiert (Wrapper wie "env" oder "flatpak", "~" oder "$VAR" im
Pfad), gilt das Ergebnis als "unbekannt" und wird weder als Beleg für noch
gegen ein Programm gewertet.
"""

from __future__ import annotations

import os
import re
import shlex
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Optional, Set

from core.xdg import xdg


def normalize(name: str) -> str:
    return (
        name.lower()
        .replace("-", "")
        .replace("_", "")
        .replace(".", "")
        .replace(" ", "")
    )


# Programme, die nur ein anderes Programm starten: ob das EIGENTLICHE
# Ziel existiert, lässt sich aus der Exec-Zeile nicht sicher ablesen.
WRAPPERS = {
    "env", "sh", "bash", "zsh", "dash", "fish", "flatpak", "snap",
    "xdg-open", "gtk-launch", "systemd-run", "dbus-launch", "dbus-send",
    "dbus-run-session", "sudo", "pkexec", "nohup", "setsid", "nice",
    "python", "python3", "node", "java", "wine", "wine64", "steam",
    "sleep", "true", "false", "systemctl", "kstart", "kstart5",
}

EXTRA_BIN_DIRS = (
    Path.home() / ".local" / "bin",
    Path.home() / "bin",
    Path.home() / ".cargo" / "bin",
    Path("/usr/local/bin"),
)

_NAME_LINE = re.compile(r"^Name\s*=\s*(.+)$", re.MULTILINE)
_EXEC_LINE = re.compile(r"^Exec\s*=\s*(.+)$", re.MULTILINE)
_TRYEXEC_LINE = re.compile(r"^TryExec\s*=\s*(.+)$", re.MULTILINE)
_EXECSTART_LINE = re.compile(r"^ExecStart\s*=\s*(.+)$", re.MULTILINE)


def _find_on_path(binary: str) -> bool:

    if shutil.which(binary):
        return True

    for directory in EXTRA_BIN_DIRS:

        candidate = directory / binary

        try:
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return True
        except OSError:
            continue

    return False


def exec_target_state(exec_line: str) -> Optional[bool]:
    """
    True  = das gestartete Programm existiert
    False = es existiert definitiv nicht
    None  = nicht sicher beurteilbar (Wrapper, Variablen, leere Zeile ...)
    """

    exec_line = (exec_line or "").strip()

    # systemd-Präfixe wie "-", "@", "!", "+" vor dem Programm
    exec_line = exec_line.lstrip("-@!+:")

    if not exec_line:
        return None

    try:
        tokens = shlex.split(exec_line)
    except ValueError:
        tokens = exec_line.split()

    # "env FOO=1 /usr/bin/foo" -> env und Variablenzuweisungen überspringen
    while tokens and (
        Path(tokens[0]).name == "env" or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tokens[0])
    ):
        tokens = tokens[1:]

    if not tokens:
        return None

    target = tokens[0]

    if Path(target).name in WRAPPERS:
        return None

    if target.startswith(("~", "$", "%")) or "$" in target:
        return None

    if target.startswith("/"):
        return os.path.exists(target)

    return _find_on_path(target)


@dataclass(slots=True)
class Launcher:

    path: Path
    kind: str                     # autostart / startmenue / systemd
    names: Set[str] = field(default_factory=set)
    state: Optional[bool] = None  # siehe exec_target_state

    @property
    def label(self) -> str:
        return self.path.name


def _names_for(stem: str, display_name: str = "") -> Set[str]:

    names = {normalize(stem)}

    # Reverse-DNS: org.kde.krita.desktop -> auch "krita"
    for part in stem.split("."):
        if len(part) > 2:
            names.add(normalize(part))

    if display_name:
        names.add(normalize(display_name))

    names.discard("")

    return names


class LauncherIndex:

    def __init__(self, directories: Iterable[tuple[Path, str]] | None = None):

        self.launchers: List[Launcher] = []

        dirs = directories if directories is not None else self._default_dirs()

        for directory, kind in dirs:
            self._load(Path(directory), kind)

    @staticmethod
    def _default_dirs() -> List[tuple[Path, str]]:

        d = xdg.directories()

        return [
            (d.config / "autostart", "autostart"),
            (d.applications, "startmenue"),
            (d.config / "systemd" / "user", "systemd"),
        ]

    def _load(self, directory: Path, kind: str) -> None:

        pattern = "*.service" if kind == "systemd" else "*.desktop"

        try:
            entries = list(directory.glob(pattern))
        except OSError:
            return

        for entry in entries:

            try:
                text = entry.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            if kind == "systemd":
                m = _EXECSTART_LINE.search(text)
                display = ""
            else:
                m = _TRYEXEC_LINE.search(text) or _EXEC_LINE.search(text)
                n = _NAME_LINE.search(text)
                display = n.group(1) if n else ""

            state = exec_target_state(m.group(1)) if m else None

            self.launchers.append(
                Launcher(
                    path=entry,
                    kind=kind,
                    names=_names_for(entry.stem, display),
                    state=state,
                )
            )

    # -------------------------

    def _matching(self, name_norm: str, state: bool) -> List[Launcher]:

        return [
            l for l in self.launchers
            if l.state is state and name_norm in l.names
        ]

    def dangling_for(self, name_norm: str) -> List[Launcher]:
        """Starter dieses Namens, deren Programm nicht mehr existiert."""

        return self._matching(name_norm, False)

    def alive_for(self, name_norm: str) -> List[Launcher]:
        """Starter dieses Namens, deren Programm noch existiert."""

        return self._matching(name_norm, True)

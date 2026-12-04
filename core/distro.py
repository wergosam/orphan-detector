"""
core/distro.py

Erkennt die Distributionsfamilie anhand von /etc/os-release (Felder ID und
ID_LIKE). Davon hängt ab, welche Paketverwaltung abgefragt wird, welches
Paketprotokoll als Beleg für Deinstallationen dient und welche Repositories
die Internetabfrage durchsucht.

    arch    Arch Linux, Manjaro, EndeavourOS, CachyOS, Garuda ...   (pacman)
    debian  Debian, Ubuntu, Linux Mint, Pop!_OS, Kali ...           (dpkg)
    fedora  Fedora, RHEL, CentOS, Rocky, AlmaLinux, Nobara ...      (rpm)
    suse    openSUSE Leap/Tumbleweed/Slowroll, SLES, SLE Micro ...  (rpm)
    unknown alles andere (z. B. NixOS, Void, Alpine, Gentoo)

Bei "unknown" wird ohne native Paketliste weitergearbeitet (Flatpak, Snap,
Desktop-Einträge und PATH funktionieren weiterhin); ein Hinweis steht im Log.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple

ARCH, DEBIAN, FEDORA, SUSE, UNKNOWN = "arch", "debian", "fedora", "suse", "unknown"

FAMILIES = (ARCH, DEBIAN, FEDORA, SUSE)

OS_RELEASE_PATHS = (Path("/etc/os-release"), Path("/usr/lib/os-release"))

# exakte ID -> Familie
_BY_ID: Dict[str, str] = {
    # Arch
    "arch": ARCH, "archarm": ARCH, "manjaro": ARCH, "endeavouros": ARCH, "garuda": ARCH,
    "cachyos": ARCH, "artix": ARCH, "arcolinux": ARCH, "blackarch": ARCH,
    # Debian
    "debian": DEBIAN, "ubuntu": DEBIAN, "linuxmint": DEBIAN, "pop": DEBIAN, "raspbian": DEBIAN,
    "kali": DEBIAN, "zorin": DEBIAN, "elementary": DEBIAN, "neon": DEBIAN, "devuan": DEBIAN,
    "deepin": DEBIAN, "pureos": DEBIAN, "mx": DEBIAN, "parrot": DEBIAN,
    # Fedora / RHEL
    "fedora": FEDORA, "rhel": FEDORA, "centos": FEDORA, "rocky": FEDORA, "almalinux": FEDORA,
    "ol": FEDORA, "amzn": FEDORA, "nobara": FEDORA, "bazzite": FEDORA, "ultramarine": FEDORA,
    # SUSE
    "opensuse": SUSE, "opensuse-leap": SUSE, "opensuse-tumbleweed": SUSE, "opensuse-slowroll": SUSE,
    "opensuse-microos": SUSE, "sles": SUSE, "sled": SUSE, "sle-micro": SUSE,
}

# Wörter in ID_LIKE -> Familie
_BY_LIKE: Dict[str, str] = {
    "arch": ARCH,
    "debian": DEBIAN, "ubuntu": DEBIAN,
    "fedora": FEDORA, "rhel": FEDORA, "centos": FEDORA,
    "suse": SUSE, "opensuse": SUSE,
}

# Paketwerkzeug -> Familie (Rückfall, wenn os-release nichts Brauchbares sagt)
_BY_TOOL: Tuple[Tuple[str, str], ...] = (
    ("pacman", ARCH),
    ("dpkg-query", DEBIAN),
    ("zypper", SUSE),
    ("rpm", FEDORA),
)


@dataclass(frozen=True, slots=True)
class DistroInfo:

    id: str = ""
    id_like: Tuple[str, ...] = ()
    name: str = ""
    family: str = UNKNOWN

    @property
    def display(self) -> str:
        """Lesbarer Name für Hinweise und Log."""

        return self.name or self.id or "unbekannt"


def parse_os_release(text: str) -> Dict[str, str]:
    """Liest KEY=value-Zeilen (Werte optional in Anführungszeichen)."""

    data: Dict[str, str] = {}

    for line in text.splitlines():

        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        value = value.strip()

        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]

        data[key.strip()] = value

    return data


def family_of(distro_id: str, id_like: Iterable[str] = ()) -> str:
    """Familie anhand von ID, dann ID_LIKE; UNKNOWN, wenn nichts passt."""

    distro_id = distro_id.strip().lower()

    if distro_id in _BY_ID:
        return _BY_ID[distro_id]

    if distro_id.startswith("opensuse"):
        return SUSE

    for token in id_like:

        family = _BY_LIKE.get(token.strip().lower())

        if family:
            return family

    return UNKNOWN


def _family_from_tools() -> str:

    for tool, family in _BY_TOOL:
        if shutil.which(tool):
            return family

    return UNKNOWN


def detect(paths: Iterable[Path] = OS_RELEASE_PATHS, probe_tools: bool = True) -> DistroInfo:
    """Erkennt die Distribution (ohne Zwischenspeicher; siehe current())."""

    data: Dict[str, str] = {}

    for path in paths:

        try:
            data = parse_os_release(Path(path).read_text(encoding="utf-8", errors="ignore"))
            break
        except OSError:
            continue

    distro_id = data.get("ID", "")
    id_like = tuple(data.get("ID_LIKE", "").split())
    family = family_of(distro_id, id_like)

    if family == UNKNOWN and probe_tools:
        family = _family_from_tools()

    return DistroInfo(
        id=distro_id,
        id_like=id_like,
        name=data.get("PRETTY_NAME") or data.get("NAME", ""),
        family=family,
    )


_current: Optional[DistroInfo] = None


def current() -> DistroInfo:
    """Die Distribution dieses Rechners (einmal ermittelt und gemerkt)."""

    global _current

    if _current is None:
        _current = detect()

    return _current


def reset_cache() -> None:
    """Für Tests: die gemerkte Erkennung verwerfen."""

    global _current

    _current = None

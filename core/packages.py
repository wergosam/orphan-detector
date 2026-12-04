"""
core/packages.py

Package aggregation layer.

Responsibilities:
- collect installed packages from multiple sources
  (native package manager of the distribution: pacman, dpkg or rpm;
  plus Flatpak and Snap)
- normalize package identifiers
- unify flatpak / native / snap naming differences
- provide fast lookup sets for matcher
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass, field
from typing import Callable, Optional, Set, Dict, List, Tuple
from core import distro
from core.log import get_logger

log = get_logger(__name__)


# -----------------------------
# Helpers
# -----------------------------

def _log_cmd_failure(cmd, exc) -> None:
    """Fehlendes Programm ist normal (z. B. kein flatpak); alles andere ist eine Warnung."""

    # Ein fehlendes Programm meldet subprocess je nach PATH als FileNotFoundError
    # oder - bei einem nicht lesbaren PATH-Eintrag - als PermissionError.
    # Maßgeblich ist deshalb, ob es überhaupt im PATH liegt.
    if isinstance(exc, FileNotFoundError) or shutil.which(cmd[0]) is None:
        log.debug("Programm nicht vorhanden: %s", cmd[0])
    else:
        log.warning("Befehl fehlgeschlagen: %s (%s)", " ".join(cmd), exc)


def run(cmd: List[str]) -> List[str]:

    try:

        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=True
        )

        return result.stdout.splitlines()

    except Exception as exc:
        _log_cmd_failure(cmd, exc)
        return []


def run_checked(cmd: List[str]) -> Optional[List[str]]:
    """Wie run(), liefert aber None, wenn der Befehl fehlschlägt (leere Liste = Erfolg ohne Ausgabe)."""

    try:

        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=True
        )

        return result.stdout.splitlines()

    except Exception as exc:
        _log_cmd_failure(cmd, exc)
        return None


def normalize(name: str) -> str:

    return (
        name.lower()
        .replace("-", "")
        .replace("_", "")
        .replace(".", "")
        .replace(" ", "")
    )


# -----------------------------
# Native package managers (one per distribution family)
# -----------------------------

def parse_pacman(lines: List[str]) -> List[str]:
    """pacman -Qq: ein Paketname pro Zeile."""

    return [line.strip() for line in lines if line.strip()]


def parse_dpkg(lines: List[str]) -> List[str]:
    """
    dpkg-query -W -f='${db:Status-Abbrev}\\t${binary:Package}\\n'

    Nur wirklich installierte Pakete: Zustände wie "rc" (entfernt, nur
    Konfiguration übrig) oder "un" zählen nicht. Architektur-Zusätze
    ("libfoo:amd64") werden abgeschnitten.
    """

    names = []

    for line in lines:

        parts = line.split()

        if len(parts) < 2:
            continue

        status, package = parts[0], parts[1]

        # zweites Zeichen = Zustand: i installiert, n nicht installiert, c nur Konfiguration
        if len(status) < 2 or status[1] in ("n", "c"):
            continue

        names.append(package.split(":", 1)[0])

    return names


def parse_rpm(lines: List[str]) -> List[str]:
    """rpm -qa --qf '%{NAME}\\n' (gpg-pubkey ist kein Programm)."""

    return [
        line.strip() for line in lines
        if line.strip() and line.strip() != "gpg-pubkey"
    ]


@dataclass(frozen=True, slots=True)
class NativeBackend:

    family: str
    tool: str                                   # Programm, das vorhanden sein muss
    command: Tuple[str, ...]
    parser: Callable[[List[str]], List[str]]

    @property
    def label(self) -> str:
        """Kurzer Name für Meldungen (pacman, dpkg, rpm)."""

        return "dpkg" if self.tool == "dpkg-query" else self.tool

    def available(self) -> bool:

        return shutil.which(self.tool) is not None


BACKENDS: Dict[str, NativeBackend] = {
    distro.ARCH: NativeBackend(distro.ARCH, "pacman", ("pacman", "-Qq"), parse_pacman),
    distro.DEBIAN: NativeBackend(
        distro.DEBIAN, "dpkg-query",
        ("dpkg-query", "-W", "-f=${db:Status-Abbrev}\t${binary:Package}\n"),
        parse_dpkg,
    ),
    distro.FEDORA: NativeBackend(distro.FEDORA, "rpm", ("rpm", "-qa", "--qf", "%{NAME}\n"), parse_rpm),
    distro.SUSE: NativeBackend(distro.SUSE, "rpm", ("rpm", "-qa", "--qf", "%{NAME}\n"), parse_rpm),
}


def native_backend(family: Optional[str] = None) -> Optional[NativeBackend]:
    """
    Paketverwaltung der Distributionsfamilie (Standard: dieses System).
    Bei unbekannter Familie wird das erste vorhandene Werkzeug genommen
    (pacman, dpkg-query, rpm); gibt es keines, ist das Ergebnis None.
    """

    family = family or distro.current().family

    if family in BACKENDS:
        return BACKENDS[family]

    for candidate in (distro.ARCH, distro.DEBIAN, distro.FEDORA):

        backend = BACKENDS[candidate]

        if backend.available():
            return backend

    return None


def native_package_names(family: Optional[str] = None) -> Tuple[str, Optional[List[str]]]:
    """
    Liefert (Werkzeugname, Paketnamen) der Distribution. Die Liste ist None,
    wenn keine Paketverwaltung gefunden wurde oder die Abfrage fehlschlug;
    eine leere Liste bedeutet "gelesen, aber nichts installiert".
    """

    backend = native_backend(family)

    if backend is None:
        return "", None

    lines = run_checked(list(backend.command))

    if lines is None:
        return backend.label, None

    return backend.label, backend.parser(lines)


# -----------------------------
# Package Source Models
# -----------------------------

@dataclass(slots=True)
class PackageSources:

    # normalisierte Namen der Pakete der Distribution (pacman, dpkg oder rpm)
    native: Set[str]
    flatpak: Dict[str, str]
    snap: Set[str]

    # Vollständige Flatpak-App-IDs (normalisiert), z. B. "orgmozillafirefox"
    flatpak_ids: Set[str] = field(default_factory=set)

    # Zustand der Werkzeuge: "ok" (Liste gelesen), "absent" (nicht installiert)
    # oder "error" (installiert, aber die Abfrage ist fehlgeschlagen)
    flatpak_state: str = "absent"
    snap_state: str = "absent"

    # Werkzeug der Distribution ("pacman", "dpkg", "rpm" oder "") und sein Zustand:
    # "ok", "absent" (nicht gefunden) oder "error" (Abfrage fehlgeschlagen)
    native_tool: str = ""
    native_state: str = "absent"

    @property
    def pacman(self) -> Set[str]:
        """Alter Name von `native` (früher gab es nur pacman)."""

        return self.native


# -----------------------------
# Package Manager Aggregator
# -----------------------------

class PackageManager:

    def __init__(self, family: Optional[str] = None):

        self._family = family
        self._cache: PackageSources | None = None

    # -----------------------------
    # Public API
    # -----------------------------

    def load(self) -> PackageSources:

        if self._cache:
            return self._cache

        flatpak, flatpak_ids, flatpak_state = self._flatpak_full()
        snap, snap_state = self._snap_full()

        native, native_tool, native_state = self._native()

        sources = PackageSources(
            native=native,
            native_tool=native_tool,
            native_state=native_state,
            flatpak=flatpak,
            snap=snap,
            flatpak_ids=flatpak_ids,
            flatpak_state=flatpak_state,
            snap_state=snap_state,
        )

        self._cache = sources

        return sources

    # -----------------------------
    # NATIVE (pacman / dpkg / rpm)
    # -----------------------------

    def _native(self) -> Tuple[Set[str], str, str]:
        """Liefert (normalisierte Namen, Werkzeug, Zustand)."""

        tool, names = native_package_names(self._family)

        if names is None:

            family = self._family or distro.current().family

            if not tool:
                log.warning(
                    "Keine Paketverwaltung für diese Distribution gefunden (Familie: %s): "
                    "es zählen nur Flatpak, Snap, Desktop-Einträge und PATH", family,
                )
                return set(), "", "absent"

            log.warning("Paketliste (%s) konnte nicht gelesen werden: Ergebnisse sind nicht aussagekräftig", tool)
            return set(), tool, "error"

        if not names:
            # ohne Paketliste wirkt fast jeder Ordner verwaist - das gehört ins Log
            log.warning("%s lieferte keine Pakete: Ergebnisse sind nicht aussagekräftig", tool)

        return {normalize(p) for p in names}, tool, "ok"

    # -----------------------------
    # FLATPAK
    # -----------------------------

    def _flatpak(self) -> Dict[str, str]:

        return self._flatpak_full()[0]

    def _flatpak_full(self):
        """Liefert (Namenstabelle, vollständige App-IDs, Zustand)."""

        if not shutil.which("flatpak"):
            return {}, set(), "absent"

        lines = run_checked([
            "flatpak",
            "list",
            "--app",
            "--columns=application"
        ])

        if lines is None:
            return {}, set(), "error"

        result: Dict[str, str] = {}
        ids: Set[str] = set()

        for line in lines:

            full = line.strip()

            if not full:
                continue

            full_n = normalize(full)
            ids.add(full_n)

            short = full.split(".")[-1]
            short_n = normalize(short)

            # bidirectional mapping
            result[full_n] = short_n
            result[short_n] = full_n

            # extra decompositions
            for part in full.split("."):

                p = normalize(part)

                if len(p) > 2:
                    result[p] = short_n

        return result, ids, "ok"

    # -----------------------------
    # SNAP
    # -----------------------------

    def _snap(self) -> Set[str]:

        return self._snap_full()[0]

    def _snap_full(self):
        """Liefert (Snap-Namen, Zustand)."""

        if not shutil.which("snap"):
            return set(), "absent"

        lines = run_checked(["snap", "list"])

        if lines is None:
            return set(), "error"

        packages: Set[str] = set()

        for line in lines[1:]:

            if not line.strip():
                continue

            name = line.split()[0]

            packages.add(normalize(name))

        return packages, "ok"

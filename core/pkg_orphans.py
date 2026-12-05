"""
core/pkg_orphans.py

Verwaiste PAKETE finden, prüfen, entfernen und wieder herstellen.

Das ist etwas anderes als der Rest von orphan-detector (verwaiste Ordner im
Home): hier geht es um installierte Pakete, die niemand mehr braucht. Weil
das Entfernen von Paketen Root-Rechte braucht und nicht über einen
Papierkorb rückgängig zu machen ist, gelten strengere Regeln:

1. Erkennung in Stufen (nicht nur eine Liste):
       safe      echte Waise: als Abhängigkeit installiert, nichts braucht sie
                 (auch nicht optional)                       -> vorausgewählt
       optional  nur noch OPTIONAL von einem installierten Paket benötigt
                 (z. B. ROCm für openmpi)                    -> nie vorausgewählt
   Zusätzlich wird jedes Fremdpaket (AUR) markiert: es steht in keinem
   Repository und lässt sich nur aus dem Paketcache wieder installieren.
2. Simulation vor dem Entfernen: was würde wirklich entfernt? Standard ist
   nur die Auswahl (-Rn); optional "Abhängigkeiten mitentfernen" (-Rns) -
   dann wird auch die Kaskade gezeigt. Pakete, die zusätzlich verschwinden, werden gezeigt
   und auf Risiken geprüft.
3. Sicherung der Liste VOR dem Entfernen und eine Wiederherstellung daraus
   (Repository oder Paketcache, immer als Abhängigkeit markiert).
4. Root-Rechte nur über pkexec; der Befehl wird vorher angezeigt.

Unterstützt wird zunächst nur die Familie mit pacman. Auf anderen
Distributionen meldet supported() False und die Oberfläche bleibt aus.

Alle Aufrufe laufen mit LC_ALL=C, damit die Feldnamen von `pacman -Qi`
unabhängig von der Systemsprache gleich lauten.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from core import distro
from core.log import get_logger
from core.xdg import xdg

log = get_logger(__name__)


TIER_SAFE = "safe"
TIER_OPTIONAL = "optional"

TIER_RANK = {TIER_SAFE: 2, TIER_OPTIONAL: 1}

# Pakete, die nie zur Entfernung angeboten werden (Systemkern). Sie sind
# normalerweise ohnehin keine Waisen; das ist ein zweites Netz.
PROTECTED = frozenset({
    "base", "filesystem", "glibc", "pacman", "systemd", "bash", "coreutils",
    "linux", "linux-lts", "linux-zen", "linux-hardened", "linux-rt",
    "linux-firmware", "mkinitcpio", "grub", "manjaro-system", "manjaro-release",
    "archlinux-keyring", "manjaro-keyring",
})

# Kernel-Pakete von Manjaro heißen linux66, linux612 usw.
_KERNEL_RE = re.compile(r"^linux\d{2,3}(-rt)?$")

DEFAULT_CACHE_DIR = "/var/cache/pacman/pkg"

# höchstens so viele Namen pro Aufruf (Argumentlänge)
CHUNK = 150

_SIZE_UNITS = {"B": 1, "KIB": 1024, "MIB": 1024 ** 2, "GIB": 1024 ** 3, "TIB": 1024 ** 4}


# -----------------------------
# Datenmodelle
# -----------------------------

@dataclass(slots=True)
class CommandResult:

    returncode: int
    stdout: str = ""
    stderr: str = ""


Runner = Callable[[Sequence[str]], CommandResult]


@dataclass(slots=True)
class PackageInfo:

    name: str
    version: str = ""
    description: str = ""
    size: int = 0                      # Bytes
    install_date: str = ""
    reason: str = "dependency"         # "dependency" oder "explicit"
    required_by: List[str] = field(default_factory=list)
    optional_for: List[str] = field(default_factory=list)
    tier: str = TIER_SAFE
    foreign: bool = False              # nicht in einem Repository (z. B. AUR)

    @property
    def preselected(self) -> bool:
        """Nur sichere Repository-Waisen werden vorab angehakt."""

        return self.tier == TIER_SAFE and not self.foreign and not is_protected(self.name)

    @property
    def tier_rank(self) -> int:

        return TIER_RANK.get(self.tier, 0)


@dataclass(slots=True)
class OrphanScan:

    supported: bool = True
    error: str = ""
    packages: List[PackageInfo] = field(default_factory=list)

    @property
    def ok(self) -> bool:

        return self.supported and not self.error

    def by_name(self) -> Dict[str, PackageInfo]:

        return {p.name: p for p in self.packages}


@dataclass(slots=True)
class Simulation:
    """Ergebnis von `pacman -Rnsp`: was würde bei dieser Auswahl wirklich entfernt?"""

    ok: bool
    packages: List[str] = field(default_factory=list)
    error: str = ""


@dataclass(slots=True)
class CascadeReport:
    """Auswertung der Simulation: zusätzliche Pakete und Risiken."""

    selected: List[str]
    extras: List[PackageInfo]
    warnings: List[str]
    total_size: int
    unknown: bool = False              # Simulation nicht möglich

    @property
    def blocked(self) -> bool:
        """Harte Sperre: ein ausdrücklich installiertes oder geschütztes Paket würde mit entfernt."""

        return any(p.reason == "explicit" or is_protected(p.name) for p in self.extras)


@dataclass(slots=True)
class Backup:

    path: Path
    created: str
    packages: List[dict]

    @property
    def count(self) -> int:

        return len(self.packages)


@dataclass(slots=True)
class RestorePlan:

    repo_deps: List[str] = field(default_factory=list)
    repo_explicit: List[str] = field(default_factory=list)
    cached_deps: List[Path] = field(default_factory=list)
    cached_explicit: List[Path] = field(default_factory=list)
    missing: List[str] = field(default_factory=list)

    @property
    def empty(self) -> bool:

        return not (self.repo_deps or self.repo_explicit or self.cached_deps or self.cached_explicit)


# -----------------------------
# Hilfen
# -----------------------------

def is_protected(name: str) -> bool:

    return name in PROTECTED or bool(_KERNEL_RE.match(name))


def supported(family: Optional[str] = None) -> bool:
    """True, wenn diese Distribution (pacman-Familie) unterstützt wird und pacman da ist."""

    family = family or distro.current().family

    return family == distro.ARCH and shutil.which("pacman") is not None


def run_command(cmd: Sequence[str]) -> CommandResult:
    """Führt einen Befehl mit LC_ALL=C aus (nie mit Root-Rechten)."""

    env = dict(os.environ, LC_ALL="C", LANG="C")

    try:
        proc = subprocess.run(
            list(cmd), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, env=env, check=False,
        )
    except FileNotFoundError:
        return CommandResult(127, "", f"{cmd[0]}: not found")
    except Exception as exc:  # pragma: no cover - unerwartet
        log.warning("Befehl fehlgeschlagen: %s (%s)", " ".join(cmd), exc)
        return CommandResult(1, "", str(exc))

    return CommandResult(proc.returncode, proc.stdout, proc.stderr)


def parse_size(text: str) -> int:
    """'12.34 MiB' -> Bytes (0 bei Unlesbarem)."""

    match = re.match(r"^\s*([\d.,]+)\s*([A-Za-z]+)\s*$", text or "")

    if not match:
        return 0

    number, unit = match.groups()
    factor = _SIZE_UNITS.get(unit.upper())

    if factor is None:
        return 0

    try:
        return int(float(number.replace(",", ".")) * factor)
    except ValueError:
        return 0


def _names(text: str) -> List[str]:

    return [line.strip() for line in text.splitlines() if line.strip()]


def _name_list(result: CommandResult) -> Optional[List[str]]:
    """
    Namensliste aus `pacman -Q...q`. pacman beendet sich mit 1, wenn es nichts
    findet - das ist ein leeres Ergebnis, kein Fehler (anders als mit Meldung).
    """

    if result.returncode == 0:
        return _names(result.stdout)

    if result.returncode == 1 and not result.stderr.strip():
        return _names(result.stdout)

    return None


def _split_field(value: str) -> List[str]:

    value = value.strip()

    if not value or value.lower() == "none":
        return []

    return value.split()


def parse_qi(text: str) -> List[PackageInfo]:
    """Liest die Ausgabe von `pacman -Qi` (Blöcke durch Leerzeilen getrennt)."""

    infos: List[PackageInfo] = []
    blocks = re.split(r"\n\s*\n", text.strip()) if text.strip() else []

    for block in blocks:

        fields: Dict[str, str] = {}
        key = ""

        for line in block.splitlines():

            if not line.strip():
                continue

            if line[0] in " \t" and key:
                # Fortsetzungszeile (lange Listen)
                fields[key] += " " + line.strip()
                continue

            match = re.match(r"^([^:]+?)\s*:\s?(.*)$", line)

            if match:
                key = match.group(1).strip()
                fields[key] = match.group(2).strip()

        name = fields.get("Name", "")

        if not name:
            continue

        reason_text = fields.get("Install Reason", "").lower()

        infos.append(PackageInfo(
            name=name,
            version=fields.get("Version", ""),
            description=fields.get("Description", ""),
            size=parse_size(fields.get("Installed Size", "")),
            install_date=fields.get("Install Date", ""),
            reason="explicit" if reason_text.startswith("explicitly") else "dependency",
            required_by=_split_field(fields.get("Required By", "")),
            optional_for=_split_field(fields.get("Optional For", "")),
        ))

    return infos


def _query_info(names: Sequence[str], runner: Runner) -> Optional[List[PackageInfo]]:
    """`pacman -Qi` in Blöcken; None bei einem Fehler."""

    infos: List[PackageInfo] = []

    for start in range(0, len(names), CHUNK):

        result = runner(["pacman", "-Qi", *names[start:start + CHUNK]])

        if result.returncode != 0:
            log.warning("pacman -Qi fehlgeschlagen: %s", result.stderr.strip())
            return None

        infos.extend(parse_qi(result.stdout))

    return infos


# -----------------------------
# 1. Erkennung
# -----------------------------

def scan(runner: Optional[Runner] = None, family: Optional[str] = None) -> OrphanScan:
    """
    Sammelt die Kandidaten.

        strict  = pacman -Qdtq    echte Waisen
        loose   = pacman -Qdttq   zusätzlich nur optional benötigte
        foreign = pacman -Qmq     nicht in einem Repository (AUR)

    loose ist eine Obermenge von strict; die Differenz sind genau die Pakete,
    die ein anderes Programm nur optional nutzt - diese gelten als riskant.
    """

    if runner is None:

        if not supported(family):
            return OrphanScan(supported=False)

        runner = run_command

    elif (family or distro.ARCH) != distro.ARCH:
        return OrphanScan(supported=False)

    strict = _name_list(runner(["pacman", "-Qdtq"]))
    loose = _name_list(runner(["pacman", "-Qdttq"]))
    foreign = _name_list(runner(["pacman", "-Qmq"]))

    if strict is None or loose is None:
        return OrphanScan(error="query")

    candidates = [n for n in dict.fromkeys(loose + strict) if not is_protected(n)]

    if not candidates:
        return OrphanScan()

    infos = _query_info(candidates, runner)

    if infos is None:
        return OrphanScan(error="info")

    strict_set = set(strict)
    foreign_set = set(foreign or [])

    for info in infos:
        info.tier = TIER_SAFE if info.name in strict_set else TIER_OPTIONAL
        info.foreign = info.name in foreign_set

    infos.sort(key=lambda p: (-p.tier_rank, p.foreign, -p.size, p.name))

    return OrphanScan(packages=infos)


# -----------------------------
# 2. Simulation und Prüfung
# -----------------------------

def removal_command(names: Iterable[str], cascade: bool = False) -> List[str]:
    """
    Der eigentliche Entfernungsbefehl. Standard (cascade=False): nur genau die
    genannten Pakete (-Rn). Mit cascade=True zusätzlich alle Abhängigkeiten, die
    danach nichts mehr zwingend braucht (-Rns) - dabei zählen OPTIONALE
    Abhängigkeiten nicht, so verschwindet z. B. ein ganzer ROCm-Stack.
    """

    return ["pacman", "-Rns" if cascade else "-Rn", "--noconfirm", *names]


def simulate(names: Sequence[str], runner: Optional[Runner] = None, cascade: bool = False) -> Simulation:
    """Was würde der Entfernungsbefehl (siehe removal_command) tatsächlich entfernen? Ändert nichts."""

    runner = runner or run_command

    if not names:
        return Simulation(ok=True)

    result = runner(["pacman", "-Rnsp" if cascade else "-Rnp", "--print-format", "%n", *names])

    if result.returncode != 0:
        message = (result.stderr or result.stdout).strip()
        log.warning("Simulation fehlgeschlagen: %s", message)
        return Simulation(ok=False, error=message)

    return Simulation(ok=True, packages=_names(result.stdout))


def assess(selected: Sequence[str], simulation: Simulation, scan_result: OrphanScan,
           runner: Optional[Runner] = None) -> CascadeReport:
    """
    Wertet die Simulation aus: Welche Pakete verschwinden zusätzlich zur Auswahl,
    und ist darunter etwas, das nicht verschwinden sollte?
    """

    runner = runner or run_command
    known = scan_result.by_name()
    chosen = [known[n] for n in selected if n in known]
    selected_size = sum(p.size for p in chosen)

    if not simulation.ok:
        return CascadeReport(
            selected=list(selected), extras=[], warnings=[],
            total_size=selected_size, unknown=True,
        )

    selected_set = set(selected)
    extra_names = [n for n in simulation.packages if n not in selected_set]
    extras: List[PackageInfo] = []

    if extra_names:

        infos = _query_info(extra_names, runner) or []
        by_name = {i.name: i for i in infos}

        for name in extra_names:

            info = by_name.get(name) or known.get(name) or PackageInfo(name=name)
            extras.append(info)

    warnings: List[str] = []

    for info in extras:

        if info.reason == "explicit":
            warnings.append(f"explicit:{info.name}")

        if info.optional_for:
            warnings.append(f"optional:{info.name}")

        if is_protected(info.name):
            warnings.append(f"protected:{info.name}")

    for info in chosen:

        if info.tier == TIER_OPTIONAL:
            warnings.append(f"optional:{info.name}")

        if info.foreign:
            warnings.append(f"foreign:{info.name}")

    return CascadeReport(
        selected=list(selected),
        extras=extras,
        warnings=warnings,
        total_size=selected_size + sum(p.size for p in extras),
    )


def still_installed(names: Sequence[str], runner: Optional[Runner] = None) -> List[str]:
    """Nachprüfung: welche der Pakete sind nach dem Entfernen noch installiert?"""

    runner = runner or run_command
    remaining: List[str] = []

    for start in range(0, len(names), CHUNK):

        chunk = names[start:start + CHUNK]
        # rc 1 ist normal, sobald ein Name fehlt; die vorhandenen stehen in stdout
        remaining.extend(n for n in _names(runner(["pacman", "-Qq", *chunk]).stdout) if n in chunk)

    return remaining


# -----------------------------
# 3. Sicherung
# -----------------------------

def backup_dir() -> Path:

    return xdg.directories().state / "orphan-detector" / "removed-packages"


def save_backup(packages: Sequence[PackageInfo], directory: Optional[Path] = None,
                now: Optional[datetime] = None) -> Path:
    """Schreibt die Liste der zu entfernenden Pakete weg (vor dem Entfernen!)."""

    directory = directory or backup_dir()
    directory.mkdir(parents=True, exist_ok=True)

    now = now or datetime.now()
    stem = now.strftime("%Y%m%d-%H%M%S")
    path = directory / f"{stem}.json"
    counter = 1

    while path.exists():
        counter += 1
        path = directory / f"{stem}-{counter}.json"

    payload = {
        "created": now.isoformat(timespec="seconds"),
        "packages": [
            {
                "name": p.name,
                "version": p.version,
                "reason": p.reason,
                "foreign": p.foreign,
                "size": p.size,
            }
            for p in packages
        ],
    }

    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    return path


def list_backups(directory: Optional[Path] = None) -> List[Backup]:
    """Alle Sicherungen, neueste zuerst; kaputte Dateien werden übersprungen."""

    directory = directory or backup_dir()

    if not directory.is_dir():
        return []

    backups: List[Backup] = []

    for path in directory.glob("*.json"):

        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            packages = [p for p in data["packages"] if isinstance(p, dict) and p.get("name")]
            backups.append(Backup(path=path, created=str(data.get("created", "")), packages=packages))
        except (OSError, ValueError, KeyError, TypeError):
            log.warning("Sicherung nicht lesbar: %s", path)

    backups.sort(key=lambda b: (b.created, b.path.name), reverse=True)

    return backups


# -----------------------------
# 4. Wiederherstellung
# -----------------------------

def cache_dirs(runner: Optional[Runner] = None) -> List[Path]:
    """Paketcache-Ordner (pacman-conf CacheDir, sonst der Standardordner)."""

    runner = runner or run_command
    result = runner(["pacman-conf", "CacheDir"])

    dirs = [Path(line) for line in _names(result.stdout)] if result.returncode == 0 else []

    return dirs or [Path(DEFAULT_CACHE_DIR)]


def find_cached(name: str, version: str, directories: Iterable[Path]) -> Optional[Path]:
    """Sucht name-version-<arch>.pkg.tar.* im Paketcache (ohne .sig-Dateien)."""

    if not version:
        return None

    pattern = re.compile(
        rf"^{re.escape(name)}-{re.escape(version)}-[A-Za-z0-9_]+\.pkg\.tar(\.[A-Za-z0-9]+)?$"
    )

    for directory in directories:

        try:
            entries = sorted(os.listdir(directory))
        except OSError:
            continue

        for entry in entries:
            if pattern.match(entry):
                return Path(directory) / entry

    return None


def restore_plan(backup: Backup, directories: Iterable[Path]) -> RestorePlan:
    """
    Repository-Pakete werden über ihren Namen installiert, Fremdpakete (AUR)
    nur aus dem Paketcache - fehlt dort die Datei, landen sie in `missing`.
    """

    directories = list(directories)
    plan = RestorePlan()

    for entry in backup.packages:

        name = entry["name"]
        explicit = entry.get("reason") == "explicit"

        if not entry.get("foreign"):
            (plan.repo_explicit if explicit else plan.repo_deps).append(name)
            continue

        cached = find_cached(name, entry.get("version", ""), directories)

        if cached is None:
            plan.missing.append(name)
        else:
            (plan.cached_explicit if explicit else plan.cached_deps).append(cached)

    return plan


def restore_commands(plan: RestorePlan) -> List[List[str]]:
    """Die Installationsbefehle. Abhängigkeiten werden mit --asdeps wieder als solche markiert."""

    commands: List[List[str]] = []
    base = ["pacman", "--needed", "--noconfirm"]

    if plan.repo_deps:
        commands.append([*base, "-S", "--asdeps", *plan.repo_deps])

    if plan.repo_explicit:
        commands.append([*base, "-S", *plan.repo_explicit])

    if plan.cached_deps:
        commands.append([*base, "-U", "--asdeps", *map(str, plan.cached_deps)])

    if plan.cached_explicit:
        commands.append([*base, "-U", *map(str, plan.cached_explicit)])

    return commands


# -----------------------------
# 5. Root-Rechte und Ausführung
# -----------------------------

def privileged(cmd: Sequence[str]) -> Optional[List[str]]:
    """
    Befehl mit Root-Rechten: direkt als root, sonst über pkexec (grafische
    Anmeldung). None, wenn beides nicht möglich ist - dann bleibt nur, den
    angezeigten Befehl im Terminal auszuführen.
    """

    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return list(cmd)

    if shutil.which("pkexec"):
        return ["pkexec", *cmd]

    return None


def combine(commands: Sequence[Sequence[str]]) -> List[str]:
    """Mehrere Befehle zu EINEM (damit nur eine Anmeldung nötig ist); bei Fehler bricht die Kette ab."""

    if len(commands) == 1:
        return list(commands[0])

    return ["sh", "-c", " && ".join(shlex.join(c) for c in commands)]


def shell_line(cmd: Sequence[str]) -> str:
    """Der Befehl als kopierbare Zeile (mit sudo, wie man ihn im Terminal eingeben würde)."""

    prefix = [] if hasattr(os, "geteuid") and os.geteuid() == 0 else ["sudo"]

    return shlex.join([*prefix, *cmd])


def run_streaming(cmd: Sequence[str], on_line: Optional[Callable[[str], None]] = None) -> int:
    """Führt cmd aus und meldet jede Ausgabezeile; Rückgabe: Exit-Code (127: nicht gefunden)."""

    try:
        proc = subprocess.Popen(
            list(cmd), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1,
        )
    except FileNotFoundError:
        return 127
    except OSError as exc:
        log.warning("Start fehlgeschlagen: %s (%s)", " ".join(cmd), exc)
        return 126

    assert proc.stdout is not None

    with proc.stdout:

        for line in proc.stdout:

            if on_line:
                on_line(line.rstrip("\n"))

    return proc.wait()


# -----------------------------
# Text für Konsole
# -----------------------------

def format_report(result: OrphanScan, sizer: Callable[[int], str] = lambda n: f"{n / 1024 ** 2:.1f} MiB") -> str:
    """Einfache Textliste der Kandidaten (für --packages); es wird nichts verändert."""

    if not result.supported:
        return "Verwaiste Pakete: auf dieser Distribution nicht unterstützt."

    if result.error:
        return f"Verwaiste Pakete: Abfrage fehlgeschlagen ({result.error}); Details im Protokoll."

    if not result.packages:
        return "Keine verwaisten Pakete gefunden."

    labels = {TIER_SAFE: "sicher", TIER_OPTIONAL: "nur optional"}
    lines = [f"{len(result.packages)} Kandidaten ({sizer(sum(p.size for p in result.packages))}):", ""]

    for p in result.packages:

        notes = []

        if p.foreign:
            notes.append("Fremdpaket")

        if p.optional_for:
            notes.append("optional für " + ", ".join(p.optional_for))

        suffix = f"  [{'; '.join(notes)}]" if notes else ""
        lines.append(f"{labels.get(p.tier, p.tier):12s} {p.name} {p.version}  {sizer(p.size)}{suffix}")

    return "\n".join(lines)

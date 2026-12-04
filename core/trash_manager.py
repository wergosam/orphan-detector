"""
core/trash_manager.py

Die EINZIGE Papierkorb-Implementierung von orphan-detector (Freedesktop
Trash Specification). Verwendet von der GUI (Löschen/Wiederherstellen).
Die Module trash.py und restore.py im Hauptordner sind nur noch dünne
Kompatibilitätsschichten darüber.

Ablauf beim Löschen (move_to_trash):

    1. Sicherheitsprüfung: Home-Ordner, XDG-Basisordner, Wurzelverzeichnis
       und der Papierkorb selbst werden nie verschoben.
    2. Der Name im Papierkorb wird ATOMAR reserviert, indem die
       .trashinfo-Datei mit O_EXCL angelegt wird (kein Überschreiben,
       auch nicht bei gleichzeitigen Läufen).
    3. Erst danach wird verschoben. Schlägt das Verschieben fehl, wird die
       .trashinfo-Datei wieder entfernt - es bleibt nie ein Eintrag ohne
       Datei zurück.

Symbolische Links werden als Link behandelt: Gelöscht wird der Link selbst,
nicht das Ziel, auf das er zeigt.

Der ursprüngliche Pfad steht prozentkodiert in der .trashinfo (auch Namen
mit nicht-UTF-8-Bytes) und wird beim Wiederherstellen exakt verwendet.
"""

from __future__ import annotations

import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Tuple
from urllib.parse import quote, unquote_to_bytes

from core.log import get_logger
from core.xdg import xdg

log = get_logger(__name__)


class TrashError(Exception):
    """Base error for trash operations."""


class TrashItemNotFound(TrashError):
    """The trashed file referenced by a .trashinfo entry is missing."""


class TargetAlreadyExists(TrashError):
    """Restore target already exists - refusing to overwrite."""


class ProtectedPath(TrashError):
    """Dieser Pfad darf nie in den Papierkorb verschoben werden."""


def _lexists(path: Path) -> bool:

    return os.path.lexists(path)


def _remove(path: Path) -> None:
    """Löscht Datei, Link oder Ordner endgültig (Links werden nicht verfolgt)."""

    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
    elif _lexists(path):
        path.unlink()


class TrashManager:

    def __init__(self):

        self.dirs = xdg.ensure()

    # -----------------------------
    # Sicherheit
    # -----------------------------

    def _protected_paths(self) -> set:

        d = self.dirs

        return {
            Path("/"),
            d.home,
            d.config,
            d.cache,
            d.data,
            d.state,
            d.trash,
            d.trash_files,
            d.trash_info,
        }

    def _check_allowed(self, original: Path) -> None:

        if original in self._protected_paths():
            raise ProtectedPath(f"{original} darf nicht in den Papierkorb verschoben werden")

        trash = self.dirs.trash

        if original == trash or trash in original.parents:
            raise ProtectedPath(f"{original} liegt bereits im Papierkorb")

    # -----------------------------
    # Delete (move to trash)
    # -----------------------------

    @staticmethod
    def _absolute(path) -> Path:
        """
        Absoluter Pfad, bei dem nur der ELTERNORDNER aufgelöst wird. Der
        Eintrag selbst bleibt unaufgelöst - ein Link zeigt also nie auf
        sein Ziel um (resolve() würde das Ziel statt des Links löschen).
        """

        path = Path(os.path.abspath(Path(path).expanduser()))

        try:
            return path.parent.resolve() / path.name
        except OSError:
            return path

    def move_to_trash(self, path: Path) -> Path:

        original = self._absolute(path)

        if not _lexists(original):
            raise FileNotFoundError(original)

        self._check_allowed(original)

        name, info_path = self._reserve_name(original)
        target = self.dirs.trash_files / name

        try:
            shutil.move(str(original), str(target))
        except BaseException:
            # nichts zurücklassen: Eintrag ohne Datei wäre ein Phantom im Papierkorb
            info_path.unlink(missing_ok=True)
            log.exception("Verschieben in den Papierkorb fehlgeschlagen: %s", original)
            raise

        log.info("In den Papierkorb verschoben: %s -> %s", original, target)

        return target

    def _reserve_name(self, original: Path) -> Tuple[str, Path]:
        """
        Legt .trashinfo mit O_EXCL an und gibt (Name im Papierkorb, Info-Pfad)
        zurück. Der Name ist damit garantiert frei.
        """

        text = self._info_text(original)

        stem = Path(original.name).stem
        suffix = Path(original.name).suffix
        counter = 0

        while True:

            name = original.name if counter == 0 else f"{stem}_{counter}{suffix}"
            info_path = self.dirs.trash_info / f"{name}.trashinfo"
            counter += 1

            if _lexists(self.dirs.trash_files / name):
                continue

            try:
                with open(info_path, "x", encoding="utf-8") as handle:
                    handle.write(text)
            except FileExistsError:
                continue

            return name, info_path

    @staticmethod
    def _info_text(original: Path) -> str:

        deletion = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

        # fsencode: auch Namen mit ungültigen UTF-8-Bytes bleiben darstellbar
        encoded = quote(os.fsencode(str(original)))

        return f"[Trash Info]\nPath={encoded}\nDeletionDate={deletion}\n"

    # -----------------------------
    # List / Restore / Empty
    # -----------------------------

    def list_trash(self) -> List[dict]:
        """
        Returns a list of dicts:
        {"name", "info" (Path), "trashed" (Path), "original" (Path), "deleted" (str)}

        Eine unlesbare .trashinfo-Datei wird übersprungen (und protokolliert),
        statt die ganze Liste scheitern zu lassen.
        """

        result = []

        for info in sorted(self.dirs.trash_info.glob("*.trashinfo")):

            try:
                meta = self._parse_info(info)
            except OSError as exc:
                log.warning("Papierkorb-Info nicht lesbar: %s (%s)", info, exc)
                continue

            raw_path = meta.get("Path", "")

            result.append({
                "name": info.stem,
                "info": info,
                "trashed": self.dirs.trash_files / info.stem,
                "original": Path(os.fsdecode(unquote_to_bytes(raw_path))) if raw_path else Path(""),
                "deleted": meta.get("DeletionDate", ""),
            })

        return result

    def _parse_info(self, info: Path) -> dict:

        data = {}

        for line in info.read_text(encoding="utf-8", errors="ignore").splitlines():

            line = line.strip()

            if "=" not in line:
                continue

            key, value = line.split("=", 1)
            data[key] = value

        return data

    def restore(self, entry: dict) -> Path:
        """
        Restores a trashed item to its ORIGINAL location.
        `entry` must be one of the dicts returned by list_trash().
        """

        source = entry["trashed"]
        target = entry["original"]

        if not target.is_absolute():
            raise TrashError(f"Ursprünglicher Pfad fehlt oder ist nicht absolut: {target!r}")

        if not _lexists(source):
            raise TrashItemNotFound(source)

        if _lexists(target):
            raise TargetAlreadyExists(target)

        target.parent.mkdir(parents=True, exist_ok=True)

        shutil.move(str(source), str(target))

        entry["info"].unlink(missing_ok=True)

        log.info("Wiederhergestellt: %s", target)

        return target

    def restore_all(self) -> Tuple[List[dict], List[Tuple[dict, Exception]]]:

        restored, errors = [], []

        for entry in self.list_trash():
            try:
                self.restore(entry)
                restored.append(entry)
            except Exception as exc:  # noqa: BLE001 - pro Eintrag melden, Rest weiter
                log.warning("Wiederherstellen fehlgeschlagen: %s (%s)", entry["original"], exc)
                errors.append((entry, exc))

        return restored, errors

    def delete_forever(self, entry: dict):

        _remove(entry["trashed"])

        entry["info"].unlink(missing_ok=True)

        log.info("Endgültig gelöscht: %s", entry["name"])

    def empty_trash(self) -> List[Tuple[dict, Exception]]:
        """Leert den Papierkorb; gibt die Einträge zurück, die nicht gelöscht werden konnten."""

        errors = []

        for entry in self.list_trash():
            try:
                self.delete_forever(entry)
            except Exception as exc:  # noqa: BLE001
                log.warning("Endgültiges Löschen fehlgeschlagen: %s (%s)", entry["name"], exc)
                errors.append((entry, exc))

        return errors

    def size(self) -> int:
        """Gesamtgröße der Dateien im Papierkorb in Bytes (Links zählen als Link)."""

        total = 0

        for root, _dirs, files in os.walk(self.dirs.trash_files):
            for name in files:
                try:
                    total += os.lstat(os.path.join(root, name)).st_size
                except OSError:
                    continue

        return total

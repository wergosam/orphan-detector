"""
trash.py

Kompatibilitätsschicht. Die eigentliche Papierkorb-Logik steckt seit
Version 1.7.0 nur noch in core/trash_manager.py (TrashManager); dieses Modul
behält die alten Funktionsnamen, damit eigene Skripte weiter laufen.
"""

from pathlib import Path

from core.metadata import format_size as human_size  # noqa: F401 - alter Name
from core.trash_manager import TrashManager
from core.xdg import xdg

_dirs = xdg.directories()

TRASH_HOME = _dirs.trash
FILES_DIR = _dirs.trash_files
INFO_DIR = _dirs.trash_info


def ensure_trash():

    TrashManager()


def move(path):
    """Verschiebt Datei oder Ordner in den Papierkorb und gibt den Pfad dort zurück."""

    return TrashManager().move_to_trash(Path(path))


def list_items():
    """Liste der .trashinfo-Dateien."""

    return [entry["info"] for entry in TrashManager().list_trash()]


def read_info(info_file: Path):

    return TrashManager()._parse_info(Path(info_file))


def empty():

    TrashManager().empty_trash()


def size():

    return TrashManager().size()


if __name__ == "__main__":

    print("Trash directory")
    print(TRASH_HOME)
    print()
    print("Contains")

    for item in list_items():
        print(item.name)

    print()
    print("Total:", human_size(size()))

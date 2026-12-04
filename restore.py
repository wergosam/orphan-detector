"""
restore.py

Kompatibilitätsschicht. Die eigentliche Logik steckt seit Version 1.7.0
nur noch in core/trash_manager.py (TrashManager); dieses Modul behält die
alten Funktionsnamen und Fehlerklassen.
"""

from core.trash_manager import (
    TargetAlreadyExists,
    TrashError as RestoreError,
    TrashItemNotFound,
    TrashManager,
)

__all__ = [
    "RestoreError", "TrashItemNotFound", "TargetAlreadyExists",
    "list_items", "find", "restore", "restore_all", "delete_forever", "empty_trash",
]


def _compat(entry: dict) -> dict:
    """Fügt den alten Schlüssel "trashinfo" hinzu (neu: "info")."""

    entry = dict(entry)
    entry["trashinfo"] = entry["info"]

    return entry


def list_items():

    return [_compat(entry) for entry in TrashManager().list_trash()]


def find(name):

    name = name.lower()

    for item in list_items():

        if item["name"].lower() == name or item["name"].lower().startswith(name):
            return item

    raise TrashItemNotFound(name)


def restore(item):

    if isinstance(item, str):
        item = find(item)

    return TrashManager().restore(item)


def restore_all():

    restored, errors = TrashManager().restore_all()

    return [_compat(e) for e in restored], [(_compat(e), exc) for e, exc in errors]


def delete_forever(item):

    if isinstance(item, str):
        item = find(item)

    TrashManager().delete_forever(item)


def empty_trash():

    TrashManager().empty_trash()


if __name__ == "__main__":

    items = list_items()

    print()
    print("Trash contains")
    print()

    if not items:
        print("Empty")

    for item in items:
        print(item["name"])
        print("  Original :", item["original"])
        print("  Deleted  :", item["deleted"])
        print()

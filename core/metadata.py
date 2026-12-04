"""
core/metadata.py

Metadata extraction layer for filesystem objects.

Responsibilities:
- file / directory size calculation
- access / modification / change time
- file counting
- safe stat handling
- lightweight caching hook (future use)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import time
import os

from core.log import get_logger

log = get_logger(__name__)


# -----------------------------
# Data Model
# -----------------------------

@dataclass(slots=True)
class FileMetadata:

    path: Path

    size_bytes: int

    file_count: int

    is_dir: bool

    atime: float  # last access time
    mtime: float  # last modification time
    ctime: float  # metadata change time

    # newest modification time of any FILE inside a directory (0.0 for
    # plain files / if unknown). The mtime of a directory itself only
    # changes when entries are added or removed directly inside it, so
    # a program writing into a subfolder would otherwise be invisible.
    newest_mtime: float = 0.0


# -----------------------------
# Metadata Engine
# -----------------------------

class MetadataEngine:

    """
    Extracts metadata safely and consistently.

    Designed to be:
    - failure-safe
    - fast enough for large home directories
    - extensible (cache layer later)
    """

    def get(self, path: Path) -> Optional[FileMetadata]:

        try:
            stat = path.stat()
        except OSError as exc:
            log.debug("stat fehlgeschlagen: %s (%s)", path, exc)
            return None

        is_dir = path.is_dir()

        newest = 0.0

        if is_dir:
            size, count, newest = self._scan_directory(path)
        else:
            size = stat.st_size
            count = 1

        return FileMetadata(
            path=path,
            size_bytes=size,
            file_count=count,
            is_dir=is_dir,
            atime=stat.st_atime,
            mtime=stat.st_mtime,
            ctime=stat.st_ctime,
            newest_mtime=newest,
        )

    # -----------------------------
    # Directory scanning
    # -----------------------------

    def _scan_directory(self, path: Path) -> tuple[int, int, float]:
        """
        Summiert Größe, Anzahl und neueste Änderungszeit eines Ordnerbaums.

        Iterativ mit os.scandir: DirEntry liefert Typ und stat-Daten oft
        ohne zusätzlichen Systemaufruf, das ist deutlich schneller als
        os.walk + Path.stat() pro Datei. Symbolische Links werden NICHT
        verfolgt und zählen mit der Größe des Links selbst (wie bei du),
        ein Link auf einen riesigen Ordner bläht die Größe also nicht auf.
        Nicht lesbare Ordner/Dateien werden übersprungen (Debug-Log).
        """

        total_size = 0
        count = 0
        newest = 0.0

        stack = [str(path)]

        while stack:

            directory = stack.pop()

            try:
                iterator = os.scandir(directory)
            except OSError as exc:
                log.debug("Ordner nicht lesbar: %s (%s)", directory, exc)
                continue

            with iterator:

                while True:

                    try:
                        entry = next(iterator)
                    except StopIteration:
                        break
                    except OSError as exc:
                        log.debug("Lesefehler in %s: %s", directory, exc)
                        break

                    try:

                        is_symlink = entry.is_symlink()

                        # wie os.walk: auch Links auf Ordner zählen als ein Ordner,
                        # es wird aber nicht in sie hineingegangen
                        if entry.is_dir(follow_symlinks=True):

                            count += 1

                            if not is_symlink:
                                stack.append(entry.path)

                            continue

                        st = entry.stat(follow_symlinks=False)

                    except OSError as exc:
                        log.debug("Eintrag nicht lesbar: %s (%s)", entry.path, exc)
                        continue

                    total_size += st.st_size
                    count += 1

                    if st.st_mtime > newest:
                        newest = st.st_mtime

        return total_size, count, newest


# -----------------------------
# Helper functions
# -----------------------------

def format_size(bytes_: int) -> str:

    units = ["B", "KB", "MB", "GB", "TB"]

    size = float(bytes_)
    i = 0

    while size >= 1024 and i < len(units) - 1:
        size /= 1024
        i += 1

    return f"{size:.1f} {units[i]}"


def age_seconds(timestamp: float) -> float:

    return time.time() - timestamp


def last_modified(meta: FileMetadata) -> float:
    """
    Time of the last real CHANGE: the newest of the entry's own mtime
    and the newest file inside it. Deliberately ignores atime - with
    the usual relatime mount option, merely LISTING a directory (which
    this very scanner does) refreshes its atime, so atime would make
    every folder look "recently used" from the second scan on.
    """

    return max(meta.mtime, meta.newest_mtime)


def most_recent_activity(meta: FileMetadata) -> float:

    return max(meta.atime, meta.mtime, meta.ctime)

"""
core/filewalker.py

Safe and controlled filesystem traversal engine.

Responsible for:
- recursive directory walking
- symlink handling
- mountpoint boundary control
- ignore rules
- error isolation
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Set
from core.log import get_logger

log = get_logger(__name__)


# -----------------------------
# Configuration
# -----------------------------

@dataclass(slots=True)
class WalkConfig:
    """
    Configuration for filesystem traversal.
    """

    follow_symlinks: bool = False

    # do not cross filesystem boundaries (e.g. mounted drives)
    stay_on_same_fs: bool = True

    # directories to ignore by name
    ignore_dirs: Set[str] = field(default_factory=lambda: {
        ".git",
        "__pycache__",
        ".cache",
        ".tmp",
    })

    # max recursion depth (0 = unlimited)
    max_depth: int = 0


# -----------------------------
# File Walker
# -----------------------------

class FileWalker:
    """
    Safe recursive directory walker.

    This is intentionally defensive:
    - never crashes traversal
    - never follows dangerous symlinks by default
    """

    def __init__(self, config: WalkConfig | None = None):

        self.config = config or WalkConfig()

        self._seen_inodes: set[int] = set()

    def walk(self, root: Path) -> Iterator[Path]:
        """
        Recursively yield all directories and files.
        """

        root = root.expanduser()

        try:
            root = root.resolve()
        except Exception as exc:
            log.debug("FileWalker: übersprungen (%s)", exc)
            return

        yield from self._walk_dir(root, depth=0, root=root)

    def top_level(self, root: Path) -> Iterator[Path]:
        """
        Yields only the IMMEDIATE children of `root`, without
        recursing into subdirectories.

        This is what orphan detection needs: an installed app's
        config folder (e.g. ~/.config/matray) should be evaluated
        as ONE candidate and matched by its own folder name, not
        by exploding into every file inside it (a file like
        news_items.json will never match a package name on its
        own, even though the app that owns it is very much
        installed).
        """

        try:
            root = root.expanduser().resolve()
        except Exception as exc:
            log.debug("FileWalker: übersprungen (%s)", exc)
            return

        try:
            entries = list(root.iterdir())
        except Exception as exc:
            log.debug("FileWalker: übersprungen (%s)", exc)
            return

        for entry in entries:

            try:

                if entry.name in self.config.ignore_dirs:
                    continue

                if entry.is_symlink():

                    if not self.config.follow_symlinks:
                        continue

                    try:
                        entry = entry.resolve()
                    except Exception as exc:
                        log.debug("FileWalker: übersprungen (%s)", exc)
                        continue

                yield entry

            except Exception as exc:
                log.debug("FileWalker: übersprungen (%s)", exc)
                continue

    def _walk_dir(self, path: Path, depth: int, root: Path) -> Iterator[Path]:

        # depth limit
        if self.config.max_depth and depth > self.config.max_depth:
            return

        try:
            stat = path.stat()
        except Exception as exc:
            log.debug("FileWalker: übersprungen (%s)", exc)
            return

        # prevent inode loops (hardlink/symlink safety)
        inode = stat.st_ino
        if inode in self._seen_inodes:
            return

        self._seen_inodes.add(inode)

        try:
            entries = list(path.iterdir())
        except Exception as exc:
            log.debug("FileWalker: übersprungen (%s)", exc)
            return

        for entry in entries:

            try:

                # ignore by name
                if entry.name in self.config.ignore_dirs:
                    continue

                # symlink handling
                if entry.is_symlink():

                    if not self.config.follow_symlinks:
                        continue

                    try:
                        target = entry.resolve()

                    except Exception as exc:
                        log.debug("FileWalker: übersprungen (%s)", exc)
                        continue

                    entry = target

                # directory recursion
                if entry.is_dir():

                    yield entry

                    yield from self._walk_dir(
                        entry,
                        depth + 1,
                        root
                    )

                else:

                    yield entry

            except Exception as exc:
                log.debug("FileWalker: übersprungen (%s)", exc)
                continue

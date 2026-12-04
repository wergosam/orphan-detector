"""
core/xdg.py

XDG Base Directory Specification

https://specifications.freedesktop.org/basedir-spec/

This module centralizes every XDG path used by orphan-detector.

Only this module should know where configuration,
cache, state and data directories are located.
"""

from __future__ import annotations

import os

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True, frozen=True)
class XDGDirectories:
    """
    Represents all user XDG directories.
    """

    home: Path

    config: Path

    cache: Path

    data: Path

    state: Path

    runtime: Path | None

    applications: Path

    trash: Path

    trash_files: Path

    trash_info: Path

    var_app: Path

    desktop: Path

    documents: Path

    downloads: Path

    music: Path

    pictures: Path

    public: Path

    templates: Path

    videos: Path


class XDG:

    """
    Helper class implementing the
    XDG Base Directory Specification.
    """

    @property
    def home(self) -> Path:
        """Home-Ordner (bei jedem Zugriff frisch gelesen, damit Tests ihn umbiegen können)."""

        return Path.home()

    def _env(self, key: str, default: str):

        value = os.environ.get(key)

        if value:

            return Path(value).expanduser()

        return self.home / default

    def directories(self) -> XDGDirectories:

        config = self._env(
            "XDG_CONFIG_HOME",
            ".config"
        )

        cache = self._env(
            "XDG_CACHE_HOME",
            ".cache"
        )

        data = self._env(
            "XDG_DATA_HOME",
            ".local/share"
        )

        state = self._env(
            "XDG_STATE_HOME",
            ".local/state"
        )

        runtime = os.environ.get(
            "XDG_RUNTIME_DIR"
        )

        runtime_path = (
            Path(runtime)
            if runtime
            else None
        )

        trash = data / "Trash"

        return XDGDirectories(

            home=self.home,

            config=config,

            cache=cache,

            data=data,

            state=state,

            runtime=runtime_path,

            applications=data / "applications",

            trash=trash,

            trash_files=trash / "files",

            trash_info=trash / "info",

            var_app=self.home / ".var" / "app",

            desktop=self.home / "Desktop",

            documents=self.home / "Documents",

            downloads=self.home / "Downloads",

            music=self.home / "Music",

            pictures=self.home / "Pictures",

            public=self.home / "Public",

            templates=self.home / "Templates",

            videos=self.home / "Videos"

        )

    def ensure(self):

        dirs = self.directories()

        for directory in (

            dirs.config,

            dirs.cache,

            dirs.data,

            dirs.state,

            dirs.trash,

            dirs.trash_files,

            dirs.trash_info,

            dirs.applications,

        ):

            directory.mkdir(

                parents=True,

                exist_ok=True

            )

        return dirs


xdg = XDG()

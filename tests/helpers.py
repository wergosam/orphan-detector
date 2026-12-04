"""Gemeinsame Hilfen für die Tests: komplett isolierte XDG-Ordner in einem Temp-Verzeichnis."""

from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

XDG_VARS = ("XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME")


class IsolatedHome(unittest.TestCase):
    """
    Jeder Test bekommt ein leeres Home mit eigenen XDG-Ordnern. Es wird nie
    das echte Home berührt (auch Path.home() zeigt auf das Temp-Verzeichnis).
    """

    def setUp(self):

        self.root = Path(tempfile.mkdtemp(prefix="od-test-")).resolve()
        self.home = self.root / "home"
        self.config = self.home / ".config"
        self.cache = self.home / ".cache"
        self.data = self.home / ".local/share"
        self.state = self.home / ".local/state"

        for folder in (self.config, self.cache, self.data, self.state):
            folder.mkdir(parents=True)

        env = {
            "XDG_CONFIG_HOME": str(self.config),
            "XDG_CACHE_HOME": str(self.cache),
            "XDG_DATA_HOME": str(self.data),
            "XDG_STATE_HOME": str(self.state),
        }

        patcher_env = mock.patch.dict(os.environ, env)
        patcher_home = mock.patch.object(Path, "home", return_value=self.home)

        patcher_env.start()
        patcher_home.start()

        self.addCleanup(patcher_env.stop)
        self.addCleanup(patcher_home.stop)
        self.addCleanup(shutil.rmtree, self.root, True)

    def make_file(self, path: Path, content: str = "x") -> Path:

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

        return path

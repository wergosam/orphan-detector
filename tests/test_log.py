import logging
import os
import sys
import threading
import unittest
from unittest import mock

from core import log as log_module
from tests.helpers import IsolatedHome


class LogTest(IsolatedHome):

    def setUp(self):

        super().setUp()

        self._saved_level = log_module._root.level
        self.addCleanup(self._reset)

    def _reset(self):

        for handler in list(log_module._root.handlers):
            if not isinstance(handler, logging.NullHandler):
                log_module._root.removeHandler(handler)
                handler.close()

        log_module._configured = False
        log_module._root.setLevel(self._saved_level)

    def test_logfile_is_created_in_the_state_dir(self):

        path = log_module.setup_logging(force=True)

        log_module.get_logger("core.matcher").info("hallo %s", "welt")

        self.assertEqual(path, self.state / "orphan-detector/orphan-detector.log")
        self.assertIn("hallo welt", path.read_text(encoding="utf-8"))
        self.assertIn("orphan_detector.matcher", path.read_text(encoding="utf-8"))

    def test_info_by_default_debug_when_requested(self):

        path = log_module.setup_logging(force=True)
        log = log_module.get_logger("x")
        log.debug("versteckt")
        log.info("sichtbar")

        text = path.read_text(encoding="utf-8")

        self.assertIn("sichtbar", text)
        self.assertNotIn("versteckt", text)

        self._reset()

        with mock.patch.dict(os.environ, {log_module.DEBUG_ENV: "1"}):
            path = log_module.setup_logging(force=True)

        log_module.get_logger("x").debug("jetzt da")

        self.assertIn("jetzt da", path.read_text(encoding="utf-8"))

    def test_second_call_does_not_add_handlers(self):

        log_module.setup_logging(force=True)
        count = len(log_module._root.handlers)

        log_module.setup_logging()
        log_module.setup_logging()

        self.assertEqual(len(log_module._root.handlers), count)

    def test_unwritable_location_never_raises(self):

        blocker = self.state / "orphan-detector"
        blocker.write_text("ich bin eine Datei, kein Ordner")

        self.assertIsNone(log_module.setup_logging(force=True))

        log_module.get_logger("x").warning("geht trotzdem")      # darf nicht werfen

    def test_logger_names(self):

        self.assertEqual(log_module.get_logger("core.packages").name, "orphan_detector.packages")
        self.assertEqual(log_module.get_logger("ui.gui").name, "orphan_detector.gui")
        self.assertEqual(log_module.get_logger("__main__").name, "orphan_detector")

    def test_unhandled_exceptions_are_logged(self):

        path = log_module.setup_logging(force=True)

        old_hook, old_thread_hook = sys.excepthook, threading.excepthook
        self.addCleanup(setattr, sys, "excepthook", old_hook)
        self.addCleanup(setattr, threading, "excepthook", old_thread_hook)
        self.addCleanup(setattr, log_module, "_hooks_installed", log_module._hooks_installed)

        log_module._hooks_installed = False
        log_module.install_excepthooks()

        try:
            raise ValueError("kaputt-im-hauptthread")
        except ValueError:
            with mock.patch("sys.stderr"):
                sys.excepthook(*sys.exc_info())

        def boom():
            raise RuntimeError("kaputt-im-thread")

        with mock.patch("sys.stderr"):
            thread = threading.Thread(target=boom, name="tester")
            thread.start()
            thread.join()

        text = path.read_text(encoding="utf-8")

        self.assertIn("kaputt-im-hauptthread", text)
        self.assertIn("kaputt-im-thread", text)
        self.assertIn("Traceback", text)


class ConfigWarningTest(IsolatedHome):

    def test_broken_config_is_logged_and_defaults_used(self):

        from core.config import ConfigLoader

        broken = self.config / "broken.toml"
        broken.write_text("das ist [ kein toml")

        with self.assertLogs("orphan_detector.config", level="WARNING") as captured:
            config = ConfigLoader().load(broken)

        self.assertFalse(config.whitelist)
        self.assertIn("nicht lesbar", captured.output[0])
        self.assertEqual(broken.read_text(), "das ist [ kein toml", "die Datei darf nicht überschrieben werden")


class PackagesLoggingTest(IsolatedHome):

    def test_missing_tool_is_debug_but_failing_tool_is_warning(self):

        from core import packages

        with self.assertNoLogs("orphan_detector.packages", level="INFO"):
            self.assertEqual(packages.run(["gibt-es-garantiert-nicht-xyz"]), [])

        with self.assertLogs("orphan_detector.packages", level="WARNING"):
            self.assertEqual(packages.run(["false"]), [])

    def test_missing_tool_is_debug_even_with_an_unreadable_path_entry(self):
        """Bei einem nicht lesbaren PATH-Eintrag meldet subprocess PermissionError statt FileNotFoundError."""

        from core import packages

        with mock.patch("core.packages.subprocess.run", side_effect=PermissionError("denied")), \
                mock.patch("core.packages.shutil.which", return_value=None):
            with self.assertNoLogs("orphan_detector.packages", level="INFO"):
                self.assertEqual(packages.run(["flatpak", "list"]), [])

        # existiert das Programm, ist PermissionError dagegen ein echtes Problem
        with mock.patch("core.packages.subprocess.run", side_effect=PermissionError("denied")), \
                mock.patch("core.packages.shutil.which", return_value="/usr/bin/flatpak"):
            with self.assertLogs("orphan_detector.packages", level="WARNING"):
                self.assertEqual(packages.run(["flatpak", "list"]), [])


if __name__ == "__main__":
    unittest.main()

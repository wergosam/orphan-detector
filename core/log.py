"""
core/log.py

Protokoll (Log) von orphan-detector.

Bisher wurden viele Fehler stillschweigend verschluckt (z. B. ein nicht
lesbares Verzeichnis, ein fehlgeschlagener pacman-Aufruf oder eine
kaputte config.toml). Dieses Modul sammelt solche Ereignisse in einer
Logdatei, damit sich Probleme wie "Programm startet nicht" oder "Scan
findet nichts" nachträglich nachvollziehen lassen.

    Logdatei:  ~/.local/state/orphan-detector/orphan-detector.log
               (bzw. $XDG_STATE_HOME/orphan-detector/...)
    Rotation:  512 KB pro Datei, 3 Sicherungen (.log.1 ... .log.3)
    Stufe:     INFO; mit  ORPHAN_DETECTOR_DEBUG=1  oder  --debug  DEBUG
               (zusätzlich Ausgabe auf der Konsole)

Benutzung in jedem Modul:

    from core.log import get_logger
    log = get_logger(__name__)
    log.warning("pacman -Qq fehlgeschlagen: %s", exc)

Das Logging darf das Programm nie stören: Lässt sich die Logdatei nicht
anlegen (z. B. Verzeichnis nicht beschreibbar), wird still auf die Konsole
bzw. gar nicht protokolliert, aber nie eine Ausnahme ausgelöst.
"""

from __future__ import annotations

import logging
import logging.handlers
import os
import sys
import threading
from pathlib import Path
from typing import Optional

from core.xdg import xdg

ROOT_NAME = "orphan_detector"
LOG_FILENAME = "orphan-detector.log"
MAX_BYTES = 512 * 1024
BACKUP_COUNT = 3
DEBUG_ENV = "ORPHAN_DETECTOR_DEBUG"

_FORMAT = "%(asctime)s %(levelname)-8s %(name)s: %(message)s"

_root = logging.getLogger(ROOT_NAME)
# ohne konfigurierte Handler (Tests, Benutzung als Bibliothek) bleibt alles still
_root.addHandler(logging.NullHandler())

_configured = False
_hooks_installed = False
_lock = threading.Lock()


def log_dir() -> Path:
    """Ordner der Logdatei (folgt $XDG_STATE_HOME)."""

    return xdg.directories().state / "orphan-detector"


def log_path() -> Path:

    return log_dir() / LOG_FILENAME


def get_logger(name: str = "") -> logging.Logger:
    """Logger unterhalb von "orphan_detector" ("core.matcher" -> "orphan_detector.matcher")."""

    short = name.removeprefix("core.").removeprefix("ui.") if name else ""

    if short in ("", "__main__", "orphan_detector"):
        return _root

    return _root.getChild(short)


def _debug_requested(debug: Optional[bool]) -> bool:

    if debug is not None:
        return debug

    return os.environ.get(DEBUG_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def setup_logging(debug: Optional[bool] = None, *, force: bool = False) -> Optional[Path]:
    """
    Richtet Datei-Logging ein (einmalig; weitere Aufrufe ändern nichts,
    außer force=True). Gibt den Pfad der Logdatei zurück oder None, wenn
    keine Datei angelegt werden konnte.
    """

    global _configured

    with _lock:

        if _configured and not force:
            return _current_file()

        for handler in list(_root.handlers):
            if not isinstance(handler, logging.NullHandler):
                _root.removeHandler(handler)
                handler.close()

        want_debug = _debug_requested(debug)

        _root.setLevel(logging.DEBUG if want_debug else logging.INFO)
        _root.propagate = False

        formatter = logging.Formatter(_FORMAT)
        path: Optional[Path] = None

        try:
            directory = log_dir()
            directory.mkdir(parents=True, exist_ok=True)

            file_handler = logging.handlers.RotatingFileHandler(
                directory / LOG_FILENAME,
                maxBytes=MAX_BYTES,
                backupCount=BACKUP_COUNT,
                encoding="utf-8",
            )
            file_handler.setFormatter(formatter)
            _root.addHandler(file_handler)
            path = directory / LOG_FILENAME

        except OSError as exc:
            # Logdatei nicht möglich -> Warnungen wenigstens auf die Konsole
            console = logging.StreamHandler(sys.stderr)
            console.setFormatter(formatter)
            console.setLevel(logging.WARNING)
            _root.addHandler(console)
            _root.warning("Logdatei konnte nicht angelegt werden: %s", exc)

        if want_debug:
            console = logging.StreamHandler(sys.stderr)
            console.setFormatter(formatter)
            _root.addHandler(console)

        _configured = True

        return path


def _current_file() -> Optional[Path]:

    for handler in _root.handlers:
        if isinstance(handler, logging.handlers.RotatingFileHandler):
            return Path(handler.baseFilename)

    return None


def install_excepthooks() -> None:
    """
    Schreibt nicht abgefangene Ausnahmen (auch aus Threads) ins Log, bevor
    das Programm sie wie gewohnt meldet. Mit PyQt6 verhindert ein gesetzter
    sys.excepthook außerdem, dass ein Fehler in einem Slot das ganze
    Programm abbricht.
    """

    global _hooks_installed

    if _hooks_installed:
        return

    previous_hook = sys.excepthook
    previous_thread_hook = threading.excepthook

    def hook(exc_type, exc, tb):

        if not issubclass(exc_type, KeyboardInterrupt):
            _root.critical("Nicht abgefangene Ausnahme", exc_info=(exc_type, exc, tb))

        previous_hook(exc_type, exc, tb)

    def thread_hook(args):

        _root.critical(
            "Nicht abgefangene Ausnahme im Thread %s",
            getattr(args.thread, "name", "?"),
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
        )

        previous_thread_hook(args)

    sys.excepthook = hook
    threading.excepthook = thread_hook

    _hooks_installed = True

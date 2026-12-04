"""
core/config.py

Central configuration system for orphan-detector.

The program was formerly called "orphan-cleaner" and kept its settings in
~/.config/orphan-cleaner/. On first start the old file is COPIED to the new
location (the old folder is left untouched), so the whitelist and all other
settings survive the rename.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import json
import os
import shutil
import tempfile
try:
    import tomllib
except ModuleNotFoundError:          # Python 3.10: Paket "tomli" (python3-tomli) liefert dasselbe
    import tomli as tomllib
from core.log import get_logger

log = get_logger(__name__)


DEFAULT_CONFIG_PATH = Path.home() / ".config/orphan-detector/config.toml"

# settings location of the previous name
LEGACY_CONFIG_PATH = Path.home() / ".config/orphan-cleaner/config.toml"


def migrate_legacy_config(
    new_path: Path | None = None,
    legacy_path: Path | None = None,
) -> bool:
    """
    Copies the settings of the old name to the new location, but only if
    there is nothing at the new location yet. Returns True if a copy was
    made. Never deletes or modifies the old file; failures are ignored
    (the program then simply starts with default settings).
    """

    new_path = new_path or DEFAULT_CONFIG_PATH
    legacy_path = legacy_path or LEGACY_CONFIG_PATH

    if new_path.exists() or not legacy_path.exists():
        return False

    try:
        new_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(legacy_path, new_path)
    except OSError:
        return False

    return True


@dataclass(slots=True)
class Config:

    # safety
    dry_run: bool = True
    confirm_delete: bool = True

    # behavior
    # score_hint is now an "orphan confidence" from 0 (definitely still
    # installed - never reached here anyway, those are filtered out
    # entirely by Matcher.match_all()) to 100 (nothing on the system
    # references this name at all). min_delete_score is therefore a
    # confidence threshold: only items at or above it are considered
    # safe to show/delete by default. 80 means "hide anything where
    # there's even a fairly strong fuzzy-name coincidence with an
    # installed package", erring on the side of caution.
    max_delete_score: int = 100
    min_delete_score: int = 80

    # Anzeige-/Löschstufe beim Programmstart: "confirmed" (nur belegte
    # Überreste), "likely" (belegte + wahrscheinliche) oder "all".
    # Ersetzt den früheren Score-Regler; min_/max_delete_score bleiben
    # nur aus Kompatibilität zu alten Konfigurationsdateien erhalten.
    default_view: str = "likely"

    # Sprache der Benutzeroberfläche: de, en, fr, it, es oder pt_BR
    language: str = "de"

    # zusätzliche Ordner, in denen AppImage-Dateien liegen (zu den
    # Standardordnern wie ~/Applications, ~/AppImages, ~/.local/bin ...)
    appimage_dirs: list[str] = field(default_factory=list)

    # protection lists
    whitelist: set[str] = field(default_factory=set)
    blacklist: set[str] = field(default_factory=set)

    # Nicht gespeichert: Wenn die Konfigurationsdatei existiert, aber nicht
    # gelesen werden konnte, steht hier der Grund. Dann sind die Standardwerte
    # aktiv - und damit eine LEERE Whitelist. Deshalb sperrt die Oberfläche
    # das Löschen (siehe locked), und save() überschreibt die defekte Datei nicht.
    load_error: str = ""

    # Pfad der automatisch angelegten Kopie der defekten Datei (leer = keine)
    broken_backup: str = ""

    @property
    def locked(self) -> bool:
        """True, wenn die Konfiguration beschädigt war: Löschen ist dann gesperrt."""

        return bool(self.load_error)


def _string_list(data: dict, key: str) -> list[str]:
    """Liest eine Liste von Texten; ein falscher Typ ist ein Fehler (kein stilles set("abc"))."""

    value = data.get(key, [])

    if not isinstance(value, list):
        raise ValueError(f"{key} muss eine Liste sein")

    return [v for v in value if isinstance(v, str)]


class ConfigLoader:

    def load(self, path: Path | None = None) -> Config:

        if path is None:
            migrate_legacy_config()

        path = path or DEFAULT_CONFIG_PATH

        if not path.exists():
            return Config()

        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
            return self._from_data(data)

        except Exception as exc:
            # Achtung: mit Standardwerten ist auch die Whitelist leer. Deshalb:
            # Kopie der Datei sichern, laut protokollieren und die Oberfläche
            # das Löschen sperren lassen (Config.locked). Die defekte Datei
            # selbst bleibt unverändert liegen.
            backup = self._backup_broken(path)

            log.warning(
                "Konfiguration %s nicht lesbar, Standardwerte aktiv, Löschen gesperrt: %s (Sicherung: %s)",
                path, exc, backup,
            )

            return Config(load_error=str(exc) or exc.__class__.__name__, broken_backup=str(backup or ""))

    @staticmethod
    def _from_data(data: dict) -> Config:

        min_delete_score = data.get("min_delete_score", 80)
        max_delete_score = data.get("max_delete_score", 100)

        # migration: configs saved before the scoring rescale could
        # have values like min_delete_score=120 on the old, unbounded
        # scale - on the new 0-100 scale that would silently block
        # every deletion, so reset out-of-range values back to defaults
        if not (0 <= min_delete_score <= 100):
            min_delete_score = 80

        if not (0 <= max_delete_score <= 100):
            max_delete_score = 100

        return Config(
            dry_run=data.get("dry_run", True),
            confirm_delete=data.get("confirm_delete", True),
            max_delete_score=max_delete_score,
            min_delete_score=min_delete_score,
            default_view=(
                data.get("default_view")
                if data.get("default_view") in ("confirmed", "likely", "all")
                else "likely"
            ),
            language=(
                data.get("language")
                if data.get("language") in ("de", "en", "fr", "it", "es", "pt_BR")
                else "de"
            ),
            appimage_dirs=[d for d in _string_list(data, "appimage_dirs") if d.strip()],
            whitelist=set(_string_list(data, "whitelist")),
            blacklist=set(_string_list(data, "blacklist")),
        )

    @staticmethod
    def _backup_broken(path: Path) -> Path | None:
        """
        Kopiert die defekte Datei neben das Original (config.toml.defekt-<Zeit>).
        Gibt es schon eine Kopie mit gleichem Inhalt, wird sie wiederverwendet,
        damit nicht bei jedem Start eine neue entsteht.
        """

        try:
            content = path.read_bytes()

            for existing in sorted(path.parent.glob(path.name + ".defekt-*")):
                try:
                    if existing.read_bytes() == content:
                        return existing
                except OSError:
                    continue

            stamp = f"{datetime.now():%Y%m%d-%H%M%S}"
            backup = path.with_name(f"{path.name}.defekt-{stamp}")
            counter = 1

            # nie eine vorhandene Sicherung überschreiben (auch nicht innerhalb derselben Sekunde)
            while backup.exists():
                counter += 1
                backup = path.with_name(f"{path.name}.defekt-{stamp}-{counter}")

            backup.write_bytes(content)

            return backup

        except OSError as exc:
            log.warning("Sicherung der defekten Konfiguration nicht möglich: %s", exc)
            return None

    def save(self, config: Config, path: Path | None = None) -> bool:
        """
        Writes the config back to disk as TOML. Returns False (and writes
        nothing) while config.load_error is set: the file on disk is then
        the user's broken original, and overwriting it with the empty
        defaults would silently destroy the whitelist. To start fresh on
        purpose, clear load_error first (the GUI does that after asking).

        Hand-rolled instead of using a TOML writer library (tomllib
        is read-only), but the format is simple enough that this is
        safe: only bools, ints, and string lists are ever written.
        Strings are written JSON-escaped (valid TOML basic strings), so
        names containing quotes or backslashes cannot corrupt the file.
        The file is replaced atomically - a crash never leaves a half-written
        config behind.
        """

        if config.load_error:
            log.warning("Konfiguration wird nicht gespeichert (Datei war beschädigt): %s", config.load_error)
            return False

        path = path or DEFAULT_CONFIG_PATH

        path.parent.mkdir(parents=True, exist_ok=True)

        def quoted(value) -> str:
            return json.dumps(str(value), ensure_ascii=False)

        def toml_list(values):
            return "[" + ", ".join(quoted(v) for v in sorted(values)) + "]"

        lines = [
            f"dry_run = {str(config.dry_run).lower()}",
            f"confirm_delete = {str(config.confirm_delete).lower()}",
            f"max_delete_score = {config.max_delete_score}",
            f"min_delete_score = {config.min_delete_score}",
            f"default_view = {quoted(config.default_view)}",
            f"language = {quoted(config.language)}",
            "appimage_dirs = [" + ", ".join(quoted(d) for d in config.appimage_dirs) + "]",
            f"whitelist = {toml_list(config.whitelist)}",
            f"blacklist = {toml_list(config.blacklist)}",
        ]

        text = "\n".join(lines) + "\n"

        handle, temp_name = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")

        try:
            with os.fdopen(handle, "w", encoding="utf-8") as out:
                out.write(text)

            os.replace(temp_name, path)

        except BaseException:
            try:
                os.unlink(temp_name)
            except OSError:
                pass
            raise

        return True

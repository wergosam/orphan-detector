from pathlib import Path
import os
import unittest

from core.config import Config, ConfigLoader
from tests.helpers import IsolatedHome


class ConfigTest(IsolatedHome):

    def setUp(self):

        super().setUp()

        self.path = self.config / "orphan-detector/config.toml"
        self.path.parent.mkdir(parents=True)

    def backups(self):

        return sorted(self.path.parent.glob("config.toml.defekt-*"))

    # --- normaler Betrieb ---

    def test_missing_file_gives_defaults_and_is_not_locked(self):

        config = ConfigLoader().load(self.path)

        self.assertFalse(config.locked)
        self.assertEqual(config.whitelist, set())
        self.assertEqual(self.backups(), [])

    def test_roundtrip_with_special_characters(self):

        original = Config(
            whitelist={'mit "Anführungszeichen"', "back\\slash", "äöü ß", "mit leerzeichen"},
            blacklist={"x"},
            appimage_dirs=['/opt/My "Apps"', "/zweiter"],
            language="fr",
            default_view="all",
        )

        self.assertTrue(ConfigLoader().save(original, self.path))

        loaded = ConfigLoader().load(self.path)

        self.assertFalse(loaded.locked)
        self.assertEqual(loaded.whitelist, original.whitelist)
        self.assertEqual(loaded.blacklist, original.blacklist)
        self.assertEqual(loaded.appimage_dirs, original.appimage_dirs)      # Reihenfolge bleibt
        self.assertEqual((loaded.language, loaded.default_view), ("fr", "all"))

    def test_save_leaves_no_temp_files_behind(self):

        ConfigLoader().save(Config(), self.path)
        ConfigLoader().save(Config(), self.path)

        self.assertEqual([p.name for p in self.path.parent.iterdir()], ["config.toml"])

    def test_out_of_range_scores_are_reset_but_not_locked(self):

        self.path.write_text("min_delete_score = 120\nmax_delete_score = -5\n")

        config = ConfigLoader().load(self.path)

        self.assertFalse(config.locked)
        self.assertEqual((config.min_delete_score, config.max_delete_score), (80, 100))

    # --- beschädigte Datei ---

    def test_broken_toml_locks_and_creates_backup(self):

        self.path.write_text('whitelist = ["wichtig"\n')          # Klammer fehlt

        config = ConfigLoader().load(self.path)

        self.assertTrue(config.locked)
        self.assertTrue(config.load_error)
        self.assertEqual(config.whitelist, set())
        self.assertEqual(len(self.backups()), 1)
        self.assertEqual(config.broken_backup, str(self.backups()[0]))
        self.assertEqual(self.backups()[0].read_text(), 'whitelist = ["wichtig"\n')
        self.assertEqual(self.path.read_text(), 'whitelist = ["wichtig"\n', "Original bleibt unverändert")

    def test_repeated_loads_reuse_the_same_backup(self):

        self.path.write_text("kaputt = [")

        for _ in range(3):
            ConfigLoader().load(self.path)

        self.assertEqual(len(self.backups()), 1)

    def test_changed_broken_content_gets_its_own_backup(self):

        self.path.write_text("kaputt = [")
        ConfigLoader().load(self.path)

        self.path.write_text("anders kaputt = [")
        ConfigLoader().load(self.path)

        self.assertEqual(len(self.backups()), 2)

    def test_wrong_type_for_whitelist_is_treated_as_broken(self):
        """whitelist = "abc" würde sonst still zu {"a","b","c"}."""

        self.path.write_text('whitelist = "abc"\n')

        config = ConfigLoader().load(self.path)

        self.assertTrue(config.locked)
        self.assertIn("whitelist", config.load_error)
        self.assertEqual(config.whitelist, set())

    def test_invalid_utf8_is_treated_as_broken(self):

        self.path.write_bytes(b'whitelist = ["\xff\xfe"]\n')

        self.assertTrue(ConfigLoader().load(self.path).locked)

    def test_save_refuses_to_overwrite_a_broken_file(self):

        self.path.write_text('whitelist = ["wichtig"\n')
        config = ConfigLoader().load(self.path)

        config.language = "en"

        self.assertFalse(ConfigLoader().save(config, self.path))
        self.assertEqual(self.path.read_text(), 'whitelist = ["wichtig"\n')

    def test_starting_fresh_on_purpose_keeps_the_backup(self):

        self.path.write_text('whitelist = ["wichtig"\n')
        config = ConfigLoader().load(self.path)
        backup = config.broken_backup

        config.load_error = ""                      # das tut die GUI nach der Rückfrage
        config.broken_backup = ""

        self.assertTrue(ConfigLoader().save(config, self.path))
        self.assertFalse(ConfigLoader().load(self.path).locked)
        self.assertEqual(Path(backup).read_text(), 'whitelist = ["wichtig"\n')

    def test_unwritable_directory_still_locks_without_backup(self):

        if os.geteuid() == 0:
            self.skipTest("root kann überall schreiben")

        self.path.write_text("kaputt = [")
        self.path.parent.chmod(0o500)

        try:
            config = ConfigLoader().load(self.path)
        finally:
            self.path.parent.chmod(0o755)

        self.assertTrue(config.locked)
        self.assertEqual(config.broken_backup, "")


if __name__ == "__main__":
    unittest.main()

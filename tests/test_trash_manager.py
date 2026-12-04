import os
import unittest
from pathlib import Path
from unittest import mock

from core.trash_manager import (
    ProtectedPath,
    TargetAlreadyExists,
    TrashError,
    TrashItemNotFound,
    TrashManager,
)
from tests.helpers import IsolatedHome


class TrashManagerTest(IsolatedHome):

    def setUp(self):

        super().setUp()

        self.tm = TrashManager()
        self.work = self.home / "work"
        self.work.mkdir()

    def info_files(self):

        return sorted((self.data / "Trash/info").glob("*.trashinfo"))

    def test_move_and_restore_roundtrip(self):

        folder = self.work / "app"
        self.make_file(folder / "a.txt", "hello")

        target = self.tm.move_to_trash(folder)

        self.assertFalse(folder.exists())
        self.assertEqual((target / "a.txt").read_text(), "hello")

        entry = self.tm.list_trash()[0]

        self.assertEqual(entry["original"], folder)
        self.assertEqual(entry["name"], "app")
        self.assertRegex(entry["deleted"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$")

        self.tm.restore(entry)

        self.assertEqual((folder / "a.txt").read_text(), "hello")
        self.assertEqual(self.tm.list_trash(), [])
        self.assertEqual(self.info_files(), [])

    def test_same_name_twice_gets_unique_names_and_keeps_both(self):

        first = self.make_file(self.work / "a.txt", "1")
        self.tm.move_to_trash(first)
        self.make_file(self.work / "a.txt", "2")
        self.tm.move_to_trash(self.work / "a.txt")

        names = [e["name"] for e in self.tm.list_trash()]

        self.assertEqual(names, ["a.txt", "a_1.txt"])

        contents = sorted(e["trashed"].read_text() for e in self.tm.list_trash())

        self.assertEqual(contents, ["1", "2"])

    def test_existing_info_file_is_never_overwritten(self):

        # belegt den Namen "a.txt" nur über die Info-Datei (Datei selbst fehlt)
        (self.data / "Trash/info/a.txt.trashinfo").write_text("[Trash Info]\nPath=/old\n")
        self.make_file(self.work / "a.txt")

        self.tm.move_to_trash(self.work / "a.txt")

        self.assertEqual((self.data / "Trash/info/a.txt.trashinfo").read_text(), "[Trash Info]\nPath=/old\n")
        self.assertTrue((self.data / "Trash/files/a_1.txt").exists())

    def test_symlink_is_trashed_as_link_not_its_target(self):

        real = self.work / "real"
        self.make_file(real / "keep.txt")
        link = self.work / "link"
        link.symlink_to(real)

        self.tm.move_to_trash(link)

        self.assertFalse(os.path.lexists(link))
        self.assertTrue((real / "keep.txt").exists(), "das Ziel des Links darf nicht gelöscht werden")

        entry = self.tm.list_trash()[0]

        self.assertEqual(entry["original"], link)
        self.assertTrue(entry["trashed"].is_symlink())

    def test_broken_symlink_can_be_trashed(self):

        link = self.work / "dangling"
        link.symlink_to(self.work / "does-not-exist")

        self.tm.move_to_trash(link)

        self.assertFalse(os.path.lexists(link))

    def test_missing_path_raises(self):

        with self.assertRaises(FileNotFoundError):
            self.tm.move_to_trash(self.work / "nope")

        self.assertEqual(self.info_files(), [])

    def test_protected_paths_are_refused(self):

        for path in (self.home, self.config, self.cache, self.data, self.state, Path("/")):
            with self.assertRaises(ProtectedPath, msg=str(path)):
                self.tm.move_to_trash(path)

        self.assertTrue(self.config.exists())

    def test_things_inside_the_trash_are_refused(self):

        target = self.tm.move_to_trash(self.make_file(self.work / "x"))

        with self.assertRaises(ProtectedPath):
            self.tm.move_to_trash(target)

    def test_failed_move_leaves_no_phantom_entry(self):

        self.make_file(self.work / "x")

        with mock.patch("core.trash_manager.shutil.move", side_effect=PermissionError("denied")):
            with self.assertRaises(PermissionError):
                self.tm.move_to_trash(self.work / "x")

        self.assertEqual(self.info_files(), [])
        self.assertTrue((self.work / "x").exists())

    def test_restore_refuses_to_overwrite(self):

        self.tm.move_to_trash(self.make_file(self.work / "x", "old"))
        self.make_file(self.work / "x", "new")

        with self.assertRaises(TargetAlreadyExists):
            self.tm.restore(self.tm.list_trash()[0])

        self.assertEqual((self.work / "x").read_text(), "new")
        self.assertEqual(len(self.tm.list_trash()), 1)

    def test_restore_when_trashed_file_vanished(self):

        self.tm.move_to_trash(self.make_file(self.work / "x"))
        entry = self.tm.list_trash()[0]
        entry["trashed"].unlink()

        with self.assertRaises(TrashItemNotFound):
            self.tm.restore(entry)

    def test_restore_creates_missing_parent_folders(self):

        self.tm.move_to_trash(self.make_file(self.work / "deep/er/x"))
        (self.work / "deep/er").rmdir()
        (self.work / "deep").rmdir()

        self.tm.restore(self.tm.list_trash()[0])

        self.assertTrue((self.work / "deep/er/x").exists())

    def test_restore_rejects_relative_or_empty_original(self):

        self.tm.move_to_trash(self.make_file(self.work / "x"))
        info = self.info_files()[0]
        info.write_text("[Trash Info]\nPath=\nDeletionDate=2026-01-01T00:00:00\n")

        with self.assertRaises(TrashError):
            self.tm.restore(self.tm.list_trash()[0])

    def test_special_characters_and_invalid_utf8_names(self):

        names = ["mit leerzeichen & umlaut äöü", "prozent%20zeichen", os.fsdecode(b"bad-\xff-name")]

        for name in names:
            self.make_file(self.work / name, "x")
            self.tm.move_to_trash(self.work / name)

        originals = sorted(str(e["original"]) for e in self.tm.list_trash())

        self.assertEqual(originals, sorted(str(self.work / n) for n in names))

        for entry in self.tm.list_trash():
            self.tm.restore(entry)

        for name in names:
            self.assertTrue(os.path.lexists(self.work / name), name)

    def test_unreadable_info_file_does_not_break_the_listing(self):

        self.tm.move_to_trash(self.make_file(self.work / "good"))
        self.info_files()[0].parent.joinpath("broken.trashinfo").mkdir()   # Verzeichnis statt Datei

        names = [e["name"] for e in self.tm.list_trash()]

        self.assertEqual(names, ["good"])

    def test_delete_forever_and_empty_trash(self):

        self.tm.move_to_trash(self.make_file(self.work / "a/f"))
        self.tm.move_to_trash(self.make_file(self.work / "b"))

        self.tm.delete_forever(self.tm.list_trash()[0])

        self.assertEqual(len(self.tm.list_trash()), 1)

        self.assertEqual(self.tm.empty_trash(), [])
        self.assertEqual(self.tm.list_trash(), [])
        self.assertEqual(list((self.data / "Trash/files").iterdir()), [])

    def test_delete_forever_does_not_follow_symlinks(self):

        real = self.work / "real"
        self.make_file(real / "keep.txt")
        (self.work / "link").symlink_to(real)

        self.tm.move_to_trash(self.work / "link")
        self.tm.empty_trash()

        self.assertTrue((real / "keep.txt").exists())

    def test_size(self):

        self.assertEqual(self.tm.size(), 0)

        self.tm.move_to_trash(self.make_file(self.work / "x", "12345"))

        self.assertEqual(self.tm.size(), 5)


class CompatibilityLayerTest(IsolatedHome):
    """trash.py und restore.py laufen nur noch über den TrashManager."""

    def test_old_modules_use_the_same_trash(self):

        import restore
        import trash

        victim = self.make_file(self.home / "victim", "v")

        trash.move(victim)

        self.assertEqual([i.name for i in trash.list_items()], ["victim.trashinfo"])

        item = restore.list_items()[0]

        self.assertEqual(item["trashinfo"], item["info"])
        self.assertEqual(item["original"], victim)

        restore.restore("victim")

        self.assertEqual(victim.read_text(), "v")
        self.assertEqual(restore.list_items(), [])

    def test_old_error_names_still_exist(self):

        import restore

        self.assertTrue(issubclass(restore.TrashItemNotFound, restore.RestoreError))
        self.assertTrue(issubclass(restore.TargetAlreadyExists, restore.RestoreError))

        with self.assertRaises(restore.TrashItemNotFound):
            restore.find("gibt-es-nicht")


if __name__ == "__main__":
    unittest.main()

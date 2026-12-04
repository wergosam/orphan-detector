"""Hält Paketierung (PKGBUILD, Menüeintrag, Icons) und Programmversion zusammen."""

import configparser
import re
import unittest
from pathlib import Path

from core.version import __version__

ROOT = Path(__file__).resolve().parent.parent
SIZES = (16, 24, 32, 48, 64, 128, 256, 512)


def pkgbuild_value(name):

    text = (ROOT / "packaging/arch/PKGBUILD").read_text(encoding="utf-8")
    match = re.search(rf"^{name}=(.+?)\s*(?:#.*)?$", text, re.M)

    return match.group(1).strip("'\"") if match else None


class IconTest(unittest.TestCase):

    def test_svg_and_all_png_sizes_exist(self):

        self.assertTrue((ROOT / "data/icons/orphan-detector.svg").is_file())

        for size in SIZES:
            self.assertTrue(
                (ROOT / f"data/icons/hicolor/{size}x{size}/apps/orphan-detector.png").is_file(), size
            )

    def test_png_sizes_are_correct_and_transparent_at_the_corners(self):

        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow nicht installiert")

        for size in SIZES:
            image = Image.open(ROOT / f"data/icons/hicolor/{size}x{size}/apps/orphan-detector.png").convert("RGBA")

            self.assertEqual(image.size, (size, size))
            self.assertLess(image.getpixel((0, 0))[3], 40, f"{size}: Ecke muss (fast) durchsichtig sein")
            self.assertEqual(image.getpixel((size // 2, size // 2))[3], 255, f"{size}: Mitte muss deckend sein")


class DesktopEntryTest(unittest.TestCase):

    def setUp(self):

        parser = configparser.RawConfigParser()
        parser.optionxform = str
        parser.read(ROOT / "data/orphan-detector.desktop", encoding="utf-8")

        self.entry = parser["Desktop Entry"]

    def test_required_keys(self):

        self.assertEqual(self.entry["Type"], "Application")
        self.assertEqual(self.entry["Exec"], "orphan-detector")
        self.assertEqual(self.entry["Icon"], "orphan-detector")
        self.assertEqual(self.entry["Terminal"], "false")

    def test_lists_end_with_a_semicolon(self):

        for key in ("Categories", "Keywords"):
            self.assertTrue(self.entry[key].endswith(";"), key)

    def test_translated_in_all_languages(self):

        for lang in ("de", "fr", "it", "es", "pt_BR"):
            for key in ("GenericName", "Comment", "Keywords"):
                self.assertTrue(self.entry.get(f"{key}[{lang}]"), f"{key}[{lang}]")

    def test_exec_command_matches_the_launcher_script(self):

        launcher = (ROOT / "data/orphan-detector").read_text(encoding="utf-8")

        self.assertTrue(launcher.startswith("#!/bin/sh"))
        self.assertIn("/usr/lib/orphan-detector/orphan_detector.py", launcher)

    def test_icon_name_matches_the_gui(self):

        self.assertIn('APP_ID = "orphan-detector"', (ROOT / "ui/gui.py").read_text(encoding="utf-8"))


class PkgbuildTest(unittest.TestCase):

    def test_version_matches_the_program(self):

        self.assertEqual(pkgbuild_value("pkgver"), __version__)

    def test_srcinfo_matches_the_pkgbuild(self):

        srcinfo = (ROOT / "packaging/arch/.SRCINFO").read_text(encoding="utf-8")

        self.assertIn(f"\tpkgver = {__version__}\n", srcinfo)
        self.assertIn(f"orphan-detector-{__version__}.tar.gz", srcinfo)
        self.assertIn("pkgname = orphan-detector", srcinfo)

        for dependency in ("python", "python-pyqt6", "hicolor-icon-theme"):
            self.assertIn(f"\tdepends = {dependency}\n", srcinfo)

    def test_every_installed_source_file_exists(self):

        text = (ROOT / "packaging/arch/PKGBUILD").read_text(encoding="utf-8")

        installed = re.findall(r"install -Dm\d+ (data/[\w./$-]+|README\.md)", text)

        self.assertGreaterEqual(len(installed), 3)

        for path in installed:
            if "$" in path:        # Schleife über die Icon-Größen: gesondert geprüft
                continue
            self.assertTrue((ROOT / path).is_file(), path)

    def test_copied_directories_exist(self):

        for name in ("core", "ui", "tests"):
            self.assertTrue((ROOT / name).is_dir(), name)

        for name in ("orphan_detector.py", "trash.py", "restore.py", "README.md"):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_placeholders_are_still_marked(self):
        """Erinnerung: vor der Veröffentlichung müssen die TODO-Werte ersetzt werden."""

        text = (ROOT / "packaging/arch/PKGBUILD").read_text(encoding="utf-8")

        if "GITHUB_USER" in text or "license=('TODO')" in text:
            self.assertIn("TODO", text)


if __name__ == "__main__":
    unittest.main()

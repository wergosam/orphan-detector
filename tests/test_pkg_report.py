"""Tests für core/pkg_report.py und eine Qt-freie Prüfung von ui/pkg_dialog.py."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from core import i18n, pkg_orphans as po, pkg_report as rep

ROOT = Path(__file__).resolve().parent.parent


def sample_scan():

    return po.OrphanScan(packages=[
        po.PackageInfo(name="safe1", version="1-1", size=1024 ** 2, tier=po.TIER_SAFE),
        po.PackageInfo(name="opt1", version="2-1", size=2 * 1024 ** 2, tier=po.TIER_OPTIONAL,
                       optional_for=["openmpi"]),
        po.PackageInfo(name="aur1", version="3-1", size=1024, tier=po.TIER_SAFE, foreign=True),
    ])


class ReportTextTest(unittest.TestCase):

    def tearDown(self):

        i18n.set_language("de")

    def test_detail_shows_users_and_escapes_html(self):

        info = po.PackageInfo(name="<b>x</b>", version="1", tier=po.TIER_OPTIONAL, optional_for=["openmpi"])
        text = rep.detail_html(info)

        self.assertIn("openmpi", text)
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", text)
        self.assertNotIn("<b>x</b>", text)
        self.assertIn("Nur optional benötigt", text)

    def test_detail_mentions_foreign_package(self):

        self.assertIn("Fremdpaket", rep.detail_html(po.PackageInfo(name="a", foreign=True)))
        self.assertNotIn("keinem Repository", rep.detail_html(po.PackageInfo(name="a")))

    def test_confirm_lists_selection_extras_and_warnings(self):

        scan = sample_scan()
        extra = po.PackageInfo(name="extra1", version="9-1", size=1024 ** 2, optional_for=["tool"])
        report = po.CascadeReport(
            selected=["safe1", "opt1"], extras=[extra],
            warnings=["optional:opt1", "optional:extra1"], total_size=4 * 1024 ** 2,
        )

        text = rep.confirm_html(report, scan)

        self.assertIn("Es werden 3 Pakete entfernt", text)
        self.assertIn("safe1", text)
        self.assertIn("extra1", text)
        self.assertIn("openmpi", text)
        self.assertIn("Bitte beachten", text)

    def test_confirm_notes_missing_simulation(self):

        report = po.CascadeReport(selected=["safe1"], extras=[], warnings=[], total_size=0, unknown=True)

        self.assertIn("Simulation war nicht möglich", rep.confirm_html(report, sample_scan(), "root needed"))

    def test_blocked_text_only_lists_blocking_reasons(self):

        report = po.CascadeReport(
            selected=["safe1"], extras=[po.PackageInfo(name="mine", reason="explicit")],
            warnings=["explicit:mine", "optional:opt1"], total_size=0,
        )

        text = rep.blocked_text(report, sample_scan())

        self.assertIn("mine", text)
        self.assertNotIn("opt1", text)

    def test_texts_follow_the_language(self):

        i18n.set_language("en")

        self.assertEqual(rep.tier_label(po.PackageInfo(name="a")), "Safely orphaned")
        self.assertEqual(rep.origin_label(po.PackageInfo(name="a", foreign=True)), "Foreign package (AUR)")


class DialogStaticTest(unittest.TestCase):
    """PyQt6 ist nicht überall installiert: hier wird nur geprüft, dass der Dialog nichts Unbekanntes aufruft."""

    def setUp(self):

        self.tree = ast.parse((ROOT / "ui/pkg_dialog.py").read_text(encoding="utf-8"))

    def test_every_po_attribute_exists(self):

        used = {
            node.attr for node in ast.walk(self.tree)
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "po"
        }

        self.assertTrue(used)
        self.assertEqual([name for name in sorted(used) if not hasattr(po, name)], [])

    def test_imported_report_names_exist(self):

        for node in ast.walk(self.tree):
            if isinstance(node, ast.ImportFrom) and node.module == "core.pkg_report":
                for alias in node.names:
                    self.assertTrue(hasattr(rep, alias.name), alias.name)

    def test_main_window_opens_the_dialog(self):

        source = (ROOT / "ui/gui.py").read_text(encoding="utf-8")

        self.assertIn("PackageOrphansDialog", source)
        self.assertIn("open_pkg_orphans", source)


if __name__ == "__main__":
    unittest.main()

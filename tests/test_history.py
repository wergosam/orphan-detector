import gzip
import os
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from core import distro
from core.evidence import (
    EvidenceEngine,
    PackageHistory,
    PacmanHistory,
    default_history,
    log_label,
    normalize,
    parse_dnf_line,
    parse_dpkg_line,
    parse_pacman_line,
    parse_zypp_line,
)
from core.models import ScanResult


def ts(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S").timestamp()


class LineParserTest(unittest.TestCase):

    def test_pacman(self):

        parsed = parse_pacman_line("[2026-09-14T10:22:01+0200] [ALPM] removed vlc (3.0.21-1)")

        self.assertEqual(parsed[1:], ("removed", "vlc"))
        self.assertIsNone(parse_pacman_line("[2026-09-14T10:22:01+0200] [PACMAN] Running 'pacman -Syu'"))

    def test_dpkg_maps_actions_and_strips_architecture(self):

        self.assertEqual(
            parse_dpkg_line("2026-03-05 10:22:01 remove vlc:amd64 3.0.20-1 <none>"),
            (ts("2026-03-05 10:22:01"), "removed", "vlc"),
        )
        self.assertEqual(parse_dpkg_line("2026-03-05 10:22:01 purge vlc:amd64 3.0.20-1 <none>")[1], "removed")
        self.assertEqual(parse_dpkg_line("2026-03-05 10:22:01 install foo:all <none> 1.0")[1:], ("installed", "foo"))
        self.assertEqual(parse_dpkg_line("2026-03-05 10:22:01 upgrade foo:all 1.0 1.1")[1], "upgraded")

    def test_dpkg_ignores_noise(self):

        for line in (
            "2026-03-05 10:22:01 status installed vlc:amd64 3.0.20-1",
            "2026-03-05 10:22:01 trigproc man-db:amd64 2.12 <none>",
            "2026-03-05 10:22:01 configure vlc:amd64 3.0.20-1 <none>",
            "", "Müll",
        ):
            self.assertIsNone(parse_dpkg_line(line), line)

    def test_zypp(self):

        self.assertEqual(
            parse_zypp_line("2026-03-05 10:22:01|remove |gimp|2.10.32-1.1|x86_64|root@localhost|"),
            (ts("2026-03-05 10:22:01"), "removed", "gimp"),
        )
        self.assertEqual(
            parse_zypp_line("2026-03-05 10:22:01|install|gimp|2.10.32-1.1|x86_64||repo-oss|abc|")[1:], ("installed", "gimp")
        )

    def test_zypp_ignores_comments_and_other_actions(self):

        self.assertIsNone(parse_zypp_line("# 2026-03-05 10:22:01 gimp-2.10.rpm installed ok"))
        self.assertIsNone(parse_zypp_line("2026-03-05 10:22:01|radd|repo-oss|http://x|"))
        self.assertIsNone(parse_zypp_line("a|b"))

    def test_dnf_splits_the_nevra(self):

        for line, expected in (
            ("2026-03-05T10:22:01Z SUBDEBUG Erased: vlc-1:3.0.20-1.fc40.x86_64", "vlc"),
            ("2026-03-05T10:22:01Z SUBDEBUG Erased: python3-pip-23.3.2-1.fc40.noarch", "python3-pip"),
            ("2026-03-05T10:22:01Z SUBDEBUG Erase: gnome-boxes-45.0-2.fc40.x86_64", "gnome-boxes"),
        ):
            with self.subTest(line):
                self.assertEqual(parse_dnf_line(line)[1:], ("removed", expected))

        self.assertEqual(parse_dnf_line("2026-03-05T10:22:01Z SUBDEBUG Installed: foo-1.0-1.fc40.x86_64")[1:], ("installed", "foo"))

    def test_dnf_ignores_noise(self):

        for line in ("2026-03-05T10:22:01Z INFO --- logging initialized ---",
                     "2026-03-05T10:22:01Z SUBDEBUG Cleanup: foo-1.0-1.fc40.x86_64", ""):
            self.assertIsNone(parse_dnf_line(line), line)

    def test_dnf_utc_timestamp_is_read_as_utc(self):

        import calendar

        stamp = parse_dnf_line("2026-03-05T10:22:01Z SUBDEBUG Erased: foo-1.0-1.fc40.x86_64")[0]

        self.assertEqual(stamp, calendar.timegm((2026, 3, 5, 10, 22, 1)))


class HistoryTest(unittest.TestCase):

    def setUp(self):

        self.root = Path(tempfile.mkdtemp(prefix="od-hist-"))
        self.addCleanup(__import__("shutil").rmtree, self.root, True)

    def write(self, relative, text, gz=False):

        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)

        if gz:
            with gzip.open(path, "wt", encoding="utf-8") as handle:
                handle.write(text)
        else:
            path.write_text(text, encoding="utf-8")

        return path

    def test_debian_reads_rotated_and_gzipped_logs_in_time_order(self):

        self.write("dpkg.log.2.gz", "2026-01-01 10:00:00 install vlc:amd64 <none> 3.0\n", gz=True)
        self.write("dpkg.log.1", "2026-02-01 10:00:00 remove vlc:amd64 3.0 <none>\n")
        self.write("dpkg.log", "2026-03-01 10:00:00 install other:amd64 <none> 1.0\n")

        history = default_history(distro.DEBIAN, self.root)

        self.assertTrue(history.available)
        self.assertEqual(history.label, "dpkg-Log")
        self.assertEqual([e.action for e in history.events_for("vlc")], ["installed", "removed"])

        removal = history.removal_for("vlc", installed=set())

        self.assertEqual(removal.package, "vlc")
        self.assertEqual(removal.date, "2026-02-01")

    def test_removal_is_ignored_when_package_is_installed_again(self):

        self.write("dpkg.log", "2026-01-01 10:00:00 remove vlc:amd64 3.0 <none>\n2026-02-01 10:00:00 install vlc:amd64 <none> 3.0\n")

        history = default_history(distro.DEBIAN, self.root)

        self.assertIsNone(history.removal_for("vlc", installed=set()))
        self.assertIsNone(history.removal_for("vlc", installed={"vlc"}))

    def test_still_installed_package_is_never_a_removal(self):

        self.write("dpkg.log", "2026-01-01 10:00:00 remove vlc:amd64 3.0 <none>\n")

        self.assertIsNone(default_history(distro.DEBIAN, self.root).removal_for("vlc", installed={"vlc"}))

    def test_suse(self):

        self.write("zypp/history", "# header\n2026-03-05 10:22:01|install|gimp|2.10|x86_64||repo|abc|\n2026-04-05 10:22:01|remove |gimp|2.10|x86_64|root@localhost|\n")

        history = default_history(distro.SUSE, self.root)

        self.assertEqual(history.label, "zypp-Verlauf")
        self.assertEqual(history.removal_for("gimp", set()).date, "2026-04-05")

    def test_fedora_and_dnf5_log(self):

        self.write("dnf.rpm.log", "2026-03-05T10:22:01Z SUBDEBUG Erased: gimp-2.10-1.fc40.x86_64\n")

        history = default_history(distro.FEDORA, self.root)

        self.assertEqual(history.label, "dnf-Log")
        self.assertIsNotNone(history.removal_for("gimp", set()))

    def test_arch_matches_the_old_pacman_history(self):

        path = self.write("pacman.log", "[2026-09-14T10:22:01+0200] [ALPM] removed vlc (3.0.21-1)\n")

        new = default_history(distro.ARCH, self.root)
        old = PacmanHistory(path)

        self.assertEqual(new.removal_for("vlc", set()).date, old.removal_for("vlc", set()).date)
        self.assertEqual(old.label, "Pacman-Log")
        self.assertEqual(old.path, path)

    def test_missing_files_mean_not_available_and_no_crash(self):

        for family in (distro.ARCH, distro.DEBIAN, distro.SUSE, distro.FEDORA, distro.UNKNOWN):
            with self.subTest(family):

                history = default_history(family, self.root)

                self.assertFalse(history.available)
                self.assertEqual(history.events_for("vlc"), [])
                self.assertIsNone(history.removal_for("vlc", set()))

    def test_message_path_points_to_the_main_log_even_when_missing(self):

        self.assertEqual(default_history(distro.DEBIAN, self.root).path, self.root / "dpkg.log")
        self.assertEqual(default_history(distro.SUSE, self.root).path, self.root / "zypp/history")

    def test_corrupt_gzip_is_skipped(self):

        (self.root / "dpkg.log.1").write_bytes(b"das ist kein gzip")
        (self.root / "dpkg.log.2.gz").write_bytes(b"das ist kein gzip")
        self.write("dpkg.log", "2026-03-01 10:00:00 remove foo:amd64 1.0 <none>\n")

        history = default_history(distro.DEBIAN, self.root)

        self.assertIsNotNone(history.removal_for("foo", set()))

    def test_variants_like_bin_and_rc_suffix(self):

        self.write("dpkg.log", "2026-03-01 10:00:00 remove foo-bin:amd64 1.0 <none>\n2026-03-01 10:00:00 remove kjots:amd64 1.0 <none>\n")

        history = default_history(distro.DEBIAN, self.root)

        self.assertIsNotNone(history.removal_for(normalize("foo"), set()))
        self.assertIsNotNone(history.removal_for(normalize("kjotsstaterc"), set()))

    def test_labels(self):

        self.assertEqual(log_label(distro.ARCH), "Pacman-Log")
        self.assertEqual(log_label(distro.DEBIAN), "dpkg-Log")
        self.assertEqual(log_label(distro.UNKNOWN), "Paketprotokoll")


class EvidenceWithOtherFamiliesTest(unittest.TestCase):

    def test_removal_raises_the_score_on_debian_too(self):

        root = Path(tempfile.mkdtemp(prefix="od-hist-"))
        self.addCleanup(__import__("shutil").rmtree, root, True)
        (root / "dpkg.log").write_text("2020-01-01 10:00:00 remove oldapp:amd64 1.0 <none>\n")

        engine = EvidenceEngine(installed=["bash"], history=default_history(distro.DEBIAN, root))

        result = engine.apply(ScanResult(path=Path("/home/u/.config/oldapp"), metadata=None, category="config", score_hint=100, tags=[]))

        self.assertTrue(any(t.startswith("deinstalliert:") or "oldapp" in t for t in result.tags), result.tags)


if __name__ == "__main__":
    unittest.main()

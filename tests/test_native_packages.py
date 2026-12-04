import unittest
from unittest import mock

from core import distro, packages
from core.packages import PackageManager, native_backend, native_package_names, parse_dpkg, parse_pacman, parse_rpm


class ParserTest(unittest.TestCase):

    def test_pacman(self):

        self.assertEqual(parse_pacman(["vlc", "", " firefox "]), ["vlc", "firefox"])

    def test_dpkg_only_installed_packages_without_arch_suffix(self):

        lines = [
            "ii \tvlc:amd64",
            "ii \tlibc6:i386",
            "hi \theld-package",        # gehalten, aber installiert
            "rc \tremoved-with-config",  # entfernt, nur Konfiguration übrig -> NICHT installiert
            "un \tnever-installed",
            "iU \tunpacked-only",
            "unsinn",
            "",
        ]

        self.assertEqual(parse_dpkg(lines), ["vlc", "libc6", "held-package", "unpacked-only"])

    def test_rpm_skips_gpg_pubkeys(self):

        self.assertEqual(parse_rpm(["bash", "gpg-pubkey", "gpg-pubkey", "", "vim-enhanced"]), ["bash", "vim-enhanced"])


class BackendSelectionTest(unittest.TestCase):

    def test_family_selects_the_tool(self):

        self.assertEqual(native_backend(distro.ARCH).tool, "pacman")
        self.assertEqual(native_backend(distro.DEBIAN).tool, "dpkg-query")
        self.assertEqual(native_backend(distro.FEDORA).tool, "rpm")
        self.assertEqual(native_backend(distro.SUSE).tool, "rpm")

    def test_labels(self):

        self.assertEqual(native_backend(distro.DEBIAN).label, "dpkg")
        self.assertEqual(native_backend(distro.SUSE).label, "rpm")

    def test_unknown_family_uses_the_first_available_tool(self):

        with mock.patch("shutil.which", lambda tool: "/usr/bin/" + tool if tool == "rpm" else None):
            self.assertEqual(native_backend(distro.UNKNOWN).tool, "rpm")

        with mock.patch("shutil.which", lambda tool: None):
            self.assertIsNone(native_backend(distro.UNKNOWN))

    def test_known_family_does_not_switch_tools(self):
        """Debian mit zufällig installiertem rpm bleibt bei dpkg."""

        with mock.patch("shutil.which", lambda tool: "/usr/bin/" + tool):
            self.assertEqual(native_backend(distro.DEBIAN).tool, "dpkg-query")

    def test_native_package_names_runs_the_right_command(self):

        calls = []

        def fake(cmd):
            calls.append(cmd[0])
            return ["ii \tvlc:amd64"]

        with mock.patch.object(packages, "run_checked", fake):
            self.assertEqual(native_package_names(distro.DEBIAN), ("dpkg", ["vlc"]))

        self.assertEqual(calls, ["dpkg-query"])

    def test_failed_query_is_none_not_empty(self):

        with mock.patch.object(packages, "run_checked", lambda cmd: None):
            self.assertEqual(native_package_names(distro.FEDORA), ("rpm", None))


class PackageManagerTest(unittest.TestCase):

    def load(self, family, lines):

        with mock.patch.object(packages, "run_checked", lambda cmd: lines if cmd[0] != "flatpak" else None), \
                mock.patch("core.packages.shutil.which", lambda tool: None):
            return PackageManager(family).load()

    def test_names_are_normalized_for_every_family(self):

        sources = self.load(distro.DEBIAN, ["ii \tPython3-Pip:amd64"])

        self.assertEqual(sources.native, {"python3pip"})
        self.assertEqual((sources.native_tool, sources.native_state), ("dpkg", "ok"))

    def test_old_pacman_attribute_still_works(self):

        sources = self.load(distro.ARCH, ["vlc"])

        self.assertIs(sources.pacman, sources.native)

    def test_empty_list_is_ok_but_logged(self):

        with self.assertLogs("orphan_detector.packages", level="WARNING"):
            sources = self.load(distro.SUSE, [])

        self.assertEqual(sources.native, set())

    def test_failed_query_is_marked_as_error(self):

        with mock.patch.object(packages, "run_checked", lambda cmd: None), \
                mock.patch("core.packages.shutil.which", lambda tool: None):
            with self.assertLogs("orphan_detector.packages", level="WARNING"):
                sources = PackageManager(distro.FEDORA).load()

        self.assertEqual((sources.native_tool, sources.native_state), ("rpm", "error"))

    def test_no_package_manager_at_all(self):

        with mock.patch("core.packages.shutil.which", lambda tool: None):
            with self.assertLogs("orphan_detector.packages", level="WARNING"):
                sources = PackageManager(distro.UNKNOWN).load()

        self.assertEqual((sources.native, sources.native_tool, sources.native_state), (set(), "", "absent"))


if __name__ == "__main__":
    unittest.main()

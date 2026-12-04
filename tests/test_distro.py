import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import distro

OS_RELEASES = {
    "arch": ('ID=arch\nNAME="Arch Linux"\n', distro.ARCH),
    "manjaro": ('ID=manjaro\nID_LIKE=arch\n', distro.ARCH),
    "endeavouros": ('ID=endeavouros\nID_LIKE=arch\n', distro.ARCH),
    "cachyos": ('ID=cachyos\nID_LIKE=arch\n', distro.ARCH),
    "debian": ('ID=debian\nPRETTY_NAME="Debian GNU/Linux 12 (bookworm)"\n', distro.DEBIAN),
    "ubuntu": ('ID=ubuntu\nID_LIKE=debian\n', distro.DEBIAN),
    "mint": ('ID=linuxmint\nID_LIKE="ubuntu debian"\n', distro.DEBIAN),
    "pop": ('ID=pop\nID_LIKE="ubuntu debian"\n', distro.DEBIAN),
    "fedora": ('ID=fedora\n', distro.FEDORA),
    "rhel": ('ID="rhel"\nID_LIKE="fedora"\n', distro.FEDORA),
    "rocky": ('ID="rocky"\nID_LIKE="rhel centos fedora"\n', distro.FEDORA),
    "nobara": ('ID=nobara\nID_LIKE="rhel centos fedora"\n', distro.FEDORA),
    "leap": ('ID="opensuse-leap"\nID_LIKE="suse opensuse"\n', distro.SUSE),
    "tumbleweed": ('ID="opensuse-tumbleweed"\nID_LIKE="opensuse suse"\n', distro.SUSE),
    "sles": ('ID="sles"\nID_LIKE="suse"\n', distro.SUSE),
    "future-opensuse": ('ID="opensuse-newflavour"\n', distro.SUSE),
    "unknown-derivative-of-debian": ('ID=newos\nID_LIKE="debian"\n', distro.DEBIAN),
    "nixos": ('ID=nixos\n', distro.UNKNOWN),
    "void": ('ID=void\n', distro.UNKNOWN),
}


class FamilyTest(unittest.TestCase):

    def test_parse_os_release_handles_quotes_comments_and_blanks(self):

        data = distro.parse_os_release('# Kommentar\n\nID="fedora"\nNAME=\'Fedora Linux\'\nkaputt\nVERSION_ID=40\n')

        self.assertEqual(data, {"ID": "fedora", "NAME": "Fedora Linux", "VERSION_ID": "40"})

    def test_families_of_real_os_release_files(self):

        for name, (text, expected) in OS_RELEASES.items():
            with self.subTest(name):

                data = distro.parse_os_release(text)
                family = distro.family_of(data.get("ID", ""), data.get("ID_LIKE", "").split())

                self.assertEqual(family, expected)

    def test_id_wins_over_id_like(self):

        self.assertEqual(distro.family_of("arch", ["debian"]), distro.ARCH)

    def test_case_insensitive(self):

        self.assertEqual(distro.family_of("Ubuntu"), distro.DEBIAN)


class DetectTest(unittest.TestCase):

    def write(self, text):

        handle = tempfile.NamedTemporaryFile("w", suffix="-os-release", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)

        return Path(handle.name)

    def test_detect_reads_the_first_readable_file(self):

        info = distro.detect([Path("/gibt/es/nicht"), self.write('ID=ubuntu\nID_LIKE=debian\nPRETTY_NAME="Ubuntu 24.04"\n')])

        self.assertEqual((info.id, info.family, info.display), ("ubuntu", distro.DEBIAN, "Ubuntu 24.04"))

    def test_unknown_distribution_falls_back_to_installed_tools(self):

        path = self.write("ID=newos\n")

        with mock.patch("core.distro.shutil.which", lambda tool: "/usr/bin/" + tool if tool == "dpkg-query" else None):
            self.assertEqual(distro.detect([path]).family, distro.DEBIAN)

        with mock.patch("core.distro.shutil.which", lambda tool: None):
            self.assertEqual(distro.detect([path]).family, distro.UNKNOWN)

    def test_tool_probe_can_be_disabled(self):

        with mock.patch("core.distro.shutil.which", lambda tool: "/usr/bin/" + tool):
            self.assertEqual(distro.detect([self.write("ID=newos\n")], probe_tools=False).family, distro.UNKNOWN)

    def test_missing_os_release_is_not_an_error(self):

        info = distro.detect([Path("/gibt/es/nicht")], probe_tools=False)

        self.assertEqual((info.id, info.family), ("", distro.UNKNOWN))
        self.assertEqual(info.display, "unbekannt")

    def test_current_is_cached(self):

        distro.reset_cache()
        self.addCleanup(distro.reset_cache)

        with mock.patch.object(distro, "detect", return_value=distro.DistroInfo(id="x", family=distro.SUSE)) as detect:
            self.assertEqual(distro.current().family, distro.SUSE)
            self.assertEqual(distro.current().family, distro.SUSE)

        self.assertEqual(detect.call_count, 1)


if __name__ == "__main__":
    unittest.main()

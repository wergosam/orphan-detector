"""Tests für core/pkg_orphans.py (verwaiste Pakete) - ohne echtes pacman und ohne Root."""

from __future__ import annotations

import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from core import distro, pkg_orphans as po
from tests.helpers import IsolatedHome

QI_SAMPLE = """\
Name            : rocblas
Version         : 7.2.4-3
Description     : Next generation BLAS implementation for ROCm platform
Installed Size  : 1.50 GiB
Install Date    : Mon 30 Nov 2026 10:00:00 AM CET
Install Reason  : Installed as a dependency for another package
Required By     : None
Optional For    : openmpi
                  other-tool

Name            : python-colorama
Version         : 0.4.6-6
Description     : Cross-platform colored terminal text
Installed Size  : 120.00 KiB
Install Reason  : Installed as a dependency for another package
Required By     : None
Optional For    : None

Name            : fvm
Version         : 4.3.2-1
Description     : Flutter Version Management
Installed Size  : 12.00 MiB
Install Reason  : Explicitly installed
Required By     : None
Optional For    : None
"""


def fake_runner(table):
    """Runner, der nach dem Befehl (als Tupel) antwortet; unbekannte Befehle liefern rc 1."""

    calls = []

    def runner(cmd):
        calls.append(tuple(cmd))
        for key, result in table.items():
            if tuple(cmd[:len(key)]) == key:
                return result
        return po.CommandResult(1, "", "unbekannter Befehl")

    runner.calls = calls
    return runner


def ok(stdout=""):
    return po.CommandResult(0, stdout, "")


class ParsingTest(unittest.TestCase):

    def test_parse_size_units(self):

        self.assertEqual(po.parse_size("1.00 KiB"), 1024)
        self.assertEqual(po.parse_size("2.50 MiB"), int(2.5 * 1024 ** 2))
        self.assertEqual(po.parse_size("1 GiB"), 1024 ** 3)
        self.assertEqual(po.parse_size("512 B"), 512)
        self.assertEqual(po.parse_size("kaputt"), 0)
        self.assertEqual(po.parse_size(""), 0)

    def test_parse_qi_reads_blocks_and_continuation_lines(self):

        infos = {i.name: i for i in po.parse_qi(QI_SAMPLE)}

        self.assertEqual(set(infos), {"rocblas", "python-colorama", "fvm"})
        self.assertEqual(infos["rocblas"].optional_for, ["openmpi", "other-tool"])
        self.assertEqual(infos["rocblas"].required_by, [])
        self.assertEqual(infos["rocblas"].size, int(1.5 * 1024 ** 3))
        self.assertEqual(infos["rocblas"].version, "7.2.4-3")
        self.assertEqual(infos["python-colorama"].optional_for, [])
        self.assertEqual(infos["fvm"].reason, "explicit")
        self.assertEqual(infos["rocblas"].reason, "dependency")

    def test_parse_qi_empty(self):

        self.assertEqual(po.parse_qi(""), [])
        self.assertEqual(po.parse_qi("\n\n"), [])


class ScanTest(unittest.TestCase):

    def runner(self, strict="", loose="", foreign="", qi=QI_SAMPLE):

        return fake_runner({
            ("pacman", "-Qdtq"): ok(strict),
            ("pacman", "-Qdttq"): ok(loose),
            ("pacman", "-Qmq"): ok(foreign),
            ("pacman", "-Qi"): ok(qi),
        })

    def test_tiers_foreign_and_order(self):

        result = po.scan(
            runner=self.runner(
                strict="python-colorama\nfvm\n",
                loose="python-colorama\nfvm\nrocblas\n",
                foreign="fvm\n",
            ),
            family=distro.ARCH,
        )

        self.assertTrue(result.ok)
        by_name = result.by_name()

        self.assertEqual(by_name["python-colorama"].tier, po.TIER_SAFE)
        self.assertEqual(by_name["rocblas"].tier, po.TIER_OPTIONAL)
        self.assertTrue(by_name["fvm"].foreign)
        self.assertFalse(by_name["python-colorama"].foreign)

        # sicher zuerst (Repo vor Fremdpaket), optional zuletzt
        self.assertEqual([p.name for p in result.packages], ["python-colorama", "fvm", "rocblas"])

    def test_only_safe_repo_packages_are_preselected(self):

        result = po.scan(
            runner=self.runner(strict="python-colorama\nfvm\n", loose="python-colorama\nfvm\nrocblas\n", foreign="fvm\n"),
            family=distro.ARCH,
        )

        selected = [p.name for p in result.packages if p.preselected]

        self.assertEqual(selected, ["python-colorama"])

    def test_protected_packages_are_never_offered(self):

        runner = self.runner(strict="glibc\nlinux66\npython-colorama\n", loose="glibc\nlinux66\npython-colorama\n")
        result = po.scan(runner=runner, family=distro.ARCH)

        asked = [c for c in runner.calls if c[:2] == ("pacman", "-Qi")][0]

        self.assertNotIn("glibc", asked)
        self.assertNotIn("linux66", asked)
        self.assertIn("python-colorama", asked)
        self.assertTrue(po.is_protected("linux612"))
        self.assertFalse(po.is_protected("linux-api-headers"))

    def test_empty_result_is_not_an_error(self):
        """pacman -Qdtq beendet sich mit 1 und ohne Meldung, wenn es nichts gibt."""

        empty = po.CommandResult(1, "", "")
        runner = fake_runner({
            ("pacman", "-Qdtq"): empty,
            ("pacman", "-Qdttq"): empty,
            ("pacman", "-Qmq"): empty,
        })

        result = po.scan(runner=runner, family=distro.ARCH)

        self.assertTrue(result.ok)
        self.assertEqual(result.packages, [])

    def test_real_failure_is_reported(self):

        runner = fake_runner({
            ("pacman", "-Qdtq"): po.CommandResult(1, "", "error: could not open database"),
            ("pacman", "-Qdttq"): ok(""),
            ("pacman", "-Qmq"): ok(""),
        })

        result = po.scan(runner=runner, family=distro.ARCH)

        self.assertFalse(result.ok)
        self.assertEqual(result.error, "query")

    def test_unsupported_family(self):

        result = po.scan(runner=self.runner(), family=distro.DEBIAN)

        self.assertFalse(result.supported)
        self.assertFalse(result.ok)

    def test_supported_needs_arch_family_and_pacman(self):

        with mock.patch("shutil.which", return_value="/usr/bin/pacman"):
            self.assertTrue(po.supported(distro.ARCH))
            self.assertFalse(po.supported(distro.DEBIAN))

        with mock.patch("shutil.which", return_value=None):
            self.assertFalse(po.supported(distro.ARCH))

    def test_large_lists_are_queried_in_chunks(self):

        names = [f"pkg{i}" for i in range(po.CHUNK * 2 + 5)]
        listing = "\n".join(names) + "\n"
        runner = self.runner(strict=listing, loose=listing, qi="")

        po.scan(runner=runner, family=distro.ARCH)

        qi_calls = [c for c in runner.calls if c[:2] == ("pacman", "-Qi")]

        self.assertEqual(len(qi_calls), 3)
        self.assertTrue(all(len(c) - 2 <= po.CHUNK for c in qi_calls))


class SimulationTest(unittest.TestCase):

    def scan_result(self):

        return po.OrphanScan(packages=[
            po.PackageInfo(name="a", size=100, tier=po.TIER_SAFE),
            po.PackageInfo(name="b", size=200, tier=po.TIER_OPTIONAL, optional_for=["x"]),
            po.PackageInfo(name="c", size=300, tier=po.TIER_SAFE, foreign=True),
        ])

    def test_simulate_lists_what_would_be_removed(self):

        runner = fake_runner({("pacman", "-Rnsp"): ok("a\nextra1\n")})
        simulation = po.simulate(["a"], runner, cascade=True)

        self.assertTrue(simulation.ok)
        self.assertEqual(simulation.packages, ["a", "extra1"])
        self.assertIn("--print-format", runner.calls[0])

    def test_simulation_without_cascade_uses_exact_removal(self):

        runner = fake_runner({("pacman", "-Rnp"): ok("a\n")})

        self.assertEqual(po.simulate(["a"], runner).packages, ["a"])
        self.assertEqual(runner.calls[0][:2], ("pacman", "-Rnp"))

    def test_simulate_failure_is_reported(self):

        runner = fake_runner({("pacman", "-Rnp"): po.CommandResult(1, "", "error: you cannot perform this operation unless you are root.")})
        simulation = po.simulate(["a"], runner)

        self.assertFalse(simulation.ok)
        self.assertIn("root", simulation.error)

    def test_assess_reports_cascade_extras(self):

        qi = "Name : extra1\nVersion : 1-1\nInstalled Size : 1.00 MiB\nInstall Reason : Installed as a dependency for another package\nRequired By : None\nOptional For : None\n"
        runner = fake_runner({("pacman", "-Qi"): ok(qi)})

        report = po.assess(["a"], po.Simulation(True, ["a", "extra1"]), self.scan_result(), runner)

        self.assertEqual([e.name for e in report.extras], ["extra1"])
        self.assertFalse(report.blocked)
        self.assertEqual(report.total_size, 100 + 1024 ** 2)
        self.assertEqual(report.warnings, [])

    def test_explicit_package_in_cascade_blocks(self):

        qi = "Name : mine\nVersion : 1-1\nInstalled Size : 1.00 MiB\nInstall Reason : Explicitly installed\nRequired By : None\nOptional For : None\n"
        runner = fake_runner({("pacman", "-Qi"): ok(qi)})

        report = po.assess(["a"], po.Simulation(True, ["a", "mine"]), self.scan_result(), runner)

        self.assertTrue(report.blocked)
        self.assertIn("explicit:mine", report.warnings)

    def test_protected_package_in_cascade_blocks(self):

        qi = "Name : glibc\nVersion : 2.40-1\nInstalled Size : 40.00 MiB\nInstall Reason : Installed as a dependency for another package\nRequired By : None\nOptional For : None\n"
        runner = fake_runner({("pacman", "-Qi"): ok(qi)})

        report = po.assess(["a"], po.Simulation(True, ["a", "glibc"]), self.scan_result(), runner)

        self.assertTrue(report.blocked)
        self.assertIn("protected:glibc", report.warnings)

    def test_warnings_for_optional_and_foreign_selection(self):

        report = po.assess(["b", "c"], po.Simulation(True, ["b", "c"]), self.scan_result(), fake_runner({}))

        self.assertIn("optional:b", report.warnings)
        self.assertIn("foreign:c", report.warnings)
        self.assertEqual(report.extras, [])

    def test_failed_simulation_is_marked_unknown(self):

        report = po.assess(["a"], po.Simulation(False, error="x"), self.scan_result(), fake_runner({}))

        self.assertTrue(report.unknown)
        self.assertFalse(report.blocked)

    def test_still_installed_reads_only_existing_names(self):

        runner = fake_runner({("pacman", "-Qq"): po.CommandResult(1, "b\n", "error: package 'a' was not found")})

        self.assertEqual(po.still_installed(["a", "b"], runner), ["b"])

    def test_removal_command(self):

        cmd = po.removal_command(["a", "b"])

        self.assertEqual(cmd, ["pacman", "-Rn", "--noconfirm", "a", "b"])

    def test_cascade_command_adds_s(self):

        self.assertEqual(
            po.removal_command(["a"], cascade=True), ["pacman", "-Rns", "--noconfirm", "a"],
        )


class BackupAndRestoreTest(IsolatedHome):

    def packages(self):

        return [
            po.PackageInfo(name="dep", version="1.0-1", size=10, reason="dependency"),
            po.PackageInfo(name="aurpkg", version="2:3.4-1", size=20, reason="dependency", foreign=True),
            po.PackageInfo(name="gone", version="9-1", size=30, reason="dependency", foreign=True),
        ]

    def test_backup_roundtrip_in_state_dir(self):

        path = po.save_backup(self.packages(), now=datetime(2026, 12, 5, 14, 3, 9))

        self.assertTrue(str(path).startswith(str(self.state)))
        self.assertEqual(path.name, "20261205-140309.json")

        backups = po.list_backups()

        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].count, 3)
        self.assertEqual(backups[0].created, "2026-12-05T14:03:09")
        self.assertEqual(backups[0].packages[1]["version"], "2:3.4-1")

    def test_two_backups_in_the_same_second_do_not_overwrite(self):

        moment = datetime(2026, 12, 5, 14, 3, 9)
        first = po.save_backup(self.packages(), now=moment)
        second = po.save_backup(self.packages(), now=moment)

        self.assertNotEqual(first, second)
        self.assertEqual(len(po.list_backups()), 2)

    def test_newest_backup_first_and_broken_files_are_skipped(self):

        po.save_backup(self.packages()[:1], now=datetime(2026, 1, 1, 8, 0, 0))
        po.save_backup(self.packages(), now=datetime(2026, 6, 1, 8, 0, 0))
        (po.backup_dir() / "kaputt.json").write_text("{nicht json")

        backups = po.list_backups()

        self.assertEqual([b.count for b in backups], [3, 1])

    def test_no_backup_dir_means_empty_list(self):

        self.assertEqual(po.list_backups(), [])

    def test_find_cached_matches_exact_version_and_skips_signatures(self):

        cache = self.root / "cache"
        self.make_file(cache / "aurpkg-2:3.4-1-x86_64.pkg.tar.zst")
        self.make_file(cache / "aurpkg-2:3.4-1-x86_64.pkg.tar.zst.sig")
        self.make_file(cache / "aurpkg-2:3.4-10-x86_64.pkg.tar.zst")
        self.make_file(cache / "aurpkg-extra-2:3.4-1-any.pkg.tar.xz")

        found = po.find_cached("aurpkg", "2:3.4-1", [cache])

        self.assertEqual(found, cache / "aurpkg-2:3.4-1-x86_64.pkg.tar.zst")
        self.assertIsNone(po.find_cached("aurpkg", "9-9", [cache]))
        self.assertIsNone(po.find_cached("aurpkg", "", [cache]))
        self.assertIsNone(po.find_cached("aurpkg", "2:3.4-1", [self.root / "gibt-es-nicht"]))

    def test_restore_plan_and_commands(self):

        cache = self.root / "cache"
        cached = self.make_file(cache / "aurpkg-2:3.4-1-x86_64.pkg.tar.zst")

        path = po.save_backup(self.packages())
        backup = po.list_backups()[0]
        plan = po.restore_plan(backup, [cache])

        self.assertEqual(path.parent, po.backup_dir())
        self.assertEqual(plan.repo_deps, ["dep"])
        self.assertEqual(plan.cached_deps, [cached])
        self.assertEqual(plan.missing, ["gone"])
        self.assertFalse(plan.empty)

        commands = po.restore_commands(plan)

        self.assertEqual(commands[0], ["pacman", "--needed", "--noconfirm", "-S", "--asdeps", "dep"])
        self.assertEqual(commands[1], ["pacman", "--needed", "--noconfirm", "-U", "--asdeps", str(cached)])

    def test_explicit_packages_are_restored_without_asdeps(self):

        backup = po.Backup(
            path=Path("x.json"), created="",
            packages=[{"name": "mine", "reason": "explicit"}, {"name": "dep", "reason": "dependency"}],
        )
        commands = po.restore_commands(po.restore_plan(backup, []))

        self.assertEqual(len(commands), 2)
        self.assertIn("--asdeps", commands[0])
        self.assertNotIn("--asdeps", commands[1])

    def test_empty_plan(self):

        self.assertTrue(po.restore_plan(po.Backup(Path("x"), "", []), []).empty)

    def test_cache_dirs_from_pacman_conf_or_default(self):

        runner = fake_runner({("pacman-conf", "CacheDir"): ok("/a/cache/\n/b/cache/\n")})

        self.assertEqual(po.cache_dirs(runner), [Path("/a/cache"), Path("/b/cache")])
        self.assertEqual(po.cache_dirs(fake_runner({})), [Path(po.DEFAULT_CACHE_DIR)])


class PrivilegeTest(unittest.TestCase):

    def test_root_runs_directly(self):

        with mock.patch("os.geteuid", return_value=0):
            self.assertEqual(po.privileged(["pacman", "-Rns", "a"]), ["pacman", "-Rns", "a"])
            self.assertEqual(po.shell_line(["pacman", "-Rns", "a"]), "pacman -Rns a")

    def test_normal_user_uses_pkexec(self):

        with mock.patch("os.geteuid", return_value=1000), mock.patch("shutil.which", return_value="/usr/bin/pkexec"):
            self.assertEqual(po.privileged(["pacman", "-Rns", "a"]), ["pkexec", "pacman", "-Rns", "a"])
            self.assertEqual(po.shell_line(["pacman", "-Rns", "a"]), "sudo pacman -Rns a")

    def test_without_pkexec_there_is_no_privileged_command(self):

        with mock.patch("os.geteuid", return_value=1000), mock.patch("shutil.which", return_value=None):
            self.assertIsNone(po.privileged(["pacman", "-Rns", "a"]))

    def test_combine_chains_commands_with_and(self):

        self.assertEqual(po.combine([["a", "1"]]), ["a", "1"])

        combined = po.combine([["pacman", "-S", "x"], ["pacman", "-U", "a b"]])

        self.assertEqual(combined[:2], ["sh", "-c"])
        self.assertEqual(combined[2], "pacman -S x && pacman -U 'a b'")

    def test_shell_line_quotes_special_characters(self):

        with mock.patch("os.geteuid", return_value=1000):
            self.assertIn("'a b'", po.shell_line(["pacman", "-U", "a b"]))

    def test_run_streaming_reports_missing_program(self):

        self.assertEqual(po.run_streaming(["od-gibt-es-nicht-xyz"]), 127)

    def test_run_streaming_collects_lines(self):

        lines = []

        code = po.run_streaming(["printf", "eins\\nzwei\\n"], lines.append)

        self.assertEqual(code, 0)
        self.assertEqual(lines, ["eins", "zwei"])


class ReportTest(unittest.TestCase):

    def test_report_texts(self):

        self.assertIn("nicht unterstützt", po.format_report(po.OrphanScan(supported=False)))
        self.assertIn("fehlgeschlagen", po.format_report(po.OrphanScan(error="query")))
        self.assertIn("Keine verwaisten", po.format_report(po.OrphanScan()))

        text = po.format_report(po.OrphanScan(packages=[
            po.PackageInfo(name="a", version="1-1", size=1024 ** 2, tier=po.TIER_SAFE),
            po.PackageInfo(name="b", version="2-1", size=1024 ** 2, tier=po.TIER_OPTIONAL,
                           optional_for=["x"], foreign=True),
        ]))

        self.assertIn("sicher", text)
        self.assertIn("nur optional", text)
        self.assertIn("optional für x", text)
        self.assertIn("Fremdpaket", text)


if __name__ == "__main__":
    unittest.main()

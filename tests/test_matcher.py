import unittest
from pathlib import Path

from core.matcher import Matcher, normalize
from core.models import ScanResult


def make(name, category="config"):

    return ScanResult(path=Path("/home/u/.config") / name, metadata=None, category=category)


def matcher(**kw):

    args = dict(packages=["vlc", "firefox", "kcalc", "plasma-desktop"], flatpak={}, desktop=set(),
                executables=set(), aliases={})
    args.update(kw)

    return Matcher(**args)


class NormalizeTest(unittest.TestCase):

    def test_ignores_case_and_separators(self):

        self.assertEqual(normalize("Visual-Studio_Code.app"), "visualstudiocodeapp")


class HardMatchTest(unittest.TestCase):

    def test_installed_package_scores_zero(self):

        self.assertEqual(matcher().match(make("vlc")).score_hint, 0)

    def test_case_and_dash_insensitive(self):

        self.assertEqual(matcher().match(make("VLC")).score_hint, 0)
        self.assertEqual(matcher().match(make("Plasma_Desktop")).score_hint, 0)

    def test_unknown_name_is_a_full_orphan(self):

        result = matcher().match(make("zzzqqqxxx"))

        self.assertEqual(result.score_hint, 100)
        self.assertEqual(result.tags, [])

    def test_flatpak_desktop_and_executable_match(self):

        m = matcher(flatpak={"org.foo.bar": "x"}, desktop={"mydesk"}, executables={"mytool"})

        for name in ("org.foo.bar", "mydesk", "mytool"):
            self.assertEqual(m.match(make(name)).score_hint, 0, name)

    def test_vendor_folder_needs_one_of_its_apps_installed(self):

        self.assertEqual(matcher().match(make("mozilla")).score_hint, 0)

        without = matcher(packages=["vlc"])

        self.assertEqual(without.match(make("mozilla")).score_hint, 100)

    def test_rc_file_of_installed_program(self):

        self.assertEqual(matcher().match(make("kcalcrc")).score_hint, 0)
        self.assertEqual(matcher().match(make("kcalcstaterc")).score_hint, 0)

    def test_rc_file_of_removed_program_is_an_orphan(self):

        self.assertEqual(matcher(packages=["vlc"]).match(make("kcalcrc")).score_hint, 100)

    def test_known_system_folder(self):

        result = matcher(packages=[]).match(make("dconf"))

        self.assertEqual(result.score_hint, 0)
        self.assertIn("systemordner", result.tags)

    def test_substring_needs_minimum_length(self):

        # "plasma-desktop" steckt im Namen -> bekannt
        self.assertEqual(matcher().match(make("plasma-org.kde.plasma.desktop-appletsrc")).score_hint, 0)
        # kurze Paketnamen ("vlc") dürfen nicht zufällig in langen Namen "treffen"
        self.assertEqual(matcher(packages=["at"]).match(make("zzzatzzzqqq")).score_hint, 100)


class ScoreRangeTest(unittest.TestCase):

    def test_fuzzy_match_lowers_the_score_but_not_to_zero(self):

        # Tippfehler im Namen: kein exakter Treffer, aber sehr ähnlich
        result = matcher(packages=["thunderbird"]).match(make("thunderbrid"))

        self.assertTrue(0 < result.score_hint < 100, result.score_hint)
        self.assertTrue(any(t.startswith("fuzzy:") for t in result.tags))

        # je ähnlicher, desto niedriger der Orphan-Score
        closer = matcher(packages=["thunderbird"]).match(make("thundrbird"))

        self.assertLess(closer.score_hint, result.score_hint)

    def test_package_name_inside_folder_name_counts_as_installed(self):

        self.assertEqual(matcher(packages=["thunderbird"]).match(make("thunderbirdd")).score_hint, 0)

    def test_score_is_always_between_0_and_100(self):

        m = matcher()

        for name in ("vlc", "vlcc", "firefoxx", "abc", "x" * 40, "kcalcrcrc"):
            self.assertTrue(0 <= m.match(make(name)).score_hint <= 100, name)


class MatchAllTest(unittest.TestCase):

    def test_filters_certain_matches(self):

        results = matcher().match_all([make("vlc"), make("zzzqqqxxx"), make("firefox")])

        self.assertEqual([r.path.name for r in results], ["zzzqqqxxx"])


class ContainerTest(unittest.TestCase):

    def test_flatpak_data_folder(self):

        m = matcher(flatpak_ids=["org.keep.App"], flatpak_state="ok")

        self.assertEqual(m.match(make("org.keep.App", "flatpak")).score_hint, 0)

        gone = m.match(make("org.gone.App", "flatpak"))

        self.assertEqual(gone.score_hint, 100)
        self.assertTrue(gone.tags)                      # Beleg-Tag "Container entfernt"

    def test_when_the_query_failed_nothing_is_suggested(self):

        m = matcher(flatpak_ids=[], flatpak_state="error")

        self.assertEqual(m.match(make("org.gone.App", "flatpak")).score_hint, 0)

    def test_tool_missing_gives_score_without_proof(self):

        m = matcher(snaps=[], snap_state="absent")

        result = m.match(make("oldsnap", "snap"))

        self.assertEqual(result.score_hint, 100)
        self.assertEqual(result.tags, [])


if __name__ == "__main__":
    unittest.main()

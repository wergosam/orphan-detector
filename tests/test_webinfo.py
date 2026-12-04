import unittest
import urllib.error
from unittest import mock

from core import distro, webinfo as w


class SearchTermsTest(unittest.TestCase):

    def test_full_name_first_then_parts_from_the_back(self):

        terms = w.search_terms("bookmark15.pystaterc")

        self.assertEqual(terms[0], "bookmark15.pystaterc")
        self.assertIn("pystaterc", terms)
        self.assertIn("pystate", terms)          # "rc" abgezogen
        self.assertIn("bookmark", terms)         # Versionsnummer abgezogen
        self.assertLess(terms.index("pystaterc"), terms.index("bookmark"))

    def test_reverse_dns_prefers_the_program(self):

        terms = w.search_terms("org.mozilla.firefox")

        self.assertIn("firefox", terms)
        self.assertNotIn("org", terms)
        self.assertLess(terms.index("firefox"), terms.index("mozilla"))

    def test_leading_dot_and_case(self):

        self.assertEqual(w.search_terms(".VLC")[0], "vlc")

    def test_spaces_and_underscores_become_dashes(self):

        self.assertEqual(w.search_terms("Visual Studio_Code")[0], "visual-studio-code")

    def test_version_suffix_is_not_split_at_the_dot(self):

        terms = w.search_terms("discord-2.1")

        self.assertIn("discord", terms)
        self.assertNotIn("1", terms)

    def test_generic_words_and_extensions_are_dropped(self):

        terms = w.search_terms("session.json.bak")

        self.assertIn("session", terms)
        self.assertNotIn("json", terms)
        self.assertNotIn("bak", terms)

    def test_too_short_and_limited(self):

        self.assertEqual(w.search_terms("a"), [])
        self.assertLessEqual(len(w.search_terms("a-b.c-d.e-f.g-h.i-j.klmno.pqrst")), w.MAX_TERMS)

    def test_no_duplicates(self):

        terms = w.search_terms("vlc")

        self.assertEqual(len(terms), len(set(terms)))


class ParserTest(unittest.TestCase):

    def test_arch_drops_hits_that_only_match_the_description(self):

        data = {"results": [
            {"pkgname": "other", "pkgdesc": "uses pystate inside", "repo": "extra", "arch": "x86_64"},
            {"pkgname": "pystate-tools", "pkgdesc": "t", "repo": "extra", "arch": "x86_64", "pkgver": "1"},
        ]}

        hits = w.parse_arch(data, "pystate")

        self.assertEqual([h.name for h in hits], ["pystate-tools"])
        self.assertFalse(hits[0].exact)
        self.assertIn("archlinux.org/packages/extra/x86_64/pystate-tools", hits[0].page_url)

    def test_aur_exact_flag(self):

        hits = w.parse_aur({"results": [{"Name": "vlc", "Version": "1"}, {"Name": "vlc-git"}]}, "vlc")

        self.assertEqual([(h.name, h.exact) for h in hits], [("vlc", True), ("vlc-git", False)])

    def test_pypi_single_hit_and_empty(self):

        data = {"info": {"name": "PyState", "summary": "State", "version": "0.2", "package_url": "https://pypi.org/project/pystate/"}}

        hits = w.parse_pypi(data, "pystate")

        self.assertTrue(hits[0].exact)                 # Groß-/Kleinschreibung egal
        self.assertEqual(w.parse_pypi({}, "x"), [])

    def test_npm_filters_by_name(self):

        data = {"objects": [{"package": {"name": "pystate-js"}}, {"package": {"name": "unrelated"}}]}

        self.assertEqual([h.name for h in w.parse_npm(data, "pystate")], ["pystate-js"])

    def test_garbage_input_does_not_crash(self):

        for parser in (w.parse_arch, w.parse_aur, w.parse_pypi, w.parse_npm):
            self.assertEqual(parser(None, "x"), [])
            self.assertEqual(parser({"results": [{}], "objects": [{}]}, "x"), [])


class LookupTest(unittest.TestCase):

    def test_exact_hit_ranks_first_and_pypi_404_is_not_an_error(self):

        def fake(url):
            if "pypi.org/pypi/pystate/" in url:
                return {"info": {"name": "pystate", "summary": "State", "version": "0.2"}}
            if "pypi.org" in url:
                raise urllib.error.HTTPError(url, 404, "nf", {}, None)
            if "archlinux.org" in url:
                return {"results": []}
            if "aur." in url:
                return {"results": []}
            return {"objects": []}

        with mock.patch.object(w, "_get_json", fake):
            info = w.lookup("bookmark15.pystaterc", "~/.config", family=distro.ARCH)

        self.assertFalse(info.offline)
        self.assertEqual(info.errors, [])
        self.assertEqual([(h.source, h.name, h.exact) for h in info.hits], [("pypi", "pystate", True)])
        self.assertTrue(info.search_urls[0][0].startswith('"bookmark15.pystaterc" ~/.config'))

    def test_offline_when_every_request_fails(self):

        def fake(url):
            raise urllib.error.URLError("no network")

        with mock.patch.object(w, "_get_json", fake):
            info = w.lookup("vlc", family=distro.ARCH)

        self.assertTrue(info.offline)
        self.assertEqual(info.hits, [])
        self.assertTrue(info.search_url)

    def test_one_source_down_is_reported_but_not_offline(self):

        def fake(url):
            if "aur." in url:
                raise urllib.error.URLError("down")
            if "archlinux.org" in url:
                return {"results": [{"pkgname": "vlc", "repo": "extra", "arch": "x86_64"}]}
            return {"objects": []}

        with mock.patch.object(w, "_get_json", fake):
            info = w.lookup("vlc", family=distro.ARCH)

        self.assertFalse(info.offline)
        self.assertTrue(any("AUR" in e for e in info.errors))
        self.assertEqual(info.hits[0].name, "vlc")

    def test_hits_are_limited_per_source_and_deduplicated(self):

        results = [{"pkgname": f"vlc-{i}", "repo": "extra", "arch": "x86_64"} for i in range(20)]

        def fake(url):
            return {"results": results} if "archlinux.org" in url else {"results": [], "objects": []}

        with mock.patch.object(w, "_get_json", fake):
            info = w.lookup("vlc", family=distro.ARCH)

        arch = [h for h in info.hits if h.source == "arch"]

        self.assertLessEqual(len(arch), w.MAX_HITS_PER_SOURCE)
        self.assertEqual(len({h.name for h in arch}), len(arch))


class RepologyTest(unittest.TestCase):

    DATA = {
        "vlc": [
            {"repo": "debian_12", "version": "3.0.20", "summary": "multimedia player"},
            {"repo": "ubuntu_24_04", "version": "3.0.20"},
            {"repo": "fedora_40", "version": "3.0.21"},
            {"repo": "opensuse_tumbleweed", "version": "3.0.21"},
        ],
        "vlc-plugin-extra": [{"repo": "debian_12", "version": "1"}],
        "unrelated": [{"repo": "debian_12"}],
    }

    def test_exact_and_similar_projects_without_unrelated(self):

        hits = w.parse_repology(self.DATA, "vlc", distro.DEBIAN)

        self.assertEqual([(h.name, h.exact) for h in hits], [("vlc", True), ("vlc-plugin-extra", False)])

    def test_repos_of_the_own_family_are_shown(self):

        by_family = {
            distro.DEBIAN: "debian_12, ubuntu_24_04",
            distro.FEDORA: "fedora_40",
            distro.SUSE: "opensuse_tumbleweed",
            distro.UNKNOWN: "",
        }

        for family, expected in by_family.items():
            with self.subTest(family):
                self.assertEqual(w.parse_repology(self.DATA, "vlc", family)[0].repo, expected)

    def test_version_comes_from_the_own_family(self):

        self.assertEqual(w.parse_repology(self.DATA, "vlc", distro.FEDORA)[0].version, "3.0.21")
        self.assertEqual(w.parse_repology(self.DATA, "vlc", distro.DEBIAN)[0].version, "3.0.20")

    def test_summary_and_link(self):

        hit = w.parse_repology(self.DATA, "vlc", distro.DEBIAN)[0]

        self.assertEqual(hit.description, "multimedia player")
        self.assertEqual(hit.page_url, "https://repology.org/project/vlc/versions")

    def test_garbage(self):

        for data in (None, [], {"x": "nope"}, {"vlc": ["nope", 3]}, {1: []}):
            w.parse_repology(data, "vlc")          # darf nicht werfen


class SourcesPerFamilyTest(unittest.TestCase):

    def names(self, family):
        return [source[0] for source in w.sources_for(family)]

    def test_arch_uses_arch_repos_and_aur(self):

        self.assertEqual(self.names(distro.ARCH), ["Arch Linux", "AUR", "PyPI", "npm"])

    def test_other_families_use_repology(self):

        for family in (distro.DEBIAN, distro.FEDORA, distro.SUSE, distro.UNKNOWN):
            with self.subTest(family):
                self.assertEqual(self.names(family), ["Repology", "PyPI", "npm"])

    def test_lookup_only_contacts_the_sources_of_the_family(self):

        for family, host in ((distro.ARCH, "archlinux.org"), (distro.DEBIAN, "repology.org")):
            with self.subTest(family):

                seen = []

                def fake(url):
                    seen.append(url)
                    return {}

                with mock.patch.object(w, "_get_json", fake):
                    info = w.lookup("vlc", family=family)

                self.assertEqual(info.family, family)
                self.assertTrue(any(host in url for url in seen))

                if family == distro.DEBIAN:
                    self.assertFalse(any("archlinux.org" in url or "aur." in url for url in seen))
                else:
                    self.assertFalse(any("repology.org" in url for url in seen))

    def test_repology_gets_only_the_most_likely_terms(self):

        seen = []

        def fake(url):
            seen.append(url)
            return {}

        with mock.patch.object(w, "_get_json", fake):
            w.lookup("bookmark15.pystaterc", family=distro.FEDORA)

        repology_calls = [u for u in seen if "repology.org" in u]
        pypi_calls = [u for u in seen if "pypi.org" in u]

        self.assertEqual(len(repology_calls), w.REPOLOGY_MAX_TERMS)
        self.assertGreater(len(pypi_calls), len(repology_calls))

    def test_repology_hit_flows_through_lookup(self):

        def fake(url):
            if "repology.org" in url and "search=vlc" in url:
                return {"vlc": [{"repo": "debian_12", "version": "3.0.20", "summary": "player"}]}
            return {"results": [], "objects": []} if "npm" in url else {}

        with mock.patch.object(w, "_get_json", fake):
            info = w.lookup("vlc", family=distro.DEBIAN)

        self.assertEqual([(h.source, h.name, h.exact) for h in info.hits], [("repology", "vlc", True)])


if __name__ == "__main__":
    unittest.main()

"""Prüft, dass jeder übersetzbare Text in jeder Sprache vorhanden und formal gleich ist."""

import ast
import re
import string
import unittest
from pathlib import Path

from core import i18n

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES = ("en", "fr", "it", "es", "pt_BR")


def placeholders(text):

    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def tr_keys():
    """Alle Texte, die mit tr("...") im Quellcode stehen (auch mehrzeilig zusammengesetzt)."""

    keys = {}

    for path in list((ROOT / "core").glob("*.py")) + list((ROOT / "ui").glob("*.py")) + [ROOT / "orphan_detector.py"]:

        if path.name.startswith("i18n") or path.name.startswith("help_"):
            continue

        tree = ast.parse(path.read_text(encoding="utf-8"))

        for node in ast.walk(tree):

            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "tr"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
            ):
                keys.setdefault(node.args[0].value, set()).add(f"{path.name}:{node.lineno}")

    return keys


class I18nTest(unittest.TestCase):

    def test_every_tr_text_is_translated_into_every_language(self):

        missing = []

        for key, where in sorted(tr_keys().items()):

            entry = i18n._T.get(key)

            if entry is None:
                missing.append(f"{key[:70]!r} ({sorted(where)[0]}) fehlt komplett")
                continue

            for lang in LANGUAGES:
                if not entry.get(lang):
                    missing.append(f"{key[:70]!r}: {lang} fehlt")

        self.assertEqual(missing, [])

    def test_placeholders_are_identical_in_all_languages(self):

        problems = []

        for key, entry in i18n._T.items():

            expected = placeholders(key)

            for lang in LANGUAGES:

                text = entry.get(lang)

                if text and placeholders(text) != expected:
                    problems.append(f"{key[:60]!r} [{lang}]: {placeholders(text)} statt {expected}")

        self.assertEqual(problems, [])

    def test_no_arch_only_wording_in_generic_texts(self):
        """Allgemeine Meldungen dürfen nicht mehr von "pacman" oder "Arch" ausgehen (außer den Arch-Quellen selbst)."""

        allowed = {"Offizielle Arch-Repos"}
        offenders = [
            key for key, entry in i18n._T.items()
            if key not in allowed and re.search(r"(?i)pacman|\barch\b", key + " " + " ".join(entry.values()))
        ]

        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()

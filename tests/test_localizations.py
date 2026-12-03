"""GNU gettext catalogs and inline translations must cover every language."""

from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PO = ROOT / "po"
SOURCE_LANGUAGE = "en_US"
LANGUAGES = {
    "ar", "zh_CN", "zh_HK", "zh_TW", "da", "nl", "en_US", "en_GB", "fi", "fr",
    "de", "el", "hr", "hi", "id", "it", "ja", "ko", "pl", "pt", "pt_BR", "ro",
    "ru", "es", "sv", "th", "tr", "uk", "vi",
}


def parse_po(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    text = path.read_text(encoding="utf-8")

    def unquote(value: str) -> str:
        return value.strip().strip('"').replace('\\"', '"').replace("\\\\", "\\")

    for block in re.split(r"\n\s*\n", text):
        lines = block.splitlines()
        identifier = None
        translation = None
        field = None
        for line in lines:
            if line.startswith("msgid "):
                identifier = unquote(line[len("msgid "):])
                field = "id"
            elif line.startswith("msgstr "):
                translation = unquote(line[len("msgstr "):])
                field = "str"
            elif line.startswith('"') and field == "id":
                identifier += unquote(line)
            elif line.startswith('"') and field == "str":
                translation += unquote(line)
        if identifier is not None:
            fuzzy = any("#, fuzzy" in line for line in lines)
            entries[identifier] = "" if fuzzy else (translation or "")
    return entries


class LocalizationTests(unittest.TestCase):
    def setUp(self):
        self.template = parse_po(PO / "anduinos-gui-maker.pot")
        self.messages = {key for key in self.template if key}

    def test_template_has_all_runtime_messages(self):
        self.assertGreater(len(self.messages), 20)
        for path in (ROOT / "src").glob("*.py"):
            source = path.read_text(encoding="utf-8")
            for message in re.findall(r'_\(\s*"([^"]+)"', source):
                self.assertIn(message, self.messages, "%s: %s" % (path.name, message))

    def test_every_language_has_a_complete_catalog(self):
        catalogs = {path.stem for path in PO.glob("*.po")}
        self.assertEqual(catalogs, LANGUAGES)
        for code in LANGUAGES:
            entries = parse_po(PO / (code + ".po"))
            self.assertEqual(set(entries), set(self.template), code)
            untranslated = [key for key, value in entries.items() if not value.strip()]
            self.assertEqual(untranslated, [], "%s has untranslated messages" % code)

    def test_desktop_entries_are_complete(self):
        content = (ROOT / "data" / "com.anduinos.GuiMaker.desktop").read_text(encoding="utf-8")
        for key in ("Name", "Comment"):
            for code in LANGUAGES:
                matches = re.findall(r"^%s\[%s\]=" % (re.escape(key), re.escape(code)), content, re.MULTILINE)
                self.assertEqual(len(matches), 1, "%s[%s]" % (key, code))

    def test_policy_entries_are_complete(self):
        xml_lang = "{http://www.w3.org/XML/1998/namespace}lang"
        tree = ET.parse(ROOT / "data" / "com.anduinos.GuiMaker.policy")
        actions = tree.findall(".//action")
        self.assertTrue(actions)
        for action in actions:
            for tag in ("description", "message"):
                locales = [
                    node.attrib[xml_lang]
                    for node in action.findall(tag)
                    if xml_lang in node.attrib
                ]
                self.assertEqual(len(locales), len(set(locales)))
                self.assertEqual(set(locales), LANGUAGES, "%s %s" % (action.get("id"), tag))

    def test_source_language_is_excluded_from_required_translations(self):
        self.assertEqual(SOURCE_LANGUAGE, "en_US")
        self.assertIn(SOURCE_LANGUAGE, LANGUAGES)


if __name__ == "__main__":
    unittest.main()

"""The schema must map one-to-one onto upstream args.sh variables."""

from __future__ import annotations

import unittest

from config_schema import ALL_KEYS, SECTIONS, translated_labels


class SchemaTests(unittest.TestCase):
    def test_unique_keys(self):
        self.assertEqual(len(ALL_KEYS), len(set(ALL_KEYS)))

    def test_all_labels_are_marked_translatable(self):
        labels = set(translated_labels())
        for section in SECTIONS:
            self.assertIn(section.label, labels)
            for field in section.fields:
                self.assertIn(field.label, labels)

    def test_only_known_build_variables(self):
        expected = {
            "TARGET_UBUNTU_VERSION", "TARGET_NAME", "TARGET_BUSINESS_NAME",
            "TARGET_BUILD_VERSION", "TARGET_ARCH", "APT_SOURCE", "APKG_SERVER",
            "APKG_CERT_NAME", "APT_CONFIG_PACKAGE", "LANG_PACK_CODES",
            "SUPPORTED_LIVE_REGIONS", "DEBIAN_FRONTEND", "LC_ALL", "LANG", "LANGUAGE",
        }
        self.assertEqual(set(ALL_KEYS), expected)


if __name__ == "__main__":
    unittest.main()

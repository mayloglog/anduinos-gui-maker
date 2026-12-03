"""args.sh must be edited in place without losing shell structure."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from config_editor import ArgsConfig, ConfigError

SAMPLE = '''#!/bin/bash
# Keep this comment exactly as it is.
export TARGET_NAME="anduinos"
export TARGET_BUILD_VERSION="2.0.5"
export TARGET_ARCH="${TARGET_ARCH:-$(dpkg --print-architecture)}"
export SUPPORTED_LIVE_REGIONS="
en_US|English (US)|America/New_York|us
zh_CN|Simplified Chinese|Asia/Shanghai|us
"
for code in en zh; do
    echo "$code"
done
'''


class ArgsConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "args.sh"
        self.path.write_text(SAMPLE, encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_load_detects_keys(self):
        config = ArgsConfig(str(self.path)).load()
        self.assertIn("TARGET_NAME", config.present)
        self.assertIn("SUPPORTED_LIVE_REGIONS", config.present)

    @unittest.skipUnless(shutil.which("bash"), "bash is required")
    def test_evaluate_reads_literal_values(self):
        config = ArgsConfig(str(self.path)).load()
        values = config.evaluate(["TARGET_NAME", "SUPPORTED_LIVE_REGIONS"])
        self.assertEqual(values["TARGET_NAME"], "anduinos")
        self.assertIn("zh_CN", values["SUPPORTED_LIVE_REGIONS"])

    def test_save_preserves_comments_and_shell_code(self):
        config = ArgsConfig(str(self.path)).load()
        config.values["TARGET_NAME"] = "anduinos"
        config.save({"TARGET_NAME": "custom-os", "TARGET_BUILD_VERSION": "x"})
        text = self.path.read_text(encoding="utf-8")
        self.assertIn("# Keep this comment exactly as it is.", text)
        self.assertIn('export TARGET_NAME="custom-os"', text)
        self.assertIn("for code in en zh; do", text)
        self.assertTrue((self.path.with_suffix(".sh.bak")).is_file())

    def test_save_updates_multiline_value(self):
        config = ArgsConfig(str(self.path)).load()
        config.values["SUPPORTED_LIVE_REGIONS"] = "x"
        config.save({"SUPPORTED_LIVE_REGIONS": "en_US|x|y|us\nfr_FR|French|Europe/Paris|fr"})
        text = self.path.read_text(encoding="utf-8")
        self.assertIn("fr_FR|French|Europe/Paris|fr", text)
        self.assertIn("for code in en zh; do", text)

    def test_save_escapes_shell_metacharacters(self):
        config = ArgsConfig(str(self.path)).load()
        config.values["TARGET_NAME"] = "x"
        config.save({"TARGET_NAME": 'a"$(whoami)`id`\\b'})
        self.assertIn('export TARGET_NAME="a\\"\\$(whoami)\\`id\\`\\\\b"', self.path.read_text(encoding="utf-8"))

    def test_unknown_key_is_rejected(self):
        config = ArgsConfig(str(self.path)).load()
        with self.assertRaises(ConfigError):
            config.save({"KEEP_DOWNLOADED_DEBS": "true"})


if __name__ == "__main__":
    unittest.main()

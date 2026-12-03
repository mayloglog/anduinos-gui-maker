"""The GUI must not handle passwords, use GTK 3, or bypass upstream checks."""

from __future__ import annotations

import importlib.util
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_helper_module():
    path = ROOT / "data" / "helper"
    loader = SourceFileLoader("privileged_helper", str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class PrivilegeBoundaryTests(unittest.TestCase):
    def test_gtk4_libadwaita_only(self):
        source = (ROOT / "src" / "anduinos_gui_maker.py").read_text(encoding="utf-8")
        for required in (
            'gi.require_version("Gtk", "4.0")',
            'gi.require_version("Adw", "1")',
            "Adw.ApplicationWindow",
            "Adw.PreferencesPage",
            "Adw.SwitchRow",
            "Adw.ComboRow",
        ):
            self.assertIn(required, source)
        for forbidden in ("Gtk 3.0", "Gtk.Notebook", "Gtk.Statusbar", "dialog.run("):
            self.assertNotIn(forbidden, source)

    def test_no_password_prompt_or_sudo_stdin(self):
        for path in list((ROOT / "src").glob("*.py")) + [ROOT / "data" / "helper"]:
            source = path.read_text(encoding="utf-8")
            for forbidden in ("sudo -S", "get_password", "password_entry", "stdin=PIPE"):
                self.assertNotIn(forbidden, source, path.name)

    def test_no_upstream_pipeline_modifications(self):
        for path in (ROOT / "src").glob("*.py"):
            source = path.read_text(encoding="utf-8")
            for forbidden in ("packages.json", "--resume", "build-state", "KEEP_DOWNLOADED_DEBS"):
                self.assertNotIn(forbidden, source, path.name)

    def test_polkit_policy_and_terminal_paths(self):
        runner = (ROOT / "src" / "build_runner.py").read_text(encoding="utf-8")
        self.assertIn('"pkexec"', runner)
        self.assertIn("make current", runner)
        policy = (ROOT / "data" / "com.anduinos.GuiMaker.policy").read_text(encoding="utf-8")
        self.assertIn("com.anduinos.gui-maker.install-dependencies", policy)
        self.assertIn("/usr/lib/anduinos-gui-maker/helper", policy)
        self.assertIn("auth_admin_keep", policy)

    def test_helper_rejects_paths_outside_invoking_home(self):
        helper = load_helper_module()
        home = Path("/home/alice").resolve()
        self.assertTrue(helper.is_under_home(Path("/home/alice/build"), home))
        self.assertFalse(helper.is_under_home(Path("/home/bob/build"), home))
        self.assertFalse(helper.is_under_home(Path("/etc"), home))


if __name__ == "__main__":
    unittest.main()

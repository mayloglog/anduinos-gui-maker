from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GI_INIT = """\
def require_version(*args, **kwargs):
    pass
"""

GI_REPOSITORY = """\
class Base:
    def __init__(self, *args, **kwargs):
        pass

    def add_action(self, *args, **kwargs):
        pass

    def connect(self, *args, **kwargs):
        pass

    def set_accels_for_action(self, *args, **kwargs):
        pass

class Application(Base):
    pass

class ApplicationWindow(Base):
    pass

class PreferencesPage(Base):
    pass

class PreferencesGroup(Base):
    pass

class ActionRow(Base):
    pass

class SwitchRow(Base):
    pass

class ComboRow(Base):
    pass

class SimpleAction(Base):
    @staticmethod
    def new(*args, **kwargs):
        return Base()

class ApplicationFlags:
    DEFAULT_FLAGS = 0

class Menu:
    def append(self, *args, **kwargs):
        pass

Adw = type('Adw', (), {
    'Application': Application,
    'ApplicationWindow': ApplicationWindow,
    'PreferencesPage': PreferencesPage,
    'PreferencesGroup': PreferencesGroup,
    'ActionRow': ActionRow,
    'SwitchRow': SwitchRow,
    'ComboRow': ComboRow,
})()
Gio = type('Gio', (), {
    'ApplicationFlags': ApplicationFlags,
    'SimpleAction': SimpleAction,
    'Menu': Menu,
})()
GLib = type('GLib', (), {})()
Gtk = type('Gtk', (), {'Orientation': type('Orientation', (), {'VERTICAL': 1})()})()
"""


class EntrypointTests(unittest.TestCase):
    def build_installed_tree(self, temp: Path) -> tuple[Path, Path]:
        installed = temp / "installed"
        package = installed / "anduinos_gui_maker"
        package.mkdir(parents=True)

        shutil.copy2(
            ROOT / "src" / "anduinos_gui_maker.py",
            installed / "anduinos_gui_maker.py",
        )
        for source in (ROOT / "src").glob("*.py"):
            shutil.copy2(source, package / source.name)

        stub = temp / "stub" / "gi"
        stub.mkdir(parents=True)
        (stub / "__init__.py").write_text(GI_INIT, encoding="utf-8")
        (stub / "repository.py").write_text(GI_REPOSITORY, encoding="utf-8")
        return installed, temp / "stub"

    def test_launcher_runs_package_module(self) -> None:
        build = (ROOT / "build.sh").read_text(encoding="utf-8")
        self.assertIn("-m anduinos_gui_maker.anduinos_gui_maker", build)
        self.assertIn('PYTHONPATH="$INSTALL_DIR${PYTHONPATH:+:$PYTHONPATH}"', build)
        self.assertNotIn(
            "exec /usr/bin/python3 /usr/lib/anduinos-gui-maker/anduinos_gui_maker.py",
            build,
        )

    def test_installed_module_launcher_imports(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            installed, stub = self.build_installed_tree(temp)
            env = dict(os.environ)
            env["PYTHONPATH"] = os.pathsep.join((str(stub), str(installed)))
            result = subprocess.run(
                [sys.executable, "-m", "anduinos_gui_maker.anduinos_gui_maker", "--help"],
                cwd=installed,
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--workspace", result.stdout)

    def test_application_initialization_does_not_touch_window_callbacks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            installed, stub = self.build_installed_tree(temp)
            env = dict(os.environ)
            env["PYTHONPATH"] = os.pathsep.join((str(stub), str(installed)))
            script = """\
import argparse
from anduinos_gui_maker.anduinos_gui_maker import GuiMakerApplication
GuiMakerApplication(argparse.Namespace(workspace=None, helper=None, terminal=None))
print('init ok')
"""
            result = subprocess.run(
                [sys.executable, "-c", script],
                cwd=installed,
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("init ok", result.stdout)

    def test_installed_script_fallback_imports(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            installed, stub = self.build_installed_tree(temp)
            env = dict(os.environ)
            env["PYTHONPATH"] = os.pathsep.join((str(stub), str(installed)))
            result = subprocess.run(
                [sys.executable, str(installed / "anduinos_gui_maker.py"), "--help"],
                cwd=installed,
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--helper", result.stdout)


if __name__ == "__main__":
    unittest.main()

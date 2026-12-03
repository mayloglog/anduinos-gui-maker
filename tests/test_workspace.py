"""Workspace validation and makefile dependency inspection."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import workspace


MAKEFILE = """\
TARGET_ARCH ?= amd64
DEPS_COMMON := \\
  binutils \\
  xz-utils
DEPS_amd64 = grub2-common
DEPS_arm64 = qemu-user-static
DEPS = $(DEPS_COMMON) $(DEPS_$(TARGET_ARCH))
"""


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "AnduinOS-2"
        for relative in workspace.REQUIRED_PATHS:
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# stub\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_valid_workspace(self):
        self.assertEqual(workspace.validate_workspace(self.root), self.root.resolve())

    def test_rejects_incomplete_workspace(self):
        (self.root / "build.sh").unlink()
        with self.assertRaises(workspace.WorkspaceError):
            workspace.validate_workspace(self.root)

    def test_host_suite_rule(self):
        (self.root / "args.sh").write_text(
            'export TARGET_UBUNTU_VERSION="resolute"\n', encoding="utf-8"
        )
        self.assertEqual(workspace.check_host_suite(self.root, "resolute"), "resolute")
        with self.assertRaises(workspace.WorkspaceError):
            workspace.check_host_suite(self.root, "noble")

    def test_make_dependencies_are_expanded(self):
        (self.root / "makefile").write_text(MAKEFILE, encoding="utf-8")
        deps = workspace.read_make_dependencies(self.root)
        self.assertIn("binutils", deps)
        self.assertIn("grub2-common", deps)
        self.assertIn("qemu-user-static", deps)
        self.assertIn("qemu-user-static", deps)
        self.assertEqual(len(deps), len(set(deps)))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Launchers for the two supported privileged paths.

The ISO build itself always runs in a standard terminal session as the normal
user, so makefile bootstrap/host checks and build.sh sudo calls behave exactly
as upstream. The only Polkit action installs missing build dependencies; the
GUI never asks for or handles a password.
"""

from __future__ import annotations

import os
import shlex
import shutil
from pathlib import Path
from typing import List, Optional

try:
    from .workspace import validate_workspace
except ImportError:  # imported as a top-level module by the Polkit helper
    from workspace import validate_workspace  # type: ignore[no-redef]

TERMINALS = ("gnome-terminal", "org.gnome.Terminal", "xfce4-terminal", "konsole", "xterm")


def log_directory() -> Path:
    base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    return base / "anduinos-gui-maker"


def build_log_path() -> Path:
    return log_directory() / "build.log"


def dependency_log_path() -> Path:
    return log_directory() / "dependencies.log"


def find_terminal() -> Optional[str]:
    for candidate in TERMINALS:
        found = shutil.which(candidate)
        if found:
            return found
    return None


def terminal_build_command(
    workspace: os.PathLike[str] | str,
    terminal: Optional[str] = None,
    log: Optional[os.PathLike[str] | str] = None,
) -> List[str]:
    """Return an argv that runs make in a user-owned terminal session."""
    resolved = validate_workspace(workspace)
    executable = terminal or find_terminal()
    if executable is None:
        raise RuntimeError("No supported terminal emulator found")
    target_log = Path(log) if log is not None else build_log_path()
    script = (
        "cd %s && set -o pipefail && make current 2>&1 | tee %s; "
        "exec bash"
    ) % (shlex.quote(str(resolved)), shlex.quote(str(target_log)))
    if executable.endswith("gnome-terminal") or "org.gnome.Terminal" in executable:
        return [executable, "--", "bash", "-lc", script]
    if executable.endswith("xfce4-terminal"):
        return [executable, "-x", "bash", "-lc", script]
    if executable.endswith("konsole"):
        return [executable, "-e", "bash", "-lc", script]
    return [executable, "-e", "bash", "-lc", script]


def dependency_helper_command(
    workspace: os.PathLike[str] | str,
    helper: os.PathLike[str] | str,
) -> List[str]:
    """Return an argv that asks Polkit to install missing build dependencies."""
    resolved = validate_workspace(workspace)
    helper_path = Path(helper)
    if not helper_path.is_file():
        raise RuntimeError("Privileged helper not found: %s" % helper_path)
    return ["pkexec", str(helper_path), str(resolved)]


class LogTail:
    """Incrementally read a UTF-8 log file for a live log view."""

    def __init__(self, path: os.PathLike[str] | str):
        self.path = Path(path)
        self.offset = 0

    def read(self) -> str:
        if not self.path.is_file():
            return ""
        with self.path.open("rb") as handle:
            handle.seek(self.offset)
            chunk = handle.read()
            self.offset = handle.tell()
        return chunk.decode("utf-8", "replace")

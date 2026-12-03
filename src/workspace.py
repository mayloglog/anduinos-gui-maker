#!/usr/bin/env python3
"""Workspace discovery and Read-only inspection of an AnduinOS-2 checkout."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Iterable, List

UPSTREAM_URL = "https://github.com/AiursoftWeb/AnduinOS-2.git"
REQUIRED_PATHS = ("makefile", "args.sh", "build.sh", "mods/install_all_mods.sh")


class WorkspaceError(Exception):
    """Raised when a directory is not a usable AnduinOS-2 workspace."""


def validate_workspace(path: os.PathLike[str] | str) -> Path:
    """Resolve *path* and verify that it is an AnduinOS-2 build workspace."""
    try:
        resolved = Path(path).expanduser().resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise WorkspaceError("Workspace does not exist: %s" % path) from error
    if not resolved.is_dir():
        raise WorkspaceError("Workspace is not a directory: %s" % resolved)
    missing = [name for name in REQUIRED_PATHS if not (resolved / name).is_file()]
    if missing:
        raise WorkspaceError(
            "Not an AnduinOS-2 workspace (%s missing): %s"
            % (", ".join(missing), resolved)
        )
    return resolved


def clone_workspace(
    destination: os.PathLike[str] | str,
    url: str = UPSTREAM_URL,
) -> Path:
    """Clone the upstream build pipeline into *destination* with plain git."""
    target = Path(destination).expanduser()
    if target.exists() and any(target.iterdir()):
        raise WorkspaceError("Destination is not empty: %s" % target)
    git = shutil.which("git")
    if git is None:
        raise WorkspaceError("git is required to clone an AnduinOS-2 workspace")
    result = subprocess.run(
        [git, "clone", "--depth", "1", url, str(target)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise WorkspaceError("git clone failed: %s" % result.stdout.strip())
    return validate_workspace(target)


def host_codename() -> str:
    """Return the host distribution codename, or an empty string if unknown."""
    os_release = Path("/etc/os-release")
    if not os_release.is_file():
        return ""
    values: dict[str, str] = {}
    for line in os_release.read_text(encoding="utf-8", errors="replace").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key] = value.strip().strip('"')
    return values.get("VERSION_CODENAME", "")


def check_host_suite(workspace: Path, codename: str | None = None) -> str:
    """Enforce the same host/target suite rule used by make bootstrap."""
    args = (workspace / "args.sh").read_text(encoding="utf-8", errors="replace")
    match = re.search(r'^export TARGET_UBUNTU_VERSION="([^"]+)"', args, re.MULTILINE)
    target = match.group(1) if match else ""
    actual = host_codename() if codename is None else codename
    if not actual:
        raise WorkspaceError("Cannot determine the host distribution codename")
    if actual != target:
        raise WorkspaceError(
            "Host codename '%s' does not match target suite '%s'" % (actual, target)
        )
    return target


def read_make_dependencies(workspace: Path) -> List[str]:
    """Expand DEPS_* variables from the untouched upstream makefile."""
    makefile = (workspace / "makefile").read_text(encoding="utf-8", errors="replace")
    joined = re.sub(r"\\\s*\n\s*", " ", makefile)
    variables: dict[str, str] = {}
    name_pattern = r"([A-Za-z_][A-Za-z0-9_]*(?:\$\([A-Za-z0-9_]+\))?)"
    for line in joined.splitlines():
        match = re.match(r"^%s\s*(\?=|\+=|:=|=)\s*(.*)$" % name_pattern, line)
        if not match:
            continue
        name, operator, expression = match.groups()
        expression = expression.strip()
        if operator == "+=" and name in variables:
            variables[name] = (variables[name] + " " + expression).strip()
        elif name not in variables:
            variables[name] = expression

    def expand(expression: str) -> Iterable[str]:
        resolved = expression
        for _ in range(8):
            innermost = re.search(r"\$\(([^$()]+)\)", resolved)
            if not innermost:
                break
            resolved = (
                resolved[: innermost.start()]
                + variables.get(innermost.group(1), "")
                + resolved[innermost.end():]
            )
        # Shell-based values cannot be resolved without make; skip them and let
        # the standard bootstrap target handle architecture-specific packages.
        return [token for token in resolved.split() if "$(" not in token]

    result: List[str] = []
    for name in ("DEPS", "DEPS_COMMON", "DEPS_amd64", "DEPS_arm64", "DEPS_CROSS"):
        for token in expand(variables.get(name, "")):
            if token not in result:
                result.append(token)
    return result

#!/usr/bin/env python3
"""Read and update an AnduinOS-2 args.sh without rewriting the shell file.

Only existing ``export KEY=...`` assignments are replaced. Comments, loops and
all other shell code in args.sh are preserved byte for byte. Values are
evaluated through bash so that defaults such as TARGET_ARCH are seen exactly as
build.sh sees them.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from typing import Dict, Iterable, List, Mapping, Optional, Tuple


class ConfigError(Exception):
    """Raised when args.sh cannot be read, parsed or written safely."""


_EXPORT_RE = re.compile(r"^export\s+([A-Za-z_][A-Za-z0-9_]*)=(.*)$", re.MULTILINE)
_RECORD_SEP = "\x1e"
_SAFE_KEY_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")


def _shell_escape(value: str) -> str:
    """Escape a literal value for a double-quoted shell assignment."""
    return (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("`", "\\`")
        .replace("$", "\\$")
    )


class ArgsConfig:
    """An editable args.sh file."""

    def __init__(self, path: str):
        self.path: str = os.path.abspath(path)
        self.raw: str = ""
        self.values: Dict[str, str] = {}
        self.present: set[str] = set()
        self._eol: str = "\n"

    def load(self) -> "ArgsConfig":
        if not os.path.isfile(self.path):
            raise ConfigError("Configuration file not found: %s" % self.path)
        try:
            with open(self.path, "r", encoding="utf-8") as handle:
                self.raw = handle.read()
        except OSError as error:
            raise ConfigError("Cannot read %s: %s" % (self.path, error)) from error
        self._eol = "\r\n" if "\r\n" in self.raw else "\n"
        self.present = {
            match.group(1)
            for match in _EXPORT_RE.finditer(self.raw.replace("\r\n", "\n"))
        }
        return self

    def evaluate(self, keys: Iterable[str]) -> Dict[str, str]:
        """Resolve the effective values of *keys* by sourcing args.sh in bash."""
        keys = list(dict.fromkeys(keys))
        if not keys:
            return {}
        script = (
            'source "$1" >/dev/null 2>&1 || exit 1\n'
            'for key in "${@:2}"; do\n'
            '    printf "%s" "${!key-}"\n'
            '    printf "\\x1e"\n'
            'done\n'
        )
        try:
            result = subprocess.run(
                ["bash", "-c", script, "bash", self.path, *keys],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
        except OSError as error:
            raise ConfigError("Cannot start bash to read configuration: %s" % error) from error
        if result.returncode != 0:
            detail = result.stderr.decode("utf-8", "replace").strip()
            raise ConfigError("Cannot evaluate %s: %s" % (self.path, detail or "bash failed"))
        parts = result.stdout.decode("utf-8", "replace").split(_RECORD_SEP)
        if len(parts) < len(keys):
            raise ConfigError(
                "Incomplete configuration output: expected %d items, got %d"
                % (len(keys), len(parts))
            )
        self.values.update(dict(zip(keys, parts[: len(keys)])))
        return self.values

    def _find_span(self, key: str) -> Optional[Tuple[int, int]]:
        lines = self.raw.splitlines(keepends=True)
        offset = 0
        index = 0
        while index < len(lines):
            line = lines[index]
            match = _EXPORT_RE.match(line.rstrip("\r\n"))
            if match and match.group(1) == key:
                start = offset
                value = match.group(2)
                if value.startswith('"') and not (
                    len(value) >= 2 and value.endswith('"')
                ):
                    cursor = index + 1
                    while cursor < len(lines):
                        end = offset + sum(len(lines[n]) for n in range(index, cursor + 1))
                        if lines[cursor].rstrip("\r\n").strip() == '"':
                            return start, end
                        cursor += 1
                    raise ConfigError("Unterminated multi-line assignment for %s" % key)
                return start, offset + len(line)
            offset += len(line)
            index += 1
        return None

    @staticmethod
    def _render(key: str, value: str, eol: str) -> str:
        if "\n" in value:
            body = eol.join(value.split("\n"))
            return 'export %s="%s%s"%s' % (key, eol, body, eol)
        return 'export %s="%s"%s' % (key, _shell_escape(value), eol)

    def save(self, updates: Mapping[str, str], backup: bool = True) -> None:
        """Update the given keys in place, optionally keeping a .bak copy."""
        text = self.raw
        for key, value in updates.items():
            if not _SAFE_KEY_RE.fullmatch(key):
                raise ConfigError("Invalid variable name: %s" % key)
            if key not in self.present:
                raise ConfigError("Variable %s is not defined in %s" % (key, self.path))
            span = self._find_span(key)
            if span is None:
                raise ConfigError("Cannot locate assignment for %s" % key)
            start, end = span
            replacement = self._render(key, str(value), self._eol)
            text = text[:start] + replacement + text[end:]
            # _find_span uses self.raw, so keep it in sync after each replacement.
            self.raw = text

        if backup and os.path.isfile(self.path):
            try:
                shutil.copy2(self.path, self.path + ".bak")
            except OSError as error:
                raise ConfigError("Cannot back up %s: %s" % (self.path, error)) from error

        directory = os.path.dirname(self.path) or "."
        try:
            descriptor, temporary = tempfile.mkstemp(prefix=".args-", dir=directory, text=True)
            try:
                with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
                    handle.write(text)
                os.replace(temporary, self.path)
            except Exception:
                if os.path.exists(temporary):
                    os.unlink(temporary)
                raise
        except OSError as error:
            raise ConfigError("Cannot write %s: %s" % (self.path, error)) from error

        self.raw = text
        self.values.update({key: str(value) for key, value in updates.items()})

    def pending(self, updates: Mapping[str, str]) -> List[str]:
        """Return the keys that would actually change."""
        return [
            key for key, value in updates.items()
            if self.values.get(key) != str(value)
        ]

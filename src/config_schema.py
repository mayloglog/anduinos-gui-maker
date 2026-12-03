#!/usr/bin/env python3
"""Declarative description of the args.sh fields exposed by the GUI.

Labels are msgids looked up through GNU gettext at runtime. The GUI never
stores a language preference: the desktop session locale selects the catalog.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Tuple


SUITE_PRESETS: Tuple[str, ...] = (
    "jammy",
    "noble",
    "oracular",
    "plucky",
    "questing",
    "resolute",
)

ARCHITECTURE_PRESETS: Tuple[str, ...] = ("amd64", "arm64")

APT_MIRROR_PRESETS: Tuple[str, ...] = (
    "http://archive.ubuntu.com/ubuntu/",
    "https://mirrors.tuna.tsinghua.edu.cn/ubuntu/",
    "https://mirrors.aliyun.com/ubuntu/",
    "https://mirrors.ustc.edu.cn/ubuntu/",
    "https://mirrors.huaweicloud.com/ubuntu/",
)

APKG_SERVER_PRESETS: Tuple[str, ...] = (
    "https://packages.anduinos.com",
    "https://apkg-dev.aiursoft.com",
)

APT_CONFIG_PRESETS: Tuple[str, ...] = (
    "anduinos-apt-config",
    "anduinos-apt-config-dev",
)


@dataclass(frozen=True)
class Field:
    """One editable args.sh variable."""

    key: str
    label: str
    kind: str = "entry"          # entry, combo_entry, choice, text_view
    options: Tuple[str, ...] = field(default_factory=tuple)
    multiline: bool = False


@dataclass(frozen=True)
class Section:
    """A group of related fields shown on one Adw.PreferencesPage."""

    label: str
    fields: Tuple[Field, ...]


SECTIONS: Tuple[Section, ...] = (
    Section(
        label="System",
        fields=(
            Field("TARGET_UBUNTU_VERSION", "Ubuntu suite", "combo_entry", SUITE_PRESETS),
            Field("TARGET_NAME", "Distribution name"),
            Field("TARGET_BUSINESS_NAME", "Display name"),
            Field("TARGET_BUILD_VERSION", "Version"),
            Field("TARGET_ARCH", "Architecture", "choice", ARCHITECTURE_PRESETS),
        ),
    ),
    Section(
        label="Repositories",
        fields=(
            Field("APT_SOURCE", "APT mirror", "combo_entry", APT_MIRROR_PRESETS),
            Field("APKG_SERVER", "APKG server", "combo_entry", APKG_SERVER_PRESETS),
            Field("APKG_CERT_NAME", "Signing certificate"),
            Field("APT_CONFIG_PACKAGE", "APT config package", "combo_entry", APT_CONFIG_PRESETS),
        ),
    ),
    Section(
        label="Language and region",
        fields=(
            Field("LANG_PACK_CODES", "Language pack codes"),
            Field("SUPPORTED_LIVE_REGIONS", "Live regions", "text_view", multiline=True),
        ),
    ),
    Section(
        label="Build environment",
        fields=(
            Field("DEBIAN_FRONTEND", "Frontend"),
            Field("LC_ALL", "Build locale"),
            Field("LANG", "Build language"),
            Field("LANGUAGE", "Language list"),
        ),
    ),
)

ALL_KEYS: Tuple[str, ...] = tuple(f.key for s in SECTIONS for f in s.fields)


def translated_labels() -> Tuple[str, ...]:
    """Return every string that must exist in the gettext template."""
    labels = ["AnduinOS GUI Maker", "Configure and build AnduinOS ISO images",
              "Workspace", "Select...", "Clone AnduinOS-2", "Save configuration",
              "Install dependencies (Polkit)", "Build in terminal", "Build"]
    for section in SECTIONS:
        labels.append(section.label)
        labels.extend(field.label for field in section.fields)
    return tuple(dict.fromkeys(labels))

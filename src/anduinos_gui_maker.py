#!/usr/bin/python3
"""GTK 4 + Libadwaita configuration frontend for AnduinOS-2.

The GUI edits args.sh only. ISO builds are started in a normal terminal
session through the untouched upstream makefile, and dependency installation
uses a Polkit helper. No password is ever read by the GUI.
"""

from __future__ import annotations

import argparse
import gettext
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, GLib, Gtk  # noqa: E402

if __package__:
    from . import build_runner, config_schema, workspace
    from .config_editor import ArgsConfig, ConfigError
else:
    # In the installed layout the modules live in an anduinos_gui_maker/
    # package beside this file; in a source checkout they are siblings.
    here = Path(__file__).resolve().parent
    package_dir = here / "anduinos_gui_maker"
    sys.path.insert(0, str(package_dir if package_dir.is_dir() else here))
    import build_runner  # type: ignore[no-redef]
    import config_schema  # type: ignore[no-redef]
    import workspace  # type: ignore[no-redef]
    from config_editor import ArgsConfig, ConfigError  # type: ignore[no-redef]

DOMAIN = "anduinos-gui-maker"
DEFAULT_HELPER = "/usr/lib/anduinos-gui-maker/helper"


def locale_directory() -> str:
    """Locate compiled .mo catalogs in the source tree or installed package."""
    base = Path(__file__).resolve().parent
    candidates = (base / "locale", base.parent / "locale", Path("/usr/share/locale"))
    for candidate in candidates:
        if candidate.is_dir():
            return str(candidate)
    return str(base.parent / "locale")


gettext.bindtextdomain(DOMAIN, locale_directory())
gettext.textdomain(DOMAIN)
_ = gettext.gettext
gettext.install(DOMAIN, locale_directory())


class GuiMakerApplication(Adw.Application):
    """Application object for anduinos-gui-maker."""

    def __init__(self, options: argparse.Namespace):
        super().__init__(
            application_id="com.anduinos.GuiMaker",
            flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
        )
        self.options = options
        # Actions are window-scoped; the callbacks live on GuiMakerWindow.
        # The win.save accelerator remains registered here on the application.
        self.set_accels_for_action("win.save", ["<Control>s"])

    def do_activate(self) -> None:
        window = self.get_active_window()
        if window is None:
            window = GuiMakerWindow(self, self.options)
            self.add_window(window)
        window.present()


class GuiMakerWindow(Adw.ApplicationWindow):
    """Main preferences window."""

    def __init__(self, application: Adw.Application, options: argparse.Namespace):
        super().__init__(application=application, title=_("AnduinOS GUI Maker"))
        self.options = options
        self.entries: Dict[str, Gtk.Widget] = {}
        self.log_window: Optional[Gtk.Window] = None
        self.log_view: Optional[Gtk.TextView] = None
        self.log_tail: Optional[build_runner.LogTail] = None
        self.workspace_entry: Optional[Gtk.Entry] = None

        self.set_default_size(820, 760)
        self.toast_overlay = Adw.ToastOverlay()
        self.set_content(self.toast_overlay)

        view = Adw.ToolbarView()
        header = Adw.HeaderBar()
        view.add_top_bar(header)
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        page = Adw.PreferencesPage()
        scrolled.set_child(page)
        view.set_content(scrolled)
        self.toast_overlay.set_child(view)

        self._build_workspace_group(page)
        for section in config_schema.SECTIONS:
            group = Adw.PreferencesGroup(title=_(section.label))
            for field in section.fields:
                self._add_field(group, field)
            page.add(group)
        self._build_actions_group(page)

        self.workspace_entry.set_text(str(self._default_workspace()))
        self._load_configuration()

        for name, callback in (
            ("save", self._on_save),
            ("clone", self._on_clone),
            ("build", self._on_build),
            ("dependencies", self._on_dependencies),
        ):
            self.create_action(name, callback)

    # -- widget construction ------------------------------------------------
    def create_action(self, name: str, callback) -> None:
        action = Gio.SimpleAction.new(name, None)
        action.connect("activate", callback)
        self.add_action(action)

    def _default_workspace(self) -> Path:
        if self.options.workspace:
            return Path(self.options.workspace).expanduser()
        return Path.home() / "AnduinOS-2"

    def _build_workspace_group(self, page: Adw.PreferencesPage) -> None:
        group = Adw.PreferencesGroup(
            title=_("Workspace"),
            description=_("Configure and build AnduinOS ISO images"),
        )
        row = Adw.ActionRow(title=_("Workspace"))
        self.workspace_entry = Gtk.Entry(hexpand=True, valign=Gtk.Align.CENTER)
        self.workspace_entry.set_width_chars(48)
        row.add_suffix(self.workspace_entry)

        select_button = Gtk.Button(label=_("Select..."), valign=Gtk.Align.CENTER)
        select_button.connect("clicked", self._on_select_workspace)
        row.add_suffix(select_button)

        clone_button = Gtk.Button(label=_("Clone AnduinOS-2"), valign=Gtk.Align.CENTER)
        clone_button.connect("clicked", self._on_clone_button)
        row.add_suffix(clone_button)
        group.add(row)
        page.add(group)

    def _add_field(self, group: Adw.PreferencesGroup, field: config_schema.Field) -> None:
        label = _(field.label)
        if field.kind == "choice":
            row = Adw.ComboRow(title=label)
            row.set_model(Gtk.StringList.new(list(field.options)))
            self.entries[field.key] = row
            group.add(row)
            return
        if field.kind == "text_view":
            row = Adw.PreferencesRow(title=label)
            view = Gtk.TextView()
            view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
            scroll = Gtk.ScrolledWindow(height_request=140)
            scroll.set_child(view)
            row.set_child(scroll)
            self.entries[field.key] = view
            group.add(row)
            return

        row = Adw.ActionRow(title=label)
        entry = Gtk.Entry(valign=Gtk.Align.CENTER, hexpand=True)
        entry.set_width_chars(44)
        row.add_suffix(entry)
        self.entries[field.key] = entry

        if field.kind == "combo_entry":
            dropdown = Gtk.DropDown(valign=Gtk.Align.CENTER)
            dropdown.set_model(Gtk.StringList.new(list(field.options)))
            dropdown.connect("notify::selected", self._on_preset_selected, entry, field.options)
            row.add_suffix(dropdown)
        group.add(row)

    def _on_preset_selected(self, dropdown, _param, entry: Gtk.Entry, options) -> None:
        index = dropdown.get_selected()
        if 0 <= index < len(options):
            entry.set_text(options[index])

    def _build_actions_group(self, page: Adw.PreferencesPage) -> None:
        group = Adw.PreferencesGroup(title=_("Build"))
        switch = Adw.SwitchRow(title=_("Show build log window"))
        switch.set_active(True)
        self.log_switch = switch
        group.add(switch)

        save_button = Gtk.Button(label=_("Save configuration"), valign=Gtk.Align.CENTER)
        save_button.connect("clicked", lambda *_: self._on_save(None, None))
        row = Adw.ActionRow()
        row.add_suffix(save_button)
        group.add(row)

        deps_button = Gtk.Button(
            label=_("Install dependencies (Polkit)"), valign=Gtk.Align.CENTER
        )
        deps_button.connect("clicked", lambda *_: self._on_dependencies(None, None))
        row = Adw.ActionRow()
        row.add_suffix(deps_button)
        group.add(row)

        build_button = Gtk.Button(label=_("Build in terminal"), valign=Gtk.Align.CENTER)
        build_button.connect("clicked", lambda *_: self._on_build(None, None))
        row = Adw.ActionRow()
        row.add_suffix(build_button)
        group.add(row)
        page.add(group)

    # -- configuration ------------------------------------------------------
    def _workspace(self):
        assert self.workspace_entry is not None
        return workspace.validate_workspace(self.workspace_entry.get_text().strip())

    def _load_configuration(self) -> None:
        try:
            root = self._workspace()
        except workspace.WorkspaceError:
            self._toast(_("Workspace is missing. Clone it before building."))
            return
        config = ArgsConfig(str(root / "args.sh"))
        try:
            config.load().evaluate(config_schema.ALL_KEYS)
        except ConfigError as error:
            self._toast(str(error))
            return
        for key, widget in self.entries.items():
            value = config.values.get(key, "")
            if isinstance(widget, Adw.ComboRow):
                model = widget.get_model()
                for index in range(model.get_n_items()):
                    if model.get_item(index).get_string() == value:
                        widget.set_selected(index)
                        break
            elif isinstance(widget, Gtk.TextView):
                widget.get_buffer().set_text(value)
            else:
                widget.set_text(value)

    def _collect_updates(self) -> Dict[str, str]:
        updates: Dict[str, str] = {}
        for key, widget in self.entries.items():
            if isinstance(widget, Adw.ComboRow):
                model = widget.get_model()
                item = model.get_item(widget.get_selected())
                value = item.get_string() if item else ""
            elif isinstance(widget, Gtk.TextView):
                buffer = widget.get_buffer()
                value = buffer.get_text(buffer.get_start_iter(), buffer.get_end_iter(), False)
            else:
                value = widget.get_text()
            updates[key] = value
        return updates

    def _save(self) -> bool:
        root = self._workspace()
        config = ArgsConfig(str(root / "args.sh"))
        config.load().evaluate(config_schema.ALL_KEYS)
        config.save(self._collect_updates())
        self._toast(_("Configuration saved."))
        return True

    def _toast(self, message: str) -> None:
        self.toast_overlay.add_toast(Adw.Toast.new(message))

    # -- signal handlers ----------------------------------------------------
    def _on_save(self, _action, _parameter) -> None:
        try:
            self._save()
        except (workspace.WorkspaceError, ConfigError) as error:
            self._toast(str(error))

    def _on_select_workspace(self, _button) -> None:
        dialog = Gtk.FileDialog(title=_("Workspace"))

        def finish(dialog, result, *_args):
            try:
                folder = dialog.select_folder_finish(result)
            except GLib.Error:
                return
            if folder and self.workspace_entry:
                self.workspace_entry.set_text(folder.get_path() or "")
                self._load_configuration()

        dialog.select_folder(self, None, finish, None)

    def _on_clone_button(self, _button) -> None:
        self._on_clone(None, None)

    def _on_clone(self, _action, _parameter) -> None:
        assert self.workspace_entry is not None
        self._toast(_("Cloning AnduinOS-2 workspace..."))
        try:
            target = workspace.clone_workspace(self.workspace_entry.get_text().strip())
        except workspace.WorkspaceError as error:
            self._toast(str(error))
            return
        self.workspace_entry.set_text(str(target))
        self._load_configuration()

    def _on_dependencies(self, _action, _parameter) -> None:
        helper = Path(self.options.helper)
        if not helper.is_file():
            self._toast(_("No supported terminal emulator found"))
            return
        try:
            root = self._workspace()
            command = build_runner.dependency_helper_command(root, helper)
        except (workspace.WorkspaceError, RuntimeError) as error:
            self._toast(str(error))
            return
        build_runner.log_directory().mkdir(parents=True, exist_ok=True)
        with build_runner.dependency_log_path().open("ab") as output:
            subprocess.Popen(command, stdout=output, stderr=subprocess.STDOUT)
        self._open_log(build_runner.dependency_log_path())

    def _on_build(self, _action, _parameter) -> None:
        try:
            self._save()
            root = self._workspace()
            command = build_runner.terminal_build_command(root, self.options.terminal)
        except (workspace.WorkspaceError, ConfigError, RuntimeError) as error:
            self._toast(str(error))
            return
        build_runner.log_directory().mkdir(parents=True, exist_ok=True)
        build_runner.build_log_path().write_bytes(b"")
        subprocess.Popen(command)
        self._toast(_("Build started. Follow the log for progress."))
        if self.log_switch.get_active():
            self._open_log(build_runner.build_log_path())

    def _open_log(self, path: Path) -> None:
        if self.log_window is None:
            window = Adw.ApplicationWindow(
                application=self.get_application(), title=_("Build log")
            )
            window.set_default_size(800, 520)
            view = Gtk.TextView(editable=False, monospace=True)
            view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
            scroll = Gtk.ScrolledWindow()
            scroll.set_child(view)
            window.set_content(scroll)
            window.connect("close-request", self._on_log_closed)
            self.log_window = window
            self.log_view = view
        self.log_tail = build_runner.LogTail(path)
        self.log_window.present()
        GLib.timeout_add(500, self._tail_log)

    def _on_log_closed(self, *_args) -> bool:
        self.log_tail = None
        self.log_window = None
        self.log_view = None
        return False

    def _tail_log(self) -> bool:
        if self.log_tail is None or self.log_view is None:
            return False
        chunk = self.log_tail.read()
        if chunk:
            buffer = self.log_view.get_buffer()
            buffer.insert(buffer.get_end_iter(), chunk)
        return True


def parse_arguments(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=_("Configure and build AnduinOS ISO images"))
    parser.add_argument("--workspace", help="Path to an AnduinOS-2 workspace")
    parser.add_argument("--helper", default=DEFAULT_HELPER, help="Polkit helper path")
    parser.add_argument("--terminal", help="Terminal emulator command")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    application = GuiMakerApplication(parse_arguments(argv))
    return application.run()


if __name__ == "__main__":
    raise SystemExit(main())

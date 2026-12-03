# anduinos-gui-maker

A GTK 4 + Libadwaita configuration frontend for the standard
[AnduinOS-2](https://github.com/AiursoftWeb/AnduinOS-2) ISO build pipeline.

This package lives in `AnduinOS-Packages`, not in `AnduinOS-2`. It never patches
the build repository: it selects a workspace, edits `args.sh`, and invokes the
upstream `makefile`. Metapackage selection, chroot stages, host checks and ISO
assembly remain exactly as upstream defines them.

## Architecture

```
anduinos-gui-maker (this package)
  |-- edits <workspace>/args.sh              (in place, with a .bak copy)
  |-- clones AnduinOS-2 with plain git       (only when no workspace is present)
  |-- builds: terminal session -> make current in <workspace>
  `-- installs dependencies: pkexec -> Polkit helper -> apt-get
```

No package toggles, no chroot or pre-ISO hooks, no `--resume` stage markers and
no persistent apt cache are added to the build pipeline. The GUI has no
password entry: privileged dependency installation is authorized by Polkit and
the ISO build runs in a normal terminal session with upstream `sudo` behavior.

### UI toolkit

`src/anduinos_gui_maker.py` requires `Gtk 4.0` and `Adw 1`, and uses
`Adw.ApplicationWindow`, `Adw.PreferencesPage`, `Adw.PreferencesGroup`,
`Adw.ActionRow`, `Adw.SwitchRow` and `Adw.ComboRow`. There is no GTK 3 code, no
`Gtk.Notebook`, no `Gtk.Statusbar` and no blocking `dialog.run()`.

### Localization

`gettext` is the only translation mechanism. The application calls
`gettext.install()` and therefore follows the desktop session locale; there is
no in-app language selector and no JSON locale loader.

* `po/anduinos-gui-maker.pot` — template extracted from the source strings.
* `po/<code>.po` — complete catalogs for all 29 languages in the AnduinOS
  language policy (28 translations plus the `en_US` source catalog).
* `compile-locales.sh` — compiles every catalog to
  `locale/<code>/LC_MESSAGES/anduinos-gui-maker.mo` with `msgfmt --check`.
* `data/com.anduinos.GuiMaker.desktop` and
  `data/com.anduinos.GuiMaker.policy` — `Name[lang]` / `Comment[lang]` and
  `xml:lang` descriptions and messages for all 29 languages.

`tools/generate_locales.py` regenerates the template, catalogs and localized
assets after UI strings change. Generated files are committed so that
`apkg lint`, `apkg test` and upstream `lib/verify-localizations.py` work
without running the generator.

## Running from source

Requirements: `python3`, `python3-gi`, `gir1.2-gtk-4.0`, `gir1.2-adw-1`,
`git`, `make`, a terminal emulator, and (for the Polkit action) `polkitd`.

```bash
PYTHONPATH=src python3 src/anduinos_gui_maker.py --workspace ~/AnduinOS-2
```

`--helper` overrides the installed Polkit helper path for development.
`--terminal` overrides the detected terminal emulator.

## Packaging

The declarative project file is `anduinos-gui-maker.aosproj`. `build.sh`
compiles locales and stages the Python modules and helper into `obj/usr/`; it
never deletes the apkg-owned `obj/<suite>_<arch>/` staging trees. It does not
use `dpkg-deb`, PyInstaller or `pip --break-system-packages`. The installed
launcher runs `python3 -m anduinos_gui_maker.anduinos_gui_maker` with the
package root on `PYTHONPATH`, so relative imports resolve in the installed
layout; direct script execution remains supported.

```bash
apkg lint
apkg test --profile anduinos-package-release-test
apkg build --all
```

Copy this directory into `AnduinOS-Packages/anduinos-gui-maker` and add the job
from `ci/gitlab-ci.yml.snippet` to the root `.gitlab-ci.yml`. The existing
`lint-all`, `test-all`, `verify-ci-package-needs` and `verify-localizations`
jobs discover the package automatically through `*.aosproj`, `*/po/*.pot`,
desktop files and PolicyKit files.

## GitHub Actions

`.github/workflows/cl.yml` builds the same package matrix on GitHub. It
installs .NET 10 and the `Aiursoft.Apkg.Client` tool, runs the unit tests,
executes `apkg build --all`, and uploads `bin/*.deb` plus `bin/SHA256SUMS` as
an artifact. It does not publish a GitHub Release or push packages anywhere;
publishing to the Apkg repository is still handled by the GitLab pipeline.

The workflow caches reusable inputs between runs:

* the pinned `Aiursoft.Apkg.Client` tool, its shims and NuGet packages;
* compiled `locale/` catalogs, keyed by the hash of `po/*.po`;
* staged `obj/usr/` inputs, keyed by the hash of `src/*.py`, `data/helper` and
  `build.sh`.

`compile-locales.sh` and `build.sh` write hash stamps under `obj/` and skip
work when the inputs are unchanged. apt packages are installed only when
`msgfmt` is missing. The apkg-owned `obj/<suite>_<arch>/` trees are never
cached or deleted by the prebuild step.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The suite checks args.sh editing safety, schema coverage, gettext catalog and
inline localization completeness, GTK 4 / Libadwaita usage, absence of password
handling and upstream pipeline modifications, workspace validation and the
Polkit path restriction.

## Security notes

* The helper accepts a workspace only inside the invoking user's home
  directory, using `PKEXEC_UID`; it rejects symlinks for critical files.
* The helper enforces the host/target suite rule before touching packages.
* `apt-get update` and `apt-get install` failures are propagated, never
  silenced.
* The build itself is started with `make current` as the normal user, so
  `make bootstrap` host/OS checks and `build.sh` privilege calls are preserved.

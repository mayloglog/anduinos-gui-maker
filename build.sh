#!/bin/bash
# Stage the pure-Python GTK 4 application into obj/usr for apkg.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ARCH="${1:-amd64}"

if [[ -f "$SCRIPT_DIR/../lib/build-guards.sh" ]]; then
    # shellcheck source=/dev/null
    source "$SCRIPT_DIR/../lib/build-guards.sh"
fi

echo "Preparing gettext catalogs..."
bash "$SCRIPT_DIR/compile-locales.sh"

echo "Staging anduinos-gui-maker for architecture: $ARCH"
# apkg owns obj/<suite>_<arch> and creates DEBIAN/ there before prebuild runs.
# Never delete the whole obj/ directory here; only refresh our own inputs.
BIN_DIR="$SCRIPT_DIR/obj/usr/bin"
LIB_DIR="$SCRIPT_DIR/obj/usr/lib/anduinos-gui-maker"
STAGE_STAMP="$SCRIPT_DIR/obj/stage-cache-key"

mkdir -p "$SCRIPT_DIR/obj"

stage_key="$(
python3 - "$SCRIPT_DIR" <<'PY'
import hashlib
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
files = sorted(root.joinpath("src").glob("*.py"))
files += [root / "data" / "helper", root / "build.sh"]
digest = hashlib.sha256()
for path in files:
    digest.update(path.relative_to(root).as_posix().encode("utf-8"))
    digest.update(path.read_bytes())
print(digest.hexdigest())
PY
)"

if [[ -f "$STAGE_STAMP" && "$(cat "$STAGE_STAMP")" == "$stage_key" ]] \
    && [[ -f "$BIN_DIR/anduinos-gui-maker" ]] && [[ -f "$LIB_DIR/helper" ]]; then
    echo "Staged inputs are unchanged; reusing obj/usr."
else
    rm -rf "$SCRIPT_DIR/obj/usr"
    mkdir -p "$BIN_DIR" "$LIB_DIR"

    cp "$SCRIPT_DIR/src/anduinos_gui_maker.py" "$LIB_DIR/anduinos_gui_maker.py"
    mkdir -p "$LIB_DIR/anduinos_gui_maker"
    cp "$SCRIPT_DIR/src/"*.py "$LIB_DIR/anduinos_gui_maker/"
    cp "$SCRIPT_DIR/data/helper" "$LIB_DIR/helper"
    chmod 0755 "$LIB_DIR/helper"

    cat > "$BIN_DIR/anduinos-gui-maker" <<'EOF'
#!/bin/sh
# Run as a package module so relative imports resolve in the installed layout.
INSTALL_DIR=/usr/lib/anduinos-gui-maker
PYTHONPATH="$INSTALL_DIR${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONPATH
exec /usr/bin/python3 -m anduinos_gui_maker.anduinos_gui_maker "$@"
EOF
    chmod 0755 "$BIN_DIR/anduinos-gui-maker"
    printf '%s' "$stage_key" > "$STAGE_STAMP"
fi

echo "Staged files:"
find "$SCRIPT_DIR/obj/usr" -type f | sed "s|$SCRIPT_DIR/||"

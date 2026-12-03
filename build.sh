#!/bin/bash
# Stage the pure-Python GTK 4 application into obj/ for apkg.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ARCH="${1:-amd64}"

if [[ -f "$SCRIPT_DIR/../lib/build-guards.sh" ]]; then
    # shellcheck source=/dev/null
    source "$SCRIPT_DIR/../lib/build-guards.sh"
fi

echo "Compiling gettext catalogs..."
bash "$SCRIPT_DIR/compile-locales.sh"

echo "Staging anduinos-gui-maker for architecture: $ARCH"
# apkg owns obj/<suite>_<arch> and creates DEBIAN/ there before prebuild runs.
# Never delete the whole obj/ directory here; only refresh our own inputs.
BIN_DIR="$SCRIPT_DIR/obj/usr/bin"
LIB_DIR="$SCRIPT_DIR/obj/usr/lib/anduinos-gui-maker"
rm -rf "$SCRIPT_DIR/obj/usr"
mkdir -p "$BIN_DIR" "$LIB_DIR"

cp "$SCRIPT_DIR/src/anduinos_gui_maker.py" "$LIB_DIR/anduinos_gui_maker.py"
mkdir -p "$LIB_DIR/anduinos_gui_maker"
cp "$SCRIPT_DIR/src/"*.py "$LIB_DIR/anduinos_gui_maker/"
cp "$SCRIPT_DIR/data/helper" "$LIB_DIR/helper"
chmod 0755 "$LIB_DIR/helper"

cat > "$BIN_DIR/anduinos-gui-maker" <<'EOF'
#!/bin/sh
exec /usr/bin/python3 /usr/lib/anduinos-gui-maker/anduinos_gui_maker.py "$@"
EOF
chmod 0755 "$BIN_DIR/anduinos-gui-maker"

echo "Staged files:"
find "$SCRIPT_DIR/obj" -type f | sed "s|$SCRIPT_DIR/||"

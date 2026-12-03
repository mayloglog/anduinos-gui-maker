#!/usr/bin/env bash
# Compile gettext catalogs under po/ into locale/<code>/LC_MESSAGES/.mo.
# A hash stamp lets repeated builds reuse catalogs when po/ did not change.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PO_DIR="$SCRIPT_DIR/po"
OUT_DIR="$SCRIPT_DIR/locale"
DOMAIN="anduinos-gui-maker"
STAMP="$SCRIPT_DIR/obj/locale-cache-key"

mkdir -p "$SCRIPT_DIR/obj"

cache_key="$(
python3 - "$PO_DIR" <<'PY'
import hashlib
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
digest = hashlib.sha256()
for path in sorted(root.glob("*.po")):
    digest.update(path.name.encode("utf-8"))
    digest.update(path.read_bytes())
print(digest.hexdigest())
PY
)"

if [[ -f "$STAMP" && "$(cat "$STAMP")" == "$cache_key" ]]; then
    complete=1
    for po in "$PO_DIR"/*.po; do
        [[ -e "$po" ]] || continue
        locale_name="$(basename "$po" .po)"
        mo="$OUT_DIR/$locale_name/LC_MESSAGES/$DOMAIN.mo"
        [[ -f "$mo" ]] || { complete=0; break; }
    done
    if [[ "$complete" -eq 1 ]]; then
        echo "Locales are unchanged; reusing compiled catalogs."
        exit 0
    fi
fi

rm -rf "$OUT_DIR"

for po in "$PO_DIR"/*.po; do
    [[ -e "$po" ]] || continue
    locale_name="$(basename "$po" .po)"
    target="$OUT_DIR/$locale_name/LC_MESSAGES"
    mkdir -p "$target"
    msgfmt --check --check-format "$po" -o "$target/$DOMAIN.mo"
    echo "  $locale_name -> $target/$DOMAIN.mo"
done

printf '%s' "$cache_key" > "$STAMP"
echo "Compiled $(find "$PO_DIR" -maxdepth 1 -name '*.po' | wc -l) locales."

#!/usr/bin/env bash
# Compile every gettext catalog under po/ into locale/<code>/LC_MESSAGES/.mo.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PO_DIR="$SCRIPT_DIR/po"
OUT_DIR="$SCRIPT_DIR/locale"
DOMAIN="anduinos-gui-maker"

rm -rf "$OUT_DIR"

for po in "$PO_DIR"/*.po; do
    [[ -e "$po" ]] || continue
    locale_name="$(basename "$po" .po)"
    target="$OUT_DIR/$locale_name/LC_MESSAGES"
    mkdir -p "$target"
    msgfmt --check --check-format "$po" -o "$target/$DOMAIN.mo"
    echo "  $locale_name -> $target/$DOMAIN.mo"
done

echo "Compiled $(find "$PO_DIR" -maxdepth 1 -name '*.po' | wc -l) locales."

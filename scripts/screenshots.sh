#!/usr/bin/env bash
# Rebuild the README screenshots from the synthetic demo user. Needs Google Chrome (or set CHROME=...).
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
PYTHONPATH=src python3 -m claude_wrapped demo -o "$TMP/wrapped.html" >/dev/null
shot() { "$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
           --virtual-time-budget=2000 --window-size="$2" --screenshot="docs/img/$1.png" "$3" >/dev/null 2>&1; }
mkdir -p docs/img
for c in hero volume rhythm streaks claude i-chain; do shot "$c" 1280,800 "file://$TMP/wrapped.html#only=$c"; done
shot fluency 1280,900 "file://$TMP/wrapped.html#only=fluency"
shot coach 1280,1250 "file://$TMP/wrapped.html#only=coach"
sed 's/width="1080" height="1350"/width="540" height="675"/' "$TMP/wrapped-share.svg" \
  | { printf '<body style="margin:0;background:#111113">'; cat; } > "$TMP/card.html"
shot share-card 540,675 "file://$TMP/card.html"
{ printf '<body style="margin:0;display:flex;gap:10px;background:#888">'
  for c in hero records claude; do printf '<iframe src="wrapped.html#only=%s" width="390" height="844" style="border:0"></iframe>' "$c"; done
} > "$TMP/mobile.html"
shot mobile 1190,844 "file://$TMP/mobile.html"
ls docs/img

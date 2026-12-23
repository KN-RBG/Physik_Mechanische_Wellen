#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
mkdir -p /tmp/mw08-x /tmp/mw08-cache /tmp/mw08-mpl /tmp/mw08-fontcache
export XDG_CACHE_HOME=/tmp/mw08-cache MPLCONFIGDIR=/tmp/mw08-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cat >/tmp/mw08-fonts.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir>
<dir>/usr/share/fonts/truetype/liberation2</dir>
<cachedir>/tmp/mw08-fontcache</cachedir>
<alias><family>Arial</family><prefer><family>Liberation Sans</family><family>DejaVu Sans</family></prefer></alias>
<alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML
export FONTCONFIG_FILE=/tmp/mw08-fonts.conf
export XAUTHORITY=/tmp/mw08-x/Xauthority
export MW08_DISPLAY=${MW08_DISPLAY:-128}
export DISPLAY=127.0.0.1:$MW08_DISPLAY
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :$MW08_DISPLAY -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-wellen/08/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-wellen/08/test_gui.py > kapitel-wellen/08/gui-tests.log 2>&1

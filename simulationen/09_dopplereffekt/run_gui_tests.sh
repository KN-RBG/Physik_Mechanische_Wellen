#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
mkdir -p /tmp/mw09-x /tmp/mw09-cache /tmp/mw09-mpl /tmp/mw09-fontcache
export XDG_CACHE_HOME=/tmp/mw09-cache MPLCONFIGDIR=/tmp/mw09-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/mw09-x/Xauthority DISPLAY=127.0.0.1:129 FONTCONFIG_FILE="$PWD/kapitel-wellen/09/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :129 -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-wellen/09/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-wellen/09/test_gui.py > kapitel-wellen/09/gui-tests.log 2>&1

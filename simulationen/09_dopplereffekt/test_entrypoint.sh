#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
mkdir -p /tmp/mw09-entry-x /tmp/mw09-cache /tmp/mw09-mpl /tmp/mw09-fontcache
export XDG_CACHE_HOME=/tmp/mw09-cache MPLCONFIGDIR=/tmp/mw09-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/mw09-entry-x/Xauthority DISPLAY=127.0.0.1:130 FONTCONFIG_FILE="$PWD/kapitel-wellen/09/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY";cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :130 -screen 0 1366x768x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > /tmp/mw09-entry-x/xvfb.log 2>&1 & xp=$!
trap 'kill "$app" "$xp" 2>/dev/null || true' EXIT
sleep 2
python kapitel-wellen/09/09_Akustischer_Dopplereffekt.py >/tmp/mw09-entry-x/app.log 2>&1 & app=$!
for i in {1..15};do
 if xwininfo -root -tree 2>/dev/null | grep -q 'Akustischer Dopplereffekt'; then
   xwininfo -root -tree | grep 'Akustischer Dopplereffekt'; kill -0 "$app"; echo 'PASS: standalone .py entry point opens its actual Tk window.'; exit 0
 fi
 sleep 1
done
cat /tmp/mw09-entry-x/app.log
exit 1

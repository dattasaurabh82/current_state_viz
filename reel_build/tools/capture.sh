#!/bin/bash
# Takes the screenshots of the two sites that the reel cuts from.
# Run from the repo folder: bash reel_build/tools/capture.sh
# Each picture is drawn by Chrome without a window. "m" is the phone layout (1080 x 1920), "d" the desktop one (2880 x 1800).

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT="$(cd "$(dirname "$0")/.." && pwd)/assets/screens"
VIZ="https://current-state-viz.onrender.com/2026/"
PLAYER="https://current-state-browser.onrender.com/"
PROFILE="$(mktemp -d)"
mkdir -p "$OUT"

shot() { # name, layout, url
  local size="540,960"
  [ "$2" = "d" ] && size="1440,900"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --no-first-run --no-default-browser-check \
    --user-data-dir="$PROFILE" --force-device-scale-factor=2 --window-size="$size" \
    --virtual-time-budget=12000 --screenshot="$OUT/$1_$2.png" "$3" >/dev/null 2>&1
  [ -s "$OUT/$1_$2.png" ] && echo "ok   $1_$2" || echo "FAIL $1_$2"
}

for layout in m d; do
  shot viz_all "$layout" "${VIZ}?day=none"
  shot viz_tension "$layout" "${VIZ}?day=none&mood=gentle_tension"
  shot viz_hope "$layout" "${VIZ}?day=none&mood=cautious_hope"
  for day in 2026-03-02 2026-04-03 2026-06-16 2026-10-17 2026-11-05; do
    shot "viz_day_$day" "$layout" "${VIZ}?day=$day"
  done
  for day in 2026-02-08 2026-03-02 2026-04-03 2026-06-16 2026-08-26 2026-10-17 2026-11-05 2026-12-24; do
    shot "player_$day" "$layout" "${PLAYER}?date=$day"
  done
done
rm -rf "$PROFILE"

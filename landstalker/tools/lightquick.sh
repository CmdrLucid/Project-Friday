#!/bin/bash
# lightquick.sh [RECIPE ...] : LIGHT SHAPE CHANGES WITHOUT A BUILD (LK_LTDATABIN v1, 2026-12-04, user: 'schneller pruefen ... ohne immer komplett neu bauen').
# 1. runs the given Blender recipes (remake/recipes/<name>.py via remake/tools/build_asset.py, e.g. proxy_ship_493 sail_493; they write data/proxies/*.obj),
# 2. writes the light data file from data/light_proxies.json + data/proxies/*.obj (tools/patch_lights.py --data-bin; only new / changed OBJ files are computed,
#    the rest comes from the build cache): default ~/Project-Friday-Test/lktest/lightquick/light.bin, env LIGHTDATA=<file> = another one.
# A game started with LANDSTALKER_LIGHTDATA=<that file> (~/Project-Friday-Test/Landstalker_Lichttest.sh, or tools/lightspot.py for pictures) reads it at start and
# again within a quarter second whenever it changes: the room's light is rebuilt in place.  The normal game (variable unset) uses its built-in tables.
# LIGHTSPOT_PARK=<dir of 'tools/lightspot.py DIR ROOM:X,Y --park'>: afterwards wait for the parked games' new pictures (DIR/now_h<hour>.png).
# Not covered (needs a build): changes to the light CODE (tools/patch_*.py), data/plants.json, data/object_blocks.json; unpaint tile changes show after a room change.
set -o pipefail
cd "$(dirname "$0")/.." || exit 1
OUT=${LIGHTDATA:-$HOME/Project-Friday-Test/lktest/lightquick/light.bin}
mkdir -p "$(dirname "$OUT")" || exit 1
for r in "$@"; do
  echo "lightquick: Blender recipe $r ..."
  python3 ../remake/tools/build_asset.py "$r" | tail -3 || { echo "lightquick: recipe $r FAILED"; exit 1; }
done
echo "lightquick: writing the light data file ..."
S=$(date +%s)
python3 tools/patch_lights.py --data-bin "$OUT" > "$OUT.log" 2>&1 || { tail -15 "$OUT.log"; echo "lightquick: FAILED"; exit 1; }
grep -E 'light data file' "$OUT.log"
echo "lightquick: done in $(( $(date +%s) - S )) s; a running game with LANDSTALKER_LIGHTDATA=$OUT shows it within a quarter second"
if [ -n "$LIGHTSPOT_PARK" ]; then
  echo "lightquick: waiting for the parked games' pictures ($LIGHTSPOT_PARK) ..."
  LANDSTALKER_LIGHTDATA="$OUT" python3 tools/lightspot.py "$LIGHTSPOT_PARK" --grab
fi

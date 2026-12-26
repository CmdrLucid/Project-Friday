#!/bin/bash
# land.sh auto | whole | ROOM,ROOM.. [ASSETS]   -- the island after a change of an outdoor room (guide: remake/LAND.md)
#   auto  = only the land round the rooms whose files changed since the land was made (about a minute a room, 2 s if nothing changed)
#   468,630 = only round these rooms (after a change auto does not see: models, land_<area>.json, landscape.py)
#   whole = the whole island (13 to 20 min; before a release, when the map gets larger, after a change of landscape.py that is meant for everywhere)
# ASSETS = asset folder (default LANDSTALKER_REMAKE_ASSETS, else the live one ~/.landstalker_remake/assets).  Keeps the land before in <ASSETS>/../land_before (live) or <ASSETS>/land_before and says at the end what is different.
set -o pipefail; cd "$(dirname "$0")/.." || exit 1
W="$1"; [ -n "$W" ] || { sed -n '2,6p' "$0"; exit 1; }
LIVE="$HOME/.landstalker_remake/assets"; export LANDSTALKER_REMAKE_ASSETS="${2:-${LANDSTALKER_REMAKE_ASSETS:-$LIVE}}" PYTHONHASHSEED=0; A="$LANDSTALKER_REMAKE_ASSETS"; unset LAND_TRIAL LAND_PART
PY="${LAND_PYTHON:-$HOME/Project-Friday-Test/hdvenv/bin/python3}"; [ -x "$PY" ] || PY=python3
V="$A/land_before"; [ "$A" = "$LIVE" ] && V="$HOME/.landstalker_remake/land_before"
[ "$W" = whole ] || export LAND_PART="$W"
[ -f "$A/landscape/insel.json" ] && { rm -rf "$V"; cp -r "$A/landscape" "$V" || exit 1; }
echo "Land: $W in $A"; t=$(date +%s)
"$PY" tools/slot.py land nice -n 5 "$PY" -u tools/landscape.py insel 2>&1 | tee "$V.log" | grep --line-buffered -E '^==|landscape: (made new|window|at the seam|nothing|the map|this land|CHECK|under his feet)|set into|Error|Traceback' | cut -c1-230
c=${PIPESTATUS[0]}; echo "Ende $c nach $(( $(date +%s) - t )) s, Protokoll $V.log"; [ $c = 0 ] || exit $c
[ -d "$V" ] && "$PY" tools/land_compare.py "$V" "$A/landscape" insel

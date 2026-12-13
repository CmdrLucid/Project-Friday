#!/bin/bash
# lightshots.sh REC OUTDIR FRAMES [BIN] : replay a user recording (~/Project-Friday-Test/aufnahmen/rec_<t>) with its options and save, Lighting On, pictures of the given frames
# into OUTDIR; extra env via EXTRA="LANDSTALKER_DAYTIME=15 ...".  Since 2026-11-12 (CPU light removed) the light exists only on the GPU: default = a HIDDEN WINDOW
# (real time, GL context) and the presented pictures OUTDIR/present_FRAME_gpu.png (960 x 600); HEADLESS=1 = the old headless run (shot_FRAME_w358.png, UNLIT picture:
# only for game logic / menus).
# Checkpoints of the run go to OUTDIR/check.chk (compare columns 1-4 with REC.chk: the replay must stay in sync).
# Example: EXTRA="LANDSTALKER_LIGHTING=0" tools/lightshots.sh ~/Project-Friday-Test/aufnahmen/rec_20261103_2114 /tmp/off 1300,1900
#          then tools/contactsheet.py --ratio /tmp/off/shot_001900_w358.png /tmp/on/shot_001900_w358.png /tmp/r.png
# The shader bar (Options > Shader) closes itself after SHBAUTO ms (default 300): its keys are not in a recording, it waited forever (rec_20261210_0400, 2026-12-13).
# NOCRT=1 = sharp picture filter. Local test aid only (ROM + recordings stay on the Deck).
R=$1; O=$2; F=$3; B=${4:-build/landstalker}; ROM=/home/deck/Documents/NonSteamGames/landstalker/landstalker.md
cd "$(dirname "$0")/.." || exit 1
T=$(basename "$R" | sed 's/^rec_//')
last=$(echo "$F" | tr , '\n' | sort -n | tail -1)
QS=$(grep -h QSPLAY "$R.cfg" 2>/dev/null | cut -d= -f2)
rm -rf "$O"; mkdir -p "$O/home"; cp ~/Project-Friday-Test/aufnahmen/opts_$T/.landstalker_* "$O/home/" 2>/dev/null; echo 1 > "$O/home/.landstalker_lighting"
# NOCRT=1: picture filter 0 (sharp) instead of the recorded one (CRT hides single-pixel light errors)
[ -n "$NOCRT" ] && [ -f "$O/home/.landstalker_display" ] && awk '{ $2 = 0; print }' "$O/home/.landstalker_display" > "$O/home/d" && mv "$O/home/d" "$O/home/.landstalker_display"
# FILTER=n: picture filter n instead of the recorded one (0 sharp, 1 scanlines, 2 CRT, 3 CRT Pro, 4 CRT curved)
[ -n "$FILTER" ] && [ -f "$O/home/.landstalker_display" ] && awk -v f="$FILTER" '{ $2 = f; print }' "$O/home/.landstalker_display" > "$O/home/d" && mv "$O/home/d" "$O/home/.landstalker_display"
cp ~/Project-Friday-Test/aufnahmen/save_$T.srm "$O/s.srm" || exit 1
echo "lightshots: $R frames $F -> $O"
env -i $EXTRA PATH=$PATH HOME=$O/home $(grep -h -o 'LANDSTALKER_[A-Z_]*=[^ ]*' "$R.cfg" | grep -v QSPLAY) ${QS:+LANDSTALKER_QSPLAY=$QS} GENRECOMP_INPUTSCRIPT=$R.txt GENRECOMP_CHECKLOG=$O/check.chk \
  LANDSTALKER_SAVE=$O/s.srm LANDSTALKER_SHOT_DIR=$O \
  $( [ -n "$HEADLESS" ] && echo "LANDSTALKER_SHOT=$F LANDSTALKER_SHOT_SCALE=2" || echo "LANDSTALKER_SHBAUTO=${SHBAUTO:-300} LANDSTALKER_PRESENT_SHOT=$F LANDSTALKER_HIDDEN=1 LANDSTALKER_NOFOCUSPAUSE=1 SDL_AUDIODRIVER=dummy DISPLAY=$DISPLAY WAYLAND_DISPLAY=$WAYLAND_DISPLAY XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR" ) \
  "$B" $( [ -n "$HEADLESS" ] && echo --headless ) --frames $((last + 5)) $ROM > "$O/out.log" 2>&1
echo "lightshots: done, $(ls "$O"/shot_* "$O"/present_* 2>/dev/null | wc -l) shots; sync: $(diff <(awk -v L=$last '$1 <= L {print $1,$2,$3,$4}' "$R.chk") <(awk '{print $1,$2,$3,$4}' "$O/check.chk") >/dev/null && echo exact || echo DIFFERS)"

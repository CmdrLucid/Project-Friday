#!/bin/bash
# The 3D remake (work in progress), started from the title screen of the classic game (REMAKE picked, landstalker/tools/patch_titlepick.py) or by hand.
# start_remake.sh [command line of the classic game]: shows the four slots of the remake (godot/slots.gd); 'Back to the title screen' there or in the pause box ends Godot with code 10, then the classic game starts again.
cd "$(dirname "$0")/.." || exit
R="$PWD"; CLASSIC_DIR="$R/landstalker"
GODOT="${LANDSTALKER_GODOT:-$HOME/.local/bin/godot}"
[ -x "$GODOT" ] || { echo "Godot not found: $GODOT"; exit 1; }
export LANDSTALKER_GODOT_MODS="${LANDSTALKER_GODOT_MODS:-$CLASSIC_DIR/Mods}"
[ $# -gt 0 ] && export LANDSTALKER_REMAKE_BACK=1                    # there is a title screen to go back to
FULL=""; [ "$(cat "$HOME/.landstalker_fullscreen" 2>/dev/null)" = 1 ] && FULL="--fullscreen"      # as the classic game is set
"$GODOT" --path remake/godot $FULL res://slots.tscn
if [ $? = 10 ] && [ $# -gt 0 ]; then
  cd "$CLASSIC_DIR" || exit
  python3 tools/musicmod.py build/lang "$LANDSTALKER_GODOT_MODS" || echo "musicmod: own songs not brought up to date (the game starts anyway)"      # songs chosen in the menu of the remake (page Mods)
  exec "$@"
fi

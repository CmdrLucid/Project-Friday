#!/bin/bash
# zeige.sh OUT.png PER WIDTH HEIGHT TURN file.glb .. : figures side by side in the engine
o=$1; per=$2; W=$3; H=$4; d=$5; shift 5; LISTE=$(echo "$@" | tr ' ' ',') JE=$per DREH=$d OUTPNG=$o timeout 300 python3 ~/ProjectL/remake/tools/slot.py godot timeout 100 gamescope --backend headless -W $W -H $H -r 999 -- timeout 90 ~/.local/bin/godot --path ~/ProjectL/remake/godot --resolution ${W}x$H --script $HOME/Project-Friday-Test/lktest/dorf_mix05/kopf.gd 2>&1 | grep -E 'fehlt|SCRIPT ERR'

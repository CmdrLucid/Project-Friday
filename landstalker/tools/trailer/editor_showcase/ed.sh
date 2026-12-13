#!/bin/bash
# editor video run (isolated copy): $1 = steps, $2 = raw video file
W=/home/deck/.landstalker_trailer/editor/run
cd $W || exit 1
env -i PATH=$PATH HOME=$W SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy LANDSTALKER_ROOMEDIT=1 LANDSTALKER_WSOPEN=200 LANDSTALKER_WSTAB=5 LANDSTALKER_RESIZE=1920x1080 LANDSTALKER_SHOT_DIR=$W LANDSTALKER_REVIDEO="$2" LANDSTALKER_RESCRIPT="$1" timeout 900 $W/build/landstalker --frames 1200 /home/deck/Documents/NonSteamGames/landstalker/landstalker.md > $W/out.log 2>&1
grep 'revideo\|unknown' $W/out.log | head -3

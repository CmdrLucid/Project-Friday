#!/bin/bash
# game clip of the showcase room: $1 name, $2 goto, $3 extra input lines (\n separated), $4 first frame, $5 last frame
V=/home/deck/.landstalker_trailer/editor; O=$V/$1; G=/home/deck/ProjectL/landstalker
rm -rf $O; mkdir -p $O/home; cp ~/Project-Friday-Test/aufnahmen/opts_20261209_2017/.landstalker_* $O/home/ 2>/dev/null; echo en > $O/home/.landstalker_lang; echo 1 > $O/home/.landstalker_lighting; echo 1 > $O/home/.landstalker_gpu
cp ~/Project-Friday-Test/aufnahmen/save_20261209_2017.srm $O/s.srm
awk '$1 < 476' ~/Project-Friday-Test/aufnahmen/rec_20261209_2017.txt > $O/in.txt; echo "476 0000" >> $O/in.txt; printf "$3" >> $O/in.txt
F=$(seq -s, $4 $5)
cd $G && env -i PATH=$PATH HOME=$O/home LANDSTALKER_WIDE=39 LANDSTALKER_TALL=1 LANDSTALKER_NATIVEPACE=1 LANDSTALKER_CENTRE=1 LANDSTALKER_QSPLAY=p1989 GENRECOMP_INPUTSCRIPT=$O/in.txt LANDSTALKER_SAVE=$O/s.srm LANDSTALKER_ORTEST=476:$V/game_room.json LANDSTALKER_GOTO="$2" LANDSTALKER_GOTO_FROM=640 LANDSTALKER_SHOT_DIR=$O LANDSTALKER_PRESENT_SHOT=$F LANDSTALKER_WINSIZE=1920x1080 LANDSTALKER_HIDDEN=1 LANDSTALKER_NOFOCUSPAUSE=1 SDL_AUDIODRIVER=dummy LANDSTALKER_GL5_MAXMS=1000 LANDSTALKER_GPULT_MAXMS=1000 DISPLAY=$DISPLAY WAYLAND_DISPLAY=$WAYLAND_DISPLAY XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR build/landstalker --frames $(( $5 + 3 )) /home/deck/Documents/NonSteamGames/landstalker/landstalker.md > $O/out.log 2>&1
n=$(ls $O/present_*_gpu.png 2>/dev/null | wc -l); echo "$1: $n pictures $(grep -c 'Lighting off' $O/out.log) light-off lines"
ls $O/present_*_gpu.png | sort > $O/list.txt
ffmpeg -loglevel error -y -framerate 60 -pattern_type glob -i "$O/present_*_gpu.png" -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2" -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p $V/$1.mp4 && rm -f $O/present_*_gpu.png
ls -la $V/$1.mp4

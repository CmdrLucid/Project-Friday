#!/bin/bash
# run3.sh [TAG] : sculpt3.py (Blender) -> WORK/fig4.obj, projection check against the drawn mask, compare picture beside the Magnific reference
# WORK = ~/Project-Friday-Test/lktest/fig493 (mask.json from mask.py, ref/magnific.jpg = the user's picture); local only
W=$HOME/Project-Friday-Test/lktest/fig493; H=$(cd "$(dirname "$0")" && pwd); T=${1:-v4}
FIG_OUT=$W/fig4.obj flatpak run --filesystem=home org.blender.Blender -b --python "$H/sculpt3.py" > "$W/sculpt3.log" 2>&1
grep -q "sculpt done" "$W/sculpt3.log" || { grep -i -E "error|Traceback|line" "$W/sculpt3.log" | tail -15; exit 1; }
grep '^part' "$W/sculpt3.log"
python3 - "$W" <<'P'
import sys, json; W = sys.argv[1]; sys.argv = ["x", W]
exec(open("/home/deck/ProjectL/remake/recipes/figurehead_493/fig.py").read().split("if __name__")[0])
mask = {(u, v) for u, v, k in json.load(open(W + "/mask.json"))}; V, F = load(W + "/fig4.obj"); c = cover(V, F)
print("drawn %d cov %d outside %d missed %d IoU %.3f" % (len(mask), len(c), len(c - mask), len(mask - c), len(c & mask) / len(c | mask)))
P
~/Project-Friday-Test/hdvenv/bin/python "$H/compare.py" "$W" "$W/fig4.obj" "$W/cmp_$T.png"

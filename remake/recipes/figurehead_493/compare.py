#!/usr/bin/env python3
"""compare.py WORKDIR OBJ OUT.png [--sun yaw,elev] : the model in the EXACT game view at the reference's scale (gameview.py, 20 render px per game px, window
U 974.75.., V 660.25.., the user's Magnific picture of the figurehead = a 20 x enlargement of the drawing, aligned by stone pixels) beside the reference:
[reference | model | model with the drawn outline in red], each 480 x 640.  Needs ~/Project-Friday-Test/hdvenv/bin/python (PIL).  Local pictures only."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
W, OBJ, OUT = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__)); U0, V0 = 974.75, 660.25
sun = sys.argv[sys.argv.index("--sun") + 1] if "--sun" in sys.argv else "-35,40"
r = subprocess.run(["flatpak", "run", "--filesystem=home", "org.blender.Blender", "-b", "--python", os.path.join(HERE, "gameview.py")],
                   env=dict(os.environ, GV_OBJ=OBJ, GV_OUT=os.path.join(W, "gv_model.png"), GV_SUN=sun), capture_output=True, text=True)
if "gv done" not in r.stdout: sys.exit((r.stdout + r.stderr)[-1500:])
ref = Image.open(os.path.join(W, "ref", "magnific.jpg")).convert("RGB"); mod = Image.open(os.path.join(W, "gv_model.png")).convert("RGB")
ovl = mod.copy(); d = ImageDraw.Draw(ovl); mask = {(u, v) for u, v, k in json.load(open(os.path.join(W, "mask.json")))}
for (u, v) in mask:
    X = (u - U0) * 20; Y = (v - V0) * 20
    for du, dv, xa, ya, xb, yb in ((1, 0, 20, 0, 20, 20), (-1, 0, 0, 0, 0, 20), (0, 1, 0, 20, 20, 20), (0, -1, 0, 0, 20, 0)):
        if (u + du, v + dv) not in mask: d.line([(X + xa, Y + ya), (X + xb, Y + yb)], fill=(255, 0, 0), width=3)
out = Image.new("RGB", (1452, 640), (40, 40, 40))
for i, im in enumerate((ref, mod, ovl)): out.paste(im.resize((480, 640)), (i * 486, 0))
out.save(OUT); print("compare:", OUT)

"""LIGHT PROXY: Greenmaze 560, the vine-covered STONE CHIMNEY beside the path (user rec_20261202_0521, 2026-12-02: 'Raum 560 hat ... eine harte Kante
hinter diesem Schornstein').  An invisible shape for the lighting only (never drawn).
Why: the height map holds the chimney as blocked cells of height 4 (64) at x 20 / y 52..54 plus the forest cliff block x 17..19 / y 47..54; the drawn chimney
is narrower and stands further left, so the picture pixels of the dirt wall RIGHT of it hit the collision box's east face x 336 (y 832..880) in the light:
the sword light lit that face like a near wall = a bright band with a hard vertical edge where the box ends (U 688).
MEASURED 2026-12-02 on the drawn picture (remake/tools/rom_picture.py ROM 560 520 300 320 340; projection U = x - y + 1184, V = (x + y) / 2 - z; path z 0):
  stone shaft: front corner U 640 V 598, left U 624 V 590, right U 656 V 590 -> x 310..326, y 854..870 (16 x 16), up to the cap;
  cap (yellow mossy stone slab): top diamond U 608..672, V 513..545 -> 32 x 32 centred on the shaft (318, 862), top 62 (back and front corner agree),
  about 8 thick (side faces V 529..537 at the left corner) -> z 54..62; dark square opening in the middle about 12 wide (U 628..652);
  four vine-covered posts at the cap corners down to the path (feet at V 590 / 606 / 590 = the corners on z 0), about 5 thick.
  Behind it the model continues the terrain the height map has beside it: the forest cliff (x 304..320, y 832..848, 64 = cells 17..19 x 47..51) and the
  dirt step (x 320..336, y 832..854, 32 = cells 20 x 47..51, east face x 336), so the mesh op's clean-up (rest of cells 19..20 x 52..54 -> path 0) keeps them.
Run: python3 remake/tools/build_asset.py proxy_chimney_560
Output: landstalker/data/proxies/chimney_560.obj (GAME coordinates; our own geometry, committed), previews in ~/.landstalker_remake/assets/proxy_chimney_560/ (local)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")); import proxy, blx

CX, CY = 318.0, 862.0          # chimney centre
S2, C2 = 8.0, 16.0             # half sizes: shaft, cap
CAP0, CAP1 = 54.0, 62.0        # cap bottom / top
HOLE, HOLEZ = 6.0, 40.0        # half size of the opening, its floor
POST_R = 2.5                   # vine post radius

def box(name, x0, y0, x1, y1, z0, z1): return (name, x0, y0, x1, y1, z0, z1, z1, "flat", None)

def ring(name, h_out, h_in, z0, z1):   # a square ring (outer half size h_out, inner h_in) around the centre as 4 boxes
    return [box(name + "_n", CX - h_out, CY - h_out, CX + h_out, CY - h_in, z0, z1), box(name + "_s", CX - h_out, CY + h_in, CX + h_out, CY + h_out, z0, z1),
            box(name + "_w", CX - h_out, CY - h_in, CX - h_in, CY + h_in, z0, z1), box(name + "_e", CX + h_in, CY - h_in, CX + h_out, CY + h_in, z0, z1)]

parts = [box("shaft", CX - S2, CY - S2, CX + S2, CY + S2, 0, HOLEZ)]
parts += ring("shaft_top", S2, HOLE, HOLEZ, CAP0) + ring("cap", C2, HOLE, CAP0, CAP1)
for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):   # vine posts under the cap corners (round, 16 sides)
    parts.append(proxy.cylinder("post%d" % k, CX + sx * (C2 - POST_R), CY + sy * (C2 - POST_R), POST_R, 0, CAP0, n=16))
parts += [box("cliff", 304, 832, 320, 848, 0, 64), box("step", 320, 832, 336, CY - S2, 0, 32)]   # the terrain behind it, as the height map has it beside

proxy.build("chimney_560", parts, "Greenmaze stone chimney with vine posts, room 560", {"cliff": (150, 170, 120), "step": (170, 150, 110)},
            target=(318, 862, 30), ground_z=0, px_per_unit=3, size=(600, 600))
import bpy   # clay previews (MODELING_LESSONS 1)
sc = bpy.context.scene; out = os.environ.get("R_OUT", "/tmp/proxy_chimney_560"); sc.camera.data.ortho_scale = 140
sc.render.resolution_x, sc.render.resolution_y = 500, 500
for tag, yaw, el in (("game", 0, 30), ("turn_m60", -60, 25), ("turn_p60", 60, 25), ("turn_180", 180, 25), ("top", 0, 89)):
    blx.orbit(sc.camera, (318, -862, 30), yaw, el_deg=el, dist=1500); sc.render.filepath = os.path.join(out, "close_%s.png" % tag); bpy.ops.render.render(write_still=True)

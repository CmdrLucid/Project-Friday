"""LIGHT PROXY: the ship at the dock, rooms 493 / 494 / 495 / 497 (landstalker/docs/LIGHT_PROXY_PLAN.md 'NEXT BIG STEP', user 2026-11-08:
'mit Blender kannst du die Form des Schiffes doch sicher besser nachmachen als nur in Bauklötzen' + 'mach diese versteckten 3D-Lichtformen schon in der
Genauigkeit, dass wir später echte 3D-Modelle fürs Remake drauf setzen können').
An invisible shape for the lighting only (never drawn), in GAME coordinates (x east, y south, z up, world units, one map cell = 16), so a later remake
model can be placed on exactly this frame. Two OBJs: ship_493.obj (solid hull, decks, rails, mast; op 'mesh' replaces the cell heights indoors) and
ship_493_sail.obj = the rig (sail, yard, mast), built by remake/recipes/sail_493.py since 2026-12-04.
Measured (remake/tools/rom_picture.py ROM 493 860 380 500 440 + the light's heights LANDSTALKER_LT_DUMPFILE):
  decks = the game's walkable heights: stern castle y 528..592 at 32 (rail 64), waist y 592..672 at 0 (bench x 592..608 at 16), step y 672..688 at 16,
          main deck y 688..784 at 32, forecastle y 784..836 at 48; hull width x 576..704 (axis x 640);
  sea level ~ -22: the straight sides stand vertical under the rails (waterline pixels along the +x side give z -22 for x = 704 at U 1140..1230);
  bow: waterline V from (704, 749) to the stem at (642, 804); the stem rakes forward to the figurehead at about (640, 836, 52); both drawn bow rails are straight lines (a V, not a curve);
  sail: x 576..688 just in front of the mast (y ~710), from its lower edge ~56 up to the yard ~232; mast centre (626, 702) (drawn masthead at U 1105).
Run: python3 remake/tools/build_asset.py proxy_ship_493
Output: landstalker/data/proxies/ship_493.obj + ship_493_sail.obj (our own geometry, committed); previews in ~/.landstalker_remake/assets/proxy_ship_493/ (local)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")); import proxy

SEA = -22
STEM_Z = 2
PORT = 11   # 2026-12-04 (user 'Keil vor dem Bug', 'wie bei den Klippen'): the drawn PORT rail's outer top edge lies at x 587 at z 44 along the whole ship (sea pixels
#             right below it, U 1036..1066 and 1144); the shape had it at 576 = 11 units over the drawn sea (2311 sea pixels covered, the light saw a dark wall there).
#             Port rail logs and the port half of the bow move PORT units in; the starboard side (704, measured on the waterline) stays.
def port(pts): return [(x + PORT * max(0.0, min(1.0, (640 - x) / 64.0)), y) for x, y in pts]   # full shift at the port side (576), none at the axis (640)
WL0 = [(576, 744), (704, 744), (697, 761), (687, 771), (677, 781), (667, 791), (658, 800), (642, 804), (626, 800), (617, 791), (607, 781), (597, 771), (587, 761)]   # waterline of the bow (z = SEA)
D32_0 = [(576, 744), (704, 744), (704, 784), (694, 791), (683, 799), (672, 807), (661, 814), (640, 829), (619, 814), (608, 807), (597, 799), (586, 791), (576, 784)]   # its outline at the main deck (z = 32): a straight V to the raked stem
D32 = port(D32_0)
# the bow's PORT waterline is hidden too (the drawing shows sea left of the vertical stem, U < 1024): a straight line from the hidden port bottom of the
# main block (630, 744) to the stem (640, 800); the starboard waterline (measured) unchanged; same point count as D32 (frustum)
WL = [(630, 744), (704, 744)] + [p for p in WL0[2:] if p[0] >= 640] + [(640, 800)] + [(round(630 + (y - 744) * 10.0 / 56.0, 2), y) for y in (791, 781, 771, 761)]
FC0 = [(576, 784), (704, 784), (640, 836)]   # forecastle deck at 48: a straight V from the rail ends to the figurehead (measured: both drawn bow rails are straight lines)
FC = port(FC0)

def rail_along(name, pts, w, z0, z1):
    """a rail log as thin boxes along a polyline (outer edge = the points, w units inwards towards the ship's axis)"""
    out = []
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]; dx, dy = bx - ax, by - ay; l = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / l, dx / l
        if (640 - (ax + bx) / 2) * nx + (690 - (ay + by) / 2) * ny < 0: nx, ny = -nx, -ny   # inwards
        out.append({"name": "%s_%d" % (name, i), "poly": [(ax, ay), (bx, by), (bx + nx * w, by + ny * w), (ax + nx * w, ay + ny * w)], "z0": z0, "z1": z1})
    return out

def cyl(name, cx, cy, r, z0, z1, n=12):
    return {"name": name, "poly": [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)], "z0": z0, "z1": z1}

def hullbox(name, x0, y0, x1, y1, zdeck):
    """a hull block from the sea to its deck.  PORT SIDE HIDDEN (2026-12-04, user rec_20261204_1342 'Keil vor dem Bug' / 'wie bei den Klippen'): the drawing
    shows open sea right below the port (-x) rail, the port side of the hull is never seen (it lies behind the deck for the view ray (1, 1, 1)).  A vertical
    wall at x0 covered 2311 sea pixels (the light took them for the dark port side = a hard dark strip along the hull and beside the bow).  The port side
    now slopes in under the deck at 45 degrees (bottom x0 + deck height above the sea): hidden as drawn; the starboard side (x1, measured) stays vertical."""
    k = min(zdeck - SEA, x1 - x0 - 8)
    return {"name": name, "poly": [(x0 + k, y0), (x1, y0), (x1, y1), (x0 + k, y1)], "top": [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z0": SEA, "z1": zdeck}

HULL = [
    hullbox("stern", 576, 528, 704, 592, 32),                          # stern castle deck
    hullbox("waist", 576, 592, 704, 672, 0),                           # low waist deck
    ("bench", 592, 592, 608, 672, 0, 16, 16, "flat", None),            # the bench / steps along the port side of the waist (on the waist deck: below it the port side is hidden)
    hullbox("step", 576, 672, 704, 688, 16),                           # step up to the main deck
    hullbox("main", 576, 688, 704, 744, 32),                           # main deck up to where the bow starts to taper below
    {"name": "bow_foot", "poly": WL, "z0": SEA, "z1": STEM_Z},       # 2026-12-04: below the figurehead the drawn stem is VERTICAL (U 1022..1024 from the waterline V 746 up to V 722 = z ~2)
    {"name": "bow_low", "poly": WL, "top": D32, "z0": STEM_Z, "z1": 32},  # tapering bow below the main deck, raked stem above STEM_Z (the raked stem from the sea covered the drawn sea left of the stem)
    {"name": "forecastle", "poly": FC, "z0": 32, "z1": 48},   # 2026-12-04: from 32 (on the bow), was 20: below the figurehead the drawing shows sea (U 985..1000, V 668..748)
    ("rail_stern_b", 576, 528, 704, 540, 32, 64, 64, "flat", None),    # stern castle railing (64 in the height map)
    ("rail_stern_l", 576, 528, 588, 556, 32, 64, 64, "flat", None),   # the upper side rails end with the spiral log about y 556 (user 2026-11-08: 'oben geht es viel zu weit hinaus')
    ("rail_stern_r", 692, 528, 704, 556, 32, 64, 64, "flat", None),
    ("rail_stern_fl", 576, 556, 588, 584, 32, 48, 48, "flat", None),  # below it the front post of the stern castle (48 in the height map)
    ("rail_stern_fr", 692, 556, 704, 584, 32, 48, 48, "flat", None),
    ("rail_waist_l", 576 + PORT, 584, 588 + PORT, 744, 0, 44, 44, "flat", None),   # side rail logs (drawn ~12 above the main deck); port log PORT units in (measured 2026-12-04)
    ("rail_waist_r", 692, 584, 704, 744, 0, 44, 44, "flat", None),
    ("rail_bow_l", 576 + PORT, 744, 588 + PORT, 784, 32, 44, 44, "flat", None),     # over the tapering bow the rail log sits on the deck (2026-11-08, real 3D light shapes: a box down to 0 stuck out of the
    ("rail_bow_r", 692, 744, 704, 784, 32, 44, 44, "flat", None),     #   slanted bow side as a small face = a vertical light streak, user 'harte Kanten')
    # (the mast moved to remake/recipes/sail_493.py on 2026-12-04: GPU surface without a light field column, see there)
]   # the forecastle rail log (deck 48 + ~12) is NOT in the light shape: a thin diagonal rail becomes a stair of 4 unit sub columns with
#   small pockets that the room light shades as vertical stripes; for a remake model: rail_along("rail_bow", [FC[0], FC[2], FC[1]], 10, 48, 60)

# (the sail: remake/recipes/sail_493.py since 2026-12-04, measured cloth + yard + mast; the 8 flat plates here were 12 units right of the drawing)

proxy.build("ship_493", HULL, "ship at the dock, rooms 493..497: hull, decks, rails, mast", target=(640, 690, 40), ground_z=SEA, px_per_unit=2.5)
FIG = [cyl("figurehead", 648, 832, 7, 22, 64)]   # the figurehead stands just starboard of the stem (drawn at U 992..1020): a round body, else the stem ridge cut a hard light edge through it (user 2026-11-08);
#   v2 (user 2026-11-08 'links von der Galionsfigur ist auch noch ein harter Schatten' + background test remake/tools/proxy_bgtest.py): the drawn statue ends at z ~22 (lowest
#   statue pixel V 720 at U ~1005 on the camera side of the body), water is drawn below it; in the solid mesh the body became a column down to the sea = a wall over the drawn
#   water. Now its own OBJ with op 'mesh' + "air" (the statue is drawn in layer A, so the view ray sits on the slab)
# 2026-12-04: the figurehead is a real figure now (remake/recipes/figurehead_493/fig.py writes data/proxies/ship_493_fig.obj); the cylinder above is not built any more
# proxy.build("ship_493_fig", FIG, "ship at the dock, rooms 493..497: the figurehead (op mesh + air)", target=(648, 832, 40), ground_z=SEA, px_per_unit=4)

"""GROUND OF A TOWN ROOM from the map of the user's ROM: paths, raised lawns with grass edges, moat and ponds with banks of piles.   ROOM=632 python3 remake/tools/build_asset.py town_ground
Output Room<n>_Ground.glb, LOCAL ONLY (built from the room map, never into git; only this recipe).  Origin = game (0, 0) at the height of the ground: Blender x = game x, y = minus game y, z 0 = path (game 16).
Kind of every cell = colour of plane B at the ground's height (lib/roomdata.py); cells hidden behind or under houses take the kind of their neighbours.  AREAS: what the map cannot tell (water has no floor cells).
Lawn 1 higher than the path (drawn: a dark edge at its right and lower side), water 9 lower (measured on the bank of the moat), piles r 1.9.  Materials town_grass, town_dirt are laid on by the place in the world, flow_moat moves (godot/flow.gd)."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib")]
import bpy
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import own, plain
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
import roomdata as rd
ROOM = int(os.environ.get("ROOM", "632")); ROM = os.path.expanduser(os.environ.get("R_ROM", "~/Documents/NonSteamGames/landstalker/landstalker.md"))
box = lambda x0, x1, y0, y1: {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
AREAS = {632: dict(land=(14, 57, 14, 61), more=box(12, 13, 44, 45) | box(37, 38, 62, 63), water=box(14, 57, 16, 19) | box(31, 33, 36, 38) | box(15, 19, 27, 28), open_x=(14, 58), grass=box(14, 18, 20, 24))}      # open_x: the moat runs on out of the room there
G.start(); G.SMALL = True; V3 = Vector; A = AREAS[ROOM]; rng = np.random.default_rng(ROOM)

def cells():
    C = {(k[0] + 12, k[1] + 12): c for k, c in rd.load(ROM, ROOM)["cells"].items()}; x0, x1, y0, y1 = A["land"]; K = {}
    for k in box(x0, x1, y0, y1) | A["more"]:
        if k in A["water"]: K[k] = "w"
        elif k in A["grass"]: K[k] = "g"
        else: c = C.get(k); K[k] = {"grass": "g", "dirt": "d"}.get(c["kind"], "?") if c and c["h"] == 1 and not c["blk"] else "?"
    for _ in range(40):
        new = {}
        for k, v in K.items():
            if v == "?":
                n = [K.get((k[0] + a, k[1] + b)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; n = [q for q in n if q in ("g", "d")]
                if n: new[k] = max("gd", key=n.count)
        if not new: break
        K.update(new)
    return {k: ("d" if v == "?" else v) for k, v in K.items()}
import groundkit as K_; from groundkit import lawn, sheet, sides, bank, water, dirt
K_.seed(ROOM)
K = cells(); W = {k for k, v in K.items() if v == "w"}; LAND = {k for k in K if k not in W}; GR = {k for k, v in K.items() if v == "g"}
P = Piece("Room%d_Ground" % ROOM, 1); sheet(P, LAND, 0.0, dirt(P), 128.0); sides(P, LAND, W, dirt(P)); lawn(P, GR); bank(P, W, A["open_x"]); water(P, W)
o = P.build(38); G.export(o, P.name); print("PROP cells: grass %d path %d water %d" % (len(GR), len(LAND) - len(GR), len(W)))
if os.environ.get("LOOK"): c = V3((16 * sum(k[0] for k in K) / len(K), -16 * sum(k[1] for k in K) / len(K), 0)); o.data.transform(Matrix.Translation(-c)); G.group_sheet([o], "boden", 1150, (1900, 1100), ((0, 30),), samples=12)

"""Area 'brunnen' in Blender: build(g) is called by recipes/dungeon_rooms.py (through brunnen_rooms.py): the well of Destel (lib/areas/brunnen.py).  Floors, stairs, water and spikes as in the thieves' hideout (areas/thieves.py), its green rooms
= the rock of the waterfall shrine (cavekit.py), here blue as drawn: rock and moss of the kit's pictures are parted by their colour and each gets the tone of tileset 36 / palette 45.  Hewn walls with pillars: 270 284 286."""
import importlib.util, math, os
import numpy as np
from mathutils import Matrix, Vector as V3
import cavekit as C, thieveskit as TK, gameprop as G
from joinery import own, plain
Q = importlib.util.spec_from_file_location("area_thieves", os.path.join(os.path.dirname(os.path.abspath(__file__)), "thieves.py")); T = importlib.util.module_from_spec(Q); Q.loader.exec_module(T)
ROCK = np.array((50., 68, 92)); MOSS = np.array((56., 86, 70)); WALL = np.array((74., 88, 66)); WALL_MOSS = np.array((82., 146, 104)); OLD_ROCK, OLD_MOSS = np.array(C.ROCKTONE, float), np.array(C.MOSSTONE, float); Rz = lambda a: Matrix.Rotation(a, 4, "Z")
def blue(c, thin=1.0, rock=ROCK, moss=MOSS):      # how green against blue a point is says how much moss it has
    lo, hi = OLD_ROCK[1] / OLD_ROCK[2], OLD_MOSS[1] / OLD_MOSS[2]; w = np.clip((c[..., 1] / np.maximum(c[..., 2], 1.0) - lo) / (hi - lo), 0, 1)[..., None]; r, m = c * rock / OLD_ROCK, c * moss / OLD_MOSS; w = w * thin + 0 * w; return r * (1 - w) + m * w
def dress():
    if getattr(C, "is_blue", False): return
    C.is_blue = True; bake, mat = C._bake, C.material
    C._bake = lambda name, c, H, px, rough, high=1.0: bake(name, blue(c, .45 if name == "cave_plates" else .8), H, px, rough, high)      # the drawn floor has hardly any moss
    C.material = lambda name, c, *a, **k: mat(name, blue(c) if name in ("cave_bare_4", "cave_bare_5") else blue(c, 1.0, WALL, WALL_MOSS) if name.startswith("cave_bare") else c, *a, **k)      # 4 5 the pale edges of steps, 0 .. 3 the boulders of the walls: brown green rock under thick moss, as drawn
def pillars(P, r, D, H):      # 270 284 286: what the picture shows on the hewn walls: a flat pillar every third cell, a hole for whoever waits up there between them
    side, line, a, b, top = r[:5]; M, Tx = T.place(side, line, a, b); s = C.crag_mat(P); e = C.edge_mat(P)
    for t in ([21, 26, 31, 36, 41, 16] if D["room"] == 270 else [16, 19, 22, 25]):
        if not a <= t < b: continue
        x = Tx(16 * (t - a) + 8); z = 64.0 if D["room"] == 270 else 160.0; w = 7.6
        P.box(x - w - 3, x + w + 3, -4.2, 2, z - 7, z + .2, 1.2, e, "x", 32, M=M)                                # sill
        for q in (-1, 1): P.box(x + q * w - 2.6, x + q * w + 2.6, -3.0, 2, z, z + 34, 1.0, s, "z", 32, M=M)      # cheeks
        P.box(x - w - 4, x + w + 4, -4.4, 2, z + 33, z + 40, 1.4, e, "x", 32, M=M); P.face([M @ V3(p) for p in ((x - w, -.6, z), (x + w, -.6, z), (x + w, -.6, z + 34), (x - w, -.6, z + 34))], [(0, 0), (1, 0), (1, 1), (0, 1)], C.void(P))
        if z - 7 > 16.0 * min(H.values()) + 8: P.box(x - 5, x + 5, -2.4, 2, 16.0 * min(H.values()) - 2, z - 6, 1.0, s, "z", 32, M=M)
def build(g):
    D, H, ROOM = g["D"], g["H"], g["ROOM"]; D["candles"] = []; dress(); real = g["save"]
    if D["hall"]:
        for r in D["runs"]:
            r[7] = "F"
    T.falling = lambda *a, **k: None                       # also none between two levels of a stream
    T.RIVER.update({283: ((18, 29), (0, 1)), 287: ((27, 44), (0, 1)), 289: ((20, 30), (0, 1))})
    run = {"Dun%d_Wall%s" % (ROOM, r[8]): r for r in D["runs"]}
    def save(P, marks=()):
        if P.name in run and D["hall"] and run[P.name][7] == "F" and run[P.name][0] in "NW": pillars(P, run[P.name], D, H)
        if P.name.endswith("_Floor"): floor(P, D, H, ROOM)
        real(P, marks)
    T.build(dict(g, save=save))
def floor(P, D, H, ROOM):
    for l in D["ladders"]:
        M = Matrix.Translation((l["x"], -l["y"], 0)) @ Rz(math.pi / 2 if l["dir"][0] else 0); (TK.vine if l["vine"] or (ROOM == 290) else TK.ladder)(P, M, 0, l["low"], l["top"] + (40 if l["up"] >= 0 else 0))
    for x0, y0, x1, y1 in D["steps"]:                       # 275: the hatch, steps down into the dark
        C.sheet(P, [(16 * x0, 16 * y0, 16 * x1, 16 * y1)], .3, C.void(P))
        for i in range(3): P.box(16 * x1 - 5 * (i + 1), 16 * x1 - 5 * i, -16 * y1 + .4, -16 * y0 - .4, -4, 12.6 - 4.2 * i, .6, C.edge_mat(P, i), "y", 32)
    # no water falls anywhere in the well (user 2026-12-26): the lake of 283 and the lower stream of 289 go on level into the ground water (cavern.py WELL_LEVEL), the streams of 287 and 289 stand in basins with a sill of stone
    if ROOM == 283: C.mouth(P, 0, 32, 40.0, 42.0, M=Matrix.Translation((256, -240, 0)) @ Rz(math.pi / 2), seed=3)
    def sill(x0, x1, y, z0, z1):                            # a low wall that keeps the water of a basin
        x = 16.0 * x0
        while x < 16 * x1 - 1: w = min(16.0, 16 * x1 - x); P.box(x + .2, x + w - .2, -16 * y - 3.5, -16 * y + 4.5, z1 - 9, z1, 1.6, C.edge_mat(P, int(x) // 16), "x", 32, off=(x * .07 % 1, .3)); x += w
        P.box(16 * x0, 16 * x1, -16 * y - 2.6, -16 * y + 3.6, z0, z1 - 8, .6, C.crag_mat(P), "x", 64)
    if ROOM == 287: sill(27, 29, 47, -40, 93)
    if ROOM == 289: sill(20, 22, 24, 80, 125); sill(20, 22, 36, -20, 93)
    if ROOM == 290:                                          # the shining plate before the statue
        TK.star_plate(P, 264, 424, 80)

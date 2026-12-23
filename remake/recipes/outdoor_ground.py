"""GROUND OF THE OUTDOOR ROOMS between the towns (424 the first after Massan).   ROOM=424 python3 remake/tools/build_asset.py outdoor_ground   (before: python3 remake/tools/outdoor_room.py 424)
Reads assets/rooms/out<ROOM>.json, writes Out<ROOM>.glb: LOCAL ONLY, made from the map of the user's ROM.  Origin = height map (0, 0), x east, y = minus south, z = the game's height (16 per step).
Lawns lie 1 above the path of the same step, steps are earthen walls, water lies 18 below its banks (drawn 24 incl. the foot), cliffs = lib/groundkit.py rocks.   Log_Bridge.glb = own model (outdoor_things2 folder), can go into git."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib")]
import numpy as np
import gameprop as G, homeprops as HP
from homeprops import Piece, tau
from joinery import own
import groundkit as K
from mathutils import Vector
V3 = Vector; ROOM = int(os.environ.get("ROOM", "424")); A = os.path.join(os.environ["R_OUT"], ".."); D = json.load(open(os.path.join(A, "rooms", "out%d.json" % ROOM))); G.start(); G.SMALL = True; K.seed(ROOM)
C = {(x, y): (k, h) for x, y, k, h in D["ground"]}; P = Piece("Out%d" % ROOM, 1); g, d, r = K.grass(P), K.dirt(P), K.rock_mat(P); WET = 18.0
z_of = lambda c: 16 * C[c][1] - (WET if C[c][0] == "w" else 0); land = {c for c, v in C.items() if v[0] in "gd"}; water = {c for c, v in C.items() if v[0] == "w"}; rock = {c for c, v in C.items() if v[0] == "r"}
for h in sorted({C[c][1] for c in land}):
    L = {c for c in land if C[c][1] == h}; K.sheet(P, L, 16.0 * h, d, 128.0); K.lawn(P, {c for c in L if C[c][0] == "g"}, 16.0 * h, 6.5, .30, 4)
E = []                                                        # walls where the ground falls, the lower side on the right hand
for (x, y) in land | water:
    for dx, dy, a, b in ((1, 0, (x + 1, y + 1), (x + 1, y)), (-1, 0, (x, y), (x, y + 1)), (0, 1, (x, y + 1), (x + 1, y + 1)), (0, -1, (x + 1, y), (x, y))):
        q = (x + dx, y + dy)
        if q in C and q not in rock and z_of(q) < z_of((x, y)) - 1: E.append((V3((16 * b[0], -16 * b[1], 0)), V3((16 * a[0], -16 * a[1], 0)), z_of((x, y)) + .3, z_of(q) - (8 if q in water else 1)))
def right(e): a, b, zt, zf = e; m = (a + b) / 2; t = (b - a).normalized(); n = V3((t.y, -t.x, 0)); c = m + n * 4; k = (math.floor(c.x / 16), math.floor(-c.y / 16)); return e if k in C and k not in rock and z_of(k) < zt - 1.5 else (b, a, zt, zf)
K.wall_faces(P, [right(e) for e in E], r if ROOM not in (450, 448) else d)
if water: K.brook(P, water, -WET + 16 * min(C[c][1] for c in water))
if rock: K.rocks(P, rock, {c: 16.0 * C[c][1] for c in rock}, lambda c: z_of(c) if c in C and c not in rock else 0.0, g, r)
o = P.build(38); G.export(o, P.name); print("PROP room %d: %d land, %d water, %d rock, %d walls" % (ROOM, len(land), len(water), len(rock), len(E)))

# ---- the bridge: four logs along the way (y), 48 long, on two cross beams, sawn ends; origin = middle, top z 0 --------------------------------------------------------------
def bridge():
    B = Piece("Log_Bridge", 5); s = own(B, "bridge_log", lambda: G.wood("bridge_log", (176, 122, 52), 3, 61, 512, .8, 1.1)); e = own(B, "bridge_end", end)
    def log(a, b, q, seg=14):
        a, b = V3(a), V3(b); t = (b - a).normalized(); u = t.orthogonal().normalized(); w = t.cross(u); L = (b - a).length; ph = B.rng.uniform(0, 1); ring = lambda c, k: [c + (u * math.cos(tau * i / seg) + w * math.sin(tau * i / seg)) * k for i in range(seg + 1)]
        R = [ring(a, q - .5), ring(a + t * .6, q), ring(a + t * L / 2, q * 1.03), ring(b - t * .6, q), ring(b, q - .5)]; B.grid(R, [[(i / seg, ph + v / 32) for i in range(seg + 1)] for v in (0, .6, L / 2, L - .6, L)], s); uv = [(.5 + .46 * math.cos(tau * i / seg), .5 + .46 * math.sin(tau * i / seg)) for i in range(seg)]; B.face(R[0][:seg][::-1], uv[::-1], e); B.face(R[4][:seg], uv, e)
    for y in (-17, 17): log((-18.5, y, -9.6), (18.5, y, -9.6), 2.6, 12)
    for i in range(5): x = -12.8 + 6.4 * i; j = B.rng.uniform(-1.6, 1.6, 2); q = 3.35 + B.rng.uniform(-.15, .12); log((x, -27 + j[0], -q + .2), (x, 27 + j[1], -q + .2), q)
    for y in (-17, 17):
        for sg in (-1, 1): B.tube([V3((sg * 15.6, y - .9 + .6 * k, -11.5)) + V3((0, 0, 0)) for k in range(4)], .5, B.m("rope"), 6)
    return B
def end():
    p = G.Paint(8, 8, (214, 166, 92), 20, .09, 62); q = np.hypot(p.x - 4.1, p.y - 3.9); p.c *= (1 + .11 * np.sin(q * 7.5 + .7 * p.noise(2.0)))[..., None]; p.fill(-(q - 3.4), (118, 78, 36), .3, .9); return G.material("bridge_end", p.c, .9)
if ROOM == 424:
    B = bridge(); o2 = B.build(40); f = os.path.join(A, "outdoor_things2"); os.makedirs(f, exist_ok=True); keep = G.OUT; G.OUT = f; G.export(o2, "Log_Bridge"); G.OUT = keep

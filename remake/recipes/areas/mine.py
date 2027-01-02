"""Area 'mine' in Blender: build(g) is called by recipes/dungeon_rooms.py (through mine_rooms.py): the mines of Verla (lib/areas/mine.py).  Only floors: the cave stands round them (tools/cavern.py looks "mine" and "lava"), hot and dry.
Trodden earth with pebbles on the floor, rough rock where it drops, both in two tones: brown earth / grey green rock (palette 14) and, in the rooms of lava, rose stone / orange rock (palette 44); ladders and the frames of the lifts of timber."""
import importlib.util, math, os
import numpy as np
from mathutils import Matrix, Vector as V3
import cavekit as C, nolekit as K, shrinekit as S, thieveskit as TK
import gameprop as G
from gameprop import Paint, material
from groundkit import tilenoise
from joinery import own, plain
Q = importlib.util.spec_from_file_location("area_thieves", os.path.join(os.path.dirname(os.path.abspath(__file__)), "thieves.py")); T = importlib.util.module_from_spec(Q); Q.loader.exec_module(T)
Rz = lambda a: Matrix.Rotation(a, 4, "Z"); OLD_ROCK, OLD_MOSS = np.array(C.ROCKTONE, float), np.array(C.MOSSTONE, float)
TONE = {0: dict(rock=(104., 92, 62), moss=(98., 104, 58), earth=(128, 106, 66)), 1: dict(rock=(136., 72, 52), moss=(160., 88, 52), earth=(158, 88, 78))}      # hot?
def dry(c, hot):
    lo, hi = OLD_ROCK[1] / OLD_ROCK[2], OLD_MOSS[1] / OLD_MOSS[2]; w = np.clip((c[..., 1] / np.maximum(c[..., 2], 1.0) - lo) / (hi - lo), 0, 1)[..., None] * .55; q = TONE[hot]; return c * np.array(q["rock"]) / OLD_ROCK * (1 - w) + c * np.array(q["moss"]) / OLD_MOSS * w
def dress(hot):
    if getattr(C, "is_dry", False): return
    C.is_dry = True; bake, mat = C._bake, C.material; n_ = "_hot" if hot else "_dry"
    C._bake = lambda name, c, H, px, rough, high=1.0: bake(name + n_, dry(c, hot), H, px, max(rough, .92), high)
    C.material = lambda name, c, *a, **k: mat(name + n_, dry(c, hot), *a, **k) if name.startswith("cave_bare") else mat(name, c, *a, **k)      # what is baked comes here a second time
def earth(P, hot):
    def make():
        S_ = 128; p = Paint(S_, S_, TONE[hot]["earth"], 8, .0, 227); t = tilenoise(p.x, p.y, S_); p.c *= (1 + .13 * t(24, 1) + .10 * t(8, 2) + .06 * t(2.4, 3) + .05 * t(1, 4))[..., None]; H = .5 * t(16, 5) + .35 * t(4, 6) + .15 * t(1.2, 7); r = np.random.default_rng(12); n = p.c.shape[0]; px = n / S_
        for _ in range(620):                                   # pebbles pressed into the ground, all round the edges of the picture
            x, y = r.uniform(0, S_, 2); a = r.uniform(.5, 1.9); e = r.uniform(.65, 1.0); k = r.uniform(.80, 1.32); w = int(a * px * 1.5) + 2; I = (np.arange(int(y * px) - w, int(y * px) + w) % n); J = (np.arange(int(x * px) - w, int(x * px) + w) % n)
            yy, xx = np.mgrid[-w:w, -w:w] / px; d = np.hypot(xx, yy / e) / a; m = np.clip((1 - d) * 4, 0, 1); G = np.ix_(I, J); p.c[G] = p.c[G] * (1 - m[..., None]) + p.c[G] * m[..., None] * k; H[G] = np.maximum(H[G], (1.0 - d * d) * a * .8 * (d < 1)); s = np.clip(1 - np.abs(d - 1.12) * 6, 0, 1); p.c[G] *= (1 - .28 * s)[..., None]
        return material("mine_earth" + ("_hot" if hot else ""), p.c, .97, normal=H * 1.2)
    return own(P, "mine_earth" + ("_hot" if hot else ""), make)
def crust(P): return plain(P, "mine_crust", (46, 18, 12), .95, 0, .2, 77)      # under the lava: its glowing surface is laid over it by the game (mine.gd)
def timber(P): return own(P, "mine_timber", lambda: G.wood("mine_timber", (112, 78, 42), 2, 71, 512, .88, 1.3))      # old and dusty
def beam(P, a, b, w=2.4, d=2.4, seed=0):
    a, b = V3(a), V3(b); q = (b - a).normalized(); s = V3((0, 1, 0)) if abs(q.y) < .9 else V3((1, 0, 0)); u = q.cross(s).normalized(); v = u.cross(q); M = Matrix(((q.x, u.x, v.x, a.x), (q.y, u.y, v.y, a.y), (q.z, u.z, v.z, a.z), (0, 0, 0, 1))); P.box(0, (b - a).length, -w, w, -d, d, .5, timber(P), "x", 32, off=(seed * .37 % 1, seed * .61 % 1), M=M)
def frame(P, x0, x1, y, z0, z1, along="x"):      # the lift runs before a lattice of beams, as drawn
    at = lambda t, z, o=0: (t, y + o, z) if along == "x" else (y + o, t, z); [beam(P, at(x, z0), at(x, z1), 2.6, 2.6, i) for i, x in enumerate((x0, x1))]; n = max(1, round((z1 - z0) / 40)); h = (z1 - z0) / n
    for i in range(n + 1): beam(P, at(x0, z0 + h * i), at(x1, z0 + h * i), 2.0, 2.0, i + 5)
    for i in range(n): beam(P, at(x0, z0 + h * i, 1), at(x1, z0 + h * (i + 1), 1), 1.4, 1.4, i + 9); beam(P, at(x1, z0 + h * i, -1), at(x0, z0 + h * (i + 1), -1), 1.4, 1.4, i + 17)
LOOSE = {236, 240, 241, 242, 243, 244, 246, 250, 252, 255, 256, 258, 266, 269}      # single stones lie about in the pictures of these
def build(g):
    D, H, ROOM = g["D"], g["H"], g["ROOM"]; hot = int(D["hot"]); dress(hot); real = g["save"]
    def plate(P, G_, kd): return crust(P) if kd == "r" else earth(P, hot)
    T.plate_mat = plate; T.brick = T.T.brick = crust; T.bricks_edge = lambda *a: None; T.decor = lambda *a: None
    if ROOM == 252:
        # The crossing in the drawing has round timbers with exposed ends.
        def crossing(P, wood, under, green):
            for a, b, c, d in g["rects"](wood):
                left, back, right, front = (16 * i for i in (a, b, c, d))
                z = 16 * H[a, b]
                for x in (left + 5, right - 5):
                    S.log(P, (x, -front - 2, z - 10), (x, -back + 2, z - 10), 2.7, timber(P))
                for y in range(back + 4, front, 8):
                    S.log(P, (left, -y, z - 4), (right, -y, z - 4), 3.95, timber(P))
        T.bridges = crossing
    def save(P, marks=()):
        if P.name.endswith("_Floor"): floor(P, D, H, ROOM, hot)
        # The dry/hot material names differ from the kit names. Reuse each
        # material slot or the last walls disappear on import (302 surfaces in 235).
        slots = {}
        remap = [slots.setdefault(m, len(slots)) for m in P.mats]
        P.s = [remap[i] for i in P.s]
        P.mats = list(slots)
        P.names = [m.name for m in P.mats]
        real(P, marks)
    # Hatches in 232 and 239 are inside the floor. Dungeon._steps_down
    # supplies the treads. Only wall exits need a passage beyond the room.
    T.build(dict(g, D=dict(D, exits=[e for e in D["exits"] if not e["stairs"]]), save=save))
def floor(P, D, H, ROOM, hot):
    for e in D["exits"]:                 # a door high in the wall he only drops out of (231 from 232, user 2027-01-01): the floor inside it
        if "sill" not in e: continue
        q = e["cells"]; z = float(e["sill"]); a, b, c, d = 16 * q[0][0] - 7, 16 * q[-1][0] + 23, 16 * q[0][1] - 1, 16 * q[0][1] - 38
        C.sheet(P, [(a, d, b, c)], z, earth(P, hot), 128.0)
        for l in (((a, -d, z), (b, -d, z), (b, -d, z + 60), (a, -d, z + 60)), ((a, -c, z), (a, -d, z), (a, -d, z + 60), (a, -c, z + 60))): P.face([V3(v) for v in l], [(0, 0), (1, 0), (1, 1), (0, 1)], C.void(P))      # dark behind it, no look at the rock of the room
    for l in D["ladders"]:
        M = Matrix.Translation((l["x"], -l["y"], 0)) @ Rz(math.pi / 2 if l["dir"][0] else 0); TK.ladder(P, M, 0, l["low"], l["top"] + 14)
    if ROOM in (245, 262): frame(P, 256, 288, -194, 0, 250)
    if ROOM == 257: frame(P, 226, 254, -194, -170, 250)
    if ROOM in LOOSE:
        r = np.random.default_rng(ROOM); L = [tuple(c[:3]) for c in D["cells"] if not c[3] and c[5] == "s"]
        for i in range(max(4, len(L) // 14)):
            x, y, h = L[r.integers(len(L))]; w = r.uniform(.9, 2.6); P.blob((16 * x + r.uniform(3, 13), -16 * y - r.uniform(3, 13), 16 * h + w * .3), 1.0, C.edge_mat(P, int(r.integers(4))), (w * r.uniform(.9, 1.4), w, w * .7), 9, 5, .22)

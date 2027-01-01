#!/usr/bin/env python3
"""landscape.py NAME ..  (all = every one of LANDS)   -- a real landscape round the outdoor rooms instead of blocks of cells (user 2026-12-25: 'wirklich schoene Landschaften .. nicht mehr dieses eckige Raumdesign'; 'soll noch fluessig am Deck laufen').
Where Nigel walks the ground keeps the height of every cell (remake/rooms), only the steps become rounded banks and the ways get soft edges.  Round that everything is ours: steep rises and coasts right beside the way (they shut it),
hills, mountains inland, bays, beaches and needles of rock in the sea.  Writes, into <assets>/landscape/: NAME.bin = heights (float16) + NAME.png = paint (R way, G sand, B bare rock, A wood floor), both one texel per RES units, and
NAME.json = place, size, rooms, sea, plants.  godot/landscape.gd lets the graphics chip shape a flat grid with them.  Needs numpy, scipy, pillow (made here once, the players get the files)."""
import functools, hashlib, json, math, os, random, struct, sys
import numpy as np
from scipy import ndimage as ND
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import world as WO
import fastfield as FF      # the heavy steps on all cores, same numbers to the last bit
ASSETS = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")
RES = 4; K = 16 // RES; EDGE = 72                      # units per texel; texels per cell; cells of our own land round the rooms
# the landscapes.  insel = ALL outdoor rooms in one land (user 2026-12-25: 'es sollte einfach keinen Wechsel geben, das Ganze ist eine Landschaft').  The original has another height of the water in every region (room -> units on the map):
# everything is reckoned above the water of its own room and the slow change of the water is added at the end (`field`); where it changes fast there must be land, no water that runs uphill
def _sea(*q): return {n: v for v, rooms in q for n in rooms}
# (-57.5: ponds and moat of Mercator ten units higher than in the original: 20 below the lawn looked like a pit in 3D, user 2026-12-26; the ladies of the fountain stand higher with it)
LANDS = {"insel": dict(sea=_sea((-174.8, [438, 439, 610, 183]), (-18.0, [592, 424, 425, 426, 427, 434, 435, 440]), (-114.0, [428, 437, 601, 453, 452, 449, 445, 446, 429, 430, 442]), (-67.5, [451, 450, 448, 447, 455, 456, 457, 458, 464, 465, 475, 454, 637, 641, 493]), (-57.5, [633, 630, 636, 638, 31, 32]), (-30.4, [431, 436, 432, 433])), seed=0, needles=110)}
# rooms by the sea: on the side of the camera (south east) their land ends in open water (user 2026-12-25: 'sollte da nicht Wasser sein, wenn Ryuma am Meer liegt?')
COAST = {438, 439, 610, 183, 601, 428, 437, 451, 450, 448, 447, 455, 458, 464, 465, 475, 637, 641, 493}
TOWN = {633, 630, 636, 637, 638, 641, 493, 31, 32, 454}      # Mercator: low banks and hedges between its parts, no mountains in the streets
GARDEN = {31, 32}                 # the garden of the castle (user 2026-12-25: 'aufgeraeumter, weil Schlossgarten'): hedges in rows, short lawn, no field stones, no ditches round it
MOAT = {630, 633, 638}                 # the moat of the castle runs along the edge of the room: exact shores there (the drawbridge hung over them)
BROOK = {610, 636, 424, 183, 425, 637, 468}      # all water inside the map exactly as drawn: a river that runs out into the sea is no pond, and as a ring of the room the land beside it filled it up (the river through Ryuma was a pool behind one house, 2026-12-31)
SWAMP = {431, 436, 432, 433}      # shallow green water with reeds, ends in the hills
GATED = {601, 31, 32, 493, 641, 431, 432, 433, 436, 429, 430}      # a guard, the castle, quays, the swamp, the climb to Kado (one could walk round the wall over the meadow, user 2026-12-26): only the ways of the room there
HARD = (TOWN - {454}) | GARDEN | {493}; NARROW, STEPS = set(), set()      # walls, streets, quays: no belt of our own (see "belt") along these rooms, straight ways
# per room: what lies beside it where the rooms of the original just end.  Letters = land on these sides, the others fall to the sea; "" or missing = as its ring says
PIERS = {493, 641}                # rooms with a pier over open water: its boards are a model, no earth under them
SIDES = {438: "WEN", 439: "WN", 427: "W", 434: "W", 435: "W", 428: "W", 437: "W", 429: "WEN", 430: "WEN", 442: "WEN"}
# areas built by helpers (remake/AREAS.md 'Outdoor areas 2'): remake/rooms/land_<area>.json = {"rooms": [..], "sea": {"-114.0": [rooms]}, "coast": [], "town": [], "garden": [], "moat": [], "swamp": [], "gated": [], "piers": [], "stairs": [], "maze": [], "exact": [], "narrow": [rooms whose ways under a cliff are no ramps], "steps": [rooms made of terraces: no ramps on their own map at all], "sides": {"room": "WEN"}, "same": {"484": 1}}
STAIRS = set()                    # stairs cut into a cliff ("stairs" of land_<area>.json): the ramp over their steps is made from the heights of the way alone, else the rock on one side and the drop on the other tilt it (468, 2026-12-26)
MAZE = set()                     # "maze": the Greenmaze: every pine of the room stays on its cell, close together (they ARE the walls); the game opens a window through them round the line of sight (landscape.gd TREE)
PLANTED = set()                  # "planted" (Greenmaze, user 2026-12-30: 'an die Bepflanzung wirklich genau wie beim Original'): every plant of the room file stands exactly on its cell, all alike and in rows, none left out, none of ours added; a gap in the trees is always a way
DENSE = set()                    # "dense": the woods of the room as thick as drawn (every fir stays, as in a "maze"), but its ways keep their ramps and the ground its waves (425 458, user 2026-12-27)
CLEAR = set()                    # "clear": steps, terraces and pillars of rock keep the edges of their cells, tops flat and painted as drawn; before, every corner was softened and stairs of single cells became cones (563 571 514, user 2026-12-27: 'visuelle Klarheit').  Tops as in the original: tools/drawn_tops.py
DAM = set()                      # "dam": raised ways of earth between firs (461): flat, earth up to a clear edge, a little wider than where he walks, no green hem (user 2026-12-27: 'duerfen gern blockiger sein, wenn sie dafuer klarer aussehen')
EXACT = set()                    # "exact" (and every "maze" room): stairs of single cells stay stairs there, no ramps (567 571: the soft ramp took a step out of the middle of a stair, the next one was too high)
import glob as _glob
for _f in sorted(_glob.glob(os.path.join(HERE, "..", "rooms", "land_*.json"))):
    _j = json.load(open(_f))
    for _v, _r in _j.get("sea", {}).items(): LANDS["insel"]["sea"].update({int(n): float(_v) for n in _r if os.path.exists(os.path.join(HERE, "..", "rooms", "out%d.json" % int(n)))})
    for _k, _s in (("coast", COAST), ("town", TOWN), ("garden", GARDEN), ("moat", MOAT), ("swamp", SWAMP), ("gated", GATED), ("piers", PIERS), ("maze", MAZE), ("dam", DAM), ("dense", DENSE), ("planted", PLANTED), ("clear", CLEAR), ("exact", EXACT), ("narrow", NARROW), ("steps", STEPS)): _s.update(int(n) for n in _j.get(_k, []))
    SIDES.update({int(k): v for k, v in _j.get("sides", {}).items()})
    STAIRS.update(int(n) for n in _j.get("stairs", []))
HARD = (TOWN - {454}) | GARDEN | {493}
if 543 in PIERS: HARD |= {543}
def fbm(shape, size, seed, octaves=5, gain=.5, ridged=False, part=None):
    """soft random field about -1 .. 1 (ridged: 0 .. 1 with sharp crests); size = texels of the largest swell; part = (row, column, height, width): only this piece of it, the same numbers"""
    r = np.random.default_rng(seed); py, px, ph, pw = part or (0, 0) + tuple(shape); out = np.zeros((ph, pw)); amp = 1.0; tot = 0
    for o in range(octaves):
        s = max(2.0, size / 2 ** o); n = (int(shape[0] / s) + 4, int(shape[1] / s) + 4); g = r.uniform(-1, 1, n); yy = np.arange(py, py + ph) / s + 1; xx = np.arange(px, px + pw) / s + 1
        f = ND.zoom(g, 1, order=1) if False else FF.sample(g, *np.meshgrid(yy, xx, indexing="ij"), 3); f = np.clip(f * 1.5, -1, 1)
        out += amp * ((1 - np.abs(f)) ** 2 if ridged else f); tot += amp; amp *= gain
    return (out / tot).astype(np.float32)
@functools.lru_cache(None)
def box(file):
    """extent of a model on the ground, from the header of its file: x from, to, y from, to (units)"""
    for d in (ASSETS, os.path.join(ASSETS, "game/near")):
        p = os.path.join(d, file)
        if os.path.exists(p): break
    else: return (-16, 16, -16, 16)
    with open(p, "rb") as f: b = f.read(20); j = json.loads(f.read(struct.unpack("<I", b[12:16])[0]))
    A = [j["accessors"][q["attributes"]["POSITION"]] for m in j["meshes"] for q in m["primitives"]]
    return min(a["min"][0] for a in A), max(a["max"][0] for a in A), min(a["min"][2] for a in A), max(a["max"][2] for a in A)
# ---- the things of the rooms on the land, by their real triangles (user 2026-12-25: rock through the inn, bushes in crates, stones and the well, grass on a floor of stone): a box round a model says nothing about where it stands
SOFT = ("Pine.glb", "Shrub.glb", "Tulip", "Flower", "Reeds", "Reed_", "Stumps", "Sea_", "Sand_", "Raft.glb", "Bed_", "Stair_Posts", "Twinkle_Hole", "Stone_Step", "Pit_Rim")      # no body: other plants, water
NATURE = ("Forest_Large", "Rock_", "Cave_", "Gate_Recess", "Cliff", "_Tree.glb", "Bridge.glb", "Boardwalk", "Pier_", "Ship", "Jetty", "Dead_Tree", "Stone_Face", "Dark_Mouth", "Waterfall")      # rock may stand in rock, bridges and piers hang over the ground
FLOOR = ("Church_Path", "Paving", "Pale_Slab", "Cobble", "Quay", "Bridge_Apron", "City_Gate", "Guard_Gate", "Castle_Court", "Well_", "Slab_")      # their lowest part is a floor of stone
TALL = {"pine": 34.0, "shrub": 15.0, "rock": 6.0}
def house(file): return not any(w in file for w in SOFT + NATURE)      # ground may not come up inside
_points = {}
def points(file):
    """points on the faces of a model, no two farther apart than 2.5 units: x, y on the ground, height"""
    if file in _points: return _points[file]
    for d in (ASSETS, os.path.join(ASSETS, "game/near")):
        p = os.path.join(d, file)
        if os.path.exists(p): break
    else: _points[file] = np.zeros((0, 3), np.float32); return _points[file]
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; T = []
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; c = {"SCALAR": 1, "VEC3": 3}[a["type"]]; return np.frombuffer(B, {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]], a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    for q in j["nodes"]:
        if "mesh" not in q: continue
        for m in j["meshes"][q["mesh"]]["primitives"]: T.append(acc(m["attributes"]["POSITION"])[acc(m["indices"]).ravel()].reshape(-1, 3, 3) * np.array(q.get("scale", [1, 1, 1])) + np.array(q.get("translation", [0, 0, 0])))
    T = np.concatenate(T); k = np.ceil(np.maximum.reduce([np.linalg.norm(T[:, a] - T[:, b], axis=1) for a, b in ((0, 1), (1, 2), (0, 2))]) / 2.5).astype(int).clip(1, 200); out = []
    for q in np.unique(k): u = np.array([(a / q, c / q) for a in range(q + 1) for c in range(q + 1 - a)]); t = T[k == q]; out.append((t[:, None, 0] * (1 - u.sum(1))[None, :, None] + t[:, None, 1] * u[None, :, :1] + t[:, None, 2] * u[None, :, 1:]).reshape(-1, 3))
    P = np.concatenate(out); P = np.unique(np.round(P), axis=0) if len(P) > 4000 else P; _points[file] = P[:, [0, 2, 1]].astype(np.float32); return _points[file]
def covered(d):
    """cells of a room of which a quarter or more is taken by something solid that rises above the ground"""
    seen = []; far = 1 << 20
    for i in d["items"]:
        if not house(i[0]): continue
        Q = points(i[0]); a = math.radians(i[4]); c, s_ = math.cos(a) * i[5], math.sin(a) * i[5]; Q = Q[Q[:, 2] * i[5] > 5]
        seen.append(np.unique((((Q[:, 0] * c + Q[:, 1] * s_ + i[1]) // RES).astype(np.int64) + far) * 2 * far + ((-Q[:, 0] * s_ + Q[:, 1] * c + i[2]) // RES).astype(np.int64) + far))
    if not seen: return set()
    t = np.unique(np.concatenate(seen)); q, n = np.unique(np.stack([(t // (2 * far) - far) // K, (t % (2 * far) - far) // K]), axis=1, return_counts=True); return set(map(tuple, q[:, n >= 4].T.tolist()))
def kept_covered(d):
    """covered(), kept in ~/.landstalker_remake/build/land as long as the things of the room and their models are the same (a minute for the whole island)"""
    I = [i[:6] for i in d["items"] if house(i[0])]; stamp = []
    for f in sorted({i[0] for i in I}):
        p = next((q for q in (os.path.join(ASSETS, f), os.path.join(ASSETS, "game/near", f)) if os.path.exists(q)), None); stamp.append((f, os.stat(p).st_size, int(os.stat(p).st_mtime)) if p else (f,))
    o = os.path.expanduser("~/.landstalker_remake/build/land"); p = os.path.join(o, hashlib.sha1(json.dumps([I, stamp, RES]).encode()).hexdigest()[:20] + ".json")
    if os.path.exists(p): return {tuple(q) for q in json.load(open(p))}
    v = covered(d); os.makedirs(o, exist_ok=True); json.dump(sorted([int(a), int(b)] for a, b in v), open(p + ".neu%d" % os.getpid(), "w")); os.replace(p + ".neu%d" % os.getpid(), p); return v
def ponds(d, cells, box, moat):
    """water inside a room that is not joined with its edge (630: the pond in the meadow became a mound of earth, user 2026-12-25); with `moat` all water inside"""
    W = {(x, y) for x, y, k, _ in d["ground"] if k == "w" and (x, y) not in cells and box[0] <= x <= box[1] and box[2] <= y <= box[3]}; out = set(); seen = set()
    for q in W:
        if q in seen: continue
        part = [q]; seen.add(q)
        for a, b in part:
            for k in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if k in W and k not in seen: seen.add(k); part.append(k)
        if moat or not any(x in box[:2] or y in box[2:] for x, y in part): out.update(part)
    return out
class Lay:
    """all things of the rooms R on the texels: thing = something solid stands there from the ground on, stone = a floor of stone, house = the same without rocks and trees, lo / hi = lowest and highest part above each texel, foot = height the thing stands on; heights as in P"""
    def __init__(me, D, P, x, y, S, R):
        me.D, me.P, me.x, me.y, me.S, me.R = D, P, x, y, S, R; me.lo = np.full(S, 1e9, np.float32); me.hi = np.full(S, -1e9, np.float32); me.foot = np.full(S, 1e9, np.float32); me.thing = np.zeros(S, bool); me.stone = np.zeros(S, bool); me.inner = np.zeros(S, bool); me.flat = np.zeros(S, bool); me.house = np.zeros(S, bool); me.paved = np.zeros(S, bool); me.which = np.zeros(S, np.int32); me.names = [("", 0)]; me.kept = {n: [] for n in R}
        for n in R:
            for i in D[n]["items"] + [b[:5] + [1] for b in D[n].get("baked", [])]:
                if any(w in i[0] for w in SOFT): continue
                Q = points(i[0])
                if not len(Q): continue
                a = math.radians(i[4]); c, s_ = math.cos(a) * i[5], math.sin(a) * i[5]; X = ((Q[:, 0] * c + Q[:, 1] * s_ + i[1] + P[n][0] - x) // RES).astype(int); Y = ((-Q[:, 0] * s_ + Q[:, 1] * c + i[2] + P[n][1] - y) // RES).astype(int); base = i[3] + P[n][2]; Z = Q[:, 2] * i[5] + base; ok = (X >= 0) & (Y >= 0) & (X < S[1]) & (Y < S[0]); X, Y, Z = X[ok], Y[ok], Z[ok]
                if not len(X): continue
                w = (slice(Y.min(), Y.max() + 1), slice(X.min(), X.max() + 1)); q = (Y.max() + 1 - Y.min(), X.max() + 1 - X.min()); lo = np.full(q, 1e9, np.float32); hi = np.full(q, -1e9, np.float32); np.minimum.at(lo, (Y - Y.min(), X - X.min()), Z); np.maximum.at(hi, (Y - Y.min(), X - X.min()), Z)
                low = lo < base + 9; inner = ND.binary_fill_holes(low) & ~low if house(i[0]) else np.zeros(q, bool)
                if inner.any(): part, m = ND.label(inner); size = ND.sum(inner, part, range(m + 1)); inner &= (hi > base + 20) | (size[part] < 60)      # under a roof or a shaft; the flower beds between a front and its stairs are open ground
                solid = low & (hi > base + 5) | inner; stone = low & (hi > base - 3) if any(f in i[0] for f in FLOOR) else np.zeros(q, bool)      # walls and what they shut in; a roof that only hangs over the ground is nothing
                lo[inner] = base; hi[inner] = np.maximum(hi[inner], base + 40); me.kept[n].append((i, w, solid)); new = low | inner | (hi > -1e8); me.names.append((os.path.basename(i[0]), n))
                me.lo[w] = np.minimum(me.lo[w], lo); me.hi[w] = np.maximum(me.hi[w], hi); me.thing[w] |= solid; me.house[w] |= solid & house(i[0]); me.paved[w] |= stone & any(f in i[0] for f in FLOOR[:8]); me.stone[w] |= stone & ("Pale_Slab" not in i[0]); me.flat[w] |= stone & ("Church_Path" in i[0]); me.inner[w] |= inner; me.foot[w] = np.where(solid | stone, np.minimum(me.foot[w], base), me.foot[w]); me.which[w] = np.where(new & ~(me.thing[w] & ~solid), len(me.names) - 1, me.which[w])
    def each(me, n): return me.kept[n]
    def stands_in(me, k, X, Y, z, size, stem=False):
        """what this plant would stand in: (name, room) or None.  Stem: within 5 units; leaves: the middle two thirds of the crown, over half of the height; stem = only its foot counts (a hedge may lean on a wall)"""
        a, b = int((Y - me.y) // RES), int((X - me.x) // RES); r, crown, tall = max(1, round({"pine": 4, "shrub": 5, "rock": 4}[k] * size / RES)), max(1, round({"pine": 7, "shrub": 6, "rock": 4}[k] * size / RES)), TALL[k] * size
        for c, up in ((1, 1.0),) if stem else ((r, 1.0), (crown, 4.0)):
            w = (slice(max(0, a - c), a + c + 1), slice(max(0, b - c), b + c + 1)); q = (me.lo[w] < z + tall * (1 if c <= r else .75)) & (me.hi[w] > z + up) & (me.thing[w] | (me.lo[w] > z + up) | me.stone[w])
            if c <= r: q |= me.stone[w]
            if q.any(): t = np.argwhere(q)[0]; return me.names[me.which[w][t[0], t[1]]]
        return None
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cells_of(n, d):      # with what the game lays over the map (route.gd _cells_of): beds of flowers, the mended bridge
    c = WO.cells(n)
    for q in d.get("soft", []) + d.get("extra_cells", []): c[(int(q[0]), int(q[1]))] = (q[2], 0)
    return c
def set_in(o, name, old, inner, whole, frame, h, paint, plants, level, walk, rooms, made, was, boxes, T, BOX, part, field, maze, known):
    """a part made new goes into the finished land: its middle is new, towards its edge new runs into old, everything outside stays as it is"""
    FY, FX, FH, FW = whole; y0, x0, H, W = frame; S = (FH * K, FW * K); file = lambda e: os.path.join(o, name + e); full = np.fromfile(file(".bin"), "<f2").reshape(S); pic = np.array(Image.open(file(".png"))); a, b, c, d = inner; w = (slice((a - y0) * K, (b - y0) * K), slice((c - x0) * K, (d - x0) * K)); W_ = (slice((a - FY) * K, (b - FY) * K), slice((c - FX) * K, (d - FX) * K))
    gy, gx = [np.minimum(np.arange(n) + (0 if at_lo else 1e6), np.arange(n)[::-1] + (0 if at_hi else 1e6)) for n, at_lo, at_hi in (((b - a) * K, a > FY, b < FY + FH), ((d - c) * K, c > FX, d < FX + FW))]; u = smooth(0, SEAM * K, np.minimum(gy[:, None], gx[None]) + .5)
    was_h = full[W_].astype(np.float64); fresh = h[w]; mix = np.where(np.abs(fresh - was_h) < .3, fresh, was_h * (1 - u) + fresh * u); seam = u < .999; print("landscape: at the seam old and new differ by %.2f on average, %.1f at most, on %.2f %% of it by more than a unit" % (np.abs(fresh - was_h)[seam].mean(), np.abs(fresh - was_h)[seam].max(), 100 * (np.abs(fresh - was_h)[seam] > 1).mean()))
    full[W_] = mix.astype("<f2"); new_p = (np.clip(paint[w], 0, 1) * 255).astype(np.uint8); pic[W_] = np.where((np.abs(new_p.astype(int) - pic[W_]) < 2), new_p, np.round(pic[W_] * (1 - u[..., None]) + new_p * u[..., None])).astype(np.uint8); lift = mix - fresh
    inside = lambda q: a * 16 <= q[1] < b * 16 and c * 16 <= q[0] < d * 16; up = lambda X, Y: float(lift[min(lift.shape[0] - 1, int((Y / 16 - a) * K)), min(lift.shape[1] - 1, int((X / 16 - c) * K))])
    old["plants"] = {k: [q for q in old["plants"].get(k, []) if not inside(q)] + [[q[0], q[1], round(q[2] + up(q[0], q[1]), 1), q[3], q[4]] for q in v if inside(q)] for k, v in plants.items()}
    lv = old["level"]; r = lv["res"] // 16; ya, xa = (y0 - FY) // r, (x0 - FX) // r      # height and colour of the water, a value for every 4 x 4 cells
    for k in ("data", "swamp"):
        g = np.array(lv[k]).reshape(lv["h"], lv["w"]); m = np.array(level[k]).reshape(level["h"], level["w"]); i0, i1, j0, j1 = (a - FY + r - 1) // r, (b - FY) // r, (c - FX + r - 1) // r, (d - FX) // r; g[i0:i1, j0:j1] = m[i0 - ya:i1 - ya, j0 - xa:j1 - xa]; lv[k] = [round(float(v), 2) for v in g.ravel()]
    TX = 256 // RES; ty, tx = -(-S[0] // TX), -(-S[1] // TX)
    for y in range(W_[0].start // TX, min(ty, W_[0].stop // TX + 1)):
        for x in range(W_[1].start // TX, min(tx, W_[1].stop // TX + 1)): q = full[y * TX:(y + 1) * TX + 1, x * TX:(x + 1) * TX + 1]; old["lows"][y * tx + x] = round(float(q.min()), 1); old["highs"][y * tx + x] = round(float(q.max()), 1)
    W0 = json.load(open(file(".walk"))); gone = [n for n in W0 if n not in rooms]
    for n in gone: del W0[n]
    for n, v in walk.items():      # cell by cell: inside the part the new ones
        t = T[int(n)]; g = 14; bx = BOX[int(n)]; X0, X1, Y0, Y1 = max(bx[0] - g, FX - t[0]), min(bx[1] + g + 1, FX + FW - t[0]), max(bx[2] - g, FY - t[1]), min(bx[3] + g + 1, FY + FH - t[1]); soft = np.zeros((Y1 - Y0, X1 - X0), bool); e = W0.get(n); fits = e and int(n) not in part and (e["x"], e["y"], len(e["soft"])) == (X0, Y0, Y1 - Y0)
        if fits: soft[:] = [[c_ == "1" for c_ in row] for row in e["soft"]]
        near = lambda x, y: a <= y + t[1] < b and c <= x + t[0] < d
        for j, row in enumerate(v["soft"]):
            for i, s_ in enumerate(row):
                if near(i + v["x"], j + v["y"]): soft[j + v["y"] - Y0, i + v["x"] - X0] = s_ == "1"
        W0[n] = dict(x=X0, y=Y0, soft=["".join("1" if q else "0" for q in row) for row in soft], set=[q for q in (e["set"] if fits else []) if not near(q[0], q[1])] + [[q[0], q[1], round(q[2] + (0 if known[q[1] + t[1] - y0, q[0] + t[0] - x0] else up((q[0] + t[0]) * 16 + 8, (q[1] + t[1]) * 16 + 8)), 1)] + q[3:] for q in v["set"] if near(q[0], q[1])])
    was = {n: v for n, v in was.items() if n in rooms}; was.update(made); old.update(rooms=rooms, maze=maze, made=was, boxes={n: v for n, v in boxes.items() if n in was})
    for e, put in ((".bin", lambda f: full.tofile(f)), (".png", lambda f: Image.fromarray(pic, "RGBA").save(f, "PNG")), (".walk", lambda f: json.dump(W0, open(f, "w"), separators=(",", ":"))), (".json", lambda f: json.dump(old, open(f, "w")))): put(file(e) + ".neu")
    for e in (".bin", ".png", ".walk", ".json"): os.replace(file(e) + ".neu", file(e))
    print("landscape: %d x %d cells set into the land" % (d - c, b - a), {k: len(v) for k, v in old["plants"].items()})
GROW, RIM, SEAM, AROUND = 40, 14, 16, 60      # cells, a part of the land: how far round the changed rooms it is made new; the rim of the window without rooms; how wide old and new run into each other; what is reckoned besides, only to know what lies near
def path_edges(paint, kind, nearest, skip, boxes, x0, y0):
    """Round the corners of the joined dirt paths without moving their centre lines.
    Paint last, so placement of plants and the walk map stay independent of this pass."""
    dirt = kind == "d"
    if not dirt.any(): return
    area = ND.maximum_filter(dirt, 5) & ~np.isin(nearest, list(skip))
    # Also protect the gaps between cells inside the Greenmaze rooms.
    for n in PLANTED:
        if str(n) in boxes:
            a, b, c, d = boxes[str(n)]
            area[max(0, c-y0):max(0, d-y0+1), max(0, a-x0):max(0, b-x0+1)] = False
    # Keep paving and quays, including their soft borders.
    area &= ~ND.maximum_filter(kind == "k", 3)
    expand = lambda a: a.repeat(K, axis=0).repeat(K, axis=1)
    scale = 255 if paint.dtype == np.uint8 else 1
    use = expand(area) & (paint[..., 2] < .49 * scale)
    field = ND.gaussian_filter(expand(dirt).astype(np.float32), K * .27)
    paint[..., 0][use] = scale * smooth(.32, .64, field[use])

def main(name, PART_=None, repaint=None):
    """PART_ = rooms that changed ("auto" = those whose file is not the one the land was made from): only the land round them is made new and set into the finished land (user 2026-12-26: 'nicht vor jedem Test eine halbe Stunde').  Returns how many changed rooms are left for another round"""
    WET, seed = LANDS[name]["sea"], LANDS[name]["seed"]; R, SEA = list(WET), 0.0; frame = {}; fbm = lambda shape, size, k, *a, **q: globals()["fbm"](frame.get(tuple(shape), shape), size, k + seed, *a, part=frame.get(("part",) + tuple(shape)), **q)
    MAP = {int(k): v for k, v in json.load(open(WO.FILE)).items()}; P = {n: [MAP[n][0], MAP[n][1], MAP[n][2] - WET[n]] for n in R}; D = {n: WO.load(n) for n in R}; C = {n: cells_of(n, D[n]) for n in R}; T = {n: (P[n][0] // 16, P[n][1] // 16, P[n][2]) for n in R}; core = {}; BOX = {n: (min(x for x, _ in C[n]), max(x for x, _ in C[n]), min(y for _, y in C[n]), max(y for _, y in C[n])) for n in R}; ringw = {}; ringl = {}; RH = {n: {(x, y): h for x, y, _, h in D[n]['ground']} for n in R}
    made = {str(n): hashlib.sha1(json.dumps([D[n], sorted(C[n].items()), P[n]], sort_keys=True).encode()).hexdigest()[:12] for n in R}; old = None; LEFT_ = 0      # the state of every room this land is made from
    if PART_:
        old = json.load(open(os.path.join(ASSETS, "landscape", name + ".json"))); was = old.get("made")
        if was is None or "needles" not in old: raise SystemExit("landscape: this land does not know yet what it was made from: build it whole once")
        if PART_ == "auto": PART_ = [n for n in R if was.get(str(n)) != made[str(n)]] + [int(n) for n in was if int(n) not in P]
        if not PART_: print("landscape: nothing has changed"); return 0
        spot = {}
        for n in PART_:      # where the room lies and where it lay
            q = [(BOX[n][0] + T[n][0], BOX[n][1] + T[n][0], BOX[n][2] + T[n][1], BOX[n][3] + T[n][1])] if n in P else []; q += [old["boxes"][str(n)]] if str(n) in old["boxes"] else []; spot[n] = (min(b[0] for b in q), max(b[1] for b in q), min(b[2] for b in q), max(b[3] for b in q))
        todo = [PART_[0]]; rest = list(PART_[1:])
        for n in todo:
            for m in rest[:]:
                if spot[m][0] < spot[n][1] + 2 * GROW and spot[n][0] < spot[m][1] + 2 * GROW and spot[m][2] < spot[n][3] + 2 * GROW and spot[n][2] < spot[m][3] + 2 * GROW: todo.append(m); rest.remove(m)
        PART_ = todo; LEFT_ = len(rest); inner = (min(spot[n][2] for n in PART_) - GROW, max(spot[n][3] for n in PART_) + GROW + 1, min(spot[n][0] for n in PART_) - GROW, max(spot[n][1] for n in PART_) + GROW + 1); print("landscape: made new round the rooms", PART_, "still to do: %d" % LEFT_, flush=True)
    plant = lambda file: file.endswith(("Pine.glb", "Shrub.glb")); things = {(n, int(i[1] // 16), int(i[2] // 16)) for n in R for i in D[n]["items"] if plant(i[0])}; bushes = set(); lone = set(); climbs = []; solid = set(); holes = set(); steps = []      # cells he stands on above the ground: with their bush, without anything in the list, trunks of big trees
    trunk = lambda n, x, y: any(i[0].endswith(("_Tree.glb", "Bear.glb")) and math.hypot(i[1] - x * 16 - 8, i[2] - y * 16 - 8) < (53 if "Tree" in i[0] else 12) for i in D[n]["items"]) or any("trees/Forest_" in i[0] and math.hypot(i[1] - 36 - x * 16 - 8, i[2] - 36 - y * 16 - 8) < (53 if "Tree.glb" in i[0] else 90) for i in D[n]["items"]); bridged = lambda n, x, y: any(any(w in i[0] for w in ("Bridge", "Boardwalk", "Pier", "Raft_Dock")) and math.hypot(i[1] - x * 16 - 8, i[2] - y * 16 - 8) < (60 if "Boardwalk" in i[0] else 40) for i in D[n]["items"])
    POND = {n: ponds(D[n], C[n], BOX[n], n in MOAT | BROOK) for n in R if n not in (COAST | GARDEN) - BROOK}; print("landscape: cells of ponds inside the rooms:", {n: len(v) for n, v in POND.items() if v})
    COVER = {n: kept_covered(D[n]) for n in R}      # cells where a thing stands: what he can stand on there is that thing, no rock and no bush (terrace of the inn: rock went through it; stone rows of the castle, crates, the well: bushes in them; user 2026-12-25)
    for n in R:
        g = {(x, y): (k, h) for x, y, k, h in D[n]["ground"]}; way = {(q[0], q[1]): q[2] for q in D[n].get("way", [])}
        for (x, y), (k, h) in g.items():
            q = (x + T[n][0], y + T[n][1])
            if (x, y) in C[n]:
                b, top = bool(C[n][(x, y)][1]), C[n][(x, y)][0]; item = (n, x, y) in things; high = not b and k != "w" and top - h > 2.5 and not trunk(n, x, y) and (x, y) not in COVER[n]; h = top if high else h; high and steps.append("%d: %d,%d" % (n, x, y))      # the ground of the room file is the truth; the height in the cells file is what he STANDS on (a bush is ground + 1, the trunk of a big tree + 3): taken as ground it heaped mounds under bushes and trees (user 2026-12-25)
                if k == "w": core[q] = (SEA - 26, "w", True, n) if b or top - h < 1 or bridged(n, x, y) else (16.0 * top + T[n][2], "g", False, n)      # a way over water without a bridge is a bank
                else: core[q] = (16.0 * (h if b else min(h, top)) + T[n][2], k if k != "r" else "g", b or top > h, n)
                # (until 2027-01-01 a bush on a step of a way up became a step of lawn, 52 of them: the room files hold only what is drawn now, 474 lost a whole hedge to it and got green ledges; he can jump on bushes as in the original)
                if not b and top > h and k != "w": (solid if (x, y) in COVER[n] else bushes if item else lone if not trunk(n, x, y) and not bridged(n, x, y) and not any("Bollard" in i[0] and math.hypot(i[1] - x * 16 - 8, i[2] - y * 16 - 8) < 20 for i in D[n]["items"]) else solid).add(q)
            elif (x, y) in way: core.setdefault(q, (SEA - 26, "w", True, n) if bridged(n, x, y) and n in SWAMP | PIERS else (16.0 * way[(x, y)] + T[n][2], "k" if k == "k" else "d", False, n))
            elif k != "w" and BOX[n][0] <= x <= BOX[n][1] and BOX[n][2] <= y <= BOX[n][3]: core.setdefault(q, (16.0 * h + T[n][2], k, True, n)); holes.add(q)      # a hole in the map inside the room is its rock or its lawn
            elif k == "w" and (x, y) in POND.get(n, ()): core.setdefault(q, (SEA - 26, "w", True, n))      # a pond, or the moat of the town: the water of the original, shore on the cell
            else: (ringw if k == "w" else ringl).setdefault(q, n)
        for e in D[n].get("skip", []):      # an opening in the rock (cave arch, gate): behind the edge the ground stays low, the model has its own back
            a, b = (e[0], e[1]), (e[2], e[3]); ka, kb = [(c[0] + T[n][0], c[1] + T[n][1]) for c in (a, b)]; va, vb = core.get(ka), core.get(kb)
            ha, hb = [16.0 * g[c][1] + T[n][2] if c in g else -1e9 for c in (a, b)]
            if ha == hb: continue
            up, low, d = (a, min(ha, hb), (a[0] - b[0], a[1] - b[1])) if ha > hb else (b, min(ha, hb), (b[0] - a[0], b[1] - a[1]))
            for i in (0, 1): core[(up[0] + d[0] * i + T[n][0], up[1] + d[1] * i + T[n][1])] = (low, "o", True, n)      # o = opening: nothing grows there
        for x, y, a, b in D[n].get("roof", []):      # the rock goes on over a way in (Greenmaze: he walks under it): as high as its neighbour cell a, b; the opening itself is cut by godot/openings.gd (2026-12-31)
            v = core.get((a + T[n][0], b + T[n][1])); v and core.__setitem__((x + T[n][0], y + T[n][1]), (v[0], v[1], True, n))
        for (x, y), v in C[n].items():      # piers over open water (493): nothing of ours comes near
            q = (x + T[n][0], y + T[n][1])
            if (x, y) not in g and n in (493, 543): core.setdefault(q, (SEA - 26, "w", True, n))
    for n in R:                      # "lake" of a room file: [x from, x to, y from, y to] in its cells = open water beyond its map, as deep as the sea (Destel: 488 .. 525; its surface is a sheet of its own, godot/areas/out_destel.gd "pools")
        for q in D[n].get("lake", []):
            for y in range(q[2], q[3] + 1):
                for x in range(q[0], q[1] + 1): core.setdefault((x + T[n][0], y + T[n][1]), (SEA - 26, "w", True, n))
    for n in R:                      # "lawn" of a room file: [x from, x to, y from, y to, height] in its cells = meadow beyond its map, as high as said: in the gap between two rooms the land sank to the water and the moat of Mercator put out tongues (630, 2026-12-27)
        for q in D[n].get("lawn", []):
            for y in range(q[2], q[3] + 1):
                for x in range(q[0], q[1] + 1): core.setdefault((x + T[n][0], y + T[n][1]), (16.0 * q[4] + T[n][2], "g", True, n))
    for n in R:                      # big buildings that reach beyond the map of their room (castle, city walls): level ground under them; ships: free water
        for i in D[n]["items"]:
            f = i[0]; ship = "Ship" in f or "Pier_" in f; a, b, c, d = box(f)
            if not ship and (max(b - a, d - c) * i[5] < 30 or any(w in f for w in ("_Tree", "Forest_Large", "Boardwalk", "Bridge", "Rock_", "Cave_", "Gate_Recess", "Reeds", "Stumps", "Sea_", "Tulip", "Flower", "Pine", "Shrub", "Sand_", "Dock", "Raft", "Fountain"))): continue
            w, v = math.cos(math.radians(i[4])), math.sin(math.radians(i[4])); X, Y = i[1] + P[n][0], i[2] + P[n][1]; r_ = max(abs(a), abs(b), abs(c), abs(d)) * i[5] + 16
            for y in range(int((Y - r_) // 16), int((Y + r_) // 16) + 1):
                for x in range(int((X - r_) // 16), int((X + r_) // 16) + 1):
                    p, q = x * 16 + 8 - X, y * 16 + 8 - Y; p, q = (p * w - q * v) / i[5], (p * v + q * w) / i[5]
                    if (x, y) not in core and a - 8 <= p <= b + 8 and c - 8 <= q <= d + 8: core[(x, y)] = (SEA - 26, "w", True, n) if ship else (i[3] + T[n][2], "g", True, n)
    print("landscape: bushes that stood on a step of a way up:", climbs); climbs = {(x + T[n][0], y + T[n][1]) for n, x, y in climbs}
    beside_ = {n: [p[1:3] if isinstance(p, list) else p["at"][:2] for p in D[n].get("people", []) if isinstance(p, list) or "at" in p] for n in R}      # firs a person stands between stay as they are (630: the woman at the window, user 2026-12-26)
    near8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
    print("landscape: cells far higher than their plant, taken as rock:", steps)
    print("landscape: ground below what he can stand on: %d bushes, %d cells of trunks, %d without anything in the list (they get a bush): %s" % (len(bushes), len(solid), len(lone), ["%d: %d,%d" % (core[q][3], q[0] - T[core[q][3]][0], q[1] - T[core[q][3]][1]) for q in sorted(lone)]))
    seen = set()                     # one to four such cells that stand alone above everything round them became needles beside the way: level with their neighbours
    for q0 in sorted(holes):
        if q0 in seen or core[q0][1] != "r": continue
        part = []; todo = [q0]; seen.add(q0); rim = []
        while todo:
            q = todo.pop(); part.append(q)
            for a, b in near8[:4]:
                k = (q[0] + a, q[1] + b)
                if k in holes and core[k][1] == "r": k in seen or (seen.add(k), todo.append(k))
                elif k in core and core[k][1] != "w": rim.append(core[k][0])
        if len(part) <= 4 and rim and max(rim) < core[q0][0] - 15:
            for q in part: core[q] = (max(set(rim), key=rim.count), "g", True, core[q][3])
    for q, v in list(core.items()):      # the court of the castle: its walls are a model, their height in the map is no rock
        if v[3] in (31, 32) and v[0] > T[v[3]][2] + 40: core[q] = (T[v[3]][2], "g", True, v[3])
    for q, v in list(core.items()):      # the quay is a piece of its own (cobbles, wall): our ground lies below it, at its edge below the water
        if v[1] == "k": core[q] = (SEA - 26 if any(core.get((q[0] + a, q[1] + b), (0, "w"))[1] == "w" for a, b in near8) else v[0] - 10, "k", v[2], v[3])
    # shoulders: the piece of way between two rooms was two cells of earth and nothing beside it: where a river or the sea ran close it became a dam as thin as the way, right between two wide places (610 / 439, user 2027-01-01).
    # Two cells of lawn on each side as high as the way, also over the water at the rim of a room's map; not where rock of the room stands beside it, not along bridges, piers, boardwalks and the raised ways of the Greenmaze
    beside_way = {}
    for n in R:
        if n in PLANTED | DAM | SWAMP | PIERS | GARDEN: continue
        for x, y, *_ in D[n].get("way", []):
            q = (x + T[n][0], y + T[n][1]); v = core.get(q)
            if (x, y) in C[n] or v is None or v[1] != "d": continue
            if any(u is not None and u[1] in "dgs" and not u[2] and 4 < abs(u[0] + WET[u[3]] - v[0] - WET[v[3]]) < 100 for u in (core.get((q[0] + i, q[1] + j)) for i in range(-4, 5) for j in range(-4, 5))): continue      # a way that climbs, or two rooms that do not meet at the same height: the ramp there makes its own banks (484 got a chessboard of steps)
            for i in range(-2, 3):
                for j in range(-2, 3):
                    p = (q[0] + i, q[1] + j); u = core.get(p)
                    if u is not None and (u[1] != "w" or (p[0] - T[u[3]][0], p[1] - T[u[3]][1]) in C[u[3]] or u[3] in PIERS | SWAMP): continue
                    if any(16.0 * RH[m][(p[0] - T[m][0], p[1] - T[m][1])] + T[m][2] + WET[m] > v[0] + WET[v[3]] + 8 for m in {n, ringl.get(p, n)} if p in ringl and (p[0] - T[m][0], p[1] - T[m][1]) in RH[m]): continue
                    far = i * i + j * j
                    if p not in beside_way or far < beside_way[p][0]: beside_way[p] = (far, (v[0], "g", True, v[3]))      # heights count from the sea of THEIR room (WET): the owner of the way, not the room whose list named it
    core.update({p: v for p, (_, v) in beside_way.items()}); print("landscape: shoulders of the ways between rooms: %d cells" % len(beside_way), flush=True)
    tall = {}                      # a cliff right at the edge of a room (426: the waterfall comes down there) belongs to the room: the first four cells of it
    for q, n in ringl.items():
        if q in core or q in ringw: continue
        t = 16.0 * RH[n][(q[0] - T[n][0], q[1] - T[n][1])] + T[n][2]; low = [core[(q[0] + a * i, q[1] + b * i)][0] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)) for i in (1, 2, 3, 4) if core.get((q[0] + a * i, q[1] + b * i), (0, 0, 0, 0))[3] == n]
        if low and t - max(low) >= 64: tall[q] = (t, "r", True, n)
    core.update(tall); print("landscape: cliffs at the edge:", {n: sum(v[3] == n for v in tall.values()) for n in R if any(v[3] == n for v in tall.values())}, flush=True)
    xs = [x for x, _ in core]; ys = [y for _, y in core]; x0, y0 = min(xs) - EDGE, min(ys) - EDGE; W, H = max(xs) + EDGE + 1 - x0, max(ys) + EDGE + 1 - y0; S = (H * K, W * K); print("landscape: %d x %d cells, %d x %d texels" % (W, H, S[1], S[0]), flush=True)
    known = np.zeros((H, W), bool); hc = np.zeros((H, W)); kind = np.zeros((H, W), "U1"); seacell = np.zeros((H, W), bool); wall = np.zeros((H, W), bool); land = np.full((H, W), np.nan)
    for (x, y), (h, k, b, n) in core.items(): i = (y - y0, x - x0); known[i] = True; hc[i] = h; kind[i] = k; seacell[i] = k == "w"; wall[i] = b
    won = set()          # the shore of a beach runs in bends, the map draws it with square notches (455, user 2026-12-26: 'unsauber'): the inner corners become sand he walks on
    if (kind == "s").any():
        ds, ni = ND.distance_transform_edt(kind != "s", return_indices=True); ki = ND.distance_transform_edt(~known, return_distances=False, return_indices=True); dry = (known & ~seacell)[tuple(ki)]
        for y, x in np.argwhere(seacell & (ds < 5) & ND.binary_opening(~dry, np.ones((6, 6))) & (FF.gauss(dry.astype(np.float32), 3.0) > .5)):
            o = (ni[0][y, x], ni[1][y, x]); hc[y, x] = hc[o]; kind[y, x] = "s"; seacell[y, x] = False; wall[y, x] = False; won.add((int(y), int(x))); n = core[(x + x0, y + y0)][3]; core[(x + x0, y + y0)] = (hc[y, x], "s", False, n)
        print("landscape: corners of the shore filled with sand: %d cells" % len(won))
    if (kind == "s").any(): ds = ND.distance_transform_edt(kind != "s"); hc = np.where(seacell & (ds < 7), SEA - np.clip(1 + 5.0 * (ds - 1), 1, 26), hc)      # a beach runs out under the water
    # ---- land or sea outside: what the rings say near the rooms, the chosen sides, then the nearest known, with a coast that winds
    for n in R:
        X = [x for x, _ in C[n]]; Y = [y for _, y in C[n]]; a, b, c, d = min(X) + T[n][0], max(X) + T[n][0], min(Y) + T[n][1], max(Y) + T[n][1]
        if SIDES.get(n):
            for y in range(c - 9, d + 10):
                for x in range(a - 16, b + 17):
                    i = (y - y0, x - x0)
                    if 0 <= i[0] < H and 0 <= i[1] < W and not known[i] and (x < a or x > b): land[i] = 1.0 if ("W" if x < a else "E") in SIDES[n] else 0.0
    for q, v in [(q, 0.0) for q in ringw] + [(q, 1.0) for q in ringl]:
        i = (q[1] - y0, q[0] - x0)
        if not known[i] and np.isnan(land[i]) and not SIDES.get(ringw.get(q, ringl.get(q))): land[i] = v
    land[known] = np.where(seacell[known], 0.0, 1.0); far = np.isnan(land); idx = ND.distance_transform_edt(far, return_distances=False, return_indices=True); land = land[tuple(idx)]
    jy, jx = ND.distance_transform_edt(~known, return_distances=False, return_indices=True); cy, cx = np.mgrid[:H, :W]; own = np.zeros((H, W), bool)
    for (x, y), v in core.items(): own[y - y0, x - x0] = v[3] in COAST
    lens = np.zeros((H, W), bool); ways_ = own & known & ~wall      # what lies between the lens and the ways of these rooms, whichever room is nearest
    for k in range(1, 23): lens[k:, k:] |= ways_[:-k, :-k]
    open_sea = ~known & (own[jy, jx] & (cy - jy + cx - jx > 0) | lens); lab, _ = ND.label(open_sea | (land < .5)); edge_ = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}; open_sea &= np.isin(lab, list(edge_)); land[open_sea] = 0.0      # only what is joined with the real sea, no ponds
    nearest = np.zeros((H, W), int)
    for (x, y), v in core.items(): nearest[y - y0, x - x0] = v[3]
    nearest = nearest[jy, jx]; cells_off = np.hypot(cy - jy, cx - jx); marsh = np.isin(nearest, list(SWAMP)); town = np.isin(nearest, list(TOWN)); land[~known & marsh & (cells_off > 13)] = 1.0
    nk = kind[jy, jx]; walkable = known & ~wall & ~seacell; lens_all = np.zeros((H, W), bool)      # lens_all: what lies between the lens and a way of any room
    for k in range(1, 20): lens_all[k:, k:] |= walkable[:-k, :-k]
    # ---- the belt: one saw where a room of the original ended (a straight wall of rock along its edge, a square corner, a trench between two rooms; user 2026-12-25: 'Die Raumuebergaenge sieht man halt immer noch sehr deutlich').
    # Our land goes on at the height of the room for a width that changes (0 .. 110 units), fills the notches between two rooms beside the way, and only THERE hill, cliff or shore begins.  Bushes and stones shut it (thicket below), not a wall
    ringsea = np.zeros((H, W), bool); river = np.zeros((H, W), bool)
    for q, n in ringw.items():
        if not known[q[1] - y0, q[0] - x0]: ringsea[q[1] - y0, q[0] - x0] = True; river[q[1] - y0, q[0] - x0] = BOX[n][0] <= q[0] - T[n][0] <= BOX[n][1] and BOX[n][2] <= q[1] - T[n][1] <= BOX[n][3]
    river |= ringsea & ~ND.binary_opening((land < .5) & (~known | seacell), np.ones((8, 8)))      # brooks of the rooms, also where they leave them; the sea beside a room is no brook
    neck = np.zeros((H, W), bool)
    for (x, y), v in core.items(): neck[y - y0, x - x0] = kind[y - y0, x - x0] != "w" and (x - T[v[3]][0], y - T[v[3]][1]) not in C[v[3]] and not v[2]      # the pieces of way between two rooms: there the belt is always wide
    ny_, nx_ = ND.distance_transform_edt(~known | neck, return_distances=False, return_indices=True);
    code = np.where(kind == "s", 1, np.where(kind == "g", 2, np.where(kind == "d", 4, 3))); stop_ = known & ~neck      # 1 sand, 2 lawn, 4 way, 3 anything else
    def first(axis, sg, far_):      # from every cell along the axis: how far to the first cell of a room, and what lies there
        d_, k_ = np.zeros((H, W), np.int16), np.zeros((H, W), np.int8)
        for t in range(1, far_):
            a_ = np.zeros((H, W), bool); c_ = np.zeros((H, W), np.int8); src = [slice(None)] * 2; dst = [slice(None)] * 2; src[axis], dst[axis] = (slice(t, None), slice(None, -t)) if sg > 0 else (slice(None, -t), slice(t, None)); a_[tuple(dst)] = stop_[tuple(src)]; c_[tuple(dst)] = code[tuple(src)]
            q = a_ & (d_ == 0); d_[q] = t; k_[q] = c_[q]
        return d_, k_
    lab_, m_ = ND.label(neck); tall_ = np.zeros(m_ + 1, bool)
    for k_, sl in enumerate(ND.find_objects(lab_), 1): tall_[k_] = sl[0].stop - sl[0].start >= sl[1].stop - sl[1].start
    dn, near_k = ND.distance_transform_edt(~neck, return_indices=True); up_ = tall_[lab_[tuple(near_k)]] if m_ else np.zeros((H, W), bool)
    E_ = {(ax, sg): first(ax, sg, 90) for ax in (0, 1) for sg in (-1, 1)}; da, ka = (np.where(up_, E_[(0, -1)][q], E_[(1, -1)][q]) for q in (0, 1)); dz, kz = (np.where(up_, E_[(0, 1)][q], E_[(1, 1)][q]) for q in (0, 1))
    any_ = lambda v: (ka == v) | (kz == v)      # a piece of way between two rooms goes on with what lies at its ENDS (451: sand on the way, because a beach lay beside it; user 2026-12-26)
    kind[neck & any_(1) & ~any_(4)] = "s"; kind[neck & any_(4)] = "d"; nk = kind[jy, jx].copy()
    side_ = ~known & (dn < 14) & (da > 0) & (dz > 0) & (da < 40) & (dz < 40) & (ka != 3) & (kz != 3); strip_ = side_ & ((dz * (ka == 1) + da * (kz == 1)) / np.maximum(1, da + dz) > .5); nk[side_] = "g"; nk[strip_] = "s"      # beside it the same: beach goes on to beach, lawn to lawn, no tongue of grass in the sand
    wet = np.zeros((H, W), np.float32)
    for (x, y), v in core.items(): wet[y - y0, x - x0] = WET[v[3]]
    wet = wet[jy, jx]; wet_a, wet_b, green_ = (ND.gaussian_filter(a, sig, mode="nearest") for a, sig in ((wet, 6.5), (wet, 30), ((marsh & (cells_off < 40)).astype(np.float32), 3))); near_sea = seacell[jy, jx]
    fill = ND.distance_transform_edt(~known, return_distances=False, return_indices=True); hn = hc[tuple(fill)]; levels = sorted(set(np.round(hc[known], 1)))
    # ---- up to here everything is reckoned in cells and for the whole map (cheap); from here on in texels, for a PART_ only in a window round it
    whole = (y0, x0, H, W); boxes = {str(n): [BOX[n][0] + T[n][0], BOX[n][1] + T[n][0], BOX[n][2] + T[n][1], BOX[n][3] + T[n][1]] for n in R}; Rall = R
    skip_paths = PLANTED | DAM | CLEAR | {n for n in R if D[n].get("paved")}
    if repaint:
        for folder in repaint:
            base = os.path.join(folder, name)
            info = json.load(open(base + ".json"))
            if [info[k] for k in ("x", "y", "w", "h", "res")] != [x0*16, y0*16, S[1], S[0], RES]:
                raise ValueError("island grid differs")
            changed = {int(n) for n in made if made[n] != info["made"].get(n)}
            print("Keeping rooms with different data:", sorted(changed))
            pic = np.array(Image.open(base + ".png"))
            red = pic[..., 0].copy()
            path_edges(pic, kind, nearest, skip_paths | changed, boxes, x0, y0)
            print(folder, "changed path texels:", np.count_nonzero(red != pic[..., 0]))
            Image.fromarray(pic).save(base + ".png.new", "PNG")
            os.replace(base + ".png.new", base + ".png")
        return
    if PART_:
        if [old["x"], old["y"], old["w"], old["h"]] != [x0 * 16, y0 * 16, S[1], S[0]]: raise SystemExit("landscape: the map has another size now (a room at its edge): build it whole once")
        a, b, c, d = inner; inner = (max(a, y0), min(b, y0 + H), max(c, x0), min(d, x0 + W)); wy0, wx0 = max(0, (inner[0] - y0 - AROUND - RIM) // 16 * 16), max(0, (inner[2] - x0 - AROUND - RIM) // 16 * 16); wy1, wx1 = min(H, -(-(inner[1] - y0 + AROUND + RIM) // 16) * 16), min(W, -(-(inner[3] - x0 + AROUND + RIM) // 16) * 16); win = (slice(wy0, wy1), slice(wx0, wx1))
        known, hc, kind, seacell, wall, open_sea, nearest, cells_off, marsh, town, nk, walkable, lens_all, river, neck, strip_, side_, wet, wet_a, wet_b, green_, near_sea, hn = (a[win].copy() for a in (known, hc, kind, seacell, wall, open_sea, nearest, cells_off, marsh, town, nk, walkable, lens_all, river, neck, strip_, side_, wet, wet_a, wet_b, green_, near_sea, hn)); land = land[win].copy()
        frame[((wy1 - wy0) * K, (wx1 - wx0) * K)] = S; frame[("part", (wy1 - wy0) * K, (wx1 - wx0) * K)] = (wy0 * K, wx0 * K, (wy1 - wy0) * K, (wx1 - wx0) * K); frame[(wy1 - wy0, wx1 - wx0)] = (H, W); frame[("part", wy1 - wy0, wx1 - wx0)] = (wy0, wx0, wy1 - wy0, wx1 - wx0)
        won = {(y - wy0, x - wx0) for y, x in won if wy0 + RIM <= y < wy1 - RIM and wx0 + RIM <= x < wx1 - RIM}; H, W, y0, x0 = wy1 - wy0, wx1 - wx0, y0 + wy0, x0 + wx0; S = (H * K, W * K); rim = np.ones((H, W), bool); rim[RIM:-RIM, RIM:-RIM] = False; known[rim] = walkable[rim] = neck[rim] = seacell[rim] = wall[rim] = False      # no room reaches the edge of the window: every loop that looks round a cell stays inside
        within = lambda x, y: RIM <= y - y0 < H - RIM and RIM <= x - x0 < W - RIM; core = {q: v for q, v in core.items() if within(*q)}; bushes, lone, solid, climbs = ({q for q in v if within(*q)} for v in (bushes, lone, solid, climbs))
        R = [n for n in R if boxes[str(n)][0] < x0 + W and boxes[str(n)][1] >= x0 and boxes[str(n)][2] < y0 + H and boxes[str(n)][3] >= y0]; D = dict(D)
        for n in R:
            D[n] = dict(D[n]); D[n]["items"] = [i for i in D[n]["items"] if within(int((i[1] + P[n][0]) // 16), int((i[2] + P[n][1]) // 16))]; D[n]["baked"] = [i for i in D[n].get("baked", []) if within(int((i[1] + P[n][0]) // 16), int((i[2] + P[n][1]) // 16))]; D[n]["deep"] = [q for q in D[n].get("deep", []) if within(q[0] + T[n][0], q[1] + T[n][1])]
        print("landscape: window %d x %d cells of %d x %d, %d rooms" % (W, H, whole[3], whole[2], len(R)), flush=True)
    owner = {(y - y0, x - x0): v[3] for (x, y), v in core.items()}; where = lambda y, x: "%s: %d,%d" % ((lambda n: (n, x + x0 - T[n][0], y + y0 - T[n][1]) if n else (0, x + x0, y + y0))(owner.get((int(y), int(x)))))      # room and cell, for the checks
    up = lambda a, order=0: ND.zoom(a, K, order=order, mode="nearest", grid_mode=True); big = lambda a: np.kron(a, np.ones((K, K)))
    Kn = big(known) > .5; dk = ND.distance_transform_edt(~Kn) * RES                                        # units to the nearest cell of the rooms
    dwat = ND.distance_transform_edt(~big(seacell | river).astype(bool)) * RES; mild = FF.gauss(big(~np.isin(nearest, list(HARD))), 5); small_ = lambda a: ND.zoom(a, K, order=1, mode="nearest", grid_mode=True)[:S[0], :S[1]].astype(np.float32)
    shore = big(nk == "s") > .5      # between two beaches he walks on the beach, not through a trench of earth
    lawns = FF.gauss(big(~np.isin(nearest, list(HARD - {633, 638}))), 5)      # the edge of the town in the east: lawn goes on there too, a trench of earth ran along it
    belt = (FF.gauss(big(known & ~seacell), 20) + 1.15 * FF.gauss(big(neck), 14)) * smooth(.75, 1, lawns) > .30 + .17 * fbm(S, 42, 81, 3) + .06 * fbm(S, 13, 82, 2)
    belt &= ~Kn & (big(np.isin(nk, ["w", "k"])) < .5) & (dwat > 14 + 10 * fbm(S, 20, 87, 2)) & (dk < np.where(shore, 20 + 26 * fbm(S, 36, 96, 2) + 130 * np.clip(3 * FF.gauss(big(neck), 14), 0, .5), 130)); lab, _ = ND.label(belt | Kn); belt &= np.isin(lab, np.unique(lab[Kn])); db = ND.distance_transform_edt(~(Kn | belt)) * RES; belt_ = FF.gauss(belt.astype(np.float32), 1.2)
    gentle = smooth(-.15, .4, fbm(S, 85, 83, 2)) * smooth(.75, 1, mild); pond = smooth(.22, .45, fbm(S, 64, 84, 3))      # where the hill behind it is a slope of grass and no cliff; where water stands in the low land
    wx, wy = fbm(S, 90, 3) * 34, fbm(S, 90, 4) * 34; yy, xx = np.meshgrid(np.arange(S[0], dtype=np.int32), np.arange(S[1], dtype=np.int32), indexing="ij"); bend = smooth(8, 120, dk)
    L = FF.gauss(big(land), 7); L = FF.sample(L, yy + wy * bend, xx + wx * bend) + .16 * fbm(S, 60, 5) * smooth(20, 160, dk)
    at = lambda wxu, wyu: (int((wyu / 16 - y0) * K), int((wxu / 16 - x0) * K)); free_ = big(known & ~wall) > .5
    # the height of the water: that of the room on its cells, further out it changes ever more slowly
    w1 = smooth(0, 60, dk); w2 = smooth(120, 700, dk); field = big(wet).astype(np.float32) * (1 - w1) + (small_(wet_a) * (1 - w2) + small_(wet_b) * w2) * w1
    gy, gx = np.gradient(field[::4, ::4], RES * 4); fast = FF.gauss((np.hypot(gx, gy) > .045).astype(float), 3); fast = ND.zoom(fast, 4, order=1, mode="nearest", grid_mode=True)[:S[0], :S[1]]; fast = np.pad(fast, ((0, S[0] - fast.shape[0]), (0, S[1] - fast.shape[1])), mode="edge")
    port = FF.gauss(big(np.isin(nearest, [641, 493]) & (cells_off < 34)), 6)      # ships come and go: deep water without rocks and banks
    bay_ = FF.gauss(big(open_sea), 5) * smooth(700, 420, dk); L = L * (1 - np.clip(1.6 * bay_, 0, 1) * smooth(4, 12, dk)); L = np.maximum(L, belt_); L = np.maximum(L, smooth(.2, .6, fast) * smooth(20, 60, dk)); print("landscape: water would run uphill on %.1f %% of the land, there are hills" % (100 * (fast > .4).mean()), flush=True)
    # an island: far out everything ends in the sea on the sides that are sea; inland goes on
    # ---- ground of the rooms: rounded terraces.  For every height the cells at least so high, softened and cut again: corners become curves, steps become banks
    curl = fbm(S, 13, 15, 2)      # curl: the edge of a bank winds a little, no straight wall of cells
    stand = np.argwhere(known & ~wall); rounder = (smooth(.75, 1, mild) * smooth(.3, .7, FF.gauss(big(ND.maximum_filter(hn, 3) - ND.minimum_filter(hn, 3) > 40), 4))).astype(np.float32); some_round = bool((rounder > 0).any()); shore_ = np.ones(S, np.float32)      # shore_: the edge of any water runs in a line, a slanting shore was a saw (636)
         # rounder: high cliffs of the rooms lose their square corners and wind more (blocks like cubes stood beside the way, 445 449), not in the town
    # where two rooms with another sea meet, the same level has two numbers: the step between the numbers was softened, the jump of the sea was not, and together they made a ridge and a ditch right across the way (438 / 451, 446, 428; user 2027-01-01).
    # There the steps are cut from the TRUE heights; not beside water, its edge is reckoned from the sea of the room
    seam = ND.maximum_filter(wet, 3, mode="nearest") - ND.minimum_filter(wet, 3, mode="nearest") > .5; seam &= ND.minimum_filter(ND.maximum_filter(known, 3).astype(np.uint8), 3, mode="nearest") > 0
    seam = ND.binary_dilation(seam, iterations=3) & ~ND.binary_dilation(seacell | river, iterations=3); seam_ = np.clip(FF.gauss(big(seam), 2), 0, 1).astype(np.float32); around = ND.binary_dilation(seam, np.ones((3, 3)), iterations=7)
    true_ = np.where(around, np.round(hn + wet, 1), 0.0); true_levels = sorted(set(np.unique(true_)))
    for again in (0, 1):
        hw = FF.terraces(hn, levels, K, curl, rounder, shore_, SEA, some_round, smooth)      # each step of the rooms softened and cut again
        if seam.any(): hw = hw * (1 - seam_) + (FF.terraces(true_, true_levels, K, curl, rounder, shore_, -1e6, some_round, smooth) - field) * seam_
        off = np.zeros((H, W)); mid = hw[stand[:, 0] * K + K // 2, stand[:, 1] * K + K // 2]; off[tuple(stand[np.abs(mid - hc[tuple(stand.T)]) > .5].T)] = 1
        if not off.any(): break
        tight_ = FF.gauss(big(ND.maximum_filter(off, 5)), 3); rounder = rounder * smooth(.05, 0, tight_); shore_ = shore_ * smooth(.05, 0, tight_); curl = curl * (tight_ < .02)      # not where he stands on a narrow place
    # ---- our own land outside
    hill = fbm(S, 150, 11, 5); ridge = fbm(S, 210, 12, 6, .52, True); small = fbm(S, 22, 13, 4)
    # every room counts its heights from its own sea; between two rooms the sea changes slowly (field), the nearest room at once: where 438 and 451 meet on one level the lawn beside the way sprang by 48, a needle of rock on each side of the join.
    # So the land outside follows the TRUE height of the nearest cell (2027-01-01)
    hn_ = big(hn) + big(wet)      # soften first, then take the sea off: the other way round the jump of the sea stays in it as a spike
    hs = FF.gauss(hn_, 26); hb = smooth(3, 16, dk); hb = hn_ * (1 - hb) + FF.gauss(hn_, 6) * hb; hs = np.where(dk < 60, hs * smooth(0, 60, dk) + hb * (1 - smooth(0, 60, dk)), hs) - field      # blurred, else a crease runs through the meadow where the nearest cell changes
    inland = ND.distance_transform_edt(L > .5) * RES; out = ND.distance_transform_edt(L <= .5) * RES      # units from the coast, both ways
    # the face beside the way: two steps with a ledge between them, that goes in and out in pillars and bays, so no wall is flat (his OK came with 'noch recht glatt', 2026-12-25)
    pill = fbm(S, 17, 61, 3, .5, True); bay = fbm(S, 48, 62, 3); inout = smooth(5, 22, db) * (15 * bay + 11 * (pill - .4)); df = db + inout; part = .5 + .28 * fbm(S, 55, 63, 2); ledge = 15 + 15 * smooth(-.5, .7, fbm(S, 40, 64, 2))
    high = 34 + 14 * small + 34 * (hill * .5 + .5); face = lambda a: part * smooth(2, 10 + 5 * small, a) + (1 - part) * smooth(ledge, ledge + 11, a); steepface = face; face = lambda a: steepface(a) * (1 - gentle) + smooth(0, 120, a) * gentle
    rise = high
    # the camera stands in the south east: there the land falls away beside the way and only slowly comes up again, in the north and west it rises
    iy, ix = ND.distance_transform_edt(~Kn, return_distances=False, return_indices=True); south = ((yy - iy) + (xx - ix) > 0).astype(float); near_ = smooth(24, 90, dk); front = FF.gauss(south, 4) * (1 - near_) + FF.gauss(south, 26) * near_; front = front * (dk > 0); front = smooth(.35, .75, front) * smooth(620, 240, dk)      # wide and soft further out: else the corners of the way throw straight furrows
    fall = -(30 + 13 * small + 12 * hill) * smooth(0, 14 + 60 * gentle, db) * smooth(420, 150, dk); rise = rise * (1 - front) + 0 * front
    Lh = np.maximum(hs, SEA + 26) + fall * front + rise * face(df) + smooth(30, 330, db) * (40 + 64 * hill) * (1 - .92 * front) + smooth(240, 900, dk) * smooth(60, 500, inland) * 520 * ridge ** 1.35
    Lh = np.where((front > .08) & (dk < 90 + 60 * gentle), np.minimum(Lh, hs - 3 * smooth(3, 12, db)), Lh)      # no needle in the inner corners of the way
    terr = 58.0; q = Lh / terr + .25 * hill; f = q - np.floor(q); step = terr * (np.floor(q) + smooth(.55, .95, f) - .25 * hill); some = smooth(-.1, .5, fbm(S, 120, 14, 3)) * smooth(26, 90, db) * .85; Lh = Lh * (1 - some) + step * some      # benches: meadows between bands of rock, as in the drawings
    park = np.isin(nearest, list(GARDEN)) & (cells_off < 9); park_ = FF.gauss(big(park | (known & np.isin(nearest, list(GARDEN)))), 3)
    calm_ = FF.gauss(big(town), 9) * smooth(620, 330, dk); Lh = np.where(calm_ > 0, Lh * (1 - calm_) + np.minimum(Lh, np.maximum(hs, SEA + 12) + (24 + 7 * small) * face(df) * (1 - front) + 10 * hill * smooth(20, 90, dk)) * calm_, Lh)      # between the parts of the town and round the castle
    Lh = Lh * (1 - np.clip(park_ * 1.3, 0, 1)) + hs * np.clip(park_ * 1.3, 0, 1)      # the lawn of the park goes on level
    low = SEA + 22 + 30 * (hill + .22) + 5 * small; low = np.where(front > .08, np.minimum(low, hs + 2), low); shelf = np.minimum(SEA + 8 + 3 * small - 26 * pond * smooth(16, 60, db), hs - 5); Lh = np.where(db > 0, np.maximum(Lh, shelf), Lh); dry = smooth(34, 84, db); Lh = np.where((db > 6) & (Lh < low) & (park_ < .1), Lh * (1 - dry) + (low + (Lh - low) * .12) * dry, Lh)      # low land is a meadow just above the water with a few lakes, no flooded plain; right beside the way it still drops, or water lies there: a meadow as high as the way would look open and be an unseen wall
    coast = smooth(0, 40 + 34 * (fbm(S, 70, 21) * .5 + .5), inland); beach = smooth(.05, .5, fbm(S, 110, 22)) * smooth(60, 160, dk)      # here the coast is steep, there it runs out flat
    Lh = SEA + 3 + (Lh - SEA - 3) * (coast ** (.35 + 1.5 * beach)); Lh = np.where(belt, hs + 1.2 * small * smooth(6, 20, dk), Lh); Sh = SEA - 6 - 40 * smooth(0, 90, out) + 5 * small; deep = FF.gauss(big(nk == "w"), 5) * smooth(110, 10, dk + 30 * bay); Sh = Sh * (1 - deep) + (SEA - 26 + 3 * small) * deep
    strand = smooth(.12, .42, fbm(S, 95, 23, 3)) * smooth(.5, .8, bay_); Sh = np.maximum(Sh, SEA + 5 - .17 * np.maximum(db - 14, 0) + 1.5 * small - 60 * (1 - strand))      # coves with a beach at the foot of the bank
    Sh = np.where(port > .1, np.minimum(Sh, SEA - 28 * smooth(.1, .5, port)), Sh)
    Oh = np.where(L > .5, Lh, Sh); rim_ = smooth(16, 6, np.where(belt, ND.distance_transform_edt(belt) * RES, db)) * smooth(4, 14, dk) * smooth(140, 100, dk); Oh = Oh * (1 - rim_) + FF.gauss(Oh, 1.6) * rim_      # the edge of the belt is a bank, not a cut
    # what belongs nowhere: puddles on the land (a slit of foam in the meadow, 450; a pool in the sand, 455), flat banks of sand that lie loose before a beach (464)
    lab, m = ND.label((Oh < SEA + 2) & ~(Kn & (hw < SEA))); size_ = ND.sum(np.ones(S), lab, range(m + 1)); hits = np.unique(lab[big(known & seacell) > .5]); ok = np.ones(m + 1, bool); ok[1:] = size_[1:] > 1100; ok[hits] = True; ok[np.unique(lab[big(river) > .5])] = True; pud = (lab > 0) & ~ok[lab]; Oh = np.where(ND.binary_dilation(pud, iterations=3) & (dk > 0), np.maximum(Oh, SEA + 6), Oh)
    lab, m = ND.label((Oh > SEA - 3) | Kn); top_l = ND.maximum(Oh, lab, range(m + 1)); size_ = ND.sum(np.ones(S), lab, range(m + 1)); mine_ = np.unique(lab[Kn]); lose = np.zeros(m + 1, bool); lose[1:] = (np.asarray(top_l)[1:] < SEA + 12) & (size_[1:] < 9000); lose[mine_] = False; loose_ = lose[lab]; Oh = np.where(loose_, SEA - 14, Oh); print("landscape: puddles filled %d texels, loose banks of sand sunk %d texels" % (pud.sum(), loose_.sum()))
    # where a room looks out on the open sea from its beach, the sea goes on: no bank of sand comes up again behind the edge of the room (455: a slit of water in the sand)
    if (kind == "s").any():
        off_ = seacell & ~river & (ND.distance_transform_edt(kind != "s") < 10); go_ = neck | (nk == "s") & ~known & (side_ | neck); far_s = (nk == "s") & ~known & ~go_ & (ND.distance_transform_edt(~known) > 1.5)
        dry = np.where(known, ~seacell, go_ | (~near_sea & ~far_s)); wide_sea = big(~known & ~go_ & (FF.gauss(dry.astype(np.float32), 3.0) < .5) & (ND.distance_transform_edt(~off_) < 18)) if off_.any() else np.zeros(S)
        land_ = big(go_ | known & ~seacell) > .5; w_ = np.clip(1.5 * FF.gauss(wide_sea.astype(np.float32), 5), 0, 1) * smooth(2, 22, ND.distance_transform_edt(~land_) * RES) * smooth(420, 260, dk) * (dk > 0)
        cap_ = SEA - np.clip(3 + .16 * ND.distance_transform_edt(~land_) * RES, 3, 30); print("landscape: sea kept open before the beaches: %d texels" % ((w_ > .5) & (Oh > SEA)).sum()); Oh = Oh * (1 - w_) + np.minimum(Oh, cap_) * w_
    # needles and little islands before the coast
    r = random.Random(77 + seed); stacks = np.full(S, -1e9)
    cand = np.argwhere((port < .05) & (out > 70) & (out < 330) & (dk > 90) & ~((front > .1) & (dk < 460)) & ~((south > 0) & (dk < 380))); spots = []
    for _ in range(30000):
        if PART_ or len(spots) >= LANDS[name]["needles"] or not len(cand): break
        y, x = cand[r.randrange(len(cand))]
        if all((y - b) ** 2 + (x - a) ** 2 > (170 / RES) ** 2 for b, a, _, _ in spots): spots.append((y, x, r.uniform(16, 46), r.uniform(36, 150)))
    more = []
    for y, x, rad, hh in spots:      # none like the other: slim needles, broad blocks with a step, low green islets, and small ones that stand round a big one
        kind_ = r.random(); a = r.uniform(0, math.pi); e = r.uniform(1.0, 1.8)
        if kind_ < .30: rad, hh = rad * 1.9, hh * .40
        elif kind_ < .55: rad, hh = rad * .8, hh * 1.05
        more.append((y, x, rad, hh, a, e))
        for _ in range(r.choice([0, 0, 1, 2, 3])): b = r.uniform(0, 6.28); d = (rad * e + r.uniform(8, 34)) / RES; more.append((int(y + d * math.sin(b)), int(x + d * math.cos(b)), rad * r.uniform(.25, .55), hh * r.uniform(.15, .7), r.uniform(0, 3.1), r.uniform(1, 1.6)))
    cand = np.argwhere((port < .05) & (bay_ > .7) & (dk > 40) & (dk < 300) & (L < .4))      # low rocks in the water before the coast, none high enough to hide him
    for y, x in [cand[r.randrange(len(cand))] for _ in range(min(120, len(cand) // 900))] if len(cand) and not PART_ else []: more += [(int(y + r.uniform(-9, 9)), int(x + r.uniform(-9, 9)), r.uniform(5, 15), r.uniform(4, 13), r.uniform(0, 3.1), r.uniform(1, 1.7)) for _ in range(r.choice([1, 2, 3]))]
    if PART_: more = [(int(q[0]) - (y0 - whole[0]) * K, int(q[1]) - (x0 - whole[1]) * K, *q[2:]) for q in old["needles"]]      # drawn by lot over the whole sea: a PART_ keeps those of the finished land
    needles = old["needles"] if PART_ else [[int(y), int(x), rad, hh, a, e] for y, x, rad, hh, a, e in more]
    for y, x, rad, hh, a, e in more:
        n = int(rad * e * 2.0 / RES) + 6; ya, yb, xa, xb = max(0, y - n), min(S[0], y + n), max(0, x - n), min(S[1], x + n)
        if ya >= yb or xa >= xb: continue
        w = (slice(ya, yb), slice(xa, xb)); u, v = (xx[w] - x) * math.cos(a) + (yy[w] - y) * math.sin(a), (yy[w] - y) * math.cos(a) - (xx[w] - x) * math.sin(a)
        d = np.hypot(u / e, v) * RES * (1 + .30 * small[w] + .30 * bay[w]) + 7 * (pill[w] - .4); lean = 1 - .30 * np.clip(u * RES / (rad * e), -1, 1)      # its top slopes to one side
        body = .62 * (1 - smooth(rad * .80, rad * 1.12, d)) + .38 * (1 - smooth(rad * .50, rad * .74, d)); stacks[w] = np.maximum(stacks[w], SEA - 64 + 64 * (1 - smooth(rad * .9, rad * 1.7, d)) + hh * lean * body + 5 * small[w])
    Oh = np.maximum(Oh, stacks)
    lip = 9 * smooth(-.2, .7, fbm(S, 14, 16, 3)); mix = smooth(.5 + lip, 7 + lip, dk); h = hw * (1 - mix) + Oh * mix      # the edge towards our land goes in and out
    dsand = np.where(big(seacell) > .5, ND.distance_transform_edt(big(kind == "s") < .5) * RES, 1e3) if (kind == "s").any() else np.full(S, 1e3); surf = np.clip(15 + 17 * fbm(S, 40, 97, 2) + 5 * fbm(S, 12, 98, 2), 3, 34); h = np.where((dsand < 60) & (dwat < 1), np.maximum(h, SEA + 3.2 * (1 - dsand / surf)), h)      # the edge of the water on a beach goes in and out, it was the edge of the cells
    # rock is not smooth: broken faces where it is steep, never where he walks
    dw = np.where(big(known & (wall & (kind == "r")) ) > .5, ND.distance_transform_edt(big(known & ~wall) < .5) * RES, 0); dr_ = np.where(Kn, dw, db)      # rock inside the rooms where nobody can stand is broken too
    broad = smooth(30, 60, ND.maximum_filter(dw, 25))      # a narrow ridge stays as it is, else it becomes a row of spikes
    h += broad * np.where(Kn, smooth(4, 40, dw) * (34 * bay + 22 * (pill - .4)) - 26 * smooth(1, 6, dw) * (1 - smooth(8 + 26 * pill, 14 + 34 * pill, dw)) * (bay > -.2), 0)
    gy, gx = np.gradient(h + field, RES); slope = np.hypot(gx, gy); steep = smooth(.6, 1.7, FF.gauss(slope, 1.6)); crag = fbm(S, 9, 31, 3) * 7 + fbm(S, 26, 32, 3, .5, True) * 11; h += crag * steep * smooth(5, 16, dr_)
    lay = 17.0; q = (h + 9 * bay + 5 * small) / lay; f = q - np.floor(q); cut = lay * (np.floor(q) + smooth(.30, .80, f)) - 9 * bay - 5 * small; h = np.where(h > SEA + 4, h + (cut - h) * .75 * steep * smooth(6, 18, dr_), h); gy, gx = np.gradient(h + field, RES); slope = np.hypot(gx, gy)      # layers of the rock stand out as small ledges
    # a waterfall comes out of a cliff: on both sides and behind it the rock stands higher than its top, and a gully leads to it (user 2026-12-25: from far it hung in the sky)
    # but never between the lens and ground he walks on: the rock of the fall of 426 stood 300 high right before the glade of 569, twenty cells away, and the game cut it open there, a thin blade of rock (user 2027-01-01).
    # sight: how high the land may stand without covering the walkable cells behind it (to the north west): one cell further on the diagonal hides 16 more, 9 leave room for the trees
    sight = ND.minimum_filter(np.where(walkable, hc + wet, 1e6), 7, mode="constant", cval=1e6)
    for t in range(1, 40): sight[1:, 1:] = np.minimum(sight[1:, 1:], sight[:-1, :-1] + 9)
    sight = ND.minimum_filter1d(ND.minimum_filter1d(small_(np.minimum(sight, 5000)), 2 * K + 1, axis=0), 2 * K + 1, axis=1); sight = FF.gauss(sight, 7) + 6 - field; by_fall = np.zeros(S, np.float32)
    for n in R:
        for i in D[n]["items"]:
            if "Cave_Fall" not in i[0]: continue
            a = math.radians(i[4]); fx, fy = math.sin(a), math.cos(a); X, Y = i[1] + P[n][0], i[2] + P[n][1]; top = i[3] + P[n][2] + 338 * i[5]; dx, dy = (xx + .5) * RES + x0 * 16 - X, (yy + .5) * RES + y0 * 16 - Y
            back = -(dx * fx + dy * fy); side = -dx * fy + dy * fx; rock_ = ~free_ & (back > 3)
            m = smooth(3, 9, back) * smooth(330, 150, back) * smooth(420, 240, np.abs(side) + 30 * bay); want = top + 6 + 1.15 * np.clip(back - 14, 0, 50 + 14 * bay) + 14 * bay + 12 * small + 9 * (pill - .4);      # a rocky slope above the edge: from far the coarse net of the land paints a whole cliff with what lies behind its edge
            h = np.where(rock_, np.maximum(h, h * (1 - m) + want * m), h)
            m = smooth(24, 15, np.abs(side + 16 * smooth(20, 140, back) * np.sin(back / 45))) * smooth(330, 230, back); bed = top - 5 + .05 * back + .35 * np.clip(back - 170, 0, 200); h = np.where(rock_, np.minimum(h, h * (1 - m) + np.minimum(h, bed) * m), h)
            by_fall = np.maximum(by_fall, rock_ * smooth(84, 56, back) * smooth(140, 100, np.abs(side)))      # the rock the water comes out of stays
            print("landscape: waterfall of %d: top %.0f, rock behind it %.0f, beside it %.0f and %.0f" % ((n, top) + tuple(h[at(X - fx * b + fy * c, Y - fy * b - fx * c)] for b, c in ((44, 0), (22, 45), (22, -45)))))
    sight = sight + 900 * by_fall; cut_ = ~Kn & (h > sight + 5 * small) & (sight < 3000); print("landscape: land of ours taken out of the view of walkable ground: %d texels, %.0f at most" % (cut_.sum(), (h - sight)[cut_].max() if cut_.any() else 0), flush=True); h = np.where(cut_, np.minimum(h, sight + 5 * small), h)
    gy, gx = np.gradient(h + field, RES); slope = np.hypot(gx, gy)
    L_ = Lay(D, P, x0 * 16, y0 * 16, S, R); print("landscape: rock taken out of houses and walls: %d texels" % (L_.house & (h > L_.foot + 1)).sum(), flush=True); h = np.where(L_.house, np.minimum(h, L_.foot), h)
    for n in R:                      # a bed of flowers lies on level earth: none over a ditch, no rock through it
        for i in D[n]["items"]:
            if not any(w in i[0] for w in ("Tulip_", "Flower_")): continue
            Q = points(i[0]); a = math.radians(i[4]); c, s_ = math.cos(a) * i[5], math.sin(a) * i[5]; Q = Q[Q[:, 2] < 3]; X = ((Q[:, 0] * c + Q[:, 1] * s_ + i[1] + P[n][0] - x0 * 16) // RES).astype(int); Y = ((-Q[:, 0] * s_ + Q[:, 1] * c + i[2] + P[n][1] - y0 * 16) // RES).astype(int)
            bed = np.zeros(S, bool); bed[Y, X] = True; bed &= ~free_ & ~L_.house; h[bed] = i[3] + P[n][2] - 1
    for n in R:                      # the drawbridge rests on both banks (user 2026-12-25: 'sitzt nicht ganz auf Land')
        for i in D[n]["items"]:
            if not i[0].endswith("Drawbridge.glb"): continue
            X, Y, z = i[1] + P[n][0], i[2] + P[n][1], i[3] + P[n][2]
            for y in (24, -50): a, b = at(X - 42, Y + y), at(X + 42, Y + y + 14); w = (slice(a[0], b[0] + 1), slice(a[1], b[1] + 1)); h[w] = np.maximum(h[w], z - 1)
    gy, gx = np.gradient(h + field, RES); slope = np.hypot(gx, gy)
    # ---- paint
    way = big((kind == "d") | (kind == "k")); wob = fbm(S, 10, 41, 3); keep_ = np.clip(1.6 * FF.gauss((ND.maximum_filter(L_.stone | L_.thing, 13)).astype(np.float32), 3), 0, 1); loose = smooth(.75, 1, mild) * (1 - keep_)
    sway = lambda a, k, amp: FF.sample(a.astype(np.float32), yy + amp * loose * fbm(S, 26, k, 2), xx + amp * loose * fbm(S, 26, k + 1, 2))      # ways and beaches wind a little (not beside houses, bridges, paving): the squares of the map had drawn them with a ruler
    way = FF.gauss(sway(way, 88, 3.4), 1.7) * (1 - loose) + FF.gauss(sway(way, 88, 3.4), 2.4) * loose; way = smooth(.36, .60, way + .13 * wob + .13 * fbm(S, 30, 86, 2) * loose); beach_ = np.maximum(sway(big((kind == "s") | strip_), 92, 4.0), (dsand < surf + 14).astype(float)); sand = big(kind == "s"); near = (h > SEA - 30) & (h < SEA + 15 + 8 * wob); sand = np.maximum(FF.gauss(sand, 1.2), near * smooth(1.1, .45, slope) * np.maximum(smooth(24, 70, db), smooth(.3, .6, FF.gauss(sway(big(nk == "s"), 92, 4.0), 4))))      # a beach of a room goes on outside
    wide = smooth(.12, .3, FF.gauss((h < SEA).astype(float), 16)); sand = np.maximum(FF.gauss(beach_, 1.6), sand * wide); sand = np.maximum(sand, smooth(.25, .6, strand) * smooth(SEA + 13, SEA + 8, h) * smooth(1.3, .7, slope) * (dk > 0))      # no sand on the lawn beside a brook
    stones = np.zeros((H, W), bool)
    for (x, y), v in core.items(): stones[y - y0, x - x0] = v[1] == "d" and bool(D[v[3]].get("paved"))
    laid = L_.paved.astype(float)
    for n in R:                      # stairs of stone and the rim of a pit: grey stone between their blocks, no grass through them (they have no body, his height there is the one of the map)
        for i in D[n]["items"]:
            if not i[0].endswith(("Stone_Step.glb", "Stone_Step_Edge.glb", "Pit_Rim.glb")): continue
            u, v = (30, 30) if "Pit" in i[0] else (8, 16) if i[4] % 180 else (16, 8); a = int((i[2] + P[n][1]) / RES - y0 * K); b = int((i[1] + P[n][0]) / RES - x0 * K); u, v = u // RES, v // RES
            if a - v >= 0 and b - u >= 0: laid[int(a - v):int(a + v), int(b - u):int(b + u)] = 1
    stones = np.maximum(smooth(.4, .6, FF.gauss(big(stones), 2.0)), laid); way = np.maximum(way, laid)      # below a floor of stone (gate, church path, cobbles) the land is painted as paving: no grass at its edge
    wood = smooth(.05, .45, fbm(S, 75, 51)) * smooth(10, 40, dk) * smooth(.8, .4, slope) * (h > SEA + 30) * smooth(SEA + 520, SEA + 380, h) * (1 - front * smooth(330, 200, dk)); paint = np.dstack([way, sand, np.maximum(np.maximum(smooth(SEA + 330, SEA + 470, h + 40 * small) * smooth(60, 260, dk), stones), .55 * (park_ > .5) * (way < .3)), wood])
    # ledges: a shut cell of rock between a higher and a lower one is the slanted face of the cliff in the drawing, not a strip of lawn (711: green stripes across every wall of the town, 2027-01-01); marked with sand AND stone at once, the ground shader paints bare rock there
    ledges = np.zeros((H, W), bool)
    for n in R:
        if n in GARDEN: continue
        g_ = {(x, y): (k, v) for x, y, k, v in D[n]["ground"]}
        for c, (k, v) in g_.items():
            if k != "r" or c not in C[n] or not C[n][c][1] or (n, *c) in things: continue
            b_ = [g_[q][1] for q in ((c[0] + i, c[1] + j) for i, j in near8) if q in g_]; i_ = (c[1] + T[n][1] - y0, c[0] + T[n][0] - x0)
            if max(b_) > v + .9 and min(b_) < v - .9 and max(b_) - min(b_) < 7 and any(not C[n].get((c[0] + i, c[1] + j), (0, 1))[1] for i in range(-2, 3) for j in range(-2, 3)) and 0 <= i_[0] < H and 0 <= i_[1] < W: ledges[i_] = True
    face_ = np.clip(FF.gauss(big(ledges).astype(np.float32), .9) * 1.3, 0, 1)
    if ledges.any(): paint[..., 0] *= 1 - face_; paint[..., 1] = np.maximum(paint[..., 1], face_); paint[..., 2] = np.maximum(paint[..., 2], face_)
    print("landscape: ledges in walls of rock: %d cells" % ledges.sum())
    # where a way goes over a step of one cell it is a ramp, no dark edge of rock across it (446, user 2026-12-26); he walks it (soft, see the walk map)
    ramp = np.zeros((H, W), bool)
    for y, x in np.argwhere(known & ~wall & (kind == "d")):
        for a, b in near8[:4]:
            q = (y + b, x + a)
            if known[q] and not wall[q] and kind[q] == "d" and 8 < abs(hc[q] - hc[y, x]) < 17 and core[(x + x0, y + y0)][3] not in {31, 32} | MAZE | EXACT:
                if core[(x + x0, y + y0)][3] in CLEAR:
                    flat = lambda i, d: next((k for k in range(1, 4) if not known[i[0] + d[1] * k, i[1] + d[0] * k] or wall[i[0] + d[1] * k, i[1] + d[0] * k] or abs(hc[i[0] + d[1] * k, i[1] + d[0] * k] - hc[i]) > 8), 4)
                    if min(flat(q, (a, b)), flat((y, x), (-a, -b))) < 3: continue      # a stair: its steps stay steps
                ramp[y, x] = ramp[q] = True
    ramp = ND.binary_dilation(ramp, np.ones((3, 3)), iterations=1) & ~(L_.thing | L_.stone).reshape(H, K, W, K).any((1, 3)); hi_, lo_ = ND.maximum_filter(np.where(known & ~wall, hc, -1e9), 3), ND.minimum_filter(np.where(known & ~wall, hc, 1e9), 3); ramp &= hi_ - lo_ < 17
    for y, x in np.argwhere(ramp) if NARROW else ():      # a way right under a high wall keeps its steps: smoothed, the wall would come down over it (505, 508: he hung there)
        v = core.get((x + x0, y + y0)); w_ = (slice(max(0, y - 2), y + 3), slice(max(0, x - 2), x + 3)); l_ = (slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2))
        if v and v[3] in STEPS and (x + x0 - T[v[3]][0], y + y0 - T[v[3]][1]) in C[v[3]] or v and v[3] in NARROW and (np.where(known[w_] & wall[w_], hc[w_], -1e9).max() > hc[y, x] + 40 or np.where(known[l_], hc[l_], 1e9).min() < hc[y, x] - 40): ramp[y, x] = False
    r_ = np.clip(1.7 * FF.gauss(big(ramp), 2.2), 0, 1); hr = FF.gauss(np.where(np.abs(h - FF.gauss(h, 5)) < 14, h, FF.gauss(h, 5)), 4.2)
    if STAIRS & set(R):
        lane = big(known & ~wall & np.isin(nearest, list(STAIRS)) & (kind == "d")).astype(np.float32); own = FF.gauss(lane, 3.4); near_l = np.isin(nearest, list(STAIRS)); near_l = big(near_l) > .5; hr = np.where(near_l & (own > .02), FF.gauss(lane * big(hc), 3.4) / np.maximum(own, .02), hr)
    h = h * (1 - r_) + hr * r_; lifted_ = 0
    for q in bushes:                 # a bush he is meant to climb stands as deep as in the room, whatever hill begins under the firs beside it (569: the way in to the lane hidden in the wood was 30 high, nobody got in; 2026-12-29)
        y, x = q[1] - y0, q[0] - x0
        if 0 <= y < H and 0 <= x < W and np.median(h[y * K:y * K + K, x * K:x * K + K]) > hc[y, x] + 6: h[y * K:y * K + K, x * K:x * K + K] = hc[y, x]; lifted_ += 1
    print("landscape: bushes a hill had lifted, set down again: %d" % lifted_); gy, gx = np.gradient(h + field, RES); slope = np.hypot(gx, gy); print("landscape: ramps on the ways: %d cells" % ramp.sum())
    # ---- plants: those of the rooms on their cells, ours in woods and as single trees; positions in world units
    plants = {"pine": [], "shrub": [], "rock": []}
    e = (dk > 8) & (dk < 28); gap_ = np.abs(h - hs) < 9; print("landscape: rim that looks open: %.1f %% of the strip beside the ways" % (100 * (gap_ & e).sum() / max(1, e.sum())))
    rnd = random.Random(5 + seed); busy = np.zeros((H, W), bool); busy |= known
    free = free_; dfree = ND.distance_transform_edt(~free) * RES      # units to the nearest ground he walks on
    # single bushes on the open lawn are welcome (user 2026-12-25; the game makes them solid): off the ways, doors, people, chests, enemies, and never so that a passage gets narrower than three cells
    keepoff = [[] for _ in range(2)]
    for n in R:
        w = lambda p, n=n: (p[0] + P[n][0], p[1] + P[n][1]); d = D[n]
        keepoff[0] += [w(e["at"]) for e in d["exits"]] + [w((q["cell"][0] * 16 + 8, q["cell"][1] * 16 + 8)) for q in d.get("houses", []) if "cell" in q] + [w(q["at"]) for q in d.get("fixed", []) if "at" in q] + [w(q[1:3]) for q in d.get("people", []) if isinstance(q, list)] + [w(q["at"]) for q in d.get("people", []) if isinstance(q, dict) and "at" in q]; keepoff[1] += [w(q[2:4]) for q in d.get("foes", []) if isinstance(q, list)]
    dway = ND.distance_transform_edt(big(kind == "d") < .5) * RES
    def lawn(X, Y, own=False):       # own: one of ours, further off everything
        a, b = at(X, Y); y, x = a // K, b // K
        if kind[y, x] != "g" or dway[a, b] < 20 or any(math.hypot(X - p[0], Y - p[1]) < 28 for p in keepoff[0]) or any(math.hypot(X - p[0], Y - p[1]) < 26 for p in keepoff[1]): return False
        run = {}
        for d in near8:
            r = 0
            while r < 4 and known[y + d[1] * (r + 1), x + d[0] * (r + 1)] and not wall[y + d[1] * (r + 1), x + d[0] * (r + 1)] and (x + d[0] * (r + 1) + x0, y + d[1] * (r + 1) + y0) not in single and abs(hc[y + d[1] * (r + 1), x + d[0] * (r + 1)] - hc[y, x]) < 1: r += 1
            run[d] = r
        return (all(r >= 3 for r in run.values()) if own else all(max(run[d], run[(-d[0], -d[1])]) >= 3 for d in near8)) and not any(run[d] == run[(-d[0], -d[1])] == 0 for d in near8)
    single = set(); taken = set(); hides = lambda c: any(0 <= c[0] - a + b < H and 0 <= c[1] - a - b < W and known[c[0] - a + b, c[1] - a - b] and not wall[c[0] - a + b, c[1] - a - b] and hc[c] + 45 + 7 * max(0, a - 8) > hc[c[0] - a + b, c[1] - a - b] + 10 + 10 * a for a in range(1, 19) for b in (0, 1, -1))      # a pine here stands between the lens (south east) and the way
    for n in R:
        for i in D[n]["items"]:
            k = "pine" if i[0].endswith("Pine.glb") else "shrub" if i[0].endswith("Shrub.glb") else None
            if k is None: continue
            X, Y = i[1] + P[n][0], i[2] + P[n][1]; c = (int(Y // 16 - y0), int(X // 16 - x0)); q = (c[1] + x0, c[0] + y0)
            if not known[c] or q in taken or kind[c] in "wo": continue
            if core[q][3] != n and (int(i[1] // 16), int(i[2] // 16)) not in C[n]: continue      # the ring of one room lies on the map of its neighbour: there only what that one draws (481: firs in its bare walls)
            size = float(i[5])
            if q in climbs: continue
            if k == "pine" and (n == 638 or n in TOWN and any(math.hypot(i[1] - a, i[2] - b) < 30 for a, b in beside_[n])): taken.add(q); plants[k].append([round(X, 1), round(Y, 1), 0, round(i[4]), size, 2]); continue
            if n in GARDEN and wall[c] and core[q][3] == n: cell = (int(i[1] // 16), int(i[2] // 16)); k = "shrub" if cell not in C[n] and (hides(c) or cell[1] > BOX[n][3] - 4) else k; taken.add(q); plants[k].append([q[0] * 16 + 8, q[1] * 16 + 8, 0, 0, 1.0, 2]); continue      # in rows, all alike
            if not wall[c]:
                if k == "shrub" and lawn(X, Y): single.add(q); taken.add(q); plants[k].append([round(X, 1), round(Y, 1), 0, round(i[4]), round(size, 2), 2])
                continue
            if k == "pine" and core[q][3] == n:      # since 2026-12-31 in EVERY room, not only in the Greenmaze (user: 'deutlich naeher wieder ans Original'); before, six of ten were left out, the rest moved, made larger or turned into bushes: 950 of 3100 firs beside the ways stood as drawn
                filler = not any(0 <= c[0] + a < H and 0 <= c[1] + b < W and (not wall[c[0] + a, c[1] + b] if known[c[0] + a, c[1] + b] else n not in PLANTED) for a in range(-2, 3) for b in range(-2, 3))      # three cells or more from any way: only there to fill the wood; two of five go (user 2026-12-30: fillers may), for the frame rate with the camera far out; in knight's moves, as every other one left stripes that looked like lanes
                if filler and q not in bushes and (2 * q[0] + q[1]) % 5 in (0, 2) and not any(a <= i[1] // 16 <= e and b <= i[2] // 16 <= f for a, b, e, f in D[n].get("grove", [])): continue
                taken.add(q); plants[k].append([q[0] * 16 + 8, q[1] * 16 + 8, 0, rnd.randint(0, 359), 1.0, 2]); continue
            if k == "pine" and (n in MAZE or n in DENSE and q not in bushes):
                deep = not any(0 <= c[0] + a < H and 0 <= c[1] + b < W and known[c[0] + a, c[1] + b] and not wall[c[0] + a, c[1] + b] for a in range(-1, 2) for b in range(-1, 2))
                if deep and not any(a <= i[1] // 16 <= e and b <= i[2] // 16 <= f for a, b, e, f in D[n].get("grove", [])) and rnd.random() < (.60 if (int(i[1] // 16), int(i[2] // 16)) in C[n] else .80): continue      # only the row beside a passage is close; behind it four of ten are enough, between two rooms every fifth (frame rate: 33 instead of 51 pictures with every other one); "grove" [x0, y0, x1, y1] of the room = every one stays (the steps of trees on the hill of 560, seen from all round)
                X += rnd.uniform(-2, 2); Y += rnd.uniform(-2, 2); size = round(rnd.uniform(.92, 1.12) * (1.35 if deep else 1), 2)
                taken.add(q); plants[k].append([round(X, 1), round(Y, 1), 0, rnd.randint(0, 359), size, 1 if deep else 2]); continue
            if k == "pine":      # the straight rows of the blocks of cells become a loose wood: six of ten stay, off their line, of different size
                if hides(c) or not any(0 <= c[0] + a + b < H and 0 <= c[1] + a < W and known[c[0] + a + b, c[1] + a] and not wall[c[0] + a + b, c[1] + a] for a in range(1, 9) for b in (-2, 0, 2)):      # the last row on the side of the camera hid him: bushes instead
                    if q in bushes or rnd.random() < .5: k = "shrub"; size = rnd.uniform(.8, 1.2)
                    elif hides(c) or rnd.random() < .88: continue
                elif q not in bushes and rnd.random() < .60: continue      # .42 until 2026-12-25: fewer pines, every one the good model at any distance (user)
                if q not in bushes: X += rnd.uniform(-5, 5); Y += rnd.uniform(-5, 5)
                if k == "pine": size *= rnd.uniform(.95, 1.5)
            taken.add(q); plants[k].append([round(X, 1), round(Y, 1), 0, round(i[4]) if k == "shrub" else rnd.randint(0, 359), round(size, 2), 2 if q in bushes else 1])      # 1 = of the room: stays on blocked cells; 2 = exactly here, he can jump on it
    # beside a narrow way up and at the place he jumps from nothing loose stands (458: three bushes on the edge right where he takes off; user 2026-12-26 twice)
    low_ = np.where(walkable, hc, 1e6); narrow = walkable & ~ND.binary_opening(walkable & True, np.ones((4, 4))) & (hc - ND.minimum_filter(low_, 11) >= 32); free_ = ND.distance_transform_edt(~narrow) < 2.3; gone_ = 0
    for k in ("shrub", "pine"):
        stay = [q for q in plants[k] if len(q) > 5 and q[5] == 2 or not free_[int(q[1] // 16 - y0), int(q[0] // 16 - x0)]]; gone_ += len(plants[k]) - len(stay); plants[k][:] = stay
    print("landscape: plants taken from the edge of narrow ways up: %d" % gone_)
    for x, y in sorted(lone):
        if (x, y) not in taken: taken.add((x, y)); plants["shrub"].append([x * 16 + 8, y * 16 + 8, 0, rnd.randint(0, 359), 1.0, 2])
    for y, x in np.argwhere(park & (cells_off < 1.6)):      # a row of little firs closes the park (one sees that it goes no further there: on hedges he can jump), hedges only where firs would hide him
        if any(y + b < known.shape[0] and x + a < known.shape[1] and known[y + b, x + a] and kind[y + b, x + a] != "w" for a, b in near8): low_ = hides((y, x)); plants["shrub" if low_ else "pine"].append([(x + x0) * 16 + 8, (y + y0) * 16 + 8, 0, 0, 1.0 if low_ else .74]); busy[y, x] = True
    # (until 2026-12-31 two or three single bushes of ours were set by lot on the lawn of every room: gone, only what is drawn stands inside a room)
    # ---- where he can go beside the rooms (user 2026-12-26: 'was aussieht, als sollte man darauf gehen, sollte auch begehbar sein'): the belt is meadow he walks on, as far as it is level; it ends at a cliff, at water or in a thicket.
    # A single crease of the ground in a level place is no bank (347 such spots looked level and stopped him).  Rooms with a gate, a guard or a quay keep their old border (GATED).  Every piece belongs to the room it is reached from; two rooms that are joined by a way may be joined over the meadow as well
    link = {n: {int(e["to"]) for e in D[n]["exits"] if e.get("to") in P} for n in R}; full0 = (L_.thing | L_.stone).reshape(H, K, W, K).any((1, 3)); mid = h[K // 2::K, K // 2::K][:H, :W]; cellmax = slope[:H * K, :W * K].reshape(H, K, W, K).max((1, 3)); wet_ = (h[:H * K, :W * K].reshape(H, K, W, K).mean((1, 3)) < SEA + 1.2); sheer = mid - ND.minimum_filter(mid, 3) > 26
    midslope = np.maximum.reduce([slope[K // 2 - 1 + a::K, K // 2 - 1 + b::K][:H, :W] for a in (0, 1) for b in (0, 1)]); wide_ = np.where(np.isin(nearest, list(HARD)), 3.2, 6.5 + 3.0 * fbm((H, W), 9, 99, 2)); meadow = ~known & (belt[K // 2::K, K // 2::K][:H, :W] | (ND.distance_transform_edt(~walkable) < wide_)) & ((midslope < .85) | (midslope < 1.45) & (ND.maximum_filter(mid, 3) - ND.minimum_filter(mid, 3) < 15)) & ~wet_ & ~full0 & (paint[K // 2::K, K // 2::K, 2][:H, :W] < .9); of = np.zeros((H, W), np.int32); todo = []
    for y, x in np.argwhere(walkable): of[y, x] = core[(x + x0, y + y0)][3]; todo.append((y, x))
    for y, x in todo:
        for a, b in near8[:4]:
            q = (y + b, x + a)
            if 0 <= q[0] < H and 0 <= q[1] < W and not of[q] and meadow[q] and of[y, x] not in GATED and nearest[q] not in GATED and abs(mid[q] - (hc[y, x] if known[y, x] else mid[y, x])) < 17: of[q] = of[y, x]; todo.append(q)
    for again in range(2):          # no meeting of two rooms that have no way between them: a thicket there
        for y, x in np.argwhere((of > 0) & ~known):
            if any(of[y + b, x + a] and of[y + b, x + a] != of[y, x] and of[y + b, x + a] not in link[of[y, x]] for a, b in near8): of[y, x] = 0
    region = (of > 0) & ~known; reach = region | walkable; ring = ND.distance_transform_edt(~reach); print("landscape: meadow beside the rooms he can walk on: %d cells" % region.sum(), {n: int((of[region] == n).sum()) for n in R if (of[region] == n).any()}, flush=True)
    if os.environ.get("DUMP"): np.savez(os.environ["DUMP"], known=known, walkable=walkable, meadow=meadow, slope=midslope, wet=wet_, full=full0, of=of, nearest=nearest, mid=mid, hc=hc, wall=wall, x0=x0, y0=y0, stone=paint[K // 2::K, K // 2::K, 2][:H, :W])
    # bushes and stones stand loose on it, a thicket stands where it would go on level beyond its edge; no pine before the lens; stones never in rows (thinned below)
    rooms_ = {(x + T[n][0], y + T[n][1]) for n in R if n not in GARDEN for x, y in C[n]}      # the cliffs of a room are drawn bare: no loose plants of ours on them (711 481 486, 2026-12-31)
    rt = random.Random(61 + seed); shut = 0; clump = fbm(S, 24, 95, 2); near_mid = mid[tuple(ND.distance_transform_edt(~reach, return_distances=False, return_indices=True))]
    for y, x in np.argwhere(~known & (ring < 9)):
        i = (y * K + K // 2, x * K + K // 2)
        if (x + x0, y + y0) in rooms_ or full0[y, x] or paint[i][0] > .5 or not 0 < y < H - 1 or not 0 < x < W - 1: continue
        d = ring[y, x]; g = float(clump[i]); u = rt.random(); sandy = paint[i][1] > .4 or nk[y, x] == "s"; edge = not region[y, x] and d < 2.3 and abs(mid[y, x] - near_mid[y, x]) < 22 and cellmax[y, x] < 1.5 and not wet_[y, x]
        if region[y, x]:
            dw_ = float(ND.distance_transform_edt(~walkable[max(0, y - 2):y + 3, max(0, x - 2):x + 3])[min(y, 2), min(x, 2)]); k = None if dw_ < 1.2 and u > .05 else "rock" if u > .985 else "shrub" if not sandy and u < .05 + .16 * max(0, g) else None
        elif not belt[i] and not edge: continue
        elif edge and sandy: k = "shrub" if u < .75 else "rock"
        elif edge: k = "pine" if d > 1.2 and not lens_all[y, x] and u < .45 else "shrub" if d < 1.6 or u < .85 else None; shut += 1
        elif sandy: k = "rock" if u < .05 else None
        elif lens_all[y, x]: k = "shrub" if u < (.42 if d < 3 else .20) + .3 * g else "rock" if u > .98 else None
        else: k = "pine" if u < (.10 if d < 3 else .17) - .25 * g else "shrub" if u < .46 + .3 * g else "rock" if u > .98 else None
        if k == "shrub" and nearest[y, x] in PLANTED and not (edge and d < 1.6): k = None      # round the maze only one row of bushes as its border (user 2026-12-31: bushes the original does not have)
        if k is None: continue
        o = 1.5 if region[y, x] or edge else 3; busy[y, x] = True
        plants[k].append([round((x + x0) * 16 + 8 + rt.uniform(-o, o), 1), round((y + y0) * 16 + 8 + rt.uniform(-o, o), 1), 0, rt.randint(0, 359), round(rt.uniform(.6, 1.3) if k == "rock" else rt.uniform(.85, 1.2) if k == "shrub" else rt.uniform(.9, 1.5), 2)] + [3] * bool(region[y, x] or edge))
    print("landscape: belt round the rooms %.1f %% of the land, %d cells of thicket at its edge" % (100 * belt.mean(), shut), flush=True)
    order = [(y, x) for y in range(2, H - 2) for x in range(2, W - 2) if not known[y, x] and (x + x0, y + y0) not in rooms_]; rnd.shuffle(order)
    for y, x in order:
        i = (y * K + K // 2, x * K + K // 2); w = wood[i]
        if park[y, x]: continue
        if h[i] < SEA + 24 or slope[i] > .62 or busy[y - 1:y + 2, x - 1:x + 2].any() and rnd.random() < .86: continue
        p = .155 * w ** 1.2 + .006      # (.34: fewer, taller ones, user 2026-12-25)
        if front[i] > .4 and dk[i] < 200 and (dk[i] < 120 or rnd.random() < .93): continue      # none before the camera
        if rnd.random() < p:
            oy, ox = rnd.uniform(-5, 5), rnd.uniform(-5, 5); j = (min(S[0] - 1, max(0, int(i[0] + oy / RES))), min(S[1] - 1, max(0, int(i[1] + ox / RES)))); busy[y, x] = True; X, Y = (x + x0) * 16 + 8 + ox, (y + y0) * 16 + 8 + oy
            plants["shrub" if rnd.random() < .10 else "pine"].append([round(X, 1), round(Y, 1), round(float(h[j]) - 1.5, 1), rnd.randint(0, 359), round(rnd.uniform(1.0, 1.75), 2)])
        elif slope[i] < .5 and rnd.random() < .006: plants["rock"].append([(x + x0) * 16 + 8, (y + y0) * 16 + 8, round(float(h[i]) - 3, 1), rnd.randint(0, 359), round(rnd.uniform(.5, 1.7), 2)])
    # no plant in the rock and none in the air (user 2026-12-25: 'Buesche im Fels'): the ground round its foot must be level and no rock may stand in its leaves; else the nearest good place within 20 units, else it goes.
    # What belongs to a room stands on blocked cells only (it has no body, the cell has), what is ours stays outside the rooms
    FORM = {"pine": (4, 11, 15), "shrub": (5, 9, 6), "rock": (4, 4, 99)}; SINK = {"pine": 1.5, "shrub": .6, "rock": 3}
    def sits(k, X, Y, size, room, easy=1.0):
        a, b = at(X, Y)
        if L_.stands_in(k, X, Y, float(h[a, b]), size, room == 2 or easy > 1): return None
        return lies(k, a, b, size, room, easy)
    def lies(k, a, b, size, room, easy):
        foot, crown, over = FORM[k]; f, c = max(1, round(foot * size / RES)), max(1, round(crown * size / RES))
        if a - c < 0 or b - c < 0 or a + c >= S[0] or b + c >= S[1]: return None
        if room == 3: pass      # on the meadow or in its thicket: exactly there
        elif room == 1 and not (Kn[a, b] and not free[a, b] and dfree[a, b] >= 6) or not room and (Kn[a, b] or dk[a, b] < (10 if k == "pine" else 7) * size): return None
        g = h[a - f:a + f + 1, b - f:b + f + 1]; z = float(np.median(g)); w = h[a - c:a + c + 1, b - c:b + c + 1]
        if g.max() - g.min() > (5 if k == "shrub" else 7) * max(1, size) * easy or w.max() > z + over * size * easy or z < SEA + 3 or paint[a, b, 0] > (.95 if room else .5): return None
        return min(z - SINK[k], float(h[a - 1:a + 2, b - 1:b + 2].min()) + 2)
    over = lambda k, q: (lambda a, b, c: float(h[a - c:a + c + 1, b - c:b + c + 1].max() - h[a - 1:a + 2, b - 1:b + 2].min()) - 1 - FORM[k][2] * q[4] * 1.5)(*at(q[0], q[1]), max(1, round(FORM[k][1] * q[4] / RES)))      # rock in its leaves
    def carried(q):                  # does a thing carry him on this cell (bollard, crate), so that no bush is needed?  A rock face or a cave arch that only reaches into the cell does not (433 463: the bush was gone, he stood on air)
        n = core[q][3]; a, b = (q[1] - y0) * K + 1, (q[0] - x0) * K + 1; v = C[n].get((q[0] - T[n][0], q[1] - T[n][1])); return v is not None and abs(float(L_.hi[a:a + 2, b:b + 2].max()) - 16.0 * v[0] - T[n][2]) < 7
    # a fir of the maze right at the edge of a rock hung on its slope with nothing under the trunk (user 2026-12-31: 'die Tanne schwebt'): inside its cell it moves to where the land is level and as high as the room file says
    own_ = {(q[0] + T[n][0], q[1] + T[n][1]): q[3] * 16.0 + T[n][2] for n in R for q in D[n]["ground"]}; shifted = 0
    for q in plants["pine"]:
        c = (int(q[0] // 16), int(q[1] // 16))
        if len(q) < 6 or q[5] != 2 or c not in own_: continue
        def bad_(d):
            a, b = at(q[0] + d[0], q[1] + d[1]); w = h[a - 2:a + 3, b - 2:b + 3]; return float(w.max() - w.min()) + abs(float(h[a, b]) - own_[c]) + .15 * math.hypot(*d)
        if bad_((0, 0)) > 8: d = min(((x, y) for x in (0, -1.5, 1.5, -3, 3) for y in (0, -1.5, 1.5, -3, 3)), key=bad_); shifted += d != (0, 0); q[0] += d[0]; q[1] += d[1]
    print("landscape: firs of the maze moved off the edge of a rock: %d" % shifted)
    tight = []; moved = gone = 0; STEP = [(0, 0)] + [(d, a) for d in (4, 8, 12, 16, 20) for a in range(8)]
    for k in plants:
        keep = []
        for q in plants[k]:
            room = q[5] if len(q) > 5 else 0
            for d, a in STEP if room < 2 else STEP[:9] if room == 3 else STEP[:1]:
                X, Y = round(q[0] + d * math.cos(a * math.pi / 4), 1), round(q[1] + d * math.sin(a * math.pi / 4), 1); z = sits(k, X, Y, q[4], room)
                if z is not None: moved += d > 0; keep.append([round(X, 1), round(Y, 1), round(z, 1), q[3], q[4]] + [room] * (room > 0)); break
            else:
                if room < 2 or room == 3: gone += 1; continue
                c = (int(q[0] // 16), int(q[1] // 16))
                if L_.stands_in(k, q[0], q[1], float(h[at(q[0], q[1])]), q[4], True) and (c not in bushes | lone or carried(c)): gone += 1; continue      # what carries him there is the thing itself
                q = min(((X, Y, 0, q[3], round(q[4] * g, 2)) for g in (1, .85, .72) for X, Y in [(q[0] + a, q[1] + b) for a in (0, -4, 4) for b in (0, -4, 4)]), key=lambda q: (over(k, q) > 0) * 100 * over(k, q) + 40 * (L_.stands_in(k, q[0], q[1], float(h[at(q[0], q[1])]), q[4], True) is not None) + (1 - q[4]) * 30 + abs(q[0] % 16 - 8) + abs(q[1] % 16 - 8)); q = list(q)
                a, b = at(q[0], q[1]); keep.append([q[0], q[1], round(float(h[a - 1:a + 2, b - 1:b + 2].min()) + 1, 1)] + q[3:] + [room]); tight.append((k, where(a // K, b // K)))      # he can stand on it, so it stays
        plants[k] = keep
    print("landscape: plants moved out of rock or air %d, left out %d; bushes of the rooms right at a bank %d" % (moved, gone, len(tight)), tight[:10])
    for k in plants:      # ours that were pushed from outside onto the cliff of a room (711: fifteen bushes hung in the bare walls of the town)
        plants[k] = [q for q in plants[k] if len(q) > 5 and q[5] in (1, 2) or (int(q[0] // 16), int(q[1] // 16)) not in rooms_]
    # blocked ground must look blocked: beside a way, at the same height, there stands a bush, a tree, a stone or a house, no open meadow that is an unseen wall
    full = (L_.thing | L_.stone).reshape(H, K, W, K).any((1, 3))
    ctr = lambda a, dy=0, dx=0: a[K // 2 + dy::K, K // 2 + dx::K][:H, :W]; hmid = ctr(h); level_ = (hmid > SEA + 1.5) & (np.maximum.reduce([ctr(slope, a, b) for a in (-1, 0) for b in (-1, 0)]) < .8) & ~full & ~np.isin(kind, ["w", "o"]); strict = np.isin(nearest, list(GATED | GARDEN))
    def bare():                      # blocked cells that look open: no plant within 7.5 units (12.5 in the gated rooms) and walkable ground at the same height beside them
        trunk = np.array([q[:2] for k in plants for q in plants[k]]).reshape(-1, 2); mark = np.zeros((S[0] + 8, S[1] + 8), bool); mark[4 + np.clip(((trunk[:, 1] / 16 - y0) * K).astype(int), 0, S[0] - 1), 4 + np.clip(((trunk[:, 0] / 16 - x0) * K).astype(int), 0, S[1] - 1)] = True
        near_, wide_n = np.zeros((H, W), bool), np.zeros((H, W), bool)
        for a in range(-3, 4):
            for b in range(-3, 4):
                d = math.hypot(a, b) * RES
                if d <= 12.5: v = mark[4 + K // 2 + a::K, 4 + K // 2 + b::K][:H, :W]; wide_n |= v; near_ |= v & (d <= 7.5)
        beside = np.zeros((H, W), bool); go = known & ~wall
        for a, b in near8: beside[1:-1, 1:-1] |= go[1 + b:H - 1 + b, 1 + a:W - 1 + a] & (np.abs(hmid[1 + b:H - 1 + b, 1 + a:W - 1 + a] - hmid[1:-1, 1:-1]) < 17)
        return list(map(tuple, np.argwhere(known & wall & level_ & beside & ~np.where(strict, wide_n, near_)).tolist()))
    # shut cells that look like open meadow: he may walk there; only in rooms with a gate and in the garden a bush stands there as before (stones stood there in rows, user 2026-12-26)
    first = []; opened = set(won); filled = 0
    for again in range(14):
        now = [q for q in bare() if q not in opened and nearest[q] not in GATED | GARDEN]
        if not now: break
        for q in now: opened.add(q); wall[q] = False; hc[q] = float(mid[q]); first.append(q)
    shutup = list(bare())
    for y, x in shutup:
        if nearest[y, x] not in GARDEN: continue      # only what is drawn stands there; a missing fir belongs into the room file (user 2026-12-31: a bush of ours hung on the edge of a way of 567)
        neat = nearest[y, x] in GARDEN; size = 1.0 if neat else rnd.uniform(.85, 1.15); q = [(x + x0) * 16 + 8, (y + y0) * 16 + 8]
        for d, a in STEP[:17]:
            X, Y = round(q[0] + d * math.cos(a * math.pi / 4), 1), round(q[1] + d * math.sin(a * math.pi / 4), 1); z = sits("shrub", X, Y, size, True, 1.5)
            if z is not None: plants["shrub"].append([round(X, 1), round(Y, 1), round(z, 1), 0 if neat else rnd.randint(0, 359), round(size, 2), 1]); filled += 1; break
    print("landscape: shut cells that looked open are open now: %d" % len(opened), {n: sum(nearest[q] == n for q in opened) for n in R if any(nearest[q] == n for q in opened)})
    # stones: never more than two together, no rows
    keep = []; rs_ = random.Random(3 + seed); todo = plants["rock"][:]; rs_.shuffle(todo)
    for q in todo:
        near_ = [p for p in keep if abs(p[0] - q[0]) < 90 and abs(p[1] - q[1]) < 90 and math.hypot(p[0] - q[0], p[1] - q[1]) < 90]
        if len(near_) < 2 and paint[at(q[0], q[1])][0] < .35: keep.append(q); continue
        c = (int(q[1] // 16 - y0), int(q[0] // 16 - x0))
        if known[c] and wall[c] and nearest[c] in GARDEN and paint[at(q[0], q[1])][1] < .4: plants["shrub"].append(q[:2] + [round(q[2] + 2.4, 1), q[3], round(min(1.15, max(.85, q[4])), 2)] + q[5:])
    print("landscape: stones %d -> %d" % (len(plants["rock"]), len(keep))); plants["rock"] = keep
    # every level place he sees must be reached on foot, never only by a jump over bushes (user 2026-12-26): where a row of bushes shuts a meadow in, two of them go
    cell_ = lambda q: (int(q[1] // 16 - y0), int(q[0] // 16 - x0)); gaps = []; far_ = []
    for again in range(4):
        stem = {}
        for k in plants:
            for q in plants[k]: stem.setdefault(cell_(q), set()).add(k)
        open__ = (walkable | region); lev = np.where(known & walkable, hc, mid)
        for q in opened: open__[q] = True
        go = open__.copy()
        for q in stem:
            if 0 <= q[0] < H and 0 <= q[1] < W and not (walkable[q] and stem[q] == {"shrub"} and (q[1] + x0, q[0] + y0) in single): go[q] = False
        for q in bushes | lone: go[q[1] - y0, q[0] - x0] = False
        comp = np.zeros((H, W), np.int32); num = 0; parts = {}
        for y, x in np.argwhere(go):
            if comp[y, x]: continue
            num += 1; comp[y, x] = num; todo = [(y, x)]
            for c in todo:
                for a, b in near8[:4]:
                    q = (c[0] + b, c[1] + a)
                    if go[q] and not comp[q] and abs(lev[q] - lev[c]) < 17: comp[q] = num; todo.append(q)
            parts[num] = todo
        main_ = {k for k, v in parts.items() if any(walkable[q] for q in v)}; cut = set(); far_ = []
        for k, v in parts.items():
            if k in main_ or len(v) < 5: continue
            seen_ = {q: None for q in v}; todo = list(v); hit = None
            for c in todo:
                for a, b in near8[:4]:
                    q = (c[0] + b, c[1] + a)
                    if q in seen_ or not (0 < q[0] < H - 1 and 0 < q[1] < W - 1): continue
                    if comp[q] in main_ and abs(lev[q] - lev[c]) < 17: hit = c; break
                    if stem.get(q) and "pine" not in stem[q] and not full[q] and abs(mid[q] - lev[c]) < 14 and nearest[q] not in GATED: seen_[q] = c; todo.append(q)
                if hit: break
            if hit is None: far_.append((len(v), where(*v[0]))); continue
            while hit is not None and not comp[hit]:
                cut.add(hit); gaps.append(where(*hit))
                for a, b in near8[:4]:
                    q = (hit[0] + b, hit[1] + a)
                    if stem.get(q) and "pine" not in stem[q] and q not in cut and any(comp[q[0] + d, q[1] + c] in main_ for c, d in near8[:4]) and any(comp[q[0] + d, q[1] + c] == k for c, d in near8[:4]): cut.add(q); break
                hit = seen_[hit]
        if not cut: break
        for k in ("shrub", "rock"): plants[k] = [q for q in plants[k] if cell_(q) not in cut]
        for q in cut:
            if not walkable[q]: opened.add(q); wall[q] = False; hc[q] = float(mid[q])
            (bushes.discard((q[1] + x0, q[0] + y0)), lone.discard((q[1] + x0, q[0] + y0)))
    print("landscape: gaps cut into rows of bushes: %d" % len(gaps), gaps[:12], "| meadows nobody gets to on foot:", sorted(far_, reverse=True)[:14])
    left = list(bare()); print("landscape: blocked cells that looked like open meadow %d, in the gated rooms filled with %d bushes and stones, still open %d %s" % (len(first) + len(shutup), filled, len(left), [where(y, x) for y, x in left[:12]]))
    here = {q for k in plants for q in {(int(p[0] // 16), int(p[1] // 16)) for p in plants[k]}}; empty = [q for q in bushes | lone if q not in here and not carried(q)]; print("landscape: CHECK cells where he would stand on air %d" % len(empty), [where(q[1] - y0, q[0] - x0) for q in empty[:8]] or "")
    # proof: every plant once more, on the finished ground
    bad = {"walkable": [], "rock": [], "air": []}; open_ = 0
    for k in plants:
        for q in plants[k]:
            a, b = at(q[0], q[1]); c = max(1, round(FORM[k][1] * q[4] / RES))
            if free[a, b]: open_ += 1; (k != "shrub" or dway[a, b] < 20) and bad["walkable"].append((k, where(a // K, b // K)))
            if h[a - c:a + c + 1, b - c:b + c + 1].max() > q[2] + SINK[k] + FORM[k][2] * q[4] * 1.5 + 2: bad["rock"].append((k, where(a // K, b // K)))
            if q[2] > h[a - 1:a + 2, b - 1:b + 2].min() + 2.6: bad["air"].append((k, where(a // K, b // K)))
    print("landscape: CHECK single bushes on walkable lawn %d, plants where they block him %d, in rock %d, in the air %d" % (open_, *(len(bad[k]) for k in ("walkable", "rock", "air"))), {k: v[:6] for k, v in bad.items() if v} or "")
    # feet of houses, fences, signposts, bridges: the ground at the place of the thing against its own height
    feet = []
    for n in R:
        for i in D[n]["items"]:
            if i[0].endswith(("Pine.glb", "Shrub.glb")): continue
            a, b = at(i[1] + P[n][0], i[2] + P[n][1]); g = h[a - 1:a + 2, b - 1:b + 2] - i[3] - P[n][2]
            if g.min() < -2.5 or g.max() > 2.5: feet.append((n, os.path.basename(i[0]), round(i[1]), round(i[2]), "ground %+.0f .. %+.0f" % (g.min(), g.max())))
    print("landscape: things not level with the ground %d" % len(feet), *feet, sep="\n   ")
    # reeds and dead trees of our own in the shallow water round the swamp
    plants["reed"] = []; plants["dead"] = []; wetland = np.argwhere(marsh & ~known & (cells_off < 15)); rs = random.Random(9); tufts = fbm((H, W), 7, 91, 3)
    for y, x in wetland:
        a, b = y * K + K // 2, x * K + K // 2
        if not SEA - 30 < h[a, b] < SEA + 2 or tufts[y, x] < .02 or rs.random() < .45: continue
        X, Y = (x + x0) * 16 + rs.uniform(1, 15), (y + y0) * 16 + rs.uniform(1, 15); plants["dead" if rs.random() < .025 else "reed"].append([round(X, 1), round(Y, 1), round(SEA - 1.0, 1), rs.randint(0, 359), round(rs.uniform(.85, 1.35), 2)])
    TX = 256 // RES; ty, tx = -(-S[0] // TX), -(-S[1] // TX)      # lowest and highest place of every tile of godot/landscape.gd (TILE)
    print("landscape: reeds %d, dead trees %d" % (len(plants["reed"]), len(plants["dead"])))
    lift = lambda X, Y: float(field[at(X, Y)]); plants = {k: [[q[0], q[1], round(q[2] + lift(q[0], q[1]), 1), q[3], q[4]] for q in v] for k, v in plants.items()}
    step = 16; low = field[step // 2::step, step // 2::step]; level = dict(x=x0 * 16, y=y0 * 16, res=step * RES, w=low.shape[1], h=low.shape[0], data=[round(float(v), 2) for v in low.ravel()]); green = small_(green_)[step // 2::step, step // 2::step]; level["swamp"] = [round(float(v), 2) for v in green.ravel()]
    for n in R:                      # "deep" cells of a basin that runs dry later (638, the fountain): the land lies below the floor of its model, also under the statue
        for x, y in D[n].get("deep", []): a, b = (y + T[n][1] - y0) * K, (x + T[n][0] - x0) * K; h[a:a + K, b:b + K] = np.minimum(h[a:a + K, b:b + K], SEA - 58)
    if CLEAR:
        fir_ = np.zeros((H, W), bool); ours_ = np.zeros((H, W), bool)
        for n in R:
            if n not in CLEAR: continue
            for i in D[n]["items"]:
                if plant(i[0]): y, x = int(i[2] // 16) + T[n][1] - y0, int(i[1] // 16) + T[n][0] - x0; 0 <= y < H and 0 <= x < W and fir_.__setitem__((y, x), True)
        for q, v in core.items():
            if v[3] in CLEAR and v[1] in "gdr" and 0 <= q[1] - y0 < H and 0 <= q[0] - x0 < W: ours_[q[1] - y0, q[0] - x0] = True
        ours_ &= known & ~seacell & ~fir_ & ~ramp & ~(L_.thing | L_.stone | L_.house).reshape(H, K, W, K).any((1, 3))
        for n in R:                  # round a cave mouth the rock stays as thick as it was: its model has a dark inside that showed beside it (503)
            for i in D[n]["items"] if n in CLEAR else []:
                if any(w in i[0] for w in ("Cave", "Mouth", "Gate_Recess", "Stone_Face")) and "Cave_Fall" not in i[0]: y, x = int(i[2] // 16) + T[n][1] - y0, int(i[1] // 16) + T[n][0] - x0; ours_[max(0, y - 3):y + 4, max(0, x - 3):x + 4] &= (walkable & (kind == "d"))[max(0, y - 3):y + 4, max(0, x - 3):x + 4]
        lo5 = ND.minimum_filter(np.where(known & ~seacell, hc, 1e9), 3); hi5 = ND.maximum_filter(np.where(known & ~seacell, hc, -1e9), 3); ours_ &= (hi5 - lo5) > 8      # only where there is an edge; the flat meadow keeps its small waves
        C_ = big(ours_) > .5; h = np.where(C_, big(np.where(ours_, hc, 0.0)), h); d_c = big(ours_ & (kind == "d")) > .5; g_c = C_ & ~d_c
        paint[d_c, 0] = 1.0; paint[d_c, 1] = 0.0; paint[g_c, 0] = 0.0; paint[C_, 2] = 0.0; print("landscape: cells of steps and terraces with clear edges: %d" % ours_.sum())
    laid_ = [(x + T[n][0] - x0, y + T[n][1] - y0) for n in R for x, y in D[n].get("block", [])]
    if laid_:                        # heights laid by hand in the Build Mode (godot/build_mode.gd): such a cell and the ground beside it stand exactly so high, else a single cell became a cone
        on_ = np.zeros((H, W), bool)
        for x, y in laid_:
            for i, j in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
                if 0 <= y + j < H and 0 <= x + i < W: on_[y + j, x + i] = True
        own_ = np.zeros((H, W), bool)
        for q, v in core.items():
            if v[1] in "gdr" and 0 <= q[1] - y0 < H and 0 <= q[0] - x0 < W: own_[q[1] - y0, q[0] - x0] = True
        on_ &= own_ & known & ~seacell; B_ = (big(on_) > .5) & ~L_.stone & ~L_.house; h = np.where(B_, big(np.where(on_, hc, 0.0)), h); print("landscape: cells laid by hand and beside them: %d" % on_.sum())
    if DAM:
        way_ = np.zeros((H, W), bool)
        for q, v in core.items():
            if v[3] in DAM and v[1] == "d" and not v[2] and 0 <= q[1] - y0 < H and 0 <= q[0] - x0 < W: way_[q[1] - y0, q[0] - x0] = True
        way_ &= known & ~wall; low5 = ND.minimum_filter(np.where(known, hc, 1e9), 5); dam_ = way_ & (hc - low5 >= 14); D_ = big(dam_) > .5; top5 = big(np.where(dam_, hc, 0.0)); d_, i_ = ND.distance_transform_edt(~D_, return_indices=True); rim_ = (d_ > 0) & (d_ < 1.5) & (big(known & ~wall) < .5); D2 = D_ | rim_
        lift_ = top5[i_[0], i_[1]]; h = np.where(D2, lift_, h); paint[D2, 0] = 1.0; paint[D2, 1] = 0.0; paint[D2, 2] = 0.0; print("landscape: cells of raised ways with a clear edge: %d" % dam_.sum())
    exact = h; sunk = L_.stone & ~L_.flat; under = ND.binary_erosion(L_.house | sunk, iterations=2) | ND.binary_erosion(sunk); h = np.where(L_.flat & ~sunk & ~L_.house, L_.foot, h); h = np.where(sunk, np.minimum(h, L_.foot - 1.2), h); h = np.where(under, np.minimum(h, L_.foot - 7), h)      # below floors and houses the land lies deeper: no blade of grass and no earth comes through the paving
    h = h + field
    full_ = np.pad(h, ((0, ty * TX + 1 - S[0]), (0, tx * TX + 1 - S[1])), mode="edge"); lows, highs = [[round(float(f(full_[y * TX:(y + 1) * TX + 1, x * TX:(x + 1) * TX + 1])), 1) for y in range(ty) for x in range(tx)] for f in (np.min, np.max)]
    # ---- NAME_walk.json: what differs from the cells of the rooms.  Per room "set": [x, y, height, shut] (shut = the top of a bush or a stone: he gets on it by a jump), "soft": rows of 0 / 1 from "x", "y": there the drawn land itself carries him (no step to jump at a bank)
    top_of = {}; barred = set()
    for k, tall_ in (("shrub", 16.0), ("rock", 11.8)):
        for q in plants[k]: c = (int(q[1] // 16 - y0), int(q[0] // 16 - x0)); top_of[c] = max(top_of.get(c, -1e9), q[2] - (lift(q[0], q[1])) + tall_ * q[4])
    for q in plants["pine"]: barred.add((int(q[1] // 16 - y0), int(q[0] // 16 - x0)))
    Z = {}; softy = np.zeros((H, W), bool); f_ = lambda y, x: float(field[y * K + K // 2, x * K + K // 2]); hx = exact; mid_ = exact[K // 2::K, K // 2::K][:H, :W]
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            c = (y, x)
            if region[c] or c in opened or ramp[c] and known[c] and not wall[c] and c not in top_of:
                if c in barred: continue
                Z[c] = (top_of[c], 1) if c in top_of else (float(mid_[c]), 0)
            elif known[c] and wall[c] and c in top_of and c not in barred and kind[c] != "w" and top_of[c] < hc[c] + 64 and top_of[c] - mid_[c] < 26 and not full0[c]: Z[c] = (top_of[c], 1)      # the bush as high as it is drawn, not as the map of the original has it (32: nobody gets up there)
            elif not known[c] and ring[c] < 1.6 and c in top_of and of[y - 1:y + 2, x - 1:x + 2].any() and not any(v in GATED for v in of[y - 1:y + 2, x - 1:x + 2].ravel()): Z[c] = (top_of[c], 1)      # the first bush of the thicket
            if (region[c] or c in opened or known[c] and not wall[c] and (abs(mid_[c] - hc[c]) < 1.5 or ramp[c])) and not full0[c] and c not in top_of and c not in barred and kind[c] not in ("w", "k") and (x + x0, y + y0) not in bushes | lone | solid: softy[c] = True
    walk = {}; owner_ = np.where(of > 0, of, nearest)
    for n in R:
        a, b, c, d = BOX[n]; g = 14; xa, xb, ya, yb = a + T[n][0] - x0 - g, b + T[n][0] - x0 + g + 1, c + T[n][1] - y0 - g, d + T[n][1] - y0 + g + 1; xa, ya = max(0, xa), max(0, ya); xb, yb = min(W, xb), min(H, yb); mine_ = ND.binary_dilation(owner_ == n, iterations=3); own_ = []
        for y in range(ya, yb):
            for x in range(xa, xb):
                if mine_[y, x] and walkable[y, x] and (y, x) not in Z and owner_[y, x] != n and owner_[y, x] in link[n] and not (owner_[y, x] in (31, 32)):      # the lawn of the neighbour right behind the border
                    q = (x + x0, y + y0); own_.append([q[0] - T[n][0], q[1] - T[n][1], round(float(hc[y, x]) + 16.0 * (q in bushes | lone | solid) + f_(y, x) - MAP[n][2], 1), 0, int(owner_[y, x])]); continue
                if (y, x) in Z and mine_[y, x] and (owner_[y, x] == n or owner_[y, x] in link[n]): own_.append([x + x0 - T[n][0], y + y0 - T[n][1], round(Z[(y, x)][0] + f_(y, x) - MAP[n][2], 1), Z[(y, x)][1], int(owner_[y, x])])
        walk[str(n)] = dict(x=xa + x0 - T[n][0], y=ya + y0 - T[n][1], soft=["".join("1" if v else "0" for v in row) for row in softy[ya:yb, xa:xb]], set=own_)
    print("landscape: walk map: %d cells of our own, %d where the land carries him" % (len(Z), softy.sum()))
    o = os.path.join(ASSETS, "landscape"); os.makedirs(o, exist_ok=True)
    if name == "insel": path_edges(paint, kind, nearest, skip_paths, boxes, x0, y0)
    if PART_: set_in(o, name, old, inner, whole, (y0, x0, H, W), h, paint, plants, level, walk, {str(n): MAP[n] for n in Rall}, {str(n): made[str(n)] for n in PART_ if str(n) in made}, {**old["made"]}, boxes, T, BOX, PART_, field, [n for n in Rall if n in MAZE | DENSE], known); return LEFT_
    json.dump(walk, open(os.path.join(o, name + ".walk"), "w"), separators=(",", ":")); h.astype("<f2").tofile(os.path.join(o, name + ".bin")); h, top_ = exact, h; Image.fromarray((np.clip(paint, 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(o, name + ".png"))
    json.dump(dict(res=RES, x=x0 * 16, y=y0 * 16, w=S[1], h=S[0], sea=min(WET.values()), level=level, rooms={str(n): MAP[n] for n in R}, plants=plants, lows=lows, highs=highs, maze=[n for n in R if n in MAZE | DENSE], made=made, boxes=boxes, needles=needles), open(os.path.join(o, name + ".json"), "w")); print("landscape: heights %.0f .. %.0f, %s, %.1f MB" % (h.min(), h.max(), {k: len(v) for k, v in plants.items()}, sum(os.path.getsize(os.path.join(o, name + e)) for e in (".bin", ".png", ".json")) / 1e6))
    # how exact the ground is under his feet: middle of every walkable cell (on a bush he stands on the bush, so the ground there is its foot)
    m = [abs(h[y * K + K // 2, x * K + K // 2] - hc[y, x]) for y in range(H) for x in range(W) if known[y, x] and not wall[y, x]]; print("landscape: under his feet the middle of a cell is off by %.2f on average, %.1f at most (95%%: %.1f)" % (np.mean(m), max(m), np.percentile(m, 95)))
    if os.environ.get("SHOW"):      # shaded picture from above
        gy, gx = np.gradient(h, RES); sl = np.hypot(gx, gy); li = np.clip(.62 + (-gx * .55 - gy * .55) * .55 / np.sqrt(1 + sl ** 2), .15, 1.2)[..., None]; col = np.where((h < SEA)[..., None], np.array([30, 80, 190]) * (1 + np.clip((h - SEA) / 60, -.6, 0))[..., None], np.array([96, 176, 66])); col = np.where(((sl > .9) & (h > SEA))[..., None], np.array([190, 150, 84]), col); col = col * (1 - paint[..., 1:2]) + np.array([232, 210, 150]) * paint[..., 1:2] * (h > SEA)[..., None] + col * paint[..., 1:2] * (h <= SEA)[..., None]; col = col * (1 - paint[..., :1]) + np.array([204, 150, 88]) * paint[..., :1]
        im = Image.fromarray(np.clip(col * li, 0, 255).astype(np.uint8)); px = im.load()
        for X, Y, *_ in plants["pine"]:
            a, b = at(X, Y)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if 0 <= a + dy < S[0] and 0 <= b + dx < S[1]: px[b + dx, a + dy] = (24, 92, 52)
        im.thumbnail((3000, 3000)); im.save(os.environ["SHOW"])
if os.environ.get("LAND_TRIAL"):      # test aid: LAND_TRIAL=633,630 builds only these rooms (NAME = trial), a minute instead of ten; into a folder of its own, the game takes the first land that has the room
    q = [int(n) for n in os.environ["LAND_TRIAL"].split(",")]; LANDS["trial"] = dict(LANDS["insel"], sea={n: v for n, v in LANDS["insel"]["sea"].items() if n in q})
if __name__ == "__main__":
    if sys.argv[1:2] == ["paths"] and len(sys.argv) > 2:
        sys.exit(main("insel", repaint=sys.argv[2:]))
    part = os.environ.get("LAND_PART")      # LAND_PART=auto: only the land round the rooms whose files changed since the land was made (a minute or two); LAND_PART=445,458: round these rooms; empty = the whole land
    for n in (LANDS if sys.argv[1:] == ["all"] else sys.argv[1:]):
        print("== " + n, flush=True)
        if part == "auto":
            while main(n, "auto"): pass
        elif part:
            q = [int(v) for v in part.split(",")]
            for m in q: main(n, [m])
        else: main(n)

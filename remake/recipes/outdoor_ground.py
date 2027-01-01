"""GROUND OF THE OUTDOOR ROOMS between the towns (424 the first after Massan).   ROOM=424 python3 remake/tools/build_asset.py outdoor_ground   (before: python3 remake/tools/outdoor_room.py 424)
Reads assets/rooms/out<ROOM>.json, writes Out<ROOM>.glb: LOCAL ONLY, made from the map of the user's ROM.  Origin = height map (0, 0), x east, y = minus south, z = the game's height (16 per step).
Lawns lie 1 above the path of the same step, steps are earthen walls, water lies 18 below its banks (drawn 24 incl. the foot), cliffs = lib/crags.py.   Log_Bridge.glb = own model (outdoor_things2 folder), can go into git."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "lib")]
import numpy as np
import gameprop as G, homeprops as HP
from homeprops import Piece, tau
from joinery import own
import groundkit as K, crags
from mathutils import Vector
V3 = Vector; ROOM = int(os.environ.get("ROOM", "424")); A = os.path.join(os.environ["R_OUT"], ".."); D = json.load(open(os.path.join(A, "rooms", "out%d.json" % ROOM))); G.start(); G.SMALL = True; K.seed(ROOM)
C = {(x, y): (k, h) for x, y, k, h in D["ground"]}; P = Piece("Out%d" % ROOM, 1); g, d = K.grass(P), K.dirt(P); WET = 18.0
own_top = set() if D.get("bare") else {c for c, v in C.items() if v[0] == "r" and all(C.get((c[0] + a, c[1] + b), v)[1] == v[1] for a in (-1, 0, 1) for b in (-1, 0, 1))}      # the flat back of a rock carries turf
sand = {c for c, v in C.items() if v[0] == "s"}; MOAT = D.get("moat"); SWAMP = D.get("swamp"); SKIP = {tuple(q) for q in D.get("skip", [])}; WET = -1.6 if SWAMP else 3.5 if sand and not D.get("town") else 9.0 if MOAT else 18.0; z_of = lambda c: 16 * C[c][1] - (WET if C[c][0] == "w" else 0); DOCKS = D.get("docks"); WET = 18.5 if DOCKS else WET; land = {c for c, v in C.items() if v[0] in "gds"}; R8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]; water = {c for c, v in C.items() if v[0] == "w"}; rock = {c for c, v in C.items() if v[0] == "r"}
if D.get("paved"): from stonemaps import field_stones; from joinery import own; d = own(P, "court_pave", lambda: field_stones("court_pave", (122, 122, 118), (70, 70, 68), 1.9, 12, 1024, .2, 1.0))      # the forecourt of the castle
for h in sorted({C[c][1] for c in land | own_top}):
    L = {c for c in land | own_top if C[c][1] == h}; K.sheet(P, L - sand - own_top, 16.0 * h, d, 128.0) if L - sand - own_top else None; K.sheet(P, L & sand, 16.0 * h, K.sand_mat(P), 128.0) if L & sand else None; K.sheet(P, L & own_top, 16.0 * h, g, 128.0) if L & own_top else None; K.lawn(P, {c for c in L if C[c][0] == "g"}, 16.0 * h, 3.4 if D.get("town") else 6.5, .16 if D.get("town") else .30, 3 if D.get("town") else 4)
E = []                                                        # walls where the ground falls: lib/crags.py
for (x, y) in C:
    for dx, dy, a, b in ((1, 0, (x + 1, y + 1), (x + 1, y)), (-1, 0, (x, y), (x, y + 1)), (0, 1, (x, y + 1), (x + 1, y + 1)), (0, -1, (x + 1, y), (x, y))):
        q = (x + dx, y + dy)
        if DOCKS and C[(x, y)][0] == "k": continue      # the quay is a piece of its own
        if q not in C or z_of(q) >= z_of((x, y)) - 1 or q in water and (x, y) in sand or (x, y) + q in SKIP: continue            # the shore does the last one
        E.append(dict(a=(16 * a[0], -16 * a[1], 0), b=(16 * b[0], -16 * b[1], 0), zt=z_of((x, y)), zf=z_of(q) - (8 if q in water else 1), soft=(x, y) in rock, plain=C[(x, y)][0] == C[q][0] == "d"))
if MOAT:                                                      # the piles are made for land at 0: lifted to the land here (pond and moat of Mercator stood a step too low, user 2026-12-24)
    n0 = len(P.v); K.bank(P, water, (min(c[0] for c in water), max(c[0] for c in water) + 1)); up = 16.0 * min(C[c][1] for c in water); P.v[n0:] = [(v[0], v[1], v[2] + up) for v in P.v[n0:]]
if sand: K.shore(P, sand, water, z_of, -WET)
stairs = [(V3(e["a"]), V3(e["b"]), e["zt"] + .3) for e in E if e["plain"]]
K.step_logs(P, stairs)
if water and not DOCKS:                                       # a pond and a moat may lie at different heights (Mercator): every water its own level
    left = set(water)
    while left:
        part = {left.pop()}; todo = list(part)
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in left: left.discard(q); part.add(q); todo.append(q)
        (K.swamp if SWAMP else K.brook if not D.get("town") else K.lake)(P, part, -WET + 16 * min(C[c][1] for c in part))
if E and not MOAT: print("PROP rock", crags.wall(P, E, [(16 * x, -16 * y - 16, 16 * x + 16, -16 * y, z_of((x, y)), any((x + a, y + b) in own_top and C[(x + a, y + b)][1] == C[(x, y)][1] for a, b in R8)) for x, y in rock - own_top], d))
if E and not MOAT:                                            # rock behind the rock: where the broken blocks leave a chink one saw the sky through the cliff (601 behind the inn, 2026-12-24)
    rb = crags.rock_mat(P, "route_rock_deep", .88)
    for e in E:
        if e["zt"] - e["zf"] > 12: a, b = V3(e["a"]), V3(e["b"]); d_ = (b - a).normalized(); o_ = V3((-d_.y, d_.x, 0)) * 9.0; a, b = a + o_ - d_ * 9, b + o_ + d_ * 9; P.face([V3((a.x, a.y, e["zf"])), V3((b.x, b.y, e["zf"])), V3((b.x, b.y, e["zt"] - .8)), V3((a.x, a.y, e["zt"] - .8))], [(u / 128, v / 128) for u, v in ((a.x + a.y, e["zf"]), (b.x + b.y, e["zf"]), (b.x + b.y, e["zt"]), (a.x + a.y, e["zt"]))], rb)
if not DOCKS:                                                # user 2026-12-24: 'dass man seitlich unter die Map gucken kann': the map is a closed block, its outer sides go down to below the plain round it (godot/route.gd: 34 deep)
    rs = crags.rock_mat(P); BOT = min(-40.0, min(z_of(c) for c in C) - 30)      # 226: the sea lies far below the land
    for (x, y), v in C.items():
        for dx, dy, a, b in ((1, 0, (x + 1, y + 1), (x + 1, y)), (-1, 0, (x, y), (x, y + 1)), (0, 1, (x, y + 1), (x + 1, y + 1)), (0, -1, (x + 1, y), (x, y))):
            if (x + dx, y + dy) in C: continue
            zt = z_of((x, y)) + (.2 if v[0] == "g" else 0); u0 = (a[0] * dy - a[1] * dx) / 8.0; u1 = (b[0] * dy - b[1] * dx) / 8.0
            P.face([V3((16 * a[0], -16 * a[1], BOT)), V3((16 * b[0], -16 * b[1], BOT)), V3((16 * b[0], -16 * b[1], zt)), V3((16 * a[0], -16 * a[1], zt))], [(u0, BOT / 128), (u1, BOT / 128), (u1, zt / 128), (u0, zt / 128)], rs)
o = P.build(38)
if D.get("baked"):                                           # our own pieces (cobbles, quay) joined into the ground: tools/dock_room.py
    import bpy
    kinds = {}; own_m = {m.name: m for m in o.data.materials}; parts = [o]
    for f in sorted({b[0] for b in D["baked"]}):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(A, f)); new = [q for q in bpy.data.objects if q not in old]; m = next(q for q in new if q.type == "MESH"); m.data.transform(m.matrix_world); m.parent = None; m.matrix_world.identity(); kinds[f] = m.data
        for i, t in enumerate(m.data.materials): n = t.name.split(".")[0]; m.data.materials[i] = own_m.setdefault(n, t)
        for q in new: bpy.data.objects.remove(q)
    for n, t in own_m.items(): t.name = n
    for f, x, y, z, yaw in D["baked"]: q = bpy.data.objects.new("teil", kinds[f]); bpy.context.scene.collection.objects.link(q); q.location = (x, -y, z); q.rotation_mode = "XYZ"; q.rotation_euler = (0, 0, math.radians(yaw)); parts.append(q)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT")
    for q in parts:
        q.data = q.data.copy(); q.data.transform(q.matrix_world); q.matrix_world.identity(); q.select_set(True)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
G.export(o, P.name); print("PROP room %d: %d land, %d water, %d rock, %d walls" % (ROOM, len(land), len(water), len(rock), len(E)))

# ---- the bridge: five logs along the way (y), 64 long (8 of them on each bank since 2027-01-01, user: they ended in the air before the ways), on two cross beams, sawn ends; origin = middle, top z 0 --------------------------------------------------------------
def bridge():
    B = Piece("Log_Bridge", 5); s = own(B, "bridge_log", lambda: G.wood("bridge_log", (176, 122, 52), 3, 61, 512, .8, 1.1)); e = own(B, "bridge_end", end)
    def log(a, b, q, seg=14):
        a, b = V3(a), V3(b); t = (b - a).normalized(); u = t.orthogonal().normalized(); w = t.cross(u); L = (b - a).length; ph = B.rng.uniform(0, 1); ring = lambda c, k: [c + (u * math.cos(tau * i / seg) + w * math.sin(tau * i / seg)) * k for i in range(seg + 1)]
        R = [ring(a, q - .5), ring(a + t * .6, q), ring(a + t * L / 2, q * 1.03), ring(b - t * .6, q), ring(b, q - .5)]; B.grid(R, [[(i / seg, ph + v / 32) for i in range(seg + 1)] for v in (0, .6, L / 2, L - .6, L)], s); uv = [(.5 + .46 * math.cos(tau * i / seg), .5 + .46 * math.sin(tau * i / seg)) for i in range(seg)]; B.face(R[0][:seg][::-1], uv[::-1], e); B.face(R[4][:seg], uv, e)
    for y in (-17, 17): log((-18.5, y, -9.6), (18.5, y, -9.6), 2.6, 12)
    for i in range(5): x = -12.8 + 6.4 * i; j = B.rng.uniform(-1.6, 1.6, 2); q = 3.35 + B.rng.uniform(-.15, .12); log((x, -32 + j[0], -q + .2), (x, 32 + j[1], -q + .2), q)
    for y in (-17, 17):
        for sg in (-1, 1): B.tube([V3((sg * 15.6, y - .9 + .6 * k, -11.5)) + V3((0, 0, 0)) for k in range(4)], .5, B.m("rope"), 6)
    return B
def end():
    p = G.Paint(8, 8, (214, 166, 92), 20, .09, 62); q = np.hypot(p.x - 4.1, p.y - 3.9); p.c *= (1 + .11 * np.sin(q * 7.5 + .7 * p.noise(2.0)))[..., None]; p.fill(-(q - 3.4), (118, 78, 36), .3, .9); return G.material("bridge_end", p.c, .9)
def sign():
    """three way signpost (entity type 102): post with three pointed boards"""
    B = Piece("Signpost", 7); s = own(B, "bridge_log", lambda: G.wood("bridge_log", (176, 122, 52), 3, 61, 512, .8, 1.1)); B.lathe((0, 0, 0), [(2.0, -2), (1.9, 8), (1.7, 30), (1.5, 33.5), (.9, 34.6), (.02, 34.8)], s, 12, vs=[0, .3, 1, 1.1, 1.12, 1.13])
    for z, a, L in ((29, .15, 15), (23.4, 2.25, 14), (17.8, 4.2, 13)):
        M = K.Matrix.Translation((0, 0, z)) @ K.Matrix.Rotation(a, 4, "Z"); o = [(-4.5, -2.2), (L - 3.4, -2.35), (L, 0), (L - 3.2, 2.3), (-4.8, 2.1)]; dk = B.m("dark"); og = B.m("orange")
        for y, flip in ((-2.9, 0), (-1.7, 1)): F = [M @ V3((x, y, q)) for x, q in o]; B.face(F[::-1] if flip else F, [(q / 24 + .3, x / 24) for x, q in (o[::-1] if flip else o)], og)
        for (x0, z0), (x1, z1) in zip(o, o[1:] + o[:1]): B.face([M @ V3((x0, -2.9, z0)), M @ V3((x0, -1.7, z0)), M @ V3((x1, -1.7, z1)), M @ V3((x1, -2.9, z1))], [(0, 0), (.05, 0), (.05, .5), (0, .5)], dk)
        for i in range(3): x = -1.5 + 3.4 * i; B.box(x, x + 1.9, -3.15, -2.8, -.9, .9, .1, dk, M=M)
    return B
if ROOM == 424:
    B = sign(); os_ = B.build(40); f = os.path.join(A, "outdoor_things2"); os.makedirs(f, exist_ok=True); keep = G.OUT; G.OUT = f; G.export(os_, "Signpost"); G.OUT = keep
    B = bridge(); o2 = B.build(40); f = os.path.join(A, "outdoor_things2"); os.makedirs(f, exist_ok=True); keep = G.OUT; G.OUT = f; G.export(o2, "Log_Bridge"); G.OUT = keep

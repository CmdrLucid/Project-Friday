"""THE VASE IN PIECES.   python3 remake/tools/build_asset.py vase_shards   ->  Vase_Shards.glb: one object per shard, origin in its middle, together exactly the pot of massan_household.
In the original (EB_SpecialAnimation $018D8C, graphic $59 animation 2) a thrown vase that meets something bursts: three pictures of ten passes (cracks open, pieces in the air, a heap),
then it flickers away.  Here the pot is cut along straight cracks in its unrolled skin (random middles, nearest one wins); neighbours share the cut, so nothing gapes before it bursts.
The game throws the shards itself (remake/godot/vase.gd)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import bpy
from mathutils import Vector
import gameprop as G, vasepot
from gameprop import material, Paint
G.start(); G.SMALL = True; tau = math.tau
THICK = 0.75; rng = np.random.default_rng(12)
# the skin: way s along the outline from the middle of the bottom over the belly to the inner edge of the lip
PR = [(0.02, 0.0)] + vasepot.OUTSIDE + vasepot.LIP[:2]
S = [0.0]
for a, b in zip(PR, PR[1:]): S.append(S[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
END = S[-1]; FOOT = S[2] + 0.4; C = tau * 6.4                        # mean girth: the skin is measured in units, not in angles
def at(s):
    i = max(0, min(len(S) - 2, int(np.searchsorted(S, s)) - 1)); t = (s - S[i]) / (S[i + 1] - S[i]); a, b = PR[i], PR[i + 1]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (d.y, -d.x)
def point(x, s, deep=0.0):
    r, z, n = at(s); a = tau * x / C; r = max(0.0, r - n[0] * deep); return Vector((r * math.cos(a), r * math.sin(a), z - n[1] * deep))
# middles: three rows on belly, shoulder and neck; everything nearer to the foot than to them is ONE piece (the sprite keeps the foot, too)
mids = []
for row, (n, s) in enumerate(((6, FOOT + 3.6), (5, FOOT + 9.0), (4, FOOT + 14.4))):
    for k in range(n): mids.append(((k + 0.5 * (row % 2) + rng.uniform(-0.22, 0.22)) * C / n, s + rng.uniform(-1.1, 1.1)))
foot = [(k * C / 8 + rng.uniform(-1.0, 1.0), FOOT - 1.4 + rng.uniform(-0.8, 0.8)) for k in range(8)]
sites = [(x, s, i) for i, (x, s) in enumerate(mids)] + [(x, s, len(mids)) for x, s in foot]; sites = [(x + d * C, s, i) for d in (-1, 0, 1) for x, s, i in sites]
def cut(poly, a, b, c):     # keep a x + b s <= c
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 1e-9: out.append(p)
        if (dp < -1e-9 and dq > 1e-9) or (dp > 1e-9 and dq < -1e-9):
            t = dp / (dp - dq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out
NX = 28; levels = sorted(set([0.0, END] + [round(s, 4) for s in S] + list(np.linspace(0, END, 9).round(4)))); faces = {}
for i in range(NX):
    for s0, s1 in zip(levels, levels[1:]):
        x0, x1 = C * i / NX, C * (i + 1) / NX; cell = [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]; mid = ((x0 + x1) / 2, (s0 + s1) / 2); near = sorted(sites, key=lambda q: math.hypot(q[0] - mid[0], q[1] - mid[1]))[:9]
        if s1 <= FOOT - 1.0: faces.setdefault(len(mids), []).append(cell); continue
        for k, (x, s, w) in enumerate(near):
            p = cell
            for j, (u, v, _) in enumerate(near):
                if j != k and p: p = cut(p, 2 * (u - x), 2 * (v - s), u * u + v * v - x * x - s * s)
            if len(p) > 2: faces.setdefault(w, []).append(p)
# ONE picture for all: rows 0..223 the skin, above it a strip: left the broken edge, right the inside
skin = vasepot.clay()[:, :, :].reshape(256, 2, 256, 2, 3).mean((1, 3)); sheet = np.zeros((256, 256, 3)); rows = (np.arange(224) + 0.5) / 224 * 255; sheet[:224] = skin[rows.astype(int)]
sheet[224:, :128] = Paint(8, 8, (150, 84, 40), 32, 0.10, 3).c[:32, :128]; sheet[224:, 128:] = Paint(8, 8, (92, 50, 26), 32, 0.10, 5).c[:32, :128]
one = material("Vase_sheet", sheet, 0.6); K = 224 / 256; EDGE = lambda u, v: (0.02 + 0.46 * (u % 1), 0.895 + 0.09 * (v % 1)); INNER = lambda u, v: (0.52 + 0.46 * (u % 1), 0.895 + 0.09 * (v % 1))
objs = []
for w, polys in sorted(faces.items()):
    P = G.Prop("Shard_%02d" % w, [one]); used = {}; key = lambda p: (round((p[0] % C) % (C - 1e-4), 3), round(p[1], 3))
    for p in polys:
        P.face([point(*q) for q in p], [(q[0] / C, K * min(0.99, max(0.006, at(q[1])[1] / vasepot.TOP))) for q in p], 0)
        P.face([point(*q, THICK) for q in p[::-1]], [INNER(q[0] / C * 0.99, q[1] / END * 0.99) for q in p[::-1]], 0)
        for a, b in zip(p, p[1:] + p[:1]): e = (key(a), key(b)); used[e] = (a, b)
    for (a, b), (p, q) in used.items():
        if (b, a) not in used and p[1] + q[1] > 1e-6:
            P.face([point(*p), point(*p, THICK), point(*q, THICK), point(*q)], [EDGE(0.1, 0.1), EDGE(0.1, 0.9), EDGE(0.6, 0.9), EDGE(0.6, 0.1)], 0)
    o = P.build(sharp=35, weld=2e-3); c = [v.co.copy() for v in o.data.vertices]; m = Vector([(min(q[k] for q in c) + max(q[k] for q in c)) / 2 for k in range(3)])
    for v in o.data.vertices: v.co -= m
    o.location = m; objs.append(o)
# picture: whole, and pulled apart
bpy.ops.object.select_all(action="DESELECT")
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]; f = os.path.join(G.OUT, "Vase_Shards.glb"); G.glb(f)
print("PROP Vase_Shards: %d shards, %d faces, %.2f MB; sizes %s" % (len(objs), sum(len(o.data.polygons) for o in objs), os.path.getsize(f) / 1e6, [round(max(o.dimensions), 1) for o in objs]))
def joined(k):
    n = []
    for o in objs:
        q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q.location = Vector((o.location.x * k, o.location.y * k, o.location.z * (1 + (k - 1) * 0.6))); n.append(q)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action="DESELECT")
    for q in n: q.select_set(True)
    bpy.context.view_layer.objects.active = n[0]; bpy.ops.object.join(); bpy.ops.object.transform_apply(location=True, rotation=False, scale=False); return bpy.context.object
a, b = joined(1.0), joined(1.7)
for o in objs: o.hide_render = True
G.group_sheet([a, b], "scherben", 60, (1300, 650), ((0, 30), (120, 20)), gap=6)

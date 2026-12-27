"""THE FIVE PAIRS OF BOOTS AS THINGS (2026-12-27; Leather_Boots = his first pair, for its picture in the menu; user: 'die haben doch schon anders ausgesehen'): the very boots Nigel wears, taken out of his own model, in the colours godot/shoes.gd gives them on his feet, so that what lies on the
ground and in the menu is what he puts on.  python3 remake/tools/build_asset.py worn_boots   writes brunnen_things/Healing_Boots + Fireproof_Boots, labyrinth_items/Iron_Boots + Spike_Boots.
Replaces boot() of brunnen_things.py / labyrinth_items.py (still used by nobody else).  Iron: rivets on cap and cuff; spike boots: studs under the sole, as on their item pictures.  Origin = middle between them on the ground."""
import math, os, re, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import own, plain
from mathutils import Matrix, Vector as V3
G.start(); G.SMALL = True; A = os.path.dirname(os.path.normpath(G.OUT)); SCALE = 2.15
LIVE = os.path.expanduser("~/.landstalker_remake/assets"); src = next(f for f in (os.path.join(b, "game/near/nigel_study/charm01/Nigel.glb") for b in (A, LIVE)) if os.path.exists(f))
bpy.ops.import_scene.gltf(filepath=src)
T = open(os.path.join(HERE, "..", "godot", "shoes.gd")).read(); C = {m[1]: tuple(float(x) for x in m[2].split(",")) for m in re.finditer(r"const (\w+) := Color\(([^)]*)\)", T)}
def table(name):
    t = re.search(r"const %s := \{(.*?)\}" % name, T, re.S)[1]; col = r"(Color\([^)]*\)|\w+)"; get = lambda q: tuple(float(x) for x in q[6:-1].split(",")) if q.startswith("Color") else C[q]
    return {m[1]: (get(m[2]), get(m[3]), float(m[4])) for m in re.finditer(r'"([^"]+)": \[%s, %s, ([\d.]+)\]' % (col, col), t)}
def above(n, x, y, z):      # shoes.gd _above, here front = -y, up = z
    if n == "Cognac toe": return not (z < 2.75 and y < 0 or z < 3.7 and y > 0)
    return z > (3.15 if n == "Bridle leather" else 2.0)
o = next(o for o in bpy.data.objects if o.type == "MESH" and any(m and m.name.split(".")[0] == "Oiled calfskin" for m in o.data.materials)); me = o.data; W = [o.matrix_world @ v.co for v in me.vertices]; mats = [m.name.split(".")[0] if m else "" for m in me.materials]
class Face(list): uv = None
def face(p): f = Face(W[i] for i in p.vertices); f.uv = [tuple(me.uv_layers.active.data[k].uv) for k in p.loop_indices]; return f
OWN = {m.name.split(".")[0]: m for m in me.materials if m}
for m in OWN.values():
    m.use_fake_user = True
    for q in (m.node_tree.nodes if m.node_tree else ()):      # small pictures are enough for a thing of this size
        if q.type == "TEX_IMAGE" and q.image and max(q.image.size) > 512: q.image.scale(512, 512); q.image.pack()
FACES = [(mats[p.material_index], face(p)) for p in me.polygons if mats[p.material_index] in table("PARTS")]
for q in list(bpy.data.objects): bpy.data.objects.remove(q)
def pair(name, tab, key, folder, more):
    P = Piece(name, 7); tab = table(tab); slot = {}
    def mat(n, hi):
        if key == "leather" and n not in slot: slot[n] = own(P, "leather_" + n.replace(" ", ""), lambda: OWN[n])
        if key == "leather": return slot[n]      # his first pair: leather and pictures as on his feet
        c = tab[n][hi]; metal = .85 if key == "iron" and n in ("Oiled calfskin", "Cognac toe", "Rubbed edges") else 0
        return plain(P, "%s_%s_%d" % (key, n.replace(" ", ""), hi), tuple(255 * x for x in c), tab[n][2], metal, 0, 301)
    for s in (-1, 1):
        F = [(n, f) for n, f in FACES if sum(v.x for v in f) * s > 0]; pts = np.array([v for _, f in F for v in f]); mid = V3(((pts[:, 0].min() + pts[:, 0].max()) / 2, (pts[:, 1].min() + pts[:, 1].max()) / 2, pts[:, 2].min()))
        lift = .75 if more == "studs" else 0; M = Matrix.Translation((s * 4.9, -1.2 * s, lift)) @ Matrix.Rotation(math.radians(9 * s), 4, "Z") @ Matrix.Scale(SCALE, 4) @ Matrix.Translation(-mid)
        # the leg is gone: his boots end in a lid where the trousers stand; it is cut out, a rolled rim goes round the hole and a dark lining down into the shaft
        up = pts[pts[:, 2] > 6.7]; c = (up.min(0) + up.max(0)) / 2; ang = np.arctan2(up[:, 1] - c[1], up[:, 0] - c[0]); rad = np.hypot(up[:, 1] - c[1], up[:, 0] - c[0])
        R = [float(rad[np.abs((ang - tau * k / 28 + math.pi * 3) % tau - math.pi) < .25].max(initial=0)) for k in range(28)]; R = [r or float(np.median([q for q in R if q])) for r in R]; R = [.4 * R[k] + .3 * (R[k - 1] + R[(k + 1) % 28]) for k in range(28)]
        def share(v): a = (math.atan2(v.y - c[1], v.x - c[0]) % tau) / tau * 28; k = int(a) % 28; return math.hypot(v.x - c[0], v.y - c[1]) / (R[k] + (R[(k + 1) % 28] - R[k]) * (a - int(a)))
        lid = [((math.atan2(v.y - c[1], v.x - c[0]) % tau) / tau * 28, v.z) for _, f in F for v in f if v.z > 6.9 and .68 < share(v) < .92]; dk = plain(P, key + "_inside", (30, 16, 48), .9, 0, 0, 309)
        Z = [[z for a, z in lid if min(abs(a - k), 28 - abs(a - k)) < 1.6] for k in range(28)]; mean = sum(z for _, z in lid) / len(lid); Z = [sum(q) / len(q) if q else mean for q in Z]      # the lid leans: the rim follows it
        for n, f in F:
            m = sum(f, V3()) / len(f)
            if m.z > 6.9 and (share(m) < .84 or min(share(v) for v in f) < .72 or m.z > Z[round((math.atan2(m.y - c[1], m.x - c[0]) % tau) / tau * 28) % 28] - .10): continue
            P.face([M @ v for v in f], f.uv if key == "leather" else [(.5, .5)] * len(f), mat(n, int(above(n, m.x, m.y, m.z))))
        ring = lambda k, z: [M @ V3((c[0] + r * k * math.cos(tau * q / 28), c[1] + r * k * math.sin(tau * q / 28), z[q] if isinstance(z, list) else z)) for q, r in enumerate(R)]
        P.tube(ring(.89, [z - .10 for z in Z]), .24 * SCALE, mat("Cognac toe", 1), 8, closed=True)
        for a, b in ((ring(.82, [z - .08 for z in Z]), ring(.76, 5.6)), (ring(.76, 5.6), ring(.02, 5.4))):
            for q in range(28): k = (q + 1) % 28; P.face([a[q], a[k], b[k], b[q]], [(.5, .5)] * 4, dk)      # looks inwards
        print("BOOT", name, s, len(F), "shaft", [round(x, 2) for x in c], round(min(R), 2), round(max(R), 2), "height", round(float(pts[:, 2].max()), 2))
        if more == "rivets":
            st = plain(P, "iron_rivet", (214, 220, 224), .22, .9, 0, 331)
            for k in range(10):
                a = tau * k / 10; d = V3((math.cos(a), math.sin(a), 0)); far = max(((v - V3(c)).dot(d) for v in map(V3, pts[(pts[:, 2] > 6.4) & (pts[:, 2] < 7.4)]) if abs((v - V3(c)).cross(d).z) < .5), default=None)
                if far: P.blob(M @ (V3((c[0], c[1], 6.95)) + d * far), .42, st, n=10, m=7)
        if more == "studs":
            low = pts[pts[:, 2] < .5]; st = plain(P, "spike_stud", (150, 176, 180), .3, .8, 0, 332); y0, y1 = low[:, 1].min(), low[:, 1].max()
            for u in (.08, .27, .46, .66, .88):
                y = y0 + (y1 - y0) * u; row = low[np.abs(low[:, 1] - y) < .45]
                if not len(row): continue
                for x in (row[:, 0].min() + .28, row[:, 0].max() - .28): b = M @ V3((x, y, pts[:, 2].min() + .12)); P.rings([((b.x, b.y, z), r, None) for r, z in ((.16, 0), (.42, b.z * .7), (.46, b.z + .3), (.05, b.z + .35))], st, 10)
    ob = P.build(50); G.OUT = os.path.join(A, folder); os.makedirs(G.OUT, exist_ok=True); G.export(ob, name)
for a in (("Leather_Boots", "PARTS", "leather", "brunnen_things", ""), ("Healing_Boots", "PARTS", "heal", "brunnen_things", ""), ("Fireproof_Boots", "FIRE", "fire", "brunnen_things", ""), ("Iron_Boots", "IRON", "iron", "labyrinth_items", "rivets"), ("Spike_Boots", "SNOW", "spike", "labyrinth_items", "studs")): pair(*a)

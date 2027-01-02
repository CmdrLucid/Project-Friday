"""Area 'see' in Blender: build(g) is called by recipes/dungeon_rooms.py (through see_rooms.py): the Lake Shrine (lib/areas/see.py).  The very stone of the waterfall shrine (cavekit.py), walls and floors as in the green rooms of the
thieves' hideout (areas/thieves.py); besides: olive carpets with a golden border, hatches with a stair."""
import importlib.util, math, os
import numpy as np
from mathutils import Matrix, Vector as V3
import cavekit as C
import shrinekit as S
from joinery import own, plain, gold
from gameprop import Paint, material
from groundkit import tilenoise
Q = importlib.util.spec_from_file_location("area_thieves", os.path.join(os.path.dirname(os.path.abspath(__file__)), "thieves.py")); T = importlib.util.module_from_spec(Q); Q.loader.exec_module(T)
Rz = lambda a: Matrix.Rotation(a, 4, "Z"); RIM, FACE = C.rim, C.stone_face
def cloth(P):
    def make():
        p = Paint(32, 32, (114, 98, 42), 16, .0, 501); t = tilenoise(p.x, p.y, 32); rib = .5 + .5 * np.sin(p.y * math.tau / 1.6); p.c *= (.88 + .10 * rib + .06 * t(6, 1) + .05 * t(1.2, 2))[..., None]; return material("see_cloth", p.c, .95, normal=rib * .25 + t(1.0, 3) * .2)
    return own(P, "see_cloth", make)
def carpet(P, x0, y0, x1, y1, z):
    a, b, c, d = 16 * x0 + 1.2, 16 * x1 - 1.2, 16 * y0 + 1.2, 16 * y1 - 1.2; s, g = cloth(P), gold(P); P.box(a, b, -d, -c, z - .6, z + .75, .35, s, "x", 32)
    for u, v, w, q in ((a + 1.6, b - 1.6, c + 1.6, c + 2.7), (a + 1.6, b - 1.6, d - 2.7, d - 1.6), (a + 1.6, a + 2.7, c + 1.6, d - 1.6), (b - 2.7, b - 1.6, c + 1.6, d - 1.6)): P.box(u, v, -q, -w, z, z + .95, .1, g, "x", 16)
def build(g):
    D, H, ROOM = g["D"], g["H"], g["ROOM"]; real = g["save"]; deep = [False]
    glasses = [c for c in H if H[c] > 2] if ROOM == 354 else []      # the four mirrors of the hall: for the map they are blocks, drawn are upright mirrors (2027-01-02)
    for c in glasses: H[c] = 2
    for r in D["runs"]:
        if ROOM == 348: r[7] = "F"                          # the room of the duke: hewn walls
    def face(P, M, L, z0, z1, u=0.0): deep[0] = z0 < 16.0 * min(H.values()) - 40 or z1 - z0 >= 14; FACE(P, M, L, z0, z1, u)
    def rim(P, a, b, z, seed=0, golden=False): RIM(P, a, b, z, seed, False)      # the original has a dashed line of gold along the deep; in 3D it looked odd (user 2026-12-26: "lass diese gestrichelte Linie weg", the waterfall shrine too)
    C.stone_face, C.rim = face, rim; T.RIVER.update({338: ((13, 20), (0, 1)), 342: ((11, 11), (1, 0))})
    def save(P, marks=()):
        if P.name.endswith("_Floor"):
            for q in D["carpets"]: carpet(P, *q)
            for x, y, z in [c[:3] for c in D["cells"] if c[4] == 8 and ROOM in (305, 334)]:      # the warp plates: four black tiles, in each a small yellow light (they were not built at all, 2027-01-02)
                k = plain(P, "see_warp_tile", (16, 30, 34), .4, .3, .08, 801); e = plain(P, "see_warp_rim", (60, 96, 100), .4, .3, .06, 802); l = plain(P, "see_warp_light", (255, 232, 110), .3, 0, .03, 803, ((255, 220, 90), 1.8)); a, b = 16 * x, -16 * y - 16
                P.box(a + .3, a + 15.7, b + .3, b + 15.7, 16 * z - .5, 16 * z + .9, .5, e, "x", 16); P.box(a + 1.2, a + 14.8, b + 1.2, b + 14.8, 16 * z, 16 * z + 1.25, .5, k, "x", 16); P.face([V3((a + 8 + 3.4 * math.cos(math.tau * i / 16), b + 8 + 3.4 * math.sin(math.tau * i / 16), 16 * z + 1.4)) for i in range(16)], [(0, 0)] * 16, l)
            for x0, y0, x1, y1, z, side in D["steps"]:       # a stair goes down into the dark
                C.sheet(P, [(16 * x0, 16 * y0, 16 * x1, 16 * y1)], z + .3, C.void(P))
                for i in range(3):
                    if side == "W": P.box(16 * x1 - 5 * (i + 1), 16 * x1 - 5 * i, -16 * y1 + .4, -16 * y0 - .4, z - 4, z + 12.6 - 4.2 * i, .6, C.edge_mat(P, i), "y", 32)
                    else: P.box(16 * x0 + .4, 16 * x1 - .4, -16 * y1 + 5 * i, -16 * y1 + 5 * (i + 1), z - 4, z + 12.6 - 4.2 * i, .6, C.edge_mat(P, i), "x", 32)
            if ROOM == 310:                                  # a ring of thorns of steel round the hole, one on every shut cell
                s = own(P, "shrine_spike", S._spike)
                for x, y in [c[:2] for c in D["cells"] if c[3]]:
                    m = V3((16 * x + 8, -16 * y - 8, 31.6)); R = [m + V3((4.0 * math.cos(math.tau * k / 8), 4.0 * math.sin(math.tau * k / 8), 0)) for k in range(8)]; t = m + V3((0, 0, 10))
                    for k in range(8): P.face([R[k], R[(k + 1) % 8], t], [(k / 8, .02), ((k + 1) / 8, .02), ((k + .5) / 8, .98)], s)
            if glasses:
                q_ = importlib.util.spec_from_file_location("area_klein", os.path.join(os.path.dirname(os.path.abspath(__file__)), "klein.py")); kl = importlib.util.module_from_spec(q_); q_.loader.exec_module(kl); left = set(glasses)
                while left:
                    st = [left.pop()]; part = list(st)
                    while st:
                        x, y = st.pop()
                        for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                            if c in left: left.discard(c); part.append(c); st.append(c)
                    kl.disc(P, 8 * (min(c[0] for c in part) + max(c[0] for c in part) + 1), 8 * (min(c[1] for c in part) + max(c[1] for c in part) + 1), 32)
            if ROOM == 340: C.stone_face(P, Matrix.Translation((16 * 12 - .4, -16 * 13, 0)) @ Rz(-math.pi / 2), 32.0, 32.0, 112.0)      # the back of the stair tower
            for x, y, z in [c[:3] for c in D["cells"] if c[4] == 0x2E]: P.box(16 * x + 2, 16 * x + 14, -16 * y - 14, -16 * y - 2, 16 * z - .4, 16 * z + .7, .3, gold(P), "x", 16)      # 342: two plates of gold before the goddess
            if ROOM == 338: T.falling(P, 11 * 16, 21 * 16 + 3, -110, 60, 116, 0, pool=False)
        for m in P.mats:
            if m.name.startswith("flow_nole"): m.name = "flow_well"      # deep blue as drawn
        real(P, marks)
    T.build(dict(g, save=save))

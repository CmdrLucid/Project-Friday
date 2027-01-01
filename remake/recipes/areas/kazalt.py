"""Area 'kazalt' in Blender: build(g) is called by recipes/dungeon_rooms.py (through kazalt_rooms.py): the town of Kazalt and its grove (lib/areas/kazalt.py): grass, trodden earth and paving over the broken rock of lib/labyrinthkit.py (tone 2), still water,
posts of pale wood with a rope along the edges, stairs.  The cave round it: tools/cavern.py look "kazalt"."""
import math
from cavekit import along
import numpy as np
from mathutils import Matrix, Vector as V3
import labyrinthkit as L, gameprop as G
from gameprop import Paint
from groundkit import tilenoise
from homeprops import Piece
from joinery import own, plain
Rz = lambda a: Matrix.Rotation(a, 4, "Z")
def earth(P):
    def make(): p = Paint(64, 64, (112, 102, 52), 8, .0, 901); t = tilenoise(p.x, p.y, 64); p.c *= (1 + .14 * t(20, 1) + .10 * t(7, 2) + .07 * t(2, 3) + .05 * t(.7, 4))[..., None]; return G.material("kaz_earth", p.c, .96, normal=t(6, 5) * .5 + t(1.6, 6) * .3)
    return own(P, "kaz_earth", make)
def paving(P):
    def make():
        S = 64; p = Paint(S, S, (104, 120, 104), 10, .0, 911); t = tilenoise(p.x, p.y, S); g = np.random.default_rng(4); n = 9; jx, jy, w = g.uniform(.15, .85, (n, n)), g.uniform(.15, .85, (n, n)), g.random((n, n)); u, v = p.x / S * n, p.y / S * n; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a = np.full(u.shape, 9.); b = a.copy(); k = np.zeros(u.shape)
        for s in (-1, 0, 1):
            for q in (-1, 0, 1): I, J = (i + q) % n, (j + s) % n; d = np.hypot(u - i - q - jx[J, I], v - j - s - jy[J, I]); near = d < a; b = np.where(near, a, np.minimum(b, d)); a = np.where(near, d, a); k = np.where(near, w[J, I], k)
        e = np.clip((b - a) / .16, 0, 1); p.c *= (.82 + .32 * k + .08 * t(3, 1) + .05 * t(.8, 2))[..., None]; p.c = p.c * e[..., None] + np.array((40., 56, 44)) * (1 - e[..., None]); return G.material("kaz_paving", np.clip(p.c, 0, 255), .8, normal=e * 1.2 + .2 * k + .2 * t(2, 3))
    return own(P, "kaz_paving", make)
def water(P): return own(P, "flow_kazalt", lambda: G.material("flow_kazalt", np.ones((8, 8, 3)) * np.array((14., 52, 130)), .08))
def build(g):
    D, H, KIND, ROOM, edges, rects, save = (g[k] for k in ("D", "H", "KIND", "ROOM", "edges", "rects", "save")); L.hot = 2; P = Piece("Dun%d_Floor" % ROOM, ROOM); wet = {c for c in KIND if KIND[c] == "b"}; solid = set(H) - wet; BODY = 16.0 * min(H[c] for c in solid) - 130; Z = float(D["wet"])
    for h in sorted({H[c] for c in solid}):
        z = 16.0 * h
        for kd, m, sc in (("s", paving, 64.0), ("m", earth, 64.0), ("g", L.moss, 128.0)):
            for a, b, c, d in rects({c for c in solid if H[c] == h and KIND[c] == kd}): q = (16 * a, 16 * b, 16 * c, 16 * d); P.face([V3((q[0], -q[3], z)), V3((q[2], -q[3], z)), V3((q[2], -q[1], z)), V3((q[0], -q[1], z))], [(u / sc, v / sc) for u, v in ((q[0], -q[3]), (q[2], -q[3]), (q[2], -q[1]), (q[0], -q[1]))], m(P))
        Lc = {c for c in solid if H[c] == h}
        f = lambda c, q: BODY if q not in H else Z - 22 if q in wet else 16.0 * H[q] if H[q] < h else None
        for o, a, n, zb in edges(Lc, f):
            M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); L.cliff(P, M, n, zb, z, along(o, a))
            if z - zb > 6: A, B = M @ V3((0, 0, 0)), M @ V3((n, 0, 0)); L.rim(P, A, B, z)
    # no sheet of water: the lake of the cave (tools/cavern.py, low = 9) stands in the hollows of the court and the square
    rails(P, D["rails"]); save(P, [])
def rails(P, R):
    po, ro, kn = plain(P, "kaz_post", (190, 186, 160), .7, 0, .10, 921), plain(P, "kaz_rope", (52, 116, 84), .85, 0, 0, 922), plain(P, "kaz_knob", (214, 212, 196), .6, 0, 0, 923); S = {(x, y): h for x, y, h in R}; stand = set(); ropes = []
    for dx, dy in ((1, 0), (0, 1)):
        for c in sorted(S):
            if (c[0] - dx, c[1] - dy) in S or (c[0] + dx, c[1] + dy) not in S: continue
            run = [c]
            while (run[-1][0] + dx, run[-1][1] + dy) in S: run.append((run[-1][0] + dx, run[-1][1] + dy))
            if len(run) < 3 and len(S) > 6 and any((run[0][0] + a, run[0][1] + b) in S for a, b in ((dy, dx), (-dy, -dx))): continue
            k = sorted({*range(0, len(run), 2), len(run) - 1}); pts = [run[i] for i in k]; stand |= set(pts); ropes += list(zip(pts, pts[1:]))
    top = lambda c: V3((16 * c[0] + 8, -16 * c[1] - 8, 16.0 * S[c] + 17.0))
    for c in stand: t = top(c); P.rings([((t.x, t.y, t.z - 17.5 + h), r, None) for r, h in ((2.0, 0), (1.7, 3), (1.6, 15.5), (2.1, 16.6), (2.1, 18.0), (.05, 19.4))], po, 12); P.blob((t.x, t.y, t.z + 1.6), 1.9, kn, n=12, m=8)
    for a, b in ropes: A, B = top(a), top(b); P.tube([A.lerp(B, u) - V3((0, 0, 4.2 * math.sin(math.pi * u) + 1.4)) for u in np.linspace(0, 1, 11)], .62, ro, 7)

"""Area 'palace' in Blender: build(g) is called by recipes/dungeon_rooms.py (through palace_rooms.py): King Nole's palace and the halls of the teleporter (lib/areas/palace.py), stone and gold of lib/palacekit.py."""
import importlib.util, math, os
from cavekit import along
import numpy as np
from mathutils import Matrix, Vector as V3
import thieveskit as TK, shrinekit as S, palacekit as K
from homeprops import Piece
Q = importlib.util.spec_from_file_location("area_thieves", os.path.join(os.path.dirname(os.path.abspath(__file__)), "thieves.py")); T = importlib.util.module_from_spec(Q); Q.loader.exec_module(T)
Rz = lambda a: Matrix.Rotation(a, 4, "Z"); BALL = {2: "gold", 3: "gold", 4: "green", 5: "red"}
def build(g):
    for x, y, h, k in g["D"].get("reds", []): g["H"][(x, y)] = h; g["KIND"][(x, y)] = k      # fields of red stones nobody walks on, as drawn (r), slates beside them (s)
    D, H, KIND, ROOM, edges, rects, save = (g[k] for k in ("D", "H", "KIND", "ROOM", "edges", "rects", "save")); P = Piece("Dun%d_Floor" % ROOM, ROOM); hole = {c for c in KIND if KIND[c] == "o"}; solid = set(H) - hole; low = 16.0 * min(H[c] for c in solid); BODY = low - 150; edge = lambda P_, k=0: K.gold(P_) if k % 2 else K.bronze(P_)
    pads = {tuple(e["cells"][0]) for e in D["exits"] if e.get("pad")}
    under = {}                                               # galleries: slabs on columns, below them one sees through to the wall (125 126 137 138): cell -> (floor below, underside, kind below)
    for x0, y0, x1, y1, u, sl, k in D.get("gallery", []):
        for c in ((x, y) for x in range(x0, x1) for y in range(y0, y1)):
            if c in H and 16.0 * (sl or H[c]) - 14 > 16.0 * u + 4: under[c] = (16.0 * u, 16.0 * (sl or H[c]) - 14, k)
    for h in sorted({H[c] for c in solid}):
        for kd in "sgrc^":
            L = {c for c in solid if H[c] == h and KIND[c] == kd}
            if not L: continue
            z = 16.0 * h
            for a, b, c, d in rects(L):
                q = (16 * a, 16 * b, 16 * c, 16 * d)
                if kd == "r": K.bosses(P, *q, z)
                elif kd == "^": S.spikes(P, 16 * a, 16 * b, 16 * c, 16 * d, z - 14, h=17.0)
                elif kd != "c": sc = 64.0 if kd == "s" else 16.0; P.face([V3((q[0], -q[3], z)), V3((q[2], -q[3], z)), V3((q[2], -q[1], z)), V3((q[0], -q[1], z))], [(u / sc, v / sc) for u, v in ((q[0], -q[3]), (q[2], -q[3]), (q[2], -q[1]), (q[0], -q[1]))], K.slate(P) if kd == "s" else K.golden(P))
            if kd == "c":
                m = {c: "red" if h == 5 else None for c in L}
                for x, y in sorted(L):
                    lowz = 16.0 * min([H[q] for q in ((x + 1, y), (x, y + 1), (x + 1, y + 1)) if q in H and KIND[q] != "c"] + [1]); right = x - 11 > y - 11; ball = "red" if h == max(H[c] for c in solid if KIND[c] == "c") else {4: ("green", "blue"), 3: ("gold", "grey")}.get(int(h), (None, None))[int(right)]; K.plinth(P, x, y, lowz, z, ball)
                continue
            def f(c, q):
                zb = BODY if q not in H or q in hole else 16.0 * H[q] if H[q] < h and KIND[q] != "c" else None
                return zb if zb is None or c not in under else max(zb, under[c][1])
            for o, a, n, zb in edges(L, f):
                M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); u = along(o, a); TK.quad(P, M, 0, n, zb, z, 0, K.brick(P), u, 64.0); x = 0.0; r = np.random.default_rng(int(abs(o[0] * 7 + o[1])) % 9973)
                while x < n - .4: w = min(n - x, 16.0); P.box(x + .12, x + w - .12, -1.2, 3.0, z - 3.6, z + .32, .5, K.cornice(P, int(r.integers(2))), "x", 32, off=(r.random(), 0), M=M); x += w
            for o, a, n, zb in edges(L, f):                   # every step ends in a golden rail; on high ones stones hang below it
                M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); P.box(0, n, -1.9, .4, z - 5.4, z - 3.9, .4, K.gold(P), "x", 32, M=M)
                if z - zb >= 30:
                    P.box(0, n, -1.0, .4, z - 12.2, z - 5.4, .3, K.shaft(P), "x", 32, M=M); P.box(0, n, -1.7, .4, z - 13.3, z - 12.0, .4, K.gold(P), "x", 32, M=M); k_ = max(1, int(n // 24))
                    for i in range(k_): K.cab(P, M, (i + .5) * n / k_, -1.2, z - 8.8, 1.7, K.STONES[(i + int(o[0] + o[1]) // 16) % 4])
            if kd == "r":                                     # a golden strip where the field meets slates of the same height
                for o, a, n, zb in edges(L, lambda c, q: 0.0 if q in H and H[q] == h and KIND[q] in "sg" else None): m = V3((o[0], o[1], 0)); e = m + Rz(a) @ V3((n, 0, 0)); K.border(P, (m.x, m.y, 0), (e.x, e.y, 0), z)
    for (u, z1, k) in sorted(set(under.values())):
        L = {c for c in under if under[c] == (u, z1, k)}
        for a, b, c, d in rects(L):
            q = (16 * a, 16 * b, 16 * c, 16 * d); P.face([V3((q[0], -q[1], z1)), V3((q[2], -q[1], z1)), V3((q[2], -q[3], z1)), V3((q[0], -q[3], z1))], [(q[0] / 64, q[1] / 64), (q[2] / 64, q[1] / 64), (q[2] / 64, q[3] / 64), (q[0] / 64, q[3] / 64)], K.slate(P))
            if k == "r": K.bosses(P, *q, u)
            else: P.face([V3((q[0], -q[3], u)), V3((q[2], -q[3], u)), V3((q[2], -q[1], u)), V3((q[0], -q[1], u))], [(q[0] / 64, -q[3] / 64), (q[2] / 64, -q[3] / 64), (q[2] / 64, -q[1] / 64), (q[0] / 64, -q[1] / 64)], K.slate(P))
        for o, a, n, zb in edges(L, lambda c, q: BODY if q not in H or q in hole else 16.0 * H[q] if q not in under and 16.0 * H[q] < u - 1 else None): TK.quad(P, Matrix.Translation((o[0], o[1], 0)) @ Rz(a), 0, n, zb, u, 0, K.brick(P), along(o, a), 64.0)
    for c in sorted(under):                                   # where the hollow ends at a solid block: the block's side
        for q, a, o in (((c[0], c[1] - 1), 0, (16 * c[0], -16 * c[1])), ((c[0] - 1, c[1]), math.pi / 2, (16 * c[0], -16 * c[1] - 16)), ((c[0], c[1] + 1), math.pi, (16 * c[0] + 16, -16 * c[1] - 16)), ((c[0] + 1, c[1]), -math.pi / 2, (16 * c[0] + 16, -16 * c[1]))):
            if q in H and q not in under and q not in hole and 16.0 * H[q] > under[c][0] + 1: TK.quad(P, Matrix.Translation((o[0], o[1], 0)) @ Rz(a), 0, 16, under[c][0], min(under[c][1], 16.0 * H[q]), 0, K.brick(P), along(o, a), 64.0)
            elif q in under and under[q][1] < under[c][1]: TK.quad(P, Matrix.Translation((o[0], o[1], 0)) @ Rz(a), 0, 16, under[q][1], min(under[c][1], 16.0 * H[q]), 0, K.brick(P), along(o, a), 64.0)      # the end of a slab that lies lower than this one
    for x, y in D.get("columns", []): K.column(P, 16 * x + 8, -16 * y - 8, under[(x, y)][0], under[(x, y)][1])
    for x, y in pads: K.padplate(P, x, y, 16.0 * H[(x, y)])
    for l in D["ladders"]: TK.ladder(P, Matrix.Translation((l["x"], -l["y"], 0)) @ Rz(math.pi / 2 if l["dir"][0] else 0), 0, l["low"], l["top"] + 14)
    save(P, [])
    for k, r in enumerate(D["runs"]):
        side, line, a, b, top, c0, c1, kd, name = r; W = Piece("Dun%d_Wall%s" % (ROOM, name), ROOM + ord(side) + k); L = 16 * (b - a); M, Tx = T.place(side, line, a, b); cell = lambda t: (int(a + t // 16), line - (side == "S")) if side in "NS" else (line - (side == "E"), int(a + t // 16)); cs = [cell(16 * i + 8) for i in range(b - a)]; feet = [min(H[c], under[c][0] / 16 if c in under else 99) for c in cs if c in H]; z0 = 16 * min(feet) - (8 if not any(KIND.get(c) == "o" for c in cs) else 34); doors = []
        for e in D["exits"]:
            q = [tuple(c) for c in e["cells"] if tuple(c) in cs]
            if e["side"] == side and q and not e.get("pad"): u = [c[0] if side in "NS" else c[1] for c in q]; doors.append((Tx(8 * (min(u) + max(u)) + 8 - 16 * a), e["z"], 16.0 if len(q) == 1 else 30.0, 44.0))
        TK.hewn(W, L, z0, top, M, K.brick(W), edge, 16 * a + ROOM * 13, doors); plan = D.get("dress", {}).get(name); F_ = K.dress(W, M, L, z0 + 8, top, 16 * a, doors) if plan is None else K.dress_as_drawn(W, M, L, z0 + 8, top, 16 * a, doors, plan, 16.0 * min([H[c] for c in cs if c in H and KIND[c] != "o"] or [0]) if any(KIND.get(c) == "o" for c in cs) else None); save(W, F_ if side in 'NW' else [])

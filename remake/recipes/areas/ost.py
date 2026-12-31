"""Area 'ost' in Blender: build(g) is called by recipes/dungeon_rooms.py (through ost_rooms.py): the tunnels under the Greenmaze (574 .. 591) and the one from Mercator (645).
2026-12-31 built anew AS DRAWN (user: 'Steinboegen, die nicht hingehoeren, Wandfehler'; rule of 2026-12-30 'Aufbau wie im Original'): walls only where the picture of the original has some, as high as there (key "drawn" of the
room file, measured by lktest/tunnel31/waende.py), falling with the steps of a stair; floors are slabs that hang in the black; a face goes down only to a floor that lies below it.  Stuffs from the drawing: back walls green with
yellow blotches (M), faces to the south brown with slanting streaks (F), faces to the east dark (D), floor gold brown; 645 the same drawing in its other palette (grey floor, dark red rock with pale moss).
Room file: "bare" = shut cells whose top is black, "pool" [level, cells], "falls" [x, y, z, width, height, turn], "planks" / "carpet" [x0, y0, x1, y1] in cells."""
import glob, math, os
import numpy as np
from mathutils import Matrix, Vector as V3
import cavekit as C, nolekit as K, thieveskit as TK, gameprop as G
from homeprops import Piece
from joinery import own, plain
from crags import cells2
Rz = lambda a: Matrix.Rotation(a, 4, "Z"); RIM = 11.0; TONGUE = 32.0; S = K.S
# measured in the pictures of the original (583): back wall 36,72,36 44 %, 36,36,0 27 %, 144,144,0 22 %, a few light grains; a little lighter here because the light of the game takes some away
GREEN = dict(wall=(77, 88, 69), deep=(43, 51, 35), tuft=(130, 141, 54), spark=(170, 168, 96), floor=(103, 78, 38), grain=(151, 123, 69), pit=(58, 46, 10), face=(115, 82, 41), streak=(142, 113, 62), gap=(82, 64, 28), side=(44, 62, 32), side2=(70, 58, 20))
RED = dict(wall=(66, 40, 40), deep=(38, 24, 24), tuft=(96, 122, 84), spark=(190, 204, 180), floor=(100, 100, 100), grain=(134, 134, 132), pit=(72, 72, 72), face=(90, 62, 58), streak=(128, 110, 102), gap=(38, 30, 30), side=(56, 40, 40), side2=(78, 54, 50))
def build(g):
    global ROOM, D, H, SAVE, EDGES, RECTS, COL, TAG, BARE, POOL, TOP
    ROOM, D, SAVE, EDGES, RECTS = (g[k] for k in ("ROOM", "D", "save", "edges", "rects")); COL = RED if ROOM == 645 else GREEN; TAG = "tunr_" if ROOM == 645 else "tun_"
    H = {(c[0], c[1]): c[2] for c in D["cells"]}; BARE = {tuple(c) for c in D.get("bare", [])}; TOP = {k: h for k, h in H.items() if k not in BARE}; lev, cells = D.get("pool") or (0, []); POOL = {tuple(c): lev for c in cells}
    for f in glob.glob(os.path.join(G.OUT, "Dun%d_Wall*" % ROOM)): os.remove(f)      # the walls of the building before
    floor(); seen = {}
    for r in D["drawn"]: seen[r[0]] = seen.get(r[0], 0) + 1; wall(r, r[0] + (str(seen[r[0]]) if seen[r[0]] > 1 else ""))

# ---- painted stone
def lay(c, m, col):
    return c + (np.array(col) - c) * np.clip(m, 0, 1)[..., None]


def floor_mat(P):
    def make():
        x, y, t = K.grid()
        # Worn planes. Only short fragments of the seams survive under the dust.
        d, w = cells2((x + 1.4 * t(9, 201)) % S, (y + 1.4 * t(10, 202)) % S, S, 21, 203)
        crack = (1 - K.smooth(d, .015, .09)) * K.smooth(t(14, 204), .08, .68)
        dust = 1 + .13 * t(24, 205) + .08 * t(7, 206) + .035 * t(2, 211) + .12 * (K.blur(w, .45) - .5)
        c = lay(dust[..., None] * COL["floor"], .65 * crack, COL["pit"])
        # Small groups of flat embedded chips leave the rest of the path clear.
        a, b = cells2(x, y, S, 2.8, 207)
        chip = K.blur(K.smooth(a, .12, .42) * (b > .73), .16) * K.smooth(t(11, 208), -.32, .55)
        c = lay(c, chip * .58, COL["grain"])
        return G.material(TAG + "floor", c, .95, normal=K.PX * (.22 * chip - .16 * crack + .11 * t(4, 209)))
    return own(P, TAG + "floor", make)


def outcrops(kind):
    """Overlapping shelves of rock. Each has a tilted face, broken corners and a bevel.
    Work in local windows with wrapped indices so the field repeats at the texture boundary."""
    wall = kind == "M"
    rng = np.random.default_rng(411 if wall else 451)
    x, _, t = K.grid()
    bend = 3.6 * t(31, 412) + .55 * t(9, 413)
    shear = 2.4 * t(26, 414) + .46 * t(8, 415)
    h = np.zeros_like(x)
    tone = np.zeros_like(x)
    nx, ny = (5, 7) if wall else (6, 10)
    for j in range(ny):
        for i in range(nx):
            cx, cy = (np.array([i, j]) + rng.uniform(.10, .90, 2)) * S / (nx, ny)
            rx, ry = rng.uniform(.56, 1.04, 2) * S / (nx, ny)
            r = int((max(rx, ry) * 1.45 + 6) * K.PX)
            ix = np.arange(-r, r) + round(cx * K.PX)
            iy = np.arange(-r, r) + round(cy * K.PX)
            box = np.ix_(iy % K.N, ix % K.N)
            dx = (ix[None, :] + .5) / K.PX - cx + shear[box]
            dy = (iy[:, None] + .5) / K.PX - cy + bend[box]
            u = (dx + rng.uniform(-.45, .45) * dy) / rx
            v = (dy - rng.uniform(-.16, .32) * dx) / ry
            a, b = np.abs(u), np.abs(v)
            cut = rng.uniform(1.13, 1.66) - a - b
            rim = np.minimum(np.minimum(1 - a, 1 - b), cut)
            plane = rng.uniform(2.9, 5.2) + rng.uniform(-1.3, 1.3) * u - rng.uniform(-.6, 1.4) * v
            relief = np.minimum(plane, np.minimum(rim * 12, 1.55 + rim * 5.8))
            tone[box] = np.where(relief > h[box], rng.uniform(-1, 1), tone[box])
            h[box] = np.maximum(h[box], relief)
    return K.blur(h, .35 if wall else .29), K.blur(tone, .35)


_R = {}
def crag(kind):
    if kind not in _R:
        h, tone = outcrops(kind)
        _, _, t = K.grid()
        # A second, smaller set of breaks interrupts long smooth slopes.
        fine = np.tile(np.roll(h[::2, ::2], (37, 173), axis=(0, 1)), (2, 2))
        h = .83 * h + .24 * fine
        up = (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) * (.5 * K.PX)
        hollow = np.clip(K.blur(h, 3.8) - h, 0, 2.5)
        # A soft painted edge on upward planes. Moss collects on shelves, away from deep cuts.
        light = 1 + .135 * tone + .07 * t(18, 431) + .035 * t(4, 434) + .16 * np.clip(up, -.9, 1) - .16 * hollow
        moss = K.smooth(1.05 * up + .67 * t(18, 432) + .35 * t(4, 433), .45, .90) * K.smooth(h, 1, 2.8)
        _R[kind] = dict(mesh=np.clip(h / 5.7, 0, 1), h=h, light=light, moss=moss)
    return _R[kind]


def dressed(name, kind, base, shade, edge):
    rock = crag(kind)
    h = rock["h"]
    c = lay(np.asarray(base, float), 1 - K.smooth(h, .15, 3.4), shade)
    c = lay(c, rock["moss"], edge)
    return G.material(name, c * rock["light"][..., None], .95, normal=h * K.PX * .60)


def wall_mat(P):
    return own(P, TAG + "wall", lambda: dressed(TAG + "wall", "M", COL["wall"], COL["deep"], COL["tuft"]))


def face_mat(P, dark=False):
    name = TAG + ("side" if dark else "face")
    base, edge = ("side", "side2") if dark else ("face", "streak")
    return own(P, name, lambda: dressed(name, "F", COL[base], COL["gap"], COL[edge]))


def bulge(u, z, kind="M"): return float(crag(kind)["mesh"][int(z % S * K.PX) % K.N, int(u % S * K.PX) % K.N])      # how far the rock stands out there, 0 .. 1

# ---- walls
def wall(r, name):
    side, line, a, b, tops, foots, kd = r; P = Piece("Dun%d_Wall%s" % (ROOM, name), ROOM + ord(side)); n = b - a; slot = wall_mat(P) if kd == "M" else face_mat(P, kd == "D"); amp = 1.0; step = 1.6
    M = Matrix.Translation((16 * a, -16 * line, 0)) if side == "N" else Matrix.Translation((16 * line, -16 * b, 0)) @ Rz(math.pi / 2)
    if side == "W": tops, foots = tops[::-1], foots[::-1]
    base = 16 * a + (7 if side == "N" else 61) + 5 * line; at = lambda u, z: 4.6 * bulge(u, z) if kd == "M" else 2.4 * bulge(u, z, "F"); mid = [8 + 16 * i for i in range(n)]
    ends = {"N": ((a - 1, line), (b, line)), "W": ((line, b), (line, a - 1))}[side]
    def top(x):      # along a stair the edge falls with it, else it is level
        i = min(n - 1, int(x // 16)); j = i + (1 if x > mid[i] else -1)
        return tops[i] + (tops[j] - tops[i]) * abs(x - mid[i]) / 16 if 0 <= j < n and 0 < abs(tops[j] - tops[i]) <= 24 else tops[i]
    for i in range(n):
        z0 = foots[i] - (RIM - 2 if foots[i] > 0 or ROOM != 576 else RIM - 2); m = 10; rows = []; uv = []; xs = [16 * i + 16 * q / m for q in range(m + 1)]; k = max(2, round((max(top(x) for x in xs) - z0) / step))
        for j in range(k + 1):
            row = []; q_ = []
            for x in xs:
                zt = top(min(x, 16 * n - .01)); z = z0 + (zt - z0) * j / k; e = min(1.0, .25 + (zt - z) / 11, .30 + (z - z0) / 7, x / 6, (16 * n - x) / 6); u = base + x; row.append(M @ V3((x, -max(-.4 * min(1, 4 * e), at(u, z) * amp * e), z + (.9 * math.sin(u * .37) + .5 * math.sin(u * .91) if j == k else 0)))); q_.append((u / S, z / S))
            rows.append(row); uv.append(q_)
        P.grid(rows, uv, slot)
        back = [[V3((p.x, p.y, p.z)) for p in rows[-1]], [p + (M.to_3x3() @ V3((0, 5, -1.5))) for p in rows[-1]]]; P.grid(back, [[(p.x / S, p.z / S + .1) for p in l] for l in back], slot)      # the upper edge is not a sheet of paper
    SAVE(P)

# ---- floor
def upright(P, M, n, z0, z1, slot, u0, hang):
    """a face from z1 down to z0; hang = nothing below it: its lower edge is broken rock"""
    m = max(2, round(n / 2.0)); k = max(2, round((z1 - z0) / 2.0)); rows = []; uv = []
    for j in range(k + 1):
        row = []; q = []
        for i in range(m + 1):
            x = n * i / m
            z = z0 + (z1 - z0) * j / k
            # Adjacent faces share a vertical corner, even at the undercut of a hanging slab.
            edge = min(1.0, x / 4, (n - x) / 4)
            depth = (1 - j / k) if hang else 0
            low = (.7 * math.sin((u0 + x) * .21) + .5 * math.sin((u0 + x) * .57 + 1)) * depth
            y = -2.6 * bulge(u0 + x, z, "F") * min(1, (z1 - z) / 4) + 2.5 * depth ** 2
            row.append(M @ V3((x, y * edge, z + low * edge)))
            q.append(((u0 + x) / S, z / S))
        rows.append(row); uv.append(q)
    P.grid(rows, uv, slot)
def floor():
    P = Piece("Dun%d_Floor" % ROOM, ROOM); rng = np.random.default_rng(ROOM); C.OWN = getattr(C, "OWN", {}); ZT = {k: 16.0 * h for k, h in TOP.items()}; T = dict(ZT)
    tong = []
    for e in D["exits"]:
        if e["side"] not in "SE" or e["pad"] or e["stairs"]: continue
        for c in e["cells"]:
            for s in range(1, int(TONGUE // 16) + 1): q = (c[0], c[1] + s) if e["side"] == "S" else (c[0] + s, c[1]); (q not in H) and tong.append((q, float(e["z"])))
    for q, z in tong: T[q] = z
    deep = {k: max([z - T[q] for q in ((k[0] + 1, k[1]), (k[0] - 1, k[1]), (k[0], k[1] + 1), (k[0], k[1] - 1)) if q in T] + [0]) for k, z in T.items()}
    for z in sorted(set(T.values())):
        L = {c for c in T if T[c] == z}; C.sheet(P, [(16 * a, 16 * b, 16 * c, 16 * d) for a, b, c, d in RECTS(L)], z, floor_mat(P), 128.0)
        def f(c, q):
            if q in T: return T[q] if T[q] < z - .5 else None
            if q in POOL and z - POOL[q] < 80: return POOL[q] - 7.0      # the high steps of 583 hang before the wall as drawn
            if q in BARE: return None if H[q] * 16 > z else z - RIM
            return z - max(RIM, deep[c] + (3.0 if deep[c] else 0))
        for o, a, n, zb in EDGES(L, f):
            s = {0: "S", 90: "E", 180: "N", 270: "W"}[round(math.degrees(a)) % 360]; M = Matrix.Translation((o[0], o[1], 0)) @ Rz(a); mid = M @ V3((n / 2, -8, 0)); q = (math.floor(mid.x / 16), math.floor(-mid.y / 16)); hang = q not in T and not (q in POOL and z - POOL[q] < 80)
            upright(P, M, n, zb, z - .2, face_mat(P, s in "EN"), (o[0] - o[1]) % 997, hang)
            # Carry the floor coordinates over the rounded lip, then unwrap down the side.
            start = len(P.v)
            K.lip(P, M @ V3((0, 0, 0)), M @ V3((n, 0, 0)), z, rng, floor_mat(P))
            dx, dy = math.sin(a), -math.cos(a)
            for i in range(start, len(P.v)):
                x, y, height = P.v[i]
                drop = max(0, z - height)
                P.uv[i] = ((x + dx * drop) / S, (y + dy * drop) / S)
    extras(P, rng); SAVE(P)
def star(P, x, y, z):      # the warp plate as drawn: a dark square frame, in it a shining star
    d = plain(P, TAG + "plate", (22, 34, 12), .6, 0, .10, 221); l = plain(P, TAG + "glow", (226, 255, 90), .4, 0, .03, 222, ((200, 255, 70), 1.7)); w = plain(P, TAG + "glow2", (120, 200, 40), .5, 0, .05, 223, ((90, 170, 20), .6))
    P.box(x - 7.6, x + 7.6, y - 7.6, y + 7.6, z - .5, z + 1.1, .5, d, "x", 32); P.box(x - 5.4, x + 5.4, y - 5.4, y + 5.4, z + .9, z + 1.5, .3, w, "x", 32); P.box(x - 4.6, x + 4.6, y - 4.6, y + 4.6, z + 1.2, z + 1.8, .3, d, "x", 32)
    P.face([V3((x + q * math.cos(math.pi / 4 * i), y + q * math.sin(math.pi / 4 * i), z + 1.95)) for i in range(8) for q in ((4.2, 1.5)[i % 2],)], [(0, 0)] * 8, l)
def extras(P, rng):
    for x, y in D["pads"]: star(P, 16 * x + 8, -16 * y - 8, 16.0 * H[(x, y)])
    if ROOM == 576: star(P, 32 * 16 + 8, -21 * 16 - 8, 48.0)
    for l in D["ladders"]:
        if l.get("flag"): continue
        M = Matrix.Translation((l["x"], -l["y"], 0)) @ Rz(math.pi / 2 if l["dir"][0] else 0); TK.iron = lambda P_: plain(P_, TAG + "ladder", (176, 176, 170), .6, .1, .12, 228); (TK.vine if l["vine"] else TK.ladder)(P, M, 0, l["low"], l["top"] + (40 if l["vine"] else 0))
    if POOL:
        z = float(D["pool"][0]); s = own(P, "flow_tunnel", lambda: G.material("flow_tunnel", np.ones((8, 8, 3)) * np.array((20., 90, 110)), .1)); bed = plain(P, TAG + "bed", (6, 22, 22), .9, 0, .1, 224)
        for a, b, c, d in RECTS(set(POOL)):
            for x in range(a, c):
                for y in range(b, d): q = [V3((16 * x, -16 * y - 16, z)), V3((16 * x + 16, -16 * y - 16, z)), V3((16 * x + 16, -16 * y, z)), V3((16 * x, -16 * y, z))]; P.face(q, [(v.x / 64, v.y / 64) for v in q], s)
            q = [V3((16 * a, -16 * d, z - 7)), V3((16 * c, -16 * d, z - 7)), V3((16 * c, -16 * b, z - 7)), V3((16 * a, -16 * b, z - 7))]; P.face(q, [(0, 0)] * 4, bed)
    for i, (x, y, z, w, h, turn) in enumerate(D.get("falls", [])):
        Q = Piece("w", i + 3); Q.names, Q.mats = P.names, P.mats; C.waterfall(Q, float(w), float(h), i + 3, pool=i == 0); M = Matrix.Translation((x, -y, z)) @ Rz(math.radians(turn)); o = len(P.v); P.v += [tuple(M @ V3(v)) for v in Q.v]; P.f += [tuple(k + o for k in f) for f in Q.f]; P.uv += Q.uv; P.s += Q.s
    for a, b, c, d in D.get("planks", []):      # the bridge of 583: green trunks side by side
        s = own(P, TAG + "log", lambda: G.wood(TAG + "log", (98, 112, 34), 4, 431, 256, .85, 1.0)); n = round((c - a) * 16 / 5.4)
        for i in range(n): x = 16 * a + (i + .5) * (c - a) * 16 / n; P.tube([V3((x, -16 * b + 3, 15.6)), V3((x + .3 * math.sin(i), -8 * (b + d), 15.4 + .4 * math.sin(2 * i))), V3((x, -16 * d - 3, 15.6))], 2.45, s, 9, vlen=32)
    for a, b, c, d in D.get("carpet", []):      # 576: green cloth up the steps to the star, rings along both edges
        g = plain(P, TAG + "cloth", (38, 74, 10), .9, 0, .10, 225); e = plain(P, TAG + "seam", (142, 214, 40), .8, 0, .05, 226); w = plain(P, TAG + "ring", (206, 222, 170), .7, 0, .05, 227)
        for x in range(a, c):
            for y in range(b, d):
                z = 16.0 * H[(x, y)] + .45; X, Y = 16 * x, -16 * y; P.box(X + .1, X + 15.9, Y - 15.9, Y - .1, z - .4, z, .15, g, "x", 32)
                if H.get((x, y + 1), 99) < H[(x, y)]: P.box(X + .1, X + 15.9, Y - 16.9, Y - 15.8, 16.0 * H[(x, y + 1)], z, .15, g, "x", 32)
                if (x - a) % 2: continue
                for u0, u1, v0, v1 in ((.6, 15.4, .6, 1.6), (.6, 15.4, 14.4, 15.4), (.6, 1.6, .6, 15.4), (14.4, 15.4, .6, 15.4)): P.box(X + u0, X + u1, Y - v1, Y - v0, z - .1, z + .3, .1, e, "x", 32)
                P.tube([V3((X + 8 + 3.9 * math.cos(q), Y - 8 + 3.9 * math.sin(q), z + .3)) for q in np.linspace(0, 2 * math.pi, 25)[:-1]], .75, w, 6, closed=True)

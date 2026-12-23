"""THE SUN STONE AND THE LANTERN OF THE RYUMA LIGHTHOUSE.   python3 remake/tools/build_asset.py sun_lantern [ONLY=Name WIDE=200]
User 2026-12-23: the Sun Stone sits in the middle of the lighthouse in a glass enclosure and gives the light; while it is stolen the glass is broken and the stone is missing.
Sun_Stone (item $1E, 27 x 27 pixels: 19 wide, 20 high, origin = its foot).  Lantern_Whole / Lantern_Broken = the lamp alone (origin on the floor under it, 141 high, the glass hangs from the roof).
Lantern_Room / Lantern_Room_Broken = the whole top of the tower for the close up rooms 627 / 629 (whole, stone in it) and 628 (broken): origin = middle of the floor (game 408, 408, 16), x east, y north;
measured in recipes/lantern_627: 176 x 176, posts 15, plate 142..151, tip 237.  Broken as drawn: front post snapped (stump + rest under the roof), right post with a bite low down, left one near its top,
kerb broken on the right, rubble.  The drawing of 628 cuts the roof away to show the room; here it is complete.  The three hidden sides are ours."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own
from stonemaps import field_stones, brickwork
from townkit import part, sun_stone, lamp, glow, tile_map, courses
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; objs = []; V3 = Vector; ONLY = os.environ.get("ONLY", "")
MID = Matrix.Translation((0, 0, 25.2))                      # the stone's foot on the lens
def stone_in(P, S=1.25):
    with part(P, MID @ Matrix.Scale(S, 4)): sun_stone(P)
def rough_top(P, x, y, w, z0, h, s, up=1, seed=1):
    """the broken end of a post: a square ring of heights that jump, closed by a hollow cap"""
    r = np.random.default_rng(seed); n = 5; q = [(-w + 2 * w * i / n, -w) for i in range(n)] + [(w, -w + 2 * w * i / n) for i in range(n)] + [(w - 2 * w * i / n, w) for i in range(n)] + [(-w, w - 2 * w * i / n) for i in range(n)]
    H = [z0 + up * h * r.uniform(0.15, 1.0) for _ in q]; A = [V3((x + a, y + b, z0)) for a, b in q]; B = [V3((x + a * 0.985, y + b * 0.985, z)) for (a, b), z in zip(q, H)]; C = [V3((x + a * 0.5, y + b * 0.5, z0 + up * h * r.uniform(0.2, 0.55))) for a, b in q]; t = V3((x, y, z0 + up * h * 0.35))
    A, B, C = [k + k[:1] for k in (A, B, C)]; u = [(4 * i / len(q) * w / 8) for i in range(len(A))]; rows = [A, B, C, [t] * len(A)]; uv = [[(k, p.z / 32) for k, p in zip(u, R)] for R in rows]; P.grid(rows, uv, s, up < 0)
def bitten(P, x, y, sx, sy, z0, z1, a, b, s, dk, seed):
    """shaft of a post from z0 to z1 whose edge towards the room is broken out between a and b, with rough fracture faces"""
    r = np.random.default_rng(seed); w = 7.5; c = 6.2; P.box(x - w, x + w, y - w, y + w, z0, a, 1.0, s, "z", 32); P.box(x - w, x + w, y - w, y + w, b, z1, 1.0, s, "z", 32)
    P.box(*sorted((x + sx * w, x - sx * (w - c))), y - w, y + w, a - 1, b + 1, 0.06, s, "z", 32); P.box(x - w, x + w, *sorted((y + sy * w, y - sy * (w - c))), a - 1, b + 1, 0.06, s, "z", 32)
    for k in range(16):
        t = k / 15; u = r.uniform(0, 1); e = 1.2 + 4.6 * abs(2 * t - 1) ** 3; q = (x - sx * (w - c + e * u * 0.8), y - sy * (w - c + e * (1 - u) * 0.8), a + (b - a) * t); P.blob(q, r.uniform(1.5, 2.5), dk if k % 3 == 1 else s, (1, 1, 1.2), 7, 5, 0.3)
def room(P, broken):
    s = plain(P, "lt_stone", (150, 152, 150), 0.92, 0, 0.14, 81, size=16); lg = plain(P, "lt_edge", (204, 206, 202), 0.9, 0, 0.10, 82, size=16); dk = plain(P, "lt_dark", (72, 74, 72), 0.95, 0, 0.16, 83, size=8)
    def flags():        # dark green grey slabs in courses, the border line of light stones round the lamp
        p = Paint(64, 64, (58, 74, 62), 12, 0.13, 84); r = np.random.default_rng(3); j = (p.y / 8).astype(int); xs = (p.x + (j % 2) * 8) % 64; i = (xs / 16).astype(int); T = r.uniform(0.75, 1.28, (8, 4))[j % 8, i]; p.c *= T[..., None]; u = np.minimum(xs % 16, 16 - xs % 16); v = np.minimum(p.y % 8, 8 - p.y % 8); d = np.minimum(u, v)
        p.fill(d - 0.35, (20, 28, 24), 0.22); p.fill(np.maximum(np.abs(p.y % 8 - 7.1) - 0.22, -(u - 0.8)), (132, 146, 132), 0.25, 0.55); p.H = np.clip(d / 1.1, 0, 1); return material("lt_flags", p.c, 0.8, normal=p.H * 3.0)
    f = own(P, "lt_flags", flags); W = 88.0
    free = lambda x, y: not (-76 < x < 2 and -78 < y < -36)
    # floor with the hatch (game x 368..404, y 449..479 = here x -40..-4, y -71..-41), stairs going down in it
    hx0, hx1, hy0, hy1 = -40, -4, -71, -41
    for x0, x1, y0, y1 in ((-W + 9, hx0, -W + 9, W - 9), (hx1, W - 9, -W + 9, W - 9), (hx0, hx1, -W + 9, hy0), (hx0, hx1, hy1, W - 9)): P.face([V3(q) for q in ((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0))], [(q[0] / 64, q[1] / 64) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], f)
    P.box(hx0 - 0.2, hx1 + 0.2, hy0 - 1.2, hy0, -46, 0.0, 0.1, dk); P.box(hx0 - 0.2, hx1 + 0.2, hy1, hy1 + 1.2, -46, 0, 0.1, dk); P.box(hx0 - 1.2, hx0, hy0, hy1, -46, 0, 0.1, dk); P.box(hx1, hx1 + 1.2, hy0, hy1, -46, 0, 0.1, dk); P.box(hx0, hx1, hy0, hy1, -47, -46, 0.1, dk)
    for k in range(4): P.board(hx0 - 31 + 7.8 * k + 0.1, hx0 - 31 + 7.8 * (k + 1) - 0.1, hy0, hy1, 0.0, 1.5, "log", "y", 0.4)         # the wooden landing
    for k in range(6):
        z = -7.0 * (k + 1); x = hx0 + 6.0 * k; P.board(x, x + 6.6, hy0 + 0.6, hy1 - 0.6, z - 1.4, z, "tan" if k % 2 else "log", "y", 0.35); P.board(x + 0.2, x + 1.0, hy0 + 0.8, hy1 - 0.8, z - 7.0, z - 1.2, "dark", "y", 0.1)
    P.box(hx0 + 1, hx1 + 2.6, hy1, hy1 + 3.0, 0, 3.4, 0.7, s, "x", 32); P.box(hx1, hx1 + 3.0, hy0, hy1, 0, 3.4, 0.7, s, "y", 32); P.box(hx0 + 1, hx1 + 2.6, hy0 - 3, hy0, 0, 3.4, 0.7, s, "x", 32)
    q = 52                                                                            # border line: laid light stones
    for t in range(4):
        with part(P, Matrix.Rotation(tau * t / 4, 4, "Z")):
            for k in range(8):
                a = -q + 2 * q * k / 8
                if t == 0 and a < hx1 + 4: continue                            # the way up from below stays open (user 2026-12-23)
                if t == 3 and a + 2 * q / 8 > -hy1 - 6: continue               # and the landing
                if not (t in (0, 3) and k in (1, 5) and broken): P.box(a + 0.4, a + 2 * q / 8 - 0.4, -q - 1.6, -q + 1.6, -0.6, 0.55, 0.35, lg, "x", 32)
    # kerb, parapet and tower under it
    gap = (6, 26)                                                                     # broken piece of the kerb on the east side
    for t in range(4):
        with part(P, Matrix.Rotation(tau * t / 4, 4, "Z")):
            runs = [(-W, W)] if not (broken and t == 1) else [(-W, gap[0]), (gap[1], W)]
            for a, b in runs: P.box(a, b - (10 if b == W else 0), -W, -W + 10, -4, 8, 0.8, s, "x", 32); P.box(a + 0.2, b - (10.2 if b == W else 0.2), -W + 2.6, -W + 7.4, 7.6, 9.0, 0.5, lg, "x", 32)
            if broken and t == 1:
                P.box(gap[0] - 1, gap[1] + 1, -W + 0.4, -W + 9.6, -4, 1.6, 0.6, dk, "x", 32); r = np.random.default_rng(12)
                for k in range(10): P.blob((r.uniform(gap[0] - 1, gap[1] + 1), -W + r.uniform(2, 13), 1.6), r.uniform(1.4, 3.2), s, (1, 1, 0.8), 8, 5, 0.22)
    tw = own(P, "lt_tower", lambda: field_stones("lt_tower", (138, 138, 128), (52, 56, 50), 4.6, 85)); [P.box(*b, -62, -3.8, 1.0, s, "x", 32) for b in ((-W, W, -W, -W + 9), (-W, W, W - 9, W), (-W, -W + 9, -W + 8, W - 8), (W - 9, W, -W + 8, W - 8))];      # hollow: the stairs go down in it
    P.box(-W - 0.8, W + 0.8, -W - 0.8, W + 0.8, -64, -60, 0.9, lg, "x", 32); P.box(-W + 9, W - 9, -W + 9, W - 9, -112, -62, 0.8, tw, "z", 32)
    # posts with arches, plate, roof
    c = W - 7.5; ZP = 142.0; J = 100.0
    def post(sx, sy, kind):
        x, y = sx * c, sy * c; P.box(x - 8.5, x + 8.5, y - 8.5, y + 8.5, 6, 14, 1.0, lg, "x", 32)
        if kind == "snapped":
            P.box(x - 7.5, x + 7.5, y - 7.5, y + 7.5, 13, 30, 0.6, s, "z", 32); rough_top(P, x, y, 7.45, 29.5, 13, s, 1, 21); P.box(x - 7.5, x + 7.5, y - 7.5, y + 7.5, 112, ZP, 0.6, s, "z", 32); rough_top(P, x, y, 7.45, 112.5, 14, s, -1, 22)
        else:
            bitten(P, x, y, sx, sy, 13, J, *{"low": (22, 44), "high": (74, 94)}[kind], s, dk, 5) if kind else P.box(x - 7.5, x + 7.5, y - 7.5, y + 7.5, 13, J, 1.0, s, "z", 32); P.box(x - 7.9, x + 7.9, y - 7.9, y + 7.9, J - 0.4, J + 0.9, 0.4, lg, "x", 32); P.box(x - 7.5, x + 7.5, y - 7.5, y + 7.5, J + 0.6, ZP, 1.0, s, "z", 32)
        for dx, dy in ((-sx, 0), (0, -sy)):                                          # quarter arch under the plate
            n = 9; pr = [(0.0, ZP - 22)] + [(15 * (1 - math.cos(math.pi / 2 * i / n)), ZP - 22 + 22 * math.sin(math.pi / 2 * i / n)) for i in range(1, n + 1)]; o = V3((x + dx * 7.3, y + dy * 7.3, 0)); d = V3((dx, dy, 0)); w = V3((-dy, dx, 0)) * 6.0
            F = [o + d * a + V3((0, 0, z)) for a, z in pr]; k0 = o + V3((0, 0, ZP))
            for sg in (-1, 1):
                fan = [k0 + w * sg] + [p + w * sg for p in F]
                for a, b in zip(fan[1:], fan[2:]): T = [fan[0], a, b] if sg < 0 else [fan[0], b, a]; P.face(T, [((v.x + v.y) / 32, v.z / 32) for v in T], s)
            P.grid([[p - w for p in F], [p + w for p in F]], [[(0, v.z / 32) for v in F], [(.4, v.z / 32) for v in F]], s, True)
    # in the picture: front post = south east (+x, -y), right one = north east, left one = south west
    for sx, sy, kind in ((1, -1, "snapped"), (1, 1, "low"), (-1, -1, "high"), (-1, 1, "")): post(sx, sy, kind if broken else "")
    P.box(-W, W, -W, W, ZP - 0.4, ZP + 9, 0.8, s, "x", 32); P.box(-W - 1, W + 1, -W - 1, W + 1, ZP + 5.6, ZP + 9.2, 0.8, lg, "x", 32)
    courses(P, [(-W - 1.6, -W - 1.6, W + 1.6, W + 1.6)], ZP + 9, ZP + 95, (W + 1.6), own(P, "lt_tiles", lambda: tile_map("lt_tiles", (122, 130, 124), (34, 44, 38), 86)), 21, cap=lg)
    if broken:
        r = np.random.default_rng(31)
        for k in range(20):
            a = r.uniform(0, tau); d = r.uniform(44, 74)
            if free(d * math.cos(a), d * math.sin(a) + 4): P.blob((d * math.cos(a), d * math.sin(a) + 4, 0.8), r.uniform(1.2, 3.4), s if k % 3 else dk, (1, 1, 0.85), 8, 6, 0.2)
        for x, y, z, w in ((63, -58, 2.6, 0.5), (52, -70, 2.2, 1.3)):                 # two lumps of the front post
            with part(P, Matrix.Translation((x, y, z)) @ Matrix.Rotation(w, 4, "Z") @ Matrix.Rotation(0.35, 4, "X")): P.box(-5, 5, -3.6, 3.6, -3.4, 3.4, 0.9, s, "x", 32)
    lamp(P, broken, free=free)
    if not broken: stone_in(P); glow(P)
def stone(): P = Piece("Sun_Stone", 9); sun_stone(P); return P, [("Sun", (0, 0, 10), 6.0)]
def whole(): P = Piece("Lantern_Whole", 9); lamp(P); stone_in(P); glow(P); return P, [("Sun", (0, 0, 40), 40.0)]
def rest(): P = Piece("Lantern_Broken", 9); lamp(P, True); return P, []
def r_whole(): P = Piece("Lantern_Room", 9); room(P, False); return P, [("Sun", (0, 0, 46), 40.0)]
def r_broken(): P = Piece("Lantern_Room_Broken", 9); room(P, True); return P, []
L = {"Sun_Stone": stone, "Lantern_Whole": whole, "Lantern_Broken": rest, "Lantern_Room": r_whole, "Lantern_Room_Broken": r_broken}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P, m = f(); o = P.build(38); G.export(o, P.name, m); objs.append(o); o.data.transform(Matrix.Translation((0, 0, -min(v.co.z for v in o.data.vertices))))      # only the preview: everything stands on the floor
if objs: G.group_sheet(objs, "licht" if not ONLY else "probe", float(os.environ.get("WIDE", "900")), (1900, 1000), ((0, 22),) if not os.environ.get("TURN") else ((0, 22), (int(os.environ["TURN"]), 12)), samples=24, gap=16)

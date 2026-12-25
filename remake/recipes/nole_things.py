"""THINGS OF KING NOLE'S CAVE (start of the game, 2026-12-24).   python3 remake/tools/build_asset.py nole_things   (ONLY=Name)
Raft   sprite type 53 (rooms 163 .. 169, 498, 426): four thick logs side by side, lashed with three turns of grey rope near both ends to two cross bars BELOW; 32 x 32 on the map, 8 high.  Logs run along y (north south = the way the raft goes
       first); origin = middle, z 0 = its lowest point."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain, own
from mathutils import Vector as V3
G.start(); G.SMALL = True; ONLY = os.environ.get("ONLY", ""); objs = []
def bark_mat(P):
    def make():
        S = 32; px = 16; q = (np.arange(S * px) + .5) / px; X, Y = np.meshgrid(q, q); from groundkit import tilenoise; t = tilenoise(X, Y, S); u = X + .9 * t(8, 1) + .3 * t(2, 2); rib = np.abs(((u / 1.6) % 1) - .5) * 2; crack = np.clip(1 - rib / .22, 0, 1) * np.clip(.6 + t(4, 3), 0, 1)
        c = np.array((158., 100, 46)) * (1 + .14 * t(4, 4) + .10 * t(1, 5) + .16 * (rib - .5))[..., None]; k = np.clip(t(8, 6) * 1.3 - .2, 0, 1)[..., None] * .5; c = c * (1 - k) + np.array((198., 138, 70)) * k; c = c * (1 - .62 * crack)[..., None]; return G.material("raft_bark", c, .82, normal=(rib * .8 - crack * 1.4 + .3 * t(1, 5)) * 1.6)
    return own(P, "raft_bark", make)
def ends_mat(P):
    def make():
        n = 256; y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1; r = np.hypot(x, y) + .03 * np.sin(3 * np.arctan2(y, x)); c = np.array((206., 160, 100)) * (.86 + .14 * np.sin(r * 34))[..., None]; c = c * (1 - .4 * np.clip((r - .82) / .12, 0, 1))[..., None]; return G.material("raft_end", c, .85, normal=np.sin(r * 34) * .5)
    return own(P, "raft_end", make)
def beam(P, a, b, r, seed, seg=18, n=10):            # a log that is a real trunk: bent, thicker in places, sawn askew
    g = np.random.default_rng(seed); a, b = V3(a), V3(b); d = (b - a).normalized(); w = V3((0, 0, 1)); u = d.cross(w).normalized(); L = (b - a).length; K = g.uniform(0, 6.28, 5); rows = []; uv = []; s, e = bark_mat(P), ends_mat(P)
    for i in range(n + 1):
        t = i / n; c = a + d * (L * t) + u * (.35 * math.sin(3 * t + K[0])) + w * (.22 * math.sin(4 * t + K[1])); R = r * (1 + .05 * math.sin(7 * t + K[2])) * (.94 if i in (0, n) else 1); row = []; q = []
        for j in range(seg + 1): p = tau * (j % seg) / seg; k = R * (1 + .035 * math.sin(3 * p + K[3] + 2 * t) + .02 * math.sin(7 * p + K[4])); row.append(c + u * (k * math.cos(p)) + w * (k * math.sin(p)) + d * ((.35 * math.cos(p + K[0])) if i in (0, n) else 0)); q.append((j / seg * .8, t * L / 32 + seed * .17))
        rows.append(row); uv.append(q)
    P.grid([r[::-1] for r in rows], [q[::-1] for q in uv], s)      # faces outwards (before they looked inwards: from above one saw through the logs, user 2026-12-25)
    for row, back in ((rows[0], True), (rows[-1], False)):
        c = sum(row[:seg], V3((0, 0, 0))) / seg
        for j in range(seg): tri = [row[j], row[j + 1], c]; m = [(.5 + .47 * math.cos(tau * k / seg), .5 + .47 * math.sin(tau * k / seg)) for k in (j, j + 1)] + [(.5, .5)]; P.face(tri[::-1] if not back else tri, m[::-1] if not back else m, e)
def raft():
    P = Piece("Raft", 53); X = (-12.1, -4.1, 4.0, 12.0); rope = plain(P, "raft_rope", (176, 170, 156), .95, .0, .14, 7); L = ((-16.2, 15.6), (-15.6, 16.3), (-16.4, 15.9), (-15.3, 16.1))
    for k, x in enumerate(X): beam(P, (x, L[k][0], 4.0), (x, L[k][1], 4.0), 4.05, 20 + k)
    for s in (-1, 1):                                        # the cross bars lie UNDER the logs (user 2026-12-24: 'unten zusammengebunden und nicht oben'); above only the turns of rope show
        y = 10.6 * s; beam(P, (-15.4, y, -1.2), (15.4, y - .3 * s, -1.2), 1.6, 30 + s, 12, 8)
        for i, x in enumerate(X):
            for t in (-1, 0, 1):
                ring = [V3((x + (4.32 if math.sin(a) > -.2 else 3.6) * math.cos(a), y + 1.05 * t + .25 * math.sin(a + i), 4.0 + (4.38 if math.sin(a) > 0 else 7.0) * math.sin(a))) for a in np.linspace(0, tau, 25)[:-1]]; P.tube(ring, .50, rope, 7, vlen=4, closed=True)
        P.tube([V3((X[1] + 1.5, y + 1.2, 8.7)), V3((X[1] + 2.6, y - 1.6 * s, 8.5)), V3((X[1] + 3.0, y - 3.8 * s, 8.0)), V3((X[1] + 4.0, y - 5.0 * s, 7.4))], .42, rope, 7, vlen=4); P.blob((X[1] + 1.2, y + .4, 8.75), .95, rope, (1.2, 1.1, .75), 12, 8)
    return P
def altar():
    """grey altar on the ledge before the cave (148): back wall with a red sign, two steps, a blue and an orange plate that glow; origin = its middle, x to the open side"""
    from stonemaps import brickwork; from crags import cells2; from groundkit import tilenoise
    P = Piece("Altar", 148); b = P.custom(brickwork("altar_brick", (126, 130, 128), (62, 66, 62), 8.0, 4.0, 5, moss=(92, 108, 66)))
    def top():
        q = (np.arange(512) + .5) / 8; X, Y = np.meshgrid(q, q); t = tilenoise(X, Y, 64); u, v = X % 8, Y % 8; i, j = (X // 8).astype(int), (Y // 8).astype(int); T = np.random.default_rng(3).uniform(.80, 1.14, (8, 8))[j % 8, i % 8]; d = np.minimum(np.minimum(u, 8 - u), np.minimum(v, 8 - v)); e = np.clip(d / .55, 0, 1)
        c = np.array((142., 146, 146)) * (T * (1 + .07 * t(4, 1) + .05 * t(1, 2)))[..., None]; c = c * (.45 + .55 * e)[..., None]; m = np.clip(t(12, 3) + .5 * t(3, 4) + .5 * (1 - e) - .45, 0, 1)[..., None] * .8; return G.material("altar_top", c * (1 - m) + np.array((90., 108, 62)) * m, .9, normal=(e * 1.5 + .3 * t(1, 2)) * 1.3)
    tp = own(P, "altar_top", top)
    def block(x0, x1, y0, y1, z0, z1):
        P.box(x0, x1, y0, y1, z0, z1, .7, b, "z", 32); r = .8; P.box(x0 - r, x1 + r, y0 - r, y1 + r, z1 - 2.4, z1 + .02, .6, b, "x", 32); P.face([V3(q) for q in ((x0 - .3, y0 - .3, z1 + .05), (x1 + .3, y0 - .3, z1 + .05), (x1 + .3, y1 + .3, z1 + .05), (x0 - .3, y1 + .3, z1 + .05))], [(a / 64, c / 64) for a, c in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], tp)
    block(-40, -24, -40, 40, -2, 80); block(-24, 24, -40, 40, -2, 32); block(24, 40, -40, 40, -2, 16)
    def plate(x, z, col, name):
        g = plain(P, name, col, .3, 0, .05, 9, (col, .9)); w = plain(P, name + "_core", (255, 244, 224), .3, 0, .02, 10, ((255, 244, 224), .9)); k = plain(P, "altar_frame", (74, 78, 84), .7, 0, .1, 11)
        P.box(x - 8.4, x + 8.4, -8.4, 8.4, z - .6, z + .35, .3, k, "x", 32); star = [V3((x + r * math.cos(a), r * math.sin(a), z + .5)) for a, r in [(math.pi / 4 * i, 6.6 if i % 2 == 0 else 3.5) for i in range(8)]]; P.face(star, [(0, 0)] * 8, g); P.lathe((x, 0, z + .5), [(.02, .55), (1.6, .45), (2.3, 0)], w, 20)
        for q in range(4): a = math.pi / 2 * q + math.pi / 4; P.blob((x + 6.6 * math.cos(a), 6.6 * math.sin(a), z + .5), .75, g, (1, 1, .5), 10, 5)
    plate(0, 32, (52, 150, 255), "altar_blue"); plate(32, 16, (255, 120, 26), "altar_orange")
    red = plain(P, "altar_sign", (214, 44, 24), .35, 0, .06, 12, ((190, 30, 12), .5))          # the sign: two horns that curl inwards over a pointed drop
    for s in (-1, 1): P.tube([V3((-23.4, s * y, z)) for y, z in ((1.6, 56), (4.4, 58.6), (7.8, 60.6), (9.8, 64), (8.8, 67.6), (5.8, 68.4), (4.2, 66), (5.6, 64))], [1.5, 1.9, 1.9, 1.7, 1.5, 1.3, 1.1, .9], red, 10)
    for y, z, r in ((0, 54.5, 3.0), (0, 50.5, 2.3), (0, 47, 1.4)): P.blob((-23.4, y, z), r, red, (.6, 1.15, 1.2), 14, 9)
    for s in (-1, 1): P.blob((-23.4, s * 3.4, 52), 1.5, red, (.6, 1.1, 1.3), 10, 7)
    return P
L_ = {"Raft": raft, "Altar": altar}
for n, f in L_.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(50); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "dinge" if len(objs) > 1 else objs[0].name.lower(), 62 if len(objs) == 1 and ONLY == "Raft" else 190, (1500, 900), ((float(os.environ.get('TURN', '20')), 32),), samples=24, gap=6, floor=(.03, .16, .18))

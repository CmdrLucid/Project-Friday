"""THE WELL OF DESTEL, its own things (2026-12-26).   python3 remake/tools/build_asset.py brunnen_things [ONLY=Healing_Boots WIDE=60]
Healing_Boots (item 7, Quake's treasure): cut like the boots on Nigel's own model, colours of the item picture read with the palette of the menu (InvItemPal $007896): steel, violet inside, green toe caps (glossy; the white cross of the drawing is light, no part).
Mind_Repair (item 21): a bottle whose four sides swing out to the foot, white edges, panes violet and grey green in turn, dark collar, glossy violet ball (its light spot is no part).   Origin = middle of the foot on the ground, front = -y."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain
from mathutils import Vector as V3, Matrix
G.start(); G.SMALL = True; objs = []; ONLY = os.environ.get("ONLY", "")
def lerp(T, u):
    i = min(int(u * (len(T) - 1)), len(T) - 2); f = u * (len(T) - 1) - i; f = f * f * (3 - 2 * f) if len(T) < 3 else f; return [a + (b - a) * f for a, b in zip(T[i], T[i + 1])]
BLUE = dict(steel=(98, 98, 232), light=(146, 146, 250), shade=(60, 56, 178), green=(108, 108, 246), deep=(40, 18, 92), lace=(206, 206, 238))      # Fireproof_Boots (item 5, cave of Massan, room 807): blue all over, violet inside and below
def boot(P, x, y, turn, mir, tone=None):
    q_ = "fire_" if tone else "boot_"; tone = tone or {}
    """cut like the boots Nigel wears in 3D (user 2026-12-26: 'wie die Stiefel, die Nigel in 3D anhat'): high shaft with a turned down cuff, laces over a tongue, strap with a steel plate, round toe cap, welt and sole; colours of the item"""
    # no grain on round things: the picture of the grain does not close round a ball and showed as a seam (user 2026-12-26)
    st = plain(P, q_ + "steel", tone.get("steel", (142, 154, 158)), .42, .25, 0, 301); lt = plain(P, q_ + "light", tone.get("light", (206, 212, 214)), .36, .3, 0, 302); tl = plain(P, q_ + "shade", tone.get("shade", (84, 118, 120)), .5, .2, 0, 303); vi = plain(P, q_ + "violet", tone.get("violet", (62, 30, 104)), .7, 0, 0, 304)
    gr = plain(P, q_ + "green", tone.get("green", (44, 176, 22)), .24, 0, 0, 305); dg = plain(P, q_ + "deep", tone.get("deep", (10, 78, 42)), .5, 0, 0, 306); lc = plain(P, q_ + "lace", tone.get("lace", (228, 230, 224)), .7, 0, 0, 307); M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, "Z"); n = 32; at = lambda *q: M @ V3(q)
    # one skin from the top of the shaft round the ankle to the toe: middle y, z, half width, half depth, lean (the front of a section turns to the instep, its back to the sole)
    S = [(.3, 16.2, 3.35, 3.55, 0), (.3, 13.0, 3.15, 3.35, 0), (.3, 10.0, 3.0, 3.25, 0), (.25, 7.4, 2.95, 3.3, 5), (-.3, 5.4, 3.05, 3.7, 26), (-1.7, 4.0, 3.2, 3.5, 54), (-3.7, 3.1, 3.35, 2.75, 76), (-6.0, 2.75, 3.55, 2.35, 88)]
    def sect(u): return lerp(S, min(1, max(0, u)))
    def skin(u, t, k=0.0):                                     # point of the skin, t = angle from the front (0 = instep), k = so far outside it
        cy, cz, w, d, a = sect(u); a = math.radians(a); q = -math.cos(t) * (d + k); return at(math.sin(t) * (w + k), cy + q * math.cos(a), max(cz - q * math.sin(a), 1.0))
    P.grid([[skin(k / 34, tau * i / n) for i in range(n + 1)] for k in range(35)], [[(i / n, k / 34) for i in range(n + 1)] for k in range(35)], st)
    P.blob(at(0, .55, 3.5), 1.0, st, (3.15, 3.4, 2.7), 24, 14)
    def lathe(prof, s): P.grid([[at(math.sin(tau * i / n) * r, .3 - math.cos(tau * i / n) * (r + .2), z) for i in range(n + 1)] for r, z in prof], [[(i / n, j / len(prof)) for i in range(n + 1)] for j in range(len(prof))], s)
    lathe([(3.3, 13.2), (3.95, 13.25), (4.12, 13.7), (4.15, 15.6), (4.3, 16.9), (4.15, 17.45), (3.8, 17.6), (3.45, 17.3)], lt); lathe([(3.45, 17.3), (3.25, 16.0), (3.1, 14.0), (.05, 13.6)], vi)      # turned down cuff, violet lining
    P.blob(at(0, 3.45, 4.2), 1.0, gr, (2.0, .95, 2.7), 18, 12)                               # green heel cap
    # tongue, facings and laces
    def band(u0, u1, t0, t1, k, s, m=16, j=5): P.grid([[skin(u0 + (u1 - u0) * r / m, t0(r / m) + (t1(r / m) - t0(r / m)) * c / j, k) for c in range(j + 1)] for r in range(m + 1)], [[(c / j, r / m) for c in range(j + 1)] for r in range(m + 1)], s)
    U0, U1 = .16, .70; band(U0, U1, lambda v: -.30, lambda v: .30, .10, vi)
    for q in (-1, 1): band(U0, U1, lambda v: q * .27, lambda v: q * .62, .22, tl) if q > 0 else band(U0, U1, lambda v: -.62, lambda v: -.27, .22, tl)
    ey = [U0 + .035 + (U1 - U0 - .07) * i / 5 for i in range(6)]
    for i, u in enumerate(ey):
        for q in (-1, 1):
            P.blob(skin(u, q * .40, .30), .42, lt, (1, 1, 1), 12, 8)
            if i < 5: P.tube([skin(u + (ey[i + 1] - u) * v, q * .40 * (1 - 2 * v), .42 + .22 * math.sin(math.pi * v)) for v in np.linspace(0, 1, 7)], .24, lc, 8)
    # strap over the instep with its plate
    band(.73, .82, lambda v: -1.75, lambda v: 1.75, .30, dg, 3, 24); band(.725, .825, lambda v: -.48, lambda v: .48, .52, lt, 4, 10)
    for q in (-1, 1): P.blob(skin(.775, q * .38, .60), .26, tl, (1, 1, 1), 10, 6)
    # toe cap, welt, sole
    P.blob(at(0, -7.0, 2.95), 1.0, gr, (3.95, 3.75, 2.75), 30, 18)
    def foot(g, z): return [at(math.copysign(abs(math.sin(t)) ** .85, math.sin(t)) * (3.5 + .28 * math.cos(t) + g - .30 * math.exp(-((math.cos(t) + .05) / .3) ** 2)), -3.35 - math.cos(t) * (7.25 + g) , z) for t in np.linspace(0, tau, 49)]
    R = [foot(-.5, 0), foot(.1, .12), foot(.25, .5), foot(.2, 1.05), foot(.0, 1.15)]; P.grid(R, [[(i / 12, j / 5) for i in range(49)] for j in range(5)], dg); P.tube(foot(.1, 1.3)[:-1] + [foot(.1, 1.3)[0]], .34, lt, 8); C_ = at(0, -3.35, 0); [P.face([C_, R[0][i + 1], R[0][i]], [(0, 0)] * 3, dg) for i in range(48)]; top = foot(-.1, 1.2); [P.face([at(0, -3.35, 1.25), top[i], top[i + 1]], [(0, 0)] * 3, dg) for i in range(48)]
def boots():
    P = Piece("Healing_Boots", 7); boot(P, -4.9, 3.6, math.radians(-12), -1); boot(P, 4.7, 2.2, math.radians(8), 1); return P
def fire():
    P = Piece("Fireproof_Boots", 5); boot(P, -4.9, 3.6, math.radians(-12), -1, BLUE); boot(P, 4.7, 2.2, math.radians(8), 1, BLUE); return P
def mind():
    """the sides fall in a swing like a skirt: steep at the neck, running out flat at the foot (user 2026-12-26: 'nicht so eckig, schwuppelige, abfallende Seiten'); one soft corner looks to the front, as drawn"""
    P = Piece("Mind_Repair", 21); vi = plain(P, "mind_violet", (62, 22, 110), .16, 0, 0, 311); tl = plain(P, "mind_steel", (92, 136, 136), .18, .1, 0, 312); wh = plain(P, "mind_edge", (226, 228, 228), .34, .25, 0, 313); dk = plain(P, "mind_dark", (40, 40, 48), .45, .2, 0, 314)
    prof = [(2.1 + 7.4 * (1 - v) ** 2.3, 1.5 + 9.0 * v) for v in np.linspace(0, 1, 19)]; prof = [(8.3, .05), (9.2, .35), (9.6, .9)] + prof
    def pt(t, r, z, k=0.0):                                  # section: a square with soft corners towards the four sides, its edges hang in a little; round at the neck
        e = 1.32 + .68 * min(1, max(0, (z - 1.5) / 9.0)) ** 2; c, q = abs(math.cos(t)), abs(math.sin(t)); f = (c ** e + q ** e) ** (-1 / e); return V3((math.sin(t) * (r * f + k), -math.cos(t) * (r * f + k), z))
    for i in range(4):
        T = np.linspace(i * math.pi / 2, (i + 1) * math.pi / 2, 17); P.grid([[pt(t, r, z) for t in T] for r, z in prof], [[(j / 16, k / len(prof)) for j in range(17)] for k in range(len(prof))], (tl, vi)[i % 2])
        P.tube([pt(i * math.pi / 2, r, z, .02) for r, z in prof[2:]], .42, wh, 12)
    P.tube([pt(t, 9.55, .95, .02) for t in np.linspace(0, tau, 65)], .5, wh, 12)              # bright edge round the foot
    P.rings([((0, 0, z), r, None) for r, z in ((.05, 10.0), (2.5, 10.0), (2.75, 10.5), (2.45, 11.1), (1.8, 11.4), (1.7, 12.2), (.05, 12.2))], dk, 32)
    P.blob((0, 0, 15.3), 3.8, vi, (1, 1, .94), 32, 22); c = math.cos(math.pi / 4); P.v = [((v[0] - v[1]) * c, (v[0] + v[1]) * c, v[2]) for v in P.v]; return P      # a corner to the viewer
L = dict(Mind_Repair=mind)      # the boots: worn_boots.py since 2026-12-27 (boots(), fire() = the first form)
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(38); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "brunnen" if not ONLY else "probe", float(os.environ.get("WIDE", "62")), (1400, 800), ((0, 30),), samples=16, gap=6, rows=1)

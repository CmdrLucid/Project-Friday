"""ITEMS LYING IN MASSAN (sprite graphic $23, item icons): church 597 = the four books (awakening $11, detox $21, anti-curse $22, record $23), inn counter 598 = hotel register $25 + island map $26,
shop 596 = EkeEke $00 (two) + Life Stock $3E.   python3 remake/tools/build_asset.py massan_items
Books read on the sprites: cover 13 wide, 18 high, 8 thick, cover towards the viewer's left (south), pages open to the east and on top, the spine hidden in the west."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from gameprop import Prop, Paint, material
from mathutils import Vector, Matrix
G.start(); tau = math.tau; objs = []

# ---------- books ----------
W, H, T = 13.0, 18.0, 8.0
def pages():
    n = 256; v, u = np.mgrid[0:n, 0:n] / n; r = np.random.default_rng(3); L = np.repeat(r.uniform(-1, 1, 64), 4); s = 0.92 + 0.07 * L[None, :] + 0.03 * np.sin(tau * 21 * u) + r.normal(0, 0.012, u.shape)
    return s[..., None] * np.array([232., 220., 192.])
def book(name, base, art, metal=(196, 150, 60)):
    p = Paint(W, H, base, 28, 0.06, len(name)); dark = [c * 0.55 for c in base]
    p.fill(-p.rect(0.45, 0.45, W - 0.45, H - 0.45, 0.6), dark, 0.25, 0.55)                     # worn edge
    p.fill(np.abs(p.rect(0.95, 0.95, W - 0.95, H - 0.95, 0.5)) - 0.09, metal, 0.05, 0.9)      # fine frame
    art(p); mats = [G.material(name + "_cover", p.c, 0.6), G.material(name + "_leather", Paint(8, 8, [c * 0.92 for c in base], 32, 0.07, 5).c, 0.65), PAGES]
    P = Prop(name, mats); b = 0.85; x0, x1 = -W / 2, W / 2; y0, y1 = -T / 2, T / 2
    P.box(x0, x1, y0, y0 + b, 0, H, 0.28, 1, "z", 8, special={"-y": 0}); P.box(x0, x1, y1 - b, y1, 0, H, 0.28, 1, "z", 8, (0.3, 0.1))          # boards
    P.box(x0 + 0.3, x1 - 0.55, y0 + b - 0.05, y1 - b + 0.05, 0.5, H - 0.5, 0.12, 2, "z", 7)                                                   # page block, set back
    rows = []; uvs = []                                                                                                                         # rounded spine with four raised bands
    zs = sorted([0.0, 0.25] + [z + d for z in (3.0, 7.0, 11.0, 15.0) for d in (-0.55, -0.3, 0.3, 0.55)] + [H - 0.25, H])
    for z in zs:
        k = 0.0 if any(abs(z - q) > 0.5 for q in (3, 7, 11, 15)) and not any(abs(z - q) < 0.4 for q in (3, 7, 11, 15)) else 0.32
        if z in (0.0, H): k = -0.2
        row = []; uv = []
        for j in range(13):
            a = math.pi / 2 + math.pi * j / 12; row.append((x0 + 0.35 + (1.35 + k) * math.cos(a), (y1 - 0.02 + k * 0.4) * math.sin(a), z)); uv.append((j / 13, z / 12))
        rows.append(row); uvs.append(uv)
    P.grid(rows, uvs, 1); P.face(rows[0][::-1], uvs[0][::-1], 1); P.face(rows[-1], uvs[-1], 1)
    o = P.build(38); G.export(o, name); objs.append(o)
PAGES = material("Book_pages", pages(), 0.9)
C = (W / 2, 7.0)
def awakening(p):
    gold = (246, 196, 40); ink = (66, 26, 4); p.glyphs(2.2, 11.3, 13.4, 2.2, ink, 0.42, 4); p.fill(p.disc(*C, 4.7), (150, 74, 4), 0.1, 0.6)
    p.fill(p.ring(*C, 4.6, 0.75), gold); p.fill(p.ring(*C, 3.95, 0.3), ink)
    S = [(C[0] + 3.35 * (1 - t) * math.cos(tau * 2.4 * t + 0.6), C[1] + 3.35 * (1 - t) * math.sin(tau * 2.4 * t + 0.6)) for t in np.linspace(0, 0.97, 90)]; p.fill(p.line(S, 0.62), ink); p.fill(p.line(S, 0.24), gold)
def detox(p):
    p.fill(p.rect(1.4, 1.5, W - 1.4, 11.6, 0.5), (92, 128, 122), 0.1); p.fill(p.rect(1.4, 12.5, W - 1.4, 16.4, 0.4), (150, 160, 150)); p.glyphs(2.2, 11, 13.4, 2.0, (12, 92, 32), 0.45, 9)
    a, b = (3.0, 10.6), (9.8, 2.6); L = lambda s, k: [(a[0] + (b[0] - a[0]) * t + s * k * math.sin(math.pi * t ** 0.8) * 0.76, a[1] + (b[1] - a[1]) * t + s * k * math.sin(math.pi * t ** 0.8) * 0.65) for t in np.linspace(0, 1, 16)]
    p.fill(p.poly(L(1, 2.7) + L(-1, 2.7)[::-1]), (6, 62, 26)); p.fill(p.poly(L(1, 2.2) + L(-1, 2.2)[::-1]), (44, 170, 30)); p.fill(p.poly(L(1, 2.2) + L(1, 0.2)[::-1]), (112, 214, 74), 0.1, 0.7); p.fill(p.line(L(0, 0), 0.24), (6, 62, 26))
    for t in (0.25, 0.42, 0.58, 0.74):
        q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for s in (1, -1): p.fill(p.line([q, (q[0] + s * 1.15 + 0.25, q[1] + s * 1.0 - 0.75 + (0.5 if s < 0 else 0))], 0.16), (6, 62, 26), 0.05, 0.8)
    p.fill(p.line([b, (10.6, 1.9)], 0.35), (6, 62, 26))
def curse(p):
    sv = (198, 200, 206); p.fill(p.disc(*C, 5.0), (14, 4, 30), 0.1); p.fill(p.ring(*C, 4.75, 0.42), sv); p.glyphs(2.4, 11, 13.6, 1.9, sv, 0.34, 12)
    x, y = C[0], C[1] + 0.5; p.fill(np.minimum(p.disc(x, y + 0.4, 2.75), p.rect(x - 1.5, y - 3.5, x + 1.5, y - 0.8, 0.5)), (176, 184, 186)); p.fill(p.disc(x - 0.7, y + 1.4, 1.2), (226, 230, 230), 0.8, 0.6)
    for s in (-1, 1): p.fill(p.disc(x + s * 1.12, y - 0.1, 0.78), (18, 6, 34))
    p.fill(p.poly([(x, y - 0.95), (x - 0.42, y - 1.75), (x + 0.42, y - 1.75)]), (18, 6, 34))
    for q in (-0.75, 0, 0.75): p.fill(p.line([(x + q, y - 2.35), (x + q, y - 3.4)], 0.2), (18, 6, 34))
def record(p):
    bl = (112, 116, 250); p.fill(p.rect(2.0, 13.2, 11.0, 15.4, 0.3), (190, 190, 184)); p.glyphs(2.7, 10.7, 13.65, 1.3, (70, 50, 20), 0.25, 2)
    p.fill(p.disc(*C, 5.0), (32, 8, 66), 0.1); p.fill(p.ring(*C, 4.75, 0.6), bl); p.fill(p.ring(*C, 3.95, 0.2), (228, 230, 255), 0.05, 0.8)
    for k in range(4):
        a = tau * k / 4 + 0.35; p.fill(p.curve([(C[0] + r * math.cos(a + d), C[1] + r * math.sin(a + d)) for r, d in ((0.5, 0), (1.7, 0.12), (2.8, 0.5), (3.3, 1.05))], 0.8), bl); p.fill(p.disc(C[0] + 2.7 * math.cos(a - 0.35), C[1] + 2.7 * math.sin(a - 0.35), 0.42), (236, 238, 255))
    p.fill(p.disc(*C, 0.85), (236, 238, 255))
def register(p):
    p.fill(p.rect(2.0, 11.6, 11.0, 15.8, 0.3), (240, 238, 228)); p.fill(np.abs(p.rect(2.0, 11.6, 11.0, 15.8, 0.3)) - 0.09, (20, 84, 40)); p.glyphs(2.8, 10.4, 12.8, 1.9, (14, 78, 34), 0.4, 21)
    te = (70, 108, 108); p.fill(p.curve([(2.6, 8.6), (3.4, 9.8), (4.0, 7.6), (5.0, 9.4), (5.8, 7.7), (6.8, 9.2), (7.6, 8.0), (9.0, 8.8), (10.4, 8.4)], 0.42), te)
    p.fill(p.curve([(2.8, 5.4), (4.2, 6.6), (4.8, 4.8), (6.4, 6.2), (7.4, 4.9), (10.2, 5.9)], 0.42), te); p.fill(p.line([(2.6, 3.4), (10.4, 3.4)], 0.25), te)
book("Book_Awakening", (206, 116, 14), awakening, (246, 196, 40)); book("Book_Detox", (14, 92, 48), detox, (150, 165, 155)); book("Book_AntiCurse", (62, 22, 112), curse, (170, 170, 182))
book("Book_Record", (142, 98, 20), record, (214, 170, 60)); book("Hotel_Register", (176, 176, 172), register, (96, 112, 112))

# ---------- island map: a stiff old sheet lying on the counter, two corners curled up ----------
mw, mh = 18.0, 15.0; p = Paint(mw, mh, (206, 196, 168), 30, 0.07, 8); e = p.rect(0, 0, mw, mh); p.fill(-e - 0.9 - 0.5 * p.noise(1.2), (150, 128, 92), 0.6, 0.55)
sea = (126, 158, 160); isl = [(4.2, 9.2), (5.4, 10.6), (7.6, 10.7), (9.2, 12.2), (11.8, 12.4), (13.6, 11.0), (14.2, 8.6), (13.4, 6.0), (13.7, 4.2), (11.6, 2.9), (8.8, 3.1), (7.8, 4.3), (9.6, 5.2), (10.6, 6.4), (9.8, 7.8), (7.6, 7.6), (5.6, 7.9)]
q = [(v.x, v.y) for v in G.smooth_path([(x, y, 0) for x, y in isl + [isl[0]]], 5)][:-1]; d = p.poly(q) + 0.18 * p.noise(0.8)
p.fill(d - 0.9, sea, 0.7, 0.55); p.fill(np.abs(d - 0.55) - 0.05, (70, 108, 112), 0.05, 0.6); p.fill(d, (146, 98, 34), 0.05); p.fill(d + 0.9, (176, 126, 52), 0.6, 0.6); p.fill(np.abs(d) - 0.10, (72, 38, 10))
for x, y, s in ((10.4, 10.2, 1.0), (11.6, 9.7, 1.2), (12.4, 7.6, 0.9), (11.7, 5.0, 0.8)): p.fill(p.line([(x - s * .7, y - s * .5), (x, y + s * .6), (x + s * .7, y - s * .5)], 0.2), (72, 38, 10))
for x, y in ((6.6, 9.3), (7.4, 8.9), (8.4, 9.6), (12.4, 4.1), (10.4, 3.9)): p.fill(p.disc(x, y, 0.3), (58, 96, 40))
for a in np.linspace(0, 1, 9)[:-1]: p.fill(p.line([(5.2 + 7.0 * a, 8.8 + 1.6 * math.sin(3 * a)), (5.55 + 7.0 * a, 8.85 + 1.6 * math.sin(3 * a + 0.15))], 0.2), (170, 30, 20))
p.fill(p.line([(12.4, 9.0), (13.2, 9.9)], 0.28), (170, 30, 20)); p.fill(p.line([(13.2, 9.0), (12.4, 9.9)], 0.28), (170, 30, 20))
ink = (74, 34, 120); p.glyphs(1.6, 8.0, 12.6, 1.1, ink, 0.24, 6); p.glyphs(14.6, 17.2, 3.2, 0.9, ink, 0.2, 7); p.glyphs(1.6, 5.2, 5.6, 0.8, ink, 0.2, 8)
cx, cy = 3.4, 3.0
for k in range(8): r = 1.7 if k % 2 == 0 else 0.9; a = tau * k / 8; p.fill(p.poly([(cx + r * math.cos(a), cy + r * math.sin(a)), (cx + 0.35 * math.cos(a + 0.7), cy + 0.35 * math.sin(a + 0.7)), (cx + 0.35 * math.cos(a - 0.7), cy + 0.35 * math.sin(a - 0.7))]), ink)
p.fill(p.ring(cx, cy, 1.25, 0.1), ink); 
for x in (6.0, 12.0): p.c *= (1 - 0.13 * np.exp(-((p.x - x) / 0.12) ** 2) + 0.06 * np.exp(-((p.x - x - 0.25) / 0.12) ** 2))[..., None]    # folds
back = Paint(mw, mh, (190, 176, 146), 12, 0.07, 9)
P = Prop("Island_Map", [material("Map_face", p.c, 0.9), material("Map_back", back.c, 0.9)]); nx, ny = 48, 40; rng = np.random.default_rng(4); jx = rng.uniform(-.12, .12, ny + 1); jy = rng.uniform(-.12, .12, nx + 1)
def sheet(i, j, th):
    u, v = i / nx, j / ny; x = (u - 0.5) * mw; y = (v - 0.5) * mh
    if i in (0, nx): x += jx[j]
    if j in (0, ny): y += jy[i]
    z = 0.12 + 0.10 * (1 + math.sin(tau * u * 1.5 + 1)) * (0.3 + v * 0.5) + 0.10 * abs(math.sin(math.pi * u * 3))
    for sx, sy, R, reach in ((1, 1, 1.5, 4.6), (-1, -1, 1.9, 3.8)):      # corner rolls up round an axis across the corner
        s = (sx * x + sy * y) / math.sqrt(2) - ((mw + mh) / 2 / math.sqrt(2) - reach)
        if s > 0:
            a = min(s / R, 2.4); ds = R * math.sin(a) - s; x += sx * ds / math.sqrt(2); y += sy * ds / math.sqrt(2); z += R * (1 - math.cos(a))
    return Vector((x, y, z + th))
top = [[sheet(i, j, 0.0) for i in range(nx + 1)] for j in range(ny + 1)]; uv = [[(i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
def nrm(j, i): a = top[j][min(i + 1, nx)] - top[j][max(i - 1, 0)]; b = top[min(j + 1, ny)][i] - top[max(j - 1, 0)][i]; return a.cross(b).normalized()
bot = [[top[j][i] - nrm(j, i) * 0.12 for i in range(nx + 1)] for j in range(ny + 1)]
P.grid(top, uv, 0); P.grid(bot, uv, 1, True)
P.grid([bot[0], top[0]], [uv[0], uv[0]], 1); P.grid([bot[-1][::-1], top[-1][::-1]], [uv[-1], uv[-1]], 1); P.grid([[r[-1] for r in bot], [r[-1] for r in top]], [[(0, k / ny) for k in range(ny + 1)]] * 2, 1); P.grid([[r[0] for r in bot][::-1], [r[0] for r in top][::-1]], [[(0, k / ny) for k in range(ny + 1)]] * 2, 1)
o = P.build(60); G.export(o, "Island_Map"); objs.append(o)

# ---------- EkeEke: root bulb, bent stem, crown of long leaves, red berries hanging under it ----------
def leafmap():
    p = Paint(4, 8, (34, 128, 30), 32, 0.10, 2); p.c *= (0.72 + 0.6 * np.clip(p.y / 8, 0, 1))[..., None]
    for k in range(9):
        for s in (-1, 1): p.fill(p.line([(2, k * 0.85), (2 + s * 2, k * 0.85 + 1.3)], 0.08), (16, 84, 20), 0.08, 0.5)
    p.fill(p.line([(2, 0), (2, 8)], 0.26), (130, 200, 70), 0.1); return p.c
def grad(a, b, seed, n=64): v = (np.mgrid[0:n, 0:n][0] / n)[..., None]; return (np.array(a, float) * (1 - v) + np.array(b, float) * v) * (1 + np.random.default_rng(seed).normal(0, 0.04, (n, n, 1)))
def bulb():     # v from the green stem over the bulb (rings like ginger) to the tip
    p = Paint(8, 16, (190, 122, 56), 32, 0.10, 12); v = p.y / 16; k = np.clip((0.27 + 0.03 * np.sin(p.x * tau / 8 * 7) - v) / 0.10, 0, 1)[..., None]; p.c = p.c * (1 - k) + np.array([92., 158., 44.]) * k
    for q in (0.30, 0.37, 0.44, 0.51, 0.58, 0.66, 0.75): p.c *= (1 - 0.34 * np.exp(-((v - q - 0.008 * np.sin(p.x * tau / 8 * 3 + q * 40)) / 0.006) ** 2) + 0.10 * np.exp(-((v - q - 0.018) / 0.010) ** 2))[..., None]
    p.c *= (1 - 0.30 * np.clip((v - 0.55) / 0.45, 0, 1))[..., None]; return p.c
def leafcol(c, k): return np.clip(leafmap() * np.array(c, float), 0, 255) * k
M4 = [material("Eke_leaf", leafcol((1.15, 1.22, 0.9), 1.0), 0.42, double=True), material("Eke_stem", grad((66, 128, 34), (74, 172, 44), 1), 0.6), material("Eke_berry", grad((190, 14, 6), (255, 56, 24), 2), 0.18), material("Eke_root", grad((128, 72, 26), (206, 136, 58), 3), 0.7), material("Eke_leaf_young", leafcol((1.75, 1.42, 1.0), 1.0), 0.4, double=True), material("Eke_bulb", bulb(), 0.72)]
P = Prop("EkeEke", M4); R = Vector((1, 1, 0)).normalized(); Z = Vector((0, 0, 1)); rng = np.random.default_rng(21)
root = R * 4.0 + Z * 2.9; crown = R * -1.0 + Z * 12.6
stem = G.smooth_path([root + Z * 1.4 - R * 0.4, root - R * 1.6 + Z * 4.6, root - R * 3.6 + Z * 7.4, crown], 6); P.tube(stem, [1.45 - 0.35 * i / len(stem) for i in range(len(stem))], 1, 10, vlen=14)
def blob(c, r, slot, sq=(1, 1, 1), n=14, m=9, lump=0.0, sd=0):
    c = Vector(c); P.grid([[c + Vector((sq[0] * math.sin(math.pi * i / m) * math.cos(tau * j / n), sq[1] * math.sin(math.pi * i / m) * math.sin(tau * j / n), -sq[2] * math.cos(math.pi * i / m))) * r * (1 + lump * math.sin(3 * tau * j / n + sd) * math.sin(math.pi * i / m) + lump * math.sin(5 * math.pi * i / m + sd) * 0.6 * math.sin(math.pi * i / m)) for j in range(n + 1)] for i in range(m + 1)], [[(j / n, i / m) for j in range(n + 1)] for i in range(m + 1)], slot)
# the root: ONE body with the stem: the stem swells into a ribbed bulb and runs out in a curved tap root on the ground; fine root hairs all round
body = G.smooth_path([stem[7], stem[3], root + Z * 2.4 - R * 0.35, root + Z * 0.9, root - Z * 0.9, root - Z * 2.1, root - Z * 2.6], 7); nb = len(body)
prof = np.interp(np.linspace(0, 1, nb), [0, .16, .33, .43, .52, .62, .72, .82, .92, 1.0], [1.15, 1.35, 1.9, 2.55, 3.05, 3.25, 3.05, 2.45, 1.5, .7]); rr = [q * (1 + 0.012 * math.sin(i * 1.9)) for i, q in enumerate(prof)]
body = [Vector((v.x, v.y, v.z)) for v, r in zip(body, rr)]; i0 = len(P.uv); P.tube(body, rr, 5, 20)
for q in range(i0, len(P.uv)): P.uv[q] = (P.uv[q][0] % 1.0001, P.uv[q][1])
tl = sum((b - a).length for a, b in zip(body, body[1:]))
for q in range(i0, len(P.uv)): P.uv[q] = (P.uv[q][0], min(0.995, P.uv[q][1] * 4.0 / tl))
for k in range(30):      # fine curly threads from under the bulb, lying on the ground
    a = tau * k / 30 + rng.uniform(-.1, .1); l = rng.uniform(1.3, 3.0); q = lambda t, o, z: Vector((root.x + (1.0 + t) * math.cos(a + o), root.y + (1.0 + t) * math.sin(a + o), z)); w_ = rng.uniform(-.35, .35)
    P.tube(G.smooth_path([q(0, 0, 0.75), q(1.1, w_ * 0.4, 0.42), q(1.7 + l * 0.45, w_, 0.22), q(1.7 + l, w_ * 0.2, 0.10)], 4), [0.17 - 0.11 * j / 12 for j in range(13)], 3, 5)
def leaf(a, L, w, rise, droop, tw=0.0, o=None, slot=0):
    o = crown if o is None else Vector(o); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); rows = []; uvs = []; n = 11
    for i in range(n + 1):
        t = i / n; c = o + d * (0.4 + L * (t - 0.12 * t * t)) + Z * (rise * t - droop * t * t); h = w * (math.sin(math.pi * min(1, t ** 0.8 * 0.97 + 0.03))) ** 0.75
        if i == n: h = 0.02
        rows.append([c + s * h * q + Z * (0.30 * abs(q) * h + tw * q * h * t + 0.10 * h * math.sin(9 * t + 3 * q)) for q in (-1, -0.5, 0, 0.5, 1)]); uvs.append([((q + 1) / 2, t * 0.98) for q in (-1, -0.5, 0, 0.5, 1)])
    P.grid(rows, uvs, slot, True)
for k in range(11): leaf(tau * k / 11 + rng.uniform(-.1, .1), 9.4 + rng.uniform(-.8, .8), 2.3, 4.6 + rng.uniform(-.7, .7), 7.4 + rng.uniform(-.8, .8), rng.uniform(-.25, .25))
for k in range(10): leaf(tau * k / 10 + 0.3 + rng.uniform(-.12, .12), 8.0 + rng.uniform(-.7, .7), 2.25, 7.4 + rng.uniform(-.6, .6), 6.0 + rng.uniform(-.7, .7), rng.uniform(-.25, .25), crown + Z * 0.5)
for k in range(8): leaf(tau * k / 8 + 0.1 + rng.uniform(-.12, .12), 5.6 + rng.uniform(-.5, .5), 1.9, 8.8 + rng.uniform(-.6, .6), 3.4, rng.uniform(-.25, .25), crown + Z * 0.8, 4)
for k in range(5): leaf(tau * k / 5 + 0.5, 2.6, 1.35, 7.6, 0.6, 0.1, crown + Z * 0.9, 4)
for k, i in enumerate((4, 7, 10, 13, 15)): leaf(2.4 * k + 0.6, 4.4, 1.5, 3.6, 3.2, 0.1, stem[i], 4 if k % 2 else 0)          # shoots on the stem
for k in range(13):       # berries in pairs under the leaves
    a = tau * k / 13 + 0.35 + rng.uniform(-.12, .12); r = rng.uniform(3.9, 5.9); d = Vector((math.cos(a), math.sin(a), 0)); b = crown + d * r - Z * rng.uniform(3.6, 5.6)
    if (b - root).length < 5.2: b += Z * 1.6 + d * 0.8
    pa = G.smooth_path([crown - Z * 0.3, crown + d * r * 0.62 + Z * 0.6, b + Z * 1.4], 5); P.tube(pa, 0.24, 1, 5); blob(b, 1.5, 2, (1, 1, 1.02), 14, 9); blob(b + Z * 1.42, 0.45, 1, (1.5, 1.5, 0.6), 7, 4)
o = P.build(50); G.export(o, "EkeEke"); objs.append(o)

# ---------- Life Stock: pearl white heart in a gold rim ----------
def heart(t): x = math.sin(t) ** 3; y = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16; return Vector((x * 8.6, 0, y * 8.4 + 9.6))
n = 72; ring = [heart(tau * j / n) for j in range(n)]; c = Vector((0, 0, 9.6))
pearl = Paint(18, 18, (240, 234, 226), 16, 0.03, 3); pearl.fill(-pearl.disc(9, 9.5, 5.5), (232, 196, 186), 3.0, 0.55); pearl.fill(pearl.disc(5.2, 13.2, 1.5), (255, 255, 255), 0.9)
P = Prop("Life_Stock", [material("Heart_pearl", pearl.c, 0.22), material("Heart_gold", Paint(4, 4, (238, 178, 40), 32, 0.05, 2).c, 0.32, 0.15)])
for side in (-1, 1):
    rows = []; uvs = []
    for k in (1.0, 0.99, 0.96, 0.9, 0.81, 0.69, 0.55, 0.4, 0.2, 0.02):
        y = side * 5.6 * math.sqrt(max(0, 1 - k ** 2.2)); q = [c + (ring[j % n] - c) * k + Vector((0, y, 0)) for j in range(n + 1)]; rows.append(q); uvs.append([((v.x + 9) / 18, v.z / 18.5) for v in q])
    P.grid(rows, uvs, 0, side < 0); 
    P.face(rows[-1][:n] if side < 0 else rows[-1][:n][::-1], (uvs[-1][:n] if side < 0 else uvs[-1][:n][::-1]), 0)
P.tube(ring, 1.45, 1, 12, closed=True)
lo = min(v[2] for v in P.v); P.v = [(x, y, z - lo) for x, y, z in P.v]; o = P.build(60); G.export(o, "Life_Stock"); objs.append(o)
G.group_sheet(objs, "gruppe", 190, (1900, 560), ((0, 30),))
for q in objs[:-2]: q.hide_render = True
G.group_sheet(objs[-2:], "nah", 62, (1200, 700), ((0, 30), (70, 20)))

"""SMALL THINGS AND WALL DECORATION OF THE MASSAN ROOMS (tileset 8).   python3 remake/tools/build_asset.py massan_deco
Standing (origin on the floor): blue flask, stone idol, wooden figure, bowl, glass ball, flower vase and silver bell plate of the inn counter.
Wall pieces: the wall is the plane y = 0, the piece hangs in front of it (towards -y), x centred, z 0 = its lowest point (spears, axe stand on the floor)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material, smooth_path
from homeprops import Piece, mat, tau
from mathutils import Vector, Matrix
G.start(); stand = []; wall = []; V3 = Vector
P = Piece("Flask_Blue", 1); HP.flask(P, 0, 0, 0); stand.append(P.done(sharp=50))
P = Piece("Bowl", 1); HP.bowl(P, 0, 0, 0); stand.append(P.done(sharp=50))
P = Piece("Glass_Ball", 1); P.lathe((0, 0, 0), [(0, 0), (1.5, 0), (1.6, 0.4), (1.1, 0.8), (0.9, 1.0)], P.m("silver"), 18); P.blob((0, 0, 2.7), 2.0, "blue", n=22, m=14); stand.append(P.done(sharp=60))

def idol():      # squat stone figure: block body with arms on the belly, head with deep eyes (drawn 8 wide, 20 high)
    P = Piece("Stone_Idol", 5); s = P.m("stone"); d = P.m("shade"); dk = P.m("darkstone")
    P.box(-3.6, 3.6, -3.2, 3.2, 0, 1.6, 0.5, dk, "x", 8); P.lathe((0, 0, 1.4), [(3.1, 0), (3.45, 0.6), (3.5, 3.5), (3.75, 6.5), (3.6, 8.4), (2.6, 9.6), (2.0, 10.0)], s, 24, wob=lambda a, z: 0.10 * math.cos(4 * a))
    P.box(-2.9, 2.9, -2.7, 2.6, 10.6, 17.4, 1.3, s, "x", 8); P.box(-3.2, 3.2, -3.1, 2.8, 14.9, 16.2, 0.5, s, "x", 8); P.box(-2.4, 2.4, -2.2, 2.2, 17.0, 18.6, 0.8, dk, "x", 8)
    for q in (-1, 1): P.blob((q * 1.25, -2.62, 14.0), 0.85, d, (1, 0.35, 0.9), 12, 8); P.blob((q * 3.05, 0, 13.9), 0.95, s, (0.6, 0.9, 1.4), 10, 8); P.tube(smooth_path([V3((q * 3.5, 0, 9.4)), V3((q * 4.0, -1.0, 7.2)), V3((q * 3.2, -3.0, 5.6)), V3((q * 1.2, -3.75, 5.9))], 5), 0.95, s, 10)
    P.box(-0.55, 0.55, -3.35, -2.4, 12.4, 14.9, 0.3, s, "z", 8); P.box(-1.4, 1.4, -2.85, -2.4, 11.5, 12.1, 0.15, d, "x", 8); return P.done(sharp=45)
stand.append(idol())
def figure():    # little carved man (drawn 5 wide, 13 high)
    P = Piece("Wooden_Figure", 6); o = P.m("orange"); k = P.m("dark")
    P.lathe((0, 0, 0), [(0, 0), (2.2, 0), (2.3, 0.5), (1.9, 0.9)], k, 20); P.lathe((0, 0, 0.8), [(1.5, 0), (1.9, 1.2), (2.0, 3.0), (1.5, 5.0), (0.9, 5.9), (0.75, 6.2)], o, 20); P.blob((0, 0, 8.4), 1.75, o, (1, 0.95, 1.05), 18, 12)
    for q in (-1, 1): P.tube(smooth_path([V3((q * 1.5, 0, 5.3)), V3((q * 2.5, -0.3, 4.2)), V3((q * 1.6, -1.5, 3.2))], 5), 0.5, k, 8); P.blob((q * 0.62, -1.55, 8.7), 0.28, "shade", n=8, m=6); P.tube([V3((q * 0.9, 0, 9.7)), V3((q * 1.5, 0, 10.8)), V3((q * 1.35, 0, 11.7))], [0.55, 0.42, 0.12], k, 8)
    P.tube([V3((x, -1.62 - 0.10 * math.cos(x * 2), 7.65 + 0.18 * x * x)) for x in np.linspace(-0.7, 0.7, 7)], 0.11, P.m("shade"), 5); return P.done(sharp=50)
stand.append(figure())
def flowers():
    P = Piece("Flower_Vase", 8); g = P.rng; P.lathe((0, 0, 0), [(0, 0), (1.7, 0), (2.0, 0.5), (2.5, 2.2), (2.4, 4.2), (1.6, 6.0), (1.35, 7.0), (1.9, 7.9), (1.7, 8.0), (1.2, 7.1), (0, 6.6)], P.m("blue"), 24); P.tube([V3((1.5 * math.cos(a), 1.5 * math.sin(a), 6.35)) for a in np.linspace(0, tau, 21)[:-1]], 0.25, P.m("silver"), 7, closed=True)
    for k in range(6):
        a = tau * k / 6 + 0.3; r = 2.2 + 0.8 * (k % 2) if k else 0.3; h = 13.6 + 1.6 * math.sin(k * 2.2); e = V3((r * math.cos(a), r * math.sin(a), h)); P.tube(smooth_path([V3((0.3 * math.cos(a), 0.3 * math.sin(a), 6.8)), V3((r * 0.45 * math.cos(a), r * 0.45 * math.sin(a), 10.5)), e], 5), 0.17, P.m("green"), 6)
        up = (V3((math.cos(a) * 0.6, math.sin(a) * 0.6, 1))).normalized(); q = up.to_track_quat("Z", "Y").to_matrix()
        for j in range(6):    # petals
            b = tau * j / 6; c = e + q @ V3((0.95 * math.cos(b), 0.95 * math.sin(b), 0.25)); R = q @ Matrix.Rotation(b, 3, "Z") @ Matrix.Rotation(-0.45, 3, "Y"); i0 = len(P.v); P.blob((0, 0, 0), 1.0, "red", (1.0, 0.62, 0.26), 9, 6); P.v[i0:] = [tuple(c + R @ V3(v)) for v in P.v[i0:]]
        P.blob(e + up * 0.42, 0.5, "yellow", n=9, m=6)
        t = a + 0.8; i0 = len(P.v); P.blob((0, 0, 0), 1.9, "green", (1.0, 0.36, 0.10), 10, 7); M = Matrix.Rotation(t, 3, "Z") @ Matrix.Rotation(-0.6, 3, "Y"); P.v[i0:] = [tuple(V3((1.7 * math.cos(t), 1.7 * math.sin(t), 9.2 + 0.4 * (k % 3))) + M @ V3(v)) for v in P.v[i0:]]
    return P.done(sharp=60)
stand.append(flowers())
def bell():      # silver plate with the desk bell, red handle (inn counter)
    P = Piece("Desk_Bell", 9); P.lathe((0, 0, 0), [(0, 0), (3.6, 0), (4.6, 0.5), (4.75, 0.8), (4.4, 0.85), (3.6, 0.5), (0, 0.45)], P.m("silver"), 32); P.lathe((0, 0, 0.45), [(3.1, 0), (3.2, 0.35), (2.95, 0.6), (2.75, 1.6), (2.1, 2.7), (1.0, 3.3), (0.5, 3.4), (0.42, 3.9)], P.m("silver"), 28); P.blob((0, 0, 4.8), 0.75, "red", n=14, m=9); return P.done(sharp=45)
stand.append(bell())

# ---------- wall pieces ----------
def spear(P, x, H=44.0, seed=0):
    P.tube([V3((x, -1.4, z)) for z in np.linspace(0.1, H - 9, 7)], 0.62, P.m("tan"), 10, vlen=32); zt = H - 9.2
    P.lathe((x, -1.4, zt - 0.6), [(0.6, 0), (0.95, 0.2), (0.95, 1.6), (0.7, 2.0)], P.m("iron"), 12); rows = []
    for z, w, t in ((0, 0.55, 0.45), (0.8, 1.35, 0.42), (2.2, 1.7, 0.42), (4.6, 1.25, 0.36), (7.0, 0.6, 0.24), (8.6, 0.05, 0.04)): rows.append([V3((x + w * a, -1.4 + t * b, zt + 1.2 + z)) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 0))])
    P.grid(rows, [[(j / 4, i / 6) for j in range(5)] for i in range(6)], P.m("silver"))
    for k in range(16): a = tau * k / 16 + seed; r = 1.0 + 0.5 * P.rng.random(); l = P.rng.uniform(3.2, 5.0); P.tube([V3((x + 0.75 * math.cos(a), -1.4 + 0.75 * math.sin(a), zt - 0.3)), V3((x + r * math.cos(a), -1.4 + min(1.2, r * math.sin(a)), zt - 1.6)), V3((x + r * 0.9 * math.cos(a), -1.4 + min(1.2, r * 0.9 * math.sin(a)), zt - l))], [0.36, 0.42, 0.12], P.m("red" if k % 3 else "ropeorange"), 6)
P = Piece("Spears", 11); spear(P, -4, 44); spear(P, 4, 41, 0.3); wall.append(P.done(sharp=35))
def axe():
    P = Piece("Axe", 12); P.tube([V3((0.5 * math.sin(z / 9), -1.7, z)) for z in np.linspace(0.2, 27, 9)], [0.95, 0.85, 0.8, 0.78, 0.78, 0.8, 0.82, 0.85, 0.8], P.m("orange"), 10, vlen=32); P.box(-1.5, 1.9, -2.9, -0.5, 21.2, 25.4, 0.35, P.m("iron"), "z", 8)
    n = 14; f = lambda t: (7.6 - 1.7 * (2 * t - 1) ** 2, 16.6 + 12.6 * t); A = []; B = []; Cc = []
    for i in range(n + 1): t = i / n; x, z = f(t); A.append(V3((1.7, -1.7, 21.4 + 3.8 * t))); B.append(V3((x - 1.5, -1.7, 23.3 + (z - 23.3) * 0.86))); Cc.append(V3((x, -1.7, z)))
    for sg in (-1, 1):
        a = [p + V3((0, sg * 1.0, 0)) for p in A]; b = [p + V3((0, sg * 0.5, 0)) for p in B]; P.grid([a, b], [[(0, i / n) for i in range(n + 1)], [(.6, i / n) for i in range(n + 1)]], P.m("iron"), sg > 0); P.grid([b, Cc], [[(0, i / n) for i in range(n + 1)], [(.3, i / n) for i in range(n + 1)]], P.m("silver"), sg > 0)
    for i in (0, n): q = [A[i] + V3((0, -1, 0)), B[i] + V3((0, -.5, 0)), Cc[i], B[i] + V3((0, .5, 0)), A[i] + V3((0, 1, 0))]; P.face(q if i == 0 else q[::-1], [(0, 0)] * 5, P.m("iron"))
    P.tube([V3((-1.4, -1.7, 23.3)), V3((-3.0, -1.7, 23.3)), V3((-4.0, -1.7, 23.3))], [1.2, 0.8, 0.15], P.m("iron"), 8); return P.done(sharp=35)
wall.append(axe())
def boss(P, w, h, d, slot, z0, y=0.0, sq=2.0, n=44, m=8, vert=1.0):    # domed disc / shield body in front of the wall
    rows = []; uv = []
    for i in range(m + 1):
        k = 1 - i / m if i < m else 0.001; row = [V3((w * k * math.copysign(abs(math.cos(a)) ** (2 / sq), math.cos(a)), y - 0.5 - d * (1 - k * k) ** 0.5 if i else y - 0.5, z0 + h * k * math.copysign(abs(math.sin(a)) ** (2 / sq), math.sin(a)))) for a in np.linspace(0, tau, n + 1)]; rows.append(row); uv.append([((p.x + w) / (2 * w), (p.z - z0 + h) / (2 * h)) for p in row])
    P.grid(rows, uv, slot); return rows[0]
def round_shield():
    P = Piece("Shield_Round", 13); p = Paint(12, 15, (150, 102, 58), 32, 0.08, 5)
    for i, z in enumerate((2.4, 4.6, 6.8, 9.0, 11.2, 13.2)): p.c *= (1 - 0.45 * np.exp(-((p.y - z - 0.35 * np.cos(p.x * 0.55)) / 0.16) ** 2) + 0.10 * np.exp(-((p.y - z - 0.7) / 0.3) ** 2))[..., None]
    e = boss(P, 5.8, 7.3, 2.0, P.custom(material("Shield_wood", p.c, 0.75)), 7.6); P.tube([V3((q.x, -0.75, q.z)) for q in e[:-1]], 0.72, P.m("silver"), 10, closed=True); P.blob((0, -2.5, 7.6), 1.3, "silver", (1, 0.6, 1), 16, 9)
    for k in range(8): a = tau * k / 8 + 0.2; P.blob((5.8 * math.cos(a), -1.45, 7.6 + 7.3 * math.sin(a)), 0.36, "iron", (1, 0.7, 1), 8, 6)
    return P.done(sharp=50)
wall.append(round_shield())
def crest():     # metal rimmed plank shield with a red mark
    P = Piece("Shield_Planks", 14); out = [(-6.6, 15.6), (-6.6, 6.2), (-4.6, 2.6), (0, 0.2), (4.6, 2.6), (6.6, 6.2), (6.6, 15.6), (3.4, 14.6), (0, 16.2), (-3.4, 14.6)]; p = Paint(14, 17, (190, 104, 36), 32, 0.08, 6)
    for z in (3.3, 5.9, 8.5, 11.1, 13.7): p.c *= (1 - 0.5 * np.exp(-((p.y - z) / 0.12) ** 2))[..., None]
    red = (188, 20, 14); p.fill(p.poly([(7, 13), (9.6, 10.6), (8.6, 7.4), (7, 5.6), (5.4, 7.4), (4.4, 10.6)]), red); p.fill(p.poly([(7, 11.2), (8.0, 9.9), (7, 7.8), (6.0, 9.9)]), (236, 190, 70))
    s = P.custom(material("Crest", p.c, 0.72)); C = V3((0, -2.2, 8.6)); q = [V3((x, -1.0, z)) for x, z in out]; n = len(q); U = lambda v: ((v.x + 7) / 14, v.z / 17)
    for i in range(n): a, b = q[i], q[(i + 1) % n]; P.face([a, b, C], [U(a), U(b), U(C)], s)
    for i in range(n): a, b = q[i], q[(i + 1) % n]; P.tube([a, (a + b) / 2, b], 0.62, P.m("silver"), 8); P.blob(a, 0.72, "silver", n=10, m=7)
    return P.done(sharp=30)
wall.append(crest())
def mask():      # tall painted mask: orange, red forehead stripe and mouth band, yellow rims, dark eye slits
    P = Piece("Mask", 15); w, h = 5.4, 9.0; p = Paint(2 * w, 2 * h, (222, 108, 34), 32, 0.06, 7); R = (190, 18, 12); Y = (214, 192, 84); K = (24, 12, 8); W_ = (238, 234, 222); c = w
    p.fill(np.abs(p.x - c) - 0.75 - 0.10 * (p.y - 11), R, 0.05, 1); p.c[(p.y < 9.2)] = p.c[(p.y < 9.2)]; p.fill(p.rect(c - 0.5, 5.2, c + 0.5, 11.2, 0.4), (240, 150, 60)); p.fill(p.rect(0, 5.0 - 0.0, 2 * w, 6.9, 0.2), R); p.fill(p.poly([(c - 2.6, 6.3), (c, 5.9), (c + 2.6, 6.3), (c + 1.4, 5.1), (c - 1.4, 5.1)]), K)
    for q in (-1, 1):
        x = c + q * 2.35; p.fill(p.poly([(x - q * 1.75, 9.1), (x, 10.5), (x + q * 2.0, 10.7), (x + q * 0.9, 9.0)]), Y); p.fill(p.poly([(x - q * 1.2, 9.4), (x, 10.1), (x + q * 1.5, 10.3), (x + q * 0.6, 9.3)]), K)
        for k in (0, 1): p.fill(p.line([(c + q * (1.7 + k * 1.1), 12.0 + 0.2 * k), (c + q * (1.5 + k * 1.0), 14.0 - 0.4 * k)], 0.45), W_)
        p.fill(p.line([(c + q * 1.1, 4.0), (c + q * 0.4, 1.8)], 0.35), R); p.fill(p.line([(c + q * 4.8, 8.2), (c + q * 3.4, 7.6)], 0.4), Y)
    for i in range(3): p.fill(p.line([(c - 0.8 + i * 0.8, 5.9), (c - 0.8 + i * 0.8, 5.2)], 0.28), W_)
    s = P.custom(material("Mask_paint", p.c, 0.5)); n = 44; m = 26; rows = []; uv = []; gs = lambda x, q: math.exp(-(x / q) ** 2)
    for i in range(m + 1):
        t = -math.pi / 2 + math.pi * i / m; z = math.sin(t); k = max(0.004, math.cos(t)) ** 0.85; row = []
        for j in range(n + 1):
            u = -1 + 2 * j / n; x = w * k * u; d = 3.6 * math.sqrt(max(0, 1 - u * u)) * k ** 0.7; X = x / w; d += 1.7 * gs(X, 0.13) * gs(z - 0.02, 0.22) - 0.8 * gs(abs(X) - 0.43, 0.18) * gs(z - 0.09, 0.09) + 0.6 * gs(abs(X) - 0.4, 0.25) * gs(z - 0.24, 0.07) + 0.7 * gs(X, 0.45) * gs(z + 0.36, 0.11) - 0.5 * gs(X, 0.25) * gs(z + 0.38, 0.04)
            row.append(V3((x, -0.15 - max(0, d), h + h * z))); uv_ = 0
        rows.append(row); uv.append([((v.x + w) / (2 * w), v.z / (2 * h)) for v in row])
    P.grid(rows, uv, s); P.tube([V3((w * 1.02 * max(0.004, math.cos(t)) ** 0.85 * q, -0.45, h + h * 1.01 * math.sin(t))) for q, t in [(1, t) for t in np.linspace(-1.54, 1.54, 26)] + [(-1, t) for t in np.linspace(1.54, -1.54, 26)]], 0.42, P.m("dark"), 7, closed=True)
    for q in (-1, 1):
        for k in range(4): P.tube([V3((q * 1.0 * k * 0.5, -0.8, 17.3)), V3((q * (0.8 + k * 0.8), -1.2, 19.6 - 0.4 * k)), V3((q * (1.1 + k * 1.2), -0.9, 21.4 - 1.0 * k))], [0.3, 0.42, 0.08], P.m("ropeorange" if k % 2 else "red"), 6)
    return P.done(sharp=55)
wall.append(mask())
def plate():     # riveted iron plate
    P = Piece("Metal_Plate", 16); p = Paint(14, 14, (96, 98, 104), 32, 0.16, 8); [p.fill(p.line([(x, y), (x + 2.4 * math.cos(a), y + 2.4 * math.sin(a))], 0.12), (150, 152, 158), 0.05, 0.6) for x, y, a in P.rng.uniform((1, 1, 0), (13, 13, 6), (26, 3))]
    P.box(-7, 7, -1.0, 0, 0, 14, 0.35, P.m("iron"), "z", 8, special={"-y": P.custom(material("Plate_front", p.c, 0.42, 0.3))})
    for a, b in (((-6.6, 0.4), (6.6, 0.4)), ((6.6, 0.4), (6.6, 13.6)), ((6.6, 13.6), (-6.6, 13.6)), ((-6.6, 13.6), (-6.6, 0.4))): P.tube([V3((a[0], -1.0, a[1])), V3((b[0], -1.0, b[1]))], 0.5, P.m("silver"), 8)
    for x in (-5.2, 0, 5.2):
        for z in (1.8, 7, 12.2):
            if x or z != 7: P.blob((x, -1.0, z), 0.62, "silver", (1, 0.7, 1), 12, 8)
    return P.done(sharp=40)
wall.append(plate())
def sheet(P, slot, w, h, z0, y, wav, sag=0.0, nx=22, ny=16, th=0.18, back=None):   # hanging cloth: slot in front, the same behind
    f = lambda i, j: V3((-w / 2 + w * i / nx, y - wav * (1 + math.sin(tau * 1.5 * i / nx + 0.6)) * (0.35 + 0.65 * (1 - j / ny)), z0 + h * j / ny - sag * math.sin(math.pi * i / nx) * (j / ny)))
    A = [[f(i, j) for i in range(nx + 1)] for j in range(ny + 1)]; U = [[(i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)]; P.grid(A, U, slot); B = [[p + V3((0, th, 0)) for p in r] for r in A]; P.grid(B, U, slot, True)
    E = [(0, i) for i in range(nx)] + [(j, nx) for j in range(ny)] + [(ny, i) for i in range(nx, 0, -1)] + [(j, 0) for j in range(ny, 0, -1)]; E.append(E[0]); P.grid([[B[j][i] for j, i in E], [A[j][i] for j, i in E]], [[U[j][i] for j, i in E]] * 2, slot)
def painted_cloth():
    P = Piece("Painted_Cloth", 17); p = Paint(15, 14, (186, 184, 176), 32, 0.06, 9); p.fill(p.rect(-1, 11.2, 16, 13.3), (18, 116, 36)); p.fill(p.rect(-1, 1.0, 16, 1.9), (206, 190, 78)); p.fill(np.abs(p.rect(0.2, 0.2, 14.8, 13.8)) - 0.22, (104, 104, 104))
    r = np.random.default_rng(6); R = (184, 20, 16); p.fill(p.line([(0.6, 9.6), (3.4, 10.2), (6.2, 9.4), (9.6, 10.2), (14.4, 9.5)], 0.8), R)
    for x in (1.6, 3.6, 5.4, 7.8, 9.9, 12.3, 13.6): l = r.uniform(2.4, 6.2); p.fill(p.curve([(x, 9.8), (x + r.uniform(-.4, .4), 9.8 - l / 2), (x + r.uniform(-.3, .3), 9.8 - l)], 0.75), R); p.fill(p.disc(x, 9.7 - l, 0.6), R)
    for x in (4.4, 10.8): p.fill(p.ring(x, 4.6, 1.2, 0.5), R)
    sheet(P, P.custom(material("Cloth_paint", p.c, 0.9)), 15, 14, 0, -0.5, 0.6, 0.5); P.tube([V3((x, -0.8, 14.2 - 0.5 * math.cos(x / 8.6 * math.pi / 2))) for x in np.linspace(-8.6, 8.6, 9)], 0.55, P.m("tan"), 8, vlen=32); return P.done(sharp=50)
wall.append(painted_cloth())
def note():
    P = Piece("Paper_Note", 18); p = Paint(6, 8, (232, 230, 220), 40, 0.03, 10); [p.glyphs(0.7, 5.6, y, 0.95, (54, 52, 58), 0.2, int(y * 10)) for y in (5.9, 4.5, 3.1)]; p.fill(p.ring(4.2, 1.5, 0.7, 0.2), (170, 30, 24)); sheet(P, P.custom(material("Note", p.c, 0.92)), 6, 8, 0, -0.2, 0.22, 0, 10, 8, 0.08); P.blob((0, -0.55, 7.3), 0.42, "iron", (1, 0.8, 1), 10, 7); return P.done(sharp=50)
wall.append(note())
def fern():      # board with two log ends, a green trailing plant (drawn 14 wide, 28 high)
    P = Piece("Hanging_Fern", 19); g = P.rng; P.board(-5.6, 5.6, -1.4, 0, 0.5, 27.5, "dark", "z", 0.4)
    for z in (9.0, 20.5): P.tube([V3((3.4, 0, z)), V3((3.4, -2.6, z)), V3((3.4, -4.6, z))], [2.5, 2.45, 2.4], P.m("tan"), 16); P.lathe((3.4, 0, z), [(2.35, 4.62), (1.6, 4.75), (0, 4.8)], P.m("endgrain"), 16, M=Matrix.Translation((3.4, 0, z)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((-3.4, 0, -z)))
    leafp = Paint(4, 8, (30, 132, 38), 24, 0.10, 3); leafp.fill(leafp.line([(2, 0), (2, 8)], 0.25), (110, 190, 74)); lf = P.custom(material("Fern_leaf", leafp.c, 0.55, double=True))
    P.lathe((-2.0, -3.0, 21.0), [(0, 0), (1.6, 0), (2.4, 2.2), (2.6, 4.2), (2.2, 4.3), (0, 3.8)], P.m("rope"), 18)
    for v in range(5):
        x = -2.0 + (v - 2) * 0.75; L = (17, 23, 21, 14, 10)[v]; pa = smooth_path([V3((-2.0, -3.0, 24.8)), V3((x * 1.1 - 0.4, -5.3, 25.2)), V3((x * 1.25, -5.4, 21)), V3((x * 1.1 + 0.5 * math.sin(v), -4.0 + 0.2 * v, 24.6 - L * 0.6)), V3((x * 1.0 + 0.8 * math.sin(v * 2), -3.0, 24.8 - L))], 6); P.tube(pa, [0.24] * (len(pa) - 1) + [0.08], P.m("green"), 5)
        for i in range(3, len(pa) - 1):
            for q in (-1, 1):
                d = V3((q * g.uniform(0.7, 1.0), -g.uniform(0.25, 0.8), -g.uniform(0.3, 0.8))).normalized(); l = g.uniform(1.9, 2.9); w = 0.75; t = (pa[i + 1] - pa[i - 1]).normalized(); s = d.cross(V3((0, -1, 0.3))).normalized(); rows = [[pa[i] + d * l * a + s * w * b * h + V3((0, -0.25 * (1 - abs(b)), -0.5 * a * a)) for b in (-1, 0, 1)] for a, h in ((0, 0.15), (0.3, 0.9), (0.65, 0.85), (1, 0.03))]; P.grid(rows, [[((b + 1) / 2, a) for b in (-1, 0, 1)] for a in (0, 0.3, 0.65, 0.98)], lf)
    return P.done(sharp=50)
wall.append(fern())
def fringe():    # orange fringed hanging on two pegs (drawn 28 wide, 22 high)
    P = Piece("Fringe_Hanging", 20); g = P.rng; o = P.m("ropeorange"); k2 = P.m("orange"); top = lambda x: 23.0 - 3.4 * (1 - (x / 14) ** 2)
    for q in (0.0, -0.9): P.tube([V3((x, -1.3 - 0.3 * q, top(x) + q)) for x in np.linspace(-14, 14, 25)], 0.55, o, 8, vlen=5)
    for q in (-1, 1): P.tube([V3((q * 14, 0, 23.2)), V3((q * 14, -2.8, 23.6))], 0.75, P.m("dark"), 9)
    for r in range(3):
        for i in range(44):
            x = -13.4 + 26.8 * (i + 0.33 * r) / 44; l = (8.5 + 5.5 * abs(math.sin(x * 0.55 + r)) + g.uniform(-1.5, 2.5)) * (1 - 0.16 * r); l = min(l, top(x) - 0.4); y = -1.0 - 0.45 * r; z = top(x) - 0.6; b = g.uniform(-0.4, 0.4); P.tube([V3((x, y, z)), V3((x + b * 0.5, y - 0.25, z - l * 0.4)), V3((x + b, y - 0.05, z - l * 0.8)), V3((x + b * 1.2, y + 0.1, z - l))], [0.36, 0.42, 0.38, 0.12], o if (i + r) % 4 else k2, 5, vlen=6, caps=False)
    return P.done(sharp=60)
wall.append(fringe())
def garland():   # three ropes in a bow between two pegs
    P = Piece("Rope_Garland", 21)
    for q in (-1, 1): P.tube([V3((q * 7, 0, 12)), V3((q * 7, -2.6, 12.4))], 0.7, P.m("dark"), 9); P.tube([V3((q * 7 + 0.95 * math.cos(a), -1.8, 12.1 + 0.95 * math.sin(a))) for a in np.linspace(0, tau, 15)[:-1]], 0.34, P.m("ropeorange"), 6, closed=True)
    for k, s in enumerate((6.0, 8.6, 11.2)): P.tube([V3((x, -1.3 - 0.35 * k - 0.3 * math.cos(x / 7 * math.pi / 2), 12.0 - s * (1 - (x / 7) ** 2))) for x in np.linspace(-7, 7, 23)], 0.5, P.m("ropeorange"), 8, vlen=4)
    P.v = [(x, y, z - 0.3) for x, y, z in P.v]; return P.done(sharp=60)
wall.append(garland())
def window():    # church window: golden frame, dark leaded glass, arcs and a ring with the red stone (drawn 14 wide, 27 high)
    P = Piece("Church_Window", 22); p = Paint(12, 25, (52, 58, 78), 24, 0.10, 11)
    for a in np.arange(-26, 40, 2.6): p.fill(np.minimum(np.abs((p.x - p.y * 0.8 + a)) * 0.78, 9) - 0.07, (20, 22, 28), 0.05, 0.9); p.fill(np.abs((p.x + p.y * 0.8 - a - 8)) * 0.78 - 0.07, (20, 22, 28), 0.05, 0.9)
    p.fill(p.disc(3.2, 20.0, 3.2), (96, 112, 150), 2.2, 0.55); gl = P.custom(material("Window_glass", p.c, 0.16)); P.box(-6, 6, -0.7, 0, 1.2, 26.2, 0.1, gl, "z", 12, special={"-y": gl}); gd = P.m("gold"); wh = P.m("white")
    for x in (-6.4, 6.4): P.box(x - 0.95, x + 0.95, -2.0, 0, 0, 27.4, 0.4, gd, "z", 8)
    for z in (0.0, 25.5): P.box(-6.4, 6.4, -2.1, 0, z, z + 1.9, 0.4, gd, "x", 8)
    P.box(-7.6, 7.6, -2.6, 0, -0.7, 0.5, 0.35, gd, "x", 8); c = V3((0, -1.3, 14.0)); P.tube([c + V3((3.1 * math.cos(a), 0, 3.4 * math.sin(a))) for a in np.linspace(0, tau, 33)[:-1]], 0.55, wh, 8, closed=True); P.tube([c + V3((1.75 * math.cos(a), -0.2, 1.9 * math.sin(a))) for a in np.linspace(0, tau, 25)[:-1]], 0.36, gd, 7, closed=True); P.blob(c + V3((0, -0.1, 0)), 1.45, "red", (1, 0.6, 1.05), 16, 10)
    for q in (-1, 1): P.tube([V3((0, -1.2, 14 + q * 3.4)), V3((0, -1.2, 14 + q * 12.4))], 0.45, wh, 8); P.tube([V3((q * 3.1, -1.2, 14.0)), V3((q * 6.0, -1.2, 14.0))], 0.45, wh, 8); [P.tube([V3((q * (6.0 - 5.8 * math.cos(a)), -1.2, 14 + r * (12.2 - 6.5 * math.sin(a)))) for a in np.linspace(0.05, math.pi / 2, 10)], 0.36, gd, 7) for r in (-1, 1)]
    P.v = [(x, y, z + 0.7) for x, y, z in P.v]; return P.done(sharp=40)
wall.append(window())
for o in wall: o.hide_render = True
G.group_sheet(stand, "gruppe", 100, (1700, 560), ((0, 30),))
for o in stand: o.hide_render = True
for o in wall: o.hide_render = False
G.group_sheet(wall, "wand", 215, (1900, 850), ((45, 8), (5, 28)), rows=2, gap=9)

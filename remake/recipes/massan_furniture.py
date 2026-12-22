"""FURNITURE OF THE MASSAN LOG HOUSES (rooms 593 594 595 596 599 600, tileset 8).   python3 remake/tools/build_asset.py massan_furniture
Shelf 32 x 16 x 34 (594 599 598 593), tall shelf 32 x 16 x 50 (596), straw bed 32 x 48 x 16 (594 595 599, 600 x 3), plank chest 32 x 32 x 32 (595), plank bench 80 x 16 x 16 (596), low table 32 x 32 x 16 with a grey cloth (596),
low shelf 48 x 16 x 16 and small one 16 (600), jar (furniture.JAR outline, approved 2026-11-10), sack (593 595 600), fire pit with pot (593)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP, furniture as F
from gameprop import Paint, material
from homeprops import Piece, mat, tau
from mathutils import Vector, Matrix
G.start(); objs = []; add = objs.append

add(HP.log_shelf("Shelf", 32, 34, (2.4, 17.0), contents=((2.4, HP.lower_things), (17.0, HP.upper_things)), seed=2))
add(HP.log_shelf("Shelf_Tall", 32, 50, (2.4, 18.0, 33.5), contents=((2.4, HP.lower_things), (18.0, HP.upper_things), (33.5, HP.upper_things)), seed=5))

# ---------- straw bed: head at the north end (+y), blanket over the rest ----------
def bed():
    P = Piece("Straw_Bed", 8); g = P.rng; W, L = 32.0, 48.0; f = [g.uniform(0, 6.28) for _ in range(8)]
    def outline(t, grow):    # rounded rectangle, t 0..1
        a = tau * t; c, s = math.cos(a), math.sin(a); k = 1 / (abs(c) ** 7 + abs(s) ** 7) ** (1 / 7); return Vector(((W / 2 + grow) * c * k, (L / 2 + grow) * s * k, 0))
    def top(x, y): head = 1 / (1 + math.exp(-(y - 14.5) * 0.9)); return 13.2 + 5.2 * head * (1 - 0.35 * (x / 16) ** 2) + 0.35 * math.sin(x * 0.5 + f[0]) + 0.3 * math.sin(y * 0.45 + f[1])
    n = 96; rows = []; uvs = []
    for q, gr in ((0.0, -1.2), (0.12, -0.3), (0.35, 0.1), (0.62, -0.2), (0.85, -0.9), (0.97, -1.9)):
        row = []; uv = []
        for j in range(n + 1):
            p = outline((j % n) / n, gr - 0.4 + 0.45 * math.sin(9 * tau * j / n + 7 * q + f[2]) + 0.3 * math.sin(23 * tau * j / n + f[3])); p.z = q * top(p.x, p.y); row.append(p); uv.append((j / n * 5, p.z / 32))
        rows.append(row); uvs.append(uv)
    for k in (0.92, 0.78, 0.55, 0.3, 0.02):
        row = [Vector((p.x * k, p.y * k, top(p.x * k, p.y * k))) for p in rows[5]]; rows.append(row); uvs.append([(p.x / 32, p.y / 32) for p in row])
    P.grid(rows[:6], uvs[:6], P.m("straw")); uvs[5] = [(p.x / 32, p.y / 32) for p in rows[5]]; P.grid(rows[5:], uvs[5:], P.m("straw"))
    s = P.m("straw")
    def blade(p, d, L_, w, sag):   # one loose straw, thin three sided stalk
        p = Vector(p); d = Vector(d).normalized(); q = [p, p + d * L_ * 0.5 - Vector((0, 0, sag * 0.3)), p + d * L_ - Vector((0, 0, sag))]
        for v in q: v.z = max(v.z, 0.12)
        P.tube(q, [w, w * 0.9, w * 0.35], P.m("straw1" if g.random() < 0.6 else "straw2"), 3, caps=False, vlen=30)
    for k in range(430):          # round the foot and the sides
        t = g.uniform(0, 1); o = outline(t, -0.7); z = g.uniform(0.5, 11.5); nrm = Vector((o.x / W, o.y / L, 0)).normalized(); side = Vector((-nrm.y, nrm.x, 0)); blade((o.x, o.y, z), side * g.choice((-1, 1)) * g.uniform(0.7, 1.4) + nrm * g.uniform(0.12, 0.5) + Vector((0, 0, g.uniform(-0.45, 0.45))), g.uniform(4, 8), g.uniform(0.17, 0.27), g.uniform(0, 1.2))
    for k in range(330):          # the head end
        x, y = g.uniform(-14.5, 14.5), g.uniform(13.5, 23); blade((x, y, top(x, y) - 0.1), (g.normal(0, 1), g.normal(0, 0.8), g.uniform(-0.05, 0.28)), g.uniform(4, 8), g.uniform(0.17, 0.27), g.uniform(0, 1.0))
    # blanket: lies on the straw, hangs over the two sides and the foot end
    X0, X1, Y0, Y1 = -W / 2 - 3.2, W / 2 + 3.2, -L / 2 - 3.2, 14.6; nx, ny = 48, 60; bl = P.m("blanket")
    def drape(u, v, off):
        x = X0 + (X1 - X0) * u; y = Y0 + (Y1 - Y0) * v; e = 0.5 * math.sin(5 * tau * v + f[4]) + 0.35 * math.sin(3 * tau * u + f[5]); hx = W / 2 - 0.9; hy = L / 2 - 0.9; dx = max(0, abs(x) - hx); dy = max(0, -hy - y); z = top(max(-hx, min(hx, x)), max(-hy, min(y, 11.0))) + 0.55 + 0.28 * math.sin(x * 0.33 + f[6]) * math.sin(y * 0.28 + f[7])
        if dx > 0: z -= dx * 1.25 + (0.25 * e if dx > 2 else 0); x = math.copysign(hx + 1.15 * math.sin(min(1.45, dx)) + 0.25 * math.sin(y * 0.9 + f[2]) * min(1, dx / 2), x)
        if dy > 0: z -= dy * 1.25 + (0.25 * e if dy > 2 else 0); y = -hy - 1.15 * math.sin(min(1.45, dy)) - 0.25 * math.sin(x * 0.9 + f[3]) * min(1, dy / 2)
        if v > 0.93: z += 0.55 * math.sin(math.pi * (v - 0.93) / 0.07)      # turned over hem at the head
        return Vector((x, y, z + off))
    A = [[drape(i / nx, j / ny, 0.0) for i in range(nx + 1)] for j in range(ny + 1)]; U = [[(i / nx * 2.4, j / ny * 2.7) for i in range(nx + 1)] for j in range(ny + 1)]; P.grid(A, U, bl)
    ed = [(0, i) for i in range(nx)] + [(j, nx) for j in range(ny)] + [(ny, i) for i in range(nx, 0, -1)] + [(j, 0) for j in range(ny, 0, -1)]; ed.append(ed[0])
    P.grid([[A[j][i] * 1.0 - Vector((0.028 * A[j][i].x, 0.02 * A[j][i].y, 0.5 if 0 < i < nx or j == ny else 0.1)) for j, i in ed], [A[j][i] for j, i in ed]], [[U[j][i] for j, i in ed]] * 2, bl)
    return P.done(sharp=60)
add(bed())

add(HP.plank_block("Plank_Chest", 32, 32, 32, "x", 5, 4, seed=11).done())
add(HP.plank_block("Plank_Bench_5", 80, 16, 16, "x", 9, 2, seed=12).done())
def cloth(P):
    p = HP.weave_paint(26, 26, (150, 152, 150), (112, 116, 118), (206, 186, 78), 20, 3, 1.3, 1.1, 0.3, (236, 214, 120)); HP.cloth_patch(P, P.custom(material("Table_cloth", p.c, 0.92)), -13, 13, -13, 13, 16.02, 0.3)
add(HP.plank_block("Low_Table", 32, 32, 16, "x", 6, 2, seed=14, cloth=cloth).done())

def stones(P, W, z, y):
    P.blob((-W * 0.30, y, z + 1.9), 3.3, "darkstone", (1.25, 0.95, 0.7), lump=0.12, flat=True); P.blob((-W * 0.06, y - 1, z + 1.4), 2.2, "stone", (1.0, 0.9, 0.85), lump=0.14, flat=True)
    P.blob((W * 0.14, y, z + 1.8), 3.2, "darkstone", (1.2, 0.95, 0.72), lump=0.12, flat=True); P.blob((W * 0.36, y - 1, z + 1.4), 2.2, "stone", (1.05, 0.9, 0.8), lump=0.14, flat=True)
add(HP.log_shelf("Low_Shelf_3", 48, 16, (2.4,), contents=((2.4, stones),), seed=21))
add(HP.log_shelf("Low_Shelf_1", 16, 16, (2.4,), contents=((2.4, lambda P, W, z, y: HP.bottle(P, 2.0, y, z, "yellow", 7.0, 1.9)),), seed=22))

# ---------- jar: approved outline, painted as drawn (dark lip, red band on the shoulder, light clay, grey foot with a ragged edge) ----------
def jar():
    J = F.JAR; out = [(6.2, 0.0), (7.0, 0.6), (7.7, 1.05)] + [(r, z) for z, r in J["prof"][2:-1]]; out = [out[0]] + [((a[0] + 2 * b[0] + c[0]) / 4, b[1]) for a, b, c in zip(out, out[1:], out[2:])] + [out[-1]]
    zt = J["prof"][-1][0]; ro = J["prof"][-2][1]; ri = 3.6; w = (ro - ri) / 2; lip = [((ro + ri) / 2 + w * math.cos(math.pi * k / 8), zt - 0.8 + 0.8 * math.sin(math.pi * k / 8)) for k in range(1, 8)]; ins = [(ri, zt - 1.2), (ri - 0.2, zt - 4.0), (ri + 0.9, zt - 6.0), (5.6, zt - 9.0), (0, zt - 9.2)]
    n, m = 512, 512; v, u = np.mgrid[0:n, 0:m] / n; z = v * 23 / 0.9; p = Paint(23 / 0.9, 23 / 0.9, (196, 150, 104), 20.04, 0.07, 6); c = p.c[:n, :m]; c = np.pad(c, ((0, n - c.shape[0]), (0, m - c.shape[1]), (0, 0)), "edge")
    def put(mask, col): nonlocal_c[0] = nonlocal_c[0] * (1 - mask[..., None]) + np.array(col, float) * (c / np.array([196., 150., 104.])) * mask[..., None]
    nonlocal_c = [c.copy()]; soft = lambda d: np.clip(0.5 - d / 0.25, 0, 1); a = tau * u; edge = 6.6 + 0.9 * np.abs((u * 14 % 1) * 2 - 1) + 0.35 * np.sin(5 * a) + 0.2 * np.sin(31 * a)
    put(soft(z - edge), (112, 108, 104)); put(soft(z - edge + 3.2), (74, 72, 74)); put(soft(np.abs(z - 12.6 - 0.12 * np.sin(6 * a)) - 0.62), (176, 26, 20)); put(soft(np.abs(z - 14.3 - 0.1 * np.sin(5 * a)) - 0.16), (120, 60, 30)); put(soft(15.6 - z), (92, 88, 88)); put((v > 0.955).astype(float), (30, 24, 20))
    c2 = nonlocal_c[0] * (1 + 0.035 * np.sin(z * 9 + 0.6 * np.sin(3 * a)))[..., None]                       # turning marks
    P = Piece("Jar", 3); pr = [(0, 0)] + out + lip + ins; vs = [0.0] + [z * 0.9 / 23 for r, z in out] + [0.91 + 0.004 * k for k in range(7)] + [0.945, 0.96, 0.97, 0.98, 0.995]
    P.lathe((0, 0, 0), pr, P.custom(material("Jar_clay", c2, 0.55)), 48, vs); return P.done(sharp=60)
add(jar())

# ---------- sack: filled belly, tied neck leaning over, open mouth ----------
def sack():
    P = Piece("Sack", 7); T = lambda deg, az=0.6: Matrix.Rotation(math.radians(deg), 3, Vector((-math.sin(az), math.cos(az), 0))); d = Vector((math.cos(0.6), math.sin(0.6), 0))
    fold = lambda R, k, s=0.0: (lambda a: R * (1 + 0.012 * math.sin(3 * a + 1) + 0.02 * math.sin(2 * a)) + k * (math.cos(9 * a + 0.8 * math.sin(2 * a) + s) * 0.75 + 0.3 * math.cos(5 * a + 1)))
    I = [((0, 0, 0), 0.05, None), ((0, 0, 0), 6.6, None), ((0, 0, 0.35), 8.0, None), ((0, 0, 2.0), fold(9.2, 0.0), None), ((0, 0, 4.6), fold(9.7, 0.05), None), ((0, 0, 7.6), fold(9.3, 0.1), None), ((0, 0, 10.4), fold(8.2, 0.25), None), (d * 0.5 + Vector((0, 0, 12.8)), fold(6.6, 0.45), T(8)), (d * 1.3 + Vector((0, 0, 14.6)), fold(4.9, 0.6), T(16)), (d * 2.2 + Vector((0, 0, 15.9)), fold(3.6, 0.5), T(24))]
    top = [(d * 3.1 + Vector((0, 0, 17.0)), fold(3.5, 0.45), T(30)), (d * 4.1 + Vector((0, 0, 18.1)), fold(4.4, 0.5), T(34)), (d * 5.0 + Vector((0, 0, 19.3)), fold(5.2, 0.55), T(37)), (d * 5.6 + Vector((0, 0, 20.1)), fold(5.5, 0.6), T(38))]; lip = [(d * 5.75 + Vector((0, 0, 20.25)), fold(5.25, 0.6), T(38)), (d * 5.5 + Vector((0, 0, 19.9)), fold(4.95, 0.6), T(38))]
    P.rings(I + top + lip, "sack", 54); P.rings([lip[-1], (d * 4.2 + Vector((0, 0, 18.2)), fold(3.8, 0.45), T(34)), (d * 3.2 + Vector((0, 0, 17.0)), 0.05, T(30))], "shade", 54)
    for k, (c, R, t) in enumerate(((d * 2.35 + Vector((0, 0, 16.05)), 3.95, T(25)), (d * 2.85 + Vector((0, 0, 16.7)), 3.95, T(28)))):
        fr = fold(R, 0.35); P.tube([c + t @ Vector((fr(a) * math.cos(a), fr(a) * math.sin(a), 0)) for a in np.linspace(0, tau, 37)[:-1]], 0.42, P.m("rope"), 7, closed=True, vlen=4)
    s = Vector((0.3, -1, 0)).normalized(); b = d * 2.6 + Vector((0, 0, 16.2)) + s * 4.1; P.blob(b, 0.85, "rope", n=10, m=7)
    for q in (0.0, 1.1): P.tube(G.smooth_path([b, b + s * 1.6 + Vector((q - 0.4, 0, -1.6)), b + s * 3.0 + Vector((q * 1.4 - 0.5, 0, -4.6 + q))], 5), 0.36, P.m("rope"), 7, vlen=4)
    return P.done(sharp=60)
add(sack())

# ---------- fire pit: a square of round stones, ashes, sticks, the iron pot ----------
def pit():
    P = Piece("Fire_Pit", 31); g = P.rng; S = 13.5
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)): P.blob((sx * S, sy * S, 2.7), 4.3, "stone", (1.05, 1.0, 0.85), 18, 11, 0.10, True)
    for k in range(4):
        for t in (-0.36, 0.36): M = Matrix.Rotation(tau * k / 4, 3, "Z"); p = M @ Vector((t * S + g.uniform(-.3, .3), S * 0.98 + g.uniform(-.4, .4), 0)); P.blob((p.x, p.y, 2.0), 3.2 + g.uniform(-.2, .3), "darkstone" if (k + (t > 0)) % 2 else "stone", (1.05, 1.0, 0.82), 16, 10, 0.12, True)
    n = 40; rows = [[Vector((r * math.cos(tau * j / n), r * math.sin(tau * j / n), 0.12 + h + 0.25 * h * math.sin(7 * tau * j / n + r))) if r else Vector((0, 0, 1.4)) for j in range(n + 1)] for r, h in ((12.8, 0.0), (10.5, 0.7), (7.5, 1.2), (4.0, 1.4), (0.02, 1.4))]; P.grid(rows, [[(p.x / 24 + .5, p.y / 24 + .5) for p in r] for r in rows], P.m("ash"))
    for k in range(26): a = g.uniform(0, tau); r = g.uniform(6.2, 10.2); P.blob((r * math.cos(a), r * math.sin(a), 1.2), g.uniform(0.45, 0.95), "ember" if k % 3 else "darkstone", (1.2, 0.9, 0.8), 8, 6, 0.15)
    for k in range(13):
        a = tau * k / 13 + g.uniform(-.12, .12); q = lambda r, z, o: Vector((r * math.cos(a + o), r * math.sin(a + o), z)); o = g.uniform(-.2, .2); P.tube([q(4.8, 2.9, 0), q(8, 2.0, o * 0.5), q(11.0 + g.uniform(-.8, .8), 1.5, o)], [0.5, 0.62, 0.55], P.m("tan" if k % 2 else "dark"), 7, vlen=20)
    c = (0, 0, 1.6); P.lathe(c, [(0, 0), (2.6, 0.1), (4.8, 1.2), (6.1, 3.2), (6.4, 5.2), (6.0, 6.9), (5.6, 7.5), (6.2, 8.0), (6.5, 8.5), (6.3, 9.0), (5.7, 9.0), (5.4, 8.6), (5.5, 7.2), (5.2, 6.6)], P.m("iron"), 40); P.lathe(c, [(5.45, 6.9), (3, 7.05), (0, 7.1)], P.m("soup"), 32)
    for s in (-1, 1): P.tube([Vector((s * (6.1 + 1.6 * math.sin(t)), 2.0 * math.cos(t), 8.6 + 0.6 * math.sin(t))) for t in np.linspace(0, math.pi, 9)], 0.42, P.m("iron"), 7)
    for k in range(6): a = g.uniform(0, tau); r = g.uniform(0.8, 3.8); P.blob((r * math.cos(a), r * math.sin(a), 8.7), 0.8, ("yellow", "ember", "white")[k % 3], (1.1, 0.9, 0.7), 8, 6, 0.1)
    return P.done(sharp=60)
add(pit())
G.group_sheet(objs, "gruppe", 330, (1900, 900), ((0, 30), (60, 25), (180, 30)), rows=2, gap=9)

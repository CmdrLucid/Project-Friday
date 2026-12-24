"""THINGS OF THE HOUSES OF GUMI that Massan does not have (2026-12-23, rooms 604 605 606, tileset 8).   python3 remake/tools/build_asset.py gumi_things   (ONLY=Name)
Bunk_Bed    room 604: two straw beds one above the other in a frame of boards on four posts, 32 x 48, lying surface 48 high (= height map); built like Straw_Bed, head at +y
Bunk_Ladder its ladder.  Rungs 5 apart from 5 to 45, the plane of the rungs is the origin: that is where the hands and boots of Nigel's clips ClimbUp / ClimbDown hold (recipes/nigel/climb01.py: pitch 5, rungs 8.05 before him),
            drawn are six wider ones.  Rails a little closer than in climb01 (the gap between the two boxes is 16 wide)
Shelf_48    room 605, as Shelf (32) but three cells wide;  Low_Shelf_2 room 606;  Mat_64x48 room 604, Mat_32x48 room 606
Idol_Stone  item $31 (entity 241, lies on the shelf of 605): the stone head of a demon, drawn on the item icon (sprite graphic $23): domed skull with two horns, red eyes, teeth, on a rough stone foot; 16 wide, 17 high
Fronts look to -y, z 0 = floor."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G, homeprops as HP
from gameprop import Paint, material
from homeprops import Piece, tau
from joinery import plain, own
from sculptkit import Clay
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; V3 = Vector; ONLY = os.environ.get("ONLY", ""); objs = []

def bunk():
    P = Piece("Bunk_Bed", 17); X, Y = 16.0, 24.0
    HP.straw_bed("", 30.0, 46.0, 0.0, 0, 0.0, 1.25, P, fine=.5, wild=.4); HP.straw_bed("", 33.2, 49.2, 33.6, 0, 1.3, 0.55, P, fine=.6, wild=.62)
    for sx in (-1, 1):
        for sy in (-1, 1): a, b = sorted((sx * (X - 3.4), sx * X)); c, d = sorted((sy * (Y - 3.4), sy * Y)); P.board(a, b, c, d, 0, 46.0, "tan", "z", .6)
    for z0, z1, n in ((0.1, 12.6, 2), (31.0, 46.2, 2)):         # the two boxes of boards
        for k in range(n):
            a, b = z0 + (z1 - z0) * k / n + .08, z0 + (z1 - z0) * (k + 1) / n - .08
            for s in (-1, 1):
                q = sorted((s * (X + .1), s * (X + 1.2))); P.board(q[0], q[1], -Y - .9, Y + .9, a, b, "dark", "y", .35, .15); q = sorted((s * (Y + .1), s * (Y + 1.2))); P.board(-X - .1, X + .1, q[0], q[1], a, b, "dark", "x", .35, .1)
                for y in (-Y + 1.7, Y - 1.7):
                    for t in (.3, .7): P.blob((s * (X + 1.2), y, a + (b - a) * t), .38, "iron", (.5, 1, 1), 8, 5)
    P.boards("y", -Y, Y, 6, (-X, X), 30.6, 32.0, "tan")          # what the upper bed lies on, seen from below
    return P
def ladder():
    P = Piece("Bunk_Ladder", 23); w = 7.65
    for s in (-1, 1):
        P.board(s * w - .8, s * w + .8, -1.05, 1.05, 0, 55.5, "orange", "z", .5); P.blob((s * w, 0, 55.4), .86, "orange", (.93, 1.2, .55), 14, 8)
        for z in (2.2, 52.5): P.box(s * w - .9, s * w + .9, -1.15, 1.15, z - .6, z + .6, .15, P.m("iron"))
    for n in range(1, 10):
        P.tube([V3((-w, 0, 5.0 * n)), V3((w, 0, 5.0 * n))], .52, P.m("tan"), 12, vlen=20)
        for s in (-1, 1): P.blob((s * w, -1.06, 5.0 * n), .3, "iron", (1, .5, 1), 8, 5)
    return P
def stones(P, W, z, y):
    P.blob((-W * .28, y, z + 1.9), 3.2, "darkstone", (1.25, .95, .7), lump=.12, flat=True); P.blob((W * .02, y - 1, z + 1.4), 2.2, "stone", (1.0, .9, .85), lump=.14, flat=True); P.blob((W * .30, y, z + 1.6), 2.9, "red", (1.1, .95, .72), lump=.16, flat=True)
def low3(P, W, z, y): stones(P, 28, z, y - .5); P.blob((-20, y, z + 1.7), 2.8, "stone", (1.1, .9, .75), lump=.14, flat=True); P.blob((19, y, z + 1.8), 3.1, "darkstone", (1.2, .95, .72), lump=.12, flat=True)
def up3(P, W, z, y): HP.bowl(P, -14, y - 1, z); HP.bowl(P, 5, y - 1, z); HP.bottle(P, -4.6, y, z, "red", 5.0, 1.2); HP.bottle(P, 14.0, y, z, "yellow", 6.2, 1.6)
def shelf3(): P = HP.log_shelf("Shelf_48", 48, 34, (2.4, 17.0), contents=((2.4, low3), (17.0, up3)), seed=33, build=False); return P
def low2(): return HP.log_shelf("Low_Shelf_2", 32, 16, (2.4,), contents=((2.4, stones),), seed=34, build=False)
ST = ((126, 92, 46), (112, 108, 30), (204, 196, 88))              # the straw mats of recipes/massan_inn_church.py
def mat_(name, w, d, seed):
    P = Piece(name, seed); s = P.custom(material(name + "_weave", HP.weave_paint(w, d, *ST, 16, seed, 2.4, .9, .4, None).c, .95)); HP.cloth_patch(P, s, -w / 2, w / 2, -d / 2, d / 2, .02, .4, .08, int(w / 2), int(d / 2), seed); return P

def idol():
    P = Piece("Idol_Stone", 41); c = Clay(); b, t = c.blob, c.tube; X = lambda s, x, y, z: V3((s * x, y, z))
    # foot: a rough ring of stone, two shoulders like folded claws round it
    c.lathe((0, 0, 0), [(.02, 0), (6.3, 0), (7.2, .7), (7.0, 2.0), (5.6, 3.2), (.02, 3.6)], 36, wob=None); b((0, .4, 3.4), 4.6, (1.15, 1, .62))
    for s in (-1, 1):
        t([X(s, 6.6, 2.6, 2.6), X(s, 7.3, -.4, 3.5), X(s, 6.0, -3.6, 3.3), X(s, 3.0, -5.6, 2.5)], [1.5, 1.9, 1.7, 1.1], smooth=5); b(X(s, 6.9, .6, 4.6), 1.7, (1, 1.2, .8))
        t([X(s, 5.0, -4.4, 3.8), X(s, 4.4, -5.9, 1.4)], [.8, .55])
    t([V3((0, .6, 3)), V3((0, .2, 7))], [3.5, 3.0])
    # skull: domed, brows drawn down to the nose, deep sockets, cheek bones, muzzle with teeth
    b((0, .8, 11.6), 4.9, (1.0, 1.05, .93)); b((0, -2.0, 9.4), 3.3, (1.0, .9, .9)); b((0, -3.4, 7.2), 2.4, (1.12, .85, .95)); t([V3((0, -4.2, 12.8)), V3((0, -4.9, 9.4))], [1.05, .62])
    for s in (-1, 1):
        t([X(s, 4.7, -2.3, 12.4), X(s, 2.6, -4.3, 11.4), X(s, .5, -4.9, 10.3)], [.95, 1.0, .75], smooth=4)                # brow
        t([X(s, 4.6, -.6, 9.6), X(s, 3.9, -3.1, 8.3), X(s, 2.2, -4.6, 7.5)], [1.05, 1.05, .7], smooth=4); b(X(s, 4.3, .8, 8.6), 1.7, (.7, 1.2, 1.2))
        # horns: out of the temple, forward and aside, then up to a sharp point
        t([X(s, 3.7, .3, 13.0), X(s, 6.3, -.5, 13.3), X(s, 8.4, -1.4, 14.4), X(s, 9.6, -2.0, 16.4), X(s, 9.9, -2.2, 18.6)], [2.1, 1.75, 1.2, .7, .18], smooth=6)
        for k in range(3): u = k / 3; q = X(s, 5.0 + 2.2 * u, -.2 - .8 * u, 13.15 + .7 * u); r = 2.05 - .55 * u; t([q + V3((0, r * math.cos(a), r * math.sin(a))) for a in np.linspace(0, tau, 13)], .26, 6)
    t([V3((0, 4.6, 9)), V3((0, 5.2, 12)), V3((0, 2.6, 15.6)), V3((0, -1.8, 15.9)), V3((0, -3.8, 13.6))], [.5, .75, .8, .7, .4], smooth=6)      # ridge over the skull
    def stone():
        p = Paint(16, 16, (116, 140, 142), 16, .06, 8); n1, n2 = p.noise(2.6), p.noise(.8); p.c = p.c * (1 + .05 * n1 + .08 * n2)[..., None]; w = np.clip(n1 * .8 - .25, 0, 1)[..., None]; p.c = p.c * (1 - w * .12) + np.array([74., 62., 104.]) * w * .12
        return material("idol_stone", p.c, .62, normal=n2 * .6)
    c.into(P, own(P, "idol_stone", stone), .26, 3, 7000)
    dk = plain(P, "idol_dark", (16, 12, 24), .9, 0, .1, 3); red = plain(P, "idol_eye", (236, 24, 6), .3, 0, .03, 4, glow=((255, 22, 4), 1.1)); bone = plain(P, "idol_tooth", (206, 210, 206), .5, 0, .06, 5)
    for s in (-1, 1):
        P.blob(X(s, 2.35, -4.02, 9.85), 1.35, dk, (1.15, .62, .82), 16, 10); P.blob(X(s, 2.3, -4.62, 9.75), .72, red, (1.35, .55, .75), 14, 9)
        P.blob(X(s, .55, -5.35, 8.15), .72, dk, (.85, .62, 1.35), 12, 8)
    for k in range(6): x = -1.75 + .7 * k; P.blob((x, -5.35 + .10 * x * x, 6.15 if k not in (0, 5) else 6.0), .42, bone, (.72, .7, 1.25 if k not in (0, 5) else 1.9), 10, 7)
    return P

def totem():
    """stone figure that stands twice in the row of trees on the square of Gumi (601, cells 13,25 and 13,29; user 2026-12-24: 'da fehlen die Felsstatuen'): drawn 48 pixels high = 41 units.  From below: a coiled
    round foot with a spiral on its front, a waist, a thick collar, a demon's head with its mouth wide open, slanted white eyes under heavy brows, a crown of spikes and pointed fins behind the cheeks"""
    P = Piece("Stone_Totem", 77); c = Clay(); b, t = c.blob, c.tube; X = lambda s, x, y, z: V3((s * x, y, z))
    c.lathe((0, 0, 0), [(.02, 0), (5.4, 0), (7.0, 1.6), (7.7, 5.0), (7.2, 8.4), (5.4, 10.8), (3.9, 12.2), (3.7, 13.2), (.02, 13.4)], 36)
    spiral = [V3((r * math.cos(a), -7.75 + .068 * (r * math.cos(a)) ** 2 + .040 * (r * math.sin(a)) ** 2, 5.6 + r * math.sin(a))) for a, r in [(math.pi * .5 + k * .33, 5.4 - k * .215) for k in range(23)]]; t(spiral, [1.15 - .02 * k for k in range(23)], 10)
    for s in (-1, 1): t([X(s, 5.2, -3.6, 9.6), X(s, 7.0, .4, 8.4), X(s, 5.2, 4.6, 6.8)], [.8, 1.2, .7], smooth=5)
    # collar: two thick rolls, the lower one open in front like a bib
    t([V3((5.3 * math.cos(a), 4.9 * math.sin(a), 15.0 + .9 * math.sin(a))) for a in np.linspace(0, tau, 25)], 1.75, 10); t([V3((4.6 * math.cos(a), 4.3 * math.sin(a), 18.0 + 1.2 * math.sin(a))) for a in np.linspace(0, tau, 25)], 1.45, 10); t([V3((0, .4, 12)), V3((0, .3, 20))], [3.9, 4.2])
    # head: back of the skull, upper jaw pushed forward, lower jaw hanging
    b((0, 1.4, 26.6), 6.3, (1.02, .98, 1.02)); b((0, -2.6, 27.6), 4.9, (1.12, 1.0, .74)); b((0, -4.6, 26.4), 3.3, (1.35, .95, .62)); t([X(-1, 4.6, 1.0, 21.4), V3((-3.4, -4.2, 20.6)), V3((0, -6.6, 20.2)), V3((3.4, -4.2, 20.6)), X(1, 4.6, 1.0, 21.4)], [1.7, 1.55, 1.7, 1.55, 1.7], smooth=6)
    t([V3((0, -6.2, 29.6)), V3((0, -7.7, 27.6))], [1.3, 1.5])                                  # nose
    for s in (-1, 1):
        t([X(s, 6.0, -1.4, 31.4), X(s, 3.6, -5.2, 30.6), X(s, .8, -6.4, 28.9)], [1.05, 1.35, 1.0], smooth=5)           # brow, drawn down to the nose
        t([X(s, 5.9, .4, 27.0), X(s, 5.0, -3.4, 25.2), X(s, 2.6, -6.4, 25.0)], [1.4, 1.35, 1.1], smooth=5); t([X(s, 5.6, .6, 26), X(s, 5.0, .2, 21.6)], [1.7, 1.6])
        # fins behind the cheeks: three points one above the other, long and swept back
        for z, L, w, up in ((22.6, 5.6, 1.35, .6), (27.4, 7.2, 1.55, 2.6), (31.8, 5.8, 1.35, 4.8)): t([X(s, 4.4, 1.6, z), X(s, 4.4 + L * .55, 2.6, z + up * .45), X(s, 4.4 + L, 4.0, z + up)], [w, w * .72, .16], smooth=5)
        # crown of spikes
        for x, y, z, h, w in ((2.6, -1.8, 32.0, 6.4, 1.45), (4.6, 1.8, 31.4, 5.0, 1.25)): t([X(s, x, y, z - 1.5), X(s, x + .5, y + .5, z + h * .5), X(s, x + 1.1, y + 1.6, z + h)], [w, w * .7, .15], smooth=5)
    t([V3((0, -1.6, 31.2)), V3((0, -1.2, 36.0)), V3((0, .6, 41.0))], [1.9, 1.35, .16], smooth=6); t([V3((0, 3.4, 31.0)), V3((0, 4.2, 35.0)), V3((0, 5.8, 38.4))], [1.6, 1.0, .16], smooth=5)
    def stone():
        p = Paint(32, 32, (132, 148, 148), 12, .06, 18); n1, n2, n3 = p.noise(5.0), p.noise(1.8), p.noise(.6); p.c = p.c * (1 + .10 * n1 + .08 * n2 + .05 * n3)[..., None]; w = np.clip(n1 * .9 + n2 * .4 - .35, 0, 1)[..., None]; p.c = p.c * (1 - w * .35) + np.array([84., 104., 84.]) * w * .35
        return material("totem_stone", p.c, .8, normal=(n2 * .8 + n3 * .5))
    c.into(P, own(P, "totem_stone", stone), .34, 3, 5200)
    dk = plain(P, "idol_dark", (16, 12, 24), .9, 0, .1, 3); eye = plain(P, "totem_eye", (226, 230, 222), .5, 0, .05, 6); bone = plain(P, "totem_tooth", (214, 218, 212), .5, 0, .06, 7)
    P.blob((0, -3.4, 22.9), 2.6, dk, (1.45, 1.15, .78), 18, 10)                                 # the open mouth
    for s in (-1, 1):
        P.tube([X(s, 1.3, -6.75, 28.0), X(s, 2.9, -6.65, 28.75), X(s, 4.8, -5.35, 29.7)], [.35, 1.35, .35], dk, 12); P.tube([X(s, 1.7, -7.25, 28.1), X(s, 2.9, -7.2, 28.7), X(s, 4.3, -6.15, 29.4)], [.2, .95, .2], eye, 12)
        for x, h in ((3.0, 2.6), (1.1, 1.5)): P.tube([X(s, x, -5.6 + .12 * x * x, 24.6), X(s, x, -5.8 + .12 * x * x, 24.6 - h)], [.62, .08], bone, 8)
        for x, h in ((2.1, 1.9), (3.7, 1.4)): P.tube([X(s, x, -5.4 + .16 * x * x, 21.1), X(s, x, -5.6 + .16 * x * x, 21.1 + h)], [.55, .08], bone, 8)
    return P

L = {"Stone_Totem": totem, "Bunk_Bed": bunk, "Bunk_Ladder": ladder, "Shelf_48": shelf3, "Low_Shelf_2": low2, "Mat_64x48": lambda: mat_("Mat_64x48", 62, 46, 15), "Mat_32x48": lambda: mat_("Mat_32x48", 31, 47, 16), "Idol_Stone": idol}
for n, f in L.items():
    if ONLY and n not in ONLY.split(","): continue
    P = f(); o = P.build(46); G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "gumi" if not ONLY else "probe", float(os.environ.get("WIDE", "190")), (2000, 1250), (tuple(float(v) for v in os.environ.get("TURN", "35,22").split(",")),), samples=16, gap=6, rows=2 if not ONLY else 1)

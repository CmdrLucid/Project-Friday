"""PIECES OF THE SWAMP SHRINE (rooms 0..30): walls, floors, stone, wood, carpet, torch.   python3 remake/tools/build_asset.py shrine_kit   (ONLY=Name[,Name])
Everything is built by lib/shrinekit.py (there: how it was measured); here the ready pieces: they stand with the wall face at y = 0 (looks to -y), floors with their middle at the origin."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece
from mathutils import Matrix, Vector
G.start(); G.SMALL = True
import shrinekit as S
V3 = Vector; ONLY = [n for n in os.environ.get("ONLY", "").split(",") if n]; R = S.RAGS; marks = {}

def frame(P, w, posts=True, foot=True):
    if posts: [S.post(P, x, 0, 80) for x in (-w / 2 - 8, w / 2 + 8)]
def wall(name, w, red=(), windows=(), seed=1, posts=True):
    P = Piece(name, seed); frame(P, w, posts); S.beam(P, -w / 2, w / 2, 0, seed=seed); S.beam(P, -w / 2, w / 2, 64, seed=seed + 1); S.field(P, -w / 2, w / 2, 16, 64, windows=[(x, 26) for x in windows])
    for k, (a, b, kind) in enumerate(red): S.rags(P, a, b, 64.4, R[kind], seed=seed * 7 + k)
    return P
def wall_post(): P = Piece("Wall_Post", 2); S.post(P, 0, 0, 80); return P
def wall_torch():
    P = Piece("Wall_Post_Torch", 3); S.post(P, 0, 0, 80); marks[P.name] = [("Fire", S.torch(P, 0, 26), 6.5)]; return P
def wall_arch(): P = Piece("Wall_Arch", 4); frame(P, 32); S.arch(P, 0, 0); S.beam(P, -16, 16, 64); return P
def wall_deep():
    P = Piece("Wall_Deep", 5); [S.post(P, x, -64, 80, mid=(0,), foot=True) for x in (-40, 40)]; S.beam(P, -32, 32, 0); S.beam(P, -32, 32, 64, seed=2); S.field(P, -32, 32, 16, 64, windows=[(-8, 26), (8, 26)]); S.rags(P, -32, 0, 64.4, R["left"], seed=4); S.rags(P, 0, 32, 64.4, R["right"], seed=5)
    S.slats(P, -32, 32, -32, 0); S.beam(P, -32, 32, -48, seed=3); S.field(P, -32, 32, -64, -48); return P
def floor(): P = Piece("Floor_128", 6); S.slabs(P, [(-64, -64, 64, 64)]); return P
def floor_grooves(): P = Piece("Floor_Grooves", 7); S.slabs(P, [(-96, -64, 96, 64)]); S.grooves(P, -92, -60, 92, 60); return P
def pit():
    P = Piece("Pit_Edge", 8); S.slabs(P, [(-48, -48, 48, 0)]); S.drop(P, 96, -48, 0, Matrix.Translation((-48, 0, 0))); return P
def block(): P = Piece("Stone_Block_48", 9); S.block(P, -24, -24, 24, 24, 0, 48); return P
def column(): P = Piece("Stone_Block_16", 10); S.block(P, -8, -8, 8, 8, 0, 48); return P
def spikes(): P = Piece("Spikes_64", 11); S.spikes(P, -32, -32, 32, 32); return P
def ledge():
    """broken rest of a floor in the corner (rooms 14, 26, 29)"""
    P = Piece("Floor_Broken", 12); g = P.rng
    for j in range(5):
        n = 5 - j if j else 5
        for i in range(n):
            w = 16 if i < n - 1 else g.uniform(8, 13); S.slab(P, 16 * i + .3, 16 * j / 1.6 + .3, 16 * i + w - .3, 16 * (j + 1) / 1.6 - .3, g.uniform(-.1, .1), S.slabstone(P, i + j)); r = 0
            c = V3((16 * i + w / 2, -(j + .5) * 10, -.6)); d = g.uniform(6, 12) * (1 if i < n - 1 else .55); P.blob((c.x, c.y, -d * .55), 1.0, S.blockstone(P, i), (w * .56, 5.8, d * .55), 8, 5, .22)
    return P
def platform(name, w, d, h, along="x"): P = Piece(name, w + d); S.platform(P, -w / 2, -d / 2, w / 2, d / 2, 0, h, along); return P
def stairs(): P = Piece("Log_Stairs", 14); S.stairs(P, -40, -16, 5, 16); return P
def stair_top(): P = Piece("Log_Stairs_Top", 15); S.stairs(P, -8, -16, 1, 12); return P
def walkway(): P = Piece("Walkway_128", 16); S.walkway(P, -64, -16, 64, 16, 0); return P
def deck():
    P = Piece("Deck_Broken", 17); A = [(x, y) for x in range(-4, 0) for y in range(-3, 1)] + [(0, y) for y in range(-2, 0)]; B = [(x, y) for x in range(0, 4) for y in range(0, 3)] + [(-1, 1), (-2, 1), (-1, 2)]; S.deck(P, A, 0, "x", 3); S.deck(P, [c for c in B], -.4, "y", 4)
    for x, y in ((-52, 20), (-20, 34), (20, -34), (52, -20)): P.tube([V3((x * .6, y * .6, -3)), V3((x, y, -34))], 1.3, S.logdark(P), 7, vlen=32)
    for y in (-26, 0, 24): S.log(P, (-60, y, -5), (60, y, -5), 2.6, S.logdark(P))
    return P
def stand(): P = Piece("Plank_Stand", 18); S.deck(P, [(-1, -1), (0, -1), (-1, 0), (0, 0)], 16, "x", 6, 1.0); [P.box(x - 1.4, x + 1.4, y - 1.4, y + 1.4, 0, 13.6, .4, S.logwood(P), "z", 32) for x in (-13, 13) for y in (-13, 13)]; [P.box(-13, 13, y - .8, y + .8, 9, 11, .3, S.logdark(P), "x", 32) for y in (-13, 13)]; [P.box(x - .8, x + .8, -13, 13, 9, 11, .3, S.logdark(P), "y", 32) for x in (-13, 13)]; return P
def altar():
    """the carpet stairs before the demon (room 2): three landings 16 apart"""
    P = Piece("Carpet_Altar", 19); z = (48, 32, 16)
    for k in range(3): S.platform(P, -40, -56 + 40 * k, 40, -16 + 40 * k, 0, z[k], "x")
    S.carpet(P, -36, 36, [(-56, 48), (-15.4, 48), (-15.4, 32), (24.6, 32), (24.6, 16), (65, 16), (65, .4), (74, .4)], [(-18, -38, 6), (12, -34, 5.5), (-24, 2, 5), (2, 10, 6), (22, -4, 5), (-8, 46, 6)]); return P
def carpet():
    P = Piece("Carpet_96", 20); S.carpet(P, -32, 32, [(-48, 0), (48, 0)], [(-10, -20, 6), (14, 6, 5), (-16, 26, 5.5)]); return P
def emblem(): P = Piece("Demon_Emblem", 21); S.emblem(P, 0, 0); return P
def splinter():
    P = Piece("Wood_Splinter", 22)
    for a, b, r in (((-3.4, -1.5, .7), (3.2, 1.6, .8), .7), ((-1.6, 1.8, .5), (2.6, .2, 1.4), .45)): P.tube([V3(a), V3(a).lerp(V3(b), .55), V3(b)], [r * .5, r, r * .25], S.logwood(P), 6, vlen=32)
    return P
L = {"Wall_Post": wall_post, "Wall_Post_Torch": wall_torch, "Wall_Field_64": lambda: wall("Wall_Field_64", 64, [(-32, 0, "left"), (0, 32, "corner_r")]), "Wall_Field_32": lambda: wall("Wall_Field_32", 32, seed=2), "Wall_Windows": lambda: wall("Wall_Windows", 80, [(-40, -8, "short"), (-8, 24, "short"), (24, 40, "corner_r")], (-16, 0, 16), 3),
     "Wall_Arch": wall_arch, "Wall_Deep": wall_deep, "Floor_128": floor, "Floor_Grooves": floor_grooves, "Pit_Edge": pit, "Stone_Block_48": block, "Stone_Block_16": column, "Spikes_64": spikes, "Floor_Broken": ledge,
     "Log_Platform_Low": lambda: platform("Log_Platform_Low", 80, 48, 16), "Log_Platform": lambda: platform("Log_Platform", 80, 48, 32), "Log_Stairs": stairs, "Log_Stairs_Top": stair_top, "Walkway_128": walkway, "Deck_Broken": deck, "Plank_Stand": stand, "Carpet_Altar": altar, "Carpet_96": carpet, "Demon_Emblem": emblem, "Wood_Splinter": splinter}
objs = {}
for n, f in L.items():
    if ONLY and n not in ONLY: continue
    P = f(); o = P.build(44); G.export(o, n, marks.get(n, ())); objs[n] = o
for o in objs.values(): z = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, max(0, -z))))      # for the pictures only: everything stands on the floor
def sheet(names, name, width, px=(1700, 900), views=((-12, 26),), rows=1):
    A = [objs[n] for n in names if n in objs]
    for o in objs.values(): o.hide_render = o not in A
    if A: G.group_sheet(A, name, width, px, views, 20, 10, (.10, .10, .11), rows)
sheet(["Wall_Field_64", "Wall_Arch", "Wall_Windows", "Wall_Post_Torch"], "wand", 330, views=((-20, 16),)); sheet(["Wall_Deep", "Floor_128", "Floor_Grooves"], "boden", 520); sheet(["Pit_Edge", "Stone_Block_48", "Stone_Block_16", "Spikes_64", "Floor_Broken", "Demon_Emblem", "Wood_Splinter"], "stein", 420)
sheet(["Log_Platform", "Log_Platform_Low", "Log_Stairs", "Log_Stairs_Top", "Plank_Stand"], "holz", 400); sheet(["Walkway_128", "Deck_Broken", "Carpet_Altar", "Carpet_96"], "holz2", 520)

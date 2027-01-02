"""Area 'klein' in Blender: build(g) is called by recipes/dungeon_rooms.py (through klein_rooms.py), rooms: lib/areas/klein.py.
803 .. 807  only floors, the very stone of the waterfall shrine (cavekit.py): a cave stands round them; ladders of iron; 806 the place with the mirror (measured on the picture: disc 12 x 40, middle x 407, y 113, steps of dark rock behind it, olive carpet)
532         as the tunnels of the woods (areas/ost.py)"""
import importlib.util, math, os
from mathutils import Matrix, Vector as V3
import cavekit as C, thieveskit as TK, gameprop as G
from joinery import own, plain, gold
HERE = os.path.dirname(os.path.abspath(__file__)); Rz = lambda a: Matrix.Rotation(a, 4, "Z")
def part(name):
    q = importlib.util.spec_from_file_location("area_" + name, os.path.join(HERE, name + ".py")); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m
def tunnel():
    """532: palette 15 = olive rock with yellow green moss, brown trodden floor"""
    import nolekit as K, numpy as np
    was, earth = TK.dress, K.earth_mat
    def dress():
        was(); K.EARTH, K.OCHRE, K.RED = np.array((70., 78, 30)), np.array((104., 104, 34)), np.array((44., 58, 28)); K.HOLLOW = np.array((12., 18, 6)); K.STONE = np.array((104., 96, 58)); K.MOSS, K.LEAF, K.LIGHT = np.array((112., 112, 34)), np.array((158., 152, 48)), np.array((190., 180, 92))
    TK.dress = dress
    def brown(P):
        def make():
            X, Y, t = K.grid(); c = np.array((114., 82, 34)) * (1 + .13 * t(18, 201) + .10 * t(6, 202) + .06 * t(1.4, 203) + .04 * t(.5, 204))[..., None]; b, w = K.dome(X, Y, 3.4, 205, .7); k = (b * np.clip((w - .8) / .08, 0, 1))[..., None]; c = c * (1 - .45 * k) + np.array((146., 116, 62)) * .45 * k
            return G.material("klein_brown", c, .96, normal=(.5 * t(6, 202) + .35 * t(1.4, 203) + 1.0 * k[..., 0]) * 1.3)
        return own(P, "klein_brown", make)
    K.earth_mat = K.floor_mat = brown; TK.dark = K.wall_mat
def cloth(P, S, rr, z):
    """olive carpet of any outline with one golden border"""
    s, g = S.cloth(P), gold(P); C_ = {(x, y) for a, b, c, d in rr for x in range(a, c) for y in range(b, d)}
    for x, y in C_:
        o = [(1.4 if q not in C_ else 0) for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))]; P.box(16 * x + o[0], 16 * x + 16 - o[1], -16 * y - 16 + o[3], -16 * y - o[2], z - .6, z + .75, .12, s, "x", 32)
        a0, b0, c0, d0 = 16 * x + (1.4 if o[0] else 0), 16 * x + 16 - (1.4 if o[1] else 0), 16 * y + (1.4 if o[2] else 0), 16 * y + 16 - (1.4 if o[3] else 0)
        if o[0]: P.box(a0 + .5, a0 + 1.7, -d0 - 0, -c0, z, z + .95, .1, g, "y", 16)
        if o[1]: P.box(b0 - 1.7, b0 - .5, -d0, -c0, z, z + .95, .1, g, "y", 16)
        if o[2]: P.box(a0, b0, -c0 - 1.7, -c0 - .5, z, z + .95, .1, g, "x", 16)
        if o[3]: P.box(a0, b0, -d0 + .5, -d0 + 1.7, z, z + .95, .1, g, "x", 16)
def build(g):
    ROOM = g["ROOM"]
    if ROOM == 532:
        import nolekit as K
        tunnel(); real = g["save"]
        def signed(P, marks=()):
            if P.name.endswith("_Floor"): K.tablet(P, Matrix.Translation((0, -176, 0)), 424, 80 + 22)      # the board he can read, over the ledge (cell 26, 11)
            real(P, marks)
        return part("ost").build(dict(g, save=signed))
    S = part("see"); T, D, H, real = S.T, g["D"], g["H"], g["save"]; face_, rim_ = C.stone_face, C.rim
    T.RIVER.update({805: ((38, 21), (0, 1))})
    C.rim = lambda P, a, b, z, seed=0, golden=False: rim_(P, a, b, z, seed, False)
    def save(P, marks=()):
        if P.name.endswith("_Floor"):
            if D["carpets"]: cloth(P, S, [q[:4] for q in D["carpets"]], D["carpets"][0][4])
            for l in D["ladders"]: M = Matrix.Translation((l["x"], -l["y"], 0)) @ Rz(math.pi / 2 if l["dir"][0] else 0); TK.ladder(P, M, 0, l["low"], min(l["top"], 240) + (12 if l["up"] < 0 else 0))
            if ROOM == 806: mirror(P, 408, 128, 96)
        real(P, marks)
    T.build(dict(g, save=save))
def mirror(P, x, y, z):
    """the mirror of polished stone in its niche: three steps of dark rock on each side of the middle, the disc stands free before them on a claw of iron"""
    s = C.crag_mat(P); C.block_mat = C.crag_mat; hs = (54, 74, 92, 74, 54); w = 64.0 / 5
    for i, h in enumerate(hs):
        a = x - 32 + w * i; d = (24, 30, 34, 30, 24)[i]; P.box(a - .3, a + w + .3, -y + 2, -y + d, z - 34, z + h, 1.6, s, "z", 64)
        P.box(a - .8, a + w + .8, -y + .8, -y + d, z + h - 4, z + h + .6, 1.4, C.edge_mat(P, i), "x", 32)
    for sg in (-1, 1): a = x + sg * 25; P.box(a - 7.4, a + 7.4, -y - 1.5, -y + 6, z - 1, z + 24, 1.8, s, "z", 64); P.box(a - 8, a + 8, -y - 2.2, -y + 6, z + 20.5, z + 24.6, 1.4, C.edge_mat(P, 3 + sg), "x", 32)
    P.box(x - 12, x + 12, -y - 2, -y + 5, z - 1, z + 5.4, 1.6, C.edge_mat(P, 5), "x", 32)
    disc(P, x, y, z)
def disc(P, x, y, z):
    """the mirror itself: an upright oval of polished stone on a claw (806 in its niche, 354 four of them in the hall)"""
    ir = TK.iron(P); fr = plain(P, "klein_mirror_rim", (150, 176, 172), .28, .7, .05, 611); gl = own(P, "klein_mirror", glass); n = 40; R, H_ = 8.6, 21.0; cz = z + 26.5; cy = -y + 1.5
    ring = lambda r, h, yy: [V3((x + r * math.sin(math.tau * k / n), yy, cz + h * math.cos(math.tau * k / n))) for k in range(n)]
    P.tube(ring(R, H_, cy) + ring(R, H_, cy)[:2], 1.15, fr, 10)
    for yy, f in ((cy - .5, 1), (cy + .5, -1)):
        q = ring(R - .4, H_ - .4, yy)[::-f]; P.face(q, [(.5 + (v.x - x) / 18, .5 + (v.z - cz) / 44) for v in q], gl)
    for sg in (-1, 1): P.tube([V3((x + sg * 11, cy, z + 5)), V3((x + sg * 10.6, cy, z + 14)), V3((x + sg * 8.2, cy, z + 19))], 1.1, ir, 8); P.blob((x + sg * 8.2, cy, z + 19), 1.7, ir, (1, 1, 1), 10, 7)
def glass():
    import numpy as np
    p = G.Paint(32, 32, (128, 176, 186), 12, .0, 612); u = (p.x + p.y * .55) / 32; k = np.clip(1 - np.abs(((u * 1.6) % 1) - .5) * 5, 0, 1)[..., None]; p.c = p.c * (1 - k) + np.array((226, 238, 244), float) * k; p.c *= (.82 + .30 * p.y / 32)[..., None]; return G.material("klein_mirror", p.c, .08)

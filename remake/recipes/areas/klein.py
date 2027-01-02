"""Area 'klein' in Blender: build(g) is called by recipes/dungeon_rooms.py (through klein_rooms.py), rooms: lib/areas/klein.py.
803 .. 807  only floors, the very stone of the waterfall shrine (cavekit.py): a cave stands round them; ladders of iron; 806 the place with the mirror (measured on the picture: disc 12 x 40, middle x 407, y 113, steps of dark rock behind it, olive carpet)
532         as the tunnels of the woods (areas/ost.py)"""
import importlib.util, math, os
from mathutils import Matrix, Vector as V3
import cavekit as C, thieveskit as TK, gameprop as G
import numpy as np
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
        for m in P.mats:
            if m.name.startswith("flow_nole"): m.name = "flow_well"      # 805: the strip at the open edge was another, green water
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
    """the crystal of 806 (in its niche) and 354 (four in the hall): tall, cut, pointed oval as drawn, upright on three claws of silver (it was a mirror in a frame; user 2027-01-02: 'Kristall, kein Spiegel')"""
    si = plain(P, "klein_silver", (168, 184, 204), .25, .65, .06, 613); n = 12; cy = -y + 1.5; cz = z + 26.0; A = [math.tau * (k + .5) / n for k in range(n)]
    def ring(r, h, d, turn=0.0, up=0.0): return [V3((x + r * math.sin(a + turn), cy + d, cz + up + h * math.copysign(abs(math.cos(a + turn)) ** .92, math.cos(a + turn)))) for a in A]
    for f in (-1, 1):      # both faces alike: girdle, two rows of facets, a long table
        half = math.pi / n; G_ = ring(8.4, 21.0, 0); B = ring(7.0, 17.6, f * 2.9, half); T_ = ring(4.3, 11.6, f * 4.6); uv = [(.2, .2), (.8, .2), (.5, .8)]
        def face(V, tone): P.face(V if f < 0 else V[::-1], (uv + [(.2, .8)])[:len(V)] if len(V) < 5 else [(.5, .5)] * len(V), cut(P, tone))
        for k in range(n):
            j = (k + 1) % n; s_ = -f * math.sin(A[k] + half); c_ = math.cos(A[k] + half); lit = 2.4 + 1.1 * c_ - .9 * s_      # light from the upper left, facets told apart by their tone
            t = lambda q: int(min(4, max(0, round(lit + q))))
            face([G_[j], G_[k], B[k]], t(-.6 + .9 * (k % 2))); face([B[k], B[j], G_[j]], t(.5 - .9 * (k % 2))); face([T_[j], B[k], T_[k]], t(.2)) ; face([T_[j], B[j], B[k]], t(-.8 + 1.3 * (k % 2)))
        face(T_[::-1], 3); S_ = [V3((x - f * -1 * u, cy + f * 4.66, cz + v)) for u, v in ((-3.2, 2.0), (1.0, 9.6), (3.0, 7.2), (-3.4, -2.4))]; face(S_[::-1] if f < 0 else S_, 4)      # the broad gleam of the drawing
    for a in (-2.5, -.64, math.pi / 2):
        q = lambda r, h, a=a: V3((x + r * math.cos(a), cy + r * .8 * math.sin(a) * -1, z + h)); P.tube([q(9.6, .9), q(9.2, 4.6), q(6.6, 8.6), q(3.9, 10.2)], [1.5, 1.35, 1.0, .5], si, 10); P.blob(q(9.9, 1.3), 1.9, si, (1, 1, .85), 14, 9)
    P.rings([((x, cy, z + h), r, None) for r, h in ((6.4, .2), (6.4, 1.2), (4.6, 2.2), (2.6, 5.0), (1.2, 6.6))], si, 20)
def cut(P, t):
    c = ((20, 84, 96), (58, 118, 146), (104, 156, 196), (152, 198, 230), (222, 238, 250))[t]; nm = "klein_crystal%d" % t
    def make():
        m = G.material(nm, np.ones((8, 8, 3)) * np.array(c, float), .06); b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Emission Color"].default_value = (*[(q / 255) ** 2.2 for q in c], 1); b.inputs["Emission Strength"].default_value = (.15, .18, .22, .28, .40)[t]; return m
    return own(P, nm, make)

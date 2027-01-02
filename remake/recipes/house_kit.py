"""HOUSE KIT of the editor of own worlds (2027-01-02, user: a kind of house is drawn out to any size, as in the classic room editor): the parts that are the same in every house, cut out of the three approved building plans
(massan_homes.py, destel_things.py, town_houses.py), and a small patch of every material.  Walls and roofs of any size are made from them in the game: remake/godot/worlds/house_kit.gd.
python3 remake/tools/build_asset.py house_kit   ->  house_kit/House_Kit.glb
Every part: the wall plane is y = 0, its front looks to -y (game south), x = 0 is the middle of its cell, z = 0 the ground (windows: of their storey)."""
import os, sys
from random import Random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lib")); sys.path.insert(0, HERE)
import bpy
import gameprop as G
from homeprops import Piece
from mathutils import Vector, Matrix
G.start(); G.SMALL = True; made = []; V3 = Vector
def plan(name, end):           # the builders of a recipe without the houses it makes
    s = open(os.path.join(HERE, name + ".py")).read(); s = s[:s.index(end)].replace("G.start(); ", ""); d = {"__file__": os.path.join(HERE, name + ".py"), "__name__": "kit"}; exec(compile(s, name, "exec"), d); return d
def keep(o, name, by=(0, 0, 0)):
    o.name = name; o.data.transform(Matrix.Translation(by)); made.append(o)
def swatches(mats, who):       # one triangle a material: so the game finds it by its name
    for m in mats:
        me = bpy.data.meshes.new("Mat"); me.from_pydata([(0, 0, 0), (.1, 0, 0), (0, 0, .1)], [], [(0, 1, 2)]); me.uv_layers.new(name="UV"); me.materials.append(m); o = bpy.data.objects.new("Mat_" + m.name.replace(" ", "_"), me); bpy.context.scene.collection.objects.link(o); made.append(o)
# ---- town house --------------------------------------------------------------------------------------------------------------------------------------------------------
T = plan("town_houses", "\nL = {}")
def town(name, f):
    P = Piece(name, 9); f(P); keep(P.build(35), name)
town("Town_Door", lambda P: T["door"](P, -6.8, 3.0)); town("Town_Window", lambda P: T["window"](P, -6.5, 22.0))
for k in ("jug", "swords", "flask"): town("Town_Sign_" + k, lambda P: T["sign"](P, -6.5, 20.0, k))
P = Piece("x", 9); [T[k](P) for k in ("walls", "plinth", "tiles", "ridge", "white", "slab")]; P.m("dark"); swatches(P.mats, "town")
# ---- hut of Destel -------------------------------------------------------------------------------------------------------------------------------------------------------
D = plan("destel_things", "\nL = {")
def hut(name, f):
    h = D["House"](name, dict(planes=(-37, 37, -37, 37), zt=77)); f(h); keep(h.P.build(35), name, (0, 37, 0))
def jambs(s, a=-8.5, b=8.5, t=35):      # as House.walls: jambs and lintel of stacked stubs, a worn sill
    P = s.P; gp = D["gold"](P); st = D["stub"](P); ft = D["foot"](P)
    for q in (a - 3.6, b + 3.6):
        z = -.4
        for k in range(6): hh = t / 6 + .15; w = 3.6 + .5 * D["math"].sin(k * 2.7 + q); s.box("S", q - w, q + w, -5, 1.3 + .3 * D["math"].sin(k * 1.9), z, z + hh - .35, st, 1.0, "x"); z += hh
    s.box("S", a - 7.4, b + 7.4, -5, 1.9, t + .2, t + 5.6, gp, 1.3, "x"); s.box("S", a, b, -4, 2.6, -1.2, .6, ft, .5)
hut("Destel_Door", jambs); hut("Destel_Window", lambda s: s.window("S", -6.75, 6.75, D["stub"](s.P), D["gold"](s.P), D["dark"](s.P)))
for k in ("jug", "swords", "bottle"): hut("Destel_Sign_" + k, lambda s: s.sign("S", -7.0, 7.0, 17, 33, k))
P = Piece("x", 9); [D[k](P) for k in ("logs", "gold", "stub", "dark", "foot", "thatch")]; swatches(P.mats, "destel")
# ---- log house of Massan ------------------------------------------------------------------------------------------------------------------------------------------------
import massan_homes as M
M.far = False; M.random = Random(592); M.materials = M.palette()
def tie(c, axis, r):           # three windings with fewer points: a large house has many posts
    d = axis.normalized()
    for i in (-1, 0, 1): M.hoop(c + d * .54 * i, d, r, .305, M.ROPE, 9, 3)
M.tie = tie
def log(name, f, by=(0, 0, 0)):
    M.mesh = M.Surface(); f(); keep(M.mesh.finish(name), name, by)
def post(h, jamb):             # beside a door, or a thin one that only stands there
    p = M.S * 38.1; r = 2.63 if jamb else 2.15; M.pole(p, p + M.Z * h, r, M.OAK if jamb else M.DARK, M.CUT)
    if jamb: M.tie(p + M.Z * (h - 4.5), M.Z, r * .98); M.tie(p + M.Z * 5.2, M.Z, r)
    for z in (13.5, 30.5): a = p + M.Z * z + M.S * (r - .19); M.pole(a, a + M.S * .36, .46, M.BRASS, n=5)
def window(z=26.5):            # a round opening behind a raised cedar rim (massan_homes.walls)
    w = M.S; c = w * 37 + M.Z * z; M.lathe(c, w, [(-6.5, 8.35), (-2.1, 8.35)], M.SHADE, 24); M.hoop(c - w * 1.07, w, 7.44, 2.11, M.DARK, 24, 6); M.hoop(c + w * .98, w, 7.46, 1.95, M.OAK, 24, 8); M.hoop(c + w * 2.65, w, 6.67, .47, M.CUT, 24, 4)
    for i in range(4): p = c + w * 2.82 + (M.Z.cross(w) * M.cos(i * M.pi / 2) + M.Z * M.sin(i * M.pi / 2)) * 7.92; M.pole(p - w * .22, p + w * .23, .47, M.BRASS, n=5)
def doorway():
    u = M.Z.cross(M.S); pt = lambda x, y, z: M.S * x + u * y + M.Z * z
    for s in (-1, 1): p = pt(30, s * 9.36, 0); M.pole(p, p + M.Z * 35, 1.36, M.DARK)
    for s in (-11.5, 11.5): M.tie(pt(38, s, 38), u, 3)
    M.pole(pt(38, -14, 38), pt(38, 14, 38), 3, M.OAK, M.CUT)
    def panel(x0, x1, y0, y1, z0, z1, mat):
        q = [pt(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; a, b = M.mesh.row(q[:4]), M.mesh.row(q[4:]); M.mesh.band(a, b, mat, 0, 1, 2); M.mesh.cap(a, mat); M.mesh.cap(b, mat)
    panel(19, 20, -13, 13, 0, 45, M.SHADE); panel(19, 34, -12, -8, 0, 38, M.DARK); panel(19, 34, 8, 12, 0, 38, M.DARK); panel(19, 35, -12, 12, 35, 38, M.DARK); panel(19, 40, -9, 9, 0, .36, M.DARK); M.pole(pt(40, -9, .32), pt(40, 9, .32), .32, M.OAK)
log("Log_Door", doorway, (0, 37, 0)); log("Log_Window", window, (0, 37, 0))
for n in (1, 2, 3): log("Log_Post_%d" % n, lambda: post(47.7 + 32 * (n - 1), True), (0, 37, 0)); log("Log_Side_%d" % n, lambda: post(47.7 + 32 * (n - 1), False), (0, 37, 0))
log("Log_Cross", lambda: M.ridge_poles(V3((0, 0, 0)), 1), (0, 0, -77))
def spar():                    # one pair of crossed spars (massan_homes.long_ridge), the ridge runs along y
    for s in (-1, 1):
        c = M.S * (s * 1.41) + M.Z * 77.1; al = (M.E * s * .92 + M.Z).normalized(); a, b = c - al * 12.7, c + al * 6.35; M.pole(a, b, 1.58, M.OAK, M.CUT); M.tie(c + al * 2.35, b - a, 1.53)
log("Log_Spar", spar, (0, 0, -77)); log("Log_Vent", lambda: M.vent(0, 0, 0))
swatches(M.materials, "log")
# ---- one file -----------------------------------------------------------------------------------------------------------------------------------------------------------
bpy.ops.object.select_all(action="DESELECT")
for o in made: o.select_set(True)
p = os.path.join(G.OUT, "House_Kit.glb"); G.glb(p); print("PROP House_Kit: %d parts, %.2f MB" % (len(made), os.path.getsize(p) / 1e6), [o.name for o in made])

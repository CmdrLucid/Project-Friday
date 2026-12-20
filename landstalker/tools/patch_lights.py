#!/usr/bin/env python3
"""Lighting (2026-11-02, user: 'Licht soll wirklich Licht in den Raum werfen und Objekte Schatten werfen lassen' -> mock-ups ~/Project-Friday-Test/Mockups/licht2.html /
licht3.html, 'ja, bau es als Option ein').  In rooms with flame tiles the own map renderer lights the picture from the flames:
 * GEOMETRY from the game's height map (g_HeightMap $FFD192, 74 x 74 cells of 16 units, floor height = low nibble of byte 0 * 16, $4000 = void):
   every image pixel (U, V) of the room picture (lk_o_pa / lk_o_pb space: U = wx - wy + 1184, V = (wx + wy) / 2 - z) is followed along its view
   ray from high z down; the first solid column gives a FLOOR (came from above), a SIDE face (+x or +y normal) or, when the ray leaves the room
   into void above the last floor, a BACK WALL.  Computed per 32 x 32 block of the room picture the first time the block is on screen, kept
   until the room / height map changes (camera independent).
 * LIGHTS = the animated tile groups that are flames (ROM base address of frame 0 = AnimatedTilesetData entries 3 fireplace, 4 lamp, 7 / 11
   torches, 15 / 16 candles, 17 candelabra, 20 cauldron (green), 6 = waterfall shrine water + torches, only its torch tiles 917 / 927 / 928 /
   934 / 935 (v2, user report room 177, 2026-11-03); tools/animsurvey.py numbers, user check 2026-11-02; lava (21) not yet): the
   plane cells with those tiles, connected groups (<= 40 cells) -> one light at the 3D point of the group's centre pixel, 6 units in front of
   its face.  LAVA (21, `$099E8A`, v3; red only in rooms 403 / 404, the same tiles are blue water in 406..411) is a field: one weak orange light per 8 x 8 cells holding >= 8 lava tiles, slow glow; every block uses
   its 8 NEAREST lights.
 * SWORD GLOW (v3, user 2026-11-03): with Magic / Ice / Thunder / Gaia sword equipped (EquippedSword $FF114E 1..4) a light in the sword's colour
   moves with Nigel (+18 above his foot), no light while walking (user), only while swinging (Player_ActionHigh $FF542C bits 0..3 = 1..4); only in rooms
   that are lit (flames / lava), no shadow, lights the other figures at half strength.
 * SCENERY LIGHT per block and light (<= 6 per block): distance falloff (radius 120 units), the angle to the face, and the shadow of the height
   map (march to the light) -> 0..255; per frame only the flicker of each light is applied.
 * FIGURES (visible entities, g_VisibleEntityList $FF11DE): upright cut-outs at their foot point (+14 / +16 / +12), silhouette = their sprite
   pixels of lk_o_spr inside a box around the anchor (+0E / +10): their own pixels are lit at their cut-out position (normal to the camera) and
   they cast shadows: a light ray from a scenery pixel that crosses a silhouette is blocked (only light / figure pairs closer than the radius).
   v4: for the shadow the cut-out turns to face each light (a camera-facing card was seen edge-on by lights beside the figure = thin streaks).
 * v4: a void gap is kept as a wall when the room cells behind it are a narrow niche (<= 3 cells across, a door in the wall: room 5).
 * Colour: ambient 0.85 (v8, user 2026-11-05; was 0.55) (slightly cool) + 2.2 x the warm light sum, clamped at 2.4; only in rooms with at least one flame light, map frames only
   (not the screens / menus), not with HD tile packs.  Picture only (Off = bit exact).
 * v8 ROOM LIGHT (user 2026-11-05, idea 1 for flat dungeon rooms): every indoor room (not only rooms with flames; not the intro) gets soft corner
   shadows from the height map (lk_lt_aoval: per direction the highest occluder angle within 40 units, fading with distance; void cells on the -x / -y side
   with no room cell behind them count as back walls (lk_lt_vw); wall feet darker; floors below the room's main height (lk_lt_zref) up to 18 % darker);
   rooms without flames keep the original brightness apart from that.  Test aids LANDSTALKER_LT_AO=0 (off), LANDSTALKER_LIGHTING_DBG=8 (share as grey).
Option: Options > Graphics > Lighting Off / On (id 47, ~/.landstalker_lighting, env LANDSTALKER_LIGHTING=0|1), default On since v1.9 (LK_LTDEFON v1, user 2026-11-13; was Off).
Test aid: LANDSTALKER_LIGHTING_DBG=1 prints the lights of every new room; =2 shows the geometry colours instead of the picture;
LANDSTALKER_LIGHTING_SWORD=1..4 = sword glow of that sword (Magic / Ice / Thunder / Gaia) whatever is equipped; -1 = no sword glow (test aid).
=3 also prints the height map rows 18..33 / columns 18..43; =6 (v7) shows the sun share as grey, tinted by the outdoor object of the hit cell; =7 the light proxies as colours; LANDSTALKER_LIGHTING_PROBE=x0,line[,x1[,frame]] prints face / z / world position / light terms of
every 4th picture pixel x0..x1 on that line at frame 1260 or the given frame (v3 church fixes; v4: 4th value = frame).
v7 + LIGHT PROXIES (docs/LIGHT_PROXY_PLAN.md, 2026-11-03): outdoors the sun works on invisible shapes per object, proposed at room entry:
buildings (up to 5 heights) -> a hip roof box per equal height part (eave / ridge measured from the drawn picture: visual hull mirrored in the part),
small objects (<= 4 cells, drawn >= 32 high) -> a LATHE solid from the sprite's drawn width per row (trees), lower / flat ones nothing; everything else
(cliffs, terraces) is the game's height map.  The proxies are rasterised into a 4 unit field (lk_lt_fh, owner lk_lt_fo, proxy lk_lt_fp).  ONE pixel rule:
layer A pixels find their surface on the proxies, layer B pixels on the ground (lk_lt_vt / lk_lt_vg).  The sun march goes through game heights + proxies
(lathes with their real profile), skips the pixel's own object, soft penumbra (LK_LT_PEN).  Faces turned away from the sun keep their painted shading
(low boxes without a proxy follow the top behind them).  Speed: early exits (lk_lt_hd), 16-step skips, prefetch ring, on-demand cap per frame.
Figures: shadows only from their own sprite pixels (lk_lt_spre), flame shadows fade with distance.
Needs patch_own.py, patch_modernhud.py and patch_swordfx.py before it.  Idempotent.  usage: patch_lights.py path/to/genrecomp"""
import os, sys
DATABIN = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--data-bin" else None   # LK_LTDATABIN v1: write only the light data file for LANDSTALKER_LIGHTDATA (test aid), no patching
root = None if DATABIN else sys.argv[1]
VER = "LK_LIGHTS v8"
import json
CORR_OPS = {"flat": (1, 4), "water": (2, 5), "remove": (3, 4), "hip": (4, 7), "mesh": (5, 4), "bushes": (6, 4), "pines": (7, 4), "box": (8, 5), "slab": (9, 6), "carve": (10, 4), "unpaint": (11, 4), "ground": (12, 5), "void": (13, 4), "plantcells": (14, 4)}   # plantcells (LK_LTPLANTCELL v1): forest collision cells the tile catalogue did not recognise (drawn mixed with a building) get their plants' ground like catalogue cells (LK_LTPLANT v2)   # ground (LK_LTGROUND v1): cells x0 y0 x1 y1 + height: VOID cells of the game's height map that are drawn as solid (church statue pedestal) get this height
def mesh_cells(path):   # an OBJ (game coordinates) -> {(sx, sy): (top, bottom)} on the 4 unit grid of the light field (sub column centres), max / min over all faces (v9: the bottom for slabs)
    vs, top, bot, skip = [], {}, {}, False
    for line in open(path):
        t = line.split()
        if not t: continue
        if t[0] == "v": vs.append(tuple(float(q) for q in t[1:4]))
        elif t[0] == "g": skip = len(t) > 1 and t[1] == "nofield"   # LK_LTNOFIELD (2026-11-24): parts after 'g nofield' (small things standing ON furniture: flasks, vases, boxes, frames, plates) stay real GPU
            # surfaces + shadow casters (mesh_tris reads every face) but do NOT stamp the 4 unit light field: there they were blocks whose room light (AO) darkened the top around them in steps = hard edges (722 hearth cloth)
        elif t[0] == "f" and not skip:
            idx = [int(q.split("/")[0]) - 1 for q in t[1:]]
            for k in range(1, len(idx) - 1):
                a, b, c = vs[idx[0]], vs[idx[k]], vs[idx[k + 1]]
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(den) < 1e-6: continue   # a wall seen from above
                for sy in range(int(min(a[1], b[1], c[1]) // 4), int(max(a[1], b[1], c[1]) // 4) + 1):
                    for sx in range(int(min(a[0], b[0], c[0]) // 4), int(max(a[0], b[0], c[0]) // 4) + 1):
                        x, y = 4 * sx + 2, 4 * sy + 2
                        w1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den; w2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den; w3 = 1 - w1 - w2
                        if min(w1, w2, w3) < -1e-6: continue
                        z = w1 * a[2] + w2 * b[2] + w3 * c[2]
                        if z > top.get((sx, sy), -1e9): top[(sx, sy)] = z
                        if z < bot.get((sx, sy), 1e9): bot[(sx, sy)] = z
    return {k: (top[k], bot[k]) for k in top}
def mesh_tris(path):   # REAL 3D LIGHT SHAPES stage 1 (LK_LTMODEL v1, 2026-11-08): an OBJ -> flat list of triangles x y z nx ny nz per corner for the GPU model buffer;
    # smooth normals over neighbouring faces within 35 degrees (round hull = smooth, box edges stay hard); a triangle turned away from the camera (+1, +1, +1) gets its normals flipped
    # (it is hidden on a closed mesh anyway; on an open sheet such as the sail the visible side is the other one)
    import math
    vs, tris = [], []
    for line in open(path):
        t = line.split()
        if not t: continue
        if t[0] == "v": vs.append(tuple(float(q) for q in t[1:4]))
        elif t[0] == "f":
            idx = [int(q.split("/")[0]) - 1 for q in t[1:]]
            for k in range(1, len(idx) - 1): tris.append((idx[0], idx[k], idx[k + 1]))
    key = lambda v: (round(v[0], 2), round(v[1], 2), round(v[2], 2))
    fn, inc = [], {}
    for ti, (a, b, c) in enumerate(tris):
        A, B, C = vs[a], vs[b], vs[c]; u = [B[i] - A[i] for i in range(3)]; w = [C[i] - A[i] for i in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]); fn.append(n)
        for v in (a, b, c): inc.setdefault(key(vs[v]), []).append(ti)
    unit = lambda n: (lambda l: (n[0] / l, n[1] / l, n[2] / l) if l > 1e-9 else (0.0, 0.0, 1.0))(math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2))
    out = []
    for ti, tr in enumerate(tris):
        f = unit(fn[ti])
        if f == (0.0, 0.0, 1.0) and fn[ti] == (0, 0, 0): continue   # degenerate
        flip = -1.0 if f[0] + f[1] + f[2] < 0 else 1.0
        for v in tr:
            sn = [0.0, 0.0, 0.0]
            for tj in inc[key(vs[v])]:
                g = unit(fn[tj])
                if g[0] * f[0] + g[1] * f[1] + g[2] * f[2] > 0.819: sn = [sn[i] + fn[tj][i] for i in range(3)]   # area weighted
            n = unit(sn); k = 2.0 * flip if flip < 0 else 1.0; out += [vs[v][0], vs[v][1], vs[v][2], k * n[0], k * n[1], k * n[2]]   # a flipped (camera-averted) triangle carries its normal at length 2 (LK_GLROOM v1: the model buffer can leave such back faces out)
    return out
# BUILD CACHE (2026-11-28, build speed plan A: the meshes took 245 of the build's 712 s): the result of mesh_cells / mesh_tris (+ the C text of the triangles) per OBJ is
# kept on disk, keyed by the OBJ's bytes + the function's own source, so only new / changed shapes are computed again.  Folder: LANDSTALKER_BUILD_CACHE (firstrun.py: <build folder>/cache)
# or ~/.cache/project-friday-build/cache; LANDSTALKER_BUILD_CACHE=off = no cache.  The output is byte-identical either way.
def _mcache(fn, path, post=None):
    import hashlib, inspect, pickle
    d = os.environ.get("LANDSTALKER_BUILD_CACHE") or os.path.join(os.path.expanduser("~"), ".cache", "project-friday-build", "cache")
    def calc():
        r = fn(path)
        return post(r) if post else r
    if d == "off": return calc()
    src = inspect.getsource(fn) + (inspect.getsource(post) if post else "")
    key = hashlib.sha1(src.encode() + b"\0" + open(path, "rb").read()).hexdigest()
    f = os.path.join(d, "lightmesh", fn.__name__ + "-" + key + ".pickle")
    try:
        with open(f, "rb") as fh: r = pickle.load(fh)
        try: os.utime(f)   # last use: tools/zigbuild.py removes the shapes used longest ago
        except OSError: pass
        return r
    except Exception:
        pass
    r = calc()
    try:
        os.makedirs(os.path.dirname(f), exist_ok=True); tmp = f + ".%d.tmp" % os.getpid()
        with open(tmp, "wb") as fh: pickle.dump(r, fh, protocol=4)
        os.replace(tmp, f)
    except Exception:
        pass
    return r
def _tri_bin(out):   # LK_LTDATABIN v1: mesh_tris result -> float32 bytes with the same 3 decimal rounding as the C text of _tri_text
    from array import array
    return (len(out), array("f", [float("%.3f" % v) for v in out]).tobytes())
def _tri_text(out):   # mesh_tris result -> (number of floats, C text of the float list)
    return (len(out), ", ".join("%.3ff" % v for v in out))
MTRI = {}; MTXT = {}; MSURF = {}; CARRIER = []; LIGHTDATA = ""   # CARRIER: LK_GLCARRIER v1 rows {room, cells x0 y0 x1 y1, radius} of mesh ops with "carrier": radius   # mesh number -> triangle list (only meshes from an OBJ file) / "surface": true
def prism_cells(poly, top, bot):   # v9 "prism" op: a polygon footprint (world units) -> {(sx, sy): (top, bottom)} at the sub column centres (4 sx + 2, 4 sy + 2)
    out = {}; xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    for sy in range(int(min(ys)) // 4, int(max(ys)) // 4 + 1):
        for sx in range(int(min(xs)) // 4, int(max(xs)) // 4 + 1):
            x, y, inside, j = 4 * sx + 2, 4 * sy + 2, False, len(poly) - 1
            for i in range(len(poly)):   # even-odd rule
                (xi, yi), (xj, yj) = poly[i], poly[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: inside = not inside
                j = i
            if inside and 0 <= sx < 296 and 0 <= sy < 296: out[(sx, sy)] = (top, bot)
    return out
def cat_table():   # data/object_blocks.json (OBJECT CATALOGUE, LIGHT_PROXY_PLAN 'Object catalogue'): per tileset the layer A blocks that draw a recurring object -> class
    path = os.environ.get("LANDSTALKER_OBJCAT_JSON") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "object_blocks.json")
    if not os.path.isfile(path): sys.exit("patch_lights: %s is missing (the light data must be next to tools/, v1.9.0 shipped a game built without it)" % path)
    rows, cls = [], []
    if os.path.isfile(path):
        d = json.load(open(path)); names = list(d["classes"].keys())
        for n in names:
            c = d["classes"][n]; cls.append("{%d, %d, %d}" % ({"sphere": 1, "cone": 2, "flat": 3}[c["shape"]], int(c.get("r", 6)), int(c.get("h", 16))))
        for ts, m in sorted(d["tilesets"].items(), key=lambda kv: int(kv[0])):
            for n, ids in m.items():
                for i in ids: rows.append("{%d, %d, %d}" % (int(ts), int(i, 16), names.index(n) + 1))
    print("patch_lights: object catalogue: %d classes, %d blocks from %s" % (len(cls), len(rows), path))
    return ("static const int16_t lk_lt_catc[][3] = { {0, 0, 0}%s };\n" % "".join(", " + c for c in cls) +
            "static const int16_t lk_lt_cat[][3] = { %s };\n" % ", ".join(rows + ["{-1, 0, 0}"]))
MESHES = []
STATFIG = []   # LK_STATFIG v1
FILLG = []   # LK_LTFILLMESH v1
def corr_table():   # data/light_proxies.json (our own data, LIGHT_PROXY_PLAN step 2) -> C rows {room, op, a[7]}
    path = os.environ.get("LANDSTALKER_LIGHTPROXY_JSON") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "light_proxies.json")
    if not os.path.isfile(path): sys.exit("patch_lights: %s is missing (the light data must be next to tools/, v1.9.0 shipped a game built without it)" % path)
    rows = []; uprows = []; uptile = []   # LK_LTUNPAINT v1: op 11 rows go to the END (lk_lt_corr indices q of the older ops stay: proxy ids 1000 + q % 24)
    if os.path.isfile(path):
        for ts, lst in sorted(json.load(open(path)).get("unpaint_tiles", {}).items()):
            if ts.startswith("_"): continue
            for f, t in lst: uptile.append("{%d, 0x%X, 0x%X}" % (int(ts), int(f, 16), int(t, 16)))
        for room, lst in sorted(json.load(open(path))["rooms"].items(), key=lambda kv: int(kv[0])):
            for e in lst:
                if e["op"] == "figure":   # LK_STATFIG v1 (user 2026-11-22: 'die 2 Statuen ... wie den Figuren nur den Schatten'): a statue DRAWN in the room picture is lit and casts
                    # its shadow like a figure (Round Figures + figure shadows): "foot" [x, y, z] world, "box" [U0, V0, U1, V1] picture pixels (U = x - y + 1184, V = (x + y) / 2 - z),
                    # "colours" = the plane A colour indices that belong to it (the pedestal / floor tiles in the box share plane A); its automatic shape goes with a "remove" op
                    f3 = [int(v) for v in e["foot"]]; bx = e["box"] if isinstance(e["box"][0], list) else [e["box"]]; cm = sum(1 << int(c) for c in e["colours"])   # "box" may be up to 4 boxes (body / feet: stray pedestal / floor pixels of the same colours stay out);
                    # a box [U0, V0, U1, V1, [colours]] has its own colours (a highlight in a pedestal colour)
                    assert len(f3) == 3 and 1 <= len(bx) <= 4 and all(len(b) in (4, 5) for b in bx) and 0 < cm < 65536
                    b4 = [v for b in bx for v in [int(x) for x in b[:4]] + [sum(1 << int(c) for c in b[4]) if len(b) == 5 else cm]] + [1, 1, 0, 0, 0] * (4 - len(bx))
                    STATFIG.append("{%d, %s, %s}" % (int(room), ", ".join(map(str, f3)), ", ".join(map(str, b4)))); continue
                if e["op"] == "prism":   # v9: compiled like a mesh (op 5): "poly" [[x, y], ...] world units, "top" (or "cell" = keep the cell's own height: a cookie cutter), "bottom" (= a slab, air below), "floor"
                    top = -999 if e.get("top", "cell") == "cell" else int(e["top"]); bot = e.get("bottom"); c = prism_cells(e["poly"], top, -32768 if bot is None else int(bot)); mi = len(MESHES)
                    assert c, ("light_proxies.json: room %s prism covers nothing" % room)
                    MESHES.append(", ".join("{%d, %d, %d, %d}" % (sx, sy, h[0], h[1]) for (sx, sy), h in sorted(c.items())))
                    xs = [k[0] for k in c]; ys = [k[1] for k in c]
                    a = [min(xs) // 4, min(ys) // 4, max(xs) // 4, max(ys) // 4, mi, 0 if bot is None else 1, int(e.get("floor", -999))]
                    rows.append("{%d, 5, {%s}}" % (int(room), ", ".join(str(v) for v in a))); continue
                if e["op"] == "unpaint" and e.get("layer") == "a":   # LK_GLUNPAINTA v1: painted shadow DOTS in the object's own plane A tiles (room 85 piano): "tiles" [tc0, tr0, tc1, tr1] (8 x 8 tile grid of the room picture) + "colour" (the shadow's index): a[5] = 1
                    t4 = [int(v) for v in e["tiles"]]; assert len(t4) == 4 and 0 < int(e["colour"]) < 16
                    uprows.append("{%d, 11, {%s}}" % (int(room), ", ".join(str(v) for v in t4 + [int(e["colour"]), 1, 0]))); continue
                op, n = CORR_OPS[e["op"]]; a = [int(v) for v in (e["units"] if op in (8, 9) else e["cells"])]   # v9: box / slab in WORLD units (x1 / y1 exclusive), the rest in cells
                assert len(a) == n, ("light_proxies.json: room %s op %s needs %d numbers" % (room, e["op"], n))
                if op == 5 and e.get("fill_ground"):   # LK_LTFILLMESH v1: the painted water around this model inherits the rectangle's ground, not its collision (opt-in per op; survey of the other rooms: HANDOFF 0a514)
                    FILLG.append("{%d, %d, %d, %d, %d, %d}" % (int(room), a[0], a[1], a[2], a[3], int(e.get("floor", -999))))
                if op == 5:   # mesh: the rectangle's automatic shapes go, the mesh is stamped (a[4] = mesh number)
                    top = _mcache(mesh_cells, os.path.join(os.path.dirname(path), e["file"])); mi = len(MESHES); MTRI[mi], MTXT[mi] = _mcache(mesh_tris, os.path.join(os.path.dirname(path), e["file"]), _tri_bin if DATABIN else _tri_text); MSURF[mi] = 1 if e.get("surface") else 0   # LK_LTMODEL v1: only VERIFIED models are real 3D light shapes ("surface": true; the older outdoor proxies lean on the carve; LANDSTALKER_LT_MODELALL=1 = all, test aid)
                    MESHES.append(", ".join("{%d, %d, %d, %d}" % (sx, sy, int(round(h[0])), int(round(h[1]))) for (sx, sy), h in sorted(top.items()) if 0 <= sx < 296 and 0 <= sy < 296))
                    if e.get("carrier"): CARRIER.append("{%d, %d, %d, %d, %d, %d, %d, %d, %d}" % (int(room), a[0], a[1], a[2], a[3], int(e["carrier"]["r"]), int(e["carrier"]["axis"][0]), int(e["carrier"]["axis"][1]), int(e["carrier"]["z"])))   # LK_GLCARRIER v1
                    a = a + [mi, 1 if e.get("air") else 0, int(e.get("floor", -999))]; n += 3   # v9: "air": parts whose bottom floats above the ground become slabs; "floor": indoors the rectangle's sub columns the mesh does not cover get this height
                if op == 10:   # v9 carve: + background mode (1 "sea", 2 "layera"), floor
                    a = a + [{"sea": 1, "layera": 2}[e.get("bg", "sea")], int(e.get("floor", 0))]; n += 2
                if op == 11:   # LK_LTUNPAINT v1: + the floor height in units (the painted shadow lies on the floor footprint of the cells)
                    uprows.append("{%d, 11, {%s}}" % (int(room), ", ".join(str(v) for v in a + [int(e.get("floor", 0)), 0, 0]))); continue
                if op == 12:   # LK_LTGROUND v2: "replace": true = also cells the game fills (collision strips), not only void cells
                    a = a + [1 if e.get("replace") else 0]; n += 1
                if op in (6, 7):   # bushes / pines: + top above the base (0 = the game's height of each cell), crown radius (0 = default), base (-999 = automatic)
                    a = a + [int(e.get("h", 0)), int(e.get("r", 0)), int(e.get("base", -999))]; n += 3
                rows.append("{%d, %d, {%s}}" % (int(room), op, ", ".join(str(v) for v in a + [0] * (7 - n))))
    rows += uprows
    print("patch_lights: %d light proxy corrections from %s (%d unpaint, %d unpaint tiles)" % (len(rows), path, len(uprows), len(uptile)))
    if DATABIN: write_databin(DATABIN, rows, uptile); return ""
    mesh = ""
    data = "".join("static const int16_t lk_lt_mesh%d[][4] = { %s{-1, -1, -1, -1} };\n" % (i, m + ", " if m else "") for i, m in enumerate(MESHES))   # 2026-11-21: a thin model (dead twig) can cover no sub column centre at all -> only the end mark
    data += "const int16_t (*const lk_lt_meshes_b[])[4] = { " + ", ".join(["lk_lt_mesh%d" % i for i in range(len(MESHES))] + ["0"]) + " };\n"
    print("patch_lights: %d light proxy meshes (%s cells)" % (len(MESHES), ", ".join(str(m.count("{")) for m in MESHES)))
    data += "".join("static const float lk_lt_mtri%d[] = { %s };\n" % (i, MTXT[i]) for i in sorted(MTRI))
    data += "const float *const lk_lt_mtris_b[] = { " + ", ".join(["lk_lt_mtri%d" % i if i in MTRI else "0" for i in range(len(MESHES))] + ["0"]) + " };\n"
    # LK_LTDATAFILE v1 (2026-11-28, faster test builds): the mesh tables (~680 MB of C text) live in their own file core/lk_lightdata.c, so a light data change
    # recompiles only that file and a renderer change only the (now small) vdp_render.c; vdp_render.c keeps extern declarations (all uses index them, no sizeof)
    global LIGHTDATA
    LIGHTDATA = "/* LK_LTDATAFILE v1: light shape tables, generated by tools/patch_lights.py from data/ (do not edit) */\n#include <stdint.h>\n" + data
    mesh += "extern const int16_t (*const lk_lt_meshes_b[])[4];   /* LK_LTDATAFILE v1: core/lk_lightdata.c */\nextern const float *const lk_lt_mtris_b[];\n"
    mesh += "static const int16_t (*const *lk_lt_meshes)[4] = lk_lt_meshes_b; static const float *const *lk_lt_mtris = lk_lt_mtris_b;   /* LK_LTDATABIN v1: the tables in use (built in, or LANDSTALKER_LIGHTDATA) */\n"
    mesh += "static const unsigned char lk_lt_msurf_b[] = { " + ", ".join([str(MSURF.get(i, 0)) for i in range(len(MESHES))] + ["0"]) + " }; static const unsigned char *lk_lt_msurf = lk_lt_msurf_b;\n"
    mesh += "static const int lk_lt_mtrin_b[] = { " + ", ".join([str(MTRI[i] // 18) if i in MTRI else "0" for i in range(len(MESHES))] + ["0"]) + " }; static const int *lk_lt_mtrin = lk_lt_mtrin_b;   /* LK_LTMODEL v1: triangles per mesh */\n"
    print("patch_lights: model triangles for the GPU: %s" % ", ".join("%d%s" % (MTRI[i] // 18, "" if MSURF.get(i) else "(test)") for i in sorted(MTRI)))
    mesh += "static const int16_t lk_lt_carrier_b[][9] = { " + ", ".join(CARRIER + ["{-1, 0, 0, 0, 0, 0, 0, 0, 0}"]) + " }; static const int16_t (*lk_lt_carrier)[9] = lk_lt_carrier_b;   /* LK_GLCARRIER v1: {room, cells x0 y0 x1 y1, radius, axis x y, flame z}: a flame standing in these cells sits on the stand's axis and is not shadowed by its own stand within radius (data/light_proxies.json \"carrier\") */\n"
    mesh += "static const int16_t lk_lt_uptile_b[][3] = { " + ", ".join(uptile + ["{-1, 0, 0}"]) + " }; static const int16_t (*lk_lt_uptile)[3] = lk_lt_uptile_b;   /* LK_LTUNPAINT v1: tileset, painted shadow tile -> the same tile without the shadow (data/light_proxies.json unpaint_tiles) */\n"
    print("patch_lights: %d statues lit as figures (LK_STATFIG v1), %d models whose water fill takes their ground (LK_LTFILLMESH v1)" % (len(STATFIG), len(FILLG)))
    mesh += "static const int16_t lk_lt_fillg_b[][6] = { " + ", ".join(FILLG + ["{-1, 0, 0, 0, 0, 0}"]) + " }; static const int16_t (*lk_lt_fillg)[6] = lk_lt_fillg_b;   /* LK_LTFILLMESH v1: {room, cells x0 y0 x1 y1, floor} */\n"
    mesh += ("static const int32_t lk_sf_tab_b[][24] = { " + ", ".join(STATFIG + ["{-1}"]) + " }; static const int32_t (*lk_sf_tab)[24] = lk_sf_tab_b;   /* LK_STATFIG v1: {room, foot x y z, 4 x picture box U0 V0 U1 V1 + its plane A colour mask (an unused one empty)} */\n"
             "int lk_sf_n, lk_sf_q[4];   /* this frame's statue figures (lk_lt_f tags 240 + n) and their table rows */\n"
             "int lk_sf_on(void) { static int o = -1; if (o < 0) { const char *e = getenv(\"LANDSTALKER_STATFIG\"); o = e ? atoi(e) != 0 : 1; } return o; }   /* test aid LANDSTALKER_STATFIG=0: statues without figure light */\n"
             "int lk_sf_at(int U, int V, int ci) { int n; if (!ci) return 0; for (n = 0; n < lk_sf_n; n++) { const int32_t *t = lk_sf_tab[lk_sf_q[n]]; int b; for (b = 4; b < 24; b += 5) if (((t[b + 4] >> ci) & 1) && U >= t[b] && U <= t[b + 2] && V >= t[b + 1] && V <= t[b + 3]) return 240 + n; } return 0; }   /* tag of the statue whose plane A pixel (colour index ci) lies at picture (U, V), 0 none */\n"
             "void lk_sf_uni(float *f) { int n, b; for (n = 0; n < 2; n++) { const int32_t *t = n < lk_sf_n ? lk_sf_tab[lk_sf_q[n]] : 0; for (b = 0; b < 4; b++) { f[16 * n + 4 * b] = t ? (float)t[4 + 5 * b] : 1.0f; f[16 * n + 4 * b + 1] = t ? (float)t[5 + 5 * b] : 1.0f; f[16 * n + 4 * b + 2] = t ? (float)t[6 + 5 * b] : 0.0f; f[16 * n + 4 * b + 3] = t ? (float)t[7 + 5 * b] : 0.0f;   /* (empty box: U0 > U1) */\n"
             "  f[32 + 4 * n + b] = t ? (float)t[8 + 5 * b] : 0.0f; } f[40 + n] = t ? (float)(240 + n) : 0.0f; } f[42] = f[43] = 0.0f; }   /* GPU picture engine: uSf[0..7] = 4 boxes per statue, uSf[8 + n] = their colour masks, uSf[10] = the 2 tags (patch_gpucomp.py) */\n")
    return "static const lk_lt_corr_t lk_lt_corr_b[] = { " + ", ".join(rows + ["{-1, 0, {0}}"]) + " }; static const lk_lt_corr_t *lk_lt_corr = lk_lt_corr_b;\n" + mesh + LTDATABIN_C
def write_databin(out, rows, uptile):   # LK_LTDATABIN v1 (2026-12-04, user: 'schneller pruefen ohne neu bauen'): the tables of corr_table as one binary file for the test aid
    # LANDSTALKER_LIGHTDATA=<file> (the game reads it at start and again whenever it changes: no build for a light shape / correction change).  Same numbers as the
    # C tables (triangles with the same 3 decimal rounding); every section starts on 4 bytes; the end marks of the C tables are written too.  Format: docs/FORMATS.md.
    import re, struct
    def ints(t): return [int(v, 0) for v in re.findall(r"-?0x[0-9A-Fa-f]+|-?\d+", t)]
    def i16(vals): b = struct.pack("<%dh" % len(vals), *vals); return b + b"\0" * (-len(b) % 4)
    def tab(lst, width, end):
        v = [x for r in lst for x in ints(r)] + end; assert len(v) == width * (len(lst) + 1), ("databin: row width", width)
        return struct.pack("<I", len(lst) + 1), v
    o = [b"LKLTDAT1"]
    n, v = tab(rows, 9, [-1] + [0] * 8); o += [n, i16(v)]
    o.append(struct.pack("<I", len(MESHES)))
    for i, m in enumerate(MESHES):
        cells = ints(m) + [-1, -1, -1, -1]; tb = MTXT.get(i, b"") if i in MTRI else b""
        o += [struct.pack("<III", MSURF.get(i, 0), MTRI[i] // 18 if i in MTRI else 0, len(cells) // 4), i16(cells), struct.pack("<I", len(tb) // 4), tb]
    for lst, w in ((CARRIER, 9), (uptile, 3), (FILLG, 6)):
        n, v = tab(lst, w, [-1] + [0] * (w - 1)); o += [n, i16(v)]
    n, v = tab(STATFIG, 24, [-1] + [0] * 23); o += [n, struct.pack("<%di" % len(v), *v)]
    o.append(b"END1")
    tmp = out + ".tmp"
    with open(tmp, "wb") as f:
        for b in o: f.write(b)
    os.replace(tmp, out)   # whole file at once: the running game never reads half of it
    print("patch_lights: light data file %s (%.1f MB, %d corrections, %d meshes)" % (out, os.path.getsize(out) / 1e6, len(rows), len(MESHES)))
if DATABIN:
    corr_table(); sys.exit(0)
LTDATABIN_C = r'''/* LK_LTDATABIN v1 (tools/patch_lights.py, 2026-12-04): test aid LANDSTALKER_LIGHTDATA=<file> (written by 'patch_lights.py --data-bin FILE' / tools/lightquick.sh in seconds):
   the light shape tables (corrections, meshes, model triangles, carriers, unpaint tiles, fill grounds, statue figures) are read from that file instead of the built-in ones,
   at start and again whenever the file changes (checked every 15 frames): the room's light is rebuilt, no build needed.  Unset = the built-in tables (normal game). */
#include <sys/stat.h>
typedef struct { unsigned char *buf; void *aux; } lk_ltd_gen_t;
long lk_ltd_shot_at = -1;   /* LANDSTALKER_LIGHTDATA_SHOT=N: frame of the next picture after a light data load (patch_gpu.py PRESENT_SHOT writes it) */
static lk_ltd_gen_t lk_ltd_g[3]; static int lk_ltd_gi;
static int lk_ltd_load(const char *pth) {
  FILE *f = fopen(pth, "rb"); long sz; unsigned char *b, *p, *e; uint32_t n, i, nm, k; lk_lt_corr_t *corr; const int16_t (**mesh)[4]; const float **mt; unsigned char *ms; int *mn; void *aux;
  if (!f) return 0; fseek(f, 0, SEEK_END); sz = ftell(f); fseek(f, 0, SEEK_SET);
  if (sz < 16 || !(b = (unsigned char *)malloc((size_t)sz))) { fclose(f); return 0; }
  if (fread(b, 1, (size_t)sz, f) != (size_t)sz || memcmp(b, "LKLTDAT1", 8) || memcmp(b + sz - 4, "END1", 4)) { fclose(f); free(b); printf("lightdata: %s unreadable\n", pth); return 0; }
  fclose(f); p = b + 8; e = b + sz;
#define LK_LTD_U32(v) do { if (p + 4 > e) goto bad; memcpy(&(v), p, 4); p += 4; } while (0)
#define LK_LTD_SKIP(bytes) do { p += ((bytes) + 3) & ~3u; if (p > e) goto bad; } while (0)
  LK_LTD_U32(n); { const int16_t *r = (const int16_t *)p; LK_LTD_SKIP(18u * n); LK_LTD_U32(nm);
    aux = calloc(1, n * sizeof(lk_lt_corr_t) + (nm + 1) * (sizeof(void *) * 2 + sizeof(int) + 1) + 16); if (!aux) goto bad;
    corr = (lk_lt_corr_t *)aux; mesh = (const int16_t (**)[4])(corr + n); mt = (const float **)(mesh + nm + 1); mn = (int *)(mt + nm + 1); ms = (unsigned char *)(mn + nm + 1);
    for (i = 0; i < n; i++) { corr[i].room = r[9 * i]; corr[i].op = (uint8)r[9 * i + 1]; for (k = 0; k < 7; k++) corr[i].a[k] = r[9 * i + 2 + k]; } }
  for (i = 0; i < nm; i++) { uint32_t su, tn, nc, nf; LK_LTD_U32(su); LK_LTD_U32(tn); LK_LTD_U32(nc); mesh[i] = (const int16_t (*)[4])p; LK_LTD_SKIP(8u * nc); LK_LTD_U32(nf);
    mt[i] = nf ? (const float *)p : 0; LK_LTD_SKIP(4u * nf); ms[i] = (unsigned char)su; mn[i] = (int)tn; }
  mesh[nm] = 0; mt[nm] = 0; mn[nm] = 0; ms[nm] = 0;
  { const int16_t *cr, *up, *fg; const int32_t *sf;
    LK_LTD_U32(n); cr = (const int16_t *)p; LK_LTD_SKIP(18u * n); LK_LTD_U32(n); up = (const int16_t *)p; LK_LTD_SKIP(6u * n);
    LK_LTD_U32(n); fg = (const int16_t *)p; LK_LTD_SKIP(12u * n); LK_LTD_U32(n); sf = (const int32_t *)p; LK_LTD_SKIP(96u * n);
    if (p + 4 != e) goto bad2;
    lk_lt_corr = corr; lk_lt_meshes = mesh; lk_lt_mtris = mt; lk_lt_mtrin = mn; lk_lt_msurf = ms;
    lk_lt_carrier = (const int16_t (*)[9])cr; lk_lt_uptile = (const int16_t (*)[3])up; lk_lt_fillg = (const int16_t (*)[6])fg; lk_sf_tab = (const int32_t (*)[24])sf; }
  lk_ltd_gi = (lk_ltd_gi + 1) % 3; free(lk_ltd_g[lk_ltd_gi].buf); free(lk_ltd_g[lk_ltd_gi].aux);   /* the one before the last stays alive one more load (nothing may still read it) */
  lk_ltd_g[lk_ltd_gi].buf = b; lk_ltd_g[lk_ltd_gi].aux = aux;
  { const char *e = getenv("LANDSTALKER_LIGHTDATA_SHOT"); if (e && atoi(e) > 0) lk_ltd_shot_at = platform_frame_number() + atoi(e); }   /* test aid: a presented GPU picture N frames after each load (tools/lightspot.py --park) */
  printf("lightdata: %s loaded (%ld bytes, %u meshes) at frame %ld\n", pth, sz, nm, platform_frame_number()); fflush(stdout); return 1;
 bad2: free(aux);
 bad: free(b); printf("lightdata: %s damaged\n", pth); fflush(stdout); return 0;
#undef LK_LTD_U32
#undef LK_LTD_SKIP
}
int lk_ltd_poll(void) { static int on = -1; static const char *pth; static long long mt = -1, sz = -1; static unsigned cnt; struct stat st;
  if (on < 0) { pth = getenv("LANDSTALKER_LIGHTDATA"); on = pth && *pth; }   /* test aid: light shape tables from this file (tools/lightquick.sh), re-read when it changes */
  if (!on || (cnt++ % 15u)) return 0;
  if (stat(pth, &st) || ((long long)st.st_mtime == mt && (long long)st.st_size == sz)) return 0;
  mt = (long long)st.st_mtime; sz = (long long)st.st_size;
  return lk_ltd_load(pth); }
'''
p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER in s:
    print("vdp_render.c already patched:", VER); sys.exit(0)

def rep(a, b):
    global s
    assert s.count(a) == 1, f"vdp_render.c layout changed: {a[:70]!r} ({s.count(a)}x)"
    s = s.replace(a, b, 1)

MODULE = r'''/* ---- %s: lighting from flames with height map geometry and figure shadows (tools/patch_lights.py) ---- */
static int lk_lt_o = -1, lk_lt_dbg = -1;
int lk_lt_get(void) { if (lk_lt_o < 0) { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_LIGHTING"); char pth[512]; FILE *f; int v = 1; snprintf(pth, sizeof pth, "%%s/.landstalker_lighting", h ? h : "."); f = fopen(pth, "r"); if (f) { if (fscanf(f, "%%d", &v) != 1) v = 1; fclose(f); } if (e && *e) v = atoi(e); lk_lt_o = v ? 1 : 0; } return lk_lt_o; }   /* LK_LTDEFON v1 (user 2026-11-13 'ist reif fuer an als Standard'): default On (was Off); without working GPU filters the light stays off anyway (lk_gl_lighton) */
void lk_lt_set(int v) { const char *h = getenv("HOME"); char pth[512]; FILE *f; lk_lt_get(); lk_lt_o = v ? 1 : 0; snprintf(pth, sizeof pth, "%%s/.landstalker_lighting", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%%d\n", lk_lt_o); fclose(f); } }
#define LK_LT_BW 76                     /* blocks of 32 px over the room picture (304 x 152 tiles = 2432 x 1216 px) */
#define LK_LT_BH 38
#define LK_LT_NL 8                      /* lights per block (v3: the nearest ones; was the first 6) */
#define LK_LT_ML 96                     /* lights per room (v3: lava fields; was 32) */
#define LK_LT_RAD 120.0f   /* v2: was 90, the floor under high wall torches stayed dark (room 177) */
static int lk_lt_gen;   /* generation of the room's light data: bumped by lk_lt_free (the GPU blocks' read-back lk_gs of an older one is stale); the CPU light blocks are gone since 2026-11-12 */
typedef struct { float x, y, z; float r, g, b; int lava; uint32_t base; float k, rad; float hw; int tan; float hv; float own; } lk_lt_light;   /* own: LK_GLCARRIER v1 radius of the flame's own stand column (no shadow from it), 0 = none */   /* LK_LTWIDE v2: hw = half the width of the drawn fire along its wall (0 = a small flame), tan 1 = along x, 2 = along y */   /* k: strength, rad: reach (LK_LT_RAD; castle torches more, user 2026-11-04) */   /* base: the AnimatedTilesetData entry of the flame (kind of torch) */
static lk_lt_light lk_lt_l[LK_LT_ML]; static int lk_lt_nfl, lk_lt_nl, lk_lt_room = -2, lk_lt_zmax, lk_lt_zmin = -40; static uint32_t lk_lt_hash; static long lk_lt_frame = -1;
static int16_t lk_lt_top[74][74];
static int16_t lk_lt_gh[74][74];   /* v6: the game's heights (lk_lt_top = ours: outdoor objects raised to their drawn height for the view ray); the sun's shadow march uses these + lk_lt_fh */
#define LK_LT_FN 296                /* v7: fine object height field, 4 units per entry (74 * 16 / 4) */
#define LK_LT_IPEN 4.0f            /* indoor soft shadow edges (lk_lt_term): lit share = min over the march of IPEN * clearance / distance */
#define LK_LT_PEN 12.0f             /* v7: penumbra: lit share = min over the march of PEN * clearance / horizontal distance */
static int16_t lk_lt_fh[LK_LT_FN][LK_LT_FN], lk_lt_fo[LK_LT_FN][LK_LT_FN]; static int lk_lt_fhmax;   /* v7: object top + owner object per sub column */
/* v9 FINE FIELD INDOORS + SLABS (LK_LTFINE v1, 2026-11-08, user: 'erst das Licht sauber hinkriegen', LIGHT_PROXY_PLAN 'NEXT BIG STEP'):
   (1) indoors lk_lt_fo[sy][sx] = LK_LT_IFO marks a sub column whose height lk_lt_fh REPLACES the cell height (data ops box / mesh, 4 unit steps: round hulls, thin rims);
   (2) SLABS: one floating interval per sub column (lk_lt_sb bottom .. lk_lt_st top, st <= sb = none), indoors and outdoors: air below it (sails, arches, bridges, crowns).
   Only layer A pixels find their surface on a slab (the one pixel rule), every shadow march, the room light and the key light test it.  Rooms without such data
   take the old paths (lk_lt_ifine = 0, lk_lt_nslab = 0: bit exact).  Test aids LANDSTALKER_LT_FINE=0 (data ignored), LANDSTALKER_LT_IFORCE=1 (fine indoor paths without data: must equal the old ones) */
#define LK_LT_IFO 2047
/* REAL 3D LIGHT SHAPES stage 1 (LK_LTMODEL v1, 2026-11-08, user: 'echte 3D-Formen brauchen wir doch fuers Remake ohnehin', LIGHT_PROXY_PLAN 'REAL 3D LIGHT SHAPES'): indoors every sub column a
   Blender mesh (op mesh with an OBJ file) stamps is marked as MODEL OWNED (lk_lt_mown) and keeps the ground below the model (lk_lt_mg, the height before the first mesh stamped it).
   GPU only (GPU-first rule): the GPU view ray takes the model's real surface from a model buffer and sees the ground below the model in owned sub columns; the CPU and every
   shadow march keep the fine field.  Test aid LANDSTALKER_LT_MODEL=0 = off (the old fine field view ray). */
static uint8 lk_lt_mpg[LK_LT_FN][LK_LT_FN];   /* LK_LTPLANT v3: a plant owns this sub column = the room model still lays its ground top (a plant mesh has no ground) */
static uint8 lk_lt_mown[LK_LT_FN][LK_LT_FN]; static int16_t lk_lt_mg[LK_LT_FN][LK_LT_FN], lk_lt_mb[LK_LT_FN][LK_LT_FN];   /* + lk_lt_mb: the model's bottom (above mg + 4 = it floats: air below for the GPU's AO / key light) */ static int lk_lt_nmodel;
static int lk_lt_modelopt(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_MODEL"); v = e ? atoi(e) : 1; } return v; }
static int lk_lt_modelall(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_MODELALL"); v = e ? atoi(e) : 0; } return v; }   /* test aid: every Blender mesh as a real surface, also the unverified ones */
static int lk_lt_msok(int mi);   /* after the tables (LK_LT_CORR) */ static int lk_lt_roomopt(int room);   /* LK_LTROOM v1, below */
static int lk_lt_modelout(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_MODELOUT"); v = e ? atoi(e) : 1; } return v; }   /* outdoor rooms too (sun; 2026-11-08 late), test aid =0 */
static int16_t lk_lt_sb[LK_LT_FN][LK_LT_FN], lk_lt_st[LK_LT_FN][LK_LT_FN]; static int lk_lt_ifine, lk_lt_nslab;
static uint8 lk_lt_hk[LK_LT_FN][LK_LT_FN], lk_lt_hs[LK_LT_FN][LK_LT_FN]; static int16_t lk_lt_hb[LK_LT_FN][LK_LT_FN];   /* v9 SLAB HALO (soft shadow SIDES of slabs, user 2026-11-08):
   per sub column within 2 of a slab: the nearest slab sub column (hk = 1 + (dx + 2) + 5 (dy + 2), 0 none) and its interval (bottom hb, height 2 hs) */
typedef struct { float x, y; int16_t h, hh, U, V0, w, obj; } lk_lt_card;   /* upright card facing the sun, silhouette = drawn layer A picture: v7 one per SMALL object (tree, post), one per cell of class 3 objects (v6) */
static lk_lt_card lk_lt_c[1024]; static int lk_lt_nc;
typedef struct { uint8 type; int16_t x0, y0, x1, y1, z0, eave, ridge, obj, part; } lk_lt_proxy;   /* LIGHT PROXY (docs/LIGHT_PROXY_PLAN.md): invisible shape for light only; type 1 hip (box to eave + hip roof to ridge), 2 cone (centre (x0, y0), radius x1, z0 .. ridge); type 5 BUSHES / PINES (data op bushes / pines: CELLS x0..x1 / y0..y1, part 0 round bush / 1 pine cone, z0 = base, eave = top above base or 0 = each cell's game height, ridge = radius): one tree per raised cell */
static uint8 lk_lt_tk[74][74], lk_lt_tr[74][74]; static int16_t lk_lt_tb[74][74], lk_lt_tt[74][74], lk_lt_to[74][74];   /* RECURRING OBJECTS per cell (catalogue + data ops bushes / pines):
     kind 1 round bush (sphere radius tr, top tt) / 2 pine (cone base tb + 4 .. tt, radius tr) / 3 flat (flower bed: no shape, none over it), base tb, owner object lk_lt_to (= the type 5 proxy's obj); 0 = none */
static uint8 lk_lt_walk[74][74];   /* the game's height map cell is walkable (not blocked, $4x / $2x clear): an automatic hip never stands on such a cell of its own base height (Nigel would be inside it) */
static lk_lt_proxy lk_lt_px[255]; static int lk_lt_npx; static uint8 lk_lt_prof[255][96];   /* type 3 LATHE (centre (x0, y0), z0, height ridge - z0): radius per unit of height from the sprite's drawn width per row (like Blender's screw modifier) */ static uint8 lk_lt_fp[LK_LT_FN][LK_LT_FN];   /* proxies of the room; lk_lt_fp = proxy + 1 of every sub column (0 none) */

static int16_t lk_lt_vt[LK_LT_FN][LK_LT_FN], lk_lt_vg[LK_LT_FN][LK_LT_FN], lk_lt_vm[74][74]; static __thread int lk_lt_rayA = 1;   /* 1 = layer A counts (2026-11-12: was left at 1 on the main thread by the first CPU light block; without CPU blocks it stayed 0 and the main thread's rays ignored layer A: the torch light of room 680 wrong) */   /* lk_lt_vg: proxy step 1b, the same without the proxies (pixels not drawn in layer A are ground: they pass the proxies); lk_lt_rayA = the pixel is drawn in layer A */   /* v7 speed: lk_lt_fcell of every sub column; per cell the 3 x 3 max of it (32767 = void / object near: no skip) */
static int16_t lk_lt_hd[74][74];   /* v7 speed: per cell the highest thing (field / cards) the sun ray can still meet from this cell on (3 x 3 dilated), cards only */
static int16_t lk_lt_bb[1024][5], lk_lt_sgnd[1024], lk_lt_omax[1024]; static uint8 lk_lt_ocl[1040];   /* LK_LTOCL v1 (2026-11-18, GitHub #21): 1040, not 1024: the extrude object writes id 1031 (lk_lt_extrude); with 1024 that write landed in the NEXT variable in memory, which one depends on the compiler: harmless with gcc (Linux build), the figure ground shadow got vertical stripes with clang / zig (Windows build). Readers still test < 1024. */   /* lk_lt_sgnd: v7 ground around a SMALL object (its collision box is no picture: light and shadow use the ground + the card) */ static int16_t lk_lt_part[74][74], lk_lt_pb[2048][4]; static uint8 lk_lt_pkeep[74][74], lk_lt_wat[74][74], lk_lt_flat[74][74];   /* lk_lt_flat: cells marked flat by data/light_proxies.json */
typedef struct { int16_t room; uint8 op; int16_t a[7]; } lk_lt_corr_t;   /* corrections from data/light_proxies.json (op 1 flat, 2 water, 3 remove, 4 hip; cells inclusive, heights in units) */
/*LK_LT_CORR*/   /* lk_lt_wat: water cells filled by us (no part of any object) */ static int16_t lk_lt_pb2[2048][4];   /* box of the kept cells per part */   /* v7: equal height parts of the objects + their boxes (mirror boxes of the fine field) */   /* v7: per outdoor object: footprint box (cells) + cell count; class 1 small (one card), 2 building (fine field), 3 other (a card per cell, v6) */
static int lk_lt_msok(int mi) { return lk_lt_mtrin[mi] > 0 && (lk_lt_msurf[mi] || lk_lt_modelall()); }
static int16_t lk_lt_obj[74][74];
static float lk_lt_flk[LK_LT_ML];
static lk_lt_light lk_lt_sw; static float lk_lt_swk; static int lk_lt_swon;   /* v3: glow of Nigel's sword (EquippedSword $FF114E 1..4), a light that moves: no cache, no shadow */
typedef struct { float fx, fy, fz; int ax, ay; float sun; int tag; int type; float bsplit; } lk_lt_fig;   /* type: entity type +3B (LK_LTBOOKFL v1), -1 statue */   /* tag (v7): entity offset / 0x80 + 1 = lk_lt_spre of its own sprite pixels */
static lk_lt_fig lk_lt_f[16]; static int lk_lt_nf, lk_lt_on;
int lk_lt_nigfig(void) { int j; for (j = 0; j < lk_lt_nf && j < 16; j++) if (lk_lt_f[j].tag == 1) return j; return -1; }   /* LK_SSGPU v2: the figure index of Nigel (tag 1 = entity offset 0) or -1, for the GPU sprint blend */
static float lk_lt_fb[512][12]; static int lk_lt_nfb, lk_lt_fbj[512], lk_lt_fmall, lk_lt_fmask, lk_lt_pbox[LK_LT_ML][16][4], lk_lt_curx, lk_lt_cury;   /* pbox: v8 SPEED, screen box of each flame / figure shadow (lk_lt_shadowed skips pixels outside) */ static void lk_lt_fmkbuild(void);   /* v8 SPEED: per figure the screen region its shadow can fall into (key light): its card box x0 y0 x1 y1 swept along (ex, ey); figsun only there, only those figures */
static float lk_lt_thinz = 16.0f;   /* the flame check of lk_lt_thin: a light within one cell at most this far below the column top */
static int16_t lk_lt_thin[74][74];   /* indoors: a THIN free standing column (pillar / post: <= 4 blocked cells of one height, higher than all neighbours) -> the floor around it, else -32768;
     layer B pixels (walls / floors behind it) pass through it, only its own layer A pixels sit on it (user 2026-11-04: the torches stood in a lit box = the pillar's collision column);
     kept only under a flame; such a pillar casts no shadow either (its 16 x 16 collision column under its own flame shaded the room: user 2026-11-05) */
static int lk_lt_sun, lk_lt_ztop;   /* v5: outdoor room lit by the sun (tilesets 0 / 7 / 12 / 13 / 14 / 17), highest floor */
static float lk_lt_sd[3] = { -0.72f, -0.26f, 0.64f }, lk_lt_sS = 0.70f, lk_lt_sK = 0.6f;   /* v5: unit vector to the sun, shadow level, sun strength (lk_lt_sunp) */
/* LK_DAYNIGHT v1 (user 2026-11-06: 'Tag-Nacht-Wechsel: die Sonne draussen soll wandern, Schatten laenger wenn sie tiefer steht, nach dem Sonnenstand ausgerichtet; Farblicht nach Tageszeit;
   die Zeichnung der Schatten ruckelt; eine Taste fuer den Zeitraffer; optional im Menue').  SMOOTH SUN STEPS: the blocks keep showing the shadows of the current direction (lk_lt_sd)
   while the light worker computes the share for the next direction (lk_lt_sdn, early exit field lk_lt_hdn) into b->sunn; when every block has it, the two are crossfaded
   (lk_dn_mix 0..256) and then swapped.  Blocks made during a step compute both.  Used by the day / night cycle and by the sun test aid (L5 + right stick, was: drop all blocks). */
static double lk_dn_st0 = -1.0, lk_dn_st1 = -1.0; static float lk_lt_sdf[3];   /* LK_DAYNIGHT v5: time of the shown direction / of the next one; the direction the figures' sun shadows use (blended) */
static float lk_lt_sdn[3]; static int16_t lk_lt_hdn[74][74]; static volatile int lk_dn_hdok; static int lk_dn_upd, lk_dn_gen = 1, lk_dn_mix, lk_dn_on, lk_dn_night; static float lk_dn_amb3[3], lk_dn_sun3[3], lk_dn_sunk = 1.0f;   /* upd: 0 none, 1 the worker computes sunn, 2 crossfade */
static __thread const float *lk_lt_sdp; static __thread int16_t (*lk_lt_hdp)[74];
static void lk_dn_cancel(void); static int lk_dn_iswt(uint32 c); int lk_dn_get(void);
static float lk_lt_fadek = 1.0f;   /* v4 (user 2026-11-06: 'beim Raumwechsel blenden die beleuchteten Fenster und die Lichtstrahlen nicht richtig mit aus / ein'): brightness of the drawn colours (lk_o_pix, v5) against the room's palette ($FF0080, DarkenActivePalette $0009BE) 0..1; every ADDED light (shafts, motes, particles, window glass / window lights) is scaled by it */   /* per thread: the direction / early exit field the sun march uses (0 = lk_lt_sd / lk_lt_hd) */
static int lk_lt_umin = 1 << 30, lk_lt_umax = -(1 << 30), lk_lt_vmin = 1 << 30, lk_lt_vmax = -(1 << 30);   /* v7: picture area drawn in the last frame (prefetch around it) */   /* v7 test aid (DBG=5): time spent computing blocks in the last frame */
static int lk_lt_retry;               /* a new room whose planes were not built yet: look for lights again a few times */
static uint32_t lk_lt_pah;            /* v7: hash of the layer A plane at the last rebuild (outdoors a retry rebuilds only when the picture changed: 12 rebuilds of 40..70 ms each stuttered) */
static uint32_t lk_lt_pahash(void) { uint32_t h = 2166136261u; int x, y; for (y = 0; y < 152; y++) for (x = 0; x < 304; x++) h = (h ^ (lk_o_pa[y][x] & 0x1FFFF)) * 16777619u; return h; }
static uint8 lk_lt_pair[LK_LT_ML][16];        /* light k / figure j close enough for a shadow */
static float lk_lt_pn[LK_LT_ML][16][2];       /* v4: per pair the horizontal direction figure -> light: the shadow card faces the light (a camera-facing card cast thin streaks from lights beside the figure, user 2026-11-03: 'Silhouette kaum erkennbar') */
static int lk_lt_cell(int cx, int cy) { return (cx < 0 || cy < 0 || cx >= 74 || cy >= 74) ? -32768 : lk_lt_top[cy][cx]; }
static int lk_lt_fdiv(int a, int b) { return a >= 0 ? a / b : -((-a + b - 1) / b); }
static int lk_lt_side(int cx, int cy, int pcx, int pcy, int z) {   /* v3: which side the ray entered (cx, cy) from; both indices change in the same step on every 16th picture column, then the neighbour that is solid decides (was always +x: box-shaped dark stripes on +y walls, user: church wall by the books) */
  int ty, tx;
  if (cx == pcx) return 3;
  if (cy == pcy) return 2;
  ty = lk_lt_cell(pcx, cy); tx = lk_lt_cell(cx, pcy);
  if (z <= ty && z > tx) return 3;
  if (z <= tx && z > ty) return 2;
  return 2;
}
static int lk_lt_doorvoid(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_DOORVOID"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTDOORVOID v1 test aid */
static int lk_lt_watdoor(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_WATDOOR"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTWATDOOR v1 test aid (0 = old) */
static int lk_lt_isdoorft(int x, int y) { int t = UW(0xFFD192 + 148 * y + 2 * x) & 0x3F; return (t >= 1 && t <= 4) || t == 6; }   /* the game's floor type of height map cell (x, y): 01..04 / 06 = doors (FORMATS) */
static int lk_lt_doormix(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_DOORMIX"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTDOORMIX v1 test aid (0 = old: a slot between the void and a tall cell counts as a door) */
static int lk_lt_doorpit(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_DOORPIT"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTDOORPIT v1 test aid (0 = old door niche fill) */
static uint8 lk_lt_dwat[74][74]; static int lk_lt_dwatroom = -1;   /* LK_LTDWATDOOR v1: cells set by a data op "water" in this room (an explicit measurement: never a door niche) */
static int lk_lt_dwatdoor(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_DWATDOOR"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTDWATDOOR v1 test aid (0 = old: the door niche fill could raise data water cells) */
static int lk_lt_doormesh(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_DOORMESH"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTDOORMESH v1 test aid (0 = old door niche fill) */
static int lk_lt_dent(int cx, int cy, int cf) {   /* v4: room cell (cx, cy) is part of a narrow recess (<= 3 cells wide across the wall) = a door niche in the wall (room 5, user 2026-11-03: light stripe at the right door); the wall beside it stays a wall */
  int n = 1, d, ax = cf == 3, ay = cf == 2;
  for (d = 1; d <= 3 && lk_lt_cell(cx - d * ax, cy - d * ay) > -32768; d++) n++;
  for (d = 1; d <= 3 && lk_lt_cell(cx + d * ax, cy + d * ay) > -32768; d++) n++;
  if (n > 3) return 0;
  for (d = 1; d <= 4 && lk_lt_cell(cx - d * ay, cy - d * ax) > -32768; d++) ;   /* LK_LTNICHE v1 (user 2026-11-12, room 703 'harte Kanten': a dark stripe on the corridor wall): a niche is also SHALLOW;
     a corridor 2 cells wide that runs >= 4 cells on to the back is no niche: the ray must leave the void gap in front of it (else the gap's face was kept = the wrong surface) */
  return d <= 4;
}
static const float lk_lt_fcs[16] = { 0.707106781f, 0.831469612f, 0.923879533f, 0.98078528f, 1.0f, 0.98078528f, 0.923879533f, 0.831469612f, 0.707106781f, 0.555570233f, 0.382683432f, 0.195090322f, 6.123234e-17f, -0.195090322f, -0.382683432f, -0.555570233f }, lk_lt_fsn[16] = { -0.707106781f, -0.555570233f, -0.382683432f, -0.195090322f, 0.0f, 0.195090322f, 0.382683432f, 0.555570233f, 0.707106781f, 0.831469612f, 0.923879533f, 0.98078528f, 1.0f, 0.98078528f, 0.923879533f, 0.831469612f };   /* v9: face codes 4 + k = a SLANTED side face of the fine field indoors, normal at -45 + 11.25 k degrees (k 4 / 12 = codes 2 / 3) */
static const float lk_lt_fbc[15] = { 0.773010453f, 0.881921264f, 0.956940336f, 0.995184727f, 0.995184727f, 0.956940336f, 0.881921264f, 0.773010453f, 0.634393284f, 0.471396737f, 0.290284677f, 0.0980171403f, -0.0980171403f, -0.290284677f, -0.471396737f }, lk_lt_fbs[15] = { -0.634393284f, -0.471396737f, -0.290284677f, -0.0980171403f, 0.0980171403f, 0.290284677f, 0.471396737f, 0.634393284f, 0.773010453f, 0.881921264f, 0.956940336f, 0.995184727f, 0.995184727f, 0.956940336f, 0.881921264f };   /* the boundaries between the 16 directions (-39.375 + 11.25 j degrees); the same literals in patch_gpulight.py */
#define LK_LT_OFF(nx, ny, d) (((nx) != 0.0f && (ny) != 0.0f) ? 5.0f : (d))   /* v9: marches / the room light start further out in front of a SLANTED face (its 4 unit stair steps would shade the point) */
static float lk_lt_fnx(int f) { return f == 2 ? 1.0f : f >= 4 && f < 20 ? lk_lt_fcs[f - 4] : 0.0f; }   /* normal of a face code: 1 floor, 2 +x, 3 +y, 4..19 slanted (round hulls: a stair of */
static float lk_lt_fny(int f) { return f == 3 ? 1.0f : f >= 4 && f < 20 ? lk_lt_fsn[f - 4] : 0.0f; }   /* 4 unit sub columns would shade as stripes of +x / +y) */
static int lk_lt_bushe(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_BUSHELL"); v = e ? atoi(e) : 1; } return v; }   /* v9 test aid: 0 = the old round sphere */
#define LK_LT_BSQ (lk_lt_bushe() ? 0.8f : 1.0f)   /* v9 BUSH (user 2026-11-08 'fuer die Buesche bitte auch, gab es auch schon eine Remake-Form'): the crown of remake/lib/kit_c.py bushes() = squashed to 0.8 of its width, air below on a Y stem */
static int lk_lt_pinet(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_PINETIER"); v = e ? atoi(e) : 1; } return v; }   /* test aid: 0 = the old smooth cone */
static float lk_lt_pinr(float f) {   /* v9 PINE PROFILE (user 2026-11-08: 'Lichtform fuer die Kiefer genauer, 3D-Kiefern haben wir im Remake'): radius share at height share f of the crown
     (0 = crown foot, 1 = tip) like remake/lib/kit_c.py pine(): 6 drooping tiers, each starts at the cone's radius and narrows to 45 %% of it; GLSL pinr() the same */
  float k, t; if (f < 0.0f || f >= 1.0f) return 0.0f;
  if (!lk_lt_pinet()) return 1.0f - f;
  k = floorf(f * 6.0f); t = f * 6.0f - k; return (1.0f - k / 6.0f) * (1.0f - 0.55f * t); }
static int lk_lt_ifh(int sx, int sy, int thin) {   /* v9: indoor height of a sub column: the data's height (lk_lt_fo = LK_LT_IFO) or the cell's (+ the thin column rule) */
  int cx, cy, t;
  if (sx < 0 || sy < 0 || sx >= LK_LT_FN || sy >= LK_LT_FN) return -32768;
  if (lk_lt_fo[sy][sx] == LK_LT_IFO) return lk_lt_fh[sy][sx];
  cx = sx >> 2; cy = sy >> 2; t = lk_lt_top[cy][cx];
  if (thin && lk_lt_thin[cy][cx] > -32768) t = lk_lt_thin[cy][cx];
  return t; }
static int lk_lt_hasslab(int sx, int sy) { return sx >= 0 && sy >= 0 && sx < LK_LT_FN && sy < LK_LT_FN && lk_lt_st[sy][sx] > lk_lt_sb[sy][sx]; }
static int lk_lt_slabin(int sx, int sy, float z) { return lk_lt_hasslab(sx, sy) && z > (float)lk_lt_sb[sy][sx] && z < (float)lk_lt_st[sy][sx]; }   /* v9: a point inside a slab */
static float lk_lt_slabcl(int sx, int sy, float z) {   /* v9: vertical clearance of a point from the slab of its sub column (9999 = none, 0 = inside) */
  float b, t; if (!lk_lt_hasslab(sx, sy)) return 9999.0f;
  b = (float)lk_lt_sb[sy][sx]; t = (float)lk_lt_st[sy][sx]; return z <= b ? b - z : z >= t ? z - t : 0.0f; }
static float lk_lt_halocl(float x, float y, float z) {   /* v9: horizontal distance from (x, y) to the nearest slab beside it whose height range holds z (9999 = none); GLSL halocl() the same */
  int sx = (int)floorf(x / 4.0f), sy = (int)floorf(y / 4.0f), k; float b, t, x0, y0, ex, ey;
  if (sx < 0 || sy < 0 || sx >= LK_LT_FN || sy >= LK_LT_FN || !(k = lk_lt_hk[sy][sx])) return 9999.0f;
  b = (float)lk_lt_hb[sy][sx]; t = b + 2.0f * (float)lk_lt_hs[sy][sx]; if (z <= b || z >= t) return 9999.0f;
  x0 = 4.0f * (float)(sx + (k - 1) %% 5 - 2); y0 = 4.0f * (float)(sy + (k - 1) / 5 - 2);
  ex = x < x0 ? x0 - x : x > x0 + 4.0f ? x - x0 - 4.0f : 0.0f; ey = y < y0 ? y0 - y : y > y0 + 4.0f ? y - y0 - 4.0f : 0.0f;
  return sqrtf(ex * ex + ey * ey); }
static int lk_lt_kslant(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_KSLANT"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-08: key light fades in over slanted faces */
static int lk_lt_occ(int sx, int sy, int z, int thin) {   /* v9: integer height z is solid at a sub column for the view ray (ground or, for layer A, a slab) */
  if (z <= lk_lt_ifh(sx, sy, thin)) return 1;
  return lk_lt_rayA && lk_lt_hasslab(sx, sy) && z >= lk_lt_sb[sy][sx] && z <= lk_lt_st[sy][sx]; }
static __thread int lk_lt_rob;   /* v8 MT: per thread; v6: the first outdoor object (lk_lt_obj) the last view ray passed */
static int lk_lt_fcell(int sx, int sy) { int t, o; if (sx < 0 || sy < 0 || sx >= LK_LT_FN || sy >= LK_LT_FN) return -32768; o = lk_lt_fo[sy][sx];   /* v7: buildings = game height + fine field; other objects = the raised cell of v6 */
  t = lk_lt_gh[sy >> 2][sx >> 2]; { int ob = lk_lt_obj[sy >> 2][sx >> 2]; if (ob > 0 && ob < 1024 && lk_lt_ocl[ob] == 1) t = lk_lt_sgnd[ob]; } if (o && lk_lt_fh[sy][sx] > t) t = lk_lt_fh[sy][sx]; return t; }
static int lk_lt_rfocc(int sx, int sy, int z) { return z <= lk_lt_fcell(sx, sy) || (lk_lt_hasslab(sx, sy) && z >= lk_lt_sb[sy][sx] && z <= lk_lt_st[sy][sx]); }   /* v9: solid for the outdoor view ray (slabs: layer A) */
static int lk_lt_rayf(int U, int V, int *zo) {   /* v7: outdoors with objects: the view ray through the game's heights + the fine object field (4 units), so drawn roofs / crowns
     are where the sun's march sees them (v6 raised whole cells: a church cell stood as a column over the path); faces from the sub column steps; lk_lt_rob = owner of the hit */
  int D = U - 1184, z, psx = -999, psy = -999, ptop = -32768, pin = 0, cf = 0, cz = 0;
  for (z = lk_lt_ztop + 2 < lk_lt_zmax ? lk_lt_ztop + 2 : lk_lt_zmax; z >= lk_lt_zmin; z--) {   /* v9: down to -40 (the drawn sea of the ship rooms lies at -22; no game height is below 0: rooms without such data unchanged) */   /* v7 speed: nothing stands above lk_lt_ztop */
    int sx = lk_lt_fdiv(2 * V + 2 * z + D, 8), sy = lk_lt_fdiv(2 * V + 2 * z - D, 8), top = sx >= 0 && sy >= 0 && sx < LK_LT_FN && sy < LK_LT_FN ? (lk_lt_rayA ? lk_lt_vt[sy][sx] : lk_lt_vg[sy][sx]) : -32768, in = top > -32768;
    if (cf && in && z > top && !lk_lt_dent(sx >> 2, sy >> 2, cf)) cf = 0;
    if (in && !lk_lt_rob && lk_lt_fo[sy][sx] && lk_lt_rayA) lk_lt_rob = lk_lt_fo[sy][sx];
    if (lk_lt_nslab && lk_lt_rayA && lk_lt_hasslab(sx, sy) && z >= lk_lt_sb[sy][sx] && z <= lk_lt_st[sy][sx]) { *zo = z;   /* v9: a slab (layer A pixels only) */
      if ((sx == psx && sy == psy) || psx == -999 || z == lk_lt_st[sy][sx]) return 1;
      if (sx == psx) return 3;
      if (sy == psy) return 2;
      return lk_lt_rfocc(psx, sy, z) && !lk_lt_rfocc(sx, psy, z) ? 3 : 2; }
    if (z <= top) { *zo = z; if (lk_lt_fo[sy][sx] && lk_lt_rayA) lk_lt_rob = lk_lt_fo[sy][sx];
      if ((sx == psx && sy == psy) || psx == -999 || z == top) return 1;
      if (sx == psx) return 3;
      if (sy == psy) return 2;
      { int ty = lk_lt_fcell(psx, sy), tx = lk_lt_fcell(sx, psy); if (z <= ty && z > tx) return 3; return 2; } }
    if (psx != -999 && pin && !in && z > ptop && !cf) { int ty = lk_lt_fcell(psx, sy), tx = lk_lt_fcell(sx, psy); cz = z; cf = sx == psx ? 3 : sy == psy ? 2 : (ty == -32768 && tx > -32768 ? 3 : 2); }
    psx = sx; psy = sy; ptop = top; pin = in;
    if (!cf && in && z - 16 > (int)lk_lt_vm[sy >> 2][sx >> 2] + 1) {   /* v7 speed: 16 steps stay inside the 3 x 3 cells around: nothing to hit, no void, no object there -> same result */
      z -= 15; psx = lk_lt_fdiv(2 * V + 2 * z + D, 8); psy = lk_lt_fdiv(2 * V + 2 * z - D, 8); ptop = lk_lt_rayA ? lk_lt_vt[psy][psx] : lk_lt_vg[psy][psx]; pin = 1; }
  }
  if (cf) { *zo = cz; return cf; }
  return 0;
}
static int lk_lt_idiag(int sx, int sy, int z, int f) {   /* v9: the normal of a fine field side face from the shape around it: occupancy gradient over 7 x 7 sub columns at the hit height,
     quantised to 16 directions by sign tests against fixed boundary vectors (no atan: the GLSL copy idiag gives the same code); a straight wall stays 2 / 3 */
  int dx, dy, gx = 0, gy = 0, j, k = 0;
  for (dy = -3; dy <= 3; dy++) for (dx = 1; dx <= 3; dx++) { gx += lk_lt_occ(sx - dx, sy + dy, z, 0) - lk_lt_occ(sx + dx, sy + dy, z, 0); gy += lk_lt_occ(sx + dy, sy - dx, z, 0) - lk_lt_occ(sx + dy, sy + dx, z, 0); }
  if (gx + gy <= 0) return f;   /* no direction towards the camera: keep the step's face */
  for (j = 0; j < 15; j++) if (lk_lt_fbc[j] * (float)gy - lk_lt_fbs[j] * (float)gx > 0.0f) k++;
  return k == 4 ? 2 : k == 12 ? 3 : 4 + k; }
static int lk_lt_rayi(int U, int V, int *zo) {   /* v9: lk_lt_ray with the fine field indoors (data heights per sub column) and the slabs; a step where neither the current nor the
     previous sub column holds such data decides exactly as lk_lt_ray (cells; LANDSTALKER_LT_IFORCE=1 checks that) */
  int D = U - 1184, z, pcx = -999, pcy = -999, psx = -999, psy = -999, ptop = -32768, pin = 0, pfn = 0, cf = 0, cz = 0;
  for (z = lk_lt_zmax; z >= lk_lt_zmin; z--) {   /* v9: down to -40 (the drawn sea of the ship rooms lies at -22; no game height is below 0: rooms without such data unchanged) */
    int sx = lk_lt_fdiv(2 * V + 2 * z + D, 8), sy = lk_lt_fdiv(2 * V + 2 * z - D, 8), cx = lk_lt_fdiv(sx, 4), cy = lk_lt_fdiv(sy, 4);
    int ins = sx >= 0 && sy >= 0 && sx < LK_LT_FN && sy < LK_LT_FN, sl = ins && lk_lt_rayA && lk_lt_st[sy][sx] > lk_lt_sb[sy][sx], fn = sl || (ins && lk_lt_fo[sy][sx] == LK_LT_IFO);
    int top = lk_lt_ifh(sx, sy, !lk_lt_rayA), in = top > -32768;
    if (in && !lk_lt_rob && lk_lt_obj[cy][cx]) lk_lt_rob = lk_lt_obj[cy][cx];
    if (cf && in && z > top && !lk_lt_dent(cx, cy, cf)) cf = 0;
    if (sl && z >= lk_lt_sb[sy][sx] && z <= lk_lt_st[sy][sx]) { *zo = z;   /* a slab (layer A) */
      if ((sx == psx && sy == psy) || psx == -999 || z == lk_lt_st[sy][sx]) return 1;
      return lk_lt_idiag(sx, sy, z, sx == psx ? 3 : sy == psy ? 2 : lk_lt_occ(psx, sy, z, 0) && !lk_lt_occ(sx, psy, z, 0) ? 3 : 2); }
    if (z <= top) { *zo = z;
      if (!fn && !pfn) return (cx == pcx && cy == pcy) || pcx == -999 || z == top ? 1 : lk_lt_side(cx, cy, pcx, pcy, z);
      if ((sx == psx && sy == psy) || psx == -999 || z == top) return 1;
      return lk_lt_idiag(sx, sy, z, sx == psx ? 3 : sy == psy ? 2 : lk_lt_occ(psx, sy, z, 0) && !lk_lt_occ(sx, psy, z, 0) ? 3 : 2); }
    if (pcx != -999 && pin && !in && z >= ptop && !cf) { cz = z;
      if (!fn && !pfn) { int ty = lk_lt_cell(pcx, cy), tx = lk_lt_cell(cx, pcy); cf = cx == pcx ? 3 : cy == pcy ? 2 : (ty == -32768 && tx > -32768 ? 3 : 2); }
      else { int ty = lk_lt_ifh(psx, sy, 0), tx = lk_lt_ifh(sx, psy, 0); cf = sx == psx ? 3 : sy == psy ? 2 : (ty == -32768 && tx > -32768 ? 3 : 2); } }
    pcx = cx; pcy = cy; psx = sx; psy = sy; ptop = top; pin = in; pfn = fn;
  }
  if (cf) { *zo = cz; return cf; }
  return 0;
}
static int lk_lt_ray(int U, int V, int *zo) {   /* geometry of one picture pixel: 0 none, 1 floor, 2 face +x, 3 face +y; *zo = z of the hit */
  int D = U - 1184, z, pcx = -999, pcy = -999, ptop = -32768, pin = 0, cf = 0, cz = 0;
  if (lk_lt_sun && lk_lt_fhmax > -32768) return lk_lt_rayf(U, V, zo);   /* v7 */
  if (lk_lt_ifine) return lk_lt_rayi(U, V, zo);   /* v9 */
  for (z = lk_lt_zmax; z >= lk_lt_zmin; z--) {   /* v9: down to -40 (the drawn sea of the ship rooms lies at -22; no game height is below 0: rooms without such data unchanged) */
    int cx = lk_lt_fdiv(2 * V + 2 * z + D, 32), cy = lk_lt_fdiv(2 * V + 2 * z - D, 32), top = lk_lt_cell(cx, cy), in = top > -32768;
    if (in && !lk_lt_rayA && !lk_lt_sun && cx >= 0 && cy >= 0 && cx < 74 && cy < 74 && lk_lt_thin[cy][cx] > -32768) top = lk_lt_thin[cy][cx];
    if (in && !lk_lt_rob && lk_lt_obj[cy][cx]) lk_lt_rob = lk_lt_obj[cy][cx];
    if (cf && in && z > top && !lk_lt_dent(cx, cy, cf)) cf = 0;   /* v3: back on room cells after a void gap (beside a corridor that sticks out of the room, church room 700): the gap was no wall; v4: at any distance (a pit in front of the walkway of room 5 = void, was a high wall), unless those cells are a narrow door niche in the wall (room 5) */
    if (z <= top) { *zo = z; return (cx == pcx && cy == pcy) || pcx == -999 || z == top ? 1 : lk_lt_side(cx, cy, pcx, pcy, z); }
    if (pcx != -999 && pin && !in && z >= ptop && !cf) {   /* v8: >= (was >): a ray leaving the room exactly at the floor's back edge found nothing = a 1 pixel seam between floor and back wall (room 200 / 185, lightedges) */
      int ty = lk_lt_cell(pcx, cy), tx = lk_lt_cell(cx, pcy); cz = z; cf = cx == pcx ? 3 : cy == pcy ? 2 : (ty == -32768 && tx > -32768 ? 3 : 2); }   /* back wall candidate: the side that leads into the void */
    pcx = cx; pcy = cy; ptop = top; pin = in;
  }
  if (cf) { *zo = cz; return cf; }
  return 0;
}
static void lk_lt_pos(int U, int V, int z, float *x, float *y) { int D = U - 1184; *x = (float)(2 * V + 2 * z + D) * 0.5f; *y = (float)(2 * V + 2 * z - D) * 0.5f; }
static int lk_lt_solid(float x, float y, float z) { int cx = (int)floorf(x / 16.0f), cy = (int)floorf(y / 16.0f), t = lk_lt_cell(cx, cy);
  if (lk_lt_nslab && lk_lt_slabin((int)floorf(x / 4.0f), (int)floorf(y / 4.0f), z)) return 1;   /* v9 */
  if (lk_lt_ifine) return z < (float)lk_lt_ifh((int)floorf(x / 4.0f), (int)floorf(y / 4.0f), 1) - 0.5f;   /* v9: indoors only (the thin rule as below) */
  if (!lk_lt_sun && cx >= 0 && cy >= 0 && cx < 74 && cy < 74 && lk_lt_thin[cy][cx] > -32768) t = lk_lt_thin[cy][cx];
  return z < (float)t - 0.5f; }
static int lk_lt_aor;                 /* v8 ROOM LIGHT (user 2026-11-05, idea 1: 'Dungeon-Raeume ohne Lichtquelle wirken flach'): indoor rooms get soft corner shadows (ambient occlusion from the height map), also rooms without flames */
static uint8 lk_lt_vw[74][74];        /* v8: void cell that is a BACK WALL seen from the room: bit 0 looking -x, bit 1 looking -y (no room cell within 8 cells further on: not a pit / gap) */
static int lk_lt_zref = -32768;       /* v8: the room's main floor height (most walkable cells); lower floors get a little darker (depth) */
static int lk_lt_aoopt(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_AO"); v = e ? atoi(e) : 1; } return v; }   /* test aid: LANDSTALKER_LT_AO=0 switches the room light off */
static int lk_lt_aoh2(float x, float y, int dx, int dy, int slab) {   /* v8: top of what stands at (x, y) seen from direction (dx, dy); a back wall void = very high, other void = nothing */
  int cx = (int)floorf(x / 16.0f), cy = (int)floorf(y / 16.0f), t;
  if (cx < 0 || cy < 0 || cx >= 74 || cy >= 74) return (dx < 0 || dy < 0) ? 32767 : -32768;
  t = lk_lt_top[cy][cx];
  if (lk_lt_ifine) { int sx = (int)floorf(x / 4.0f), sy = (int)floorf(y / 4.0f); t = lk_lt_ifh(sx, sy, 0);   /* v9: fine heights; the room light takes a slab as an occluder up to its top */
    if (slab && lk_lt_st[sy][sx] > lk_lt_sb[sy][sx] && lk_lt_st[sy][sx] > t) t = lk_lt_st[sy][sx]; }
  if (t != -32768) return t;
  if ((dx < 0 && (lk_lt_vw[cy][cx] & 1)) || (dy < 0 && (lk_lt_vw[cy][cx] & 2))) return 32767;
  return -32768; }
static float lk_lt_aoenv(const char *n, float d) { const char *e = getenv(n); float v = e ? (float)atof(e) : d; return v < 0.0f ? 0.0f : v > 1.5f ? 1.5f : v; }
static float lk_lt_aok = -1.0f, lk_lt_aotop = -1.0f;   /* v8: strength of the corner shadows (test aid LANDSTALKER_LT_AOK) and how much darker walls are than floors under the light from above (LANDSTALKER_LT_AOTOP) */
#define LK_LT_AOK lk_lt_aok
static int lk_lt_key;                 /* v8 KEY LIGHT (user 2026-11-05: 'nirgends sieht man wirklich das Licht ... schraeg einfallen damit Schatten geworfen werden'): indoor rooms without flames get a soft light from above at an angle (lk_lt_sd), with shadows */
static float lk_lt_kA = 0.80f, lk_lt_kK = 0.30f, lk_lt_kaz = 330.0f, lk_lt_kel = 60.0f;   /* shadow level, light strength, direction (degrees as the sun: azimuth in the world x / y plane). 2026-11-12 (user '1', castle 67 table: 'unterm Tisch muesste ja auch ein Schatten sein'): 330 / 60 = from the screen's front right, as the original art is shaded (+x faces = doors / drawer fronts lit, +y faces dark); was 135 / 50 = from the screen's left: the light shone under tables and the shadows fell away from them, against the drawing */
static int lk_lt_keyopt(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_KEY"), *a = getenv("LANDSTALKER_LT_KAZ"), *l = getenv("LANDSTALKER_LT_KEL"), *s2 = getenv("LANDSTALKER_LT_KS");   /* test aids */
    v = e ? atoi(e) : 1; if (a) lk_lt_kaz = (float)atof(a); if (l) lk_lt_kel = (float)atof(l); if (lk_lt_kel < 10.0f) lk_lt_kel = 10.0f; if (lk_lt_kel > 89.0f) lk_lt_kel = 89.0f;
    if (s2) { lk_lt_kA = (float)atof(s2); if (lk_lt_kA < 0.3f || lk_lt_kA > 1.0f) lk_lt_kA = 0.80f; } lk_lt_kK = 1.10f - lk_lt_kA; }
  return v; }
static int lk_lt_kbwsoft(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_KBWSOFT"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-08: soft key light shadow of back walls */
static void lk_lt_keyset(void) { float az = lk_lt_kaz * 3.14159265f / 180.0f, el = lk_lt_kel * 3.14159265f / 180.0f; lk_lt_sd[0] = cosf(az) * cosf(el); lk_lt_sd[1] = sinf(az) * cosf(el); lk_lt_sd[2] = sinf(el); }
static float lk_lt_keyvisd(const float *sd, float px, float py, float pz) {   /* v8: share of the light from direction sd that reaches a point: march towards it through the height map (back wall voids = walls up to the room's top + 128), soft penumbra */
  static float kbw = -1.0f; float hl = sqrtf(sd[0] * sd[0] + sd[1] * sd[1]), res = 1.0f, t, wt;
  static float kpen = -1.0f; if (kpen < 0.0f) { const char *e = getenv("LANDSTALKER_LT_KPEN"); kpen = e ? (float)atof(e) : 3.0f; if (kpen < 0.5f) kpen = 0.5f; }   /* penumbra: smaller = softer (sun 12; the light from above is a wide opening, soft shadows: lightedges / user rule 'harte Lichtkanten = Fehler') */
  if (kbw < 0.0f) { const char *e = getenv("LANDSTALKER_LT_KBW"); kbw = e ? (float)atof(e) : 40.0f; if (kbw < 0.0f) kbw = 0.0f; }   /* test aid: height of the back walls for the key light above the main floor */
  wt = (lk_lt_zref > -32768 ? (float)lk_lt_zref : 0.0f) + kbw; if (wt < (float)lk_lt_ztop + 1.0f) wt = (float)lk_lt_ztop + 1.0f;   /* the light falls in from inside the room (an opening above it): a back wall shades only a band along its foot, not the whole room (room 12) */
  int dx = sd[0] > 0.01f ? 1 : sd[0] < -0.01f ? -1 : 0, dy = sd[1] > 0.01f ? 1 : sd[1] < -0.01f ? -1 : 0;
  if (hl < 1e-3f) hl = 1e-3f;
  for (t = 2.0f; t < 600.0f; t += t < 32.0f ? 1.0f : 2.0f) {
    float x = px + sd[0] * t, y = py + sd[1] * t, z = pz + sd[2] * t, hh, d, r; int h;
    if (z > wt && (!lk_lt_kbwsoft() || kpen * (z - wt) >= res * t * hl)) return res;   /* 2026-11-08 kbwsoft: march on above the walls until the penumbra cannot shrink any more (as the sun march) */
    if (lk_lt_ifine) { float c2 = lk_lt_slabcl((int)floorf(x / 4.0f), (int)floorf(y / 4.0f), z), c3 = lk_lt_halocl(x, y, z); if (c2 <= 0.0f) return 0.0f; if (c2 < 9999.0f) { r = kpen * c2 / (t * hl); if (r < res) res = r; }
      if (c3 < 9999.0f) { r = kpen * c3 / (t * hl); if (r < res) res = r; } }   /* v9: light passes under a slab; soft slab sides */
    h = lk_lt_aoh2(x, y, dx, dy, 0); if (h == -32768) continue;
    if (h == 32767) { if (lk_lt_kbwsoft()) hh = (lk_lt_zref > -32768 ? (float)lk_lt_zref : 0.0f) + kbw; else { if (z > (lk_lt_zref > -32768 ? (float)lk_lt_zref : 0.0f) + kbw) continue; hh = 1e9f; } } else hh = (float)h;   /* 2026-11-08: a back wall is kbw high for the key light, with the same soft penumbra as any other edge (was: infinitely high below kbw = knife-sharp shadow line along back walls, room 250 / 162); LANDSTALKER_LT_KBWSOFT=0 = old (GLSL keyvis: sign of uKpen) */
    d = z - hh + 0.5f; if (d <= 0.0f) return 0.0f;
    r = kpen * d / (t * hl); if (r < res) res = r; }
  return res; }
static float lk_lt_keyvis(float px, float py, float pz) { return lk_lt_keyvisd(lk_lt_sd, px, py, pz); }
/* v8 LIGHT SHAFTS (user 2026-11-05: 'leichte Lichtstrahlen ... durch die Decke in einen etwas staubigen Raum, ganz leicht Partikel in den Sonnenstrahlen'; 'nicht immer ganz gleich in jedem Raum'):
   key light rooms get 0..3 shafts along the key light direction (lk_lt_sd); per room a fixed mix from the room number: count, place (open floor of the main height), width, strength,
   tint, dust.  Per block pixel: pool = share of the surface inside the shaft (lit with the key light's shadows, b->sun), beam = glow integrated along the view ray; per frame: dust motes. */
typedef struct { float x, y, z, r, k, cr, cg, cb, h, d[3]; int nd; } lk_lt_shaft_t;   /* d: unit vector up the shaft (to the opening in the ceiling) */
typedef struct { float t, ang, rad, ph, sp, tw; } lk_lt_mote_t;
#define LK_LT_NSH 3
#define LK_LT_NMO 112
#define LK_LT_MOTEH 230.0f   /* dust only in the lower part of the (now very long) shaft, where it is seen */
static lk_lt_shaft_t lk_lt_sh[LK_LT_NSH]; static int lk_lt_nsh; static lk_lt_mote_t lk_lt_mo[LK_LT_NSH][LK_LT_NMO];
static uint8 lk_lt_dmap[512 * 512]; static int16_t lk_lt_dmz[512 * 512]; static int lk_lt_dl[LK_LT_NSH * LK_LT_NMO * 2], lk_lt_dn;
static uint32_t lk_lt_rng;
static float lk_lt_rnd(void) { lk_lt_rng = lk_lt_rng * 1664525u + 1013904223u; return (float)(lk_lt_rng >> 8) * (1.0f / 16777216.0f); }
static int lk_lt_shopt(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_SHAFT"); v = e ? atoi(e) : 1; } return v; }   /* test aid: 0 none, 1 some rooms (default), 2 every key light room, 3 = 2 + shaft #0 beside Nigel (pictures), 4 = on Nigel */
static int lk_lt_shwait; static void lk_lt_free(void);
static int lk_lt_shskipped;   /* LK_LTSHSKIP v1: shafts of this room left out so far (the numbers in the skip table count them too) */
static void lk_lt_shsetup(void) {
  static int16_t cand[5476][2]; int n = 0, x, y, k, want, tries;
  lk_lt_nsh = 0; if (!lk_lt_key || lk_lt_shopt() <= 0 || lk_lt_zref == -32768) return;
  { int ts = OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F; if (ts == 2 || ts == 8 || ts == 1 || ts == 15 || ts == 3) return; }   /* user 2026-11-05: no shafts in houses (tileset 2: town houses / shops / inns, 8: huts / churches / Kazalt; room table $0A0A00 byte 4); user 2026-11-12 (castle bedroom 67: 'Lichtstrahl von oben wie in einem Dungeon? das ist kein Dungeon-Raum'): neither in the castle (1: halls 51..62, 15: rooms 63..72) nor church / ship (3) = ceiling shafts only in dungeons, caves, ruins */
  lk_lt_rng = (uint32_t)(lk_o_room + 1) * 2654435761u ^ 0x9E3779B9u; lk_lt_rnd(); lk_lt_rnd(); lk_lt_shskipped = 0;
  if (lk_lt_shopt() >= 3) lk_lt_shwait = 4;   /* test aid: placed beside Nigel once he stands in the room (lk_lt_shstep) */
  if (lk_lt_shopt() == 1 && lk_lt_rnd() < 0.35f) return;   /* about two rooms in three */
  for (y = 1; y < 73; y++) for (x = 1; x < 73; x++) { int a, b2, ok = lk_lt_top[y][x] == lk_lt_zref;   /* open floor: the cell and its 8 neighbours at the main height */
    for (b2 = y - 1; ok && b2 <= y + 1; b2++) for (a = x - 1; a <= x + 1; a++) if (lk_lt_top[b2][a] != lk_lt_zref) { ok = 0; break; }
    if (ok) { cand[n][0] = (int16_t)x; cand[n][1] = (int16_t)y; n++; } }
  if (!n) return;
  want = 1 + (int)(lk_lt_rnd() * 3.0f); if (want > LK_LT_NSH) want = LK_LT_NSH;
  for (tries = 0; tries < 40 && lk_lt_nsh < want; tries++) { int c = (int)(lk_lt_rnd() * (float)n), ok = 1; float cx, cy, w; lk_lt_shaft_t *S;
    if (c >= n) c = n - 1; cx = 16.0f * cand[c][0] + 8.0f; cy = 16.0f * cand[c][1] + 8.0f;
    for (k = 0; k < lk_lt_nsh; k++) if (fabsf(lk_lt_sh[k].x - cx) + fabsf(lk_lt_sh[k].y - cy) < 72.0f) ok = 0;
    if (!ok) continue;
    S = &lk_lt_sh[lk_lt_nsh++]; S->x = cx + (lk_lt_rnd() - 0.5f) * 10.0f; S->y = cy + (lk_lt_rnd() - 0.5f) * 10.0f; S->z = (float)lk_lt_zref;
    S->r = 22.0f + lk_lt_rnd() * 26.0f;   /* user 2026-11-05: 'breiter mit besserem Verlauf, Octopath Traveler Stil' (was 10..24) */ S->k = 0.55f + lk_lt_rnd() * 0.45f; S->h = 460.0f + lk_lt_rnd() * 60.0f;   /* user 2026-11-05: shafts must leave the picture at the top (from the ceiling, not starting in the middle of the room): far above every back wall */ S->nd = 40 + (int)(lk_lt_rnd() * 60.0f);   /* user 2026-11-05: 'ein paar mehr Staubpartikel' (was 10..48) */ if (S->nd > LK_LT_NMO) S->nd = LK_LT_NMO;
    { float az = (lk_lt_kaz + (lk_lt_rnd() - 0.5f) * 50.0f) * 3.14159265f / 180.0f, el = (74.0f + lk_lt_rnd() * 12.0f) * 3.14159265f / 180.0f;   /* user 2026-11-05: 'viel zu steil ... als wuerden die links aus der Wand kommen, nicht von der Decke': nearly vertical, 74..86 degrees, leaning roughly like the key light */
      S->d[0] = cosf(az) * cosf(el); S->d[1] = sinf(az) * cosf(el); S->d[2] = sinf(el); }
    w = lk_lt_rnd(); S->cr = 0.84f + 0.08f * w; S->cg = 0.88f + 0.04f * w; S->cb = 0.92f - 0.02f * w;   /* user 2026-11-05: 'weniger hell, fahles Licht': pale grey white, a hint warmer or cooler per room */
    { static const int16_t skip[][2] = { {236, 0}, {281, 0}, {-1, -1} }; int q, gone = 0;   /* LK_LTSHSKIP v1 (user 2026-11-28, rec_20261128_2013: Verla mine lava cave 236, the shaft right behind Nigel ends at the top of the back wall; the room keeps its other one): {room, shaft number as generated}; {281, 0} (user 2026-12-07 rec_20261207_1924, Destel well 281: 'harte Lichtkante von einem Lichtstrahl', user: 'fuer diesen Raum einfach weglassen'): shaft #0 stands in the lower cave and lit its back wall high above the upper corridor's walls (height 15 = 240 in the map, drawn up to the ceiling): above 240 the light saw past them onto that wall = a hard diagonal edge on the drawn continuous rock; shaft #1 stays */
      for (q = 0; skip[q][0] >= 0; q++) if (skip[q][0] == lk_o_room && skip[q][1] == lk_lt_nsh - 1 + lk_lt_shskipped) gone = 1;
      if (gone) { int m2; for (m2 = 0; m2 < 6 * S->nd; m2++) lk_lt_rnd(); lk_lt_nsh--; lk_lt_shskipped++; want--; continue; } }   /* the motes' random numbers are drawn anyway: the room's other shafts stay exactly as before */
    for (k = 0; k < S->nd; k++) { lk_lt_mote_t *M = &lk_lt_mo[lk_lt_nsh - 1][k]; M->t = lk_lt_rnd() * LK_LT_MOTEH; M->ang = lk_lt_rnd() * 6.2831853f; M->rad = sqrtf(lk_lt_rnd()) * 0.85f;
      M->ph = lk_lt_rnd() * 6.2831853f; M->sp = 0.04f + lk_lt_rnd() * 0.10f; M->tw = 0.02f + lk_lt_rnd() * 0.05f; } }
  if (lk_lt_dbg == 1) for (k = 0; k < lk_lt_nsh; k++) printf("shaft: room %%d #%%d at (%%.0f, %%.0f, %%.0f) r %%.0f k %%.2f h %%.0f motes %%d\n", lk_o_room, k, lk_lt_sh[k].x, lk_lt_sh[k].y, lk_lt_sh[k].z, lk_lt_sh[k].r, lk_lt_sh[k].k, lk_lt_sh[k].h, lk_lt_sh[k].nd);
}
static void lk_lt_shstep(long fr) {   /* dust motes: drift slowly down the shaft, swirl, twinkle; drawn into a small map (picture coordinates & 511) with their height for the occlusion test */
  int k, j;
  for (j = 0; j < lk_lt_dn; j++) lk_lt_dmap[lk_lt_dl[j]] = 0;
  if (lk_lt_shwait > 0 && --lk_lt_shwait == 0 && lk_lt_key) { lk_lt_shaft_t *S = &lk_lt_sh[0]; if (!lk_lt_nsh) { lk_lt_nsh = 1; S->r = 32.0f; S->k = 0.8f; S->h = 480.0f; S->nd = 70; S->cr = 0.88f; S->cg = 0.90f; S->cb = 0.92f; S->d[0] = -0.17f; S->d[1] = 0.17f; S->d[2] = 0.97f; }
    { int jj, cx, cy; for (jj = 0; jj < lk_lt_nf; jj++) if (lk_lt_f[jj].tag == 1) break;   /* Nigel (entity 0) of this frame's figure list */
      if (jj < lk_lt_nf) { int on = lk_lt_shopt() == 4; S->x = lk_lt_f[jj].fx + (on ? 2.0f : 8.0f); S->y = lk_lt_f[jj].fy + (on ? 2.0f : 44.0f); }   /* 4: right on Nigel (his shadow in the shaft) */ else { S->x = (float)SW(0xFF5414) + 8.0f; S->y = (float)SW(0xFF5416) + 44.0f; }
      cx = (int)(S->x / 16.0f); cy = (int)(S->y / 16.0f); S->z = (cx >= 0 && cy >= 0 && cx < 74 && cy < 74 && lk_lt_top[cy][cx] != -32768) ? (float)lk_lt_top[cy][cx] : (float)lk_lt_zref; }
    lk_lt_free(); if (lk_lt_dbg == 1) printf("shaft: test #0 at (%%.0f, %%.0f, %%.0f)\n", S->x, S->y, S->z); }
  lk_lt_dn = 0; if (!lk_lt_nsh) return;
  for (k = 0; k < lk_lt_nsh; k++) { const lk_lt_shaft_t *S = &lk_lt_sh[k]; float ex, ey, ez = 0.0f, fx, fy, fz, l;
    ex = S->d[1]; ey = -S->d[0]; l = sqrtf(ex * ex + ey * ey); if (l < 1e-3f) { ex = 1.0f; ey = 0.0f; l = 1.0f; } ex /= l; ey /= l;   /* a basis across the shaft */
    fx = S->d[1] * ez - S->d[2] * ey; fy = S->d[2] * ex - S->d[0] * ez; fz = S->d[0] * ey - S->d[1] * ex;
    for (j = 0; j < S->nd; j++) { lk_lt_mote_t *M = &lk_lt_mo[k][j]; float a, rr, px, py, pz, br, fa; int U, V, idx, v;
      M->t -= M->sp; if (M->t < 4.0f) M->t += LK_LT_MOTEH - 8.0f; M->ang += 0.006f + 0.004f * M->sp * 10.0f;
      a = M->ang + 0.6f * sinf(M->ph + (float)fr * 0.011f); rr = M->rad * S->r;
      px = S->x + S->d[0] * M->t + (ex * cosf(a) + fx * sinf(a)) * rr; py = S->y + S->d[1] * M->t + (ey * cosf(a) + fy * sinf(a)) * rr; pz = S->z + S->d[2] * M->t + (ez * cosf(a) + fz * sinf(a)) * rr;
      fa = M->t < 20.0f ? M->t / 20.0f : M->t > LK_LT_MOTEH - 40.0f ? (LK_LT_MOTEH - M->t) / 40.0f : 1.0f; if (fa <= 0.0f) continue;
      br = (0.35f + 0.65f * (0.5f + 0.5f * sinf(M->ph * 3.0f + (float)fr * M->tw))) * fa * (1.0f - 0.5f * M->rad) * S->k;
      U = (int)lrintf(px - py + 1184.0f); V = (int)lrintf((px + py) * 0.5f - pz); idx = ((V & 511) << 9) | (U & 511);
      v = (int)(br * 150.0f); if (v < 8) continue; if (v > 255) v = 255;
      if (U < lk_lt_umin - 8 || U > lk_lt_umax + 8 || V < lk_lt_vmin - 8 || V > lk_lt_vmax + 8) continue;   /* LK_AMWRAP v1: the mote map wraps at 512 like the particle map (off-screen motes would show 512 away) */
      if (lk_lt_dmap[idx] < v) { if (!lk_lt_dmap[idx] && lk_lt_dn < LK_LT_NSH * LK_LT_NMO * 2) lk_lt_dl[lk_lt_dn++] = idx; lk_lt_dmap[idx] = (uint8)v; lk_lt_dmz[idx] = (int16_t)pz; } } }
}
/* v8 AMBIENT PARTICLES (user 2026-11-05 night: 'Umgebungs-Partikel je Gegend' chosen from the modern effects list, MODERN_IDEAS (C) 2): leaves drifting down on routes / in forests,
   fireflies in shaded spots there, sparks rising from flames, embers over lava, water drops in caves (a small splash where they land).  Particles live in the room's world
   (positions on the computed surfaces), are drawn into a small map in picture coordinates (& 511) with their height + depth, so walls / figures in front hide them. */
#define LK_AM_N 224
typedef struct { float x, y, z, vx, vy, vz, ph, gz, gl; int16_t age, life; uint8_t kind; } lk_am_p;   /* kind 1 leaf, 2 firefly, 3 spark, 4 ember, 5 drop, 6 splash */
static lk_am_p lk_am_ps[LK_AM_N]; static int lk_am_np, lk_am_bio;
static int16_t lk_am_spot[16][3]; static int lk_am_nspot, lk_am_ffmax;   /* LK_DAYNIGHT v4: firefly spots of the room (cell x, y, floor z) and the cap */
static uint32_t lk_am_map[512 * 512]; static int16_t lk_am_mz[512 * 512], lk_am_md[512 * 512]; static int lk_am_dl[LK_AM_N * 10], lk_am_dn; static uint32_t lk_am_rng = 12345u;
static float lk_am_rnd(void) { lk_am_rng = lk_am_rng * 1664525u + 1013904223u; return (float)(lk_am_rng >> 8) * (1.0f / 16777216.0f); }
static int lk_am_o = -1;   /* Options > Graphics > Particles On / Off (id 49, user 2026-11-05: 'bitte als Partikeleffekte optional machen im Menue'), ~/.landstalker_particles, env LANDSTALKER_AMBIENT=0|1 wins, default On (needs Lighting On) */
int lk_am_get(void) { if (lk_am_o < 0) { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_AMBIENT"); char pth[512]; FILE *f; int v = 1; snprintf(pth, sizeof pth, "%%s/.landstalker_particles", h ? h : "."); f = fopen(pth, "r"); if (f) { if (fscanf(f, "%%d", &v) != 1) v = 1; fclose(f); } if (e) v = atoi(e); lk_am_o = v ? 1 : 0; } return lk_am_o; }
void lk_am_set(int v) { const char *h = getenv("HOME"); char pth[512]; FILE *f; lk_am_get(); lk_am_o = v ? 1 : 0; snprintf(pth, sizeof pth, "%%s/.landstalker_particles", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%%d\n", lk_am_o); fclose(f); } }
static int lk_am_opt(void) { return lk_am_get(); }
static int lk_am_force(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_AMBIENT_FORCE"); v = e ? atoi(e) : 0; } return v; }   /* test aid: these kinds in every lit room (bits: 1 leaves, 2 fireflies, 4 sparks, 8 drops, 16 embers) */
static void lk_am_setup(void) {   /* kinds of the room (lk_lt_newroom, after the lights) */
  int ts = lk_o_room >= 0 ? (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) : -1, k;
  lk_am_np = 0; lk_am_bio = 0; lk_am_rng = (uint32_t)(lk_o_room + 7) * 2246822519u;
  if (lk_o_room < 0 || (lk_o_room >= 139 && lk_o_room <= 143) || lk_o_room == 148) return;   /* (the option is asked every frame in lk_am_step: switching it in the menu works at once) */
  /* leaves (1) removed and fireflies (2) kept for a later day / night cycle (user 2026-11-05: 'die Blaetter raus', 'Gluehwuermchen heben wir uns auf fuer den Tag-Nacht-Zyklus'); both still work with LANDSTALKER_AMBIENT_FORCE */
  if ((lk_o_room >= 174 && lk_o_room <= 182) || (lk_o_room >= 184 && lk_o_room <= 225) || (lk_o_room >= 270 && lk_o_room <= 354)) lk_am_bio |= 8;   /* LK_AMDROP v2 (user 2026-11-18): water drops ONLY in the Waterfall Shrine 174..182, the thieves' hideout 184..225, Destel well 270..290 and the Lake Shrine 291..354; not in King Nole's Cave, the Verla mines, the caves / tunnels between areas, Helga's hut, the Massan cave, the Swamp Shrine, Tibor (v1: tilesets 4 / 5 / 9 minus 0..30 / 808..815) */ (void)ts;
  for (k = 0; k < lk_lt_nl; k++) if (lk_lt_l[k].lava != 2) lk_am_bio |= lk_lt_l[k].lava ? 16 : 4;   /* (window lights: no sparks) */
  if (lk_am_force()) lk_am_bio = lk_am_force();
  if (getenv("LANDSTALKER_AM_DBG")) printf("am: room %%d tileset %%d kinds %%X (8 = water drops)\n", lk_o_room, ts, lk_am_bio);   /* LK_AMSWAMP v1 test aid */
  lk_am_nspot = 0; lk_am_ffmax = 0;
  if (lk_lt_sun && ts != 0 && !(lk_o_room >= 601 && lk_o_room <= 603) && lk_o_room != 737 && !(lk_o_room >= 31 && lk_o_room <= 33) && !((lk_o_room >= 493 && lk_o_room <= 497) || lk_o_room == 543 || lk_o_room == 544)) {   /* LK_SHIPSUN v1: no fireflies on the ship / town piers (sun rooms since 2026-12-05) */   /* v4 FIREFLY SPOTS (user 2026-11-06: 'nur spothaft, nahe Baeumen oder Straeuchern oder am Wasser, nicht in der Stadt;
       Ausnahme Destel, aber weniger'): walkable cells next to a bush / pine (lk_lt_tk), a small object (tree, lk_lt_ocl 1) or our water fill; up to 6 spots >= 7 cells apart (Destel 3), 10 fireflies (Destel 4) (v5), not in the towns
       (tileset 0 = Ryuma / Mercator / Verla, Gumi 601..603, Kazalt 737, the castle yard 31..33) */
    static int16_t cand[2048][3]; int nc = 0, x, y, want = lk_o_room == 726 ? 3 : 6, tries;
    for (y = 1; y < 73 && nc < 2048; y++) for (x = 1; x < 73 && nc < 2048; x++) { int w = UW(0xFFD192 + 148 * y + 2 * x), a, b2, near = 0;
      if (w == 0x4000 || ((w >> 8) & 0x60)) continue;
      for (b2 = y - 1; b2 <= y + 1 && !near; b2++) for (a = x - 1; a <= x + 1; a++) { int ob = lk_lt_obj[b2][a]; if (lk_lt_tk[b2][a] == 1 || lk_lt_tk[b2][a] == 2 || lk_lt_wat[b2][a] || (ob > 0 && ob < 1024 && lk_lt_ocl[ob] == 1)) { near = 1; break; } }
      if (near) { cand[nc][0] = (int16_t)x; cand[nc][1] = (int16_t)y; cand[nc][2] = (int16_t)(16 * ((w >> 8) & 15)); nc++; } }
    for (tries = 0; tries < 400 && lk_am_nspot < want && nc; tries++) { int c = (int)(lk_am_rnd() * (float)nc) %% nc, q, ok = 1;
      for (q = 0; q < lk_am_nspot; q++) if (abs(lk_am_spot[q][0] - cand[c][0]) < 7 && abs(lk_am_spot[q][1] - cand[c][1]) < 7) { ok = 0; break; }
      if (ok) { lk_am_spot[lk_am_nspot][0] = cand[c][0]; lk_am_spot[lk_am_nspot][1] = cand[c][1]; lk_am_spot[lk_am_nspot][2] = cand[c][2]; lk_am_nspot++; } }
    lk_am_ffmax = lk_o_room == 726 ? 4 : 10;   /* v5 (user 2026-11-06: 'noch zu viele Gluehwuermchen'; was 30 / 8, 14 spots) */
    if (lk_lt_dbg == 1) printf("fireflies: room %%d %%d candidate cells, %%d spots\n", lk_o_room, nc, lk_am_nspot); }
}
typedef struct { uint32_t a[1024]; int16_t z[1024]; int gen, dng; } lk_gs_t; static lk_gs_t *lk_gs[38][76];   /* the GPU blocks' face / sun / sunn / sunn-valid + z, read back for the particles (tools/patch_gpulight.py lk_gl_surfput) */
static int lk_am_surf(int U, int V, float *px, float *py, float *pz, int *sun) {   /* the floor under a picture pixel from the GPU blocks (0: not computed / no floor) */
  int bx = lk_lt_fdiv(U, 32), by = lk_lt_fdiv(V, 32), i; const lk_gs_t *g; uint32_t w;
  if (bx < 0 || by < 0 || bx >= 76 || by >= 38 || !(g = lk_gs[by][bx]) || g->gen != lk_lt_gen) return 0;
  i = ((V & 31) << 5) | (U & 31); w = g->a[i]; if ((w & 255) != 1) return 0; lk_lt_pos(U, V, g->z[i], px, py); *pz = (float)g->z[i];
  { int s0 = (int)((w >> 8) & 255), s1 = (int)((w >> 16) & 255); *sun = lk_lt_sun ? (lk_dn_mix && (w >> 24) && g->dng == lk_dn_gen ? s0 + ((s1 - s0) * lk_dn_mix >> 8) : s0) : 255; } return 1; }
static void lk_am_px(int U, int V, float z, float d, uint32_t rgb, float a, int add) {   /* one particle pixel (the strongest wins); map word: rgb + alpha 0..127 in bits 24..30 + additive flag bit 31 */
  int q = ((V & 511) << 9) | (U & 511), al = (int)(a * 127.0f + 0.5f);
  if (U < lk_lt_umin - 8 || U > lk_lt_umax + 8 || V < lk_lt_vmin - 8 || V > lk_lt_vmax + 8) return;   /* LK_AMWRAP v1 (2026-11-11, user rec_20261111_2006 room 62: 'die Partikel kommen aus dem Baenkchen'): the map is 512 x 512 and WRAPS;
     sparks of the gallery brazier at U 1599 (off screen) landed on U 1087 = over the bench.  Only particles on the picture area (448 x 224 + 8) are drawn: no alias possible. */
  if (al <= 0) return; if (al > 127) al = 127;
  if (lk_am_map[q] && (int)((lk_am_map[q] >> 24) & 0x7F) >= al) return;
  if (!lk_am_map[q] && lk_am_dn < LK_AM_N * 10) lk_am_dl[lk_am_dn++] = q;
  lk_am_map[q] = (rgb & 0xFFFFFFu) | ((uint32_t)al << 24) | (add ? 0x80000000u : 0u); lk_am_mz[q] = (int16_t)z; lk_am_md[q] = (int16_t)d; }
static void lk_am_dot(const lk_am_p *P, int du, int dv, uint32_t rgb, float a, int add) {
  int U = (int)lrintf(P->x - P->y + 1184.0f) + du, V = (int)lrintf((P->x + P->y) * 0.5f - P->z) + dv; lk_am_px(U, V, P->z, P->x + P->y, rgb, a, add); }
static lk_am_p *lk_am_new(int kind) { lk_am_p *P; if (lk_am_np >= LK_AM_N) return 0; P = &lk_am_ps[lk_am_np++]; memset(P, 0, sizeof *P); P->kind = (uint8_t)kind; P->ph = lk_am_rnd() * 6.2831853f; return P; }
static long lk_am_stfr = -9;   /* LK_FFGLOW v1: frame of the last particle step */
int lk_am_ffglow(float *o, int max) {   /* LK_FFGLOW v1 (user 2026-11-16: 'Gluehwuermchen ... waehrend die aufblitzen ... kurz zumindest ein schwaches Licht um sich herum werfen'): the glowing fireflies
     of this frame for the GPU light (platform_sdl.c lk_gb_run): world x, y, z + glow 0..1 (blink x fade in / out x the palette fade); 0 when the particles did not step this frame */
  int j, n = 0; if (platform_frame_number() - lk_am_stfr > 2) return 0;
  for (j = 0; j < lk_am_np && n < max; j++) { const lk_am_p *P = &lk_am_ps[j]; float g = P->gl * lk_lt_fadek;
    if (P->kind != 2 || g < 0.04f) continue;
    o[4 * n] = P->x; o[4 * n + 1] = P->y; o[4 * n + 2] = P->z; o[4 * n + 3] = g; n++; }
  return n; }
static void lk_am_step(long fr) {   /* once per lit frame (lk_lt_step, before the drawn area is reset): spawn, move, draw */
  int j, k, nff = 0; (void)fr; lk_am_stfr = platform_frame_number();
  for (j = 0; j < lk_am_dn; j++) lk_am_map[lk_am_dl[j]] = 0;
  lk_am_dn = 0;
  if (!lk_am_opt()) { lk_am_np = 0; return; }
  if ((!lk_am_bio && !(lk_dn_night && lk_am_nspot)) || lk_lt_umax < lk_lt_umin) return;   /* LK_DAYNIGHT v3 / v4: at night fireflies at the room's spots even without other particles */
  for (j = 0; j < lk_am_np; j++) if (lk_am_ps[j].kind == 2) nff++;
  if (lk_dn_night && lk_am_nspot && nff < lk_am_ffmax && lk_am_rnd() < 0.12f) {   /* v4: a firefly at a spot that is on screen, hovering 6..30 units above its floor within 20 units */
    int q = (int)(lk_am_rnd() * (float)lk_am_nspot) %% lk_am_nspot; float sx = 16.0f * lk_am_spot[q][0] + 8.0f, sy = 16.0f * lk_am_spot[q][1] + 8.0f, sz = (float)lk_am_spot[q][2];
    int U = (int)(sx - sy) + 1184, V = (int)((sx + sy) * 0.5f - sz); lk_am_p *P;
    float nx2 = sx + (lk_am_rnd() - 0.5f) * 32.0f, ny2 = sy + (lk_am_rnd() - 0.5f) * 32.0f; int wc = (nx2 >= 0.0f && ny2 >= 0.0f && nx2 < 1184.0f && ny2 < 1184.0f) ? UW(0xFFD192 + 148 * (int)(ny2 / 16.0f) + 2 * (int)(nx2 / 16.0f)) : 0x4000;
    if (wc != 0x4000 && !((wc >> 8) & 0x40) && U >= lk_lt_umin - 24 && U <= lk_lt_umax + 24 && V >= lk_lt_vmin - 24 && V <= lk_lt_vmax + 24 && (P = lk_am_new(2))) {   /* v6: only above a room cell (user 2026-11-06: fireflies outside the room) */
      P->x = nx2; P->y = ny2; P->gz = sz; P->z = sz + 6.0f + lk_am_rnd() * 22.0f; P->life = (int16_t)(160 + lk_am_rnd() * 160.0f); nff++; } }   /* a small swarm per spot (shorter life: they stay near it) */
  { int tries; float px, py, pz; int sun;   /* spawns on the floor of the area drawn last frame */
    for (tries = 0; tries < 6; tries++) { int U = lk_lt_umin + (int)(lk_am_rnd() * (float)(lk_lt_umax - lk_lt_umin + 1)), V = lk_lt_vmin + (int)(lk_am_rnd() * (float)(lk_lt_vmax - lk_lt_vmin + 1)), want = 0; float r = lk_am_rnd();
      if ((lk_am_bio & 1) && r < 0.028f) want = 1; else if ((lk_am_bio & 2) && r > 0.975f && nff < 16) want = 2; else if ((lk_am_bio & 8) && r > 0.40f && r < 0.404f) want = 5;   /* LK_AMDROP v1 (user 2026-11-18: 'ein bisschen weniger, sporadischer'): half the drops (was 0.408) */
      if (!want || !lk_am_surf(U, V, &px, &py, &pz, &sun)) continue;
      if (want == 5) { int cx = (int)floorf(px / 16.0f), cy = (int)floorf(py / 16.0f), w2;   /* drops land on WALKABLE floor only (user 2026-11-05: 'nicht immer nur am Boden': tops of walls / pillars / boxes are floor faces too) */
        if (cx < 0 || cy < 0 || cx >= 74 || cy >= 74) continue;
        w2 = UW(0xFFD192 + 148 * cy + 2 * cx); if (w2 == 0x4000 || ((w2 >> 8) & 0x60) || (int)pz != 16 * ((w2 >> 8) & 15)) continue; }
      if (want == 2 && sun > 140) continue;   /* fireflies only in the shade (test aid LANDSTALKER_AMBIENT_FORCE=2; at night they come from the spots, below) */
      { lk_am_p *P = lk_am_new(want); if (!P) break; P->gz = pz;
        if (want == 1) { P->x = px - 30.0f; P->y = py + 30.0f; P->z = pz + 90.0f + lk_am_rnd() * 70.0f; P->vx = 0.22f + lk_am_rnd() * 0.15f; P->vy = -0.18f - lk_am_rnd() * 0.12f; P->vz = -0.30f - lk_am_rnd() * 0.20f; P->life = (int16_t)((P->z - pz) / -P->vz + 60.0f); }
        else if (want == 2) { P->x = px; P->y = py; P->z = pz + 6.0f + lk_am_rnd() * 14.0f; P->life = (int16_t)(240 + lk_am_rnd() * 240.0f); }
        else { float ztop = (px + py) * 0.5f - (float)lk_lt_vmin + 8.0f;   /* above the top of the picture (user 2026-11-05: 'Wassertropfen muessen ueber dem Raum anfangen zu fallen, sonst spawnen sie aus dem Nichts') */
          P->x = px; P->y = py; P->z = ztop > pz + 110.0f ? ztop + lk_am_rnd() * 20.0f : pz + 110.0f + lk_am_rnd() * 30.0f; P->vz = -3.2f; P->life = (int16_t)((P->z - pz) / 3.2f + 20.0f); } } } }
  for (k = 0; k < lk_lt_nl; k++) { const lk_lt_light *L = &lk_lt_l[k]; lk_am_p *P;   /* sparks / embers from the flames of the room */
    if (L->lava == 2) continue;   /* LK_DAYNIGHT v3: window lights */
    if (L->lava ? !(lk_am_bio & 16) || lk_am_rnd() > 0.05f : !(lk_am_bio & 4) || lk_am_rnd() > 0.05f) continue;
    if (!(P = lk_am_new(L->lava ? 4 : 3))) break;
    P->x = L->x + (lk_am_rnd() - 0.5f) * (L->lava ? 40.0f : 4.0f); P->y = L->y + (lk_am_rnd() - 0.5f) * (L->lava ? 40.0f : 4.0f); P->z = L->z - (L->lava ? 8.0f : 2.0f);
    { static int dbg = -1; if (dbg < 0) dbg = getenv("LANDSTALKER_AM_DBG") != 0; if (dbg) printf("am: frame %%ld spark of light %%d at (%%.0f, %%.0f, %%.0f) U %%d V %%d\n", platform_frame_number(), k, P->x, P->y, P->z, (int)lrintf(P->x - P->y + 1184.0f), (int)lrintf((P->x + P->y) * 0.5f - P->z)); }   /* test aid LANDSTALKER_AM_DBG */
    P->vx = (lk_am_rnd() - 0.5f) * 0.25f; P->vy = (lk_am_rnd() - 0.5f) * 0.25f; P->vz = L->lava ? 0.30f + lk_am_rnd() * 0.30f : 0.55f + lk_am_rnd() * 0.40f; P->life = (int16_t)(L->lava ? 60 + lk_am_rnd() * 50.0f : 22 + lk_am_rnd() * 22.0f); }
  for (j = 0, k = 0; j < lk_am_np; j++) { lk_am_p *P = &lk_am_ps[j]; float t, a;
    if (++P->age >= P->life) continue;
    if (P->kind != 2 && P->kind != 5) { int cx = (int)floorf(P->x / 16.0f), cy = (int)floorf(P->y / 16.0f);   /* v9 (user 2026-11-06, recording rec_20261106_1322 frame 2688: sparks over the black void beside the waterfall shrine 178): a particle over a cell outside the room is gone (fireflies turn back, drops land on floor cells) */
      if (cx < 0 || cy < 0 || cx >= 74 || cy >= 74 || UW(0xFFD192 + 148 * cy + 2 * cx) == 0x4000) continue; }
    t = (float)P->age;
    if (P->kind == 1) {   /* leaf: sways while it drifts down, lies on the ground for a moment, fades */
      static const uint32_t lc[4] = { 0x6E962Eu, 0xA89632u, 0x8C5A28u, 0x587A28u }; float sw = sinf(P->ph + t * 0.09f);
      if (P->z > P->gz) { P->x += P->vx + 0.35f * sw; P->y += P->vy + 0.35f * cosf(P->ph * 0.7f + t * 0.07f); P->z += P->vz; if (P->z < P->gz) P->z = P->gz; }
      a = P->life - P->age < 40 ? (float)(P->life - P->age) / 40.0f : 1.0f; a *= t < 15.0f ? t / 15.0f : 1.0f;
      lk_am_dot(P, 0, 0, lc[(int)(P->ph * 0.6f) & 3], 0.95f * a, 0); lk_am_dot(P, sw > 0.0f ? 1 : -1, 0, lc[(int)(P->ph * 0.6f) & 3], 0.70f * a, 0); }
    else if (P->kind == 2) {   /* firefly: slow wander, bob, blink, soft glow */
      float br = 0.5f + 0.5f * sinf(P->ph + t * 0.06f); P->vx += (lk_am_rnd() - 0.5f) * 0.03f; P->vy += (lk_am_rnd() - 0.5f) * 0.03f;
      if (P->vx > 0.25f) P->vx = 0.25f; if (P->vx < -0.25f) P->vx = -0.25f; if (P->vy > 0.25f) P->vy = 0.25f; if (P->vy < -0.25f) P->vy = -0.25f;
      P->x += P->vx; P->y += P->vy; P->z += 0.08f * sinf(P->ph * 1.3f + t * 0.05f);
      { int cx = (int)floorf(P->x / 16.0f), cy = (int)floorf(P->y / 16.0f), wc = (cx >= 0 && cy >= 0 && cx < 74 && cy < 74) ? UW(0xFFD192 + 148 * cy + 2 * cx) : 0x4000;   /* v6: drifted over the void / out of the room: turn back */
        if (wc == 0x4000) { P->vx = -P->vx; P->vy = -P->vy; P->x += 2.0f * P->vx; P->y += 2.0f * P->vy; if (P->life - P->age > 30) P->life = (int16_t)(P->age + 30); } }
      a = (t < 40.0f ? t / 40.0f : 1.0f) * (P->life - P->age < 40 ? (float)(P->life - P->age) / 40.0f : 1.0f) * (br > 0.25f ? (br - 0.25f) / 0.75f : 0.0f);
      P->gl = a;   /* LK_FFGLOW v1: the glow strength, read by the GPU light (lk_am_ffglow) */
      lk_am_dot(P, 0, 0, 0xFFF078u, 0.85f * a, 1); lk_am_dot(P, 1, 0, 0xC8E650u, 0.30f * a, 1); lk_am_dot(P, -1, 0, 0xC8E650u, 0.30f * a, 1); lk_am_dot(P, 0, 1, 0xC8E650u, 0.30f * a, 1); lk_am_dot(P, 0, -1, 0xC8E650u, 0.30f * a, 1); }
    else if (P->kind == 3 || P->kind == 4) {   /* spark / ember: rises, cools from yellow to red, fades */
      float f = t / (float)P->life; uint32_t c = f < 0.3f ? 0xFFE68Cu : f < 0.65f ? 0xFF9030u : 0xC8441Eu;
      P->x += P->vx + (P->kind == 4 ? 0.15f * sinf(P->ph + t * 0.1f) : 0.0f); P->y += P->vy; P->z += P->vz; P->vz *= P->kind == 3 ? 0.975f : 0.995f;
      lk_am_dot(P, 0, 0, c, (1.0f - f) * (P->kind == 3 ? 0.9f : 0.75f), 1); }
    else if (P->kind == 5) {   /* water drop: falls, then a splash where it lands */
      P->z += P->vz; if (P->z <= P->gz) { P->z = P->gz; P->kind = 6; P->age = 0; P->life = 12; }
      else { lk_am_dot(P, 0, 0, 0xC8DCF0u, 0.75f, 0); lk_am_dot(P, 0, -1, 0xC8DCF0u, 0.45f, 0); } }
    else if (P->kind == 6) {   /* splash: a small ring widening on the floor */
      int rr = 1 + P->age / 4; a = 0.7f * (1.0f - t / (float)P->life);
      lk_am_dot(P, rr, 0, 0xDCEBFAu, a, 0); lk_am_dot(P, -rr, 0, 0xDCEBFAu, a, 0); lk_am_dot(P, 0, (rr + 1) / 2, 0xDCEBFAu, a, 0); lk_am_dot(P, 0, -(rr + 1) / 2, 0xDCEBFAu, a, 0); }
    lk_am_ps[k++] = *P; }
  lk_am_np = k; }
static void lk_am_mix(int U, int V, int zs, int fd, int *r, int *g, int *b) {   /* blend the particle of this picture pixel (zs: surface height, -32768 = none; fd: depth x + y of a figure pixel, -32768 = scenery) */
  int q = ((V & 511) << 9) | (U & 511); uint32_t m = lk_am_map[q]; float a; int cr, cg, cb;
  if (!m) return;
  if (zs != -32768 && lk_am_mz[q] < zs - 2) return;   /* behind / under the surface */
  if (fd != -32768 && lk_am_md[q] < fd - 4) return;   /* behind the figure */
  a = (float)((m >> 24) & 0x7F) * (1.0f / 127.0f) * lk_lt_fadek; cr = (int)((m >> 16) & 255);   /* (v4: fades with the palette) */ cg = (int)((m >> 8) & 255); cb = (int)(m & 255);
  if (m & 0x80000000u) { *r += (int)((float)cr * a); *g += (int)((float)cg * a); *b += (int)((float)cb * a); }
  else { *r += (int)((float)(cr - *r) * a); *g += (int)((float)(cg - *g) * a); *b += (int)((float)(cb - *b) * a); } }
static float lk_lt_azd = 90.0f, lk_lt_eld = 55.0f; static volatile int lk_lt_sunmov;
static float lk_lt_azt = -1.0f, lk_lt_elt = 55.0f; static volatile double lk_dn_scrub;   /* LK_DAYNIGHT v1: target sun (test aid / cycle; lk_lt_azd / eld = the direction the blocks show), time scrub of the test aid in hours */
static int lk_dn_o = -1;   /* Options > Graphics > Day / Night (id 54, ~/.landstalker_daynight, env LANDSTALKER_DAYNIGHT=0|1 wins), default On; needs Lighting On (outdoor sun rooms) */
int lk_dn_get(void) { if (lk_dn_o < 0) { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_DAYNIGHT"); char pth[512]; FILE *f; int v = 1; snprintf(pth, sizeof pth, "%%s/.landstalker_daynight", h ? h : "."); f = fopen(pth, "r"); if (f) { if (fscanf(f, "%%d", &v) != 1) v = 1; fclose(f); } if (e) v = atoi(e); lk_dn_o = v ? 1 : 0; } return lk_dn_o; }
void lk_dn_set(int v) { const char *h = getenv("HOME"); char pth[512]; FILE *f; lk_dn_get(); lk_dn_o = v ? 1 : 0; snprintf(pth, sizeof pth, "%%s/.landstalker_daynight", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%%d\n", lk_dn_o); fclose(f); } }   /* the sun in degrees: azimuth in the world x / y plane (90 = from +y), elevation */
static void lk_lt_sunset(void) { float az = lk_lt_azd * 3.14159265f / 180.0f, el = lk_lt_eld * 3.14159265f / 180.0f;
  lk_lt_sd[0] = cosf(az) * cosf(el); lk_lt_sd[1] = sinf(az) * cosf(el); lk_lt_sd[2] = sinf(el); lk_lt_sK = (1.08f - lk_lt_sS) / (lk_lt_sd[2] > 0.2f ? lk_lt_sd[2] : 0.2f); }
void lk_lt_sun_nudge(float daz, float del) {   /* SUN TEST AID (user 2026-11-04, also the base of a later day / night cycle): pad L5 (or R5) held + right stick turns / raises the sun
     (src/input.c, patched below); applied in lk_lt_step at most every 4th frame (each change recomputes the light of the screen) */
  if (daz == 0.0f && del == 0.0f) return;
  if (lk_dn_get()) { lk_dn_scrub += daz * 0.01; return; }   /* LK_DAYNIGHT v1: with the day / night cycle on, left / right moves the time of day (a whole day in ~20 s) */
  if (lk_lt_azt < 0.0f) { lk_lt_azt = lk_lt_azd; lk_lt_elt = lk_lt_eld; }
  lk_lt_azt = fmodf(lk_lt_azt + daz + 360.0f, 360.0f); lk_lt_elt += del; if (lk_lt_elt < 5.0f) lk_lt_elt = 5.0f; if (lk_lt_elt > 89.0f) lk_lt_elt = 89.0f; lk_lt_sunmov = 1; }
static int lk_lt_sunp(void) {   /* v5 prototype: LANDSTALKER_SUN=1..3 (soft / medium / strong shadows), _SUN_AZ (degrees in the world x/y plane, 110 = from the lower left of the screen like the painted light: +y faces are the brightest, user 2026-11-03), _SUN_EL (elevation) */
  static int v = -1; int r;   /* v6: part of the Lighting option (user 2026-11-03: 'gehoert alles zu Lighting'), strength 2 unless LANDSTALKER_SUN says otherwise (0 = no sun) */
  if (v < 0) { const char *e = getenv("LANDSTALKER_SUN"), *a = getenv("LANDSTALKER_SUN_AZ"), *l = getenv("LANDSTALKER_SUN_EL"); float az = a ? (float)atof(a) : lk_lt_azd, el = l ? (float)atof(l) : lk_lt_eld;   /* az 90 (user 2026-11-03: Nigel's shadow along the isometric grid; the sun exactly from the lower left = world +y, was 110); el 55 (user 2026-11-03: 'Nigels Schatten wirkt draussen sehr lang', chose 55 of 40 / 55 / 65; was 40) */
    v = e ? atoi(e) : 1; if (v < 0 || v > 3) v = 1;   /* v7: default 1 = soft (user 2026-11-03: 'ich denke leicht') */
    lk_lt_azd = az; lk_lt_eld = el;
    lk_lt_sS = v == 1 ? 0.80f : v == 2 ? 0.70f : 0.60f; lk_lt_sunset(); }
  r = lk_lt_get() ? v : 0;
  return r;
}
static uint16_t lk_lt_spk[74][74];   /* side penumbra record per cell: bits 0..7 height / 4 (rounded up, 0 = nothing), bits 8..15 box x0 x1 y0 y1 in fine cells; = the game height (bush / pine: base, lathe: none) as a full cell, or the drawn object (lk_lt_cpk) if it is taller; sent to the GPU (lk_gl_world w row 2 low half) */
static uint16_t lk_lt_cpk[74][74];   /* side penumbra: per cell the drawn OBJECT inside it (fine field, not bush / pine / lathe): bits 0..7 top / 4 (rounded up, 0 = none), bits 8..15 fine box x0 x1 y0 y1 (2 bits each); also sent to the GPU (lk_gl_world w row 2) */
static uint8 lk_lt_m3q[74][74];   /* side penumbra SPEED (rec_20261107_2031: stutter with the first version, GPU block 0.63..1.19 ms): per cell the highest thing in its 3 x 3 cells / 4 rounded up; a ray above it skips the neighbour test; also sent to the GPU (fine plane 2, top byte) */
static int lk_lt_sside = 1;   /* side penumbra of the sun march (LANDSTALKER_LT_SSIDE=0 = off, read at room setup) */
int lk_lt_sside_get(void) { return lk_lt_sside; }
uint16_t lk_lt_cpk_at(int x, int y) { return lk_lt_spk[y][x]; }   /* (the GPU gets the side record lk_lt_spk) */
unsigned lk_lt_m3q_at(int x, int y) { return lk_lt_m3q[y][x]; }   /* for the GPU port (patch_gpulight.py sunvis) */
static float lk_lt_sidecl(float x, float y, float z, int cx, int cy, int self) {   /* 2026-11-07 SIDE PENUMBRA (GitHub issue #14, user 'ja'): the closest pass of lk_lt_sunvis only measured
     the clearance ABOVE the cell under the ray, so a ray passing BESIDE a taller cell (a pine block's base, a cliff, a house) gave a knife-sharp edge.  Horizontal distance from (x, y) to the
     nearest neighbour cell whose SIDE RECORD (lk_lt_spk: height / 4 + box, built per room) reaches above z; the point's own object is skipped.  v2 (rec_20261107_2031 stutter): one record per
     neighbour instead of 4 lookups + the 3 x 3 bound lk_lt_m3q.  Mirrored in patch_gpulight.py sidecl (lockstep).  9999 = nothing */
  float cl = 9999.0f; int a, b2;
  if (cx < 0 || cy < 0 || cx >= 74 || cy >= 74 || z >= 4.0f * (float)lk_lt_m3q[cy][cx] + 0.5f) return cl;   /* nothing around reaches the ray */
  for (b2 = cy - 1; b2 <= cy + 1; b2++) for (a = cx - 1; a <= cx + 1; a++) { unsigned pk; float bx0, bx1, by0, by1, ex, ey;
    if ((a == cx && b2 == cy) || a < 0 || b2 < 0 || a >= 74 || b2 >= 74) continue; pk = lk_lt_spk[b2][a]; if (!pk || 4.0f * (float)(pk & 255) + 0.5f <= z) continue;
    if (self && lk_lt_obj[b2][a] == self) continue;
    bx0 = 16.0f * (float)a + 4.0f * (float)((pk >> 8) & 3); bx1 = 16.0f * (float)a + 4.0f * (float)(((pk >> 10) & 3) + 1); by0 = 16.0f * (float)b2 + 4.0f * (float)((pk >> 12) & 3); by1 = 16.0f * (float)b2 + 4.0f * (float)(((pk >> 14) & 3) + 1);
    ex = x < bx0 ? bx0 - x : x > bx1 ? x - bx1 : 0.0f; ey = y < by0 ? by0 - y : y > by1 ? y - by1 : 0.0f; ex = sqrtf(ex * ex + ey * ey); if (ex < cl) cl = ex; }
  return cl; }
static float lk_lt_sunvis(float px, float py, float pz, int self) {   /* v7: share of the sun that reaches a point (0..1): march to the sun through the game's
     heights and the fine object field (lk_lt_fh), objects of the pixel's own object skipped (no self shadow: the painting has it); the closest pass gives a soft edge */
  const float *sd = lk_lt_sdp ? lk_lt_sdp : lk_lt_sd; int16_t (*hd)[74] = lk_lt_hdp ? lk_lt_hdp : lk_lt_hd;   /* LK_DAYNIGHT v1 */
  float hl = sqrtf(sd[0] * sd[0] + sd[1] * sd[1]), res = 1.0f, t;
  if (hl < 1e-3f) hl = 1e-3f;
  for (t = 2.0f; ; t += t < 32.0f ? 1.0f : 2.0f) {
    float x = px + sd[0] * t, y = py + sd[1] * t, z = pz + sd[2] * t, h, d, r; int cx, cy, o;
    if (z > (float)lk_lt_ztop + 1.0f || x < 0.0f || y < 0.0f || x >= 74.0f * 16.0f || y >= 74.0f * 16.0f) return res;
    { int sx = (int)(x * 0.25f), sy = (int)(y * 0.25f); cx = sx >> 2; cy = sy >> 2; o = lk_lt_fo[sy][sx];
      if (lk_lt_nslab && lk_lt_st[sy][sx] > lk_lt_sb[sy][sx]) { float c2 = lk_lt_slabcl(sx, sy, z); if (c2 <= 0.0f) return 0.0f; r = LK_LT_PEN * c2 / (t * hl); if (r < res) res = r; }   /* v9: slabs (no owner) */
      if (lk_lt_nslab) { float c3 = lk_lt_halocl(x, y, z); if (c3 < 9999.0f) { r = LK_LT_PEN * c3 / (t * hl); if (r < res) res = r; } }   /* v9: soft slab sides */
      if (o && o == self) continue;
      h = lk_lt_gh[cy][cx] == -32768 ? -1e9f : (float)lk_lt_gh[cy][cx]; { int ob = lk_lt_obj[cy][cx]; if (ob > 0 && ob < 1024 && lk_lt_ocl[ob] == 1) h = (float)lk_lt_sgnd[ob]; }
      { int q = lk_lt_fp[sy][sx];
        if (q && lk_lt_px[q - 1].type == 5 && lk_lt_tk[cy][cx]) {   /* a recurring object: bush (sphere) or pine (cone) + stem over the base, light passes between the stems */
          float top = (float)lk_lt_tt[cy][cx], rr = (float)lk_lt_tr[cy][cx], zb = (float)lk_lt_tb[cy][cx], ddx = x - (16.0f * cx + 8.0f), ddy = y - (16.0f * cy + 8.0f), dh = sqrtf(ddx * ddx + ddy * ddy), cl, zc;
          if (lk_lt_tk[cy][cx] == 2) { zc = zb + 4.0f; cl = z >= top ? sqrtf(dh * dh + (z - top) * (z - top)) : z >= zc ? dh - rr * lk_lt_pinr((z - zc) / (top - zc)) : 9999.0f; }   /* v9: tiers */
          else { float q = LK_LT_BSQ; zc = top - rr * q; cl = sqrtf(dh * dh + (z - zc) * (z - zc) / (q * q)) - rr; }   /* v9: squashed crown (q 1 = the old sphere) */
          if (z <= zc && dh - 1.5f < cl) cl = dh - 1.5f;   /* trunk */
          if (cl <= 0.0f) return 0.0f; r = LK_LT_PEN * cl / (t * hl); if (r < res) res = r;
          d = z - zb + 0.5f; if (d <= 0.0f) return 0.0f; r = LK_LT_PEN * d / (t * hl); if (r < res) res = r;
          if (lk_lt_sside) { float cl2 = lk_lt_sidecl(x, y, z, cx, cy, self); if (cl2 < 9999.0f) { r = LK_LT_PEN * cl2 / (t * hl); if (r < res) res = r; } }
          if (LK_LT_PEN * (z - (float)hd[cy][cx] + 0.5f) >= res * t * hl) return res;
          continue; }
        if (q && lk_lt_px[q - 1].type == 3) { const lk_lt_proxy *P = &lk_lt_px[q - 1]; int kk = (int)floorf(z - (float)P->z0); float ddx = x - P->x0, ddy = y - P->y0, dd = sqrtf(ddx * ddx + ddy * ddy), cl;
          if (kk >= 0 && kk < P->ridge - P->z0) { cl = dd - (float)lk_lt_prof[q - 1][kk]; if (cl <= 0.0f) return 0.0f; r = LK_LT_PEN * cl / (t * hl); if (r < res) res = r; }
          d = z - h + 0.5f; if (d <= 0.0f) return 0.0f; r = LK_LT_PEN * d / (t * hl); if (r < res) res = r;
          if (lk_lt_sside) { float cl2 = lk_lt_sidecl(x, y, z, cx, cy, self); if (cl2 < 9999.0f) { r = LK_LT_PEN * cl2 / (t * hl); if (r < res) res = r; } }
          if (LK_LT_PEN * (z - (float)hd[cy][cx] + 0.5f) >= res * t * hl) return res;
          continue; }
        if (o && (float)lk_lt_fh[sy][sx] > h) h = (float)lk_lt_fh[sy][sx]; } }
    d = z - h + 0.5f; if (d <= 0.0f) return 0.0f;
    r = LK_LT_PEN * d / (t * hl); if (r < res) res = r;
    if (lk_lt_sside) { float cl = lk_lt_sidecl(x, y, z, cx, cy, self); if (cl < 9999.0f) { r = LK_LT_PEN * cl / (t * hl); if (r < res) res = r; } }
    if (LK_LT_PEN * (z - (float)hd[cy][cx] + 0.5f) >= res * t * hl) return res;   /* v7 speed: nothing ahead reaches the ray any more (later passes are >= min(res, PEN * 0.64 / hl)) */
  }
}
static int16_t lk_lt_dm[74][74];   /* LK_DAYNIGHT v1: the 3 x 3 dilated highest field / card per cell (lk_lt_horizon), kept for lk_lt_hdcalc of another sun direction */
static void lk_lt_hdcalc(const float *sd, int16_t (*out)[74]) {   /* the early exit field of the sun march for direction sd: per cell the highest thing along the ray to the sun (~1 ms) */
  float hl = sqrtf(sd[0] * sd[0] + sd[1] * sd[1]), ux, uy; int x, y;
  if (hl < 1e-3f) hl = 1e-3f;
  ux = sd[0] / hl * 8.0f; uy = sd[1] / hl * 8.0f;
  for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { float px = 16.0f * x + 8.0f, py = 16.0f * y + 8.0f; int m = -32768;
    for (;;) { int a, b; if (px < 0.0f || py < 0.0f) break; a = (int)(px * 0.0625f); b = (int)(py * 0.0625f); if (a >= 74 || b >= 74) break;
      if (lk_lt_dm[b][a] > m) m = lk_lt_dm[b][a]; px += ux; py += uy; }
    out[y][x] = (int16_t)m; } }
static void lk_lt_horizon(void) {   /* v7 speed: lk_lt_hd for the early exit of the sun march, lk_lt_vt / vg / vm for the view ray (once per room, ~2 ms) */
  static int16_t cm[74][74], cc[74][74], dm[74][74], dc[74][74]; int x, y, j, sx, sy;
  float hl = sqrtf(lk_lt_sd[0] * lk_lt_sd[0] + lk_lt_sd[1] * lk_lt_sd[1]), ux, uy;
  { static int16_t vc[74][74]; static uint8 bad[74][74];
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { vc[y][x] = -32768; bad[y][x] = lk_lt_gh[y][x] == -32768; }
    for (sy = 0; sy < LK_LT_FN; sy++) for (sx = 0; sx < LK_LT_FN; sx++) { int t = lk_lt_fcell(sx, sy), o = lk_lt_fo[sy][sx]; lk_lt_vt[sy][sx] = (int16_t)t;
      { int ob = lk_lt_obj[sy >> 2][sx >> 2]; lk_lt_vg[sy][sx] = (int16_t)(ob > 0 && ob < 1024 && lk_lt_ocl[ob] == 1 ? lk_lt_sgnd[ob] : lk_lt_gh[sy >> 2][sx >> 2]); (void)o; }
      if (t > vc[sy >> 2][sx >> 2]) vc[sy >> 2][sx >> 2] = (int16_t)t; if (t == -32768 || lk_lt_fo[sy][sx] || lk_lt_st[sy][sx] > lk_lt_sb[sy][sx]) bad[sy >> 2][sx >> 2] = 1; }   /* v9: a slab: no 16 step skip */
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int a, b, m = -32768;
      for (b = y - 1; b <= y + 1; b++) for (a = x - 1; a <= x + 1; a++) { if (a < 0 || b < 0 || a >= 74 || b >= 74 || bad[b][a]) { m = 32767; break; } if (vc[b][a] > m) m = vc[b][a]; }
      lk_lt_vm[y][x] = (int16_t)m; } }
  for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { cm[y][x] = lk_lt_gh[y][x]; cc[y][x] = -32768; }
  for (sy = 0; sy < LK_LT_FN; sy++) for (sx = 0; sx < LK_LT_FN; sx++) { if (lk_lt_fo[sy][sx] && lk_lt_fh[sy][sx] > cm[sy >> 2][sx >> 2]) cm[sy >> 2][sx >> 2] = lk_lt_fh[sy][sx];
    if (lk_lt_st[sy][sx] > lk_lt_sb[sy][sx] && lk_lt_st[sy][sx] > cm[sy >> 2][sx >> 2]) cm[sy >> 2][sx >> 2] = lk_lt_st[sy][sx]; }   /* v9: slab tops */
  for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int a, b, m = -32768, n = -32768;
    for (b = y - 1; b <= y + 1; b++) for (a = x - 1; a <= x + 1; a++) if (a >= 0 && b >= 0 && a < 74 && b < 74) { if (cm[b][a] > m) m = cm[b][a]; if (cc[b][a] > n) n = cc[b][a]; }
    dm[y][x] = (int16_t)m; dc[y][x] = (int16_t)n; }
  (void)hl; (void)ux; (void)uy; memcpy(lk_lt_dm, dm, sizeof lk_lt_dm); (void)dc;
  lk_lt_hdcalc(lk_lt_sd, lk_lt_hd);
}
static int lk_lt_isout(int room) {   /* v5: outdoor room = tileset 0 / 7 / 12 / 13 / 14 / 17 (towns, routes, docks, castle yard; tools: room table $0A0A00 byte 4), not the intro (139..143, 148) and not the dark docks (643) */
  int ts = OB(OL(0xA0A00) + 8u * (uint32_t)room + 4u) & 0x1F;
  if (room < 0 || (room >= 139 && room <= 143) || room == 148 || room == 643) return 0;
  if ((room >= 493 && room <= 497) || room == 543 || room == 544) return 1;   /* LK_SHIPSUN v1 (user 2026-12-05: 'nachts in den Hafen, auf einmal Tag waehrend der Schifffahrt'): the Mercator pier / ship rooms 493..497 and the Verla piers 543 / 544 are open sea but use tileset 3 like the churches 613 / 614 / 699 / 700 / 721 -> listed by number (sun, day / night; NOT the cloud shadows, lk_cs_isout) */
  return ts == 0 || ts == 7 || ts == 12 || ts == 13 || ts == 14 || ts == 17;
}
static void lk_lt_free(void) { lk_lt_gen++; }   /* a new room / shaft set: the GPU blocks of the old one are stale (2026-11-12: no CPU blocks, workers or prefetch any more) */
static int lk_lt_figdir(const float *sd, float px, float py, float pz);   /* (test aid pairdbg) */
static int16_t lk_lt_cfr[LK_LT_ML], lk_lt_cfc[LK_LT_ML];   /* LK_CRYPTFIRE v1: plane cell (row, col) of one flame tile per flame light */
static int lk_lt_isflame(uint32_t base, float *r, float *g, float *bl) {   /* AnimatedTilesetData entries that are light sources (tools/animsurvey.py, user 2026-11-02) */
  switch (base) {
    case 0x095BAA: case 0x096E8A: case 0x097CCA: case 0x098AAA: case 0x098CAA: case 0x09906A: *r = 1.0f; *g = 0.72f; *bl = 0.42f; return 1;   /* fireplace, torches, candles, candelabra */
    case 0x09608A: *r = 1.0f; *g = 0.84f; *bl = 0.55f; return 1;    /* lamp */
    case 0x099C0A: *r = 0.55f; *g = 1.0f; *bl = 0.45f; return 1;    /* cauldron */
    case 0x099E8A: *r = 0.95f; *g = 0.42f; *bl = 0.12f; return 2;   /* lava (entry 21, only rooms 403 / 404 are lava, the others water): a field, one weak light per 64 x 64 px of it (v3) */
    case 0x09700A: *r = 1.0f; *g = 0.72f; *bl = 0.42f; return 1;    /* LK_CRYPTFIRE v1 (user 2026-11-22, rec_20261121_2219 room 656: 'die Fackeln in der Krypta werfen kein Licht'): tileset 6 water group, only its brazier flame tiles 932..935 (crypt riddle rooms 648..659; lk_lt_tileok) */
    case 0x0968CA: *r = 1.0f; *g = 0.72f; *bl = 0.42f; return 1;    /* waterfall shrine: water AND wall torches in one group (only the torch tiles, lk_lt_tileok; user report room 177, 2026-11-03) */
  }
  return 0;
}
static int lk_lt_tileok(uint32_t base, int t) {   /* groups that mix flames with other tiles: only the flame tiles light */
  if (base == 0x09700A) return t >= 932 && t <= 935;   /* LK_CRYPTFIRE v1: the crypt braziers (the rest of the group is water in 38 / 39 / 647) */
  if (base == 0x0968CA) return t == 917 || t == 927 || t == 928 || t == 934 || t == 935;
  return 1;
}
static int lk_lt_watlvl(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_WATLVL"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTWATLVL v1 */
static int lk_lt_watblk(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_WATBLK"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-07: painted water beside the game's blocked water = same height */
static int lk_lt_pinewalk(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_PINEWALK"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-07: no catalogue pine on walkable ground of base height */
static int lk_lt_invmode(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_INVIS"); v = e ? atoi(e) : 2; } return v; }   /* 0 off, 1 neighbour heights (first version), 2 void (default) */
static int lk_lt_archfill(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_ARCHFILL"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-08: arch gaps in thin tall walls filled */
static int lk_lt_lathe2(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_LATHE2"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-08: lathe re-anchor ignores the own box, wall foot rows filled */
static int lk_lt_edgefill(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_EDGEFILL"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTEDGEFILL v1 (user 2026-11-16, Massan 592 at night:
   'der suedwestliche Kartenrand sieht komisch aus ... als wuerde der als Wasser erkannt'): the drawn grass reaches HALF into the outer void row (game word $4000) with a ragged edge; the painted-void fill
   tested only the cell centre (black there) -> the cells stayed void -> that grass was 'void glow' = the unlit original colours = a bright rim at night.  Outdoors, a void cell next to the ground at
   height 0 (nothing lies lower) also fills when >= 12 of 69 samples of its top diamond are painted; test aid LANDSTALKER_LT_EDGEFILL=0 = the centre test only */
static int lk_lt_cellpaint(int x, int y, int m) { int du, dv, n = 0, pal, pr, U0 = 16 * (x - y) + 1184, V0 = 8 * (x + y) + 8 - m;   /* painted samples of a cell's top diamond (69 samples, step 2) */
  for (dv = -6; dv <= 6; dv += 2) for (du = -14; du <= 14; du += 2) if (abs(du) * 8 + abs(dv) * 16 <= 128 && (lk_o_fetch(lk_o_pb, U0 + du, V0 + dv, &pal, &pr, 0) || lk_o_fetch(lk_o_pa, U0 + du, V0 + dv, &pal, &pr, 0))) n++;
  return n; }
static int lk_lt_winnear(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_WINNEAR"); v = e ? atoi(e) != 0 : 1; } return v; }   /* LK_LTWINNEAR v1 (user 2026-11-20 rec_20261120_0918, Massan 592 night, jumping at house F's open S window: 'Nigels Schatten irgendwie am Haus vorbei'): a window / door light (lava 2) sits only 14 units out of its opening; a figure within 28 units of it is beside the opening, the point light then threw his shadow along the wall past the house corner. Such openings glow wide (as LK_DNFIG for doors): no figure shadow from them that close. The user saw it only while JUMPING: the light sits ~25 above the ground (chest height); with the figure's middle (fz + 20) ABOVE the light a real shadow would go upwards, our ground projection stretched it far along the wall instead -> also no figure shadow from a window / door light when dz < 0. LANDSTALKER_LT_WINNEAR=0 = old. */
static uint8 lk_dn_ldoor[LK_LT_ML];   /* LK_DNFLK v1: light k is a Massan door light (own slow flicker) */
static int lk_dn_pt(int r, int c) { return (r >= 0 && c >= 0 && r < 152 && c < 304 && (lk_o_pa[r][c] & 0x10000)) ? (int)(lk_o_pa[r][c] & 0x7FF) : -1; }
static int lk_dn_s346(int r, int c) {   /* LK_DNSIGN25 v1 (user 2026-11-18, Gumi 601..603 at night, the door to 605: 'ein schwarzes Eck drin'): the door opening's top tile 346, or tile 25 = the same corner with the SKULL SIGN over the door (only there in all 21 tileset 7 rooms; 373 beside it, not flipped itself).
   0 = neither, +1 = faces down-left (346 flipped / 373 right of 25), -1 = faces down-right.  Without it that door had no parallelogram: its upper left cell stayed black */
  int t = lk_dn_pt(r, c); if (t == 346) return (lk_o_pa[r][c] & 0x800) ? 1 : -1;
  if (t == 25) { if (lk_dn_pt(r, c + 1) == 373) return 1; if (lk_dn_pt(r, c - 1) == 373) return -1; } return 0; }
static int lk_dn_doormode = 2;   /* LK_DNDOORISO v1: Massan door glow mode (set from LANDSTALKER_DNDOOR in lk_dn_doorcells) */
static int16_t lk_lt_fmesh[74][74];   /* LK_LTFILLMESH v1: cells of this room's mesh op rectangles (outdoors): the rectangle's ground (its "floor", else the lowest cell of the ring around it), -32768 none */
#define LK_LT_FTOP(a, b) (lk_lt_fmesh[b][a] != -32768 && !lk_lt_wat[b][a] && lk_lt_fmesh[b][a] < lk_lt_top[b][a] ? lk_lt_fmesh[b][a] : lk_lt_top[b][a])   /* LK_LTFILLMESH v1: a mesh cell hands on its ground */
static int lk_lt_fillmesh(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_FILLMESH"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTFILLMESH v1 (2026-11-22): test aid =0 old */
static int lk_lt_fillcap(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_FILLCAP"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-08: inherited painted-void fill capped at the nearby walkable ground - 8 */
static int lk_lt_doorin(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_DOORIN"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-08: door niches filled indoors too */
static int lk_lt_wtile(int U, int V) {   /* 2026-11-08: the picture cell at (U, V) shows an animated WATER tile (the groups of patch_water.py lk_wr_iswater; $099E8A outside the lava rooms 403 / 404) */
  int rr = V >> 3, cc = U >> 3, k, pl; if (U < 0 || V < 0 || rr >= 152 || cc >= 304) return 0;
  for (pl = 0; pl < 2; pl++) { uint32 w = pl ? lk_o_pb[rr][cc] : lk_o_pa[rr][cc]; int t; if (!(w & 0x10000)) continue; t = (int)(w & 0x7FF);
    for (k = 0; k < lk_o_ngrp; k++) { uint32_t b = lk_o_grp[k].base; int t0 = lk_o_grp[k].dest / 32, tn = lk_o_grp[k].words * 2 / 32;
      if (!(b == 0x094F2A || b == 0x09552A || b == 0x09614A || b == 0x09700A || b == 0x09760A || b == 0x097B4A || b == 0x09820A || b == 0x09838A || b == 0x09912A || b == 0x09960A || (b == 0x099E8A && lk_o_room != 403 && lk_o_room != 404))) continue;
      if (t >= t0 && t < t0 + tn && !(b == 0x09700A && t >= 932)) return 1; } }   /* LK_CRYPTFIRE v1: the brazier flames are no water */
  return 0; }
static int lk_lt_inwat(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_INWATER"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-08: painted water indoors */
static int lk_lt_invin(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_INVIN"); v = e ? atoi(e) : 0; } return v; }   /* 2026-11-08: invisible barriers indoors too */
static int lk_lt_vwnear(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_VWNEAR"); v = e ? atoi(e) : 1; } return v; }   /* 2026-11-08: back walls need the room in front of them */
static int lk_lt_rimfill(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_RIMFILL"); v = e ? atoi(e) : 0; } return v; }   /* 2026-11-08: drawn floor rim indoors */
static int lk_lt_plantopt(void);   /* LK_LTPLANT v1 (defined with lk_lt_objbuild) */
static int lk_lt_extrude(void) {   /* v5: OWN LIGHT HEIGHT MAP outdoors (user 2026-11-03: 'sollten wir nicht eher fixen dass die Haeuser im Raumplan korrekt sind?'):
     the game's height map holds only the low collision boxes of houses / trees; their drawn walls, roofs and crowns are layer A (foreground) pixels
     above the box.  Small raised boxes (<= 128 cells of one height with a lower neighbour; large areas = terrain stay) are raised in OUR copy (lk_lt_top) cell by cell
     to the top of the layer A pixels in the picture column above the cell's top face.  The game's height map is not touched.  Returns the cells raised. */
  static uint8 comp[74][74]; static int16_t st[5476][2]; int x, y, n = 0;
  memset(comp, 0, sizeof comp);
  extern int lk_or_room_on(int room), lk_or_objcell(int room, int x, int y); static int oe = -1; if (oe < 0) { const char *e = getenv("LANDSTALKER_LT_OWNEXTRUDE"); oe = e && *e == '1'; }   /* test aid: =1 = own rooms extruded as before (comparison pictures) */
  const int ownb = !oe && lk_or_room_on(lk_o_room);   /* LK_LTOWNBOX v1 (2026-12-19, user: Nigel's shadow showed through a raised block of an own room): in an own room only boxes holding a PLACED OBJECT's footprint are objects (trees, pillars: extruded / their models); a plain height box of the room file is real terrain (a 2 x 2 box was a 'small object' card and vanished from the light) */
  for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) {
    int h = lk_lt_top[y][x], sp = 0, cnt = 0, ok = 1, low = 0, i;
    if (comp[y][x] || h == -32768 || lk_lt_wat[y][x]) continue;   /* water (our fill) is no object: it merged the church with the painted border into one terrain object */
    comp[y][x] = 1; st[sp][0] = (int16_t)x; st[sp][1] = (int16_t)y; sp++;
    for (i = 0; i < sp; i++) { int cx = st[i][0], cy = st[i][1], d; cnt++;
      for (d = 0; d < 4; d++) { int nx = cx + (d == 0) - (d == 1), ny = cy + (d == 2) - (d == 3), t = lk_lt_cell(nx, ny);
        if (t == -32768 || (nx >= 0 && ny >= 0 && nx < 74 && ny < 74 && lk_lt_wat[ny][nx])) continue;
        if (t == h) { if (!comp[ny][nx] && sp < 5476) { comp[ny][nx] = 1; st[sp][0] = (int16_t)nx; st[sp][1] = (int16_t)ny; sp++; } }
        else if (t > h) ok = 0; else low = 1; } }
    if (lk_lt_dbg == 5 && cnt > 1) printf("extrude: room %%d comp at (%%d, %%d) h %%d cells %%d ok %%d low %%d\n", lk_o_room, x, y, h, cnt, ok, low);
    if (!low || cnt > 128) continue;
    if (ownb) { int any = 0; for (i = 0; i < sp && !any; i++) any = lk_or_objcell(lk_o_room, st[i][0], st[i][1]); if (!any) continue; }   /* LK_LTOWNBOX v1 */
    for (i = 0; i < sp; i++) comp[st[i][1]][st[i][0]] = 2;   /* 2 = candidate (a house's eave ring and core are separate boxes of different height) */
  }
  { static uint8 ob[74][74]; int no = 0;   /* objects = 4-connected candidate cells (a whole house / tree) */
    memset(lk_lt_obj, 0, sizeof lk_lt_obj); memset(ob, 0, sizeof ob);
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int sp = 0, i;
      if (comp[y][x] != 2 || lk_lt_obj[y][x]) continue;
      no++; lk_lt_obj[y][x] = (int16_t)no; st[sp][0] = (int16_t)x; st[sp][1] = (int16_t)y; sp++;
      for (i = 0; i < sp; i++) { int d; for (d = 0; d < 4; d++) { int nx = st[i][0] + (d == 0) - (d == 1), ny = st[i][1] + (d == 2) - (d == 3);
        if (nx >= 0 && ny >= 0 && nx < 74 && ny < 74 && comp[ny][nx] == 2 && !lk_lt_obj[ny][nx] && sp < 5476) { lk_lt_obj[ny][nx] = (int16_t)no; st[sp][0] = (int16_t)nx; st[sp][1] = (int16_t)ny; sp++; } } }
    } }
  {   /* v7: object classes.  SMALL (<= 4 cells: tree, post, rock) = one card for the whole object; up to 5 heights (houses: eave ring + core, the church: hall,
         wing, porch; terraces of trees) = the fine field (drawn tops, mirrored per equal height part); more heights (cliffs) = a card per cell as in v6.
         PARTS (lk_lt_part / lk_lt_pb) = 4-connected cells of one object with the same game height: the mirror boxes of the fine field */
    static uint16_t hm[1024]; int o, w, hgt;
    for (o = 0; o < 1024; o++) { lk_lt_bb[o][0] = lk_lt_bb[o][1] = 9999; lk_lt_bb[o][2] = lk_lt_bb[o][3] = -1; lk_lt_bb[o][4] = 0; hm[o] = 0; lk_lt_ocl[o] = 0; lk_lt_omax[o] = -32768; }
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) if ((o = lk_lt_obj[y][x]) > 0 && o < 1024) { int16_t *B = lk_lt_bb[o];
      if (x < B[0]) B[0] = (int16_t)x; if (y < B[1]) B[1] = (int16_t)y; if (x > B[2]) B[2] = (int16_t)x; if (y > B[3]) B[3] = (int16_t)y; B[4]++; hm[o] |= (uint16_t)(1u << ((lk_lt_gh[y][x] >> 4) & 15)); if (lk_lt_gh[y][x] > lk_lt_omax[o]) lk_lt_omax[o] = lk_lt_gh[y][x]; }
    for (o = 1; o < 1024; o++) { int nh = 0, k; if (!lk_lt_bb[o][4]) continue;
      for (k = 0; k < 16; k++) nh += (hm[o] >> k) & 1;
      w = lk_lt_bb[o][2] - lk_lt_bb[o][0] + 1; hgt = lk_lt_bb[o][3] - lk_lt_bb[o][1] + 1;
      lk_lt_ocl[o] = lk_lt_bb[o][4] <= 4 ? 1 : nh <= 5 ? 2 : 3;   /* a mirror image is taken inside each equal height PART only (lk_lt_part), along an axis only when the part is not long that way */
      if (lk_lt_ocl[o] == 1) { int gx, gy, g = 9999; for (gy = lk_lt_bb[o][1] - 1; gy <= lk_lt_bb[o][3] + 1; gy++) for (gx = lk_lt_bb[o][0] - 1; gx <= lk_lt_bb[o][2] + 1; gx++) { int t = lk_lt_cell(gx, gy);
          if (t != -32768 && gx >= 0 && gy >= 0 && gx < 74 && gy < 74 && !lk_lt_obj[gy][gx] && t < g) g = t; }
        lk_lt_sgnd[o] = (int16_t)(g == 9999 ? lk_lt_gh[lk_lt_bb[o][1]][lk_lt_bb[o][0]] : g); }   /* user: 'der Schatten geht nicht ganz zum Stamm' (the box hid the ground beside the trunk) */
      if (lk_lt_dbg == 5) printf("extrude: room %%d object %%d cells %%d box %%d,%%d %%dx%%d heights %%d class %%d\n", lk_o_room, o, lk_lt_bb[o][4], lk_lt_bb[o][0], lk_lt_bb[o][1], w, hgt, nh, lk_lt_ocl[o]); }
    lk_lt_nc = 0;
    { static int16_t pst[5476][2]; int np = 0;   /* parts: 4-connected cells of one object with the same game height */
      memset(lk_lt_part, 0, sizeof lk_lt_part);
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int sp = 0, i, oo = lk_lt_obj[y][x], hh = lk_lt_gh[y][x];
        if (!oo || lk_lt_part[y][x] || np >= 2047) continue;
        np++; lk_lt_part[y][x] = (int16_t)np; pst[sp][0] = (int16_t)x; pst[sp][1] = (int16_t)y; sp++;
        lk_lt_pb[np][0] = lk_lt_pb[np][2] = (int16_t)x; lk_lt_pb[np][1] = lk_lt_pb[np][3] = (int16_t)y;
        for (i = 0; i < sp; i++) { int d; for (d = 0; d < 4; d++) { int nx = pst[i][0] + (d == 0) - (d == 1), ny = pst[i][1] + (d == 2) - (d == 3);
          if (nx < 0 || ny < 0 || nx >= 74 || ny >= 74 || lk_lt_part[ny][nx] || lk_lt_obj[ny][nx] != oo || lk_lt_gh[ny][nx] != hh || sp >= 5476) continue;
          lk_lt_part[ny][nx] = (int16_t)np; pst[sp][0] = (int16_t)nx; pst[sp][1] = (int16_t)ny; sp++;
          if (nx < lk_lt_pb[np][0]) lk_lt_pb[np][0] = (int16_t)nx; if (ny < lk_lt_pb[np][1]) lk_lt_pb[np][1] = (int16_t)ny; if (nx > lk_lt_pb[np][2]) lk_lt_pb[np][2] = (int16_t)nx; if (ny > lk_lt_pb[np][3]) lk_lt_pb[np][3] = (int16_t)ny; } } }
    { int pt, nobj = 0;   /* SMALL PIECES ON A BIGGER OBJECT (pines whose box touches a house core, room 632, user 2026-11-03: no tree shadow, lit grass between shadow and object): a part of <= 4 cells
           with at least as many lower as higher neighbours becomes an object of its own (class 1: one card, its own ground) */
      for (o = 1; o < 1024; o++) if (lk_lt_bb[o][4]) nobj = o;
      for (pt = 1; pt <= np && nobj < 1023; pt++) { int cnt = 0, nlow = 0, nhigh = 0, low = 0, oo = 0, hh = 0, g = 9999;
        for (y = lk_lt_pb[pt][1]; y <= lk_lt_pb[pt][3]; y++) for (x = lk_lt_pb[pt][0]; x <= lk_lt_pb[pt][2]; x++) if (lk_lt_part[y][x] == pt) { int d; cnt++; oo = lk_lt_obj[y][x]; hh = lk_lt_gh[y][x];
          for (d = 0; d < 4; d++) { int nx = x + (d == 0) - (d == 1), ny = y + (d == 2) - (d == 3), t;
            if (nx < 0 || ny < 0 || nx >= 74 || ny >= 74 || lk_lt_part[ny][nx] == pt) continue;
            t = lk_lt_gh[ny][nx]; if (t == -32768) continue;
            if (t > hh) nhigh++; else if (t < hh) { nlow++; if (lk_lt_obj[ny][nx] == oo || lk_lt_obj[ny][nx] == 0) low = 1; if (t < g) g = t; } } }
        if (!low || nlow < nhigh || cnt > 4 || !oo || oo >= 1024 || lk_lt_ocl[oo] != 2 || lk_lt_bb[oo][4] < cnt + 8) continue;   /* only off buildings: the steps of a cliff (class 3) are terrain */   /* mostly free standing (pines beside a house core: 2..3 of 4 sides low) */
        nobj++; lk_lt_bb[oo][4] = (int16_t)(lk_lt_bb[oo][4] - cnt);
        lk_lt_bb[nobj][0] = lk_lt_pb[pt][0]; lk_lt_bb[nobj][1] = lk_lt_pb[pt][1]; lk_lt_bb[nobj][2] = lk_lt_pb[pt][2]; lk_lt_bb[nobj][3] = lk_lt_pb[pt][3]; lk_lt_bb[nobj][4] = (int16_t)cnt;
        lk_lt_ocl[nobj] = 1; lk_lt_omax[nobj] = (int16_t)hh; lk_lt_sgnd[nobj] = (int16_t)g;
        for (y = lk_lt_pb[pt][1]; y <= lk_lt_pb[pt][3]; y++) for (x = lk_lt_pb[pt][0]; x <= lk_lt_pb[pt][2]; x++) if (lk_lt_part[y][x] == pt) lk_lt_obj[y][x] = (int16_t)nobj;
        if (lk_lt_dbg == 5) printf("extrude: room %%d part %%d (%%d cells, h %%d) of object %%d -> small object %%d on ground %%d\n", lk_o_room, pt, cnt, hh, oo, nobj, g); } }
    }
  }
  {   /* v7: FINE OBJECT HEIGHT FIELD (4 units; replaces the per cell cards of v6 for houses, user: stair steps on the shadows of the Mercator houses).  Per sub
         column of an object: the layer A run above its box top in the picture (the visual hull: walls may be layer B, so up to 64 px before the first drawn
         pixel, then gaps of 6 px).  One view sees the front: the hull is too high at the front (rays over the ridge), right at the back -> the minimum with the
         mirror images inside the sub column's PART box (houses are symmetric: hip roofs stay hip roofs; a part mirrors only along an axis on which it is not
         more than 2x longer than across, so a row of trees is not mirrored onto other trees; the church after the per object box: Mercator).  SMALL objects (<= 4 cells: trees, posts) are drawn
         wider than their box: one card for the whole object (its drawn silhouette, facing the sun, lk_lt_cardsun) instead of a field.
         lk_lt_fo = owner object of every sub column (also for small objects: no self shadow). */
    static int16_t hull[LK_LT_FN][LK_LT_FN]; int16_t (*bb)[5] = lk_lt_bb; int i, j, o;
    for (j = 0; j < LK_LT_FN; j++) for (i = 0; i < LK_LT_FN; i++) {
      int z0, z, top, gap = 0, seen = 0, U = 4 * (i - j) + 1184, V = 2 * (i + j) + 2;
      o = lk_lt_obj[j >> 2][i >> 2]; lk_lt_fo[j][i] = (int16_t)(o < 1024 ? o : 0);
      hull[j][i] = -32768; lk_lt_fh[j][i] = -32768;
      if (!o || o >= 1024 || lk_lt_ocl[o] != 2) continue;
      z0 = lk_lt_gh[j >> 2][i >> 2]; top = z0;
      { int pal, pr; if (z0 < lk_lt_omax[o] && V - z0 - 2 >= 0 && !lk_o_fetch(lk_o_pa, U, V - z0, &pal, &pr, 0) && !lk_o_fetch(lk_o_pa, U, V - z0 - 2, &pal, &pr, 0)) { hull[j][i] = (int16_t)z0; continue; } }
        /* a LOWER part (the eave ring / foundation around a house core) whose top is visible in the picture (not covered by layer A) carries nothing: the visual hull
           filled it up to the roof, the grass strip along the wall stayed lit between the wall and its shadow (user: 'helle Flaechen zwischen Schatten und Objekt') */
      for (z = z0; z < z0 + 200; z++) { int pal, pr; if (V - z < 0) break;
        if (lk_o_fetch(lk_o_pa, U, V - z, &pal, &pr, 0)) { top = z; seen = 1; gap = 0; } else if (++gap > (seen ? 6 : 64)) break; }
      hull[j][i] = (int16_t)top;
    }
    for (j = 0; j < LK_LT_FN; j++) for (i = 0; i < LK_LT_FN; i++) {
      int m = hull[j][i], k, mi, mj; if (m == -32768) continue;
      { int pt = lk_lt_part[j >> 2][i >> 2], pw = lk_lt_pb[pt][2] - lk_lt_pb[pt][0] + 1, ph = lk_lt_pb[pt][3] - lk_lt_pb[pt][1] + 1, ax = pw <= 2 * ph + 1, ay = ph <= 2 * pw + 1;
      mi = 4 * (lk_lt_pb[pt][0] + lk_lt_pb[pt][2]) + 3 - i; mj = 4 * (lk_lt_pb[pt][1] + lk_lt_pb[pt][3]) + 3 - j;
      for (k = 0; k < 3; k++) { int a = k == 1 ? i : mi, c = k == 0 ? j : mj;
        if ((k != 1 && !ax) || (k != 0 && !ay)) continue;
        if (a < 0 || c < 0 || a >= LK_LT_FN || c >= LK_LT_FN || lk_lt_part[c >> 2][a >> 2] != pt || hull[c][a] == -32768) continue;
        if (hull[c][a] < m) m = hull[c][a]; } }
      lk_lt_fh[j][i] = (int16_t)m; if (m > lk_lt_fhmax) lk_lt_fhmax = m;
    }
    for (o = 1; o < 1024 && lk_lt_nc < 1024; o++) if (lk_lt_ocl[o] == 1) {   /* the card of a small object: through its centre, its drawn picture up to the top */
      int h = lk_lt_sgnd[o], wx = 8 * (bb[o][0] + bb[o][2]) + 8, wy = 8 * (bb[o][1] + bb[o][3]) + 8, U = wx - wy + 1184, V0 = (wx + wy) / 2 - h, du, v, best = 0;
      int hw = 16 + 8 * ((bb[o][2] - bb[o][0] > bb[o][3] - bb[o][1] ? bb[o][2] - bb[o][0] : bb[o][3] - bb[o][1]));
      { int d, foot = 0; for (d = 1; d <= 24; d++) { int pal, pr; if (lk_o_fetch(lk_o_pa, U, V0 + d, &pal, &pr, 0) || lk_o_fetch(lk_o_pa, U - 2, V0 + d, &pal, &pr, 0) || lk_o_fetch(lk_o_pa, U + 2, V0 + d, &pal, &pr, 0)) foot = d; }
        wx += foot; wy += foot; V0 += foot; }   /* the drawn foot (trunk) is often below the cell centre (pines: at the front corner): the card stands there, so the shadow starts at the trunk (user) */
      for (du = -12; du <= 12; du += 4) { int last = V0 + 1, seen = 0;
        for (v = V0; v >= V0 - 176 && v >= 0; v--) { int pal, pr; if (lk_o_fetch(lk_o_pa, U + du, v, &pal, &pr, 0)) { last = v; seen = 1; } else if (v < last - (seen ? 6 : 64)) break; }
        if (seen && V0 - last > best) best = V0 - last; }
      if (best > 8) { lk_lt_card *C = &lk_lt_c[lk_lt_nc++]; C->x = (float)wx; C->y = (float)wy; C->h = (int16_t)h; C->hh = (int16_t)best; C->U = (int16_t)U; C->V0 = (int16_t)V0; C->w = (int16_t)hw; C->obj = (int16_t)o;
        if (h + best > lk_lt_fhmax) lk_lt_fhmax = h + best; }
    }
  }
  lk_lt_npx = 0; memset(lk_lt_fp, 0, sizeof lk_lt_fp);
  {   /* LIGHT PROXIES step 1 (user 2026-11-03: 'dann haben wir es an Objekten und muessen nicht mehr raten'): a clean shape per building part / small object,
       proposed from the measured field / card, then the field is redrawn from the shapes only (no holes, towers or gaps of the guessed hull) */
    static int16_t pb[2048][4]; static int32_t pcnt[2048]; int pt, j, i, c, k;
    for (pt = 0; pt < 2048; pt++) { pb[pt][0] = pb[pt][1] = 9999; pb[pt][2] = pb[pt][3] = -1; pcnt[pt] = 0; }
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int q = lk_lt_part[y][x], nb = 0;   /* a cell sticking out of its part alone (<= 1 neighbour of the part: steps, bumps of the collision) carries no house (dark stripe in front of the church) */
      if (q > 0) nb = (x > 0 && lk_lt_part[y][x - 1] == q) + (x < 73 && lk_lt_part[y][x + 1] == q) + (y > 0 && lk_lt_part[y - 1][x] == q) + (y < 73 && lk_lt_part[y + 1][x] == q);
      lk_lt_pkeep[y][x] = (uint8)(q > 0 && nb >= 2); }
    for (pt = 0; pt < 2048; pt++) { pb[pt][0] = pb[pt][1] = 9999; pb[pt][2] = pb[pt][3] = -1; }
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int q = lk_lt_part[y][x]; if (q <= 0 || q >= 2048 || !lk_lt_pkeep[y][x]) continue;   /* the hip's box: the kept cells */
      if (x < pb[q][0]) pb[q][0] = (int16_t)x; if (y < pb[q][1]) pb[q][1] = (int16_t)y; if (x > pb[q][2]) pb[q][2] = (int16_t)x; if (y > pb[q][3]) pb[q][3] = (int16_t)y; }
    for (pt = 0; pt < 2048; pt++) { lk_lt_pb2[pt][0] = pb[pt][0]; lk_lt_pb2[pt][1] = pb[pt][1]; lk_lt_pb2[pt][2] = pb[pt][2]; lk_lt_pb2[pt][3] = pb[pt][3]; pb[pt][0] = pb[pt][1] = 9999; pb[pt][2] = pb[pt][3] = -1; }
    for (j = 0; j < LK_LT_FN; j++) for (i = 0; i < LK_LT_FN; i++) {   /* per part: the sub columns that stand clearly above the part's box top */
      int o = lk_lt_fo[j][i], q = lk_lt_part[j >> 2][i >> 2]; if (!o || o >= 1024 || lk_lt_ocl[o] != 2 || q <= 0 || q >= 2048) continue;
      if (lk_lt_fh[j][i] < lk_lt_gh[j >> 2][i >> 2] + 8) continue;
      if (i < pb[q][0]) pb[q][0] = (int16_t)i; if (j < pb[q][1]) pb[q][1] = (int16_t)j; if (i > pb[q][2]) pb[q][2] = (int16_t)i; if (j > pb[q][3]) pb[q][3] = (int16_t)j; pcnt[q]++; }
    for (pt = 1; pt < 2048 && lk_lt_npx < 255; pt++) { int o = 0, mx = -32768, z0 = 0, nb = 0; static int16_t ev[1024]; lk_lt_proxy *P;
      if (pcnt[pt] < 16) continue;
      for (j = pb[pt][1]; j <= pb[pt][3]; j++) for (i = pb[pt][0]; i <= pb[pt][2]; i++) if (lk_lt_part[j >> 2][i >> 2] == pt && lk_lt_fh[j][i] >= lk_lt_gh[j >> 2][i >> 2] + 8) {
        int f = lk_lt_fh[j][i]; o = lk_lt_fo[j][i]; z0 = lk_lt_gh[j >> 2][i >> 2]; if (f > mx) mx = f;
        if ((i == pb[pt][0] || i == pb[pt][2] || j == pb[pt][1] || j == pb[pt][3]) && nb < 1024) ev[nb++] = (int16_t)f; }
      if (!o || nb == 0 || pb[pt][2] - pb[pt][0] < 5 || pb[pt][3] - pb[pt][1] < 5) continue;   /* strips < 24 units (eave rings, borders behind a tall core) are no building of their own */
      for (k = 1; k < nb; k++) { int16_t t = ev[k]; c = k - 1; while (c >= 0 && ev[c] > t) { ev[c + 1] = ev[c]; c--; } ev[c + 1] = t; }   /* eave = median height along the border */
      P = &lk_lt_px[lk_lt_npx++]; P->type = 1; P->obj = (int16_t)o; P->part = (int16_t)pt; if (lk_lt_pb2[pt][2] < 0) { lk_lt_npx--; continue; }
      P->x0 = (int16_t)(16 * lk_lt_pb2[pt][0]); P->y0 = (int16_t)(16 * lk_lt_pb2[pt][1]); P->x1 = (int16_t)(16 * lk_lt_pb2[pt][2] + 16); P->y1 = (int16_t)(16 * lk_lt_pb2[pt][3] + 16);   /* the part's whole footprint: the drawn walls stand on its edge */
      P->z0 = (int16_t)z0; P->ridge = (int16_t)mx; P->eave = ev[nb / 2]; if (P->eave > P->ridge) P->eave = P->ridge;
      if (lk_lt_dbg == 5) printf("proxy: room %%d #%%d hip x %%d..%%d y %%d..%%d z0 %%d eave %%d ridge %%d (object %%d part %%d)\n", lk_o_room, lk_lt_npx - 1, P->x0, P->x1, P->y0, P->y1, P->z0, P->eave, P->ridge, o, pt); }
    for (c = 0, j = 0; j < lk_lt_nc; j++) { lk_lt_card *C = &lk_lt_c[j];   /* small objects: a LATHE solid from the sprite (user: 'der Schatten soll wie das Sprite aussehen'), drawn foot = axis */
      if (C->obj > 0 && C->obj < 1024 && lk_lt_ocl[C->obj] == 1) {
        int H = C->hh, kk, bad = 0, any = 0; lk_lt_proxy *P; uint8 *R;
        { int cap = 48 + 24 * (lk_lt_bb[C->obj][2] - lk_lt_bb[C->obj][0] > lk_lt_bb[C->obj][3] - lk_lt_bb[C->obj][1] ? lk_lt_bb[C->obj][2] - lk_lt_bb[C->obj][0] + 1 : lk_lt_bb[C->obj][3] - lk_lt_bb[C->obj][1] + 1); if (H > cap) H = cap; if (H > 95) H = 95; }   /* a pine at a house: the drawn run goes on into the wall */
        if (H < 32 || lk_lt_npx >= 255 || (lk_lt_bb[C->obj][2] - lk_lt_bb[C->obj][0] != lk_lt_bb[C->obj][3] - lk_lt_bb[C->obj][1] && H < 48)) {   /* low, or a low row (a tulip row of 1 x 3 cells became a round blob) */ if (lk_lt_dbg == 5) printf("proxy: room %%d object %%d flat (drawn %%d high)\n", lk_o_room, C->obj, C->hh); continue; }   /* tulips, low bushes: no shape, they take the shadows */
        { const int16_t *Bb = lk_lt_bb[C->obj]; int bx, by, hc = 32767, ok2 = Bb[2] >= Bb[0] && Bb[3] >= Bb[1] && Bb[2] - Bb[0] >= 1 && Bb[3] - Bb[1] >= 1, rel;   /* 2026-11-07 SOLID BLOCK (user rec_20261107_2031,
             room 488: 'das sind Bueschchen auf die man springen kann, Hoehe nur 16'): a wide small object whose drawn height is explained by its own collision block (height above the ground +
             the projected depth of its top, 8 px per cell of x + y extent) is that block (a jumpable bush platform), not a tree: the lathe took the drawn rows as height (48 instead of 16)
             and the drawn foot (the FRONT corner) as its axis (one cell too far forward) = a long shadow in front of the bushes.  Now a low dome over the collision block, its height, its width (only blocks up to 32 high: rooms 537 / 539 have 160 high objects whose drawn profile is better) */
          if (ok2) for (by = Bb[1]; by <= Bb[3]; by++) for (bx = Bb[0]; bx <= Bb[2]; bx++) { if (bx < 0 || by < 0 || bx >= 74 || by >= 74 || lk_lt_gh[by][bx] == -32768 || lk_lt_obj[by][bx] != C->obj) { ok2 = 0; break; } if (lk_lt_gh[by][bx] < hc) hc = lk_lt_gh[by][bx]; }
          rel = ok2 ? hc - C->h : 0;
          if (ok2 && rel >= 8 && rel <= 32 && C->hh <= rel + 8 * ((Bb[2] - Bb[0]) + (Bb[3] - Bb[1]) + 2) + 8) { int rb = 8 * ((Bb[2] - Bb[0] < Bb[3] - Bb[1] ? Bb[2] - Bb[0] : Bb[3] - Bb[1]) + 1);
            P = &lk_lt_px[lk_lt_npx]; R = lk_lt_prof[lk_lt_npx]; lk_lt_npx++;
            P->type = 3; P->part = 0; P->obj = C->obj; P->x0 = (int16_t)(8 * (Bb[0] + Bb[2] + 1)); P->y0 = (int16_t)(8 * (Bb[1] + Bb[3] + 1)); P->z0 = C->h; P->eave = C->h; P->ridge = (int16_t)(C->h + rel); P->y1 = 0; P->x1 = (int16_t)rb;
            for (kk = 0; kk < 96; kk++) { float f = (float)kk / (float)rel; R[kk] = (uint8)(kk < rel ? (float)rb * sqrtf(1.0f - f * f * 0.75f) + 0.5f : 0.0f); }
            if (lk_lt_dbg == 5) printf("proxy: room %%d #%%d solid block dome at %%d,%%d z %%d..%%d r %%d (object %%d, drawn %%d high = its collision block)\n", lk_o_room, lk_lt_npx - 1, P->x0, P->y0, P->z0, P->ridge, rb, P->obj, C->hh);
            continue; } }
        P = &lk_lt_px[lk_lt_npx]; R = lk_lt_prof[lk_lt_npx]; lk_lt_npx++;
        P->type = 3; P->part = 0; P->obj = C->obj; P->x0 = (int16_t)C->x; P->y0 = (int16_t)C->y; P->z0 = C->h; P->eave = C->h; P->ridge = (int16_t)(C->h + H); P->y1 = 0;
        for (kk = 0; kk < 96; kk++) { int l = 0, r = 0, pal, pr, g;
          R[kk] = 0; if (kk >= H) continue;
          if (!lk_o_fetch(lk_o_pa, C->U, C->V0 - kk, &pal, &pr, 0) && !lk_o_fetch(lk_o_pa, C->U - 1, C->V0 - kk, &pal, &pr, 0) && !lk_o_fetch(lk_o_pa, C->U + 1, C->V0 - kk, &pal, &pr, 0)) continue;
          for (g = 0, l = 1; l <= 28; l++) { if (lk_o_fetch(lk_o_pa, C->U - l, C->V0 - kk, &pal, &pr, 0)) g = 0; else if (++g > 1) break; } l -= g;
          for (g = 0, r = 1; r <= 28; r++) { if (lk_o_fetch(lk_o_pa, C->U + r, C->V0 - kk, &pal, &pr, 0)) g = 0; else if (++g > 1) break; } r -= g;
          if (l >= 27 || r >= 27) { bad++; R[kk] = 255; continue; }   /* the run went on into a wall behind */
          R[kk] = (uint8)((float)(l + r) * 0.5f / 1.4142f + 0.5f); any++; }
        if (!(getenv("LANDSTALKER_LT_LATHEFIX") && atoi(getenv("LANDSTALKER_LT_LATHEFIX")) == 0)) { int g = 0, top2 = -1, k3, run = 0, seen = 0;   /* test aid LANDSTALKER_LT_LATHEFIX=0 = the old lathe rows */
          for (k3 = 0; k3 < H; k3++) if (R[k3] > 0 && R[k3] != 255) top2 = k3;
          if (top2 >= 0 && top2 + 1 < H) { for (k3 = top2 + 1; k3 < H; k3++) { if (R[k3] == 255) bad--; R[k3] = 0; } H = top2 + 1; if (bad < 0) bad = 0; }   /* 'into a wall' rows ABOVE the top: background, not a solid cylinder */
          for (k3 = 0; k3 < H; ) { int e = k3; if (R[k3] != 255) { k3++; continue; } while (e < H && R[e] == 255) e++;   /* 'into a wall' stretches inside: <= 6 rows = the row below (a pine at a house), longer = empty (cliff / forest background behind a crown, room 483) */
            { int k4; for (k4 = k3; k4 < e; k4++) R[k4] = (uint8)(e - k3 <= 6 && k3 > 0 ? R[k3 - 1] : 0); } bad -= e - k3; k3 = e; }
          if (bad < 0) bad = 0;
          for (k3 = 0; k3 < H; k3++) { int good = R[k3] > 0 && R[k3] != 255; if (good) { if (seen && run >= 8) g = k3; seen = 1; run = 0; } else run++; }   /* the start of the part above the last gap of >= 8 empty rows */
          if (g == 0) while (g < H && (R[g] == 255 || R[g] == 0)) g++;   /* 2026-11-07 RE-ANCHOR (user: room 483 x 27.0D y 47.0E 'konisch langer Schatten' before 16 h): trees on a cliff top whose drawn run went
             on down the cliff face (rows 'hidden by a wall' at the BOTTOM) got their foot on the path in front = a 95 high column there.  When the lowest >= 8 rows are wall OR an empty gap of >= 8 rows separates a small
             thing at the foot from the crown (483 object 11: 8 rows, 41 empty, crown, 31 'wall' rows above = a 95 high column): follow the view ray of
             the first real row (of the upper part) through the game heights; the tree stands where it meets them (the cliff top), with the height of its real rows only */
          if (g >= 8 && H - g >= 12) { int D = C->U - 1184, V = C->V0 - g, zz, hit = 0; float hx = 0.0f, hy = 0.0f; int hz = 0;
            for (zz = lk_lt_zmax + 16; zz >= C->h - 16 && !hit; zz--) { float fx = (float)(2 * V + 2 * zz + D) * 0.5f, fy = (float)(2 * V + 2 * zz - D) * 0.5f; int cx = (int)floorf(fx / 16.0f), cy = (int)floorf(fy / 16.0f), tp;
              if (cx < 0 || cy < 0 || cx >= 74 || cy >= 74) continue; tp = lk_lt_gh[cy][cx]; if (tp == -32768) continue;
              if (lk_lt_obj[cy][cx] == C->obj && lk_lt_lathe2()) continue;   /* 2026-11-08 (user, room 638: 'Schatten losgeloest von den Baeumen'): never the tree's OWN collision box (the pines before the river bank stood on it, 48 up) */
              if (zz <= tp) { hit = 1; hx = fx; hy = fy; hz = tp; } }
            if (hit && lk_lt_doorvoid()) { int hcx = (int)floorf(hx / 16.0f), hcy = (int)floorf(hy / 16.0f);   /* LK_LTTREEHOUSE v1 (user 2026-11-15, Mercator 632: the pine at the house cast no shadow): the view ray met a BUILDING (a hip part), not a cliff top: */
              int hob = (hcx >= 0 && hcy >= 0 && hcx < 74 && hcy < 74) ? lk_lt_obj[hcy][hcx] : 0;
              if (lk_lt_dbg == 5) printf("proxy: room %%d #%%d re-anchor hit cell %%d,%%d object %%d class %%d z %%d (foot z %%d)\n", lk_o_room, lk_lt_npx - 1, hcx, hcy, hob, hob > 0 && hob < 1024 ? lk_lt_ocl[hob] : -1, hz, C->h);
              int nearhip = 0; { int q3; for (q3 = 0; q3 < lk_lt_npx - 1 && !nearhip; q3++) { const lk_lt_proxy *Q3 = &lk_lt_px[q3]; if (Q3->type == 1 && 16 * hcx >= Q3->x0 - 16 && 16 * hcx < Q3->x1 + 16 && 16 * hcy >= Q3->y0 - 16 && 16 * hcy < Q3->y1 + 16 && hz <= Q3->ridge) nearhip = 1; } }   /* a wall cell at the edge of a detected house (room 632 cell 14,41: object 0 beside hip #4) */
              if (((hob > 0 && hob < 1024 && hob != C->obj) || nearhip) && hz > C->h + 16) {   /* the ray met another OBJECT (a house wall, a neighbour pine's collision block) and the tree would go UP onto it: not the cliff-top case (terrain = object 0); roof things drawn on a building (no rise) keep the old rule */ int k2; for (k2 = 0; k2 < g && k2 < 96; k2++) R[k2] = 2; hit = 0;   /* the tree stays on its own foot; its rows hidden by the wall behind become a trunk (radius 2) */
                if (lk_lt_dbg == 5) printf("proxy: room %%d #%%d lathe NOT re-anchored onto the building at %%d,%%d (a pine before a house): %%d trunk rows\n", lk_o_room, lk_lt_npx - 1, hcx, hcy, g); } }
            if (hit && (hz > C->h + 4 || lk_lt_lathe2())) { int k2;   /* 2026-11-08 (room 638): also onto the GROUND: a pine drawn further back in its cell starts 9 rows above the card foot (empty rows, no wall); it stands where its view ray meets the ground (was: cut = no tree) */
              for (k2 = 0; k2 < 96; k2++) R[k2] = (uint8)(k2 + g < 96 && k2 < H - g ? R[k2 + g] : 0);
              if (lk_lt_dbg == 5) printf("proxy: room %%d #%%d lathe re-anchored: %%d wall rows at the bottom, foot (%%d,%%d) z %%d -> (%%.0f,%%.0f) z %%d\n", lk_o_room, lk_lt_npx - 1, g, P->x0, P->y0, P->z0, hx, hy, hz);
              P->x0 = (int16_t)hx; P->y0 = (int16_t)hy; P->z0 = (int16_t)hz; P->eave = (int16_t)hz; P->ridge = (int16_t)(hz + H - g); bad -= g; if (bad < 0) bad = 0; H -= g; }
            else { int k2; for (k2 = g; k2 < 96; k2++) R[k2] = 0; H = g; P->ridge = (int16_t)(P->z0 + H); if (lk_lt_dbg == 5) printf("proxy: room %%d #%%d lathe cut at row %%d (the part above a gap could not be placed)\n", lk_o_room, lk_lt_npx - 1, g); } }
          else if (g > 0 && g < H && seen) { int k2, gap = 0; for (k2 = 0; k2 < g; k2++) if (R[k2] > 0) gap = 1; if (gap) { for (k2 = g; k2 < 96; k2++) R[k2] = 0; H = g; P->ridge = (int16_t)(P->z0 + H); if (lk_lt_dbg == 5) printf("proxy: room %%d #%%d lathe cut at row %%d (small part above a gap)\n", lk_o_room, lk_lt_npx - 1, g); } } }
        if (!(getenv("LANDSTALKER_LT_LATHEFIX") && atoi(getenv("LANDSTALKER_LT_LATHEFIX")) == 0)) { while (H > 1 && R[H - 1] == 0) H--; P->ridge = (int16_t)(P->z0 + H); }   /* empty rows at the top */
        P->y1 = (int16_t)bad; P->x1 = 0; for (kk = 0; kk < H; kk++) if (R[kk] != 255 && R[kk] > P->x1) P->x1 = R[kk];
        if (lk_lt_dbg == 5 && getenv("LANDSTALKER_LT_PROFDBG")) { printf("profile: room %%d #%%d (object %%d) rows 0..%%d:", lk_o_room, lk_lt_npx - 1, C->obj, H - 1); for (kk = 0; kk < H; kk++) printf(" %%d", R[kk] == 255 ? -1 : R[kk]); printf("\n"); }   /* test aid: the lathe radius per row (-1 = into a wall) */
        if (!any) { P->type = 2; P->x1 = (int16_t)((float)C->w * 0.7072f); }
        if (lk_lt_dbg == 5) printf("proxy: room %%d #%%d lathe at %%d,%%d z %%d..%%d max r %%d, %%d rows hidden by a wall (object %%d)\n", lk_o_room, lk_lt_npx - 1, P->x0, P->y0, P->z0, P->ridge, P->x1, bad, P->obj);
        continue; }
      }
    for (k = 0; k < lk_lt_npx; k++) { lk_lt_proxy *P = &lk_lt_px[k]; int best = -1, kk, bd = 9999, q;   /* rows hidden by a wall: the profile of the most alike free standing tree of the room, else the row below */
      if (P->type != 3 || !P->y1) continue;
      for (q = 0; q < lk_lt_npx; q++) if (q != k && lk_lt_px[q].type == 3 && !lk_lt_px[q].y1) { int dd = abs((lk_lt_px[q].ridge - lk_lt_px[q].z0) - (P->ridge - P->z0)); if (dd < bd) { bd = dd; best = q; } }
      if (best >= 0) { memcpy(lk_lt_prof[k], lk_lt_prof[best], 96); P->ridge = (int16_t)(P->z0 + (lk_lt_px[best].ridge - lk_lt_px[best].z0)); }   /* the same tree drawn free elsewhere in the room: take its whole shape (a pine at a house wall) */
      else for (kk = 0; kk < 96; kk++) if (lk_lt_prof[k][kk] == 255) lk_lt_prof[k][kk] = kk ? lk_lt_prof[k][kk - 1] : 0;
      P->x1 = 0; for (kk = 0; kk < 96; kk++) if (lk_lt_prof[k][kk] > P->x1) P->x1 = lk_lt_prof[k][kk]; }
    lk_lt_nc = 0; (void)c;   /* the cards were only the measurement of the small objects */
    memset(lk_lt_tk, 0, sizeof lk_lt_tk); memset(lk_lt_to, 0, sizeof lk_lt_to);
    { static uint8 lut[1024], cls[74][74]; static int8_t bh[74][74]; static uint8 bx2[74][74], by2[74][74]; int ts = OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F, q, n = 0, nb = 0, np = 0, nf = 0;
      /* OBJECT CATALOGUE (data/object_blocks.json, user 2026-11-04: 'generell etwas fuer wiederkehrende Objekte'): the layer A block that draws the TOP of cell (x, y) at height h
         is block (x - h, y - h) (of all cells on that view diagonal the highest one is seen); a block of the catalogue makes the cell a recurring object (bush, pine) */
      memset(lut, 0, sizeof lut); memset(cls, 0, sizeof cls); memset(bh, -1, sizeof bh);
      for (q = 0; lk_lt_cat[q][0] >= 0; q++) if (lk_lt_cat[q][0] == ts) lut[lk_lt_cat[q][1] & 1023] = (uint8)lk_lt_cat[q][2];
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int w = UW(0xFFD192 + 148 * y + 2 * x), h, bx, by; lk_lt_walk[y][x] = (uint8)(w != 0x4000 && !((w >> 8) & 0x60)); if (w == 0x4000 || !w) continue;
        h = (w >> 8) & 15; bx = x - h; by = y - h; if (bx < 0 || by < 0) continue;
        if (h > bh[by][bx]) { bh[by][bx] = (int8_t)h; bx2[by][bx] = (uint8)x; by2[by][bx] = (uint8)y; } }
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) if (bh[y][x] >= 0) { int c = lut[UW(0xFF7C02 + 148 * y + 2 * x) & 1023], cx = bx2[y][x], cy = by2[y][x], ob = lk_lt_obj[cy][cx];
        if (c && !(ob > 0 && ob < 1024 && lk_lt_ocl[ob] == 1) && lk_lt_gh[cy][cx] != -32768) cls[cy][cx] = (uint8)c; }   /* a SMALL free standing object keeps its sprite lathe */
      { static uint8 inq[74][74]; memset(inq, 0, sizeof inq);   /* inq: cell already in a component (each cell is looked at once) */
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) if (cls[y][x] && !inq[y][x]) {   /* components of equal class: base = most common game height on their ring (ties: the lower) */
        static uint8 st[74 * 74][2]; int sp = 0, m, vals[64], cnt[64], nv = 0, i, best = 0, base = 0, c = cls[y][x], ncell = 0;
        st[sp][0] = (uint8)x; st[sp][1] = (uint8)y; sp++; inq[y][x] = 1;
        for (m = 0; m < sp; m++) { int cx = st[m][0], cy = st[m][1], d; static const int dd[4][2] = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} }; ncell++;
          for (d = 0; d < 4; d++) { int nx = cx + dd[d][0], ny = cy + dd[d][1], g; if (nx < 0 || ny < 0 || nx >= 74 || ny >= 74 || inq[ny][nx]) continue;
            if (cls[ny][nx] == c) { inq[ny][nx] = 1; st[sp][0] = (uint8)nx; st[sp][1] = (uint8)ny; sp++; continue; }
            if (cls[ny][nx] || (g = lk_lt_gh[ny][nx]) == -32768) continue;
            for (i = 0; i < nv && vals[i] != g; i++) ; if (i == nv) { if (nv == 64) continue; vals[nv] = g; cnt[nv++] = 0; } cnt[i]++; } }
        for (i = 0; i < nv; i++) if (cnt[i] > best || (cnt[i] == best && vals[i] < base)) { best = cnt[i]; base = vals[i]; }
        if (!nv) base = lk_lt_gh[y][x] - 16;
        for (m = 0; m < sp; m++) { int cx = st[m][0], cy = st[m][1], g = lk_lt_gh[cy][cx], kind = lk_lt_catc[c][0], top = kind == 1 ? (g > base + 16 ? g : base + 16) : (g > base + lk_lt_catc[c][2] ? g : base + lk_lt_catc[c][2]);
          { int k2, dup = 0; for (k2 = 0; k2 < lk_lt_npx && !dup; k2++) { const lk_lt_proxy *L2 = &lk_lt_px[k2]; float ddx = 16.0f * cx + 8.0f - (float)L2->x0, ddy = 16.0f * cy + 8.0f - (float)L2->y0; if (L2->type == 3 && ddx * ddx + ddy * ddy < 48.0f * 48.0f) dup = 1; }
            if (dup && kind != 3) { if (lk_lt_dbg == 5) printf("catalogue: room %%d cell %%d,%%d skipped: a lathe tree stands there\n", lk_o_room, cx, cy); continue; } }   /* v8 (user 2026-11-06: 'der Baum wirft 3 Schatten'): the crown blocks of a free standing tree that already has its sprite lathe map to the cells behind it = 3 more pine cones */
          if (kind == 1 && g < base + 8) continue;
          if (kind == 2 && (lk_lt_walk[cy][cx] || (UW(0xFFD192 + 148 * cy + 2 * cx) != 0x4000 && !((UW(0xFFD192 + 148 * cy + 2 * cx) >> 8) & 0x40))) && g <= base && lk_lt_pinewalk()) {   /* LK_PINEEXIT v1 (user 2026-11-18, room 431: 'komischer Schatten direkt am Eingang'): exit cells are blocked for NPCs only ($20) = walkable for Nigel: a pine there is the tip of one in front too */ if (lk_lt_dbg == 5) printf("catalogue: room %%d cell %%d,%%d skipped: a pine on walkable ground = the tip of a pine in front\n", lk_o_room, cx, cy); continue; }   /* 2026-11-07 (user, room 488:
             'spitzer Schatten rechts nahe des Ausgangs'): the upper blocks of a drawn pine also 'draw the top' of the walkable path cells behind it = phantom pines with cone shadows on the path
             (488 cells 58,23 / 58,24 / 47,45 / 45,46); real pines stand on BLOCKED cells (FORMATS 'Bush blocks'); test aid LANDSTALKER_LT_PINEWALK=0 */   /* kind 3 FLAT (flower beds): no shape, and no automatic shape over it either */   /* a bush only on a RAISED cell: the side faces / back edge of a bush block also draw the top of lower cells in front / behind */
          lk_lt_tk[cy][cx] = (uint8)kind; lk_lt_tr[cy][cx] = (uint8)lk_lt_catc[c][1]; lk_lt_tb[cy][cx] = (int16_t)base; lk_lt_tt[cy][cx] = (int16_t)top; lk_lt_to[cy][cx] = 1031; if (kind == 1) nb++; else if (kind == 2) np++; else nf++; if (lk_lt_dbg == 5) printf("catalogue: room %%d cell %%d,%%d kind %%d base %%d top %%d r %%d\n", lk_o_room, cx, cy, kind, base, top, lk_lt_catc[c][1]); }
        n++; } }
      if (nb + np + nf && lk_lt_npx < 255) { int m, kept = 0; lk_lt_proxy *P;
        for (m = 0; m < lk_lt_npx; m++) { const lk_lt_proxy *Q = &lk_lt_px[m]; int tot = 0, hit = 0, cx, cy;   /* automatic hips mostly over catalogue cells go */
          if (Q->type == 1 && Q->part) for (cy = Q->y0 >> 4; cy < (Q->y1 + 15) >> 4 && cy < 74; cy++) for (cx = Q->x0 >> 4; cx < (Q->x1 + 15) >> 4 && cx < 74; cx++) if (cx >= 0 && cy >= 0 && lk_lt_part[cy][cx] == Q->part) { tot++; if (lk_lt_to[cy][cx]) hit++;
            if (lk_lt_tk[cy][cx] == 2 && Q->ridge > lk_lt_tt[cy][cx]) lk_lt_tt[cy][cx] = Q->ridge; }   /* pines: the catalogue gives the shape, the automatic proposal measured the drawn height (big pines of room 637: tips ~109) */
          if (tot && 2 * hit >= tot) { if (lk_lt_dbg == 5) printf("catalogue: room %%d drops hip #%%d (%%d of %%d cells are recurring objects)\n", lk_o_room, m, hit, tot); continue; }
          if (kept != m) { lk_lt_px[kept] = lk_lt_px[m]; memcpy(lk_lt_prof[kept], lk_lt_prof[m], 96); } kept++; }
        lk_lt_npx = kept;
        P = &lk_lt_px[lk_lt_npx++]; P->type = 5; P->part = 0; P->obj = 1031; lk_lt_ocl[1031] = 2; P->x0 = P->y0 = 0; P->x1 = P->y1 = 73; P->z0 = P->eave = P->ridge = 0; }
      if (lk_lt_dbg == 5) printf("catalogue: room %%d tileset %%d: %%d bush cells, %%d pine cells, %%d flat cells, %%d groups\n", lk_o_room, ts, nb, np, nf, n); }
    if (lk_lt_plantopt()) { int q0 = -1, q1 = -1, k, m, kept = 0;   /* LK_LTPLANT v1: automatic hips mostly over DRAWN PLANTS go too (user 2026-11-20 'b': the leftover list showed hips over bush rows / pine groups whose
         plants already have their models; the catalogue rule above only counts its own block cells) */
      for (k = 0; lk_lt_plant[k][0] >= 0; k++) if (lk_lt_plant[k][0] == lk_o_room) { if (q0 < 0) q0 = k; q1 = k + 1; }
      if (q0 >= 0) { for (m = 0; m < lk_lt_npx; m++) { const lk_lt_proxy *Q = &lk_lt_px[m]; int tot = 0, hit = 0, cx, cy;
          if (Q->type == 1 && Q->part) for (cy = Q->y0 >> 4; cy < (Q->y1 + 15) >> 4 && cy < 74; cy++) for (cx = Q->x0 >> 4; cx < (Q->x1 + 15) >> 4 && cx < 74; cx++) if (cx >= 0 && cy >= 0 && lk_lt_part[cy][cx] == Q->part) {
            float X = 16.0f * cx + 8.0f, Y = 16.0f * cy + 8.0f; tot++;
            for (k = q0; k < q1; k++) { float dx = lk_lt_plant[k][2] * 0.25f - X, dy = lk_lt_plant[k][3] * 0.25f - Y, rr = lk_lt_pmr[lk_lt_plant[k][1]] * 0.9f; if (rr < 14.0f) rr = 14.0f; if (dx * dx + dy * dy < rr * rr) { hit++; break; } } }   /* within the plant's footprint (the big tree: ~40) */
          if (tot && 2 * hit >= tot) { if (lk_lt_dbg == 5) printf("plants: room %%d drops hip #%%d (%%d of %%d cells hold drawn plants)\n", lk_o_room, m, hit, tot); continue; }
          if (kept != m) { lk_lt_px[kept] = lk_lt_px[m]; memcpy(lk_lt_prof[kept], lk_lt_prof[m], 96); } kept++; }
        lk_lt_npx = kept; } }
    { extern int lk_or_room_on(int room); static int oa = -1; if (oa < 0) { const char *e = getenv("LANDSTALKER_LT_OWNAUTO"); oa = e && *e == '1'; }   /* test aid: =1 = own rooms keep the automatic shapes (comparison pictures) */
      if (!oa && lk_or_room_on(lk_o_room) && lk_lt_npx) { if (lk_lt_dbg == 5) printf("own room %%d: %%d automatic light shapes dropped\n", lk_o_room, lk_lt_npx); lk_lt_npx = 0; } }   /* LK_LTOWNBOX v2 (2026-12-19, user: 'no object guessing in own rooms - a placed tree IS a tree'): an own room's light shapes come ONLY from its catalogue (meshes / plants / forests / flat + ground, the corrections below): the automatic hips, lathes and tileset forests proposed from the picture are dropped */
    { int q; memset(lk_lt_flat, 0, sizeof lk_lt_flat);   /* CORRECTIONS (data/light_proxies.json, LIGHT_PROXY_PLAN step 2) */
      for (q = 0; lk_lt_corr[q].room >= 0; q++) { const int16_t *a = lk_lt_corr[q].a; int op = lk_lt_corr[q].op;
        if (lk_lt_corr[q].room != lk_o_room) continue;
        if (op == 1) for (y = a[1]; y <= a[3]; y++) for (x = a[0]; x <= a[2]; x++) if (x >= 0 && y >= 0 && x < 74 && y < 74) lk_lt_flat[y][x] = 1;
        if (op == 1 || op == 3 || op == 5 || op == 6 || op == 7) { int m, kept = 0; for (m = 0; m < lk_lt_npx; m++) { const lk_lt_proxy *P = &lk_lt_px[m]; int cx = (P->type == 1 ? (P->x0 + P->x1) / 2 : P->x0) >> 4, cy = (P->type == 1 ? (P->y0 + P->y1) / 2 : P->y0) >> 4;
            if (P->type != 5 && cx >= a[0] && cx <= a[2] && cy >= a[1] && cy <= a[3]) { if (lk_lt_dbg == 5) printf("correction: room %%d drops proxy #%%d\n", lk_o_room, m); continue; }
            if (kept != m) { lk_lt_px[kept] = lk_lt_px[m]; memcpy(lk_lt_prof[kept], lk_lt_prof[m], 96); } kept++; }
          lk_lt_npx = kept; }
        if (op == 4 && lk_lt_npx < 255) { lk_lt_proxy *P = &lk_lt_px[lk_lt_npx++]; int id = 1000 + (q %% 24);
          P->type = 1; P->part = 0; P->obj = (int16_t)id; lk_lt_ocl[id] = 2; P->x0 = (int16_t)(16 * a[0]); P->y0 = (int16_t)(16 * a[1]); P->x1 = (int16_t)(16 * a[2] + 16); P->y1 = (int16_t)(16 * a[3] + 16); P->z0 = a[4]; P->eave = a[5]; P->ridge = a[6];
          if (lk_lt_dbg == 5) printf("correction: room %%d adds hip #%%d\n", lk_o_room, lk_lt_npx - 1); }
        if (op == 5 && lk_lt_npx < 255) { lk_lt_proxy *P = &lk_lt_px[lk_lt_npx++]; int id = 1000 + (q %% 24);   /* a Blender shape (data/proxies/*.obj, stamped at build time) */
          P->type = 4; P->part = a[4]; P->obj = (int16_t)id; lk_lt_ocl[id] = 2; P->x0 = (int16_t)(16 * a[0]); P->y0 = (int16_t)(16 * a[1]); P->x1 = (int16_t)(16 * a[2] + 16); P->y1 = (int16_t)(16 * a[3] + 16); P->z0 = 0; P->eave = a[5]; P->ridge = 0;   /* v9: eave = the "air" flag */
          if (lk_lt_dbg == 5) printf("correction: room %%d adds mesh %%d as #%%d\n", lk_o_room, a[4], lk_lt_npx - 1); }
        if ((op == 6 || op == 7) && lk_lt_npx < 255) { lk_lt_proxy *P = &lk_lt_px[lk_lt_npx++]; int id = 1000 + (q %% 24), base = a[6];   /* FORESTS (user 2026-11-04: 'der Schatten soll nach dem Baum oder Busch aussehen und nicht wie ein Block'):
            one round bush (bushes; the one step forest blocks are BUSH sprites, user) or cone (pines) per raised cell, on a regular grid like the painting; the game's raised block itself casts nothing */
          if (base == -999) { int vals[64], cnt[64], nv = 0, i, best = 0; base = 0;   /* automatic base: the most common game height on the ring of cells around the rectangle */
            for (y = a[1] - 1; y <= a[3] + 1; y++) for (x = a[0] - 1; x <= a[2] + 1; x++) { int g;
              if (x >= a[0] && x <= a[2] && y >= a[1] && y <= a[3]) continue;
              if (x < 0 || y < 0 || x >= 74 || y >= 74 || (g = lk_lt_gh[y][x]) == -32768) continue;
              for (i = 0; i < nv && vals[i] != g; i++) ; if (i == nv) { if (nv == 64) continue; vals[nv] = g; cnt[nv++] = 0; } cnt[i]++; }
            for (x = 0; x < nv; x++) if (cnt[x] > best || (cnt[x] == best && vals[x] < base)) { best = cnt[x]; base = vals[x]; } }   /* a tie: the lower one */
          P->type = 5; P->part = 0; P->obj = (int16_t)id; lk_lt_ocl[id] = 2; P->x0 = a[0]; P->y0 = a[1]; P->x1 = a[2]; P->y1 = a[3]; P->z0 = (int16_t)base; P->eave = a[4];
          P->ridge = (int16_t)(a[5] > 0 ? a[5] : op == 6 ? 6 : 7); if (P->ridge > 8) P->ridge = 8;   /* radius <= half a cell: a crown never reaches into the next cell */
          for (y = a[1]; y <= a[3]; y++) for (x = a[0]; x <= a[2]; x++) { int g;   /* every RAISED cell of the rectangle (game height >= base + 8) */
            if (x < 0 || y < 0 || x >= 74 || y >= 74 || (g = lk_lt_gh[y][x]) == -32768 || g < base + 8) continue;
            lk_lt_tk[y][x] = (uint8)(op - 5); lk_lt_tr[y][x] = (uint8)P->ridge; lk_lt_tb[y][x] = (int16_t)base; lk_lt_tt[y][x] = (int16_t)(a[4] > 0 ? base + a[4] : g); lk_lt_to[y][x] = (int16_t)id; }
          if (lk_lt_dbg == 5) printf("correction: room %%d adds %%s #%%d cells %%d..%%d x %%d..%%d base %%d top %%d radius %%d\n", lk_o_room, op == 6 ? "bushes" : "pines", lk_lt_npx - 1, a[0], a[2], a[1], a[3], base, a[4], P->ridge); } } }
    for (j = 0; j < LK_LT_FN; j++) for (i = 0; i < LK_LT_FN; i++) { lk_lt_fh[j][i] = -32768; lk_lt_fo[j][i] = 0; }   /* clean-up: the field holds the proxies only */
    for (k = 0; k < lk_lt_npx; k++) { const lk_lt_proxy *P = &lk_lt_px[k]; int i0, i1, j0, j1;   /* rasterise (4 units, sub column centres) */
      if (P->type == 4) { const int16_t (*m)[4] = lk_lt_meshes[P->part]; int e; if (!m) continue;   /* mesh: its stamped tops */
        for (e = 0; m[e][0] >= 0; e++) { int sx = m[e][0], sy = m[e][1], h = m[e][2]; if (P->eave && (lk_lt_gh[sy >> 2][sx >> 2] == -32768 || m[e][3] > lk_lt_gh[sy >> 2][sx >> 2] + 4)) continue;   /* v9 "air": that part is a slab (lk_lt_finebuild) */ if (lk_lt_fo[sy][sx] && lk_lt_fh[sy][sx] >= h) continue; lk_lt_fh[sy][sx] = (int16_t)h; lk_lt_fo[sy][sx] = P->obj; lk_lt_fp[sy][sx] = (uint8)(k + 1); }
        continue; }
      if (P->type == 5) { int cx, cy, sx, sy;   /* recurring objects (catalogue / data ops): the cells this proxy owns; all their sub columns belong to it (the march uses the base there, not the raised block) */
        for (cy = 0; cy < 74; cy++) for (cx = 0; cx < 74; cx++) { float top, r, zb; if (!lk_lt_tk[cy][cx] || lk_lt_tk[cy][cx] == 3 || lk_lt_to[cy][cx] != P->obj) continue;
          top = (float)lk_lt_tt[cy][cx]; r = (float)lk_lt_tr[cy][cx]; zb = (float)lk_lt_tb[cy][cx];
          for (sy = 4 * cy; sy < 4 * cy + 4; sy++) for (sx = 4 * cx; sx < 4 * cx + 4; sx++) { float dx = 4.0f * sx + 2.0f - (16.0f * cx + 8.0f), dy = 4.0f * sy + 2.0f - (16.0f * cy + 8.0f), d = sqrtf(dx * dx + dy * dy), h = zb;
            if (d < r) h = lk_lt_tk[cy][cx] == 2 ? top - (top - zb - 4.0f) * d / r : top - r * LK_LT_BSQ + LK_LT_BSQ * sqrtf(r * r - d * d);
            if (d < r && lk_lt_tk[cy][cx] == 2 && lk_lt_pinet()) { int kk; for (kk = 5; kk >= 0; kk--) { float R = r * (1.0f - (float)kk / 6.0f), tt; if (R < d) continue;   /* v9 tiers: the top of the highest tier that reaches d */
                tt = (1.0f - d / R) / 0.55f; if (tt > 1.0f) tt = 1.0f; h = zb + 4.0f + ((float)kk + tt) / 6.0f * (top - zb - 4.0f); break; } }
            lk_lt_fh[sy][sx] = (int16_t)h; lk_lt_fo[sy][sx] = P->obj; lk_lt_fp[sy][sx] = (uint8)(k + 1); } }
        continue; }
      if (P->type == 1) { i0 = P->x0 >> 2; i1 = (P->x1 >> 2) - 1; j0 = P->y0 >> 2; j1 = (P->y1 >> 2) - 1; }
      else { i0 = (P->x0 - P->x1 - 2) >> 2; i1 = (P->x0 + P->x1 + 2) >> 2; j0 = (P->y0 - P->x1 - 2) >> 2; j1 = (P->y0 + P->x1 + 2) >> 2; }
      for (j = j0 < 0 ? 0 : j0; j <= j1 && j < LK_LT_FN; j++) for (i = i0 < 0 ? 0 : i0; i <= i1 && i < LK_LT_FN; i++) { float x = 4.0f * i + 2.0f, y = 4.0f * j + 2.0f, h;
        if (P->type == 1 && P->part && (lk_lt_part[j >> 2][i >> 2] != P->part || !lk_lt_pkeep[j >> 2][i >> 2])) continue;
        if (P->type == 1 && P->part && lk_lt_walk[j >> 2][i >> 2] && lk_lt_gh[j >> 2][i >> 2] <= P->z0) continue;   /* WALKABLE ground (clearings, paths, terraces read as an object): no solid over it (user 2026-11-04: 'weiter mit den Formen'; survey WALK) */
        if (lk_lt_flat[j >> 2][i >> 2] || lk_lt_tk[j >> 2][i >> 2]) continue;   /* data: flat; recurring objects have their own shape */   /* only the part's own cells: its box is a rectangle, the part may not be (a phantom wall cast the dark stripe in front of the church) */
        if (P->type == 1) { float w = (float)(P->x1 - P->x0), hh = (float)(P->y1 - P->y0), d = x - P->x0, half = 0.5f * (w < hh ? w : hh);
          if (P->x1 - x < d) d = P->x1 - x; if (y - P->y0 < d) d = y - P->y0; if (P->y1 - y < d) d = P->y1 - y;
          h = half > 0.0f ? (float)P->eave + (float)(P->ridge - P->eave) * d / half : (float)P->ridge; if (h > P->ridge) h = (float)P->ridge; }
        else if (P->type == 3) { float dx = x - P->x0, dy = y - P->y0, d = sqrtf(dx * dx + dy * dy); int kk, top = -1; for (kk = P->ridge - P->z0 - 1; kk >= 0; kk--) if ((float)lk_lt_prof[k][kk] >= d) { top = kk; break; } if (top < 0) continue; h = (float)(P->z0 + top + 1); }
        else { float dx = x - P->x0, dy = y - P->y0, d = sqrtf(dx * dx + dy * dy); if (d >= (float)P->x1 || P->x1 <= 0) continue; h = (float)P->ridge - (float)(P->ridge - P->z0) * d / (float)P->x1; }
        if (lk_lt_fo[j][i] && (float)lk_lt_fh[j][i] >= h) continue;
        lk_lt_fh[j][i] = (int16_t)h; lk_lt_fo[j][i] = P->obj; lk_lt_fp[j][i] = (uint8)(k + 1); } }
    lk_lt_fhmax = -32768;
    if (lk_lt_dbg == 5) for (k = 0; k < lk_lt_npx; k++) if (lk_lt_px[k].type == 1) { const lk_lt_proxy *P = &lk_lt_px[k]; int n = 0, mx = 0, i, j;   /* survey aid (2026-11-21): how much of an automatic hip really stands above the game's ground */
      for (j = 0; j < LK_LT_FN; j++) for (i = 0; i < LK_LT_FN; i++) if (lk_lt_fo[j][i] && lk_lt_fp[j][i] == k + 1) { int g = lk_lt_gh[j >> 2][i >> 2], e = lk_lt_fh[j][i] - (g == -32768 ? 0 : g); if (e > 2) { n++; if (e > mx) mx = e; } }
      printf("hipeff: room %%d hip x %%d..%%d y %%d..%%d z0 %%d stamps %%d sub columns above the ground (max +%%d)\n", lk_o_room, P->x0, P->x1, P->y0, P->y1, P->z0, n, mx); }
    for (j = 0; j < LK_LT_FN; j++) for (i = 0; i < LK_LT_FN; i++) if (lk_lt_fo[j][i] && lk_lt_fh[j][i] > lk_lt_fhmax) lk_lt_fhmax = lk_lt_fh[j][i];
  }
  return n;
}
static int lk_lt_iswt(uint32 w) { int t, k; if (!(w & 0x10000)) return 0; t = (int)(w & 0x7FF);   /* v9: a plane cell word shows an animated water tile (the groups of lk_lt_wtile) */
  for (k = 0; k < lk_o_ngrp; k++) { uint32_t b = lk_o_grp[k].base; int t0 = lk_o_grp[k].dest / 32, tn = lk_o_grp[k].words * 2 / 32;
    if (!(b == 0x094F2A || b == 0x09552A || b == 0x09614A || b == 0x09700A || b == 0x09760A || b == 0x097B4A || b == 0x09820A || b == 0x09838A || b == 0x09912A || b == 0x09960A || (b == 0x099E8A && lk_o_room != 403 && lk_o_room != 404))) continue;
    if (t >= t0 && t < t0 + tn) return 1; }
  return 0; }
static int lk_lt_bgpix(int U, int V, int mode) {   /* v9 CARVE: the room picture pixel (U, V) is BACKGROUND: mode 1 'sea' = nothing drawn or the drawn pixel is a water tile; 2 'layera' = no layer A pixel */
  int pal, pr, a, b, rr = V >> 3, cc = U >> 3;
  if (U < 0 || V < 0 || rr >= 152 || cc >= 304) return 1;
  a = lk_o_fetch(lk_o_pa, U, V, &pal, &pr, 0) != 0;
  if (mode == 2) return !a;
  if (a) return lk_lt_iswt(lk_o_pa[rr][cc]);
  b = lk_o_fetch(lk_o_pb, U, V, &pal, &pr, 0) != 0;
  return !b || lk_lt_iswt(lk_o_pb[rr][cc]); }
static int lk_lt_cvh(int sx, int sy, int H, int fl, int mode) {   /* v9 carve, fast form of lk_lt_cvok: the highest top <= H that agrees with the picture (fl = floor): the front edge is
     scanned once from the bottom up (the first drawn gap caps the column), then the top is lowered onto drawn pixels */
  int z, D = 4 * sx - 4 * sy + 1184, hm = H, h;
  for (z = fl + 8; z <= H; z += 2) if (lk_lt_bgpix(D, 2 * sx + 2 * sy + 4 - z, mode)) { hm = z - 1; break; }
  for (h = hm; h > fl; h--) if (!lk_lt_bgpix(D, 2 * sx + 2 * sy + 2 - h, mode)) return h;
  return fl; }
static int lk_lt_carveout(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_CARVEOUT"); v = e ? atoi(e) : 1; } return v; }   /* test aid: 0 = outdoor shapes not carved */
static int lk_lt_ringg(int x0, int y0, int x1, int y1) {   /* LK_GLROOM v1: the most common game height on the ring of cells around a rectangle (a tie: the lower one), the ground of a model's area */
  int vals[64], cnt[64], nv = 0, i, x, y, best = 0, base = 0;
  for (y = y0 - 1; y <= y1 + 1; y++) for (x = x0 - 1; x <= x1 + 1; x++) { int g; if (x >= x0 && x <= x1 && y >= y0 && y <= y1) continue;
    if (x < 0 || y < 0 || x >= 74 || y >= 74 || (g = lk_lt_gh[y][x]) == -32768) continue;
    for (i = 0; i < nv && vals[i] != g; i++) ; if (i == nv) { if (nv == 64) continue; vals[nv] = g; cnt[nv++] = 0; } cnt[i]++; }
  for (i = 0; i < nv; i++) if (cnt[i] > best || (cnt[i] == best && vals[i] < base)) { best = cnt[i]; base = vals[i]; }
  return base; }
static void lk_lt_finebuild(void) {   /* v9: data ops box / slab / mesh -> fine heights indoors (lk_lt_fo = LK_LT_IFO) and slabs (indoors + outdoors); after lk_lt_extrude */
  static int fopt = -1, fforce = 0; static uint8 cov[LK_LT_FN][LK_LT_FN]; int q, x, y, mx = -32768, nfine = 0, nsl = 0;
  if (fopt < 0) { const char *e = getenv("LANDSTALKER_LT_FINE"); fopt = e ? atoi(e) : 1; e = getenv("LANDSTALKER_LT_IFORCE"); fforce = e ? atoi(e) : 0; }
  for (y = 0; y < LK_LT_FN; y++) for (x = 0; x < LK_LT_FN; x++) { lk_lt_sb[y][x] = 0; lk_lt_st[y][x] = -32768; }
  if (!lk_lt_sun) for (y = 0; y < LK_LT_FN; y++) for (x = 0; x < LK_LT_FN; x++) { lk_lt_fh[y][x] = -32768; lk_lt_fo[y][x] = 0; lk_lt_fp[y][x] = 0; }   /* indoors the field holds the data only */
  lk_lt_ifine = 0; lk_lt_nslab = 0; memset(lk_lt_mown, 0, sizeof lk_lt_mown); lk_lt_nmodel = 0;
  if (fopt && lk_lt_sun && lk_lt_carveout()) { int nc = 0, sx, sy; struct timespec t0; clock_gettime(CLOCK_MONOTONIC, &t0);   /* OUTDOOR CARVE (user 2026-11-08: 'selbiges gilt fuer andere 3D-Formen'): the
       automatic building shapes (hip proxies) and Blender meshes are carved to the drawn layer A picture of the object (houses: roofs and walls are layer A) */
    for (sy = 0; sy < LK_LT_FN; sy++) for (sx = 0; sx < LK_LT_FN; sx++) { int o = lk_lt_fo[sy][sx], qq = lk_lt_fp[sy][sx], g, H, h, t;
      if (o <= 0 || o >= 1024 || !qq) continue; t = lk_lt_px[qq - 1].type; if (t != 1 && t != 4) continue;
      g = lk_lt_gh[sy >> 2][sx >> 2]; H = lk_lt_fh[sy][sx]; if (g == -32768 || H <= g) continue;
      h = lk_lt_cvh(sx, sy, H, g, 2); if (h != H) { lk_lt_fh[sy][sx] = (int16_t)h; nc++; } }
    if (lk_lt_dbg == 1 || lk_lt_dbg == 5) printf("fine: room %%d outdoor carve: %%d sub columns lowered (%%.1f ms)\n", lk_o_room, nc, lk_sm_ms_since(&t0)); }
  if (fopt) for (q = 0; lk_lt_corr[q].room >= 0; q++) { const int16_t *a = lk_lt_corr[q].a; int op = lk_lt_corr[q].op, sx, sy;
    if (lk_lt_corr[q].room != lk_o_room) continue;
    if (op == 8 || op == 9) { int i0 = a[0] >> 2, i1 = (a[2] >> 2) - 1, j0 = a[1] >> 2, j1 = (a[3] >> 2) - 1;   /* box (indoors) / slab: WORLD units, x1 / y1 exclusive */
      if (op == 8 && lk_lt_sun) continue;
      for (sy = j0 < 0 ? 0 : j0; sy <= j1 && sy < LK_LT_FN; sy++) for (sx = i0 < 0 ? 0 : i0; sx <= i1 && sx < LK_LT_FN; sx++)
        if (op == 8) { lk_lt_fh[sy][sx] = a[4]; lk_lt_fo[sy][sx] = LK_LT_IFO; } else { lk_lt_sb[sy][sx] = a[4]; lk_lt_st[sy][sx] = a[5]; }
      if (lk_lt_dbg == 5) printf("fine: room %%d %%s x %%d..%%d y %%d..%%d %%d %%d\n", lk_o_room, op == 8 ? "box" : "slab", a[0], a[2], a[1], a[3], a[4], op == 9 ? a[5] : 0);
      continue; }
    if (op == 10) { int x0 = 4 * a[0], x1 = 4 * a[2] + 3, y0 = 4 * a[1], y1 = 4 * a[3] + 3, nc = 0, ns = 0;   /* CARVE (user 2026-11-08: 'die 3D-Formen dem Sprite an sich nachformen'): every sub column
           of the rectangle is lowered until it agrees with the drawn picture (lk_lt_cvok); slabs keep only the heights whose points land on layer A pixels */
      for (sy = y0 < 0 ? 0 : y0; sy <= y1 && sy < LK_LT_FN; sy++) for (sx = x0 < 0 ? 0 : x0; sx <= x1 && sx < LK_LT_FN; sx++) { int H = lk_lt_sun ? -32768 : lk_lt_ifh(sx, sy, 0), h;
        if (H > a[5]) { h = lk_lt_cvh(sx, sy, H, a[5], a[4]); if (h != H) nc++; lk_lt_fh[sy][sx] = (int16_t)h; lk_lt_fo[sy][sx] = LK_LT_IFO; }
        if (lk_lt_hasslab(sx, sy)) { int t = lk_lt_st[sy][sx], b = lk_lt_sb[sy][sx], z, D = 4 * sx - 4 * sy + 1184, zt = -32768, zb = -32768;
          for (z = t; z >= b; z--) if (!lk_lt_bgpix(D, 2 * sx + 2 * sy + 2 - z, 2)) { if (zt == -32768) zt = z; zb = z; }
          if (zt == -32768) { lk_lt_sb[sy][sx] = 0; lk_lt_st[sy][sx] = -32768; } else { lk_lt_sb[sy][sx] = (int16_t)zb; lk_lt_st[sy][sx] = (int16_t)(zt > zb ? zt : zb + 1); } if (zt != t || zb != b) ns++; } }
      { static int16_t md[LK_LT_FN][LK_LT_FN]; int pass, mopt = 2; const char *e = getenv("LANDSTALKER_LT_CARVEMED"); if (e) mopt = atoi(e);   /* smoothing: 3 x 3 median of the carved heights (gaps in the
           drawing, e.g. sea between a figurehead and the hull, cut single notches = hard little shadows); test aid LANDSTALKER_LT_CARVEMED=n passes (default 2, 0 = off) */
        for (pass = 0; pass < mopt && !lk_lt_sun; pass++) {
          for (sy = y0 < 0 ? 0 : y0; sy <= y1 && sy < LK_LT_FN; sy++) for (sx = x0 < 0 ? 0 : x0; sx <= x1 && sx < LK_LT_FN; sx++) { int v[9], n = 0, i, j, t;
            for (j = -1; j <= 1; j++) for (i = -1; i <= 1; i++) { int h = lk_lt_ifh(sx + i, sy + j, 0); v[n++] = h == -32768 ? a[5] : h; }
            for (i = 1; i < 9; i++) for (j = i; j > 0 && v[j - 1] > v[j]; j--) { t = v[j]; v[j] = v[j - 1]; v[j - 1] = t; }
            md[sy][sx] = (int16_t)v[4]; }
          for (sy = y0 < 0 ? 0 : y0; sy <= y1 && sy < LK_LT_FN; sy++) for (sx = x0 < 0 ? 0 : x0; sx <= x1 && sx < LK_LT_FN; sx++) if (lk_lt_ifh(sx, sy, 0) > a[5] || md[sy][sx] > a[5]) { lk_lt_fh[sy][sx] = md[sy][sx]; lk_lt_fo[sy][sx] = LK_LT_IFO; } } }
      if (lk_lt_dbg == 5 || lk_lt_dbg == 1) printf("fine: room %%d carve x %%d..%%d y %%d..%%d (%%s, floor %%d): %%d columns lowered, %%d slabs trimmed\n", lk_o_room, a[0], a[2], a[1], a[3], a[4] == 2 ? "layer A" : "sea", a[5], nc, ns);
      continue; }
    if (op == 5 && lk_lt_meshes[a[4]] && lk_lt_modelopt() && lk_lt_msok(a[4]) && (!lk_lt_sun || lk_lt_modelout())) { const int16_t (*m)[4] = lk_lt_meshes[a[4]]; int e; lk_lt_nmodel++;   /* LK_LTMODEL v1: model ownership (indoors + outdoors) before the op stamps */
      for (e = 0; m[e][0] >= 0; e++) { int g; sx = m[e][0]; sy = m[e][1]; if (lk_lt_mown[sy][sx]) continue; g = lk_lt_sun ? lk_lt_gh[sy >> 2][sx >> 2] : lk_lt_ifh(sx, sy, 0);
        lk_lt_mown[sy][sx] = 1; lk_lt_mb[sy][sx] = m[e][3]; lk_lt_mg[sy][sx] = (int16_t)(a[6] != -999 ? a[6] : g == -32768 || m[e][3] < g ? m[e][3] : g); } 
      if (lk_lt_sun) { int gnd = a[6] != -999 ? a[6] : lk_lt_ringg(a[0], a[1], a[2], a[3]), nc = 0;   /* LK_GLROOM v1 CLEAN-UP outdoors (LIGHT_PROXY_PLAN stage 3, 2026-11-09): the whole op rectangle belongs to the
           surface model, the GPU light sees the model + the ground only there (the game's collision boxes / stand-ins next to the model made dark corner lines, church 632) */
        static uint8 mc[74][74]; memset(mc, 0, sizeof mc); for (e = 0; m[e][0] >= 0; e++) mc[m[e][1] >> 2][m[e][0] >> 2] = 1;   /* the cells the model stands in (the op rectangle may hold a neighbour house) */
        { int cx, cy; for (cy = a[1]; cy <= a[3]; cy++) for (cx = a[0]; cx <= a[2]; cx++) if (cx >= 0 && cy >= 0 && cx < 74 && cy < 74 && lk_lt_gh[cy][cx] != -32768 && lk_lt_gh[cy][cx] > gnd + 8) mc[cy][cx] = 1; }   /* + the raised COLLISION cells of the
           rectangle that no model covers (632: the yellow house's collision reaches one row in front of its drawing; its side records made a dark line) */
        for (sy = 4 * a[1]; sy < 4 * a[3] + 4 && sy < LK_LT_FN; sy++) for (sx = 4 * a[0]; sx < 4 * a[2] + 4 && sx < LK_LT_FN; sx++) if (sx >= 0 && sy >= 0 && mc[sy >> 2][sx >> 2] && !lk_lt_mown[sy][sx]) {
          lk_lt_mown[sy][sx] = 1; lk_lt_mb[sy][sx] = lk_lt_mg[sy][sx] = (int16_t)gnd; nc++; }
        if (lk_lt_dbg == 5) printf("model: room %%d mesh %%d clean-up %%d sub columns at ground %%d\n", lk_o_room, a[4], nc, gnd); } }   /* the ground below the model = the op's "floor" if given (ship: the sea), else the lower of the ground and the model's bottom (the game's cell height under a ship / house is its deck / roof: collision, not picture) */
    if (op == 5) { const int16_t (*m)[4] = lk_lt_meshes[a[4]]; int e, nsb = 0, nso = 0; if (!m || (lk_lt_sun && !a[5])) continue;   /* outdoors: solid meshes are lk_lt_extrude's */
      memset(cov, 0, sizeof cov);
      {
      for (e = 0; m[e][0] >= 0; e++) { int g; sx = m[e][0]; sy = m[e][1]; g = lk_lt_sun ? lk_lt_gh[sy >> 2][sx >> 2] : lk_lt_ifh(sx, sy, 0); cov[sy][sx] = 1;   /* indoors the ground as earlier ops shaped it (a box under a sail) */
        if (a[5] && (g == -32768 || m[e][3] > g + 4)) { lk_lt_sb[sy][sx] = m[e][3]; lk_lt_st[sy][sx] = m[e][2]; nsb++; }   /* "air": floats above the ground = a slab */
        else if (!lk_lt_sun && m[e][2] != -999) { lk_lt_fh[sy][sx] = m[e][2]; lk_lt_fo[sy][sx] = LK_LT_IFO; nso++; } } }   /* -999: a prism that keeps the cell's height (cookie cutter) */
      if (!lk_lt_sun && a[6] != -999) for (sy = 4 * a[1]; sy < 4 * a[3] + 4 && sy < LK_LT_FN; sy++) for (sx = 4 * a[0]; sx < 4 * a[2] + 4 && sx < LK_LT_FN; sx++)
        if (sx >= 0 && sy >= 0 && !cov[sy][sx] && lk_lt_fo[sy][sx] != LK_LT_IFO) { lk_lt_fh[sy][sx] = a[6]; lk_lt_fo[sy][sx] = LK_LT_IFO; }   /* "floor": the rest of the rectangle (not what an earlier op shaped) */
      if (lk_lt_dbg == 5) printf("fine: room %%d mesh %%d: %%d solid, %%d slab sub columns, floor %%d\n", lk_o_room, a[4], nso, nsb, a[6]); } }
  for (y = 0; y < LK_LT_FN; y++) for (x = 0; x < LK_LT_FN; x++) {
    if (!lk_lt_sun && lk_lt_fo[y][x] == LK_LT_IFO) { nfine++; if (lk_lt_fh[y][x] > mx) mx = lk_lt_fh[y][x]; }
    if (lk_lt_st[y][x] > lk_lt_sb[y][x]) { nsl++; if (lk_lt_st[y][x] > mx) mx = lk_lt_st[y][x]; } }
  lk_lt_nslab = nsl > 0; lk_lt_ifine = !lk_lt_sun && (nfine || nsl || fforce || (!nsl && lk_lt_modelopt() && lk_lt_roomopt(lk_o_room)));   /* LK_LTROOM v1: a room model indoors runs the fine paths (CPU + GPU, as LANDSTALKER_LT_IFORCE=1: same picture) */
  memset(lk_lt_hk, 0, sizeof lk_lt_hk);
  if (nsl) for (y = 0; y < LK_LT_FN; y++) for (x = 0; x < LK_LT_FN; x++) { int dx, dy, bd = 99; if (lk_lt_st[y][x] > lk_lt_sb[y][x]) continue;   /* the slab halo */
    for (dy = -2; dy <= 2; dy++) for (dx = -2; dx <= 2; dx++) { int ax = x + dx, ay = y + dy, d = dx * dx + dy * dy, hs;
      if (ax < 0 || ay < 0 || ax >= LK_LT_FN || ay >= LK_LT_FN || lk_lt_st[ay][ax] <= lk_lt_sb[ay][ax] || d >= bd) continue;
      bd = d; lk_lt_hk[y][x] = (uint8)(1 + (dx + 2) + 5 * (dy + 2)); lk_lt_hb[y][x] = lk_lt_sb[ay][ax]; hs = (lk_lt_st[ay][ax] - lk_lt_sb[ay][ax] + 1) / 2; lk_lt_hs[y][x] = (uint8)(hs > 255 ? 255 : hs); } }
  if (lk_lt_sun && nsl && mx > lk_lt_fhmax) lk_lt_fhmax = mx;   /* the fine view ray (lk_lt_rayf) also in a sun room with slabs only */
  if (!lk_lt_sun && mx > lk_lt_zmax) lk_lt_zmax = mx;
  if (lk_lt_dbg == 1 && (nfine || nsl)) printf("fine: room %%d, %%d fine sub columns, %%d slab sub columns, top %%d\n", lk_o_room, nfine, nsl, mx); }
/* LK_LTROOM v1 (WHOLE ROOMS AS 3D MODELS step (a), 2026-11-08, user: 'bauen wir dann einfach schon jeden Raum aus Formen nach? inklusive Boeden und Waenden?' -> plan
   LIGHT_PROXY_PLAN 'WHOLE ROOMS AS 3D MODELS'): at room load the light's own height field indoors (lk_lt_ifh after every rule: invisible barriers, door niches, water,
   data boxes) becomes a BOX MODEL: one top quad per run of equal sub columns, one wall per run of equal height steps (down to -40 at the void, where the view ray stops).
   Exact by construction (the picture is drawn block by block).  GPU only (GPU-first): the triangles go into the model buffer + key light shadow map like a Blender mesh;
   their sub columns are owned with kind 2 (lk_lt_mown = 2: AO / depth darkening / key light keep the field = the same boxes).  Thin pillars under a flame: the model has
   the floor (lk_lt_thin), kind 3 (the GPU view ray asks the field there), sub columns of a hand-made model (kind 1), rooms with slabs (not yet).  The CPU keeps today's field.
   LANDSTALKER_LT_ROOMMODEL = 0 off / 1 every room (DEFAULT since 2026-11-09) / room list "600,250"; LANDSTALKER_LT_ROOMOBJ=prefix writes prefix_<room>.obj (remake base frame,
   local only, never in git: it is derived from the ROM). */
#define LK_LT_RMMAX 60000
#define LK_LT_RMEPS 0.01f   /* the model sits 2/100 unit towards -x and 1/100 towards -y: a sub column is [x0, x1) like in the field rays, so a view ray through an edge picks the same face as the field
   (x more than y: on a front corner the field ray takes the +x face) */
static float lk_lt_rmt[LK_LT_RMMAX * 18]; static int lk_lt_rmn, lk_lt_rmover;
static int lk_lt_roomopt(int room) { static int v = -2; static int rl[64], nrl; const char *e;
  if (v == -2) { v = 1; nrl = 0; e = getenv("LANDSTALKER_LT_ROOMMODEL");   /* DEFAULT ON since 2026-11-09 (user: 'diesen einen Weg'; 294 rooms pixel-identical) */
                if (e && *e) { if (strchr(e, ',') || atoi(e) > 1) { const char *q = e; v = 2; while (*q && nrl < 64) { rl[nrl++] = atoi(q); q = strchr(q, ','); if (!q) break; q++; } } else v = atoi(e) ? 1 : 0; } }
  if (v == 1) return 1; if (v == 2) { int i; for (i = 0; i < nrl; i++) if (rl[i] == room) return 1; } return 0; }
static void lk_lt_rmquad(const float *a, const float *b, const float *c, const float *d, float nx, float ny, float nz) {   /* two triangles a b c / a c d, flat normal */
  const float *v[6]; int i; float e1[3], e2[3], cr; if (lk_lt_rmn + 2 > LK_LT_RMMAX) { lk_lt_rmover = 1; return; }
  for (i = 0; i < 3; i++) { e1[i] = b[i] - a[i]; e2[i] = c[i] - a[i]; } cr = (e1[1] * e2[2] - e1[2] * e2[1]) * nx + (e1[2] * e2[0] - e1[0] * e2[2]) * ny + (e1[0] * e2[1] - e1[1] * e2[0]) * nz;
  if (cr < 0.0f) { const float *t = b; b = d; d = t; }   /* counter-clockwise around the outward normal, like the Blender meshes (back face shadow maps) */
  v[0] = a; v[1] = b; v[2] = c; v[3] = a; v[4] = c; v[5] = d;
  for (i = 0; i < 6; i++) { float *o = lk_lt_rmt + 18 * lk_lt_rmn + 6 * (i %% 3) + (i >= 3 ? 18 : 0); o[0] = v[i][0] - 2.0f * LK_LT_RMEPS; o[1] = v[i][1] - LK_LT_RMEPS; o[2] = v[i][2]; o[3] = nx; o[4] = ny; o[5] = nz; }
  lk_lt_rmn += 2; }
/* LK_LTOBJ v1 (2026-11-09, user: 'auch Baeume und Bueschen sollten die echten 3D-Flaechen werden fuer das Licht'): the recurring objects as REAL 3D SURFACES.  At room load every
   bush (catalogue kind 1: crown squashed to LK_LT_BSQ on a 1.5 stem), pine (kind 2: 6 drooping tiers lk_lt_pinr on a stem) and lathe tree (type 3 proxy: radius per unit of
   height from the drawn sprite, lk_lt_prof) becomes a closed mesh of revolution with smooth normals, EXACTLY the shapes the field marches use; outward counter-clockwise
   (back face shadow maps).  The GPU puts them into the model buffer (marked z * 8 + 16384: only LAYER A pixels take them = the drawn crowns, the ground around keeps the
   field) and the shadow maps; their sub columns are hand-model owned (kind 1, ground = the base) so the marches leave them to the shadow map.  GPU only, the CPU keeps
   the field.  DEFAULT ON since 2026-11-09 (user: "ja"); LANDSTALKER_LT_OBJMODEL=0 = off. */
unsigned lk_lt_mgen;   /* generation of the generated meshes (room model / objects), for the GPU vertex buffers */
#define LK_LT_OMMAX 640000   /* 4 dense forest rooms (425 / 561 / 566 / 567) needed more than 120000; LK_LTPLANT v1: ~500 triangles per plant model, room 561 = 727 plants = 361000; 2026-11-21 plants.py scans plane B too (the back rows of a forest): room 562 = 919 plants ~ 455000 */
static float lk_lt_omt[LK_LT_OMMAX * 18]; static int lk_lt_omn, lk_lt_omover;
static int lk_lt_objopt(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_OBJMODEL"); v = e ? atoi(e) : 1; } return v; }
static void lk_lt_omtri(const float *a, const float *na, const float *b, const float *nb, const float *c, const float *nc) {
  float *o; if (lk_lt_omn + 1 > LK_LT_OMMAX) { lk_lt_omover = 1; return; } o = lk_lt_omt + 18 * lk_lt_omn;
  memcpy(o, a, 12); memcpy(o + 3, na, 12); memcpy(o + 6, b, 12); memcpy(o + 9, nb, 12); memcpy(o + 12, c, 12); memcpy(o + 15, nc, 12); lk_lt_omn++; }
static void lk_lt_omlathe(float cx, float cy, const float *rr, const float *zz, int n) {   /* a closed surface of revolution: profile rings (radius rr[i] at height zz[i], bottom to top),
     closed by flat caps where the radius is not 0; per ring edge a flat profile normal, smoothed with its neighbour within 35 degrees (round crowns), steps stay hard */
  float pn[200][2]; int i, k, SEG = 8; for (i = 0; i < n && i < 200; i++) if (rr[i] > 8.0f) SEG = 12;   /* 8 segments for small crowns (smooth normals keep them round), 12 for big trees */
  if (n < 2 || n > 200) return;
  for (i = 0; i + 1 < n; i++) { float dr = rr[i + 1] - rr[i], dz = zz[i + 1] - zz[i], l = sqrtf(dr * dr + dz * dz); if (l < 1e-6f) { pn[i][0] = 0.0f; pn[i][1] = 1.0f; } else { pn[i][0] = dz / l; pn[i][1] = -dr / l; } }
  for (i = 0; i + 1 < n; i++) for (k = 0; k < SEG; k++) {
    float a0 = 6.2831853f * k / SEG, a1 = 6.2831853f * (k + 1) / SEG, c0 = cosf(a0), s0 = sinf(a0), c1 = cosf(a1), s1 = sinf(a1), nl[2], nu[2], P[4][3], N[4][3];
    nl[0] = pn[i][0]; nl[1] = pn[i][1]; nu[0] = pn[i][0]; nu[1] = pn[i][1];
    if (i > 0 && pn[i - 1][0] * pn[i][0] + pn[i - 1][1] * pn[i][1] > 0.819f) { nl[0] += pn[i - 1][0]; nl[1] += pn[i - 1][1]; }
    if (i + 2 < n && pn[i + 1][0] * pn[i][0] + pn[i + 1][1] * pn[i][1] > 0.819f) { nu[0] += pn[i + 1][0]; nu[1] += pn[i + 1][1]; }
    { float l = sqrtf(nl[0] * nl[0] + nl[1] * nl[1]); nl[0] /= l; nl[1] /= l; l = sqrtf(nu[0] * nu[0] + nu[1] * nu[1]); nu[0] /= l; nu[1] /= l; }
    P[0][0] = cx + rr[i] * c0; P[0][1] = cy + rr[i] * s0; P[0][2] = zz[i]; N[0][0] = nl[0] * c0; N[0][1] = nl[0] * s0; N[0][2] = nl[1];
    P[1][0] = cx + rr[i] * c1; P[1][1] = cy + rr[i] * s1; P[1][2] = zz[i]; N[1][0] = nl[0] * c1; N[1][1] = nl[0] * s1; N[1][2] = nl[1];
    P[2][0] = cx + rr[i + 1] * c1; P[2][1] = cy + rr[i + 1] * s1; P[2][2] = zz[i + 1]; N[2][0] = nu[0] * c1; N[2][1] = nu[0] * s1; N[2][2] = nu[1];
    P[3][0] = cx + rr[i + 1] * c0; P[3][1] = cy + rr[i + 1] * s0; P[3][2] = zz[i + 1]; N[3][0] = nu[0] * c0; N[3][1] = nu[0] * s0; N[3][2] = nu[1];
    if (rr[i] > 1e-3f) lk_lt_omtri(P[0], N[0], P[1], N[1], P[2], N[2]);   /* counter-clockwise seen from outside (angle grows towards +y, height up) */
    if (rr[i + 1] > 1e-3f) lk_lt_omtri(P[0], N[0], P[2], N[2], P[3], N[3]); }
  for (k = 0; k < SEG; k++) { float a0 = 6.2831853f * k / SEG, a1 = 6.2831853f * (k + 1) / SEG, up[3] = { 0.0f, 0.0f, 1.0f }, dn[3] = { 0.0f, 0.0f, -1.0f };   /* caps */
    if (rr[0] > 1e-3f) { float m[3] = { cx, cy, zz[0] }, p0[3] = { cx + rr[0] * cosf(a0), cy + rr[0] * sinf(a0), zz[0] }, p1[3] = { cx + rr[0] * cosf(a1), cy + rr[0] * sinf(a1), zz[0] }; lk_lt_omtri(m, dn, p1, dn, p0, dn); }
    if (rr[n - 1] > 1e-3f) { float m[3] = { cx, cy, zz[n - 1] }, p0[3] = { cx + rr[n - 1] * cosf(a0), cy + rr[n - 1] * sinf(a0), zz[n - 1] }, p1[3] = { cx + rr[n - 1] * cosf(a1), cy + rr[n - 1] * sinf(a1), zz[n - 1] }; lk_lt_omtri(m, up, p0, up, p1, up); } } }
/* LK_LTPLANT v1 (2026-11-20, user: 'generell sollten alle Kiefern und Buesche ihr 3D-Modell haben'): the room's drawn pines / small pines / bushes as INSTANCES of
   our fitted models (data/plants.json, remake/recipes/plants: feet measured on the ROM picture + the height map). A catalogue cell or a lathe tree with a plant
   foot in reach is drawn by the plant model instead of its lathe; the plant owns its footprint's sub columns (ground = its foot). LANDSTALKER_LT_PLANTS=0 = the old
   lathes (test aid). */
static int lk_lt_plantopt(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_PLANTS"); v = e ? atoi(e) : 1; } return v; }
static int lk_lt_groundrep(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_GROUNDREP"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTGROUND v2 (user rec_20261126_1827, Kazalt 737: 'eine harte Kante gibt es noch an der Tanne'): data op ground + "replace": true also sets cells the game fills (the stairs' railing collision strip x 28 stood 80..112 high where the small pines stand on the terrace = a wall edge straight through the pine); test aid LANDSTALKER_LT_GROUNDREP=0 = old */
static int lk_lt_plantlow(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_PLANTLOW"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTPLANTLOW v1 */
static int lk_lt_pl0, lk_lt_pl1;   /* the current room's rows of lk_lt_plant */
static int lk_lt_plunder(int cx, int cy) {   /* LK_LTPLANT v4 (bug sweep 2026-11-26, room 490 at night: 236 old catalogue pine lathes stood ON their collision blocks (base 48) in front of the drawn pines
     = dark pine silhouettes over the sand in the sword light): a plant within 32 of the cell centre that stands BELOW the cell's top (its own forest block, the LK_LTPLANT v2 rule for the
     block's sub columns) owns the cell; lk_lt_plnear's same-level test (cliff tops) never matched there (plant 16, lathe base 48) */
  int q, gh = lk_lt_gh[cy][cx] != -32768 ? lk_lt_gh[cy][cx] : lk_lt_top[cy][cx]; if (!lk_lt_plantopt() || gh == -32768) return 0;
  { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_PLUNDER"); v = e ? atoi(e) != 0 : 1; } if (!v) return 0; }   /* test aid: =0 the old rule */
  for (q = lk_lt_pl0; q < lk_lt_pl1; q++) { float dx = lk_lt_plant[q][2] * 0.25f - (16.0f * cx + 8.0f), dy = lk_lt_plant[q][3] * 0.25f - (16.0f * cy + 8.0f);
    if (dx * dx + dy * dy <= 32.0f * 32.0f && lk_lt_plant[q][4] + 8 < gh) return 1; }
  return 0; }
static int lk_lt_plnear(float X, float Y, float Z, float r) { int q; if (!lk_lt_plantopt()) return 0;   /* + the same level (within 24): a plant at the foot of a cliff does not own the place on top of it */
  for (q = lk_lt_pl0; q < lk_lt_pl1; q++) { float dx = lk_lt_plant[q][2] * 0.25f - X, dy = lk_lt_plant[q][3] * 0.25f - Y; if (dx * dx + dy * dy < r * r && fabsf((float)lk_lt_plant[q][4] - Z) <= 24.0f) return 1; } return 0; }
/* LK_LTPLANT v2 (2026-11-21, user recording rec_20261120_1940 room 458: 'wenn Nigels Schatten klar nach Suedosten faellt, ist er nicht mal im Schatten, wenn er
   sich vor die Baeume stellt'): the plant models are only GPU meshes (their shadow maps shade the scenery), but a figure's sun share (lk_lt_f.sun) comes from
   the CPU march lk_lt_sunvis, which knew the old catalogue lathes only (dropped next to plants since LK_LTPLANT v1) = figures never stood in a pine's shadow.
   Here the same march through the room's plants as solids of revolution (lk_lt_pprof: the model's radius per eighth of its height, from its mesh) with the
   march's soft edge (LK_LT_PEN); feet in a 74 x 74 cell list. */
#define LK_LT_PGMAX 2048
static int16_t lk_lt_pgh[74][74], lk_lt_pgn[LK_LT_PGMAX]; static int lk_lt_pgbig[8], lk_lt_npgbig; static float lk_lt_pgtop;
static void lk_lt_pgrid(void) { int k; memset(lk_lt_pgh, 0xFF, sizeof lk_lt_pgh); lk_lt_npgbig = 0; lk_lt_pgtop = -32768.0f;
  if (!lk_lt_plantopt()) return;
  for (k = lk_lt_pl0; k < lk_lt_pl1 && k - lk_lt_pl0 < LK_LT_PGMAX; k++) { int m = lk_lt_plant[k][1], cx = lk_lt_plant[k][2] >> 6, cy = lk_lt_plant[k][3] >> 6; float top = (float)lk_lt_plant[k][4] + lk_lt_pph[m];
    if (top > lk_lt_pgtop) lk_lt_pgtop = top;
    if (lk_lt_pmr[m] > 24.0f) { if (lk_lt_npgbig < 8) lk_lt_pgbig[lk_lt_npgbig++] = k; continue; }   /* the big tree: checked on its own (wider than a cell) */
    if (cx < 0 || cy < 0 || cx >= 74 || cy >= 74) continue;
    lk_lt_pgn[k - lk_lt_pl0] = lk_lt_pgh[cy][cx]; lk_lt_pgh[cy][cx] = (int16_t)(k - lk_lt_pl0); } }
static float lk_lt_pcl(int k, float x, float y, float z) {   /* clearance of point x y z from plant k (<= 0: inside), 9999 = beside its height */
  int m = lk_lt_plant[k][1]; float zr = z - (float)lk_lt_plant[k][4], H = lk_lt_pph[m], dx = x - lk_lt_plant[k][2] * 0.25f, dy = y - lk_lt_plant[k][3] * 0.25f, f; int b;
  if (zr < 0.0f || zr >= H) return 9999.0f;
  f = zr / H * 8.0f; b = (int)f; if (b > 7) b = 7;
  return sqrtf(dx * dx + dy * dy) - lk_lt_pprof[m][b]; }
static int lk_lt_pvmode;   /* LK_LTBUSHLEGS v1: 0 = every plant, 1 = all but the bushes, 2 = the bushes only (lk_lt_plantvis) */
static float lk_lt_plantvis(float px, float py, float pz) {   /* share of the sun that the plants let through to a point (1 = none in the way) */
  const float *sd = lk_lt_sdp ? lk_lt_sdp : lk_lt_sd; float hl = sqrtf(sd[0] * sd[0] + sd[1] * sd[1]), res = 1.0f, t;
  if (!lk_lt_plantopt() || lk_lt_pl1 <= lk_lt_pl0 || sd[2] <= 0.0f) return 1.0f;
  if (hl < 1e-3f) hl = 1e-3f;
  for (t = 2.0f; t < 400.0f; t += 2.0f) {
    float x = px + sd[0] * t, y = py + sd[1] * t, z = pz + sd[2] * t, c; int cx = (int)(x * 0.0625f), cy = (int)(y * 0.0625f), a, b, j;
    if (z > lk_lt_pgtop || x < 0.0f || y < 0.0f || cx >= 74 || cy >= 74) break;
    for (b = cy - 1; b <= cy + 1; b++) for (a = cx - 1; a <= cx + 1; a++) { int q; if (a < 0 || b < 0 || a >= 74 || b >= 74) continue;
      for (q = lk_lt_pgh[b][a]; q >= 0; q = lk_lt_pgn[q]) { if (lk_lt_pvmode && (lk_lt_pvmode == 1) == (lk_lt_plant[lk_lt_pl0 + q][1] == LK_LT_PBUSH)) continue; c = lk_lt_pcl(lk_lt_pl0 + q, x, y, z); if (c <= 0.0f) return 0.0f; if (c < 9999.0f) { float r = LK_LT_PEN * c / (t * hl); if (r < res) res = r; } } }
    for (j = 0; j < lk_lt_npgbig; j++) { if (lk_lt_pvmode && (lk_lt_pvmode == 1) == (lk_lt_plant[lk_lt_pgbig[j]][1] == LK_LT_PBUSH)) continue; c = lk_lt_pcl(lk_lt_pgbig[j], x, y, z); if (c <= 0.0f) return 0.0f; if (c < 9999.0f) { float r = LK_LT_PEN * c / (t * hl); if (r < res) res = r; } } }
  return res; }
static int lk_lt_bushlegon(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LT_BUSHLEGS"); v = e ? atoi(e) : 1; } return v; }   /* LK_LTBUSHLEGS v1 test aid: 0 = a bush shades the whole figure as before, 2 = on + print the values per figure */
static void lk_lt_bushlegs(lk_lt_fig *G) {   /* LK_LTBUSHLEGS v1 (user 2026-12-02, room 556, rec_20261202_0521 frame 4377: 'nur seine Beine im Schatten ... wenn sein Kopf ueber dem Busch steht';
     ONLY bushes, other plants / buildings shade the whole figure as before): a figure's sun share is one value (the march from 20 above its feet). When a BUSH darkens it,
     the height where the bushes' shadow ends on the figure axis is found (bush-only march at 2 unit steps, share 0.5; at most 16 = the legs, LANDSTALKER_LT_BUSHLEGH) and sent with the share without bushes:
     the GPU (fSun) gives the pixels below that line the legs' share (bush shade at 4 above the feet) and the pixels above the share without the bushes, soft over 8 units.
     G->bsplit = 0: one share as before; else round(line * 2) + 256 * round(upper share * 1000) (G->sun = the legs' share). */
  float vA, pN, pB, lo, hi, hb = -1.0f, h, prev, sd2 = lk_lt_sd[2];
  G->bsplit = 0.0f;
  if (!lk_lt_sun || !lk_lt_bushlegon() || LK_LT_PBUSH < 0 || sd2 <= 0.0f || G->sun >= sd2 - 0.001f) return;
  vA = lk_lt_sunvis(G->fx, G->fy, G->fz + 20.0f, 0);
  lk_lt_pvmode = 1; pN = lk_lt_plantvis(G->fx, G->fy, G->fz + 20.0f);
  lk_lt_pvmode = 2; pB = lk_lt_plantvis(G->fx, G->fy, G->fz + 4.0f);
  lo = sd2 * fminf(vA, fminf(pN, pB)); hi = sd2 * fminf(vA, pN);
  if (hi > lo + 0.02f) { prev = pB;
    for (h = 6.0f; h <= 96.0f; h += 2.0f) { float pb = lk_lt_plantvis(G->fx, G->fy, G->fz + h); if (pb >= 0.5f) { hb = h - 2.0f + 2.0f * fminf(fmaxf((0.5f - prev) / fmaxf(pb - prev, 1e-3f), 0.0f), 1.0f); break; } prev = pb; }
    if (hb < 0.0f) hb = 96.0f;
    { static float lg = -1.0f; if (lg < 0.0f) { const char *e = getenv("LANDSTALKER_LT_BUSHLEGH"); lg = e ? (float)atof(e) : 16.0f; } if (hb > lg) hb = lg; } }   /* LANDSTALKER_LT_BUSHLEGH: the highest a bush's shadow reaches on a figure (default 16 = the legs; user: 'nur seine Beine'; a bush on a raised step beside Nigel reached 39 by the geometry) */
  lk_lt_pvmode = 0;
  if (lk_lt_bushlegon() == 2) printf("bushlegs: tag %%d at %%.0f,%%.0f,%%.0f sun %%.3f vA %%.2f noBush %%.2f bush4 %%.2f lo %%.3f hi %%.3f line %%.1f\n", G->tag, G->fx, G->fy, G->fz, G->sun, vA, pN, pB, lo, hi, hb);   /* test aid LANDSTALKER_LT_BUSHLEGS=2: the values per figure */
  if (hb > 0.0f) { G->sun = lo; G->bsplit = (float)lroundf(hb * 2.0f) + 256.0f * (float)lroundf(hi * 1000.0f); } }
static int lk_lt_plcell(int cx, int cy) { int q; for (q = 0; lk_lt_corr[q].room >= 0; q++) if (lk_lt_corr[q].room == lk_o_room && lk_lt_corr[q].op == 14) { const int16_t *a = lk_lt_corr[q].a;   /* LK_LTPLANTCELL v1 (user 2026-11-21, docks 641:
    a hard vertical sword-light line down the pine beside the crate shed): the pine group's collision cells 46..48 x 19..20 are drawn mixed with the shed (no catalogue
    pine tiles), stayed 64 high boxes that ENCLOSE the pine crown, and the light hit the box wall instead of the pine; data op "plantcells" = treat as catalogue plant cells */
    if (cx >= a[0] && cx <= a[2] && cy >= a[1] && cy <= a[3]) return 1; } return 0; }
static void lk_lt_objbuild(void) {   /* LK_LTOBJ v1: the room's bushes / pines / lathe trees as meshes + their sub columns owned (before the room box model) */
  int cx, cy, k, sx, sy, nobj = 0, npl = 0, nlow = 0; float rr[200], zz[200]; int n;
  lk_lt_omn = 0; lk_lt_omover = 0; lk_lt_pl0 = lk_lt_pl1 = 0;
  memset(lk_lt_mpg, 0, sizeof lk_lt_mpg);
  if (!lk_lt_sun || !lk_lt_objopt() || !lk_lt_modelopt()) return;
  for (k = 0; lk_lt_plant[k][0] >= 0; k++) { if (lk_lt_plant[k][0] == lk_o_room && !lk_lt_pl1) lk_lt_pl0 = k; if (lk_lt_plant[k][0] == lk_o_room) lk_lt_pl1 = k + 1; }
  if (lk_lt_plantopt()) for (k = lk_lt_pl0; k < lk_lt_pl1; k++) {   /* LK_LTPLANT v1: the plant instances first */
    int m = lk_lt_plant[k][1], t; const float *T = lk_lt_pmt[m]; float X = lk_lt_plant[k][2] * 0.25f, Y = lk_lt_plant[k][3] * 0.25f, Z = (float)lk_lt_plant[k][4], R = lk_lt_pmr[m];
    { static int sk[4] = { -1 }; if (sk[0] == -1) { const char *e = getenv("LANDSTALKER_LT_PLANTSKIP"); if (!e || sscanf(e, "%%d,%%d,%%d,%%d", &sk[0], &sk[1], &sk[2], &sk[3]) != 4) sk[0] = -2; }   /* test aid: plants with their foot in cells x0,y0,x1,y1 left out */
      if (sk[0] >= 0 && X >= 16.0f * sk[0] && X < 16.0f * (sk[2] + 1) && Y >= 16.0f * sk[1] && Y < 16.0f * (sk[3] + 1)) continue; }
    for (t = 0; t < lk_lt_pmn[m]; t++) { const float *a = T + 18 * t; float A[3] = { a[0] + X, a[1] + Y, a[2] + Z }, B[3] = { a[6] + X, a[7] + Y, a[8] + Z }, C[3] = { a[12] + X, a[13] + Y, a[14] + Z };
      lk_lt_omtri(A, a + 3, B, a + 9, C, a + 15); }
    for (sy = (int)((Y - R) / 4.0f); sy <= (int)((Y + R) / 4.0f); sy++) for (sx = (int)((X - R) / 4.0f); sx <= (int)((X + R) / 4.0f); sx++) {
      float dx = 4.0f * sx + 2.0f - X, dy = 4.0f * sy + 2.0f - Y;
      if (sx < 0 || sy < 0 || sx >= LK_LT_FN || sy >= LK_LT_FN || dx * dx + dy * dy > R * R || lk_lt_mown[sy][sx]) continue;
      { int gh = lk_lt_gh[sy >> 2][sx >> 2], tk = lk_lt_tk[sy >> 2][sx >> 2]; if (gh > Z + 8.0f && tk != 1 && tk != 2 && !lk_lt_plcell(sx >> 2, sy >> 2) && !(m == LK_LT_PBIG && fabsf(dx) < 32.0f && fabsf(dy) < 32.0f)) continue;
        if (lk_lt_plantlow() && gh != -32768 && gh < Z - 8.0f && tk != 1 && tk != 2 && !lk_lt_plcell(sx >> 2, sy >> 2)) continue; }   /* LK_LTPLANTLOW v1 (user rec_20261126_1827, Kazalt 737: 'bei der kleinen Tanne sind noch Streifen'): nor RAISE a lower floor beside it: the small pine at the 32 terrace's corner (foot 28.9 / 27.9) set the floor-16 sub columns of its circle to 32 = a round bump whose 4 unit staircase rim lit as vertical stripes (+x / +y faces in turn) in the sword glow; test aid LANDSTALKER_LT_PLANTLOW=0 = old */   /* v1: only the plant's ground and its own catalogue blocks, never a wall / house / cliff beside it (room 567: a pine at a cliff hollowed the cliff's columns = a straight light edge); v2: the big round tree also owns its own 4 x 4 collision block (foot = the block's centre, plants.py foot_tree; room 458: the block stood as a 48 high box beside the model, 'Nigels Schatten bricht um wie an einer Wand') */
      lk_lt_mown[sy][sx] = 1; lk_lt_mpg[sy][sx] = 1; lk_lt_mb[sy][sx] = lk_lt_mg[sy][sx] = (int16_t)Z; }
    npl++; nobj++; }
  if (lk_lt_plantopt() && lk_lt_pl1 > lk_lt_pl0) for (cy = 0; cy < 74; cy++) for (cx = 0; cx < 74; cx++) {   /* LK_LTPLANT v2 (2026-11-21, user recording rec_20261120_1940 room 458: a hard
       vertical shadow edge on the path in front of the lower forest): a plant owns only a circle around its foot; a catalogue pine / bush cell (the game's collision
       block of the drawn plants, 48 high on ground 16) with no foot close enough (458 row 36 behind the front row) stayed a box whose top lies over the path in
       the picture and caught the pines' shadow. Every catalogue cell above its plants now gets the ground of the nearest plant within 32 (cell centre). */
    int tk = lk_lt_tk[cy][cx], gh = lk_lt_gh[cy][cx] != -32768 ? lk_lt_gh[cy][cx] : lk_lt_top[cy][cx], q, bz = 0; float bd = 32.0f * 32.0f + 1.0f;   /* a blocked forest cell has no ground (-32768): its drawn top counts */
    if (((tk != 1 && tk != 2) && !lk_lt_plcell(cx, cy)) || gh == -32768) continue;   /* LK_LTPLANTCELL v1: + cells of a data op "plantcells" */
    for (q = lk_lt_pl0; q < lk_lt_pl1; q++) { float dx = lk_lt_plant[q][2] * 0.25f - (16.0f * cx + 8.0f), dy = lk_lt_plant[q][3] * 0.25f - (16.0f * cy + 8.0f), d = dx * dx + dy * dy;
      if (d < bd && lk_lt_plant[q][4] + 8 < gh) { bd = d; bz = lk_lt_plant[q][4]; } }
    if (bd > 32.0f * 32.0f) continue;
    for (sy = 4 * cy; sy < 4 * cy + 4; sy++) for (sx = 4 * cx; sx < 4 * cx + 4; sx++) if (!lk_lt_mown[sy][sx]) { lk_lt_mown[sy][sx] = 1; lk_lt_mpg[sy][sx] = 1; lk_lt_mb[sy][sx] = lk_lt_mg[sy][sx] = (int16_t)bz; nlow++; } }
  if (nlow) printf("plants: room %%d, %%d sub columns of catalogue cells set to their plants' ground (LK_LTPLANT v2)\n", lk_o_room, nlow);
  lk_lt_pgrid();   /* LK_LTPLANT v2: the plants for the figures' sun test (lk_lt_plantvis) */   /* outdoors only: the catalogue (lk_lt_tk) and lathes are built by the outdoor rules and are NOT cleared indoors
     (indoor rooms got the previous outdoor room's 144 trees as phantom models, 2026-11-09 sweep) */
  for (cy = 0; cy < 74; cy++) for (cx = 0; cx < 74; cx++) { int kind = lk_lt_tk[cy][cx]; float top, r, zb, zc, q, X = 16.0f * cx + 8.0f, Y = 16.0f * cy + 8.0f;
    if (kind != 1 && kind != 2) continue;
    top = (float)lk_lt_tt[cy][cx]; r = (float)lk_lt_tr[cy][cx]; zb = (float)lk_lt_tb[cy][cx]; if (r < 1.0f || top <= zb + 2.0f) continue;
    n = 0;
    if (kind == 1) { int i; q = LK_LT_BSQ; zc = top - r * q;   /* bush: stem, then the squashed crown (polar rings) */
      rr[n] = 1.5f; zz[n++] = zb; rr[n] = 1.5f; zz[n++] = zc - r * q;
      for (i = 0; i <= 12; i++) { float th = 3.1415927f * (12 - i) / 12.0f; float rad = r * sinf(th), z = zc - r * q * cosf(th); if (rad < 1.5f && i < 6) rad = 1.5f; rr[n] = rad; zz[n++] = z; } }
    else { int t; zc = zb + 4.0f;   /* pine: stem, then 6 tiers (each from its full radius to 45 %%), tip */
      rr[n] = 1.5f; zz[n++] = zb; rr[n] = 1.5f; zz[n++] = zc;
      for (t = 0; t < 6; t++) { float f0 = t / 6.0f, f1 = (t + 1) / 6.0f, z0 = zc + f0 * (top - zc), z1 = zc + f1 * (top - zc), R0 = r * (1.0f - t / 6.0f);
        if (!lk_lt_pinet()) { R0 = r * (1.0f - f0); rr[n] = R0; zz[n++] = z0; continue; }
        rr[n] = R0; zz[n++] = z0; rr[n] = R0 * 0.45f; zz[n++] = z1 - 0.01f; }
      rr[n] = 0.0f; zz[n++] = top; }
    if (!lk_lt_plnear(X, Y, zb, 40.0f) && !lk_lt_plunder(cx, cy)) { lk_lt_omlathe(X, Y, rr, zz, n); nobj++; if (lk_lt_pl1 > lk_lt_pl0 && getenv("LANDSTALKER_LT_PLANTDBG")) printf("plants: room %%d kept lathe kind %%d cell %%d,%%d top %%.0f base %%.0f r %%.0f\n", lk_o_room, kind, cx, cy, top, zb, r); }   /* LK_LTPLANT v1: a plant within 40 (2.5 cells) = the drawn plants own this place: the catalogue also marks the cells BEHIND a pine row whose top block is a crown in front (room 425 rows 15 / 16: no pine of their own) */
    for (sy = 4 * cy; sy < 4 * cy + 4; sy++) for (sx = 4 * cx; sx < 4 * cx + 4; sx++) if (!lk_lt_mown[sy][sx]) { lk_lt_mown[sy][sx] = 1; lk_lt_mb[sy][sx] = lk_lt_mg[sy][sx] = (int16_t)zb; } }
  for (k = 0; k < lk_lt_npx; k++) { const lk_lt_proxy *P = &lk_lt_px[k]; int i, hgt = P->ridge - P->z0;   /* lathe trees */
    if (P->type != 3 || hgt < 2 || hgt > 96) continue;
    n = 0; rr[n] = 0.0f; zz[n++] = (float)P->z0;
    for (i = 0; i < hgt && n < 198; i++) { rr[n] = (float)lk_lt_prof[k][i]; zz[n++] = (float)(P->z0 + i) + 0.5f; }
    rr[n] = 0.0f; zz[n++] = (float)P->ridge;
    if (!lk_lt_plnear((float)P->x0, (float)P->y0, (float)P->z0, 24.0f)) { lk_lt_omlathe((float)P->x0, (float)P->y0, rr, zz, n); nobj++; if (lk_lt_pl1 > lk_lt_pl0 && getenv("LANDSTALKER_LT_PLANTDBG")) printf("plants: room %%d kept lathe tree at %%d,%%d z %%d..%%d\n", lk_o_room, P->x0, P->y0, P->z0, P->ridge); }   /* LK_LTPLANT v1 */
    for (sy = 0; sy < LK_LT_FN; sy++) for (sx = 0; sx < LK_LT_FN; sx++) if (lk_lt_fp[sy][sx] == k + 1 && !lk_lt_mown[sy][sx]) { lk_lt_mown[sy][sx] = 1; lk_lt_mb[sy][sx] = lk_lt_mg[sy][sx] = P->z0; } }
  if (lk_lt_omover) { printf("object models: room %%d needs more than %%d triangles, off here\n", lk_o_room, LK_LT_OMMAX); lk_lt_omn = 0; }
  if (lk_lt_omn) { lk_lt_nmodel++; printf("object models: room %%d, %%d objects (%%d plant models, LK_LTPLANT v1), %%d triangles\n", lk_o_room, nobj, npl, lk_lt_omn); } }
static void lk_lt_roombuild(void) {   /* LK_LTROOM v1: the box model of the current indoor room (after the thin column pruning) */
  static int16_t H[LK_LT_FN + 2][LK_LT_FN + 2]; static uint8 vis[LK_LT_FN][LK_LT_FN]; int sx, sy, x0, nown = 0; const int VZ = -40;
  struct timespec t0; lk_lt_rmn = 0; lk_lt_rmover = 0; lk_lt_mgen++;   /* LK_GLOBJ v1: the generated meshes change: the GPU uploads them again */
  lk_lt_objbuild();   /* LK_LTOBJ v1: trees / bushes first (their sub columns become hand-model owned) */
  if (!lk_lt_modelopt() || !lk_lt_roomopt(lk_o_room) || lk_lt_nslab || (lk_lt_sun && !lk_lt_modelout())) return;   /* outdoors too (user 2026-11-08: 'genauso fuer Aussenraeume ... diesen einen Weg') */
  clock_gettime(CLOCK_MONOTONIC, &t0);
  #define LK_RMH(x, y) H[(y) + 1][(x) + 1]
  #define LK_RMT(x, y) (lk_lt_mown[y][x] && !lk_lt_mpg[y][x])   /* no top here: a hand model brings its own (LK_LTPLANT v3: not a plant) */
  for (sy = -1; sy <= LK_LT_FN; sy++) for (sx = -1; sx <= LK_LT_FN; sx++) { int h = -32768;
    if (sx >= 0 && sy >= 0 && sx < LK_LT_FN && sy < LK_LT_FN) {
      if (lk_lt_mown[sy][sx]) h = lk_lt_mg[sy][sx];   /* a hand-made model: its ground (the model itself has its own mesh) */
      else if (lk_lt_sun) h = lk_lt_fhmax > -32768 ? lk_lt_vg[sy][sx] : lk_lt_top[sy >> 2][sx >> 2];   /* outdoors: what the room's view ray sees: with objects the fine ray's ground (lk_lt_horizon: game heights, small
         objects flattened; the objects stay the field's, kind 3), without objects the cell ray's heights (lk_lt_top) */
      else if (lk_lt_thin[sy >> 2][sx >> 2] > -32768) h = lk_lt_thin[sy >> 2][sx >> 2];   /* a thin pillar under a flame: the floor around it (as the light sees it) */
      else h = lk_lt_ifh(sx, sy, 0); }
    LK_RMH(sx, sy) = (int16_t)h; }
  memset(vis, 0, sizeof vis);
  for (sy = 0; sy < LK_LT_FN; sy++) for (sx = 0; sx < LK_LT_FN; sx++) { int h = LK_RMH(sx, sy), x1 = sx, y1 = sy, ok = 1, i;   /* tops: greedy rectangles of equal height (x first, then y) */
    if (h == -32768 || LK_RMT(sx, sy) || vis[sy][sx]) continue;   /* LK_LTPLANT v3 (2026-11-21, room 458): a plant column keeps its ground top (else the GPU marched the old 48 high forest block there: a hard vertical shadow edge on the path) */
    while (x1 + 1 < LK_LT_FN && LK_RMH(x1 + 1, sy) == h && !LK_RMT(x1 + 1, sy) && !vis[sy][x1 + 1]) x1++;
    while (ok && y1 + 1 < LK_LT_FN) { for (i = sx; i <= x1; i++) if (LK_RMH(i, y1 + 1) != h || LK_RMT(i, y1 + 1) || vis[y1 + 1][i]) { ok = 0; break; } if (ok) y1++; }
    { int a2, b2; for (b2 = sy; b2 <= y1; b2++) for (a2 = sx; a2 <= x1; a2++) vis[b2][a2] = 1; }
    { float z = (float)h, X0 = 4.0f * sx, X1 = 4.0f * (x1 + 1), Y0 = 4.0f * sy, Y1 = 4.0f * (y1 + 1), a[3] = { X0, Y0, z }, b[3] = { X1, Y0, z }, c[3] = { X1, Y1, z }, d[3] = { X0, Y1, z }; lk_lt_rmquad(a, b, c, d, 0.0f, 0.0f, 1.0f); } }
  for (x0 = -1; x0 < LK_LT_FN; x0++) for (sy = 0; sy < LK_LT_FN; ) {   /* walls on the boundary x = 4 (x0 + 1) between sub columns x0 and x0 + 1, runs along y */
    int a = LK_RMH(x0, sy), b = LK_RMH(x0 + 1, sy), y1 = sy, lo, hi; float X, n;
    if (a == -32768 && b == -32768) { sy++; continue; } if (a == -32768) a = VZ; if (b == -32768) b = VZ; if (a == b) { sy++; continue; }
    while (y1 + 1 < LK_LT_FN) { int a2 = LK_RMH(x0, y1 + 1), b2 = LK_RMH(x0 + 1, y1 + 1); if (a2 == -32768 && b2 == -32768) break; if (a2 == -32768) a2 = VZ; if (b2 == -32768) b2 = VZ; if (a2 != a || b2 != b) break; y1++; }
    lo = a < b ? a : b; hi = a < b ? b : a; X = 4.0f * (x0 + 1); n = a > b ? 1.0f : -1.0f;
    { float Y0 = 4.0f * sy, Y1 = 4.0f * (y1 + 1), p[3] = { X, Y0, (float)lo }, q[3] = { X, Y1, (float)lo }, r[3] = { X, Y1, (float)hi }, t[3] = { X, Y0, (float)hi }; lk_lt_rmquad(p, q, r, t, n, 0.0f, 0.0f); }
    sy = y1 + 1; }
  { int y0; for (y0 = -1; y0 < LK_LT_FN; y0++) for (sx = 0; sx < LK_LT_FN; ) {   /* walls on the boundary y = 4 (y0 + 1), runs along x */
    int a = LK_RMH(sx, y0), b = LK_RMH(sx, y0 + 1), x1 = sx, lo, hi; float Y, n;
    if (a == -32768 && b == -32768) { sx++; continue; } if (a == -32768) a = VZ; if (b == -32768) b = VZ; if (a == b) { sx++; continue; }
    while (x1 + 1 < LK_LT_FN) { int a2 = LK_RMH(x1 + 1, y0), b2 = LK_RMH(x1 + 1, y0 + 1); if (a2 == -32768 && b2 == -32768) break; if (a2 == -32768) a2 = VZ; if (b2 == -32768) b2 = VZ; if (a2 != a || b2 != b) break; x1++; }
    lo = a < b ? a : b; hi = a < b ? b : a; Y = 4.0f * (y0 + 1); n = a > b ? 1.0f : -1.0f;
    { float X0 = 4.0f * sx, X1 = 4.0f * (x1 + 1), p[3] = { X0, Y, (float)lo }, q[3] = { X1, Y, (float)lo }, r[3] = { X1, Y, (float)hi }, t[3] = { X0, Y, (float)hi }; lk_lt_rmquad(p, q, r, t, 0.0f, n, 0.0f); }
    sx = x1 + 1; } }
  if (lk_lt_rmover) { printf("room model: room %%d needs more than %%d triangles, off here\n", lk_o_room, LK_LT_RMMAX); lk_lt_rmn = 0; return; }
  if (!lk_lt_rmn) return;
  { const char *e = getenv("LANDSTALKER_LT_ROOMOWN"); if (e && !atoi(e)) goto rmnoown; }   /* test aid: =0 the model without ownership marks */
  for (sy = 0; sy < LK_LT_FN; sy++) for (sx = 0; sx < LK_LT_FN; sx++) if (!lk_lt_mown[sy][sx] && LK_RMH(sx, sy) != -32768) {
    lk_lt_mown[sy][sx] = lk_lt_sun ? (lk_lt_fhmax == -32768 || (lk_lt_vt[sy][sx] == lk_lt_vg[sy][sx] && !lk_lt_fo[sy][sx]) ? 2 : 3) : lk_lt_thin[sy >> 2][sx >> 2] == -32768 ? 2 : 3; lk_lt_mb[sy][sx] = lk_lt_mg[sy][sx] = LK_RMH(sx, sy); nown++; }   /* kind 2: a generated box column, not floating, its ground = its top;
       kind 3: a thin pillar's cell indoors / a sub column under an object outdoors (house, crown: the model has the ground, the GPU view ray asks the field: layer A pixels sit on the object) */
  rmnoown: lk_lt_nmodel++;
  printf("room model: room %%d, %%d triangles, %%d sub columns owned, %%.2f ms\n", lk_o_room, lk_lt_rmn, nown, lk_sm_ms_since(&t0));   /* one line per room load (load time check) */
  { const char *e = getenv("LANDSTALKER_LT_ROOMOBJ"); if (e && *e) { char pth[600]; FILE *f; int i; snprintf(pth, sizeof pth, "%%s_%%d.obj", e, lk_o_room); f = fopen(pth, "w");   /* test aid: the box model as OBJ (game units, z up) */
      if (f) { fprintf(f, "# Project-Friday room %%d box model (LK_LTROOM v1), game units, z up; derived from the ROM: never commit\n", lk_o_room);
        for (i = 0; i < 3 * lk_lt_rmn; i++) fprintf(f, "v %%g %%g %%g\n", lk_lt_rmt[6 * i] + 2.0f * LK_LT_RMEPS, lk_lt_rmt[6 * i + 1] + LK_LT_RMEPS, lk_lt_rmt[6 * i + 2]);
        for (i = 0; i < lk_lt_rmn; i++) fprintf(f, "f %%d %%d %%d\n", 3 * i + 1, 3 * i + 2, 3 * i + 3); fclose(f); } } }
  #undef LK_RMH
}
static void lk_lt_newroom(void) {   /* (v8 MT: waits for the light worker first: it reads everything rebuilt here) */   /* height map + lights of the current room */
  int x, y, k; static uint8 seen[152][304];
  lk_lt_free(); lk_lt_nl = 0; lk_lt_zmax = 0; memset(lk_lt_l, 0, sizeof lk_lt_l); memset(lk_dn_ldoor, 0, sizeof lk_dn_ldoor);   /* LK_LTLDOORCLR v1 (user 2026-11-19 rec_20261119_1016, Swamp Shrine room 5 statue y 31.03: 'keinen Schatten'): the door-light flags of the previous room (Gumi: light 5 was a door light) stayed on the new room's lights = that statue flame cast no figure shadow (lk_lt_pair cleared); only the window / door light paths set them */   /* LK_LTWIDE v2: every light starts small (hw 0) */
  for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int w = UW(0xFFD192 + 148 * y + 2 * x); lk_lt_top[y][x] = (int16_t)(w == 0x4000 ? -32768 : 16 * ((w >> 8) & 15)); if (w != 0x4000 && lk_lt_top[y][x] > lk_lt_zmax) lk_lt_zmax = lk_lt_top[y][x]; }
  memcpy(lk_lt_gh, lk_lt_top, sizeof lk_lt_gh); lk_lt_fhmax = -32768; lk_lt_nc = 0; memset(lk_lt_obj, 0, sizeof lk_lt_obj);
  { static uint8 done[74][74]; static int16_t st[16][2]; memset(done, 0, sizeof done);   /* thin columns (lk_lt_thin) */
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) lk_lt_thin[y][x] = -32768;
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int w = UW(0xFFD192 + 148 * y + 2 * x), h = lk_lt_top[y][x], n = 0, m, ok = 1, gnd = -32768;
      if (done[y][x] || w == 0x4000 || h <= 0) continue;
      st[n][0] = (int16_t)x; st[n][1] = (int16_t)y; n++; done[y][x] = 1;
      for (m = 0; m < n && ok; m++) { int d, cx = st[m][0], cy = st[m][1]; static const int dd[4][2] = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} };
        for (d = 0; d < 4; d++) { int nx = cx + dd[d][0], ny = cy + dd[d][1], t; if (nx < 0 || ny < 0 || nx >= 74 || ny >= 74) { ok = 0; break; }
          t = lk_lt_top[ny][nx];
          if (t == h) { int w2 = UW(0xFFD192 + 148 * ny + 2 * nx);   /* same height: the same column only with the same blocked flag (room 87: walkable pillar cells of height 5 in front of a blocked wall of height 5) */
            if (((w2 >> 8) & 0x60) != ((w >> 8) & 0x60)) continue;
            if (done[ny][nx]) { int q2, mine = 0; for (q2 = 0; q2 < n; q2++) if (st[q2][0] == nx && st[q2][1] == ny) mine = 1; if (mine) continue; ok = 0; break; }   /* 2026-11-07: a cell of an EARLIER flood
               (one that grew too big = a wall) joins this one: the end piece of a long wall is no column (room 86: wall x 38 rows 22..28, the last two cells were 'thin' beside a torch) */
            if (n >= 4) { ok = 0; break; } done[ny][nx] = 1; st[n][0] = (int16_t)nx; st[n][1] = (int16_t)ny; n++; continue; }
          if (t == -32768 || t > h) continue;   /* a void gap (stairwell, room 55) or a higher wall behind it: still a pillar (only columns that CARRY a flame stay thin, below) */
          if (t > gnd) gnd = t; } }
      if (ok && gnd > -32768 && !(getenv("LANDSTALKER_LT_THIN") && atoi(getenv("LANDSTALKER_LT_THIN")) == 0)) for (m = 0; m < n; m++) lk_lt_thin[st[m][1]][st[m][0]] = (int16_t)gnd; } }   /* test aid: LANDSTALKER_LT_THIN=0 switches the rule off */
  lk_lt_sun = lk_lt_sunp() && lk_lt_isout(lk_o_room);   /* v5 */
  lk_dn_cancel();   /* LK_DAYNIGHT v1 */
  lk_lt_key = 0; if (lk_lt_sun) lk_lt_sunset();   /* v8: lk_lt_sd may hold the key light of the room before */
  if (lk_lt_dbg == 1 && lk_lt_sun) printf("sun: room %%d az %%.0f el %%.0f dir %%.2f %%.2f %%.2f\n", lk_o_room, lk_lt_azd, lk_lt_eld, lk_lt_sd[0], lk_lt_sd[1], lk_lt_sd[2]);
  lk_lt_aor = !lk_lt_sun && lk_lt_aoopt() && lk_o_room >= 0 && !lk_lt_isout(lk_o_room) && !(lk_o_room >= 139 && lk_o_room <= 143) && lk_o_room != 148;   /* v8: indoors, not the intro */
  memset(lk_lt_vw, 0, sizeof lk_lt_vw); lk_lt_zref = -32768;
  if (lk_lt_aor) { int hist[16] = { 0 }, m, ok, best = 0;
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int w = UW(0xFFD192 + 148 * y + 2 * x);
      if (w != 0x4000 && !((w >> 8) & 0x60)) hist[(w >> 8) & 15]++;   /* walkable cell */
      if (lk_lt_top[y][x] != -32768) continue;
      for (ok = 1, m = 1; m <= 8 && x - m >= 0; m++) if (lk_lt_top[y][x - m] != -32768) { ok = 0; break; } if (ok && lk_lt_vwnear()) { for (ok = 0, m = 1; m <= 8 && x + m < 74; m++) if (lk_lt_top[y][x + m] != -32768) { ok = 1; break; } } if (ok) lk_lt_vw[y][x] |= 1;
      for (ok = 1, m = 1; m <= 8 && y - m >= 0; m++) if (lk_lt_top[y - m][x] != -32768) { ok = 0; break; } if (ok && lk_lt_vwnear()) { for (ok = 0, m = 1; m <= 8 && y + m < 74; m++) if (lk_lt_top[y + m][x] != -32768) { ok = 1; break; } } if (ok) lk_lt_vw[y][x] |= 2; }
      /* 2026-11-08 FRONT VOID (user: cave floor rims 246 / 250 / 242 / 162, 'dunkles Band am vorderen Bodenrand'): a back wall must also have the ROOM on its near side (a room cell within 8 at +x / +y);
         before, every void cell with nothing at -x counted, also the black IN FRONT of the room (row y = 33 of room 250), so the key light (from -x / +y) and the room light AO met a wall
         right in front of the floor's front edge = a hard dark band along it.  Test aid LANDSTALKER_LT_VWNEAR=0 = old */
    { static uint8 v2[74][74]; memcpy(v2, lk_lt_vw, sizeof v2);   /* a back wall is WIDE: >= 4 such void cells in a row along the wall (a water channel running to the room edge is narrow, room 185) */
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int a, r;
        if (v2[y][x] & 1) { for (r = 1, a = y - 1; a >= 0 && (v2[a][x] & 1); a--) r++; for (a = y + 1; a < 74 && (v2[a][x] & 1); a++) r++; if (r < 4) lk_lt_vw[y][x] &= (uint8)~1; }
        if (v2[y][x] & 2) { for (r = 1, a = x - 1; a >= 0 && (v2[y][a] & 2); a--) r++; for (a = x + 1; a < 74 && (v2[y][a] & 2); a++) r++; if (r < 4) lk_lt_vw[y][x] &= (uint8)~2; } } }
    for (m = 1; m < 16; m++) if (hist[m] > hist[best]) best = m;
    if (hist[best] > 0) lk_lt_zref = 16 * best; }
  if ((lk_lt_sun || (lk_lt_aor && lk_lt_invin())) && !(getenv("LANDSTALKER_LT_INVIS") && atoi(getenv("LANDSTALKER_LT_INVIS")) == 0)) { static int16_t dn2[74][74]; int ni = 0;   /* 2026-11-08: indoors too (18 rooms: ships 493..497, 192, 125, 408 ...: a 240 high invisible wall = dark boxes); LANDSTALKER_LT_INVIN=0 = outdoors only */   /* 2026-11-07 INVISIBLE BARRIERS outdoors (GitHub issue #14,
       room 483 north of Destel: 'out of place looking environmental shadow'): height map word $4Fxx = blocked + height 15 (240 units, taller than the screen) marks the invisible walls at a
       room's edge (483: x 21..23, y 50..60, nothing drawn there); they cast huge shadows with hard edges and no visible caster.  Our copy: such a cell takes the highest height of its
       non-barrier neighbours, BEFORE the water rule (a painted void cell beside a barrier became a 'water floor' at 232 = an invisible block, room 483 front edge).  Test aid LANDSTALKER_LT_INVIS=0 */
    memcpy(dn2, lk_lt_top, sizeof dn2);
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int w = UW(0xFFD192 + 148 * y + 2 * x), m = -32768, a, b2; if (w == 0x4000 || (w >> 8) != 0x4F) continue;
      for (b2 = y - 1; b2 <= y + 1; b2++) for (a = x - 1; a <= x + 1; a++) { int w2; if (a < 0 || b2 < 0 || a >= 74 || b2 >= 74) continue; w2 = UW(0xFFD192 + 148 * b2 + 2 * a);
        if (w2 == 0x4000 || (w2 >> 8) == 0x4F || lk_lt_top[b2][a] == -32768) continue; if (lk_lt_top[b2][a] > m) m = lk_lt_top[b2][a]; }
      if (!lk_lt_sun) { int U = 16 * (x - y) + 1184, V0 = 8 * (x + y) + 8 - (m == -32768 ? 0 : m), v, na = 0, pal, pr; for (v = V0 - 64; v < V0 - 16; v++) if (v >= 0 && lk_o_fetch(lk_o_pa, U, v, &pal, &pr, 0)) na++;
        if (na >= 24) continue; }   /* 2026-11-08 indoors: a barrier with a FOREGROUND object drawn above it stays (ship 493: the mast and the sail stand on the barrier row; voiding it put hard shadow facets on the sail) */
      dn2[y][x] = lk_lt_invmode() == 1 ? (int16_t)(m == -32768 ? 0 : m) : (int16_t)-32768; ni++; }   /* 2026-11-07 later (user: 'generell Raeume pruefen', room 524): a WIDE barrier area (524: 14 x 11 cells over the
         painted water) got its ring at the neighbours' heights and its inside at 0 = invisible walls in the water; now a barrier is VOID for the light: the water rule fills it where water is painted,
         unpainted (black) barriers stay void; LANDSTALKER_LT_INVIS=1 = the first version (neighbour heights) */
    memcpy(lk_lt_top, dn2, sizeof dn2);
    if (lk_lt_dbg == 1 && ni) printf("invisible barriers: room %%d, %%d cells lowered\n", lk_o_room, ni); }
  if (lk_lt_sun && lk_lt_archfill()) { static int16_t ag[74][74]; int na = 0, ax;   /* 2026-11-08 ARCH GAPS outdoors (user: 'generell Raeume pruefen', room 486 'harte dunkle Balken'): a THIN tall wall
       (<= 2 cells thick, >= 160 high: 486 x 43..44 at 240) with a 1..3 cell gap far below its top (void or a passage floor) = a drawn arch (open below, wall above); the light saw a slot up to the wall top whose inner face lay in the
       shadow of the next wall part = a hard dark bar.  Our copy: the gap is filled to the wall height (like the door niches); test aid LANDSTALKER_LT_ARCHFILL=0 */
    memcpy(ag, lk_lt_top, sizeof ag);
    for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int t0 = lk_lt_top[y][x]; if (t0 >= 64) continue;
      for (ax = 0; ax < 2; ax++) { int dx = ax == 0, dy = ax == 1, d, ha = -32768, hb = -32768, da = 0, db = 0, t, k, thin = 1, lo = t0;   /* ax 0: the wall runs along x, ax 1: along y */
        for (d = 1; d <= 3; d++) { int cx = x - d * dx, cy = y - d * dy; if (cx < 0 || cy < 0) break; t = lk_lt_top[cy][cx]; if (t >= 160) { ha = t; da = d; break; } if (t > lo) lo = t; }
        for (d = 1; d <= 3; d++) { int cx = x + d * dx, cy = y + d * dy; if (cx >= 74 || cy >= 74) break; t = lk_lt_top[cy][cx]; if (t >= 160) { hb = t; db = d; break; } if (t > lo) lo = t; }
        if (ha < 160 || ha != hb || da + db - 1 > 3 || lo > ha - 96) continue;   /* the gap (void, or a passage floor: 486 $00 cells at 0 under the arch) lies far below the wall top */
        for (k = 0; k < 2 && thin; k++) { int ex = k ? x + db * dx : x - da * dx, ey = k ? y + db * dy : y - da * dy, n = 1;   /* the wall ends: thickness across the wall <= 2 */
          for (d = 1; d <= 3; d++) { int cx = ex - d * dy, cy = ey - d * dx; if (cx < 0 || cy < 0 || lk_lt_top[cy][cx] != ha) break; n++; }
          for (d = 1; d <= 3; d++) { int cx = ex + d * dy, cy = ey + d * dx; if (cx >= 74 || cy >= 74 || lk_lt_top[cy][cx] != ha) break; n++; }
          if (n > 2) thin = 0; }
        if (thin) { int q, own = 0; for (q = 0; lk_lt_corr[q].room >= 0; q++) { const int16_t *a = lk_lt_corr[q].a;   /* v9: a gap under a data shape with "air" (op mesh: its arch as a slab) stays open */
            if (lk_lt_corr[q].room == lk_o_room && lk_lt_corr[q].op == 5 && a[5] && x >= a[0] && x <= a[2] && y >= a[1] && y <= a[3]) own = 1; }
          if (!own) { ag[y][x] = (int16_t)ha; na++; } break; } } }
    memcpy(lk_lt_top, ag, sizeof ag);
    if (lk_lt_dbg == 1 && na) printf("arch gaps: room %%d, %%d cells filled\n", lk_o_room, na); }
  memset(lk_lt_wat, 0, sizeof lk_lt_wat);
  if (lk_lt_sun || lk_lt_aor) { int pass, ch = 1, nw = 0, inwl; static int16_t org[74][74];   /* v8: also indoors (room light): painted water beside a walkway was void = an endless wall down = a dark box on the water (room 185, lightedges) */
    memcpy(org, lk_lt_top, sizeof org);
    /* proxies: WATER = a void cell whose picture is painted (river, pond): a floor 8 below its lowest neighbour (user: 'Nigels Schatten biegt sich am Fluss auf als waere das eine Wand');
       our copy only (lk_lt_top / lk_lt_gh), unpainted void (the black outside) stays void */
    { int a3, b4; inwl = 32767; for (b4 = 0; b4 < 74; b4++) for (a3 = 0; a3 < 74; a3++) if (org[b4][a3] != -32768 && org[b4][a3] < inwl) inwl = org[b4][a3]; inwl = inwl == 32767 || lk_lt_sun ? -1 : (inwl - 8 < 0 ? 0 : inwl - 8); }
    { int q, xx, yy; for (yy = 0; yy < 74; yy++) for (xx = 0; xx < 74; xx++) lk_lt_fmesh[yy][xx] = -32768;   /* LK_LTFILLMESH v1 (user 2026-11-22, Mercator docks 641: 'komische dunkle Streifen im Wasser' beside the log hut): outdoors the cells of a hand
         model's rectangle (data op mesh) hold only the game's COLLISION (the hut's stilts: blocked 128 / 144), the model is their shape: the painted water around them must not inherit that height
         (it did: a diamond of water cells at 128 = an invisible block whose sides striped the water in the afternoon sun).  They pass on the rectangle's GROUND instead (v1 first skipped them:
         416 painted cells in front of the castle 31 stayed void).  OPT-IN per mesh op ("fill_ground": true): globally it changed 24 outdoor rooms (survey 2026-11-22, HANDOFF 0a514), to be checked after 2.0 */
      if (lk_lt_sun && lk_lt_fillmesh()) for (q = 0; lk_lt_fillg[q][0] >= 0; q++) if (lk_lt_fillg[q][0] == lk_o_room) { const int16_t *a = lk_lt_fillg[q] + 1; int g = a[4];
        if (g == -999) { g = 32767; for (yy = a[1] - 1; yy <= a[3] + 1; yy++) for (xx = a[0] - 1; xx <= a[2] + 1; xx++) if ((yy < a[1] || yy > a[3] || xx < a[0] || xx > a[2]) && xx >= 0 && yy >= 0 && xx < 74 && yy < 74 && lk_lt_top[yy][xx] != -32768 && lk_lt_top[yy][xx] < g) g = lk_lt_top[yy][xx];
          if (g == 32767) g = 0; }
        for (yy = a[1]; yy <= a[3]; yy++) for (xx = a[0]; xx <= a[2]; xx++) if (xx >= 0 && yy >= 0 && xx < 74 && yy < 74 && (lk_lt_fmesh[yy][xx] == -32768 || g < lk_lt_fmesh[yy][xx])) lk_lt_fmesh[yy][xx] = (int16_t)g; } }
    for (pass = 0; pass < 12 && ch; pass++) { static int16_t nh[74][74]; ch = 0;
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int m = 9999, a, b2, U, V, pal, pr, wo = 0, iw = 0; nh[y][x] = lk_lt_top[y][x];
        if (lk_lt_top[y][x] != -32768) continue;
        if (!lk_lt_sun) { int e1 = 0, e2 = 0, e3 = 0, e4 = 0, d;   /* v8 indoors: never a back wall void, and only between room cells (a channel / pool INSIDE the room): room cells within 8 on both sides along x or along y, else a front edge wall (painted down into the black) would become a floor */
          if (lk_lt_vw[y][x]) continue;
          if (!lk_lt_watdoor()) for (d = 1; d <= 8; d++) { if (x - d >= 0 && org[y][x - d] != -32768) e1 = 1; if (x + d < 74 && org[y][x + d] != -32768) e2 = 1; if (y - d >= 0 && org[y - d][x] != -32768) e3 = 1; if (y + d < 74 && org[y + d][x] != -32768) e4 = 1; }
          else { int dd, k4; for (k4 = 0; k4 < 4; k4++) { int sx = k4 == 0 ? -1 : k4 == 1 ? 1 : 0, sy = k4 == 2 ? -1 : k4 == 3 ? 1 : 0, hit = 0;   /* LK_LTWATDOOR v1 (user 2026-11-18, Swamp Shrine room 19: 'harte Schattenkante oben links rechts der Tuer'): the FIRST room cell in each direction counts, and not when it is a DOOR cell (floor type 01..04 / 06): the void wall cells (18,19..20) between the exit door (17,19..20, type 04; its $2200 cells 16,19..20 behind) and the room were an inner 'channel' at 24 = a slot through the drawn wall: the view rays of the lower wall found its floor = a dark box with hard edges.  LANDSTALKER_LT_WATDOOR=0 = old */
              for (dd = 1; dd <= 8; dd++) { int xx = x + sx * dd, yy = y + sy * dd; if (xx < 0 || yy < 0 || xx >= 74 || yy >= 74) break; if (org[yy][xx] != -32768) { hit = !lk_lt_isdoorft(xx, yy); break; } }
              if (hit) { if (k4 == 0) e1 = 1; else if (k4 == 1) e2 = 1; else if (k4 == 2) e3 = 1; else e4 = 1; } } }
          if (lk_lt_dbg == 1 && !pass && !((e1 && e2) || (e3 && e4))) { int f1 = 0, f2 = 0, f3 = 0, f4 = 0; for (d = 1; d <= 8; d++) { if (x - d >= 0 && org[y][x - d] != -32768) f1 = 1; if (x + d < 74 && org[y][x + d] != -32768) f2 = 1; if (y - d >= 0 && org[y - d][x] != -32768) f3 = 1; if (y + d < 74 && org[y + d][x] != -32768) f4 = 1; } if ((f1 && f2) || (f3 && f4)) printf("water door: room %%d cell %%d,%%d stays void (a door cell behind it)\n", lk_o_room, x, y); }
          if (!((e1 && e2) || (e3 && e4))) { if (!pass) { if (!lk_lt_inwat() || inwl < 0) continue; iw = 1; } else wo = 1; } }   /* 2026-11-08 iw: an open edge cell indoors may still be WATER (ship rooms 493..497: the sea around the ship) */   /* v8: outside that only as a continuation of water found already (the water runs on to the room edge in the picture, room 185), at the water's height */
        { int mb = 0;
        for (b2 = y - 1; b2 <= y + 1; b2++) for (a = x - 1; a <= x + 1; a++) if (a >= 0 && b2 >= 0 && a < 74 && b2 < 74 && lk_lt_top[b2][a] != -32768 && LK_LT_FTOP(a, b2) < m && (!wo || lk_lt_wat[b2][a])) { int w3 = UW(0xFFD192 + 148 * b2 + 2 * a); m = LK_LT_FTOP(a, b2); mb = w3 != 0x4000 && ((w3 >> 8) & 0x40) && (w3 >> 8) != 0x4F; }
        if (m == 9999) continue;
        m = pass == 0 && !(mb && lk_lt_sun && lk_lt_watblk()) ? m - 8 : m; if (m < 0) m = 0; 
        if (pass > 0 && lk_lt_sun && lk_lt_fillcap()) { int a2, b3, g = 32767; for (b3 = y - 3; b3 <= y + 3; b3++) for (a2 = x - 3; a2 <= x + 3; a2++) { int w4; if (a2 < 0 || b3 < 0 || a2 >= 74 || b3 >= 74 || org[b3][a2] == -32768) continue;
            w4 = UW(0xFFD192 + 148 * b3 + 2 * a2); if (w4 != 0x4000 && !((w4 >> 8) & 0x60) && org[b3][a2] < g) g = org[b3][a2]; }
          if (g != 32767 && m > g - 8) m = g - 8 < 0 ? 0 : g - 8; }   /* 2026-11-08 (user rec_20261108_0715, Mercator 632 in front of the church: 'losgeloeste Buschschatten'): a cell that only INHERITS
             the fill (no real neighbour) must not lie above the walkable ground within 3 cells - 8: the yellow house's front wall (blocked 64) is painted into the void, its fill at 64 ran along the whole painted
             grass border at the room's front edge = an invisible 64 high wall that hid the pine shadows next to their trunks; test aid LANDSTALKER_LT_FILLCAP=0 */ }   /* 2026-11-07 (user, room 488: 'spitzer Schatten im Wasser'): beside the game's own WATER (a BLOCKED cell lower than the bank,
           room 488 '$47' at 112 beside paths at 128) the painted water beyond the map is the same surface: no 8 unit step (it cast a long thin shadow along the border); test aid LANDSTALKER_LT_WATBLK=0 */
        if (iw) m = inwl;   /* the room's water level: below its lowest cell */
        U = 16 * (x - y) + 1184; V = 8 * (x + y) + 8 - m;
        if (!lk_o_fetch(lk_o_pb, U, V, &pal, &pr, 0) && !lk_o_fetch(lk_o_pa, U, V, &pal, &pr, 0) && !(lk_lt_sun && !iw && !wo && m == 0 && lk_lt_edgefill() && lk_lt_cellpaint(x, y, m) >= 12)) continue;   /* LK_LTEDGEFILL v1 */
        if (iw && !lk_lt_wtile(U, V)) continue;   /* only where an animated water tile is drawn (else a front edge wall painted into the black would become a floor) */
        nh[y][x] = (int16_t)m; lk_lt_wat[y][x] = 1; ch = 1; nw++; }
      memcpy(lk_lt_top, nh, sizeof nh); }
    if (lk_lt_sun && lk_lt_invmode() == 2) { static uint8 sn[74][74]; static uint8 st2[5476][2]; int nm = 0;   /* 2026-11-07 later (room 524): a WIDE barrier area ($4F, void for the light: 524 14 x 11 cells) over painted
         water was filled from its borders, each border cell at its own neighbour - 8: the fronts met in steps = walls in the water.  A painted area (8-connected) that holds >= 24 barrier cells is
         FLAT: it takes its lowest height.  Not for every painted area (the drawn cliff faces of room 470 went onto a deep floor = a dark band) nor for a few barrier cells (486: 9 cells in a
         painted area of 440; the arch gaps are filled before the water rule) */
      memset(sn, 0, sizeof sn);
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int sp = 0, i, lo = 32767, nb4 = 0; if (!lk_lt_wat[y][x] || sn[y][x]) continue;
        sn[y][x] = 1; st2[sp][0] = (uint8)x; st2[sp][1] = (uint8)y; sp++;
        for (i = 0; i < sp; i++) { int cx = st2[i][0], cy = st2[i][1], a, b2; if (lk_lt_top[cy][cx] < lo) lo = lk_lt_top[cy][cx]; if ((UW(0xFFD192 + 148 * cy + 2 * cx) >> 8) == 0x4F) nb4++;
          for (b2 = cy - 1; b2 <= cy + 1; b2++) for (a = cx - 1; a <= cx + 1; a++) if (a >= 0 && b2 >= 0 && a < 74 && b2 < 74 && lk_lt_wat[b2][a] && !sn[b2][a] && sp < 5476) { sn[b2][a] = 1; st2[sp][0] = (uint8)a; st2[sp][1] = (uint8)b2; sp++; } }
        if (nb4 >= 24) for (i = 0; i < sp; i++) if (lk_lt_top[st2[i][1]][st2[i][0]] != lo) { lk_lt_top[st2[i][1]][st2[i][0]] = (int16_t)lo; nm++; } }
      if (lk_lt_dbg == 5 && nm) printf("water: room %%d, %%d cells of painted barrier areas levelled\n", lk_o_room, nm); }
    if (lk_lt_sun && lk_lt_watblk()) { static uint8 sn[74][74]; static uint8 st2[5476][2]; int nu = 0;   /* 2026-11-07 (user, room 488 'spitzer Schatten im Wasser'): a painted water area that touches the game's
         own water (a BLOCKED cell 1..8 units above the fill: room 488 '$47' at 112) is that water: the whole area takes its height (the fill started 8 below a walkable dock at 112 = an 8 unit wall along the dock) */
      memset(sn, 0, sizeof sn);
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int sp = 0, i, lvl = 9999; if (!lk_lt_wat[y][x] || sn[y][x]) continue;
        sn[y][x] = 1; st2[sp][0] = (uint8)x; st2[sp][1] = (uint8)y; sp++;
        for (i = 0; i < sp; i++) { int cx = st2[i][0], cy = st2[i][1], a, b2;
          for (b2 = cy - 1; b2 <= cy + 1; b2++) for (a = cx - 1; a <= cx + 1; a++) { if (a < 0 || b2 < 0 || a >= 74 || b2 >= 74) continue;
            if (lk_lt_wat[b2][a] && !sn[b2][a] && sp < 5476) { sn[b2][a] = 1; st2[sp][0] = (uint8)a; st2[sp][1] = (uint8)b2; sp++; } } }
        for (i = 0; i < sp; i++) { int cx = st2[i][0], cy = st2[i][1], a, b2, h = lk_lt_top[cy][cx];
          for (b2 = cy - 1; b2 <= cy + 1; b2++) for (a = cx - 1; a <= cx + 1; a++) { int w3, t; if (a < 0 || b2 < 0 || a >= 74 || b2 >= 74 || lk_lt_wat[b2][a]) continue;
            w3 = UW(0xFFD192 + 148 * b2 + 2 * a); t = lk_lt_top[b2][a];
            if (w3 != 0x4000 && ((w3 >> 8) & 0x40) && (w3 >> 8) != 0x4F && t != -32768 && t > h && t <= h + 8 && t < lvl) lvl = t; } }
        { int hmin = 32767, nlo = 0; for (i = 0; i < sp; i++) { int h = lk_lt_top[st2[i][1]][st2[i][0]]; if (h < hmin) hmin = h; } for (i = 0; i < sp; i++) if (lk_lt_top[st2[i][1]][st2[i][0]] < lvl - 8) nlo++;
          if (lk_lt_dbg == 5 && lvl != 9999) printf("water: room %%d area of %%d cells (lowest %%d, %%d cells more than 8 below) -> level %%d%%s\n", lk_o_room, sp, hmin, nlo, lvl, nlo && lk_lt_watlvl() ? ": NOT raised" : "");
          if (nlo && lk_lt_watlvl()) lvl = 9999; }   /* LK_LTWATLVL v1 (user 2026-11-19 rec_20261119_1537, Gumi 603: 'Nigel verliert seinen Schatten' on the strip above the river): the area is that
             water only if it lies at most 8 below it everywhere (room 488: all 364 cells 8 below the dock water).  One painted cell beside a blocked cliff (filled without the 8 step) met a blocked
             cell 8 above it, and the whole river (lowest 40) was raised to 96 = an invisible wall over the walkway at 48 (Nigel in its shadow, his own shadow gone); 25 outdoor rooms had such areas
             (2026-11-19 survey: 183 226 429 432 436 447 470 478 484 502 506 525 559 560 565 566 567 571 601..603 632 641 642 644 726); test aid LANDSTALKER_LT_WATLVL=0 = old */
        if (lvl != 9999) for (i = 0; i < sp; i++) if (lk_lt_top[st2[i][1]][st2[i][0]] < lvl) { lk_lt_top[st2[i][1]][st2[i][0]] = (int16_t)lvl; nu++; } }
      if (lk_lt_dbg == 5 && nu) printf("water: room %%d, %%d painted cells raised to the game's water\n", lk_o_room, nu); }
    { int q; memset(lk_lt_dwat, 0, sizeof lk_lt_dwat); lk_lt_dwatroom = lk_o_room; for (q = 0; lk_lt_corr[q].room >= 0; q++) if (lk_lt_corr[q].room == lk_o_room && lk_lt_corr[q].op == 2) { const int16_t *a = lk_lt_corr[q].a;   /* data: water */
        for (y = a[1]; y <= a[3]; y++) for (x = a[0]; x <= a[2]; x++) if (x >= 0 && y >= 0 && x < 74 && y < 74) { lk_lt_top[y][x] = a[4]; lk_lt_wat[y][x] = 1; lk_lt_dwat[y][x] = 1; nw++; } } }
    { static int go = -1; int q; if (go < 0) { const char *e = getenv("LANDSTALKER_LT_GROUND"); go = e ? atoi(e) != 0 : 1; }   /* LK_LTGROUND v1 (user 2026-11-10 'Sockel und Statuen in den Kirchen'):
         the church statue's pedestal stands in cells the game leaves VOID (not walkable): the light saw a wall up to the room top there; data op "ground" gives them their drawn height.
         Only void cells change (the game's own cells stay); test aid LANDSTALKER_LT_GROUND=0 = old */
      if (go) for (q = 0; lk_lt_corr[q].room >= 0; q++) if (lk_lt_corr[q].room == lk_o_room && lk_lt_corr[q].op == 12) { const int16_t *a = lk_lt_corr[q].a;
        for (y = a[1]; y <= a[3]; y++) for (x = a[0]; x <= a[2]; x++) if (x >= 0 && y >= 0 && x < 74 && y < 74 && (lk_lt_top[y][x] == -32768 || (a[5] && lk_lt_groundrep()))) { lk_lt_top[y][x] = a[4]; if (a[5] && lk_lt_groundrep()) { lk_lt_wat[y][x] = 0; lk_lt_dwat[y][x] = 0; }   /* LK_LTDWATDOOR v1: a later ground op is no measured water any more (482 bulge (20,38) keeps the old fill) */   /* replace: a painted water cell becomes solid ground (485: the barrier wall painted as water 0) */ if (a[4] > lk_lt_zmax) lk_lt_zmax = a[4]; } } }
    if ((lk_lt_sun || lk_lt_aor) && !(getenv("LANDSTALKER_LT_DOORFILL") && atoi(getenv("LANDSTALKER_LT_DOORFILL")) == 0)) { static int16_t dn[74][74]; int nd = 0, ax;   /* 2026-11-07 DOOR NICHES outdoors (user rec_20261107_1822,
         room 635: 'das Haus hat einen harten Kanten Schatten ueber der Tuere'): a door is a 1..3 cell niche in the height map that runs up the WHOLE wall (cell 23,31 height 16 in a wall of 112),
         so the wall above the door was a deep slot shaded by its sides = a dark band with hard edges.  Our copy: the niche is filled up to the wall (the door sits flush); test aid LANDSTALKER_LT_DOORFILL=0 */
      memcpy(dn, lk_lt_top, sizeof dn);
      for (y = 1; y < 73; y++) for (x = 1; x < 73; x++) { int h = lk_lt_top[y][x]; if (h == -32768) continue;
        for (ax = 0; ax < 2; ax++) { int fx = ax == 0, fy = ax == 1, sx2 = fy, sy2 = fx, n = 1, d, lo = 9999, ok = 1, bt, ft, vw = 0;   /* ax 0: wall face +x (the niche opens to +x, its sides along y); ax 1: face +y */
          if (lk_lt_dwatroom == lk_o_room && lk_lt_dwat[y][x] && lk_lt_dwatdoor()) break;   /* LK_LTDWATDOOR v1 (2026-11-28 phantom water survey: 465 (41,25), 468 (27,55) (26,56)): a data water cell between two raised neighbours (rock corner / stepped shore) looked like a door niche and was filled back up to the rock = the phantom block the water op removed; doors never stand in measured water */
          bt = lk_lt_top[y - fy][x - fx]; ft = lk_lt_top[y + fy][x + fx];
          if (bt == -32768 && !(!lk_lt_sun && lk_lt_doorin())) continue; if ((bt != -32768 && bt < h + 32) || ft == -32768 || ft > h + 8 || (ft < h - 8 && lk_lt_doorvoid())) continue;   /* LK_LTDOORVOID v1+ (2026-11-15, castle 51..54: the red topped cabinet in a wall alcove, cell 34,23 at 128 above the floor 112, was filled up to the wall like a door = its top lit as the wall): a niche whose floor is RAISED above the floor in front is furniture in an alcove, no door */   /* 2026-11-08 (user: 'der Schatten der ueber die Tueren im Schloss laeuft', room 58): also INDOORS, and there a door may lead into the void behind the wall (the room's exit through the back wall: 58 cells 35..36,16 at 16 in a wall of 96, void behind); test aid LANDSTALKER_LT_DOORIN=0 */
          for (d = 1; ; d++) { int cx = x - d * sx2, cy = y - d * sy2, t = (cx >= 0 && cy >= 0) ? lk_lt_top[cy][cx] : -32768; if (t == h) { if (++n > 3) { ok = 0; break; } continue; } if (t == -32768 && !lk_lt_sun && bt == -32768 && lk_lt_doorvoid()) vw |= 1; else if (t == -32768 || t < h + 32) ok = 0; else if (t < lo) lo = t; break; }
          for (d = 1; ok; d++) { int cx = x + d * sx2, cy = y + d * sy2, t = (cx < 74 && cy < 74) ? lk_lt_top[cy][cx] : -32768; if (t == h) { if (++n > 3) { ok = 0; break; } continue; } if (t == -32768 && !lk_lt_sun && bt == -32768 && lk_lt_doorvoid()) vw |= 2; else if (t == -32768 || t < h + 32) ok = 0; else if (t < lo) lo = t; break; }
          if (ok && (vw == 1 || vw == 2) && lk_lt_doormix()) { int sd = vw == 1 ? 1 : -1, cx = x, cy = y, ft2; do { cx += sd * sx2; cy += sd * sy2; } while (cx >= 0 && cy >= 0 && cx < 74 && cy < 74 && lk_lt_top[cy][cx] == h); ft2 = (cx + fx >= 0 && cy + fy >= 0 && cx + fx < 74 && cy + fy < 74) ? lk_lt_top[cy + fy][cx + fx] : -32768; if (ft2 != -32768 && ft2 >= h + 32) ok = 0; }   /* LK_LTDOORMIX v1 (user 2026-12-06 rec_20261206_0637, Verla mines 252 'komischer Schatten in der Ecke oben' / 263 'bei der Tuere rechts kleiner komischer Schatten'):
             indoors a slot that ends in the VOID on one side and at a TALL cell on the other is the back row of a floor beside a raised block (252 cells 16..17,13 at 16 between the blocked 96 rock and the room edge;
             263 cells 30 / 32,19 at 16 beside the 80 platform; the raised side is a PLATFORM: the cell in front of its end cell is raised too (252: 15,14 at 96; 263: 29,20 at 80); beside a real door the raised end is a wall line with floor in front (castle 108 door 12,19; room 5 cells 24,42..43 beside the 64 pillar base: both keep the fill, without it 108's door went dark and 5's pillar threw a hard band on the wall)), no door: the fill turned those floor cells into wall = small wall blocks on the floor with box shadows.  A real door has wall on both sides
             (both void: room 66; both tall: room 58).  Offline survey (ROM height maps, 2026-12-06): 122 rooms have such cells (many outdoors, where the indoor rule does not run); light pictures of 19 rooms: only 252, 263, 122 (a dark band beside the column gone) and 204 (barely visible) changed.  Test aid LANDSTALKER_LT_DOORMIX=0 = old */
          if (ok && (UW(0xFFD192 + 148 * y + 2 * x) & 0x3F) == 7 && lk_lt_doorpit()) ok = 0;   /* LK_LTDOORPIT v1 (user 2026-11-18, Waterfall Shrine 182: 'als wuerde die Lichtkarte hier einen Boden rendern, wo keiner ist'; 'kann man nicht einfach eine Wand als Wand erklaeren'):
             the game's own FLOOR TYPE (cell word low byte & $3F, ProcessFloorType $00603C) 07 = PIT: a pit is never a door.  182: a 3 cell pit ($0007, height 0) between two walkways at 64 along the back wall looked like a door niche;
             the fill put a floor at 64 over the drawn wall = a lit strip with hard edges.  Offline over all ROM height maps: 49 rooms lose pit cells from the fill (caves / dungeons).  Test aid LANDSTALKER_LT_DOORPIT=0 = old */
          if (ok && !lk_lt_sun && lk_lt_doormesh()) { int sd, q3;   /* LK_LTDOORMESH v1 (2026-11-25, room 722 / 723: a step in the room light on the hearth cloth): indoors a niche whose SIDE (jamb) cell lies in a
             hand-made furniture model's rectangle (data op mesh) is a gap between furniture, no door: 722 cell 21,16 (floor 0) between the hearth (cells 18..20,16) and the bookcase (22,16), both 48 in the
             game's collision with the wall behind, was filled to 48 = a block the drawing does not have; the cloth tip's view rays ended on its top (z 48, open sky AO) instead of the hearth top (30).
             Test aid LANDSTALKER_LT_DOORMESH=0 = old */
            for (sd = -1; sd <= 1 && ok; sd += 2) { int cx = x, cy = y; do { cx += sd * sx2; cy += sd * sy2; } while (cx >= 0 && cy >= 0 && cx < 74 && cy < 74 && lk_lt_top[cy][cx] == h);
              for (q3 = 0; lk_lt_corr[q3].room >= 0; q3++) { const int16_t *a3 = lk_lt_corr[q3].a; if (lk_lt_corr[q3].room == lk_o_room && lk_lt_corr[q3].op == 5 && cx >= a3[0] && cx <= a3[2] && cy >= a3[1] && cy <= a3[3]) { ok = 0; break; } } } }
          if (ok && vw) { dn[y][x] = -32768; nd++; }   /* LK_LTDOORVOID v1 (user 2026-11-15, room 66: 'harte Kante im Schatten' at the big door): indoors the walls are VOID cells; a door slot of 1..3 floor-high cells in such a wall with void behind (room 66 cells 16..17,12: $2000 blocked, height 0) was a slot through the whole wall height = the wall above the door a dark band with hard edges.  The slot becomes void = wall like its sides (test aid LANDSTALKER_LT_DOORVOID=0) */
          else if (ok && lo < 9999) { if (bt != -32768 && bt < lo) lo = bt; if (lo > dn[y][x]) { dn[y][x] = (int16_t)lo; nd++; } } } }
      memcpy(lk_lt_top, dn, sizeof dn);
      if (lk_lt_dbg == 1 && nd) printf("door niches: room %%d, %%d cells filled\n", lk_o_room, nd); }
    { int q, nv = 0; for (q = 0; lk_lt_corr[q].room >= 0; q++) if (lk_lt_corr[q].room == lk_o_room && lk_lt_corr[q].op == 13) { const int16_t *a = lk_lt_corr[q].a;   /* LK_LTVOID v1 (2026-11-19, room 19): data op "void": these cells are WALL for the light (an exit corridor cell behind a drawn wall that the view rays found through the wall gap = a dark box); after the door niche fill */
        for (y = a[1]; y <= a[3]; y++) for (x = a[0]; x <= a[2]; x++) if (x >= 0 && y >= 0 && x < 74 && y < 74 && lk_lt_top[y][x] != -32768) { lk_lt_top[y][x] = -32768; nv++; } }
      if (lk_lt_dbg == 1 && nv) printf("void data: room %%d, %%d cells wall for the light\n", lk_o_room, nv); }
    if (!lk_lt_sun && lk_lt_aor && lk_lt_rimfill()) { static uint8 tcnt[2048]; static int16_t rf[74][74]; int nr = 0;   /* 2026-11-08 FLOOR RIM indoors (user: 'Innenraeume pruefen', rooms 246 / 250 / 242 / 162: a dark band
         with stepped ends along the front edge of floors): many rooms draw their floor one cell further than the last room cell; the light saw the floor's front face going down there.  A void cell
         right in front (+x / +y) of a walkable cell becomes floor at that height when the picture at its would-be top shows a FLOOR TILE of the room (a tile seen >= 3 times at the centres of the
         walkable cells); real side faces (castle) use other tiles.  One cell deep.  Test aid LANDSTALKER_LT_RIMFILL=0 */
      memset(tcnt, 0, sizeof tcnt); memcpy(rf, lk_lt_top, sizeof rf);
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int w = UW(0xFFD192 + 148 * y + 2 * x), h = lk_lt_top[y][x], U, V, rr, cc, pl; if (h == -32768 || w == 0x4000 || ((w >> 8) & 0x60) || lk_lt_wat[y][x]) continue;
        U = 16 * (x - y) + 1184; V = 8 * (x + y) + 8 - h; rr = V >> 3; cc = U >> 3; if (U < 0 || V < 0 || rr >= 152 || cc >= 304) continue;
        for (pl = 0; pl < 2; pl++) { uint32 c = pl ? lk_o_pb[rr][cc] : lk_o_pa[rr][cc]; if ((c & 0x10000) && tcnt[c & 0x7FF] < 255) tcnt[c & 0x7FF]++; } }
      for (y = 1; y < 74; y++) for (x = 1; x < 74; x++) { int d; if (lk_lt_top[y][x] != -32768) continue;
        for (d = 0; d < 2; d++) { int bx = x - (d == 0), by = y - (d == 1), w = UW(0xFFD192 + 148 * by + 2 * bx), h = lk_lt_top[by][bx], U, V, rr, cc, pl, hit = 0;
          if (h == -32768 || w == 0x4000 || ((w >> 8) & 0x60) || lk_lt_wat[by][bx]) continue;
          U = 16 * (x - y) + 1184; V = 8 * (x + y) + 8 - h; rr = V >> 3; cc = U >> 3; if (U < 0 || V < 0 || rr >= 152 || cc >= 304) continue;
          for (pl = 0; pl < 2; pl++) { uint32 c = pl ? lk_o_pb[rr][cc] : lk_o_pa[rr][cc]; if ((c & 0x10000) && tcnt[c & 0x7FF] >= 3) hit = 1; }
          if (hit) { if (rf[y][x] == -32768 || h > rf[y][x]) rf[y][x] = (int16_t)h; } } }
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) if (lk_lt_top[y][x] == -32768 && rf[y][x] != -32768) { lk_lt_top[y][x] = rf[y][x]; nr++; }
      if (lk_lt_dbg == 1 && nr) printf("floor rim: room %%d, %%d cells\n", lk_o_room, nr); }
    memcpy(lk_lt_gh, lk_lt_top, sizeof lk_lt_gh);
    if (lk_lt_dbg == 5) printf("water: room %%d, %%d void cells painted -> floor\n", lk_o_room, nw); }
  { const char *e = getenv("LANDSTALKER_LT_DUMPFILE"); if (e && *e) { char pth[600]; FILE *f; snprintf(pth, sizeof pth, "%%s_%%d.txt", e, lk_o_room); f = fopen(pth, "w");   /* v9 test aid: the light's heights of the whole room (height[w = filled water]:game word per cell) for shaping data */
      if (f) { for (y = 0; y < 74; y++) { for (x = 0; x < 74; x++) fprintf(f, "%%d%%s:%%04X ", lk_lt_top[y][x], lk_lt_wat[y][x] ? "w" : "", UW(0xFFD192 + 148 * y + 2 * x)); fprintf(f, "\n"); } fclose(f); } } }
  { const char *e = getenv("LANDSTALKER_LT_DUMPTOP"); int x0, y0; if (e && sscanf(e, "%%d,%%d", &x0, &y0) == 2) { printf("lighttop: room %%d cells x %%d.. y %%d..\n", lk_o_room, x0, y0);   /* test aid: the light's heights (lk_lt_top) after the water rule, 12 x 8 cells */
      for (y = y0; y < y0 + 8 && y < 74; y++) { printf("lighttop %%2d:", y); for (x = x0; x < x0 + 12 && x < 74; x++) printf(" %%6d%%s", lk_lt_top[y][x], lk_lt_wat[y][x] ? "w" : " "); printf("\n"); } } }
  { struct timespec t0; clock_gettime(CLOCK_MONOTONIC, &t0);
    if (lk_lt_sun && lk_lt_extrude()) for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) if (lk_lt_top[y][x] > lk_lt_zmax) lk_lt_zmax = lk_lt_top[y][x];
    lk_lt_zmin = -40; for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) if (lk_lt_top[y][x] > -32768 && lk_lt_top[y][x] - 8 < lk_lt_zmin) lk_lt_zmin = lk_lt_top[y][x] - 8;   /* LK_RAYZMIN v1: the view rays reach the lowest light height (class B 'cliff into the deep' floors, user 2026-11-27 room 226: below -40 the GPU ray stopped = unlit picture) */
    lk_lt_finebuild();   /* v9 (before the side penumbra data: it reads the carved field) */
    { const char *e = getenv("LANDSTALKER_LT_DUMPFINE"); if (e && *e && lk_lt_ifine) { char pth[600]; FILE *f; int sx, sy; snprintf(pth, sizeof pth, "%%s_%%d.txt", e, lk_o_room); f = fopen(pth, "w");   /* 2026-11-08 test aid (remake/tools/proxy_bgtest.py): the light's fine heights indoors after all ops, one line per sub column row: 'height' or 'height/slab bottom/slab top' */
        if (f) { for (sy = 0; sy < LK_LT_FN; sy++) { for (sx = 0; sx < LK_LT_FN; sx++) { int h = lk_lt_ifh(sx, sy, 0); if (lk_lt_hasslab(sx, sy)) fprintf(f, "%%d/%%d/%%d ", h, lk_lt_sb[sy][sx], lk_lt_st[sy][sx]); else fprintf(f, "%%d ", h); } fprintf(f, "\n"); } fclose(f); } } }
    { const char *e = getenv("LANDSTALKER_LT_DUMPWALK"); if (e && *e) { char pth[600]; FILE *f; snprintf(pth, sizeof pth, "%%s_%%d.txt", e, lk_o_room); f = fopen(pth, "w");   /* test aid (2026-12-06, tools/walkcheck.py part 2): per WALKABLE game cell whose light geometry differs from the game's floor: 'x y floor light_top fine_max slab_bottom' (-32768 = void / none, -1 = no slab) */
        if (f) { for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int w = UW(0xFFD192 + 148 * y + 2 * x), g, t, fm = -32768, sbm = 32767, i, j; if (w == 0x4000 || ((w >> 8) & 0x60)) continue; g = 16 * ((w >> 8) & 15); t = lk_lt_top[y][x];
            for (j = 0; j < 4; j++) for (i = 0; i < 4; i++) { int sx = 4 * x + i, sy = 4 * y + j, h = lk_lt_ifine ? lk_lt_ifh(sx, sy, 0) : (lk_lt_fo[sy][sx] ? lk_lt_fh[sy][sx] : -32768); if (h > fm) fm = h; if (lk_lt_ifine && lk_lt_hasslab(sx, sy) && lk_lt_sb[sy][sx] < sbm) sbm = lk_lt_sb[sy][sx]; }
            if (t != g || fm > g) fprintf(f, "%%d %%d %%d %%d %%d %%d\n", x, y, g, t, fm, sbm == 32767 ? -1 : sbm); } fclose(f); } } }
    memset(lk_lt_cpk, 0, sizeof lk_lt_cpk);
    if (lk_lt_sun) for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int i, j, top = -32768, x0 = 4, x1 = -1, y0 = 4, y1 = -1;   /* side penumbra data (lk_lt_cpk) */
      for (j = 0; j < 4; j++) for (i = 0; i < 4; i++) { int sx = 4 * x + i, sy = 4 * y + j, q = lk_lt_fp[sy][sx], f = lk_lt_fh[sy][sx];
        if (!lk_lt_fo[sy][sx] || f <= lk_lt_gh[y][x] || (q && (lk_lt_px[q - 1].type == 5 || lk_lt_px[q - 1].type == 3))) continue;
        if (f > top) top = f; if (i < x0) x0 = i; if (i > x1) x1 = i; if (j < y0) y0 = j; if (j > y1) y1 = j; }
      if (top > 0) { int tq = (top + 3) / 4; if (tq > 255) tq = 255; lk_lt_cpk[y][x] = (uint16_t)(tq | (x0 << 8) | (x1 << 10) | (y0 << 12) | (y1 << 14)); } }
    memset(lk_lt_m3q, 0, sizeof lk_lt_m3q); memset(lk_lt_spk, 0, sizeof lk_lt_spk);
    if (lk_lt_sun) { static int16_t hc[74][74]; for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int h = lk_lt_gh[y][x], ob = lk_lt_obj[y][x], q = lk_lt_fp[4 * y + 2][4 * x + 2], ct;   /* lk_lt_spk + lk_lt_m3q */
        if (h != -32768 && ob > 0 && ob < 1024 && lk_lt_ocl[ob] == 1) h = lk_lt_sgnd[ob];
        if (q && lk_lt_px[q - 1].type == 3) h = -32768;   /* lathes: own soft shape */
        else if (q && lk_lt_px[q - 1].type == 5 && lk_lt_tk[y][x]) h = lk_lt_tb[y][x];   /* bush / pine: the base (the crown has its own soft edge) */
        ct = lk_lt_cpk[y][x] ? 4 * (lk_lt_cpk[y][x] & 255) : -32768;
        if (ct > h) { lk_lt_spk[y][x] = lk_lt_cpk[y][x]; h = ct; }
        else if (h > 0) { int tq = (h + 3) / 4; if (tq > 255) tq = 255; lk_lt_spk[y][x] = (uint16_t)(tq | (0 << 8) | (3 << 10) | (0 << 12) | (3 << 14)); }
        hc[y][x] = (int16_t)(lk_lt_spk[y][x] ? 4 * (lk_lt_spk[y][x] & 255) : -32768); }
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) { int a2, b3, m = -32768, q;
        for (b3 = y - 1; b3 <= y + 1; b3++) for (a2 = x - 1; a2 <= x + 1; a2++) if (a2 >= 0 && b3 >= 0 && a2 < 74 && b3 < 74 && hc[b3][a2] > m) m = hc[b3][a2];
        q = m <= 0 ? 0 : (m + 3) / 4; lk_lt_m3q[y][x] = (uint8)(q > 255 ? 255 : q); } }
    if (lk_lt_dbg == 5 && lk_lt_sun) printf("extrude: room %%d %%.1f ms, %%d cards\n", lk_o_room, lk_sm_ms_since(&t0), lk_lt_nc); }   /* v7 test aid: room load cost of the outdoor objects */
  if (lk_lt_sun && lk_lt_fhmax > lk_lt_zmax) lk_lt_zmax = lk_lt_fhmax;   /* v7: the sun march stops above the highest object */
  lk_lt_ztop = lk_lt_zmax; lk_lt_pah = lk_lt_pahash();
  if (lk_lt_sun) lk_lt_horizon();   /* v7 speed */
  lk_lt_zmax += 192;   /* walls stand high above the floor: the view ray must start above the top of the back walls (v2: was 48, the torches of room 177 hang higher) */
  memset(seen, 0, sizeof seen);
  if (lk_lt_get()) for (k = 0; k < lk_o_ngrp; k++) {   /* v5: flames only with the Lighting option (the sun works without it) */
    float cr, cg, cb; int t0 = lk_o_grp[k].dest / 32, tn = lk_o_grp[k].words * 2 / 32, r0, c0, kind = lk_lt_isflame(lk_o_grp[k].base, &cr, &cg, &cb);
    if (kind == 2 && lk_o_room != 403 && lk_o_room != 404) continue;   /* entry 21 is red lava only in rooms 403 / 404; blue water in 406..411 (same tiles, other palette; ROM colour check 2026-11-03) */
    if (!kind || tn < 1) continue;
    if (kind == 2) {   /* a field (lava): one light per 8 x 8 cells with >= 8 of its tiles, at their centre, above the surface */
      #define LK_LT_IN(rr, cc) ((((lk_o_pa[rr][cc] & 0x10000) && (int)(lk_o_pa[rr][cc] & 0x7FF) >= t0 && (int)(lk_o_pa[rr][cc] & 0x7FF) < t0 + tn)) || (((lk_o_pb[rr][cc] & 0x10000) && (int)(lk_o_pb[rr][cc] & 0x7FF) >= t0 && (int)(lk_o_pb[rr][cc] & 0x7FF) < t0 + tn)))
      for (r0 = 0; r0 < 152; r0 += 8) for (c0 = 0; c0 < 304; c0 += 8) {
        int rr, cc, n = 0, su = 0, sv = 0;
        for (rr = r0; rr < r0 + 8; rr++) for (cc = c0; cc < c0 + 8; cc++) if (LK_LT_IN(rr, cc)) { n++; su += cc * 8 + 4; sv += rr * 8 + 4; }
        if (n < 8 || lk_lt_nl >= LK_LT_ML) continue;
        { int U = su / n, V = sv / n, z = 0, f = lk_lt_ray(U, V, &z); float px, py; lk_lt_light *L = &lk_lt_l[lk_lt_nl];
          if (!f) continue;
          lk_lt_pos(U, V, z, &px, &py);
          L->x = px; L->y = py; L->z = (float)z + 10.0f; L->r = cr; L->g = cg; L->b = cb; L->lava = 1; L->base = lk_o_grp[k].base; L->k = 1.0f; L->rad = LK_LT_RAD; lk_lt_nl++; }
      }
      #undef LK_LT_IN
      continue;
    }
    for (r0 = 0; r0 < 152; r0++) for (c0 = 0; c0 < 304; c0++) {
      static int16_t st[4096][2]; int sp = 0, n = 0, su = 0, sv = 0, cmin = 9999, cmax = -1, rmin = 9999, rmax = -1;
      #define LK_LT_IS(rr, cc) ((((lk_o_pa[rr][cc] & 0x10000) && (int)(lk_o_pa[rr][cc] & 0x7FF) >= t0 && (int)(lk_o_pa[rr][cc] & 0x7FF) < t0 + tn && lk_lt_tileok(lk_o_grp[k].base, (int)(lk_o_pa[rr][cc] & 0x7FF)))) || (((lk_o_pb[rr][cc] & 0x10000) && (int)(lk_o_pb[rr][cc] & 0x7FF) >= t0 && (int)(lk_o_pb[rr][cc] & 0x7FF) < t0 + tn && lk_lt_tileok(lk_o_grp[k].base, (int)(lk_o_pb[rr][cc] & 0x7FF)))))
      if (seen[r0][c0] || !LK_LT_IS(r0, c0)) continue;
      seen[r0][c0] = 1; st[sp][0] = (int16_t)r0; st[sp][1] = (int16_t)c0; sp++;
      while (sp) { int rr, cc, dr, dc; sp--; rr = st[sp][0]; cc = st[sp][1]; n++; su += cc * 8 + 4; sv += rr * 8 + 4; if (cc < cmin) cmin = cc; if (cc > cmax) cmax = cc; if (rr < rmin) rmin = rr; if (rr > rmax) rmax = rr;
        for (dr = -1; dr <= 1; dr++) for (dc = -1; dc <= 1; dc++) { int r2 = rr + dr, c2 = cc + dc; if (r2 >= 0 && r2 < 152 && c2 >= 0 && c2 < 304 && !seen[r2][c2] && LK_LT_IS(r2, c2) && sp < 4096) { seen[r2][c2] = 1; st[sp][0] = (int16_t)r2; st[sp][1] = (int16_t)c2; sp++; } } }
      #undef LK_LT_IS
      if (n > 40 || lk_lt_nl >= LK_LT_ML) continue;
      if (lk_o_grp[k].base == 0x09700A && n < 3) continue;   /* LK_CRYPTFIRE v1: a lit brazier = 4 flame tiles (933 + 932 / 934 + 935); the riddle's tile swap (TileSwaps $00512C, 1 block wide) leaves the lone 935 of the next block */
      { int U = su / n, V = sv / n, z = 0, f = lk_lt_ray(U, V, &z); float px, py; lk_lt_light *L = &lk_lt_l[lk_lt_nl];
        if (!f) continue;
        lk_lt_pos(U, V, z, &px, &py);
        { static float wo = -1.0f; if (wo < 0.0f) { const char *e = getenv("LANDSTALKER_LT_WALLOFF"); wo = e ? (float)atof(e) : 6.0f; }   /* test aid (2026-11-19, room 19 dark box): distance of a wall flame from its wall (default 6) */
        L->x = px + wo * lk_lt_fnx(f); L->y = py + wo * lk_lt_fny(f);
        } L->z = (float)z + (f == 1 ? 8.0f : 2.0f); L->r = cr; L->g = cg; L->b = cb; L->lava = 0; L->base = lk_o_grp[k].base;
        L->hw = 0.0f; L->tan = 0; L->own = 0.0f;   /* own: LK_GLCARRIER v2 sets it below (was stale from an earlier room's light in this slot) */  /* LK_LTWIDE v2 (user 2026-11-09 'ja' to wide fires): a fire drawn wider than 2 tiles on a wall (fireplaces) lights from its whole width;
           the picture width of the group = its width along the wall (U = x - y: a run along x or along y moves U by the same amount) */
        { float hw = (float)((cmax - cmin + 1) * 8) * 0.5f - 2.0f; if ((f == 2 || f == 3) && hw >= 10.0f) {   /* >= 3 tiles wide = fireplaces (2 tile candelabras stay small) */ L->hw = hw; L->tan = f == 2 ? 2 : 1; L->hv = (float)((rmax - rmin + 1) * 8) * 0.5f - 2.0f; if (L->hv < 0.0f) L->hv = 0.0f; } }   /* LK_LTWIDE v2: + half its drawn height (on a wall the picture rows = z) */
        { static int co = -1; int q; if (co < 0) { const char *e = getenv("LANDSTALKER_LT_CARRIER"); co = e ? atoi(e) != 0 : 1; }   /* LK_GLCARRIER v1 (brazier stands, user 2026-11-09 'next forms'): the view ray of the flame's
             centre hits the stand's model at the bowl's RIM (6 units aside, 4 lower: the bowl shadowed half the room); a flame on a stand = on its axis, 5 above the bowl's top (data "z"; the drawn centre on the axis lies IN the bowl = 'inside a solid') */
          if (co) for (q = 0; lk_lt_carrier[q][0] >= 0; q++) { const int16_t *c = lk_lt_carrier[q]; int cx = (int)floorf(px / 16.0f), cy = (int)floorf(py / 16.0f);
            if (c[0] == lk_o_room && cx >= c[1] - 1 && cx <= c[3] + 1 && cy >= c[2] - 1 && cy <= c[4] + 1) { L->x = (float)c[6]; L->y = (float)c[7]; L->z = (float)c[8]; L->own = (float)c[5]; break; } }
          if (co && L->own <= 0.0f) for (q = 0; lk_lt_carrier[q][0] >= 0; q++) { const int16_t *c = lk_lt_carrier[q]; float dx = (float)c[6] - L->x, dy = (float)c[7] - L->y, dz = (float)c[8] - L->z;   /* LK_GLCARRIER v2 (2026-11-13, room 74):
               the flame's view ray finds its world point in the light's heights; with the stand's phantom corner pillars gone (data cells widened to the axis cell) the ray of a
               flame beside a wall passes the stand and lands on the floor BEHIND it (cell match fails, light at (479, 309, 33) instead of the bowl).  Fallback: a stand whose axis
               lies on the same view ray (1, 1, 1): same picture column (dx = dy) and row (dx + dy = 2 dz) within a few units */
            if (c[0] == lk_o_room && fabsf(dx - dy) < 16.0f && fabsf(dx + dy - 2.0f * dz) < 24.0f && fabsf(dz) < 128.0f) { L->x = (float)c[6]; L->y = (float)c[7]; L->z = (float)c[8]; L->own = (float)c[5]; break; } } }
        lk_lt_cfr[lk_lt_nl] = (int16_t)r0; lk_lt_cfc[lk_lt_nl] = (int16_t)c0;   /* LK_CRYPTFIRE v1: a flame tile of this light (lk_lt_step re-checks the crypt braziers) */
        L->k = 1.0f; L->rad = LK_LT_RAD; if (L->base == 0x098AAA) { L->k = 1.15f; L->rad = 260.0f; }   /* the standing torches of the castle (user 2026-11-04: 'im Schloss zu dunkel, koennte nur diese Art der Fackel mehr Licht abgeben?'; 2026-11-05: base light 0.85, then this torch a bit weaker: k 1.5 -> 1.15) */
        lk_lt_nl++; }
    }
  }
  if (lk_lt_dbg == 3) { int x0 = 18, y0 = 18; const char *e = getenv("LANDSTALKER_LT_HMWIN"); if (e) sscanf(e, "%%d,%%d", &x0, &y0);   /* LANDSTALKER_LT_HMWIN=x0,y0: the 26 x 16 window printed (lk_lt_top / lk_lt_gh) */
    for (y = y0; y < y0 + 16 && y < 74; y++) { printf("hm %%2d:", y); for (x = x0; x < x0 + 26 && x < 74; x++) printf(" %%4d", y < 0 || x < 0 ? -2 : lk_lt_top[y][x] == -32768 ? -1 : lk_lt_top[y][x]); printf("  | gh"); for (x = x0; x < x0 + 26 && x < 74; x++) printf(" %%4d", y < 0 || x < 0 ? -2 : lk_lt_gh[y][x] == -32768 ? -1 : lk_lt_gh[y][x]); printf("  | fh"); for (x = x0; x < x0 + 26 && x < 74; x++) { int i2, j2, m = -1; if (y >= 0 && x >= 0) for (j2 = 0; j2 < 4; j2++) for (i2 = 0; i2 < 4; i2++) if (lk_lt_fo[4 * y + j2][4 * x + i2] && lk_lt_fh[4 * y + j2][4 * x + i2] > m) m = lk_lt_fh[4 * y + j2][4 * x + i2]; printf(" %%4d", m); } printf("\n"); } }
  { const char *e = getenv("LANDSTALKER_LT_THINRAY"); lk_lt_thinz = e && atoi(e) == 0 ? 8.0f : 16.0f; } { const char *e = getenv("LANDSTALKER_LT_SSIDE"); lk_lt_sside = !(e && atoi(e) == 0); }   /* 2026-11-07 (user rec_20261107_1822, room 680: light box + hard shadow at the standing torch
       by the wall): the flame is found 15 below its pillar's collision top (light (293, 415, 49), pillar (17, 25) top 64: the drawn torch stands one cell in front of its collision
       cell, at the room's front edge) -> tolerance 16 (was 8); test aid LANDSTALKER_LT_THINRAY=0 = 8 */
  for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) if (lk_lt_thin[y][x] > -32768) { int keep = 0;   /* only a column that CARRIES a flame (a light within one cell, at or above its top) stays thin:
       wall pieces at the edge of the void looked like free standing columns too (user 2026-11-05: big wrong shadow in room 55) */
    for (k = 0; k < lk_lt_nl; k++) { int lx = (int)floorf(lk_lt_l[k].x / 16.0f), ly = (int)floorf(lk_lt_l[k].y / 16.0f); if (lk_lt_l[k].own > 0.0f && lk_lt_doorvoid()) continue;   /* LK_LTDOORVOID v1+: a flame ON a modelled stand (LK_GLCARRIER) makes no neighbour cell a thin column (castle 51..54: the alcove cabinet beside the stand) */
      if (abs(lx - x) <= 1 && abs(ly - y) <= 1 && lk_lt_l[k].z >= (float)lk_lt_top[y][x] - lk_lt_thinz) keep = 1; }
    if (keep && lk_lt_doorvoid()) { int q2; for (q2 = 0; lk_lt_corr[q2].room >= 0; q2++) if (lk_lt_corr[q2].room == lk_o_room && lk_lt_corr[q2].op == 5 && x >= lk_lt_corr[q2].a[0] && x <= lk_lt_corr[q2].a[2] && y >= lk_lt_corr[q2].a[1] && y <= lk_lt_corr[q2].a[3]) keep = 0; }   /* LK_LTDOORVOID v1+ (2026-11-15, castle 51..54: half of the red cabinet top beside the brazier stand was lit as a wall face): a cell with its own MESH model (the stand's lathe) is no thin column (the thin pole rule made its cabinet top a 160 high front) */
    if (!keep) lk_lt_thin[y][x] = -32768;
    else if (lk_lt_dbg == 1) printf("thin column: room %%d cell %%d,%%d top %%d floor %%d\n", lk_o_room, x, y, lk_lt_top[y][x], lk_lt_thin[y][x]); }
  lk_lt_roombuild();   /* LK_LTROOM v1: after the thin column pruning (it reads lk_lt_thin) */
  lk_lt_nfl = lk_lt_nl;   /* LK_DAYNIGHT v3: the flames (lava, torches); window lights follow */
  if (lk_lt_sun && lk_dn_get() && lk_o_room >= 0 && ((OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 0 || (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 7)) {   /* v3 WINDOW LIGHT (user 2026-11-06: 'auf den Boden vor dem Haus fallendes Licht aus den Fenstern', 'muss fuer Nigels Schatten beruecksichtigt werden'):
       one weak warm light in front of every window (tileset 0 window tiles, one group per window), strength = the window glow (lk_lt_flk = lk_dn_wk), figures cast shadows from it like from a torch */
    static uint8 wseen[152][304]; static int16_t st[512][2]; int r0, c0;
    memset(wseen, 0, sizeof wseen);
    #define LK_DN_ISW(rr, cc) (lk_dn_iswt(lk_o_pa[rr][cc]) || lk_dn_iswt(lk_o_pb[rr][cc]))
    for (r0 = 0; r0 < 152; r0++) for (c0 = 0; c0 < 304; c0++) { int sp = 0, n = 0, su = 0, sv = 0, kd = 0, sh = 0, rd = 0, hat = 0, h346 = 0, thr = 0, shany = 0;
      if (wseen[r0][c0] || !LK_DN_ISW(r0, c0)) continue;
      wseen[r0][c0] = 1; st[sp][0] = (int16_t)r0; st[sp][1] = (int16_t)c0; sp++;
      while (sp) { int rr, cc, dr, dc; sp--; rr = st[sp][0]; cc = st[sp][1]; n++; su += cc * 8 + 4; sv += rr * 8 + 4; { int ta = lk_o_pa[rr][cc] & 0x10000 ? (int)(lk_o_pa[rr][cc] & 0x7FF) : -1; if (ta == 327 || ta == 342 || ta == 341 || ta == 326) sh = 1; if ((ta >= 412 && ta <= 415) || (ta >= 427 && ta <= 430) || (ta >= 441 && ta <= 444)) hat = 1;
          if (ta == 346 && rr + 1 < 152 && (lk_o_pa[rr + 1][cc] & 0x10000) && (lk_o_pa[rr + 1][cc] & 0x7FF) == 1) rd = 1;
          if (ta == 346) h346 = 1; if (ta == 373) { int k3; for (k3 = -1; k3 <= 1; k3 += 2) if (lk_dn_pt(rr, cc + k3) == 25 && lk_dn_s346(rr, cc + k3)) { h346 = 1; if (lk_dn_pt(rr + 1, cc + k3) == 1) rd = 1; } }   /* LK_DNSIGN25 v1: the skull sign door (25 is no list tile: seen from its 373) */ if (ta == 384 || ta == 385) thr = 1; if (ta == 354 || ta == 355 || ta == 356 || ta == 328 || ta == 343 || ta == 323 || ta == 336) shany = 1; }   /* LK_DNDOORISO v1: a real door has the black tile 1 under its 346 (else a narrow window) */   /* LK_DNSHUT v1: a shuttered Massan window */ { int k1 = lk_dn_iswt(lk_o_pa[rr][cc]), k2 = lk_dn_iswt(lk_o_pb[rr][cc]); if (k1 > kd) kd = k1; if (k2 > kd) kd = k2; }
        for (dr = -1; dr <= 1; dr++) for (dc = -1; dc <= 1; dc++) { int r2 = rr + dr, c2 = cc + dc; if (r2 >= 0 && r2 < 152 && c2 >= 0 && c2 < 304 && !wseen[r2][c2] && LK_DN_ISW(r2, c2) && sp < 512) { wseen[r2][c2] = 1; st[sp][0] = (int16_t)r2; st[sp][1] = (int16_t)c2; sp++; } } }
      if (n > 16 || lk_lt_nl >= LK_LT_ML) continue;   /* (LK_DNWIN2 v1: 16, an open door is up to 2 x 6 tiles) */
      if (hat && (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 7) continue;   /* LK_DNHATCH v1: roof hatches glow only */
      if ((OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 7) {   /* LK_DNDESTEL v1 (user 2026-11-16, Destel 726): tileset 7 tiles that are no opening there: a door-kind blob without the Massan sign 346 is a DESTEL DOOR only with its threshold 384 / 385 (else 483 wall pieces = false lights); shutter pieces without the board 326 / 327 / 341 / 342 are plain wall (354 under Destel's arched windows) */
        if (kd >= 2 && !h346) { if (thr) rd = 2; else continue; }
        if (kd == 1 && shany && !sh) continue; }
      if (kd >= 2 && !rd && lk_dn_doormode == 2 && (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 7) kd = 1;   /* LK_DNDOORISO v1: the narrow window throws a window light, no door light */
      { int U = su / n, V = sv / n, z = 0, f = lk_lt_ray(U, V, &z); float px, py; lk_lt_light *L = &lk_lt_l[lk_lt_nl];
        if (f != 2 && f != 3) continue;   /* the window must sit on a wall facing the viewer */
        lk_lt_pos(U, V, z, &px, &py);
        L->x = px + 14.0f * lk_lt_fnx(f); L->y = py + 14.0f * lk_lt_fny(f); L->z = (float)z - 6.0f;
        if (sh && (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 7) { L->x = px + 9.0f * lk_lt_fnx(f); L->y = py + 9.0f * lk_lt_fny(f); L->z = (float)z - 22.0f; { int gt = lk_lt_cell((int)floorf(L->x / 16.0f), (int)floorf(L->y / 16.0f)); if (gt > -32768 && L->z < (float)gt + 4.0f) L->z = (float)gt + 4.0f; } }   /* (never below the ground in front + 4) */   /* LK_DNSHUT v1 (user 2026-11-16: 'das Fenster mit dem
           Fensterladen darueber, das Licht sollte logischerweise drunter liegen, weil das Licht von innen kommt'): the light sat in the middle of the 3 x 3 tiles = on the propped board, which lit up;
           it comes out of the gap UNDER the board: lower (22 units) and closer to the wall -> a pool on the ground below, the board stays mostly dark */ L->r = 1.0f; L->g = 0.68f; L->b = 0.32f; L->lava = 2; L->base = (uint32_t)f;
        { int q, mg = 0; static int wm = -1; if (wm < 0) { const char *e = getenv("LANDSTALKER_WINMERGE"); wm = e ? atoi(e) : 0; }   /* LK_DNWIN2 v1 (user 2026-11-16 asked to re-check): every window its own light since the GPU light (Mercator night: 21 merged lights 0.25 ms, 31 single 0.26 ms GPU light pass); =1 the old merge */ for (q = lk_lt_nfl; q < lk_lt_nl && wm; q++) { lk_lt_light *M = &lk_lt_l[q]; float ddx = M->x - L->x, ddy = M->y - L->y, ddz = M->z - L->z;   /* windows of one wall within 56 units share one light (fewer lights: Mercator had 42) */
            if (M->base == (uint32_t)f && ddx * ddx + ddy * ddy + ddz * ddz < 56.0f * 56.0f) { M->x = (M->x + L->x) * 0.5f; M->y = (M->y + L->y) * 0.5f; M->z = (M->z + L->z) * 0.5f; M->k += 0.12f; mg = 1; break; } }
          if (mg) continue; }
        L->k = kd >= 2 ? 0.42f : 0.30f; L->rad = kd >= 2 ? 92.0f : 76.0f;
        lk_dn_ldoor[lk_lt_nl] = 0;
        if (kd >= 2 && lk_dn_doormode == 2 && (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 7) { int gt; static float dk = -1.0f, dr = -1.0f; if (dk < 0.0f) { const char *e = getenv("LANDSTALKER_DNDOOR_K"), *e2 = getenv("LANDSTALKER_DNDOOR_R"); dk = e ? (float)atof(e) : 0.65f; dr = e2 ? (float)atof(e2) : 80.0f;   /* (LK_DNSPILL v1: 0.80 / 80 -> 0.55 / 72, the strip carries the shape) */ }
          L->x = px + 5.0f * lk_lt_fnx(f); L->y = py + 5.0f * lk_lt_fny(f); gt = lk_lt_cell((int)floorf((px + 12.0f * lk_lt_fnx(f)) / 16.0f), (int)floorf((py + 12.0f * lk_lt_fny(f)) / 16.0f)); L->z = gt > -32768 ? (float)gt + 22.0f : (float)z; L->k = dk; L->rad = dr;   /* LK_DNSTREAM v1 (user rec_20261116_1549: the strips vanished when Nigel sprinted past, and standing at a door he was hardly lit): the light sat at ground + 8 = Nigel cast a LONG shadow over the strip; now at half door height (ground + 22) in the opening (5 units out): a short shadow behind him, his front lit */ lk_dn_ldoor[lk_lt_nl] = 1; }   /* LK_DNDOORISO v1 (user 2026-11-16:
             'ein bisschen Licht rausleuchten aus der Tuer, am Boden nach vorne'): a Massan door's light sits low in front of the opening (ground + 8, 10 units out) and stronger: a soft warm pool on the ground; test aids LANDSTALKER_DNDOOR_K / _R */
        lk_lt_nl++;   /* LK_DNWIN2 v1: an open door throws more light than a window */   /* weak and short: a room holds up to ~40 windows (k 0.85 / reach 120 lit whole towns like day) */
        if (lk_lt_dbg == 1) printf("window light: room %%d at (%%.0f, %%.0f, %%.0f) face %%d kind %%d tiles %%d\n", lk_o_room, L->x, L->y, L->z, f, kd, n); } }
    if ((OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 0) for (r0 = 0; r0 + 1 < 152; r0++) for (c0 = 1; c0 < 304; c0++) {   /* LK_DNCHDOOR v1: the church portal's door light (as a Massan door: in the opening at half door height, no figure shadow) */
      int z = 0, f, gt; float px, py; lk_lt_light *L;
      if (lk_lt_nl >= LK_LT_ML || !(lk_o_pa[r0][c0] & 0x10000) || (lk_o_pa[r0][c0] & 0x7FF) != 885 || (lk_o_pa[r0][c0] & 0x1800) || (lk_o_pa[r0][c0 - 1] & 0x7FF) != 884 || (lk_o_pa[r0 + 1][c0 - 1] & 0x7FF) != 900) continue;
      f = lk_lt_ray(8 * c0 + 2, 8 * r0 + 14, &z); if (f != 2 && f != 3) continue;
      lk_lt_pos(8 * c0 + 2, 8 * r0 + 14, z, &px, &py); L = &lk_lt_l[lk_lt_nl];
      { static float dk = -1.0f, dr = -1.0f; if (dk < 0.0f) { const char *e = getenv("LANDSTALKER_DNCHDOOR_K"), *e2 = getenv("LANDSTALKER_DNCHDOOR_R"); dk = e ? (float)atof(e) : 0.65f; dr = e2 ? (float)atof(e2) : 80.0f; }   /* test aids */
        L->x = px + 5.0f * lk_lt_fnx(f); L->y = py + 5.0f * lk_lt_fny(f); gt = lk_lt_cell((int)floorf((px + 12.0f * lk_lt_fnx(f)) / 16.0f), (int)floorf((py + 12.0f * lk_lt_fny(f)) / 16.0f)); L->z = gt > -32768 ? (float)gt + 22.0f : (float)z;
        L->r = 1.0f; L->g = 0.68f; L->b = 0.32f; L->lava = 2; L->base = (uint32_t)f; L->k = dk; L->rad = dr; }
      lk_dn_ldoor[lk_lt_nl] = 1; lk_lt_nl++;
      if (lk_lt_dbg == 1) printf("church door light: room %%d at (%%.0f, %%.0f, %%.0f) face %%d\n", lk_o_room, L->x, L->y, L->z, f); }
    #undef LK_DN_ISW
  }
  { const char *e = getenv("LANDSTALKER_LT_ONLY"); if (e && *e && lk_lt_nl > 0) { int q = atoi(e); if (q >= 0 && q < lk_lt_nl) { lk_lt_l[0] = lk_lt_l[q]; lk_dn_ldoor[0] = lk_dn_ldoor[q]; lk_lt_nl = 1; } } }   /* test aid (2026-11-19, room 19 box): LANDSTALKER_LT_ONLY=K keeps only light K (as light 0) */
  lk_lt_key = lk_lt_aor && !lk_lt_nl && lk_lt_keyopt() > 0; if (lk_lt_key) lk_lt_keyset();   /* v8 key light: indoors, rooms without flames */
  lk_lt_shsetup();   /* v8 light shafts */
  lk_am_setup();   /* v8 ambient particles */
  if (lk_lt_dbg) { printf("lighting: room %%d, %%d lights\n", lk_o_room, lk_lt_nl); for (k = 0; k < lk_lt_nl; k++) printf("  light %%d at (%%.0f, %%.0f, %%.0f) flame $%%06X half width %%.0f half height %%.0f along %%s%%s\n", k, lk_lt_l[k].x, lk_lt_l[k].y, lk_lt_l[k].z, (unsigned)lk_lt_l[k].base, lk_lt_l[k].hw, lk_lt_l[k].hv, lk_lt_l[k].tan == 1 ? "x" : lk_lt_l[k].tan == 2 ? "y" : "-", lk_lt_solid(lk_lt_l[k].x, lk_lt_l[k].y, lk_lt_l[k].z) ? " INSIDE A SOLID" : ""); }
}
static int lk_lt_swtest(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_LIGHTING_SWORD"); v = e ? atoi(e) : 0; if (v < -1 || v > 4) v = 0; } return v; }   /* test aid: sword glow colour 1..4 without that sword; -1 = no sword glow at all (2026-11-25 bug sweep: same picture with / without the glow) */
/* ---- LK_DAYNIGHT v1 (+ v2 colours 2026-11-06): the day / night cycle (sun path, moon, light colours by the time of day, time-lapse) ---- */
static double lk_dn_t = -1.0; static volatile int lk_dn_fast = -1; static float lk_dn_naz, lk_dn_nel; static int lk_dn_dbg = -1; static double lk_dn_len = 24.0;
static float lk_dn_ss(float a, float b, float x) { float t = (x - a) / (b - a); if (t < 0.0f) t = 0.0f; if (t > 1.0f) t = 1.0f; return t * t * (3.0f - 2.0f * t); }
static void lk_dn_lerp(const float *E, const float (*C)[3], int n, float e, float *o) {   /* piecewise linear over E (ascending) */
  int k; if (e <= E[0]) { o[0] = C[0][0]; o[1] = C[0][1]; o[2] = C[0][2]; return; }
  for (k = 1; k < n; k++) if (e <= E[k]) { float t = (e - E[k - 1]) / (E[k] - E[k - 1]); int c; for (c = 0; c < 3; c++) o[c] = C[k - 1][c] + (C[k][c] - C[k - 1][c]) * t; return; }
  o[0] = C[n - 1][0]; o[1] = C[n - 1][1]; o[2] = C[n - 1][2]; }
static float lk_dn_minel(void) { static float v = -1.0f; if (v < 0.0f) { const char *e = getenv("LANDSTALKER_DN_MINEL"); v = e ? (float)atof(e) : 35.0f; if (v < 5.0f) v = 5.0f; if (v > 60.0f) v = 60.0f; } return v; }
static void lk_dn_dir(double t, float *az, float *el) {   /* LK_DAYNIGHT v5 (user 2026-11-06: 'Schatten sehr lang abends und morgens', 'der Schatten springt einmal komplett 180 Grad wenn die Nacht wieder zum Tag wird'):
     the light's direction only.  Sun 6:00 -> 18:00 from az 10 to 170 (as v1); the MOON now walks the path BACKWARDS 18:00 -> 6:00 (170 -> 10), so the shadow direction is continuous at
     dusk and dawn (v1..v4: the moon started at 10 again = a ~160 deg jump); lowest elevation LANDSTALKER_DN_MINEL (35, user 2026-11-06 'nicht unter 35 Grad'; v5 first 22, before 12: shadows at most ~1.4 x the height instead of ~4.7 x) */
  float p = (float)(fmod(t - 6.0 + 48.0, 24.0) / 12.0), q = (float)(fmod(t - 18.0 + 48.0, 24.0) / 12.0), es = 58.0f * sinf(3.14159265f * p), em = 40.0f * sinf(3.14159265f * q), mn = lk_dn_minel();
  if (es > -3.0f) { *az = 90.0f - 80.0f * cosf(3.14159265f * p); *el = es > mn ? es : mn; }
  else { *az = 90.0f + 80.0f * cosf(3.14159265f * (q > 1.0f ? 1.0f : q)); *el = em > mn ? em : mn; } }
static void lk_dn_eval(double t, float *az, float *el) {   /* time of day (hours) -> shadow direction + colours (lk_dn_amb3, lk_dn_sun3 before the sun strength factor) */
  /* v2 (user 2026-11-06: 'Farben morgens / abends roetlicher', 'Uebergang Abend -> Nacht wirkt recht ploetzlich', 'nachts schon sehr dunkel'): redder low sun, twilight over twice the elevation range, brighter night */
  static const float EA[9] = { -90, -16, -9, -3, 2, 7, 14, 28, 90 };   /* sky light, relative to the noon sky light (lk_lt_sS * 0.95 / 0.98 / 1.06): night blue, blue hour, violet-red, red dusk, day */
  static const float CA[9][3] = { { 0.45f, 0.50f, 0.72f }, { 0.45f, 0.50f, 0.72f }, { 0.50f, 0.50f, 0.70f }, { 0.66f, 0.52f, 0.62f }, { 0.86f, 0.62f, 0.56f }, { 0.95f, 0.78f, 0.70f }, { 0.99f, 0.92f, 0.88f }, { 1, 1, 1 }, { 1, 1, 1 } };
  static const float ES[6] = { 0, 4, 9, 16, 30, 90 };   /* sun colour, relative to the day sun (1, 0.97, 0.90): red at the horizon, orange-red low sun, white at noon */
  static const float CS[6][3] = { { 1, 0.48f, 0.32f }, { 1, 0.56f, 0.38f }, { 1, 0.70f, 0.52f }, { 1, 0.86f, 0.74f }, { 1, 1, 1 }, { 1, 1, 1 } };
  float p = (float)(fmod(t - 6.0 + 48.0, 24.0) / 12.0), q = (float)(fmod(t - 18.0 + 48.0, 24.0) / 12.0);   /* day / night fraction 0..2 (sunrise 6:00, sunset 18:00) */
  float es = 58.0f * sinf(3.14159265f * p), em = 40.0f * sinf(3.14159265f * q), fs = lk_dn_ss(-3.0f, 10.0f, es), fm = 0.38f * lk_dn_ss(0.0f, 10.0f, em) * lk_dn_ss(-3.0f, -14.0f, es), a3[3], c3[3];   /* v2: the sun fades over 13 deg (was 9), the moon a bit stronger */
  float N[3] = { lk_lt_sS * 0.95f, lk_lt_sS * 0.98f, lk_lt_sS * 1.06f };
  lk_dn_lerp(EA, CA, 9, es, a3); lk_dn_amb3[0] = N[0] * a3[0]; lk_dn_amb3[1] = N[1] * a3[1]; lk_dn_amb3[2] = N[2] * a3[2];
  lk_dn_dir(t, az, el);   /* LK_DAYNIGHT v5: direction in its own function (the smooth steps look ahead) */
  if (es > -3.0f) { lk_dn_lerp(ES, CS, 6, es, c3);   /* the sun: from the upper left of the world to the lower right over noon (az 90 = the day light the user picked), shadows at most ~4.7 x the height */
    lk_dn_sun3[0] = c3[0] * fs; lk_dn_sun3[1] = 0.97f * c3[1] * fs; lk_dn_sun3[2] = 0.90f * c3[2] * fs; }
  else {   /* the moon: weak cold light with soft shadows (direction: lk_dn_dir) */
    lk_dn_sun3[0] = 0.55f * fm; lk_dn_sun3[1] = 0.68f * fm; lk_dn_sun3[2] = 1.00f * fm; }
  lk_dn_sunk = fs; lk_dn_night = es < -6.0f; }
static int lk_dn_win;   /* v2 LIT WINDOWS (user 2026-11-06: 'beleuchtete Fenster nachts find ich gut'): window glass glows warm from dusk on.  Strength = 1 - the sun factor (lk_dn_sunk).
   Tileset 0 (Ryuma, Mercator, Verla houses): the window tiles 195 / 196 / 199 / 210 / 211 (right walls: the same, mirrored), glass = colour indexes 1 / 14 of palette line 0.
   LK_DNWIN2 v1 (user 2026-11-16: 'die Kirche, bei deren Fenster ist kein Licht'; 'in Massan ... die Tueren offen, die sollten nachts auch einen aehnlichen Lichtschein haben'; 'aus diesen runden
   Fenstern, da wo der Holzfensterladen drueber ist, auch Licht'): tileset 0 CHURCH windows (arched, pairs 866 / 867 .. 914 / 915 on the light wall, 864 / 865 .. 912 / 913 on the dark wall: the dark
   glass = index 15 BETWEEN the outer frame pixels of a row, the white lead (1) stays); tileset 7 (Massan, Gumi log huts): open DOORS (346 373 385 483: their black inside), ROUND windows (3 x 3 tiles
   366..394: the dark hole = index 15 / 5 within 6.5 px of the window centre) and SHUTTERED windows (326 327 341 342 354 355 + 328 343 356: the black gap around the board). */
#define LK_DN_NT 48
static float lk_dn_wk; static int lk_dn_wmroom = -2, lk_dn_ntl; static int16_t lk_dn_tl[LK_DN_NT]; static uint8 lk_dn_tk[LK_DN_NT], lk_dn_tm[LK_DN_NT][8]; static int8_t lk_dn_tix[2048];   /* per room: the glowing tiles,
   kind (0 glow only, 1 window light, 2 door light), glass mask (bit x of row y, tile-native coordinates), tile id -> list index (-1) */
static const int lk_dn_wt[8] = { 195, 196, 199, 200, 210, 211, 197, 198 };   /* LK_DNWIN197 v1 (user 2026-11-13 'die Fenster nachts in Mercator nicht ganz sauber beleuchtet'): (197 198) = the window TOP of the RIGHT walls (block [197 198 / 196h 195h]: not the mirrored 199 200), its glass stayed unlit */   /* tileset 0 window tiles, as left | right pairs (195 196) (199 200) (210 211); right walls draw them mirrored */
static const int lk_dn_ct[16] = { 866, 867, 882, 883, 898, 899, 914, 915, 864, 865, 880, 881, 896, 897, 912, 913 };   /* LK_DNWIN2 v1: church window pairs (tileset 0) */
static int lk_dn_tadd(int t, int kind) { int k; if (t < 0 || t >= 2048) return -1; if (lk_dn_tix[t] >= 0) return lk_dn_tix[t]; if (lk_dn_ntl >= LK_DN_NT) return -1; k = lk_dn_ntl++; lk_dn_tl[k] = (int16_t)t; lk_dn_tk[k] = (uint8)kind; memset(lk_dn_tm[k], 0, 8); lk_dn_tix[t] = (int8_t)k; return k; }
static int lk_dn_tpix(int t, int x, int y) { int b = lk_o_tiles[t * 32 + y * 4 + (x >> 1)]; return (x & 1) ? (b & 15) : (b >> 4); }
static void lk_dn_wmask(void) {   /* v3 (user 2026-11-06: 'Ecken im Fenster, Randpixel unsauber'): house glass = index 1 / 14 pixels BETWEEN two frame pixels (index 15) of the same row of the pair */
  int p, y, x, ts = lk_o_room >= 0 ? (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) : -1;
  lk_dn_wmroom = lk_o_room; lk_dn_ntl = 0; memset(lk_dn_tix, -1, sizeof lk_dn_tix);
  if (ts == 0) {
    for (p = 0; p < 4; p++) { int ka = lk_dn_tadd(lk_dn_wt[2 * p], lk_dn_wt[2 * p] == 200 || lk_dn_wt[2 * p] == 197 ? 0 : 1), kb = lk_dn_tadd(lk_dn_wt[2 * p + 1], lk_dn_wt[2 * p + 1] == 200 || lk_dn_wt[2 * p + 1] == 197 || lk_dn_wt[2 * p + 1] == 198 ? 0 : 1);
      for (y = 0; y < 8 && ka >= 0 && kb >= 0; y++) { int v[16], f0 = -1, f1 = -1;
        for (x = 0; x < 16; x++) { v[x] = lk_dn_tpix(lk_dn_wt[2 * p + (x >> 3)], x & 7, y); if (v[x] == 15) { if (f0 < 0) f0 = x; f1 = x; } }
        for (x = f0 + 1; f0 >= 0 && x < f1; x++) if (v[x] == 1 || v[x] == 14) lk_dn_tm[x < 8 ? ka : kb][y] |= (uint8)(1u << (x & 7)); } }
    for (p = 0; p < 8; p++) { int ka = lk_dn_tadd(lk_dn_ct[2 * p], 1), kb = lk_dn_tadd(lk_dn_ct[2 * p + 1], 1), x0 = p < 4 ? 9 : 2;   /* church: the dark glass of the LEAD STRIP only.
         LK_DNCHGLASS v1 (user 2026-11-16 rec_20261116_1924 Mercator church at night: 'ganz komische gelbe Pixel'): the old rule (every index 15 between the first and the last 15 of the pair row)
         also lit the dithered arch moulding above the strip, the sill hook below it and (dark-wall window 864..913) the dithered recess right of it = frayed yellow blobs. The window
         (2 x 4 tiles, 16 x 32 px) has its glass strip 5 px wide at x 9..13 (light wall 866..915) / x 2..6 (dark wall 864..913), rows 11..27 (the black arc above row 11 is the frame) */
      for (y = 0; y < 8 && ka >= 0 && kb >= 0; y++) { int Y = 8 * (p & 3) + y;
        for (x = x0; x <= x0 + 4; x++) { int j = p < 4 ? x - 9 : 6 - x, v = lk_dn_tpix(lk_dn_ct[2 * p + (x >> 3)], x & 7, y);   /* LK_DNCHGLASS v2 (user 2026-11-16 on the night shots: 'unten eine gerade Linie statt dem Verlauf der isometrischen Perspektive', 'oben ein bisschen ein Rundbogen'; mock-up variant B): the glass follows the drawn frame: top = the small arch (the two outer columns start 1 row lower), bottom = parallel to the wall (light wall falls to the right, dark wall to the left: rows 28 / 29 / 29 / 30 / 30 counted from the arch side); the whole glass glows (dark 15, grey 14 / 13), only the white lead (1) stays */
          static const int8_t t0[5] = { 12, 11, 11, 11, 12 }, t1[5] = { 28, 29, 29, 30, 30 };
          if (Y < t0[j] || Y > t1[j] || (v != 15 && v != 14 && v != 13)) continue;
          lk_dn_tm[x < 8 ? ka : kb][y] |= (uint8)(1u << (x & 7)); } } } }
  else if (ts == 7) {
    { static const int at[4][2] = { { 593, 594 }, { 604, 605 }, { 595, 596 }, { 606, 607 } }; static const int8_t ar[5][2] = { { 15, 6 }, { 16, 0 }, { 17, 0 }, { 18, 0 }, { 19, 0 } }; static const uint16_t am[5] = { 0x00C0, 0x07C0, 0x07C0, 0x07C0, 0x0700 };   /* (2026-11-17 user: 'zwei schwarze Pixel im beleuchteten Bereich': native column 7 in rows 15 + 16 added) */ int i, b;   /* LK_DNDESTEL v1 (user 2026-11-16 sketch on the 16 x tile picture ~/Project-Friday-Test/lktest/destel/win_mask.png): Destel's small ARCHED WINDOWS (2 x 4 tiles, native [593 594 / 604 605 / 595 596 / 606 607], only room 726) glow in the dark opening between the hooked shutter and the arch: native rows 15..19, columns (bit x of am) 6 / 6 8..10 / 6..10 / 6..10 / 8..10 */
      (void)ar; for (i = 0; i < 4; i++) for (b = 0; b < 2; b++) lk_dn_tadd(at[i][b], 1);
      for (i = 0; i < 5; i++) { int Y = 15 + i, x; for (x = 0; x < 16; x++) if (am[i] >> x & 1) { int k = lk_dn_tix[at[Y >> 3][x >> 3]]; if (k >= 0) lk_dn_tm[k][Y & 7] |= (uint8)(1u << (x & 7)); } } }
    static const int door[5] = { 346, 373, 483, 385, 384 }, shut[11] = { 326, 327, 341, 342, 354, 355, 328, 343, 356, 323, 336 }; int i;
    for (i = 0; i < 5; i++) { int k = lk_dn_tadd(door[i], i < 3 ? 3 : 2);   /* kind 3 = a door tile that glows whole (every colour) */ for (y = 0; y < 8 && k >= 0; y++) for (x = 0; x < 8; x++) { int v = lk_dn_tpix(door[i], x, y);
        (void)v; continue;   /* LK_DNWIN2 v1: door tiles carry no tile mask: the opening is the per-room pixel mask lk_dn_pm (lk_dn_doorcells) */
        if (v == 15 || ((v == 2 || v == 5) && ((x > 0 && x < 7 && lk_dn_tpix(door[i], x - 1, y) == 15 && lk_dn_tpix(door[i], x + 1, y) == 15) || (y > 0 && y < 7 && lk_dn_tpix(door[i], x, y - 1) == 15 && lk_dn_tpix(door[i], x, y + 1) == 15)))) lk_dn_tm[k][y] |= (uint8)(1u << x); } }   /* (user 2026-11-16 'Eck in der Tuer links oben', 'die Tuer passt immer noch nicht'): the opening tiles 346 / 373 / 483 (+ tile 1 in door cells) glow in every colour inside the drawn opening (lk_dn_doorin); the threshold tiles 385 / 384 keep black + the dither between black (floor towards the outside) */
    { static uint8 P[24][24], M[24][24]; static int8_t st[600][2]; int sp = 0, j;   /* round window: the HOLE = flood from its centre (10, 11) through index 15 / 5 within 7.5 px (user 2026-11-16 'der Ring des runden Fensters sieht unsauber aus': a plain circle caught ring pixels and lit only every second pixel of the dithered hole edge) */
      for (i = 0; i < 9; i++) for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) P[8 * (i / 3) + y][8 * (i %% 3) + x] = (uint8)lk_dn_tpix(366 + 13 * (i / 3) + (i %% 3), x, y);
      memset(M, 0, sizeof M); st[sp][0] = 10; st[sp][1] = 11; sp++;
      while (sp) { int px, py; sp--; px = st[sp][0]; py = st[sp][1];
        if (px < 0 || py < 0 || px >= 24 || py >= 24 || M[py][px] || (P[py][px] != 15 && P[py][px] != 5) || (px - 10) * (px - 10) + (py - 11) * (py - 11) > 56) continue;
        M[py][px] = 1; for (j = 0; j < 4 && sp < 596; j++) { st[sp][0] = (int8_t)(px + (j == 0) - (j == 1)); st[sp][1] = (int8_t)(py + (j == 2) - (j == 3)); sp++; } }
      for (i = 0; i < 9; i++) { int k = lk_dn_tadd(366 + 13 * (i / 3) + (i %% 3), 1); for (y = 0; y < 8 && k >= 0; y++) for (x = 0; x < 8; x++) if (M[8 * (i / 3) + y][8 * (i %% 3) + x]) lk_dn_tm[k][y] |= (uint8)(1u << x); } }
    { static const int8_t sc[11][2] = { { 1, 0 }, { 2, 0 }, { 1, 1 }, { 2, 1 }, { 1, 2 }, { 2, 2 }, { 3, 0 }, { 3, 1 }, { 3, 2 }, { 0, 0 }, { 0, 1 } }; static uint8 SB[24][32]; int a2, b2;   /* LK_DNSHUT v1 (user 2026-11-16:
         'das Licht sollte logischerweise drunter liegen'): the glow took EVERY black pixel of the 3 x 3 window = also the thin outlines around the propped board -> a warm ring framed the board.
         Now only THICK black (the pixel lies in a 2 x 2 all-black square of the assembled block [323 326 327 328 / 336 341 342 343 / - 354 355 356]): the gap under the board's right side + the small gap left of it */
      memset(SB, 0, sizeof SB); for (i = 0; i < 11; i++) for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) SB[8 * sc[i][1] + y][8 * sc[i][0] + x] = lk_dn_tpix(shut[i], x, y) == 15 && (i < 9 || x >= 5);
      for (i = 0; i < 11; i++) { int k = lk_dn_tadd(shut[i], 1); for (y = 0; y < 8 && k >= 0; y++) for (x = 0; x < 8; x++) { int Y = 8 * sc[i][1] + y, X = 8 * sc[i][0] + x, ok = 0; if (!SB[Y][X]) continue;
          for (a2 = -1; a2 <= 0 && !ok; a2++) for (b2 = -1; b2 <= 0 && !ok; b2++) { int y1 = Y + a2, x1 = X + b2; if (y1 >= 0 && x1 >= 0 && y1 + 1 < 24 && x1 + 1 < 32 && SB[y1][x1] && SB[y1 + 1][x1] && SB[y1][x1 + 1] && SB[y1 + 1][x1 + 1]) ok = 1; }
          if (ok) lk_dn_tm[k][y] |= (uint8)(1u << x); } } }
    { static const int ht[12] = { 415, 414, 413, 412, 430, 429, 428, 427, 444, 443, 442, 441 }; static uint8 HB[24][32]; int a2, b2;   /* LK_DNHATCH v1 (user 2026-11-16: 'muesste nicht auch aus diesen
         Dachfenstern, wo die mit Klappe auf sind, ein bisschen Licht entweichen?'): the open roof hatches of the Massan / Gumi huts (block [415 414 413 412 / 430 429 428 427 / 444 443 442 441]):
         the thick black gap under the propped flap (2 x 2 rule as the shutters) glows like the windows; no window light (a roof is no wall face) */
      memset(HB, 0, sizeof HB); for (i = 0; i < 12; i++) for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) HB[8 * (i / 4) + y][8 * (i %% 4) + x] = lk_dn_tpix(ht[i], x, y) == 15;
      for (i = 0; i < 12; i++) { int k = lk_dn_tadd(ht[i], 1); for (y = 0; y < 8 && k >= 0; y++) for (x = 0; x < 8; x++) { int Y = 8 * (i / 4) + y, X = 8 * (i %% 4) + x, ok = 0; if (!HB[Y][X]) continue;
          for (a2 = -1; a2 <= 0 && !ok; a2++) for (b2 = -1; b2 <= 0 && !ok; b2++) { int y1 = Y + a2, x1 = X + b2; if (y1 >= 0 && x1 >= 0 && y1 + 1 < 24 && x1 + 1 < 32 && HB[y1][x1] && HB[y1 + 1][x1] && HB[y1][x1 + 1] && HB[y1 + 1][x1 + 1]) ok = 1; }
          if (ok) lk_dn_tm[k][y] |= (uint8)(1u << x); } } } } }   /* 323 / 336: only their right part (the gap left of the board; the post outline is further left) */
static uint8 lk_dn_dc[152][304]; static int16_t lk_dn_dcl[64][2]; static int lk_dn_ndc; static uint8 lk_dn_pm[1216][304]; static int lk_dn_pmver, lk_dn_pmok; static uint8 lk_dn_pi[1216][2432], lk_dn_sb[1216][2432];   /* + LK_DNGLOW v1: per picture pixel 128..255 = inside an opening (glow ramp, dim at the edge, bright in the middle), 1..127 = the warm halo around it */   /* LK_DNWIN2 v1: Massan DOOR OPENINGS as a
   pixel mask of the room picture (bit x & 7 of byte [V][U >> 3]; user 2026-11-16 'dein Rechteck sieht gerade aus, was nicht zur isometrischen Tuer passt'): the black opening reaches up into the lintel
   tiles above (334 / 333 / 335: the slanted iso top edge), so it is flooded per door through the black pixels of the door cells + the cell row above them, then the dither pixels inside
   (>= 3 of 4 neighbours in the opening) are added.  lk_dn_dc: 2 = door tile cell, 1 = the all-black tile 1 chained to it (tile 1 is plain black elsewhere, rooms 510..539) */
static int lk_dn_pmside;   /* LK_DNGLOW v1: per pixel pass: +1 = the current door faces down-left (346 mirrored), -1 = down-right */
static int8_t lk_dn_dside[152][304];   /* per door cell: the side of its door (from the 346 tile of its blob) */
static int lk_dn_ppix(int U, int V) { int pal, pr; return lk_o_fetch(lk_o_pa, U, V, &pal, &pr, 0); }
static void lk_dn_doorcells(void) { static int16_t st[4096][2]; static uint8 al[152][304]; int r, c, sp = 0, pass, U, V;
  lk_dn_ndc = 0; memset(lk_dn_dc, 0, sizeof lk_dn_dc); memset(lk_dn_pm, 0, sizeof lk_dn_pm); lk_dn_pmok = 0; lk_dn_pmver++;
  int ts = lk_o_room >= 0 ? (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) : -1, nch = 0, nds = 0;
  if (lk_dn_wmroom != lk_o_room || lk_o_room < 0 || (ts != 7 && ts != 0)) return;
  #define LK_DN_T(rr, cc) (int)(lk_o_pa[rr][cc] & 0x10000 ? lk_o_pa[rr][cc] & 0x7FF : 0)
  for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) { int t = LK_DN_T(r, c); if (t >= 0 && t < 2048 && lk_dn_tix[t] >= 0 && lk_dn_tk[lk_dn_tix[t]] >= 2 && sp < 4096) { st[sp][0] = (int16_t)r; st[sp][1] = (int16_t)c; sp++; lk_dn_dc[r][c] = 2; } }
  while (sp) { int dr, dc; sp--; r = st[sp][0]; c = st[sp][1];
    for (dr = -1; dr <= 1; dr++) for (dc = -1; dc <= 1; dc++) { int r2 = r + dr, c2 = c + dc; if (r2 < 0 || c2 < 0 || r2 >= 152 || c2 >= 304 || lk_dn_dc[r2][c2] || LK_DN_T(r2, c2) != 1 || lk_dn_ndc >= 64) continue;
      lk_dn_dc[r2][c2] = 1; lk_dn_dcl[lk_dn_ndc][0] = (int16_t)c2; lk_dn_dcl[lk_dn_ndc][1] = (int16_t)r2; lk_dn_ndc++; if (sp < 4096) { st[sp][0] = (int16_t)r2; st[sp][1] = (int16_t)c2; sp++; } } }
  memset(lk_dn_dside, 0, sizeof lk_dn_dside);
  for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) if (lk_dn_dc[r][c]) { int rr2, cc2, sd = 0; for (rr2 = r; rr2 >= 0 && rr2 >= r - 6 && !sd; rr2--) for (cc2 = c - 2; cc2 <= c + 2 && !sd; cc2++) if (cc2 >= 0 && cc2 < 304) sd = lk_dn_s346(rr2, cc2); lk_dn_dside[r][c] = (int8_t)(sd ? sd : 1); }
  memset(al, 0, sizeof al);   /* allowed cells: the door cells + the cell row below them (NOT above: the black there is the outline of the sign over the door, user comparison 2026-11-16) */
  for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) if (lk_dn_dc[r][c]) { int d; al[r][c] = 1; for (d = -1; d <= 1; d++) if (c + d >= 0 && c + d < 304) { if (0 && r > 0 && !lk_dn_dc[r - 1][c + d]) al[r - 1][c + d] = 1; if (r < 151 && !lk_dn_dc[r + 1][c + d]) al[r + 1][c + d] = 1; } }   /* (+ the row below: the mirrored doors of the right walls continue in 395 / 396) */
  { static int on = -1; if (on < 0) { const char *e = getenv("LANDSTALKER_DNDOOR"); on = e ? atoi(e) : 2; } lk_dn_doormode = on; if (on != 1) memset(al, 0, sizeof al); }   /* LK_DNDOORISO v1: 2 (default) = the hand-drawn iso parallelogram below; 1 = the old flooded fill; 0 = no door glow */   /* DOOR FILL OFF by default (user 2026-11-16: the drawn black openings are no clean iso shape; next: one hand-drawn iso light shape per door type, preview first); the doors keep their light in front; test aid LANDSTALKER_DNDOOR=1 = the flooded fill */
  sp = 0;   /* seeds: the black pixels of the opening cells (not the threshold 385 / 384: their black specks belong to the floor dither) */
  for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) { int t = LK_DN_T(r, c), x, y; if (!lk_dn_dc[r][c] || !al[r][c] || t == 385 || t == 384) continue;
    for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) { U = 8 * c + x; V = 8 * r + y; if (lk_dn_ppix(U, V) == 15 && !(lk_dn_pm[V][U >> 3] >> (U & 7) & 1) && sp < 4096) { lk_dn_pm[V][U >> 3] |= (uint8)(1u << (U & 7)); st[sp][0] = (int16_t)V; st[sp][1] = (int16_t)U; sp++; } } }
  while (sp) { int d; sp--; V = st[sp][0]; U = st[sp][1];
    for (d = 0; d < 4; d++) { int U2 = U + (d == 0) - (d == 1), V2 = V + (d == 2) - (d == 3);
      if (U2 < 0 || V2 < 0 || U2 >= 2432 || V2 >= 1216 || !al[V2 >> 3][U2 >> 3] || (lk_dn_pm[V2][U2 >> 3] >> (U2 & 7) & 1) || lk_dn_ppix(U2, V2) != 15 || sp >= 4096) continue;
      lk_dn_pm[V2][U2 >> 3] |= (uint8)(1u << (U2 & 7)); st[sp][0] = (int16_t)V2; st[sp][1] = (int16_t)U2; sp++; } }
  for (pass = 0; pass < 2; pass++)   /* the dither inside the opening */
    for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) { int x, y; if (!al[r][c]) continue;
      for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) { int n = 0, d; U = 8 * c + x; V = 8 * r + y; if (lk_dn_pm[V][U >> 3] >> (U & 7) & 1) continue;
        for (d = 0; d < 4; d++) { int U2 = U + (d == 0) - (d == 1), V2 = V + (d == 2) - (d == 3); if (U2 >= 0 && V2 >= 0 && U2 < 2432 && V2 < 1216 && (lk_dn_pm[V2][U2 >> 3] >> (U2 & 7) & 1)) n++; }
        if (n >= 3) lk_dn_pm[V][U >> 3] |= (uint8)(1u << (U & 7)); } }
  #define LK_DN_PB(uu, vv) ((uu) >= 0 && (vv) >= 0 && (uu) < 2432 && (vv) < 1216 && (lk_dn_pm[vv][(uu) >> 3] >> ((uu) & 7) & 1))
  for (pass = 0; pass < 2; pass++)   /* small gaps (the jamb's 1..4 px shading dither inside the opening, user: dark specks): a pixel with opening pixels within 4 px on both sides of its row or 7 px above and below (the jamb dither of tile 373 is 3 rows high, two tiles meet) */
    for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) { int x, y; if (!al[r][c]) continue;
      for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) { int d, lft = 0, rgt = 0, up = 0, dn = 0; U = 8 * c + x; V = 8 * r + y; if (LK_DN_PB(U, V)) continue;
        for (d = 1; d <= 7; d++) { if (d <= 4 && LK_DN_PB(U - d, V)) lft = 1; if (d <= 4 && LK_DN_PB(U + d, V)) rgt = 1; if (LK_DN_PB(U, V - d)) up = 1; if (LK_DN_PB(U, V + d)) dn = 1; }
        if ((lft && rgt) || (up && dn)) lk_dn_pm[V][U >> 3] |= (uint8)(1u << (U & 7)); } }
  if (ts == 0) for (r = 0; r + 1 < 152; r++) for (c = 1; c < 304; c++) {   /* LK_DNCHDOOR v1 (user 2026-11-16, Mercator church 632 at night: 'aus der Kirchentuer sollte Licht fallen, die Form ist eine ganz andere als in Massan, die Treppen gehoeren mit in die Lichtform'; user sketch on the portal + mock-up ~/Project-Friday-Test/lktest/church/mock3.png 'die Tuerform passt jetzt gut'): the stone church PORTAL (layer A 885 with 884 left of it and 900 below that; rooms 610 / 611 / 630..632 / 711 / 712) = ONE hand-drawn iso shape from the anchor (Ua, Va) = 885's cell: the narrow upper opening U Ua-1..Ua+6, its top falling 1 : 2 to the left from Va+5; the wider lower part with the steps from Ua-8, its top from Va+16; bottom parallel to the wall (Va+29 at Ua+9, falling 1 : 2 to the left).  The portal wall faces +x: the light falls out to the lower right (dside +1) */
      int u, Ua = 8 * c, Va = 8 * r;
      if (LK_DN_T(r, c) != 885 || (lk_o_pa[r][c] & 0x1800) || LK_DN_T(r, c - 1) != 884 || LK_DN_T(r + 1, c - 1) != 900) continue;
      nch++;
      for (u = Ua - 8; u <= Ua + 6; u++) { int v, v0 = u >= Ua - 1 ? Va + 5 - (u - (Ua - 1)) / 2 : Va + 16 - (u - (Ua - 8)) / 2, v1 = Va + 29 + ((Ua + 9) - u) / 2;
        for (v = v0; v <= v1; v++) { if (u < 0 || v < 0 || u >= 2432 || v >= 1216) continue; lk_dn_pm[v][u >> 3] |= (uint8)(1u << (u & 7)); lk_dn_dc[v >> 3][u >> 3] = 4; lk_dn_dside[v >> 3][u >> 3] = 1; } } }   /* (dc 4 = a church portal cell: even fill, LK_DNCHDOOR v2) */
  if (ts == 7) for (r = 0; r < 152; r++) for (c = 0; c + 1 < 304; c++) {   /* LK_DNDESTEL v1 (user 2026-11-16, preview ~/Project-Friday-Test/lktest/destel/mockA.png 'Tuerform passt'): DESTEL log hut doors = the black opening between the stone jambs, NO Massan sign (346): threshold 384 | 385 (left wall, light falls to the lower left) or 385h | 384h (right wall, lower right); one iso parallelogram 15 x 32, slope 1 : 2, measured on room 726; the hanging LANTERN in front of the opening stays in front (its non-black pixels in the top 12 rows are left out of the shape); even fill as the church portal (dc 4) */
      int tl = LK_DN_T(r, c), tr2 = LK_DN_T(r, c + 1), fl = (int)(lk_o_pa[r][c] & 0x800), ty = 0, u, dr, dc2, Ux = 8 * c, Vt = 8 * r;   /* (nds counts them: Destel = even window / hatch glow, LK_DNDESTEL v2) */
      if (tl == 384 && tr2 == 385 && !fl) ty = 1; else if (tl == 385 && tr2 == 384 && fl) ty = 2;
      if (!ty) continue;
      for (dr = -6; dr <= 2 && ty; dr++) for (dc2 = -3; dc2 <= 4 && ty; dc2++) if (r + dr >= 0 && r + dr < 152 && c + dc2 >= 0 && c + dc2 < 304 && lk_dn_s346(r + dr, c + dc2)) ty = 0;   /* (LK_DNSIGN25 v1: + the skull sign door) */
      if (!ty) continue;
      nds++;
      for (u = ty == 1 ? Ux + 2 : Ux - 1; u <= (ty == 1 ? Ux + 16 : Ux + 13); u++) { int v, t0 = ty == 1 ? Vt - 27 + (u - (Ux + 2)) / 2 : Vt - 27 + ((Ux + 13) - u) / 2;
        for (v = t0; v <= t0 + 31; v++) { if (u < 0 || v < 0 || u >= 2432 || v >= 1216) continue; if (v < t0 + 12 && lk_dn_ppix(u, v) != 15) continue;
          lk_dn_pm[v][u >> 3] |= (uint8)(1u << (u & 7)); lk_dn_dc[v >> 3][u >> 3] = 4; lk_dn_dside[v >> 3][u >> 3] = (int8_t)(ty == 1 ? -1 : 1); } } }
  if (ts == 0 && !nch) return;   /* other tileset 0 rooms: no picture map (the windows use the tile list) */
  if (ts == 7 && lk_dn_doormode == 2) for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) {   /* LK_DNDOORISO v1 (user 2026-11-16, preview ~/Project-Friday-Test/lktest/massan/door_preview.png: 'die Form passt'): every Massan door
       opening = ONE iso parallelogram measured on the drawing: vertical jambs 14 px apart, top and bottom parallel to the wall (slope 1 : 2), 25 px high.  Door kind from the opening tile 346 and its
       3 tall 373 column: 373 RIGHT of 346 (wall running up to the right, faces down-right) or LEFT of it (mirrored, faces down-left).  The light pool below falls out along the wall normal. */
      int ty = !lk_dn_s346(r, c) ? 0 : (c + 1 < 304 && LK_DN_T(r, c + 1) == 373) ? 1 : (c > 0 && LK_DN_T(r, c - 1) == 373) ? 2 : 0, u0, u; float t0, sl;   /* (LK_DNSIGN25 v1: 346 or the skull sign 25) */
      if (!ty) continue;
      u0 = ty == 1 ? 8 * c : 8 * c - 6; t0 = ty == 1 ? (float)(8 * r) + 2.5f : (float)(8 * r) - 3.5f; sl = ty == 1 ? -0.5f : 0.5f;
      { int nw = r + 1 >= 152 || LK_DN_T(r + 1, c) != 1;   /* (user 2026-11-16: 'auf der Wand ist doch keine Tuere, da ist nur ein ganz schmales Fenster'): 346 + 373 without the black tile 1 below = a NARROW WINDOW
           (room 592 167 / 51): the same slanted top, the bottom parallel to the top (iso), 11 px high */
      for (u = u0; u <= u0 + 13; u++) { float top = t0 + sl * (float)(u - u0); int v, v0 = (int)ceilf(top - 0.5f), v1 = (int)floorf(top + 25.0f - 0.5f); if (nw) v1 = (int)floorf(top + 11.0f - 0.5f); else { int ex = 0; while (ex < 12 && v1 + 1 < 1216 && ((lk_dn_ppix(u, v1 + 1) == 15) || ((lk_dn_ppix(u, v1 + 1) == 2 || lk_dn_ppix(u, v1 + 1) == 5) && lk_dn_ppix(u, v1 + 2) == 15))) { v1++; ex++; } }   /* (user 2026-11-16: 'was ist dieser dunkle Zipfel unten an den Tueren'): below the slanted bottom the drawn black floor inside the hut stayed black = a dark wedge; each column runs on through that black (and its dither), up to 12 px */   /* (user: 'unten wieder eine gerade Kante ... wie bei der Tuer'): the narrow window is the same iso parallelogram, 11 px high (covers the drawn slit) */
        for (v = v0; v <= v1; v++) { if (u < 0 || v < 0 || u >= 2432 || v >= 1216) continue; lk_dn_pm[v][u >> 3] |= (uint8)(1u << (u & 7));
          if (!lk_dn_dc[v >> 3][u >> 3]) lk_dn_dc[v >> 3][u >> 3] = 3; lk_dn_dside[v >> 3][u >> 3] = (int8_t)((ty == 1 ? 1 : -1) * (nw ? 2 : 1)); } }   /* (+-2 = the narrow window: no light strip, user 2026-11-16) */ } }   /* (dc 3 = a cell the parallelogram reaches: lintel row; dside: +1 = the light falls out to the lower RIGHT) */
  if (ts == 7) for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) { int t = LK_DN_T(r, c), k, x, y, w2; if (t <= 0 || t >= 2048 || (k = lk_dn_tix[t]) < 0 || lk_dn_tk[k] != 1) continue;
    if (t == 354 || t == 355 || t == 356 || t == 328 || t == 343 || t == 323 || t == 336) { int dr, dc2, bd = 0; for (dr = -3; dr <= 3 && !bd; dr++) for (dc2 = -3; dc2 <= 3 && !bd; dc2++) { int t2 = r + dr >= 0 && r + dr < 152 && c + dc2 >= 0 && c + dc2 < 304 ? LK_DN_T(r + dr, c + dc2) : 0; if (t2 == 326 || t2 == 327 || t2 == 341 || t2 == 342) bd = 1; } if (!bd) continue; }   /* LK_DNDESTEL v1: a shutter piece without its board near = plain wall (Destel) */   /* LK_DNGLOW v1: Massan's round / shuttered windows join the picture map */
    w2 = (int)(lk_o_pa[r][c] & 0xFFFF);
    if (nds && ((t >= 593 && t <= 596) || (t >= 604 && t <= 607) || (t >= 412 && t <= 415) || (t >= 427 && t <= 430) || (t >= 441 && t <= 444))) continue;   /* LK_DNDESTEL v2 (user 2026-11-16: 'bei den Bogenfenstern muss der dunkle Rand weg', the Destel roof hatches looked worse than Massan's; tried: even 60 %% fill without halo = dull brown patches): in Destel the arched windows and roof hatches stay OUT of the picture map and glow through the tile list like Mercator's glass (warm blend ~85 %%, no rim, no halo; lk_dn_pmok 2); Massan keeps its look */
    for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) { int nx = (w2 & 0x800) ? 7 - x : x, ny = (w2 & 0x1000) ? 7 - y : y; if (lk_dn_tm[k][ny] >> nx & 1) { U = 8 * c + x; V = 8 * r + y; lk_dn_pm[V][U >> 3] |= (uint8)(1u << (U & 7)); } } }
  memset(lk_dn_pi, 0, sizeof lk_dn_pi);   /* LK_DNGLOW v1 (user 2026-11-16: 'das sieht nicht nach Licht aus, sondern nach einer gelben Flaeche'): inside = distance to the opening's edge (1..6 px) -> ramp; halo = up to 4 px around */
  for (V = 0; V < 1216; V++) for (U = 0; U < 2432; U++) { int d, best = 7, dx, dy; if (!LK_DN_PB(U, V)) continue; lk_dn_pmside = lk_dn_dside[V >> 3][U >> 3] ? lk_dn_dside[V >> 3][U >> 3] : 1;
    for (dy = -6; dy <= 6; dy++) for (dx = -6; dx <= 6; dx++) if (!LK_DN_PB(U + dx, V + dy)) { d = (int)(sqrtf((float)(dx * dx + dy * dy)) + 0.5f); if (d < best) best = d; }
    { static int sty = -1; float f = (float)(best - 1) / 5.0f, i; int du = 0, db = 0;
      if (sty < 0) { const char *e = getenv("LANDSTALKER_DNGLOW"); sty = e ? atoi(e) : 3; }   /* 3 (default, user 2026-11-16 ok): a warm room with depth: dark band under the lintel, a darker inner jamb side, brighter towards the floor */   /* LK_DNGLOW v1 styles (user picks): 0 = bright middle, dark edge; 1 = light from below (brighter towards the floor of the opening, soft edge); 2 = even warm fill with a soft 1 px edge */
      if (f > 1.0f) f = 1.0f; f = f * f * (3.0f - 2.0f * f);
      while (du < 64 && LK_DN_PB(U, V - du - 1)) du++; while (db < 64 && LK_DN_PB(U, V + db + 1)) db++;
      if (lk_dn_dc[V >> 3][U >> 3] == 6) i = 1.0f;   /* LK_DNDESTEL v2: the brightest fill (the halo below stays DIMMER than it: a halo brighter than the 60 %% fill read as a dark frame round the opening) */
      else if (lk_dn_dc[V >> 3][U >> 3] == 4) { float fr = (float)du / (float)(du + db + 1); i = 0.78f + 0.16f * fr; }   /* LK_DNCHDOOR v2 (user 2026-11-16 rec_20261116_2023: 'die Lichtform der Kirchentuer hat einen komischen dunklen Rahmen'): no warm HALO around the portal either (the 4 px warm add turned the dark olive wall brown = a dark ring round the bright fill; the door light lights the surroundings); the Massan ramp darkens the rim (lintel 5 px, inner jamb 4 px, edge pixel) = a dark frame on the wide portal; the portal: an even warm fill, a little brighter towards the steps, no darker rim */
      else if (!lk_dn_dc[V >> 3][U >> 3]) i = best <= 1 ? 0.62f : 0.80f;   /* windows (round / shuttered): an even warm fill, a slightly darker rim */
      else if (sty == 0) i = 0.22f + 0.78f * f;
      else if (sty == 1) { float fr = (float)du / (float)(du + db + 1); i = (0.18f + 0.82f * fr * sqrtf(fr)) * (0.55f + 0.45f * f); }
      else if (sty == 2) i = best <= 1 ? 0.55f : 0.80f;
      else if (lk_dn_doormode == 2) { float fr = (float)du / (float)(du + db + 1); int dl = 0, dr2 = 0, dj; float e;   /* LK_DNDOORISO v1 (user 2026-11-16: 'der dunkle Rahmen ... zu dick, zu prominent, zu wenig Verlauf'):
          a bright warm opening with a soft gradient: slightly darker under the lintel (fading over 5 px), a faint inner jamb (fading over 4 px), no hard rim */
        while (dl < 8 && LK_DN_PB(U - dl - 1, V)) dl++; while (dr2 < 8 && LK_DN_PB(U + dr2 + 1, V)) dr2++; dj = lk_dn_pmside > 0 ? dl : dr2;
        i = 0.66f + 0.28f * fr;
        e = du < 5 ? 0.80f + 0.04f * (float)du : 1.0f; i *= e;
        e = dj < 4 ? 0.86f + 0.035f * (float)dj : 1.0f; i *= e;
        if (best <= 1) i *= 0.93f; }
      else { float fr = (float)du / (float)(du + db + 1); int dl = 0, dr2 = 0; while (dl < 8 && LK_DN_PB(U - dl - 1, V)) dl++; while (dr2 < 8 && LK_DN_PB(U + dr2 + 1, V)) dr2++;
        i = 0.30f + 0.62f * fr; if (du < 2) i *= 0.45f; else if (du < 4) i *= 0.75f;   /* the lintel's shadow */
        if ((lk_dn_pmside > 0 ? dl : dr2) < 3) i *= 0.62f;   /* the inner jamb in shadow (the side the wall runs into the picture) */
        if (best <= 1) i *= 0.8f; }
      lk_dn_pi[V][U] = (uint8)(128 + (int)(127.0f * i)); }
    if (lk_dn_dc[V >> 3][U >> 3] != 4) for (dy = -4; dy <= 4; dy++) for (dx = -4; dx <= 4; dx++) { int u2 = U + dx, v2 = V + dy, h; float dd = sqrtf((float)(dx * dx + dy * dy)); if (u2 < 0 || v2 < 0 || u2 >= 2432 || v2 >= 1216 || dd > 4.5f || LK_DN_PB(u2, v2)) continue;
      h = (int)((lk_dn_dc[V >> 3][U >> 3] == 6 ? 22.0f : 63.0f) * (1.0f - dd / 5.0f));   /* (LK_DNDESTEL v2: a third of the halo for Destel's windows / hatches) */ if (h > (int)lk_dn_pi[v2][u2]) lk_dn_pi[v2][u2] = (uint8)h; } }   /* (LK_DNSPILL v1: halo 1..63, door strips 64..127) */
  memset(lk_dn_sb, 0, sizeof lk_dn_sb);
  { int sx0 = 99999, sx1 = -1, sy0 = 99999, sy1 = -1;   /* LK_DNSPILL v1: box of the door strips (for the blur) */
  for (V = 0; V < 1215; V++) for (U = 0; U < 2432; U++) { int sd, t; if (!LK_DN_PB(U, V) || LK_DN_PB(U, V + 1) || !lk_dn_dc[V >> 3][U >> 3] || lk_dn_dc[V >> 3][U >> 3] == 6) continue;
    if (lk_dn_dc[V >> 3][U >> 3] == 4) { int k3, below = 0; for (k3 = 2; k3 <= 14 && !below; k3++) if (LK_DN_PB(U, V + k3)) below = 1; if (below) continue; }   /* LK_DNDESTEL v1: a hole in the shape (the lantern) is no bottom */   /* LK_DNGLOW v1 LIGHT POOL (user ok): from the bottom pixel of every opening column the light falls out onto the ground, door shaped, along the wall's normal (2 px across, 1 down per step), fading over 16 steps */
    sd = lk_dn_dside[V >> 3][U >> 3] ? lk_dn_dside[V >> 3][U >> 3] : 1; if (lk_dn_doormode == 2 && (sd == 2 || sd == -2)) continue; if (lk_dn_doormode == 2) sd = -sd;   /* LK_DNDOORISO v1: dside +1 = out to the lower right (u grows) */
    if (lk_dn_doormode == 2) {   /* LK_DNSPILL v1 (user 2026-11-16: 'kann das Licht aus den Tueren noch mehr so aussehen, als wuerde es wirklich aus der Tuer rauskommen?'): a DOOR-SHAPED strip falls out
         onto the ground: from every opening column's bottom pixel along the wall normal (2 px across, 1 down per step), 34 steps, fading; the edges are softened below (blur of the strip) and the strip
         brightens the ground's own colours (lk_dn_winpix halo, multiplicative) = no mesh on the dither */
      static int ln = -1; if (ln < 0) { const char *e = getenv("LANDSTALKER_DNSPILL_LEN"); ln = e ? atoi(e) : 22; if (ln < 4) ln = 4; if (ln > 60) ln = 60; } for (t = 1; t <= ln; t++) { int k2; float q = 1.0f - (float)t / (float)(ln + 1); int h = (int)(127.0f * q * sqrtf(q) * (t < 3 ? 0.75f + 0.12f * (float)t : 1.0f));
        { static float cone = -1.0f; int j, sp; if (cone < 0.0f) { const char *e = getenv("LANDSTALKER_DNSPILL_CONE"); cone = e ? (float)atof(e) : 0.6f; }   /* LK_DNSPILL v2 (user 2026-11-16: 'die Lichtstrahlen am Boden sehen etwas versetzt zur Tuer aus'):
            straight out of the wall the strip ran 2 : 1 to the side and the ground right in front of the threshold stayed dark; the light FANS OUT like a cone: at step t it spreads +-cone x t along the
            wall (world step (2 sd, 1) on the picture), fading towards the sides; test aid LANDSTALKER_DNSPILL_CONE (0 = the old straight strip) */
          static float bias = -1.0f; int jc; if (bias < 0.0f) { const char *e = getenv("LANDSTALKER_DNSPILL_BIAS"); bias = e ? (float)atof(e) : 0.9f; }   /* (user: 'der Anfang gehoert doch einfach vor die Tuer gesetzt'): the strip's axis turns
            towards the viewer (bias x the wall step per normal step: 1 = straight down the screen) so it starts IN FRONT of the door, not beside it */
          sp = (int)(cone * (float)t); jc = (int)lroundf(bias * (float)t);
          for (j = jc - sp; j <= jc + sp; j++) { float fj = sp > 0 ? 1.0f - (float)(j - jc < 0 ? jc - j : j - jc) / (float)(sp + 1) : 1.0f; int hj = (int)((float)h * fj);
            for (k2 = 0; k2 < 2; k2++) { int u2 = U - sd * (2 * t - k2) + 2 * sd * j, v2 = V + t + j; if (u2 < 0 || v2 < 0 || v2 >= 1216 || u2 >= 2432 || LK_DN_PB(u2, v2)) continue; if (hj > (int)lk_dn_sb[v2][u2]) lk_dn_sb[v2][u2] = (uint8)hj;
              if (u2 < sx0) sx0 = u2; if (u2 > sx1) sx1 = u2; if (v2 < sy0) sy0 = v2; if (v2 > sy1) sy1 = v2; } } } }
      continue; }
    for (t = 1; t <= (lk_dn_doormode == 2 ? 26 : 22); t++) { int k2; float q = 1.0f - (float)t / (lk_dn_doormode == 2 ? 27.0f : 23.0f); int h = (int)((lk_dn_doormode == 2 ? 120.0f : 127.0f) * sqrtf(q) * q);   /* (iso doors: the pool a little longer, user 'ein bisschen Licht am Boden nach vorne') */
      for (k2 = 0; k2 < 2; k2++) { int u2 = U - sd * (2 * t - k2), v2 = V + t; if (u2 < 0 || v2 >= 1216 || u2 >= 2432 || LK_DN_PB(u2, v2)) continue; if (h > (int)lk_dn_pi[v2][u2]) lk_dn_pi[v2][u2] = (uint8)h; } } }
  if (sx1 >= 0) { static uint8 tb[1216][2432]; int pass2, x0 = sx0 - 4 < 0 ? 0 : sx0 - 4, x1 = sx1 + 4 > 2431 ? 2431 : sx1 + 4, y0 = sy0 - 4 < 0 ? 0 : sy0 - 4, y1 = sy1 + 4 > 1215 ? 1215 : sy1 + 4;   /* LK_DNSPILL v1: soft strip edges = 3 passes of a 3 x 3 box blur of the strip buffer, then stored as 64 + h / 2 where no opening lies */
    for (pass2 = 0; pass2 < 3; pass2++) { for (V = y0; V <= y1; V++) for (U = x0; U <= x1; U++) { int dx, dy, sm = 0, nn = 0;
        for (dy = -1; dy <= 1; dy++) for (dx = -1; dx <= 1; dx++) { int uu = U + dx, vv = V + dy; if (uu < 0 || vv < 0 || uu > 2431 || vv > 1215) continue; sm += lk_dn_sb[vv][uu]; nn++; }
        tb[V][U] = (uint8)(sm / nn); }
      for (V = y0; V <= y1; V++) for (U = x0; U <= x1; U++) lk_dn_sb[V][U] = tb[V][U]; }
    for (V = y0; V <= y1; V++) for (U = x0; U <= x1; U++) if (lk_dn_sb[V][U] >= 2 && lk_dn_pi[V][U] < 128) lk_dn_pi[V][U] = (uint8)(64 + lk_dn_sb[V][U] / 2); } }
  #undef LK_DN_PB
  { const char *e = getenv("LANDSTALKER_DN_PIDUMP"); if (e && *e) { char pth[600]; FILE *f; snprintf(pth, sizeof pth, "%%s_%%d.raw", e, lk_o_room); f = fopen(pth, "wb"); if (f) { fwrite(lk_dn_pi, 1, sizeof lk_dn_pi, f); fclose(f); } snprintf(pth, sizeof pth, "%%s_%%d_planes.raw", e, lk_o_room); f = fopen(pth, "wb"); if (f) { fwrite(lk_o_pa, 1, sizeof lk_o_pa, f); fwrite(lk_o_pb, 1, sizeof lk_o_pb, f); fclose(f); } } }   /* (+ 2026-11-18: lk_o_pa then lk_o_pb, 152 x 304 uint32 each: bit 16 present, low 11 bits tile, 0x800 h-flip) */   /* LK_DNSPILL v1 test aid: the picture map 2432 x 1216 bytes */
  lk_dn_pmok = (ts == 0 || nds) ? 2 : 1;
  #undef LK_DN_T
}
static void lk_dn_recheck(void) {   /* LK_DNSTREAM v1 (user 2026-11-16, recording rec_20261116_1549: 'die Lichtstrahlen am Boden ... wenn ich mit Nigel sprinte, dann verschwinden die'): the game streams
     the room picture in while Nigel walks; the door / window cells were found ONCE at room entry -> doors that came in later had no parallelogram / strip (only a flat black fill).  Once per frame
     a cheap signature of the cells holding a listed tile; when it changes (new door / window tiles streamed in), the cells and the picture map are rebuilt */
  static long lf = -1; static uint32_t sig = 0; long f = platform_frame_number(); int r, c; uint32_t h = 2166136261u;
  if (lk_dn_wmroom != lk_o_room) { lk_dn_wmask(); lk_dn_doorcells(); lf = -1; }
  if (f == lf) return; lf = f;
  if (lk_o_room < 0) return;
  { int ts = OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F; if (ts != 7 && ts != 0) return;
  for (r = 0; r < 152; r++) for (c = 0; c < 304; c++) { uint32 w = lk_o_pa[r][c]; int t; if (!(w & 0x10000)) continue; t = (int)(w & 0x7FF); if (ts == 0 ? t == 885 : (t == 1 || (t < 2048 && lk_dn_tix[t] >= 0))) h = (h ^ (uint32_t)(r * 304 + c) ^ ((uint32_t)t << 18)) * 16777619u; }
  if (h != sig) { struct timespec t0, t1; static int dbg = -1; if (dbg < 0) { const char *e = getenv("LANDSTALKER_DNSTREAM_DBG"); dbg = e ? atoi(e) : 0; } sig = h; clock_gettime(CLOCK_MONOTONIC, &t0); lk_dn_doorcells(); clock_gettime(CLOCK_MONOTONIC, &t1);
    if (dbg) printf("dnstream: frame %%ld room %%d cells rebuilt in %%.1f ms\n", f, lk_o_room, (t1.tv_sec - t0.tv_sec) * 1e3 + (t1.tv_nsec - t0.tv_nsec) / 1e6); } } }
static int lk_dn_iswt(uint32 c) { int t, k; if (!(c & 0x10000)) return 0; t = (int)(c & 0x7FF); lk_dn_recheck(); k = lk_dn_tix[t]; return k >= 0 ? lk_dn_tk[k] : 0; }   /* v3: a plane cell holds a window tile (LK_DNWIN2 v1: 1 window, 2 door) */
static int lk_dn_knee(int v) { return v <= 200 ? v : 200 + (v - 200) * 55 / (v - 200 + 55); }   /* LK_DNSTRIPSOFT v1: soft highlight knee (<= 255) */
int lk_dn_isstrip(int U, int V) { return lk_dn_pmok && lk_dn_wmroom == lk_o_room && U >= 0 && V >= 0 && U < 2432 && V < 1216 && lk_dn_pi[V][U] >= 64 && lk_dn_pi[V][U] < 128; }   /* LK_DNSTRIPLIT v1 (user 2026-11-20: 'vor einer Tuer mit dem Schwert schlagen, die Tuer wirft einen ganz komischen Schatten', Gumi / Destel / Mercator church): a DOOR STRIP pixel (64..127) is a gain on the ground colour BEFORE the light (as the GPU composition does); the CPU composition put it into the 'mix after the light' (emissive) = the sword / bounce pass skipped it = a hole of strip shape in the sword light */
int lk_dn_inopen(int U, int V) { return lk_dn_pmok && lk_dn_wmroom == lk_o_room && U >= 0 && V >= 0 && U < 2432 && V < 1216 && lk_dn_pi[V][U] >= 128 && lk_dn_pt(V >> 3, U >> 3) == 25; }   /* LK_DNSIGN25 v1: inside a door opening shape AND in a cell of tile 25: there the BACKDROP glows too (only there: the open roof hatches have transparent pixels inside their shape too, they keep their look; the skull sign tile 25 of the Gumi door to 605 is transparent in the opening's upper left cell; plane B has nothing there = backdrop black; that door lies in the widescreen margin of the view, so no margin test) */
int lk_dn_flk256(void) { long f = platform_frame_number(); return (int)(256.0f * (0.97f + 0.03f * sinf((float)f * 0.021f)));   /* LK_DNFLK v1: the openings only breathe slowly (was 0.90 .. 1.0 fast, all in one rhythm); the door lights flicker each on its own */ }   /* LK_DNGLOW v1: a fire inside flickers (doors / Massan windows only) */
static int lk_dn_winpix(const lk_o_fi_t *fi, int pick, int col, int U, int V) {
  long o; int ti, idx = pick & 15, r, g, b, w, k, sk; uint32_t c = (uint32_t)col, gl;
  if (lk_dn_pmok && lk_dn_wmroom == lk_o_room && (pick >> 4) != 0 && U >= 0 && V >= 0 && U < 2432 && V < 1216 && lk_dn_pi[V][U] && lk_dn_pi[V][U] < 128) { int v = lk_dn_pi[V][U], w0 = (int)(lk_dn_wk * lk_lt_fadek * 235.0f) * lk_dn_flk256() / 256;   /* LK_DNGLOW: the halo / light pool also on the other palette lines (the ground) */
    { r = (int)((c >> 16) & 255); g = (int)((c >> 8) & 255); b = (int)(c & 255); if (v >= 64) { int f = (v - 64) * 2 * w0 / 235; r += (r * 150 * f) / (127 * 127) + 100 * f / 127; g += (g * 110 * f) / (127 * 127) + 50 * f / 127; b += (b * 45 * f) / (127 * 127) + 12 * f / 127; r = lk_dn_knee(r); g = lk_dn_knee(g); b = lk_dn_knee(b);   /* (user: 'zu stark': about half) */   /* LK_DNSTRIPSOFT v1 (user 2026-11-20 'ja' to softening the hard door light edge): less proportional gain + a fixed warm part (the drawing's darker painted band along fences got much less than the path = a hard edge), and a soft knee above 200 instead of the hard clip (the path flattened to saturated orange) */ }
      else { int v2 = v * 2; r += 200 * v2 / 127 * w0 / 235; g += 116 * v2 / 127 * w0 / 235; b += 34 * v2 / 127 * w0 / 235; } }   /* LK_DNSPILL v1: 64..127 door strip = a gain on the colour; 1..63 halo = the old warm add */   /* LK_DNSPILL v1: the halo / strip brightens the ground's colours (light), no flat orange on top */ if (r > 255) r = 255; if (g > 255) g = 255; if (b > 255) b = 255;
    return (int)((c & 0xFF000000u) | ((uint32_t)r << 16) | ((uint32_t)g << 8) | (uint32_t)b); }
  sk = !fi && (c & 0xFFFFFFu) == 0 && lk_dn_inopen(U, V);   /* LK_DNSIGN25 v1: a BACKDROP pixel (no tile) inside an opening shape glows (the skull sign tile 25 is transparent in the opening's upper left cell; the caller passes fi 0 for the backdrop) */
  if ((pick >> 4) != 0 || (!sk && (!fi || !fi->t || fi->t < lk_o_tiles || fi->t >= lk_o_tiles + sizeof lk_o_tiles))) return col;
  o = sk ? 0 : (long)(fi->t - lk_o_tiles); ti = (int)(o >> 5);
  lk_dn_recheck();
  if (lk_dn_pmok == 1 || (lk_dn_pmok == 2 && U >= 0 && V >= 0 && U < 2432 && V < 1216 && lk_dn_pi[V][U])) {   /* LK_DNCHDOOR v1: pmok 2 = a tileset 0 room with a church portal: its picture map only where it is set, the windows keep the tile list */   /* LK_DNGLOW v1: Massan (tileset 7) only through the picture map: openings glow as a ramp (dark amber at the edge -> warm light in the middle), a halo warms what is around */
    int v = (U >= 0 && V >= 0 && U < 2432 && V < 1216) ? lk_dn_pi[V][U] : 0, w0 = (int)(lk_dn_wk * lk_lt_fadek * 235.0f) * lk_dn_flk256() / 256, iv, rr, gg, bb;
    if (!v) return col;
    if (v >= 128) { iv = v - 128; rr = (70 * (127 - iv) + 240 * iv) / 127; gg = (26 * (127 - iv) + 150 * iv) / 127; bb = (8 * (127 - iv) + 62 * iv) / 127;
      r = rr * w0 / 235; g = gg * w0 / 235; b = bb * w0 / 235; { int o0 = (int)((c >> 16) & 255), o1 = (int)((c >> 8) & 255), o2 = (int)(c & 255); r = (r * 154 + o0 * 102) / 256; g = (g * 154 + o1 * 102) / 256; b = (b * 154 + o2 * 102) / 256; } }   /* LK_DNFLK v1 (user: 'leicht transparent', '70 %%', then '60 %% Deckkraft'): 60 %% over the drawing */
    else { { r = (int)((c >> 16) & 255); g = (int)((c >> 8) & 255); b = (int)(c & 255); if (v >= 64) { int f = (v - 64) * 2 * w0 / 235; r += (r * 150 * f) / (127 * 127) + 100 * f / 127; g += (g * 110 * f) / (127 * 127) + 50 * f / 127; b += (b * 45 * f) / (127 * 127) + 12 * f / 127; r = lk_dn_knee(r); g = lk_dn_knee(g); b = lk_dn_knee(b);   /* (user: 'zu stark': about half) */   /* LK_DNSTRIPSOFT v1 (user 2026-11-20 'ja' to softening the hard door light edge): less proportional gain + a fixed warm part (the drawing's darker painted band along fences got much less than the path = a hard edge), and a soft knee above 200 instead of the hard clip (the path flattened to saturated orange) */ }
      else { int v2 = v * 2; r += 200 * v2 / 127 * w0 / 235; g += 116 * v2 / 127 * w0 / 235; b += 34 * v2 / 127 * w0 / 235; } }   /* LK_DNSPILL v1: 64..127 door strip = a gain on the colour; 1..63 halo = the old warm add */   /* LK_DNSPILL v1: the halo / strip brightens the ground's colours (light), no flat orange on top */ if (r > 255) r = 255; if (g > 255) g = 255; if (b > 255) b = 255; }
    return (int)((c & 0xFF000000u) | ((uint32_t)r << 16) | ((uint32_t)g << 8) | (uint32_t)b); }
  if (ti < 0 || ti >= 2048 || (k = lk_dn_tix[ti]) < 0) return col;
  if (idx != 1 && idx != 14 && idx != 15 && idx != 5 && idx != 2 && idx != 13) return col;   /* (13: church glass, LK_DNCHGLASS v2; only church masks hold index 13 pixels) */
  if (k >= 0 && !(lk_dn_tm[k][fi->iy & 7] >> (fi->ix & 7) & 1)) return col;
  gl = idx == 1 ? 0xFFC864u : idx == 14 ? 0xE89A48u : 0xE0903Cu;   /* warm lamp light; the darker glass a deeper orange; LK_DNWIN2: dark openings (15) and their dither (5 / 2) ONE even warm colour (user 2026-11-16: a lighter dither looked unclean) */
  w = (int)(lk_dn_wk * lk_lt_fadek * 235.0f); if (idx == 15 || idx == 5 || idx == 2 || idx == 13) w = w * 200 / 235;   /* (v4: fades with the palette; LK_DNWIN2: dark openings a bit weaker, the same integer steps as the GPU composition) */
  r = (int)((c >> 16) & 255); g = (int)((c >> 8) & 255); b = (int)(c & 255); if (idx == 5 || idx == 2) r = g = b = 0;   /* the dither pixels of an opening blend from black like its black pixels: one even fill (user: the round window's checker) */
  r += (((int)(gl >> 16) & 255) - r) * w / 256; g += (((int)(gl >> 8) & 255) - g) * w / 256; b += ((int)(gl & 255) - b) * w / 256;
  return (int)((c & 0xFF000000u) | ((uint32_t)r << 16) | ((uint32_t)g << 8) | (uint32_t)b); }
static float lk_dn_cloudf(void) { return lk_dn_on ? lk_dn_sunk : 1.0f; }   /* tools/patch_clouds.py: no cloud shadows at night */
void lk_dn_fasttoggle(void) { extern void lk_osd_say(const char *t); char m[40]; if (lk_dn_fast < 0) lk_dn_fast = 0; lk_dn_fast = !lk_dn_fast;   /* pad L5 + R5 together (src/input.c) */
  if (lk_dn_t < 0.0) lk_dn_t = 9.0;
  snprintf(m, sizeof m, "TIMELAPSE %%s %%02d:%%02d", lk_dn_fast ? "ON" : "OFF", (int)lk_dn_t, (int)(fmod(lk_dn_t, 1.0) * 60.0)); lk_osd_say(m); }
static void lk_dn_save(void) { const char *h = getenv("HOME"); char pth[512]; FILE *f; snprintf(pth, sizeof pth, "%%s/.landstalker_daytime", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%%.3f\n", lk_dn_t); fclose(f); } }
static void lk_dn_cancel(void) {   /* a new room: no step in progress, the target direction is built at once */
  lk_dn_upd = 0; lk_dn_mix = 0;
  if (lk_dn_get() && lk_dn_t >= 0.0) { float az, el; lk_dn_eval(lk_dn_t, &az, &el); lk_lt_azt = az; lk_lt_elt = el; lk_dn_st0 = -1.0; }   /* LK_DNROOMSUN v1 (user 2026-11-22, inn = morning #24: the sun swept back from the night when leaving the house): the target comes from the CURRENT clock, not the last outdoor frame (indoors the target is not updated) */
  if (lk_lt_azt >= 0.0f) { lk_lt_azd = lk_lt_azt; lk_lt_eld = lk_lt_elt; } }
static void lk_dn_frame(long fr, int idle) {   /* once per lit frame in lk_lt_step, before the prefetch: time, target sun, sun steps */
  extern void lk_osd_say(const char *t); char m[48]; static long lastsay;
  if (lk_dn_dbg < 0) { const char *e = getenv("LANDSTALKER_DN_DBG"), *l = getenv("LANDSTALKER_DAYLEN"); lk_dn_dbg = e ? atoi(e) : 0; if (l && atof(l) > 0.05) lk_dn_len = atof(l); }
  if (lk_dn_fast < 0) { const char *e = getenv("LANDSTALKER_TIMELAPSE"); lk_dn_fast = e && atoi(e) > 0; }
  if (lk_lt_azt < 0.0f) { lk_lt_azt = lk_lt_azd; lk_lt_elt = lk_lt_eld; }
  { static const char *at = (const char *)1;   /* test aid LANDSTALKER_SUN_AT="frame:az:el,..." (without the cycle) */
    if (at == (const char *)1) at = getenv("LANDSTALKER_SUN_AT");
    if (at) { char l[256], *t; snprintf(l, sizeof l, "%%s", at); for (t = strtok(l, ","); t; t = strtok(NULL, ",")) { long f; float a2, e2; if (sscanf(t, "%%ld:%%f:%%f", &f, &a2, &e2) == 3 && f == fr) { lk_lt_azt = a2; lk_lt_elt = e2; lk_lt_sunmov = 1; } } } }
  if (lk_dn_get()) {
    if (lk_dn_t < 0.0) { const char *e = getenv("LANDSTALKER_DAYTIME"), *h = getenv("HOME"); char pth[512]; FILE *f; lk_dn_t = 9.0;   /* the time of day goes on where it was (~/.landstalker_daytime), first start 9:00 */
      snprintf(pth, sizeof pth, "%%s/.landstalker_daytime", h ? h : "."); if ((f = fopen(pth, "r"))) { double v; if (fscanf(f, "%%lf", &v) == 1 && v >= 0.0 && v < 24.0) lk_dn_t = v; fclose(f); }
      if (e) lk_dn_t = fmod(atof(e) + 24.0, 24.0); }
    { double sc = lk_dn_scrub, before = lk_dn_t; lk_dn_scrub -= sc;
      lk_dn_t = fmod(lk_dn_t + sc + (lk_dn_fast ? 24.0 / 3600.0 : 24.0 / (lk_dn_len * 3600.0)) + 48.0, 24.0);   /* normal: a day in LANDSTALKER_DAYLEN minutes (24 = one hour per minute); time-lapse: a day in 60 s */
      if ((sc != 0.0 && fr - lastsay >= 6) || (lk_dn_fast && (int)before != (int)lk_dn_t)) { snprintf(m, sizeof m, "%%02d:%%02d", (int)lk_dn_t, (int)(fmod(lk_dn_t, 1.0) * 60.0)); lk_osd_say(m); lastsay = fr; } }
    if (fr %% 1800 == 0) lk_dn_save(); }
  lk_dn_on = lk_dn_get() && lk_lt_sun;
  lk_dn_win = 0;
  if (!lk_dn_on) { lk_dn_sunk = 1.0f; lk_dn_night = 0; }
  else { float az, el, k; lk_dn_eval(lk_dn_t, &az, &el); lk_lt_azt = az; lk_lt_elt = el;
    k = (1.08f - lk_lt_sS) / (lk_lt_sd[2] > 0.2f ? lk_lt_sd[2] : 0.2f); lk_dn_sun3[0] *= k; lk_dn_sun3[1] *= k; lk_dn_sun3[2] *= k;
    lk_dn_wk = 1.0f - lk_dn_sunk; lk_dn_win = lk_dn_wk > 0.02f && lk_o_room >= 0 && ((OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 0 || (OB(OL(0xA0A00) + 8u * (uint32_t)lk_o_room + 4u) & 0x1F) == 7); }   /* v2 lit windows (tileset 0) */   /* the sun strength of lk_lt_sunset for the direction the blocks show */
  if (!lk_lt_sun) return;
  if (lk_dn_upd == 0 && idle) { float taz = lk_lt_azt, tel = lk_lt_elt, daz, del; int smooth = lk_dn_on;
    if (smooth) {   /* LK_DAYNIGHT v5 SMOOTH STEPS (user 2026-11-06: 'Schatten ruckeln Stueck fuer Stueck statt smooth mit dem Sonnenstand zu wandern'): the next direction is where the light will be
         LANDSTALKER_DN_LOOK game hours (0.12 = ~1.6 deg) after the shown one; the crossfade then follows the clock over the whole step (was: a jump + 0.35 s fade every 1.5 deg) */
      static double look = -1.0; double dt; if (look < 0.0) { const char *e = getenv("LANDSTALKER_DN_LOOK"); look = e ? atof(e) : 0.12; if (look < 0.02) look = 0.02; if (look > 1.0) look = 1.0; }
      dt = lk_dn_st0 < 0.0 ? 99.0 : fmod(lk_dn_t - lk_dn_st0 + 48.0, 24.0); if (dt > 12.0) dt -= 24.0;
      if (lk_dn_st0 < 0.0 || dt > 2.0 * look || dt < -look) lk_dn_st0 = lk_dn_t;   /* first step / a jump of the clock: the step starts now (the blocks show their direction until the swap) */
      lk_dn_st1 = fmod(lk_dn_st0 + look, 24.0); lk_dn_dir(lk_dn_st1, &taz, &tel); }
    daz = fabsf(fmodf(taz - lk_lt_azd + 540.0f, 360.0f) - 180.0f); del = fabsf(tel - lk_lt_eld);
    if (smooth ? (daz >= 0.05f || del >= 0.05f) : (daz >= 1.5f || del >= 1.0f)) { float a = taz * 3.14159265f / 180.0f, e = tel * 3.14159265f / 180.0f;   /* a SUN STEP: the next direction, its early exit field; the worker computes the blocks' share */
      lk_dn_naz = taz; lk_dn_nel = tel; lk_lt_sdn[0] = cosf(a) * cosf(e); lk_lt_sdn[1] = sinf(a) * cosf(e); lk_lt_sdn[2] = sinf(e);
      lk_dn_hdok = 0; lk_dn_gen++; lk_dn_upd = 1; lk_dn_mix = 0;   /* (the worker computes lk_lt_hdn first, lk_lt_jobrun) */
      if (lk_lt_sunmov && !lk_dn_get()) { snprintf(m, sizeof m, "SUN DIR %%d HEIGHT %%d", (int)(lk_lt_azt + 0.5f) %% 360, (int)(lk_lt_elt + 0.5f)); lk_osd_say(m); printf("sun: azimuth %%.0f elevation %%.0f (frame %%ld)\n", lk_lt_azt, lk_lt_elt, fr); }
      lk_lt_sunmov = 0;
      if (lk_dn_dbg) printf("daynight: frame %%ld time %%.2f step to az %%.1f el %%.1f\n", fr, lk_dn_t, lk_dn_naz, lk_dn_nel); } }
  if (lk_dn_upd == 1 && idle) { if (!lk_dn_hdok) lk_lt_hdcalc(lk_lt_sdn, lk_lt_hdn), lk_dn_hdok = 1; lk_dn_upd = 2; }   /* the next direction's early exit field (the GPU blocks compute their own next sun share; no CPU blocks since 2026-11-12) */
  else if (lk_dn_upd == 2) { int rate = lk_dn_fast ? 40 : 12;   /* crossfade ~0.35 s (time-lapse ~0.1 s) */
    if (lk_dn_on && lk_dn_st0 >= 0.0) { double span = fmod(lk_dn_st1 - lk_dn_st0 + 48.0, 24.0), dt = fmod(lk_dn_t - lk_dn_st0 + 48.0, 24.0); int tgt; if (dt > 12.0) dt = 0.0;   /* v5: follow the clock, never faster than the old fade */
      tgt = span > 1e-6 ? (int)(256.0 * dt / span) : 256; if (tgt > 256) tgt = 256; if (tgt > lk_dn_mix) lk_dn_mix = tgt < lk_dn_mix + rate ? tgt : lk_dn_mix + rate; }
    else lk_dn_mix += rate;
    if (lk_dn_mix > 256) lk_dn_mix = 256;
    if (lk_dn_dbg >= 2) printf("daynight: frame %%ld time %%.4f mix %%d\n", fr, lk_dn_t, lk_dn_mix);
    if (lk_dn_mix >= 256 && idle) {   /* swap: the blocks show the new direction */
      memcpy(lk_lt_sd, lk_lt_sdn, sizeof lk_lt_sd); memcpy(lk_lt_hd, lk_lt_hdn, sizeof lk_lt_hd); lk_lt_azd = lk_dn_naz; lk_lt_eld = lk_dn_nel;
      lk_lt_sK = (1.08f - lk_lt_sS) / (lk_lt_sd[2] > 0.2f ? lk_lt_sd[2] : 0.2f); lk_dn_upd = 0; lk_dn_mix = 0; if (lk_dn_on) lk_dn_st0 = lk_dn_st1; } }
  { float m = lk_dn_upd == 2 ? (float)lk_dn_mix * (1.0f / 256.0f) : 0.0f, l; int k;   /* v5: the figures' sun shadows turn with the blended direction */
    for (k = 0; k < 3; k++) lk_lt_sdf[k] = lk_lt_sd[k] + (lk_lt_sdn[k] - lk_lt_sd[k]) * m; l = sqrtf(lk_lt_sdf[0] * lk_lt_sdf[0] + lk_lt_sdf[1] * lk_lt_sdf[1] + lk_lt_sdf[2] * lk_lt_sdf[2]);
    if (l > 1e-6f) for (k = 0; k < 3; k++) lk_lt_sdf[k] /= l; else memcpy(lk_lt_sdf, lk_lt_sd, sizeof lk_lt_sdf); }
}
static float lk_lt_fadecalc(void) {   /* v5: colour sum of the 64 colours the own renderer DRAWS with this frame (lk_o_pix) / of the room's palette words ($FF0080, Mega Drive word 0BBB0GGG0RRR0, x 36)
     (user 2026-11-06 recording rec_20261106_1305, KN cave 171: light shafts drawn over the black pause of a room change; v4 used the RAM palette $FF0ED0, which still held the full colours
     there, and returned 1 when the room palette was empty) */
  int i; long a = 0, t = 0;
  for (i = 0; i < 64; i++) { uint32_t c = (uint32_t)lk_o_colour(112, i); int w0 = UW(0xFF0080 + 2 * i);   /* (the colour really drawn: also the effect palettes lk_o_fxpix of a fade) */ a += (long)((c >> 16) & 255) + (long)((c >> 8) & 255) + (long)(c & 255); t += 36L * (((w0 >> 1) & 7) + ((w0 >> 5) & 7) + ((w0 >> 9) & 7)); }
  if (t < 200) return 0.0f;   /* no room palette (loading): nothing to add */
  if (!(LK_REG(1) & 0x40) || lk_loadroom_on()) return 0.0f;   /* v5: display switched off / a room is being loaded (the black pause of a room change: rec_20261106_1305 frames 3374..3387, 3643..3647) */
  { float k = a >= t ? 1.0f : (float)a / (float)t; return k * k; } }   /* squared: the darkest fade steps (0.13..0.17) leave ~3 %% of the added light; the room itself is still black there */
static void lk_lt_step(void) {   /* once per frame: room / height map change, flicker, figures */
  int idle = 1;   /* (no CPU light worker any more, 2026-11-12) */
  long fr = platform_frame_number(); int x, y, k, j; uint32_t h = 2166136261u; uint32_t a;
  lk_lt_frame = fr;
  if (lk_lt_dbg < 0) { const char *e = getenv("LANDSTALKER_LIGHTING_DBG"); lk_lt_dbg = e ? atoi(e) : 0; }
  { extern int lk_or_hmw(int x, int y, int w); for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) h = (h ^ (uint32_t)lk_or_hmw(x, y, UW(0xFFD192 + 148 * y + 2 * x))) * 16777619u; }   /* (LK_OWNROOM v17: an own room's door cells muted for a walk in count as unchanged; any other cell = the RAM word) */
  { extern int lk_ltd_poll(void); extern unsigned lk_lt_mgen; if (lk_ltd_poll()) { lk_lt_room = -2; lk_lt_mgen++; } }   /* LK_LTDATABIN v1: new light data file (test aid LANDSTALKER_LIGHTDATA): rebuild the room's light */
  { static int lastopt = -1; if (lk_lt_get() != lastopt) { lastopt = lk_lt_get(); lk_lt_room = -2; } }   /* v6: the option changes what is built (flames, sun) */
  if (lk_o_room != lk_lt_room || h != lk_lt_hash) { lk_lt_room = lk_o_room; lk_lt_hash = h; lk_lt_retry = 12; lk_lt_newroom(); }
  else if (lk_lt_nfl == 0 && lk_lt_retry > 0 && (fr & 7) == 0 && !lk_or_room_on(lk_o_room)) { lk_lt_retry--;   /* (not in an own room: its picture is fixed from the start; a rebuild while the camera follows the walk in made the light jump, user 2026-12-12) */ if ((!lk_lt_sun && !lk_lt_aor) || lk_lt_pahash() != lk_lt_pah) lk_lt_newroom(); }   /* v8: room light rooms like the sun: only when the picture changed */
  else if ((fr & 7) == 0) { int q; for (q = 0; q < lk_lt_nfl; q++) if (lk_lt_l[q].base == 0x09700A && !lk_lt_l[q].lava) { int rr = lk_lt_cfr[q], cc = lk_lt_cfc[q], ta = (lk_o_pa[rr][cc] & 0x10000) ? (int)(lk_o_pa[rr][cc] & 0x7FF) : -1, tb = (lk_o_pb[rr][cc] & 0x10000) ? (int)(lk_o_pb[rr][cc] & 0x7FF) : -1;
      if (!(ta >= 932 && ta <= 935) && !(tb >= 932 && tb <= 935)) { if (lk_lt_dbg == 1) printf("crypt fire: room %%d light %%d went out (frame %%ld)\n", lk_o_room, q, fr); lk_lt_newroom(); break; } } }   /* LK_CRYPTFIRE v1: a solved riddle puts the brazier out (the game swaps the picture tiles, not the height map): rebuild the lights */
  lk_lt_fadek = lk_lt_fadecalc(); { static int fd = -1; if (fd < 0) { const char *e = getenv("LANDSTALKER_DN_DBG"); fd = e ? atoi(e) : 0; } if (fd == 2 && lk_lt_fadek < 0.995f) printf("fade: frame %%ld room %%d k %%.2f\n", fr, lk_o_room, lk_lt_fadek); }   /* v4 */
  { static int fd3 = -1; if (fd3 < 0) { const char *e = getenv("LANDSTALKER_DN_DBG"); fd3 = e ? atoi(e) : 0; } if (fd3 == 3) { int q, nw = 0, nwl = 0; for (q = 0; q < lk_lt_nl; q++) if (lk_lt_l[q].lava == 2) { nw++; if (lk_lt_flk[q] > 0.004f) nwl++; } printf("dnlights: frame %%ld nl %%d windows %%d lit %%d dn_on %%d wk %%.2f fade %%.2f flk0 %%.2f nf %%d nfb %%d fmall %%d\n", fr, lk_lt_nl, nw, nwl, lk_dn_on, lk_dn_wk, lk_lt_fadek, lk_lt_nl ? lk_lt_flk[lk_lt_nfl] : 0.0f, lk_lt_nf, lk_lt_nfb, lk_lt_fmall); } }   /* test aid */
  lk_dn_frame(fr, idle);   /* LK_DAYNIGHT v1: the time of day, the sun test aid (L5 + right stick) and smooth sun steps (was: drop every block when the sun moved) */
  lk_lt_on = (lk_lt_nl > 0 || lk_lt_sun || lk_lt_aor) && !lk_hd_n;   /* v8: room light */
  lk_lt_shstep(fr);   /* v8 dust motes */
  if (lk_lt_on) lk_am_step(fr); else if (lk_am_dn) { int jj; for (jj = 0; jj < lk_am_dn; jj++) lk_am_map[lk_am_dl[jj]] = 0; lk_am_dn = 0; }   /* v8 ambient particles */
  { static int tv = -1; static struct timespec tl; static double sum, mx; static int n, over; struct timespec tn;   /* test aid LANDSTALKER_LT_TIME=1: headless frame time (emulation + picture) between two lit frames, per 300 frames */
    if (tv < 0) { const char *e = getenv("LANDSTALKER_LT_TIME"); tv = e ? atoi(e) : 0; if (tv < 0) tv = 0; }   /* 2 = also every frame > 12 ms */
    if (tv) { clock_gettime(CLOCK_MONOTONIC, &tn); if (tl.tv_sec) { double d = (double)(tn.tv_sec - tl.tv_sec) * 1000.0 + (double)(tn.tv_nsec - tl.tv_nsec) / 1e6; if (d < 200.0) { sum += d; n++; if (d > mx) mx = d; if (d > 12.0) over++; if (d > 12.0 && tv >= 2) printf("ltslow: frame %%ld room %%d %%.1f ms (sun step %%d)\n", fr, lk_o_room, d, lk_dn_upd); } }
      tl = tn; if (n >= 300) { printf("lttime: frame %%ld room %%d avg %%.2f ms max %%.1f ms >12ms %%d\n", fr, lk_o_room, sum / n, mx, over); sum = mx = 0.0; n = over = 0; } } }
  lk_lt_umin = lk_lt_vmin = 1 << 30; lk_lt_umax = lk_lt_vmax = -(1 << 30);
  for (k = 0; k < lk_lt_nl; k++) lk_lt_flk[k] = lk_lt_l[k].lava == 2 ? (lk_dn_on ? lk_dn_wk * lk_lt_fadek * (lk_dn_ldoor[k] ? 1.0f + 0.08f * sinf((float)fr * 0.043f + (float)k * 2.39f) + 0.05f * sinf((float)fr * 0.117f + (float)k * 1.13f) + 0.03f * sinf((float)fr * 0.29f + (float)k * 0.61f) : 1.0f) : 0.0f) :   /* LK_DNFLK v1 (user 2026-11-16: 'die Lichter flackern ein bisschen sehr schnell und alle im gleichen Rhythmus'): each door light its own slow fire flicker */ lk_lt_l[k].lava ? 1.0f + 0.10f * sinf((float)fr * 0.045f + (float)k * 0.9f)   /* LK_DAYNIGHT v3: window lights burn with the window glow; lava: slow glow */
                                                 : 1.0f + 0.12f * sinf((float)fr * 0.21f + (float)k * 2.1f) + 0.06f * sinf((float)fr * 0.53f + (float)k * 1.3f);
  {   /* v3 sword glow (user 2026-11-03: all swords except the basic one, in the sword's colour): only where the room is lit; stronger while swinging */
    static const float swc[5][3] = { { 0, 0, 0 }, { 1.0f, 0.50f, 0.15f }, { 0.45f, 0.75f, 1.0f }, { 0.95f, 0.85f, 0.35f }, { 0.35f, 1.0f, 0.45f } };   /* Magic, Ice, Thunder, Gaia (lk_sfx_tint) */
    int sw = SB(0xFF114E) & 0xFF, swt = lk_lt_swtest(), act = SB(0xFF542C) & 0x0F, swing = act >= 1 && act <= 4; float want;
    if (swt) sw = swt < 0 ? 0 : swt;
    lk_lt_swon = lk_lt_on && (lk_lt_nfl > 0 || (lk_dn_on && lk_dn_sunk < 0.7f)) && sw >= 1 && sw <= 4;   /* v5: not in rooms lit only by the sun; LK_DAYNIGHT v2: outdoors at dusk / night too (user 2026-11-06: 'nachts sollten die Schwerteffekte auch draussen Licht abgeben') */
    want = swing ? 1.0f : 0.0f;   /* user 2026-11-03: no light while walking, only while swinging */ lk_lt_swk += (want - lk_lt_swk) * (want > lk_lt_swk ? 0.6f : 0.15f);
    if (lk_lt_swk < 0.02f) lk_lt_swon = 0;
    { static int sd = -1; if (sd < 0) sd = getenv("LANDSTALKER_SW_DBG") != NULL; if (sd && (swing || lk_lt_swk > 0.02f)) printf("swdbg: frame %%ld act %%X sw %%d swk %%.2f swon %%d lt_on %%d nfl %%d dn_on %%d sunk %%.2f pos %%d,%%d,%%d\n", fr, SB(0xFF542C) & 0xFF, sw, lk_lt_swk, lk_lt_swon, lk_lt_on, lk_lt_nfl, lk_dn_on, lk_dn_sunk, SW(0xFF5414), SW(0xFF5416), (int)(int16_t)SW(0xFF5412)); }   /* test aid */
    if (lk_lt_swon) { float f = (1.0f + 0.05f * sinf((float)fr * 0.3f)) * (lk_lt_nfl > 0 || !lk_dn_on ? 1.0f : (0.7f - lk_dn_sunk) / 0.7f * 1.3f);   /* (outdoors: grows as the sun fades) */
      lk_lt_sw.x = (float)SW(0xFF5414); lk_lt_sw.y = (float)SW(0xFF5416); lk_lt_sw.z = (float)(int16_t)SW(0xFF5412) + 18.0f;
      lk_lt_sw.r = swc[sw][0] * lk_lt_swk * 0.8f * f; lk_lt_sw.g = swc[sw][1] * lk_lt_swk * 0.8f * f; lk_lt_sw.b = swc[sw][2] * lk_lt_swk * 0.8f * f; lk_lt_sw.lava = 0; }
  }
  lk_lt_nf = 0;
  for (a = 0xFF11DE; a < 0xFF11DE + 40 && lk_lt_nf < 16; a += 2) {
    int o = SW(a), b, ax, ay; if (o & 0x8000) break;
    b = 0xFF5400 + o; ax = SW(b + 0x0E) - 128; ay = SW(b + 0x10) - 128;
    if (ax == -128 && ay == -128) continue;
    lk_lt_f[lk_lt_nf].fx = (float)SW(b + 0x14); lk_lt_f[lk_lt_nf].fy = (float)SW(b + 0x16); lk_lt_f[lk_lt_nf].fz = (float)(int16_t)SW(b + 0x12);
    lk_lt_f[lk_lt_nf].ax = ax; lk_lt_f[lk_lt_nf].ay = ay; lk_lt_f[lk_lt_nf].tag = (o >> 7) + 1; lk_lt_f[lk_lt_nf].type = SB(b + 0x3B) & 0xFF;
    lk_lt_f[lk_lt_nf].sun = lk_lt_sun ? lk_lt_sd[2] * fminf(lk_lt_sunvis(lk_lt_f[lk_lt_nf].fx, lk_lt_f[lk_lt_nf].fy, lk_lt_f[lk_lt_nf].fz + 20.0f, 0), lk_lt_plantvis(lk_lt_f[lk_lt_nf].fx, lk_lt_f[lk_lt_nf].fy, lk_lt_f[lk_lt_nf].fz + 20.0f)) : lk_lt_key ? lk_lt_keyvis(lk_lt_f[lk_lt_nf].fx, lk_lt_f[lk_lt_nf].fy, lk_lt_f[lk_lt_nf].fz + 20.0f) : 0.0f;
    lk_lt_bushlegs(&lk_lt_f[lk_lt_nf]);
    lk_lt_nf++;
  }
  { int q, nj = -1; lk_sf_n = 0;   /* LK_STATFIG v1: statues drawn in the room picture join the figures (their world foot; the screen anchor through Nigel's own picture -> sprite offset) */
    for (j = 0; j < lk_lt_nf; j++) if (lk_lt_f[j].tag == 1) { nj = j; break; }
    if (nj >= 0 && lk_sf_on()) for (q = 0; lk_sf_tab[q][0] >= 0 && lk_lt_nf < 16 && lk_sf_n < 2; q++) if (lk_sf_tab[q][0] == lk_o_room) {
      const lk_lt_fig *N = &lk_lt_f[nj]; lk_lt_fig *F = &lk_lt_f[lk_lt_nf]; float du = (float)N->ax - (N->fx - N->fy), dv = (float)N->ay - ((N->fx + N->fy) * 0.5f - N->fz);
      F->fx = (float)lk_sf_tab[q][1]; F->fy = (float)lk_sf_tab[q][2]; F->fz = (float)lk_sf_tab[q][3];
      F->ax = (int)lroundf(F->fx - F->fy + du); F->ay = (int)lroundf((F->fx + F->fy) * 0.5f - F->fz + dv); F->tag = 240 + lk_sf_n; F->type = -1; F->bsplit = 0.0f;
      F->sun = lk_lt_sun ? lk_lt_sd[2] * fminf(lk_lt_sunvis(F->fx, F->fy, F->fz + 20.0f, 0), lk_lt_plantvis(F->fx, F->fy, F->fz + 20.0f)) : lk_lt_key ? lk_lt_keyvis(F->fx, F->fy, F->fz + 20.0f) : 0.0f;
      lk_sf_q[lk_sf_n++] = q; lk_lt_nf++; } }
  lk_lt_nfb = 0;
  if (lk_lt_key && lk_lt_sd[2] > 0.05f) { float du = lk_lt_sd[0] - lk_lt_sd[1], dv = (lk_lt_sd[0] + lk_lt_sd[1]) * 0.5f - lk_lt_sd[2], tm = 120.0f / lk_lt_sd[2], ex = -tm * du, ey = -tm * dv;   /* v8: a shadow point lies at most 64 below the foot (t <= (56 + 64) / sd_z) */
    for (j = 0; j < lk_lt_nf; j++) { float *B = lk_lt_fb[lk_lt_nfb]; lk_lt_fbj[lk_lt_nfb++] = j;
      B[0] = (float)lk_lt_f[j].ax - 20.0f; B[2] = (float)lk_lt_f[j].ax + 20.0f; B[1] = (float)lk_lt_f[j].ay - 60.0f; B[3] = (float)lk_lt_f[j].ay + 10.0f;
      B[4] = fabsf(ex) > 0.5f ? 1.0f / ex : 0.0f; B[5] = fabsf(ey) > 0.5f ? 1.0f / ey : 0.0f;
      B[6] = B[0] + (ex < 0.0f ? ex : 0.0f); B[8] = B[2] + (ex > 0.0f ? ex : 0.0f); B[7] = B[1] + (ey < 0.0f ? ey : 0.0f); B[9] = B[3] + (ey > 0.0f ? ey : 0.0f); B[10] = ex; B[11] = ey; } }
  if (lk_lt_key) { int q;   /* v8 (user 2026-11-05: 'die Lichtstrahlen sollten sich auch auf Schatten von Figuren auswirken'): a figure standing in a shaft: its short shadow region along the shaft */
    for (q = 0; q < lk_lt_nsh; q++) { const lk_lt_shaft_t *S = &lk_lt_sh[q]; float du = S->d[0] - S->d[1], dv = (S->d[0] + S->d[1]) * 0.5f - S->d[2], tm = 120.0f / S->d[2], ex = -tm * du, ey = -tm * dv;
      for (j = 0; j < lk_lt_nf && lk_lt_nfb < 512; j++) { const lk_lt_fig *F = &lk_lt_f[j]; float sz = (F->fz - S->z) / S->d[2], axx = S->x + S->d[0] * sz, ayy = S->y + S->d[1] * sz, dd = sqrtf((F->fx - axx) * (F->fx - axx) + (F->fy - ayy) * (F->fy - ayy)); float *B;
        if (dd > S->r * 1.3f + 24.0f) continue;
        B = lk_lt_fb[lk_lt_nfb]; lk_lt_fbj[lk_lt_nfb++] = j;
        B[0] = (float)F->ax - 20.0f; B[2] = (float)F->ax + 20.0f; B[1] = (float)F->ay - 60.0f; B[3] = (float)F->ay + 10.0f;
        B[4] = fabsf(ex) > 0.5f ? 1.0f / ex : 0.0f; B[5] = fabsf(ey) > 0.5f ? 1.0f / ey : 0.0f;
        B[6] = B[0] + (ex < 0.0f ? ex : 0.0f); B[8] = B[2] + (ex > 0.0f ? ex : 0.0f); B[7] = B[1] + (ey < 0.0f ? ey : 0.0f); B[9] = B[3] + (ey > 0.0f ? ey : 0.0f); B[10] = ex; B[11] = ey; } } }

  for (k = 0; k < lk_lt_nl; k++) for (j = 0; j < lk_lt_nf; j++) {
    float dx = lk_lt_l[k].x - lk_lt_f[j].fx, dy = lk_lt_l[k].y - lk_lt_f[j].fy, dz = lk_lt_l[k].z - lk_lt_f[j].fz - 20.0f;
    float hd = sqrtf(dx * dx + dy * dy);
    { static int prr = -1; float pr; if (prr < 0) { const char *e = getenv("LANDSTALKER_LT_PAIRRAD"); prr = e ? atoi(e) != 0 : 1; }
      /* LK_LTPAIRRAD v1 (2026-11-12, user rec_20261112_1808 room 62: 'beim Hin- und Hergehen verschwindet Nigels Schatten ploetzlich'): the pair test used the fixed 120 + 24 although the castle
         standing torches reach 260 (L->rad): at 144 units the figure's shadow switched off while the torch still lit the floor around it.  Now each light's own reach.  LANDSTALKER_LT_PAIRRAD=0 = old. */
      pr = (prr && lk_lt_l[k].rad > 0.0f ? lk_lt_l[k].rad : LK_LT_RAD) + 24.0f;
      lk_lt_pair[k][j] = dx * dx + dy * dy + dz * dz < pr * pr && !(lk_lt_l[k].lava == 2 && lk_lt_flk[k] <= 0.004f); if (lk_dn_ldoor[k]) lk_lt_pair[k][j] = 0; { static int bf = -1; int ty = lk_lt_f[j].type; if (bf < 0) { const char *e = getenv("LANDSTALKER_LT_BOOKFL"); bf = e ? atoi(e) != 0 : 1; }   /* LK_LTBOOKFL v1 (user 2026-11-22 rec_20261122_2223 church 699: 'ganz komische, duenne Schattenstriche weg von den Buechern'): the four books of the
      church bench (entity types 209 / 225 / 226 / 227, flat props on the bench at 16, the wall candles right behind and beside them) cast no FLAME figure shadow: their card shadow from a light that close
      became thin streaks; they keep the round shading (user: books stay figures for 2.0).  Test aid LANDSTALKER_LT_BOOKFL=0 = old */
      if (bf && (ty == 209 || ty == 225 || ty == 226 || ty == 227) && lk_lt_l[k].lava != 2) lk_lt_pair[k][j] = 0; } if (lk_lt_l[k].lava == 2 && (hd < 28.0f || dz < 0.0f) && lk_lt_winnear()) lk_lt_pair[k][j] = 0; { static int fo = -9; if (fo == -9) { const char *e = getenv("LANDSTALKER_LT_FIGSH_ONLY"); fo = e ? atoi(e) : -1; } if (fo != -1 && k != fo) lk_lt_pair[k][j] = 0; } }   /* test aid (2026-11-19): LANDSTALKER_LT_FIGSH_ONLY=K = only light K casts figure shadows, -2 = none */   /* LK_DNFIG v1 (user 2026-11-16: 'beim Schwertschlag harte Kante wenn Nigel dort steht'): a Massan door light is a wide glowing opening, not a point: no hard figure shadow from it */   /* (LK_DAYNIGHT v3: an unlit window light casts no figure shadow) */
    if (hd < 1.0f) { lk_lt_pn[k][j][0] = 0.7071f; lk_lt_pn[k][j][1] = 0.7071f; } else { lk_lt_pn[k][j][0] = dx / hd; lk_lt_pn[k][j][1] = dy / hd; }   /* v4 */
  }
  { static long pf = -2; if (pf == -2) { const char *e = getenv("LANDSTALKER_LT_PAIRDBG"); pf = e ? atol(e) : -1; }   /* test aid (2026-11-19, statue shadows): pairs of every light with every figure at frame N */
    if (pf >= 0 && platform_frame_number() == pf) for (j = 0; j < lk_lt_nf; j++) { { int yy, xx, npx = 0, ymin = 999, ymax = -1; for (yy = 0; yy < 224; yy++) for (xx = 0; xx < LK_OSW; xx++) if ((lk_o_spr[yy][xx] & 0x200) && (lk_lt_spre[yy][xx] == lk_lt_f[j].tag || lk_lt_spre2[yy][xx] == lk_lt_f[j].tag)) { npx++; if (yy < ymin) ymin = yy; if (yy > ymax) ymax = yy; }   /* test aid: the figure's silhouette pixels (own sprite tag) and its sun share */
      printf("pairdbg: frame %%ld fig %%d tag %%d at (%%.0f, %%.0f, %%.0f) screen (%%d, %%d) sun %%.2f silhouette %%d px rows %%d..%%d\n", pf, j, lk_lt_f[j].tag, lk_lt_f[j].fx, lk_lt_f[j].fy, lk_lt_f[j].fz, lk_lt_f[j].ax, lk_lt_f[j].ay, lk_lt_f[j].sun, npx, ymin, ymax);  { const float *sdd = lk_lt_sun && lk_dn_on && lk_lt_sdf[2] > 0.0f ? lk_lt_sdf : lk_lt_sd; int hq, nh = 0; for (hq = 6; hq <= 46; hq += 8) { float tq = (float)hq / (sdd[2] > 0.05f ? sdd[2] : 0.05f); nh += lk_lt_figdir(sdd, lk_lt_f[j].fx - sdd[0] * tq, lk_lt_f[j].fy - sdd[1] * tq, lk_lt_f[j].fz); } printf("pairdbg:   fig %%d cpu figdir hits %%d of 6 ground points on its shadow line\n", j, nh); } }
      for (k = 0; k < lk_lt_nl; k++) printf("pairdbg:   light %%d pair %%d n (%%.2f, %%.2f) door %%d\n", k, lk_lt_pair[k][j], lk_lt_pn[k][j][0], lk_lt_pn[k][j][1], lk_dn_ldoor[k]); } }
  lk_lt_fmall = 0;
  for (k = 0; k < lk_lt_nl; k++) for (j = 0; j < lk_lt_nf; j++) if (lk_lt_pair[k][j]) {   /* v8 SPEED (user 2026-11-05: 'gerne noch die Fackelraeume optimieren'): the screen box a flame's figure shadow can fall into:
       the card corners and the points 62 units further away from the flame (lk_lt_shadowed fades the shadow out at 60 units behind the figure) */
    const lk_lt_light *L = &lk_lt_l[k]; const lk_lt_fig *F = &lk_lt_f[j]; float tx = lk_lt_pn[k][j][1], ty = -lk_lt_pn[k][j][0], x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f, *B; int c, e2;
    for (c = 0; c < 4; c++) { float sc = (c & 1) ? 12.0f : -12.0f, h = (c & 2) ? 58.0f : -8.0f, qx = F->fx + sc * tx, qy = F->fy + sc * ty, qz = F->fz + h, vx = qx - L->x, vy = qy - L->y, vz = qz - L->z, l = sqrtf(vx * vx + vy * vy + vz * vz), m;
      if (l < 1.0f) l = 1.0f; m = 62.0f / l;
      for (e2 = 0; e2 < 2; e2++) { float px = qx + vx * m * (float)e2 - F->fx, py = qy + vy * m * (float)e2 - F->fy, pz = qz + vz * m * (float)e2 - F->fz, sx = (float)F->ax + px - py, sy = (float)F->ay + (px + py) * 0.5f - pz;
        if (sx < x0) x0 = sx; if (sx > x1) x1 = sx; if (sy < y0) y0 = sy; if (sy > y1) y1 = sy; } }
    lk_lt_pbox[k][j][0] = (int)floorf(x0) - 14; lk_lt_pbox[k][j][1] = (int)floorf(y0) - 14; lk_lt_pbox[k][j][2] = (int)ceilf(x1) + 14; lk_lt_pbox[k][j][3] = (int)ceilf(y1) + 14;
    if (lk_lt_nfb >= 512) { lk_lt_fmall = 1; continue; }   /* (too many pairs: every pixel tests every figure, as before) */
    B = lk_lt_fb[lk_lt_nfb]; lk_lt_fbj[lk_lt_nfb++] = j;
    B[0] = B[6] = x0 - 14.0f; B[2] = B[8] = x1 + 14.0f; B[1] = B[7] = y0 - 14.0f; B[3] = B[9] = y1 + 14.0f; B[4] = B[5] = B[10] = B[11] = 0.0f; }
  lk_lt_fmkbuild();
}
static uint16_t lk_lt_fmk[224][LK_OSW]; static int lk_lt_fmky0 = 224, lk_lt_fmky1 = -1;   /* v8 SPEED: per frame a screen mask of the figures whose shadow can reach a pixel (rows fmky0..fmky1 in use) */
static int lk_lt_infb(int x, int y) { int xi = x + lk_wide_e; if (lk_lt_fmall) { lk_lt_fmask = 0xFFFF; return 1; } lk_lt_fmask = (y >= 0 && y < 224 && xi >= 0 && xi < LK_OSW) ? lk_lt_fmk[y][xi] : 0; return lk_lt_fmask != 0; }
static void lk_lt_fmkbuild(void) {   /* rasterise every figure's swept card (B: x0 y0 x1 y1, 1 / ex, 1 / ey, bbox, ex ey in 10 / 11) */
  int j, y;
  for (y = lk_lt_fmky0; y <= lk_lt_fmky1; y++) memset(lk_lt_fmk[y], 0, sizeof lk_lt_fmk[y]);
  lk_lt_fmky0 = 224; lk_lt_fmky1 = -1;
  for (j = 0; j < lk_lt_nfb; j++) { const float *B = lk_lt_fb[j]; int ya = (int)floorf(B[7]), yb = (int)ceilf(B[9]); uint16_t bit = (uint16_t)(1u << lk_lt_fbj[j]);
    if (ya < 0) ya = 0; if (yb > 223) yb = 223;
    for (y = ya; y <= yb; y++) { float s0 = 0.0f, s1 = 1.0f, a, b2, xa, xb; int x, xi0, xi1;
      if (B[5] != 0.0f) { a = ((float)y - B[3]) * B[5]; b2 = ((float)y - B[1]) * B[5]; if (a > b2) { float t = a; a = b2; b2 = t; } if (a > s0) s0 = a; if (b2 < s1) s1 = b2; } else if ((float)y < B[1] || (float)y > B[3]) continue;
      if (s0 > s1) continue;
      xa = B[0] + (B[10] < 0.0f ? s1 : s0) * B[10]; xb = B[2] + (B[10] < 0.0f ? s0 : s1) * B[10];
      xi0 = (int)floorf(xa) + lk_wide_e; xi1 = (int)ceilf(xb) + lk_wide_e; if (xi0 < 0) xi0 = 0; if (xi1 > LK_OSW - 1) xi1 = LK_OSW - 1;
      for (x = xi0; x <= xi1; x++) lk_lt_fmk[y][x] |= bit;
      if (y < lk_lt_fmky0) lk_lt_fmky0 = y; if (y > lk_lt_fmky1) lk_lt_fmky1 = y; } } }
static int lk_lt_figat(int x, int y) {   /* figure whose box holds screen pixel (x, y) (x = 0..319 + margins), -1 none */
  int j; for (j = 0; j < lk_lt_nf; j++) { int dx = x - lk_lt_f[j].ax, dy = lk_lt_f[j].ay - y; if (dx >= -16 && dx <= 16 && dy >= -6 && dy <= 56) return j; } return -1;
}
/* CPU light removal 2026-11-12 (HANDOFF -177): the CPU pixel light (lk_lt_pix, lk_lt_voidglow, lk_lt_shadowed, lk_lt_figface) is gone; the GPU lights every pixel (tools/patch_gpulight.py) */
static int lk_lt_figdir(const float *sd, float px, float py, float pz) {   /* v5: the way scenery pixel -> a far light in direction sd crosses a figure (a card through its foot point, facing the light); v8: any direction (sun, key light, shaft) */
  int j; float hx = sd[0], hy = sd[1], hl = sqrtf(hx * hx + hy * hy), nx, ny, tx, ty, den;
  if (hl < 1e-3f) return 0;
  nx = hx / hl; ny = hy / hl; den = nx * sd[0] + ny * sd[1]; tx = ny; ty = -nx; if (tx - ty < 0.0f) { tx = -tx; ty = -ty; }
  for (j = 0; j < lk_lt_nf; j++) {
    const lk_lt_fig *F = &lk_lt_f[j]; float t, qx, qy, qz, dx, hh; int mx, my;
    if (lk_lt_key && !(lk_lt_fmask & (1 << j))) continue;   /* v8 SPEED: only the figures whose shadow region holds this pixel (lk_lt_infb) */
    if (fabsf(F->fx - px) > 110.0f || fabsf(F->fy - py) > 110.0f || pz > F->fz + 56.0f) continue;
    t = (nx * (F->fx - px) + ny * (F->fy - py)) / den; if (t <= 0.5f) continue;
    qx = px + t * sd[0]; qy = py + t * sd[1]; qz = pz + t * sd[2];
    dx = 1.4142f * (tx * (qx - F->fx) + ty * (qy - F->fy)); hh = qz - F->fz;
    if (dx < -16.0f || dx > 16.0f || hh < -6.0f || hh > 56.0f) continue;
    mx = F->ax + (int)lrintf(dx) + lk_wide_e; my = F->ay - (int)lrintf(hh);
    if (mx >= 0 && mx < LK_OSW && my >= 0 && my < 224 && (lk_o_spr[my][mx] & 0x200) && (lk_lt_spre[my][mx] == F->tag || lk_lt_spre2[my][mx] == F->tag)) return 1;
    if (mx >= 0 && mx < LK_OSW && my < 0 && my >= -LK_LT_TOPN && lk_lt_sprt[my + LK_LT_TOPN][mx] == F->tag) return 1;   /* LK_LTTOPSIL v1: the part above the screen */   /* LK_LTHIDE v1 */   /* v7: own pixels only */
  }
  return 0;
}
static int lk_lt_figsun(float px, float py, float pz) { return lk_lt_figdir(lk_lt_sun && lk_dn_on && lk_lt_sdf[2] > 0.0f ? lk_lt_sdf : lk_lt_sd, px, py, pz); }   /* LK_DAYNIGHT v5: blended direction during a step */
static int lk_lt_linebegin(void) { if (!lk_lt_get()) return 0; if (lk_lt_frame != platform_frame_number()) lk_lt_step(); return lk_lt_on; }
static float lk_lt_amb = -1.0f;   /* indoor base light (unlit share of the original brightness): 0.85 (user 2026-11-05: castle too dark, picked 85 %% of 55 / 70 / 85; was 0.55); test aid LANDSTALKER_LT_AMB=0.70 */
static int lk_lt_bm, lk_lt_bz;   /* v8: beam glow + surface height of the current pixel (set by the key light branch) */

''' % VER
def plant_table():   # LK_LTPLANT v1 (2026-11-20, user: 'alle Kiefern und Buesche ihr 3D-Modell'): data/plants.json (remake/recipes/plants/plants.py) -> one triangle list per
    import math
    # model + the instances {room, model, x * 4, y * 4, z} sorted by room; the runtime (lk_lt_objbuild) draws every instance with its model instead of the lathe shapes
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "plants.json")
    if not os.path.isfile(path):
        print("patch_lights: no data/plants.json (plant models off)")
        return "static const float *const lk_lt_pmt[] = { 0 }; static const int lk_lt_pmn[] = { 0 }; static const float lk_lt_pmr[] = { 0.0f };\nstatic const int16_t lk_lt_plant[][5] = { {-1, 0, 0, 0, 0} };\n#define LK_LT_PBIG -1\n#define LK_LT_PBUSH -1\nstatic const float lk_lt_pph[] = { 1.0f }; static const float lk_lt_pprof[][8] = { { 0 } };\n"
    d = json.load(open(path)); names = sorted(d["models"]); out = []; rad = []; ntri = []; hh = []; prof = []
    for i, n in enumerate(names):
        t = mesh_tris(os.path.join(os.path.dirname(path), d["models"][n])); ntri.append(len(t) // 18)
        rad.append(max(math.hypot(t[k], t[k + 1]) for k in range(0, len(t), 6)))
        zs = [t[k + 2] for k in range(0, len(t), 6)]; H = max(zs); hh.append(H); pr = []   # LK_LTPLANT v2: radius per eighth of the height (3rd quartile of the vertex radii there: the spiky tier tips count less)
        for b in range(8):
            rr = sorted(math.hypot(t[k], t[k + 1]) for k in range(0, len(t), 6) if H * b / 8 - 0.5 <= t[k + 2] <= H * (b + 1) / 8 + 0.5)
            pr.append(rr[(3 * len(rr)) // 4] if rr else 0.0)
        prof.append(pr)
        out.append("static const float lk_lt_pmt%d[] = { %s };\n" % (i, ", ".join("%.3ff" % v for v in t)))
    rows = []
    for room in sorted(d["rooms"], key=int):
        for m, x, y, z in d["rooms"][room]: rows.append("{%d, %d, %d, %d, %d}" % (int(room), names.index(m), int(round(4 * x)), int(round(4 * y)), int(z)))
    print("patch_lights: plant models %s (%s triangles), %d instances in %d rooms" % (names, ntri, len(rows), len(d["rooms"])))
    return ("".join(out) + "static const float *const lk_lt_pmt[] = { %s };\n" % ", ".join("lk_lt_pmt%d" % i for i in range(len(names))) +
            "static const int lk_lt_pmn[] = { %s };\n" % ", ".join(str(v) for v in ntri) + "static const float lk_lt_pmr[] = { %s };   /* footprint radius per model */\n" % ", ".join("%.2ff" % v for v in rad) +
            "static const int16_t lk_lt_plant[][5] = { %s };\n" % ", ".join(rows + ["{-1, 0, 0, 0, 0}"]) +
            "#define LK_LT_PBIG %d   /* the big round tree's model (owns its 4 x 4 collision block) */\n" % (names.index("bigtree") if "bigtree" in names else -1) +
            "#define LK_LT_PBUSH %d   /* the bush model (LK_LTBUSHLEGS v1: a bush shades a figure only up to its shadow line) */\n" % (names.index("bush") if "bush" in names else -1) +
            "static const float lk_lt_pph[] = { %s };   /* model height */\n" % ", ".join("%.2ff" % v for v in hh) +
            "static const float lk_lt_pprof[][8] = { %s };   /* radius per eighth of the height (LK_LTPLANT v2, lk_lt_plantvis) */\n" % ", ".join("{ %s }" % ", ".join("%.2ff" % v for v in p) for p in prof))
MODULE = MODULE.replace("/*LK_LT_CORR*/", corr_table() + cat_table() + plant_table())
open(os.path.join(root, "ext/Genesis-Plus-GX/core/lk_lightdata.c"), "w").write(LIGHTDATA)   # LK_LTDATAFILE v1 (zigbuild.py / CMakeLists compile it)
cm = os.path.join(root, "CMakeLists.txt")
if os.path.isfile(cm):
    t = open(cm).read()
    if "lk_lightdata.c" not in t:
        assert t.count("${GPGX_DIR}/vdp_render.c") == 1, "genrecomp CMakeLists layout changed"
        open(cm, "w").write(t.replace("${GPGX_DIR}/vdp_render.c", "${GPGX_DIR}/vdp_render.c\n    ${GPGX_DIR}/lk_lightdata.c", 1))

a = "static void lk_own_row(PIXEL_OUT_T *row, int w, int line) {\n"
rep(a, MODULE + a)
# v7: entity of every sprite pixel (figure shadows take only their own pixels); marked /*LK_LT_ENT*/
rep("static uint8 lk_ss_nig[224][LK_OSW]; static int lk_ss_cur;", "static uint8 lk_lt_spre[224][LK_OSW]; static int lk_lt_ecur; /*LK_LT_ENT*/\nstatic uint8 lk_ss_nig[224][LK_OSW]; static int lk_ss_cur;")
assert s.count("lk_ss_nig[Y][X] = (uint8)lk_ss_cur;") == 3
s = s.replace("lk_ss_nig[Y][X] = (uint8)lk_ss_cur;", "lk_ss_nig[Y][X] = (uint8)lk_ss_cur; lk_lt_spre[Y][X] = (uint8)lk_lt_ecur; /*LK_LT_ENT*/")
rep("    lk_ss_cur = offs[k] == 0;   /* LK_SUBPIX v3: Nigel's pieces (also the sprint pose canvas) */\n", "    lk_ss_cur = offs[k] == 0;   /* LK_SUBPIX v3: Nigel's pieces (also the sprint pose canvas) */\n    lk_lt_ecur = (offs[k] >> 7) + 1; /*LK_LT_ENT*/\n")
rep("    lk_ss_cur = 0;\n    if (draw && lk_o_exon)", "    lk_ss_cur = 0; lk_lt_ecur = 0; /*LK_LT_ENT*/\n    if (draw && lk_o_exon)")
# LK_LTHIDE v1 (2026-11-11, user rec_20261111_2006 room 54: 'als wuerde Nigel Licht werfen statt Schatten' = left of the soldier / Arthur it got LIGHTER while Nigel
# passed on their right): a figure's shadow is cut from its OWN sprite pixels (lk_lt_spre); where another figure is drawn in front of it, those pixels belonged to the
# front figure, so the hidden figure's shadow got a hole in the shape of the front figure.  lk_lt_spre2 keeps the tag of the first figure HIDDEN under a sprite
# pixel (sprite layer: first drawn wins); the shadow tests accept either tag.  Light only (Lighting Off untouched); LANDSTALKER_LT_HIDE=0 = old (no second layer).
rep("static uint8 lk_lt_spre[224][LK_OSW]; static int lk_lt_ecur; /*LK_LT_ENT*/\n",
    "static uint8 lk_lt_spre[224][LK_OSW]; static int lk_lt_ecur; /*LK_LT_ENT*/\nstatic uint8 lk_lt_spre2[224][LK_OSW]; static int lk_lt_hide = -1;   /* LK_LTHIDE v1: tag of a figure hidden under the sprite pixel, 0 none */\n"
    "#define LK_LT_TOPN 64\nstatic uint8 lk_lt_sprt[LK_LT_TOPN][LK_OSW];   /* LK_LTTOPSIL v1: figure tag of the sprite pixels ABOVE the screen (rows -64..-1, not drawn): a figure cut by the top edge keeps its whole shadow */\n")
a = "Y >= 224 || (lk_o_spr[Y][X] & 0x200)) continue;"
assert s.count(a) == 3, s.count(a)
s = s.replace(a, "Y >= 224) continue; if (lk_o_spr[Y][X] & 0x200) { if (lk_lt_hide && lk_lt_ecur && lk_lt_spre[Y][X] != (uint8)lk_lt_ecur && !lk_lt_spre2[Y][X]) lk_lt_spre2[Y][X] = (uint8)lk_lt_ecur; continue; }   /* LK_LTHIDE v1 */")
# LK_LTTOPSIL v1 (user 2026-11-22, rec_20261122_1257 Mercator: 'der Figurenschatten wird abgeschnitten, weil oben die Figur nicht mehr ganz im Bild ist'): the shadow of a
# figure is cut from its own sprite pixels on the screen; the rows above the screen were dropped, so a figure at the top edge lost the far end of its shadow (head / body =
# the part that falls furthest, best seen with the afternoon sun towards the lower right).  Pixels of rows -64..-1 now keep their figure tag in lk_lt_sprt (not drawn).
a = "|| Y < 0 || Y >= 224) continue; if (lk_o_spr[Y][X] & 0x200) {"
assert s.count(a) == 3, s.count(a)
s = s.replace(a, "|| Y < -LK_LT_TOPN || Y >= 224) continue; if (Y < 0) { if (lk_lt_ecur && !lk_lt_sprt[Y + LK_LT_TOPN][X]) lk_lt_sprt[Y + LK_LT_TOPN][X] = (uint8)lk_lt_ecur; continue; }   /* LK_LTTOPSIL v1 */ if (lk_o_spr[Y][X] & 0x200) {")
rep("  if (draw) { memset(lk_o_spr, 0, sizeof lk_o_spr);",
    "  if (draw) { memset(lk_o_spr, 0, sizeof lk_o_spr); if (lk_lt_hide < 0) { const char *e = getenv(\"LANDSTALKER_LT_HIDE\"); lk_lt_hide = e ? atoi(e) != 0 : 1; } if (lk_lt_hide) memset(lk_lt_spre2, 0, sizeof lk_lt_spre2); memset(lk_lt_sprt, 0, sizeof lk_lt_sprt);   /* LK_LTHIDE v1, LK_LTTOPSIL v1 */")
rep("int lk_sfx_ln = lk_sfx_linebegin(line);   /* LK_SWORDFX v1 */\n",
    "int lk_sfx_ln = lk_sfx_linebegin(line);   /* LK_SWORDFX v1 */\n    int lk_lt_ln = lk_lt_linebegin();   /* %s */\n" % VER)
rep("      if (lk_sfx_ln && !black && src != 4) col = lk_sfx_pix(line, i, src == 1 ? sp : 0, col);   /* LK_SWORDFX v1 */\n",
    "      /* LK_LIGHTS: the map pixel is lit on the GPU (CPU light removed 2026-11-12) */\n" +
    "      { static long pf = -2; static int pl; if (pf == -2) { const char *e = getenv(\"LANDSTALKER_DN_PIXDBG\"); pf = -1; if (e) sscanf(e, \"%ld:%d\", &pf, &pl); } if (pf >= 0 && platform_frame_number() == pf && line == pl) { int U_ = ubase + x - lk_sm_sxn, V_ = vbase - lk_sm_syn; printf(\"dnpix: i %d x %d U %d V %d src %d pick %d col %06X black %d margin %d win %d ln %d pi %d\\n\", i, x, U_, V_, src, pick, col & 0xFFFFFF, black, margin, lk_dn_win, lk_lt_ln, (U_ >= 0 && V_ >= 0 && U_ < 2432 && V_ < 1216) ? lk_dn_pi[V_][U_] : -1); } }   /* test aid (2026-11-18): LANDSTALKER_DN_PIXDBG=FRAME:LINE prints the door light inputs of every pixel of that line */\n" +
    "      if (lk_lt_ln && lk_dn_win && !black && (src == 2 || src == 3 || (src == 0 && lk_dn_inopen(ubase + x - lk_sm_sxn, vbase - lk_sm_syn)))) col = lk_dn_winpix(src == 2 ? &afi : src == 3 ? &bfi : 0, pick, col, ubase + x - lk_sm_sxn, vbase - lk_sm_syn);   /* LK_DAYNIGHT v3 lit windows */\n" +
    "      if (lk_sfx_ln && !black && src != 4) col = lk_sfx_pix(line, i, src == 1 ? sp : 0, col);   /* LK_SWORDFX v1 */\n")
# LK_SHPLAT v1 (tools/patch_shadow.py, user 2026-11-27 room 430): the jump-aid ground shadow may lie on a platform drawn as a SPRITE: export, per pixel of the own renderer's
# line, the entity (slot + 1, = lk_lt_spre) of the sprite pixel that is SHOWN there (0 = none / a tile in front); patch_shadow's lk_sh_ontop compares it with the platform under Nigel
rep("static uint8 lk_lt_spre[224][LK_OSW]; static int lk_lt_ecur; /*LK_LT_ENT*/\n", "static uint8 lk_lt_spre[224][LK_OSW]; static int lk_lt_ecur; /*LK_LT_ENT*/\nuint8 lk_o_shent[0x400];   /* LK_SHPLAT v1 */\n")
assert s.count("      lk_o_shok[i] = (") == 1
s = s.replace("      lk_o_shok[i] = (", "      lk_o_shent[i] = (!black && src == 1 && sl >= 0 && sl < 224 && si >= 0 && si < LK_OSW) ? lk_lt_spre[sl][si] : 0;   /* LK_SHPLAT v1 */\n      lk_o_shok[i] = (", 1)
open(p, "w").write(s)
print("vdp_render.c patched:", VER)

# ---- src/input.c: SUN TEST AID (user 2026-11-04): hold pad L5 (or R5; SDL paddle 3 / 4, the lower back buttons) + right stick: left / right turns the sun, up / down raises it
pi = os.path.join(root, "src/input.c")
t = open(pi).read()
if "lk_lt_sun_nudge" not in t:
    a = "        if (d[LK_BCOORD] && !prev[LK_BCOORD]) platform_display_toggle_coords();\n"
    assert t.count(a) == 1, "input.c: coordinate line changed"
    t = t.replace(a, a + "        { extern void lk_lt_sun_nudge(float daz, float del);   /* SUN TEST AID (tools/patch_lights.py) */\n"
        "          if (lk_pad_code_down(pads, LKP(SDL_CONTROLLER_BUTTON_PADDLE3)) || lk_pad_code_down(pads, LKP(SDL_CONTROLLER_BUTTON_PADDLE4))) {\n"
        "            int ax = lk_pad_axis(pads, SDL_CONTROLLER_AXIS_RIGHTX), ay = lk_pad_axis(pads, SDL_CONTROLLER_AXIS_RIGHTY);\n"
        "            float fx = (ax > 8000 || ax < -8000) ? (float)ax / 32767.0f : 0.0f, fy = (ay > 8000 || ay < -8000) ? (float)ay / 32767.0f : 0.0f;\n"
        "            lk_lt_sun_nudge(2.0f * fx, -1.0f * fy); } }\n", 1)
    open(pi, "w").write(t)
    print("input.c patched: sun test aid (L5 / R5 + right stick)")
if "lk_dn_fasttoggle" not in t:   # LK_DAYNIGHT v1 (user 2026-11-06: 'eine Taste, die das Ganze im Zeitraffer abspielt'): L5 + R5 pressed together toggle the time-lapse (a day in 60 s)
    a = "            lk_lt_sun_nudge(2.0f * fx, -1.0f * fy); } }\n"
    assert t.count(a) == 1, "input.c: sun test aid line changed"
    t = t.replace(a, a + "        { extern void lk_dn_fasttoggle(void); static int both0; int both = lk_pad_code_down(pads, LKP(SDL_CONTROLLER_BUTTON_PADDLE3)) && lk_pad_code_down(pads, LKP(SDL_CONTROLLER_BUTTON_PADDLE4));   /* TIME-LAPSE (tools/patch_lights.py LK_DAYNIGHT v1) */\n"
        "          if (both && !both0) lk_dn_fasttoggle(); both0 = both; }\n", 1)
    open(pi, "w").write(t)
    print("input.c patched: time-lapse (L5 + R5)")


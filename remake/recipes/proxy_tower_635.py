"""LIGHT PROXY: Mercator city wall, the slim ROUND TOWER at the moat, rooms 635 / 633 / 634 (same map; HANDOFF NEXT -338, user 2026-12-02:
'Mach die 3D-Form eigenstaendig bitte').  An invisible shape for the lighting only (never drawn).
Why: the height map holds the tower as a BOX of three blocked cells of height 13 (x 23..25, y 17 = x 368..416, y 272..288) in front of the wall
(row 16, blocked 13 = top 208); the box corner (416, 288) cast a dark TRIANGLE onto the grass bank east of the tower (rec_20261201_2043 frame 15654,
Nigel at cell (29, 17)).  The drawing shows a slim full round tower that stands half in the wall.
MEASURED 2026-12-02 on the drawn picture (remake/tools/rom_picture.py, projection U = x - y + 1184, V = (x + y) / 2 - z, bank z 16):
  wall: foot line left and right of the tower on the face y 272 (U 1270: V 297..304, U 1400: V 362, i.e. y 270..273 with the brick teeth);
  tower: drawn U 1280..1328 (48 px = 2 r sqrt 2 -> r 17), foot ellipse bottom V 326..327 and the flanks (U 1282 V 317, 1286 V 322, 1288 V 323)
         fit r 16 centred ON the wall face, (392, 272), better than r 17 (flank errors <= 1.7 px against 2.0); so the tower front reaches y 288 =
         exactly the collision edge, its back half is inside the wall (the box's corners left and right are grass in the drawing);
  windows: two arched openings (black interior) facing the moat, mapped onto the r 16 surface pixel by pixel: angle 60..85 deg (0 = east,
         90 = south) = 7 units wide, z 45..57 and 109..121 (copies 64 apart), the arch about 3.5 high (apex 60.5 / 124.5); 4 deep (one light sub
         column, as the door niches of 638);
  top: the tower and the wall run out of the picture (black above, cut in 8 px tile steps: tower front column cut at V 104 = z 239): flat at 240;
         the wall stays at its height map top 208 (the drawn merlons reach about 224).
The model holds the tower AND the wall piece behind it (cells 23..25 x 16) so the clean-up of the mesh op (whole rectangle = model + ground) keeps the
wall closed.  The remake builds its own symmetric tower later (remake/MODELS.md, 'remake vs light variant').
Run: python3 remake/tools/build_asset.py proxy_tower_635
Output: landstalker/data/proxies/tower_635.obj (GAME coordinates; our own geometry, committed), previews in ~/.landstalker_remake/assets/proxy_tower_635/ (local)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib")); import proxy, blx

G = 16                    # bank height
CX, CY, R = 392.0, 272.0, 16.0   # tower centre on the wall face y 272, radius
TOP, WTOP = 240, 208      # tower top (cut by the picture), wall top (height map 13)
WX0, WX1, WY0 = 368, 416, 256   # the wall piece behind the tower (cells 23..25 x 16)
TH = math.radians(75.0)   # window direction
HW, D = 3.5, 4.0          # window half width (along the surface), niche depth
WINDOWS = [(45.0, 58.5), (109.0, 122.5)]   # sill z, arch apex z
RISE = 2.5                # arch height above the straight jambs
N = 64                    # segments of the full circle

nx, ny = math.cos(TH), math.sin(TH); tx, ty = -ny, nx   # window normal and tangent (game x / y)
def P(d, t, z):   # point at depth d along the window normal and t along its tangent, height z
    return (CX + d * nx + t * tx, CY + d * ny + t * ty, z)

def piece(name, verts, faces):
    """a convex closed piece: faces are vertex index polygons; fan triangles, each turned OUTWARD (away from the piece centre)"""
    c = [sum(v[i] for v in verts) / len(verts) for i in range(3)]; tris = []
    for f in faces:
        for k in range(1, len(f) - 1):
            a, b, e = verts[f[0]], verts[f[k]], verts[f[k + 1]]
            u = [b[i] - a[i] for i in range(3)]; w = [e[i] - a[i] for i in range(3)]
            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            if sum(q * q for q in n) < 1e-10: continue
            m = [(a[i] + b[i] + e[i]) / 3 - c[i] for i in range(3)]
            tris.append((f[0], f[k], f[k + 1]) if sum(n[i] * m[i] for i in range(3)) > 0 else (f[0], f[k + 1], f[k]))
    return {"name": name, "verts": [tuple(round(q, 3) for q in v) for v in verts], "faces": tris}

def prism(name, poly, z0, z1):
    n = len(poly); v = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    return piece(name, v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))])

def hexa(name, v):   # 8 corners: bottom quad 0..3, top quad 4..7 (same order)
    return piece(name, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 1, 2, 3), (4, 5, 6, 7)])

def circ(a):
    return (CX + R * math.cos(a), CY + R * math.sin(a))

def clip(poly, keep):   # convex polygon clipped by the half plane keep(p) >= 0 (keep is linear)
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]; fp, fq = keep(p), keep(q)
        if fp >= 0: out.append(p)
        if (fp >= 0) != (fq >= 0): s = fp / (fp - fq); out.append((p[0] + s * (q[0] - p[0]), p[1] + s * (q[1] - p[1])))
    return [(round(x, 3), round(y, 3)) for x, y in out]

dep = lambda p: (p[0] - CX) * nx + (p[1] - CY) * ny      # depth along the window normal
tan = lambda p: (p[0] - CX) * tx + (p[1] - CY) * ty      # position along the window tangent
front = [circ(math.pi * i / (N // 2)) for i in range(N // 2 + 1)]          # half disc in front of the wall face (angles 0..180), chord on y 272
back = [circ(math.pi + math.pi * i / (N // 2)) for i in range(N // 2 + 1)]  # the half inside the wall (only above the wall top)
cap = lambda poly: clip(poly, lambda p: dep(p) - (R - D))                   # the part beyond the niche back plane
inner = clip(front, lambda p: (R - D) - dep(p))

parts = [prism("t_core", inner, G, TOP), prism("t_back", back, WTOP, TOP)]
seg = cap(front); zs = [G] + [z for w in WINDOWS for z in w] + [TOP]
for k in range(0, len(zs) - 1, 2):   # the full cap between the windows
    parts.append(prism("t_cap%d" % k, seg, zs[k], zs[k + 1]))
for j, (zb, za) in enumerate(WINDOWS):   # beside each opening: the cap left and right of it, sill to apex
    parts.append(prism("w%d_l" % j, clip(seg, lambda p: -HW - tan(p)), zb, za))
    parts.append(prism("w%d_r" % j, clip(seg, lambda p: tan(p) - HW), zb, za))
    zr = za - RISE; arch = lambda t: zr + RISE * math.sqrt(max(1 - (t / HW) ** 2, 0.0))   # flat elliptic arch over the opening
    ts = [-HW, -2.5, -1.2, 1.2, 2.5, HW]
    for i in range(len(ts) - 1):   # the lintel above the arch, in slices (inner = niche back plane, outer = tower surface)
        t0, t1 = ts[i], ts[i + 1]; o0, o1 = math.sqrt(R * R - t0 * t0), math.sqrt(R * R - t1 * t1)
        parts.append(hexa("w%d_a%d" % (j, i), [P(R - D, t0, arch(t0)), P(o0, t0, arch(t0)), P(o1, t1, arch(t1)), P(R - D, t1, arch(t1)),
                                               P(R - D, t0, za), P(o0, t0, za), P(o1, t1, za), P(R - D, t1, za)]))
parts.append(prism("wall", [(WX0, WY0), (WX1, WY0), (WX1, CY), (WX0, CY)], G, WTOP))   # the wall piece behind the tower

proxy.build("tower_635", parts, "Mercator city wall round tower at the moat, rooms 635 / 633 / 634", {"wall": (200, 195, 170)},
            target=(392, 272, 120), ground_z=G, px_per_unit=1.6, size=(500, 700))
import bpy   # clay previews (MODELING_LESSONS 1): game direction, turned, from above
sc = bpy.context.scene; out = os.environ.get("R_OUT", "/tmp/proxy_tower_635"); sc.camera.data.ortho_scale = 300
sc.render.resolution_x, sc.render.resolution_y = 600, 700
for tag, yaw, el in (("game", 0, 30), ("turn_m40", -40, 20), ("turn_p40", 40, 20), ("turn_p80", 80, 15), ("low", 0, 5), ("top", 0, 89)):
    blx.orbit(sc.camera, (392, -272, 130), yaw, el_deg=el, dist=1500); sc.render.filepath = os.path.join(out, "close_%s.png" % tag); bpy.ops.render.render(write_still=True)

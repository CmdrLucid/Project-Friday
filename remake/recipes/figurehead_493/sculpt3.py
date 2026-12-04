# sculpt3.py (Blender, headless) - the ship figurehead of rooms 493..497, built NEW (v5, 2026-12-04, user: 'nö, einfach nö. Schau dir das Magnific-Bild nochmal
# genau an und bau ganz neu' + a turnaround of 8 views; the upright piece over the head is her OTHER WING raised steeply (seen edge-on), there is NO stone post).
# References: (1) the user's Magnific picture = an exact 20 x enlargement of the drawing (aligned by its stone pixels: U = 974.75 + X / 20, V = 660.25 + Y / 20;
# compare.py renders the model in the same view beside it); (2) the turnaround: an angel woman, upper body upright and a little forward, one knee forward and
# one leg back under the dress, the dress falling in deep folds to a wavy hem at the back, both hands round a spear before the chest (the near upper arm in a
# puffed sleeve), short curly hair with a curly knot at the back, two equal feathered wings (scale-like coverts on top, long feathers below).
# Every part is placed by points measured on picture (1) (picture point + depth across the figure); no clamping to the drawn outline afterwards.
# She faces +y (the sea); her right = +x = the camera side (near arm, near = big wing); x = X0 is her middle plane.  env FIG_OUT = OBJ (one 'g' per part).
import bpy, math, os
from mathutils import Vector as Vc, Quaternion as Qt
bpy.ops.wm.read_factory_settings(use_empty=True)
X0 = 646.0
RAY = Vc((1.0, 1.0, 1.0)); UP = Vc((0.0, 0.0, 1.0))
def pic(U, V, side=0.0):   # the world point at picture (U, V) whose x is X0 + side
    x = X0 + side; y = x - U + 1184.0; return Vc((x, y, (x + y) / 2.0 - V))
def onplane(U, V, P0, n):   # the world point at picture (U, V) on the plane through P0 with normal n
    b = pic(U, V); t = n.dot(P0 - b) / n.dot(RAY); return b + RAY * t
def ref(X, Y): return (974.75 + X / 20.0, 660.25 + Y / 20.0)   # Magnific picture pixel -> picture point
OUT = []

def mb_object(name, res):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    ob = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(ob); return mb, ob
def el(mb, p, r, typ="BALL", size=None, neg=False, st=2.0, rot=None):   # r = SURFACE radius of a lone element (0.575 of Blender's radius at stiffness 2)
    e = mb.elements.new(); e.type = typ; e.co = p; e.radius = r / 0.575; e.stiffness = st; e.use_negative = neg
    if size: e.size_x, e.size_y, e.size_z = size
    if rot is not None: e.rotation = rot
    return e
def caps(mb, a, b, r, neg=False, st=2.0):
    d = b - a; return el(mb, (a + b) / 2, r, "CAPSULE", (d.length / 2, 0, 0), neg, st, d.normalized().to_track_quat('X', 'Z'))
def chain(mb, pts, st=2.0):   # [(point, r), ...] a tapered limb of dense balls
    for (a, ra), (b, rb) in zip(pts, pts[1:]):
        n = max(2, int((b - a).length / (0.3 * min(ra, rb))))
        for i in range(n): t = i / n; el(mb, a.lerp(b, t), ra + (rb - ra) * t, st=st)
    el(mb, pts[-1][0], pts[-1][1], st=st)
def mesh_of(ob):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob); return me
def add_mesh(name, V, F, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for p in me.polygons: p.use_smooth = smooth
    OUT.append((name, me))

# ---------------- spear (the hands hold it) ----------------
TIP = pic(*ref(60, 425), side=-1.0); BUTT = pic(*ref(545, 800), side=3.0)   # tip forward-up; the butt beside her near hip (it shows behind the near arm)
AX = (TIP - BUTT).normalized(); SPL = (TIP - BUTT).length
def shaft_at_U(U):
    ua = BUTT.x - BUTT.y + 1184; ub = TIP.x - TIP.y + 1184; return BUTT.lerp(TIP, (U - ua) / (ub - ua))
def spear():
    sx = AX.cross(UP).normalized(); sy = AX.cross(sx).normalized(); L = SPL
    prof = [(0.0, 0.0), (0.15, 0.6), (0.7, 0.75), (1.0, 0.6), (L - 9.5, 0.62), (L - 7.0, 0.78), (L - 6.8, 1.0), (L - 6.3, 1.08), (L - 5.8, 1.0), (L - 5.6, 0.8),
            (L - 5.2, 0.92), (L - 4.9, 0.92), (L - 4.7, 0.8), (L - 4.3, 1.25), (L - 3.0, 1.6), (L - 1.6, 1.25), (L - 0.6, 0.55), (L, 0.0)]   # drawn 2 .. 3 px thick
    NS = 32; V = []; F = []
    for z, r in prof:
        fl = 0.6 if z > L - 4.4 else 1.0   # the leaf head is flat
        for k in range(NS):
            a = 2 * math.pi * k / NS; V.append(tuple(BUTT + AX * z + sx * (r * math.cos(a)) + sy * (r * fl * math.sin(a))))
    for i in range(len(prof) - 1):
        for k in range(NS): a0 = i * NS + k; a1 = i * NS + (k + 1) % NS; F.append((a0, a1, a1 + NS, a0 + NS))
    add_mesh("spear", V, F)

# ---------------- body ----------------
C = pic(994.6, 690.6)   # rib cage centre
def body():
    mb, ob = mb_object("body", 0.12)
    lean = Qt(Vc((1, 0, 0)), math.radians(-14))
    el(mb, C, 1.0, "ELLIPSOID", (3.4, 2.7, 4.2), rot=lean)                          # rib cage
    for s in (+1, -1): el(mb, C + Vc((1.45 * s, 2.25, 0.6)), 1.3)                     # bust
    el(mb, C + Vc((0, -2.0, -2.4)), 1.0, "ELLIPSOID", (3.3, 2.5, 3.4))               # back
    W_ = C + Vc((0, -1.0, -6.6)); el(mb, W_, 1.0, "ELLIPSOID", (3.0, 2.4, 2.4))     # waist
    el(mb, C + Vc((0, -1.8, -9.6)), 1.0, "ELLIPSOID", (3.7, 3.1, 3.0))             # hips (inside the dress top)
    for k in range(16):   # the high belt under the bust
        a = 2 * math.pi * k / 16; el(mb, C + Vc((3.15 * math.cos(a), 0.2 + 2.55 * math.sin(a), -1.6)), 0.42, st=2.5)
    N0 = C + Vc((0, 0.5, 3.6)); N1 = N0 + Vc((0, 1.3, 4.0)); caps(mb, N0, N1, 1.55)   # neck
    for k in range(14):   # rolled neckline of the dress
        a = 2 * math.pi * k / 14; el(mb, N0 + Vc((1.9 * math.cos(a), 1.5 * math.sin(a), -0.5)), 0.42, st=2.5)
    for s in (+1, -1):
        SH = C + Vc((3.6 * s, -0.3, 3.0)); el(mb, SH, 1.9)
        caps(mb, C + Vc((0, 0, 3.3)), SH, 1.25)
        if s > 0: EL = pic(*ref(445, 790), side=4.6); FI = pic(*ref(300, 745), side=1.8)   # near arm: measured elbow + lower fist
        else: EL = C + Vc((-4.3, 0.8, -8.6)); FI = shaft_at_U(988.6) + Vc((0, 0, -1.2))   # far arm: its fist above, on the shaft
        chain(mb, [(SH, 2.0), (SH.lerp(EL, 0.5), 1.85), (EL, 1.7)])                      # upper arm
        for k in range(6):   # puffed sleeve: a ring of soft folds round the upper arm
            a = 2 * math.pi * k / 6; d = (EL - SH).normalized(); e1 = d.cross(UP).normalized(); e2 = d.cross(e1)
            el(mb, SH.lerp(EL, 0.3) + (e1 * math.cos(a) + e2 * math.sin(a)) * 1.3, 1.45, st=2.0)
        WR = FI + (EL - FI).normalized() * 1.9
        chain(mb, [(EL, 1.55), (EL.lerp(WR, 0.5), 1.3), (WR, 1.0)])                       # forearm
        d = (FI - WR).normalized(); sd = d.cross(UP).normalized()
        el(mb, FI, 1.0, "ELLIPSOID", (1.4, 1.4, 1.55), rot=d.to_track_quat('X', 'Z'))    # fist
        for k in range(4): el(mb, FI + d * 1.0 + UP * (0.85 - 0.55 * k) + sd * 0.35, 0.5, st=2.7)   # knuckles
        caps(mb, FI + UP * 1.0 - d * 0.3, FI + UP * 1.3 + d * 0.8, 0.42, st=2.7)          # thumb over the shaft
    OUT.append(("body", mesh_of(ob)))

# ---------------- head: classical face, short curly hair, curly knot ----------------
def head():
    mb, ob = mb_object("head", 0.08)
    hc = pic(991.2, 681.0)   # measured head: U 986.4 .. 997.8 (with the knot), V 676.4 .. 687.2
    F = Vc((0.28, 1, -0.12)).normalized(); Up = Vc((0, 0.12, 1)).normalized(); Up = (Up - F * Up.dot(F)).normalized(); S = F.cross(Up).normalized(); q = F.to_track_quat('Y', 'Z')
    P = lambda f, u, s=0.0: hc + F * f + Up * u + S * s
    el(mb, P(-0.2, 0.3), 1.0, "ELLIPSOID", (2.9, 3.25, 3.2), rot=q)        # cranium
    el(mb, P(1.75, -1.15), 1.0, "ELLIPSOID", (2.45, 2.3, 2.95), rot=q)       # face mass
    el(mb, P(2.0, 0.85), 1.8)                                              # forehead
    el(mb, P(1.55, -3.1), 1.0, "ELLIPSOID", (1.65, 1.5, 1.15), rot=q)       # jaw
    el(mb, P(2.75, -3.6), 0.85)                                            # chin
    caps(mb, P(3.25, 0.15), P(3.9, -1.1), 0.47, st=2.4); el(mb, P(3.9, -1.2), 0.5, st=2.4)   # straight classical nose
    caps(mb, P(2.95, 0.55, -1.6), P(2.95, 0.55, 1.6), 0.4, st=2.4)         # brow
    for s in (-1, 1):
        el(mb, P(3.0, -0.05, 1.15 * s), 0.38, neg=True, st=1.8); el(mb, P(2.75, -0.12, 1.15 * s), 0.42, st=2.6)   # eye socket + eyeball
        el(mb, P(2.2, -1.4, 1.5 * s), 0.62)                                # cheek
    caps(mb, P(3.25, -2.1, -0.45), P(3.25, -2.1, 0.45), 0.27, st=2.8); caps(mb, P(3.1, -2.5, -0.38), P(3.1, -2.5, 0.38), 0.26, st=2.8)   # lips (small)
    el(mb, P(-0.95, 0.8), 1.0, "ELLIPSOID", (3.0, 3.05, 3.15), rot=q)      # hair volume
    # curls: small balls spread over the hair surface (golden-angle spiral), not on the face
    hcx = P(-0.85, 0.75); n = 420
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; r = math.sqrt(1 - z * z); a = i * 2.39996
        d = (S * (r * math.cos(a)) + F * (r * math.sin(a)) + Up * z)
        f_ = d.dot(F); u_ = d.dot(Up)
        if f_ > -0.2 and u_ < 0.5: continue           # the face stays free (hairline over the forehead)
        if u_ < -0.55 and f_ > -0.6: continue          # the neck too
        el(mb, hcx + d * 3.15, 0.4 + 0.08 * math.sin(i * 1.7), st=2.6)
    for (u_, v_, r_) in ((995.9, 679.0, 1.05), (996.2, 681.5, 1.1), (996.1, 684.0, 1.0)): el(mb, pic(u_, v_, -0.6), r_, st=2.2)   # hair at the nape (drawn U 996; U 997 .. 999 is a gap in the drawing)
    K = P(-3.3, 1.5); el(mb, K, 1.0, "ELLIPSOID", (1.5, 1.4, 1.35), rot=q)   # the curly knot
    for i in range(40):
        z = 1 - 2 * (i + 0.5) / 40; r = math.sqrt(1 - z * z); a = i * 2.39996
        d = S * (r * math.cos(a)) + F * (r * math.sin(a)) + Up * z
        if d.dot(F) > 0.6: continue
        el(mb, K + d * 1.45, 0.45, st=2.5)
    OUT.append(("head", mesh_of(ob)))

# ---------------- dress: measured loft with folds and a wavy hem ----------------
DRESS = [   # per picture column (edges ~1 px inside the drawn outline: the slice's lateral width pushes its edge out): U, top V, bottom V, half width across her (units). Bottom (and top from U 1006) = the DRAWN outline (mask.json: the light
    # needs the drawn shape; the Magnific picture is within 1 px except the tail, which the drawing has longer); U 994 .. 1005: the top raised round her waist
    # (hidden behind the near arm in the game view: the dress must reach the body in 3D)
    (993.6, 701.6, 703.7, 1.44), (994.0, 701.0, 705.3, 1.98), (995.0, 700.0, 708.3, 2.43), (996.0, 699.0, 710.3, 2.70), (997.0, 698.0, 712.3, 2.88),
    (998.0, 697.2, 714.3, 3.06), (999.0, 696.6, 715.3, 3.15), (1000.0, 696.0, 715.5, 3.24), (1001.0, 695.6, 716.3, 3.24), (1002.0, 695.2, 717.3, 3.24),
    (1003.0, 694.9, 717.5, 3.24), (1004.0, 694.6, 718.3, 3.24), (1005.0, 694.4, 718.4, 3.60), (1006.0, 694.6, 719.2, 3.50), (1007.0, 695.4, 719.2, 3.40),
    (1008.0, 696.6, 719.2, 3.30), (1009.0, 697.4, 719.2, 3.20), (1010.0, 698.6, 719.2, 3.10), (1011.0, 699.2, 718.6, 3.00), (1012.0, 699.8, 718.2, 2.90),
    (1013.0, 700.3, 718.2, 2.80), (1014.0, 700.9, 717.2, 2.60), (1015.0, 701.5, 716.2, 2.40), (1016.0, 701.9, 714.8, 1.87), (1017.0, 702.2, 714.2, 1.70),
    (1018.0, 702.7, 713.2, 1.53), (1019.0, 703.1, 710.0, 1.27), (1020.0, 703.7, 706.8, 0.94), (1020.8, 704.3, 704.8, 0.51)]
def dress():
    def at(U):
        for (u0, t0, b0, w0), (u1, t1, b1, w1) in zip(DRESS, DRESS[1:]):
            if u0 <= U <= u1: f = (U - u0) / (u1 - u0); return [t0 + (t1 - t0) * f, b0 + (b1 - b0) * f, w0 + (w1 - w0) * f]
        return list(DRESS[-1][1:])
    Us = [DRESS[0][0] + 0.2 * i for i in range(int((DRESS[-1][0] - DRESS[0][0]) / 0.2) + 1)]
    rows = [at(U) for U in Us]
    for _ in range(3):   # smooth the measured columns: no rings
        rows = [[sum(rows[min(len(rows) - 1, max(0, i + k))][c] for k in (-2, -1, 0, 1, 2)) / 5.0 for c in range(3)] for i in range(len(rows))]
    Cc = [pic(U, (t + b) / 2.0) for U, (t, b, w) in zip(Us, rows)]
    WAIST = C + Vc((0, -1.0, -7.0)); NS = 160; V = []; F = []; n = len(Us); Lc = sum((Cc[i + 1] - Cc[i]).length for i in range(n - 1)); acc = 0.0
    for i in range(n):
        ex = Vc((1, 0, 0)); ev = Vc((0, 0, -1))   # VERTICAL slices (x / z planes): a slice tilted along the flow sheared its bottom up to 5 px forward in the picture
        t, b, w = rows[i]; ph = (b - t) / 2.0
        h = math.sqrt(max(ph * ph - (w / 2.0) ** 2, 0.09))   # picture half height of the slice = sqrt((w / 2)^2 + h^2)
        if i: acc += (Cc[i] - Cc[i - 1]).length
        s_ = acc / Lc; A = 0.3 + 1.1 * min(1.0, s_ / 0.4)
        for j in range(NS):
            a = 2 * math.pi * j / NS; lower = max(0.0, math.sin(a))
            p0 = Cc[i] + ex * (w * math.cos(a)) + ev * (h * math.sin(a)); d = p0 - WAIST
            phi = math.atan2(-d.z, -d.y)   # FAN FOLDS: ridges along lines that radiate from the waist (side view), like cloth hanging from the belt
            ridge = math.cos(26.0 * phi + 0.36 * (p0.x - X0) + 1.2 * math.sin(2.0 * phi))   # smooth ridges and valleys (abs() gave stitched-looking creases)
            fold = (0.2 + 1.0 * min(1.0, d.length / 15.0)) * (0.75 * ridge + 0.25 * math.cos(7 * a + 3.0 * s_))
            hem = 0.7 * lower ** 4 * math.cos(13 * a + 10.0 * s_) * min(1.0, s_ / 0.25)
            V.append(tuple(Cc[i] + ex * ((w + 0.8 * fold + hem) * math.cos(a)) + ev * ((h + fold + hem) * math.sin(a))))
    for i in range(n - 1):
        for j in range(NS): a0 = i * NS + j; a1 = i * NS + (j + 1) % NS; F.append((a0, a1, a1 + NS, a0 + NS))
    c0 = len(V); V.append(tuple(Cc[0] - (Cc[1] - Cc[0]).normalized() * 0.3)); c1 = len(V); V.append(tuple(Cc[-1] + (Cc[-1] - Cc[-2]).normalized() * 0.4))
    for j in range(NS): F.append(((j + 1) % NS, j, c0)); F.append(((n - 1) * NS + j, (n - 1) * NS + (j + 1) % NS, c1))
    add_mesh("dress", V, F)

# ---------------- wings: one generator for both ----------------
WSCALE = [1.0]
def feather(V, F, root, tip, nrm, w, th=0.2, cup=0.3):
    w = w * WSCALE[0]   # a feather: tapered blade with a rounded tip, raised shaft, cupped, closed underside
    d = tip - root; L = d.length; dn = d.normalized(); sd = nrm.cross(dn).normalized(); N = 10; M = 7; b0 = len(V)
    for i in range(N + 1):
        t = i / N; wt = w * (0.45 + 0.55 * math.sin(math.pi * min(t, 0.75) / 1.5)) * math.sqrt(max(0.0, 1.0 - max(0.0, (t - 0.72) / 0.28) ** 2))
        c = root + dn * (L * t)
        for j in range(M):
            s = -1.0 + 2.0 * j / (M - 1); V.append(tuple(c + sd * (wt * s) + nrm * (th * (1 - s * s) * 0.8 - cup * w * s * s * 0.25)))
    for i in range(N + 1):
        for j in range(M): V.append(tuple(Vc(V[b0 + i * M + j]) - nrm * th))
    T = b0; B = b0 + (N + 1) * M
    for i in range(N):
        for j in range(M - 1):
            a = T + i * M + j; F.append((a, a + 1, a + M + 1, a + M)); a = B + i * M + j; F.append((a, a + M, a + M + 1, a + 1))
        for j in (0, M - 1): a = T + i * M + j; c = B + i * M + j; F.append((a, a + M, c + M, c) if j == 0 else (a, c, c + M, a + M))
def wing(name, R0, Atip, Btop, nrm, Lb=None, far=False, low=None):   # a wing in its plane: root R0, Atip = the tip point, Btop = the top of the leading edge; nrm = outer normal
    WSCALE[0] = 2.4 if far else 1.0
    A = Atip - R0; L = A.length; Ah = A.normalized(); Bv = (Btop - R0); Bv = Bv - Ah * Bv.dot(Ah); H = Bv.length; Bh = Bv.normalized()
    kb = 1.0
    if low is not None:   # the inner lower edge reaches this point (user 2026-12-04: fill the corner between back and wing): stretch the lower inner half
        d = low - R0; kb = max(1.0, -d.dot(Bh) / H / 0.62)
    def Pw(a, b, lift=0.0):
        if b < 0: b *= 1.0 + (kb - 1.0) * max(0.0, min(1.0, (0.45 - a) / 0.25))
        return R0 + Ah * (a * L) + Bh * (b * H) + nrm * lift
    V = []; F = []
    # base: a cushion over the whole outline (so no light falls through between feathers)
    outline = [(0.0, 0.0), (0.06, 0.55), (0.2, 0.9), (0.38, 1.0), (0.58, 0.92), (0.78, 0.66), (0.95, 0.32), (1.0, 0.06), (0.9, -0.12), (0.74, -0.32),
               (0.56, -0.5), (0.38, -0.62), (0.2, -0.6), (0.06, -0.38)]
    cen = Vc((0, 0, 0))
    for a, b in outline: cen += Pw(a, b)
    cen /= len(outline); ci = len(V); V.append(tuple(cen + nrm * 0.2)); V.append(tuple(cen - nrm * 0.45))
    for a, b in outline: V.append(tuple(Pw(a * 0.97, b * 0.97, 0.0)))
    m = len(outline)
    for k in range(m): F.append((ci, ci + 2 + k, ci + 2 + (k + 1) % m)); F.append((ci + 1, ci + 2 + (k + 1) % m, ci + 2 + k))
    wrist = (0.42, 0.62)
    for k in range(8):   # primaries: from the wrist to the tip and down the outer trailing edge
        t = k / 7.0; ea, eb = 1.0 - 0.4 * t, 0.06 - 0.5 * t
        feather(V, F, Pw(*wrist, 0.05 + 0.02 * k), Pw(ea, eb, 0.05 + 0.02 * k), nrm, 0.11 * H * (1.1 - 0.2 * t))
    for k in range(7):   # secondaries: along the arm, hanging down to the inner trailing edge
        t = k / 6.0; ra = 0.06 + 0.36 * t
        feather(V, F, Pw(ra, 0.35 + 0.2 * t, 0.25), Pw(ra + 0.1, -0.6 + 0.12 * t, 0.25), nrm, 0.085 * L)
    for k in range(9):   # greater coverts: a row over the middle
        t = k / 8.0; ra = 0.05 + 0.6 * t
        feather(V, F, Pw(ra, 0.55 + 0.25 * math.sin(math.pi * t), 0.5), Pw(ra + 0.07, 0.05 + 0.2 * math.sin(math.pi * t) - 0.2 * t, 0.5), nrm, 0.06 * L, cup=0.5)
    for row in range(0 if far else 2):   # lesser coverts (not on the far wing: seen edge-on their tips made a saw edge): scale-like small rounded feathers along the leading edge
        for k in range(12 - 2 * row):
            t = k / (11.0 - 2 * row); ra = 0.04 + 0.62 * t; top = 0.55 + 0.42 * math.sin(math.pi * min(1.0, t * 1.1)) - 0.18 * row
            feather(V, F, Pw(ra, top, 0.75 + 0.15 * row), Pw(ra + 0.05, top - 0.22, 0.75 + 0.15 * row), nrm, 0.045 * L, th=0.25, cup=0.6)
    add_mesh(name, V, F)
def wings():
    # the big (near) wing: measured on picture (1): root where it leaves the shoulder, tip, top of the leading edge
    # (user 2026-12-04: 'der Fluegel liegt hinten am Ruecken an, nicht vorne'): the root sits IN her back (same picture point, deeper along the view ray),
    # so the back and the near arm cover it; the plane nearly upright: its lower part hangs straight down behind her, not forward over the arm
    nN = Vc((1.0, 0.25, 0.05)).normalized(); R0 = pic(*ref(495, 505), side=-1.0)
    wing("wing", R0, onplane(*ref(845, 395), R0, nN), onplane(*ref(610, 298), R0, nN), nN, low=onplane(1003.5, 699.5, R0, nN))
    # the far wing, raised steeply behind the head, seen nearly edge-on (measured: U 985.2 .. 990.0, V 664.6 .. 677; the root behind the head)
    R1 = pic(989.0, 682.0, side=-3.0)
    tip = pic(985.2, 662.6, side=-3.0)
    A = (tip - R1).normalized(); away = -(RAY - A * RAY.dot(A)).normalized()          # its height points away from the camera (behind her)
    turn = Qt(A, math.radians(18)); Bd = turn @ away; nF = A.cross(Bd).normalized()
    if nF.x > 0: nF = -nF                                                              # its outer side faces her left (-x)
    wing("farwing", R1, tip, R1 + A * ((tip - R1).length * 0.38) + Bd * 9.0, nF, far=True)

spear(); body(); head(); dress(); wings()
out = open(os.environ["FIG_OUT"], "w"); base = 1
out.write("# ship figurehead v5 (remake/recipes/figurehead_493/sculpt3.py), game coordinates\n")
for name, me in OUT:
    me.calc_loop_triangles(); out.write("g %s\n" % name)
    for v in me.vertices: out.write("v %.4f %.4f %.4f\n" % tuple(v.co))
    for t in me.loop_triangles: out.write("f %d %d %d\n" % tuple(base + i for i in t.vertices))
    print("part", name, len(me.vertices), "verts", len(me.loop_triangles), "tris"); base += len(me.vertices)
out.close(); print("sculpt done")

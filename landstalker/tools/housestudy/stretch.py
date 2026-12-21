"""picture study: Massan house A (room 592) stretched to any size by remapping its own pixels through a simple 3D shape."""
import sys, numpy as np
from PIL import Image
sys.path.insert(0, "/home/deck/ProjectL/landstalker/tools")
import romrender
ROM = "/home/deck/Documents/NonSteamGames/landstalker/landstalker.md"
rom = open(ROM, "rb").read()
g, r, pa, pb, getpal = romrender.rom_planes(rom, 592)
tp = romrender.tile_cache(g["tiles"])
SU0, SV0, SW, SH = 900, 220, 460, 380
BLK, GRN, OLV = (0, 0, 0, 255, -1, 0), (0, 72, 36, 255, -1, 1), (72, 72, 36, 255, -1, 2)   # pixels = r g b a + source picture point (U, V) of plane A in room 592; -1, n = a fixed dark colour
def layer(pl):
    a = np.zeros((SH, SW, 6), np.int16)
    for y in range(SH):
        for x in range(SW):
            X, Y = SU0 + x, SV0 + y; t = pl.t.get((X // 8, Y // 8))
            if not t: continue
            i = tp(t[0], t[3], t[4])[Y % 8][X % 8]
            if i: a[y, x] = tuple(getpal(t[1], i)) + (255, X, Y)
    return a
SRC = layer(pa)
PINE = None
NWOFF = 2
PLAIN = False
FOOTCUT = 1.5
FOOT = None
FOOTZ = 6.
KC = 5.
ROOFKEEP = True
TK = 22
TM = 21
BACKM = 1.0
# source house A (game units): log planes, roof edge 4 beyond, eave 50, thatch top 77 (bulging hip, massan_a.roof_z)
X0, X1, Y0, Y1 = 291., 365., 435., 509.; OV = 4.; ZE, ZT = 50., 77.; HX = 41.
def R(t): s = np.clip(t, 0, HX) / HX; return ZE + (ZT - ZE) * (1 - (1 - s) ** 1.25)
K = 20.                      # corner zones kept as drawn (posts 9 / 16 from each corner)
BAND = {"S": (334., 8.), "N": (334., 8.), "E": (455., 8.), "W": (455., 8.)}
# features of house A (source game units): face, box (x0, x1, y0, y1, z0, z1)
FEAT = {"door": ("E", (355, 375, 459, 489, -3, 50)), "window": ("S", (311, 334, 495, 515, 16, 39)), "sticks": ("R", (312, 344, 456, 488, 68, 100))}
SC = (328., 472.)
STICK = (318, 340, 460, 484, 68, 94)   # roof centre of A   # plain wall bands (no window / door / post)
def build(ex, ey, dz, M=2.0, door=None, window=None):
    x0, x1, y0, y1 = X0, X1 + 16 * ex, Y0, Y1 + 16 * ey; ze = ZE + dz
    ex0, ex1, ey0, ey1 = x0 - OV, x1 + OV, y0 - OV, y1 + OV
    top = R(min(min(ex1 - ex0, ey1 - ey0) / 2, HX)); tcx, tcy = (x0 + x1) / 2, (y0 + y1) / 2
    def snap(v): return 8 * round(v / 8)
    place = []    # (face, target box, translation)
    T = (snap(tcx - SC[0]), snap(tcy - SC[1]), round(dz + top - ZT)); b = FEAT["sticks"][1]
    place.append(("R", (b[0] + T[0], b[1] + T[0], b[2] + T[1], b[3] + T[1], b[4] + T[2], b[5] + T[2]), T))
    if door is not None:   # door: y offset from the N wall plane along the E wall
        T = (16 * ex, snap(door - (466 - Y0)), 0); b = FEAT["door"][1]
        place.append(("E", (b[0] + T[0], b[1] + T[0], b[2] + T[1], b[3] + T[1], b[4], b[5]), T))
    if window is not None:
        T = (snap(window - (322 - X0)), 16 * ey, 0); b = FEAT["window"][1]
        place.append(("S", (b[0] + T[0], b[1] + T[0], b[2] + T[1], b[3] + T[1], b[4], b[5]), T))
    U0 = int(x0 - y1 + 1184) - 20; U1 = int(x1 - y0 + 1184) + 20
    V0 = int((x0 + y0) / 2 - ze - 40); V1 = int((x1 + y1) / 2) + 12
    W, H = U1 - U0, V1 - V0
    U, V = np.meshgrid(np.arange(U0, U1) + 0.5, np.arange(V0, V1) + 0.5)
    k = U - 1184
    best = np.full(U.shape, np.nan); kind = np.zeros(U.shape, np.int8)
    for s in np.arange((x1 + y1) + 30, (x0 + y0) - 120, -0.5):
        x = (s + k) / 2; y = (s - k) / 2; z = s / 2 - V
        wall = (x > x0 - M - 4) & (x < x1 + M) & (y > y0 - M - 4) & (y < y1 + M) & (z > FOOTCUT) & (z < ze)
        t = np.minimum(np.minimum(x - ex0, ex1 - x), np.minimum(y - ey0, ey1 - y))
        bk = np.minimum(x - ex0, y - ey0) < np.minimum(ex1 - x, ey1 - y)
        roof = (t > np.where(bk, BACKM, -1.0)) & (z >= ze - 2) & (z <= dz + R(t) + M)
        st = place[0][1]; st = (st[0] + 6, st[1] - 4, st[2] + 4, st[3] - 4, st[4], st[5] - 6); stick = (x > st[0]) & (x < st[1]) & (y > st[2]) & (y < st[3]) & (z > st[4]) & (z < st[5])
        if PLAIN: stick = stick & False
        hit = (wall | roof | stick) & np.isnan(best)
        kind[hit & stick & ~wall & ~roof] = 3
        best[hit] = s; kind[hit & roof] = 2; kind[hit & wall & ~roof] = 1
    s = best; x = (s + k) / 2; y = (s - k) / 2; z = s / 2 - V
    dx = np.zeros(U.shape); dy = np.zeros(U.shape); dzz = np.zeros(U.shape)
    def along(a, a0t, a1t, a0s, a1s, b0, bw):
        """source coordinate along a wall: corner zones kept, the middle repeats a plain band"""
        kk = KC if PLAIN else K
        out = np.where(a - a0t < kk, a, np.where(a1t - a < kk, a - (a1t - a1s), b0 + np.mod(a - b0, bw)))
        return out
    def zmap(zz):
        return np.where(zz < 16, zz, np.where(zz >= 32 + dz, zz - dz, 16 + np.mod(zz - 16, 16)))
    w = kind == 1
    faceE = w & ((x1 - x) < (y1 - y))
    faceS = w & ~faceE
    ys = along(y, y0, y1, Y0, Y1, *BAND["E"]); xs = along(x, x0, x1, X0, X1, *BAND["S"]); zs = zmap(z)
    if FOOT: xs = np.where(z < FOOTZ, along(x, x0, x1, X0, X1, FOOT[0], 8.), xs); ys = np.where(z < FOOTZ, along(y, y0, y1, Y0, Y1, FOOT[1], 8.), ys)
    dx[faceE] = 16 * ex; dy[faceE] = (y - ys)[faceE]; dzz[faceE] = (z - zs)[faceE]
    dx[faceS] = (x - xs)[faceS]; dy[faceS] = 16 * ey; dzz[faceS] = (z - zs)[faceS]
    # roof: per slope (inset t from its eave), along coordinate kept near the hips, periodic in the middle, folded near the top
    ro = kind == 2
    iW, iE, iN, iS = x - ex0, ex1 - x, y - ey0, ey1 - y
    t = np.minimum(np.minimum(iW, iE), np.minimum(iN, iS))
    for side in "SENW":
        m = ro & ({"S": iS, "E": iE, "N": iN, "W": iW}[side] == t)
        if side in "SN": a, a0t, a1t, a0s, a1s = x, ex0, ex1, X0 - OV, X1 + OV
        else: a, a0t, a1t, a0s, a1s = y, ey0, ey1, Y0 - OV, Y1 + OV
        cs = (a0s + a1s) / 2; hs = (a1s - a0s) / 2 - t
        dL = a - (a0t + t); dR = (a1t - t) - a
        kl = (dL <= dR) & (dL <= hs) & ROOFKEEP; kr = (dR < dL) & (dR <= hs) & ROOFKEEP
        keep = kl | kr
        tt = np.where(keep, np.where(t <= TK, t, TK - 8 + np.mod(t - TK + 8, 8)), np.where(t <= TM, t, TM - 8 + np.mod(t - TM + 8, 8)))
        as_ = np.where(kl, a0s + tt + dL, np.where(kr, a1s - tt - dR, (cs + (8 if side == "E" else -12)) + np.mod(a - (cs + (8 if side == "E" else -12)), 8)))
        # the slope's own axis: the eave line moved by the size change, plus the fold
        if side == "S": dyy = 16 * ey + 0 - (t - tt) * 0; dperp = ((y1 + OV) - t) - ((Y1 + OV) - tt); dyy = dperp
        da = a - as_
        if side == "S": DX, DY = da, ((y1 + OV) - t) - ((Y1 + OV) - tt)
        if side == "N": DX, DY = da, (ey0 + t) - ((Y0 - OV) + tt)
        if side == "E": DY, DX = da, ((x1 + OV) - t) - ((X1 + OV) - tt)
        if side == "W": DY, DX = da, (ex0 + t) - ((X0 - OV) + tt)
        dx[m] = DX[m]; dy[m] = DY[m]; dzz[m] = (z - (z - dz - R(t) + R(tt)) )[m] * 0 + (dz + R(np.minimum(t, HX)) - R(tt))[m]
    for face, bx, T in ([] if PLAIN else place):
        m = (kind > 0) & (x > bx[0]) & (x < bx[1]) & (y > bx[2]) & (y < bx[3]) & (z > bx[4]) & (z < bx[5])
        if face == "E": m &= faceE | (kind == 3)
        if face == "S": m &= faceS
        if face == "R": m &= (kind >= 2)
        dx[m] = T[0]; dy[m] = T[1]; dzz[m] = T[2]
    out = np.zeros((H, W, 6), np.int16)
    hitm = kind > 0
    build.geo = (x, y, z, kind, faceE, faceS, (U0, V0, W, H), (su, sv) if False else None)
    dbg = hitm.copy()
    su = np.rint(U - 0.5 - (dx - dy)).astype(int) - SU0
    sv = np.rint(V - 0.5 - ((dx + dy) / 2 - dzz)).astype(int) - SV0
    ok = hitm & (su >= 0) & (su < SW) & (sv >= 0) & (sv < SH)
    out[ok] = SRC[sv[ok], su[ok]]
    global PINE
    if PINE is None and (ex, ey, dz) == (0, 0, 0):
        cin = set(map(tuple, out[hitm & (out[..., 3] > 0)][:, :3].tolist()))
        src = SRC[V0 - SV0: V1 - SV0, U0 - SU0: U1 - SU0]
        cout = set(map(tuple, src[(src[..., 3] > 0) & ~hitm][:, :3].tolist()))
        PINE = np.array(sorted(c for c in cout - cin if c[1] > c[0] + 30), int).reshape(-1, 3); print("pine colours", PINE.tolist())
    if False:
        o3 = out[..., :3].astype(int); pm = np.zeros(o3.shape[:2], bool)
        for c in PINE: pm |= (o3 == c).all(-1)
        out[pm] = 0
    o3 = out[..., :3].astype(int); green = (o3[..., 1] > o3[..., 0] + 40) & (o3[..., 1] > 150) & (kind == 3)
    out[green] = 0
    import scipy.ndimage as nd
    lab, n = nd.label(out[..., 3] > 0)
    if n > 1:
        sizes = nd.sum(np.ones(lab.shape), lab, range(1, n + 1)); keep = 1 + int(np.argmax(sizes)); out[(lab != keep) & (lab > 0)] = 0
    build.miss = hitm & (out[..., 3] == 0); build.kind = kind; build.win = (U0, V0, W, H)
    build.roofmiss = int((hitm & (out[..., 3] == 0) & (kind >= 2)).sum())
    return out, (U0, V0)
def clean_source():
    # pine needles behind the roof (green pixels on the roof / stick area of the drawn house) are not part of the house
    o, (U0, V0) = build(0, 0, 0); kind = build.kind; H, W = kind.shape
    sub = SRC[V0 - SV0: V0 - SV0 + H, U0 - SU0: U0 - SU0 + W]
    c = sub[..., :3].astype(int)
    bright = np.zeros(kind.shape, bool)
    for col in ((72, 144, 0), (0, 216, 72), (108, 180, 252)): bright |= (c == col).all(-1)
    near = bright.copy()
    for _ in range(2): near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
    back = ((U0 + np.arange(W))[None, :] * 0 + (V0 + np.arange(H))[:, None]) < (X0 + Y0 + X1 + Y1) / 4 - 50
    pine = ((kind >= 1) & ((c == (0, 216, 72)).all(-1) | (c == (108, 180, 252)).all(-1))) | (kind >= 2) & back & (bright | (near & (c == (0, 72, 36)).all(-1)))
    sub[pine] = 0; print("pine px removed", int(pine.sum()))
if __name__ == "__main__":
    clean_source()
    sizes = [(0, 0, 0, 31, 31), (-2, -2, 0, 15, 15), (3, 0, 0, 31, 63), (0, 3, 0, 79, 31), (3, 2, 0, 63, 47), (0, 0, 64, 31, 31), (2, 1, 32, 47, 15)]
    pics = []
    for ex, ey, dz, dr, wi in sizes:
        o, _ = build(ex, ey, dz, door=dr, window=wi); im = Image.fromarray(o); pics.append((f"{5+ex}x{5+ey} h+{dz}", im)); im.save(f"h_{5+ex}x{5+ey}_{dz}.png")
    Wt = sum(p.width for _, p in pics) + 10 * len(pics); Ht = max(p.height for _, p in pics)
    sheet = Image.new("RGBA", (Wt, Ht), (70, 60, 45, 255)); xo = 0
    for _, p in pics: sheet.alpha_composite(p, (xo, Ht - p.height)); xo += p.width + 10
    sheet.resize((Wt * 2, Ht * 2), Image.NEAREST).save("sheet.png"); print("ok", Wt, Ht)
    o, _ = build(3, 0, 0, door=31, window=63); Image.fromarray((build.miss * 255).astype(np.uint8)).resize((o.shape[1] * 3, o.shape[0] * 3), 0).save("miss.png")

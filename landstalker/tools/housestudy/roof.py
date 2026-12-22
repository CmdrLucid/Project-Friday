"""thatch roof of ANY size from the original 8x8 tiles (room 592, house A). The drawn roof is a plain tile pattern: the outline is a flat
parallelogram (all four edges run exactly 2:1, no bulge), two tile columns = one map cell. Per column pair, from the top: rim, straw, fringe.
The ridge wood is NOT part of the roof: crossing() cuts one crossed pair of sticks, house() sets as many as wanted."""
import numpy as np
import stretch as S
T0U, T0V = S.SU0, S.SV0
HIP, TOP, BOT = 130, 39, 47        # tile column right of the hip, row of the rim at the N corner, row of the front fringe at the S corner
_orig = S.SRC.copy()               # before clean_source: the roof tiles hold no pine pixels (except the W corner, masked below)
def px(tx, ty): return _orig[ty * 8 - T0V: ty * 8 - T0V + 8, tx * 8 - T0U: tx * 8 - T0U + 16]   # a pair of tiles (16 x 8)
RIM_L, RIM_R = px(124, 41), px(134, 41)          # f6 114 / 114h f6h
UNDER_L = px(124, 42)                            # 107h 106h (straw below the W rim)
STRAW_L = (px(126, 43), px(126, 44))             # f8 f9 / 117h 116h: alternate, f8 f9 next to the fringe
STRAW_R, LOW_R = px(132, 43), px(132, 45)        # ea eb / f9h f8h (last one before the fringe)
FR_L, FR_R = px(126, 46), px(132, 46)            # 109h 108h / 108 109
FR2_L, FR2_R = px(124, 46), px(136, 45)          # 132 133 (no beam head) / 133h 113h (beam head: see _nohead)
FR2_R = px(124, 46)[:, ::-1]
COR_S = (px(128, 48), px(130, 48))
COR_W = [px(120, r) for r in (43, 44, 45)]; COR_E = [px(138, r) for r in (43, 44, 45)]
def roof(out, U0, V0, ex, ey, dz):
    """paint the roof over 'out' (picture origin U0, V0)"""
    H, W = out.shape[:2]; dr = -dz
    def put(c, r, t, keep=None):
        u, v = c * 8 - U0, r * 8 + dr - V0
        for j in range(8):
            for i in range(16):
                if 0 <= v + j < H and 0 <= u + i < W and t[j, i, 3] and (keep is None or keep(c * 8 + i, r * 8 + j)): out[v + j, u + i] = t[j, i]
    hip = HIP + 2 * (ex - ey); cw, ce = 120 - 2 * ey, 138 + 2 * ex
    for c in range(cw, ce + 2, 2):
        west = c < HIP                                       # which back edge is above this column
        top = TOP + (HIP - 2 - c) // 2 if west else TOP + (c - HIP) // 2
        if c in (cw, ce):                                    # W / E corner: drawn as they are, without the pines behind
            for i, t in enumerate((COR_W if c == cw else COR_E)[:2]):   # (the third row is wall with a post end)
                e = ey if c == cw else ex
                put(c, 43 + e + i, t, (lambda u, v: v + u / 2 >= 830.5) if c == cw else (lambda u, v: v - u / 2 >= -210))
            continue
        left = c < hip
        bot = BOT + (c - (HIP - 2)) // 2 + 2 * ey if left else BOT - (c - HIP) // 2 + 2 * ex
        for r in range(top + 1, bot):
            if left: put(c, r, STRAW_L[(bot - 1 - r) % 2])
            else: put(c, r, LOW_R if r == bot - 1 else STRAW_R)
        if left and west: put(c, top + 1, UNDER_L)
        put(c, bot, FR_L if left else FR_R)
        put(c, bot + 1, FR2_L if left else FR2_R)
        if c in (hip - 2, hip): put(c, bot + 1, COR_S[0 if left else 1], lambda u, v: abs(u - hip * 8) <= 9)   # tip + beam head, no post ends
        put(c, top, RIM_L if west else RIM_R)
def build(ex, ey, dz):
    """plain house (stretch.build) with the tile roof instead of the bulged one"""
    out, (U0, V0) = S.build(ex, ey, dz); g = list(S.build.geo); k = g[3].copy()
    out[k >= 2] = 0
    out[:, :max(0, (120 - 2 * ey) * 8 - U0)] = 0; out[:, (140 + 2 * ex) * 8 - U0:] = 0   # the drawn walls end on the tile edge
    roof(out, U0, V0, ex, ey, dz)
    n = 313 - dz - V0; out[:n] = 0                                                        # nothing above the ridge corner
    # holes next to the beam head at the front corner: dark, like the shadow under the eave
    import scipy.ndimage as nd
    out[nd.binary_fill_holes(out[..., 3] > 0) & (out[..., 3] == 0)] = S.BLK
    k[(k == 0) & (out[..., 3] > 0)] = 2; g[3] = k
    # the eave (roof tiles) also belongs to the wall below it: the beam heads of the posts sit there (wall plane + 2 like the ray hits)
    H, W = k.shape; U, V = np.meshgrid(np.arange(U0, U0 + W) + 0.5, np.arange(V0, V0 + H) + 0.5)
    X, Y = S.X1 + 16 * ex + 2, S.Y1 + 16 * ey + 2; kk = U - 1184; left = kk < X - Y
    x = np.where(left, Y + kk, X); y = np.where(left, Y, X - kk); z = (x + y) / 2 - V
    e = (k == 2) & (z > 36) & (z < 53 + dz)
    for i, a in enumerate((x, y, z)): g[i] = np.where(e, a, g[i])
    g[4] = g[4] & ~e | e & ~left; g[5] = g[5] & ~e | e & left
    S.build.geo = tuple(g)
    return out, (U0, V0)
def crossing(p0, U0, V0):
    """one crossed pair of sticks of house A = what differs from the plain roof at its top (with the straw showing between the logs)"""
    import scipy.ndimage as nd
    a = _orig[V0 - T0V: V0 - T0V + p0.shape[0], U0 - T0U: U0 - T0U + p0.shape[1]]
    V, U = np.mgrid[V0:V0 + p0.shape[0], U0:U0 + p0.shape[1]]
    c = a[..., :3].astype(int)
    m = (a[..., :4] != p0[..., :4]).any(-1) & (a[..., 3] > 0) & (U >= 1024) & (U < 1056) & (V >= 312) & (V < 328)
    straw = np.zeros(m.shape, bool)
    for q in ((216, 180, 0), (216, 216, 216), (108, 144, 144), (144, 108, 0)): straw |= (c == q).all(-1)
    core = m & ~straw
    lab, n = nd.label(core, np.ones((3, 3))); core = lab == 1 + np.argmax(nd.sum(core, lab, range(1, n + 1)))
    m = nd.binary_fill_holes(core | (m & straw & nd.binary_closing(core, np.ones((3, 3)), iterations=2)))
    y, x = np.nonzero(m)
    return [(int(U[j, i]) - 1040, int(V[j, i]) - 312, a[j, i].copy()) for j, i in zip(y, x)]
def ridge(ex, ey):
    """the ridge as (first point, last point) in picture coordinates (N corner of the house = 1040, 312): from the hip's end to the N corner"""
    n = abs(ey - ex); d = -1 if ey > ex else 1
    return [(1040 + d * 16 * i, 312 + 8 * i) for i in range(n + 1)]
def set_wood(out, U0, V0, dz, cross, places):
    """places = picture points of ridge(); drawn from the back to the front"""
    for U, V in sorted(places, key=lambda q: q[1]):
        for du, dv, c in cross:
            v, u = V + dv - dz - V0, U + du - U0
            if 0 <= v < out.shape[0] and 0 <= u < out.shape[1]: out[v, u] = c
def foot(out, U0, V0, ex, ey):
    """clean lower edge: every column ends on the 2:1 foot line, the last pixel dark (cut logs left a row of light dots)"""
    H, W = out.shape[:2]; X, Y = S.X1 + 16 * ex, S.Y1 + 16 * ey; op = out[..., 3] > 0
    bot = np.array([np.flatnonzero(op[:, i])[-1] if op[:, i].any() else -1 for i in range(W)])
    line = np.array([(Y + (i + U0 + 0.5 - 1184) / 2) if i + U0 + 0.5 - 1184 < X - Y else (X - (i + U0 + 0.5 - 1184) / 2) for i in range(W)]) - V0
    off = int(np.floor(np.median((bot - line)[bot >= 0])))
    foot.line = np.floor(line).astype(int) + off + V0      # (kit.py: the lowest picture row of every column)
    for i in np.flatnonzero(bot >= 0):
        b = int(np.floor(line[i])) + off
        for j in range(min(bot[i], b), b): out[j + 1, i] = S.GRN if j + 1 < b else S.BLK
        out[b + 1:, i] = 0; out[b, i] = S.BLK
        if out[b - 1, i, 0] > 150: out[b - 1, i] = S.OLV

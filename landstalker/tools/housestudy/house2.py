"""house study v2: plain walls / roof everywhere, then the drawn parts (post pairs, door with skull, round window, roof sticks) cut out
pixel-exactly (the pixels where the original differs from the plain rebuild) and set where they belong."""
import stretch as S, roof as RF, numpy as np, scipy.ndimage as nd, sys
from PIL import Image, ImageDraw
S.clean_source()
S.PLAIN = True; S.ROOFKEEP = False; S.FOOT = (322, 470)
p0, (IU0, IV0) = RF.build(0, 0, 0); CROSS = RF.crossing(p0, IU0, IV0); gx, gy, gz, gk, gE, gS, (_, _, IW, IH), _ = S.build.geo
src = S.SRC[IV0 - S.SV0: IV0 - S.SV0 + IH, IU0 - S.SU0: IU0 - S.SU0 + IW]
hit = gk > 0
_gu = np.arange(IU0, IU0 + IW)[None, :]; _gv = np.arange(IV0, IV0 + IH)[:, None]      # green specks of the wall in the black gap of the post pairs -> black
src = src.copy()
for _a, _v in ((975, 364), (1023, 384), (1104, 366)): src[(_gu == _a) & (_gv >= _v) & (_gv < 425) & (gk > 0)] = S.BLK
diff = hit & ((np.abs(src[..., :3].astype(int) - p0[..., :3]).sum(-1) > 0) | (src[..., 3] != p0[..., 3]))
X0, X1, Y0, Y1 = S.X0, S.X1, S.Y0, S.Y1
# parts: face, box (a0, a1, z0, z1) along the face axis (S: x, E: y)
PARTS = {"postsS_W": ("S", (296, 312, -3, 51)), "postsS_E": ("S", (344, 361, -3, 51)),
         "postsE_N": ("E", (440, 457, -3, 51)), "postsE_S": ("E", (487, 504, -3, 51)),
         "door": ("E", (459, 488, -3, 51)), "window": ("S", (312, 333, 15, 40)), "headS": ("S", (332, 343, 38, 54)), "skull": ("R", (0, 0, 0, 0))}
FM = {}
for name, (face, (a0, a1, z0, z1)) in PARTS.items():
    fm = gS if face == "S" else (gE if face == "E" else hit); a = gx if face == "S" else gy
    m = diff & fm & (a >= a0) & (a <= a1) & (gz >= z0) & (gz <= z1)
    if name == "door":    # the skull sticks out of the wall: its grey pixels hit the wall further north
        c = src[..., :3].astype(int); grey = (np.abs(c[..., 0] - c[..., 1]) < 30) & (np.abs(c[..., 1] - c[..., 2]) < 40) & (c[..., 0] > 60)
        sk = gE & (gy >= 448) & (gy <= 490) & (gz >= 22) & (gz <= 52) & grey & diff
        lab, n = nd.label(sk | m); keep = np.unique(lab[sk]); m |= np.isin(lab, keep[keep > 0]) & diff & gE & (gy >= 448) & (gz >= 22)
    if name in ("sticks", "skull"):   # cut out by colour: the non-thatch pixels connected to the part's own colours
        c = src[..., :3].astype(int); op = src[..., 3] > 0
        def isc(cols): 
            r = np.zeros(c.shape[:2], bool)
            for col in cols: r |= (c == col).all(-1)
            return r
        Ug, Vg = np.meshgrid(np.arange(IU0, IU0 + IW), np.arange(IV0, IV0 + IH))
        if name == "sticks":
            box = (Ug >= 1031) & (Ug <= 1053) & (Vg >= 311) & (Vg <= 331)
            body = op & box & ~isc(((216, 180, 0), (216, 216, 216), (144, 108, 0), (108, 144, 144), (72, 144, 0), (0, 216, 72), (108, 180, 252), (0, 72, 36)))
            seed = isc(((144, 108, 36), (216, 144, 72)))
        else:
            box = (Ug >= 1064) & (Ug <= 1096) & (Vg >= 360) & (Vg <= 394)
            body = op & box & isc(((216, 216, 216), (108, 144, 144), (72, 72, 72), (0, 0, 0)))
            seed = isc(((72, 72, 72),))
        lab, n = nd.label(body, np.ones((3, 3))); keep = np.unique(lab[seed & body]); m = np.isin(lab, keep[keep > 0])
    FM[name] = m
    print(name, int(m.sum()))
_Ug, _Vg = np.meshgrid(np.arange(IU0, IU0 + IW), np.arange(IV0, IV0 + IH))
FM['skull'] |= diff & nd.binary_dilation(FM['skull'], iterations=2) & (gk == 1) & ~((np.nan_to_num(gy) >= 459) & (np.nan_to_num(gy) <= 468)) & ~((np.nan_to_num(gy) >= 481) & (np.nan_to_num(gy) <= 488))   # its shadow next to it (not the posts)
_g = FM['skull'] & np.isin(src[..., 0], (72, 108)) & (src[..., 0] == src[..., 1] - (36 if False else 0)) | (FM['skull'] & (src[..., :3] == 72).all(-1))
_top = np.argwhere(FM['skull'] & ((src[..., :3] == 72).all(-1) | (src[..., :3] == (216, 216, 216)).all(-1)) & (gk == 1))[:, 0].min()
print("skull top row", _top + IV0)
FM['skull'] &= ~((_Vg < _top + IV0 - 2) & (gk == 2))   # eave thatch above the skull is not part of it
FM['door'] &= ~FM['skull']
# plain door (no skull) from house D (west pair, E wall x 445, ground 32, door y 366..382): pixels that differ from the plain log wall
DX_, DZ_ = 445, 32
DDROP = 0
_U, _V = np.meshgrid(np.arange(S.SU0, S.SU0 + S.SW), np.arange(S.SV0, S.SV0 + S.SH))
_y = DX_ + 1184 - _U; _z = (DX_ + _y) / 2 - _V - DZ_
DBOX = (359, 389, -10, 51)
_in = (_y >= DBOX[0]) & (_y <= DBOX[1]) & (_z >= DBOX[2]) & (_z <= DBOX[3]) & (S.SRC[..., 3] > 0)
# the same wall point on house A's plain rebuild (E face x 365): band phase in y, same height
_ya = np.where(_z < S.FOOTZ, 470 + np.mod(_y - 470, 8), 455 + np.mod(_y - 455, 8))
_pu = np.rint(365 - _ya + 1184 - IU0).astype(int); _pv = np.rint((365 + _ya) / 2 - _z - IV0 - 0.0).astype(int)
_okp = _in & (_pu >= 0) & (_pu < IW) & (_pv >= 0) & (_pv < IH)
DMASK = np.zeros(S.SRC.shape[:2], bool)
_pc = np.zeros(S.SRC.shape, np.int16); _pc[_okp] = p0[_pv[_okp], _pu[_okp]]
DMASK[_in] = True
DMASK[_okp] = (np.abs(S.SRC[..., :3].astype(int) - _pc[..., :3]).sum(-1) > 0)[_okp]
DMASK = (_U >= 1240) & (_U <= 1271) & (_z >= -10) & (_z <= 51) & (S.SRC[..., 3] > 0)   # the WHOLE door with both posts, opaque (a cut by difference let wall pixels show through in the dark opening)
_o = DMASK & (_U >= 1249) & (_U <= 1261) & (_V > 344) & (_V < 370) & (S.SRC[..., :3] == (72, 72, 36)).all(-1); S.SRC[_o] = S.BLK   # single olive dots in the opening (drawn, but they look like faults: user)
print("D door px", int(DMASK.sum()), "same as plain", int((_okp & ~DMASK).sum()))
def P(dx, dy, dz): return (dx - dy, (dx + dy) / 2 - dz)
def house(ex, ey, dz, door, window, extra_posts=True, skull=False, wood=None, only=None):
    """wood = which crossed sticks stand on the ridge: list of ridge places (0 = back corner), None = all, [] = none"""
    out, (U0, V0) = RF.build(ex, ey, dz); x, y, z, k, fE, fS, (_, _, W, H), _ = S.build.geo
    Ug, Vg = np.meshgrid(np.arange(U0, U0 + W), np.arange(V0, V0 + H))
    def zmap(zz): return np.where(zz < 16, zz, np.where(zz >= 32 + dz, zz - dz, 16 + np.mod(zz - 16, 16)))
    snap = lambda v: 8 * round(v / 8)
    yt = 446 + 16 * round(((door or 0) - 20) / 16)   # door place: whole cells (the wall and the eave are 16-unit tiles)
    put = []   # (part, face, translation along (dx, dy), stretch posts in height?)
    # corner post pairs only on walls of 5 cells and more (on small walls the pairs of both ends run into each other)
    if ex >= 0: put += [("postsS_W", 0, 16 * ey, True), ("postsS_E", 16 * ex, 16 * ey, True), ("headS", 16 * ex, 16 * ey, "head")]
    if ey >= 0: put += [("postsE_N", 16 * ex, 0, True), ("postsE_S", 16 * ex, 16 * ey, True)]
    if door is not None: put += [("door", 16 * ex, (yt - 462), "door")] + ([("skull", 16 * ex, (yt - 462), False)] if skull else [])
    if window is not None: put.append(("window", snap(window - (322 - X0)), 16 * ey, False))
    # long walls: more post pairs (the drawn pair, moved along the wall) wherever a gap between posts / door / window is wider than GAP
    GAP = 40
    for face in "SE":
        if (ex if face == "S" else ey) < 0: continue
        if face == "S":
            L0, L1 = S.X0, S.X1 + 16 * ex; occ = [(296, 312), (344 + 16 * ex, 361 + 16 * ex)] if ex >= 0 else [(291, 291), (S.X1 + 16 * ex, S.X1 + 16 * ex)]
            if window is not None: occ.append((312 + snap(window - (322 - X0)), 333 + snap(window - (322 - X0))))
        else:
            L0, L1 = S.Y0, S.Y1 + 16 * ey; occ = [(440, 457), (487 + 16 * ey, 504 + 16 * ey)] if ey >= 0 else [(435, 435), (S.Y1 + 16 * ey, S.Y1 + 16 * ey)]
            if door is not None: occ.append((yt - 7, yt + 23))
        occ.sort(); i = 0
        while i < len(occ) - 1:
            g0, g1 = occ[i][1], occ[i + 1][0]
            if g1 - g0 > GAP:
                n = int((g1 - g0) // GAP); step = (g1 - g0) / (n + 1)
                for j in range(1, n + 1):
                    c = snap(g0 + j * step - 8)        # pair = 16 units, starting at c
                    if face == "S": put.append(("postsS_W", c - 296, 16 * ey, True))
                    else: put.append(("postsE_N", 16 * ex, c - 440, True))
            i += 1
    if door is not None and not skull:
        put = [q for q in put if q[0] != "door"]
        T = (S.X1 + 16 * ex - DX_, yt - 366, -DZ_)
        pu, pv = P(T[0], T[1], 0)
        dzz = np.where(np.nan_to_num(z) >= 43 + dz, dz, 0)
        su = np.rint(Ug - pu - S.SU0).astype(int); sv = np.rint(Vg - pv + dzz - DZ_ - DDROP - S.SV0).astype(int)
        ok = (k > 0) & (((z < 40) | (z >= 43 + dz)) if dz else True) & (su >= 0) & (su < S.SW) & (sv >= 0) & (sv < S.SH)
        ok[ok] = DMASK[sv[ok], su[ok]]
        out[ok] = S.SRC[sv[ok], su[ok]]
        if dz: put += [("postsE_S", 16 * ex, yt + 19 - 497, "jamb"), ("postsE_S", 16 * ex, yt - 5 - 497, "jamb")]   # taller house: plain posts above the door frame (as on house G)
    if only is not None: put = only   # (kit.py: exactly these parts)
    for name, dx, dy, tall in put:
        face, (a0, a1, z0, z1) = PARTS[name]
        fm = fS if face == "S" else (fE if face == "E" else k > 0)
        dzz = (z - zmap(z)) if tall in (True, 'jamb', 'head') else (((z - np.where(z < 40, z, np.where(z >= 40 + dz, z - dz, 32 + np.mod(z - 32, 8)))) if tall == 'door' else np.zeros_like(z)))
        dzz = np.nan_to_num(dzz)
        pu, pv = P(dx, dy, 0)
        su = np.floor(Ug - pu - IU0 + 0.5).astype(int); sv = np.floor(Vg - pv + dzz - IV0 + 0.5).astype(int)
        ok = (np.ones_like(fm) if name in ('door', 'skull') else fm) & (su >= 0) & (su < IW) & (sv >= 0) & (sv < IH)
        if tall == 'jamb': ok &= (z >= 38) & (z < 43 + dz)
        ok[ok] = FM[name][sv[ok], su[ok]]
        out[ok] = src[sv[ok], su[ok]]
    # thin specks standing up from the back roof edge (pine needle highlights left in the drawing): drop them
    for _ in range(2):
        op = out[..., 3] > 0
        l = np.roll(op, 1, 1); r = np.roll(op, -1, 1); u = np.roll(op, 1, 0)
        speck = op & ~l & ~r & ~u & (k != 1)
        out[speck] = 0
    if door is not None and not skull and yt == 462 and ey >= 0:   # door right next to the corner posts: the 3 px of wall between them read as green dots -> black gap
        out[(Ug >= 1095 + 16 * ex) & (Ug <= 1097 + 16 * ex) & (np.nan_to_num(z) < 44 + dz) & (k == 1)] = S.BLK
    RF.foot(out, U0, V0, ex, ey)
    rp = RF.ridge(ex, ey)
    RF.set_wood(out, U0, V0, dz, CROSS, rp if wood is None else [rp[i] for i in wood if 0 <= i < len(rp)])
    return out
if __name__ == "__main__":
    items = []
    o0 = RF._orig[IV0 - S.SV0: IV0 - S.SV0 + IH, IU0 - S.SU0: IU0 - S.SU0 + IW].copy()
    items.append(("Original", Image.fromarray(o0[..., :4].astype(np.uint8))))
    for ex, ey, dz, dr, wi, lab, wood in [(0, 0, 0, 31, 31, "5 x 5, Holz 1", None), (0, 0, 0, 31, 31, "5 x 5, ohne Holz", []), (-2, -2, 0, 24, 23, "3 x 3", None),
            (0, 3, 0, 63, 31, "5 x 8, Holz 4", None), (0, 3, 0, 63, 31, "5 x 8, Holz 2 (Enden)", [0, 3]), (0, 3, 0, 63, 31, "5 x 8, ohne Holz", []),
            (3, 0, 0, 31, 63, "8 x 5, Holz 4", None), (3, 2, 0, 63, 47, "8 x 7", None), (0, 0, 32, 31, 31, "5 x 5 hoeher", None), (0, 0, 64, 31, 31, "5 x 5, 2 Stockwerke", None)]:
        items.append((lab, Image.fromarray(house(ex, ey, dz, dr, wi, wood=wood)[..., :4].astype(np.uint8))))
    def row(its):
        W = sum(i.width for _, i in its) + 16 * (len(its) + 1); H = max(i.height for _, i in its) + 20
        im = Image.new("RGBA", (W, H), (120, 92, 52, 255)); d = ImageDraw.Draw(im); x = 16
        for lab, i in its: im.alpha_composite(i, (x, H - i.height - 4)); d.text((x + 20, 4), lab, fill=(255, 255, 255, 255)); x += i.width + 16
        return im
    rows = [row(items[:4]), row(items[4:7]), row(items[7:9]), row(items[9:])]
    sh = Image.new("RGBA", (max(r.width for r in rows), sum(r.height for r in rows)), (120, 92, 52, 255)); y = 0
    for r in rows: sh.paste(r, (0, y)); y += r.height
    sh.resize((sh.width * 2, sh.height * 2), Image.NEAREST).save(sys.argv[1])

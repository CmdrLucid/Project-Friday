"""house kit for the game: cuts the approved study (house2.py) into the few pieces ownroom_compose.c lays a house of any size from, and writes them as
source POSITIONS only (room 592, plane A picture points; no game data) -> roomkit/houses.json.  tools/roomkit_cat.py reads the pixels from the player's ROM.
Walls are 'unfolded': a = columns along the wall (S wall from its left end, E wall from the front corner), r = rows above the foot line.  Development tool (numpy)."""
import json, zlib, base64, sys, os
import numpy as np
import house2 as H, stretch as S, roof as RF
from PIL import Image
EX = EY = 4; DZ = 48; R0 = int(os.environ.get("R0", 34)); RT = 56 + DZ; W = D = 9
def canvas(only, wood=()):
    o = H.house(EX, EY, DZ, None, None, wood=list(wood), only=only); return o, S.build.geo[6][:2]
base, (U0, V0) = canvas([]); line = RF.foot.line.copy()
UL, UC, UR = (120 - 2 * EY) * 8, (130 + 2 * (EX - EY)) * 8, (140 + 2 * EX) * 8
NONE = (0, 0, 0, 0, 0, 0)
def unfold(img, face):
    a0, a1 = (UL, UC) if face == "S" else (UC, UR); out = np.zeros((a1 - a0, RT, 6), np.int16)
    for a in range(a1 - a0):
        U = a0 + a; f = line[U - U0]
        for r in range(RT):
            v = f - r - V0
            if 0 <= v < img.shape[0]: out[a, r] = img[v, U - U0]
    return out
B = {f: unfold(base, f) for f in "SE"}
for f in "SE":
    b = B[f][32:-32]; e = (b[:, R0:R0 + 32, :3] != b[:, R0 + 16:R0 + 48, :3]).any(-1); print(f, "rows not periodic:", int(e.sum()))
P = {}
def strip(n, f, i): P[n] = B[f][16 * i:16 * i + 16].copy()
strip("s_left", "S", 0); strip("s_mid", "S", 4); strip("s_right", "S", W - 1); strip("e_left", "E", 0); strip("e_mid", "E", 4); strip("e_right", "E", D - 1)
def part(n, f, puts, closed=None):
    """what a part changes on the wall; columns relative to the wall's left end (anchor chosen below)"""
    im = unfold(canvas(puts)[0], f); m = (im[..., :3] != B[f][..., :3]).any(-1)
    if closed: m[closed[0]:closed[1], :] |= im[closed[0]:closed[1], :, 3] > 0
    im[~m] = NONE; c = np.flatnonzero(m.any(1)); P[n] = im[c[0]:c[-1] + 1]; P[n + "@"] = int(c[0]); print(n, "columns", c[0], c[-1])
X, Y = 16 * EX, 16 * EY
part("s_pair", "S", [("postsS_W", 0, Y, True)])            # at the left end
part("s_pair_r", "S", [("postsS_E", X, Y, True)])          # at the right end
part("s_head", "S", [("headS", X, Y, "head")])
part("s_window", "S", [("window", 32, Y, False)])          # window cell 4
part("e_pair", "E", [("postsE_N", X, 0, True)])            # at the right end
part("e_post", "E", [("postsE_S", X, Y, True)])            # at the left end (front corner)
# E door (house D): the study draws it itself; door cell 4 of 9 -> yt = 446 + 16 * (4 - 1)
YT = 446 + 48
def door_e():
    keep = H.house; o = keep(EX, EY, DZ, YT - 446 + 20, None, wood=[], only=[("postsE_S", X, YT + 19 - 497, "jamb"), ("postsE_S", X, YT - 5 - 497, "jamb")])
    im = unfold(o, "E"); m = (im[..., :3] != B["E"][..., :3]).any(-1); c = np.flatnonzero(m.any(1)); print("e_door columns", c[0], c[-1]); im = im[c[0]:c[-1] + 1]; m = m[c[0]:c[-1] + 1]
    m[:, :40] |= im[:, :40, 3] > 0; im[~m] = NONE; P["e_door"] = im; P["e_door@"] = int(c[0])
door_e()
# from house B (cells 34..38 x 29..35 = house A moved by 16, 2 cells, two cells longer): S door cell 37, E window cell 33
OFF = int(np.median([line[U - U0] - np.floor(S.Y1 + Y + (U + 0.5 - 1184) / 2) for U in range(UL, UC)]))
def fromB(face, a0, a1):
    """house B's wall around a part, unfolded (a = columns from the wall's left end)"""
    out = np.zeros((a1 - a0, 60, 6), np.int16)
    for a in range(a0, a1):
        U = (1152 if face == "S" else 1232) + a; f = int(np.floor(573 + (U + 0.5 - 1184) / 2 if face == "S" else 621 - (U + 0.5 - 1184) / 2)) + OFF
        for r in range(60): out[a - a0, r] = RF._orig[f - r - S.SV0, U - S.SU0]
    return out
def cols(im, *cs):
    r = np.zeros(im.shape[:2], bool)
    for c in cs: r |= (im[..., :3] == c).all(-1)
    return r & (im[..., 3] > 0)
LOW = 40                      # doors: rows below are one opaque piece that never stretches, above it posts + beam heads (stretch with the wall)
im = P["e_door"]; P["e_door_low"] = im[:, :LOW].copy(); P["e_door_low@"] = P["e_door@"]; im[:, :LOW] = NONE
for r in range(LOW - 1, R0 - 9, -1): im[:, r] = im[:, r + 16]      # the posts of the part that repeats (from row r0 on)
# (on a wall of the lowest height the rows from R0 come from the top part: nothing of the door may be missing there -> the low piece is drawn last)
b = fromB("S", 41, 71); low = b[:, :LOW].copy(); m = cols(low, (72, 72, 36)); m[:8] = False; m[23:] = False; m[:, 31:] = False; low[m] = S.BLK; low[:, 0] = S.BLK
P["s_door_low"] = low; P["s_door_low@"] = 41
up = np.zeros((30, RT, 6), np.int16); post = np.zeros(30, bool); post[0:6] = True; post[22:30] = True
for r in range(R0 - 8, 32 + DZ): up[post, r] = b[post, 8 + (r - 8) % 16]
up[:, 32 + DZ:46 + DZ] = b[:, 32:46]; up[~post, 32 + DZ:38 + DZ] = NONE; P["s_door"] = up; P["s_door@"] = 41
w = fromB("E", 32, 58); m = (w[..., :3] != B["E"][32:58, :60, :3]).any(-1); m[:, :12] = False; m[:, 38:] = False
import scipy.ndimage as nd
lab, n = nd.label(nd.binary_closing(np.pad(m, 3), np.ones((3, 3))), np.ones((3, 3))); k = 1 + int(np.argmax(nd.sum(np.ones(lab.shape), lab, range(1, n + 1)))); m = nd.binary_fill_holes(lab == k)[3:-3, 3:-3]
m = nd.binary_opening(np.pad(m, 2), np.ones((3, 3)))[2:-2, 2:-2]; w[~m] = NONE; c = np.flatnonzero(m.any(1)); P["e_window"] = w[c[0]:c[-1] + 1]; P["e_window@"] = 32 + int(c[0])
# the S window: closed too
w = P["s_window"][:, :60]; m = w[..., 3] > 0; lab, n = nd.label(nd.binary_closing(np.pad(m, 3), np.ones((3, 3))), np.ones((3, 3))); k = 1 + int(np.argmax(nd.sum(np.ones(lab.shape), lab, range(1, n + 1)))); m = nd.binary_fill_holes(lab == k)[3:-3, 3:-3]
full = B["S"][P["s_window@"]:P["s_window@"] + w.shape[0], :60].copy(); full[w[..., 3] > 0] = w[w[..., 3] > 0]; m = nd.binary_opening(np.pad(m, 2), np.ones((3, 3)))[2:-2, 2:-2]; full[~m] = NONE; P["s_window"] = full
# offsets: relative to the cell / the wall end the part belongs to
OFFS = {"s_pair": 0, "s_pair_r": 16 * W, "s_head": 16 * W, "s_window": 64, "e_pair": 16 * D, "e_post": 0, "e_door": 64, "e_door_low": 64, "s_door": 48, "s_door_low": 48, "e_window": 32}
def tile(t):                 # roof tiles / wood: rows from the TOP (r = picture row)
    return t.transpose(1, 0, 2)
def corner(t, col, row, keep):
    t = t.copy()
    for j in range(8):
        for i in range(16):
            if not keep(col * 8 + i, row * 8 + j): t[j, i] = NONE
    return t
T = {"rim_l": RF.RIM_L, "rim_r": RF.RIM_R, "under_l": RF.UNDER_L, "straw_l0": RF.STRAW_L[0], "straw_l1": RF.STRAW_L[1], "straw_r": RF.STRAW_R, "low_r": RF.LOW_R, "fr_l": RF.FR_L, "fr_r": RF.FR_R, "fr2_l": RF.FR2_L, "fr2_r": RF.FR2_R}
for i, (t, r) in enumerate(zip(RF.COR_W[:2], (43, 44))): T["cor_w%d" % i] = corner(t, 120, r, lambda u, v: v + u / 2 >= 830.5)
for i, (t, r) in enumerate(zip(RF.COR_E[:2], (43, 44))): T["cor_e%d" % i] = corner(t, 138, r, lambda u, v: v - u / 2 >= -210)
T["cor_s0"] = corner(RF.COR_S[0], 128, 48, lambda u, v: abs(u - 1040) <= 9); T["cor_s1"] = corner(RF.COR_S[1], 130, 48, lambda u, v: abs(u - 1040) <= 9)
cr = np.zeros((16, 40, 6), np.int16)
for du, dv, c in H.CROSS: cr[dv, du + 20] = c
T["wood"] = cr
ORDER = ["s_left", "s_mid", "s_right", "e_left", "e_mid", "e_right", "s_pair", "s_pair_r", "s_head", "s_window", "s_door", "s_door_low", "e_pair", "e_post", "e_window", "e_door", "e_door_low"] + list(T)
def pieces():
    for n in ORDER:
        im = tile(T[n]) if n in T else P[n]; yield n, im, (P[n + "@"] - OFFS[n]) if n in OFFS else (-20 if n == "wood" else 0)
if __name__ == "__main__":
    out = {"about": "House kits of the room editor (tab Houses): made by tools/housestudy/kit.py; source POSITIONS only (picture points of plane A in the room), no game data. Walls unfolded: w columns x h rows above the foot line; roof tiles / wood: rows from the top.",
           "massan": {"name": "Log house (Massan)", "room": 592, "r0": R0, "dz": DZ, "foot": OFF, "low": 0, "style": 0, "pieces": []}}
    _f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../roomkit/houses.json"); _o = json.load(open(_f)) if os.path.exists(_f) else {}; out.update({k: v for k, v in _o.items() if k not in out})   # (the other kits stay)
    for n, im, off in pieces():
        a = np.where(im[..., 3:4] > 0, im[..., 4:6], [-2, 0]).astype("<i2"); out["massan"]["pieces"].append([n, im.shape[0], im.shape[1], off, base64.b64encode(zlib.compress(a.tobytes(), 9)).decode()])
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../roomkit/houses.json"), "w"), indent=1)
    def pic(im, n): 
        p = Image.fromarray(np.where(im[..., 3:4] > 0, im[..., :4], [255, 0, 255, 255]).astype(np.uint8).transpose(1, 0, 2)); return p if n in T else p.transpose(Image.FLIP_TOP_BOTTOM)
    ps = [pic(im, n) for n, im, o in pieces()]; print([(n, o) for n, im, o in pieces()][:17])
    s = Image.new("RGB", (sum(p.width + 6 for p in ps[:17]), max(p.height for p in ps) + 30), (40, 40, 40)); x = 0
    for p in ps[:17]: s.paste(p.convert("RGB"), (x, s.height - 30 - p.height)); x += p.width + 6
    x = 0
    for p in ps[17:]: s.paste(p.convert("RGB"), (x, s.height - 20)); x += p.width + 6
    s.resize((s.width * 3, s.height * 3), 0).save(sys.argv[1]); print(s.size)

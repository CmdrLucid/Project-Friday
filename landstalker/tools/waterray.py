#!/usr/bin/env python3
"""waterray.py DUMPDIR [ROOMS] [--out DIR] [--min N] | --feet | --levels   -- what does the LIGHT take for the surface at every pixel of DRAWN WATER?  (2026-11-30, GitHub #21, user: 'grössere
Wasserflächen generell prüfen', because the shadows of invisible blocks in the water only show at some times of day.)  No sun, no game run: pure geometry.
Input: light height dumps ('height[w]:word' per cell, w = filled water):
  LANDSTALKER_LT_DUMPFILE=DIR/lt python3 tools/proxysurvey.py ROM ROOMS --run OUT
Per room: every blue pixel (every 2nd in U and V) of the room picture (phantomcheck.picture) is followed along the view direction of lk_lt_ray (cells x - y = (U - 1184) / 16,
x + y = (V + z) / 8, from the top down) to the first cell with height >= z.  Touching blue areas (8 px grid) form one water area; its level = the height most pixels hit from
above on filled water.  A pixel is wrong when it hits something >= 12 above that level:
  P  the TOP or side of a cell that is no game floor (void $4000, barrier $41xx..$43xx): an invisible block in the water (490: thin wall 56, band 48 / 96);
  C  a real game cell: the corner of a vertical box where the drawn rock / bank leans back (489: straight vertical shadow edge at U = 1200).  Needs a 3D shape, NOT a water op.
  H  (cells, not pixels) filled water >= 12 above the level of the nearest lower water (within 3 cells) whose own top lies at least 80 % outside the drawn picture:
     cannot be seen, but still throws shadows on the water.  (Rooms checked on 2026-11-30: no hit, so a clean run proves little.)
Prints the cells of each class with their pixel counts and writes OUT/ray_ROOM.png (red P, orange C, magenta outline H, the area's level in the line).
EVERY hit must be checked on the picture before any data op; nothing is written to the data.  Known false hits: waterfalls (426 478 481 568), blue walls (475 Mir's tower), real
steps (636 canal), several real levels in one river, ship rooms (493..495).  'mesh' behind a cell = a data op 'mesh' covers it, the light uses that shape there, not this box.
--feet    the DRAWN FOOT of every bank (first water / foam pixel straight below a game cell's edge) minus the light's water level in front of it, per room and level.
          About 0 (-1..+1) = right.  +7 (room 183): the lake is too LOW in the light, the bank's foot strip is taken for the bright side of the bank (slanted strip,
          no straight edge: the P / C classes and any edge search miss it).  -7 (468 474 524): too HIGH, the bank's lower part is taken for water.
          Look at BOTH signs.  Fewer than 3 measurable edges = no statement (67 of 95 rooms on 2026-11-30).
--levels  per level with at least 40 filled cells: the filled cells of that level moved to other heights; drawn water / drawn land on that water plane against now.
          The best net pixel count should agree with --feet; if not, or when broad bank strips stay at every level (636, 637), do NOT change the room.
Game cells in the same water (raft lane 183) must move with it, empty cells at the picture edge (468 524) need water ops too (view rays hit the SIDE of the last cells).
Not modelled: 3D light shapes, automatic proxies and the fine object field.  Local test aid: ROM pictures stay on the Deck."""
import sys, os, re, json
from collections import Counter, defaultdict, deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv, sys.argv = sys.argv, sys.argv[:1]
import numpy as np
import phantomcheck
sys.argv = argv
ROM = open(os.environ.get("LANDSTALKER_ROM", "/home/deck/Documents/NonSteamGames/landstalker/landstalker.md"), "rb").read()
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "light_proxies.json")
VOID = -32768


def load(fn):
    D = [l.split() for l in open(fn) if l.strip()]
    H = np.full((74, 74), VOID, int); W = np.zeros((74, 74), bool); G = np.zeros((74, 74), int)
    for y, row in enumerate(D[:74]):
        for x, c in enumerate(row[:74]):
            h, w = c.split(":"); W[y, x] = h.endswith("w"); H[y, x] = int(h.rstrip("w")); G[y, x] = int(w, 16)
    return H, W & (H > VOID), G


def is_blue(rgb, mask):
    a = rgb.astype(int)
    return (a[:, :, 2] > a[:, :, 0] + 40) & (a[:, :, 2] > a[:, :, 1]) & (mask > 0)


def areas(blue):
    """label of every pixel's 8 px block (blocks with >= 25 % blue, 4-connected), 0 = none"""
    h, w = blue.shape[0] // 8, blue.shape[1] // 8
    b = blue[:h * 8, :w * 8].reshape(h, 8, w, 8).mean(axis=(1, 3)) >= .25
    lab = np.zeros((h, w), int); n = 0
    for y0, x0 in zip(*np.nonzero(b)):
        if lab[y0, x0]: continue
        n += 1; lab[y0, x0] = n; q = deque([(y0, x0)])
        while q:
            y, x = q.popleft()
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and b[yy, xx] and not lab[yy, xx]: lab[yy, xx] = n; q.append((yy, xx))
    return lab


def rays(H, U, V):
    """first hit per pixel: z (VOID = none), cell x, cell y, hit from above?"""
    n = len(U); z0 = np.full(n, VOID); X = np.full(n, -1); Y = np.full(n, -1); top = np.zeros(n, bool); D = U - 1184; todo = np.arange(n)
    for z in range(int(H.max()), -41, -1):
        cx = (2 * V[todo] + 2 * z + D[todo]) // 32; cy = (2 * V[todo] + 2 * z - D[todo]) // 32
        ok = (cx >= 0) & (cy >= 0) & (cx < 74) & (cy < 74); h = np.full(len(todo), VOID); h[ok] = H[cy[ok], cx[ok]]
        hit = h >= z
        if hit.any():
            i = todo[hit]; z0[i] = z; X[i] = cx[hit]; Y[i] = cy[hit]; top[i] = h[hit] == z; todo = todo[~hit]
            if not len(todo): break
    return z0, X, Y, top


def solid_word(w): return w != 0x4000 and (w >> 8) not in (0x41, 0x42, 0x43)


def own_top(rgb, mask, x, y, z):
    """(share of drawn blue, share outside the picture) of a cell's top at height z"""
    b = v0 = 0; s = np.linspace(.15, .85, 5)
    for i in s:
        for j in s:
            u, v = int(16 * ((x + i) - (y + j)) + 1184), int(8 * ((x + i) + (y + j)) - z)
            if not (0 <= v < rgb.shape[0] and 0 <= u < rgb.shape[1]) or not mask[v, u]: v0 += 1; continue
            r, g, bb = map(int, rgb[v, u]); b += bb > r + 40 and bb > g
    return b / 25., v0 / 25.


def check(room, fn, ops, out, least):
    H, W, G = load(fn); rgb, mask = phantomcheck.picture(ROM, room); blue = is_blue(rgb, mask); lab = areas(blue)
    vv, uu = np.nonzero(blue[::2, ::2]); V, U = vv * 2, uu * 2
    ok = (V // 8 < lab.shape[0]) & (U // 8 < lab.shape[1]); V, U = V[ok], U[ok]; A = lab[V // 8, U // 8]; k = A > 0; V, U, A = V[k], U[k], A[k]
    if not len(U): return None
    z, X, Y, top = rays(H, U, V)
    mesh = [o["cells"] for o in ops if o["op"] == "mesh" and len(o.get("cells", [])) >= 4]
    inmesh = lambda x, y: any(m[0] <= x <= m[2] and m[1] <= y <= m[3] for m in mesh)
    P, C = Counter(), Counter(); wrong = np.zeros(len(U), int); lines = []
    for a in np.unique(A):
        s = A == a
        if s.sum() < 100: continue   # (about 400 blue pixels)
        t = s & top & (z > VOID); t[t] = W[Y[t], X[t]]
        if not t.any(): continue
        lv = Counter(z[t].tolist()); level = lv.most_common(1)[0][0]
        bad = np.nonzero(s & (z >= level + 12))[0]
        for i in bad:
            c = (int(X[i]), int(Y[i])); sol = solid_word(G[c[1], c[0]]); (C if sol else P)[c] += 1; wrong[i] = 2 if sol else 1
        if len(bad): lines.append("level %d of %s, wrong %d of %d" % (level, dict(lv.most_common(4)), len(bad), s.sum()))
    P = {c: n for c, n in P.items() if n >= least}; C = {c: n for c, n in C.items() if n >= least}
    hid = []
    for y, x in zip(*np.nonzero(W)):
        n = [(max(abs(i), abs(j)), int(H[y + j, x + i])) for j in range(-3, 4) for i in range(-3, 4) if 0 <= y + j < 74 and 0 <= x + i < 74 and W[y + j, x + i] and H[y + j, x + i] <= H[y, x] - 12]
        if n and own_top(rgb, mask, x, y, int(H[y, x]))[1] >= .8: hid.append((int(x), int(y)))
    if not (P or C or hid): return None
    if out:
        from PIL import Image, ImageDraw
        im = (rgb * .75).astype(np.uint8)
        for i in np.nonzero(wrong)[0]: im[V[i]:V[i] + 2, U[i]:U[i] + 2] = (255, 40, 40) if wrong[i] == 1 else (255, 170, 0)
        im = Image.fromarray(im); d = ImageDraw.Draw(im)
        for x, y in hid:
            zz = int(H[y, x]); q = lambda i, j: (16 * (x + i - y - j) + 1184, 8 * (x + i + y + j) - zz)
            d.line([q(0, 0), q(1, 0), q(1, 1), q(0, 1), q(0, 0)], fill=(255, 0, 255))
        bb = Image.fromarray(((mask > 0) * 255).astype(np.uint8)).getbbox(); im.crop(bb).save(os.path.join(out, "ray_%d.png" % room))
    f = lambda K: " ".join("(%d,%d)%d%s:%d%s" % (x, y, H[y, x], "w" if W[y, x] else "", n, "mesh" if inmesh(x, y) else "") for (x, y), n in sorted(K.items(), key=lambda t: -t[1])[:40])
    return dict(room=room, P=P, C=C, H=hid, lines=lines, text="  P %s\n  C %s\n  H %s" % (f(P) or "-", f(C) or "-", " ".join("(%d,%d)%d" % (x, y, H[y, x]) for x, y in hid[:40]) or "-"),
                cfree=sum(n for c, n in C.items() if not inmesh(*c)))


def drawn_water(rgb, mask):
    """blue pixels + foam (near white with blue around it)"""
    blue = is_blue(rgb, mask); white = rgb.astype(int).min(2) > 190
    k = np.cumsum(np.cumsum(np.pad(blue.astype(np.int32), ((4, 3), (4, 3))), 0), 1)
    near = (k[7:, 7:] - k[:-7, 7:] - k[7:, :-7] + k[:-7, :-7])[:blue.shape[0], :blue.shape[1]]
    return blue | (white & (near >= 12))


def feet(H, W, G, rgb, mask):
    """[(x, y, side, bank height, light's water level, drawn foot)]: median of 5 columns per cell edge, at least 3 of them usable"""
    wat = drawn_water(rgb, mask); out = []
    for y in range(1, 73):
        for x in range(1, 73):
            h = int(H[y, x])
            if not solid_word(G[y, x]) or h <= 0: continue
            for ax, (nx, ny) in (("x", (x + 1, y)), ("y", (x, y + 1))):
                if not W[ny, nx] or H[ny, nx] >= h: continue
                L = int(H[ny, nx]); r = []
                for t in (.1, .3, .5, .7, .9):
                    px, py = (x + 1, y + t) if ax == "x" else (x + t, y + 1); u = int(16 * (px - py) + 1184); v = int(round(8 * (px + py) - h))
                    if not (0 <= u < mask.shape[1] and 4 <= v < mask.shape[0] - (h - L) - 20) or wat[v - 3, u] or not mask[v - 3, u]: continue
                    c = wat[v - 2:v + (h - L) + 14, u]; m = mask[v - 2:v + (h - L) + 14, u] > 0; q = np.nonzero(c)[0]
                    if len(q) and m[:q[0] + 1].all(): r.append(h + 2 - int(q[0]))
                if len(r) >= 3: out.append((x, y, ax, h, L, float(np.median(r))))
    return out


def print_feet(room, fn):
    H, W, G = load(fn); rgb, mask = phantomcheck.picture(ROM, room); g = defaultdict(list)
    for q in feet(H, W, G, rgb, mask): g[q[4]].append(q[5] - q[4])
    g = {L: l for L, l in g.items() if len(l) >= 3}
    if not g: print("room %d: fewer than 3 measurable edges = no statement" % room)
    for L, l in sorted(g.items()):
        m = float(np.median(l)); print("room %d water %d: %d edges, drawn foot minus level: median %+.0f, middle half %+.0f..%+.0f%s" % (
            room, L, len(l), m, np.percentile(l, 25), np.percentile(l, 75), "   <-- CHECK" if abs(m) > 3 else ""))


def print_levels(room, fn):
    H, W, G = load(fn); rgb, mask = phantomcheck.picture(ROM, room); V, U = np.nonzero(mask > 0); B = drawn_water(rgb, mask)[V, U]
    for L0, n in sorted(Counter(H[W].tolist()).items()):
        if n < 40: continue
        lake = W & (H == L0); r = {}
        for L in (L0 - 12, L0 - 8, L0 - 4, L0, L0 + 4, L0 + 8, L0 + 12):
            h = H.copy(); h[lake] = L; z, X, Y, top = rays(h, U, V); w = top & (z == L); w[w] = lake[Y[w], X[w]]; r[L] = (int((B & w).sum()), int((~B & w).sum()))
        best = max(r, key=lambda k: r[k][0] - r[k][1]); net = lambda k: r[k][0] - r[k][1]
        print("room %d level %d (%d cells): best %d (net %+d) | water / land against now: %s" % (
            room, L0, n, best, net(best) - net(L0), "  ".join("%d: %+d/%+d" % (L, a - r[L0][0], b - r[L0][1]) for L, (a, b) in r.items())))


def main():
    a = sys.argv[1:]; out = None; least = 12
    mode = next((m for m in ("--feet", "--levels") if m in a), None)
    if mode: a.remove(mode)
    if "--out" in a: i = a.index("--out"); out = a[i + 1]; del a[i:i + 2]; os.makedirs(out, exist_ok=True)
    if "--min" in a: i = a.index("--min"); least = int(a[i + 1]); del a[i:i + 2]
    want = set(map(int, a[1].split(","))) if len(a) > 1 else None
    data = json.load(open(DATA))["rooms"]; res = []; n = 0
    for fn in sorted(os.listdir(a[0]), key=lambda f: int(re.findall(r"\d+", f)[-1])):
        room = int(re.findall(r"\d+", fn)[-1])
        if want and room not in want: continue
        if mode: (print_feet if mode == "--feet" else print_levels)(room, os.path.join(a[0], fn)); continue
        n += 1; r = check(room, os.path.join(a[0], fn), data.get(str(room), []), out, least)
        if r: res.append(r)
    if mode: return
    res.sort(key=lambda r: -(sum(r["P"].values()) + r["cfree"]))
    for r in res:
        print("room %d: P %d cells / %d px, C %d cells / %d px (%d without a mesh), H %d cells | %s\n%s" % (
            r["room"], len(r["P"]), sum(r["P"].values()), len(r["C"]), sum(r["C"].values()), r["cfree"], len(r["H"]), "; ".join(r["lines"]), r["text"]))
    print("%d rooms checked, %d with hits (check every one on the picture)" % (n, len(res)))


if __name__ == "__main__": main()

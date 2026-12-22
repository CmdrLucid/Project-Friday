"""THE CHURCH of Mercator 632 / Ryuma 610 / Verla 711 (one drawing in three towns): picture = per pixel what at least two towns show (flowers, neighbours and
ground differ), outline = the measured light model (data/proxies/church_632.obj, the wide -x hip of church_610.obj).  church() -> dict (U, V in room 632) -> colour."""
import os, math, sys
import town as T
from collections import Counter
P = os.path.join(T.HERE, "../../data/proxies/church_610.obj"); D610 = (16, -272, 32)          # model -> Mercator coordinates
OFF = {632: (0, 0), 610: (288, -160), 711: (560, -264)}
def mask():
    v, f = [], []
    for l in open(P):
        s = l.split()
        if s and s[0] == "v": x, y, z = (float(a) - b for a, b in zip(s[1:4], D610)); v.append((x - y + 1184, (x + y) / 2 - z))
        elif s and s[0] == "f": f.append([int(a.split("/")[0]) - 1 for a in s[1:]])
    m = set()
    for t in f:
        for i in range(1, len(t) - 1):
            a, b, c = v[t[0]], v[t[i]], v[t[i + 1]]; ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(ar) < 1e-6: continue
            for U in range(math.floor(min(a[0], b[0], c[0])), math.ceil(max(a[0], b[0], c[0])) + 1):
                for V in range(math.floor(min(a[1], b[1], c[1])), math.ceil(max(a[1], b[1], c[1])) + 1):
                    p = (U + .5, V + .5); w = [((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])) / ar for q, r in ((b, c), (c, a), (a, b))]
                    if min(w) >= -1e-9: m.add((U, V))
    return m
def votes(U, V):
    c = Counter(k for k in (T.px(r, U + a, V + b) for r, (a, b) in OFF.items()) if k); return c.most_common(1)[0] if c else (None, 0)
STONE = {(144, 144, 144), (216, 216, 216), (72, 72, 36), (0, 0, 0)}; FOOT = STONE - {(216, 216, 216), (144, 144, 144)} | {(180, 108, 36), (108, 72, 0), (216, 180, 36)}
def church():
    """the model's outline + the brown plinth (6 rows below the model's foot; a column hidden by grass = the same column 16 px further on the same side);
    flowers in front of the hall wall = the wall 32 px further (window + pilaster repeat); what only ONE town shows at the back outline is hill: dropped"""
    m = mask(); o = {}; one = []; low = {}; top = {}
    for U, V in m: low[U] = max(low.get(U, 0), V); top[U] = min(top.get(U, 9999), V)
    u0 = min(low); south = lambda U: U - u0 < 144 or 176 <= U - u0 < 191 or 224 <= U - u0 < 239
    for U, V in m:
        c, n = votes(U, V)
        if U - u0 < 128 and V > low[U] - 40 and c not in STONE and (T.px(711, U + 560, V - 264) not in STONE or n < 2):          # flowers (below the eave)
            for k in range(1, 5):
                d, e = votes(U + 32 * k, V + 16 * k)
                if e > 1 and d in STONE: c, n = d, e; break
        if V <= top[U] + 1 and (n < 2 or (c[1] > c[0]) or c in ((180, 108, 36), (108, 72, 0)) or (V == top[U] and votes(U, V + 1)[1] > 1 and c == (216, 180, 36))): one.append((U, V)); continue
        if c[1] > c[0] or c[2] > 144 and c not in STONE: one.append((U, V)); c = (72, 72, 36)            # grass / flower dots at the right edge
        o[U, V] = c
    # the hall wall behind the flower bed (columns 0..63): the lowest 18 rows + the plinth from the free part, two windows further
    for U in [U for U in low if U - u0 < 64]:
        k = 128 if U - u0 < 16 else 64                                                                     # (no pilaster in the first cell: the plain last cell)
        for V in range(low[U] - 17, low[U] + 1): c, n = votes(U + k, V + k // 2); o[U, V] = c if n > 1 and c in STONE and not (13 <= U - u0 < 16 and V < low[U] - 4) else (144, 144, 144)
    # the back outline is one straight 2:1 line on both sides of the back corner
    uc = u0 + 127; vc = min(V + 0 for U, V in o)
    for k in [k for k in o if k[0] - u0 < 255 and k[1] < vc + math.floor(abs(k[0] + .5 - uc) / 2)]: del o[k]
    for k in [k for k in o if 128 <= k[0] - u0 < 246 and (k[0] - u0) % 2 == 0 and k[1] == vc + (k[0] - uc) // 2]: del o[k]      # right half: every 2nd point of the line is background (as the town houses; the towns differ there)
    col = lambda U: [votes(U, low[U] + k) for k in range(1, 7)]; good = {U: col(U) for U in low if U - u0 >= 64 and not 206 <= U - u0 < 224}; good = {U: [c for c, n in v] for U, v in good.items() if all(n > 1 and c in FOOT for c, n in v)}
    for U in low:
        if 206 <= U - u0 < 224: continue                                                                     # the open entrance: the path begins here
        q = [W for W in good if south(W) == south(U) and (W - U) % 16 == 0]
        if not q: print("no plinth for column", U - u0); continue
        W = min(q, key=lambda a: abs(a - U))
        for k, c in enumerate(good[W]):
            if c in FOOT and (U, low[U] + 1 + k) not in o: o[U, low[U] + 1 + k] = c
    return o, one
if __name__ == "__main__":
    from PIL import Image
    o, one = church(); print("church pixels", len(o), "only one town", len(one)); q = dict(o)
    for k in one: q[k] = (255, 0, 255)
    a, b = T.img(o, 8, scale=3), T.img(q, 8, scale=3); u0 = min(u for u, v in o) - 8; v0 = min(v for u, v in o) - 8; r = Image.new("RGB", (a.width // 3, a.height // 3))
    for i in range(r.width):
        for j in range(r.height): r.putpixel((i, j), T.px(711, u0 + i + 560, v0 + j - 264) or (0, 0, 0))
    r = r.resize(a.size, 0); W = Image.new("RGB", (a.width * 2 + 6, a.height * 2 + 6)); W.paste(a, (0, 0)); W.paste(b, (a.width + 6, 0)); W.paste(r, (0, a.height + 6)); W.save(sys.argv[1]); print(W.size)

"""TOWN HOUSES of ANY size (Mercator 632, Ryuma 610, Verla 711: one drawing in all three towns, checked pixel by pixel 2026-12-21) - picture study for the
room editor tab 'Houses'.  Measured: walls unfolded = 16 px cells, one storey 48 rows above the foot line, rows 24..39 repeat every 16 (the two storey house 4 of
632 is exactly that); the roof has NO overhang: slopes 48 rows high with a 16 column pattern, one straight 2:1 outline at the back, flat grey top with a rim
(cells w - 3 x d - 3, pattern 16 in both directions).  Smallest house 4 x 4.  Reads the player's ROM, writes no game data.
house(w, d, up, doors, windows, small, signs) -> dict (U, V) -> colour, relative to the back corner at the eave of a one storey house."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); import romrender
ROM = os.environ.get("ROM", "/home/deck/Documents/NonSteamGames/landstalker/landstalker.md"); rom = open(ROM, "rb").read(); _R = {}
# name -> room, cells (x0, y0, x1, y1 in world units), ground
SRC = {"right": (610, 640, 384, 752, 464, 48), "hill": (610, 288, 336, 384, 464, 112), "fr": (610, 688, 624, 768, 720, 16), "left": (610, 320, 784, 400, 864, 32),
       "m2": (632, 704, 384, 800, 464, 16), "m6": (632, 720, 736, 864, 816, 16), "m8": (632, 720, 832, 816, 928, 16), "b": (711, 672, 416, 768, 528, 80), "c": (711, 352, 528, 464, 608, 80),
       "d": (711, 688, 656, 768, 736, 80), "e": (711, 352, 656, 464, 736, 48)}
def room(n):
    if n not in _R: g, r, pa, pb, pal = romrender.rom_planes(rom, n); _R[n] = (pa, pb, pal, romrender.tile_cache(g["tiles"]))
    return _R[n]
def px(n, U, V):
    pa, pb, pal, tp = room(n)
    for p in (pa, pb):
        t = p.t.get((U // 8, V // 8)); i = tp(t[0], t[3], t[4])[V % 8][U % 8] if t else 0
        if i: return tuple(pal(t[1], i))
    return None
def foot(X, Y, face, U): k = U + .5 - 1184; return math.floor(Y + k / 2 if face == "S" else X - k / 2)
def wcol(src, face, a, q):       # colour of wall column a (S: from the left end, E: from the front corner), row q above the foot line
    n, x0, y0, x1, y1, z = SRC[src]; U = (x0 if face == "S" else x1) - y1 + 1184 + a; return px(n, U, foot(x1, y1, face, U) - z - q)
W0, EAVE, TOPQ = 1, 48, 96       # first wall row (row 0 = ground), wall height, slope end
MID = {"S": ("right", 32), "E": ("fr", 32)}; END = {"S": ("right", 0), "E": ("fr", 80)}     # plain cells; S left end / E right end (outline)
def plain(face, n, a, q):        # q = row of a ONE storey wall
    s, c = MID[face]; e, ec = END[face]
    if face == "S" and a < 16: return wcol(e, face, ec + a, q)
    if face == "E" and a >= 16 * n - 16: return wcol(e, face, ec + a - 16 * n + 16, q)
    return wcol(s, face, c + a % 16, q)
def row(q, up): return q if q < 24 else 24 + (q - 24) % 16 if q < 40 + 16 * up else q - 16 * up      # stretched wall row -> one storey row
def part(src, face, cell, lo=-3, hi=19, q1=EAVE, core=(0, 16), qs=(W0, 48)):
    """what a window / door / sign changes on the plain wall, columns relative to its cell"""
    n = (SRC[src][3] - SRC[src][1] if face == "S" else SRC[src][4] - SRC[src][2]) // 16; o = {}
    for a in range(lo, hi):
        x = 16 * cell + a
        if not 0 <= x < 16 * n: continue
        for q in range(*qs):
            c = wcol(src, face, x, q)
            if c != plain(face, n, x, q): o[a, q] = c
    return o
PARTS = {}
def get(kind, face):
    if (kind, face) not in PARTS:
        s, c, kw = {("window", "S"): ("right", 1, {}), ("window", "E"): ("fr", 1, {}), ("door", "S"): ("right", 4, {}), ("door", "E"): ("m8", 1, {}), ("small", "S"): ("m8", 4, {}),
                    ("potion", "E"): ("m6", 0, {"hi": 16}), ("weapons", "E"): ("left", 0, {"hi": 16}), ("inn", "E"): ("hill", 2, {"lo": 0})}[kind, face]
        PARTS[kind, face] = part(s, face, c, **kw)
    return PARTS[kind, face]
def roofpx(w, d, U, V):          # U, V from the back corner of the footprint at the eave height; None = outside
    k = U + .5; back = math.floor((abs(k) + .5) / 2)                # the straight outline: back corner of the grey top and both back hips (the row above it shows the house only in every 2nd column: compared over 10 houses)
    if V < back: return None
    front = lambda U_: 8 * (w + d) - math.floor(abs(U_ + .5 - 16 * (w - d)) / 2) - 1       # eave line over the walls
    S = U < 16 * (w - d); a = U + 16 * d if S else U - 16 * (w - d); t = front(U) - V        # rows above the eave
    if t < 48:                   # a slope: 16 column pattern, the outer cells with their own edge pixels
        if S: sn, off, wd = "right", 0, 112
        else: sn, off, wd = "hill", 0, 128
        n, x0, y0, x1, y1, z = SRC[sn]; full = 16 * (w if S else d); e = a if S else full - 1 - a
        if e < 64 or e < t + 10: b = e
        else: b = 64 + (e % 16)
        c = b if S else wd - 1 - b; return ("E" if not S else "S", sn, c, 48 + t)
    p = (k / 2 + V + .5) - 0; q = (-k / 2 + V + .5) - 0; P, Q = 16 * (w - 3), 16 * (d - 3)   # along the two sides of the grey top
    def m(v, N, M):              # target length N, source length M: ends stay at the ends, whole cells in between
        c = int(v // 16) * 16
        if v < 8: return 0
        if v > N - 8: return M - N
        return (16 if M > 32 else 0) - c + (0 if M > 32 else 0)
    dp, dq = m(p, P, 48), m(q, Q, 80); return ("T", "hill", U + dp - dq, V + (dp + dq) // 2)
def house(w, d, up=0, doors=(), windows=(), small=(), signs=()):
    o = {}; X, Y = 16 * w, 16 * d
    for f, n in (("S", w), ("E", d)):
        for a in range(16 * n):
            U = a - 16 * d if f == "S" else a + 16 * (w - d); ft = 8 * (w + d) - math.floor(abs(U + .5 - 16 * (w - d)) / 2) - 1
            for q in range(W0, 48 + 16 * up): o[U, ft + 48 - q] = plain(f, n, a, row(q, up))
    def put(kind, f, c, fl=0):
        for (a, q), col in get(kind, f).items():
            U = 16 * c + a + (-16 * d if f == "S" else 16 * (w - d))
            if (U < 16 * (w - d)) != (f == "S"): continue
            if fl and q <= 3: continue
            o[U, 8 * (w + d) - math.floor(abs(U + .5 - 16 * (w - d)) / 2) - 1 + 48 - q - 48 * fl] = col
    for f, c, *fl in windows: put("window", f, c, *fl)
    for f, c, *fl in small: put("small", f, c, *fl)
    for f, c in doors: put("door", f, c)
    for k, f, c in signs: put(k, f, c)
    for U in range(-16 * d, 16 * w):
        for V in range(math.floor((abs(U + .5) + .5) / 2), 8 * (w + d) - math.floor(abs(U + .5 - 16 * (w - d)) / 2)):
            r = roofpx(w, d, U, V)
            if r is None: continue
            if r[0] == "T": n, x0, y0, x1, y1, z = SRC["hill"]; c = px(n, x0 - y0 + 1184 + r[2], (x0 + y0) // 2 - z - 48 + r[3])
            else: c = wcol(r[1], r[0], r[2], r[3])
            if c: o[U, V - 16 * up] = c
    return o
CHECK = {"right": (7, 5, [("S", 4)], [("S", 1), ("E", 2)], [], []), "hill": (6, 8, [("E", 1)], [("S", 2), ("S", 4), ("E", 4), ("E", 6)], [], [("inn", "E", 2)]), "fr": (5, 6, [("S", 3)], [("E", 1), ("E", 4)], [], []),
         "left": (5, 5, [("E", 1)], [("S", 0), ("S", 3), ("E", 3)], [], [("weapons", "E", 0)]), "m8": (6, 6, [("E", 1)], [("S", 1), ("E", 3)], [("S", 4)], []), "m6": (9, 5, [("E", 1)], [("S", 3), ("S", 5), ("E", 3)], [], [("potion", "E", 0)]),
         "c": (7, 5, [("E", 1)], [("S", 1), ("S", 3), ("S", 5), ("E", 3)], [], []), "b": (6, 7, [("S", 2)], [("E", 3), ("E", 5)], [], [])}
def img(o, pad=4, bg=(60, 110, 60), scale=2):
    from PIL import Image
    u0, u1 = min(u for u, v in o) - pad, max(u for u, v in o) + pad + 1; v0, v1 = min(v for u, v in o) - pad, max(v for u, v in o) + pad + 1; im = Image.new("RGB", (u1 - u0, v1 - v0), bg)
    for (u, v), c in o.items(): im.putpixel((u - u0, v - v0), c or (255, 0, 255))
    return im.resize((im.width * scale, im.height * scale), 0)
if __name__ == "__main__":
    from PIL import Image
    out = sys.argv[1]; L = []
    for n, (w, d, *r) in CHECK.items():
        o = house(w, d, 0, *r); rm, x0, y0, x1, y1, z = SRC[n]; u0, v0 = x0 - y0 + 1184, (x0 + y0) // 2 - z - 48; bad = [k for k, c in o.items() if c != px(rm, u0 + k[0], v0 + k[1])]
        print(n, "pixels", len(o), "different", len(bad), "empty", sum(c is None for c in o.values())); q = dict(o)
        for k in bad: q[k] = (255, 0, 255)
        L += [img(o), img(q)]
    W = Image.new("RGB", (1960, 2200), (40, 40, 40)); x = y = m = 0
    for i in L:
        if x + i.width > 1960: x = 0; y += m + 6; m = 0
        W.paste(i, (x, y)); x += i.width + 6; m = max(m, i.height)
    W.crop((0, 0, 1960, y + m)).save(out)

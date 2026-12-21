"""EXTRAS of the house kits -> appended to every kit in roomkit/houses.json (run after kit.py and kit_destel.py; source positions only, a 6th field = the source room).
Order (LKH_X* in tools/ownroom_compose.c): ridge (empty for Massan), hood, shutter, sign x 4, cloth, bell, skull.  Wall parts are unfolded, so they fit both walls;
rows: ground storey (rows r above the ground line, Destel's 8 rows below it are added by the composer through 'low')."""
import json, zlib, base64, os, struct, math, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); import romrender
rom = open(sys.argv[1], "rb").read(); R = {}
for n in (592, 726): g, r, pa, pb, pal = romrender.rom_planes(rom, n); R[n] = (pa, pal, romrender.tile_cache(g["tiles"]))
def px(n, U, V):
    pa, pal, tp = R[n]; t = pa.t.get((U // 8, V // 8)); i = tp(t[0], t[3], t[4])[V % 8][U % 8] if t else 0; return tuple(pal(t[1], i)) if i else None
def wall(n, cells, z0, face, c0, w, q0, h):
    x0, y0, x1, y1 = cells; X = 16 * (x1 + 1) - 3; Y = 16 * (y1 + 1) - 3; ww = 16 * (x1 - x0 + 1); UC = X - Y + 1184; o = []
    for a in range(c0, c0 + w):
        U = (UC - ww if face == "S" else UC) + a; k = U + .5 - 1184; f = math.floor(Y + k / 2 if face == "S" else X - k / 2) - 2 - z0; o.append([(U, f - q) for q in range(q0, q0 + h)])
    return o
def put(p, q0, H=48): return [[None] * q0 + c + [None] * (H - q0 - len(c)) for c in p]    # rows from the ground line
def closed(n, p, ref):   # the pixels that differ from the plain wall next to it, holes inside a column filled
    o = []
    for c, d in zip(p, ref):
        m = [px(n, *a) != px(n, *b) for a, b in zip(c, d)]; k = [i for i, v in enumerate(m) if v]; o.append([a if k and k[0] <= i <= k[-1] else None for i, a in enumerate(c)])
    return o
MB, MD, MG, MA = ((34, 29, 38, 35), 0), ((23, 22, 27, 25), 32), ((23, 14, 27, 17), 32), ((18, 27, 22, 31), 0); DB, DD, DF, DA = ((30, 36, 34, 40), 112), ((29, 53, 33, 57), 80), ((44, 24, 49, 25), 144), ((22, 31, 26, 40), 144)
def shutter(n, h, c0, ref):
    p = wall(n, *h, "S", c0, 17, 16, 23); o = []
    for a, c in enumerate(p):       # board = a slanted plate (left edge 5 columns further left at the bottom), the dark gap right of it
        o.append([v if (a >= 6 - (22 - j) * 6 // 20 - 0 or False) else None for j, v in enumerate(c)])
    return put(o, 16)
HOOD = [(46, 29), (50, 25), (56, 22), (61, 20), (70, 20.4), (75.6, 21.5), (76, 26), (74.6, 29), (74, 33), (69, 37), (63, 40.5), (60, 41.4), (57, 39), (53, 34.5), (48, 31.5)]
def hood(n, du, dv):
    o = []
    for i in range(32):
        c = []
        for j in range(24):
            x, y = 45 + i + .5, 19 + j + .5; inn = False
            for (x1, y1), (x2, y2) in zip(HOOD, HOOD[1:] + HOOD[:1]):
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: inn = not inn
            c.append((1228 + 45 + i + du, 460 + 19 + j + dv) if inn else None)
        o.append(c)
    return o
def sign(n, h, f, c0, q0): return put([[a if px(n, *a) and (j or max(px(n, *a)) < 110) else None for j, a in enumerate(c)] for c in wall(n, *h, f, c0, 16, q0, 18)], 14)   # (lowest row: only the dark shadow dots, the wall shines through beside them)
def cloth():
    p = wall(592, *MG, "E", 16, 21, 61, 32); return put([[a if px(592, *a) and (j < 28 or i < 16) else (-1, 0) if j >= 26 and i < 16 else None for j, a in enumerate(c)] for i, c in enumerate(p)], 13)
def bell():
    G = ((0, 0, 0),); p = wall(726, *DA, "S", 36, 8, 26, 9); return put([[a if px(726, *a) not in G + ((72, 72, 36),) else None for a in c] for c in p], 26)
def skull():
    p = wall(592, *MA, "E", 0, 80, 34, 20); K = {(216, 216, 216), (108, 144, 144), (72, 72, 72)}; m = {(i, j) for i, c in enumerate(p) for j, a in enumerate(c) if px(592, *a) in K and 24 <= i <= 60 and j < 14}
    best = set()
    while m:
        s = {m.pop()}; todo = list(s)
        while todo:
            i, j = todo.pop()
            for a in range(-1, 2):
                for b in range(-1, 2):
                    q = (i + a, j + b)
                    if q in m: m.discard(q); s.add(q); todo.append(q)
        if len(s) > len(best): best = s
    i0 = min(i for i, j in best); i1 = max(i for i, j in best); o = []
    for i in range(i0, i1 + 1): k = [j for a, j in best if a == i]; o.append([p[i][j] if min(k) <= j <= max(k) and px(592, *p[i][j]) in K | {(0, 0, 0)} else None for j in range(20)])
    print("skull columns", i0, i1, "rows", 34 + min(j for i, j in best), 34 + max(j for i, j in best)); return put(o, 34, 54)
def extras(kit):
    d = kit == "destel"; n = 726 if d else 592
    yield "hood", n, hood(n, 176 if d else 0, 216 if d else 0), 0
    yield "shutter", n, shutter(n, DB if d else MB, 26 if d else 10, None), -6
    yield "sign_1", 726, sign(726, DD, "E", 8, 14), -8
    yield "sign_2", 726, sign(726, DD, "E", 56, 14), -8
    yield "sign_3", 726, sign(726, DF, "S", 24, 30), -8
    yield "sign_4", 592, sign(592, MG, "E", 16, 42), -8
    yield "cloth", 592, cloth(), 0
    yield "bell", 726, bell(), 3
    yield "skull", 592, skull(), 2
f = os.path.join(HERE, "../../roomkit/houses.json"); J = json.load(open(f))
for k in J:
    if k == "about": continue
    P = J[k]["pieces"]; names = [p[0] for p in P]
    if "hood" in names: del P[names.index("hood"):]
    if len(P) == 35: P.append(["ridge", 1, 1, 0, base64.b64encode(zlib.compress(struct.pack("<2h", -2, 0), 9)).decode()])
    assert len(P) == 36, (k, len(P))
    for n, room, p, off in extras(k):
        q = [v for c in p for e in c for v in (e if e and (e[0] < 0 or px(room, *e)) else (-2, 0))]; P.append([n, len(p), len(p[0]), off, base64.b64encode(zlib.compress(struct.pack("<%dh" % len(q), *q), 9)).decode(), room])
json.dump(J, open(f, "w"), indent=1)
if len(sys.argv) > 2:
    from PIL import Image
    ims = []
    for k in ("massan", "destel"):
        for n, room, p, off in extras(k):
            im = Image.new("RGB", (len(p), len(p[0])), (255, 0, 255))
            for a, c in enumerate(p):
                for r, e in enumerate(c):
                    if e: im.putpixel((a, r if n == "hood" else len(c) - 1 - r), (0, 0, 0) if e[0] < 0 else px(room, *e) or (255, 0, 255))
            ims.append(im)
    s = Image.new("RGB", (max(sum(i.width + 3 for i in ims[:9]), sum(i.width + 3 for i in ims[9:])), 112), (40, 40, 40))
    for r in (0, 1):
        x = 0
        for i in ims[9 * r:9 * r + 9]: s.paste(i, (x, 56 * r)); x += i.width + 3
    s.resize((s.width * 7, s.height * 7), 0).save(sys.argv[2])

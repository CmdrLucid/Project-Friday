"""second house kit: DESTEL log houses (room 726) -> roomkit/houses.json "destel" (source positions only, as kit.py; pure Python).
The drawn parts lie on the cell grid: walls unfolded (column along the wall x row above the foot line, LO rows below the ground line for the log stubs),
corner posts belong to the end cells, doors / arched windows on both walls, one single post for long walls; the roof has Massan's tile pattern."""
import json, zlib, base64, os, struct, math, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
LO, R0, DZ, TOP = 8, 16, 48, 56        # rows below the ground line, first repeating row, stretch of the kit, wall rows above the ground
H = {"e": ((54, 34, 58, 42), 16), "b": ((30, 36, 34, 40), 112), "d2": ((29, 53, 33, 57), 80)}
def wall(h, face, c0, n, q0=-LO, q1=TOP):
    """n columns from c0 of a wall, rows q0..q1 above the ground line: source points"""
    (x0, y0, x1, y1), z0 = H[h]; X = 16 * (x1 + 1) - 3; Y = 16 * (y1 + 1) - 3; w = 16 * (x1 - x0 + 1); UC = X - Y + 1184; o = []
    for a in range(c0, c0 + n):
        U = (UC - w if face == "S" else UC) + a; k = U + .5 - 1184; f = math.floor(Y + k / 2 if face == "S" else X - k / 2) - 2 - z0
        o.append([(U, f - q) if q0 <= q < q1 else None for q in range(-LO, TOP)])
    return o
def tall(p): return [[c[r] if r < R0 else c[r - DZ] if r >= R0 + DZ else c[R0 + (r - R0) % 16] for r in range(len(c) + DZ)] for c in p]
SHIFT = (6, 7)                          # tiles from Massan house A to Destel house B (both 5 x 5 cells)
def tiles(tx, ty, keep=None): return [[((tx + SHIFT[0]) * 8 + i, (ty + SHIFT[1]) * 8 + j) if keep is None or keep(tx * 8 + i, ty * 8 + j) else None for j in range(8)] for i in range(16)]
def kit(px):
    """px(U, V) -> colour or None (the drawing; only used for masks)"""
    P = {}; E = [[None]]
    mid = wall("b", "E", 8, 16)
    P["s_left"] = tall(wall("d2", "S", 0, 16)); P["s_mid"] = tall(wall("d2", "S", 48, 16)); P["s_right"] = tall(wall("d2", "S", 64, 16))
    P["e_left"] = tall(wall("e", "E", 0, 16)); P["e_mid"] = tall(mid[8:] + mid[:8]); P["e_right"] = tall(wall("e", "E", 128, 16))
    P["s_pair"] = tall([[c if i >= 3 and i < LO + 45 else None for i, c in enumerate(col)] for col in wall("d2", "S", 0, 7)]); P["s_pair_r"] = P["s_head"] = P["s_door"] = P["e_post"] = P["e_door"] = E
    P["e_pair"] = tall([[c if i >= 3 and i < LO + 45 else None for i, c in enumerate(col)] for col in wall("e", "E", 57, 7)])
    P["s_window"] = wall("d2", "S", 33, 13, 14, 43); P["e_window"] = wall("e", "E", 19, 13, 14, 43)
    def door(h, f):
        p = wall(h, f, 24, 32, -LO, 40)
        for c in p[9:23]:
            for r in range(LO + 5, LO + 31):
                if c[r] and px(*c[r]) == (72, 72, 36): c[r] = (-1, 0)        # single olive dots in the opening (as Massan)
        return p
    P["s_door_low"] = door("e", "S"); P["e_door_low"] = door("b", "E")
    T = {"rim_l": (124, 41), "rim_r": (134, 41), "under_l": (124, 42), "straw_l0": (126, 43), "straw_l1": (126, 44), "straw_r": (132, 43), "low_r": (132, 45), "fr_l": (126, 46), "fr_r": (132, 46), "fr2_l": (124, 46), "fr2_r": (136, 45),
         "cor_w0": (120, 43), "cor_w1": (120, 44), "cor_e0": (138, 43), "cor_e1": (138, 44), "cor_s0": (128, 48), "cor_s1": (130, 48)}
    for n, (x, y) in T.items(): P[n] = tiles(x, y, (lambda u, v: v + u / 2 >= 830.5) if n.startswith("cor_w") else (lambda u, v: v - u / 2 >= -210) if n.startswith("cor_e") else None)
    # the pale ridge line: what the drawing has more than the plain tile roof at the back corner (drawn once per ridge place, as Massan's sticks)
    def plain(tc, r):
        west = tc < 130; top = 39 + (128 - tc) // 2 if west else 39 + (tc - 130) // 2; bot = 47 + (tc - 128) // 2 if west else 47 - (tc - 130) // 2
        return None if r < top else "rim_l" if west and r == top else "rim_r" if r == top else "under_l" if west and r == top + 1 else "straw_l%d" % ((bot - 1 - r) % 2) if west else "low_r" if r == bot - 1 else "straw_r"
    w = []
    for i in range(48):
        c = []
        for j in range(24):
            u, v = 1016 + i, 312 + j; tc = u // 16 * 16 // 8; n = plain(tc, v // 8); q = P[n][u - tc * 8][v % 8] if n else None; a = (u + SHIFT[0] * 8, v + SHIFT[1] * 8)
            c.append(a if q and px(*q) and px(*a) and px(*a) != px(*q) else None)
        w.append(c)
    P["wood"] = w
    # long roofs: the rolled ridge of the long house E, one piece per 16 px (its 2nd one, clear of both ends); only the roll itself, along the back edge
    w = []; U0, V0 = 1504 - 32, 640 + 8
    for i in range(16):
        c = []
        for j in range(24):
            v = j; n = plain(128, 39 + v // 8); q = P[n][i][v % 8]; a = (U0 + i, V0 + j); d = j - (7 - i // 2)      # d = rows below the edge
            c.append(a if 2 <= d <= 13 and px(*a) and px(*a) != px(*q) else None)
        w.append(c)
    P["ridge"] = w
    return P
OFF = {"s_pair": -7, "e_pair": -7, "s_window": 1, "e_window": 3, "s_door_low": -8, "e_door_low": -8, "wood": -24, "ridge": -16}
ORDER = ["s_left", "s_mid", "s_right", "e_left", "e_mid", "e_right", "s_pair", "s_pair_r", "s_head", "s_window", "s_door", "s_door_low", "e_pair", "e_post", "e_window", "e_door", "e_door_low",
         "rim_l", "rim_r", "under_l", "straw_l0", "straw_l1", "straw_r", "low_r", "fr_l", "fr_r", "fr2_l", "fr2_r", "cor_w0", "cor_w1", "cor_e0", "cor_e1", "cor_s0", "cor_s1", "wood", "ridge"]
if __name__ == "__main__":
    import romrender
    rom = open(sys.argv[1], "rb").read(); g, r, pa, pb, pal = romrender.rom_planes(rom, 726); tp = romrender.tile_cache(g["tiles"])
    def px(U, V):
        t = pa.t.get((U // 8, V // 8)); i = tp(t[0], t[3], t[4])[V % 8][U % 8] if t else 0; return tuple(pal(t[1], i)) if i else None
    P = kit(px); out = []
    for n in ORDER:
        p = P[n]; q = [v for c in p for e in c for v in (e if e and (e[0] < 0 or px(*e)) else (-2, 0))]
        out.append([n, len(p), len(p[0]), OFF.get(n, 0), base64.b64encode(zlib.compress(struct.pack("<%dh" % len(q), *q), 9)).decode()])
    f = os.path.join(HERE, "../../roomkit/houses.json"); J = json.load(open(f)); J["massan"].setdefault("low", 0); J["massan"].setdefault("style", 0)
    J["destel"] = {"name": "Log house (Destel)", "room": 726, "r0": R0, "dz": DZ, "foot": -2 + LO, "low": LO, "style": 1, "pieces": out}; json.dump(J, open(f, "w"), indent=1); print("destel: %d pieces" % len(out))

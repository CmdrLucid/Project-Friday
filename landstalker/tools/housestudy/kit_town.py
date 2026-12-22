"""third house kit + the church -> roomkit/houses.json "town" (style 2) and "church" (style 3); source positions only (run after kit.py, kit_destel.py, kit_extras.py).
town: the approved study town.py cut into pieces: walls unfolded (row 0 = the first wall row, period 16 from row 23), roof = the two slopes unfolded
(80 columns from the outer end: 64 as drawn + 16 repeating; 48 rows from the eave up) and the grey top of house 'hill' (3 x 5 cells, picture columns).
church: one picture (three pieces: the towns 711 / 610 / 632, every point from the town that shows it) + its depth (height of the measured light model's
surface above the ground per point, our own numbers).  The composer (tools/ownroom_compose.c) reads both planes for these kits ("both")."""
import json, zlib, base64, os, struct, math, sys
import town as T, church as C
F = os.path.join(T.HERE, "../../roomkit/houses.json")
ORDER = ["s_left", "s_mid", "s_right", "e_left", "e_mid", "e_right", "s_pair", "s_pair_r", "s_head", "s_window", "s_door", "s_door_low", "e_pair", "e_post", "e_window", "e_door", "e_door_low",
         "roof_s", "roof_e", "top"] + ["-%d" % i for i in range(14)] + ["wood", "ridge", "hood", "shutter", "sign_items", "sign_weapons", "sign_inn", "sign_inn_silver", "cloth", "bell", "skull", "window_small"]
def src(name, f, a, q): n, x0, y0, x1, y1, z = T.SRC[name]; U = (x0 if f == "S" else x1) - y1 + 1184 + a; return (n, U, T.foot(x1, y1, f, U) - z - q)
def strip(name, f, c0):            # a plain cell with 48 rows more in the middle
    o = []
    for a in range(16): c = [src(name, f, c0 + a, q) for q in range(1, 48)]; o.append([c[r] if r < 23 else c[r - 48] if r >= 71 else c[23 + (r - 23) % 16] for r in range(47 + 48)])
    return o
def part(kind, f):
    name, c = {("window", "S"): ("right", 1), ("window", "E"): ("fr", 1), ("door", "S"): ("right", 4), ("door", "E"): ("m8", 1), ("small", "S"): ("m8", 4), ("potion", "E"): ("m6", 0), ("weapons", "E"): ("left", 0), ("inn", "E"): ("hill", 2)}[kind, f]
    p = T.get(kind, f); lo, hi = min(a for a, q in p), max(a for a, q in p); print(kind, f, "columns", lo, hi, "rows", min(q for a, q in p), max(q for a, q in p))
    return [[src(name, f, 16 * c + a, q) if (a, q) in p else None for q in range(1, 48)] for a in range(lo, hi + 1)], lo
P, OFF = {}, {}
P["s_left"] = strip("right", "S", 0); P["s_mid"] = P["s_right"] = strip("right", "S", 32); P["e_left"] = P["e_mid"] = strip("fr", "E", 32); P["e_right"] = strip("fr", "E", 80)
for n, k, f in (("s_window", "window", "S"), ("e_window", "window", "E"), ("s_door_low", "door", "S"), ("e_door_low", "door", "E"), ("sign_items", "potion", "E"), ("sign_weapons", "weapons", "E"), ("sign_inn", "inn", "E"), ("window_small", "small", "S")): P[n], OFF[n] = part(k, f)
P["roof_s"] = [[src("right", "S", b, 48 + t) for t in range(48)] for b in range(80)]
P["roof_e"] = [[src("hill", "E", 127 - b, 48 + t) for t in range(48)] for b in range(80)]
n, x0, y0, x1, y1, z = T.SRC["hill"]; P["top"] = [[(n, x0 - y0 + 1184 + U, (x0 + y0) // 2 - z - 48 + V) for V in range(64)] for U in range(-80, 48)]; OFF["top"] = -80
def enc(n, p, off, rm, raw=False):
    q = [v for c in p for e in c for v in (e[1:] if e and e[0] == rm else (-2, 0))]
    return [n, len(p), len(p[0]), off, base64.b64encode(zlib.compress(struct.pack("<%dh" % len(q), *q), 9)).decode(), rm]
out = []
for n in ORDER:
    p = P.get(n, [[None]]); rms = {e[0] for c in p for e in c if e} or {610}; assert len(rms) == 1, n; out.append(enc(n, p, OFF.get(n, 0), rms.pop()))
J = json.load(open(F))
J["town"] = {"name": "Town house (Mercator)", "room": 610, "both": 1, "r0": 23, "dz": 48, "foot": 2, "low": 0, "style": 2, "pieces": out}
# ---- the church (Mercator coordinates: NW cell 15, 50, ground 16)
o, _ = C.church(); u0, u1 = min(u for u, v in o), max(u for u, v in o); v0, v1 = min(v for u, v in o), max(v for u, v in o); W, H = u1 - u0 + 1, v1 - v0 + 1; tab = {}
where = {}
for (U, V), c in o.items():
    for r in (711, 610, 632):
        a, b = C.OFF[r]
        if T.px(r, U + a, V + b) == c: where[U, V] = (r, U + a, V + b); tab.setdefault(c, where[U, V]); break
lost = [k for k in o if k not in where]; print("church", W, H, "points completed from elsewhere", len(lost))
for k in lost: where[k] = tab[o[k]]
pcs = [enc("church_%d" % r, [[where.get((u0 + i, v0 + j)) for j in range(H)] for i in range(W)], 0, r) for r in (711, 610, 632)]
D = {}
v_, f_ = [], []
for l in open(C.P):
    s = l.split()
    if s and s[0] == "v": v_.append(tuple(float(a) - b for a, b in zip(s[1:4], C.D610)))
    elif s and s[0] == "f": f_.append([int(a.split("/")[0]) - 1 for a in s[1:]])
for t in f_:
    for i in range(1, len(t) - 1):
        q = [v_[t[0]], v_[t[i]], v_[t[i + 1]]]; s = [(x - y + 1184, (x + y) / 2 - z_, z_) for x, y, z_ in q]; ar = (s[1][0] - s[0][0]) * (s[2][1] - s[0][1]) - (s[1][1] - s[0][1]) * (s[2][0] - s[0][0])
        if abs(ar) < 1e-6: continue
        for U in range(math.floor(min(e[0] for e in s)), math.ceil(max(e[0] for e in s)) + 1):
            for V in range(math.floor(min(e[1] for e in s)), math.ceil(max(e[1] for e in s)) + 1):
                a, b = U + .5, V + .5; w = [((s[j][0] - a) * (s[k][1] - b) - (s[j][1] - b) * (s[k][0] - a)) / ar for j, k in ((1, 2), (2, 0), (0, 1))]
                if min(w) >= -1e-9: h = sum(x * e[2] for x, e in zip(w, s)) - 16; D[U, V] = max(D.get((U, V), -99), h)
dep = []; miss = 0
for i in range(W):
    c = []; last = 0
    for j in range(H):
        k = (u0 + i, v0 + j)
        if k in D: last = D[k]
        elif k in o: last = max(last - 1, 0); miss += 1          # the plinth below the model's foot: on the ground
        c.append(int(round(last)))
    dep.append(c)
print("plinth points", miss, "highest", max(map(max, dep)))
q = [v for c in dep for e in c for v in (e, 0)]; pcs.append(["depth", W, H, 0, base64.b64encode(zlib.compress(struct.pack("<%dh" % len(q), *q), 9)).decode(), "raw"])
# r0 / dz = size in cells, foot / low = picture origin relative to the NW cell's back corner on the ground
J["church"] = {"name": "Church", "room": 711, "both": 1, "r0": 10, "dz": 8, "foot": u0 - ((15 - 50) * 16 + 1184), "low": v0 - ((15 + 50) * 8 - 16), "style": 3,
               "mesh": {"file": "proxies/church_610.obj", "cells": [15, 32, 25, 40], "floor": 48, "src_cell": [16, 33], "src_z": 48}, "pieces": pcs}
json.dump(J, open(F, "w"), indent=1); print("town %d pieces, church %d, file %d KB" % (len(out), len(pcs), os.path.getsize(F) // 1024), J["church"]["foot"], J["church"]["low"])

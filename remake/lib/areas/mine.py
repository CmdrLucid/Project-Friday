"""Area 'mine' for the reader tools/dungeon_room.py: THE MINES OF VERLA, rooms 227 .. 269 and the way out to Destel 471 (see lib/areas/__init__.py; state and facts: mine.md beside this file).
One graphic (tileset 36): palette 14 = brown earth, rock with green moss; palette 44 = the rooms of lava (pink stone, orange rock).  Outline, ways and ladders are found by the reader of the tunnels (ost.py).
Hot and dry (user 2026-12-26): no water, no moss worth mentioning.  Two shafts with a lift: 529 (outside) - 245, 257 - 262; the rooms 260 261 of the original are only the middle of these shafts and are not built.
read() writes: kinds s stone, ^ spikes, o pit, r lava one can step on, w boards; ladders as ost.py; steps = hatches with a stair down; things of our own: -2 key door, -1 door that a switch opens elsewhere, 102 the cave-in of 243."""
import importlib
O = importlib.import_module("areas.ost"); T = O.T; STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {}; ROOMS = [n for n in range(227, 270) if n not in (260, 261)] + [471]
HOT = {236, 249, 251, 252, 263, 264, 267}
STRAY = {231: lambda x, y: y == 9, 242: lambda x, y: y == 5, 266: lambda x, y: x == 22, 227: lambda x, y: y == 9, 233: lambda x, y: y > 15 or x == 5, 236: lambda x, y: y == 0, 239: lambda x, y: y in (4, 5), 245: lambda x, y: (x, y) == (12, 12), 262: lambda x, y: (x, y) == (12, 12)}
BARRED = {240: ((26, 1), "15.1"), 250: ((13, 7), "15.0"), 266: ((7, 13), "15.2"), 242: ((9, 7), "39.5")}      # RoomGfxSwapFlags $004FEA: rock until the switch far away is pressed (242: until Dex' prisoner has the key)
KEYED = {233: ((6, 11), "8.3")}       # LockedDoorGfxSwapFlags
FALL = {257: 262, 230: 246}
LIFT = {245: (272, 208, [["MoveDownAbs", 0], ["Pause", 90], ["MoveUpAbs", 232], ["Pause", 20], ["GoTo", 0]], 216), 262: (272, 208, [["MoveDownAbs", 0], ["Pause", 90], ["MoveUpAbs", 232], ["Pause", 20], ["GoTo", 0]], 216),
        257: (240, 208, [["MoveUpAbs", 168], ["Pause", 60], ["MoveDownAbs", 24], ["Pause", 60], ["MoveDownAbs", -150], ["Pause", 20], ["MoveUpAbs", 24], ["Pause", 60], ["GoTo", 0]], 24)}
def read(n, out, R, D):
    C = R["cells"]
    for k in [k for k in C if C[k]["blk"] or STRAY.get(n, lambda x, y: False)(*k)]: del C[k]
    if n in (243, 244): C.update({(x, 11): dict(C[(x, 10)]) for x in range(3)})      # the cave-in: a hole in the map, filled once Marley is beaten (243) or from the start (244)
    if n == 251: C.update({(x, y): dict(C[(16, y - 2)]) for x in range(14, 18) for y in (35, 36)})      # lava round the foot of the ladder as well
    full = {k: dict(c) for k, c in C.items()}; old = (O.WAY, T.DIR, T.water, T.GREEN)
    O.WAY = dict(O.WAY); T.DIR = dict(T.DIR); T.GREEN = T.GREEN | {n}; T.water = lambda *a: {}; O.WAY[0x1A] = T.DIR[0x1A] = "W"; O.WAY[0x26] = T.DIR[0x26] = "E"
    try: O.read(n, out, R, D)
    finally: O.WAY, T.DIR, T.water, T.GREEN = old
    out["steps"] = []; ex = []
    for e in out["exits"]:
        k = tuple(e["cells"][0]); near = [q for q in ((k[0] + a, k[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) if full.get(q, {}).get("ft") == 5]
        if near and not e["pad"] and full.get(k, {}).get("ft") not in (1, 2, 3, 4, 0x1A):      # a stair up through the wall, or a hatch in the floor
            q = sorted(near); h = full[q[0]]["h"]; low = all(full.get((c[0] + a, c[1] + b), full[c])["h"] >= h for c in q for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)))
            e.update(side="N", cells=[list(c) for c in q], z=16 * h, stairs=-1 if low else 0, pad=False)
            if low: out["steps"].append([q[0][0], q[0][1], q[-1][0] + 1, q[-1][1] + 1, 16 * h, "N"])
        if not any(o["to"] == e["to"] and o["cells"] == e["cells"] for o in ex): ex.append(e)
    out["exits"] = ex; f = lambda s: [int(v) for v in s.split(".")]
    for c in out["cells"]:
        if c[4] == 0x29: c[5] = "r"
        if n == 252 and c[0] in (6, 7) and 18 <= c[1] <= 33: c[5] = "w"
        if c[4] == 0x0F: c[4] = 0
    def shut(i, at, flag, key):
        e = next(e for e in ex if list(at) in e["cells"]); q = e["cells"]
        out["things"].append(T.thing(i, 108 if key else 104, 16 * q[0][0] - 16, 8 * (q[0][1] + q[-1][1]) + 8, e["z"], 3) if e["side"] == "W" else T.thing(i, 108 if key else 104, 8 * (q[0][0] + q[-1][0]) + 8, 16 * q[0][1] - 16, e["z"], 0)); out["hide"].append([i, [f(flag) + [1]], False])
    if n in KEYED: shut(-2, *KEYED[n], True)      # numbers below 0: a rule 'everybody from number n on is gone' (enemies beaten) must not open a door
    if n in BARRED: shut(-1, *BARRED[n], False)
    if n == 243: out["things"].append(T.thing(102, 205, 24, 184, 0, 0, 24, 48)); out["hide"].append([102, [[40, 0, 1]], False])
    if n in LIFT:
        out["things"] = [t for t in out["things"] if t["type"] != 76]; x, y, prog, z = LIFT[n]; out["things"].append(T.thing(0, 76, x, y, z, 0, 16, 8, prog=prog)); out["things"][-1]["speed"] = 1
    if n in FALL: out["fall"] = FALL[n]
    out["hot"] = n in HOT; out["runs"] = []; H = [c[2] for c in out["cells"]]; out["box"][4] = 16 * max(H) + 90; out["candles"] = []; out["carpets"] = []

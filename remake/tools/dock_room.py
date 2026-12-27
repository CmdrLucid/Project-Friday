#!/usr/bin/env python3
"""dock_room.py [641] [493]  -- the harbour of Mercator for route.gd: writes assets/rooms/out641.json (docks) and out493.json (pier and ship).  LOCAL ONLY: made from the map of the user's ROM.
Same file as tools/outdoor_room.py writes, plus "docks" = true and "baked" = pieces of our own (harbour_ground) that recipes/outdoor_ground.py joins into Out<N>.glb: one model instead of 200.
Ground kinds: k = cobbles (level 1), d = bare earth, g = lawn of the ring, w = sea (18.5 below the quay).  Cobble or earth is read from the colour of the picture; everything else is our own models at the places of the height map.
People: the day the ship is in (642 on the docks, 494 on board), so that the harbour is alive as the boy of 641 says."""
import json, math, os, random, sys
if os.environ.get("PYTHONHASHSEED") != "0": os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable] + sys.argv)      # same result on every machine: the order of sets of text depends on this seed (found 2026-12-25: one cell of 636 changed from run to run)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import furnish as F, outdoor_room as O, room_talk, roomgraph
import roomdata as rd, romrender
import numpy as np
A = os.path.join((os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")), "rooms/"); SEA = -2.5; H_ = "harbour_things/"; PEOPLE = F.PEOPLE

def people(n, C, base):
    """people and texts of a room variant, standing on the cells C"""
    P = []; g = roomgraph.read(F.ROMB)["entities"].get(n, [])
    for e in g:
        x, y, t = (e["x"] - 12) * 16 + 8 + 8 * e["half_x"], (e["y"] - 12) * 16 + 8 + 8 * e["half_y"], e["type"]; k = (int(x // 16), int(y // 16))
        if t in PEOPLE: P.append([PEOPLE[t][0], x, y, 16 * C[k]["h"] if k in C else 16 * e["z"], [math.pi, math.pi / 2, 0, -math.pi / 2][e["orient"]], "stroll" if e["behaviour"] in (1, 4, 121, 46) else "stand", PEOPLE[t][1], .45 + .25 * e["speed"], e["orient"], e["dialogue"]])
    used = {p[9] for p in P}; return P, {d: {k: v for k, v in q.items() if k in ("lines", "yes", "no") and v} for d, q in room_talk.read(F.ROMB, base).items() if d in used and q["lines"]}
def sea(x0, y0, x1, y1, z):
    s = 2.0; L = 128 * s; return [["harbour_ground/Sea_128.glb", x0 + L * (i + .5), y0 + L * (j + .5), z, 0, s] for i in range(math.ceil((x1 - x0) / L)) for j in range(math.ceil((y1 - y0) / L))]
def save(n, **k):
    out = dict(talk={}, houses=[], room=n, ground_of=n, inner=[0, 1, 0, 1], ground=[], items=[], exits=[], people=[], foes=[], town=True, moat=False, world=None, music=rd.load(F.ROM, n)["planes"][1]["music"] & 0x7F, bridge=[], extra_cells=[], docks=True, baked=[]); out.update(k)
    import rooms as _rooms
    if not _rooms.may_write(n): return out
    json.dump(out, open(A + "out%d.json" % n, "w")); print("dock_room %d: %d cells of ground, %d baked pieces, %d things, %d people, music %d, exits %s" % (n, len(out["ground"]), len(out["baked"]), len(out["items"]), len(out["people"]), out["music"], [(e["to"], e["at"]) for e in out["exits"]]))

def docks():
    n = 641; q = rd.load(F.ROM, n); C = q["cells"]; g, r, pa, pb, pal = q["planes"]; tp = romrender.tile_cache(g["tiles"]); rnd = random.Random(n); G = {}
    hut = lambda x, y: 33 <= x <= 37 and 21 <= y <= 25; pier = lambda x, y: x in (23, 24) and y >= 29 or x in (41, 42) and y >= 15 or 36 <= x <= 42 and y in (22, 23)
    for (x, y), c in C.items():
        if hut(x, y) or pier(x, y) or c["h"] > 6: continue                                     # the cells of 8 and 9 = posts of the hut
        col = None
        for p in (pb, pa):
            v = rd.ground_colour(p, tp, pal, x, y, 1)
            if v is not None: col = v
        if 27 <= x <= 35 and 14 <= y <= 22: col = None                                          # hidden by the roof of the hut: cobbles
        G[(x, y)] = ["d" if col is not None and int(col[0]) > int(col[2]) + 40 else "k", 1]
    solid = lambda x, y: 14 <= x <= 17 and 7 <= y <= 16 or 24 <= x <= 27 and 7 <= y <= 13      # under the storehouses
    for k in [k for k in G if C[k]["h"] > 1]: G[k][0] = "d" if k[1] < 12 else G[k][0]
    for x in range(-9, 57):                                                                    # what the original does not draw: land to the north and west, sea to the south and east
        for y in range(-9, 45):
            if (x, y) in G: continue
            land = y < 7 and x < 50 or x < 7 and y < 23 and not (x < 7 and y > 22); G[(x, y)] = ["g", 1] if land else ["w", 1]
    for x in (29, 30):
        for y in range(-9, 7): G[(x, y)] = ["d", 1]                                             # the way up to the town
    for y in (21, 22):
        for x in range(-9, 7): G[(x, y)] = ["k", 1]                                             # and west to the back of the castle
    for x in range(48, 51):
        for y in range(-9, 12): G[(x, y)] = ["g", 1]
    # ---- cobbles and quay: pieces
    kob = {k for k, v in G.items() if v[0] == "k"}; wat = {k for k, v in G.items() if v[0] == "w"}; B = []; done = set(); D = {"S": (0, 1, 0), "E": (1, 0, 90), "N": (0, -1, 180), "W": (-1, 0, 270)}; edge = {s: {k for k in kob if (k[0] + d[0], k[1] + d[1]) in wat} for s, d in D.items()}
    CORN = {("S", "E"): 0, ("N", "E"): 90, ("N", "W"): 180, ("S", "W"): 270}; at_ = {("S", "E"): (1, 1), ("N", "E"): (1, 0), ("N", "W"): (0, 0), ("S", "W"): (0, 1)}
    for k in sorted(kob):
        for (a, b), w in CORN.items():
            if k in edge[a] and k in edge[b]: c = at_[(a, b)]; B.append(["harbour_ground/Quay_Corner.glb", 16 * (k[0] + c[0]), 16 * (k[1] + c[1]), 16, w]); edge[a] = edge[a] - {k}; edge[b] = edge[b] - {k}; done.add(k)
    for s, (dx, dy, w) in D.items():
        todo = set(edge[s])
        while todo:
            k = min(todo); run = [k]; u = (1, 0) if dy else (0, 1)
            while len(run) < 4 and (run[-1][0] + u[0], run[-1][1] + u[1]) in todo: run.append((run[-1][0] + u[0], run[-1][1] + u[1]))
            if len(run) < 4: run = run[:1]
            todo -= set(run); done |= set(run); mx = sum(q[0] for q in run) / len(run) + .5; my = sum(q[1] for q in run) / len(run) + .5; B.append(["harbour_ground/Quay_%d.glb" % (16 * len(run)), 16 * (mx + dx / 2), 16 * (my + dy / 2), 16, w])
    left = kob - done
    for k in sorted(left):
        if k not in left: continue
        S = {(k[0] + a, k[1] + b) for a in range(4) for b in range(4)}
        if S <= left: left -= S; B.append(["harbour_ground/Cobble_64.glb", 16 * k[0] + 32, 16 * k[1] + 32, 16, 0])
        else: left.discard(k); B.append(["harbour_ground/Cobble_16.glb", 16 * k[0] + 8, 16 * k[1] + 8, 16, 0])
    # earth lies over the edge of the cobbles where both meet
    I = []
    for k in sorted(kob):
        near = [(a, b) for a, b in O.N4 if G.get((k[0] + a, k[1] + b), "?")[0] == "d" and G[(k[0] + a, k[1] + b)][1] == 1]
        if near and (k[0] * 7 + k[1] * 3) % 2 == 0 and not solid(*k): a, b = near[0]; I.append(["harbour_ground/Sand_Small.glb", 16 * k[0] + 8 + 6 * a, 16 * k[1] + 8 + 6 * b, 16, rnd.randrange(360), 1])
    I += [["harbour_ground/Sand_Small.glb", x, y, 16, w, 1] for x, y, w in ((206, 296, 20), (358, 232, 70), (520, 226, 0))]
    I += [["dock_buildings/Storehouse_A.glb", 224, 112, 16, 0, 1], ["dock_buildings/Storehouse_B.glb", 384, 112, 16, 0, 1], [H_ + "Dock_Hut.glb", 559, 367, 17.5, 0, 1], [H_ + "Crate_Shed.glb", 672, 144, 16, 0, 1], [H_ + "Pier_Straight.glb", 624, 368, 16, 90, 1]]
    I += [[H_ + "Pier_Straight.glb", 384, 496 + 64 * k, 16, 0, 1] for k in range(4)] + [[H_ + "Pier_Straight.glb", 672, 272 + 64 * k, 16, 0, 1] for k in range(8)]
    I += [["dock_buildings/Dock_Bollard.glb", 16 * x + 8, 16 * y + 8, 16, 40 * x, 1] for x, y in ((13, 25), (23, 18), (46, 14))]
    for p in json.load(open(os.path.join(O.LS, "data", "plants.json")))["rooms"][str(n)]: I.append(["massan_square/Pine.glb", p[1] - 192, p[2] - 192, 16, rnd.randrange(360), 1])
    for (x, y), v in G.items():                                                                # a wood behind the drawn trees
        if v[0] == "g" and (x + y) % 2 == 0 and not 27 <= x <= 32 and not (19 <= y <= 24 and x < 7) and rnd.random() < .7: I.append(["massan_square/Pine.glb", 16 * x + 8 + rnd.uniform(-3, 3), 16 * y + 8 + rnd.uniform(-3, 3), 16, rnd.randrange(360), round(rnd.uniform(.85, 1.15), 2)])
    I += sea(-768, 112, 1536, 1400, SEA) + sea(816, -400, 1536, 112, SEA)
    E = [dict(to=630, at=[480, 96], dir=[0, 1], zone=[450, 20, 60, 62], z=16), dict(to=637, at=[96, 352], dir=[1, 0], zone=[20, 322, 62, 60], z=16), dict(to=493, at=[384, 544], dir=[0, -1], zone=[354, 558, 60, 60], z=16), dict(to=544, at=[672, 544], dir=[0, -1], zone=[642, 558, 60, 60], z=16)]
    P, T = people(642, C, 641)
    for p in P:
        if p[1:3] == [376, 536]: p[1:3] = [360, 458]                                          # Nigel comes back from the ship here: this one waits beside the pier
        if p[1:3] == [616, 376]: p[2] = 381                                                    # room to pass him on the way into the hut
        if p[1:3] == [280, 232]: p[1:4] = [300, 252, 16]                                       # the sailor on the step up to the gallery stands beside it (he keeps Nigel out in the original, a matter of the story)
    X = [[x, y, 1] for x in range(31, 35) for y in range(18, 21)] + [[x, y, 1] for x, y in ((31, 21), (32, 21), (31, 22), (32, 22))]      # the ground behind the hut: closed in the original only because Nigel would be out of sight there
    save(n, ground=[[x, y, k, h] for (x, y), (k, h) in sorted(G.items())], baked=B, items=I, exits=E, people=P, talk=T, inner=[7, 47, 7, 28], extra_cells=X, houses=[dict(room=703, cell=[17, 8], dir=[1, 0], z=48)])
def ship():
    n = 493; C = rd.load(F.ROM, n)["cells"]
    I = [["ship/Ship.glb", 448, 498, 0, 0, 1], [H_ + "Pier_End.glb", 536, 448, 0, 0, 1]] + [[H_ + "Pier_Straight.glb", 544, 400 - 64 * k, 0, 0, 1] for k in range(10)] + sea(-640, -400, 1664, 1300, -22)
    I.append([H_ + "Dock_Crate.glb", 520, 440, 0, 0, 1])                                        # the step on board (in the original he carries it to the rail)
    I += [[H_ + "Dock_Crate.glb", 16 * x + 8, 16 * y + 8, 0, 0, 1] for x, y in ((26, 25), (27, 25), (30, 26))]      # the last one = the step back over the rail
    E = [dict(to=641, at=[544, 206], dir=[0, 1], zone=[514, 130, 60, 62], z=0)]; P, T = people(494, C, 493)
    save(n, items=I, exits=E, people=P, talk=T, inner=[24, 34, 10, 39], extra_cells=[[32, 27, 1], [26, 25, 1], [27, 25, 1], [30, 26, 1]], ground=[[x, y, "w", 0] for x in (-90, -89) for y in (-90, -89)])
def pier2():
    """544: the second pier of the harbour, empty: nobody and no ship"""
    I = [[H_ + "Pier_End.glb", 536, 448, 0, 0, 1]] + [[H_ + "Pier_Straight.glb", 544, 400 - 64 * k, 0, 0, 1] for k in range(10)] + sea(-640, -400, 1664, 1300, -22)
    E = [dict(to=641, at=[544, 206], dir=[0, 1], zone=[514, 130, 60, 62], z=0)]; save(544, items=I, exits=E, inner=[31, 34, 10, 29], ground=[[x, y, "w", 0] for x in (-90, -89) for y in (-90, -89)])
def pieces(G, z):
    """cobbles (kind k) with quay walls where they meet water (kind w): the pieces of harbour_ground"""
    kob = {k for k, v in G.items() if v[0] == "k"}; wat = {k for k, v in G.items() if v[0] == "w"}; B = []; done = set(); D = {"S": (0, 1, 0), "E": (1, 0, 90), "N": (0, -1, 180), "W": (-1, 0, 270)}; edge = {s: {k for k in kob if (k[0] + d[0], k[1] + d[1]) in wat} for s, d in D.items()}
    CORN = {("S", "E"): 0, ("N", "E"): 90, ("N", "W"): 180, ("S", "W"): 270}; at_ = {("S", "E"): (1, 1), ("N", "E"): (1, 0), ("N", "W"): (0, 0), ("S", "W"): (0, 1)}
    for k in sorted(kob):
        for (a, b), w in CORN.items():
            if k in edge[a] and k in edge[b]: c = at_[(a, b)]; B.append(["harbour_ground/Quay_Corner.glb", 16 * (k[0] + c[0]), 16 * (k[1] + c[1]), z, w]); edge[a] = edge[a] - {k}; edge[b] = edge[b] - {k}; done.add(k)
    for s, (dx, dy, w) in D.items():
        todo = set(edge[s])
        while todo:
            k = min(todo); run = [k]; u = (1, 0) if dy else (0, 1)
            while len(run) < 4 and (run[-1][0] + u[0], run[-1][1] + u[1]) in todo: run.append((run[-1][0] + u[0], run[-1][1] + u[1]))
            if len(run) < 4: run = run[:1]
            todo -= set(run); done |= set(run); mx = sum(q[0] for q in run) / len(run) + .5; my = sum(q[1] for q in run) / len(run) + .5; B.append(["harbour_ground/Quay_%d.glb" % (16 * len(run)), 16 * (mx + dx / 2), 16 * (my + dy / 2), z, w])
    left = kob - done
    for k in sorted(left):
        if k not in left: continue
        S = {(k[0] + a, k[1] + b) for a in range(4) for b in range(4)}
        if S <= left: left -= S; B.append(["harbour_ground/Cobble_64.glb", 16 * k[0] + 32, 16 * k[1] + 32, z, 0])
        else: left.discard(k); B.append(["harbour_ground/Cobble_16.glb", 16 * k[0] + 8, 16 * k[1] + 8, z, 0])
    return B
def kalva():
    """142, the harbour town of the opening (godot/intro.gd only): quay at 32, sea at 3; places of the houses read on the picture with a cell grid (HANDOFF 0a807)"""
    n = 142; Z = 32; rnd = random.Random(n); G = {}
    for x in range(-24, 60):
        for y in range(-22, 62):
            land = x <= 36 and y >= 17 or x <= 30 and y < 17 and not (20 <= x <= 24 and y < 10); earth = x <= 19 and 23 <= y <= 38 or x <= 22 and 33 <= y <= 38 or 5 <= x <= 19 and 5 <= y <= 16; wood = x < 19 and y < 5 or x < -3 and y < 40 or x < 5 and y < 9
            G[(x, y)] = ["w", 2] if not land else ["g", 2] if wood or y > 44 and x < 24 else ["d", 2] if earth else ["k", 2]
    I = []; kob = {k for k, v in G.items() if v[0] == "k"}; H = "dock_buildings/%s.glb"
    for k in sorted(kob):
        near = [(a, b) for a, b in O.N4 if G.get((k[0] + a, k[1] + b), "?")[0] == "d"]
        if near and (k[0] * 7 + k[1] * 3) % 2 == 0: a, b = near[0]; I.append(["harbour_ground/Sand_Small.glb", 16 * k[0] + 8 + 6 * a, 16 * k[1] + 8 + 6 * b, Z, rnd.randrange(360), 1])
    I += [["harbour_ground/Sand_Small.glb", 16 * x, 16 * y, Z, w, 1] for x, y, w in ((16, 20, 30), (30, 25, 80), (33, 33, 200), (26, 19.6, 120), (28, -3, 10), (24.6, 17.4, 60), (22, 17.2, 160), (12, 18.2, 200), (19, 17.6, 300))]
    I += [[H % "Kalva_House", 112, 96, Z, 0, 1], [H % "Kalva_Long", -32, 64, Z, 0, 1], [H % "Kalva_Tower", 96, 528, Z, 0, 1], [H % "Kalva_Tower", 288, 528, Z, 0, 1], [H % "Kalva_Corner", 320, 384, Z, 0, 1], ["game/near/massan_homes/Massan_B.glb", 208, 440, Z, 90, 1.0]]
    I += [[H_ + "Crate_Shed.glb", 376, 224, Z, 0, .8], [H_ + "Crate_Shed.glb", 424, 584, Z, 90, .8], [H_ + "Dock_Hut.glb", 518, 86, 33.5, 0, 1], [H_ + "Dock_Hut.glb", 630, 501, 33.5, 0, 1], [H_ + "Pier_Straight.glb", 560, 240, 14, 0, 1], [H_ + "Pier_Straight.glb", 694, 501, 30, 90, 1]]
    I += [["dock_buildings/Dock_Bollard.glb", 16 * x, 16 * y, Z, 40 * x, 1] for x, y in ((28.6, 8.7), (35.4, 20.6), (35.6, 27), (29.6, 1))]
    for x, y in ((2.5, 25.6), (3.6, 25.4), (4.8, 25.8), (2.2, 26.8), (3.4, 26.8), (9.6, 31.2), (10.8, 31.4), (10.2, 32.4), (34.4, 22.4), (35.4, 22.6), (34.6, 23.6), (34.8, 37.2), (35.9, 37.4), (34.4, 38.4), (35.5, 38.6), (17.6, 26.2), (17.7, 27.4), (17.6, 28.6), (24.2, 31.4)):
        I.append([H_ + "Dock_Crate.glb", 16 * x, 16 * y, Z, rnd.uniform(-6, 6), 1])
        if rnd.random() < .45: I.append([H_ + "Dock_Crate.glb", 16 * x + rnd.uniform(-1.5, 1.5), 16 * y + rnd.uniform(-1.5, 1.5), Z + 16, rnd.uniform(-9, 9), 1])
    for x, y in [(2.2, 11.5), (3.4, 12.6), (2.4, 13.8), (4.4, 11.2), (3.6, 14.4), (5.2, 13), (4.8, 15), (19, 15.6), (28.4, 30.3), (27.2, 30.5), (26.0, 30.2), (24.9, 30.7), (27.8, 31.5), (26.6, 31.7), (25.4, 31.9)]:      # the last seven: the group he hides behind, between him and the street (user 2026-12-24)
        I.append(["massan_square/Pine.glb", 16 * x, 16 * y, Z, rnd.randrange(360), 1])
    for (x, y), v in G.items():
        if v[0] == "g" and (x + y) % 2 == 0 and rnd.random() < .72 and not (-3 <= x <= 2 and 3 <= y <= 19): I.append(["massan_square/Pine.glb", 16 * x + 8 + rnd.uniform(-3, 3), 16 * y + 8 + rnd.uniform(-3, 3), Z, rnd.randrange(360), round(rnd.uniform(.9, 1.2), 2)])
    save(n, ground=[[x, y, k, h] for (x, y), (k, h) in sorted(G.items())], baked=pieces(G, Z), items=I)
if __name__ == "__main__":
    for a in sys.argv[1:] or ["641", "493"]: {"641": docks, "493": ship, "544": pier2, "142": kalva}[a]()

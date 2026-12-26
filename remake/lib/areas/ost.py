"""Area 'ost' for the reader tools/dungeon_room.py: THE CAVES OF THE WOODS: 645 the tunnel from the fountain of Mercator (638) to the wood (460), 574 .. 591 the tunnels under the Greenmaze (state and facts: ost.md beside this file; the rooms outdoors
are no part of this list: rooms/land_ost.json).  One graphic (tileset 36, palette 12 = grey floor / dark red rock with moss, 15 = brown floor / green rock): walls and floor as in the thieves' hideout (areas/thieves.py: mossy rock along the outline).
The way from one tunnel to the next is a warp plate (floor type 8, as in Mir's tower), the holes of the maze above end here (vine: up again); in 580 581 589 590 a vine lies rolled up at an edge and falls down when he comes there (flags 33.1 .. 33.4)."""
import importlib
T = importlib.import_module("areas.thieves"); STYLE = "nole"; BOX = {}; PROPS = {}; ACTORS = {}; ROOMS = [645] + list(range(574, 592))
WAY = {1: "N", 2: "E", 3: "S", 4: "W"}; STEP = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}
UP = {575: 565, 576: 566, 580: 560, 584: 563}      # climb destinations of the ROM ($00A35A)
SPARE = {580: lambda x, y: x < 6 and y > 34, 581: lambda x, y: x > 20, 589: lambda x, y: x > 20, 590: lambda x, y: x > 20}      # the store of pictures beside the map
ROLLED = {580: ((6, 33), 0x0B, "33.1"), 590: ((12, 11), 0x0C, "33.2"), 589: ((12, 11), 0x0C, "33.3"), 581: ((12, 11), 0x0C, "33.4")}
def read(n, out, R, D):
    C = R["cells"]
    for k in [k for k in C if SPARE.get(n, lambda x, y: False)(*k)]: del C[k]
    full = {k: dict(c) for k, c in C.items()}; real = D.roomgraph.read; conns = [c for c in real(D.rom)["conns"] if n in (c["r1"], c["r2"])]
    if not any(c["ft"] in T.DIR for c in C.values()): C[(-99, -99)] = dict(h=0, blk=1, ft=4, col=None, kind="?", npc=False)
    D.roomgraph.read = lambda rom: dict(real(rom), conns=[])      # the ways out are found here, not there
    try: T.read(n, out, R, D)
    finally: D.roomgraph.read = real
    ex = []; seen = set()
    for c in conns:
        for a, b in ((1, 2), (2, 1)):
            if c["r%d" % a] != n: continue
            x, y, to, tx, ty = c["x%d" % a] - 12, c["y%d" % a] - 12, c["r%d" % b], c["x%d" % b] - 12, c["y%d" % b] - 12
            if (x, y, to) in seen: continue
            seen.add((x, y, to)); me = full[(x, y)]; e = dict(to=to, side="N", cells=[[x, y]], z=16 * me["h"], stairs=0, key=False, start=0, pad=False, there=[tx, ty])
            if me["ft"] == 8: e["pad"] = True
            elif me["ft"] == 5: e.update(side="W", cells=[[x, y], [x, y + 1]])      # 645: up the steps into the wood
            else:
                g = min((k for k, q in full.items() if q["ft"] in WAY and (abs(k[0] - x) + abs(k[1] - y)) <= 3), key=lambda k: abs(k[0] - x) + abs(k[1] - y)); s = WAY[full[g]["ft"]]; e["side"] = s; u = (abs(STEP[s][1]), abs(STEP[s][0])); q = [g]
                for i in (1, -1):
                    p = (g[0] + u[0] * i, g[1] + u[1] * i)
                    if full.get(p, {}).get("ft") == full[g]["ft"]: q.append(p)
                e["cells"] = [list(p) for p in sorted(q)]; e["z"] = 16 * full[g]["h"]
            ex.append(e)
    out["exits"] = ex; out["cells"] = [c for c in out["cells"] if c[0] > -90]; L = []
    if out["box"][0] < -90 or any(r[2] < -90 for r in out["runs"]): out["runs"] = [r for r in out["runs"] if r[1] > -50 and r[2] > -50]; X = [c[0] for c in out["cells"]]; Y = [c[1] for c in out["cells"]]; out["box"] = [min(X), min(Y), max(X) - min(X) + 1, max(Y) - min(Y) + 1, out["box"][4]]
    def rung(x, y, ft, top, vine, **k): dx, dy = (-1, 0) if ft == 0x0B else (0, -1); return dict(dict(x=16 * x if dx else 16 * x + 8, y=16 * y + 8 if dx else 16 * y, dir=[dx, dy], low=16 * full[(x, y)]["h"], top=top, up=-1, down=-1, vine=vine), **k)
    for (x, y), c in sorted(full.items()):      # ladders and vines: floor type $0B towards the west, $0C towards the north; the floor above is the cell behind the wall
        if c["ft"] not in (0x0B, 0x0C) or c["blk"] or n == 591: continue
        dx, dy = (-1, 0) if c["ft"] == 0x0B else (0, -1); up = full.get((x + dx, y + dy)); out_ = not up or up["blk"]
        L.append(rung(x, y, c["ft"], 16 * c["h"] + 150 if out_ else 16 * up["h"], out_, **(dict(up=UP[n]) if out_ else {})))
    if n in ROLLED: (x, y), ft, f = ROLLED[n]; L.append(rung(x, y, ft, 16 * full[(x - 1, y) if ft == 0x0B else (x, y - 1)]["h"], True, flag=f))
    out["ladders"] = L; out["pads"] = [e["cells"][0] for e in ex if e["pad"]]; out["decor"] = []

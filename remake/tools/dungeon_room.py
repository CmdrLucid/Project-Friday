#!/usr/bin/env python3
"""dungeon_room.py [ROOM ...] -> ~/.landstalker_remake/assets/rooms/dun<ROOM>.json (LOCAL, read from the user's ROM, never in git): everything a room of the swamp shrine (0..30) or the waterfall shrine (174..182) is made of.
Read by recipes/dungeon_rooms.py (Blender: walls, floor) and godot/dungeon.gd (doors, things, enemies, behaviour).   Units: cells of the height map (16 units), z in units.
  cells     [x, y, height, blocked, floor type]          walls   parts of the two drawn walls, found by comparing the picture with pieces of room 0 / 1 / 5 / 28 (read_walls)
  exits     {to, at, dir, zone, z, key}                  things  entities: place, size, flags and the behaviour PROGRAM of the original, decoded (names of the disassembly, spritebehaviours.asm)
  hide      visibility rules by story flag               fall    room below the pits                chests  [content, chest number]"""
import json, math, os, sys
if os.environ.get("PYTHONHASHSEED") != "0": os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable] + sys.argv)      # same result on every machine: the order of sets of text depends on this seed (found 2026-12-25: one cell of 636 changed from run to run)
HERE = os.path.dirname(os.path.abspath(__file__)); LS = os.path.join(HERE, "..", "..", "landstalker"); sys.path[:0] = [os.path.join(HERE, "..", "lib"), os.path.join(LS, "tools")]
import roomdata as rd, room_talk, roomgraph, romrender, areas
ROM = os.path.expanduser(os.environ.get("R_ROM", "~/Documents/NonSteamGames/landstalker/landstalker.md")); rom = open(ROM, "rb").read(); w = lambda a: rom[a] << 8 | rom[a + 1]
SWAMP = list(range(31)); CAVE = list(range(174, 183)); NOLE = [148, 149, 151, 153, 155, 156, 157, 144, 146, 159, 161, 162, 163, 165, 167, 168, 169];      # the start of the game: King Nole's cave, in the order he walks
NOLE += [171, 172]      # behind the white golems (165): out to the north gate of Mercator (637) and from the bosses of the labyrinth (404 410 422)
LATE = {150: 149, 152: 151, 154: 153, 158: 157, 145: 144, 147: 146, 160: 159, 164: 163, 166: 165}      # the same rooms once the Eye of Gola has opened the way (flag 42.6): same map and picture, other things; floor and walls are those of the first room (godot/areas.gd form)
NOLE_LATE = NOLE + list(LATE)
OUT = os.path.join((os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets")), "rooms/dun%d.json")
# corner cell, cells east / south, top of the wall (apex of the picture)
BOX = {n: (7, 7, 14, 14, 112) for n in (0, 3, 4, 8, 9, 10, 16, 17, 19, 20, 24, 25, 27, 30)}
BOX.update({18: (17, 17, 14, 14, 112), 1: (7, 7, 28, 14, 112), 2: (7, 18, 14, 17, 144), 5: (12, 12, 22, 20, 208), 15: (12, 12, 22, 20, 208), 6: (10, 11, 41, 10, 112), 7: (7, 7, 14, 14, 96), 12: (2, 4, 15, 22, 128), 13: (11, 7, 15, 29, 240), 14: (7, 7, 14, 14, 96), 26: (7, 7, 14, 14, 96),
    21: (2, 5, 25, 23, 128), 22: (16, 16, 24, 15, 160), 23: (10, 11, 41, 9, 240), 28: (6, 7, 23, 28, 176), 29: (7, 7, 14, 14, 112), 11: (0, 0, 32, 15, 96)})
CMD = 'Pause MoveTimed TurnCW TurnCCW TurnNE TurnSE TurnSW TurnNW SetDirCW SetDirCCW SetDirNE SetDirSE SetDirSW SetDirNW MakeVisible MakeInvisible B10 MoveRelative GoTo MoveUntilCollision TurnRandom SetDirRandom B16 TurnRandomImm TurnCWImm TurnCCWImm TurnNEImm TurnSEImm TurnSWImm TurnNWImm Freeze Speed1 Speed2 Speed3 Speed4 Turn180 SetDir180 SetDir180Imm FollowJump Jump EnableRotation DisableRotation MoveRandomTime SpecialAI FollowNoJump Loot ShopItem B10b MoveUpRelative MoveDownRelative B16b B33 PlaybackInput ResetPlayback WaitForCondition Pause4s EnableGravity DisableGravity MoveUpTimed MoveDownTimed MoveUpAbs MoveDownAbs HideSprite NudgeUp MoveDownUntilCollision SetFlag WaitFlagSet ClearFlag Hide ShowWhenClear WaitFlagClear B47 SetEntitySpeed ActivateSwitch ResetSwitch MoveToXY MoveToZ ResetToInit TriggerCutscene MoveNoClip RotatePlayer MakeHostile MakeNonHostile EnableWalkBack DisableWalkBack SpecialAnimation MoveUpToInit TileSwap UpdateFacing PrintText B5A SetTarget MoveToTarget RepeatBegin RepeatEnd DecayFlash SpinAppear SpinDisappear PlaySound B63 HiCutscene B65 B66 B67'.split()
TWO = set('Pause MoveTimed B10 MoveRelative GoTo B16 FollowJump SpecialAI FollowNoJump Loot ShopItem B10b MoveUpRelative MoveDownRelative B16b B33 PlaybackInput WaitForCondition MoveUpTimed MoveDownTimed MoveUpAbs MoveDownAbs B47 MoveToZ TriggerCutscene MoveNoClip RotatePlayer SpecialAnimation TileSwap B5A RepeatBegin DecayFlash SpinAppear SpinDisappear PlaySound B63 HiCutscene B65 B66 B67'.split()); THREE = set('MoveRandomTime SetFlag WaitFlagSet ClearFlag WaitFlagClear SetEntitySpeed MoveToXY PrintText'.split())

def program(n):
    """behaviour script n as a list of [command, numbers]; the target of a GoTo is an index of this list"""
    a = 0x9B458 + sum(rom[0x9B058 + i] for i in range(n)); L = rom[0x9B058 + n]; o = []; at = {}; p = 0
    while p < L:
        k = CMD[rom[a + p]] if rom[a + p] < len(CMD) else "Pause"; at[p] = len(o); q = list(rom[a + p + 1:a + p + 5])
        if k == "SetTarget": o.append([k] + q); p += 5
        elif k in THREE: o.append([k, q[0], q[1]]); p += 3
        elif k == "GoTo": o.append([k, p + (q[0] - 256 if q[0] > 127 else q[0])]); p += 2
        elif k in TWO: o.append([k, q[0]]); p += 2
        else: o.append([k]); p += 1
    for c in o:
        if c[0] == "GoTo": c[1] = at.get(c[1], 0)
    return o
def table(a, n):
    o = []
    while not w(a) & 0x8000: o.append((w(a),) + tuple(rom[a + 2:a + n])); a += n
    return o
def pc(a): d = w(a); return a + (d - 65536 if d > 32767 else d)
SEE, ONCE, DOOR, CLEAR, HELD, SWAP = table(0x1A5BA, 4), table(pc(0x1A3DA), 6), table(pc(0x1A448), 4), table(pc(0x1A44E), 4), table(pc(0x1A46E), 4), table(0x50B8, 4)
def dims(gfx):               # half width, height of a sprite's box (GetSpriteDims, table found through its lea)
    a = DIMS
    while rom[a] != 0xFF:
        if rom[a] == gfx: return rom[a + 1], rom[a + 2]
        a += 3
    return 8, 16
def gfx_of(t):
    a = 0x1ABF2
    while True:
        if rom[a + 1] == t: return rom[a]
        a += 2
def _dims_table():           # move.b #$08,d2 / move.b #$10,d3 / lea (pc),a0
    a = rom.index(bytes.fromhex("143c0008163c001041fa"), 0x19000, 0x1A000); return pc(a + 10)
DIMS = _dims_table()
STATS = {}; _q = 0x1B6F0
while rom[_q] != 0xFF: STATS[rom[_q]] = [rom[_q + 1], rom[_q + 4] & 0x7F, rom[_q + 3]]; _q += 6      # health, attack, gold

def things(n):
    out = []; a = 0x1B932 + w(0x1B090 + 2 * n) - 1 if w(0x1B090 + 2 * n) else None; i = 0; first = rom[0x9E78E + n]; k = 0
    while a and w(a) != 0xFFFF:
        b = rom[a:a + 8]; t = b[5]; half, tall = dims(gfx_of(t)) if t < 0xC0 else (8, 16); big = 8 if half >= 12 else 0; speed = (0, 1, 2, 4, 8, 0, 0, 0)[b[2] & 7]; beh = b[7] | (b[4] & 3) << 8; lift = bool(b[2] & 0x40); prog = program(beh)
        e = dict(i=i, type=t, x=((b[0] & 63) - 12) * 16 + 8 + 8 * bool(b[3] & 0x80) + big, y=((b[1] & 63) - 12) * 16 + 8 + 8 * bool(b[3] & 0x40) + big, z=(b[6] & 15) * 16 + 8 * bool(b[6] & 0x40), dir=b[0] >> 6, speed=speed, half=half, tall=tall, foe=bool(b[2] & 0x80), lift=lift, talk=b[4] >> 2 if b[2] & 0x20 else -1,
            fly=bool(b[6] & 0x80) or not speed and prog == [["Pause", 0]] and not lift, hidden=bool(b[6] & 0x20), prog=prog, beh=beh)
        if t == 18: e["chest"] = [rom[0x9EABE + first + k], first + k]; k += 1
        if t in STATS: e["stats"] = STATS[t]
        out.append(e); a += 8; i += 1
    return out
def rules(n):
    """story flags: [entity, [[byte, bit, wanted]...], from here on all] = hidden while all of them are as wanted; switches that stay down"""
    h = [[f[2] & 31, [[f[1] & 127, f[2] >> 5, 0 if f[1] & 128 else 1]], False] for f in SEE if f[0] == n]; h += [[f[2] & 31, [[f[1] & 127, f[2] >> 5, 1 if f[1] & 128 else 0], [f[3] & 127, f[4], 1 if f[3] & 128 else 0]], False] for f in ONCE if f[0] == n]
    h += [[f[2] & 31, [[f[1], f[2] >> 5, 1]], False] for f in DOOR if f[0] == n] + [[f[2] & 31, [[f[1], f[2] >> 5, 1]], True] for f in CLEAR if f[0] == n]; return h, [[f[2] & 31, f[1], f[2] >> 5] for f in HELD if f[0] == n]

# ---- walls of the swamp shrine -------------------------------------------------------------------------------------------------------------------------------------
def elev(n):
    """both back walls straightened: [side][d from the top][t from the corner] -> colour"""
    R = rd.load(ROM, n); g, r, pa, pb, pal = R["planes"]; tp = romrender.tile_cache(g["tiles"]); x0, y0, nx, ny, T = BOX[n]; U0 = 16 * (x0 - y0) + 1184; V0 = 8 * (x0 + y0 + 24) - T
    def at(U, V):
        for pl in (pa, pb):
            t = pl.t.get((U // 8, V // 8))
            if t:
                i = tp(t[0], t[3], t[4])[V % 8][U % 8]
                if i: return pal(t[1], i)
        return (0, 0, 0)
    return {s: [[at(U0 + t if s == "N" else U0 - 1 - t, V0 + t // 2 + d) for t in range(16 * L)] for d in range(T)] for s, L in (("N", nx), ("W", ny))}
def patch(e, c, d, h=8): return [e[d + y][16 * c + x] for y in range(h) for x in range(16)] if 0 <= d and d + h <= len(e) and 16 * c + 16 <= len(e[0]) else None
def same(p, q): return sum(a == b for a, b in zip(p, q)) / len(q) if p and q else 0
_t = {}
def templates():
    if _t: return _t
    E0, E1, E5, E28 = elev(0), elev(1), elev(5), elev(28); L = lambda e, c, ds: [patch(e, c, d) for d in ds]
    for s in "NW": e = E0[s]; _t[s] = dict(H=L(e, 0, (0, 8)) + L(e, 13, (0, 8)), S=[p for c in (0, 13) for p in L(e, c, range(16, 62, 2))], F=L(e, 0, (64, 72)), B=L(e, 1, (0, 8)) + L(e, 3, (0, 8)), A=[patch(e, 6, 18, 12), patch(e, 7, 18, 12)])
    _t["W"]["O"] = [patch(E1["W"], c, 34, 12) for c in (9, 10, 11)]; _t["N"]["O"] = [patch(E5["N"], 2, 34, 12)]; _t["W"]["L"] = [patch(E28["W"], c, d) for c in (15, 16) for d in (24, 32)]; _t["N"]["L"] = [patch(E28["N"], 6, d) for d in (24, 32)]; return _t
isred = lambda p: p[0] > 100 and p[1] < 60 and p[2] < 50; isfire = lambda p: p[0] > 190 and p[1] > 90
def read_walls(n):
    """[[part, numbers]] per side; t in columns of 16 from the corner, z in units above the zero of the map"""
    E = elev(n); T = templates(); out = {}; top = BOX[n][4]
    for s in "NW":
        e = E[s]; R = len(e) // 8; L = len(e[0]) // 16; g = []; parts = []; wins = []; arch = []; torch = []
        for c in range(L):
            col = []
            for r in range(R):
                p = patch(e, c, 8 * r); b = max((max(same(p, q) for q in T[s][k]), k) for k in "HSFBL"); m = [sum(q[i] for q in p) / 128 for i in range(3)]
                col.append(b[1] if b[0] > .72 else "." if sum(m) < 14 else "p" if sum(map(isred, p)) > 12 or m[0] < 90 and abs(m[0] - m[1]) < 16 and m[2] < m[0] * .75 else "?")
            g.append(col)
            for d in range(0, len(e) - 24):
                if (not wins or wins[-1][0] != c or d - wins[-1][1] > 12) and any(same(patch(e, c, d, 12), q) > .8 for q in T[s]["O"]): wins.append([c, d])
                if d % 2 == 0 and c + 1 < L and same(patch(e, c, d, 12), T[s]["A"][0]) > .8 and same(patch(e, c + 1, d, 12), T[s]["A"][1]) > .8: arch.append([c, d - 18])
            f = [y for y in range(len(e)) if sum(isfire(e[y][16 * c + x]) for x in range(16)) >= 2]; runs = []
            for y in f:
                if runs and y - runs[-1][1] < 4: runs[-1][1] = y
                else: runs.append([y, y])
            torch += [[c, a] for a, b in runs if 5 < b - a < 36]
        post = [sum(k in "SHF" for k in col) >= 3 and sum(k in "BL" for k in col) <= 2 for col in g]; c = 0
        torch = [t for t in torch if post[t[0]]]
        for c in range(L):
            if post[c]: parts.append(["post", c, [top - 8 * r - 16 for r in range(R - 1) if g[c][r] == "H" and g[c][r + 1] == "H" and (r == 0 or g[c][r - 1] != "H")], [top - 8 * r - 16 for r in range(R - 1) if g[c][r] == "F" and g[c][r + 1] == "F" and (r == 0 or g[c][r - 1] != "F")]])
        c = 0
        while c < L:                                     # what lies between two posts: rows from the top down, a hidden row takes what its neighbours show
            if post[c]: c += 1; continue
            d = c
            while d + 1 < L and not post[d + 1]: d += 1
            row = []
            for r in range(R): q = [g[k][r] for k in range(c, d + 1)]; row.append("B" if q.count("B") else "L" if q.count("L") * 2 >= len(q) - q.count("?") and q.count("L") else "p" if q.count("p") else "?")
            r = 0; prev = None
            while r < R:
                k, h = ("beam", 2) if r + 1 < R and row[r + 1] == "B" and row[r] in "BL?" else ("slats", 1) if row[r] == "L" else ("field", 1); z1 = top - 8 * r; z0 = z1 - 8 * h
                if prev and prev[0] == k != "beam" and prev[3] == z1: prev[3] = z0
                else: prev = [k, c, d + 1, z0, z1]; parts.append(prev)
                r += h
            c = d + 1
        parts += [["window", c, top - d - 19] for c, d in wins if not post[c]] + [["arch", c, top - d - 80] for c, d in arch] + [["torch", c, top - d - 24] for c, d in torch]
        q4 = []                                          # red cloth: how far it hangs, every 4 units
        for q in range(L * 4):
            runs = []
            for y in range(len(e)):
                if sum(isred(e[y][4 * q + x]) for x in range(4)) >= 1:
                    if runs and y - runs[-1][1] <= 6: runs[-1][1] = y
                    else: runs.append([y, y])
            q4.append([r for r in runs if r[1] - r[0] >= 3])
        done = set()
        for q in range(L * 4):
            for k, (a, b) in enumerate(q4[q]):
                if (q, k) in done or post[q // 4]: continue
                P = [b - a]; done.add((q, k)); u = q + 1
                while u < L * 4 and not post[u // 4]:
                    m = next((j for j, r in enumerate(q4[u]) if abs(r[0] - a) <= 3 and (u, j) not in done), None)
                    if m is None: break
                    P.append(q4[u][m][1] - q4[u][m][0]); done.add((u, m)); u += 1
                if len(P) >= 2 and max(P) > 5: parts.append(["red", 4 * q, 4 * u, top - a, P])
        out[s] = parts
    return out

# ---- the whole room -------------------------------------------------------------------------------------------------------------------------------------------------
def art(tp, planes, x, y, h):
    g, r, pa, pb, pal = planes; U = 16 * (x - y) + 1184; V = 8 * (x + y + 24) - 16 * h; n = 0; tot = [0, 0, 0]
    for dv in range(3, 13, 2):
        k = min(dv, 16 - dv) * 2 - 2
        for du in range(-k + 1, k, 2):
            for pl in (pa, pb):
                X, Y = U + du, V + dv; t = pl.t.get((X // 8, Y // 8)); i = tp(t[0], t[3], t[4])[Y % 8][X % 8] if t else 0
                if i: tot = [a + b for a, b in zip(tot, pal(t[1], i))]; n += 1; break
    if n < 8: return "-"
    a, b, c = [v / n for v in tot]; return "k" if a + b + c < 14 else "w" if a > b * 1.45 and a > c * 2 else "p" if c > b * 1.5 and a > b * 1.2 else "b" if c > a * 1.5 and c > b * 1.12 else "s"
def room(n):
    R = rd.load(ROM, n); C = R["cells"]; tp = romrender.tile_cache(R["planes"][0]["tiles"]); look = {k: art(tp, R["planes"], *k, c["h"]) for k, c in C.items()}; N8 = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]; kind = {}
    for (x, y), c in C.items():                          # single cells follow their neighbours of the same height
        q = [look[(x + a, y + b)] for a, b in N8 if (x + a, y + b) in C and C[(x + a, y + b)]["h"] == c["h"]]; kind[(x, y)] = max(set(q), key=lambda k: (q.count(k), k == look[(x, y)]))
    runs = []
    if n in NOLE_LATE:
        reg = nole_region(n, C); runs = nole_runs(n, C, reg, R["planes"], tp); kind = {}
        most = max([r[4] for r in runs if r[0] in "NW"]); runs = [r[:4] + [min(r[4], most)] + r[5:] for r in runs]; full = C; C = {k: v for k, v in C.items() if k in reg}
        for q in reg:
            C.setdefault(q, dict(h=0, blk=1, ft=0))
            if LATE.get(n, n) in NOLE_BOX and C[q]["h"] >= 8: C[q] = dict(h=0, blk=1, ft=0)      # bits of the drawn wall
            kind[q] = "b" if LATE.get(n, n) in NOLE_BOX and C[q]["blk"] and C[q]["h"] == 0 else nole_kind(n, *q, C[q]["h"])
            if kind[q] == "b" and n not in LATE: C[q] = dict(C[q], blk=0)                               # the raft carries him over it
    cells = [[x, y, c["h"], int(c["blk"]), c["ft"], kind[(x, y)]] for (x, y), c in sorted(C.items())]; G = roomgraph.read(rom); ex = []; A = areas.of(n); box = A.BOX.get(n) or area_box(R["cells"]) if A else BOX.get(n) or cave_box(n, R["cells"]); base = LATE[n] if n in LATE else next((v["room"] for v in G["variants"] if v["variant"] == n and not any(n in (c["r1"], c["r2"]) for c in G["conns"])), n); x0, y0, nx, ny = box[:4]; x1, y1 = x0 + nx - 1, y0 + ny - 1
    for c in G["conns"]:
        for a, b in ((1, 2), (2, 1)):
            if c["r%d" % a] != base: continue
            x, y, to = c["x%d" % a] - 12, c["y%d" % a] - 12, c["r%d" % b]; k = C.get((x, y)); ft = k["ft"] if k else -1; h = k["h"] if k else 0; run = [(x, y)]
            stairs = (c["e1"] | c["e2"]) & 0x30; side = "E" if x > x1 else "S" if y > y1 else ("W" if c["e%d" % a] & 0x24 or (stairs & 0x20) else "N") if ft != 5 else "W" if (c["e1"] | c["e2"]) & 0x4 else "N"
            u = (0, 1) if side in "EW" else (1, 0)
            for sg in (1, -1):
                q = (x + sg * u[0], y + sg * u[1])
                while q in C and C[q]["ft"] == ft and C[q]["h"] == h and len(run) < 4: run.append(q); q = (q[0] + sg * u[0], q[1] + sg * u[1])
            ex.append(dict(to=to, side=side, cells=sorted(run), z=16 * h, stairs=(1 if h > min(v["h"] for v in C.values()) and ft == 5 and any(C.get((x + d, y + e), k)["h"] < h for d, e in ((1, 0), (0, 1))) else -1) if ft == 5 else 0, key=ft in (0x1A,), start=c["e%d" % a]))
    if n in NOLE_LATE: C2 = C; C = full; ex = [e for e in nole_exits(ex, reg) if (LATE.get(n, n), e["to"], e["side"]) not in ((165, 163, "N"), (167, 165, "N"))]; [e.update(side="E", cells=[[37, 9], [37, 10]]) for e in ex if (n, e["to"]) == (167, 168)]; [e.update(z=16 * C2[tuple(e["cells"][0])]["h"]) for e in ex]; box = (*box[:4], max(r[4] for r in runs))
    hide, held = rules(n); fall = next((v for k, v in ((w(a), w(a + 2)) for a in range(0xA1A8, 0xA35A, 4)) if k == n), -1); swap = [[f[1], f[2] & 7] for f in SWAP if f[0] == n]; T = things(n)
    out = dict(runs=runs, props=(A.PROPS if A else PROPS).get(n, []), room=n, style=A.STYLE if A else "swamp" if n < 31 else "nole" if n in NOLE_LATE else "cave", box=list(box), cells=cells, exits=ex, things=T, hide=hide, held=held, fall=fall, unlock=swap, music=R["planes"][1]["music"] & 0x7F if "music" in R["planes"][1] else 0, walls=read_walls(n) if n < 31 and n != 11 else {}, talk={d: {k: v for k, v in q.items() if k in ("lines", "yes", "no") and v} for d, q in room_talk.read(rom, n, None).items() if q["lines"]} if any(e["talk"] >= 0 for e in T) or any(0x11 <= c["ft"] <= 0x18 for c in C.values()) else {})
    if n in NOLE_LATE:
        out.update(base=base, variants=[[k, "42.6"] for k, v in LATE.items() if v == n])
        if n in LATE:                                    # the chests of the first room: the running game shows their content (160: Life Stock), the table has 63 = nothing for these rooms
            own = [t["chest"] for t in things(LATE[n]) if t["type"] == 18]
            for t, q in zip([t for t in T if t["type"] == 18], own): t["chest"] = q
        if n == 160:                                     # over the ball in the pit to the chest: the edge behind it is shut only as long as the pit is open
            for c in cells:
                if (c[0], c[1]) in ((12, 40), (13, 40)): c[3] = 0
    if A:
        out.update(area=areas.name(n), base=base, variants=[[v["variant"], "%d.%d" % (v["flag_byte"], v["flag_bit"])] for v in G["variants"] if v["room"] == n])      # other versions of this room, once the flag is set
        if hasattr(A, "read"): A.read(n, out, R, sys.modules[__name__])
    import rooms as _rooms
    if _rooms.frozen(n, "dun%d.json") and not _rooms.may_write(n, "dun%d.json"): out = _rooms.merge(json.load(open(os.path.join(_rooms.GIT, "dun%d.json" % n))), out)      # our room, the programs of the ROM
    json.dump(out, open(OUT % n, "w")); q = out["walls"]; print("dungeon_room %d: %d cells, %s, exits %s, %d things%s" % (n, len(cells), {s: {k: sum(1 for p in q[s] if p[0] == k) for k in ("post", "beam", "field", "slats", "window", "arch", "torch", "red")} for s in q}, [(e["to"], e["side"], e["z"], e["stairs"]) for e in ex], len(T), " falls to %d" % fall if fall >= 0 else ""))
DR, CU, CA = "sculptures/Dragon_Fire.glb", "lamps/Fire_Cup.glb", "lamps/Cauldron.glb"
PROPS = {5: [[DR, 200, y * 16 + 8, 32, 90] for y in (14, 19, 24, 29)], 15: [[DR, 200, y * 16 + 8, 32, 90] for y in (14, 19, 24, 29)], 2: [[DR, 120, 296, 64, 0], [DR, 328, 296, 64, 0], ["big_things/Fire_Demon.glb", 224, 285, 64, 0, .76], ["shrine_kit/Demon_Emblem.glb", 176, 289, 118, 0], ["shrine_kit/Demon_Emblem.glb", 272, 289, 118, 0]],
         28: [[DR, x * 16 + 8, 120, 48, 0] for x in (8, 11, 23, 26)] + [[CU, x * 16 + 8, 168, 48, 0] for x in (14, 20)] + [[CA, x * 16 + 8, y * 16 + 8, 0, 0] for x in (8, 26) for y in (21, 30)] + [["big_things/Fire_Demon.glb", 280, 108, 64, 0, .95]],
         175: [["cave_kit/Cave_Fall.glb", 184, 449, -11, 0, 1.3], ["cave_kit/Cave_Fall_Small.glb", 241, 412, -11, 90]], 178: [["cave_kit/Cave_Fall.glb", 240, 114, 0, 0]],
         181: []}      # model, x, y, z, turn, size: read on the pictures
OUT_FT = {1: (0, -1), 2: (1, 0), 3: (0, 1), 4: (-1, 0), 0x1A: (-1, 0), 0x15: (-1, 0)}      # floor types of the ways out and where they lead
NOLE_BOX = {163: (10, 14, 21, 43), 165: (5, 5, 15, 22), 167: (9, 8, 38, 14), 168: (8, 8, 49, 12), 169: (8, 8, 49, 12)}
def nole_kind(n, x, y, h):   # s grey stone, e trodden earth, p dark paving, b water
    n = LATE.get(n, n)
    if n in (144, 146, 159, 161, 171, 172): return "e"
    if n == 162: return "s" if h else "e"
    if n == 163: return "p" if y > 28 and x > 12 or x == 20 else "e" if h == 1 and x < 13 and y > 25 or h == 1 and y > 26 else "s"
    return "p" if n in (165, 167, 168, 169) and h <= 1 else "s"
def nole_region(n, C):
    """cells of the room itself: without the drawn walls (blocked, all of the greatest height), without the passages behind the ways out, without what hangs apart"""
    n = LATE.get(n, n)
    if n in NOLE_BOX: a, b, c, d = NOLE_BOX[n]; return {(x, y) for x in range(a, c) for y in range(b, d)}      # rooms on the river: what the map leaves out between the banks is water
    if n == 149: C = {k: v for k, v in C.items() if k[1] > 1}
    hi = max(v["h"] for v in C.values()); W = {k for k, v in C.items() if v["blk"] and v["h"] == hi and hi >= 6}; out = set()
    for (x, y), v in C.items():
        d = OUT_FT.get(v["ft"])
        if d and (x, y) not in W:
            for k in range(1, 4): out.add((x + d[0] * k, y + d[1] * k))
    R = {k for k in C if k not in W and k not in out and C[k]["ft"] not in (0x36, 0x34, 0x33, 0x32, 0x31, 6)}; best = set()
    while R:
        st = [R.pop()]; comp = set(st)
        while st:
            x, y = st.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in R: R.remove(q); comp.add(q); st.append(q)
        best = max(best, comp, key=len)
    return best
def nole_exits(ex, reg):     # the cells of a way out are the last ones inside the room
    out = []
    for e in ex:
        d = {"N": (0, 1), "S": (0, -1), "W": (1, 0), "E": (-1, 0)}[e["side"]]; q = [next(([x + d[0] * k, y + d[1] * k] for k in range(4) if (x + d[0] * k, y + d[1] * k) in reg), None) for x, y in e["cells"]]; q = [c for c in q if c]
        if q: e["cells"] = q; out.append(e)
    return out
def nole_runs(n, C, R, planes, tp):
    """walls along the outline of the room: [side, line (cells), from, to, top (units), pulled in at the start, at the end]; height of the two drawn sides from the picture, the others 72 above the floor"""
    g, r, pa, pb, pal = planes; L = {}
    def top(x, y, side):                                 # first painted point above the foot of the wall at this cell side
        a, b = (x + .5, y) if side == "N" else (x, y + .5); U = int(16 * (a - b) + 1184); V0 = int(8 * (a + b + 24)); z = 0
        for V in range(max(0, V0 - 340), V0):
            for pl in (pa, pb):
                t = pl.t.get((U // 8, V // 8)); i = tp(t[0], t[3], t[4])[V % 8][U % 8] if t else 0
                if i and sum(pal(t[1], i)) > 40: return V0 - V
        return 0
    for (x, y) in sorted(R):
        for side, q in (("N", (x, y - 1)), ("S", (x, y + 1)), ("W", (x - 1, y)), ("E", (x + 1, y))):
            if q not in R: L.setdefault((side, y + (side == "S") if side in "NS" else x + (side == "E")), []).append((x, y))
    out = []
    for (side, line), cs in sorted(L.items()):
        k = 0 if side in "NS" else 1; cs.sort(key=lambda c: c[k]); run = [cs[0]]
        for c in cs[1:] + [None]:
            if c and c[k] == run[-1][k] + 1: run.append(c); continue
            a, b = run[0][k], run[-1][k] + 1; f = 16 * max(C[q]["h"] if q in C else 0 for q in run)
            if side in "NW": t = sorted(top(*q, side) for q in run)[len(run) // 2]; t = max(f + 56, 8 * round(t / 8))
            else: t = f + 72
            ends = []                                    # an end where the wall turns away from the room is pulled back to the corner
            for e, i in ((a, a - 1), (b - 1, b)):
                p = (i, line - (side == "S")) if k == 0 else (line - (side == "E"), i); o = (p[0], p[1] + {"N": -1, "S": 1}.get(side, 0)) if k == 0 else (p[0] + {"W": -1, "E": 1}.get(side, 0), p[1]); ends.append(int(p in R and o in R))
            out.append([side, line, a, b, t] + ends); run = [c]
    return out
def area_box(C):             # until the area says better: all cells that can be walked on
    R = [k for k, v in C.items() if not v["blk"]] or list(C); xs, ys = [k[0] for k in R], [k[1] for k in R]; return min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, 16 * max(v["h"] for v in C.values())
def cave_box(n, C):
    if n in NOLE_LATE: R = nole_region(n, C); xs, ys = [k[0] for k in R], [k[1] for k in R]; return min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1, 16 * max(v["h"] for v in C.values())
    B = {174: (7, 7, 17, 20, 112), 175: (4, 6, 21, 37, 96), 176: (5, 5, 19, 7, 96), 177: (1, 1, 28, 7, 96), 178: (7, 7, 19, 13, 112), 179: (6, 6, 25, 19, 176), 180: (8, 7, 41, 22, 192), 181: (0, 0, 14, 14, 96), 182: (7, 7, 16, 10, 160)}; return B[n]      # width and depth counted on the cell map (user 2026-12-24: 'Raeume noch nicht korrekt': 174 176 179 182 had wrong ones)
if __name__ == "__main__":
    for a in [int(q) for q in sys.argv[1:]] or SWAMP + CAVE: room(a)

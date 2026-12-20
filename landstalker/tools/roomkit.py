#!/usr/bin/env python3
"""roomkit.py -- compose a NEW room from pieces of several game rooms (each piece keeps its own tileset, blocks and palette).

Idea (2026-12-02, nymph village hub, HANDOFF): the own renderer draws from ROM data itself, so one room may mix graphics
of several rooms (Greenmaze forest + the big warp tree + cave entrances).  A recipe is our own data: only room numbers,
cell rectangles and offsets, no game bytes (the pictures come from the player's ROM at run time).

Recipe (JSON): {"ops": [ {"src": ROOM, "rect": [x0, y0, w, h], "to": [dx, dy], "layers": "FGBGHM"}, ... ]}
  every op copies the cells (x0..x0+w-1, y0..y0+h-1) of the source room's FG / BG / height map arrays to (dx + x - x0, dy + y - y0);
  a FG / BG cell with block id 0 is NOT copied (keeps what an earlier op put there) unless "clear": true.
  More ops: {"erase": [x0, y0, w, h], "layers": "FG"};  {"src": R, "sample": [x0, y0, w, h], "fill": [X0, Y0, W, H], "inside": ROOM} (repeat a sample, e.g. grass);
  copy options: "diag": [d0, d1] (only cells with d0 <= x - y <= d1), "skip_dark" (drop all-black blocks), "black_clear" (black void around the piece is
  see-through, near it shaded), "on_top" (wins over both planes), "mirror" (left-right mirror; FG cells shift by (+1, -1)),
  "key": [colour indices] (see-through, e.g. the dirt of an island so roots stand on grass), "rim": R (with black_clear: the piece's outer R px see-through).
  Coordinates are RAM array cells (romroom.arrays: FG / BG / HM all in the same 74 x 74 space, HM already at +12).

Use:  python3 tools/roomkit.py ROM grid ROOM out.png        -- the room with a cell grid + labels every 4 cells (to pick rectangles)
      python3 tools/roomkit.py ROM build RECIPE.json out.png -- draw the composed room
Needs Pillow for the grid labels (~/Project-Friday-Test/hdvenv/bin/python); build works with plain python3."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import romroom, romgfx, romrender

_SWAPS = []   # registered palette swaps: index -> (palette room, remap)
def pal_swap(room, pal_room, remap=None):
    """source id for 'room's pieces drawn in 'pal_room's palette (both rooms must share the tileset; user 2026-12-12: red cave = lilac cave 220 in the
    palette of 522).  remap {colour index: colour index} (optional, json keys may be strings): those colour slots take another slot's colour of the
    new palette (golden / olive earth: the bright green moss slots 6 / 7 of room 492 would shine, user 2026-12-12)."""
    if pal_room is None: return room
    key = (pal_room, tuple(sorted((int(a), int(b)) for a, b in (remap or {}).items())))
    if key not in _SWAPS: _SWAPS.append(key)
    return room | ((_SWAPS.index(key) + 1) << 16)

class Src:
    cache = {}
    @classmethod
    def get(cls, rom, room):
        if room not in cls.cache:   # room >= 0x10000 = palette swap (pal_swap()): the tiles / blocks / arrays of room & 0xFFFF in a registered palette (_SWAPS[(room >> 16) - 1])
            s = cls(); s.room = room; real = room & 0xFFFF
            s.g = romgfx.room_gfx(rom, real)
            if s.g['anim']: s.g['tiles'] = romgfx.apply_anim(s.g['tiles'], rom, s.g['anim'], 0)
            s.arr = romroom.arrays(romroom.decode(rom, real))
            if room >> 16:
                pr, rm = _SWAPS[(room >> 16) - 1]; s.pal0 = [0, 0x0CCC] + romgfx.room_gfx(rom, pr)['pal0'] + [0]
                for a, b in rm: s.pal0[a] = s.pal0[b]
            else: s.pal0 = [0, 0x0CCC] + s.g['pal0'] + [0]
            s.tp = romrender.tile_cache(s.g['tiles'])
            cls.cache[room] = s
        return cls.cache[room]
    def dark(self, blk):
        """True when every pixel of the block is transparent or black"""
        for wd in self.g['blocks'][blk]:
            if (wd >> 13) & 3: return False
            for row in self.tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1):
                for i in row:
                    if i and self.pal0[i]: return False
        return True

def build(rom, recipe):
    """-> {'FG' / 'BG': {(x, y): [(src room, word, black_clear), ...] bottom to top}, 'HM': {(x, y): (src room, word)}}
    black_clear (op option): black pixels of that op count as see-through, so what lies below shows (tree warp rooms stand in a black void);
    on_top (op option): the op's pixels win over both planes (a piece drawn in the other plane of the base room would cover it)."""
    out = {'FG': {}, 'BG': {}, 'HM': {}, 'ops': recipe['ops']}
    for n, op in enumerate(recipe['ops']):
        if 'erase' in op:                                            # {"erase": [x0, y0, w, h], "layers": "FG"}: remove cells of the result
            x0, y0, w, h = op['erase']
            for L in ('FG', 'BG', 'HM'):
                if L in op.get('layers', 'FG'):
                    for y in range(y0, y0 + h):
                        for x in range(x0, x0 + w): out[L].pop((x, y), None)
            continue
        if 'erase_cells' in op:                                      # {"erase_cells": [[x, y], ...], "layers": "FG"}: remove single cells (an object found by tools)
            for L in ('FG', 'BG', 'HM'):
                if L in op.get('layers', 'FG'):
                    for x, y in op['erase_cells']: out[L].pop((x, y), None)
            continue
        if 'cells' in op:                                            # {"src": R, "cells": [[x, y], ...], "to": [dx, dy], "layers": "FG"}: copy single cells (one object, e.g. a pillar)
            s = Src.get(rom, op['src']); dx, dy = op['to']
            for L in ('FG', 'BG'):
                if L not in op.get('layers', 'FG'): continue
                for x, y in op['cells']:
                    v = s.arr[L].get((x, y), 0)
                    if v & 0x3FF: out[L].setdefault((x + dx, y + dy), []).append((op['src'], v, (2 if op.get('on_top') else 0) | (n << 4)))
            continue
        if 'fill' in op:                                             # {"src": R, "sample": [x0, y0, w, h], "fill": [X0, Y0, W, H]}: repeat a sample (grass) over an area
            s = Src.get(rom, op['src']); x0, y0, w, h = op['sample']; X0, Y0, W, H = op['fill']
            for L in ('FG', 'BG', 'HM'):
                if L not in op.get('layers', 'BGHM'): continue
                for Y in range(Y0, Y0 + H):
                    for X in range(X0, X0 + W):
                        v = s.arr[L].get((x0 + (X - X0) % w, y0 + (Y - Y0) % h))
                        if v is None: continue
                        if 'inside' in op:                           # "inside": ROOM = only cells that room has (keeps its outline)
                            r0 = Src.get(rom, op['inside'])
                            if not ((r0.arr['FG'].get((X, Y), 0) | r0.arr['BG'].get((X, Y), 0)) & 0x3FF): continue
                        if L == 'HM': out[L][(X, Y)] = (op['src'], v)
                        elif v & 0x3FF: out[L][(X, Y)] = [(op['src'], v, 0)]
            continue
        s = Src.get(rom, op['src']); x0, y0, w, h = op['rect']; dx, dy = op['to']; lay = op.get('layers', 'FGBGHM')
        for L in ('FG', 'BG', 'HM'):
            if L not in lay: continue
            for y in range(y0, y0 + h):
                for x in range(x0, x0 + w):
                    v = s.arr[L].get((x, y))
                    if v is None: continue
                    if 'diag' in op and not (op['diag'][0] <= x - y <= op['diag'][1]): continue   # optional: only cells with d0 <= x - y <= d1
                    if L != 'HM' and not (v & 0x3FF) and not op.get('clear'): continue
                    if L != 'HM' and op.get('skip_dark') and s.dark(v & 0x3FF): continue      # rooms in a black void (tree warp rooms) draw the void with black blocks
                    k = (dx + x - x0, dy + y - y0)
                    if op.get('mirror'):                             # left-right mirror: cell (x, y) -> (y, x); FG lies one column pair off, so (y + 1, x - 1)
                        k = (dx + y - y0 + (1 if L == 'FG' else 0), dy + x - x0 - (1 if L == 'FG' else 0))
                    if L == 'HM': out[L][k] = (op['src'], v)
                    else: out[L].setdefault(k, []).append((op['src'], v, (1 if op.get('black_clear') else 0) | (2 if op.get('on_top') else 0) | (8 if op.get('mirror') else 0) | (n << 4)))   # a stack: later ops lie on top
    return out

def void_mask(rom, cells, n, R=5):
    """black_clear op n: the black pixels connected to the outside of its own picture = the void around it (see-through);
    black pixels enclosed by the piece (shadows between leaves) stay.  -> {absolute pixel: 1 = far void (see-through), 2 = near the piece (see-through but shaded)}"""
    sub = {L: {k: [(r, v, bc & 10) for r, v, bc in st if bc >> 4 == n] for k, st in cells[L].items()} for L in ('FG', 'BG')}
    sub = {L: {k: st for k, st in d.items() if st} for L, d in sub.items()}
    W, H, rgb, (ox, oy) = render(rom, sub)
    blk = lambda i: rgb[3 * i:3 * i + 3] == b'\0\0\0'
    seen = bytearray(W * H); todo = [i for i in range(W * H) if (i % W in (0, W - 1) or i // W in (0, H - 1)) and blk(i)]
    for i in todo: seen[i] = 1
    while todo:
        i = todo.pop(); x, y = i % W, i // W
        for j in ((i - 1) if x else -1, (i + 1) if x < W - 1 else -1, (i - W) if y else -1, (i + W) if y < H - 1 else -1):
            if j >= 0 and not seen[j] and blk(j): seen[j] = 1; todo.append(j)
    near = bytearray(W * H)                                          # void pixels within R px of the piece = its shade (gaps between leaves)
    for i in range(W * H):
        if not seen[i]: near[i] = 1
    for _ in range(R):
        nxt = bytearray(near)
        for i in range(W * H):
            if near[i]:
                x = i % W
                if x: nxt[i - 1] = 1
                if x < W - 1: nxt[i + 1] = 1
                if i >= W: nxt[i - W] = 1
                if i + W < W * H: nxt[i + W] = 1
        near = nxt
    return {(ox + i % W, oy + i // W): (2 if near[i] else 1) for i in range(W * H) if seen[i]}

def render(rom, cells, backdrop=(0, 0, 0)):
    """picture of FG / BG cell stacks with per-source tiles and palettes; -> (w, h, rgb bytes, origin px)"""
    masks = {}
    for L in ('FG', 'BG'):
        for st in cells[L].values():
            for r, v, bc in st:
                if bc & 1 and (bc >> 4) not in masks: masks[bc >> 4] = None
    ops = cells.get('ops') or []
    for n in masks: masks[n] = void_mask(rom, cells, n, ops[n].get('shade', 0) if n < len(ops) else 0)   # "shade": R = void within R px of the piece darkens what lies below (0 = off)
    rims = {}
    for n in masks:                                                  # "rim": R = piece pixels within R px of the far void become see-through too (shadow ring of an island)
        R = ops[n].get('rim', 0) if n < len(ops) else 0
        if not R: continue
        far = {p for p, v in masks[n].items() if v == 1}; edge = set(far)
        for _ in range(R):
            edge = edge | {(x + dx, y + dy) for x, y in edge for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        rims[n] = edge - far
    ckeys = {n: set(op.get('key') or op.get('el', {}).get('key', [])) for n, op in enumerate(ops) if op.get('key') or op.get('el', {}).get('key')}   # "key": [i, ...] = these colour indices of the op are see-through
    pa, pb = {}, {}
    def put(pl, tc, tr, room, words, bc):
        for k, wd in enumerate(words):
            pl.setdefault((tc + (k & 1), tr + (k >> 1)), []).append((room, wd & 0x7FF, (wd >> 13) & 3, (wd >> 15) & 1, (wd >> 11) & 1, (wd >> 12) & 1, bc))
    for L, pl, C in (('BG', pb, 148), ('FG', pa, 146)):
        for (x, y), stack in cells[L].items():
            for room, v, bc in stack:
                if not v & 0x3FF: continue
                words = Src.get(rom, room).g['blocks'][v & 0x3FF]
                if bc & 8: words = tuple(w ^ 0x800 for w in (words[1], words[0], words[3], words[2]))   # mirrored block: swap the tile columns, flip each tile
                put(pl, 2 * (x - y) + C, x + y, room, words, bc)
    keys = list(pa) + list(pb)
    c0 = min(c for c, r in keys); c1 = max(c for c, r in keys); r0 = min(r for c, r in keys); r1 = max(r for c, r in keys)
    W, H = (c1 - c0 + 1) * 8, (r1 - r0 + 1) * 8
    out = bytearray(bytes(backdrop) * (W * H))
    def top(stack, ix, iy, X, Y):
        shade = None
        for room, t, line, prio, hf, vf, bc in reversed(stack):
            s = Src.get(rom, room); i = s.tp(t, hf, vf)[iy][ix]
            if not i: continue
            n = bc >> 4
            if n < len(ops) and 'mask_at' in ops[n] and masked(ops[n]['el'], X - ops[n]['mask_at'][0], Y - ops[n]['mask_at'][1], rom): continue
            if n in ckeys and i in ckeys[n]: continue
            if n in rims and (X, Y) in rims[n]: continue
            c = s.pal0[i] if line == 0 else None
            if (bc & 1) and c == 0 and (X, Y) in masks[bc >> 4]:
                if masks[bc >> 4][(X, Y)] == 2 and shade is None: shade = prio | (2 if bc & 2 else 0)
                continue
            rgb = romrender.md_to_rgb(c) if c is not None else (255, 0, 255)
            if shade is not None: return (shade, tuple(v // 5 for v in rgb))
            return (prio | (2 if bc & 2 else 0), rgb)
        return 'shade' if shade is not None else None                # shade of a piece over nothing in this plane: darkens the other plane
    for y in range(H):
        Y = r0 * 8 + y; ty, iy = Y // 8, Y % 8
        for x in range(W):
            X = c0 * 8 + x; tc, ix = X // 8, X % 8
            a = pa.get((tc, ty)); b = pb.get((tc, ty))
            a = top(a, ix, iy, X, Y) if a else None; b = top(b, ix, iy, X, Y) if b else None
            dark = a == 'shade' or b == 'shade'
            if a == 'shade': a = None
            if b == 'shade': b = None
            pick = None
            for p in (a if a and a[0] == 3 else None, b if b and b[0] == 3 else None, a if a and a[0] == 2 else None, b if b and b[0] == 2 else None,
                      a if a and a[0] else None, b if b and b[0] else None, a, b):   # on_top ops first (each in the VDP order: A high, B high, A low, B low), then the rest
                if p: pick = p; break
            if pick:
                o = (y * W + x) * 3; out[o:o + 3] = bytes(tuple(v // 5 for v in pick[1]) if dark and not pick[0] & 2 else pick[1])
    return W, H, bytes(out), (c0 * 8, r0 * 8)

def hm_valid(rom, room):
    """the real height map rectangle of a room (cells beyond hm_w / hm_h are buffer padding)"""
    r = romroom.decode(rom, room); return r['hm_w'], r['hm_h']

def extract(rom, room, seed, grow=0, extra_fg=(), extra_bg=(), extra_foot=()):
    """free one element of a room automatically.  seed = a height map cell (romroom.arrays HM coordinates) of the object.
    Footprint = the connected cells that are blocked or higher than the ground around them; ground = most common height of the ring around.
    Picture cells: every footprint cell (hx, hy, h) is drawn by BG / FG cells (hx + 12 - k, hy + 12 - k), k = ground .. h (facts in
    docs/ROOM_EDITOR_PLAN.md); then neighbouring FG / BG cells that are not plain ground are added (crowns hang over), at most `grow` steps.
    -> dict(src, footprint {(dx, dy): word relative to the seed}, ground, fg [cells], bg [cells])"""
    s = Src.get(rom, room); hm = s.arr['HM']; W, H = hm_valid(rom, room)
    ok = lambda c: 0 <= c[0] < W and 0 <= c[1] < H and hm.get(c, 0x4000) != 0x4000
    ht = lambda c: (hm[c] >> 8) & 15
    blocked = lambda c: (hm[c] >> 8) & 0x40
    # ground around the seed: most common height of non-blocked cells within 4
    from collections import Counter
    ring = Counter(ht(c) for c in ((seed[0] + dx, seed[1] + dy) for dx in range(-5, 6) for dy in range(-5, 6)) if ok(c) and not blocked(c))
    g = ring.most_common(1)[0][0] if ring else 0
    same = lambda c: (hm[c] >> 8) & 0x4F == (hm[seed] >> 8) & 0x4F       # footprint = connected cells of the SAME height / blocked state as the seed
    foot, todo = set(), [seed]
    while todo:
        c = todo.pop()
        if c in foot or not ok(c) or not same(c): continue
        foot.add(c); todo += [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
    foot |= set(map(tuple, extra_foot))
    pic = {'FG': set(), 'BG': set()}
    for (hx, hy) in foot:
        for k in range(g, ht((hx, hy)) + 1):
            for L, dy in (('BG', 0), ('FG', -1), ('FG', 0)):
                c = (hx + 12 - k, hy + 12 - k + dy)
                if s.arr[L].get(c, 0) & 0x3FF: pic[L].add(c)
    # crowns hang over: grow FG only, only upwards on screen (row x + y not below the footprint's lowest picture row) and
    # only within the footprint's picture columns +- 1 (x - y); BG stays the footprint's own cells (ground around is not part of an element)
    rows = [x + y for x, y in pic['FG'] | pic['BG']]; cols = [x - y for x, y in pic['FG'] | pic['BG']]
    rmax, cmin, cmax = max(rows), min(cols) - 1, max(cols) + 1
    for _ in range(grow):
        new = set()
        for (x, y) in pic['FG']:
            for d in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if d in pic['FG'] or not s.arr['FG'].get(d, 0) & 0x3FF: continue
                if d[0] + d[1] <= rmax and cmin <= d[0] - d[1] <= cmax: new.add(d)
        pic['FG'] |= new
    pic['FG'] |= set(map(tuple, extra_fg)); pic['BG'] |= set(map(tuple, extra_bg))
    return dict(src=room, seed=list(seed), ground=g, footprint=sorted([c[0] - seed[0], c[1] - seed[1], hm[c]] for c in foot),
                fg=sorted(map(list, pic['FG'])), bg=sorted(map(list, pic['BG'])))

def el_origin(el):
    """top-left pixel of an element's own picture (source room picture coordinates); mask polygons are relative to it"""
    pts = [(8 * (2 * (x - y) + 146), 8 * (x + y)) for x, y in el['fg']] + [(8 * (2 * (x - y) + 148), 8 * (x + y)) for x, y in el['bg']]
    return min(p[0] for p in pts), min(p[1] for p in pts)

def inside(poly, x, y):
    """even-odd test, pixel centre (x + .5, y + .5)"""
    px, py, c = x + .5, y + .5, False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c

_edge_cache = {}
def edge_black(rom, el):
    """el["edge_black"]: black (colour $000) pixels connected to the outside of the element's own picture = room edge / void, not part of it"""
    k = id(el)
    if k not in _edge_cache:
        s = Src.get(rom, el['src']); ox, oy = el_origin(el); m = {}
        for L, C, key in (('FG', 146, 'fg'), ('BG', 148, 'bg')):
            for x, y in el[key]:
                v = s.arr[L].get((x, y), 0) & 0x3FF
                if not v: continue
                for n, wd in enumerate(s.g['blocks'][v]):
                    tc = 2 * (x - y) + C + (n & 1); tr = x + y + (n >> 1); t = s.tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1)
                    for iy in range(8):
                        for ix in range(8):
                            if t[iy][ix]: m[(tc * 8 + ix - ox, tr * 8 + iy - oy)] = s.pal0[t[iy][ix]] if (wd >> 13) & 3 == 0 else 1
        W = max(p[0] for p in m) + 2; H = max(p[1] for p in m) + 2
        free = lambda p: p not in m or m[p] == 0
        seen, todo = set(), [(-1, -1)]
        while todo:
            p = todo.pop()
            if p in seen or not (-1 <= p[0] <= W and -1 <= p[1] <= H) or not free(p): continue
            seen.add(p); todo += [(p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)]
        near = lambda p: any(m.get((p[0] + a, p[1] + b), 0) for a in (-1, 0, 1) for b in (-1, 0, 1))   # black next to a coloured pixel = the outline
        _edge_cache[k] = {p for p in seen if p in m and not near(p)}
    return _edge_cache[k]

_flood_cache = {}
def flood_key(rom, el):
    """el["flood_key"]: [colour indices]: pixels of these indices reached from OUTSIDE the element without crossing other colours
    (e.g. the dirt island around the big tree's roots: the dirt goes, the roots inside their black outlines stay)"""
    k = id(el)
    if k not in _flood_cache:
        s = Src.get(rom, el['src']); ox, oy = el_origin(el); m = {}
        for L, C, key in (('FG', 146, 'fg'), ('BG', 148, 'bg')):
            for x, y in el[key]:
                v = s.arr[L].get((x, y), 0) & 0x3FF
                if not v: continue
                for n, wd in enumerate(s.g['blocks'][v]):
                    tc = 2 * (x - y) + C + (n & 1); tr = x + y + (n >> 1); t = s.tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1)
                    for iy in range(8):
                        for ix in range(8):
                            if t[iy][ix]: m[(tc * 8 + ix - ox, tr * 8 + iy - oy)] = t[iy][ix]
        W = max(p[0] for p in m) + 2; H = max(p[1] for p in m) + 2; keys = set(el['flood_key'])
        inb = lambda p: -1 <= p[0] <= W and -1 <= p[1] <= H
        nb = lambda p: [(p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)]
        void, todo = set(), [(-1, -1)]                               # 1. the black void around the piece (no pixel or colour $000)
        while todo:
            p = todo.pop()
            if p in void or not inb(p) or (p in m and s.pal0[m[p]] != 0): continue
            void.add(p); todo += nb(p)
        seen = set(); todo = [q for p in void for q in nb(p) if q in m and m[q] in keys]   # 2. from there through the key colours only
        while todo:
            p = todo.pop()
            if p in seen or p not in m or m[p] not in keys: continue
            seen.add(p); todo += nb(p)
        gone = seen | void
        specks = set(el.get('flood_specks', []))                     # lone dark dots in the removed area (dirt speckles) go too
        for _ in range(3):
            add = {p for p in m if p not in gone and m[p] in specks and sum(q in gone or q not in m for q in nb(p)) >= 3}
            if not add: break
            gone |= add
        mn = el.get('flood_min', 0)                                  # leftover bits smaller than this many pixels (not touching anything bigger) go too
        if mn:
            rest = {p for p in m if p not in gone}; seen2 = set()
            for p0 in list(rest):
                if p0 in seen2: continue
                comp, st = [], [p0]
                while st:
                    q = st.pop()
                    if q in seen2 or q not in rest: continue
                    seen2.add(q); comp.append(q); st += [(q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
                if len(comp) < mn: gone |= set(comp)
        _flood_cache[k] = {p for p in gone if p in m}
    return _flood_cache[k]

_blob_cache = {}
def blob_keep(rom, el):
    """el["blob"]: f = keep only the 8-connected pixel groups of the element's own picture with at least f x the pixels of the biggest group
    (indoor furniture cut from the FG layer: the piece itself stays, lone wall pictures / candle holders / shelf corners in the same cells go)"""
    k = id(el)
    if k not in _blob_cache:
        s = Src.get(rom, el['src']); ox, oy = el_origin(el); m = set()
        for L, C, key in (('FG', 146, 'fg'),) + ((('BG', 148, 'bg'),) if not el.get('holes') else ()):   # "holes": the groups come from the FG alone
            for x, y in el[key]:
                v = s.arr[L].get((x, y), 0) & 0x3FF
                if not v: continue
                for n, wd in enumerate(s.g['blocks'][v]):
                    tc = 2 * (x - y) + C + (n & 1); tr = x + y + (n >> 1); t = s.tp(wd & 0x7FF, (wd >> 11) & 1, (wd >> 12) & 1)
                    for iy in range(8):
                        for ix in range(8):
                            if t[iy][ix]: m.add((tc * 8 + ix - ox, tr * 8 + iy - oy))
        comps, seen = [], set()
        for p0 in m:
            if p0 in seen: continue
            comp, st = set(), [p0]
            while st:
                q = st.pop()
                if q in seen or q not in m: continue
                seen.add(q); comp.add(q); st += [(q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            comps.append(comp)
        big = max(map(len, comps)) if comps else 0
        keep = set().union(*[c for c in comps if len(c) >= el['blob'] * big]) if comps else set()
        if el.get('holes') and keep:   # el["holes"]: the piece also lies in BG cells (a laid table: pot, bowls; list only the BG cells that are not plain floor): BG pixels inside the convex hull of the kept FG show
            pts = sorted(keep); cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); lo, hi = [], []
            for q in pts:
                while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0: lo.pop()
                lo.append(q)
            for q in reversed(pts):
                while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 0: hi.pop()
                hi.append(q)
            hull = [(x + .5, y + .5) for x, y in lo[:-1] + hi[:-1]]
            x0 = min(p[0] for p in keep); x1 = max(p[0] for p in keep); y0 = min(p[1] for p in keep); y1 = max(p[1] for p in keep)
            keep |= {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if inside(hull, x, y)}
        _blob_cache[k] = keep
    return _blob_cache[k]

def masked(el, lx, ly, rom=None):
    """True = pixel (lx, ly) of the element's own picture is NOT part of it.  el["keep"]: polygons (only pixels inside one stay),
    el["cut"]: polygons (pixels inside are removed); points [x, y] relative to el_origin(); el["edge_black"]: see edge_black(); el["blob"]: see blob_keep()"""
    if el.get('edge_black') and rom is not None and (lx, ly) in edge_black(rom, el): return True
    if el.get('flood_key') and rom is not None and (lx, ly) in flood_key(rom, el): return True
    if el.get('blob') and rom is not None and (lx, ly) not in blob_keep(rom, el): return True
    if el.get('keep') and not any(inside(p, lx, ly) for p in el['keep']): return True
    return any(inside(p, lx, ly) for p in el.get('cut', ()))

def element_cells(rom, el, to=(0, 0), opt=0, cells=None):
    """add one element moved by `to` picture cells to a cells dict (new one if None); its mask goes along as cells['ops'][n]"""
    out = cells if cells is not None else {'FG': {}, 'BG': {}, 'ops': []}
    out.setdefault('ops', []); n = len(out['ops'])
    ox, oy = el_origin(el)
    out['ops'].append({'el': el, 'mask_at': (ox + 16 * (to[0] - to[1]), oy + 8 * (to[0] + to[1]))} if (el.get('keep') or el.get('cut') or el.get('edge_black') or el.get('key') or el.get('flood_key') or el.get('blob')) else {})
    s = Src.get(rom, el['src'])
    for L, key in (('FG', 'fg'), ('BG', 'bg')):
        for x, y in el[key]:
            v = s.arr[L].get((x, y), 0)
            if v & 0x3FF: out[L].setdefault((x + to[0], y + to[1]), []).append((el['src'], v, opt | (n << 4)))
    return out

def show(rom, el, outp, scale=4, bg=(60, 0, 60), ruler=False, nomask=False):
    """the element alone, x scale, on a purple backdrop (purple = nothing drawn) -> png (needs Pillow);
    ruler: a pixel grid every 4 px (lines every 8, numbers every 16) in element coordinates + the mask polygons in yellow / red"""
    from PIL import Image, ImageDraw
    e = dict(el); e.pop('keep', None) if nomask else None; e.pop('cut', None) if nomask else None
    W, H, rgb, (ox, oy) = render(rom, element_cells(rom, e), backdrop=bg)
    im = Image.frombytes('RGB', (W, H), rgb).resize((W * scale, H * scale), Image.NEAREST)
    if ruler:
        ex, ey = el_origin(el); sx, sy = ox - ex, oy - ey                # render origin relative to the element origin
        pad = 28; big = Image.new('RGB', (im.width + pad, im.height + pad), (20, 20, 20)); big.paste(im, (pad, pad)); d = ImageDraw.Draw(big)
        for gx in range(0, W + 1, 4):
            lx = gx + sx; c = (90, 90, 90) if lx % 8 else (160, 160, 160)
            d.line((pad + gx * scale, pad, pad + gx * scale, pad + H * scale), fill=c) if lx % 8 == 0 else None
            if lx % 16 == 0: d.text((pad + gx * scale + 1, 2), str(lx), fill=(255, 255, 255))
        for gy in range(0, H + 1, 4):
            ly = gy + sy
            if ly % 8 == 0: d.line((pad, pad + gy * scale, pad + W * scale, pad + gy * scale), fill=(160, 160, 160))
            if ly % 16 == 0: d.text((1, pad + gy * scale + 1), str(ly), fill=(255, 255, 255))
        for key, col in (('keep', (255, 255, 0)), ('cut', (255, 40, 40))):
            for poly in el.get(key, ()):
                pts = [(pad + (x - sx) * scale, pad + (y - sy) * scale) for x, y in poly]
                d.line(pts + [pts[0]], fill=col, width=2)
        im = big
    im.save(outp)

def lib_load():
    return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'roomkit', 'elements.json')))['elements']

def src_ground(rom, el):
    """ground height around an element's seed in its source room (most common walkable height within 5 cells)"""
    if 'ground' in el: return el['ground']
    from collections import Counter
    s = Src.get(rom, el['src']); hm = s.arr['HM']; W, H = hm_valid(rom, el['src']); sx, sy = el['seed']
    c = Counter((hm[(x, y)] >> 8) & 15 for x in range(sx - 5, sx + 6) for y in range(sy - 5, sy + 6)
                if 0 <= x < W and 0 <= y < H and hm.get((x, y), 0x4000) != 0x4000 and not (hm[(x, y)] >> 8) & 0x40)
    el['ground'] = c.most_common(1)[0][0] if c else 0
    return el['ground']

def build_room(rom, room, lib=None):
    """a room file (roomkit/rooms/*.json) -> cells for render() + height map {(x, y): word} in the room's own floor cells.
    room: {"size": [W, H], "ground": {"src": R, "cell": [x, y]} (one BG block repeated), "forest": [{"el": "pine", "rect": [x0, y0, x1, y1], "step": 1}],
           "place": [{"el": NAME, "at": [x, y]}]}.  Floor cell (x, y) at height 0 = picture cell (x + 12, y + 12); an element whose seed stands on
    ground g in its source moves by (at - seed) - (0 - g) picture cells.  Everything is drawn back to front (x + y of the floor cell)."""
    lib = lib or lib_load(); W, H = room['size']
    cells = {'FG': {}, 'BG': {}, 'ops': [{}]}; hm = {}
    gsrc = Src.get(rom, room['ground']['src']); gword = gsrc.arr['BG'][tuple(room['ground']['cell'])]
    for y in range(H):
        for x in range(W):
            cells['BG'][(x + 12, y + 12)] = [(room['ground']['src'], gword, 0)]; hm[(x, y)] = 0
    items = [(p['el'], tuple(p['at'])) for p in room.get('place', [])]
    for f in room.get('forest', []):
        x0, y0, x1, y1 = f['rect']; st = f.get('step', 1)
        items += [(f.get('el', 'pine'), (x, y)) for y in range(y0, y1 + 1, st) for x in range(x0, x1 + 1, st)]
    items.sort(key=lambda it: (it[1][0] + it[1][1], it[1][0]))
    for name, (ax, ay) in items:
        el = lib[name]
        parts = [(lib[q], (0, 0), 0) if isinstance(q, str) else (lib[q['el']], tuple(q.get('to', (0, 0))), 2 if q.get('on_top') else 0) for q in el['parts']] if 'parts' in el else [(el, (0, 0), 0)]
        g = src_ground(rom, el); sx, sy = el['seed']
        to = (ax - sx + g, ay - sy + g)
        for part, off, opt in parts: element_cells(rom, part, (to[0] + off[0], to[1] + off[1]), opt=opt, cells=cells)   # on_top: wins over both planes
        for dx, dy, w in el.get('footprint', []):
            h = max(((w >> 8) & 15) - g, 0)                         # height above its ground -> above our ground 0
            hm[(ax + dx, ay + dy)] = (w & 0xF0FF) | (h << 8)
    return cells, hm

def grid(rom, room, outp):
    from PIL import Image, ImageDraw
    s = Src.get(rom, room)
    cells = {L: {k: [(room, v, False)] for k, v in s.arr[L].items()} for L in ('FG', 'BG')}
    W, H, rgb, (ox, oy) = render(rom, cells)
    im = Image.frombytes('RGB', (W, H), rgb).resize((W * 2, H * 2), Image.NEAREST); d = ImageDraw.Draw(im)
    for y in range(0, 74, 2):
        for x in range(0, 74, 2):
            px = (8 * (2 * (x - y) + 148) + 8 - ox) * 2; py = (8 * (x + y) + 8 - oy) * 2      # BG cell (x, y): top corner of its floor diamond
            if not (0 <= px < W * 2 and 0 <= py < H * 2): continue
            d.point((px, py), fill=(255, 255, 0))
            if x % 4 == 0 and y % 4 == 0: d.text((px + 2, py - 4), '%d,%d' % (x, y), fill=(255, 255, 255))
    im.save(outp); print('grid of room %d: %s (%d x %d)' % (room, outp, im.size[0], im.size[1]))

if __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read(); cmd = sys.argv[2]
    if cmd == 'grid': grid(rom, int(sys.argv[3]), sys.argv[4])
    elif cmd == 'extract':                                           # roomkit.py ROM extract ROOM HX,HY out.png [GROW]  (prints the element as JSON)
        hx, hy = map(int, sys.argv[4].split(',')); el = extract(rom, int(sys.argv[3]), (hx, hy), grow=int(sys.argv[6]) if len(sys.argv) > 6 else 0)
        show(rom, el, sys.argv[5], ruler=True); print(json.dumps(el))
    elif cmd == 'show':                                              # roomkit.py ROM show NAME out.png [nomask]  (element from roomkit/elements.json, x4 with ruler + mask)
        lib = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'roomkit', 'elements.json')))
        show(rom, lib['elements'][sys.argv[3]], sys.argv[4], ruler=True, nomask=len(sys.argv) > 5)
    elif cmd == 'room':                                              # roomkit.py ROM room ROOMFILE.json out.png  (needs Pillow for nothing; plain png)
        cells, hm = build_room(rom, json.load(open(sys.argv[3])))
        W, H, rgb, _ = render(rom, cells); romrender.png(sys.argv[4], W, H, rgb)
        print('room: %d x %d px -> %s (%d height map cells)' % (W, H, sys.argv[4], len(hm)))
    elif cmd == 'build':
        rec = json.load(open(sys.argv[3])); cells = build(rom, rec)
        W, H, rgb, _ = render(rom, cells); romrender.png(sys.argv[4], W, H, rgb)
        print('composed room: %d x %d px -> %s (%d FG, %d BG, %d HM cells)' % (W, H, sys.argv[4], len(cells['FG']), len(cells['BG']), len(cells['HM'])))

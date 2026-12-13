#!/usr/bin/env python3
"""texmaterial.py ROM OUTMODS --material IMG.png (--surface dirt | --colours 3,4 [--specks 2,13] --lists g0Cp,g0Cs0 | --rooms 424) [--name N] [--scale 4] [--contrast 0.8]
TEXTURE MODS FROM ONE MATERIAL PICTURE (user 2026-12-13: 'ein Material mit Vorgaben waere fuer Modder viel viel besser als 79 Einzelkacheln';
HANDOFF 0a685 / 0a686).  A ground surface (a dirt path) is drawn by Landstalker from dozens of 16 x 16 blocks: plain pieces and many edge pieces where
it meets grass.  This paints ALL of them from one seamless top-down material picture:
- which pixels are the material: palette colours (line 0; the artists drew a surface with fixed colour indices, e.g. dirt = 3 / 4 in the outdoor
  tilesets) plus groups of grain colours not lying mostly among other colours; the surfaces per block list are in tools/texsurfaces.json;
- the material is laid on the GROUND: block pixel (u, v) -> ground (u / 2 + v, v - u / 2); a block's ground origin is (16 x, 16 y) wherever it
  lies, so one ground cell (16 x 16) = one period of the material and every placement of a shared block fits its neighbours;
- the EDGE to the other surface is drawn again at the fine scale: the 1x mask interpolated in the block + a little tileable noise, cut at 0.5;
  fine pixels on the other side take the nearest original pixel of that side, the material gets a soft shadow along the line (the original's
  dark line under the grass); everything else (grass, stones, cliffs) stays original;
- colours: the material is moved to the mean and spread of the original surface colours (x contrast), so it sits in the game's look.
PURE PYTHON (no Pillow: it runs at every start on the players' machines through tools/texmodpack.py, material.json mods): the picture is read
with texmodpack.png_read (8 bit PNG); paint() returns {key: {index: (N, RGBA bytes)}}; the command line writes list sheets OUTMODS/textures/<name>/<key>.png.
ROM-derived output: never commit it."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import romgfx, romrender, texmod, texmodpack

SURFACES = os.path.join(HERE, 'texsurfaces.json')


def surfaces():
    """{surface name: [{"lists": [...], "colours": [...], "specks": [...]}, ...]} (tools/texsurfaces.json)"""
    try: return json.load(open(SURFACES, encoding='utf-8'))['surfaces']
    except (OSError, ValueError, KeyError): return {}


def material_cell(w, h, px, cell, P=256):
    """the picture's centre P x P made seamless (cross-faded with its half-shifted copy), box-scaled to cell x cell -> [[(r, g, b)]]"""
    P = min(P, w, h) & ~1; x0, y0 = (w - P) // 2, (h - P) // 2
    def at(x, y): o = ((y0 + y) * w + x0 + x) * 4; return px[o], px[o + 1], px[o + 2]
    seam = [[None] * P for _ in range(P)]
    for y in range(P):
        for x in range(P):
            wt = math.sqrt(math.sin(math.pi * (x + 0.5) / P) * math.sin(math.pi * (y + 0.5) / P))
            a = at(x, y); b = at((x + P // 2) % P, (y + P // 2) % P)
            seam[y][x] = tuple(a[k] * wt + b[k] * (1 - wt) for k in range(3))
    out = [[None] * cell for _ in range(cell)]
    for y in range(cell):
        ya, yb = y * P // cell, max(y * P // cell + 1, (y + 1) * P // cell)
        for x in range(cell):
            xa, xb = x * P // cell, max(x * P // cell + 1, (x + 1) * P // cell); n = (yb - ya) * (xb - xa); s = [0.0, 0.0, 0.0]
            for yy in range(ya, yb):
                for xx in range(xa, xb):
                    c = seam[yy][xx]; s[0] += c[0]; s[1] += c[1]; s[2] += c[2]
            out[y][x] = (s[0] / n, s[1] / n, s[2] / n)
    return out


def noise(P, seed=7):
    """tileable value noise P x P in about -1..1 (two octaves)"""
    out = [[0.0] * P for _ in range(P)]
    for oct_, amp in ((4, 0.7), (8, 0.3)):
        rnd = random.Random(seed + oct_); g = [[rnd.uniform(-1, 1) for _ in range(oct_)] for _ in range(oct_)]
        for y in range(P):
            for x in range(P):
                fx, fy = x * oct_ / P, y * oct_ / P; ix, iy = int(fx), int(fy); tx, ty = fx - ix, fy - iy
                tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
                a = g[iy % oct_][ix % oct_]; b = g[iy % oct_][(ix + 1) % oct_]; c = g[(iy + 1) % oct_][ix % oct_]; d = g[(iy + 1) % oct_][(ix + 1) % oct_]
                out[y][x] += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty)
    return out


def surface_mask(idx, l0, core_c, speck_c, max_group=12, big_ratio=4.0):   # 1.0 = a pixel of the surface: its colours, plus every group of grain colours not lying mostly among other colours
    def core(x, y): return l0[y][x] and idx[y][x] in core_c
    m = [[1.0 if core(x, y) else 0.0 for x in range(16)] for y in range(16)]; seen = set()
    for y in range(16):
        for x in range(16):
            if (x, y) in seen or not (l0[y][x] and idx[y][x] in speck_c): continue
            grp, st_ = [], [(x, y)]; seen.add((x, y))
            while st_:
                a, c = st_.pop(); grp.append((a, c))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        q = (a + dx, c + dy)
                        if (dx or dy) and 0 <= q[0] < 16 and 0 <= q[1] < 16 and q not in seen and l0[q[1]][q[0]] and idx[q[1]][q[0]] in speck_c: seen.add(q); st_.append(q)
            rim = set((a + dx, c + dy) for a, c in grp for dx in (-1, 0, 1) for dy in (-1, 0, 1)) - set(grp); oc = oo = 0
            for q in rim:
                if 0 <= q[0] < 16 and 0 <= q[1] < 16:
                    if core(*q): oc += 1
                    else: oo += 1
            if oc and ((2 * oc >= oo and len(grp) <= max_group) or oc >= big_ratio * oo):   # small grain groups: mostly beside the surface; big dark areas (worn patches): almost only beside it
                for a, c in grp: m[c][a] = 1.0
    return m


def is_surface(idx, m, min_share=0.0):
    """a block counts as the surface: >= 24 surface pixels (a few are bark or a flower) and at least min_share of its drawn pixels
    (tools/texsurfaces.json 'min_share': where the same colours also shade cliffs, stairs or beams, e.g. Massan's g07 lists)"""
    area = sum(map(sum, m)); drawn = sum(1 for row in idx for c in row if c)
    return area >= 24 and drawn > 0 and area >= min_share * drawn


def paint(rom, picture, keys, core_c, speck_c, N=4, contrast=0.8, L=None, log=print, min_share=0.0, palette_room=None, exclude=None, edge_shadow=True, include=None, shading=0.0, crop=256, shade_r=2):
    """picture = (w, h, RGBA bytes); keys = block list keys -> {key: {block index: (N, 16N x 16N RGBA bytes, colour mask, reference palette, strength per fine pixel)}}:
    colour mask = bit i set for the palette colours the block's surface is drawn with, reference palette = the 13 room colours 2..14 (Mega Drive words)
    the material was matched to (palette_room, else the list's first room); the game tints each block to the palette of the room it shows (LK_TEXMOD v4)"""
    L = L or texmod.lists(rom); cell = 16 * N; mat0 = material_cell(picture[0], picture[1], picture[2], cell, crop); nz = noise(cell); res = {}
    core_c = set(core_c); speck_c = set(speck_c)
    for key in keys:
        if key not in L: log('texmaterial: block list %s is not used by any room (skipped)' % key); continue
        g = romgfx.room_gfx(rom, palette_room if palette_room in L[key]['rooms'] else L[key]['rooms'][0]); tc = romrender.tile_cache(g['tiles'])
        blocks = g['blocks'][:g['primary']] if key.endswith('p') else g['blocks'][g['primary']:]
        prgb = [romrender.md_to_rgb(c) for c in [0, 0x0CCC] + g['pal0'] + [0]]
        pics = []
        for b in blocks:
            idx = [[0] * 16 for _ in range(16)]; l0 = [[False] * 16 for _ in range(16)]
            for k in range(4):
                w = b[k]; pix = tc(w & 0x7FF, (w >> 11) & 1, (w >> 12) & 1)
                for yy in range(8):
                    for xx in range(8): idx[8 * (k >> 1) + yy][8 * (k & 1) + xx] = pix[yy][xx]; l0[8 * (k >> 1) + yy][8 * (k & 1) + xx] = ((w >> 13) & 3) == 0
            pics.append((idx, l0))

        masks = [surface_mask(idx, l0, core_c, speck_c) for idx, l0 in pics]
        orig = [prgb[idx[y][x]] for (idx, l0), m in zip(pics, masks) if is_surface(idx, m, min_share) for y in range(16) for x in range(16) if m[y][x]]
        if not orig: log('texmaterial: %s has no pixels of colours %s' % (key, sorted(core_c))); continue
        def st(px):
            n = len(px); mm = [sum(p[k] for p in px) / n for k in range(3)]; return mm, [max(1e-3, (sum((p[k] - mm[k]) ** 2 for p in px) / n) ** 0.5) for k in range(3)]
        om, od = st(orig); mm, md = st([c for row in mat0 for c in row])
        mt = [[tuple(max(0, min(255, int((c[k] - mm[k]) * od[k] / md[k] * contrast + om[k]))) for k in range(3)) for c in row] for row in mat0]
        def lum(c): return 0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]
        lmean = sum(lum(c) for c in orig) / len(orig)
        out = res.setdefault(key, {})
        for i, (idx, l0) in enumerate(pics):
            m = masks[i]; area = sum(map(sum, m))
            if (not is_surface(idx, m, min_share) and i not in (include or {}).get(key, ())) or i in (exclude or {}).get(key, ()) or not sum(map(sum, m)): continue   # (exclude: blocks measured as no surface, e.g. bridge planks)
            full = area >= 250; buf = bytearray(16 * N * 16 * N * 4); sb = bytearray(16 * N * 16 * N)   # sb: the strength of this surface per fine pixel (merging two materials in one block)
            shade = None
            if shading > 0:   # the ORIGINAL's large light / dark (edges of ledges, worn bands), blurred over 5 x 5 surface pixels, as a factor on the material
                shade = [[1.0] * 16 for _ in range(16)]
                for y in range(16):
                    for x in range(16):
                        sm = n_ = 0.0
                        for dy in range(-shade_r, shade_r + 1):
                            for dx in range(-shade_r, shade_r + 1):
                                a, c = x + dx, y + dy
                                if 0 <= a < 16 and 0 <= c < 16 and m[c][a] and idx[c][a]: sm += lum(prgb[idx[c][a]]); n_ += 1
                        if not n_: continue
                        d = 9   # distance to the nearest pixel that is not the surface (inside the block): the original's shading only along the edges (ledge rims); inside, its per-block pattern would show as a grid
                        for r in range(1, 5):
                            if any(0 <= x + dx < 16 and 0 <= y + dy < 16 and not m[y + dy][x + dx] for dx in range(-r, r + 1) for dy in range(-r, r + 1)): d = r; break
                        wgt = max(0.0, 1.0 - (d - 1) / 4.0)
                        f = sm / n_ / max(lmean, 1.0); shade[y][x] = max(0.55, min(1.6, 1.0 + wgt * shading * (f - 1.0)))
            def other_near(x, y):   # the nearest original pixel of the OTHER surface
                for r in (1, 2, 3):
                    for dy in range(-r, r + 1):
                        for dx in range(-r, r + 1):
                            a, c = x + dx, y + dy
                            if 0 <= a < 16 and 0 <= c < 16 and m[c][a] == 0.0 and idx[c][a] and l0[c][a]: return prgb[idx[c][a]]
                return None
            for fy in range(16 * N):
                for fx in range(16 * N):
                    u, v = (fx + 0.5) / N, (fy + 0.5) / N
                    gx, gy = u / 2 + v, v - u / 2; mx, my = int(gx * N) % cell, int(gy * N) % cell
                    if full: val = 1.0
                    else:
                        px_, py_ = min(max(u - 0.5, 0), 15), min(max(v - 0.5, 0), 15); x0, y0 = int(px_), int(py_); x1, y1 = min(x0 + 1, 15), min(y0 + 1, 15); tx, ty = px_ - x0, py_ - y0
                        val = (m[y0][x0] * (1 - tx) + m[y0][x1] * tx) * (1 - ty) + (m[y1][x0] * (1 - tx) + m[y1][x1] * tx) * ty + 0.16 * nz[my][mx]
                    o = (fy * 16 * N + fx) * 4
                    if val >= 0.5:
                        c = mt[my][mx]
                        if shade:   # bilinear inside the block
                            sx_, sy_ = min(max(u - 0.5, 0), 15), min(max(v - 0.5, 0), 15); a0, b0 = int(sx_), int(sy_); a1, b1 = min(a0 + 1, 15), min(b0 + 1, 15); ta, tb = sx_ - a0, sy_ - b0
                            f = (shade[b0][a0] * (1 - ta) + shade[b0][a1] * ta) * (1 - tb) + (shade[b1][a0] * (1 - ta) + shade[b1][a1] * ta) * tb
                            c = (min(255, int(c[0] * f)), min(255, int(c[1] * f)), min(255, int(c[2] * f)))
                        if val < 0.8 and edge_shadow: f = 0.72 + 0.28 * (val - 0.5) / 0.3; c = (int(c[0] * f), int(c[1] * f), int(c[2] * f))   # soft shadow along the edge (dirt under grass)
                        buf[o:o + 4] = bytes((c[0], c[1], c[2], 255)); sb[o >> 2] = min(255, int(val * 200))
                    elif m[int(v)][int(u)] == 1.0:
                        c = other_near(int(u), int(v))
                        if c: buf[o:o + 4] = bytes((c[0], c[1], c[2], 255)); sb[o >> 2] = max(0, int(val * 200))
            cm = 0
            for y in range(16):
                for x in range(16):
                    if m[y][x]: cm |= 1 << idx[y][x]
            out[i] = (N, bytes(buf), cm & 0x7FFC, list(g['pal0'][:13]), bytes(sb))
        log('texmaterial: %s: %d blocks painted at %dx (colours %s)' % (key, len(out), N, sorted(core_c)))
    return res


def main():
    def arg(name, default=None): return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
    if len(sys.argv) < 3 or '--material' not in sys.argv: print(__doc__); sys.exit(1)
    rom = open(sys.argv[1], 'rb').read(); outm = sys.argv[2]; N = int(arg('--scale', '4')); name = arg('--name', 'material')
    pic = texmodpack.png_read(arg('--material')); L = texmod.lists(rom); jobs = []
    if '--surface' in sys.argv:
        for e in surfaces().get(arg('--surface'), []): jobs.append((e['lists'], e['colours'], e.get('specks', []), e.get('min_share', 0.0)))
    else:
        if '--rooms' in sys.argv:
            keys = []
            for r in arg('--rooms').split(','): e = romgfx.room_gfx(rom, int(r))['entry']; keys += ['g%02Xp' % e[4], 'g%02Xs%d' % (e[4], e[7] >> 5)]
        else: keys = arg('--lists').split(',')
        jobs.append((sorted(set(keys)), [int(v) for v in arg('--colours', '3,4').split(',')], [int(v) for v in arg('--specks', '2,13').split(',') if v], float(arg('--min-share', '0'))))
    dd = os.path.join(outm, 'textures', name); os.makedirs(dd, exist_ok=True); total = 0
    for keys, cc, sc, ms in jobs:
        for key, blocks in paint(rom, pic, keys, cc, sc, N, float(arg('--contrast', '0.8')), L, min_share=ms).items():
            n = max(blocks) + 1; W, H = 256 * N, 16 * N * ((n + 15) // 16); px = bytearray(W * H * 4); B = 16 * N
            for i, (_, buf, _cm, _rp, _sb) in blocks.items():
                bx, by = B * (i % 16), B * (i // 16)
                for y in range(B): px[((by + y) * W + bx) * 4:((by + y) * W + bx + B) * 4] = buf[y * B * 4:(y + 1) * B * 4]
            texmod.png_rgba(os.path.join(dd, key + '.png'), W, H, px); total += len(blocks)
    print('texmaterial: %d blocks -> %s' % (total, dd))


if __name__ == '__main__': main()

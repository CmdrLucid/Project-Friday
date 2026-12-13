#!/usr/bin/env python3
"""texmaterial.py ROM OUTMODS --material IMG --colours 3,4 [--specks 2,13] [--lists g0Cp,g0Cs0 | --rooms 424] [--name erde] [--scale 4]
TEXTURE MODS FROM ONE MATERIAL PICTURE (user 2026-12-13: 'ein Material mit Vorgaben waere fuer Modder viel viel besser als 79 Einzelkacheln';
HANDOFF 0a685).  A ground surface (a dirt path) is drawn by Landstalker from dozens of 16 x 16 blocks: plain pieces and many edge pieces where it
meets grass.  This tool paints ALL of them from one seamless top-down material picture:
- which pixels are the material: palette colours --colours (line 0; the artists drew a surface with fixed colour indices: dirt = 3 / 4 in the
  outdoor tilesets), plus --specks colours lying mostly between them (the dark grains inside the dirt);
- the material is laid on the GROUND: block pixel (u, v) -> ground (u / 2 + v, v - u / 2); a block's ground origin is (16 x, 16 y) wherever it
  lies, so one ground cell (16 x 16) = one period of the material and every placement of a shared block fits its neighbours;
- the EDGE to the other surface is drawn again at the fine scale: the 1x material mask interpolated (in the block) + a little tileable noise,
  cut at 0.5 = a smooth, slightly ragged line instead of pixel steps; fine pixels that fall on the grass side take the colour of the nearest
  original grass pixel, the material gets a slightly darker rim along the line; everything else (grass, stones, cliffs) stays original;
- colours: the material is moved to the mean and spread of the original surface colours (x --contrast, default 0.8), so it sits in the
  game's look and its fades / light (texture mods: the light of the 1x pixel is carried over, tools/patch_texmod.py v3).
Output: OUTMODS/textures/<name>/<key>.png list sheets at --scale (2 / 4), read by tools/texmodpack.py like painted sheets.
Needs Pillow (the remake venv).  ROM-derived output: never commit it."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
import romgfx, romrender, texmod


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def seamless(img, P):
    """the centre P x P of img, cross-faded with its half-shifted copy: tiles without a seam"""
    W, H = img.size; t = img.crop((W // 2 - P // 2, H // 2 - P // 2, W // 2 + P // 2, H // 2 + P // 2)).load()
    out = Image.new('RGB', (P, P)); s = out.load()
    for y in range(P):
        for x in range(P):
            w = math.sqrt(math.sin(math.pi * (x + 0.5) / P) * math.sin(math.pi * (y + 0.5) / P))
            a = t[x, y]; b = t[(x + P // 2) % P, (y + P // 2) % P]
            s[x, y] = tuple(int(a[k] * w + b[k] * (1 - w)) for k in range(3))
    return out


def noise(P, seed=7):
    """tileable value noise P x P in -1..1 (two octaves)"""
    import random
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


def main():
    if len(sys.argv) < 3 or '--material' not in sys.argv: print(__doc__); sys.exit(1)
    rom = open(sys.argv[1], 'rb').read(); outm = sys.argv[2]
    N = int(arg('--scale', '4')); name = arg('--name', 'material'); contrast = float(arg('--contrast', '0.8'))
    core_c = set(int(v) for v in arg('--colours', '3,4').split(',')); speck_c = set(int(v) for v in arg('--specks', '2,13').split(',') if v)
    L = texmod.lists(rom)
    if '--rooms' in sys.argv:
        keys = []
        for r in arg('--rooms').split(','):
            e = romgfx.room_gfx(rom, int(r))['entry']; keys += ['g%02Xp' % e[4], 'g%02Xs%d' % (e[4], e[7] >> 5)]
    else: keys = arg('--lists').split(',')
    keys = sorted(set(keys))
    cell = 16 * N
    mat = seamless(Image.open(arg('--material')).convert('RGB'), 256).resize((cell, cell), Image.LANCZOS)
    nz = noise(cell)
    total = 0
    for key in keys:
        d = L[key]; room = d['rooms'][0]; g = romgfx.room_gfx(rom, room); tc = romrender.tile_cache(g['tiles'])
        blocks = g['blocks'][:g['primary']] if key.endswith('p') else g['blocks'][g['primary']:]
        prgb = [romrender.md_to_rgb(c) for c in [0, 0x0CCC] + g['pal0'] + [0]]
        # 1x pictures of the blocks: colour index + line 0 flag
        pics = []
        for b in blocks:
            idx = [[0] * 16 for _ in range(16)]; l0 = [[False] * 16 for _ in range(16)]
            for k in range(4):
                w = b[k]; pix = tc(w & 0x7FF, (w >> 11) & 1, (w >> 12) & 1)
                for yy in range(8):
                    for xx in range(8): idx[8 * (k >> 1) + yy][8 * (k & 1) + xx] = pix[yy][xx]; l0[8 * (k >> 1) + yy][8 * (k & 1) + xx] = ((w >> 13) & 3) == 0
            pics.append((idx, l0))
        def mask(idx, l0):   # 1.0 = a pixel of the surface: its colours, plus every group of grain colours lying mostly inside it
            def core(x, y): return l0[y][x] and idx[y][x] in core_c
            m = [[1.0 if core(x, y) else 0.0 for x in range(16)] for y in range(16)]
            seen = set()
            for y in range(16):
                for x in range(16):
                    if (x, y) in seen or not (l0[y][x] and idx[y][x] in speck_c): continue
                    grp, st_, out_core, out_other = [], [(x, y)], 0, 0; seen.add((x, y))
                    while st_:   # the connected group of grain pixels (8 neighbours)
                        a, c = st_.pop(); grp.append((a, c))
                        for dx in (-1, 0, 1):
                            for dy in (-1, 0, 1):
                                q = (a + dx, c + dy)
                                if (dx or dy) and 0 <= q[0] < 16 and 0 <= q[1] < 16 and q not in seen:
                                    if l0[q[1]][q[0]] and idx[q[1]][q[0]] in speck_c: seen.add(q); st_.append(q)
                    rim = set((a + dx, c + dy) for a, c in grp for dx in (-1, 0, 1) for dy in (-1, 0, 1)) - set(grp)
                    for q in rim:
                        if 0 <= q[0] < 16 and 0 <= q[1] < 16:
                            if core(*q): out_core += 1
                            else: out_other += 1
                    if out_core and 2 * out_core >= out_other and len(grp) <= 12:   # inside the surface or on its edge (the original's shadow line under the grass); dark pixels mostly among greens stay grass
                        for a, c in grp: m[c][a] = 1.0
            return m
        masks = [mask(idx, l0) for idx, l0 in pics]
        # colour transfer onto the original surface colours of this list (all its pixels, the dark grains too)
        orig = [prgb[idx[y][x]] for (idx, l0), m in zip(pics, masks) if sum(map(sum, m)) >= 24 for y in range(16) for x in range(16) if m[y][x]]
        if not orig: print('texmaterial: %s has no pixels of colours %s' % (key, sorted(core_c))); continue
        def st(px):
            n = len(px); m = [sum(p[k] for p in px) / n for k in range(3)]; return m, [max(1e-3, (sum((p[k] - m[k]) ** 2 for p in px) / n) ** 0.5) for k in range(3)]
        om, od = st(orig); mm, md = st(list(mat.get_flattened_data() if hasattr(mat, 'get_flattened_data') else mat.getdata()))
        mt = mat.copy(); mp = mt.load()
        for y in range(cell):
            for x in range(cell):
                c = mp[x, y]; mp[x, y] = tuple(max(0, min(255, int((c[k] - mm[k]) * od[k] / md[k] * contrast + om[k]))) for k in range(3))
        rows = (len(blocks) + 15) // 16
        sheet = Image.new('RGBA', (256 * N, 16 * N * rows), (0, 0, 0, 0)); sh = sheet.load(); nb = 0
        for i, (idx, l0) in enumerate(pics):
            m = masks[i]
            if sum(map(sum, m)) < 24: continue   # a few such pixels (bark, a flower) are no surface
            full = sum(map(sum, m)) >= 250
            bx, by = 16 * N * (i % 16), 16 * N * (i // 16); nb += 1
            def grass_near(x, y):   # the nearest original pixel of the OTHER surface (the grass side of the edge)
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
                    else:   # the 1x mask interpolated inside the block (pixel centres), + noise along the line
                        px_, py_ = min(max(u - 0.5, 0), 15), min(max(v - 0.5, 0), 15); x0, y0 = int(px_), int(py_); x1, y1 = min(x0 + 1, 15), min(y0 + 1, 15); tx, ty = px_ - x0, py_ - y0
                        val = (m[y0][x0] * (1 - tx) + m[y0][x1] * tx) * (1 - ty) + (m[y1][x0] * (1 - tx) + m[y1][x1] * tx) * ty
                        val += 0.16 * nz[my][mx]
                    x1x, y1x = int(u), int(v)
                    if val >= 0.5:
                        c = mp[mx, my]
                        if val < 0.8: f = 0.72 + 0.28 * (val - 0.5) / 0.3; c = tuple(int(q * f) for q in c)   # a soft shadow along the edge (the original draws a dark line under the grass)
                        sh[bx + fx, by + fy] = (c[0], c[1], c[2], 255)
                    elif m[y1x][x1x] == 1.0:   # the edge moved over a 1x material pixel: grass colour there
                        c = grass_near(x1x, y1x)
                        if c: sh[bx + fx, by + fy] = (c[0], c[1], c[2], 255)
        dd = os.path.join(outm, 'textures', name); os.makedirs(dd, exist_ok=True); sheet.save(os.path.join(dd, key + '.png'))
        print('texmaterial: %s: %d blocks painted at %dx (colours %s, first room %d)' % (key, nb, N, sorted(core_c), room), flush=True); total += nb
    print('texmaterial: %d blocks -> %s' % (total, os.path.join(outm, 'textures', name)))


if __name__ == '__main__': main()

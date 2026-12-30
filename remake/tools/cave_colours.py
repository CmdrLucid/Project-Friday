#!/usr/bin/env python3
"""cave_colours.py : the rock of the mines of Verla in the colours of the drawing (user 2026-12-30: 'die Wand in einer Palette, die besser zum Original passt').
Reads our own cave_kit/cave_crag.png (+ _h, _n) and lays the colours measured in the pictures of the original on it: mine 0,36,36 / 0,72,36 / 108,108,36, hot rooms 72,0,0 / 144,36,36 / 216,108,36, in the same shares (a third, not quite half, a
fifth) and in blotches as drawn, a little lighter because the light of the game takes some away.  -> cave_kit/cave_crag_mine.png, cave_crag_lava.png and their _n.  Needs numpy + Pillow (hdvenv)."""
import os, shutil
import numpy as np
from PIL import Image
A = os.path.join(os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"), "cave_kit")
c = np.asarray(Image.open(os.path.join(A, "cave_crag.png")).convert("RGB")).astype(float) / 255; n = c.shape[0]; lum = c @ np.array((.33, .45, .22)); r = np.random.default_rng(31)
def cloud(cells, seed):      # smooth noise that runs on over the edges
    g = np.random.default_rng(seed).uniform(0, 1, (cells, cells)); y, x = np.mgrid[0:n, 0:n] * cells / n; i, j = y.astype(int), x.astype(int); f = lambda t: t * t * (3 - 2 * t); a, b = f(y - i), f(x - j); q = lambda p, o: g[p % cells, o % cells]
    return (q(i, j) * (1 - b) + q(i, j + 1) * b) * (1 - a) + (q(i + 1, j) * (1 - b) + q(i + 1, j + 1) * b) * a
def rank(v): o = np.empty(v.size); o[np.argsort(v, axis=None)] = np.linspace(0, 1, v.size); return o.reshape(v.shape)
blot = .40 * cloud(7, 1) + .30 * cloud(15, 2) + .20 * cloud(34, 3) + .10 * cloud(80, 4); t = rank(.62 * rank(blot) + .38 * rank(lum)); form = np.clip(lum / np.median(lum), .35, 1.55)
def lay(name, cols, spark):
    stops = [(0, 0), (.24, 0), (.40, 1), (.68, 1), (.84, 2), (.975, 2), (1, 3)]; cols = np.array(cols + [spark], float); xs = [s for s, _ in stops]
    rgb = np.dstack([np.interp(t, xs, [cols[k][i] for _, k in stops]) for i in range(3)]) * (form ** .85)[..., None]
    Image.fromarray(np.clip(rgb, 0, 255).astype("uint8")).save(os.path.join(A, name + ".png")); shutil.copy(os.path.join(A, "cave_crag_n.png"), os.path.join(A, name + "_n.png")); print(name, rgb.mean((0, 1)).round())
lay("cave_crag_mine", [(5, 40, 38), (12, 70, 42), (100, 104, 48)], (150, 154, 120)); lay("cave_crag_lava", [(62, 9, 7), (106, 32, 26), (150, 78, 36)], (176, 140, 100))

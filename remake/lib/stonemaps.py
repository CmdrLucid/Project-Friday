"""stonemaps.py - painted, tileable walls: rounded field stones and bricks with a relief (normal map).  32 x 32 units per picture, use with box(..., grain='z', scale=32)."""
import numpy as np
from gameprop import material
def field_stones(name, col, joint, cell=5.0, seed=1, n=512, spread=0.22, flat=0.75, moss=None, rough=0.95):
    r = np.random.default_rng(seed); m = max(2, round(32 / cell)); mz = max(2, round(32 / (cell * flat))); y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; best = np.full((n, n), 9.0); sec = np.full((n, n), 9.0); who = np.zeros((n, n), int); P = [(i, j, (i + 0.5 + 0.5 * (j % 2) + r.uniform(-spread, spread)) / m, (j + 0.5 + r.uniform(-spread, spread)) / mz) for j in range(mz) for i in range(m)]
    for k, (i, j, px, py) in enumerate(P):
        dx = np.abs(x - px % 1); dx = np.minimum(dx, 1 - dx); dy = np.abs(y - py % 1); dy = np.minimum(dy, 1 - dy); d = ((dx * m) ** 2.6 + (dy * mz) ** 2.6) ** (1 / 2.6); new = d < best; sec = np.where(new, best, np.minimum(sec, d)); who = np.where(new, k, who); best = np.where(new, d, best)
    e = np.clip((sec - best) / 0.34, 0, 1); h = np.sqrt(1 - (1 - e) ** 2); tone = r.uniform(0.78, 1.14, len(P))[who]; tint = r.uniform(-1, 1, (len(P), 3))[who] * 7; g = r.normal(0, 1, (n // 4, n // 4)).repeat(4, 0).repeat(4, 1) * 0.035 + r.normal(0, 0.03, (n, n)); c = (np.array(col, float) + tint) * (tone * (0.80 + 0.28 * h) * (1 + g))[..., None]; w = np.clip(1 - e * 4.5, 0, 1)[..., None]; c = c * (1 - w) + np.array(joint, float) * w
    if moss is not None: q = np.clip((np.sin(x * 12.6 + 2 * np.sin(y * 18.8)) * np.sin(y * 12.6 + 1.5 * np.sin(x * 25.1)) - 0.35) * 1.6, 0, 1)[..., None] * (0.35 + 0.65 * w); c = c * (1 - q * 0.6) + np.array(moss, float) * q * 0.6
    return material(name, c, rough, normal=h * 5.0)
def brickwork(name, col, joint, w=8.0, h=4.0, seed=1, n=512, moss=None, rough=0.95):
    r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] / n * 32; j = (y / h).astype(int); xs = x + (j % 2) * w / 2; i = (xs / w).astype(int) % round(32 / w); u = xs % w; v = y % h; d = np.minimum(np.minimum(u, w - u), np.minimum(v, h - v)); e = np.clip(d / 0.75, 0, 1); hh = np.sqrt(1 - (1 - e) ** 2); T = r.uniform(0.76, 1.16, (round(32 / h), round(32 / w)))[j % round(32 / h), i]; c = np.array(col, float) * (T * (0.84 + 0.2 * hh) * (1 + r.normal(0, 0.04, (n, n))))[..., None]; k = np.clip(1 - d / 0.32, 0, 1)[..., None]; c = c * (1 - k) + np.array(joint, float) * k
    if moss is not None: q = np.clip((np.sin(x * 0.39 + 2 * np.sin(y * 0.59)) * np.sin(y * 0.39 + 1.5 * np.sin(x * 0.79)) - 0.4) * 1.6, 0, 1)[..., None]; c = c * (1 - q * 0.5) + np.array(moss, float) * q * 0.5
    return material(name, c, rough, normal=hh * 4.0)

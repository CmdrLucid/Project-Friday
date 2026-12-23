"""citystone.py - the stone of Mercator (recipes/city_wall.py, dock_buildings.py): small bricks 8 x 4 that run on over every joint (material city_brick, laid on by the place in the world: godot/flow.gd), dressed blocks, tops of field stones."""
import math
import numpy as np
from gameprop import Paint, material
from joinery import own
from stonemaps import field_stones

def brickmap(name, col, tones, seed, n=1024, size=64, w=8.0, h=4.0, dark=(58, 56, 42)):
    """size x size units, running bond, every brick its own tone, rounded edges, a worn corner now and then"""
    r = np.random.default_rng(seed); y, x = (np.mgrid[0:n, 0:n] + .5) / n * size; j = (y / h).astype(int); R, C = round(size / h), round(size / w); off = np.where(j % 2, w / 2, 0); i = ((x + off) / w).astype(int) % C
    def tile(s, k):
        g = np.random.default_rng(k).uniform(-1, 1, (int(size / s),) * 2); m = g.shape[0]; X, Y = x / s, y / s; a_, b_ = X.astype(int), Y.astype(int); f = lambda t: t * t * (3 - 2 * t); a, b = f(X - a_), f(Y - b_); return (g[b_ % m, a_ % m] * (1 - a) + g[b_ % m, (a_ + 1) % m] * a) * (1 - b) + (g[(b_ + 1) % m, a_ % m] * (1 - a) + g[(b_ + 1) % m, (a_ + 1) % m] * a) * b
    N = tile(2, 1) * .5 + tile(1, 2) * .3 + tile(.5, 3) * .2; u = (x + off) % w; v = y % h; wob = .16 * tile(1, 5); d = np.minimum(np.minimum(u, w - u), np.minimum(v, h - v)) + wob; cr = np.hypot(np.minimum(u, w - u), np.minimum(v, h - v)); d = np.minimum(d, cr * .75); e = np.clip((d - .22) / .75, 0, 1); dome = np.sqrt(1 - (1 - e) ** 2)
    T = r.uniform(.80, 1.13, (R, C)); K = r.integers(0, len(tones), (R, C)); base = np.array(tones, float)[K[j, i]]; mixk = r.uniform(0, .55, (R, C))[j, i][..., None]; c = np.array(col, float) * (1 - mixk) + base * mixk; c = c * (T[j, i] * (.74 + .30 * dome) * (1 + .13 * N))[..., None]
    lit = np.clip(np.exp(-((v - (h - .75)) / .35) ** 2) * e, 0, 1)[..., None] * .22; c = c * (1 - lit) + np.array((226, 226, 220), float) * lit; stain = np.clip(tile(16, 7) * .8 + tile(8, 8) * .4, 0, 1)[..., None] * .20; c = c * (1 - stain) + np.array((92, 94, 76), float) * stain
    k = np.clip(1 - e * 3.2, 0, 1)[..., None]; c = c * (1 - k) + np.array(dark, float) * (1 + .3 * N)[..., None] * k; return material(name, c, .92, normal=(dome + .10 * N) * 9.0)
brick = lambda P: own(P, "city_brick", lambda: brickmap("city_brick", (156, 156, 152), ((134, 132, 116), (176, 176, 172), (148, 142, 126), (140, 146, 150)), 91))
rbrick = lambda P: own(P, "city_brick_round", lambda: brickmap("city_brick_round", (166, 166, 162), ((140, 138, 122), (188, 188, 184), (154, 150, 134)), 92, 512, 32))
def block(P):
    def make():
        p = Paint(32, 32, (164, 164, 160), 16, .11, 93); p.c *= (1 + .10 * p.noise(1.3))[..., None]; m = np.clip(p.noise(5) * .9 - .1, 0, 1)[..., None] * .5; p.c = p.c * (1 - m) + np.array((122, 122, 102), float) * m; r = np.random.default_rng(3)
        for k in range(26): x, y = r.uniform(1, 31, 2); p.fill(p.line([(x, y), (x + r.uniform(-2, 2), y + r.uniform(-2, 2))], .12), (110, 108, 96), .1, .6)
        return material("city_block", p.c, .88)
    return own(P, "city_block", make)
topstone = lambda P: own(P, "city_top", lambda: field_stones("city_top", (168, 168, 164), (74, 72, 54), 6.4, 94, n=512, flat=0.95, spread=.26))
shade = lambda P: P.m("shade")
# the same bricks (same joints) where they are always wet: blue green, as drawn at the foot of the storehouses of the docks
wet = lambda P: own(P, "city_brick_wet", lambda: brickmap("city_brick_wet", (98, 124, 134), ((72, 106, 124), (124, 142, 146), (100, 118, 100), (84, 112, 112)), 91, dark=(26, 44, 50)))

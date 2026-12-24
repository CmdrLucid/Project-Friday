"""nolekit.py - building kit of KING NOLE'S CAVE (rooms 144..173, tileset 4; the start of the game walks 148..163), read on the ROM pictures 2026-12-24.
Drawn: walls WITHOUT single stones (that is the waterfall shrine): rough red brown earth and rock with dark hollows, clumps of moss where the light falls; floor calm grey stone with a hint of green and a few pebbles; blocks of
pale grey green rock, their dark sides red brown; the lower ways are trodden red brown earth.  User 2026-12-24: 'Gerade die Wand braucht ... schon eine eigene Textur'.
The relief of a wall is ONE height field, 128 x 128 units, that joins itself on all sides: the mesh is really pushed out by it, the picture and the fine relief come from the same field, so light, moss and form always agree.
Wall space as in cavekit.py: face y = 0 looks to -y, x along, z up."""
import math, os
import numpy as np
from mathutils import Vector as V3, Matrix
import gameprop as G
from joinery import own
from groundkit import tilenoise
from crags import cells2
S, PX = 128, 6; N = S * PX
EARTH = np.array((104., 74, 60)); HOLLOW = np.array((44., 38, 27)); MOSS = np.array((80., 100, 44)); LIGHT = np.array((138., 152, 82)); PALE = np.array((132., 106, 84))
_F = {}
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grid(): q = (np.arange(N) + .5) / PX; X, Y = np.meshgrid(q, q); return X, Y, tilenoise(X, Y, S)

def field(kind):
    """(height 0 .. about 9 units, big part of it alone) of a wall; A humps of rock, B ledges, C earth with deep hollows"""
    if kind in _F: return _F[kind]
    X, Y, t = grid(); wx, wy = (X + 5 * t(18, 31) + 1.6 * t(6, 33)) % S, (Y + 5 * t(18, 32) + 1.6 * t(6, 34)) % S
    dome = lambda s, k, soft=.75: (lambda a, w: (np.sqrt(np.clip(1 - (1 - np.clip(a / soft, 0, 1)) ** 2, 0, 1)), w))(*cells2(wx, wy, S, s, k))
    if kind == "A":
        a, wa = dome(26, 41, 1.0); r1 = 1 - np.abs(t(16, 47)) * 1.5; r2 = 1 - np.abs(t(8, 48)) * 1.4; big = 3.4 * a * (.45 + .8 * wa) + 2.6 * np.clip(r1, 0, 1) ** 1.3 + 1.7 * np.clip(r2, 0, 1) * (.4 + .6 * a) + 1.4 * t(32, 43); c, _ = dome(5.2, 44); fine = .35 * c + .55 * (1 - np.abs(t(3.2, 49))) + .35 * t(2, 45) + .16 * t(.8, 46)
    elif kind == "B":
        n = 9; v = (wy + 3.2 * t(32, 51) + 1.5 * t(11, 52)) / S * n; f = v - np.floor(v); row = np.floor(v).astype(int) % n; r = np.random.default_rng(5).uniform(.5, 1.15, n)[row]; ledge = smooth(f, 0, .16) * (1 - smooth(f, .70, 1.0)); b, wb = dome(13, 53)
        big = 5.0 * ledge * r * (.55 + .55 * wb * b + .25 * t(16, 54)) + 1.4 * b + 1.0 * t(32, 55); c, _ = dome(4.2, 56); fine = .5 * c + .4 * t(2, 57) + .16 * t(.8, 58)
    else:
        a = 1 - np.abs(t(21, 61)) * 1.5; b = 1 - np.abs(t(10, 62)) * 1.4; big = 4.4 * np.clip(a, 0, 1) ** 1.4 + 2.4 * np.clip(b, 0, 1) ** 1.3 * (.4 + .6 * a) + 1.6 * t(32, 63); fine = .8 * (1 - np.abs(t(4, 64))) + .4 * t(1.6, 65) + .2 * t(.8, 66)
    big = big - big.min(); _F[kind] = (big + fine, big, fine); return _F[kind]

def wall_mat(P, kind):
    def make():
        H, big, fine = field(kind); X, Y, t = grid(); up = -np.gradient(big, axis=0) * PX; lo, hi = np.percentile(big, (4, 96)); h = np.clip((big - lo) / (hi - lo), 0, 1)
        lum = (.70 + .42 * h) * (1 + .11 * t(16, 71) + .08 * t(3.2, 72) + .05 * t(.8, 73)); c = EARTH * lum[..., None]; lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + col * np.clip(m, 0, 1)[..., None]
        c = lay(c, .5 * smooth(h, .55, 1) * np.clip(.5 + t(8, 74), 0, 1), PALE); c = lay(c, .88 * (1 - smooth(h, .04, .40)), HOLLOW)
        m = smooth(up * .55 + .55 * t(18, 75) + .30 * t(5, 76) + .35 * h, .38, .95) * smooth(h, .16, .42); blades = 1 + .16 * t(1.0, 77) + .14 * t(.5, 78)                                  # moss: on what looks up, never in the hollows
        c = lay(c, m, MOSS * blades[..., None]); c = lay(c, m * smooth(h + .35 * t(4, 79) + .3 * np.clip(up, -1, 1), .72, 1.25) * .75, LIGHT * blades[..., None])
        return G.material("nole_wall_" + kind, c, .93, normal=(fine * 1.0 + m * (.5 + .35 * t(1.0, 77) + .3 * t(.5, 78))) * 1.5)
    return own(P, "nole_wall_" + kind, make)

def wall(P, L, z0, z1, kind="A", M=Matrix.Identity(4), u0=0.0, step=2.6, close=()):
    """a wall from x 0 to L; close = ('a', 'b') ends that run back to the face (corners, openings)"""
    H = field(kind)[0]; s = wall_mat(P, kind); n, m = max(2, round(L / step)), max(2, round((z1 - z0) / step)); rows = []; uv = []
    at = lambda u, v: float(H[int(v % S * PX) % N, int(u % S * PX) % N])
    for j in range(m + 1):
        z = z0 + (z1 - z0) * j / m; row = []; q = []
        for i in range(n + 1):
            x = L * i / n; u = u0 + x; k = 1.0
            if "a" in close: k = min(k, x / 5)
            if "b" in close: k = min(k, (L - x) / 5)
            row.append(M @ V3((x, -at(u, z) * min(1, k), z))); q.append((u / S, z / S))
        rows.append(row); uv.append(q)
    P.grid(rows, uv, s)

def floor_mat(P):
    """calm grey stone: large worn plates that hardly stand out, a breath of moss in the joints"""
    def make():
        X, Y, t = grid(); a, w = cells2((X + 2 * t(11, 81)) % S, (Y + 2 * t(11, 82)) % S, S, 21, 83); j = 1 - smooth(a, .02, .10); c = np.array((112., 112, 106)) * ((.90 + .18 * w) * (1 + .07 * t(16, 84) + .06 * t(4, 85) + .05 * t(1.0, 86) + .03 * t(.5, 87)))[..., None]
        lay = lambda c, m, col: c * (1 - np.clip(m, 0, 1)[..., None]) + np.array(col, float) * np.clip(m, 0, 1)[..., None]; c = lay(c, .42 * j, (74, 74, 64)); c = lay(c, .55 * smooth(t(13, 88) + .5 * t(4, 89) + .7 * j, .55, 1.3), (98, 112, 62))
        return G.material("nole_floor", c, .92, normal=(smooth(a, 0, .16) * 1.6 + .5 * t(4, 85) + .25 * t(1.0, 86)) * 1.3)
    return own(P, "nole_floor", make)

def block_mat(P):
    """faces of the blocks: pale grey green rock, broken upright"""
    def make():
        X, Y, t = grid(); a, w = cells2((X + 1.5 * t(8, 91)) % S, (Y * .5 + 1.5 * t(8, 92)) % S, S, 8, 93); h = np.sqrt(np.clip(1 - (1 - np.clip(a / .7, 0, 1)) ** 2, 0, 1)); c = np.array((112., 118, 98)) * ((.62 + .46 * h + .16 * (w - .5)) * (1 + .08 * t(5, 94) + .05 * t(1, 95)))[..., None]
        m = np.clip(t(9, 96) * 1.3 + .1, 0, 1)[..., None] * .5; c = c * (1 - m) + np.array((96., 118, 58)) * m; return G.material("nole_block", c, .92, normal=(h * 2.6 + .3 * t(1, 95)) * 1.2)
    return own(P, "nole_block", make)

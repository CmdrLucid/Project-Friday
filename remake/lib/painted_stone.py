"""Tileable relief shared by the Greenmaze room meshes and the terrain paint set.
128 game units per repeat. All fields are sampled bottom to top in Blender UV space.
"""
import numpy as np
import nolekit as K
from crags import cells2

S = K.S


def lay(c, m, col):
    return c + (np.array(col) - c) * np.clip(m, 0, 1)[..., None]


def ground():
    x, y, t = K.grid()
    # Worn planes. Only short fragments of the seams survive under the dust.
    d, w = cells2((x + 1.4 * t(9, 201)) % S, (y + 1.4 * t(10, 202)) % S, S, 21, 203)
    crack = (1 - K.smooth(d, .015, .09)) * K.smooth(t(14, 204), .08, .68)
    dust = 1 + .13 * t(24, 205) + .08 * t(7, 206) + .035 * t(2, 211) + .12 * (K.blur(w, .45) - .5)
    # Small groups of flat embedded chips leave the rest of the path clear.
    a, b = cells2(x, y, S, 2.8, 207)
    chip = K.blur(K.smooth(a, .12, .42) * (b > .73), .16) * K.smooth(t(11, 208), -.32, .55)
    return dust, crack, chip, t(4, 209)


def outcrops(kind):
    """Overlapping shelves of rock. Each has a tilted face, broken corners and a bevel.
    Work in local windows with wrapped indices so the field repeats at the texture boundary."""
    wall = kind == "M"
    rng = np.random.default_rng(411 if wall else 451)
    x, _, t = K.grid()
    bend = 3.6 * t(31, 412) + .55 * t(9, 413)
    shear = 2.4 * t(26, 414) + .46 * t(8, 415)
    h = np.zeros_like(x)
    tone = np.zeros_like(x)
    nx, ny = (5, 7) if wall else (6, 10)
    for j in range(ny):
        for i in range(nx):
            cx, cy = (np.array([i, j]) + rng.uniform(.10, .90, 2)) * S / (nx, ny)
            rx, ry = rng.uniform(.56, 1.04, 2) * S / (nx, ny)
            r = int((max(rx, ry) * 1.45 + 6) * K.PX)
            ix = np.arange(-r, r) + round(cx * K.PX)
            iy = np.arange(-r, r) + round(cy * K.PX)
            box = np.ix_(iy % K.N, ix % K.N)
            dx = (ix[None, :] + .5) / K.PX - cx + shear[box]
            dy = (iy[:, None] + .5) / K.PX - cy + bend[box]
            u = (dx + rng.uniform(-.45, .45) * dy) / rx
            v = (dy - rng.uniform(-.16, .32) * dx) / ry
            a, b = np.abs(u), np.abs(v)
            cut = rng.uniform(1.13, 1.66) - a - b
            rim = np.minimum(np.minimum(1 - a, 1 - b), cut)
            plane = rng.uniform(2.9, 5.2) + rng.uniform(-1.3, 1.3) * u - rng.uniform(-.6, 1.4) * v
            relief = np.minimum(plane, np.minimum(rim * 12, 1.55 + rim * 5.8))
            tone[box] = np.where(relief > h[box], rng.uniform(-1, 1), tone[box])
            h[box] = np.maximum(h[box], relief)
    return K.blur(h, .35 if wall else .29), K.blur(tone, .35)


_R = {}
def crag(kind):
    if kind not in _R:
        h, tone = outcrops(kind)
        _, _, t = K.grid()
        # A second, smaller set of breaks interrupts long smooth slopes.
        fine = np.tile(np.roll(h[::2, ::2], (37, 173), axis=(0, 1)), (2, 2))
        h = .83 * h + .24 * fine
        up = (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) * (.5 * K.PX)
        hollow = np.clip(K.blur(h, 3.8) - h, 0, 2.5)
        # A soft painted edge on upward planes. Moss collects on shelves, away from deep cuts.
        light = 1 + .135 * tone + .07 * t(18, 431) + .035 * t(4, 434) + .16 * np.clip(up, -.9, 1) - .16 * hollow
        moss = K.smooth(1.05 * up + .67 * t(18, 432) + .35 * t(4, 433), .45, .90) * K.smooth(h, 1, 2.8)
        _R[kind] = dict(mesh=np.clip(h / 5.7, 0, 1), h=h, light=light, moss=moss)
    return _R[kind]

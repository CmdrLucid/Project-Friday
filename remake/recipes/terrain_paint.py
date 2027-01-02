"""Shared terrain textures for existing models. Build with tools/build_asset.py terrain_paint.
Each palette has its own paint. Relief maps are shared within a family.
"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
import nolekit as K
from crags import cells2
from painted_stone import crag, ground, lay

G.start()
x, y, noise = K.grid()


def half(a):
    # Filter before sampling. Four pixels per game unit at the normal camera scale.
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) * .25


def paint(name, colour, relief=None):
    normal = None if relief is None else half(relief) * (K.PX / 2)
    G.material(name, half(colour), .94, normal=normal)
    print("PROP", name, colour.mean((0, 1)).round())


def rock(name, kind, base, shade, edge, vein=None, normal=False):
    r = crag(kind)
    c = lay(np.array(base), 1 - K.smooth(r["h"], .2, 3.45), shade)
    if vein:
        # Keep the green veins of Kazalt.
        colour = K.smooth(noise(21, 82) + .4 * noise(6, 83), -.3, .72)
        c = lay(c, .72 * colour, vein)
    c = lay(c, r["moss"], edge)
    paint(name, c * r["light"][..., None], r["h"] * .62 if normal else None)


# Wide strata in cave walls. Smaller breaks at the sides of paths.
rock("cave", "M", (68, 91, 83), (34, 49, 48), (93, 123, 75), normal=True)
rock("mine", "M", (32, 75, 55), (10, 39, 38), (103, 114, 55))
rock("lava", "M", (111, 40, 26), (60, 16, 20), (168, 89, 46))
rock("rust", "M", (101, 73, 54), (54, 35, 29), (110, 123, 55))
rock("kaz", "M", (107, 108, 57), (49, 68, 40), (157, 167, 95), (80, 105, 61))
rock("moss_rock", "M", (39, 70, 46), (9, 38, 38), (106, 110, 66))      # the thieves' hideout: teal shadow, green, olive gold moss (measured)
rock("well_rock", "M", (47, 62, 45), (8, 34, 34), (92, 138, 100))      # the well of Destel: teal and brown rock, pale mint moss
rock("olive_rock", "M", (54, 64, 14), (28, 28, 8), (116, 120, 34))      # 532
rock("ledge", "F", (75, 97, 88), (36, 58, 59), (80, 119, 68), normal=True)
rock("blue", "F", (47, 66, 87), (27, 38, 58), (61, 93, 94))
rock("ochre", "F", (96, 84, 57), (48, 42, 30), (116, 117, 68))
rock("brick_red", "F", (130, 68, 48), (70, 32, 24), (163, 91, 54))
rock("pale", "F", (117, 121, 102), (64, 69, 54), (136, 144, 106))

dust, crack, chip, fine = ground()
for name, base, fleck in [
    ("earth", (128, 105, 66), (176, 150, 100)),
    ("rose", (157, 87, 76), (209, 137, 94)),
    ("clay", (105, 75, 60), (155, 119, 84)),
    ("marl", (109, 112, 103), (146, 147, 126)),
]:
    c = dust[..., None] * base
    c = lay(c, .5 * crack, np.array(base) * .5)
    c = lay(c, .56 * chip, fleck)
    paint(name, c, .19 * chip - .14 * crack + .1 * fine if name == "earth" else None)

# Ground of the thieves' hideout (192 196 197 207): bare mossy earth, dark green with olive and teal grains as drawn. Clay in a green tone looked like a lawn with clover (user 2027-01-02).
grain = K.smooth(noise(.9, 131) + .55 * noise(2.1, 132), .55, 1.25)
damp = K.smooth(noise(12, 133) + .5 * noise(4, 134), -.1, .95)
c = dust[..., None] * np.array((42, 70, 43))
c = lay(c, .62 * damp, (21, 50, 42))
c = lay(c, .50 * grain, (103, 104, 68))
c = lay(c, .5 * crack, (14, 30, 24))
c = lay(c, .30 * chip, (84, 88, 62))
paint("moss_earth", c)

# The shrines retain their separate flags and mossy seams. Let some joints wear away.
d, tone = cells2((x + 2.1 * noise(13, 91)) % K.S, (y + 1.8 * noise(9, 92)) % K.S, K.S, 23, 93)
seam = (1 - K.smooth(d, .015, .118)) * (.65 + .33 * noise(17, 94))
rim = K.smooth(d, .025, .10) * (1 - K.smooth(d, .10, .24))
moss = K.smooth(noise(14, 95) + .35 * noise(4, 96) + .16 * noise(1.7, 97) + seam, .42, 1.10)
for name, base, green in [("flags", (77, 105, 94), (55, 96, 51)), ("well", (51, 72, 94), (52, 86, 73))]:
    c = (1 + .19 * (K.blur(tone, .36) - .5) + .115 * rim + .68 * (dust - 1) + .038 * fine + .09 * chip)[..., None] * base
    c = lay(c, .74 * moss, green) * (1 - .34 * seam)[..., None]
    paint(name, c, .18 * rim - .58 * seam + .15 * fine if name == "flags" else None)

# The waterfall shrine (user 2027-01-02: "die Bodentextur passt generell noch nicht"): the original has no great flags but cobbles, small round stones with dark joints and moss between them:
# the floor 72,108,108 on 0,36,36 with 36,72,36, the upright faces the same stones paler, 108,144,180 and 216,216,216 (measured)
def packed(seed, sizes):       # stones of very different size thrown together, the great ones first, the small ones into the gaps (the drawing unrolled: six or seven to a field of 16, 3 to 7 units; user: "unterschiedlich grosse Trittsteine")
    g = np.random.default_rng(seed); C = np.zeros((0, 3)); n_ = x.shape[0]; F1 = np.full(x.shape, 99.); F2 = np.full(x.shape, 99.); U = np.ones(x.shape); W = np.zeros(x.shape)
    for lo, hi, tries in sizes:
        for _ in range(tries):
            p, r = g.uniform(0, K.S, 2), g.uniform(lo, hi)
            if len(C):
                q = np.abs(C[:, :2] - p); q = np.minimum(q, K.S - q)
                if (np.hypot(q[:, 0], q[:, 1]) < C[:, 2] + r + .18).any(): continue
            C = np.vstack((C, (*p, r)))
    for px_, py_, r in C:
        w = int((r + 4.5) * K.PX); i = (np.arange(-w, w + 1) + int(px_ * K.PX)) % n_; j = (np.arange(-w, w + 1) + int(py_ * K.PX)) % n_; I_ = np.ix_(j, i); t = np.arange(-w, w + 1) / K.PX; X, Y = np.meshgrid(t, t)
        a_ = g.uniform(0, 3.1416); k_ = g.uniform(1.0, 1.22); u, v = (X * np.cos(a_) + Y * np.sin(a_)) / k_, (Y * np.cos(a_) - X * np.sin(a_)) * k_; an = np.arctan2(v, u); rr = np.hypot(u, v) * (1 + .055 * np.cos(3 * an + a_ * 5) + .035 * np.cos(5 * an + a_ * 9)); d_ = rr - r      # no circle: a little long, a little uneven
        f1, f2 = F1[I_], F2[I_]; new = d_ < f1; F2[I_] = np.where(new, f1, np.minimum(f2, d_)); U[I_] = np.where(new, rr / r, U[I_]); W[I_] = np.where(new, g.uniform(), W[I_]); F1[I_] = np.where(new, d_, f1)
    return F1, F2 - F1, U, W, C
f, d, far, tone, stones = packed(143, ((3.9, 4.7, 240), (2.9, 3.6, 1200), (2.0, 2.5, 4000), (1.3, 1.6, 2500)))
body = (1 - K.smooth(f, .25, 1.25)) * K.smooth(d, .10, 1.05); joint = 1 - body; dome = body * np.sqrt(np.clip(1 - (far / 1.35) ** 2, 0, 1))
print("PROP stones to a field of 16:", round(len(stones) / 64, 1))
green = K.smooth(noise(19, 144) + .5 * noise(6, 145) + .22 * noise(1.9, 146), .20, .95)
# calm, as painted wood: the joints only a darker shade of the stones, the stones nearly alike, the ground dark and green, the upright faces clearly paler (user: "wirkt furchtbar unruhig": black joints and stones of every brightness on all faces alike gave the eye no hold)
for name, base, light, moss_c, much, seam_c, deep_ in [("cobble", (58, 84, 74), (72, 100, 88), (46, 80, 48), .50, (36, 58, 52), .80), ("cobble_pale", (112, 128, 126), (136, 152, 150), (84, 108, 80), .30, (66, 84, 84), .85)]:
    c = (.95 + .10 * tone + .02 * fine)[..., None] * np.array(base, float)
    c = lay(c, .55 * K.smooth(dome, .55, 1.0), light)
    c = lay(c, much * green, moss_c)
    c = lay(c, deep_ * joint, seam_c)
    paint(name, c, .85 * dome + .05 * fine if name == "cobble" else None)

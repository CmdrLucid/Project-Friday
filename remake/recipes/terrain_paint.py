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

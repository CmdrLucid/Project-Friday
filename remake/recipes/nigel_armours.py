"""CHROME BREAST, SHELL BREAST, HYPER BREAST (items 10, 11, 12): the three better harnesses after the iron one, all on Nigel's body.   python3 remake/tools/build_asset.py nigel_armours   (ONLY=Shell_Breast)
User 2026-12-23: 'kannst du die uebrigen Ruestungen fuer ihn auch gleich machen'.  Read on the item icons (graphic $23) and on the two colours his own sprite gets with each (ArmourPalSwaps $007918):
chrome = two polished bands crossed over sunk fields, a round boss below; shell = one golden plate in a silver frame, pointed below; hyper = its brother in polished green with round lines and violet joints.
The middle line of the icons runs from the neck down to the RIGHT (keel of shell and hyper, boss of chrome lie on it): what lies on it is in the middle of the chest and there only once."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
G.start(); G.SMALL = True
from bodyplate import *
ONLY = os.environ.get("ONLY", ""); objs = []
def silver(P): return plain(P, "arm_silver", (168, 177, 193), .24, .75, .025, 21, size=8)
def bright(P): return plain(P, "arm_bright", (196, 203, 215), .20, .75, .02, 22)
def dark(P): return plain(P, "plate_inside", (62, 66, 76), .6, .2, .05, 10)
def brass_(P): return plain(P, "plate_brass", (214, 164, 62), .3, .45, .05, 11)
def violet(P): return plain(P, "arm_violet", (66, 44, 128), .3, .4, .05, 23)
def kite(P, top, tip, side, wide_, slot, lift=.16, ridge=.20): panel(P, [top, ((top[0] + tip[0]) / 2 * .4 + side * .6 - wide_ + (0 if side else 0), top[1] * .62 + tip[1] * .38), tip, ((top[0] + tip[0]) / 2 * .4 + side * .6 + wide_, top[1] * .62 + tip[1] * .38)], slot, lift, 0, 4, (top[0] * .62 + tip[0] * .38, top[1] * .62 + tip[1] * .38), ridge=ridge)

def chrome():
    """two broad polished bands crossed over the chest from the shoulders to the waist, sunk darker fields between them with violet shadows, a round boss in the lower one, bright knobs at the waist
    (first try with chased scrolls: read wrongly)"""
    P = Piece("Chrome_Breast", 4); b, v = bright(P), violet(P); f = plain(P, "arm_field", (84, 97, 128), .28, .6, .03, 24, size=8); s = plain(P, "arm_chrome", (160, 169, 186), .20, .75, .025, 25, size=8)
    front, back = plates(P, f, b, dark(P), False); waist(P, s, b)
    H = lambda u, d: (top_front(u) - d - LOW) / (top_front(u) - LOW)
    def strip(A, B, n, flip):                           # raised frame along the edge of the plate
        rows = [[front(*(tuple(x + (y - x) * t for x, y in zip(A(k / n), B(k / n)))), o) for k in range(n + 1)] for t, o in ((0, .02), (.10, .10), (.5, .13), (.90, .10), (1, -.02))]; P.grid(rows, [[(k / n * 3, t) for k in range(n + 1)] for t in (0, .1, .5, .9, 1)], b, flip)
    for sg in (1, -1): strip(lambda k: (sg * .985, .02 + .95 * k), lambda k: (sg * .83, .02 + .95 * k), 14, sg < 0)
    strip(lambda k: (-.86 + 1.72 * k, H(-.86 + 1.72 * k, .03)), lambda k: (-.86 + 1.72 * k, H(-.86 + 1.72 * k, .36)), 26, False); strip(lambda k: (-.97 + 1.94 * k, .01), lambda k: (-.97 + 1.94 * k, .13), 26, True)
    way = lambda sg: [(sg * 2.22, 19.50), (sg * 1.12, 18.62), (0, 17.92), (-sg * 1.45, 17.02), (-sg * 2.98, 16.14)]
    for sg in (1, -1): ribbon(P, way(sg), .84, v, .045)      # violet shadow under both bands, seen as a fine line beside them
    for sg, h in ((-1, .13), (1, .19)): ribbon(P, way(sg), .64, b, h)
    c = (0, 16.78); panel(P, circle(c, .62, 28), v, .055, .02, 2, c); wire(P, circle(c, .60, 28), .06, b, .07, True, 1); panel(P, circle(c, .47, 28), b, .07, .30, 7, c)
    for sg in (1, -1): panel(P, circle((sg * 2.90, 16.20), .27, 22), b, .24, .10, 4)
    straps(P, front, back, b, 1.12); return finish(P, "Chrome_Breast")

# Shell and hyper: ONE smooth plate in colour, up to the straps, as the iron one is one plate of steel: high flat neck, hard narrow edge, a fine ridge down the middle, silver round it.
# What the user turned down on the way (2026-12-23): ribbed scallop 'geht gar nicht'; soft vaulted fields with a deep scoop 'sieht nach BH aus statt nach Ruestung'; a ball in the middle = too little colour;
# colour only below a silver breast 'muessen in den oberen Bereich noch mit reingehen'; overlapping segments 'mir gefaellt die Unterteilung nicht', it shall be 'wirklich eine Flaeche'.
def one_plate(P, slot, lip, foot, neck, reach=.87, lift=.07, ridge=.11):
    A, B = field_(reach, foot, neck, 24), field_(reach - .025, lambda u: foot(u) + .07, lambda u: neck(u) - .07, 24)
    bevel(P, lip, A, B, .03, lift + .035); table(P, slot, reach - .025, lambda u: foot(u) + .07, lambda u: neck(u) - .07, lift + .035, .03, ridge, 44, 26)

def shell_():
    """golden plate in a silver frame, below running to a point with a silver keel"""
    P = Piece("Shell_Breast", 5); s, b = silver(P), bright(P)
    def gold_map():
        p = Paint(16, 16, (238, 184, 40), 16, .02, 31); g = np.clip(p.y / 16, 0, 1)[..., None]; p.c = (np.array((252, 208, 70), float) * (1 - g) + np.array((206, 132, 32), float) * g) * (1 + .03 * p.noise(2.5))[..., None]; return material("arm_shell", p.c, .19, .5)
    gold = own(P, "arm_shell", gold_map); lip = plain(P, "arm_shell_rim", (255, 222, 110), .16, .5, .03, 33)
    low = lambda u: mix(14.72, 16.02, S(abs(u) / .60) ** .8); front, back = plates(P, s, b, dark(P), False, top_high, low); waist(P, s, b)
    foot, neck = (lambda u: low(u) + .30), (lambda u: top_high(u) - .30); one_plate(P, gold, lip, foot, neck, ridge=.15); around(P, field_(.895, lambda u: low(u) + .21, lambda u: top_high(u) - .21, 24), .065, b, .06)
    keel = [(0, 16.30), (-.17, 15.90), (-.27, 15.30), (-.10, 14.72), (0, 14.42), (.10, 14.72), (.27, 15.30), (.17, 15.90)]; panel(P, keel, b, .28, .02, 4, (0, 15.35), ridge=.22)
    straps(P, front, back, b, 1.0); return finish(P, "Shell_Breast")

def hyper():
    """its brother in polished green, all lines round: a violet joint between the green and the silver, a small square stone at the neck, a silver claw below"""
    P = Piece("Hyper_Breast", 6); s, b, v = silver(P), bright(P), violet(P)
    def glass(name, a, z, glow): p = Paint(16, 16, a, 16, .02, 41); g = np.clip(p.y / 16, 0, 1)[..., None]; p.c = np.array(a, float) * (1 - g) + np.array(z, float) * g; m = material(name, p.c, .08, .25); e = m.node_tree.nodes["Principled BSDF"]; e.inputs["Emission Color"].default_value = (.03, .42, .05, 1); e.inputs["Emission Strength"].default_value = glow; return m
    green = own(P, "arm_green", lambda: glass("arm_green", (92, 230, 70), (16, 132, 50), .18)); lip = own(P, "arm_green_lip", lambda: glass("arm_green_lip", (150, 250, 116), (70, 206, 84), .22))
    front, back = plates(P, s, b, dark(P), False, top_high); waist(P, s, b, v); arc = lambda z, d: (lambda u: z + d * (1 - math.sqrt(max(0.0, 1 - min(1, abs(u) * .97) ** 2.3)))); foot = arc(16.02, 1.05); neck = lambda u: top_high(u) - .40 - .12 * abs(u) ** 6
    around(P, field_(.95, lambda u: foot(u) - .22, lambda u: neck(u) + .20, 24), .07, b, .06); table(P, v, .935, lambda u: foot(u) - .19, lambda u: neck(u) + .17, .05, .0, 0, 40, 16); one_plate(P, green, lip, foot, neck, .86, .10, .08)
    keel = [(0, 16.72), (-.20, 16.28), (-.27, 15.60), (-.10, 14.84), (0, 14.45), (.10, 14.84), (.27, 15.60), (.20, 16.28)]; panel(P, keel, b, .30, .02, 4, (0, 15.7), ridge=.20)
    q = (0, 18.90); sq = lambda k: rounded([(-k, q[1] - k), (k, q[1] - k), (k, q[1] + k), (-k, q[1] + k)], 1); panel(P, sq(.25), b, .20, .03, 2, q); panel(P, sq(.18), green, .25, .12, 3, q, lambda x, z: (.5, .8))
    straps(P, front, back, b, 1.0); return finish(P, "Hyper_Breast")

for n, f in (("Chrome_Breast", chrome), ("Shell_Breast", shell_), ("Hyper_Breast", hyper)):
    if not ONLY or n in ONLY.split(","): objs.append(f())
for k, o in enumerate(objs): o.location.x = k * 26
G.group_sheet(objs, "probe", 40.0 if len(objs) == 1 else 92.0, (1900, 800), ((20, 14),), samples=24)

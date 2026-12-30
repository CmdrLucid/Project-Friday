#!/usr/bin/env python3
"""cavern.py ROOM ..   -- a great cave round the rooms of a shrine instead of a black nothing (user 2026-12-25: 'die Dungeons sind eher langweilig .. im Vergleich zu draussen .. sollte atmosphaerisch sein'; trial: waterfall shrine 174 .. 182).
The floor of the room stays the approved model (stone slabs), every cell of the map keeps its height.  Round it: a lake that glows, behind the room (north, west) wet walls of rock with ledges, falls and dripstones, in front of it (the
camera stands in the south east) open water with low rocks, far away the other wall.  Writes <assets>/cavern/dun<N>.bin (float16, RES units a texel) + .json (place, size, lake, falls, stones, mushrooms, shafts of light): LOCAL,
made from dun<N>.json of the player.  godot/cavern.gd draws it.  Needs numpy, scipy."""
import json, math, os, random, sys
import numpy as np
from scipy import ndimage as ND
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from landscape import fbm, smooth
ASSETS = os.environ.get("LANDSTALKER_REMAKE_ASSETS") or os.path.expanduser("~/.landstalker_remake/assets"); RES = 4; K = 4; BACK, FRONT = 24, 34; LAKE = -12.0
# What surrounds a dungeon and in which light (user 2026-12-25: 'die anderen genauso').  keep = the drawn walls stay (temple, masonry, tower), the place lies round them; else the cave takes their place (rock right behind the floor).
# low = how far the water (or the clouds) lies below the lowest floor.  Colours = linear r g b.  The waterfall shrine (cave) has none of it: approved as it is.
LOOKS = {
    "swamp": dict(keep=1, inside=1, temple=1, dye=[.150, .130, .045], hewn=1, low=30, far=1.15, falls=0, posts=0, glow=30, vines=70, shafts=2,      # built INTO the mountain (user): raw rock begins right behind and above the temple walls, roots, little light
                   deep_c=[.020, .062, .030], mid_c=[.045, .120, .045], swell_c=[.080, .185, .060], glint_c=[.75, .90, .45], up_c=[.10, .20, .06], moss=.45, fog=[.040, .072, .030], roof=[.026, .040, .020], dark=[.012, .022, .010],
                  ambient=[.72, .76, .60], sun=[1.0, .94, .78], shaft=[.95, .92, .58], mist=[.20, .30, .13], caps=[[.80, .62, .08], [.35, .75, .10], [.85, .40, .06]], dust=[.85, 1.0, .35], tint=[1.18, 1.04, .84]),
    # crypt: no light from above (user 2026-12-26)
    "crypt": dict(keep=1, inside=1, dye=[.165, .145, .055], hewn=1, low=36, far=1.15, falls=0, posts=0, glow=0, vines=26, shafts=0, wisps=8,      # under the ground: earth and rock close in on the masonry
                  deep_c=[.014, .024, .050], mid_c=[.030, .052, .095], swell_c=[.055, .090, .150], glint_c=[.55, .75, 1.0], up_c=[.08, .16, .34], moss=.12, fog=[.030, .046, .084], roof=[.016, .023, .040], dark=[.008, .012, .024],
                  ambient=[.64, .72, .92], sun=[.80, .88, 1.0], shaft=[.62, .78, 1.0], mist=[.30, .38, .56], caps=[[.3, .6, 1.0], [.4, .7, 1.0], [.5, .4, 1.0]], dust=[.60, .80, 1.0], tint=[1.02, .98, 1.02]),
    "thieves": dict(keep=0, low=150, far=.8, falls=1, posts=1, glow=14, vines=60, shafts=3, deep_c=[.010, .070, .070], mid_c=[.020, .130, .120], swell_c=[.040, .200, .170], glint_c=[.60, .95, .80], up_c=[.10, .36, .22], fog=[.050, .070, .040], roof=[.070, .088, .048], dark=[.014, .018, .011],
                  ambient=[.78, .74, .60], sun=[1.0, .93, .78], shaft=[1.0, .90, .60], mist=[.26, .30, .20], caps=[[.60, .75, .12], [.90, .55, .10], [.30, .75, .35]], dust=[1.0, .92, .55], tint=[1.12, 1.02, .78]),
    "nole": dict(keep=0, low=170, far=.8, falls=1, posts=1, glow=34, crystals=1, vines=16, shafts=2, deep_c=[.050, .020, .080], mid_c=[.100, .040, .140], swell_c=[.170, .070, .200], glint_c=[1.0, .70, .95], up_c=[.42, .16, .46], fog=[.075, .036, .062], roof=[.105, .052, .082], dark=[.022, .011, .019],
                 ambient=[.80, .66, .66], sun=[1.0, .86, .72], shaft=[1.0, .78, .58], mist=[.36, .20, .32], caps=[[.85, .25, .95], [.45, .30, 1.0], [1.0, .55, .20]], dust=[1.0, .70, .85], tint=[1.22, .92, .74]),
    # the well of Destel: wet blue stone, green moss; calm ground water that stands close under the floors, NO falls (user 2026-12-26: "wir sind in einem Brunnen, da fliesst schon mal Wasser, aber es kommen nirgends Wasserfaelle runter; soll sich vom Wasserfallschrein unterscheiden")
    # plain and gloomy beside the waterfall shrine (user, same day: 'darf gerne noch schlichter wirken, ein bisschen duesterer'): no shaft of day (from afar it looks like a fall), hardly a mushroom, dark still water
    "well": dict(keep=0, low=26, far=.8, falls=0, posts=1, glow=3, vines=10, shafts=0, moss=.45, deep_c=[.003, .016, .032], mid_c=[.006, .032, .058], swell_c=[.012, .054, .086], glint_c=[.26, .46, .58], up_c=[.02, .10, .15], fog=[.012, .022, .032], roof=[.010, .018, .024], dark=[.004, .007, .011],
                 ambient=[.44, .54, .68], sun=[.62, .70, .80], shaft=[.50, .66, .76], mist=[.09, .13, .17], caps=[[.14, .50, .58], [.18, .55, .40], [.24, .34, .70]], dust=[.42, .62, .70], tint=[.66, .78, .86]),
    "mir": dict(keep=1, inside=1, dye=[.050, .135, .340], hewn=1, cut=1, low=190, far=1.5, cloud=1, falls=0, posts=0, glow=0, vines=0, shafts=1, wisps=9,      # INSIDE a huge tower one climbs (user: no moon, no sky): its masonry goes up into the dark, violet haze in the depth
                deep_c=[.02, .03, .08], mid_c=[.04, .06, .14], swell_c=[.06, .09, .20], glint_c=[.6, .7, 1.0], up_c=[.16, .18, .50], fog=[.036, .040, .100], roof=[.012, .012, .034], dark=[.010, .010, .034],
                ambient=[.62, .66, .96], sun=[.76, .82, 1.0], shaft=[.7, .7, 1.0], mist=[.30, .33, .58], caps=[[.6, .3, 1.0], [.3, .5, 1.0], [.9, .3, .9]], dust=[.80, .75, 1.0], tint=[1.0, 1.0, 1.0])}
# The mines of Verla: hot and DRY (user 2026-12-26: 'bitte keine Wasserfaelle oder Aehnliches in die Minen, es ist eine heisse trockene Mine mit Lavaraeumen'): no water, no mist, no mushrooms, no vines; the light comes from bowls of fire and from below.
# lava = how bright it glows where the others have their lake: in the ordinary rooms far down in the dark and nearly crusted over, in the rooms of lava right beside him.
LOOKS["mine"] = dict(keep=0, dry=1, lava=.30, low=210, far=.8, falls=0, posts=1, glow=0, vines=0, shafts=0, moss=.10, up_c=[.55, .13, .02], fog=[.050, .032, .017], roof=[.060, .040, .022], dark=[.015, .010, .006],
                     ambient=[.98, .76, .54], sun=[1.0, .86, .62], dust=[1.0, .62, .28], tint=[1.0, 1.08, 1.12], crag="cave_kit/cave_crag_mine")      # crag = the green rock with olive blotches of the drawing (tools/cave_colours.py, user 2026-12-30)
LOOKS["lava"] = dict(LOOKS["mine"], lava=1.0, low=62, moss=0, up_c=[1.9, .50, .06], fog=[.130, .040, .016], roof=[.150, .046, .020], dark=[.030, .008, .004], ambient=[1.0, .70, .52], sun=[1.0, .80, .58], dust=[1.0, .46, .12], tint=[.95, .95, 1.0], crag="cave_kit/cave_crag_lava")
WELL_LEVEL = {283: -9.0, 289: -7.0}      # here the ground water is the water of the room itself: it goes on under the edge without a step
# the cave behind Massan (803 .. 807, area klein): the green stone of the waterfall shrine, quiet: still water, no falls; the two shafts one falls through (803 804) lie high over the dark
LOOKS["grotto"] = dict(LOOKS["well"], glow=8, vines=22, moss=.75, deep_c=[.004, .030, .034], mid_c=[.010, .060, .066], swell_c=[.022, .100, .100], glint_c=[.40, .70, .66], up_c=[.04, .18, .12], fog=[.016, .032, .026], roof=[.016, .028, .020], dark=[.006, .011, .008], ambient=[.58, .72, .64], sun=[.86, .94, .84], tint=[.96, 1.06, .92], caps=[[.18, .66, .40], [.50, .70, .16], [.16, .50, .60]])
WELL_LEVEL.update({805: -10.0, 803: 170.0, 804: 170.0})
WELL_LEVEL.update({406: -30.0, 407: 330.0, 408: -4.0, 409: -46.0})      # the river of the labyrinth: the water he rides on
WELL_LEVEL[362] = -20.0; WELL_LEVEL[737] = -8.8      # Kazalt: the water in the court and before the lower square is the lake itself, half a step under the paving
# Twinkle, the home of the fairies (462, area verla; user 2026-12-27): still water close below, much moss, many small lights; the four doors of the original's wall lie in hollows of the rock (recipes/twinkle_things.py),
# behind the ladder the rock stands upright, where it leads out some light of the day falls in
LOOKS["twinkle"] = dict(LOOKS["grotto"], low=30, thorns=7, glow=9, vines=48, moss=.95, shafts=1, deep_c=[.020, .022, .050], mid_c=[.040, .050, .095], swell_c=[.075, .095, .150], glint_c=[.85, .75, 1.0], up_c=[.16, .13, .26], fog=[.030, .034, .040], roof=[.020, .028, .026], dark=[.008, .012, .012],
                        ambient=[.80, .84, .86], sun=[1.0, .97, .92], shaft=[1.0, .96, .80], mist=[.20, .20, .27], dust=[1.0, .86, .96], tint=[.98, 1.06, .96], caps=[[1.0, .42, .70], [.42, .70, 1.0], [1.0, .78, .32]])
# the tunnel through the mountain behind Mir's tower (466, area verla; user 2026-12-27): dark raw rock on both sides, a little moss, no lit mushrooms; the light is the day at its two ends
LOOKS["pass"] = dict(LOOKS["grotto"], low=34, glow=0, vines=5, thorns=6, wild=1, moss=.40, shafts=2, deep_c=[.004, .014, .020], mid_c=[.010, .028, .036], swell_c=[.020, .050, .058], glint_c=[.34, .48, .52], up_c=[.03, .07, .07], fog=[.018, .024, .026], roof=[.018, .024, .024], dark=[.006, .009, .010],
                     ambient=[.60, .66, .68], sun=[.86, .88, .86], shaft=[.95, .97, .86], mist=[.10, .13, .14], dust=[.70, .74, .66], tint=[1.02, 1.0, .94])
NICHES = {462: [("W", 242.0, 48.0), ("W", 316.0, 48.0), ("N", 130.0, 48.0), ("N", 206.0, 48.0)]}      # side, place along the wall, height: measured on the drawing (openings 20 wide)
UPRIGHT = {462: [(40, 93, 150, 356, 116.0, "x"), (40, 246, 130, 189, 116.0, "y"), (238, 392, 120, 180, 196.0, "y")]}      # x0, x1, y0, y1, height, sharp side: rock that stands upright behind the doors and behind a ladder
SHAFTS = {462: [[344, 204, .75]], 466: [[572, 52, .85], [56, 488, .85]]}
LAVA_FLOOR = (251, 263, 264)      # here one stands on the lava itself: it lies as high as the lowest floor
# KING NOLE'S LABYRINTH (355 .. 423, user 2026-12-27: 'die markanten Farben, Hoehlenaesthetik fuer diesen Dungeon'): blue rock with violet crystals, green moss, a black deep with still water; the shaft of Ifrit 399 .. 404 glows
LOOKS["labyrinth"] = dict(LOOKS["nole"], towers=1, crag="labyrinth_things/lab_rock", moss_c=[.020, .190, .040], low=150, falls=0, posts=0, glow=0, crystals=1, vines=8, shafts=1, moss=.85, deep_c=[.002, .014, .034], mid_c=[.004, .034, .074], swell_c=[.010, .070, .130], glint_c=[.40, .72, 1.0], up_c=[.05, .16, .42], fog=[.008, .022, .050], roof=[.008, .022, .046], dark=[.002, .008, .016],
                          ambient=[.56, .72, 1.0], sun=[.86, .92, 1.0], shaft=[.50, .70, 1.0], mist=[.12, .16, .34], caps=[[.45, .25, 1.0], [.20, .60, 1.0], [.70, .35, 1.0]], dust=[.60, .62, 1.0], tint=[.92, .98, 1.06])
LOOKS["ember"] = dict(LOOKS["lava"], towers=1, crag="labyrinth_things/lab_rock_hot", low=120)
LOOKS["cataract"] = dict(LOOKS["labyrinth"], low=11, falls=1, deep_c=[.006, .040, .170], mid_c=[.014, .090, .300], swell_c=[.040, .180, .480], glint_c=[.60, .86, 1.0], up_c=[.05, .22, .60], mist=[.24, .34, .56])      # the river 406 .. 411: the water of the drawing right below the floors
LOOKS["ember_low"] = dict(LOOKS["ember"], low=12)
# KAZALT (737 the town, 739 the grove): a wide cave of ochre rock, grass, still blue water; no day, no night (user 2026-12-27: 'Kazalt wie eine Hoehle ja'): lamps and a soft light from high above
# KING NOLE'S PALACE (user 2026-12-27: 'mehr Gold, Juwelen und Prunk, eine Umgebung aehnlich wie in der Gruft, mit so einer kuppelartigen Decke'): the crypt's masonry and vault in gold, the vault itself midnight blue with golden ribs; below the open sides
# the treasure lies in heaps (areas/palace.gd)
LOOKS["palace"] = dict(LOOKS["crypt"], temple=1, dye=[.36, .215, .045], vault=[.030, .042, .150], rib=[.80, .50, .10], vines=0, wisps=0, moss=0, low=44, glow=0, deep_c=[.030, .016, .004], mid_c=[.060, .032, .008], swell_c=[.120, .068, .016], glint_c=[1.0, .74, .26], up_c=[.34, .20, .05], fog=[.060, .040, .016],
                       roof=[.050, .034, .014], dark=[.016, .010, .004], ambient=[1.0, .86, .62], sun=[1.0, .90, .68], shaft=[1.0, .82, .46], mist=[.40, .28, .10], dust=[1.0, .78, .30], tint=[1.35, 1.02, .58])
LOOKS["kazalt"] = dict(LOOKS["labyrinth"], crag="labyrinth_things/lab_rock_kaz", low=9, towers=0, falls=0, shafts=3, vines=26, moss=.9, moss_c=[.016, .130, .075], deep_c=[.004, .030, .120], mid_c=[.008, .070, .220], swell_c=[.020, .140, .360], glint_c=[.55, .80, 1.0], up_c=[.04, .14, .34], fog=[.034, .036, .022], roof=[.040, .042, .024], dark=[.010, .011, .006],
                       ambient=[.88, .86, .70], sun=[1.0, .93, .76], shaft=[1.0, .92, .66], mist=[.22, .26, .20], dust=[1.0, .92, .60], tint=[1.0, 1.0, 1.0])
def look_of(n):
    if 115 <= n <= 138 or n in (170, 173): return "palace"
    if n in (737, 739, 362): return "kazalt"
    if n in (403, 404): return "ember_low"
    if 399 <= n <= 404: return "ember"
    if 406 <= n <= 411: return "cataract"
    if 355 <= n <= 423 and n != 362 or n == 738: return "labyrinth"
    if n in (236, 249, 251, 252, 263, 264, 267): return "lava"
    if 227 <= n <= 269 or n == 471: return "mine"
    if n <= 30: return "swamp"
    if n in (36, 37, 93, 640) or 104 <= n <= 110 or 646 <= n <= 659: return "crypt"
    if 184 <= n <= 225: return "thieves"
    if 144 <= n <= 172 and n != 170: return "nole"
    if 750 <= n <= 784: return "mir"
    if 270 <= n <= 290: return "well"
    if 803 <= n <= 807: return "grotto"
    if n == 462: return "twinkle"
    if n == 466: return "pass"
    return None
ALL = [n for n in range(785) if look_of(n) and n not in (260, 261)] + list(range(291, 355)) + list(range(803, 808))
# Rooms that lie beside each other on one level share ONE cave (user 2026-12-25: 174 -> 175 'ein Weg ins Leere, und dann geht es 1:1 weiter auf Boden'): room -> where it lies in the common map (cells, units).  Not possible where the rooms of the original lie over each other (180 / 181 / 178)
# Where they lie: tools/dungeon_joins.py (2026-12-26); no more than four to a cave, all of them are set up when he comes in
# 159 + 161 would fit, but 159 lies 96 higher right between 161 and the camera
GROUPS = [# 2026-12-27: more of them, up to six rooms (tools/dungeon_plan.py; user: 'die Verbindungen generell nochmal nachschauen').  466 alone, but as a group the rock follows every bend of the tunnel.
          # A boss must be a surprise (user 2026-12-27): 288 Quake, 404 Ifrit, 410 Spinner, 417 Miro, 348 the duke are entered through a dark door by a change of room.
          # Not joined though they fit: rooms of the raft (165 167 168 169: the ride changes the room), 263 264 (one lies 80 above the other, both have a floor of lava), rooms whose own water is the lake (283 289 408 409 737; 807 lies 112 below 805).  Between 178 and 179 stairs of our own: so 179 stands on the level of the others and in the same lake
          {144: (0, 0, 0), 146: (-9, -18, -144), 149: (50, -24, -304), 151: (25, -11, -240), 153: (6, -7, -208), 155: (-2, 8, -192), 156: (11, 10, -160), 157: (-11, 16, -192)}, {161: (0, 0, 0), 163: (10, -15, -16)},
          {171: (0, 0, 0), 172: (-14, -15, 32)}, {174: (0, 0, 0), 175: (22, -17, 16)}, {177: (0, 0, 0), 178: (-27, -5, 16), 179: (-57, 4, 16)}, {184: (0, 0, 0), 186: (39, -8, 112), 187: (31, 0, 64), 190: (-11, 0, 0), 191: (-18, 1, 0)},
          {188: (0, 0, 0), 189: (-2, -14, 32)}, {192: (0, 0, 0), 194: (1, -16, 96), 195: (-8, -38, 80)}, {196: (0, 0, 0), 197: (-18, 2, 16), 198: (-32, -9, 16), 200: (-4, -8, 48)}, {199: (0, 0, 0), 201: (0, 1, 0), 202: (0, 2, 32)},
          {203: (0, 0, 0), 204: (-23, 17, 64), 205: (-27, 5, 112), 212: (-3, 10, 48)}, {206: (0, 0, 0), 217: (-18, 4, 112), 218: (-44, 0, 176), 221: (-62, 3, 288)},
          {207: (0, 0, 0), 210: (10, -15, -16), 213: (-4, -15, -16), 214: (-18, -15, -16)}, {215: (0, 0, 0), 216: (-10, -17, 48)}, {219: (0, 0, 0), 222: (32, -18, 48)},
          {227: (0, 0, 0), 228: (8, 1, 0), 229: (14, -9, 0), 238: (-4, -7, 160), 259: (11, 10, -160)}, {230: (0, 0, 0), 231: (15, -18, 128), 232: (23, -17, 160), 233: (47, -25, 160), 234: (42, -16, 128), 235: (54, -27, 128)},
          {237: (0, 0, 0), 248: (0, 6, -160)}, {239: (0, 0, 0), 240: (20, -7, 80), 241: (44, -17, 80), 242: (57, -37, 48), 244: (69, -7, 80)}, {243: (0, 0, 0), 245: (-13, -19, 0)}, {246: (0, 0, 0), 247: (14, 13, 0)},
          {249: (0, 0, 0), 252: (22, -22, 0)}, {253: (0, 0, 0), 254: (18, -18, 112), 255: (8, -35, 160), 256: (10, 3, 0)}, {257: (0, 0, 0), 258: (1, 19, 32)}, {268: (0, 0, 0), 269: (-10, -17, 48)},
          {270: (0, 0, 0), 271: (-10, 18, 128), 273: (-16, 31, 16)}, {272: (0, 0, 0), 274: (-31, 4, 48)}, {275: (0, 0, 0), 277: (-6, -12, 80), 278: (-2, -45, 112)},
          {276: (0, 0, 0), 279: (4, -34, 16), 280: (2, -73, 0), 281: (-20, -65, 128), 282: (-20, -69, 112)}, 
          {291: (0, 0, 0), 293: (15, 15, 0), 294: (0, 28, 0), 295: (14, 28, 16), 297: (-14, 14, 0), 301: (0, 14, 0)}, {292: (0, 0, 0), 300: (-14, 0, 0)}, {296: (0, 0, 0), 298: (14, -14, 32), 299: (0, -14, 0)},
          {302: (0, 0, 0), 303: (-14, 0, -32), 305: (0, -14, 0), 306: (14, 0, -32), 307: (-14, 14, -32), 308: (0, 28, -32)}, {309: (0, 0, 0), 310: (14, 0, 0), 325: (-28, 0, 0), 326: (-14, 0, 0)},
          {311: (0, 0, 0), 315: (-12, 16, 16), 316: (0, 14, 0), 318: (-14, 28, 0)}, {312: (0, 0, 0), 313: (14, 0, 0), 314: (28, 1, 0)},
          {317: (0, 0, 0), 320: (0, 14, 0), 321: (14, 14, 0), 323: (-14, 28, 0), 324: (14, 0, 0), 327: (-14, 14, 0)}, {319: (0, 0, 0), 322: (14, 0, 0)},
          {328: (0, 0, 0), 331: (0, 14, -32), 332: (14, 14, -32), 335: (0, 14, -32), 349: (14, 0, -32), 353: (14, 28, -32)}, {329: (0, 0, 0), 339: (-14, 14, 0), 340: (0, 14, 0), 344: (0, 28, 0), 352: (-14, 0, 0)},
          {330: (0, 0, 0), 334: (14, 14, 0), 347: (14, 0, 0), 350: (-12, 2, 16), 351: (0, 14, 0)}, {333: (0, 0, 0), 346: (0, 14, 0)}, {336: (0, 0, 0), 337: (14, 0, 32), 343: (0, 14, 64), 354: (14, 14, 64)},
          {338: (0, 0, 0), 341: (0, 14, 0), 342: (14, 14, 0)}, {355: (0, 0, 0), 356: (14, 6, -32), 357: (39, 3, -80), 364: (26, 15, 16), 378: (-1, 26, 0), 738: (5, -6, 64)}, {359: (0, 0, 0), 363: (39, -3, 32)},
          {365: (0, 0, 0), 380: (-13, -4, 64)}, {366: (0, 0, 0), 379: (-11, -6, 0)}, {367: (0, 0, 0), 371: (-24, 49, -16), 372: (-17, 22, 0), 373: (-29, 4, 0), 375: (43, 12, -16), 376: (-12, 34, -80)},
          {370: (0, 0, 0), 377: (22, 12, 32), 382: (0, -37, 16), 385: (34, -15, 16), 388: (68, 22, 0), 390: (89, -10, 0)}, {383: (0, 0, 0), 384: (24, 6, -96), 387: (67, 10, -64), 389: (95, 22, -64)}, {395: (0, 0, 0), 396: (4, 12, -80)},
          {412: (0, 0, 0), 419: (-20, 12, -16)}, {418: (0, 0, 0), 423: (8, -12, 16)}, {466: (0, 0, 0)},
          {805: (0, 0, 0), 806: (27, -7, 0)}]
OUTSIDE = {177: "E"}      # the way in from outdoors: solid rock on that side too, he has just come through it (user 2026-12-25), with a tunnel and daylight at its end
# Built rooms (swamp shrine, crypt, tower) keep their own walls and vaults: no common cave, each is set up beside the other with all it has (2026-12-26); where they lie follows from their doors (lay)
# Not 649: which landing stage the ferryman of 647 waits at depends on where he comes from (kerker.gd _spawn_foes)
INSIDE = [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], [12, 15, 17, 18, 19, 20], [13, 16, 21, 22, 23, 24, 25, 27], [28, 29, 30], [108, 109], [646, 647, 648, 653, 655], [650, 651], [755, 756, 757], [758, 760, 761, 762], [771, 774], [779, 780],
          # the palace and the rest of the swamp shrine (user 2026-12-27: 'macht das nicht Sinn bei Sumpf, Palast .. mit dem neuen Ansatz'; Mir's tower stays as it is, his decision): rooms that stand in or before one another are shown by turns (veil)
          [115, 118, 119, 120, 121], [116, 117], [122, 123, 124], [125, 126, 127], [129, 130, 131, 132, 133, 134, 135, 136, 137, 138]]
# not joined though they fit, one would stand between the lens and him in the other: 36 - 37, 775 - 772
# GIVEN UP (user 2026-12-29: 'bin nicht happy mit den Raumverbindungen .. weglassen und die einzelnen Raeume mit Kuppeln, in Hoehlen optisch daran angepasst'): every room stands alone, doors change the room as in the original.
# Caves get a dome of their own rock ("dome", cavern.gd _dome), built rooms keep the vaults over their walls.  The lists above stay as knowledge of what lies beside what; JOIN = True brings the joined rooms back.
JOIN = False
if not JOIN: GROUPS = [{n: (0, 0, 0)} for g in GROUPS for n in g]; INSIDE = []
def lay(rooms):
    D = {n: json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % n))) for n in rooms}; at = {rooms[0]: (0, 0, 0)}; B = {"N": (0, -1, "S"), "S": (0, 1, "N"), "W": (-1, 0, "E"), "E": (1, 0, "W")}
    for _ in rooms:
        for a in list(at):
            for e in D[a]["exits"]:
                if e["to"] not in D or e["to"] in at or int(e.get("stairs", 0)): continue
                for f in D[e["to"]]["exits"]:
                    dx, dy, back = B[e["side"]]
                    if f["to"] != a or int(f.get("stairs", 0)) or f["side"] != back or e["to"] in at: continue
                    p, q = min(map(tuple, e["cells"])), min(map(tuple, f["cells"])); at[e["to"]] = (at[a][0] + p[0] + dx - q[0], at[a][1] + p[1] + dy - q[1], at[a][2] + e["z"] - f["z"])
    assert len(at) == len(rooms), (rooms, at)
    return at
def beside(n):      # the rooms that are set up beside a built room
    g = next((g for g in INSIDE if n in g), None)
    if g is None: return []
    at = lay(g); return [[m, (v[0] - at[n][0]) * 16, (v[1] - at[n][1]) * 16, v[2] - at[n][2]] for m, v in at.items() if m != n]
def veil(n):        # the rooms beside it that are not shown while he is in n: they cover its floor or stand between it and the lens (south east, 36 degrees down)
    g = next((g for g in INSIDE if n in g), None)
    if g is None or 640 < n: return []      # the crypt has its own list (areas/kerker.gd), Mir's tower needs none
    at = lay(g); R = {m: json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % m))) for m in g}; out = []
    def cells(m, every): x, y, w, h, _ = R[m]["box"]; return {(c[0] + at[m][0], c[1] + at[m][1]): 16 * c[2] + at[m][2] for c in R[m]["cells"] if c[4] != 7 and (every or not c[3]) and x <= c[0] < x + w and y <= c[1] < y + h}
    A = cells(n, False)
    for m in g:
        if m == n: continue
        B = cells(m, True); hid = sum(any(B.get((x + k, y + k), -1e9) > z + 20 + k * 16.44 for k in range(1, 26)) for (x, y), z in A.items()) / max(1, len(A))
        if len(set(cells(n, True)) & set(B)) > 2 or hid > .04: out.append(m)
    out += [m for m in {0: [5], 1: [5], 10: [5], 118: [119], 120: [121]}.get(n, []) if m not in out]      # the wooden gallery of 5 hung right before the lens; who fights in 119 and 121 is a surprise (user 2026-12-27)
    far = {n: 0}; todo = [n]          # doors from here; of two that stand in one another only the nearer one is shown
    for a in todo:
        for e in R[a]["exits"]:
            if e["to"] in at and e["to"] not in far and not int(e.get("stairs", 0)): far[e["to"]] = far[a] + 1; todo.append(e["to"])
    seen = []
    for m in sorted((m for m in g if m != n and m not in out), key=lambda m: far.get(m, 99)):
        if far.get(m, 99) > 2 or any(len(set(cells(m, True)) & set(cells(o, True))) > 2 for o in seen): out.append(m)      # and what lies three doors away need not be drawn
        else: seen.append(m)
    return out
def group_of(n): return next((g for g in GROUPS if n in g), None)
def joined(G, m, e, D):      # does this level door of room m lead straight into its neighbour, as they lie in the common map?  (two rooms may have a second door between them that does not fit: 196 - 200)
    if e["to"] not in G or e["to"] == m or int(e.get("stairs", 0)): return False      # 367 has doors that lead back into itself
    dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]; p = min(map(tuple, e["cells"])); a, b = G[m], G[e["to"]]
    return any(f["to"] == m and not int(f.get("stairs", 0)) and (lambda q: abs(p[0] + a[0] + dx - q[0] - b[0]) + abs(p[1] + a[1] + dy - q[1] - b[1]) <= 1 and abs(e["z"] + a[2] - f["z"] - b[2]) <= 16)(min(map(tuple, f["cells"]))) for f in D[e["to"]]["exits"]) or between(G, m, e, D) > 0
def between(G, m, e, D, rise=0):      # how many cells of our own lie between this door and that of the neighbour (user 2026-12-27: 'auch wenn es nicht ganz genau passt, kannst du dazwischen ruhig selbst auffuellen'); 0 = none, or they do not face each other
    if e["to"] not in G or e["to"] == m or int(e.get("stairs", 0)): return 0
    dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]; p = min(map(tuple, e["cells"])); a, b = G[m], G[e["to"]]
    for f in D[e["to"]]["exits"]:
        if f["to"] != m or int(f.get("stairs", 0)) or f["side"] != {"N": "S", "S": "N", "W": "E", "E": "W"}[e["side"]]: continue
        q = min(map(tuple, f["cells"])); u, v = q[0] + b[0] - p[0] - a[0], q[1] + b[1] - p[1] - a[1]; k = u * dx + v * dy - 1
        if not u * dy and not v * dx and (1 < k <= 9 or k == 1 and abs(e["z"] + a[2] - f["z"] - b[2]) > 16) and abs(e["z"] + a[2] - f["z"] - b[2]) <= 16 * (k + 1): return (k, f["z"] + b[2] - e["z"] - a[2])[:1 + rise] if rise else k
    return 0
GATES = (103, 104, 108)      # dungeon.gd
GUARDS = GATES + (83, 119, 139, 146, 147, 148)      # great blocks and stone golems stand in doors like a gate (316 318 328)
HALL, WIDE = 9, 6; WALL = 80      # height of the walls between the rooms, as the original draws them (box of the lake shrine: 112, floor 32)
def gate_at(Q, e):      # does something in this door shut the way?
    x, y = (sum(c[k] for c in e["cells"]) / len(e["cells"]) * 16 + 8 for k in (0, 1)); return any(t["type"] in GUARDS and abs(t["x"] - x) < 48 and abs(t["y"] - y) < 48 and (abs(t["z"] - e["z"]) < 24 or t["type"] == 83) for t in Q["things"])      # a great block hangs above the door and comes down (328)
def borders(G, D, walk):      # OPEN BORDERS (user 2026-12-27: 'da sind ueberall Felsboegen und Waende, wo sonst nichts ist .. nur darf Nigel dann auch nirgends blockiert sein'): where the floors of two joined rooms touch, he walks over anywhere, not
    # only at the old door; no wall, no arch.  Gaps of up to three cells are filled with floor of our own.  It stays shut (wall of rock) where a grate or a locked door hangs in a door between the two (he is locked in there), and where he would get to
    # something he could not reach before (reckoned over the cells from every door that leads out of the group).  Returns ({pairs of cells he may cross}, {fill cell: z}, {pairs of rooms that are open})
    O = {}
    for m, (ox, oy, oz) in G.items():
        for c in D[m]["cells"]:
            if not c[3] and c[4] != 7: O.setdefault((c[0] + ox, c[1] + oy), (m, 16 * c[2] + oz))
    for m, (ox, oy, oz) in G.items():
        for x, y, h in walk[m]: O.setdefault((x + ox, y + oy), (m, 16 * h + oz))
    solid = {(c[0] + ox, c[1] + oy) for m, (ox, oy, oz) in G.items() for c in D[m]["cells"]}
    J = {}; doors = set(); starts = []; other = set()      # other = through a door that leads elsewhere: there stands its rock
    for m, (ox, oy, oz) in G.items():
        for e in D[m]["exits"]:
            q = [(c[0] + ox, c[1] + oy) for c in e["cells"] if O.get((c[0] + ox, c[1] + oy), (0,))[0] == m]
            if joined(G, m, e, D):
                p = tuple(sorted((m, e["to"]))); J[p] = J.get(p, False) or gate_at(D[m], e) or any(gate_at(D[e["to"]], f) for f in D[e["to"]]["exits"] if f["to"] == m)
                d = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]
                for c in e["cells"]:      # from the last cell of this room to the first of the next, whether they lie into each other or a cell apart
                    a = next(((c[0] + ox - d[0] * k, c[1] + oy - d[1] * k) for k in range(4) if O.get((c[0] + ox - d[0] * k, c[1] + oy - d[1] * k), (0,))[0] == m), None)
                    b = next(((a[0] + d[0] * k, a[1] + d[1] * k) for k in range(1, 12) if O.get((a[0] + d[0] * k, a[1] + d[1] * k), (0,))[0] == e["to"]), None) if a else None
                    if b: doors.add((a, b))
            else:
                if q: starts.append(q)
                if not int(e.get("stairs", 0)): d = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]; other |= {frozenset(((c[0] + ox, c[1] + oy), (c[0] + ox + d[0] * k, c[1] + oy + d[1] * k))) for c in e["cells"] for k in range(1, 5)}
    traps = {m for m in G if any(t["type"] in GUARDS for t in D[m]["things"])}
    for p in {tuple(sorted((a, b))) for a in G for b in G if a != b}: J.setdefault(p, bool(set(p) & traps))
    runs = {}
    for (x, y), (a, za) in O.items():
        for dx, dy in ((1, 0), (0, 1)):
            k = next((k for k in range(1, 5) if (x + dx * k, y + dy * k) in O), 0)
            if not k: continue
            q = (x + dx * k, y + dy * k); b, zb = O[q]
            if frozenset(((x, y), q)) in other: continue
            if a == b or J[tuple(sorted((a, b)))] or k > 1 and (abs(za - zb) > 16 * k or any((x + dx * i, y + dy * i) in solid for i in range(1, k))): continue
            runs[(dx, x if dx else y, k, a, b, y if dx else x)] = ((x, y), q)
    # Still rooms, not one great floor (user 2026-12-28: 'es soll ja schon noch eine Raumsache bleiben. Nicht zu offen werden, aber da wo es Sinn macht, verbinden und Waende drumherum ziehen'):
    # halls that touch along HALL cells or more keep a wall with a way WIDE cells wide round the old door; shorter borders are open all along
    sides = {}
    for key in runs: sides.setdefault((key[0], tuple(sorted(key[3:5]))), []).append(key)
    for (dx, p), keys in sides.items():
        if len({key[5] for key in keys}) < HALL or 144 <= min(G) <= 172: continue      # the cave of the opening is raw rock: it stays open
        mids = [sum(c) / len(c) for c in [[a[1 if dx else 0] for a, b in doors if {O[a][0], O[b][0]} == set(p) and (a[1] == b[1]) == bool(dx)]] if c]
        for key in keys:
            if not mids or key[2] > 1 or abs(key[5] - mids[0]) > WIDE / 2: del runs[key]
    lines = []                       # cells beside each other are opened together
    for key in sorted(runs):
        if lines and lines[-1][-1][:5] == key[:5] and lines[-1][-1][5] == key[5] - 1: lines[-1].append(key)
        else: lines.append([key])
    near = {}
    for q, (m, z) in O.items(): near[q] = [o for o in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)) if o in O and O[o][0] == m and O[o][1] <= z + 16]
    ways = {}
    for a, b in doors:
        if b in O: ways.setdefault(a, []).append(b); ways.setdefault(b, []).append(a)
    def reach(s, more):
        seen = set(s); todo = list(s)
        while todo:
            q = todo.pop()
            for o in near[q] + ways.get(q, []) + [o for o in more.get(q, []) if O[o][1] <= O[q][1] + 16 or abs(q[0] - o[0]) + abs(q[1] - o[1]) > 1]:
                if o not in seen: seen.add(o); todo.append(o)
        return seen
    before = [reach(s, {}) for s in starts]; prize = {}
    for m, (ox, oy, oz) in G.items():
        for t in D[m]["things"]:
            if t["type"] in (18, 84, 85): prize.update({(int(t["x"] // 16) + ox + i, int(t["y"] // 16) + oy + k): 1 for i in (-1, 0, 1) for k in (-1, 0, 1)})
        for e in D[m]["exits"]: prize.update({(c[0] + ox, c[1] + oy): 1 for c in e["cells"]})
    more = {}; cross = set(); fill = {}; opened = set()
    for line in sorted(lines, key=lambda l: (l[0][2], -len(l), l[0])):
        test = {q: list(v) for q, v in more.items()}
        for key in line: a, b = runs[key]; test.setdefault(a, []).append(b); test.setdefault(b, []).append(a)
        bad = False
        for s, was in zip(starts, before):
            new = reach(s, test) - was
            if any(q in prize for q in new) or new and not any(q in was for q in reach([next(iter(new))], test)): bad = True; break
        if bad: continue
        more = test
        for key in line:
            a, b = runs[key]; cross |= {(a, b), (b, a)}; k = key[2]; opened.add(tuple(sorted((O[a][0], O[b][0]))))
            for i in range(1, k): fill.setdefault((a[0] + (b[0] - a[0]) // k * i, a[1] + (b[1] - a[1]) // k * i), float(O[a][1] + 16 * round((O[b][1] - O[a][1]) * i / k / 16)))
    return O, cross, fill, opened, J
def beyond(m, G, O, cross):      # the cells of the other rooms he may step on from room m, in its own cells: from the open border six cells deep, so a long jump over it ends on ground too (dungeon.gd _cell)
    out = {}; todo = []
    for a, b in cross:
        if O[a][0] == m and b not in out: out[b] = 0; todo.append(b)
    for q in todo:
        if out[q] >= 6: continue
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o = (q[0] + d[0], q[1] + d[1])
            if o in out or o not in O or O[o][0] != O[q][0]: continue
            if any(O.get((o[0] + i, o[1] + k), (0,))[0] == m and ((o[0] + i, o[1] + k), o) not in cross for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))): continue      # a wall stands there
            out[o] = out[q] + 1; todo.append(o)
    return [[x - G[m][0], y - G[m][1], O[(x, y)][0]] for x, y in sorted(out)]
def main(n):
    G = group_of(n)
    if G and n != min(G): return main(min(G))
    T = LOOKS.get(look_of(n)); T = dict(T, low=-1.0) if n in LAVA_FLOOR else dict(T, low=WELL_LEVEL[n]) if n in WELL_LEVEL else T; LAKE = globals()["LAKE"]
    D = json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % n))); bx, by, bw, bh, _ = D["box"]; C = {(c[0], c[1]): c for c in D["cells"]}; H0 = {}; pit = set(); shut = set()
    BOX = {n: (bx, by, bw, bh)}
    if G:
        E = []; ALL_ = {m_: json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % m_))) for m_ in G}
        for m_, (ox, oy, oz) in G.items():
            Q = ALL_[m_]; q = Q["box"]; BOX[m_] = (q[0] + ox, q[1] + oy, q[2], q[3])
            C.update({(c[0] + ox, c[1] + oy): [c[0] + ox, c[1] + oy, c[2] + oz / 16, c[3], c[4]] for c in Q["cells"]})
            E += [dict(e, z=e["z"] + oz, own=m_, cells=[[c[0] + ox, c[1] + oy] for c in e["cells"]]) for e in Q["exits"] if not joined(G, m_, e, ALL_)]
        D = dict(D, exits=E); x_, y_ = min(b[0] for b in BOX.values()), min(b[1] for b in BOX.values()); bw, bh = max(b[0] + b[2] for b in BOX.values()) - x_, max(b[1] + b[3] for b in BOX.values()) - y_; bx, by = x_, y_
    inside = lambda x, y: bx <= x < bx + bw and by <= y < by + bh
    for (x, y), c in C.items():
        if c[4] == 7: pit.add((x, y))
        elif n == 180 and c[3] and c[2] == 0: continue      # the basin of the room: open water
        else: H0[(x, y)] = 16.0 * c[2]
    low, hi = 0.0, 0.0
    if T: low = min(H0.values(), default=0.0); hi = max([16.0 * c[2] for c in C.values() if not c[3]], default=low); LAKE = low - T['low']
    keep = bool(T and T['keep']); far_ = T['far'] if T else 1.0; up_ = low - LAKE - 12 if T else 0.0
    if keep: H0.update({(x, y): low for (x, y), c in C.items() if c[3] and (x, y) in H0})      # blocked cells carry the drawn wall or thing: nothing of ours may stick out there
    abyss = not T and int(D.get('fall', -1)) >= 0      # one falls from here into the room below: no water, a dark gulf with mist (user 2026-12-25)
    if abyss: LAKE = -150.0; up_ = 138.0
    ways = []
    for e in D["exits"]:             # the ways out go on: into the rock in the north and west, as a causeway through the water in the south and east
        if int(e.get("stairs", 0)) or e.get("pad") and not (T and T["keep"]): continue      # a warp plate lies in the floor, there is no opening in the rock
        dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]; q = e["cells"]; ways.append(dict(out=int(OUTSIDE.get(e.get("own", n)) == e["side"] and e["to"] > 230), own=e.get("own", n), box=BOX[e.get("own", n)], side=e["side"], z=float(e["z"]), x=16 * sum(c[0] for c in q) / len(q) + 8, y=16 * sum(c[1] for c in q) / len(q) + 8, wide=16 * len(q)))
        for c in q:
            if not (T and T['keep']): continue      # the rock stays whole, only the arch is open (_mouth); in the south and east a rock of its own stands there (_screens)
            for k in range(1, 1 if T and T.get('cloud') else 3 if T and float(e["z"]) > low + 40 else 7): H0.setdefault((c[0] + dx * k, c[1] + dy * k), float(e["z"]))
    open_ = None
    if G and len(G) > 1 and not keep: open_ = borders(G, ALL_, {m_: _drawn(m_, ALL_[m_]) for m_ in G})
    fill = {}; ends = {m_: [] for m_ in G or {n: 0}}      # the pieces of way of our own between two doors: rock at the height of the door, he walks on it from both rooms
    for m_, (ox, oy, oz) in (G or {}).items():
        for e in ALL_[m_]["exits"]:
            dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]
            for c in e["cells"]:
                w_ = between(G, m_, e, ALL_, 1)
                for k in range(1, w_[0] + 1 if w_ else 1): q = (c[0] + ox + dx * k, c[1] + oy + dy * k); fill.setdefault(q, float(e["z"] + oz + 16 * round(w_[1] * k / (w_[0] + 1) / 16))); H0[q] = fill[q]      # level, or stairs
                if w_: ends[m_] += [[c[0] + dx * k, c[1] + dy * k, round((e["z"] + w_[1]) / 16)] for k in (w_[0] + 1, w_[0] + 2)]      # the first cells of the neighbour: he is still in this room when he steps on them
    for q, z_ in (open_[2] if open_ else {}).items(): H0[q] = fill.setdefault(q, z_)
    x0, y0 = bx - BACK, by - BACK; W, H = bw + BACK + FRONT, bh + BACK + FRONT; S = (H * K, W * K); seed = 1000 + n; f = lambda size, k, *a: fbm(S, size, seed + k, *a)
    board = set()
    if not (T and T['keep']):
        for m_, (ox, oy, oz) in (G or {n: (0, 0, 0)}).items(): board |= {(x + ox, y + oy) for x, y in _drawn(m_, json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % m_))), True)}
    board |= set(fill)           # a slab of stone hangs there (cavern.gd _slab), no rock below
    if n in (737, 362, 406, 407, 408, 409) and not G: board |= {(x, y) for (x, y), c in C.items() if c[5] == 'b'}      # the hollows full of water: the ground lies deep under it
    planks = np.zeros((H, W), bool)
    for x, y in board:
        if 0 <= y - y0 < H and 0 <= x - x0 < W: planks[y - y0, x - x0] = True
    known = np.zeros((H, W), bool); hc = np.zeros((H, W)); hole = np.zeros((H, W), bool)
    for (x, y), h in H0.items():
        if 0 <= y - y0 < H and 0 <= x - x0 < W: known[y - y0, x - x0] = True; hc[y - y0, x - x0] = h
    if n == 406: pit |= {(x, y) for x in range(x0, x0 + W) for y in range(46, y0 + H)}      # the river goes over an edge there, all across
    for x, y in pit: hole[y - y0, x - x0] = True
    big = lambda a: np.kron(a, np.ones((K, K))); Kn = big(known | hole) > .5; dk, (iy, ix) = ND.distance_transform_edt(~Kn, return_indices=True); dk = dk * RES; yy, xx = np.meshgrid(np.arange(S[0]), np.arange(S[1]), indexing="ij")
    hn = big(np.where(hole, 0, hc))[iy, ix]; X, Y = (xx + .5) * RES + x0 * 16, (yy + .5) * RES + y0 * 16
    # behind = north and west of the room; measured from the box, not from the nearest cell, so the wall is one great bow
    left, over = bx * 16 - X, by * 16 - Y; right, under = X - (bx + bw) * 16, Y - (by + bh) * 16; warp = 26 * f(60, 1); hill, small, pill, bay = f(70, 2), f(14, 3), f(17, 4, 3, .5, True), f(40, 5)
    thin = None
    if G:                        # the wall follows the outline of all rooms: rock where the nearest floor lies south or east
        G_back = ((iy > yy) | (ix > xx)) & ~((iy < yy) & (ix <= xx)) & ~((ix < xx) & (iy <= yy)); G_back = ND.binary_opening(G_back, iterations=2)
        for m_ in G:
            if m_ in OUTSIDE: q = BOX[m_]; ex_ = (q[0] + q[2]) * 16; walled = (X > ex_ + 14) & (Y < (q[1] + q[3]) * 16 + 230); G_back |= walled; thin = smooth(230, 90, Y - (q[1] + q[3]) * 16) * (X > ex_ + 4)
        if T:                    # nothing high between a room and the camera in the south east: there the wall stops, one looks over the edge
            before = np.zeros(S, bool); inn_ = np.zeros(S, bool)
            for q in BOX.values(): inn_ |= (X > q[0] * 16) & (X < (q[0] + q[2]) * 16) & (Y > q[1] * 16) & (Y < (q[1] + q[3]) * 16)
            for k in range(4, 76, 2): before[k:, k:] |= inn_[:-k, :-k]      # the line of sight goes down to him from there, 300 units long
            G_back &= ~ND.binary_dilation(before, iterations=5)
        for q in BOX.values(): G_back &= ~((X > q[0] * 16 - 6) & (X < (q[0] + q[2]) * 16 + 6) & (Y > q[1] * 16 - 6) & (Y < (q[1] + q[3]) * 16 + 6))      # no rock inside a room, its ponds stay open
    deep = np.where(G_back, dk + .8 * warp, np.minimum(-dk, -1.0)) if G else np.maximum(left, over) + warp                                      # units into the wall
    side_ = np.maximum(right * (over > -60), under * (left > -60)); cut = smooth(250, 40, np.maximum(right, under) + 70 * f(80, 11) + (0 if G else .35) * np.maximum(deep, 0))
    if thin is not None: cut = np.maximum(cut, thin)      # the wall runs out beside the room
    if T and not keep: deep = np.where(G_back, dk + .22 * warp, np.minimum(-dk, -1.0)) if G else np.maximum(left, over) + .22 * warp      # drawn things hang on this wall: it stays near its place
    pool = 34 + 30 * smooth(-.1, .5, f(55, 6))                                # water between the room and the wall, wider and narrower
    gap = smooth(-.15, .25, f(46, 7)); foot = pool * gap                      # .. and here the rock comes right up to the floor
    if T: foot = foot * 0 - 2
    a = deep - foot; tall = 150 + 50 * hill if not T else max(150, hi - low + 110) + 50 * hill; part = .34 + .16 * bay
    wall = tall * (part * smooth(0, 13 + 6 * small, a) + (.62 - part) * smooth(20 + 14 * bay, 40 + 14 * bay, a) + .38 * smooth(62, 120, a)) + 150 * smooth(120, 330, a) + 9 * small + 16 * (pill - .4) * smooth(2, 20, a)
    if up_: wall = np.where(a > 0, up_ * smooth(-4, 6, a) + wall, wall)
    bed = LAKE - 34 + 10 * hill; h = np.where(a > 0, np.maximum(bed, LAKE - 30 + (wall + 30) * cut), bed)
    hewn = bool(T and T.get("hewn"))
    if hewn:                     # behind every wall, bent ones too: what lies north or west of the nearest cell of the room
        back = ((iy > yy) | (ix > xx)) & ~((iy < yy) | (ix < xx)); ins_ = (np.maximum.accumulate(Kn, 0) & np.maximum.accumulate(Kn, 1)); back &= ~ins_      # a gap in the middle of the room stays open
        back = ND.binary_opening(back | (left > 0) & (under < 460) | (over > 0) & (right < 460), iterations=2); cut_ = bool(T.get('cut')); b_ = np.where(back, dk - 22 + 4 * small, -9.0); wh = D["box"][4] + 130
        if cut_: h = np.where((back | (left > 0) | (over > 0)) & (dk > 22), low + wh + 260.0, bed)
        else: h = np.where(b_ > 0, np.maximum(bed, LAKE - 30 + (30 - LAKE + max(wh, hi + 40) * (.80 * smooth(0, 10, b_) + .22 * smooth(26 + 14 * bay, 48 + 14 * bay, b_)) + 60 * smooth(50, 130, b_) + 150 * smooth(120, 300, b_) + 16 * (pill - .4) * smooth(2, 20, b_)) * smooth(430, 40, np.maximum(right, under) + 60 * hill)), bed)
    elif keep: h = bed + 0
    far = np.maximum(right, under) + warp; h = np.maximum(h, LAKE - 40 + ((190 + 60 * hill) * far_ + up_) * smooth(190 if hewn else 380, 330 if hewn else 500, far) + 20 * (pill - .3) * smooth(400, 480, far))      # the other shore
    if T and T.get('cut'): h = np.where(far > 260, low + 420.0, h)
    # rocks in the lake: low before the camera
    r = random.Random(seed); stones = np.full(S, -1e9); free = np.argwhere((not (T and T.get('cut'))) & (dk > 34) & (h < LAKE - 14) & (far < 330)); front = ~G_back if G else (right > -40) | (under > -40)
    for y, x in [free[r.randrange(len(free))] for _ in range(min(60, len(free) // 160))] if len(free) else []:
        rad, hh = r.uniform(7, 26), r.uniform(10, 40); hh = min(hh, max(8, hn[y, x] * .5 + 8)) if front[y, x] else hh; q = int(rad * 2 / RES) + 4; w = (slice(max(0, y - q), y + q), slice(max(0, x - q), x + q)); d = np.hypot(yy[w] - y, xx[w] - x) * RES * (1 + .35 * small[w]) + 5 * (pill[w] - .4)
        stones[w] = np.maximum(stones[w], LAKE - 30 + (30 + hh) * (.6 * (1 - smooth(rad * .7, rad * 1.15, d)) + .4 * (1 - smooth(rad * .3, rad * .7, d))) + 3 * small[w])
    h = np.maximum(h, np.where(dk > 16, stones, -1e9))
    # waterfalls: the rock stands upright behind them, before them is water
    falls = []; tries = []
    for t in range(400 if G and (not T or T["falls"]) else 0):      # on the edge of one of the rooms
        qx, qy, qw, qh = r.choice(list(BOX.values()))
        if r.random() < qw / (qw + qh): x, y, yaw = r.uniform(qx * 16 + 40, (qx + qw) * 16 - 40), qy * 16 - 46, 0
        else: x, y, yaw = qx * 16 - 46, r.uniform(qy * 16 + 40, (qy + qh) * 16 - 40), 90
        i, j = min(S[0] - 1, max(0, int((y - y0 * 16) / RES))), min(S[1] - 1, max(0, int((x - x0 * 16) / RES))); w_ = (slice(max(0, i - 12), i + 12), slice(max(0, j - 12), j + 12))
        if not G_back[w_].mean() > .8 or dk[i, j] < 34 or any(math.hypot(x - q["x"], y - q["y"]) < 200 for q in falls) or any(w["side"] in "NW" and math.hypot(x - w["x"], y - w["y"]) < 110 for w in ways): continue
        falls.append(dict(x=round(x), y=round(y), yaw=yaw, top=round(float(hn[i, j]) + r.uniform(150, 215)), size=round(r.uniform(.8, 1.35), 2)))
        if len(falls) >= max(4, len(G) + 2): break
    for t in range(0 if G else 400 if not T or T['falls'] else 0):
        if r.random() < bw / (bw + bh): x, y, yaw = r.uniform(bx * 16 + 40, (bx + bw) * 16 - 40), by * 16 - 46, 0
        else: x, y, yaw = bx * 16 - 46, r.uniform(by * 16 + 40, (by + bh) * 16 - 40), 90
        if any(math.hypot(x - q["x"], y - q["y"]) < 210 for q in falls) or any(w["side"] in "NW" and math.hypot(x - w["x"], y - w["y"]) < 110 for w in ways): continue
        falls.append(dict(x=round(x), y=round(y), yaw=yaw, top=round(low + r.uniform(150, 215)), size=round(r.uniform(.8, 1.35), 2)))
        if len(falls) >= (3 if bw + bh > 40 else 2): break
    if n == 407: falls = [dict(x=548, y=578, yaw=0, top=300, size=2.7), dict(x=354, y=716, yaw=90, top=300, size=1.7)]      # the drawing is one wall of falling water: he rides down before it
    for q in falls:
        al, de = (X - q["x"], q["y"] - Y) if q["yaw"] == 0 else (Y - q["y"], q["x"] - X); wide = 30 * q["size"]; m = smooth(wide + 34, wide + 12, np.abs(al) + 6 * small)
        h = np.where((de < 2) & (de > -60) & (dk > 6), h * (1 - m) + np.minimum(h, bed) * m, h); h = np.where((de >= 2) & (de < 90), h * (1 - m) + np.maximum(h, q["top"] + 8 + 10 * small + .3 * de) * m, h)
        lip = smooth(wide - 6, wide - 16, np.abs(al)) * smooth(0, 6, de); h = np.where((de >= 2) & (de < 90), np.minimum(h, h * (1 - lip) + (q["top"] - 2) * lip), h)      # the bed it comes out of
    # the ways through the wall are gorges, their floor is the floor of the room
    for w in ways:
        if w["side"] not in "NW" and not w["out"] or keep: continue
        al, de = (Y - w["y"], X - (w["box"][0] + w["box"][2]) * 16) if w["out"] else (X - w["x"], w["box"][1] * 16 - Y) if w["side"] == "N" else (Y - w["y"], w["box"][0] * 16 - X); m = smooth(w["wide"] / 2 + 70, w["wide"] / 2 + 26, np.abs(al)) * (de > 17) * smooth(170, 110, de); h = h * (1 - m) + np.maximum(h, w["z"] + 118 + 14 * small + 22 * hill + .8 * np.clip(de, 0, 80)) * m      # a whole wall right behind the arch, no gorge
    # rough where it is steep, layers
    gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy); steep = smooth(.6, 1.7, ND.gaussian_filter(slope, 1.4)) * (0 if T and T.get('cut') else 1); h += (f(9, 8, 3) * 6 + f(26, 9, 3, .5, True) * 9) * steep * smooth(6, 18, dk)
    lay = 15.0; q = (h + 8 * bay + 5 * small) / lay; v = q - np.floor(q); step = lay * (np.floor(q) + smooth(.35, .85, v)) - 8 * bay - 5 * small; h = np.where(h > LAKE + 4, h + (step - h) * .7 * steep * smooth(8, 20, dk), h)
    # posts of rock with bowls of fire beside the room: warm light against the cold of the water
    posts = []; line = [] and [(bx * 16 + k * 118 + 40, by * 16 - 15) for k in range(int((bw * 16 - 40) // 118) + 1)] + [(bx * 16 - 15, by * 16 + k * 118 + 70) for k in range(int((bh * 16 - 60) // 118) + 1)] + [((bx + bw) * 16 + 15, (by + bh) * 16 - 24), (bx * 16 + 24, (by + bh) * 16 + 15), ((bx + bw) * 16 + 15, by * 16 + 40)]
    if T and not T['posts']: line = []
    line = []
    for w in ways if not (T and "towers" in T) else []:               # fire only where somebody would set it: a pair beside every way in and out (user: so many stones just right for a torch are not natural)
        for k in (-1, 1):
            o_ = k * (w["wide"] / 2 + 17); bx_, by_, bw_, bh_ = w["box"]; line.append({"N": (w["x"] + o_, by_ * 16 - 12), "S": (w["x"] + o_, (by_ + bh_) * 16 + 14), "W": (bx_ * 16 - 12, w["y"] + o_), "E": ((bx_ + bw_) * 16 + 14, w["y"] + o_)}[w["side"]] + (w["z"],))
    if T and T.get('wild'): line = []      # nobody keeps a fire here
    pairs = len(line)
    if 291 <= n <= 354:          # the lake shrine: where the original has a light in its wall there is no wall here but the cave: a bowl of fire on a post at the same place (user 2026-12-26: 'die Fackeln fehlen'; the candles hung in the air)
        for m_, (ox, oy, oz) in (G or {n: (0, 0, 0)}).items():
            for c in json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % m_))).get("candles", []):
                q = ((c[2] + ox) * 16, (c[1] + oy) * 16 - 13) if c[0] == "N" else ((c[1] + ox) * 16 - 13, (c[2] + oy) * 16)
                if all(math.hypot(q[0] - o[0], q[1] - o[1]) > 30 for o in line): line.append(q + (round((c[3] - 18) / 16) * 16 + oz,))
    for k_, (x, y, z_) in enumerate(line):
        i, j = min(S[0] - 1, int((y - y0 * 16) / RES)), min(S[1] - 1, int((x - x0 * 16) / RES))
        if Kn[i, j] or dk[i, j] > (40 if k_ < pairs else 400) or any(math.hypot(x - q["x"], y - q["y"]) < (62 if k_ < pairs else 34) for q in falls):
            if k_ >= pairs: print("  no light at", round(x), round(y), "floor" if Kn[i, j] else "fall")
            continue
        top = z_ + 3; d = np.hypot(X - x, Y - y) * (1 + .12 * small); m = smooth(15, 9, d); h = h * (1 - m) + top * m; posts.append([x, y, round(float(top), 1)] + [1] * (k_ >= pairs))
    if T and T.get("towers"):     # (labyrinth) stacks of rock stand in the deep round the room
        r_ = random.Random(seed + 7); spots = np.argwhere((dk > 44) & (dk < 330) & (h < LAKE + 6)); tower = []
        for y, x in [spots[r_.randrange(len(spots))] for _ in range(900)] if len(spots) else []:
            if len(tower) >= 9 + 3 * len(G or [0]): break
            if any(math.hypot(y - q[0], x - q[1]) * RES < 86 for q in tower): continue
            tower.append((y, x)); rad = r_.uniform(20, 46); top = LAKE + r_.uniform(26, max(40, hn[y, x] - LAKE - 26)) if front[y, x] else low + r_.uniform(-40, 130); d = np.hypot(yy - y, xx - x) * RES * (1 + .25 * small); h = np.where(d < rad * 1.5, np.maximum(h, LAKE - 30 + (top - LAKE + 30) * (1 - .55 * smooth(rad * .35, rad * 1.5, d))), h)
    # the room itself: under its own floor; pits go down into the dark
    inn = np.where(big(planks) > .5, LAKE - 40.0, np.where(big(hole) > .5, LAKE - 138.0, big(hc) - (18.0 if keep and _flows(n) else 6.0 if keep else 5.0))); out = smooth(1, 7, dk); h = np.where(Kn, inn, h * out + np.where(big(hole)[iy, ix] > .5, np.minimum(h, LAKE - 48), np.minimum(h, hn - 6)) * (1 - out)); post_ = np.zeros(S, bool)
    for x, y, *_ in posts: post_ |= np.hypot(X - x, Y - y) < 17
    h = np.where(~post_ & (dk > 0) & (dk < 60) & front & (h > hn - 4), hn - 4, h)      # nothing before the camera stands higher than the floor beside it
    # Between two points of this map the ground is a slope: on the edge of a floor it leaned out of the lower half of the wall below and hid it (user 2026-12-26: 'der Uebergang in der Textur ist komisch').  So under a floor it lies as low as the lowest
    # ground beside it: the slope is inside the built block, the wall is seen whole.
    if not keep: h = np.where(Kn, np.minimum(h, ND.minimum_filter(h, size=3)), h)
    DARK = os.environ.get("CAVE_DARK", "1") != "0"      # AS IN THE ORIGINAL (user 2026-12-30: 'wie im Original aufgebaut einfach', 'Lichtstrahlen weg, Umgebung auch weg'): behind the room a wall of rock as high as its drawn walls, beyond and before it black; no lake, falls, dripstones, vines, mushrooms, shafts, wisps.  CAVE_DARK=0 = the great cave of 2026-12-25
    if DARK:
        back_ = ((iy > yy) | (ix > xx)) & ~((iy < yy) & (ix <= xx)) & ~((ix < xx) & (iy <= yy))      # only north or west of the nearest cell of the room: where the original draws its walls (long narrow rooms 144 270: no rock beside them before the lens)
        cap_ = max([16.0 * c[2] for c in C.values()] + [float(D["box"][4])])
        inbox_ = np.zeros(S, bool)      # inside the box of a room all stays as it was (gaps between its floors: 382 got a wall of rock as high as the room there, before the lens; the paving of Kazalt 737)
        for q in BOX.values(): inbox_ |= (X > q[0] * 16 - 6) & (X < (q[0] + q[2]) * 16 + 6) & (Y > q[1] * 16 - 6) & (Y < (q[1] + q[3]) * 16 + 6)
        bare_ = D.get("area", "") in ("mine", "klein", "labyrinth", "kazalt")      # built without walls of their own (dungeon.gd): a straight flat wall on the edge of the box, as the original draws it (user 2026-12-30: no rock beside the doors)
        band_ = np.zeros(S, bool)
        if bare_:
            for q in BOX.values():
                x0_, y0_, x1_, y1_ = q[0] * 16, q[1] * 16, (q[0] + q[2]) * 16, (q[1] + q[3]) * 16
                band_ |= (X > x0_ - 24) & (X < x0_) & (Y > y0_ - 24) & (Y < y1_) | (Y > y0_ - 24) & (Y < y0_) & (X > x0_ - 24) & (X < x1_)      # 24 thick: thinner the net of heights draws spikes
        h = np.where(Kn, h, np.where(inbox_, np.minimum(h, cap_), np.where(band_, cap_, LAKE - 400.0)))      # else the drawn walls of the room stand (dungeon.gd keeps them), beyond and before is black
        for w in (ways if bare_ else []):                   # a door in the wall behind: the wall stays open there, a short tongue of floor at the height of the door leads into the black (382 737: he came in inside the rock)
            if w["side"] not in "NW" or w["out"]: continue
            if (w["y"] - w["box"][1] * 16 if w["side"] == "N" else w["x"] - w["box"][0] * 16) > 40: continue      # a door farther inside the room: it cut a slit into the wall at its edge (Kazalt 737 behind the door to 747, 2026-12-30)
            al, de = (X - w["x"], w["box"][1] * 16 - Y) if w["side"] == "N" else (Y - w["y"], w["box"][0] * 16 - X)
            h = np.where(~Kn & ~inbox_ & (np.abs(al) < w["wide"] / 2 + 3) & (de > -8) & (de < 40), float(w["z"]) - 1.0, np.where(~Kn & ~inbox_ & (np.abs(al) < w["wide"] / 2 + 3) & (de >= 40), LAKE - 400.0, h))
    for x_0, x_1, y_0, y_1, top_, sharp in UPRIGHT.get(n, []):
        m = smooth(x_0 - 24, x_0 + 12, X) * ((X < x_1) if sharp == "x" else smooth(x_1 + 24, x_1 - 12, X)) * smooth(y_0 - 24, y_0 + 12, Y) * ((Y < y_1) if sharp == "y" else smooth(y_1 + 24, y_1 - 12, Y))
        h = h * (1 - m) + np.maximum(h, top_ + 14 * small + 16 * hill - 9.0 * smooth(16, 0, (x_1 - X) if sharp == "x" else (y_1 - Y))) * m
    for sd_, u_, z_ in NICHES.get(n, []): al, de = (X - u_, by * 16 - Y) if sd_ == "N" else (Y - u_, bx * 16 - X); h = np.where((np.abs(al) < 12) & (de > -4) & (de < 21), np.minimum(h, z_ - 9.0), h)
    gy, gx = np.gradient(h, RES); slope = np.hypot(gx, gy); at = lambda x, y: (min(S[0] - 1, max(0, int((y - y0 * 16) / RES))), min(S[1] - 1, max(0, int((x - x0 * 16) / RES))))
    pick = lambda mask, k, apart: _pick(np.argwhere(mask), k, apart / RES, r); place = lambda y, x: (round((x + .5) * RES + x0 * 16, 1), round((y + .5) * RES + y0 * 16, 1)); behind = G_back if G else (left > -30) | (over > -30)
    L_ = hn if G else low      # rooms high above the lowest one have their mushrooms, vines and falls too (2026-12-27)
    near_ = (dk > 8) & (dk < 210); glow = [[*place(y, x), round(float(h[y, x]), 1), r.randint(0, 359), round(r.uniform(.7, 1.5), 2)] for y, x in pick(near_ & (slope < .55) & (h > LAKE + 3) & (h < L_ + 190) & (~front | (h < hn + 6)), round(T['glow'] * len(G or [0]) ** .7) if T else 46, 26)]
    up = [[*place(y, x), round(float(h[y, x]) - 4, 1), r.randint(0, 359), round(r.uniform(7, 16), 1), round(r.uniform(22, 78), 1)] for y, x in pick((dk > 26) & (dk < 330) & (slope < .8) & behind & (not (T and T.get('cut'))) & (h > LAKE - 30) & (h < L_ + 150), 60, 24)] if not keep else []
    up += [[*place(y, x), round(float(h[y, x]) - 4, 1), r.randint(0, 359), round(r.uniform(6, 12), 1), round(r.uniform(12, 30), 1)] for y, x in pick((dk > 50) & (dk < 330) & front & ~behind & (not (T and T.get('cut'))) & (h > LAKE - 60) & (h < LAKE + 8), 26, 34)]
    up = up[::T.get('thorns', 1)] if T else up      # fewer dripstones from below
    down = [[*place(y, x), round(low + max(0, hi - low - 90) + r.uniform(235, 300), 1), r.randint(0, 359), round(r.uniform(9, 22), 1), round(r.uniform(50, 135), 1)] for y, x in pick((deep > (12 if T and G else -20)) & (deep < 120) & (cut > .5), 40, 30)] if (not keep or hewn) and not (T and T.get('cut')) else []
    vines = [[*place(y, x), round(float(h[y, x]), 1), round(math.degrees(math.atan2(-gx[y, x], -gy[y, x]))), round(r.uniform(24, 70), 1)] for y, x in pick((slope > 1.6) & (h > L_ + 40) & (h < L_ + 170) & (dk > 6) & (dk < 130) & behind, round(T['vines'] * len(G or [0]) ** .7) if T else 70, 20)] if not keep or hewn else []
    shaft = [[round(q["x"] + (0 if q["yaw"] == 0 else 40)), round(q["y"] + (40 if q["yaw"] == 0 else 0)), 1.0] for q in falls[:2]] + [[round((bx + bw * r.uniform(.35, .6)) * 16), round((by + bh * r.uniform(.35, .6)) * 16), .8]]
    more = {}
    if T:
        cx, cy = (bx + bw / 2) * 16, (by + bh / 2) * 16; shaft = [q[:2] + [.8] for q in shaft]
        for _ in range(60):
            if len(shaft) >= (T["shafts"] and T["shafts"] + len(G or [0]) - 1): break
            q = [round(r.uniform(bx * 16, (bx + bw) * 16)), round(r.uniform(by * 16, (by + bh) * 16)), .7]
            if all(math.hypot(q[0] - v[0], q[1] - v[1]) > 130 for v in shaft): shaft.append(q)
        shaft = SHAFTS.get(n) or shaft[:(T["shafts"] and T["shafts"] + len(G or [0]) - 1)]
        wisps = []
        for _ in range(200):
            if len(wisps) >= T.get("wisps", 0): break
            x, y = r.uniform(bx * 16 - 200, (bx + bw) * 16 + 160), r.uniform(by * 16 - 200, (by + bh) * 16 + 160); a_, b_ = at(x, y)
            if dk[a_, b_] > 40 and all(math.hypot(x - q[0], y - q[1]) > 120 for q in wisps): wisps.append([round(x), round(y), round(max(LAKE + 16, low - 40) + r.uniform(0, 60 if T.get('cut') else 24))])
        more = dict(look=T, name=look_of(n), low=low, hi=hi, wisps=wisps)
    # Rocks with a dark way through them where a door in the south or east leads into a room that cannot be joined (a causeway into nothing before, user 2026-12-27: 'zeigt Wasser und nichts .. dann lieber dort ne Mauer und einen Durchgang'),
    # and a wall of rock where a sign of the original hangs but the next room begins right behind (149).  own = the room it belongs to; joined = seen only from there
    screens = []
    if not keep:
        for w in ways:
            if w["out"]: continue
            side, b_, z_ = w["side"], w["box"], w["z"]; ew = side in "EW"; c_ = w["y"] if ew else w["x"]; o_ = 1 if side in "SE" else -1; mid = w["x"] if ew else w["y"]; e0, e1 = (16 * b_[0], 16 * (b_[0] + b_[2])) if ew else (16 * b_[1], 16 * (b_[1] + b_[3]))
            arch = mid - 32 if o_ < 0 else mid; pl_ = (e0 if arch < e0 + 24 else arch) if o_ < 0 else (e1 if arch > e1 - 24 else arch)      # where marks.gd puts the arch
            spot = lambda along, out: at(*((pl_ + o_ * out, c_ + along) if ew else (c_ + along, pl_ + o_ * out)))
            if o_ < 0 and all(any(h[spot(k * (w["wide"] / 2 + 20), d_)] > z_ + 34 for d_ in (14, 22, 30)) for k in (-1, 1)) and any(h[spot(0, d_)] > z_ + 34 for d_ in (14, 26, 38, 50, 62, 70)): continue      # the rock of the cave closes round the arch
            lie = {}                     # what one walks on beside and behind the arch may not be covered: how much rock fits in there
            for (x, y), c in C.items():
                if c[3] or c[4] == 7: continue
                u0, u1, v0, v1 = (y * 16 - c_, y * 16 + 16 - c_, (x * 16 - pl_) * o_, (x * 16 + 16 - pl_) * o_) if ew else (x * 16 - c_, x * 16 + 16 - c_, (y * 16 - pl_) * o_, (y * 16 + 16 - pl_) * o_); v0, v1 = min(v0, v1), max(v0, v1)
                if u0 > -w["wide"] / 2 - .5 and u1 < w["wide"] / 2 + .5 and v0 < 34: continue      # the way itself
                lie[(u0, u1, v0, v1)] = 16.0 * c[2]
            for m_, (ox, oy, oz) in (G or {n: (0, 0, 0)}).items():      # nor a ladder
                for l in (ALL_[m_] if G else D).get("ladders") or []:
                    if l["low"] + oz < z_ + 60 and l["top"] + oz > z_ - 40: u_, v_ = (l["y"] + 16 * oy - c_, (l["x"] + 16 * ox - pl_) * o_) if ew else (l["x"] + 16 * ox - c_, (l["y"] + 16 * oy - pl_) * o_); lie[(u_ - 9, u_ + 9, v_ - 9, v_ + 9)] = z_
            def room_(a_, b2_, t_): return not any(u0 < b2_ and u1 > a_ and v0 < t_ + 6 and v1 > 5 and zz > z_ - 44 for (u0, u1, v0, v1), zz in lie.items())
            best = max(((la + lb + 1.5 * t_, la, lb, t_) for la in (30, 22, 14, 7) for lb in (30, 22, 14, 7) for t_ in (32, 22, 14) if room_(-w["wide"] / 2 - la, w["wide"] / 2 + lb, t_)), default=(0, 7, 7, 14))
            _, la, lb, t_ = best; below = [zz for (u0, u1, v0, v1), zz in lie.items() if u0 < w["wide"] / 2 + lb and u1 > -w["wide"] / 2 - la and v0 < t_ + 3 and v1 > 5]
            w["dark"] = pl_ + o_ * (2.5 + .8 * t_)
            hang = any(zz <= z_ - 44 for zz in below)      # one walks along under it: a stone frame, no rock down to the floor
            screens.append(dict(own=w["own"], side=side, plane=pl_, a=c_ - w["wide"] / 2 - la, b=c_ + w["wide"] / 2 + lb, low=z_ - 12 if hang else max([min(LAKE, z_ - 60) - 6] + [zz - 2 for zz in below if zz < z_ - 8]) if below else min(LAKE, z_ - 60) - 6, top=z_ + 64, thick=t_, lump=1, holes=[[c_, w["wide"], z_, 1]], signs=[], joined=0))
        for m_, (ox, oy, oz) in (G or {n: (0, 0, 0)}).items():
            Q = ALL_[m_] if G else D; b_ = BOX[m_]
            for side in "NW":
                got = [c for c in Q["cells"] if 0x11 <= c[4] <= 0x18 and (c[4] >= 0x15) == (side == "W") and not c[3]]
                if not got or n in NICHES or _has_tablet(m_): continue
                ns = side == "N"
                signs = [[(c[0 if ns else 1] + (ox if ns else oy)) * 16 + 8, 16 * c[2] + oz + 34] for c in got]; signs = signs[:1] if len({(q[1]) for q in signs}) == 1 and abs(signs[0][0] - signs[-1][0]) < 20 else signs
                screens.append(dict(own=m_, side=side, plane=(b_[1] if ns else b_[0]) * 16, a=min(q[0] for q in signs) - 34, b=max(q[0] for q in signs) + 34, low=min(q[1] for q in signs) - 60, top=max(q[1] for q in signs) + 34, thick=20, holes=[], signs=signs, joined=0))
    ridge_doors = {}
    if G and not keep:
        O = {}
        for m_, (ox, oy, oz) in G.items():
            b_ = ALL_[m_]["box"]; O.update({(c[0] + ox, c[1] + oy): (m_, 16 * c[2] + oz) for c in ALL_[m_]["cells"] if not c[3] and c[4] != 7})
        for q, z_ in fill.items(): O[q] = (0, z_)
        free = {}                        # cells of the joined doors: there it stays open
        for m_, (ox, oy, oz) in G.items():
            for k_, e in enumerate(ALL_[m_]["exits"]):
                if joined(G, m_, e, ALL_):
                    for c in e["cells"]: free[(c[0] + ox, c[1] + oy)] = (m_, k_)
        E_ = {}; cross = open_[1] if open_ else set(); shut_ = open_[4] if open_ else {}; wide_ = open_[3] if open_ else set()
        for (x, y), (ma, za) in O.items():
            for dx, dy in ((1, 0), (0, 1)):
                for k in range(1, 9):      # two rooms that face each other but have no way between them are parted by rock, else it looks as if one could go on there (user 2026-12-28)
                    q = (x + dx * k, y + dy * k)
                    if q not in O:
                        c = C.get(q)
                        if c is not None and 16 * c[2] > za + 24: break      # rock stands between them
                        continue
                    mb, zb = O[q]
                    if k > 4 and (not ma or not mb or any(e["to"] == mb for e in ALL_[ma]["exits"])): break
                    if mb != ma and ma and mb and not ((x, y) in free and q in free) and zb - za >= -64 and (zb - za <= 64 or k <= 2) and max(za, zb) - min(za, zb) < 260:
                        if ((x, y), q) in cross or k > 1 and tuple(sorted((ma, mb))) in wide_ and abs(za - zb) > 16 * k and any(joined(G, ma, e, ALL_) and e["to"] == mb for e in ALL_[ma]["exits"]): break      # open, or a ledge over a gap between two rooms that do hang together
                        E_[(dx, (x + 1) if dx else (y + 1), k - 1, ma, mb, y if dx else x)] = (za, zb)
                    break
        for key in sorted(E_):
            dx, e_, gap_, ma, mb, u = key
            if (dx, e_, gap_, ma, mb, u - 1) in E_ and abs(max(E_[(dx, e_, gap_, ma, mb, u - 1)]) - max(E_[key])) <= 16: continue      # not the first of its run
            run = [u]
            while (nx := (dx, e_, gap_, ma, mb, run[-1] + 1)) in E_ and abs(max(E_[nx]) - max(E_[nx[:5] + (run[-1],)])) <= 16: run.append(run[-1] + 1)
            zs = [z_ for v in run for z_ in E_[(dx, e_, gap_, ma, mb, v)]]; hi_ = max(zs); t_ = 14 if gap_ == 0 else min(44, 16 * gap_ - 4); mid = (e_ + gap_ / 2) * 16
            cell = lambda v: ((e_ - 1, v), (e_ + gap_, v)) if dx else ((v, e_ - 1), (v, e_ + gap_)); end = lambda v: any(q in free for q in cell(v)) or cell(v) in cross      # a door or the wide way beside it?
            a_, b2_ = run[0] * 16 + (2 if end(run[0] - 1) else -3), run[-1] * 16 + 16 - (2 if end(run[-1] + 1) else -3)
            # beside a door that keeps its arch the wall is thin and ends inside the posts of the arch, whose stones stand free before it (user 2026-12-28: in 805 the arch was half sunk into the wall)
            for way in (-1, 1):
                v = run[0] - 1 if way < 0 else run[-1] + 1; k = 0
                while k < 4 and any(q in free and cell(v + way * k) not in cross for q in cell(v + way * k)): k += 1
                if not k: continue
                if gap_ == 0: t_ = 8
                mid_ = 16 * (v + way * (k - 1) / 2) + 8
                if way < 0: a_ = mid_ + 22
                else: b2_ = mid_ - 22
            if b2_ - a_ < 4: continue
            round_ = {} if 291 <= n <= 354 or len(run) >= HALL or end(run[0] - 1) or end(run[-1] + 1) else {"round": 1}      # raw rock where it stands by itself, beside a door a straight wall that holds arch and lintel
            for v in (run[0] - 1, run[-1] + 1):
                for q in cell(v):
                    if q in free: ridge_doors[free[q]] = ridge_doors.get(free[q], 0) + 1
            screens.append(dict(own=ma, side="E" if dx else "S", plane=mid - t_ / 2 - 3, a=a_, b=b2_, low=min(zs) - 30 if gap_ == 0 else max(LAKE - 6, min(zs) - 70), top=hi_ + WALL, thick=t_, ridge=1, **round_, holes=[], signs=[], joined=0))
        walls_ = [q for q in screens if q.get("ridge")]      # over a door between two pieces of such a wall it goes on
        for (m_, k_) in sorted(set(free.values())):      # over a door whose arch stands in such a wall it goes on, cut to the form of the arch
            e = ALL_[m_]["exits"][k_]
            if not shut_.get(tuple(sorted((m_, e["to"])))): continue
            ns = e["side"] in "NS"; ox, oy, oz = G[m_]; mid_ = 16 * sum(c[0 if ns else 1] for c in e["cells"]) / len(e["cells"]) + 8 + 16 * (ox if ns else oy); z_ = e["z"] + oz; at_ = 16 * (e["cells"][0][1 if ns else 0] + (oy if ns else ox)) + 8
            near_ = [q for q in screens if q.get("ridge") and not q.get("lintel") and (q["side"] == "S") == ns and abs(q["plane"] + 3 + q["thick"] / 2 - at_) < 40 and (abs(q["a"] - mid_ - 22) < 1 or abs(q["b"] - mid_ + 22) < 1)]
            if len(near_) < 2 or any(q.get("lintel") and abs(q["a"] + q["b"] - 2 * mid_) < 1 and q["side"] == near_[0]["side"] and abs(q["plane"] - near_[0]["plane"]) < 20 for q in screens): continue
            o = near_[0]; top_ = min(q["top"] for q in near_); wood = look_of(n) in ("mine", "lava")
            for a_, b2_, low_ in ([(mid_ - 26, mid_ + 26, z_ + 52)] if wood else [(mid_ - 12, mid_ + 12, z_ + 47), (mid_ - 26, mid_ - 12, z_ + 40), (mid_ + 12, mid_ + 26, z_ + 40)]):
                screens.append({k: v for k, v in dict(o, a=a_, b=b2_, low=low_, top=top_, lintel=1).items() if k != "round"})
    cuts = {m_: [] for m_ in G or {}}    # the floor models have two cells of way behind every door: where the next room begins there now they lay in its floor and flickered (user 2026-12-27)
    for m_, (ox, oy, oz) in (G or {}).items():
        if keep: break
        mine = {(c[0], c[1]) for c in ALL_[m_]["cells"]}
        for e in ALL_[m_]["exits"]:
            if not joined(G, m_, e, ALL_): continue
            dx, dy = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]; k = 0; c = e["cells"]; w_ = between(G, m_, e, ALL_)
            while k < w_ and (c[0][0] + dx * (k + 1), c[0][1] + dy * (k + 1)) in mine: k += 1      # slabs of our own stay
            xs, ys = [q[0] for q in c], [q[1] for q in c]; x_0, x_1, y_0, y_1 = 16 * min(xs) - 3, 16 * max(xs) + 19, 16 * min(ys) - 3, 16 * max(ys) + 19
            if dx: x_0, x_1 = (16 * (max(xs) + 1 + k), 16 * (max(xs) + 1 + k) + 72) if dx > 0 else (16 * (min(xs) - k) - 72, 16 * (min(xs) - k))
            else: y_0, y_1 = (16 * (max(ys) + 1 + k), 16 * (max(ys) + 1 + k) + 72) if dy > 0 else (16 * (min(ys) - k) - 72, 16 * (min(ys) - k))
            cuts[m_].append([x_0, y_0, x_1, y_1, e["side"]])
    skirts = []                          # the pieces of way through a door are thin sheets in the floor models: where no wall stands beside them any more they need sides (179, user test 2026-12-28)
    if open_:
        have = {q: z for q, (m_, z) in open_[0].items()}; have.update(fill); way_ = {}
        for m_, (ox, oy, oz) in G.items():
            bx_, by_, bw_, bh_ = BOX[m_]
            for e in ALL_[m_]["exits"]:
                if not joined(G, m_, e, ALL_): continue
                d = {"N": (0, -1), "S": (0, 1), "W": (-1, 0), "E": (1, 0)}[e["side"]]
                for c in e["cells"]:
                    for k in range(-2, 3):
                        q = (c[0] + ox + d[0] * k, c[1] + oy + d[1] * k)
                        if bx_ <= q[0] < bx_ + bw_ and by_ <= q[1] < by_ + bh_ or q in fill or have.get(q, e["z"] + oz) != e["z"] + oz or open_[0].get(q, (m_,))[0] != m_: continue
                        if k > 0 and q not in have: continue
                        way_[q] = e["z"] + oz
        for q, z_ in sorted(way_.items()):
            deep = []
            for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                o = (q[0] + i, q[1] + k); zo = way_.get(o, have.get(o)); deep.append(round(z_ - zo if zo is not None and zo > z_ - 64 else 64) if zo is None or zo < z_ else 0)
            if any(deep): skirts.append([q[0], q[1], z_] + deep)
    lake = ["".join("." if abyss or hole[y, x] or ND_near(hole, y, x) else "~" for x in range(W)) for y in range(H)]
    if DARK:
        lake = ["".join(ch if bx <= x0 + x < bx + bw and by <= y0 + y < by + bh else "." for x, ch in enumerate(row)) for y, row in enumerate(lake)]
        falls, glow, up, down, vines, shaft = [], [], [], [], [], []
        if more: more["wisps"] = []
    if keep:
        more["halls"] = _halls(n); vines = [v for v in vines if v[2] > D["box"][4] + 40] if hewn else vines; top_ = max([t for q in more["halls"] for t in q["tops"]], default=0)
        for q in more["halls"]:          # growth that hangs over the cornice, where the drawn wall is as high as that
            u = q["u0"] + r.uniform(20, 70)
            while T["vines"] and u < q["u1"] - 14:
                if q["tops"][min(len(q["tops"]) - 1, int((u - q["u0"]) / 8))] > top_ - 20: a_ = q["wall"][0] == "N"; vines.append([round(u if a_ else q["plane"] + 9, 1), round(q["plane"] + 9 if a_ else u, 1), round(top_ + 8, 1), 0 if a_ else 90, round(r.uniform(16, 44), 1)])
                u += r.uniform(55, 150) * (1 if T["vines"] > 50 else 1.8)
    o = os.path.join(ASSETS, "cavern"); os.makedirs(o, exist_ok=True)
    # Where the dark of a way out stands: behind the arch, but never behind rock (user 2026-12-28: 'Hier ist wieder Felswand im Eingang', 266 267; reckoned: about 40 of 171)
    for w in ways:
        if keep: break
        b_, sd = w["box"], w["side"]; ns = sd in "NS"; o_ = -1 if sd in "NW" else 1
        px = w["dark"] if "dark" in w and not ns else {"W": (b_[0] * 16 if w["x"] < b_[0] * 16 + 40 else w["x"] - 24) - 13, "E": (b_[0] + b_[2]) * 16 + 13}.get(sd, w["x"])
        py = w["dark"] if "dark" in w and ns else {"N": (b_[1] * 16 if w["y"] < b_[1] * 16 + 40 else w["y"] - 24) - 13, "S": (b_[1] + b_[3]) * 16 + 13}.get(sd, w["y"])
        mid = w["y"] if ns else w["x"]; e0, e1 = (16 * b_[1], 16 * (b_[1] + b_[3])) if ns else (16 * b_[0], 16 * (b_[0] + b_[2])); arch = mid - 32 if o_ < 0 else mid
        pl_ = (e0 if arch < e0 + 24 else arch) if o_ < 0 else (e1 if arch > e1 - 24 else arch); depth = abs((py if ns else px) - pl_); moved = 0
        def rock(d, u):
            X_, Y_ = (px + u, pl_ + o_ * d) if ns else (pl_ + o_ * d, py + u); a, b = int((Y_ - y0 * 16) / RES), int((X_ - x0 * 16) / RES)
            return 0 <= a < S[0] and 0 <= b < S[1] and h[a, b] > w["z"] + 1.5
        for d in range(1, int(depth) + 1):
            if any(rock(d, u) for u in range(-(w["wide"] // 2) + 3, w["wide"] // 2 - 2, 3)):
                moved = 1; at_d = pl_ + o_ * max(1.5, d - 2.5)
                if ns: py = at_d
                else: px = at_d
                break
        w["hole"] = [px, py, moved]
    for w in ways: w["box"] = list(w["box"])
    for m_, (ox, oy, oz) in (G or {n: (0, 0, 0)}).items():      # the same cave, seen from each of its rooms
        ux, uy = ox * 16, oy * 16; at_ = lambda l, *z: [[round(q[0] - ux, 1), round(q[1] - uy, 1)] + [round(q[2] - oz, 1)] * bool(z) + q[2 + bool(z):] for q in l]
        J = dict(more, abyss=int(abyss), res=RES, x=x0 * 16 - ux, y=y0 * 16 - uy, w=S[1], h=S[0], lake=LAKE - oz, water=lake, falls=[dict(q, x=q["x"] - ux, y=q["y"] - uy, top=q["top"] - oz) for q in falls], glow=at_(glow, 1), up=at_(up, 1), down=at_(down, 1), vines=at_(vines, 1), shafts=at_(shaft), posts=at_(posts, 1),
                 box=[bx * 16 - ux, by * 16 - uy, (bx + bw) * 16 - ux, (by + bh) * 16 - uy], mouths=[[round(w["hole"][0] - ux, 1), round(w["hole"][1] - uy, 1), w["z"] - oz, w["side"], w["wide"], w["out"], w["hole"][2]] for w in ways if not keep],
                 cuts=cuts.get(m_, []), skirts=[[x - ox, y - oy, z - oz] + dd for x, y, z, *dd in skirts], free=beyond(m_, G, open_[0], open_[1]) if open_ else [],
                 slabs=[[x - ox, y - oy, z - oz, int((x, y) in C and not (open_ and (x, y) in open_[2]))] for (x, y), z in fill.items()],
                 screens=[dict(q, plane=q["plane"] - (uy if q["side"] in "NS" else ux), a=q["a"] - (ux if q["side"] in "NS" else uy), b=q["b"] - (ux if q["side"] in "NS" else uy), low=q["low"] - oz, top=q["top"] - oz, holes=[[h_[0] - (ux if q["side"] in "NS" else uy), h_[1], h_[2] - oz, h_[3]] for h_ in q["holes"]], signs=[[h_[0] - (ux if q["side"] in "NS" else uy), h_[1] - oz] for h_ in q["signs"]]) for q in screens],
                 open=[[e["to"], e["cells"][0][0], e["cells"][0][1], (1 if any(q["own"] == m_ and q["side"] == e["side"] and q["joined"] and (q["signs"] or q.get("ridge")) for q in screens) else 2 if ridge_doors.get((m_, ALL_[m_]["exits"].index(e)), 0) >= 2 else 0), between(G, m_, e, ALL_)] for e in (ALL_[m_]["exits"] if G else []) if joined(G, m_, e, ALL_)],
                 next=[[k, v[0] * 16 - ux, v[1] * 16 - uy, v[2] - oz] for k, v in (G or {}).items() if k != m_])
        if T: J.update(low=low - oz, hi=hi - oz, wisps=at_(more["wisps"], 1))
        if keep and beside(n): J.update(next=beside(n), apart=1, veil=veil(n), veils=int(any(veil(q) for q in [n] + [b[0] for b in beside(n)])), near=[[b[0] * 16 + q[1], b[1] * 16 + q[2], (b[0] + b[2]) * 16 + q[1], (b[1] + b[3]) * 16 + q[2]] for q in beside(n) for b in [json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % q[0])))["box"]]])
        if not keep: J["dome"] = int(not JOIN or not G or len(G) == 1)
        if not keep: J["walk"] = list(_drawn(m_, json.load(open(os.path.join(ASSETS, "rooms", "dun%d.json" % m_))))) + [[x - ox, y - oy, round((z - oz) / 16)] for (x, y), z in fill.items()] + ends[m_]
        J["dark"] = int(DARK); (h - oz).astype("<f2").tofile(os.path.join(o, "dun%d.bin" % m_)); json.dump(J, open(os.path.join(o, "dun%d.json" % m_), "w"))
    print("  opened %d drawn cells" % len(more.get("walk", []))) if more.get("walk") else None
    print("cavern %d: %d x %d texels, heights %.0f .. %.0f, falls %d, mushrooms %d, dripstones %d + %d, vines %d, ways %d, fires %d" % (n, S[1], S[0], h.min(), h.max(), len(falls), len(glow), len(up), len(down), len(vines), len(ways), len(posts)))
    if os.environ.get("SHOW"):
        from PIL import Image
        li = np.clip(.62 + (-gx - gy) * .3 / np.sqrt(1 + slope ** 2), .15, 1.2)[..., None]; col = np.where((h < LAKE)[..., None], np.array([20, 110, 130]), np.array([120, 140, 120])); col = np.where((Kn)[..., None], np.array([210, 200, 160]), col); Image.fromarray(np.clip(col * li, 0, 255).astype(np.uint8)).save(os.environ["SHOW"] % n)
DRAWN = {}
def _drawn(n, D, bridges=False):
    if (n, bridges) not in DRAWN: DRAWN[(n, bridges)] = _drawn_(n, D, bridges)
    return DRAWN[(n, bridges)]
def _drawn_(n, D, bridges):      # what is drawn as floor beside a way but was shut in the map of the original: he may walk there (user 2026-12-25: 'alle Flaechen, die aussehen, als koennte man sie begehen').  Only cells wholly covered by level floor of the model, next to a way of the same height, no farther than three cells
    import struct
    f = os.path.join(ASSETS, "brunnen_rooms" if look_of(n) == "well" else "see_rooms" if 291 <= n <= 354 else "mine_rooms" if 227 <= n <= 269 or n == 471 else "labyrinth_rooms" if 355 <= n <= 423 or n == 738 else "kazalt_rooms" if n in (737, 739) else "palace_rooms" if look_of(n) == "palace" else "dungeon_rooms", "Dun%d_Floor.glb" % n)
    if not os.path.exists(f): return []
    b = open(f, "rb").read(); l = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + l]); B = b[28 + l:]; C = {(c[0], c[1]): c for c in D["cells"]}; top = {}; wood = {}
    def arr(i, ty, k):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); w = np.dtype(ty).itemsize * k; st = v.get("byteStride", w)
        return np.frombuffer(B, np.uint8)[o:o + st * (a["count"] - 1) + w] if st == w else np.concatenate([np.frombuffer(B, np.uint8)[o + st * q:o + st * q + w] for q in range(a["count"])]), a["count"]
    for nd in j["nodes"]:
        if "mesh" not in nd or "scale" in nd or "rotation" in nd: continue
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            name = j["materials"][p["material"]]["name"] if "material" in p else ""
            if name.startswith("flow") or "gold" in name or "indices" not in p: continue
            raw, k = arr(p["attributes"]["POSITION"], "<f4", 3); P = raw.reshape(k, 12).copy().view("<f4").reshape(-1, 3) + np.array(nd.get("translation", [0, 0, 0]))
            ty = {5121: "<u1", 5123: "<u2", 5125: "<u4"}[j["accessors"][p["indices"]]["componentType"]]; raw, k = arr(p["indices"], ty, 1); I = raw.copy().view(ty).reshape(-1, 3); T = P[I.astype(int)]
            N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(N, axis=1) + 1e-9
            for t in T[np.abs(N[:, 1]) / L > .9]:      # points every 2 units on it
                x0, x1, z0, z1 = t[:, 0].min(), t[:, 0].max(), t[:, 2].min(), t[:, 2].max(); xs = np.arange(math.ceil((x0 - 1) / 2) * 2 + 1, x1, 2.0); zs = np.arange(math.ceil((z0 - 1) / 2) * 2 + 1, z1, 2.0)
                if not len(xs) or not len(zs): continue
                X, Z = np.meshgrid(xs, zs); a, b_, c = t; d = (b_[2] - c[2]) * (a[0] - c[0]) + (c[0] - b_[0]) * (a[2] - c[2])
                if abs(d) < 1e-6: continue
                u = ((b_[2] - c[2]) * (X - c[0]) + (c[0] - b_[0]) * (Z - c[2])) / d; v = ((c[2] - a[2]) * (X - c[0]) + (a[0] - c[0]) * (Z - c[2])) / d; m = (u >= -.01) & (v >= -.01) & (u + v <= 1.01); Y = u * a[1] + v * b_[1] + (1 - u - v) * c[1]
                for x, z, y in zip(X[m], Z[m], Y[m]):
                    if float(y) > top.get((int(x), int(z)), -999): top[(int(x), int(z))] = float(y); wood[(int(x), int(z))] = "plank" in name
    if bridges:      # cells whose floor is boards over most of it: they hang free, no rock below (user 2026-12-25)
        return {(x, y) for (x, y), c in C.items() if sum(wood.get((16 * x + i, 16 * y + k), False) for i in range(1, 16, 2) for k in range(1, 16, 2)) >= 38}
    full = {}
    for (x, y), c in C.items():
        if not c[3]: continue
        q = [top.get((16 * x + i, 16 * y + k), -999) for i in range(1, 16, 2) for k in range(1, 16, 2)]; med = sorted(q)[len(q) // 2]; lev = round(med / 16)
        if abs(med - 16 * lev) < 4 and sum(abs(v - 16 * lev) < 5 for v in q) >= .90 * len(q): full[(x, y)] = lev
    out = []; edge = {(x, y): c[2] for (x, y), c in C.items() if not c[3] and c[4] == 0}
    for _ in range(3):
        new = {q: h for q, h in full.items() if q not in edge and any(edge.get((q[0] + a, q[1] + b)) == h for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}; edge.update(new); out += [[x, y, h] for (x, y), h in new.items()]
    return out
def _has_tablet(n):      # is the sign part of the floor model already (thieves)?
    f = next((f for d in ("dungeon_rooms", "brunnen_rooms", "see_rooms", "mine_rooms", "labyrinth_rooms") for f in [os.path.join(ASSETS, d, "Dun%d_Floor.glb" % n)] if os.path.exists(f)), None)
    return bool(f) and b"tablet" in open(f, "rb").read(400000)
def _halls(n):      # what is built on top of the drawn walls in the north and west, measured from their models: per wall the plane, where it begins and ends, how high it is in every 8 units (steps and gaps are bricked up to one line)
    import struct
    out = []
    for s in "NWSE":
        for k in [""] + [str(i) for i in range(2, 9)]:
            f = os.path.join(ASSETS, "palace_rooms" if look_of(n) == "palace" else "dungeon_rooms", "Dun%d_Wall%s%s.glb" % (n, s, k))
            if not os.path.exists(f): continue
            b = open(f, "rb").read(); l = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + l]); B = b[28 + l:]; pts = []
            for nd in j["nodes"]:
                for p in j["meshes"][nd["mesh"]]["primitives"] if "mesh" in nd else []:
                    if "scale" in nd or "rotation" in nd: continue
                    a = j["accessors"][p["attributes"]["POSITION"]]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); st = v.get("byteStride", 12)
                    name = j["materials"][p["material"]]["name"] if "material" in p else ""
                    if not any(q in name for q in ("brick", "timber", "plaster", "block", "coping", "small", "cornice")): continue
                    pts.append(np.frombuffer(B, np.uint8)[o:o + st * a["count"]].reshape(a["count"], -1)[:, :12].copy().view("<f4").reshape(-1, 3) + np.array(nd.get("translation", [0, 0, 0])))
            if not pts: continue
            P = np.concatenate(pts); u, pl = (P[:, 0], P[:, 2]) if s in "NS" else (P[:, 2], P[:, 0]); y = P[:, 1]; u0, u1 = float(u.min()), float(u.max()); m = max(1, int(round((u1 - u0) / 8))); tops = []
            if u1 - u0 < 20: continue
            for i in range(m):
                q = (u >= u0 + i * (u1 - u0) / m - 9) & (u <= u0 + (i + 1) * (u1 - u0) / m + 9); tops.append(round(float(y[q].max()), 1) if q.any() else None)
            last = float(y.min())
            for i, t in enumerate(tops): last = tops[i] = last if t is None else t
            hi = y > np.percentile(y, 40); out.append(dict(wall=s + k, u0=round(u0, 1), u1=round(u1, 1), plane=round(float(np.percentile(pl[hi], 50)), 1), back=round(float(pl.min() if s in 'NW' else pl.max()), 1), low=round(float(y.min()), 1), tops=tops))
    return out
def _flows(n):      # has the floor water of its own?  then the rock below keeps away from it (the water shader foams where it is shallow)
    f = os.path.join(ASSETS, "dungeon_rooms", "Dun%d_Floor.glb" % n)
    return os.path.exists(f) and b'"flow_' in open(f, "rb").read(200000)
def ND_near(hole, y, x): return hole[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any()
def _pick(cand, k, apart, r):
    out = []
    for _ in range(k * 60):
        if len(out) >= k or not len(cand): break
        y, x = cand[r.randrange(len(cand))]
        if all((y - a) ** 2 + (x - b) ** 2 > apart ** 2 for a, b in out): out.append((int(y), int(x)))
    return out
if __name__ == "__main__":
    for a in ([str(n) for n in ALL] if sys.argv[1:] == ["all"] else sys.argv[1:]):
        if os.path.exists(os.path.join(ASSETS, "rooms", "dun%s.json" % a)): main(int(a))

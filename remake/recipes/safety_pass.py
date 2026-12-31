"""Mercator Safety Pass. A small gilt badge with a blue cabochon, menu item 0x33."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece
from joinery import plain

G.start()
G.SMALL = True
P = Piece("Safety_Pass", 51)
bronze = plain(P, "pass_bronze", (142, 71, 20), .44, .36, .03, 51)
gold = plain(P, "pass_gold", (234, 162, 34), .34, .42, .035, 52)
edge = plain(P, "pass_edge", (255, 213, 94), .29, .42, .02, 53)
blue = plain(P, "pass_sapphire", (52, 73, 208), .19, .12, .01, 54)
light = plain(P, "pass_sky", (95, 169, 251), .22, .08, .01, 55)
glint = plain(P, "pass_glint", (215, 246, 255), .19, .05, .01, 56)

# The die-struck rim has clipped corners and a recessed field. Front is -Y.
def outline(inset, depth):
    x, z = 8 - inset, 5 - inset
    c = 1.15 - .45 * inset
    return [(u, -depth, 5 + v) for u, v in (
        (-x+c, -z), (x-c, -z), (x, -z+c), (x, z-c),
        (x-c, z), (-x+c, z), (-x, z-c), (-x, -z+c))]

def face(points, material):
    P.face(points, [((x+8)/16, (z+y)/16) for x, y, z in points], material)

def band(a, b, material):
    for i in range(len(a)):
        face([a[i-1], a[i], b[i], b[i-1]], material)

last = outline(.5, -.8)
face(last[::-1], gold)
for inset, depth, metal in ((0, -.38, bronze), (0, .35, gold), (.46, .88, edge),
                            (.98, .88, gold), (1.38, .52, bronze), (1.55, .52, gold)):
    row = outline(inset, depth)
    band(last, row, metal)
    last = row
face(last, gold)

# Raised wings and studs leave the seal legible at inventory size.
for sign in (-1, 1):
    for z in (2.35, 7.65):
        P.blob((5.72*sign, -.56, z), .45, edge, (1, .72, 1), 10, 6)
    for y, metal in ((-.58, bronze), (-.8, edge)):
        P.tube([(sign*x, y, z) for x, z in ((4, 3.1), (5.45, 5), (4, 6.9))], .27, metal, 8)

def ring(radius, depth):
    return [(radius*math.cos(i*math.tau/24), -depth, 5+radius*math.sin(i*math.tau/24)) for i in range(24)]

last = ring(3.55, .51)
for radius, depth, metal in ((3.28, 1.05, bronze), (3.02, 1.35, edge), (2.65, 1.35, gold),
                             (2.48, 1.14, bronze), (2.30, 1.76, blue), (1.80, 2.19, blue),
                             (1.08, 2.54, light)):
    row = ring(radius, depth)
    band(last, row, metal)
    last = row
face(last, light)
P.blob((-.8, -2.52, 5.84), .42, glint, (1, .36, 1), 12, 8)
P.blob((-.22, -2.55, 6.37), .16, glint, (1, .45, 1), 10, 6)
G.export(P.build(38), P.name)

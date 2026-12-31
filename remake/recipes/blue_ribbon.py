"""Blue Ribbon, inventory $18 and the left castle court (room 32).
One gathered strip for each loop, with a folded return and two trailing ends.
The front faces -Y. Build with python3 remake/tools/build_asset.py blue_ribbon.
"""
import math
import os
import sys
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
from homeprops import Piece, tau
from joinery import plain

G.start()
G.SMALL = True
P = Piece("Blue_Ribbon", 24)
silk = plain(P, "rib_satin", (75, 65, 227), .30, .06, .025, 801)
hem = plain(P, "rib_edge", (145, 147, 255), .32, .04, .02, 802)
lining = plain(P, "rib_lining", (49, 30, 146), .42, .02, .03, 803)


def strip(point, count, closed=False):
    """Sweep both faces around the fold. Close the selvages and cut ends."""
    widths = [-1, -.93, -.75, -.5, -.25, 0, .25, .5, .75, .93, 1]
    faces = [[], []]
    for i in range(count + 1):
        t = i / count
        rows = [[], []]
        for w in widths:
            along = point(t + .001, w) - point(t - .001, w)
            across = point(t, w + .001) - point(t, w - .001)
            normal = along.cross(across).normalized()
            for row, depth in zip(rows, (.095, -.095)):
                row.append(point(t, w) + normal * depth)
        for surface, row in zip(faces, rows):
            surface.append(row)

    def quad(a, b, c, d, material):
        P.face([a, b, c, d], [(0, 0), (1, 0), (1, 1), (0, 1)], material)

    front, back = faces
    for i in range(count):
        a, b = front[i:i+2]
        c, d = back[i:i+2]
        for j in range(len(widths)-1):
            mat = hem if j in (0, len(widths)-2) else silk
            if point is loop and i in (4, 5, 6, 7, 8, 9) and j in (4, 5):
                mat = lining
            quad(a[j], b[j], b[j+1], a[j+1], mat)
            quad(c[j+1], d[j+1], d[j], c[j], lining)
        quad(a[0], c[0], d[0], b[0], silk)
        quad(b[-1], d[-1], c[-1], a[-1], silk)
    if closed: return
    for j in range(len(widths)-1):
        quad(front[0][j], front[0][j+1], back[0][j+1], back[0][j], silk)
        quad(front[-1][j+1], front[-1][j], back[-1][j], back[-1][j+1], hem)


def loop(t, w):
    angle = t * tau
    flare = (1 - math.cos(angle)) / 2
    x = .46 + (6.42 + side*.18 - .58*w*w) * flare + .25*w*flare
    depth = 1.86*math.sin(angle) * (.65 + .55*flare)
    pleat = .62*math.cos(1.35*math.pi*w + .18*side) * (1-flare)
    y = -depth + pleat + .28*w*w + .32*w*side
    z = (.83 + 2.65*flare)*w + .48*flare + .2*math.sin(angle)
    return Vector((side*x, y, side*z))


def tail(t, w):
    # The left end is seen nearly edge-on. The right end turns toward us.
    bend = math.sin(math.pi*t)
    width = .77 + t*(1.15 + .35*side)
    x = side*(.46 + 2.7*t + .98*bend) + w*width
    y = .37 + 1.12*math.sin(t*tau+.4*side) + .53*w*w + .85*w*bend
    z = -.16 - (8.3 + .28*side)*t + (.42*w + .55*(1-w*w))*t**5
    return Vector((x, y, z))


for side in (-1, 1):
    strip(loop, 36)
    strip(tail, 17)
P.blob((0, -.42, .06), 1, lining, (1.82, 1.39, 1.62), 20, 12)
# Wrap a slightly skewed cuff around the two gathered roots.
def cuff(t, w):
    a = -tau*t
    width = 1.58 - .14*math.cos(a)
    x = width*w + .38*math.sin(a)
    y = -.49 - (1.75 - .17*w*w + .08*math.sin(5*w))*math.cos(a)
    z = .08 + 1.82*math.sin(a) - .17*w
    return Vector((x, y, z))

strip(cuff, 22, closed=True)

# The knot sits above the middle of the silhouette, at a slight slant.
tilt = Matrix.Rotation(math.radians(21), 3, "Y")
vertices = [tilt @ Vector(v) for v in P.v]
centre = (max(v.x for v in vertices) + min(v.x for v in vertices)) / 2
base = min(v.z for v in vertices)
P.v = [(v.x-centre, v.y, v.z-base) for v in vertices]
G.export(P.build(55), P.name)

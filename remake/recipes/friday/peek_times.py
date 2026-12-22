"""Shared between Friday's Peek (anim01.py) and Nigel's Idle (../nigel/idle01.py): marks in passes (60 fps) and her seat in the backpack."""
from math import *
from mathutils import Matrix as M, Vector as V
LENGTH = 480
TAIL_IN = 24          # the tail starts to slide into the pack
IN = 62               # the flap lifts, horns and eyes appear
HALF = 118            # up she comes, hands on the edge
NOTICE = 236          # Nigel turns his head
TURNBACK = 340        # and looks ahead again
OUT = 388             # she ducks away
TAIL_OUT = 412        # the tail comes back
SCALE = .62           # her size in the pack against her own model
HIP = V((-3.20, 3.02, 17.75))                                          # her hips while she leans out, in Nigel's rest space (Pack bone)
SEAT = M.Translation(HIP)@M.Rotation(radians(-113), 4, 'Z')@M.Scale(SCALE, 4)@M.Translation((0, -.05, -4.25))
HIDE = (.55, 3.0, -3.4)                                                 # own units: back and down into the pack
RIM = ((-4.32, 2.05, 18.72), (-4.20, 4.10, 18.62))                     # left and right hand on the edge, Nigel's rest space
def smooth(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def curve(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    sl = [(b[1]-a[1])/(b[0]-a[0]) for a, b in zip(keys, keys[1:])]; ds = [0]+[2*a*b/(a+b) if a*b > 0 else 0 for a, b in zip(sl, sl[1:])]+[0]
    for i, ((x, y), (xx, yy)) in enumerate(zip(keys, keys[1:])):
        if t <= xx: d = xx-x; u = (t-x)/d; return y+(yy-y)*u*u*(3-2*u)+d*u*(1-u)*((1-u)*ds[i]-u*ds[i+1])

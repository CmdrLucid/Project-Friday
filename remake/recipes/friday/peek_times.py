"""Shared between Friday's Peek (anim01.py) and Nigel's Idle (../nigel/idle01.py): marks in passes (60 fps) and her seat in the backpack."""
from math import *
from mathutils import Matrix as M, Vector as V
LENGTH = 480
TAIL_IN = 24          # the tail starts to slide into the pack
IN = 60               # the flap twitches, the first hand feels for the edge
HAND2 = 78            # the second hand
EYES = 96             # she pulls herself up until the eyes look over the edge
SLIP = 134            # slips back a little ...
CHIN = 156            # ... and up again, chin on the edge
NOTICE = 236          # Nigel turns his head
WINK = 284            # she winks at him and laughs
TURNBACK = 340        # he looks ahead again
OUT = 384             # she lets herself drop, the fingers go last
GONE = 404
TAIL_OUT = 412        # the tail comes back
SCALE = 1.            # model02 sits in the pack in her full size (the head is as big as model01's at .62)
# The edge = top of the side pocket: level at z 18.95 from x -3.1 (inside) to -4.1 (outside), y 1.8 .. 3.4 (measured, Nigel's rest space).
EDGE = 18.95; TURN = -109.; HIPS = 5.8                                 # her hip joint above her soles
HIP = V((-2.42, 2.72, 16.05))                                          # her hips with the chin on the edge (copied to PEEK_* in godot/massan.gd)
SEAT = M.Translation(HIP)@M.Rotation(radians(TURN), 4, 'Z')@M.Scale(SCALE, 4)@M.Translation((0, -.05, -HIPS))
RIM = ((-3.80, 1.98, EDGE+.16), (-3.80, 3.46, EDGE+.13))               # wrists: left (Nigel's side), right; the fingers bend down over the outer edge
def smooth(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def curve(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    sl = [(b[1]-a[1])/(b[0]-a[0]) for a, b in zip(keys, keys[1:])]; ds = [0]+[2*a*b/(a+b) if a*b > 0 else 0 for a, b in zip(sl, sl[1:])]+[0]
    for i, ((x, y), (xx, yy)) in enumerate(zip(keys, keys[1:])):
        if t <= xx: d = xx-x; u = (t-x)/d; return y+(yy-y)*u*u*(3-2*u)+d*u*(1-u)*((1-u)*ds[i]-u*ds[i+1])

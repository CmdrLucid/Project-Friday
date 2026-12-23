"""Shared between Friday's Peek (anim01.py) and Nigel's Idle (../nigel/idle01.py): marks in passes (60 fps) and her seat in the backpack."""
from math import *
from mathutils import Matrix as M, Vector as V
def smooth(x): x = min(1., max(0., x)); return x*x*(3-2*x)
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
SCALE = .76           # ONE size everywhere: peeking, crawling out, flying (user 2026-12-22: 'stoert mich das von klein nach gross werden')
# The mouth of the pack, built by ../nigel/idle01.py ('Pack mouth'): a rounded rectangle under the flap (Nigel's rest space) with a leather lip.
# The bag of look01 was solid there: she could only come through the leather (user 2026-12-22).
MOUTH = (-3.08, -.45, 1.45, 3.40); CORNER = .42; LIP = .10              # x0, x1, y0, y1 of the lip's centre line, corner radius, thickness
def lip_z(x, y): return 19.42-.22*smooth((x+2.4)/1.6)                    # centre of the lip: highest on her side
def mouth(x, y):
    """distance to the lip's centre line, negative = inside, and the direction outwards"""
    cx, cy = (MOUTH[0]+MOUTH[1])/2, (MOUTH[2]+MOUTH[3])/2; qx, qy = abs(x-cx)-(MOUTH[1]-MOUTH[0])/2+CORNER, abs(y-cy)-(MOUTH[3]-MOUTH[2])/2+CORNER; sx, sy = (1 if x > cx else -1), (1 if y > cy else -1)
    if qx > 0 and qy > 0: r = hypot(qx, qy); return r-CORNER, V((sx*qx/r, sy*qy/r, 0))
    return (qx-CORNER, V((sx, 0, 0))) if qx > qy else (qy-CORNER, V((0, sy, 0)))
EDGE = lip_z(-3, 2.4)+LIP; TURN = -100.; HIPS = 5.8                     # top of the lip; her hip joint above her soles
HIP = V((-1.96, 2.50, 17.09))                                          # her hips with the chin on the edge (copied to PEEK_* in godot/massan.gd)
SEAT = M.Translation(HIP)@M.Rotation(radians(TURN), 4, 'Z')@M.Scale(SCALE, 4)@M.Translation((0, -.05, -HIPS))
SEAT_IN = M.Translation(HIP)@M.Rotation(radians(TURN+180), 4, 'Z')@M.Scale(SCALE, 4)@M.Translation((0, -.05, -HIPS))      # the way home, head first: her seat turned by half a circle (user 2026-12-23)
RIM = ((-2.93, 1.84, EDGE+.09), (-2.93, 3.14, EDGE+.09))               # wrists on the lip: left (Nigel's side), right; the fingers bend down outside
def curve(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    sl = [(b[1]-a[1])/(b[0]-a[0]) for a, b in zip(keys, keys[1:])]; ds = [0]+[2*a*b/(a+b) if a*b > 0 else 0 for a, b in zip(sl, sl[1:])]+[0]
    for i, ((x, y), (xx, yy)) in enumerate(zip(keys, keys[1:])):
        if t <= xx: d = xx-x; u = (t-x)/d; return y+(yy-y)*u*u*(3-2*u)+d*u*(1-u)*((1-u)*ds[i]-u*ds[i+1])

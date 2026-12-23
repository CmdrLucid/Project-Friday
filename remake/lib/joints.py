"""joints.py - are the arms of a figure humanly possible?  For the STANDING model and for every frame of a clip (user 2026-12-22:
shoulder, upper arm, elbow, forearm and wrist only in natural angles, and every part must sit on the one before it).
Pure mathutils, call it from any recipe:  check_arm('left', side, shoulder, elbow, wrist, knuckles, thumb, forward)
  side = +1 for HIS left arm (+X when he looks along -Y), -1 for the right one; knuckles = direction wrist -> knuckles;
  thumb = direction of the grip towards the thumb; forward = where the chest looks; hand_root = where the hand mesh starts.
Same measures and limits as arm_angles / LIMITS in recipes/nigel/moves01.py (there with Nigel's rig built in)."""
from math import degrees, atan2, asin
from mathutils import Vector as V

LIMITS = {
    'raise':  (0, 170),     # upper arm: 0 hangs down, 90 level
    'back':   (-180, 50),   # upper arm swung behind the body
    'across': (-180, 40),   # upper arm across the chest
    'bend':   (4, 135),     # elbow, 0 = straight
    'hinge':  (20, 180),    # elbow folds forwards, upwards or inwards (hand on the back), never straight backwards or outwards
    'twist':  (-92, 80),    # forearm, 0 = thumb up
    'flex':   (-48, 48),    # wrist towards palm / back of the hand
    'side':   (-20, 35),    # wrist towards little finger / thumb
    'gap':    (0, .35),     # hand root beside the end of the forearm, in units of the forearm's length / 10
}


def arm_angles(side, shoulder, elbow, wrist, knuckles, thumb, forward=(0, -1, 0), hand_root=None):
    s, e, w = V(shoulder), V(elbow), V(wrist)
    u, f = (e-s).normalized(), (w-e).normalized()
    k, th, ahead = V(knuckles).normalized(), V(thumb).normalized(), V(forward).normalized()
    out = V((0, 0, 1)).cross(ahead).normalized()*side      # 2026-12-23: had the wrong sign for chests turned more than 30 degrees
    deg = lambda x: degrees(asin(max(-1, min(1, x))))
    a = {'raise': degrees(u.angle(V((0, 0, -1)))), 'back': deg(-u.dot(ahead)), 'across': deg(-u.dot(out)), 'bend': degrees(u.angle(f))}
    fold = f-u*f.dot(u)                                     # where the forearm folds to
    a['hinge'] = deg(max(fold.normalized().dot(q) for q in (ahead, V((0, 0, 1)), -out))) if fold.length > .08 else 90.
    up, t = -u+f*u.dot(f), th-f*th.dot(f)
    # The more the arm is stretched, the more the shoulder turns with it: twist counts from 40 degrees of bend on.
    a['twist'] = side*degrees(atan2(-f.dot(up.cross(t)), up.dot(t)))*min(1, max(0, (a['bend']-8)/40)) if up.length > .02 and t.length > .02 else 0.
    flat, fp = k-th*k.dot(th), f-th*f.dot(th)
    a['flex'] = degrees(atan2(th.dot(fp.cross(flat)), fp.dot(flat)))
    a['side'] = deg(f.dot(th))-deg(k.dot(th))
    if hand_root is not None:
        d = V(hand_root)-w
        a['gap'] = (d-f*d.dot(f)).length/((w-e).length/10)
    return a


def check_arm(name, side, *args, stop=True, quiet=False, **more):
    """Prints the angles, raises when one is not natural (stop=False: returns the list of faults, for whole clips)."""
    a = arm_angles(side, *args, **more)
    bad = ['%s %.0f (allowed %g .. %g)' % (k, v, *LIMITS[k]) for k, v in a.items() if not LIMITS[k][0] <= v <= LIMITS[k][1]]
    if not quiet:
        print('arm', name, ' '.join('%s %.1f' % q for q in a.items()), 'FAULT' if bad else 'ok', flush=True)
    if bad and stop:
        raise ValueError('arm %s not natural: %s' % (name, ', '.join(bad)))
    return bad

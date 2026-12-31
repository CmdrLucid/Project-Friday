"""The hurt dog of the Greenmaze (type 77, room 560; user 2026-12-31: 'fehlt uns da ein 3D-Modell fuer den verletzten Hund').
The dog of massan_animals.py, the same animal, after the sprite (graphic 78, two frames): he lies on his chest, head flat on the ground, eyes shut, ears hanging, rump a little higher, one hind leg stretched out behind,
tail limp on the ground; dusty coat, two scratches on the thigh.  Clip Stand = slow heavy breathing with an ear that twitches (Walk = the same: he never walks).
python3 remake/tools/build_asset.py massan_dog_hurt"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import sin, cos, pi, tau, sqrt
import massan_animals as A
from mathutils import Matrix as M, Vector as V
rot, T = A.rot, A.T
stroke_, egg_, whole = A.stroke, A.egg, A.dog
DUSTY = {'Lower': 'ead9bb', 'Foot': 'dcc6a0', 'Upper': 'f1e5cb', 'Tail': 'eee2c8'}      # the coat of the lower parts is brown with dust
def dusty(joint, col): return next((c for k, c in DUSTY.items() if joint.startswith(k)), 'f3e6cf' if joint == 'Body' else col) if col in ('f7edda', 'fff9e9') else col
def egg(joint, col, center, size, angles=(0, 0, 0), n=10, rings=7, taper=0):
    if col == '49262a': size = (size[0] * .97, size[1] * .93, size[2] * .45)      # only the line of the shut mouth
    egg_(joint, dusty(joint, col), center, size, angles, n, rings, taper)

def stroke(joint, col, points, n=9, axis=A.X):      # no tongue: his mouth is shut
    if col not in ('e27668', 'b44d48'): stroke_(joint, dusty(joint, col), points, n, axis)

def shut(head, center, normal, width, iris):      # a lid with a dark curved line, outer end lower
    p, s = V(center), 1 if center[0] > 0 else -1
    A.egg(head, 'f3e4cc', p, (width * 1.05, width * .75, width * .8), (0, 0, s * .5), 12, 7)
    q = [(-.95, .12), (-.5, -.22), (0, -.34), (.5, -.26), (1.0, .04)]
    stroke_(head, '2b1a18', [(p.x + s * x * width * .95, p.y - width * (.98 - .42 * max(0, x) ** 2 - .1 * x * x), p.z + z * width, w, w) for (x, z), w in zip(q, (0, .085, .105, .085, 0))], 6)

def dog():
    whole()
    for i, p in enumerate(A.coords):      # the neck lies flat behind the head, no hump
        if A.weights[i] == 'Body' and p.y < -1.0 and p.z > 8.0: k = A.smooth((-1.0 - p.y) / 2.5); A.coords[i] = V((p.x, p.y, 8.0 + (p.z - 8.0) * (1 - .72 * k)))
    for i, (tint, light) in enumerate(A.colors):      # dust and dirt: darker on the belly, the legs and in patches
        p = A.coords[i]; d = .5 + .5 * sin(1.1 * p.x + .9 * p.y + 1.7) * sin(.8 * p.y - 1.3 * p.z + .6)
        if A.weights[i] not in ('Head', 'Jaw', 'Ear.L', 'Ear.R'): light -= .16 * A.smooth((d - .45) / .4) + .05 * A.smooth((6.5 - p.z) / 3)
        else: light -= .12 * A.smooth((d - .5) / .4)
        A.colors[i] = (tint, light)
    for k in range(2):      # scratches on the thigh that lies uppermost
        y = 2.7 + .95 * k; stroke_('UpperRear.L', 'a8453c', [(3.0, y - .4, 7.8, 0, 0), (3.24, y - .1, 7.1, .08, .14), (3.24, y + .2, 6.3, .08, .15), (2.98, y + .4, 5.6, 0, 0)], 6)

PAW = {'Front.L': (2.7, -8.1, 0.0), 'Front.R': (-3.5, -6.9, 0.0), 'Rear.L': (3.7, 1.0, 0.0), 'Rear.R': (-3.5, 9.0, 0.0)}      # where the feet lie (x, y; lifted by their own height)
def motion(u, walking, chicken):
    a = tau * u; breath = .5 - .5 * cos(2 * a); m = {}; B = A.bones
    local = lambda key, r: A.turn(B[key][0], r)
    body = T((0, .4, -4.12 + .14 * breath)) @ local('Body', rot(.09 - .010 * breath, .08, 0)); m['Body'] = body
    m['Head'] = T((.5, -1.4 - .05 * breath, -8.20 + .05 * breath)) @ local('Head', rot(.10, .20, .24))
    m['Jaw'] = m['Head'] @ local('Jaw', rot(-.20))
    m['Tail'] = body @ local('Tail', rot(-2.12, 0, 0) @ rot(0, 0, 1.25 + .05 * sin(a)))
    for s, k in A.sides: m['Ear' + k] = m['Head'] @ local('Ear' + k, rot(.35, s * (1.02 - .22 * A.pulse(u, .30 if s > 0 else .72, .05)), 0))
    for k, (H, K, F) in A.legs.items():
        s = 1 if k.endswith('.L') else -1; hind = k.startswith('Rear'); x, y, _ = PAW[k]; back = k == 'Rear.R'
        r = rot(-1.15 if back else .12, 0, s * -.12); foot = V((x, y, -min((r @ p).z for p in A.soles[k]) + .02)); hip = body @ H; axis = foot - hip; top, low = (K - H).length, (F - K).length
        if axis.length > top + low - .06: foot = hip + axis.normalized() * (top + low - .06); foot.z = max(foot.z, -min((r @ p).z for p in A.soles[k]) + .02); axis = foot - hip
        n = max(axis.length, abs(top - low) + .05); length = (top * top - low * low + n * n) / (2 * n); d = axis.normalized()
        pole = V((s * 1.0, -.55 if hind and not back else .35, .35)); bend = (pole - d * d.dot(pole)).normalized(); knee = hip + d * length + bend * sqrt(max(0, top * top - length * length)); knee.z = max(knee.z, 1.45)
        aim = lambda p, q, v, w: T(v) @ (q - p).rotation_difference(w - v).to_matrix().to_4x4() @ T(-p)
        m['Upper' + k] = aim(H, K, hip, knee); m['Lower' + k] = aim(K, F, knee, foot); m['Foot' + k] = T(foot) @ r @ T(-F)
    low = {}      # nothing under the ground: the picture is lifted joint by joint, legs excepted
    for p, w in zip(A.coords, A.weights): z = (m[w] @ p).z; low[w] = min(low.get(w, 9.0), z)
    for w, z in low.items():
        if z < 0: m[w] = T((0, 0, -z)) @ m[w]
    return m

A.egg, A.stroke, A.eye, A.dog, A.motion = egg, stroke, shut, dog, motion
if __name__ == '__main__':
    A.OUT.mkdir(exist_ok=True, parents=True); A.GAME.mkdir(exist_ok=True, parents=True)
    A.build('Dog_Hurt')

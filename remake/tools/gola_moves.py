#!/usr/bin/env python3
"""gola_moves.py [PICTURE.png] : clips for Codex's new Gola (monsters/gola02, 44 bones: whole body with arms, wings, tail; the old one was a neck with a head) -> game/near/monsters/Gola.glb.
Stand 4.0 s (breathes, neck sways, wings and tail work), Attack 1.6 s (rears back, head and right claws come down at 0.9 s), Breath 1.8 s (neck back, jaw wide and forward from 0.75 to 1.4 s), Hit 0.57 s; names and lengths of the old clips.
Turns are given in the axes of the figure (x to its left, y up, z forward), degrees; the soles stay: legs do not move.  No Blender.  With PICTURE: the poses drawn by numpy."""
import os, sys
import numpy as np
from scipy.spatial.transform import Rotation as R
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from face_shapes import Glb, N
A = os.path.expanduser("~/.landstalker_remake/assets/"); SRC = A + "monsters/gola02/Gola_Leicht.glb"; FPS = 30; sin = np.sin; tau = 2 * np.pi
def bump(t, *k):
    """smooth curve through (time, value) points"""
    for (a, u), (b, v) in zip(k, k[1:]):
        if t <= b: s = min(1, max(0, (t - a) / (b - a))); s = s * s * (3 - 2 * s); return u + (v - u) * s
    return k[-1][1]
NECK = ["N0", "N1", "N2", "N3", "N4"]; TAIL = ["Tail%02d" % i for i in range(1, 13)]
def idle(t, T, much=1.0):
    p = tau * t / T; o = {"Chest": (1.6 * much * sin(p * 2), 0, 0), "Head": (1.5 * sin(p + .9), 4 * sin(p + .3), 1.5 * sin(p)), "Jaw": (3 + 3 * sin(p * 2 + .5), 0, 0)}
    for i, n in enumerate(NECK): o[n] = (1.3 * sin(p * 2 - .5 * i), 2.6 * sin(p - .45 * i), 1.2 * sin(p - .5 * i))
    for i, n in enumerate(TAIL): o[n] = (0, (1.0 + .28 * i) * sin(p - .42 * i), 0)
    for s, sg in (("L", 1), ("R", -1)):
        o["Wing." + s] = (0, 0, sg * (3.0 + 4.0 * sin(p * 2 - .4))); o["Fan." + s] = (0, sg * 4.0 * sin(p * 2 - 1.1), 0); o["Fin." + s] = (0, sg * 6 * sin(p * 2 + 1), 0)
        o["UpperArm." + s] = (1.5 * sin(p * 2 + .3), 0, 0); o["Forearm." + s] = (2 * sin(p * 2 - .2), 0, 0); o["Claws." + s] = (3 * sin(p * 2 - .8), 0, 0); o["Lid." + s] = (0, 0, 0)
    return o
def plus(o, d):
    for k, v in d.items(): a = o.get(k, (0, 0, 0)); o[k] = tuple(a[i] + v[i] for i in range(3))
    return o
def attack(t):
    o = idle(t, 1.6, .5); b = bump(t, (0, 0), (.62, -1), (.88, 1.0), (1.05, .85), (1.6, 0))      # -1 = reared back, 1 = struck
    r = max(0, -b); s = max(0, b); plus(o, {n: (-9 * r + 11 * s, 0, 0) for n in NECK}); plus(o, {"Head": (14 * r - 8 * s, 0, 0), "Jaw": (30 * bump(t, (0, 0), (.55, .6), (.86, 1), (1.0, 0), (1.6, 0)), 0, 0), "Chest": (-7 * r + 10 * s, -8 * s + 5 * r, 0)})
    plus(o, {"UpperArm.R": (-52 * r + 26 * s, 0, -16 * r), "Forearm.R": (-34 * r + 14 * s, 0, 0), "Claws.R": (-24 * r + 20 * s, 0, 0), "UpperArm.L": (8 * r - 6 * s, 0, 0)}); plus(o, {"Wing.L": (0, 0, 26 * r - 10 * s), "Wing.R": (0, 0, -26 * r + 10 * s), "Fan.L": (0, -10 * r + 14 * s, 0), "Fan.R": (0, 10 * r - 14 * s, 0)})
    return plus(o, {n: (0, 3 * r - 3 * s, 0) for n in TAIL})
def breath(t):
    T = 55 / 30; o = idle(t, T, .5); b = bump(t, (0, 0), (.62, -1), (.80, .8), (1.40, .7), (T, 0)); r = max(0, -b); s = max(0, b); sway = bump(t, (0, 0), (.75, 0), (.95, -1), (1.35, 1), (T, 0))
    plus(o, {n: (-8 * r + 6 * s, 4 * sway, 0) for n in NECK}); plus(o, {"Head": (12 * r - 12 * s, 6 * sway, 0), "Jaw": (44 * bump(t, (0, 0), (.6, .25), (.78, 1), (1.38, .95), (T, 0)), 0, 0), "Chest": (-9 * r + 5 * s, 0, 0)})
    return plus(o, {"Wing.L": (0, 0, 18 * r + 8 * s), "Wing.R": (0, 0, -18 * r - 8 * s), "UpperArm.L": (5 * s, 0, 0), "UpperArm.R": (5 * s, 0, 0)})
def hit(t):
    T = 17 / 30; o = idle(t, T, 0); b = bump(t, (0, 0), (.10, 1), (T, 0)); plus(o, {n: (-9 * b, 3 * b, 3 * b) for n in NECK})
    return plus(o, {"Head": (-10 * b, 8 * b, 6 * b), "Jaw": (22 * b, 0, 0), "Chest": (-6 * b, 4 * b, 0), "Lid.L": (30 * b, 0, 0), "Lid.R": (30 * b, 0, 0), "Wing.L": (0, 0, 14 * b), "Wing.R": (0, 0, -14 * b)})
CLIPS = {"Stand": (lambda t: idle(t, 4.0), 4.0), "Attack": (attack, 1.6), "Breath": (breath, 55 / 30), "Hit": (hit, 17 / 30)}
g = Glb(SRC); J = g.j; par = {c: i for i, n in enumerate(J["nodes"]) for c in n.get("children", [])}; ID = {n["name"]: i for i, n in enumerate(J["nodes"])}
def world_turn(i): q = R.from_quat(J["nodes"][i].get("rotation", [0, 0, 0, 1])); return world_turn(par[i]) * q if i in par else q
def local(name, deg): i = ID[name]; p = world_turn(par[i]) if i in par else R.identity(); return (p.inv() * R.from_euler("xyz", deg, degrees=True) * p * R.from_quat(J["nodes"][i].get("rotation", [0, 0, 0, 1]))).as_quat()
J["animations"] = []
for clip, (f, long) in CLIPS.items():
    n = int(round(long * FPS)) + 1; ts = np.linspace(0, long, n).astype(np.float32); K = [f(float(t)) for t in ts]; tk = g.add(ts.reshape(-1, 1), "SCALAR", None, True); an = {"name": clip, "channels": [], "samplers": []}
    for name in ID:
        if name not in K[0]: continue
        q = np.array([local(name, k[name]) for k in K], np.float32)
        for i in range(1, n):
            if (q[i] * q[i - 1]).sum() < 0: q[i] *= -1
        an["samplers"].append({"input": tk, "output": g.add(q, "VEC4"), "interpolation": "LINEAR"}); an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": ID[name], "path": "rotation"}})
    J["animations"].append(an)
dst = N + "monsters/Gola.glb"; g.save(dst + ".neu"); os.replace(dst + ".neu", dst); print("gola: %d clips, %d KB -> %s" % (len(CLIPS), os.path.getsize(dst) // 1024, dst))
if len(sys.argv) > 1:
    from PIL import Image
    g = Glb(SRC); J = g.j; p = J["meshes"][0]["primitives"][0]["attributes"]; P = g.get(p["POSITION"]); W = g.get(p["WEIGHTS_0"]).astype(float); W /= W.sum(1, keepdims=True); JN = g.get(p["JOINTS_0"]); IB = g.get(J["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1); jo = J["skins"][0]["joints"]; I = g.get(J["meshes"][0]["primitives"][0]["indices"]).reshape(-1, 3)
    def pose(o):
        M = {}
        def mat(i):
            if i not in M:
                n = J["nodes"][i]; m = np.eye(4); q = R.from_quat(local(n["name"], o[n["name"]])) if n["name"] in o else R.from_quat(n.get("rotation", [0, 0, 0, 1])); m[:3, :3] = q.as_matrix() * np.array(n.get("scale", [1, 1, 1])); m[:3, 3] = n.get("translation", [0, 0, 0]); M[i] = mat(par[i]) @ m if i in par else m
            return M[i]
        S = np.stack([mat(i) for i in jo]) @ IB; H = np.c_[P, np.ones(len(P))]; return np.einsum("vk,vkij,vj->vi", W, S[JN], H)[:, :3]
    shots = [("Stand", 0.5), ("Attack", .62), ("Attack", .90), ("Breath", .62), ("Breath", 1.1), ("Hit", .1)]; im = Image.new("L", (6 * 300, 320), 20)
    for k, (c, t) in enumerate(shots):
        V = pose(CLIPS[c][0](t)); V = V @ R.from_euler("y", -35, degrees=True).as_matrix().T; V = V @ R.from_euler("x", 18, degrees=True).as_matrix().T; a = np.zeros((320, 300)); z = np.full((320, 300), -1e9); T = V[I]; nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
        C = np.concatenate([T.mean(1), (T[:, 0] + T[:, 1]) / 2, (T[:, 1] + T[:, 2]) / 2, T[:, 0]]); L = np.tile(np.clip(nrm @ np.array([.4, .7, .6]), 0, 1), 4); x = (150 + C[:, 0] * 1.0).astype(int); y = (210 - C[:, 1] * 1.0).astype(int); ok = (x > 1) & (x < 298) & (y > 1) & (y < 318); o = np.argsort(C[:, 2])
        for dx in (0, 1):
            for dy in (0, 1): s = o[ok[o]]; a[y[s] + dy, x[s] + dx] = 50 + 200 * L[s]
        im.paste(Image.fromarray(a.astype(np.uint8)), (k * 300, 0))
    im.save(sys.argv[1])

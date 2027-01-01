#!/usr/bin/env python3
"""face_shapes.py - gives the finished figures a face that moves (user 2026-12-24: 'dass die Charaktere keine Mimik oder Gestik haben ... wirkt in 3D schlecht').
    face_shapes.py FIGURE [SOURCE.glb [TARGET.glb]]      FIGURE = nigel kayla wally ink old_man friday; default: the game copy, in place
Works on the finished GLB, no Blender: the parts of the face (skin, lips, brows, beak) are taken out of the body as a small mesh of their own ('Face', same skeleton) with shape keys
    Talk = mouth open, Smile, Brows up, Brows down, Shut (only who has no lids)
At rest nothing differs from the model the user approved.  Mouth cavities and lids are thin patches that lie folded up behind the skin until their key opens them.
godot/acting.gd drives the keys.  Run it AFTER the recipe and its *_moves.py; a model that has its Face already is refused."""
import json, os, struct, sys
import numpy as np
A = os.path.expanduser("~/.landstalker_remake/assets/"); N = A+"game/near/"
FILES = {"nigel": N+"nigel_study/charm01/Nigel.glb", "kayla": N+"kayla/Kayla.glb", "wally": N+"wally/Wally.glb", "ink": N+"ink/Ink.glb", "old_man": N+"old_man/OldMan.glb", "friday": A+"friday/anim02/Friday.glb"}
CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5122: np.int16, 5120: np.int8}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}; TC = {np.dtype(v): k for k, v in CT.items()}
KEYS = ["Talk", "Smile", "Brows up", "Brows down", "Shut"]
smooth = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))

class Glb:
    def __init__(s, p):
        b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; s.j = json.loads(b[20:20+n]); raw = b[28+n:]; s.views = [raw[v.get("byteOffset", 0):v.get("byteOffset", 0)+v["byteLength"]] for v in s.j["bufferViews"]]
    def get(s, i):
        a = s.j["accessors"][i]; d = np.dtype(CT[a["componentType"]]); c = NC[a["type"]]
        if "sparse" in a:
            q = a["sparse"]; x = np.zeros((a["count"], c), d) if "bufferView" not in a else s.get_at(a, a["bufferView"], d, c, a["count"])
            x[s.get_at(q["indices"], q["indices"]["bufferView"], np.dtype(CT[q["indices"]["componentType"]]), 1, q["count"]).ravel()] = s.get_at(q["values"], q["values"]["bufferView"], d, c, q["count"]); return x
        return s.get_at(a, a["bufferView"], d, c, a["count"])
    def get_at(s, a, view, d, c, count):
        v = s.j["bufferViews"][view]; st = v.get("byteStride", 0) or d.itemsize*c; o = a.get("byteOffset", 0); b = np.frombuffer(s.views[view], np.uint8)
        return b[(o+st*np.arange(count)[:, None]+np.arange(d.itemsize*c)[None])].copy().view(d).reshape(-1, c)
    def add(s, x, kind, target=None, lim=False, norm=False):
        x = np.ascontiguousarray(x); s.views.append(x.tobytes()); v = {"buffer": 0, "byteLength": x.nbytes}
        if target: v["target"] = target
        s.j["bufferViews"].append(v); a = {"bufferView": len(s.views)-1, "componentType": TC[x.dtype], "count": len(x), "type": kind}
        if norm: a["normalized"] = True
        if lim: a["min"], a["max"] = [float(q) for q in x.min(0)], [float(q) for q in x.max(0)]
        s.j["accessors"].append(a); return len(s.j["accessors"])-1
    def save(s, p):                                       # only what is still used
        used = set()
        for m in s.j["meshes"]:
            for q in m["primitives"]: used |= set(q["attributes"].values()) | {q["indices"]} | {i for t in q.get("targets", []) for i in t.values()}
        used |= {k["inverseBindMatrices"] for k in s.j.get("skins", [])} | {i for a in s.j.get("animations", []) for q in a["samplers"] for i in (q["input"], q["output"])}
        used = sorted(used); am = {o: n for n, o in enumerate(used)}
        for m in s.j["meshes"]:
            for q in m["primitives"]:
                q["attributes"] = {k: am[v] for k, v in q["attributes"].items()}; q["indices"] = am[q["indices"]]
                if "targets" in q: q["targets"] = [{k: am[v] for k, v in t.items()} for t in q["targets"]]
        for k in s.j.get("skins", []): k["inverseBindMatrices"] = am[k["inverseBindMatrices"]]
        for a in s.j.get("animations", []):
            for q in a["samplers"]: q["input"], q["output"] = am[q["input"]], am[q["output"]]
        s.j["accessors"] = [s.j["accessors"][i] for i in used]; holders = [h for a in s.j["accessors"] for h in [a]+([a["sparse"]["indices"], a["sparse"]["values"]] if "sparse" in a else []) if "bufferView" in h]; views = sorted({h["bufferView"] for h in holders} | {i["bufferView"] for i in s.j.get("images", []) if "bufferView" in i}); vm = {o: n for n, o in enumerate(views)}
        for h in holders: h["bufferView"] = vm[h["bufferView"]]
        for i in s.j.get("images", []):
            if "bufferView" in i: i["bufferView"] = vm[i["bufferView"]]
        out = b""; nv = []
        for i in views:
            v = dict(s.j["bufferViews"][i]); v["byteOffset"] = len(out); v["byteLength"] = len(s.views[i]); nv.append(v); out += s.views[i]+b"\0"*(-len(s.views[i]) % 4)
        s.j["bufferViews"] = nv; s.j["buffers"] = [{"byteLength": len(out)}]; t = json.dumps(s.j, separators=(",", ":")).encode(); t += b" "*(-len(t) % 4)
        open(p, "wb").write(struct.pack("<4sII", b"glTF", 2, 28+len(t)+len(out))+struct.pack("<I4s", len(t), b"JSON")+t+struct.pack("<I4s", len(out), b"BIN\0")+out)

def islands(P, I):
    _, w = np.unique(np.round(P, 4), axis=0, return_inverse=True); w = w.ravel(); par = list(range(w.max()+1))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in w[I.reshape(-1, 3)]:
        a = f(a); par[f(b)] = a; par[f(c)] = a
    r = np.array([f(a) for a in w]); return [np.where(r == k)[0] for k in np.unique(r)]

class Face:
    """collects the parts; coordinates as in the game: x to his left, y up, z to the front"""
    def __init__(s, P, I): s.P, s.I = P, I; s.isl = islands(P, I); s.take = {}; s.patches = []
    def part(s, name, x0, x1, y0, y1, z0=-99, z1=99, n=None):      # every island that lies wholly in the box; n = how many there must be, 0 = only the largest
        r = [q for q in s.isl if P_in(s.P[q], x0, x1, y0, y1, z0, z1)]
        if n and len(r) != n or not r: raise SystemExit("face_shapes: part %s: %d islands, expected %d" % (name, len(r), n))
        s.take[name] = max(r, key=len) if n == 0 else np.concatenate(r); return s
    def skin(s, parts=("skin",)):                         # z of the front of the skin at (x, y)
        ids = np.zeros(len(s.P), bool)
        for p in parts: ids[s.take[p]] = True
        T = s.I.reshape(-1, 3); T = s.P[T[ids[T].all(1)]]
        def z(x, y):
            a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); d = np.where(abs(d) < 1e-9, 1e-9, d)
            u = ((b[:, 1]-c[:, 1])*(x-c[:, 0])+(c[:, 0]-b[:, 0])*(y-c[:, 1]))/d; v = ((c[:, 1]-a[:, 1])*(x-c[:, 0])+(a[:, 0]-c[:, 0])*(y-c[:, 1]))/d; ok = (u > -1e-4) & (v > -1e-4) & (u+v < 1.0001)
            return float((u*a[:, 2]+v*b[:, 2]+(1-u-v)*c[:, 2])[ok].max()) if ok.any() else None
        return z
    def patch(s, colour, key, shut, open_, rough=.75):    # grids (rows, columns, 3): folded up, spread
        s.patches.append((colour, key, np.array(shut, np.float32), np.array(open_, np.float32), rough))
def P_in(p, x0, x1, y0, y1, z0, z1): lo, hi = p.min(0), p.max(0); return lo[0] >= x0 and hi[0] <= x1 and lo[1] >= y0 and hi[1] <= y1 and lo[2] >= z0 and hi[2] <= z1

def cavity(F, z, key, line, low, wide, colour="4a1418", proud=.06, tongue=None, teeth=None, back=.0, push=0., mid=0., rim=None, nu=13):
    """the dark inside of a mouth: line(u) = upper edge, low(u) = lower edge when open, u -1..1 over the half width"""
    def grid(a, b, d, nu=nu, nv=5):
        o, c = [], []
        for i in range(nv):
            ro, rc = [], []
            for k in range(nu):
                u = -1+2*k/(nu-1); x = mid+u*wide; y = a(u)+(b(u)-a(u))*i/(nv-1); zz = z(x, y); zz = z(x, line(u)) if zz is None else zz
                ro.append((x, y, zz+d+push*i/(nv-1))); rc.append((mid+(x-mid)*.96, line(u), z(x, line(u))+d-back))
            o.append(ro); c.append(rc)
        return c, o
    F.patch(colour, key, *grid(line, low, proud))
    if teeth: F.patch("f0ead8", key, *grid(line, lambda u: line(u)+(low(u)-line(u))*teeth*(1-.35*u*u), proud+.02, nu, 3))
    if tongue: F.patch(tongue, key, *grid(lambda u: low(u)+(line(u)-low(u))*.40*max(0, 1-(u/.72)**2), low, proud+.015, nu, 3))
    if rim: F.patch(rim, key, *grid(lambda u: low(u)+.05*(1-u*u), lambda u: low(u)-.035*(1-u*u), proud+.03, nu, 2))

# ---- the five faces: each returns {key: (part -> function(P) -> shift)} --------------------------------------------------------------------------------
def nigel(F):                                             # his smile is a thin line, he has no lips and nothing red in the mouth, teeth are fine (user 2026-12-24): a dark brown opening right under that line; with angry brows the plain line is the better face, acting.gd opens it only a little then
    z = F.skin(); L = F.line; k = np.argsort(L[:, 0]); x0, x1 = L[:, 0].min(), L[:, 0].max(); bins = np.linspace(x0, x1, 9); at = np.clip(np.digitize(L[:, 0], bins)-1, 0, 7); cx = np.array([L[at == i][:, 0].mean() for i in range(8)]); cy = np.array([L[at == i][:, 1].mean() for i in range(8)])
    mid, w = (x0+x1)/2, (x1-x0)/2*.80; line = lambda u: float(np.interp(mid+u*w, cx, cy)); low = lambda u: line(u)-.62*(1-abs(u)**2.2)
    cavity(F, z, "Talk", line, low, w, colour="3a1c14", teeth=.27, mid=mid, rim="7a4128", nu=17, proud=.06)
    F.follow = {k: (lambda p, d=d: np.stack([np.interp(p[:, 0], cx, [d[at == i][:, a].mean() for i in range(8)]) for a in range(3)], 1)) for k, d in F.linekeys.items()}
    return {}

def kayla(F):
    F.part("skin", -2.7, 2.7, 25.6, 33.1, n=0).part("upper", -.7, .7, 27.0, 27.25, 2.7, 3.1, n=1).part("line", -.8, .8, 26.95, 27.2, 2.7, 3.1, n=1).part("lower", -.55, .55, 26.7, 27.06, 2.7, 3.1, n=1).part("spot", -1., -.8, 26.6, 26.9, n=1)
    F.part("brow", -2.1, 2.1, 29.25, 29.8, 2.0, 3.0, n=2); z = F.skin(); w = .74; line = lambda u: 27.07+.05*u*u; open_ = lambda x: .36*np.clip(1-(x/w)**2, 0, 1)
    F.take["line"] = np.setdiff1d(F.take["line"], F.take["upper"])
    cavity(F, z, "Talk", line, lambda u: line(u)-.50*(1-u*u)-.02, w*.93, colour="42161a", teeth=.30)
    jaw = lambda P: smooth(27.05, 26.5, P[:, 1])*smooth(1.7, .5, abs(P[:, 0]))*smooth(1.2, 2.2, P[:, 2])
    def down(P): d = np.zeros_like(P); d[:, 1] = -.24*jaw(P); return d
    def lower(P): d = np.zeros_like(P); d[:, 1] = -open_(P[:, 0]); d[:, 2] = -.03*open_(P[:, 0]); d[:, 0] = -.08*P[:, 0]; return d
    def upper(P): d = np.zeros_like(P); d[:, 1] = .07*np.clip(1-(P[:, 0]/w)**2, 0, 1); d[:, 0] = -.08*P[:, 0]; return d
    def smile(P):
        d = np.zeros_like(P); u = abs(P[:, 0])/w; d[:, 1] = .17*u**2-.02; d[:, 0] = .20*P[:, 0]*u; d[:, 2] = -.05*u**2; return d
    def brow(up):
        def g(P): d = np.zeros_like(P); u = (abs(P[:, 0])-.62)/1.44; d[:, 1] = .34+.16*(1-u) if up else -.24*(1-u)-.03; d[:, 2] = -.07 if up else .10*(1-u); return d
        return g
    return {"Talk": {"skin": down, "lower": lower, "upper": upper, "line": upper, "spot": lambda P: down(P)}, "Smile": {"upper": smile, "line": smile, "lower": smile}, "Brows up": {"brow": brow(1)}, "Brows down": {"brow": brow(0)}}

def wally(F):
    F.part("beak", -1.7, 1.7, 23.6, 25.3, 5.3, 11.8, n=3); F.take["line"] = np.concatenate([q for q in F.isl if P_in(F.P[q], -1.51, 1.51, 24.1, 25.05, 7.3, 11.85)]); F.take["beak"] = np.setdiff1d(F.take["beak"], F.take["line"])
    a = .42; hy, hz = 24.9, 7.2; c, s = np.cos(a), np.sin(a)
    def jaw(P): y, z = P[:, 1]-hy, P[:, 2]-hz; return np.stack([0*y, c*y-s*z-y, s*y+c*z-z], 1)*smooth(6.2, 7.6, P[:, 2])[:, None]
    # the red inside lies on the lower half: its top line, a little narrower
    B = F.P[F.take["beak"]]; o, k = [], []
    for i in range(9):
        z0 = 7.6+3.7*i/8; r = B[abs(B[:, 2]-z0) < .35]; top = r[:, 1].max(); h = abs(r[r[:, 1] > top-.35][:, 0]).max()*.80; ro, rk = [], []
        for q in range(7):
            u = -1+q/3; p = np.array([[u*h, top+.05, z0]]); ro.append((p+jaw(p))[0]); rk.append((u*h*.9, top-.25, z0))
        o.append(ro); k.append(rk)
    F.patch("8e2c2c", "Talk", k, o)
    return {"Talk": {"beak": jaw, "line": lambda P: np.stack([-.06*np.sign(P[:, 0]), 0*P[:, 1]+.05, 0*P[:, 2]], 1)}}

def ink(F):
    F.part("skin", -4.6, 4.6, 15.3, 25.9, 1.5, 10.5, n=0).part("lip", -3., 3., 17.3, 18.0, 8.3, 9.7, n=2).part("nose", -1.35, 1.35, 16.5, 19.0, 8.9, 11.4); z = F.skin()
    F.take["nose"] = np.setdiff1d(F.take["nose"], F.take["lip"]); line = lambda u: 16.75-.42*u*u; w = 1.9
    cavity(F, z, "Talk", line, lambda u: line(u)-.95*np.sqrt(max(0, 1-u*u)), w, tongue="a03c3c", teeth=None, proud=.05)
    def down(P): d = np.zeros_like(P); k = smooth(17.0, 16.0, P[:, 1])*smooth(3.6, 1.6, abs(P[:, 0]))*smooth(7, 8.6, P[:, 2]); d[:, 1] = -.85*k; d[:, 2] = .55*k; return d
    def nose(P): d = np.zeros_like(P); d[:, 1] = .32; return d
    return {"Talk": {"skin": down, "nose": nose}}

def old_man(F):
    F.part("mouth", -1.6, 1.7, 20.8, 21.65, 7.1, 7.7, n=1).part("lip", -1., 1.1, 20.5, 21.0, 7.1, 7.5, n=1).part("beard", -3.4, 3.4, 21.1, 23., 6.5, 8.8).part("brow", -4.2, 4.2, 25.25, 27.4, 5.8, 8.5, n=4).part("skin", -4.7, 4.7, 19.2, 30.7, -1.4, 7.7, n=0)
    F.take["beard"] = np.concatenate([q for q in F.isl if P_in(F.P[q], -3.4, 3.4, 21.1, 23., 6.5, 8.8) and np.ptp(F.P[q][:, 0]) > 2])      # moustache and its two strands, not the wings of the nose
    F.take["eyes"] = np.concatenate([q for q in F.isl if P_in(F.P[q], -3.15, 3.15, 23.5, 26.0, 6.5, 7.8) and len(q) == 365])
    jaw = lambda P: smooth(21.7, 20.6, P[:, 1])*smooth(4.4, 1.6, abs(P[:, 0]))*smooth(3., 6., P[:, 2])
    def down(P): d = np.zeros_like(P); d[:, 1] = -.62*jaw(P); d[:, 2] = -.10*jaw(P); return d
    def mouth(P): d = np.zeros_like(P); k = np.clip((21.55-P[:, 1])/.62, 0, 1); u = np.clip(1-(P[:, 0]/1.65)**2, 0, 1); d[:, 1] = -.62*k*u; d[:, 2] = .06*k; return d
    def lip(P): d = np.zeros_like(P); d[:, 1] = -.60; d[:, 2] = .03; return d
    def beard(P): d = np.zeros_like(P); d[:, 1] = .12+.05*abs(P[:, 0])/3; return d
    def grin(P): d = np.zeros_like(P); u = abs(P[:, 0])/3.3; d[:, 1] = .42*u**2+.05; d[:, 0] = .10*P[:, 0]; return d
    def smile(P): d = np.zeros_like(P); u = abs(P[:, 0])/1.6; d[:, 1] = .22*u**2; d[:, 0] = .15*P[:, 0]; return d
    def brow(a, b):
        def g(P): d = np.zeros_like(P); u = np.clip((abs(P[:, 0])-.2)/3.9, 0, 1); d[:, 1] = a+(b-a)*u; d[:, 2] = -.12*a; return d
        return g
    # lids: skin over the eyeball, from its upper edge down (he has none that move)
    E = F.P[F.take["eyes"]]
    for s in (-1, 1):
        e = E[E[:, 0]*s > 0]; lo, hi = e.min(0), e.max(0); cx, cy = (lo[0]+hi[0])/2, (lo[1]+hi[1])/2; rx, ry = (hi[0]-lo[0])/2, (hi[1]-lo[1])/2
        def ez(x, y): q = e[np.argsort((e[:, 0]-x)**2+(e[:, 1]-y)**2)[:4]]; return q[:, 2].max()
        o, k = [], []
        for i in range(7):
            ro, rk = [], []
            for n in range(13):
                u = -1+n/6; h = np.sqrt(max(0, 1-u*u)); v = 1-1.86*i/6; x, y = cx+u*rx*1.03, cy+v*h*ry*1.03
                ro.append((x, y, ez(x, y)+.22*(h > .05))); rk.append((x, cy+h*ry*.97, ez(x, cy+h*ry*.97)+.10))
            o.append(ro); k.append(rk)
        F.patch("cb8f5f", "Shut", k, o); F.patch("76422b", "Shut", [k[-1], [(x, y, zz) for x, y, zz in k[-1]]], [[(x, y+.09, zz+.05) for x, y, zz in o[-1]], [(x, y-.13, zz+.03) for x, y, zz in o[-1]]])
    F.take.pop("eyes")
    return {"Talk": {"skin": down, "mouth": mouth, "lip": lip, "beard": beard}, "Smile": {"beard": grin, "mouth": smile, "lip": lambda P: P*0+(0, .05, 0)}, "Brows up": {"brow": brow(.42, .30)}, "Brows down": {"brow": brow(-.30, .10)}}

def friday(F):
    F.part("mouth", -.24, .33, 9.30, 9.55, .72, .83).part("skin", -.84, .84, 8.9, 10.95, -.85, .96, n=0); F.part("brow", -.65, .65, 9.95, 10.25, .5, .84, n=2)
    def down(P): d = np.zeros_like(P); k = smooth(9.42, 9.2, P[:, 1])*smooth(.6, .15, abs(P[:, 0]))*smooth(.3, .6, P[:, 2]); d[:, 1] = -.075*k; return d
    def mouth(P): d = np.zeros_like(P); u = np.clip(1-((P[:, 0]-.03)/.27)**2, 0, 1); k = np.clip((9.455-P[:, 1])/.10, 0, 1); d[:, 1] = -.155*k*u; d[:, 0] = -.10*(P[:, 0]-.03)*(1-k); d[:, 2] = .012*k*u; return d
    def smile(P): d = np.zeros_like(P); u = abs(P[:, 0]-.03)/.27; d[:, 1] = .045*u*u; d[:, 0] = .16*(P[:, 0]-.03); return d
    def brow(a, b):
        def g(P): d = np.zeros_like(P); u = np.clip((abs(P[:, 0])-.1)/.53, 0, 1); d[:, 1] = a+(b-a)*u; d[:, 2] = -.02*np.sign(a); return d
        return g
    return {"Talk": {"skin": down, "mouth": mouth}, "Smile": {"mouth": smile}, "Brows up": {"brow": brow(.14, .06)}, "Brows down": {"brow": brow(-.10, .05)}}

def main():
    who = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else FILES[who]; dst = sys.argv[3] if len(sys.argv) > 3 else FILES[who]; g = Glb(src); j = g.j
    if any(m["name"] == "Face" for m in j["meshes"]): raise SystemExit("face_shapes: %s has its Face already" % src)
    if who == "nigel":
        for m in j["materials"]:
            if m["name"] == "Lower lip": m["pbrMetallicRoughness"]["baseColorFactor"] = list(next(q for q in j["materials"] if q["name"] == "skin")["pbrMetallicRoughness"]["baseColorFactor"])
            if m["name"] in ("Tongue", "Mouth shadow"): m["pbrMetallicRoughness"]["baseColorFactor"] = [.042, .012, .007, 1.]      # the gasp of clip Hit: dark brown too
            if m["name"] == "Lip contour": m["pbrMetallicRoughness"]["baseColorFactor"] = list(next(q for q in j["materials"] if q["name"] == "lip")["pbrMetallicRoughness"]["baseColorFactor"])
        mi = next(i for i, m in enumerate(j["meshes"]) if "Determined" in m.get("extras", {}).get("targetNames", [])); mesh = j["meshes"][mi]; by = {j["materials"][q["material"]]["name"]: q for q in mesh["primitives"]}; names = mesh["extras"]["targetNames"]
        node = next(n for n in j["nodes"] if n.get("mesh") == mi); prim = by["skin"]; at = {k: g.get(v) for k, v in prim["attributes"].items()}; I = g.get(prim["indices"]).ravel().astype(np.int64); P = at["POSITION"].astype(np.float64); F = Face(P, I); F.take["skin"] = np.where((P[:, 1] > 21.5) & (P[:, 2] > 2) & (abs(P[:, 0]) < 3))[0]
        F.line = g.get(by["lip"]["attributes"]["POSITION"]).astype(float); F.linekeys = {k: g.get(by["lip"]["targets"][names.index(k)]["POSITION"]).astype(float) for k in ("Determined", "Resting face")}; moves = nigel(F); finish(g, F, moves, node, prim, at, P, I, who, src, dst, patches_only=True); return
    mi = max(range(len(j["meshes"])), key=lambda i: max(j["accessors"][p["attributes"]["POSITION"]]["count"] for p in j["meshes"][i]["primitives"]) if j["meshes"][i]["name"] not in ("Friday legs", "Friday tail", "Friday wings") else 0)
    node = next(n for n in j["nodes"] if n.get("mesh") == mi); prim = j["meshes"][mi]["primitives"][0]; at = {k: g.get(v) for k, v in prim["attributes"].items()}; I = g.get(prim["indices"]).ravel().astype(np.int64); P = at["POSITION"].astype(np.float64)
    F = Face(P, I); moves = globals()[who](F); finish(g, F, moves, node, prim, at, P, I, who, src, dst)

def strip(g, prim, at, P, T, tf, old):
    j = g.j; rest = T[~tf]; keep = np.unique(rest); mp = np.full(len(P), -1); mp[keep] = np.arange(len(keep)); wide = np.uint32 if len(keep) > 65535 else np.uint16
    if old: prim["indices"] = g.add(rest.astype(np.uint32 if len(P) > 65535 else np.uint16).reshape(-1, 1), "SCALAR", 34963)      # her Blink keys stay as they are
    else: prim["attributes"] = {k: g.add(v[keep], {2: "VEC2", 3: "VEC3", 4: "VEC4"}[v.shape[1]], 34962, k == "POSITION", j["accessors"][prim["attributes"][k]].get("normalized", False)) for k, v in at.items()}; prim["indices"] = g.add(mp[rest].astype(wide).reshape(-1, 1), "SCALAR", 34963)

def finish(g, F, moves, node, prim, at, P, I, who, src, dst, patches_only=False):
    j = g.j; F.follow = getattr(F, "follow", {}); ids = np.unique(np.concatenate(list(F.take.values()))); inside = np.zeros(len(P), bool); inside[ids] = True; T = I.reshape(-1, 3); tf = inside[T].all(1); old = [{k: g.get(v) for k, v in t.items()} for t in prim.get("targets", [])]
    if patches_only: ids = ids[:0]; old = []
    for t in old: assert abs(t["POSITION"][ids]).max() < 1e-6, "an old key moves the face parts"
    keys = [k for k in KEYS if k in moves or any(p[1] == k for p in F.patches)]+list(F.follow); nw = np.full(len(P), -1); nw[ids] = np.arange(len(ids)); prims = []
    def put(attr, idx, targets, mat):
        a = {k: g.add(v, {2: "VEC2", 3: "VEC3", 4: "VEC4"}[v.shape[1]], 34962, k == "POSITION", v.dtype != np.float32 and j["accessors"][prim["attributes"][k]].get("normalized", False)) for k, v in attr.items()}; idx = idx.astype(np.uint16)
        prims.append({"attributes": a, "indices": g.add(idx.reshape(-1, 1), "SCALAR", 34963), "material": mat, "targets": [{"POSITION": g.add(t.astype(np.float32), "VEC3", 34962, True)} for t in targets]})
    shifts = []
    for k in keys:
        d = np.zeros_like(P)
        for part, fn in moves.get(k, {}).items(): d[F.take[part]] = fn(P[F.take[part]])
        shifts.append(d[ids])
    if not patches_only: put({k: v[ids] for k, v in at.items()}, nw[T[tf]].ravel(), shifts, prim["material"])
    head = next(i for i, b in enumerate(j["skins"][node["skin"]]["joints"]) if j["nodes"][b]["name"] == "Head"); bycol = {}
    for col, key, shut, opened, rough in F.patches: bycol.setdefault((col, rough), []).append((key, shut, opened))
    lin = lambda h: [((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4)]+[1.]
    for (col, rough), group in bycol.items():
        V, D, X, Q = [], {k: [] for k in keys}, [], 0; NO = []
        for key, s, o in group:
            r, c = s.shape[:2]; n = np.cross(np.gradient(o, axis=1).reshape(-1, 3), np.gradient(o, axis=0).reshape(-1, 3)); n *= np.where(n[:, 2:3] < 0, -1, 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n[np.linalg.norm(n, axis=1) < .5] = (0, 0, 1); NO.append(n)
            V.append(s.reshape(-1, 3)); [D[k].append((o-s).reshape(-1, 3) if k == key else F.follow[k](s.reshape(-1, 3)) if k in F.follow else np.zeros((r*c, 3))) for k in keys]
            for a in range(r-1):
                for b in range(c-1): p = Q+a*c+b; X += [p, p+c, p+1, p+1, p+c, p+c+1]
            Q += r*c
        V = np.concatenate(V).astype(np.float32); J = np.zeros((len(V), 4), at["JOINTS_0"].dtype); J[:, 0] = head; W = np.zeros((len(V), 4), np.float32); W[:, 0] = 1
        j["materials"].append({"name": "Face "+col, "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": lin(col), "metallicFactor": 0, "roughnessFactor": rough}})
        put({"POSITION": V, "NORMAL": np.concatenate(NO).astype(np.float32), "TEXCOORD_0": np.concatenate([np.stack(np.meshgrid(np.linspace(0, 1, q[1].shape[1]), np.linspace(0, 1, q[1].shape[0])), 2).reshape(-1, 2) for q in group]).astype(np.float32), "JOINTS_0": J, "WEIGHTS_0": W}, np.array(X), [np.concatenate(D[k]) for k in keys], len(j["materials"])-1)
    # the body without its face
    if not patches_only: strip(g, prim, at, P, T, tf, old)
    j["meshes"].append({"name": "Face", "primitives": prims, "weights": [0.]*len(keys), "extras": {"targetNames": keys}}); j["nodes"].append({**{k: v for k, v in node.items() if k in ("skin", "translation", "rotation", "scale")}, "name": "Face", "mesh": len(j["meshes"])-1}); new = len(j["nodes"])-1; me = j["nodes"].index(node)
    for n in j["nodes"]:
        if me in n.get("children", []): n["children"].append(new); break
    else: j["scenes"][j.get("scene", 0)]["nodes"].append(new)
    size = os.path.getsize(src); g.save(dst); print("face_shapes: %s  keys %s  face %d points  %d -> %d KB" % (who, keys, len(ids)+sum(p[2].shape[0]*p[2].shape[1] for p in F.patches), size//1024, os.path.getsize(dst)//1024))
if __name__ == "__main__": main()

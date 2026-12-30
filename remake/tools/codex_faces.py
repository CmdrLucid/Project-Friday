#!/usr/bin/env python3
"""codex_faces.py [NAME ...] : takes over the figures Codex worked over on 2026-12-26 (faces, collars; user: 'du kannst das soweit uebernehmen ausser Kayla und den Herzog, Animationen muessten passen').
They have the bones, the rest pose and the face shapes of ours, only no clips: the clips of our game model go into the new file unchanged.  Refuses a figure whose bones differ (Gola: recipes/gola_moves.py).
Old files -> lktest/sicherung/codex_2026-12-26 (once).  The light version (fewer triangles, his own reduction) is taken; Nigel with all his triangles."""
import copy, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from face_shapes import Face, Glb, N
A = os.path.join(os.path.expanduser(os.environ.get("LANDSTALKER_REMAKE_ASSETS", "~/.landstalker_remake/assets")), ""); KEEP = os.path.expanduser("~/Project-Friday-Test/lktest/sicherung/codex_2026-12-26")
T = "townsfolk/%s/Leicht/%s.glb"
F = {"townsfolk/" + n: T % ("portraits01", n) for n in ("Man_Red", "Man_Blue", "Man_Brown", "Cook", "Woman_Red", "Woman_Blond", "Woman_Brown")}
F.update({"townsfolk/Sailor": T % ("portraits03", "Sailor"), "townsfolk/Old_Man_Yellow": T % ("portraits03", "Old_Man_Yellow"), "old_man/OldMan": T % ("portraits03", "OldMan"), "castle_folk/Lara": T % ("portraits03", "Lara"), "castle_folk/Dwarf": T % ("portraits05", "Dwarf"),
          "nigel_study/charm01/Nigel": "townsfolk/portraits01/Modelle/Nigel.glb", "townsfolk/Old_Woman": "townsfolk/review02/Old_Woman.glb", "monsters/Spinner_Red": "monsters/spinner01/Spinner_Red.glb", "monsters/Spinner_White": "monsters/spinner01/Spinner_White.glb"})

def seat_mouth(g, lift):
    """Keep the top edge of the old man's mouth under his moustache as he speaks."""
    mesh = next(m for m in g.j["meshes"] if m["name"] == "Face")
    p = mesh["primitives"][0]
    pos = p["attributes"]["POSITION"]
    talk = p["targets"][mesh["extras"]["targetNames"].index("Talk")]["POSITION"]
    xyz, delta = g.get(pos), g.get(talk)
    face = Face(xyz, g.get(p["indices"]))
    face.part("mouth", -1.6, 1.65, 21.05, 21.75, 7.1, 7.9, n=1)
    face.part("lip", -1.0, 1.1, 20.60, 21.11, 7.2, 7.65, n=1)
    mouth, lip = face.take["mouth"], face.take["lip"]
    xyz[mouth, 1] += lift
    xyz[lip, 1] += lift + 0.13
    xyz[lip, 2] += 0.38 * lift
    # The upper and lower edges curve up at both corners. Measure the
    # opening across each section of the mouth instead of using world height.
    x, y = xyz[mouth, :2].T
    section = abs(x[:, None] - x) < 0.12
    top = np.where(section, y, -np.inf).max(axis=1)
    bottom = np.where(section, y, np.inf).min(axis=1)
    low = (top - y) / np.maximum(top - bottom, 0.01)
    fall = lambda u: 0.56 * np.maximum(0, 1 - (u / 1.26)**2)
    delta[mouth, 1] = -low * fall(x)
    delta[mouth, 2] = 0.12 * delta[mouth, 1]
    delta[lip, 1] = -fall(xyz[lip, 0])
    delta[lip, 2] = 0.22 * delta[lip, 1]
    for i, data in ((pos, xyz), (talk, delta)):
        acc = g.j["accessors"][i]
        view = acc["bufferView"]
        if len(g.views[view]) != data.nbytes:
            raise ValueError("Expected a packed old man face")
        g.views[view] = data.tobytes()
        acc["min"], acc["max"] = data.min(0).tolist(), data.max(0).tolist()


def rest(g):
    I = {}
    for i, n in enumerate(g.j["nodes"]): I[n["name"]] = (i, n)
    return I
def take(k):
    dst = os.path.join(N, k + ".glb"); old = os.path.join(KEEP, k + ".glb")
    if not os.path.exists(old): os.makedirs(os.path.dirname(old), exist_ok=True); shutil.copy2(dst, old)
    a, b = Glb(old), Glb(A + F[k]); ra, rb = rest(a), rest(b); ja = [a.j["nodes"][i]["name"] for i in a.j["skins"][0]["joints"]]; jb = [b.j["nodes"][i]["name"] for i in b.j["skins"][0]["joints"]]
    if set(ja) != set(jb): print("%s: other bones, %s not in the new one" % (k, sorted(set(ja) - set(jb))[:6])); return False
    d = max(float(np.abs(np.array(ra[q][1].get(f, z)) - np.array(rb[q][1].get(f, z))).max()) for q in ja for f, z in (("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1]), ("scale", [1, 1, 1])))
    if b.j.get("animations"): b.j["animations"] = []
    done = {}; out = []
    def bring(i):
        if i not in done: x = a.get(i); q = a.j["accessors"][i]; done[i] = b.add(x, q["type"], None, "min" in q, q.get("normalized", False))
        return done[i]
    for an in a.j["animations"]:
        c = copy.deepcopy(an); keep = []
        for ch in c["channels"]:
            name = a.j["nodes"][ch["target"]["node"]]["name"]
            if name in rb: ch["target"]["node"] = rb[name][0]; keep.append(ch)
        c["channels"] = keep
        for q in c["samplers"]: q["input"], q["output"] = bring(q["input"]), bring(q["output"])
        out.append(c)
    if k == "old_man/OldMan": seat_mouth(b, 0.24)
    b.j["animations"] = out; b.save(dst + ".neu"); os.replace(dst + ".neu", dst)
    n = Glb(dst); tri = lambda g: sum(g.j["accessors"][p["indices"]]["count"] // 3 for m in g.j["meshes"] for p in m["primitives"])
    print("%-28s %6d -> %6d triangles, %4d -> %4d KB, %d clips, rest pose off by %.4f" % (k, tri(a), tri(n), os.path.getsize(old) // 1024, os.path.getsize(dst) // 1024, len(out), d)); return True
if __name__ == "__main__":
    for k in F:
        if not sys.argv[1:] or os.path.basename(k) in sys.argv[1:]: take(k)

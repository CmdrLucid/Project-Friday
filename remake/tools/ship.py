#!/usr/bin/env python3
"""ship.py pack OUT [--from DIR ..] | unpack PACK ASSETS | check PACK ASSETS   -- the ready made files of the remake (remake/models + remake/room_models) small for the way to the player (user 2026-12-27).
Almost three quarters of the 1.8 GB are corners and triangles, stored far finer than anybody can see.  In the pack: corners on a grid (1/256 unit, finer for small things; one grid per file and only powers of two, so that pieces that
touch still touch), normals as two numbers of 11 bit, picture coordinates in 1/8192, everything as differences with the bytes sorted, then lzma; what is there twice (blocks, pictures, whole files) only once.  Triangles, bones, clips, heights: exact.
unpack makes normal .glb of it on the player's machine; every picture then lies ONCE in textures/ and the .glb points to it (as pack_rooms.py does).  Needs numpy only.  Every file has its checksum in the pack.
The same pack is not unpacked twice (<assets>/ship.json); prints 'progress <percent> <text>' for the starter (landstalker/firstrun.py).
File: 'LKSHIP1\\n', blocks (lzma), directory (json, lzma), 8 bytes its place."""
import hashlib, json, lzma, os, struct, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MAGIC = b"LKSHIP1\n"; BLOCK = 48 << 20
DT = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
FILTER = [{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME, "dict_size": 1 << 26}]
md5 = lambda b: hashlib.md5(b).hexdigest()

# ---- one array <-> bytes ----
def _sort(a): return np.frombuffer(a.tobytes(), "u1").reshape(-1, a.itemsize).T.tobytes()
def _unsort(b, t): n = np.dtype(t).itemsize; return np.frombuffer(np.frombuffer(b, "u1").reshape(n, -1).T.tobytes(), t)
def _diff(q):      # columns of whole numbers -> differences, sign in the lowest bit, column after column
    d = np.diff(q, axis=0, prepend=np.zeros((1, q.shape[1]), "i8")); return _sort((((d << 1) ^ (d >> 63)).astype("<u4")).T.copy())
def _undiff(b, c): u = _unsort(b, "<u4").reshape(c, -1).T.astype("i8"); return np.cumsum((u >> 1) ^ -(u & 1), axis=0)
def _octa(x):
    m = x.astype("f8"); m = m / np.maximum(np.abs(m).sum(1, keepdims=True), 1e-12); o = m[:, :2].copy(); k = m[:, 2] < 0
    o[k] = (1 - np.abs(m[k][:, 1::-1])) * np.where(m[k][:, :2] >= 0, 1, -1); return np.rint(o * 1023).astype("i8")
def _unocta(q):
    o = q / 1023.0; z = 1 - np.abs(o).sum(1); k = z < 0; p = o.copy(); p[k] = (1 - np.abs(o[k][:, ::-1])) * np.where(o[k] >= 0, 1, -1)
    v = np.column_stack([p, z]); return (v / np.sqrt((v * v).sum(1, keepdims=True))).astype("<f4")
def enc(kind, x, step):
    if kind == "P": return _diff(np.rint(x.astype("f8") / step).astype("i8"))
    if kind == "N": return _diff(_octa(x))
    if kind == "U": return _diff(np.rint(x.astype("f8") * 8192).astype("i8"))
    if kind == "I": q = x[:, 0].astype("i8").reshape(-1, 3); return _diff(np.column_stack([q[:, 0], q[:, 1], q[:, 2]]) if len(q) < 2 else _tri(q))
    if kind == "H": return _sort(np.diff(x.astype("i4"), prepend=0).astype("<u2"))
    return x.tobytes()
def _tri(q): return np.column_stack([q[:, 0], np.cumsum(q[:, 1] - q[:, 0]), np.cumsum(q[:, 2] - q[:, 0])])      # _diff takes the sums back: what is stored is the distance to the first corner
def dec(kind, b, c, t, step):
    if kind == "P": return (_undiff(b, c) * step).astype("<f4").tobytes()
    if kind == "N": return _unocta(_undiff(b, 2)).tobytes()
    if kind == "U": return (_undiff(b, c) / 8192.0).astype("<f4").tobytes()
    if kind == "I":
        q = _undiff(b, 3)
        if len(q) >= 2: q = np.column_stack([q[:, 0], q[:, 0] + np.diff(q[:, 1], prepend=0), q[:, 0] + np.diff(q[:, 2], prepend=0)])
        return q.reshape(-1).astype(t).tobytes()
    if kind == "H": return np.cumsum(_unsort(b, "<u2").astype("i8")).astype("<u2").tobytes()
    return bytes(b)

def glb_out(j, parts):
    """json + the bytes of its views -> a .glb"""
    body = bytearray(); V = []
    for p, target in parts:
        while len(body) % 4: body.append(0)
        v = {"buffer": 0, "byteOffset": len(body), "byteLength": len(p)}
        if target: v["target"] = target
        V.append(v); body += p
    while len(body) % 4: body.append(0)
    j = dict(j, bufferViews=V, buffers=[{"byteLength": len(body)}]); s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
    if not V: j.pop("bufferViews"); j.pop("buffers"); s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4); return struct.pack("<IIIII", 0x46546C67, 2, 20 + len(s), len(s), 0x4E4F534A) + s
    return struct.pack("<IIIII", 0x46546C67, 2, 28 + len(s) + len(body), len(s), 0x4E4F534A) + s + struct.pack("<II", len(body), 0x004E4942) + bytes(body)

class Pack:
    def __init__(self, path): self.f = open(path, "wb"); self.f.write(MAGIC); self.cur = bytearray(); self.blocks = []; self.arrays = []; self.known = {}; self.files = []; self.raw = 0; self.mem = {}; self.odd = 0; self.off = 0.0
    def put(self, key, data):
        """-> number of the array; the same content only once"""
        if key in self.known: self.mem[self.known[key]] = data; return self.known[key]
        if len(self.cur) + len(data) > BLOCK and self.cur: self.flush()
        self.arrays.append([len(self.blocks), len(self.cur), len(data)]); self.cur += data; self.known[key] = len(self.arrays) - 1; self.mem[self.known[key]] = data; return self.known[key]
    def flush(self):
        if not self.cur: return
        z = lzma.compress(bytes(self.cur), format=lzma.FORMAT_RAW, filters=FILTER); self.blocks.append([self.f.tell(), len(z), len(self.cur)]); self.f.write(z); self.cur = bytearray()
        print("ship: block %d, %.0f -> %.1f MB" % (len(self.blocks), self.blocks[-1][2] / 1e6, len(z) / 1e6), flush=True)

def pack_glb(P, rel, b, pics):
    n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); body = b[28 + n:]; views = j.get("bufferViews", []); acc = j.get("accessors", []); role = {}
    up = "../" * rel.count("/")
    for im in j.get("images", []):
        if "bufferView" in im:
            v = views[im.pop("bufferView")]; x = body[v.get("byteOffset", 0):][:v["byteLength"]]; name = "textures/%s.%s" % (md5(x), {"image/jpeg": "jpg", "image/png": "png"}[im["mimeType"]]); pics[name] = x; im["uri"] = up + name
    grid = []
    for m in j.get("meshes", []):
        for q in m["primitives"]:
            for a, i in q["attributes"].items(): role[i] = {"POSITION": "P", "NORMAL": "N"}.get(a, "U" if a.startswith("TEXCOORD") else "R")
            if "indices" in q: role[q["indices"]] = "I" if q.get("mode", 4) == 4 else "R"
    def get(i):
        a = acc[i]; c = NC[a["type"]]; v = views[a["bufferView"]]; t = np.dtype(DT[a["componentType"]])
        if "sparse" in a or v.get("byteStride", c * t.itemsize) != c * t.itemsize: raise SystemExit("ship: %s: accessor form not known" % rel)
        return np.frombuffer(body, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    pos = [get(i) for i in role if role[i] == "P" and "bufferView" in acc[i]]; big = max((float((x.max(0) - x.min(0)).max()) for x in pos if len(x)), default=1.0); step = 1 / 256
    while step > max(big, 1e-6) / 8192: step /= 2
    use = []; new = []
    for i, a in enumerate(acc):
        if "bufferView" not in a: new.append(a); continue
        x = get(i); k = role.get(i, "R"); f32 = a["componentType"] == 5126
        if k in "PNU" and (not f32 or not np.isfinite(x).all()) or k == "N" and (np.abs((x.astype("f8") ** 2).sum(1) - 1) > .02).any() or k == "I" and len(x) % 3: k = "R"
        if k == "I" and a["componentType"] not in (5123, 5125, 5121): k = "R"
        s = step if k == "P" else 0; z = enc(k, x, s)
        if k != "R":      # what comes out again must be as good as the original, else the array goes along as it is
            y = np.frombuffer(dec(k, z, x.shape[1], DT[a["componentType"]], s), DT[a["componentType"]]).reshape(x.shape); d = y.astype("f8") - x.astype("f8")
            good = not d.any() if k == "I" else len(x) == 0 or np.abs(d).max() <= {"P": s * .51 + 1e-4, "U": 1 / 8192, "N": .012}[k]
            if not good: P.odd += 1; k = "R"; s = 0; z = enc(k, x, s)
            elif k == "P" and len(x): P.off = max(P.off, float(np.abs(d).max()))
        no = P.put((k, s, DT[a["componentType"]], md5(x.tobytes())), z); a = dict(a, bufferView=len(use)); a.pop("byteOffset", None)
        if k == "P": a["min"], a["max"] = [float(q) for q in y.min(0)], [float(q) for q in y.max(0)]
        use.append([no, k, x.shape[1], DT[a["componentType"]], s, views[acc[i]["bufferView"]].get("target", 0)]); new.append(a)
    if "EXT_mesh_gpu_instancing" in j.get("extensionsUsed", []): raise SystemExit("ship: %s: extension not known" % rel)
    if acc: j["accessors"] = new
    j.pop("bufferViews", None); j.pop("buffers", None); return j, use

def make_glb(j, use, load): return glb_out(j, [(dec(k, load(no), c, t, s), target) for no, k, c, t, s, target in use])

def pack(out, dirs):
    P = Pack(out); todo = {}; pics = {}; t0 = time.time()
    for d in dirs:
        for w, _, fs in os.walk(d):
            for f in fs:
                r = os.path.relpath(os.path.join(w, f), d).replace(os.sep, "/")
                if f != "README.md": todo[r] = os.path.join(w, f)
    for rel in sorted(todo, key=lambda r: (not r.endswith(".glb"), r)):
        b = open(todo[rel], "rb").read(); P.raw += len(b)
        if rel.endswith(".glb"):
            P.mem = {}; j, use = pack_glb(P, rel, b, pics); made = make_glb(j, use, P.mem.get);      # P.mem = the arrays of this file, for its checksum
            no = P.put(("json", md5(json.dumps(j).encode())), json.dumps(j, separators=(",", ":")).encode()); P.files.append([rel, md5(made), no, use])
        elif rel.startswith("textures/"): pics[rel] = b
        elif rel.endswith(".bin") and len(b) % 2 == 0: P.files.append([rel, md5(b), P.put(("H", md5(b)), enc("H", np.frombuffer(b, "<u2"), 0)), "H"])
        else: P.files.append([rel, md5(b), P.put(("raw", md5(b)), b), ""])
    for rel in sorted(pics): P.files.append([rel, md5(pics[rel]), P.put(("raw", md5(pics[rel])), pics[rel]), ""])
    P.flush(); at = P.f.tell(); head = dict(blocks=P.blocks, arrays=P.arrays, files=P.files); P.f.write(lzma.compress(json.dumps(head, separators=(",", ":")).encode())); P.f.write(struct.pack("<Q", at)); n = P.f.tell(); P.f.close()
    print("ship: %d files, %.0f MB -> %.0f MB in %d s; corners at most %.4f units off, %d arrays kept as they are" % (len(P.files), P.raw / 1e6, n / 1e6, time.time() - t0, P.off, P.odd))

class Reader:
    def __init__(self, path):
        self.f = open(path, "rb")
        if self.f.read(8) != MAGIC: raise SystemExit("ship: not a pack: " + path)
        self.f.seek(-8, 2); at = struct.unpack("<Q", self.f.read(8))[0]; end = self.f.tell() - 8; self.f.seek(at); raw = self.f.read(end - at); self.id = md5(raw); self.__dict__.update(json.loads(lzma.decompress(raw))); self.path = path
    def spread(self, tmp, say=lambda k, n: None):
        """every block once, side by side, into a file that is only looked into (1.5 GB; many files share blocks, and not everybody has the memory)"""
        from concurrent.futures import ThreadPoolExecutor, as_completed
        self.at = [0]
        for b in self.blocks: self.at.append(self.at[-1] + b[2])
        with open(tmp, "wb") as f: f.truncate(max(1, self.at[-1]))
        def one(k):
            p, z, n = self.blocks[k]
            with open(self.path, "rb") as f: f.seek(p); d = lzma.decompress(f.read(z), format=lzma.FORMAT_RAW, filters=FILTER)
            if len(d) != n: raise SystemExit("ship: block %d is damaged" % k)
            with open(tmp, "r+b") as f: f.seek(self.at[k]); f.write(d)
        with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as T:
            for k, q in enumerate(as_completed([T.submit(one, k) for k in range(len(self.blocks))])): q.result(); say(k + 1, len(self.blocks))
        self.all = np.memmap(tmp, "u1", "r")
    def load(self, no): b, o, n = self.arrays[no]; o += self.at[b]; return self.all[o:o + n].tobytes()
    def make(self, e): rel, _, no, use = e; return make_glb(json.loads(self.load(no)), use, self.load) if isinstance(use, list) else dec(use or "R", self.load(no), 1, "", 0)

def unpack(path, assets, only_check=False):
    R = Reader(path); note = os.path.join(assets, "ship.json"); t0 = time.time(); bad = 0; last = -1
    if not only_check and os.path.exists(note) and json.load(open(note)).get("id") == R.id: print("ship: is there"); return
    os.makedirs(assets, exist_ok=True); tmp = os.path.join(assets, "ship.tmp")
    R.spread(tmp, lambda k, n: print("progress %d Models and rooms" % (30 * k // n), flush=True))
    for i, e in enumerate(R.files):
        dst = os.path.join(assets, e[0]); b = R.make(e)
        if md5(b) != e[1]: raise SystemExit("ship: %s came out wrong (damaged download?)" % e[0])
        if only_check: bad += not os.path.exists(dst) or open(dst, "rb").read() != b
        else: os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst + ".new", "wb").write(b); os.replace(dst + ".new", dst)
        pct = 30 + 70 * i // len(R.files)
        if pct != last: last = pct; print("progress %d Models and rooms" % pct, flush=True)
    R.all = None; os.remove(tmp)      # Windows: a file still looked into cannot be removed
    if only_check: print("ship: check, %d of %d differ" % (bad, len(R.files))); return bad
    json.dump({"id": R.id}, open(note, "w")); print("progress 100 Models and rooms"); print("ship: %d files unpacked in %d s" % (len(R.files), time.time() - t0))

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "pack": pack(a[1], a[3:] if a[2:3] == ["--from"] else [os.path.join(HERE, "..", "models"), os.path.join(HERE, "..", "room_models")])
    elif len(a) == 3 and a[0] == "unpack": unpack(a[1], a[2])
    elif len(a) == 3 and a[0] == "check": sys.exit(1 if unpack(a[1], a[2], True) else 0)
    else: sys.exit(__doc__)

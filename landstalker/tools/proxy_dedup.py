#!/usr/bin/env python3
"""proxy_dedup.py [--dry]  -- light shapes that are the same shape under another name (the copy of one model for every room it stands in:
knights 695 696 697 719 ..., angels of the churches, bookshelves) become ONE file; data/light_proxies.json then points every room to it.
Same = the same lines apart from '#' comments (patch_lights.py reads no comments), so the game gets exactly the same geometry.
Measured 2026-12-25: 936 files, 704 different, 43 of 100 MB were copies (user: 'die Lichtformen von der Dateigroesse herunterkriegen').
Run it again after a recipe has written a shape for several rooms (remake/recipes/proxy_*.py write one file per room)."""
import hashlib, json, os, re, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); P = os.path.join(D, "proxies"); J = os.path.join(D, "light_proxies.json")

def key(path):
    b = open(path, "rb").read()
    return hashlib.md5(b"\n".join(l for l in b.split(b"\n") if not l.startswith(b"#"))).hexdigest()

def main(dry):
    groups = {}
    for f in sorted(os.listdir(P)):
        if f.endswith(".obj"): groups.setdefault(key(os.path.join(P, f)), []).append(f)
    to = {}
    for fs in groups.values():
        for f in fs[1:]: to[f] = fs[0]
    text = open(J).read(); n = 0
    def swap(m):
        nonlocal n
        f = m.group(1)
        if f in to: n += 1; return '"proxies/%s"' % to[f]
        return m.group(0)
    new = re.sub(r'"proxies/([^"/]+\.obj)"', swap, text)
    used = set(re.findall(r'"proxies/([^"/]+\.obj)"', new))
    gone = [f for f in to if f not in used]
    freed = sum(os.path.getsize(os.path.join(P, f)) for f in gone)
    print("proxy_dedup: %d copies, %d references moved, %.0f MB freed%s" % (len(gone), n, freed / 1e6, " (dry run)" if dry else ""))
    if dry: return
    json.loads(new)                        # still valid
    open(J, "w").write(new)
    for f in gone: os.remove(os.path.join(P, f))

if __name__ == "__main__":
    main("--dry" in sys.argv)

#!/usr/bin/env python3
"""twincheck.py ROM [-v]  -- TWIN ROOMS: rooms whose map is the same drawing (identical decoded map data: blocks of both layers + height map) must get the same
light data. Lists every twin group whose entries differ in data/light_proxies.json (ops, 'why' texts ignored) or data/plants.json (feet).
Why (user 2026-12-06, rec_20261206_0959): room 456 lost a false bush row on 2026-12-05, its twins 446 / 476 / 507 / 519 / 521 kept it ('wieder Phantombuesche').
A difference is not always a fault (a twin may show another state of the room, e.g. a door or bridge opened by a story flag, with its own map): check the pictures.
Exit 1 when a group differs.  -v: also list the identical groups.  Local test aid: reads the ROM, writes nothing."""
import hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import romroom

KNOWN = {   # twins whose light data differs ON PURPOSE (checked 2026-12-06): compared rooms listed here are not reported
    495: "sailing dock room: the gangway water op at sea level only at sea (rec_20261204_1342, its 'why' text: 493 / 494 keep them)",
    543: "Verla dock: the sea as 8 measured water ops (2026-12-04) instead of 496's one whole-room op; both give the sea at -22 + the pier model",
    628: "Ryuma lighthouse BROKEN: its own lantern model (lantern_628.obj), the drawing differs from 627 / 629 only in sprites",
}

_fh = {}
def file_key(name):
    """a model file by its CONTENT (twins have per-room copies: proxies/bed_683.obj = proxies/bed_684.obj)"""
    if name not in _fh:
        p = os.path.join(HERE, "..", "data", name)
        _fh[name] = ("sha1:" + hashlib.sha1(b"".join(l for l in open(p, "rb") if not l.startswith(b"#"))).hexdigest()[:12]) if os.path.isfile(p) else name   # header comments name the room
    return _fh[name]

def norm_ops(ops):
    out = []
    for o in ops:
        o = {k: v for k, v in o.items() if k not in ("why", "note", "src")}
        if isinstance(o.get("file"), str): o["file"] = file_key(o["file"])
        out.append(json.dumps(o, sort_keys=True))
    return sorted(out)

def main():
    rom = open(sys.argv[1], "rb").read(); verbose = "-v" in sys.argv
    data = os.path.join(HERE, "..", "data")
    lp = json.load(open(os.path.join(data, "light_proxies.json")))["rooms"]
    pl = json.load(open(os.path.join(data, "plants.json")))["rooms"]
    groups = {}
    for room in range(816):
        try: r = romroom.decode(rom, room)
        except Exception: continue
        key = hashlib.sha1(bytes(r["buf"])).hexdigest()
        groups.setdefault(key, []).append(room)
    bad = 0
    for key, rooms in sorted(groups.items(), key=lambda t: t[1][0]):
        if len(rooms) < 2: continue
        L = {r: norm_ops(lp.get(str(r), [])) for r in rooms}
        P = {r: sorted(json.dumps(x) for x in pl.get(str(r), [])) for r in rooms}
        cmp = [r for r in rooms if r not in KNOWN] or rooms[:1]
        same = len({json.dumps(L[r]) for r in cmp}) == 1 and len({json.dumps(P[r]) for r in cmp}) == 1
        if same:
            if verbose: print("same   %s" % " ".join(map(str, rooms)))
            continue
        bad += 1
        print("DIFFER %s" % " ".join(map(str, rooms)))
        for r in rooms:
            print("   %4d: %3d light ops, %3d plants" % (r, len(L[r]), len(P[r])), end="")
            base = rooms[0]
            if r != base:
                lo = len(set(L[r]) ^ set(L[base])); po = len(set(P[r]) ^ set(P[base]))
                print("   (vs %d: %d op / %d plant entries differ)" % (base, lo, po), end="")
            print()
    print("twincheck: %d twin groups differ" % bad)
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()

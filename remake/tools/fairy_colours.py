#!/usr/bin/env python3
"""fairy_colours.py   -- Friday's sisters of Twinkle (room 462): the same figure and clips (friday/anim02/Friday.glb) with colours of their own (OUR idea, user 2026-12-27: 'ja mach so'; in the original both look like her).
Rose = copper red hair and wings, rose clothes;  Sky = silver blue hair and wings, sky blue clothes.  Only the colour tables change: violet = hair, wings, tail; green = clothes.  Out: friday/anim02/Fairy_<Name>.glb.  Needs numpy."""
import colorsys, json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from palette_uv import png_read, png_write
A = os.path.expanduser(os.environ.get("LANDSTALKER_REMAKE_ASSETS", "~/.landstalker_remake/assets")); SRC = os.path.join(A, "friday/anim02/Friday.glb")
# hue, share of the saturation, factor of the brightness (hair) / the same (clothes)
LOOK = {"Rose": ((.025, 1.25, 2.3), (.93, .72, 1.45)), "Sky": ((.60, .62, 2.9), (.57, .95, 1.45))}
def turn(a, hair, cloth):
    q = a.reshape(-1, 3) / 255.0; out = q.copy(); done = {}
    for i, c in enumerate(map(tuple, q)):
        if c not in done:
            h, s, v = colorsys.rgb_to_hsv(*c); d = c
            if .66 < h < .90 and s > .25: k = min(1, max(0, (v - .10) / .10)); d = colorsys.hsv_to_rgb(hair[0], min(1, s * hair[1]), min(.92, v * (1 + (hair[2] - 1) * k)))      # the darkest stay dark: lines of the face
            elif .36 < h < .55 and s > .3: d = colorsys.hsv_to_rgb(cloth[0], min(1, s * cloth[1]), min(.95, v * cloth[2]))
            done[c] = d
        out[i] = done[c]
    return np.clip(np.rint(out * 255), 0, 255).astype("u1").reshape(a.shape)
b = open(SRC, "rb").read(); n = struct.unpack_from("<I", b, 12)[0]
for name, (hair, cloth) in LOOK.items():
    d = json.loads(b[20:20 + n]); body = b[28 + n:]; V = d["bufferViews"]; part = [bytes(body[v.get("byteOffset", 0):][:v["byteLength"]]) for v in V]
    for im in d["images"]: part[im["bufferView"]] = png_write(turn(png_read(part[im["bufferView"]]), hair, cloth))
    out = bytearray()
    for v, p in zip(V, part): out += b"\0" * (-len(out) % 4); v["byteOffset"] = len(out); v["byteLength"] = len(p); out += p
    out += b"\0" * (-len(out) % 4); d["buffers"][0]["byteLength"] = len(out); j = json.dumps(d, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    o = os.path.join(os.path.dirname(SRC), "Fairy_%s.glb" % name); open(o, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(out)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(out), 0x004E4942) + bytes(out)); print(o, os.path.getsize(o), "bytes")

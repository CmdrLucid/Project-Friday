#!/usr/bin/env python3
"""sacred_tree.py -> massan_square/Sacred_Tree.glb (near and far): the pine of Massan in the colours of the original's sacred tree (entity type 75, user 2026-12-24: 'eigentlich nur eine recolored normale Tanne').
Read on the sprite: blue green needles, dark petrol in the shade, pale mint on the tips, single golden needles, trunk yellow brown.  They stand before caves until the axe magic fells them (592 cells 4,21 / 4,22)."""
import colorsys, io, json, os, struct
import numpy as np
from PIL import Image
A = os.path.expanduser("~/.landstalker_remake/assets/game/")
def recolour(im):
    a = np.asarray(im.convert("RGB")).astype(float) / 255; mx, mn = a.max(2), a.min(2); green = (a[..., 1] >= a[..., 0]) & (a[..., 1] >= a[..., 2] * .95); lum = a @ np.array((.30, .59, .11)); L = lum[green]; lo, hi = np.percentile(L, (2, 98)); t = np.clip((lum - lo) / max(hi - lo, .01), 0, 1)[..., None]
    ramp = np.array(((0, 50, 60), (0, 92, 92), (14, 132, 122), (56, 178, 154), (186, 232, 204)), float) / 255; k = t[..., 0] * 4; i = np.clip(k.astype(int), 0, 3); f = (k - i)[..., None]; g = ramp[i] * (1 - f) + ramp[i + 1] * f
    r = np.random.default_rng(75); gold = np.zeros(lum.shape); h, w = lum.shape
    for _ in range(int(h * w / 260)): y, x = r.integers(0, h - 3), r.integers(0, w - 1); gold[y:y + r.integers(1, 4), x] = 1                          # single golden needles
    gold = (gold * (t[..., 0] > .25))[..., None]; g = g * (1 - .85 * gold) + np.array((214, 178, 60)) / 255 * .85 * gold; wood = np.clip(lum[..., None] * np.array((1.9, 1.35, .45)), 0, 1); return Image.fromarray((np.where(green[..., None], g, wood) * 255).astype(np.uint8))
def main():
    for q in ("near", "far"):
        p = A + q + "/massan_square/Pine.glb"; b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[28 + n:]; parts = []; pos = 0; pics = {i["bufferView"]: i for i in j["images"]}
        for k, v in enumerate(j["bufferViews"]):
            d = data[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
            if k in pics: o = io.BytesIO(); recolour(Image.open(io.BytesIO(d))).save(o, "PNG"); d = o.getvalue(); pics[k]["mimeType"] = "image/png"; pics[k]["name"] = "Sacred palette"
            v["byteOffset"] = pos; v["byteLength"] = len(d); d += b"\0" * (-len(d) % 4); parts.append(d); pos += len(d)
        j["buffers"][0]["byteLength"] = pos; j["materials"][0]["name"] = "Sacred paint"; t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); body = b"".join(parts); out = p.replace("Pine", "Sacred_Tree")
        open(out, "wb").write(b"glTF" + struct.pack("<II", 2, 28 + len(t) + len(body)) + struct.pack("<I", len(t)) + b"JSON" + t + struct.pack("<I", len(body)) + b"BIN\0" + body); print("sacred_tree: ->", out, os.path.getsize(out) // 1024, "KB")
if __name__ == "__main__": main()

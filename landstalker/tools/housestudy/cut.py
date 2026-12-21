import sys, os
sys.path.insert(0, "/home/deck/ProjectL/landstalker/tools"); sys.path.insert(0, "/home/deck/ProjectL/remake/lib")
import romrender
from PIL import Image
ROM = "/home/deck/Documents/NonSteamGames/landstalker/landstalker.md"
rom = open(ROM, "rb").read()
g, r, pa, pb, getpal = romrender.rom_planes(rom, 592)
tp = romrender.tile_cache(g["tiles"])
def layer(pl, U0, V0, W, H):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = im.load()
    for y in range(H):
        for x in range(W):
            X, Y = U0 + x, V0 + y; t = pl.t.get((X // 8, Y // 8))
            if not t: continue
            i = tp(t[0], t[3], t[4])[Y % 8][X % 8]
            if i: px[x, y] = getpal(t[1], i) + (255 if t[2] else 200,)
    return im
U0, V0, W, H = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); tag = sys.argv[5]
a = layer(pa, U0, V0, W, H); b = layer(pb, U0, V0, W, H)
a.save(f"{tag}_A.png"); b.save(f"{tag}_B.png")
full = Image.new("RGBA", (W, H), (0, 0, 0, 255)); full.alpha_composite(b); full.alpha_composite(a); full.save(f"{tag}_full.png")
s = Image.new("RGBA", (W * 3, H), (60, 60, 60, 255)); s.alpha_composite(full, (0, 0)); s.alpha_composite(a, (W, 0)); s.alpha_composite(b, (2 * W, 0))
s.resize((W * 6, H * 2), Image.NEAREST).save(f"{tag}_sheet.png")

"""picture for the user: free sizes of the town house beside originals + the church -> argv[1]"""
import sys; import town as T, church as C
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.load_default(20) if True else None; S = 2
def org(n):
    rm, x0, y0, x1, y1, z = T.SRC[n]; w, d = (x1 - x0) // 16, (y1 - y0) // 16; u0, v0 = x0 - y0 + 1184, (x0 + y0) // 2 - z - 48; r = T.house(w, d, 0, *T.CHECK[n][2:]); m = {"right": lambda U, V: U > 16 * w - 34 and V > 8 * w + 26, "b": lambda U, V: U > 16 * w - 84 and V > 8 * w + 16 + (16 * w - U) // 2 + 14}[n]
    return {k: r[k] if m(*k) else T.px(rm, u0 + k[0], v0 + k[1]) or (0, 0, 0) for k in r}        # things in front (planter, tulips) = the kit's pixels
co, _ = C.church()
N = [("Original (Ryuma), bereinigt", org("right")), ("Nachbau 7 x 5", T.house(7, 5, 0, *T.CHECK["right"][2:])), ("Original (Verla), bereinigt", org("b")), ("Nachbau 6 x 7", T.house(6, 7, 0, [("S", 2)], [("E", 3), ("E", 5)], [("S", 4)])),
     ("klein 4 x 4", T.house(4, 4, 0, [("E", 1)], [("S", 1)])), ("lang 12 x 5", T.house(12, 5, 0, [("S", 5)], [("S", 1), ("S", 3), ("S", 8), ("S", 10), ("E", 2)])), ("tief 5 x 10", T.house(5, 10, 0, [("E", 1)], [("S", 1), ("S", 3), ("E", 4), ("E", 6), ("E", 8)], [], [("inn", "E", 2)])),
     ("zwei Stockwerke 6 x 5", T.house(6, 5, 3, [("E", 1)], [("S", 1), ("S", 3), ("S", 1, 1), ("S", 3, 1), ("E", 3), ("E", 3, 1), ("E", 1, 1)], [], [("potion", "E", 0)])),
     ("drei Stockwerke 5 x 6", T.house(5, 6, 6, [("S", 2)], [("S", 1, 1), ("S", 3, 1), ("S", 1, 2), ("S", 3, 2)] + [("E", c, f) for c in (1, 4) for f in (0, 1, 2)])),
     ("Kirche (Mercator / Ryuma / Verla)", co)]
L = []
for t, o in N:
    i = T.img(o, 6, (70, 120, 70), S); w = max(i.width, 14 * len(t) * 3 // 4); j = Image.new("RGB", (w, i.height + 28), (70, 120, 70)); j.paste(i, (0, 28)); ImageDraw.Draw(j).text((6, 3), t, fill=(255, 255, 255), font=F); L.append(j)
W = 1700; im = Image.new("RGB", (W, 3000), (70, 120, 70)); x = y = m = 0
for i in L:
    if x + i.width > W: x = 0; y += m + 10; m = 0
    im.paste(i, (x, y)); x += i.width + 14; m = max(m, i.height)
im.crop((0, 0, W, y + m + 4)).save(sys.argv[1]); print(im.size, y + m)

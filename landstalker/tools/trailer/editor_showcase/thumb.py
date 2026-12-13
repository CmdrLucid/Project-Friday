#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V = "/home/deck/.landstalker_trailer/editor/"; FD = "/usr/share/fonts/noto/"; W, H = 1280, 720
game = Image.open(V + "thumb_game.png").convert("RGB"); ed = Image.open(V + "thumb_ed.png").convert("RGB")
g = game.crop((160, 60, 1920, 1050)).resize((W, int(W * 990 / 1760)), Image.LANCZOS).crop((0, 0, W, H))
e = ed.crop((20, 160, 1430, 915)).resize((int(H * 1410 / 755), H), Image.LANCZOS)
e = e.crop((0, 0, W, H)) if e.size[1] >= H else e.resize((int(e.size[0] * H / e.size[1]), H)).crop((0, 0, W, H))
img = g.copy(); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (560, 0), (400, H), (0, H)], fill=255)
img.paste(e, (0, 0), m)
d = ImageDraw.Draw(img); d.line([(560, 0), (400, H)], fill=(255, 255, 255), width=5)
bot = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bot)
for y in range(H): bd.line([(0, y), (W, y)], fill=(8, 6, 20, int(max(0, (y - 330) / (H - 330)) ** 1.4 * 235)))
img = Image.alpha_composite(img.convert("RGBA"), bot)
def grad_text(img, xy, txt, f, c0, c1, outline=10, anchor="mm"):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.text(xy, txt, font=f, fill=(25, 15, 45, 255), anchor=anchor, stroke_width=outline, stroke_fill=(25, 15, 45, 255))
    sh = lay.filter(ImageFilter.GaussianBlur(8)); img = Image.alpha_composite(img, sh); img = Image.alpha_composite(img, lay)
    mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).text(xy, txt, font=f, fill=255, anchor=anchor)
    bb = mask.getbbox(); gr = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gr)
    for y in range(bb[1], bb[3] + 1):
        t = (y - bb[1]) / max(1, bb[3] - bb[1]); gd.line([(bb[0], y), (bb[2], y)], fill=tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3)) + (255,))
    img.paste(gr, (0, 0), mask); return img
fb = lambda s: ImageFont.truetype(FD + "NotoSans-BlackItalic.ttf", s)
img = grad_text(img, (225, 110), "BUILD", fb(96), (255, 255, 255), (190, 200, 220))
img = grad_text(img, (1080, 110), "PLAY!", fb(104), (255, 214, 90), (245, 120, 30))
img = grad_text(img, (W // 2, 470), "PROJECT FRIDAY", fb(58), (255, 214, 90), (245, 140, 30), 8)
img = grad_text(img, (W // 2, 568), "ROOM EDITOR", fb(138), (255, 255, 255), (165, 205, 255), 12)
img = grad_text(img, (W // 2, 672), "PAINT  •  TERRACES  •  OBJECTS  •  PEOPLE", fb(36), (200, 190, 255), (150, 130, 240), 6)
img.convert("RGB").save(V + "thumbnail_room_editor.jpg", quality=93); img.convert("RGB").save(V + "thumbnail_room_editor.png")
print("ok")

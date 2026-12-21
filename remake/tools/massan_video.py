#!/usr/bin/env python3
"""massan_video.py [--preview] -- short YouTube showcase of the Massan 3D remake (user 2026-12-21): the original room picture,
a dissolve at the same spot into the remake in the SAME projection (people, dog, hen), then the Godot footage (camera flight, a talk,
the sword), music 'Bustling Street' from the game's Mods folder, only small 'Original' / '3D Testing' captions (user).
Inputs (all local, never in git; ~/.landstalker_trailer/remake/):
  orig.png        remake/tools/rom_picture.py ROM 592 600 -16 1056 912 DIR  -> DIR/full.png
  ortho.png       LANDSTALKER_GODOT_COMPARE="600,-16,1056,912,2,ortho.png,figures" godot --path remake/godot res://compare.tscn
  frames/ + godot_raw.avi   LANDSTALKER_GODOT_FRAMES=.../frames godot --path remake/godot res://movie.tscn --disable-vsync
                  --write-movie godot_raw.avi --fixed-fps 60   (HD frames from a SubViewport; the AVI's sound = the effects)
Output: massan_3d.mp4 (1920 x 1080, 60 fps) + thumbnail_massan_3d.jpg (--thumb)."""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.expanduser("~/.landstalker_trailer/remake/")
SONG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "landstalker", "Mods", "music", "06 - Bustling Street.mp3")
W, H, FPS = 1920, 1080, 60
FD = "/usr/share/fonts/noto/"
AMBER = (245, 179, 66)
PREVIEW = "--preview" in sys.argv
T_ORIG, T_X, T_HOLD, T_DIS = 3.0, 1.8, 1.4, 0.8          # original, dissolve to the 3D picture, hold, dissolve into the footage
T_G = T_ORIG + T_X + T_HOLD                               # the footage starts here (its sound too)

def font(n, s): return ImageFont.truetype(FD + n, int(s))

def fit(img, resample):
    # the whole room picture letterboxed on black (same size for the original and the 3D picture: their outlines match)
    s = H * 0.96 / img.size[1]
    im = img.resize((int(img.size[0] * s), int(img.size[1] * s)), resample)
    out = Image.new("RGB", (W, H)); out.paste(im, ((W - im.size[0]) // 2, (H - im.size[1]) // 2)); return out

CAPS = {}
def caption(img, text, a, pos="bl"):
    if a <= 0: return img
    if text not in CAPS:
        f = font("NotoSans-Light.ttf", 40); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); w = int(d0.textlength(text, font=f)) + 90
        lay = Image.new("RGBA", (w, 100), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.text((36, 22), text, font=f, fill=(255, 255, 255, 255)); d.rectangle([0, 30, 5, 76], fill=AMBER + (255,))
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.8)))
        CAPS[text] = Image.alpha_composite(sh, lay)
    lay = CAPS[text]
    if a < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img = img.convert("RGBA"); img.alpha_composite(lay, (60, H - 150) if pos == "bl" else (60, 50)); return img.convert("RGB")

class Reader:
    def __init__(s, path): s.path, s.p, s.pos, s.last = path, None, -1, None
    def get(s, i):
        i = max(0, int(i))
        if s.p is None or i < s.pos:
            if s.p: s.p.kill()
            s.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-framerate", "60", "-i", s.path, "-vf", "scale=%d:%d" % (W, H), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); s.pos = -1
        while s.pos < i:
            b = s.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            s.last = Image.frombytes("RGB", (W, H), b); s.pos += 1
        return s.last

def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())

def main():
    o = Image.open(D + "orig.png").convert("RGB")
    ortho = Image.open(D + "ortho.png").convert("RGB")
    ortho = ortho.resize((o.size[0] * 2, o.size[1] * 2), Image.LANCZOS)   # the original's 2:1 squash (ortho.png is 2x the window, taller by 1 / 0.866)
    bb = o.point(lambda v: 255 if v > 8 else 0).convert("L").getbbox()   # crop both to the room (+ 24 px), 16:9 around its centre
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    hh = max(bb[3] - bb[1], (bb[2] - bb[0]) * 9 / 16) / 2 + 24; hw = hh * 16 / 9
    box = (int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))
    orig = o.crop(box).resize((W, H), Image.NEAREST)
    ortho = ortho.crop(tuple(2 * v for v in box)).resize((W, H), Image.LANCZOS)
    G = Reader(D + "frames/f%05d.jpg")     # the HD frames of movie.gd (LANDSTALKER_GODOT_FRAMES); the AVI only gives the sound
    LG = len([f for f in os.listdir(D + "frames") if f.endswith(".jpg")]) / 60.0
    T_END = T_G + LG
    out = D + ("massan_3d_preview.mp4" if PREVIEW else "massan_3d.mp4"); fps = 20 if PREVIEW else FPS
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(fps), "-i", "-",
                            "-i", SONG, "-i", D + "godot_raw.avi",
                            "-filter_complex", "[1:a]volume=0.8,afade=t=in:d=0.6,afade=t=out:st=%.2f:d=3[m];[2:a]adelay=%d|%d,volume=1.6[s];[m][s]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=0[a]"
                            % (T_END - 3, int(T_G * 1000), int(T_G * 1000)),
                            "-map", "0:v", "-map", "[a]", "-t", "%.2f" % T_END,
                            "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "26" if PREVIEW else "17", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "256k", out], stdin=subprocess.PIPE)
    n = int(T_END * fps)
    for i in range(n):
        t = i / fps
        if t < T_ORIG:
            img = Image.blend(Image.new("RGB", (W, H)), orig, min(1.0, t / 0.6))
            img = caption(img, "Original", min(1.0, (t - 0.4) / 0.4) * min(1.0, (T_ORIG - t) / 0.4))
        elif t < T_ORIG + T_X:
            x = (t - T_ORIG) / T_X; x = x * x * (3 - 2 * x)
            img = Image.blend(orig, ortho, x)
        elif t < T_G:
            img = caption(ortho, "3D Testing", min(1.0, (t - T_ORIG - T_X) / 0.4))
        else:
            tg = t - T_G
            img = G.get(tg * 60)
            if tg < T_DIS:
                img = Image.blend(ortho, img, tg / T_DIS)
            img = caption(img, "3D Testing", min(1.0, (2.6 - tg) / 0.5) if tg > 2.1 else 1.0)
            if t > T_END - 1.0:
                img = Image.blend(Image.new("RGB", (W, H)), img, max(0.0, (T_END - t) / 1.0))
        enc.stdin.write(img.tobytes())
        if i % (fps * 5) == 0: print("%d / %d s" % (i // fps, int(T_END)), flush=True)
    enc.stdin.close(); enc.wait(); print("wrote", out, "%.1f s" % T_END)

def thumb():
    # 1280 x 720: original | 3D split along a diagonal, short title (user: just '3D Testing')
    src = Image.open(D + "thumb_3d.png").convert("RGB").resize((1280, 720), Image.LANCZOS)
    o = Image.open(D + "orig.png").convert("RGB")
    s = 720 / o.size[1] * 1.25; o = o.resize((int(o.size[0] * s), int(o.size[1] * s)), Image.NEAREST)
    ox = o.crop((int(o.size[0] * 0.18), int(o.size[1] * 0.14), int(o.size[0] * 0.18) + 1280, int(o.size[1] * 0.14) + 720))
    img = src.copy(); m = Image.new("L", (1280, 720), 0); ImageDraw.Draw(m).polygon([(0, 0), (470, 0), (330, 720), (0, 720)], fill=255)
    img.paste(ox, (0, 0), m); d = ImageDraw.Draw(img); d.line([(470, 0), (330, 720)], fill=(255, 255, 255), width=5)
    bot = Image.new("RGBA", (1280, 720), (0, 0, 0, 0)); bd = ImageDraw.Draw(bot)
    for y in range(720): bd.line([(0, y), (1280, y)], fill=(8, 6, 20, int(max(0, (y - 420) / 300) ** 1.4 * 220)))
    img = Image.alpha_composite(img.convert("RGBA"), bot)
    def text(xy, t, f, c0, c1, ow):
        nonlocal img
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text(xy, t, font=f, fill=(25, 15, 45, 255), anchor="mm", stroke_width=ow, stroke_fill=(25, 15, 45, 255))
        img = Image.alpha_composite(img, lay.filter(ImageFilter.GaussianBlur(8))); img = Image.alpha_composite(img, lay)
        mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).text(xy, t, font=f, fill=255, anchor="mm"); bb = mask.getbbox()
        gr = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gr)
        for y in range(bb[1], bb[3] + 1):
            k = (y - bb[1]) / max(1, bb[3] - bb[1]); gd.line([(bb[0], y), (bb[2], y)], fill=tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3)) + (255,))
        img.paste(gr, (0, 0), mask)
    fb = lambda s: ImageFont.truetype(FD + "NotoSans-BlackItalic.ttf", s)
    text((190, 70), "1992", fb(70), (255, 255, 255), (190, 200, 220), 8)
    text((1080, 70), "3D", fb(96), (255, 214, 90), (245, 120, 30), 10)
    text((640, 560), "MASSAN", fb(130), (255, 255, 255), (165, 205, 255), 12)
    text((640, 662), "3D TESTING", fb(54), (255, 214, 90), (245, 140, 30), 8)
    img.convert("RGB").save(D + "thumbnail_massan_3d.jpg", quality=93); print("wrote", D + "thumbnail_massan_3d.jpg")

if __name__ == "__main__":
    thumb() if "--thumb" in sys.argv else main()

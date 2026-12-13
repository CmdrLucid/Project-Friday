#!/usr/bin/env python3
"""Room editor showcase: title, editor footage (storyboard.py marks -> captions), game clips gA / gB, end card, music 'Bustling Street'. Output showcase.mp4 (1920x1080, 60 fps)."""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, V)
import storyboard as sb
W, H, FPS = 1920, 1080, 60; FD = "/usr/share/fonts/noto/"; AMBER = (245, 179, 66)
PREVIEW = "--preview" in sys.argv
def font(n, s): return ImageFont.truetype(FD + n, int(s))
def spaced(d, xy, t, f, fill, tr):
    x, y = xy
    for ch in t: d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + tr
    return x
def tw(t, f, tr): d = ImageDraw.Draw(Image.new("L", (1, 1))); return sum(d.textlength(c, font=f) + tr for c in t) - tr
CAPS = {}
def cap_layer(title):
    if title in CAPS: return CAPS[title]
    ft = font("NotoSans-Light.ttf", 54); w = int(tw(title, ft, 7) + 120); h = 130
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    spaced(d, (40, 22), title, ft, (255, 255, 255, 255), 7); d.rectangle([0, 34, 5, 96], fill=AMBER + (255,))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.85)))
    CAPS[title] = Image.alpha_composite(sh, im); return CAPS[title]
def put_cap(img, title, t, t0, t1, pos="tr"):
    a_in = min(1.0, max(0.0, (t - t0) / 0.35)); a_out = min(1.0, max(0.0, (t1 - t) / 0.3)); a = min(a_in, a_out)
    if a <= 0 or not title: return img
    lay = cap_layer(title); e = 1 - (1 - a_in) ** 3
    if a < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    x = int(70 - 40 * (1 - e)) if pos in ("bl", "tl", "band") else int(W - lay.size[0] - 60 + 40 * (1 - e))
    y = {"bl": H - lay.size[1] - 110, "tl": 150, "band": 948}.get(pos, H - lay.size[1] - 120)
    img = img.convert("RGBA"); img.alpha_composite(lay, (x, y)); return img.convert("RGB")
def card(img, lines, a, dim=150):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); y = H / 2 - 40 * len(lines)
    for txt, fn, sz, col, tr in lines:
        f = font(fn, sz); spaced(d, ((W - tw(txt, f, tr)) / 2, y), txt, f, col + (255,), tr); y += sz * 1.45
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.9)))
    lay = Image.alpha_composite(sh, lay); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img = img.convert("RGBA"); img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(dim * a)))); img.alpha_composite(lay); return img.convert("RGB")
BGED = None
def frame_ed(img):   # the editor picture at 86 % on a dark band: the captions get the room below it
    global BGED
    if BGED is None: BGED = Image.new("RGB", (W, H), (14, 13, 22))
    out = BGED.copy(); sm = img.resize((int(W * 0.86), int(H * 0.86)), Image.LANCZOS); out.paste(sm, ((W - sm.size[0]) // 2, 18)); return out
class Reader:
    def __init__(s, path, fps): s.path, s.fps, s.p, s.pos, s.last = path, fps, None, -1, None
    def get(s, i):
        i = max(0, int(i))
        if s.p is None or i < s.pos or i > s.pos + 120:
            if s.p: s.p.kill()
            s.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", "%.4f" % (i / s.fps), "-i", s.path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); s.pos = i - 1
        while s.pos < i:
            b = s.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            s.last = Image.frombytes("RGB", (W, H), b); s.pos += 1
        return s.last
ED = Reader(os.path.join(V, "editor_raw.mp4"), 30); GA = Reader(os.path.join(V, "gA.mp4"), 60); GB = Reader(os.path.join(V, "gB.mp4"), 60)
# editor frame index of each mark (one frame per step, w<n> = n frames)
def frames_to(idx): return sum(int(t[1:]) if t[0] == "w" and t[1:].isdigit() else 1 for t in sb.S[:idx])
NED = frames_to(len(sb.S)); M = {k: frames_to(v) / 30.0 for k, v in sb.marks.items()}
CAP = [("empty", "Start with an empty room"), ("path", "Paint grounds"), ("plaza", "Rectangles of stone"), ("pond", "Water"), ("terrace", "Terraces and heights"),
       ("stairs", "Stairs"), ("wall", "Cave walls with doors"), ("trees", "Trees, bushes, pillars"), ("exit", "Exits to other rooms"), ("figures", "People and animals"),
       ("figwin", "Facing, texts, walking around"), ("plan", "Plan view"), ("done", "")]
T0 = 4.0; TED = NED / 30.0; T1 = T0 + TED; T2 = T1 + 2.6
GA0, GA1 = 70, 575; GB0, GB1 = 95, 305
T3 = T2 + (GA1 - GA0) / 60.0; T4 = T3; T5 = T4 + 5.5   # (user 2026-12-12: the jump scene gB is left out)
print("timeline: editor %.1f s, total %.1f s" % (TED, T5))
def frame(t):
    if t < T0:   # title over the finished room (blurred)
        bg = ED.get(NED - 2).filter(ImageFilter.GaussianBlur(6)); a = min(1.0, t / 0.8) * min(1.0, (T0 - t) / 0.5)
        return card(bg, [("PROJECT FRIDAY", "NotoSans-Thin.ttf", 110, (255, 255, 255), 12), ("ROOM EDITOR", "NotoSans-Medium.ttf", 96, AMBER, 12), ("EARLY FEATURE SHOWCASE", "NotoSans-Regular.ttf", 30, (230, 230, 230), 6)], a, 170)
    if t < T1:
        te = t - T0; img = frame_ed(ED.get(te * 30))
        for k, (m, txt) in enumerate(CAP):
            a0 = M[m]; a1 = M[CAP[k + 1][0]] if k + 1 < len(CAP) else TED
            if a0 <= te < a1: img = put_cap(img, txt, te, a0, min(a1, a0 + 5.0), "band")
        if te < 0.4: img = Image.blend(Image.new("RGB", (W, H)), img, te / 0.4)
        return img
    if t < T2:
        bg = ED.get(NED - 2).filter(ImageFilter.GaussianBlur(8)); a = min(1.0, (t - T1) / 0.5) * min(1.0, (T2 - t) / 0.4)
        return card(bg, [("ONE BUTTON:", "NotoSans-Light.ttf", 44, (230, 230, 230), 8), ("PLAY YOUR ROOM", "NotoSans-Medium.ttf", 88, AMBER, 10)], a, 180)
    if t < T3:
        img = GA.get(GA0 + (t - T2) * 60); img = put_cap(img, "Figures walk around and talk", t - T2, 0.3, T3 - T2 - 0.2, "tl")
        return Image.blend(Image.new("RGB", (W, H)), img, min(1.0, (t - T2) / 0.4))
    if t < T4:
        img = GB.get(GB0 + (t - T3) * 60); return put_cap(img, "Jump on people and animals", t - T3, 0.2, T4 - T3, "tl")
    bg = GA.get(GA1 - 1); a = min(1.0, (t - T4) / 0.6); f = min(1.0, (T5 - t) / 1.2)
    img = card(bg, [("ROOM EDITOR", "NotoSans-Medium.ttf", 96, AMBER, 12), ("EARLY PREVIEW  ·  WORK IN PROGRESS", "NotoSans-Regular.ttf", 32, (235, 235, 235), 6), ("PROJECT FRIDAY", "NotoSans-Thin.ttf", 60, (255, 255, 255), 10)], a, 170)
    return Image.blend(Image.new("RGB", (W, H)), img, f)
def main():
    out = os.path.join(V, "showcase_preview.mp4" if PREVIEW else "showcase.mp4"); fps = 15 if PREVIEW else FPS
    song = os.path.join(V, "music", "song.mp3")
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(fps), "-i", "-", "-i", song,
                            "-af", "afade=t=in:d=0.5,afade=t=out:st=%.2f:d=4" % (T5 - 4), "-t", "%.2f" % T5, "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "26" if PREVIEW else "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", out], stdin=subprocess.PIPE)
    n = int(T5 * fps)
    for i in range(n):
        enc.stdin.write(frame(i / fps).tobytes())
        if i % (fps * 10) == 0: print("%d / %d s" % (i // fps, int(T5)), flush=True)
    enc.stdin.close(); enc.wait(); print("wrote", out)
if __name__ == "__main__": main()

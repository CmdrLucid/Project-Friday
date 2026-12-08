#!/usr/bin/env python3
"""Trailer 3 renderer (2026-12-06, user: 'the 2.0 trailer again, with ALL additions over the original, new music, more modern than trailer 1').
Recipe only: clips (shoot.py with TRAILER_OUT=~/.landstalker_trailer/v3, scenes t3_*) and the output stay in ~/.landstalker_trailer/v3, never in git.

  ~/.landstalker_trailer/venv/bin/python render3.py [--preview] [--from SEC] [--to SEC] [--out NAME]
Music: the user's song 'Treasure Hunter Nigel' (~/.landstalker_trailer/v3/music/song.mp3, 3:28, 160 BPM, bar 1.49936 s from 0.0116 s, measured).
The song repeats its form after 46 bars: bars 0..23 + bars 70..138 = 138 s (cut at 36.06 s -> 104.97 s, 50 ms crossfade) -> music/edit_138s.mp3.
Edited form: 0..36 s loud A (light), 36..58 calmer (comfort / story), 58..72 build (quick feature hits), 72..78 four-bar break (the 'all off' line),
78..112 the loud climax (fast montage, triple splits), 112..138 outro (platforms, logo, the song's own ending).
Builds on render2.py (helpers: captions, zoom, vignette, split, wipe, stills); new here: captions on their own track (several shots under one
headline, a small amber index), triple splits, a horizontal whip blur on hard cuts, a language flicker, fast forward shown by playing the clip faster.
"""
import os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render2 as r2  # noqa
from render2 import W, H, S, FPS, AMBER, PREVIEW, frame, finish, zoom, label, text_w, spaced, font, arg  # noqa

OUT = os.path.expanduser("~/.landstalker_trailer/v3")
SONG = os.path.join(OUT, "music", "edit_138s.mp3")
P, PH = 1.49936, 0.0116
DUR = 138.0
r2.OUT, r2.P = OUT, P


# H (2026-12-08, user asked for an opinion, then 'ja'): dark NIGHT clips are lifted a little (on a phone / bright room they read as black);
# per clip one gamma from its mean luminance (a few sample frames): mean below LIFT_AT -> towards LIFT_TO, gamma never below 0.72; the original
# halves of the light off / on comparisons (names ending _o) stay untouched (the point is the difference)
LIFT_AT, LIFT_TO = 62.0, 74.0
_LG, _LUT = {}, {}
_frame0 = r2.frame


def _gamma(name):
    if name not in _LG:
        g = 1.0
        if not name.endswith("_o") and name.startswith(("t3_", "h_")):
            try:
                m = float(np.mean([np.asarray(_frame0(name, i).convert("L"), np.float32).mean() for i in (30, 120, 240)]))
                if m < LIFT_AT:
                    g = max(0.72, np.log(min(LIFT_TO, m * 1.4) / 255.0) / np.log(max(m, 1.0) / 255.0))
            except Exception:
                g = 1.0
        _LG[name] = g
        if g < 0.999:
            print("lift: %s gamma %.2f" % (name, g), flush=True)
            _LUT[name] = [int(round(255 * (v / 255.0) ** g)) for v in range(256)] * 3
    return _LG[name]


def frame(name, i):
    img = _frame0(name, i)
    return img.point(_LUT[name]) if _gamma(name) < 0.999 else img


r2.frame = frame


def put_caption(img, title, sub, t, t0, t1, pos="bl"):
    """render2's caption (slide in + fade), the top-left one lower so it clears the Modern HUD's hearts"""
    a_in = min(1.0, max(0.0, (t - t0 - 0.15) / 0.35)); a_out = min(1.0, max(0.0, (t1 - t) / 0.3))
    a = min(a_in, a_out)
    if a <= 0:
        return img
    lay = r2.caption_layer(title, sub)
    e = 1 - (1 - a_in) ** 3
    x = int((70 - 40 * (1 - e)) * S); y = int(H - lay.size[1] - 70 * S) if pos == "bl" else int(215 * S)
    if a < 1:
        lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img = img.convert("RGBA"); img.alpha_composite(lay, (x, y))
    return img.convert("RGB")


_r2cap = r2.put_caption
r2.put_caption = lambda img, title, *a, **k: _r2cap(img, title, *a, **k) if title else img   # render2's wipe / stills: no empty accent bar (captions come from CAP here)


def B(k):
    return PH + k * P


TL, CAP = [], []   # picture track (t0, t1, kind, args) and caption track (t0, t1, title, pos)


def shot(k0, k1, name, start, z=(1.0, 1.06), cx=0.5, cy=0.5, speed=1.0, whip=True, flash=0.0, dip=0.0):
    TL.append((B(k0), B(k1), "clip", dict(name=name, start=start, z=z, cx=cx, cy=cy, speed=speed, whip=whip, flash=flash, dip=dip)))


def cap(k0, k1, title, pos="bl"):
    CAP.append((B(k0), B(k1), title, pos))


# ---------------------------------------------------------------- the timeline (bars of the edited song)
# second cut (2026-12-07, user: 'too many repeats, Nigel walks into walls / people too often'): every room once; most shots are the user's own play
# (h_<room> clips from shoot.py harvest), each starting at its best 3 s window (hcheck.py: fewest frames of pushing, most distance) -> HOFF
HOFF = {}
try:
    for _l in open(os.path.join(OUT, "hcheck.txt")):
        if "room ok" in _l:
            HOFF[_l.split()[0]] = int(_l.split("@")[1].split()[0])
except OSError:
    pass


NOFF = {}   # 2026-12-07 (user: 'Nigel only walking up and down is odd'): the 3 s window with the most NET progress (netscore.txt), preferred over HOFF
try:
    for _l in open(os.path.join(OUT, "netscore.txt")):
        NOFF[_l.split()[0]] = int(_l.split()[2])
except OSError:
    pass


def off(nm):
    return NOFF.get(nm, HOFF.get(nm, 0))


def h(k0, k1, room, extra=0, **kw):
    nm = "h_%d" % room
    shot(k0, k1, nm, off(nm) + extra, **kw)


TL.append((0.0, B(8), "intro", {}))                                     # original 4:3 -> 2.0 16:9 reveal -> title over the 2.0 picture
# third cut (2026-12-07, user: 'some features far too fast to take in, the scene montage at the end far too long'): ONE shot per feature, 2..4 bars each;
# part of the features moved into the loud part, the pure montage is 13 bars
# A: light (bars 8..25)
shot(8, 10, "t3_castle", 0, z=(1.0, 1.08));                    cap(8, 10, "DYNAMIC LIGHTING")
h(10, 12, 755, z=(1.05, 1.12));                                cap(10, 12, "EVERY TORCH LIGHTS THE ROOM")
shot(12, 14, "t3_lava", 110, z=(1.0, 1.08));                   cap(12, 14, "LIGHT SHAFTS  ·  HEAT HAZE")
# F (user: 'hardly any shadow in that scene' = Ryuma 611 at noon; the sun is fixed, az 90 / el 55): light off -> on wipe in the castle court 32
# F (user: 'hardly any shadow' in Ryuma 611 at noon; the sun is pale by design, the castle court 32 off / on showed almost nothing either; user chose
# a torch scene): light off -> on wipe in the torch dungeon 655 (lit ledge top, its front face and the floor below in shadow)
TL.append((B(14), B(16), "wipe", dict(new="t3_dungeon", old="t3_dungeon_o", start=20, rev=True, hold=0.3)));  cap(14, 16, "REAL 3D SHADOWS")
shot(16, 19, "t3_tlapse3", 0, z=(1.0, 1.06), speed=1.9);       cap(16, 19, "DAY  &  NIGHT")
shot(19, 21, "t3_verla_n", 0, z=(1.05, 1.12));                  cap(19, 21, "WINDOWS GLOW AT NIGHT")
shot(21, 23, "t3_beach", 60, z=(1.35, 1.45), cx=0.47, cy=0.36); cap(21, 23, "WATER REFLECTIONS")
# H (2026-12-08): the second clear light comparison: the same night swing with Lighting off (= the original) first, the divider uncovers the glow
TL.append((B(23), B(25), "wipe", dict(new="t3_swr_a", old="t3_swr_a_o", start=30, rev=True, hold=0.3, z=1.3, cx=0.48, cy=0.38)));  cap(23, 25, "THE SWORD LIGHTS THE NIGHT")
# calm: comfort and story (bars 25..43)
TL.append((B(25), B(27), "stills", dict(names=["t3_map"], title="")));  cap(25, 27, "WORLD MAP")
shot(27, 30, "t3_friday2", 30, whip=False);                    cap(27, 30, "FRIDAY HINTS", "tl")
shot(30, 33, "t3_states2", 50, z=(1.3, 1.4), cx=0.3, cy=0.62, whip=False); cap(30, 33, "SAVE STATES  ·  4 SLOTS", "tl")
shot(33, 34, "t3_qe", 78, z=(1.3, 1.35), cx=0.3, cy=0.55, speed=0.6, whip=False)
shot(34, 35, "t3_qe", 236, z=(1.3, 1.38), cx=0.42, cy=0.5, whip=False);  cap(33, 35, "QUICK EQUIP  ·  QUICK ITEMS", "tl")
LANGS = (("en", "ENGLISH"), ("de", "DEUTSCH"), ("en_tone", "ENGLISH  ·  JAPANESE TONE"), ("fr", "FRANÇAIS"), ("es", "ESPAÑOL"), ("it", "ITALIANO"),
         ("ru", "РУССКИЙ"), ("uk", "УКРАЇНСЬКА"), ("ko", "한국어"), ("ja", "日本語"))
# F (2026-12-07, user): the languages listed (Japanese needs the Japanese ROM), the Mod Workshop shown at work (3 bars instead of 2, languages 3 instead of 4)
TL.append((B(35), B(38), "langs", {}));                         cap(35, 38, "%d LANGUAGES" % len(LANGS), "tl")
TL.append((B(38), B(41), "ws", {}));                            cap(38, 39, "MOD WORKSHOP: YOUR OWN MUSIC");  cap(39, 41, "MOD WORKSHOP: YOUR OWN TEXTS AND NAMES")
shot(41, 43, "t3_bath", 160, z=(1.15, 1.2), cx=0.3, cy=0.45, whip=False); cap(41, 43, "RESTORED FROM THE JAPANESE RELEASE")
# build (bars 43..48)
shot(43, 45, "t3_sprint2", 20, z=(1.0, 1.06));                 cap(43, 45, "SPRINT")
TL.append((B(45), B(48), "wipe", dict(new="t3_hud2_n", old="t3_hud2_o", start=20)));  cap(45, 48, "MODERN HUD", "tl")
# break: four bars, the promise
TL.append((B(48), B(52), "card", dict(lines=["EVERY ADDITION CAN BE SWITCHED OFF.", "ALL OFF  =  THE ORIGINAL CARTRIDGE."], bg="h_565", start=0, size=60)))
# loud part: the action features first (bars 52..62), then the montage of the user's own play (bars 62..76), one room per bar, windows with real progress
TL.append((B(52), B(53.5), "split", dict(left="t3_swords_o", right="t3_swords_n", start=200, crop=(420, 472), cx=1010, cy=450, title="")))   # H: crop 700 x 788 -> 420 x 472 (2.3x): the trail / sparks were too small to see
TL.append((B(53.5), B(55), "split", dict(left="t3_swords_o", right="t3_swords_n", start=530, crop=(420, 472), cx=1010, cy=450, title="")));  cap(52, 55, "SWORD EFFECTS")
shot(55, 57, "t3_boots", 0, z=(2.3, 2.4), cx=0.52, cy=0.44, speed=1.6);  cap(55, 57, "BOOT COLORS")
TL.append((B(57), B(58.5), "ffwd", dict(name="h_475", start=0)));  cap(57, 58.5, "FAST FORWARD  2×  3×  4×")
TL.append((B(58.5), B(60), "wide", {}));                         cap(58.5, 60, "WIDESCREEN  ·  FULL HEIGHT")
TL.append((B(60), B(62), "tri", dict(names=["h_83", "h_777", "h_750"], starts=[off("h_83"), off("h_777"), off("h_750")])))
cap(60, 62, "NATIVE PACE  ·  NO SPRITE LIMIT")
h(62, 63, 185, flash=0.5)
shot(63, 64, "t3_ship", 200)
h(64, 65, 629)
h(65, 66, 638)
TL.append((B(66), B(68), "tri", dict(names=["h_465", "h_183", "h_443"], starts=[off("h_465"), off("h_183"), off("h_443")])))
h(68, 69, 721)
h(69, 70, 430)
h(70, 71, 451)
h(71, 72, 711)
h(72, 73, 488)
h(73, 74, 98)
h(74, 75, 761)
h(75, 76, 32)
# outro: '...and more', platforms, the logo on the song's ending
# H (2026-12-08): the outro was ~30 s of cards on blurred dark forest clips and a 12 s logo; now the cards stand on BRIGHT live clips (a dark band behind
# the text only), two more bright shots follow, the logo keeps the last 6 s (the song's ending)
TL.append((B(76), B(80), "card", dict(lines=["CRT FILTERS  ·  xBR  ·  DE-DITHER  ·  CLOUD SHADOWS", "ENEMY DISSOLVE  ·  ITEM INFO  ·  BUY QUANTITY", "KEYBINDINGS  ·  DIFFICULTY  ·  NATIVE PACE", "...AND MORE"], bg="t3_coast", start=0, size=40, live=True)))
TL.append((B(80), B(84), "card", dict(lines=["STEAM DECK  ·  LINUX  ·  WINDOWS", "BUILT FROM YOUR OWN ROM"], bg="t3_forest", start=0, live=True)))
shot(84, 86, "t3_sun", 30, z=(1.05, 1.12))
shot(86, 88, "t3_falls", 30, z=(1.0, 1.08))
TL.append((B(88), DUR, "end", dict(bg="t3_coast", start=120)))


# ---------------------------------------------------------------- renderers
def whip(img, u):
    """horizontal motion blur that fades out over the first 0.12 s of a hard cut"""
    if u >= 1:
        return img
    k = int(60 * S * (1 - u) ** 2)
    if k < 2:
        return img
    a = np.asarray(img).astype(np.float32)
    o = np.zeros_like(a)
    for d in range(0, k, max(1, k // 8)):
        o += np.roll(a, d - k // 2, axis=1)
    o /= len(range(0, k, max(1, k // 8)))
    return Image.fromarray(o.astype(np.uint8))


def render_clip(t, t0, t1, a):
    i = a["start"] + (t - t0) * 60 * a["speed"]
    img = frame(a["name"], i)
    u = (t - t0) / (t1 - t0); z0, z1 = a["z"]
    img = zoom(img, z0 + (z1 - z0) * (u * u * (3 - 2 * u) * 0.4 + u * 0.6), a["cx"], a["cy"])
    if a["whip"]:
        img = whip(img, (t - t0) / 0.12)
    fl = max(0.0, 1 - (t - t0) / 0.15) * a["flash"]
    fd = min(1.0, (t - t0) / a["dip"], (t1 - t) / a["dip"]) if a["dip"] else 1.0
    return finish(img, flash=fl, fade=fd)


def render_intro(t):
    """bars 0..4: the 1992 original, 4:3, small and centred ('LANDSTALKER · MEGA DRIVE · 1992'); 4..5.5 it opens to 16:9 and becomes 2.0; 5.5..8 the title over 2.0"""
    i = int(t * 60)
    fo, fn = frame("t3_open_o", i), frame("t3_open_n", i)
    # the 4:3 original inside the 1920x1080 clip: find the picture box once (non-black bounding box)
    org_full = fo   # the WIDE 0 clip is the whole 320 x 224 picture stretched to 16:9: shown again at its real 4:3 shape (OASP)
    u = min(1.0, max(0.0, (t - B(4)) / (1.5 * P)))
    e = u * u * (3 - 2 * u)
    s0 = 0.62
    bw = W * (s0 + (1 - s0) * e)
    asp = OASP + (W / H - OASP) * e
    bh = bw / asp
    canvas = Image.new("RGB", (W, H), (6, 6, 8))
    org = org_full.resize((int(bw), int(bh)), Image.BICUBIC)
    box = org
    if e > 0:
        cw = H * bw / bh
        src = fn.crop(((W - cw) / 2, 0, (W + cw) / 2, H)).resize((int(bw), int(bh)), Image.BICUBIC)
        box = Image.blend(org, src, min(1.0, e * 1.3))
    if e < 1:   # the original as an old TV picture: scanlines (one per game line) and a thin bezel, both fade out while the picture opens
        a = np.asarray(box).astype(np.float32)
        rows = (np.arange(box.size[1]) * 224.0 / box.size[1]) % 1.0
        a *= (1 - 0.35 * (1 - e) * (rows > 0.55))[:, None, None]
        box = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    x0, y0 = int((W - bw) / 2), int((H - bh) / 2)
    canvas.paste(box, (x0, y0))
    if e < 1:
        d = ImageDraw.Draw(canvas); g = int(70 * (1 - e))
        d.rounded_rectangle([x0 - 14 * S, y0 - 14 * S, x0 + bw + 14 * S, y0 + bh + 14 * S], radius=int(18 * S), outline=(g, g, g + 6), width=max(1, int(3 * S)))
    img = finish(canvas, fade=min(1.0, t / 0.4), flash=max(0.0, 1 - abs(t - B(4)) / 0.15) * 0.5)
    if t < B(4):
        img = put_caption(img, "LANDSTALKER  ·  MEGA DRIVE  ·  1992", "", t, 0.4, B(4) - 0.2)
    if t >= B(5.5):
        img = r2.title_card(img, t - B(5.5))
    return img


OASP = 4 / 3


def render_tri(t, t0, t1, a):
    """three clips in slanted panels that slide in one after the other"""
    out = Image.new("RGB", (W, H))
    n = len(a["names"]); pw = W / n
    mask_full = Image.new("L", (W, H), 0)
    for k, (nm, st) in enumerate(zip(a["names"], a["starts"])):
        tk = t0 + k * 0.12
        if t < tk:
            continue
        im = frame(nm, st + (t - t0) * 60)
        im = zoom(im, 1.25, 0.5, 0.5)
        sl = int(70 * S)
        x0, x1 = k * pw, (k + 1) * pw
        dx = (x0 + x1) / 2 - W / 2   # F (user: 'left and right only meaningless parts of the picture'): the clip's centre (Nigel) in the middle of its panel
        m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
        d.polygon([(x0 + sl, 0), (x1 + sl, 0), (x1 - sl, H), (x0 - sl, H)], fill=255)
        slide = (1 - min(1.0, (t - tk) / 0.25)) ** 3 * H * 0.3
        im = im.crop((0, 0, W, H)).transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -slide))
        m = m.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, -slide))
        out.paste(im, (0, 0), m)
    out = finish(out, flash=max(0.0, 1 - (t - t0) / 0.12) * 0.35)
    d = ImageDraw.Draw(out)
    sl = int(70 * S)
    for k in range(1, n):
        x = k * pw
        d.line([(x + sl, 0), (x - sl, H)], fill=AMBER, width=max(2, int(4 * S)))
    return out


def render_langs(t, t0, t1, a):
    """the priest's first text box in every language, a quick flicker (one language per beat), the language name small at the bottom"""
    n = len(LANGS); seg = (t1 - t0) / n
    k = min(n - 1, int((t - t0) / seg))
    code, nm = LANGS[k]
    img = frame("t3_lang_" + code, 95 + (t - t0 - k * seg) * 60)
    img = zoom(img, 1.12, 0.5, 0.86)
    img = finish(img, flash=max(0.0, 1 - (t - t0 - k * seg) / 0.08) * 0.25)
    return lang_list(img, k, min(1.0, (t - t0) / 0.3))


CJK = "../noto-cjk/NotoSansCJK-Regular.ttc"   # F: Hangul / kanji / Cyrillic (NotoSans-Regular drew empty boxes for 한국어 / 日本語 in E)
LIST = (("ENGLISH", 0), ("DEUTSCH", 1), ("ENGLISH (JP TONE)", 2), ("FRANÇAIS", 3), ("ESPAÑOL", 4), ("ITALIANO", 5), ("РУССКИЙ", 6), ("УКРАЇНСЬКА", 7), ("한국어", 8), ("日本語*", 9))


def lang_list(img, k, a):
    """F (user: 'list which languages they are'): all names in one line under the headline, the shown one amber; the Japanese tone counts as English"""
    fl, fc = font("NotoSans-Regular.ttf", 38), font(CJK, 38); tr = 3 * S; gap = 46 * S   # H: 27 -> 38 in two rows (unreadable on a phone)   # CJK font only for Hangul / kanji (it lacks the Ukrainian Ї)
    fof = lambda n: fc if ord(n[0]) > 0x3000 else fl
    y = 350 * S; rowh = 62 * S
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(band).rectangle([0, y - 30 * S, W, y + 2 * rowh + 70 * S], fill=(0, 0, 0, int(150 * a)))
    img = img.convert("RGBA"); img.alpha_composite(band); img = img.convert("RGB")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cur = k
    for r, row in enumerate((LIST[:5], LIST[5:])):   # H: two rows of five
        ws = [text_w(n, fof(n), tr) for n, _ in row]
        x = (W - (sum(ws) + gap * (len(row) - 1))) / 2
        for (n, i), w in zip(row, ws):
            spaced(d, (x, y + r * rowh), n, fof(n), (AMBER if i == cur else (235, 235, 235)) + (int(255 * a),), tr); x += w + gap
    f2 = font(CJK, 28); n2 = "* JAPANESE NEEDS THE JAPANESE ROM"
    spaced(d, ((W - text_w(n2, f2, tr)) / 2, y + 2 * rowh + 12 * S), n2, f2, (200, 200, 200, int(220 * a)), tr)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(6 * S)).point(lambda v: v * 0.9))
    img = img.convert("RGBA"); img.alpha_composite(sh); img.alpha_composite(lay)
    return img.convert("RGB")


WSSTILL = {}


def ws_still(nm):
    """a Mod Workshop still (1920 x 1080 PNG); the Music page's folder line (= the user's home path) and the 'own texts are switched off' status of the
    test HOME are painted over with the panel colour (F, user: 'paint something over the path, only for the trailer')"""
    if nm not in WSSTILL:
        im = Image.open(os.path.join(OUT, "clips", nm + ".png")).convert("RGB")
        bg = im.getpixel((1500, 600)) if nm == "t3_ws_music" else im.getpixel((1500, 860))
        d = ImageDraw.Draw(im)
        if nm == "t3_ws_music":
            d.rectangle([1150, 808, 1885, 945], fill=bg)
        else:
            d.rectangle([840, 930, 1890, 985], fill=bg)
        WSSTILL[nm] = im.resize((W, H), Image.LANCZOS)
    return WSSTILL[nm]


def render_ws(t, t0, t1, a):
    """F: Mod Workshop at work: bar 1 the Music page (own songs per piece), bar 2 'Nigel' renamed letter by letter on the Names page,
    bar 3 the dialogue preview with the new name, zoomed in"""
    bar = (t1 - t0) / 3; u = (t - t0) / bar
    if u < 1:
        im = zoom(ws_still("t3_ws_music"), 1.0 + 0.05 * u, 0.3, 0.4)
    elif u < 2:
        k = min(3, int((u - 1) * 5))
        im = zoom(ws_still("t3_ws_type%d" % k), 1.12, 0.62, 0.4)
    else:
        v = u - 2; e = v * v * (3 - 2 * v)
        im = zoom(ws_still("t3_ws_type3"), 1.12 + 0.5 * e, 0.62 + 0.08 * e, 0.4 + 0.1 * e)
    g = Image.new("L", (1, H)); g.putdata([int(225 * min(1.0, max(0.0, (y / H - 0.62) / 0.25))) for y in range(H)])   # dark fade at the bottom: the caption stays readable over the lists
    im = Image.composite(Image.new("RGB", (W, H)), im, g.resize((W, H)))
    return finish(im, flash=max(0.0, 1 - (t - t0 - (0 if u < 1 else bar)) / 0.12) * (0.4 if u < 2 else 0.0))


def render_ffwd(t, t0, t1, a):
    """the clip at 1x, 2x, 3x, 4x in quick steps (what the Fast Forward key does), with the speed tag top right"""
    u = (t - t0) / (t1 - t0); sp = 1 + min(3, int(u * 4))
    seg = (t1 - t0) / 4; base = 0.0
    for s in range(1, sp):
        base += seg * 60 * s
    i = a["start"] + base + (t - t0 - (sp - 1) * seg) * 60 * sp
    img = finish(zoom(frame(a["name"], i), 1.05))
    return label(img, "▶" * min(sp, 4) + "  %d×" % sp, W - 200 * S, 60 * S, 1.0, size=40, track=4, color=AMBER)


def render_wide(t, t0, t1, a):
    """the 4:3 original box widens to the full 16:9 2.0 picture inside one bar"""
    i = int(160 + (t - t0) * 60)
    fn = frame("t3_open_n", i)
    u = min(1.0, (t - t0) / ((t1 - t0) * 0.7)); e = u * u * (3 - 2 * u)
    bw0 = H * OASP
    bw = bw0 + (W - bw0) * e
    canvas = Image.new("RGB", (W, H), (6, 6, 8))
    src = fn.crop(((W - bw) / 2, 0, (W + bw) / 2, H))
    canvas.paste(src, (int((W - bw) / 2), 0))
    d = ImageDraw.Draw(canvas)
    if e < 1:
        for x in ((W - bw) / 2, (W + bw) / 2):
            d.rectangle([x - 2 * S, 0, x + 2 * S, H], fill=AMBER)
    return finish(canvas)


def render_card(t, t0, t1, a):
    """blurred, darkened clip behind 1..3 centred lines (the last one amber), lines fade in one after the other"""
    fade = min(1.0, (t - t0) / 0.4, (t1 - t) / 0.3)
    n = len(a["lines"]); sz = a.get("size", 50); gap = sz * 1.8
    if a.get("live"):   # H: the clip plays sharp and bright, only a soft dark band behind the lines
        img = finish(zoom(frame(a["bg"], a["start"] + (t - t0) * 60), 1.0 + 0.06 * (t - t0) / (t1 - t0)))
        hb = (n * gap + 70) * S; y0 = H / 2 - (n * gap) / 2 * S - 45 * S
        g = Image.new("L", (1, H)); g.putdata([int(165 * max(0.0, 1 - abs((y - (y0 + hb / 2)) / (hb / 2 + 60 * S)) ** 3)) for y in range(H)])
        img = Image.composite(Image.new("RGB", (W, H)), img, g.resize((W, H)))
    else:
        img = finish(frame(a["bg"], a["start"] + (t - t0) * 30).filter(ImageFilter.GaussianBlur(14 * S)), fade=0.4)
    for k, line in enumerate(a["lines"]):
        img = label(img, line, W / 2, H / 2 - (n * gap) / 2 * S + k * gap * S, max(0.0, min(fade, (t - t0 - 0.25 * k) / 0.4)), f="NotoSans-Light.ttf", size=sz, track=8,
                    color=AMBER if k == n - 1 else (255, 255, 255))
    return img


def render_end(t, t0, t1, a):
    """the logo over a slow, blurred and darkened clip; the address fades in; everything fades out with the song's last note"""
    bg = frame(a["bg"], a["start"] + (t - t0) * 20).filter(ImageFilter.GaussianBlur(10 * S))
    bg = zoom(bg, 1.0 + 0.05 * (t - t0) / (t1 - t0))
    img = r2.title_card(finish(bg, fade=0.62), t - t0)
    al = min(1.0, max(0.0, (t - t0 - 1.2) / 0.8))
    img = label(img, "github.com/cmdrlucid/Project-Friday", W / 2, H / 2 + 150 * S, al, size=32, track=4, color=(210, 210, 210))
    return finish(img, fade=min(1.0, max(0.0, (t1 - t) / 2.5), (t - t0) / 0.5 + 0.0))


def render_wipe(t, t0, t1, a):
    """2026-12-07 (user): the MODERN HUD first and longer, then a divider sweeps from right to left and uncovers the original HUD; each side labelled"""
    i = a["start"] + (t - t0) * 60
    fn, fo = frame(a["new"], i), frame(a["old"], i)
    if a.get("z"):   # H: both halves zoomed alike (the sword wipe)
        fn, fo = zoom(fn, a["z"], a.get("cx", 0.5), a.get("cy", 0.5)), zoom(fo, a["z"], a.get("cx", 0.5), a.get("cy", 0.5))
    ln, lo = "PROJECT FRIDAY 2.0", "ORIGINAL"
    if a.get("rev"):   # F: the original first, the divider uncovers 2.0
        fn, fo, ln, lo = fo, fn, lo, ln
    hold = (t1 - t0) * a.get("hold", 0.55)
    u = min(1.0, max(0.0, (t - t0 - hold) / ((t1 - t0) - hold - 0.3)))
    x = int(W * (1.0 - (u * u * (3 - 2 * u))))   # x = left edge of the original part (W = none of it yet)
    out = fn.copy(); out.paste(fo.crop((x, 0, W, H)), (x, 0))
    out = finish(out, flash=max(0.0, 1 - (t - t0) / 0.12) * 0.4)
    if x < W:
        d = ImageDraw.Draw(out); d.rectangle([x - int(2 * S), 0, x + int(2 * S), H], fill=AMBER)
    ain = min(1.0, (t - t0) / 0.3)
    if x > 260 * S:
        out = label(out, ln, x / 2, H - 130 * S, ain, size=28, color=AMBER if ln != "ORIGINAL" else (255, 255, 255))
    if x < W - 260 * S:
        out = label(out, lo, (x + W) / 2, H - 130 * S, min(1.0, u * 3), size=28, color=AMBER if lo != "ORIGINAL" else (255, 255, 255))
    return out


def render(t):
    img = None
    for t0, t1, kind, a in TL:
        if t0 <= t < t1:
            if kind == "intro":
                img = render_intro(t)
            elif kind == "clip":
                img = render_clip(t, t0, t1, a)
            elif kind == "wipe":
                img = render_wipe(t, t0, t1, a)
            elif kind == "split":
                img = r2.render_split(t, t0, t1, a)
            elif kind == "stills":
                img = r2.render_stills(t, t0, t1, a)
            elif kind == "card":
                img = render_card(t, t0, t1, a)
            elif kind == "end":
                img = render_end(t, t0, t1, a)
            elif kind == "tri":
                img = render_tri(t, t0, t1, a)
            elif kind == "langs":
                img = render_langs(t, t0, t1, a)
            elif kind == "ffwd":
                img = render_ffwd(t, t0, t1, a)
            elif kind == "ws":
                img = render_ws(t, t0, t1, a)
            elif kind == "wide":
                img = render_wide(t, t0, t1, a)
            break
    if img is None:
        img = Image.new("RGB", (W, H))
    for c0, c1, title, pos in CAP:
        if c0 <= t < c1:
            img = put_caption(img, title, "", t, c0, c1, pos=pos)
    return img


def parallel(ta, tb, name, jobs):
    """--jobs N: N renderer processes on equal parts (video only), joined without re-encoding, then the song muxed in once"""
    n = int(round((tb - ta) * FPS)); cuts = [ta + (n * k // jobs) / FPS for k in range(jobs + 1)]
    base = [a for a in sys.argv[1:] if a == "--preview"]
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__)] + base + ["--from", "%.6f" % cuts[k], "--to", "%.6f" % cuts[k + 1], "--out", "%s_part%d" % (name, k), "--noaudio"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for k in range(jobs)]
    for p in procs:
        p.wait()
    lst = os.path.join(OUT, name + "_parts.txt")
    with open(lst, "w") as f:
        for k in range(jobs):
            f.write("file '%s'\n" % os.path.join(OUT, "%s_part%d.mp4" % (name, k)))
    o = os.path.join(OUT, name + ".mp4")
    fade = "afade=t=out:st=%.2f:d=1.0" % max(0, tb - ta - 1.0) if tb < DUR - 0.5 else "anull"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ss", str(ta), "-t", str(tb - ta), "-i", SONG, "-af", fade,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", o], check=True)
    for k in range(jobs):
        os.remove(os.path.join(OUT, "%s_part%d.mp4" % (name, k)))
    os.remove(lst)
    print("[render] ->", o)


def main():
    ta = float(arg("--from", 0)); tb = float(arg("--to", DUR))
    name = arg("--out", "preview" if PREVIEW else "trailer3")
    if "--jobs" in sys.argv:
        return parallel(ta, tb, name, int(arg("--jobs", 3)))
    o = os.path.join(OUT, name + ".mp4")
    if "--noaudio" in sys.argv:
        enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", o], stdin=subprocess.PIPE)
        for k in range(int(round((tb - ta) * FPS))):
            enc.stdin.write(render(ta + k / FPS).tobytes())
        enc.stdin.close(); enc.wait()
        return
    fade = "afade=t=out:st=%.2f:d=1.0" % max(0, tb - ta - 1.0) if tb < DUR - 0.5 else "anull"
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-ss", str(ta), "-t", str(tb - ta), "-i", SONG, "-af", fade,
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "256k", "-shortest", o], stdin=subprocess.PIPE)
    n = int((tb - ta) * FPS)
    for k in range(n):
        t = ta + k / FPS
        enc.stdin.write(render(t).tobytes())
        if k % (FPS * 4) == 0:
            print(f"[render] {t:5.1f} s / {tb:.1f} s", flush=True)
    enc.stdin.close(); enc.wait()
    print("[render] ->", o)


if __name__ == "__main__":
    main()

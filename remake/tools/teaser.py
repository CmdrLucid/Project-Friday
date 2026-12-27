#!/usr/bin/env python3
"""teaser.py [film|cut|all] [--song FILE] -- the teaser 'PROJECT FRIDAY R' (user 2026-12-27): Nigel on the lighthouse of Ryuma, then the flight round Ryuma, over Mercator, Verla, the western sea and Destel to the lake shrine (remake/godot/teaser.tscn).
film = every picture, unseen (gamescope headless), 1920 x 1080, 60 a second;  cut = title, sound of the sea (made here), song, -> teaser.mp4.   Needs PIL (~/.landstalker_trailer/venv).
Everything lies in ~/Project-Friday-Test/lktest/teaser, nothing of it goes into git.  The song is the user's own (Mods/music), no recording of the original."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.join(HERE, "..", "godot"); D = os.path.expanduser("~/Project-Friday-Test/lktest/teaser")
W, H, FPS, LENGTH = 1920, 1080, 60, 94.0            # LENGTH as in teaser.gd
OPEN = 6.5                                          # the song opens up when the lens leaves him
TITLE = 86.5
SONG = os.path.join(HERE, "..", "..", "landstalker", "Mods", "music", "lets go on an adventure.mp3")
AMBER = (245, 179, 66)

def film():
    out = os.path.join(D, "frames"); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    env = dict(os.environ, LANDSTALKER_GODOT_FRAMES=out, LANDSTALKER_GODOT_SAVES=os.path.join(D, "sf"))
    env.pop("LANDSTALKER_GODOT_SHOT", None)
    subprocess.run([sys.executable, os.path.join(HERE, "slot.py"), "godot", "gamescope", "--backend", "headless", "-W", str(W), "-H", str(H), "-r", "999", "--", os.path.expanduser("~/.local/bin/godot"), "--path", GODOT,
                    "--audio-driver", "Dummy", "--resolution", "%dx%d" % (W, H), "--fixed-fps", str(FPS), "res://teaser.tscn", "--disable-vsync"], env=env, check=True)
    print("pictures:", len(os.listdir(out)))

def title():
    """the lettering of the 2.0 trailer (landstalker/tools/trailer/render2.py title_card), the R in amber"""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    font = lambda n, s: ImageFont.truetype("/usr/share/fonts/noto/" + n, s)
    wide = lambda t, f, k: sum(f.getlength(c) + k for c in t) - k
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def line(x, y, t, f, col, k):
        for c in t: d.text((x, y), c, font=f, fill=col); x += f.getlength(c) + k
        return x
    thin, bold, small = font("NotoSans-Light.ttf", 132), font("NotoSans-Bold.ttf", 132), font("NotoSans-Medium.ttf", 32)
    bold2 = font("NotoSans-Bold.ttf", 38)
    a, b = "PROJECT FRIDAY ", "R"; w = wide(a, thin, 14) + 14 + wide(b, bold, 0); x = line((W - w) / 2, 400, a, thin, (255, 255, 255, 255), 14); line(x, 400, b, bold, AMBER + (255,), 0)
    s = "LANDSTALKER  ·  THE 3D REMAKE"; line((W - wide(s, small, 7)) / 2, 580, s, small, (240, 240, 240, 255), 7)
    s = "WORK IN PROGRESS"; line((W - wide(s, bold2, 9)) / 2, 660, s, bold2, AMBER + (255,), 9)
    tiny = font("NotoSans-Regular.ttf", 23)       # as at the end of the first trailer
    for i, s in enumerate(("Fan project, non-commercial. Requires your own Landstalker ROM - no game data is included.", "Not affiliated with or endorsed by SEGA or Climax Entertainment. Landstalker © SEGA 1992.")): line((W - wide(s, tiny, 1)) / 2, 976 + 34 * i, s, tiny, (235, 235, 235, 255), 1)
    back = Image.new("RGBA", (W, H), (0, 0, 0, 95)); soft = Image.new("RGBA", (W, H), (0, 0, 0, 0)); soft.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.9)))
    Image.alpha_composite(Image.alpha_composite(back, soft), lay).save(os.path.join(D, "title.png"))

def cut(song):
    title(); L = LENGTH
    v = ("[0:v]fade=in:0:st=0:d=1.0[a];[1:v]format=rgba,fade=in:st=%.2f:d=1.2:alpha=1[t];[a][t]overlay=0:0:shortest=1,fade=out:st=%.2f:d=1.2,format=yuv420p[v];" % (TITLE, L - 1.2))
    # sea: brown noise in slow waves; song: dull and low while he stands there, then open
    s = ("[2:a]lowpass=f=900,highpass=f=60,tremolo=f=0.17:d=0.55,volume=1.6,afade=in:d=1.0,volume='if(lt(t,%.2f),1,max(0.12,1-(t-%.2f)/3))':eval=frame[sea];"
         "[3:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,asplit[m1][m2];[m1]lowpass=f=500,volume='0.45*(1-clip((t-%.2f)/1.5,0,1))':eval=frame[dull];[m2]volume='clip((t-%.2f)/1.5,0,1)':eval=frame[full];"
         "[sea][dull][full]amix=inputs=3:normalize=0:duration=longest,atrim=0:%.2f,afade=in:d=0.6,afade=out:st=%.2f:d=2.4,alimiter=limit=0.89,aresample=48000[s]" % (OPEN, OPEN, L, OPEN - .5, OPEN - .5, L, L - 2.4))
    out = os.path.join(D, "teaser.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(D, "frames", "f%05d.jpg"), "-loop", "1", "-framerate", str(FPS), "-i", os.path.join(D, "title.png"),
                    "-f", "lavfi", "-t", str(L), "-i", "anoisesrc=color=brown:amplitude=0.6:seed=7:sample_rate=48000", "-i", song, "-filter_complex", v + s, "-map", "[v]", "-map", "[s]", "-t", str(L),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-movflags", "+faststart", out], check=True)
    print("film:", out, os.path.getsize(out) // 1000000, "MB")

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "all"
    song = sys.argv[sys.argv.index("--song") + 1] if "--song" in sys.argv else SONG
    if what in ("film", "all"): film()
    if what in ("cut", "all"): cut(song)

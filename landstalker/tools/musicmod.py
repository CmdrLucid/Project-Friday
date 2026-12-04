#!/usr/bin/env python3
"""musicmod.py OUT_LANG [MODS_DIR]: own songs instead of the game's music (docs/MUSIC_MOD_IDEAS.md, MOD_WORKSHOP_PLAN 4) -> OUT_LANG/musicmod.dat for the game.

The player puts songs with any names into <mods>/music/ and says in <mods>/music/music.json which piece they replace:
    {"pieces": {"1": {"file": "massan.mp3", "volume": 100, "loop_start": 0.0, "loop_end": 0.0}}}
key = the game's music number (decimal or "0x13"; 1..47, docs/MUSIC_MOD_IDEAS.md / the reference sounds.inc), volume in percent (default 100),
loop_start / loop_end in seconds (default: the whole file repeats; loop_end 0 = the end of the file).  MP3 or OGG Vorbis (an OGG's own LOOPSTART / LOOPLENGTH tags are used when music.json gives no loop).
SAFETY (files come from mods): only plain file names inside <mods>/music (no paths, no links that lead out), allowed types only, at most 64 MB per file,
at most 47 pieces; anything else is skipped with a message (the original music plays).  Missing music.json = no own music (the file is removed).
OWN SOUND EFFECTS (2026-12-04): <mods>/sounds/sounds.json {"sounds": {"83": {"file": "jump.wav", "volume": 100}}}: the effects $41..$7A (65..122) and the short
pieces that pause the music (5 6 7 8 11 12 15), same safety rules inside <mods>/sounds; WAV too (also for songs).
Output lines (UTF-8, TAB): 'M <number> <absolute path> <volume> <loop start s> <loop end s>' (songs + short pieces), 'E <number> <absolute path> <volume>' (effects); a first line 'OFF' = own music switched off (<mods>/switches.json).  tools/modlayer.py sync calls this at every start."""
import json, os, sys

TYPES = (".mp3", ".ogg", ".wav")
MAXSIZE = 64 << 20


JINGLES = (5, 6, 7, 8, 0x0B, 0x0C, 0x0F)   # (not the dog whistle $0D: it loops, left out 2026-12-04)   # the short pieces that pause the music: chosen on the workshop's Sound effects page, stored in sounds.json


def read_cfg(folder, name, key, ok, what):
    """the entries of <folder>/<name> ("<key>": {"<number>": {"file": .., "volume": .., ...}}) -> [(number, absolute path, entry dict)]"""
    cfg = os.path.join(folder, name); out = []
    if not os.path.isfile(cfg): return out
    try: pieces = json.load(open(cfg, encoding="utf-8-sig")).get(key, {})
    except (OSError, ValueError, AttributeError) as e: print("musicmod: %s unreadable (%s), originals" % (cfg, e)); return out
    if not isinstance(pieces, dict): return out
    real = os.path.realpath(folder)
    for k, e in list(pieces.items())[:128]:
        try: num = int(str(k), 0)
        except ValueError: print("musicmod: %s %r is no number, skipped" % (what, k)); continue
        if not ok(num): print("musicmod: %s %d is not one of the numbers of this file, skipped" % (what, num)); continue
        if isinstance(e, str): e = {"file": e}
        if not isinstance(e, dict): continue
        f = str(e.get("file", ""))
        if not f or os.path.basename(f) != f or f.startswith("."): print("musicmod: %r: only a plain file name in %s, skipped" % (f, folder)); continue
        if not f.lower().endswith(TYPES): print("musicmod: %s: type not supported (%s), skipped" % (f, " ".join(TYPES))); continue
        p = os.path.join(folder, f)
        if not os.path.isfile(p): print("musicmod: %s missing, the original plays" % p); continue
        if os.path.dirname(os.path.realpath(p)) != real: print("musicmod: %s leads out of %s, skipped" % (f, folder)); continue
        if os.path.getsize(p) > MAXSIZE: print("musicmod: %s larger than 64 MB, skipped" % f); continue
        out.append((num, os.path.abspath(p), e))
    return out


def num_of(e, key, d):
    try: v = float(e.get(key, d)); return v if v == v and v >= 0 else d
    except (TypeError, ValueError): return d


def build(outdir, mods):
    out = os.path.join(outdir, "musicmod.dat"); lines = []
    songs = {n: (p, e) for n, p, e in read_cfg(os.path.join(mods, "music"), "music.json", "pieces", lambda n: 1 <= n <= 0x2F, "piece")}
    sounds = read_cfg(os.path.join(mods, "sounds"), "sounds.json", "sounds", lambda n: n in JINGLES or 0x41 <= n <= 0x7A, "sound")
    for n, p, e in sounds:
        if n in JINGLES: songs[n] = (p, e)   # (sounds.json wins over an older music.json entry of a short piece)
    for n, (p, e) in songs.items():
        lines.append("M\t%d\t%s\t%d\t%.4f\t%.4f" % (n, p, int(max(0, min(200, num_of(e, "volume", 100)))), num_of(e, "loop_start", 0.0), num_of(e, "loop_end", 0.0)))
    for n, p, e in sounds:
        if n not in JINGLES: lines.append("E\t%d\t%s\t%d" % (n, p, int(max(0, min(200, num_of(e, "volume", 100))))))
    if not lines:
        if os.path.isfile(out): os.remove(out)
        return 0
    import modlayer
    if not modlayer.switches(mods)["music"]: lines.insert(0, "OFF")   # switched off in the Mod Workshop (Mods page): the songs / sounds stay listed, the game plays the originals
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh: fh.write("\n".join(lines) + "\n")
    os.replace(tmp, out)
    print("musicmod: %d own songs, %d own sound effects -> %s%s" % (sum(1 for l in lines if l.startswith("M")), sum(1 for l in lines if l.startswith("E")), out, " (switched off)" if lines[0] == "OFF" else ""))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import modlayer
    sys.exit(build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else modlayer.mods_dir()))

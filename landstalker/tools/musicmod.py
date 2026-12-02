#!/usr/bin/env python3
"""musicmod.py OUT_LANG [MODS_DIR]: own songs instead of the game's music (docs/MUSIC_MOD_IDEAS.md, MOD_WORKSHOP_PLAN 4) -> OUT_LANG/musicmod.dat for the game.

The player puts songs with any names into <mods>/music/ and says in <mods>/music/music.json which piece they replace:
    {"pieces": {"1": {"file": "massan.mp3", "volume": 100, "loop_start": 0.0, "loop_end": 0.0}}}
key = the game's music number (decimal or "0x13"; 1..47, docs/MUSIC_MOD_IDEAS.md / the reference sounds.inc), volume in percent (default 100),
loop_start / loop_end in seconds (default: the whole file repeats; loop_end 0 = the end of the file).  MP3 or OGG Vorbis (an OGG's own LOOPSTART / LOOPLENGTH tags are used when music.json gives no loop).
SAFETY (files come from mods): only plain file names inside <mods>/music (no paths, no links that lead out), allowed types only, at most 64 MB per file,
at most 47 pieces; anything else is skipped with a message (the original music plays).  Missing music.json = no own music (the file is removed).
Output lines (UTF-8, TAB): 'M <number> <absolute path> <volume> <loop start s> <loop end s>'; a first line 'OFF' = own music switched off (<mods>/switches.json).  tools/modlayer.py sync calls this at every start."""
import json, os, sys

TYPES = (".mp3", ".ogg")
MAXSIZE = 64 << 20


def build(outdir, mods):
    mdir = os.path.join(mods, "music"); out = os.path.join(outdir, "musicmod.dat"); lines = []
    cfg = os.path.join(mdir, "music.json")
    if os.path.isfile(cfg):
        try: pieces = json.load(open(cfg, encoding="utf-8-sig")).get("pieces", {})
        except (OSError, ValueError) as e: print("musicmod: %s unreadable (%s), original music" % (cfg, e)); pieces = {}
        if not isinstance(pieces, dict): pieces = {}
        real = os.path.realpath(mdir)
        for k, e in list(pieces.items())[:47]:
            try: num = int(str(k), 0)
            except ValueError: print("musicmod: piece %r is no number, skipped" % k); continue
            if not 1 <= num <= 0x2F: print("musicmod: piece %d is no music number (1..47), skipped" % num); continue
            if isinstance(e, str): e = {"file": e}
            if not isinstance(e, dict): continue
            f = str(e.get("file", ""))
            if not f or os.path.basename(f) != f or f.startswith("."): print("musicmod: %r: only a plain file name in the music folder, skipped" % f); continue
            if not f.lower().endswith(TYPES): print("musicmod: %s: type not supported yet (%s), skipped" % (f, " ".join(TYPES))); continue
            p = os.path.join(mdir, f)
            if not os.path.isfile(p): print("musicmod: %s missing, the original plays" % p); continue
            if os.path.dirname(os.path.realpath(p)) != real: print("musicmod: %s leads out of the music folder, skipped" % f); continue
            if os.path.getsize(p) > MAXSIZE: print("musicmod: %s larger than 64 MB, skipped" % f); continue
            def num_of(key, d):
                try: v = float(e.get(key, d)); return v if v == v and v >= 0 else d
                except (TypeError, ValueError): return d
            vol = int(max(0, min(200, num_of("volume", 100))))
            lines.append("M\t%d\t%s\t%d\t%.4f\t%.4f" % (num, os.path.abspath(p), vol, num_of("loop_start", 0.0), num_of("loop_end", 0.0)))
    if not lines:
        if os.path.isfile(out): os.remove(out)
        return 0
    import modlayer
    if not modlayer.switches(mods)["music"]: lines.insert(0, "OFF")   # switched off in the Mod Workshop (Mods page): the songs stay listed, the game plays the original
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh: fh.write("\n".join(lines) + "\n")
    os.replace(tmp, out)
    print("musicmod: %d own songs -> %s%s" % (sum(1 for l in lines if l.startswith("M")), out, " (switched off)" if lines[0] == "OFF" else ""))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import modlayer
    sys.exit(build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else modlayer.mods_dir()))

#!/usr/bin/env python3
"""OWN SONGS instead of the game's music (docs/MUSIC_MOD_IDEAS.md; user 2026-12-02 'könntest du Musik austauschen ja auch machen und selbst testen').
Player code tools/musicmod/musicmod.c (into platform_sdl.c), data <exe dir>/lang/musicmod.dat from tools/musicmod.py (<mods>/music/music.json, every start).
Hooks: mem68k.c (every 68K write to the Z80 mailbox $1FFF -> lk_musmod_cmd), sound.c (lk_snd_gain / lk_snd_unity: the original MUSIC channels are silent while
an own song plays; effects keep their volume), z80.c z80_set_context (a quick load stops the song), platform_queue_audio (the song is mixed into every block
before the WAV capture and the device).  MP3 for now (minimp3, already compiled in through cart_hw/yx5200.c).  Switch: LANDSTALKER_MUSICMOD=0 = off;
v2: loudness matching (each song decoded once in a thread, RMS cached in <exe dir>/lang/musicmod.loud, gain = 1700 / RMS, x volume %) and the API of the workshop Music page (lk_musmod_set / save: changes apply at once).
v3: OGG Vorbis through Tremor (core/sound/tremor, added to genrecomp's CMakeLists.txt here and to tools/zigbuild.py when that list has it); an OGG's LOOPSTART / LOOPLENGTH tags give the loop.
v4 (review 2026-12-02): a song changed in the workshop while the loudness thread decodes another file no longer gets that file's loudness (the result goes by path; the thread runs again for songs changed meanwhile).
v5 (second review 2026-12-02): $FD / $FE clear the 'piece playing now' (a song chosen in the workshop afterwards does not start in the silence); musicmod.loud at most 256 KB.
v7 (2026-12-02): own music switch (musicmod.dat line OFF from <mods>/switches.json; lk_musmod_enable from the workshop's Mods page: off = the original at once, on = the song of the piece playing now).
v6 (third review 2026-12-02): Windows: one path form ('/'), a volume change in the workshop no longer restarts the song and measures it again; removing a song while the loudness thread runs makes it look once more.
test aids LANDSTALKER_MUSICMOD_LOG=1 (what it does), LANDSTALKER_MUSICMOD_DAT=<file>.  No musicmod.dat = sample identical to before.
Needs patch_sndsep.py, patch_sndclock.py, patch_sndnative.py, patch_wav.py before it.  Idempotent.  usage: patch_musicmod.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_MUSICMOD v7"
HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(root, "ext", "Genesis-Plus-GX", "core")

def rep(s, a, b, what):
    assert s.count(a) == 1, ("anchor not found once: " + what, a[:90])
    return s.replace(a, b)

def patch(path, fn):
    s = open(path).read()
    if VER in s: print(os.path.basename(path), "already patched:", VER); return
    s = fn(s); open(path, "w").write(s); print(os.path.basename(path), "patched:", VER)

def mem68k(s):
    a = "      { extern int lk_snd_zw(unsigned a, unsigned v); if (lk_snd_zw(address & 0x1FFF, data)) return; }   /* LK_SNDCLOCK v4: mailbox FIFO */\n"
    return rep(s, a, "      if ((address & 0x1FFF) == 0x1FFF) { extern void lk_musmod_cmd(unsigned v); lk_musmod_cmd(data); }   /* " + VER + ": the music command (own songs) */\n" + a, "mem68k zram write")

def sound(s):
    s = rep(s, "int lk_snd_gain(int hw) { lk_vol_load(); int v = (lk_snd_sfx_mask() >> hw) & 1 ? lk_vol_sfx : lk_vol_music; return v * 256 / 100; }",
            "extern int lk_musmod_mute(void);   /* " + VER + " */\nint lk_snd_gain(int hw) { lk_vol_load(); int v = (lk_snd_sfx_mask() >> hw) & 1 ? lk_vol_sfx : lk_musmod_mute() ? 0 : lk_vol_music; return v * 256 / 100; }   /* " + VER + ": an own song plays = the original music channels silent */", "lk_snd_gain")
    s = rep(s, "int lk_snd_unity(void) { lk_vol_load(); return lk_vol_music == 100 && lk_vol_sfx == 100; }",
            "int lk_snd_unity(void) { lk_vol_load(); return lk_vol_music == 100 && lk_vol_sfx == 100 && !lk_musmod_mute(); }", "lk_snd_unity")
    return s

def z80(s):
    return rep(s, "    lk_nat_loadctx();   /* LK_SNDNATIVE v1 */\n", "    lk_nat_loadctx();   /* LK_SNDNATIVE v1 */\n    { extern void lk_musmod_reset(void); lk_musmod_reset(); }   /* " + VER + ": quick load = the own song stops */\n", "z80 set_context")

def plat(s):
    code = open(os.path.join(HERE, "musicmod", "musicmod.c"), encoding="utf-8").read()
    code = "\n/* ---- " + VER + " (tools/patch_musicmod.py) ---- */\nextern void lk_snd_get(int *music, int *sfx, int *talk);\n" + code
    a = "void platform_queue_audio(const int16_t *samples, int sample_count) {\n"
    s = rep(s, a, code + a + "    { static int16_t lk_mm_out[4096 * 2]; if (samples && sample_count > 0 && sample_count <= 4096 && lk_musmod_mix(samples, lk_mm_out, sample_count)) samples = lk_mm_out; }   /* " + VER + ": the own song */\n", "queue_audio")
    return s

patch(os.path.join(G, "mem68k.c"), mem68k)
patch(os.path.join(G, "sound", "sound.c"), sound)
patch(os.path.join(G, "z80", "z80.c"), z80)
patch(os.path.join(root, "src", "platform_sdl.c"), plat)

TREMOR = "bitwise block codebook floor0 floor1 framing info mapping0 mdct registry res012 sharedbook synthesis vorbisfile window".split()
cm = os.path.join(root, "CMakeLists.txt"); t = open(cm).read()
if "sound/tremor/vorbisfile.c" not in t:   # OGG Vorbis decoder for the own songs (also read by tools/zigbuild.py)
    a = "    ${GPGX_DIR}/sound/opll.c\n"
    assert t.count(a) == 1, "genrecomp CMakeLists layout changed"
    t = t.replace(a, a + "".join("    ${GPGX_DIR}/sound/tremor/%s.c\n" % f for f in TREMOR), 1)
    open(cm, "w").write(t); print("CMakeLists.txt patched:", VER, "(Tremor)")

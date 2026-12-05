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
v8 (2026-12-03, GitHub #30 Paul's wish): LISTEN TO THE ORIGINAL piece in the workshop (lk_musmod_origpv): the sound chips + the Z80 (RAM, registers, the
recompiled driver's registers and YM timer model) are saved (the quick-save helpers lk_qst_snd / lk_qst_z80 of patch_savestate.py, lk_nat_snap of sndnative.c), the piece
number goes into the driver's mailbox $1FFF, the workshop's sound-only frames (patch_mapmusic.py) play it; stopping puts everything back (the game's music goes on where it
was; timing counters stay the current ones).  Own songs are not muted / mixed meanwhile.  Not with LANDSTALKER_MAPMUSIC=0 (no sound-only frames) or while the 68K holds the Z80.
v9 (2026-12-03, GitHub #30 paul-met): (1) title $10, piano $2C and ending $1B play ONCE in the original (measured: the original pieces end after ~10 s / 85 s / 200 s,
the other scene pieces loop): their songs play once too (unless music.json / the OGG tags give a loop), then the original stays muted until the next music command;
(2) a loaded save state (LK_QSTATE v2, no z80_set_context) restarts the song of the state's room music g_BGM $FF1156 (patch_savestate.py calls lk_musmod_stateload)
instead of the song of the room before going on.  Test aid LANDSTALKER_ORIGPV_TEST=F:N (hex) = at frame F the driver plays the original piece N.
v6 (third review 2026-12-02): Windows: one path form ('/'), a volume change in the workshop no longer restarts the song and measures it again; removing a song while the loudness thread runs makes it look once more.
v10 (2026-12-04, user: Original chosen in the workshop, the old song came back after a restart): every workshop change rewrites <exe dir>/lang/musicmod.dat
at once (lk_mm_writedat; a start without tools/modlayer.py sync, e.g. the test recording script, read the old list).
v11 (2026-12-04): the workshop preview also plays the driver's effects $41..$7A (Sound effects page of LK_MODWS v23).
v12 (2026-12-04, user: make the sound effects replaceable): OWN SOUND EFFECTS from <mods>/sounds/sounds.json (musicmod.dat 'E' lines): an effect $41..$7A with an
own sound is dropped at the mailbox (lk_musmod_cmd returns 1; the game does not wait for effects) and the decoded file (WAV / OGG / MP3, a thread, at most 10 s) is
mixed at once, matched to the original effect's loudest 10 ms; the short pieces that pause the music play ONCE through the song player (the original runs on muted:
the game waits as before), a later music command cuts them, never resumed in the middle.  WAV support for songs too.
v15 (2026-12-05, user: 'prüf die Soundeffekte in der Modwerkstatt nochmal auf Bugs'): an OWN effect is previewed as a preview of its own (a copy, matched to the original like in the game, effects volume): it ends / stops like every preview (before it went through the game's voices and the 'Listening' line stayed); the drop-down hears a file AS the effect (lk_sfxmod_listen_file; before: the song preview at a fixed x0.35); the decoder's read buffer is on the stack (the decoder thread and the preview decode at once).
v14 (2026-12-04, user): an EFFECT preview ends by itself (heard, then ~0.3 s silent): one press of the listen button plays the next one.
v13 (2026-12-04, user): the game's music is silent while the Mod Workshop is open (lk_musmod_wsopen from patch_modws.py; previews play alone; an original MUSIC piece preview unmutes).
test aids LANDSTALKER_MUSICMOD_LOG=1 (what it does), LANDSTALKER_MUSICMOD_DAT=<file>.  No musicmod.dat = sample identical to before.
Needs patch_sndsep.py, patch_sndclock.py, patch_sndnative.py, patch_wav.py before it.  Idempotent.  usage: patch_musicmod.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_MUSICMOD v15"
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
    return rep(s, a, "      if ((address & 0x1FFF) == 0x1FFF) { extern int lk_musmod_cmd(unsigned v); if (lk_musmod_cmd(data)) return; }   /* " + VER + ": the sound command (own songs; an effect with an own sound never reaches the driver) */\n" + a, "mem68k zram write")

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

def bus(s):   # v8: the original-piece preview's save / restore (zram, the chips and the Z80 are visible here; lk_qst_* come from patch_savestate.py, linked)
    return s + r'''
/* ---- %s (tools/patch_musicmod.py): listen to an ORIGINAL piece in the Mod Workshop, then the sound exactly as before ---- */
void lk_snd_mailbox(int num) { extern void lk_nat_ram_w(unsigned a, unsigned v); zram[0x1FFF] = (uint8)num; lk_nat_ram_w(0x1FFF, (unsigned)num); }   /* test aid LANDSTALKER_SNDCMD_TEST: a command as from the 68K (no saved state) */
int lk_snd_origpv(int num) {   /* num 1..$2F (v11: or an effect $41..$7A): save (once) + start that piece; 0 = put everything back.  1 = done */
    extern int lk_qst_snd(uint8_t *b, int load), lk_qst_z80(uint8_t *b, int load), lk_nat_snap(uint8_t *b, int load); extern void lk_nat_ram_w(unsigned a, unsigned v);
    static uint8_t *buf; static int ns, nz, nn;
    if (num <= 0) {
        if (!buf) return 0;
        lk_qst_snd(buf, 1); lk_qst_z80(buf + ns, 1); lk_nat_snap(buf + ns + nz, 1);
        free(buf); buf = NULL; return 1;
    }
    { const char *e = getenv("LANDSTALKER_MAPMUSIC"); if (e && *e == '0') return 0; }   /* no sound-only frames in the workshop: nothing would play */
    if (zstate != 1) return 0;   /* the 68K holds the Z80 (bus request / reset) */
    if (!buf) {
        ns = lk_qst_snd(NULL, 0); nz = lk_qst_z80(NULL, 0); nn = lk_nat_snap(NULL, 0);
        if (ns <= 0 || !(buf = (uint8_t *)malloc((size_t)(ns + nz + nn)))) return 0;
        lk_qst_snd(buf, 0); lk_qst_z80(buf + ns, 0); lk_nat_snap(buf + ns + nz, 0);
    }
    zram[0x1FFF] = (uint8)num; lk_nat_ram_w(0x1FFF, (unsigned)num);   /* the driver takes it at its next VBlank, as from the 68K */
    return 1;
}
''' % VER
patch(os.path.join(root, "src", "bus.c"), bus)

TREMOR = "bitwise block codebook floor0 floor1 framing info mapping0 mdct registry res012 sharedbook synthesis vorbisfile window".split()
cm = os.path.join(root, "CMakeLists.txt"); t = open(cm).read()
if "sound/tremor/vorbisfile.c" not in t:   # OGG Vorbis decoder for the own songs (also read by tools/zigbuild.py)
    a = "    ${GPGX_DIR}/sound/opll.c\n"
    assert t.count(a) == 1, "genrecomp CMakeLists layout changed"
    t = t.replace(a, a + "".join("    ${GPGX_DIR}/sound/tremor/%s.c\n" % f for f in TREMOR), 1)
    open(cm, "w").write(t); print("CMakeLists.txt patched:", VER, "(Tremor)")

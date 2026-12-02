#!/usr/bin/env python3
"""MUSIC WHILE THE MAP IS OPEN (user 2026-12-02: 'könnte man die Musik weiterlaufen, wenn unsere Karte offen ist? Die hört dort auf').
The map (LK_WMAP world map, or the old LK_ROOMMAP area map) opens inside platform_poll_events = in the game's VBlank callback: the whole emulation
waits there, and the audio device was paused + cleared.  Now only the SOUND keeps running: lk_snd_idle_frame() (bus.c) emulates one more frame of
the Z80 sound driver + the FM / PSG chips WITHOUT the 68K, in the game's own frame structure: from the line where the game stands (the VBlank line)
to the frame end (audio rendered, queued, every sound clock rebased by the frame length exactly as at a normal frame end), then from line 0 back to
the same line, the driver's VBlank interrupt on the VBlank line.  So after every idle frame the Z80 / chips stand at the same place in the frame as the
paused 68K: closing the map continues without a jump; the music only went on (the game logic waited, as in a pause).  The 68K clock and the
frame clock (lk_clk) are put back after each idle frame (a Z80 read of the ROM bank must not steal 68K cycles).  The map loop asks for idle frames
while the device holds less than 6 frames (about 100 ms) of audio.  Nothing runs while the map is closed (game byte identical); not in a
fast-forward skip frame, not while the 68K holds the Z80 (bus request / reset: then it stays silent as before).
Switches: LANDSTALKER_MAPMUSIC=0 = the old silent map.  Test aid LANDSTALKER_MAPMUSIC_TEST=F:N = at emulated frame F run N idle frames as if the map
were open that long (also headless; hear / check with LANDSTALKER_WAV).
Needs patch_worldmap.py (and patch_roommap.py, patch_sndclock.py) before it.  Idempotent.  usage: patch_mapmusic.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_MAPMUSIC v1"

def rep(s, a, b, what, n=1):
    assert s.count(a) == n, ("anchor not found %d time(s): %s" % (n, what), a[:90], s.count(a))
    return s.replace(a, b)

p = os.path.join(root, "src/bus.c"); s = open(p).read()
if VER in s: print("bus.c already patched:", VER)
else:
    assert "LK_SNDCLOCK v4" in s and "lk_nat_frame" in s, "bus.c: run patch_sndclock.py / patch_sndnative.py first"
    s += r'''
/* ---- %s (tools/patch_mapmusic.py): one frame of SOUND only while the game waits in its VBlank callback (the map is open) ---- */
int lk_snd_idle_frame(void) {   /* 1 = a frame of audio was queued */
    extern int audio_update(int16 *buffer); extern void platform_queue_audio(const int16_t *samples, int sample_count); extern void lk_nat_frame(unsigned);
    static int16_t buf[4096];
    if (s_snd_skip || zstate != 1 || lk_clk.lpf == 0) return 0;   /* fast-forward skip frame / the 68K holds the Z80: silent as before */
    lk_clk_t keep = lk_clk; unsigned m0 = m68k.cycles, b = lk_clk.base, ln = lk_clk.line, lpf = lk_clk.lpf, vbl = bitmap.viewport.h > 0 ? bitmap.viewport.h : 224;
    int done = 0, out = 0;
    for (int guard = 0; guard < 2 * (int)lpf + 4; guard++) {
        b += MCYCLES_PER_LINE; ln++;
        Z80.irq_state = (uint8)(ln == vbl ? ASSERT_LINE : CLEAR_LINE);
        z80_run(b); Z80.irq_state = CLEAR_LINE; m68k.cycles = m0;
        if (ln >= lpf) {   /* frame end: render + queue the frame's audio, rebase the sound clocks like bus.c's frame end */
            mcycles_vdp = b;
            int n = audio_update(buf); if (n > 0) { platform_queue_audio(buf, n); out = 1; }
            Z80.cycles -= b; lk_nat_frame(b);
            b = 0; ln = 0; done = 1;
        }
        if (done && ln == keep.line) break;   /* back at the line where the game waits */
    }
    lk_clk = keep; m68k.cycles = m0; lk_clk_push();   /* the frame clock and the 68K stand where they were */
    return out;
}
''' % VER
    open(p, "w").write(s); print("bus.c patched:", VER)

p = os.path.join(root, "src/platform_sdl.c"); s = open(p).read()
if VER in s: print("platform_sdl.c already patched:", VER)
else:
    assert "LK_WMAP v6" in s, "platform_sdl.c: run patch_worldmap.py first"
    helper = r'''/* %s (tools/patch_mapmusic.py): the music goes on while the map is open */
static int lk_mapmus_on(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_MAPMUSIC"); v = !(e && *e == '0'); } return v; }   /* LANDSTALKER_MAPMUSIC=0: the old silent map */
static void lk_mapmus_pump(void) {   /* keep about 6 frames of audio queued with sound-only frames (bus.c lk_snd_idle_frame) */
    extern int lk_snd_idle_frame(void); int k;
    if (!lk_mapmus_on() || s_audio_dev <= 0) return;
    for (k = 0; k < 8 && SDL_GetQueuedAudioSize(s_audio_dev) < 6u * 736u * 4u; k++) if (!lk_snd_idle_frame()) break;
}
''' % VER
    s = rep(s, "static int lk_wmx_modal(void) {", helper + "static int lk_wmx_modal(void) {", "lk_wmx_modal")
    # both map loops: no pause / clear of the device while the music goes on, and the pump in every pass
    s = rep(s, '''    printf("worldmap: open (room %d, size %d)\\n", lk_wmx_cur, lk_wmx_size);
    if (s_audio_dev > 0) { SDL_PauseAudioDevice(s_audio_dev, 1); SDL_ClearQueuedAudio(s_audio_dev); }''',
            '''    printf("worldmap: open (room %d, size %d)\\n", lk_wmx_cur, lk_wmx_size);
    if (s_audio_dev > 0 && !lk_mapmus_on()) { SDL_PauseAudioDevice(s_audio_dev, 1); SDL_ClearQueuedAudio(s_audio_dev); }   /* ''' + VER + ''' */''', "worldmap pause")
    a = '''        if (redraw) { lk_rm_dirty = 1; lk_disp_present(lk_rm_lastfb); } else SDL_Delay(10);'''
    s = rep(s, a, "        lk_mapmus_pump();   /* " + VER + " */\n" + a, "worldmap loop end")
    i = s.index("static int lk_map_modal(void) {"); j = s.index("\n}\n", i)
    body = s[i:j]
    body = rep(body, "    if (s_audio_dev > 0) { SDL_PauseAudioDevice(s_audio_dev, 1); SDL_ClearQueuedAudio(s_audio_dev); }",
               "    if (s_audio_dev > 0 && !lk_mapmus_on()) { SDL_PauseAudioDevice(s_audio_dev, 1); SDL_ClearQueuedAudio(s_audio_dev); }   /* " + VER + " */", "roommap pause")
    a = "        if (redraw) { lk_rm_dirty = 1; lk_disp_present(lk_rm_lastfb); } else SDL_Delay(15);"
    body = rep(body, a, "        lk_mapmus_pump();   /* " + VER + " */\n" + a, "roommap loop end")
    s = s[:i] + body + s[j:]
    # test aid: LANDSTALKER_MAPMUSIC_TEST=F:N (before the headless return of platform_poll_events)
    a = "    SDL_Event ev;\n    if (s_headless) return true;\n    { /* LK_FOCUSPAUSE v1"
    s = rep(s, a, '''    { static long f = -2, n; if (f == -2) { const char *e = getenv("LANDSTALKER_MAPMUSIC_TEST"); f = -1; if (e && *e) sscanf(e, "%ld:%ld", &f, &n); }   /* ''' + VER + ''' test aid: at emulated frame F, N sound-only frames as if the map were open */
      if (f >= 0 && s_frame_no == f) { extern int lk_snd_idle_frame(void); long k, q = 0; for (k = 0; k < n; k++) q += lk_snd_idle_frame(); printf("mapmusic: frame %ld: %ld sound-only frames, %ld with audio\\n", f, n, q); f = -1; } }
''' + a, "poll_events headless")
    open(p, "w").write(s); print("platform_sdl.c patched:", VER)

/* ---- own songs instead of the game's music (tools/musicmod/musicmod.c, put into platform_sdl.c by tools/patch_musicmod.py; docs/MUSIC_MOD_IDEAS.md) ----
   The game's music numbers (1..$2F) reach the Z80 mailbox $1FFF (hook in mem68k.c -> lk_musmod_cmd).  A number with an own song (<exe dir>/lang/musicmod.dat,
   written at every start by tools/musicmod.py from <mods>/music/music.json) starts that song and mutes the ORIGINAL music channels (sound.c lk_snd_gain ->
   lk_musmod_mute); the driver keeps running, so the game's timing and its effects stay as they are.  A piece without a song (a fanfare, a chest) pauses the song,
   the original plays, and the same number coming back (RestoreBGM) resumes it.  $FD = fade out, $FE = stop.  Mixed into every audio block in
   platform_queue_audio (44100 Hz stereo, the Music volume of the options).  No musicmod.dat = nothing changes (sample identical). */
#include "minimp3_ex.h"   /* the decoder is already compiled into the game (Genesis Plus GX cart_hw/yx5200.c, minimp3, CC0) */
typedef struct { int num, vol; double ls, le; char path[1024]; } lk_mm_piece_t;
static lk_mm_piece_t lk_mm_p[48]; static int lk_mm_n = -1;
static mp3dec_ex_t lk_mm_dec; static int lk_mm_open, lk_mm_cur = -1, lk_mm_paused, lk_mm_ch, lk_mm_hz;
static mp3d_sample_t lk_mm_buf[4096 * 2]; static int lk_mm_bn, lk_mm_bi;   /* decoded source samples (interleaved) and the read position */
static uint64_t lk_mm_frame, lk_mm_lsf, lk_mm_lef;   /* source frame position, loop start / end in source frames (0 = end of file) */
static double lk_mm_acc; static float lk_mm_prev[2], lk_mm_nowf[2];   /* linear resampling to 44100 Hz */
static int lk_mm_fade, lk_mm_fadelen;   /* $FD: frames of fade-out left */
static int lk_mm_dbg = -1;
static void lk_mm_load(void) {
    char p[1000]; FILE *f = NULL;
    if (lk_mm_n >= 0) return;
    lk_mm_n = 0; lk_mm_dbg = getenv("LANDSTALKER_MUSICMOD_LOG") != NULL;   /* test aid: print what the own music does */
    { const char *e = getenv("LANDSTALKER_MUSICMOD"); if (e && *e == '0') return; }   /* LANDSTALKER_MUSICMOD=0: own songs off (the original music) */
    { char *b = SDL_GetBasePath(); snprintf(p, sizeof p, "%slang/musicmod.dat", b ? b : "./"); if (b) SDL_free(b); }
    { const char *e = getenv("LANDSTALKER_MUSICMOD_DAT"); if (e && *e) snprintf(p, sizeof p, "%s", e); }   /* test aid: another musicmod.dat */
    if (!(f = fopen(p, "r"))) return;
    char line[1300];
    while (lk_mm_n < 48 && fgets(line, sizeof line, f)) {
        lk_mm_piece_t *q = &lk_mm_p[lk_mm_n]; char *t[6]; int nf = 0; t[nf++] = line;
        for (char *c = line; *c && nf < 6; c++) if (*c == '\t') { *c = 0; t[nf++] = c + 1; }
        if (nf < 6 || strcmp(t[0], "M")) continue;
        { char *nl = strchr(t[5], '\n'); if (nl) *nl = 0; }
        q->num = atoi(t[1]); q->vol = atoi(t[3]); q->ls = atof(t[4]); q->le = atof(t[5]); snprintf(q->path, sizeof q->path, "%s", t[2]);
        if (q->num >= 1 && q->num <= 0x2F) lk_mm_n++;
    }
    fclose(f);
    printf("musicmod: %d own songs (%s)\n", lk_mm_n, p);
}
static void lk_mm_close(void) { if (lk_mm_open) mp3dec_ex_close(&lk_mm_dec); lk_mm_open = 0; lk_mm_cur = -1; lk_mm_paused = 0; lk_mm_fade = 0; }
static int lk_mm_start(int i) {
    lk_mm_close();
    memset(&lk_mm_dec, 0, sizeof lk_mm_dec);
    if (mp3dec_ex_open(&lk_mm_dec, lk_mm_p[i].path, MP3D_SEEK_TO_SAMPLE) || lk_mm_dec.info.channels < 1 || lk_mm_dec.info.channels > 2 || lk_mm_dec.info.hz < 8000 || lk_mm_dec.info.hz > 96000) {
        printf("musicmod: %s cannot be played, the original music stays\n", lk_mm_p[i].path); mp3dec_ex_close(&lk_mm_dec); return 0; }
    lk_mm_open = 1; lk_mm_cur = i; lk_mm_ch = lk_mm_dec.info.channels; lk_mm_hz = lk_mm_dec.info.hz;
    lk_mm_bn = lk_mm_bi = 0; lk_mm_frame = 0; lk_mm_acc = 1.0; lk_mm_prev[0] = lk_mm_prev[1] = lk_mm_nowf[0] = lk_mm_nowf[1] = 0;
    lk_mm_lsf = (uint64_t)(lk_mm_p[i].ls * lk_mm_hz); lk_mm_lef = (uint64_t)(lk_mm_p[i].le * lk_mm_hz);
    if (lk_mm_dbg) printf("musicmod: piece $%02X -> %s (%d Hz, %d ch, loop %.2f..%.2f s)\n", lk_mm_p[i].num, lk_mm_p[i].path, lk_mm_hz, lk_mm_ch, lk_mm_p[i].ls, lk_mm_p[i].le);
    return 1;
}
int lk_musmod_mute(void) { return lk_mm_open && !lk_mm_paused; }   /* sound.c: the original music channels are silent while an own song plays */
void lk_musmod_cmd(unsigned v) {   /* every sound command the 68K writes to the Z80 mailbox $1FFF */
    lk_mm_load();
    if (lk_mm_n <= 0) return;
    v &= 0xFF;
    if (v >= 1 && v <= 0x2F) {
        int i = -1; for (int k = 0; k < lk_mm_n; k++) if (lk_mm_p[k].num == (int)v) i = k;
        if (i >= 0) { if (lk_mm_cur == i && lk_mm_open) { if (lk_mm_paused && lk_mm_dbg) printf("musicmod: $%02X resumes\n", v); lk_mm_paused = 0; lk_mm_fade = 0; } else lk_mm_start(i); }
        else if (lk_mm_open && lk_mm_fade > 0) { lk_mm_close(); if (lk_mm_dbg) printf("musicmod: $%02X while fading out: the song ends\n", v); }   /* the game faded it out: it is over, as the original */
        else if (lk_mm_open && !lk_mm_paused) { lk_mm_paused = 1; if (lk_mm_dbg) printf("musicmod: $%02X (no own song) pauses the song\n", v); }   /* a fanfare / another room: the original plays */
    }
    else if (v == 0xFD && lk_mm_open) { if (lk_mm_paused) lk_mm_close(); else { lk_mm_fadelen = lk_mm_fade = 44100 * 2; if (lk_mm_dbg) printf("musicmod: fade out\n"); } }   /* SND_FadeOut */
    else if (v == 0xFE && lk_mm_open) { lk_mm_close(); if (lk_mm_dbg) printf("musicmod: stop\n"); }   /* SND_Stop */
}
void lk_musmod_reset(void) { lk_mm_close(); }   /* a quick load: the song is not in the save state (the next music command starts it again) */
static int lk_mm_next(float *l, float *r) {   /* the next source frame (loops at the loop end / the end of the file) */
    for (int tries = 0; lk_mm_bi >= lk_mm_bn; tries++) {
        if (tries > 2) return 0;
        size_t want = sizeof lk_mm_buf / sizeof *lk_mm_buf; want -= want % (size_t)lk_mm_ch;
        if (lk_mm_lef && lk_mm_frame >= lk_mm_lef) want = 0;
        else if (lk_mm_lef && lk_mm_frame + want / (size_t)lk_mm_ch > lk_mm_lef) want = (size_t)(lk_mm_lef - lk_mm_frame) * (size_t)lk_mm_ch;
        size_t got = want ? mp3dec_ex_read(&lk_mm_dec, lk_mm_buf, want) : 0;
        if (!got) {   /* loop */
            if (mp3dec_ex_seek(&lk_mm_dec, lk_mm_lsf * (uint64_t)lk_mm_ch)) return 0;
            lk_mm_frame = lk_mm_lsf; continue; }
        lk_mm_bn = (int)got; lk_mm_bi = 0;
    }
    *l = lk_mm_buf[lk_mm_bi]; *r = lk_mm_ch == 2 ? lk_mm_buf[lk_mm_bi + 1] : *l; lk_mm_bi += lk_mm_ch; lk_mm_frame++;
    return 1;
}
static int lk_musmod_mix(const int16_t *in, int16_t *out, int n) {   /* 1 = out holds in + the own song */
    if (!lk_mm_open || lk_mm_paused || n <= 0) return 0;
    int music, sfx, talk; lk_snd_get(&music, &sfx, &talk);
    const float g = (float)lk_mm_p[lk_mm_cur].vol / 100.0f * (float)music / 100.0f, step = (float)lk_mm_hz / 44100.0f;
    for (int i = 0; i < n; i++) {
        while (lk_mm_acc >= 1.0) { lk_mm_prev[0] = lk_mm_nowf[0]; lk_mm_prev[1] = lk_mm_nowf[1]; if (!lk_mm_next(&lk_mm_nowf[0], &lk_mm_nowf[1])) { lk_mm_close(); memcpy(out, in, (size_t)n * 4); return 1; } lk_mm_acc -= 1.0; }
        float f = (float)lk_mm_acc, fg = g;
        if (lk_mm_fade > 0) { fg *= (float)lk_mm_fade / (float)lk_mm_fadelen; if (--lk_mm_fade == 0) { for (int k = i; k < n; k++) { out[2 * k] = in[2 * k]; out[2 * k + 1] = in[2 * k + 1]; } lk_mm_close(); return 1; } }
        for (int c = 0; c < 2; c++) { float s = (lk_mm_prev[c] + (lk_mm_nowf[c] - lk_mm_prev[c]) * f) * fg + (float)in[2 * i + c]; out[2 * i + c] = (int16_t)(s > 32767.f ? 32767 : s < -32768.f ? -32768 : s); }
        lk_mm_acc += step;
    }
    return 1;
}

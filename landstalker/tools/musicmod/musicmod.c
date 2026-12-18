/* ---- own songs instead of the game's music (tools/musicmod/musicmod.c, put into platform_sdl.c by tools/patch_musicmod.py; docs/MUSIC_MOD_IDEAS.md) ----
   The game's music numbers (1..$2F) reach the Z80 mailbox $1FFF (hook in mem68k.c -> lk_musmod_cmd).  A number with an own song (<exe dir>/lang/musicmod.dat,
   written at every start by tools/musicmod.py from <mods>/music/music.json) starts that song and mutes the ORIGINAL music channels (sound.c lk_snd_gain ->
   lk_musmod_mute); the driver keeps running, so the game's timing and its effects stay as they are.  A piece without a song (a fanfare, a chest) pauses the song,
   the original plays, and the same number coming back (RestoreBGM) resumes it.  $FD = fade out, $FE = stop.  Mixed into every audio block in
   platform_queue_audio (44100 Hz stereo, the Music volume of the options).  No musicmod.dat = nothing changes (sample identical). */
#include "minimp3_ex.h"   /* MP3: already compiled into the game (Genesis Plus GX cart_hw/yx5200.c, minimp3, CC0) */
#include "tremor/ivorbisfile.h"   /* OGG Vorbis: Tremor (Genesis Plus GX core/sound/tremor, BSD-style licence; compiled in by tools/patch_musicmod.py v3) */
#include <strings.h>
typedef struct { int type, ch, hz; mp3dec_ex_t mp3; OggVorbis_File ogg; long long tag_ls, tag_ll; FILE *wf; long wdata, wleft, wsize; int wbits, wfloat; } lk_mm_src_t;   /* type 1 mp3, 2 ogg, 3 wav (v12: PCM 8/16/24/32 bit or float 32); tag_*: LOOPSTART / LOOPLENGTH (samples, -1 none) */
static unsigned lk_mm_le(const uint8_t *b, int n) { unsigned v = 0; for (int i = n - 1; i >= 0; i--) v = v << 8 | b[i]; return v; }
static int lk_mm_wav_open(lk_mm_src_t *d, const char *path) {   /* RIFF / WAVE: the 'fmt ' and 'data' chunks; 0 = ok */
    FILE *f = fopen(path, "rb"); uint8_t h[12], c[8], fm[40]; int fmt = 0;
    if (!f || fread(h, 1, 12, f) != 12 || memcmp(h, "RIFF", 4) || memcmp(h + 8, "WAVE", 4)) { if (f) fclose(f); return 1; }
    while (fread(c, 1, 8, f) == 8) {
        unsigned n = lk_mm_le(c + 4, 4);
        if (!memcmp(c, "fmt ", 4) && n >= 16) { if (fread(fm, 1, n < 40 ? n : 40, f) < 16) break; if (n > 40) fseek(f, (long)(n - 40), SEEK_CUR); if (n & 1) fseek(f, 1, SEEK_CUR);
            unsigned tag = lk_mm_le(fm, 2); if (tag == 0xFFFE && n >= 26) tag = lk_mm_le(fm + 24, 2);   /* WAVE_FORMAT_EXTENSIBLE: the sub format */
            d->ch = (int)lk_mm_le(fm + 2, 2); d->hz = (int)lk_mm_le(fm + 4, 4); d->wbits = (int)lk_mm_le(fm + 14, 2); d->wfloat = tag == 3;
            fmt = (tag == 1 && (d->wbits == 8 || d->wbits == 16 || d->wbits == 24 || d->wbits == 32)) || (tag == 3 && d->wbits == 32); continue; }
        if (!memcmp(c, "data", 4)) { if (!fmt) break; d->wf = f; d->wdata = ftell(f); d->wsize = d->wleft = (long)n; d->type = 3; return 0; }
        fseek(f, (long)(n + (n & 1)), SEEK_CUR);
    }
    fclose(f); return 1;
}
static size_t lk_mm_wav_read(lk_mm_src_t *d, int16_t *buf, size_t n) {
    const int bps = d->wbits / 8; size_t got = 0; uint8_t b[4];
    while (got < n && d->wleft >= bps) {
        if (fread(b, 1, (size_t)bps, d->wf) != (size_t)bps) { d->wleft = 0; break; } d->wleft -= bps;
        int v; if (d->wfloat) { float x; memcpy(&x, b, 4); x *= 32767.f; v = x > 32767.f ? 32767 : x < -32768.f ? -32768 : (int)x; }
        else if (bps == 1) v = ((int)b[0] - 128) << 8; else v = (int16_t)lk_mm_le(b + bps - 2, 2);   /* (24 / 32 bit: the top 16 bits) */
        buf[got++] = (int16_t)v;
    }
    return got - got % (size_t)(d->ch ? d->ch : 1);
}
static int lk_mm_src_open(lk_mm_src_t *d, const char *path) {   /* 0 = ok */
    size_t L = strlen(path); memset(d, 0, sizeof *d); d->tag_ls = d->tag_ll = -1;
    if (L > 4 && !strcasecmp(path + L - 4, ".ogg")) {
        FILE *f = fopen(path, "rb"); if (!f) return 1;
        if (ov_open(f, &d->ogg, NULL, 0)) { fclose(f); return 1; }   /* (ov_clear closes the file) */
        vorbis_info *vi = ov_info(&d->ogg, -1); if (!vi) { ov_clear(&d->ogg); return 1; }
        d->type = 2; d->ch = vi->channels; d->hz = (int)vi->rate;
        vorbis_comment *vc = ov_comment(&d->ogg, -1);
        for (int i = 0; vc && i < vc->comments; i++) { const char *c = vc->user_comments[i];
            if (!strncasecmp(c, "LOOPSTART=", 10)) d->tag_ls = atoll(c + 10); else if (!strncasecmp(c, "LOOPLENGTH=", 11)) d->tag_ll = atoll(c + 11); }
        return 0;
    }
    if (L > 4 && !strcasecmp(path + L - 4, ".wav")) return lk_mm_wav_open(d, path);
    if (mp3dec_ex_open(&d->mp3, path, MP3D_SEEK_TO_SAMPLE)) { mp3dec_ex_close(&d->mp3); return 1; }
    d->type = 1; d->ch = d->mp3.info.channels; d->hz = d->mp3.info.hz; return 0;
}
static size_t lk_mm_src_read(lk_mm_src_t *d, int16_t *buf, size_t n) {   /* n interleaved samples (a multiple of ch); returns how many were read, 0 = end */
    if (d->type == 1) return mp3dec_ex_read(&d->mp3, buf, n);
    if (d->type == 3) return lk_mm_wav_read(d, buf, n);
    size_t got = 0; int bs;
    while (got < n) { long r = ov_read(&d->ogg, (char *)(buf + got), (int)((n - got) * 2), &bs); if (r <= 0) break; got += (size_t)r / 2; }
    return got - got % (size_t)(d->ch ? d->ch : 1);
}
static int lk_mm_src_seek(lk_mm_src_t *d, uint64_t frame) {
    if (d->type == 3) { const long off = (long)(frame * (uint64_t)d->ch * (uint64_t)(d->wbits / 8)); if (off > d->wsize) return 1; d->wleft = d->wsize - off; return fseek(d->wf, d->wdata + off, SEEK_SET); }
    return d->type == 1 ? mp3dec_ex_seek(&d->mp3, frame * (uint64_t)d->ch) : ov_pcm_seek(&d->ogg, (ogg_int64_t)frame); }
static void lk_mm_src_close(lk_mm_src_t *d) { if (d->type == 1) mp3dec_ex_close(&d->mp3); else if (d->type == 2) ov_clear(&d->ogg); else if (d->type == 3 && d->wf) fclose(d->wf); d->wf = NULL; d->type = 0; }

typedef struct { int num, vol; double ls, le; char path[1024]; } lk_mm_piece_t;
static lk_mm_piece_t lk_mm_p[48]; static int lk_mm_n = -1;
static lk_mm_src_t lk_mm_dec; static int lk_mm_open, lk_mm_cur = -1, lk_mm_paused, lk_mm_ch, lk_mm_hz;
static int16_t lk_mm_buf[4096 * 2]; static int lk_mm_bn, lk_mm_bi;   /* decoded source samples (interleaved) and the read position */
static uint64_t lk_mm_frame, lk_mm_lsf, lk_mm_lef;   /* source frame position, loop start / end in source frames (0 = end of file) */
static double lk_mm_acc; static float lk_mm_prev[2], lk_mm_nowf[2];   /* linear resampling to 44100 Hz */
static int lk_mm_fade, lk_mm_fadelen;   /* $FD: frames of fade-out left */
static int lk_mm_dbg = -1, lk_mm_off, lk_mm_last = -1, lk_mm_useroff;   /* useroff: switched off on the workshop's Mods page (<mods>/switches.json; musicmod.dat line 'OFF'): the songs stay listed, the original plays */   /* off: LANDSTALKER_MUSICMOD=0; last: the last music number the game sent */
static int lk_mm_once, lk_mm_fin;   /* once: this piece plays ONCE in the original (title $10, piano $2C, ending $1B, measured 2026-12-03 by playing the original pieces 90 s / 5 min, GitHub #30): the song too, unless it has an own loop; fin: it has ended, the original stays muted (as the original piece is over) until the next music command */
static int lk_mm_opvwait, lk_mm_opvnum;   /* v13: an effect preview waits for the stop command (lk_musmod_origpv) */
static int lk_mm_opvheard, lk_mm_opvsil, lk_mm_opvblk, lk_mm_opvdone;   /* an EFFECT preview ends by itself: heard, then ~0.3 s silent (user 2026-12-04: a short effect needed a second press to 'stop' it) */
static int lk_mm_opv;   /* the ORIGINAL piece playing as a preview in the workshop (lk_musmod_origpv; bus.c lk_snd_origpv saved the sound state) */
static float lk_mm_rms[48];   /* loudness of each song (0 = not measured yet): the song is matched to the original music (LK_MM_TARGET) */
#define LK_MM_TARGET 1700.0f   /* RMS of the original music at full volume (measured 2026-12-02, Massan / overworld: 1500..1900) */
static void lk_mm_measure_start(void);
static void lk_mm_slashes(char *p) {
#ifdef _WIN32
    for (; *p; p++) if (*p == '\\') *p = '/';
#else
    (void)p;   /* (on Linux a '\\' can be part of a file name) */
#endif
}   /* one path form: musicmod.py writes Windows paths with '\\', the workshop builds '<mods>/music/<file>'; compared as text they differed, so a volume change on
   Windows counted as a new song (the song started again from the beginning and was measured again; review 3, 2026-12-02).  Windows takes '/' too. */

/* ---------- own SOUND EFFECTS (v12, user 2026-12-04 'als nächsten Schritt ersetzbar machen'): <mods>/sounds/sounds.json -> musicmod.dat lines
   'E <number> <path> <volume>' (tools/musicmod.py).  An effect $41..$7A with an own sound: the 68K's command never reaches the driver (lk_musmod_cmd returns 1,
   the mem68k hook drops the mailbox write: the game does not wait for effects, the driver reads 0 = nothing new), the decoded sound is mixed at once (up to 8
   at a time, the same effect again restarts its voice).  Loudness: matched to the ORIGINAL effect = the loudest 10 ms block of the original (measured
   headless, LANDSTALKER_ORIGPV_TEST, docs/MUSIC_MOD_IDEAS.md 'Sound effect lengths') / the same of the file, x volume %, x the Effects volume.  Until a file is
   decoded (a thread) the original plays.  The short pieces that pause the music (lk_sx_jingle) are music numbers: they use the song player above (played ONCE,
   the original runs on muted, so the game waits exactly as long as before) and are only stored in sounds.json. ---------- */
static int lk_sx_jingle(int n) { return n == 5 || n == 6 || n == 7 || n == 8 || n == 0x0B || n == 0x0C || n == 0x0F; }   /* (not the dog whistle $0D: it loops, user 2026-12-04 left it out) */
static const unsigned short lk_sx_ref[58] = { 3543,1217,1900,4129,2412,1893,1890,2419,2370,2315,2643,2290,4316,5313,2375,2666,1945,5496,1656,1544,1450,2363,1988,6342,16506,1938,4092,1374,2095,2095,2363,2393,4102,3458,4703,3494,4695,2900,5428,5045,1887,2095,1794,1790,1338,2795,3553,5857,2973,3297,13624,6697,6476,3693,2201,1966,3100,1844 };   /* $41..$7A: the original's loudest 10 ms (RMS, Effects volume 100) */
typedef struct { int num, vol, frames, state; char path[1024]; int16_t *pcm; float peak; } lk_sx_t;   /* state 0 = to decode, 1 = ready, 2 = cannot be played */
static lk_sx_t lk_sx[64]; static int lk_sx_n; static SDL_mutex *lk_sx_mx; static SDL_atomic_t lk_sx_busy, lk_sx_again;
typedef struct { const int16_t *pcm; int frames, pos, num; float lev; } lk_sx_voice_t;
static lk_sx_voice_t lk_sx_v[8]; static unsigned lk_sx_age[8], lk_sx_clock;
static void lk_sx_lock(void) { if (!lk_sx_mx) lk_sx_mx = SDL_CreateMutex(); if (lk_sx_mx) SDL_LockMutex(lk_sx_mx); }
static void lk_sx_unlock(void) { if (lk_sx_mx) SDL_UnlockMutex(lk_sx_mx); }
static void lk_sx_stop(int num) { for (int k = 0; k < 8; k++) if (num < 0 || lk_sx_v[k].num == num) lk_sx_v[k].pcm = NULL; }   /* -1 = all */
static int lk_sx_decode(const char *path, int16_t **out, int *frames, float *peak) {   /* the whole file as 44100 Hz stereo, at most 10 s; 0 = ok */
    lk_mm_src_t d; if (lk_mm_src_open(&d, path)) return 1;
    if (d.ch < 1 || d.ch > 2 || d.hz < 8000 || d.hz > 96000) { lk_mm_src_close(&d); return 1; }
    const int maxf = 44100 * 10; int16_t *o = (int16_t *)malloc((size_t)maxf * 4); if (!o) { lk_mm_src_close(&d); return 1; }
    int16_t b[4096 * 2]; size_t bn = 0, bi = 0;   /* (v15: on the stack, not static: the decoder thread and the workshop's preview decode at the same time) */ int n = 0; double acc = 1.0; const double step = (double)d.hz / 44100.0; float pv[2] = { 0, 0 }, cv[2] = { 0, 0 }; int end = 0;
    while (n < maxf) {
        while (acc >= 1.0 && !end) { pv[0] = cv[0]; pv[1] = cv[1];
            if (bi >= bn) { bn = lk_mm_src_read(&d, b, 4096 * 2 - (4096 * 2) % (size_t)d.ch); bi = 0; if (!bn) { end = 1; break; } }
            cv[0] = b[bi]; cv[1] = d.ch == 2 ? b[bi + 1] : cv[0]; bi += (size_t)d.ch; acc -= 1.0; }
        if (end) break;
        for (int c = 0; c < 2; c++) { float v = pv[c] + (cv[c] - pv[c]) * (float)acc; o[2 * n + c] = (int16_t)(v > 32767.f ? 32767 : v < -32768.f ? -32768 : v); }
        n++; acc += step;
    }
    lk_mm_src_close(&d);
    float pk = 0; for (int i = 0; i + 441 <= n; i += 441) { double sum = 0; for (int k = i; k < i + 441; k++) { double m = (o[2 * k] + o[2 * k + 1]) * 0.5; sum += m * m; } float r = (float)sqrt(sum / 441.0); if (r > pk) pk = r; }
    if (!n) { free(o); return 1; }
    *out = o; *frames = n; *peak = pk < 1 ? 1 : pk; return 0;
}
static int SDLCALL lk_sx_thread(void *u) {
    (void)u;
  for (;;) {
    SDL_AtomicSet(&lk_sx_again, 0);
    for (int i = 0; ; i++) {
        char path[1024]; int num;
        lk_sx_lock(); if (i >= lk_sx_n) { lk_sx_unlock(); break; } const int todo = lk_sx[i].state == 0; snprintf(path, sizeof path, "%s", lk_sx[i].path); num = lk_sx[i].num; lk_sx_unlock();
        if (!todo) continue;
        int16_t *pcm = NULL; int fr = 0; float pk = 0; const int bad = lk_sx_decode(path, &pcm, &fr, &pk);
        lk_sx_lock();   /* the workshop may have changed the slot meanwhile: only the slot that still has THIS file gets it */
        int used = 0; for (int k = 0; k < lk_sx_n; k++) if (lk_sx[k].num == num && lk_sx[k].state == 0 && !strcmp(lk_sx[k].path, path)) { if (bad) lk_sx[k].state = 2; else { lk_sx[k].pcm = pcm; lk_sx[k].frames = fr; lk_sx[k].peak = pk; lk_sx[k].state = 1; used = 1; } }
        lk_sx_unlock();
        if (!used) free(pcm);
        if (bad) printf("musicmod: effect $%02X: %s cannot be played (WAV / OGG / MP3, 1-2 channels), the original plays\n", num, path);
        else printf("musicmod: effect $%02X: %s, %.2f s, matched x%.2f\n", num, path, fr / 44100.0, num >= 0x41 && num <= 0x7A ? lk_sx_ref[num - 0x41] / pk : 1.0);
    }
    SDL_AtomicSet(&lk_sx_busy, 0);
    if (!SDL_AtomicGet(&lk_sx_again) || !SDL_AtomicCAS(&lk_sx_busy, 0, 1)) break;
  }
    return 0;
}
static void lk_sx_decode_start(void) {
    SDL_AtomicSet(&lk_sx_again, 1);
    if (!SDL_AtomicCAS(&lk_sx_busy, 0, 1)) return;
    SDL_Thread *t = SDL_CreateThread(lk_sx_thread, "musicmod-sfx", NULL); if (t) SDL_DetachThread(t); else SDL_AtomicSet(&lk_sx_busy, 0);
}
static int lk_sx_find(int num) { for (int i = 0; i < lk_sx_n; i++) if (lk_sx[i].num == num) return i; return -1; }
static int lk_sx_play(int num) {   /* 1 = an own sound plays now (the original command is dropped) */
    lk_sx_lock(); const int i = lk_sx_find(num); const int16_t *pcm = i >= 0 && lk_sx[i].state == 1 ? lk_sx[i].pcm : NULL; const int fr = pcm ? lk_sx[i].frames : 0;
    const float pk = pcm ? lk_sx[i].peak : 1, vol = pcm ? (float)lk_sx[i].vol : 100; lk_sx_unlock();
    if (!pcm) return 0;
    float lev = num >= 0x41 && num <= 0x7A ? (float)lk_sx_ref[num - 0x41] / pk : 1.0f; lev = (lev < 0.02f ? 0.02f : lev > 4.0f ? 4.0f : lev) * vol / 100.0f;
    int k = -1; for (int j = 0; j < 8; j++) if (lk_sx_v[j].pcm && lk_sx_v[j].num == num) k = j;   /* the same effect again: it starts over (as the driver's channel does) */
    if (k < 0) for (int j = 0; j < 8; j++) if (!lk_sx_v[j].pcm) { k = j; break; }
    if (k < 0) { k = 0; for (int j = 1; j < 8; j++) if (lk_sx_age[j] < lk_sx_age[k]) k = j; }   /* all busy: the oldest makes room */
    lk_sx_v[k].pcm = pcm; lk_sx_v[k].frames = fr; lk_sx_v[k].pos = 0; lk_sx_v[k].num = num; lk_sx_v[k].lev = lev; lk_sx_age[k] = ++lk_sx_clock;
    if (lk_mm_dbg > 0) printf("musicmod: effect $%02X (own sound)\n", num);
    return 1;
}
static int16_t *lk_sx_pvb; static int lk_sx_pvfr, lk_sx_pvpos; static float lk_sx_pvlev;   /* v15: the workshop's preview of an OWN effect: its own copy, matched like in the game */
static void lk_sx_pvstop(void) { free(lk_sx_pvb); lk_sx_pvb = NULL; lk_sx_pvfr = lk_sx_pvpos = 0; }
static int lk_sx_active(void) { for (int k = 0; k < 8; k++) if (lk_sx_v[k].pcm) return 1; return 0; }
static void lk_sx_mixin(int16_t *out, int n) {
    int music, sfx, talk; lk_snd_get(&music, &sfx, &talk); (void)music; (void)talk;
    for (int k = 0; k < 8; k++) { lk_sx_voice_t *v = &lk_sx_v[k]; if (!v->pcm) continue;
        const float g = v->lev * (float)sfx / 100.0f; int i = 0;
        for (; i < n && v->pos < v->frames; i++, v->pos++) for (int c = 0; c < 2; c++) { float s = (float)out[2 * i + c] + (float)v->pcm[2 * v->pos + c] * g; out[2 * i + c] = (int16_t)(s > 32767.f ? 32767 : s < -32768.f ? -32768 : s); }
        if (v->pos >= v->frames) v->pcm = NULL; }
}
static char lk_mm_datp[1000];   /* <exe dir>/lang/musicmod.dat (empty = a test file of LANDSTALKER_MUSICMOD_DAT: not rewritten) */
static void lk_mm_writedat(void);
static void lk_mm_load(void) {
    char p[1000]; FILE *f = NULL;
    if (lk_mm_n >= 0) return;
    lk_mm_n = 0; lk_mm_dbg = getenv("LANDSTALKER_MUSICMOD_LOG") != NULL;   /* test aid: print what the own music does */
    { const char *e = getenv("LANDSTALKER_MUSICMOD"); if (e && *e == '0') { lk_mm_off = 1; return; } }   /* LANDSTALKER_MUSICMOD=0: own songs off (the original music) */
    { char *b = SDL_GetBasePath(); snprintf(p, sizeof p, "%slang/musicmod.dat", b ? b : "./"); if (b) SDL_free(b); }
    snprintf(lk_mm_datp, sizeof lk_mm_datp, "%s", p);   /* (v10: the workshop rewrites this file at once, see lk_mm_writedat) */
    { const char *e = getenv("LANDSTALKER_MUSICMOD_DAT"); if (e && *e) { snprintf(p, sizeof p, "%s", e); lk_mm_datp[0] = 0; } }   /* test aid: another musicmod.dat (never rewritten) */
    if (!(f = fopen(p, "r"))) return;
    char line[1300];
    while (lk_mm_n < 48 && fgets(line, sizeof line, f)) {
        lk_mm_piece_t *q = &lk_mm_p[lk_mm_n]; char *t[6]; int nf = 0; t[nf++] = line;
        for (char *c = line; *c && nf < 6; c++) if (*c == '\t') { *c = 0; t[nf++] = c + 1; }
        if (!strncmp(line, "OFF", 3) && (line[3] == '\n' || line[3] == '\r' || !line[3])) { lk_mm_useroff = 1; continue; }
        if (nf >= 4 && !strcmp(t[0], "E")) {   /* v12: an own sound effect */
            char *nl = strchr(t[3], '\n'); if (nl) *nl = 0;
            const int num = atoi(t[1]); if (num >= 0x41 && num <= 0x7A && lk_sx_n < 64 && lk_sx_find(num) < 0) { lk_sx_t *x = &lk_sx[lk_sx_n++]; memset(x, 0, sizeof *x); x->num = num; x->vol = atoi(t[3]); snprintf(x->path, sizeof x->path, "%s", t[2]); lk_mm_slashes(x->path); }
            continue; }
        if (nf < 6 || strcmp(t[0], "M")) continue;
        { char *nl = strchr(t[5], '\n'); if (nl) *nl = 0; }
        q->num = atoi(t[1]); q->vol = atoi(t[3]); q->ls = atof(t[4]); q->le = atof(t[5]); snprintf(q->path, sizeof q->path, "%s", t[2]); lk_mm_slashes(q->path);
        if (q->num >= 1 && q->num <= 0x2F) lk_mm_n++;
    }
    fclose(f);
    printf("musicmod: %d own songs, %d own sound effects (%s)\n", lk_mm_n, lk_sx_n, p);
    if (lk_sx_n) lk_sx_decode_start();
    lk_mm_measure_start();
}
static void lk_mm_close(void) { if (lk_mm_open) lk_mm_src_close(&lk_mm_dec); lk_mm_open = 0; lk_mm_cur = -1; lk_mm_paused = 0; lk_mm_fade = 0; lk_mm_fin = 0; }
static int lk_mm_start(int i) {
    lk_mm_close();
    if (lk_mm_src_open(&lk_mm_dec, lk_mm_p[i].path)) { printf("musicmod: %s cannot be played, the original music stays\n", lk_mm_p[i].path); return 0; }
    if (lk_mm_dec.ch < 1 || lk_mm_dec.ch > 2 || lk_mm_dec.hz < 8000 || lk_mm_dec.hz > 96000) { printf("musicmod: %s: %d channels %d Hz not supported\n", lk_mm_p[i].path, lk_mm_dec.ch, lk_mm_dec.hz); lk_mm_src_close(&lk_mm_dec); return 0; }
    lk_mm_open = 1; lk_mm_cur = i; lk_mm_ch = lk_mm_dec.ch; lk_mm_hz = lk_mm_dec.hz;
    lk_mm_bn = lk_mm_bi = 0; lk_mm_frame = 0; lk_mm_acc = 1.0; lk_mm_prev[0] = lk_mm_prev[1] = lk_mm_nowf[0] = lk_mm_nowf[1] = 0;
    lk_mm_lsf = (uint64_t)(lk_mm_p[i].ls * lk_mm_hz); lk_mm_lef = (uint64_t)(lk_mm_p[i].le * lk_mm_hz);
    if (lk_mm_p[i].ls <= 0 && lk_mm_p[i].le <= 0 && lk_mm_dec.tag_ls >= 0) { lk_mm_lsf = (uint64_t)lk_mm_dec.tag_ls; if (lk_mm_dec.tag_ll > 0) lk_mm_lef = (uint64_t)(lk_mm_dec.tag_ls + lk_mm_dec.tag_ll); }   /* the file's own loop (OGG LOOPSTART / LOOPLENGTH) when music.json sets none */
    { const int n = lk_mm_p[i].num; lk_mm_fin = 0; lk_mm_once = (n == 0x10 || n == 0x2C || n == 0x1B || lk_sx_jingle(n)) && lk_mm_p[i].ls <= 0 && lk_mm_p[i].le <= 0 && lk_mm_dec.tag_ls < 0; }
    if (lk_mm_dbg) printf("musicmod: piece $%02X -> %s (%d Hz, %d ch, loop frames %llu..%llu%s)\n", lk_mm_p[i].num, lk_mm_p[i].path, lk_mm_hz, lk_mm_ch, (unsigned long long)lk_mm_lsf, (unsigned long long)lk_mm_lef, lk_mm_once ? ", plays once" : "");
    return 1;
}
static int lk_mm_wsopen;   /* v13: the Mod Workshop is open: the game's music (original channels and the own song) is silent, previews alone (user 2026-12-04: the music got in the way of listening, above all to effects) */
void lk_musmod_wsopen(int on) { lk_mm_wsopen = on; }
int lk_musmod_mute(void) { return (lk_mm_wsopen && !lk_mm_opv) || (lk_mm_open && !lk_mm_paused && !lk_mm_opv); }   /* sound.c: the original music channels are silent while an own song plays, and in the workshop unless an original MUSIC piece is previewed */
int lk_musmod_cmd(unsigned v) {   /* every sound command the 68K writes to the Z80 mailbox $1FFF; 1 = drop it (v12: an own sound effect plays instead) */
    lk_mm_load();
    v &= 0xFF;
    if (lk_mm_dbg > 0) { extern long platform_frame_number(void); printf("musicmod: command $%02X at frame %ld\n", v, platform_frame_number()); }   /* (test aid LANDSTALKER_MUSICMOD_LOG: every sound command with its frame) */
    if (v >= 0x41 && v <= 0x7A) return lk_sx_n > 0 && !lk_mm_off && !lk_mm_useroff && lk_sx_play((int)v);
    if (v >= 1 && v <= 0x2F) lk_mm_last = (int)v;
    if (lk_mm_useroff && (v == 0xFD || v == 0xFE)) lk_mm_last = -1;   /* (switched on again later: no song starts in a silence) */
    if (lk_mm_n <= 0 || lk_mm_useroff) return 0;
    if (v >= 1 && v <= 0x2F) {
        int i = -1; for (int k = 0; k < lk_mm_n; k++) if (lk_mm_p[k].num == (int)v) i = k;
        if (i >= 0) { if (lk_mm_cur == i && lk_mm_open && !lk_mm_fin && !lk_mm_once) {   /* (v12: a piece that plays once starts over, never in the middle) */ if (lk_mm_paused && lk_mm_dbg) printf("musicmod: $%02X resumes\n", v); lk_mm_paused = 0; lk_mm_fade = 0; } else lk_mm_start(i); }
        else if (lk_mm_open && lk_mm_fade > 0) { lk_mm_close(); if (lk_mm_dbg) printf("musicmod: $%02X while fading out: the song ends\n", v); }   /* the game faded it out: it is over, as the original */
        else if (lk_mm_open && lk_mm_once) { lk_mm_close(); if (lk_mm_dbg) printf("musicmod: $%02X (no own song) ends the once-piece\n", v); }   /* v12: an own chest sound longer than the original is cut when the room music comes back */
        else if (lk_mm_open && !lk_mm_paused) { lk_mm_paused = 1; if (lk_mm_dbg) printf("musicmod: $%02X (no own song) pauses the song\n", v); }   /* a fanfare / another room: the original plays */
    }
    else if (v == 0xFD) { lk_mm_last = -1; if (lk_mm_open) { if (lk_mm_paused) lk_mm_close(); else { lk_mm_fadelen = lk_mm_fade = 44100 * 2; if (lk_mm_dbg) printf("musicmod: fade out\n"); } } }   /* SND_FadeOut */
    else if (v == 0xFE) { lk_mm_last = -1; if (lk_mm_open) { lk_mm_close(); if (lk_mm_dbg) printf("musicmod: stop\n"); } }   /* SND_Stop */
    /* (fade / stop: no piece plays afterwards, so a song chosen in the workshop for the last piece must not start in the silence; review 2026-12-02) */
    return 0;
}
void lk_musmod_reset(void) { lk_mm_close(); lk_sx_stop(-1); }
void lk_musmod_stateload(int bgm) {   /* a save state was loaded (patch_savestate.py, LK_QSTATE v2 does not go through z80_set_context): the song of the STATE's room music
   g_BGM $FF1156 plays (from its start), or the original if that piece has none; GitHub #30 (paul-met): the song of the room before the load went on */
    lk_mm_load(); lk_mm_close(); lk_sx_stop(-1);
    lk_mm_last = (bgm >= 1 && bgm <= 0x2F) ? bgm : -1;
    if (lk_mm_off || lk_mm_useroff || lk_mm_last < 0) return;
    for (int i = 0; i < lk_mm_n; i++) if (lk_mm_p[i].num == bgm) { lk_mm_start(i); break; }
    if (lk_mm_dbg) printf("musicmod: state load, room music $%02X\n", bgm);
}   /* a quick load: the song is not in the save state (the next music command starts it again) */
static int lk_mm_next(float *l, float *r) {   /* the next source frame (loops at the loop end / the end of the file) */
    for (int tries = 0; lk_mm_bi >= lk_mm_bn; tries++) {
        if (tries > 2) return 0;
        size_t want = sizeof lk_mm_buf / sizeof *lk_mm_buf; want -= want % (size_t)lk_mm_ch;
        if (lk_mm_lef && lk_mm_frame >= lk_mm_lef) want = 0;
        else if (lk_mm_lef && lk_mm_frame + want / (size_t)lk_mm_ch > lk_mm_lef) want = (size_t)(lk_mm_lef - lk_mm_frame) * (size_t)lk_mm_ch;
        size_t got = want ? lk_mm_src_read(&lk_mm_dec, lk_mm_buf, want) : 0;
        if (!got) {   /* loop */
            if (lk_mm_once) return 0;   /* a piece that plays once: the end */
            if (lk_mm_src_seek(&lk_mm_dec, lk_mm_lsf)) return 0;
            lk_mm_frame = lk_mm_lsf; continue; }
        lk_mm_bn = (int)got; lk_mm_bi = 0;
    }
    *l = lk_mm_buf[lk_mm_bi]; *r = lk_mm_ch == 2 ? lk_mm_buf[lk_mm_bi + 1] : *l; lk_mm_bi += lk_mm_ch; lk_mm_frame++;
    return 1;
}
/* ---------- listening preview (the workshop's Music page): one song alone, the game's sound silent meanwhile (MOD_WORKSHOP_PLAN 3) ---------- */
static int lk_mm_pvonce; static lk_mm_src_t lk_mm_pv; static int lk_mm_pvon, lk_mm_pvch, lk_mm_pvhz, lk_mm_pvn, lk_mm_pvi; static float lk_mm_pvg, lk_mm_pvp[2], lk_mm_pvc[2]; static double lk_mm_pvacc; static int16_t lk_mm_pvbuf[4096 * 2];
void lk_musmod_preview(const char *path0, int vol) {   /* path NULL = stop (also an original-piece preview) */
    lk_mm_pvonce = 0; lk_sx_pvstop();
    if (lk_mm_pvon) { lk_mm_src_close(&lk_mm_pv); lk_mm_pvon = 0; }
    lk_mm_opvheard = lk_mm_opvsil = lk_mm_opvblk = lk_mm_opvdone = 0;
    if (lk_mm_opv) { extern int lk_snd_origpv(int num); lk_snd_origpv(0); lk_mm_opv = 0; lk_mm_opvwait = 0; printf("musicmod: original preview ends, the sound as before\n"); }
    if (!path0) return;
    char path[1024]; snprintf(path, sizeof path, "%s", path0); lk_mm_slashes(path);
    if (lk_mm_src_open(&lk_mm_pv, path) || lk_mm_pv.ch < 1 || lk_mm_pv.ch > 2 || lk_mm_pv.hz < 8000 || lk_mm_pv.hz > 96000) { lk_mm_src_close(&lk_mm_pv); printf("musicmod: preview: %s cannot be played\n", path); return; }
    float rms = 0; for (int i = 0; i < lk_mm_n; i++) if (!strcmp(lk_mm_p[i].path, path) && lk_mm_rms[i] > 0) rms = lk_mm_rms[i];
    float lev = rms > 1.0f ? LK_MM_TARGET / rms : 0.35f; if (lev < 0.05f) lev = 0.05f; if (lev > 4.0f) lev = 4.0f;
    lk_mm_pvg = lev * (float)vol / 100.0f; lk_mm_pvch = lk_mm_pv.ch; lk_mm_pvhz = lk_mm_pv.hz; lk_mm_pvn = lk_mm_pvi = 0; lk_mm_pvacc = 1.0; lk_mm_pvp[0] = lk_mm_pvp[1] = lk_mm_pvc[0] = lk_mm_pvc[1] = 0; lk_mm_pvon = 1;
    printf("musicmod: preview %s (x%.2f)\n", path, lk_mm_pvg);
}
int lk_musmod_previewing(void) {   /* (called by the workshop every frame: an effect preview that is over is ended here, in the workshop's thread, like a press would) */
    if (lk_mm_opv && lk_mm_opvdone) { printf("musicmod: effect preview $%02X is over\n", lk_mm_opv); lk_musmod_preview(NULL, 0); }
    if (lk_sx_pvb && lk_sx_pvpos >= lk_sx_pvfr) { printf("musicmod: own effect preview is over\n"); lk_sx_pvstop(); }   /* v15 */
    return lk_mm_pvon || lk_mm_opv || lk_sx_pvb;
}
int lk_musmod_origpv(int num) {   /* the workshop: listen to the game's own piece num (1..$2F, v11: effects $41..$7A of the Sound effects page); stop with lk_musmod_preview(NULL, 0).  1 = it plays */
    extern int lk_snd_origpv(int num);
    if (lk_mm_pvon) { lk_mm_src_close(&lk_mm_pv); lk_mm_pvon = 0; }
    if (num < 1 || (num > 0x2F && (num < 0x41 || num > 0x7A))) { printf("musicmod: original preview $%02X not possible\n", num); return 0; }
    if (num >= 0x41) {   /* an effect: the driver's music is stopped first ($FE; the sound state is saved and put back afterwards), the effect follows 3 audio blocks later,
                            so it is heard alone (muting the music channels by lk_snd_sfx_mask missed some effects, e.g. the landing $5E, 2026-12-04) */
        if (!lk_snd_origpv(0xFE)) { printf("musicmod: original preview $%02X not possible\n", num); return 0; }
        lk_mm_opvwait = 3; lk_mm_opvnum = num;
    } else if (!lk_snd_origpv(num)) { printf("musicmod: original preview $%02X not possible\n", num); return 0; }
    lk_mm_opvheard = lk_mm_opvsil = lk_mm_opvblk = lk_mm_opvdone = 0;
    lk_mm_opv = num; printf("musicmod: original preview $%02X\n", num); return 1;
}
static int lk_mm_pvnext(float *l, float *r) {
    for (int t = 0; lk_mm_pvi >= lk_mm_pvn; t++) { if (t > 2) return 0; size_t want = 4096 * 2 - (4096 * 2) % (size_t)lk_mm_pvch; size_t got = lk_mm_src_read(&lk_mm_pv, lk_mm_pvbuf, want);
        if (!got) { if (lk_mm_pvonce || lk_mm_src_seek(&lk_mm_pv, 0)) return 0; continue; } lk_mm_pvn = (int)got; lk_mm_pvi = 0; }   /* the whole file repeats (v12: a sound effect's short piece plays once) */
    *l = lk_mm_pvbuf[lk_mm_pvi]; *r = lk_mm_pvch == 2 ? lk_mm_pvbuf[lk_mm_pvi + 1] : *l; lk_mm_pvi += lk_mm_pvch; return 1;
}
static int lk_mm_mix_music(const int16_t *in, int16_t *out, int n) {   /* 1 = out holds in + the own song */
    { static long f = -2; static int num; if (f == -2) { const char *e = getenv("LANDSTALKER_ORIGPV_TEST"); f = -1; if (e && *e) sscanf(e, "%ld:%x", &f, &num); }   /* test aid: at emulated frame F write piece N (hex) to the driver (does the original piece end or loop?) */
      if (f >= 0) { extern long platform_frame_number(void); if (platform_frame_number() >= f) { extern int lk_snd_origpv(int); printf("musicmod: test: piece $%02X started at frame %ld\n", num, platform_frame_number()); lk_snd_origpv(num); f = -1; } } }
    { static int init; static long tf[16]; static int tn[16], nt, ti; if (!init) { init = 1; const char *e = getenv("LANDSTALKER_SNDCMD_TEST");   /* test aid: 'F:N,F:N,..' (N hex) = at emulated frame F the sound command N goes the 68K's way (lk_musmod_cmd, then the mailbox unless dropped) */
        while (e && *e && nt < 16) { long f; unsigned v; int c = 0; if (sscanf(e, "%ld:%x%n", &f, &v, &c) != 2) break; tf[nt] = f; tn[nt++] = (int)v; e += c; if (*e == ',') e++; } }
      extern long platform_frame_number(void); extern void lk_snd_mailbox(int num);
      while (ti < nt && platform_frame_number() >= tf[ti]) { const int v = tn[ti++]; const int drop = lk_musmod_cmd((unsigned)v); printf("musicmod: test: command $%02X at frame %ld%s\n", v, platform_frame_number(), drop ? " (own effect, dropped)" : ""); if (!drop) lk_snd_mailbox(v); } }
    { static long f = -2; static int num, on; if (f == -2) { const char *e = getenv("LANDSTALKER_EFFPV_TEST"); f = -1; if (e && *e) sscanf(e, "%ld:%x", &f, &num); }   /* test aid: at emulated frame F the workshop's effect preview of N (hex), as the X press does; then the frame where it ends by itself */
      extern long platform_frame_number(void);
      if (f >= 0 && platform_frame_number() >= f) { printf("musicmod: test: effect preview $%02X at frame %ld\n", num, platform_frame_number()); on = lk_musmod_origpv(num); f = -1; }
      if (on && !lk_musmod_previewing()) { printf("musicmod: test: effect preview over at frame %ld\n", platform_frame_number()); on = 0; } }
    { static long f = -2; static int num, on; static char fp[600]; if (f == -2) { const char *e = getenv("LANDSTALKER_SFXPV_TEST"); f = -1; if (e && *e) sscanf(e, "%ld:%x:%599s", &f, &num, fp); }   /* test aid: 'F:N:file' = at emulated frame F the workshop's drop-down preview of file as effect N (hex), then the frame where it ends */
      extern long platform_frame_number(void); extern int lk_sfxmod_listen_file(int num, const char *path, int vol);
      if (f >= 0 && platform_frame_number() >= f) { on = lk_sfxmod_listen_file(num, fp, 100); printf("musicmod: test: file preview as $%02X at frame %ld -> %d\n", num, platform_frame_number(), on); f = -1; }
      if (on && !lk_musmod_previewing()) { printf("musicmod: test: file preview over at frame %ld\n", platform_frame_number()); on = 0; } }
    if (lk_mm_opv && lk_mm_opvwait > 0 && --lk_mm_opvwait == 0) { extern void lk_snd_mailbox(int num); lk_snd_mailbox(lk_mm_opvnum); }   /* the effect after the stop */
    if (lk_mm_opv >= 0x41 && !lk_mm_opvwait && !lk_mm_opvdone && n > 0) {   /* an effect: over when it was heard and the chips stay silent ~0.3 s (20 blocks), at the latest after 20 s */
        int pk = 0; for (int i = 0; i < 2 * n; i++) { const int v = in[i] < 0 ? -in[i] : in[i]; if (v > pk) pk = v; }
        if (pk > 64) { lk_mm_opvheard = 1; lk_mm_opvsil = 0; } else lk_mm_opvsil++;
        if ((lk_mm_opvheard && lk_mm_opvsil >= 20) || ++lk_mm_opvblk > 1200) lk_mm_opvdone = 1;
    }
    if (lk_mm_opv) return 0;   /* the original piece alone */
    if (lk_mm_pvon && n > 0) {   /* the preview replaces the whole sound */
        int music, sfx, talk; lk_snd_get(&music, &sfx, &talk); (void)sfx; (void)talk;
        const float g = lk_mm_pvg * (float)(music > 0 ? music : 100) / 100.0f, step = (float)lk_mm_pvhz / 44100.0f; (void)in;
        for (int i = 0; i < n; i++) {
            while (lk_mm_pvacc >= 1.0) { lk_mm_pvp[0] = lk_mm_pvc[0]; lk_mm_pvp[1] = lk_mm_pvc[1]; if (!lk_mm_pvnext(&lk_mm_pvc[0], &lk_mm_pvc[1])) { lk_musmod_preview(NULL, 0); memset(out + 2 * i, 0, (size_t)(n - i) * 4); return 1; } lk_mm_pvacc -= 1.0; }
            for (int c = 0; c < 2; c++) { float v = (lk_mm_pvp[c] + (lk_mm_pvc[c] - lk_mm_pvp[c]) * (float)lk_mm_pvacc) * g; out[2 * i + c] = (int16_t)(v > 32767.f ? 32767 : v < -32768.f ? -32768 : v); }
            lk_mm_pvacc += step;
        }
        return 1;
    }
    if (!lk_mm_open || lk_mm_paused || lk_mm_fin || lk_mm_wsopen || n <= 0) return 0;   /* (wsopen: the own song waits, it goes on after the workshop) (fin: the song of a once-piece is over, the original stays muted) */
    int music, sfx, talk; lk_snd_get(&music, &sfx, &talk);
    const float rms = lk_mm_rms[lk_mm_cur], lev = rms > 1.0f ? LK_MM_TARGET / rms : 0.35f;   /* matched loudness (not measured yet: a safe guess) */
    const float g = (lev < 0.05f ? 0.05f : lev > 4.0f ? 4.0f : lev) * (float)lk_mm_p[lk_mm_cur].vol / 100.0f * (float)music / 100.0f, step = (float)lk_mm_hz / 44100.0f;
    for (int i = 0; i < n; i++) {
        while (lk_mm_acc >= 1.0) { lk_mm_prev[0] = lk_mm_nowf[0]; lk_mm_prev[1] = lk_mm_nowf[1]; if (!lk_mm_next(&lk_mm_nowf[0], &lk_mm_nowf[1])) { if (lk_mm_once) { lk_mm_fin = 1; if (lk_mm_dbg) printf("musicmod: $%02X played once, ends\n", lk_mm_p[lk_mm_cur].num); for (int k = i; k < n; k++) { out[2 * k] = in[2 * k]; out[2 * k + 1] = in[2 * k + 1]; } return 1; } lk_mm_close(); memcpy(out, in, (size_t)n * 4); return 1; } lk_mm_acc -= 1.0; }
        float f = (float)lk_mm_acc, fg = g;
        if (lk_mm_fade > 0) { fg *= (float)lk_mm_fade / (float)lk_mm_fadelen; if (--lk_mm_fade == 0) { for (int k = i; k < n; k++) { out[2 * k] = in[2 * k]; out[2 * k + 1] = in[2 * k + 1]; } lk_mm_close(); return 1; } }
        for (int c = 0; c < 2; c++) { float s = (lk_mm_prev[c] + (lk_mm_nowf[c] - lk_mm_prev[c]) * f) * fg + (float)in[2 * i + c]; out[2 * i + c] = (int16_t)(s > 32767.f ? 32767 : s < -32768.f ? -32768 : s); }
        lk_mm_acc += step;
    }
    return 1;
}

static int lk_musmod_mix(const int16_t *in, int16_t *out, int n) {   /* the own song, then the own sound effects on top (v12) */
    const int r = lk_mm_mix_music(in, out, n);
    if (n > 0 && lk_sx_pvb) {   /* v15: the workshop's own-effect preview (the game is silent meanwhile) */
        int music, sfx, talk; lk_snd_get(&music, &sfx, &talk); (void)music; (void)talk; const float g = lk_sx_pvlev * (float)sfx / 100.0f;
        if (!r) memcpy(out, in, (size_t)n * 4);
        for (int i = 0; i < n && lk_sx_pvpos < lk_sx_pvfr; i++, lk_sx_pvpos++) for (int c = 0; c < 2; c++) { float v = (float)out[2 * i + c] + (float)lk_sx_pvb[2 * lk_sx_pvpos + c] * g; out[2 * i + c] = (int16_t)(v > 32767.f ? 32767 : v < -32768.f ? -32768 : v); }
        return 1; }
    if (n <= 0 || lk_mm_opv || lk_mm_pvon || !lk_sx_active()) return r;   /* (a preview replaces the game's sound) */
    if (!r) memcpy(out, in, (size_t)n * 4);
    lk_sx_mixin(out, n); return 1;
}

/* ---------- loudness: every song is decoded once in a thread, its RMS kept in <exe dir>/lang/musicmod.loud (path, size, date) ---------- */
#include <sys/stat.h>
static SDL_atomic_t lk_mm_measuring, lk_mm_again;   /* again: a song changed while the thread ran (it measures once more) */
static void lk_mm_loudpath(char *b, size_t n) { char *bp = SDL_GetBasePath(); snprintf(b, n, "%slang/musicmod.loud", bp ? bp : "./"); if (bp) SDL_free(bp); }
static int SDLCALL lk_mm_measure_thread(void *u) {
    (void)u; char cp[1100]; lk_mm_loudpath(cp, sizeof cp);
  for (;;) {   /* the workshop may change a piece's song while a file is decoded: the result goes only to the pieces that still have THAT file (fix 2026-12-02) */
    SDL_AtomicSet(&lk_mm_again, 0);
    for (int i = 0; i < lk_mm_n; i++) {
        if (lk_mm_rms[i] > 0) continue;
        char mp[1024]; snprintf(mp, sizeof mp, "%s", lk_mm_p[i].path);
        struct stat st; if (stat(mp, &st)) continue;
        float found = 0; { FILE *c = fopen(cp, "r"); char line[1300]; while (c && fgets(line, sizeof line, c)) { char path[1100]; long long sz, mt; float r;
            if (sscanf(line, "%lld\t%lld\t%f\t%1099[^\n]", &sz, &mt, &r, path) == 4 && sz == (long long)st.st_size && mt == (long long)st.st_mtime && !strcmp(path, mp)) found = r; } if (c) fclose(c); }
        if (found <= 0) {
            static lk_mm_src_t d; static int16_t b[8192]; double sum = 0; uint64_t cnt = 0; size_t got;
            if (lk_mm_src_open(&d, mp)) continue;
            const int ch = d.ch < 1 ? 1 : d.ch > 2 ? 2 : d.ch;
            while ((got = lk_mm_src_read(&d, b, 8192 - 8192 % (size_t)ch)) > 0 && cnt < 44100ull * 60 * 20) for (size_t k = 0; k + (size_t)ch <= got; k += (size_t)ch) { double m = ch == 2 ? (b[k] + b[k + 1]) * 0.5 : b[k]; sum += m * m; cnt++; }
            lk_mm_src_close(&d);
            if (!cnt) continue;
            found = (float)sqrt(sum / (double)cnt); if (found < 1) found = 1;
            FILE *c = fopen(cp, "a"); if (c && !fseek(c, 0, SEEK_END) && ftell(c) > (256L << 10)) { fclose(c); c = fopen(cp, "w"); }   /* a cache: at most 256 KB, then it starts again (songs are measured again once) */
            if (c) { fprintf(c, "%lld\t%lld\t%.1f\t%s\n", (long long)st.st_size, (long long)st.st_mtime, found, mp); fclose(c); }
        }
        for (int k = 0; k < lk_mm_n; k++) if (!strcmp(lk_mm_p[k].path, mp)) lk_mm_rms[k] = found;   /* the same file on several pieces */
        printf("musicmod: loudness of %s: RMS %.0f -> x%.2f\n", mp, found, LK_MM_TARGET / found);
    }
    SDL_AtomicSet(&lk_mm_measuring, 0);
    if (!SDL_AtomicGet(&lk_mm_again) || !SDL_AtomicCAS(&lk_mm_measuring, 0, 1)) break;   /* a song changed meanwhile: once more */
  }
    return 0;
}
static void lk_mm_measure_start(void) {
    int need = 0; for (int i = 0; i < lk_mm_n; i++) need |= lk_mm_rms[i] <= 0;
    if (!need) return;
    SDL_AtomicSet(&lk_mm_again, 1);   /* a thread still running measures the new song too */
    if (!SDL_AtomicCAS(&lk_mm_measuring, 0, 1)) return;
    SDL_Thread *t = SDL_CreateThread(lk_mm_measure_thread, "musicmod-loud", NULL); if (t) SDL_DetachThread(t); else SDL_AtomicSet(&lk_mm_measuring, 0);
}

/* ---------- the Mod Workshop's Music page (tools/modws/modws.c) ---------- */
int lk_musmod_count(void) { lk_mm_load(); return lk_mm_off ? -1 : lk_mm_n; }
int lk_musmod_find(int num) { lk_mm_load(); /* (the workshop opened before the first music command showed every piece as Original) */ for (int i = 0; i < lk_mm_n; i++) if (lk_mm_p[i].num == num) return i; return -1; }
const char *lk_musmod_file(int num) { int i = lk_musmod_find(num); if (i < 0) return NULL; const char *b = strrchr(lk_mm_p[i].path, '/'); const char *b2 = strrchr(lk_mm_p[i].path, '\\'); if (b2 > b) b = b2; return b ? b + 1 : lk_mm_p[i].path; }
int lk_musmod_vol(int num) { int i = lk_musmod_find(num); return i < 0 ? 100 : lk_mm_p[i].vol; }
float lk_musmod_level(int num) { int i = lk_musmod_find(num); return i < 0 || lk_mm_rms[i] <= 0 ? 0 : LK_MM_TARGET / lk_mm_rms[i]; }
int lk_musmod_playing(void) { return lk_mm_open && !lk_mm_paused ? lk_mm_p[lk_mm_cur].num : 0; }
int lk_musmod_last(void) { return lk_mm_last; }
int lk_musmod_enabled(void) { lk_mm_load(); return !lk_mm_useroff; }
void lk_musmod_enable(int on) {   /* the Mods page switch: off = the original music at once, on = the song of the piece playing now starts again */
    lk_mm_load(); lk_mm_useroff = !on; lk_mm_writedat();
    if (!on) { lk_mm_close(); lk_sx_stop(-1); return; }
    for (int i = 0; i < lk_mm_n; i++) if (lk_mm_p[i].num == lk_mm_last) { lk_mm_start(i); break; }
}
static void lk_mm_jstr(FILE *f, const char *t) { fputc('"', f); for (; *t; t++) { if (*t == '"' || *t == '\\') fputc('\\', f); fputc(*t, f); } fputc('"', f); }
int lk_musmod_roomsong(const char *path, int num);
int lk_musmod_save(const char *musicdir) {   /* <mods>/music/music.json from the table (temporary file, then rename) */
    lk_musmod_roomsong(NULL, 0);   /* (an own room's song is a TEMPORARY mapping: never saved) */
    char p[1100], tmp[1120]; snprintf(p, sizeof p, "%s/music.json", musicdir); snprintf(tmp, sizeof tmp, "%s.tmp", p);
    FILE *f = fopen(tmp, "w"); if (!f) return 0;
    fprintf(f, "{\n \"pieces\": {");
    for (int i = 0, w = 0; i < lk_mm_n; i++) { const char *b = strrchr(lk_mm_p[i].path, '/'), *b2 = strrchr(lk_mm_p[i].path, '\\'); if (b2 > b) b = b2;
        if (lk_sx_jingle(lk_mm_p[i].num)) continue;   /* v12: the short pieces live in <mods>/sounds/sounds.json */
        fprintf(f, "%s\n  \"%d\": {\"file\": ", w++ ? "," : "", lk_mm_p[i].num); lk_mm_jstr(f, b ? b + 1 : lk_mm_p[i].path);
        fprintf(f, ", \"volume\": %d, \"loop_start\": %.4f, \"loop_end\": %.4f}", lk_mm_p[i].vol, lk_mm_p[i].ls, lk_mm_p[i].le); }
    fprintf(f, "\n }\n}\n");
    if (fclose(f)) { remove(tmp); return 0; }
#ifdef _WIN32
    remove(p);
#endif
    if (rename(tmp, p)) return 0;
    lk_mm_writedat(); return 1;
}
static void lk_mm_writedat(void) {   /* v10 (user 2026-12-04: a piece set back to Original in the workshop played the old song again after a restart): the game reads
   lang/musicmod.dat, which only tools/musicmod.py rewrites at a start through tools/modlayer.py sync; a start without it (the test recording script) loaded the old list.
   Now every workshop change (music.json, the Mods page switch) rewrites musicmod.dat too, in musicmod.py's format (OFF line, M lines; no song = no file). */
    if (!lk_mm_datp[0] || lk_mm_off) return;
    if (lk_mm_n <= 0 && lk_sx_n <= 0) { remove(lk_mm_datp); return; }
    char tmp[1020]; snprintf(tmp, sizeof tmp, "%s.tmp", lk_mm_datp);
    FILE *f = fopen(tmp, "w"); if (!f) return;
    if (lk_mm_useroff) fprintf(f, "OFF\n");
    for (int i = 0; i < lk_mm_n; i++) fprintf(f, "M\t%d\t%s\t%d\t%.4f\t%.4f\n", lk_mm_p[i].num, lk_mm_p[i].path, lk_mm_p[i].vol, lk_mm_p[i].ls, lk_mm_p[i].le);
    for (int i = 0; i < lk_sx_n; i++) fprintf(f, "E\t%d\t%s\t%d\n", lk_sx[i].num, lk_sx[i].path, lk_sx[i].vol);
    if (fclose(f)) { remove(tmp); return; }
#ifdef _WIN32
    remove(lk_mm_datp);
#endif
    if (rename(tmp, lk_mm_datp)) remove(tmp);
}
void lk_musmod_set(int num, const char *path0, int vol) {   /* path NULL = the original again; applied at once (the piece playing now changes too) */
    lk_mm_load(); if (lk_mm_off) return;
    int i = lk_musmod_find(num);
    if (!path0) {
        if (i < 0) return;
        if (lk_mm_cur == i) lk_mm_close(); else if (lk_mm_cur > i) lk_mm_cur--;
        memmove(&lk_mm_p[i], &lk_mm_p[i + 1], sizeof *lk_mm_p * (size_t)(lk_mm_n - i - 1)); memmove(&lk_mm_rms[i], &lk_mm_rms[i + 1], sizeof *lk_mm_rms * (size_t)(lk_mm_n - i - 1)); lk_mm_n--;
        lk_mm_measure_start();   /* (a running loudness thread may have passed the index a not yet measured song moved to: it looks once more; review 3) */
        return;
    }
    char path[1024]; snprintf(path, sizeof path, "%s", path0); lk_mm_slashes(path);
    int changed = 0;
    if (i < 0) { if (lk_mm_n >= 48) return; i = lk_mm_n++; memset(&lk_mm_p[i], 0, sizeof lk_mm_p[i]); lk_mm_p[i].num = num; lk_mm_rms[i] = 0; changed = 1; }
    if (strcmp(lk_mm_p[i].path, path)) { snprintf(lk_mm_p[i].path, sizeof lk_mm_p[i].path, "%s", path); lk_mm_p[i].ls = lk_mm_p[i].le = 0; lk_mm_rms[i] = 0; changed = 1; }
    lk_mm_p[i].vol = vol < 0 ? 0 : vol > 200 ? 200 : vol;
    if (changed) { lk_mm_measure_start(); if (lk_mm_cur == i) lk_mm_close(); if (lk_mm_last == num && !lk_mm_useroff) lk_mm_start(i); }   /* the game plays this piece right now: the new song starts */
}

/* an own room's song (2026-12-18, user: every song of the music folder for a room; tools/patch_ownroom.py LK_OWNROOM v29): the song is mapped TEMPORARILY on the game's
   piece num (the old mapping kept aside), the room then plays num through the game (RestoreBGM): fanfares pause it and the game's RestoreBGM resumes it, like any own song.
   path NULL = the room song ends, num's own mapping (or the original) is back.  0 = own music off (switched off on the Mods page / LANDSTALKER_MUSICMOD=0). */
static int lk_mm_rsnum, lk_mm_rshad; static lk_mm_piece_t lk_mm_rsold;
int lk_musmod_roomsong(const char *path, int num) {
    lk_mm_load(); if (lk_mm_off || lk_mm_useroff) return 0;
    if (path) {
        if (lk_mm_rsnum && lk_mm_rsnum != num) lk_musmod_roomsong(NULL, 0);
        if (!lk_mm_rsnum) { const int i = lk_musmod_find(num); lk_mm_rshad = i >= 0; if (i >= 0) lk_mm_rsold = lk_mm_p[i]; lk_mm_rsnum = num; }
        lk_musmod_set(num, path, 100); if (lk_mm_dbg) printf("musicmod: room song %s on piece $%02X\n", path, num); return 1; }
    if (lk_mm_rsnum) { const int n = lk_mm_rsnum; lk_mm_rsnum = 0; if (lk_mm_rshad) lk_musmod_set(n, lk_mm_rsold.path, lk_mm_rsold.vol); else lk_musmod_set(n, NULL, 0); }
    return 1;
}

/* ---------- the Mod Workshop's Sound effects page (v12): effects $41..$7A in lk_sx, the short pieces (lk_sx_jingle) in the song table; both saved to sounds.json ---------- */
int lk_sfxmod_count(void) { lk_mm_load(); if (lk_mm_off) return -1; int n = lk_sx_n; for (int i = 0; i < lk_mm_n; i++) n += lk_sx_jingle(lk_mm_p[i].num); return n; }
const char *lk_sfxmod_file(int num) {
    lk_mm_load(); if (lk_sx_jingle(num)) return lk_musmod_file(num);
    const int i = lk_sx_find(num); if (i < 0) return NULL; const char *b = strrchr(lk_sx[i].path, '/'), *b2 = strrchr(lk_sx[i].path, '\\'); if (b2 > b) b = b2; return b ? b + 1 : lk_sx[i].path; }
int lk_sfxmod_vol(int num) { lk_mm_load(); if (lk_sx_jingle(num)) return lk_musmod_vol(num); const int i = lk_sx_find(num); return i < 0 ? 100 : lk_sx[i].vol; }
float lk_sfxmod_level(int num) {   /* the loudness match x (0 = not decoded yet, -1 = cannot be played) */
    lk_mm_load(); if (lk_sx_jingle(num)) return lk_musmod_level(num);
    lk_sx_lock(); const int i = lk_sx_find(num); float r = 0; if (i >= 0 && lk_sx[i].state == 2) r = -1; else if (i >= 0 && lk_sx[i].state == 1 && num >= 0x41 && num <= 0x7A) { r = (float)lk_sx_ref[num - 0x41] / lk_sx[i].peak; r = r < 0.02f ? 0.02f : r > 4.0f ? 4.0f : r; } lk_sx_unlock(); return r; }
void lk_sfxmod_set(int num, const char *path0, int vol) {   /* path NULL = the original again; applied at once */
    lk_mm_load(); if (lk_mm_off) return;
    if (lk_sx_jingle(num)) { lk_musmod_set(num, path0, vol); return; }
    if (num < 0x41 || num > 0x7A) return;
    vol = vol < 0 ? 0 : vol > 200 ? 200 : vol;
    lk_sx_lock(); int i = lk_sx_find(num);
    if (!path0) { if (i >= 0) { lk_sx_stop(num); free(lk_sx[i].pcm); memmove(&lk_sx[i], &lk_sx[i + 1], sizeof *lk_sx * (size_t)(lk_sx_n - i - 1)); lk_sx_n--; } lk_sx_unlock(); return; }
    char path[1024]; snprintf(path, sizeof path, "%s", path0); lk_mm_slashes(path);
    if (i < 0) { if (lk_sx_n >= 64) { lk_sx_unlock(); return; } i = lk_sx_n++; memset(&lk_sx[i], 0, sizeof lk_sx[i]); lk_sx[i].num = num; }
    lk_sx[i].vol = vol;
    const int changed = strcmp(lk_sx[i].path, path) != 0;
    if (changed) { lk_sx_stop(num); free(lk_sx[i].pcm); lk_sx[i].pcm = NULL; lk_sx[i].frames = 0; lk_sx[i].state = 0; snprintf(lk_sx[i].path, sizeof lk_sx[i].path, "%s", path); }
    lk_sx_unlock();
    if (changed) lk_sx_decode_start();
}
int lk_sfxmod_save(const char *sounddir) {   /* <mods>/sounds/sounds.json (temporary file, then rename), then musicmod.dat */
    char p[1100], tmp[1120]; snprintf(p, sizeof p, "%s/sounds.json", sounddir); snprintf(tmp, sizeof tmp, "%s.tmp", p);
    FILE *f = fopen(tmp, "w"); if (!f) return 0; int w = 0;
    fprintf(f, "{\n \"sounds\": {");
    for (int pass = 0; pass < 2; pass++) for (int i = 0; i < (pass ? lk_sx_n : lk_mm_n); i++) {
        const char *path = pass ? lk_sx[i].path : lk_mm_p[i].path; const int num = pass ? lk_sx[i].num : lk_mm_p[i].num, vol = pass ? lk_sx[i].vol : lk_mm_p[i].vol;
        if (!pass && !lk_sx_jingle(num)) continue;
        const char *b = strrchr(path, '/'), *b2 = strrchr(path, '\\'); if (b2 > b) b = b2;
        fprintf(f, "%s\n  \"%d\": {\"file\": ", w++ ? "," : "", num); lk_mm_jstr(f, b ? b + 1 : path); fprintf(f, ", \"volume\": %d}", vol); }
    fprintf(f, "\n }\n}\n");
    if (fclose(f)) { remove(tmp); return 0; }
#ifdef _WIN32
    remove(p);
#endif
    if (rename(tmp, p)) return 0;
    lk_mm_writedat(); return 1;
}
int lk_sfxmod_listen(int num, const char *path) {   /* the workshop: the own sound of num once (path = its file); 1 = it plays */
    lk_mm_load();
    if (lk_sx_jingle(num)) { lk_musmod_preview(path, lk_musmod_vol(num)); if (!lk_mm_pvon) return 0; lk_mm_pvonce = 1; return 1; }
    lk_musmod_preview(NULL, 0);   /* v15: a preview of its own (a copy, matched as in the game), so it ends / stops like every preview (before: through the game's voices, the 'Listening' line stayed) */
    lk_sx_lock(); const int i = lk_sx_find(num); int16_t *c = NULL; int fr = 0; float pk = 1; int vol = 100;
    if (i >= 0 && lk_sx[i].state == 1 && (c = (int16_t *)malloc((size_t)lk_sx[i].frames * 4))) { memcpy(c, lk_sx[i].pcm, (size_t)lk_sx[i].frames * 4); fr = lk_sx[i].frames; pk = lk_sx[i].peak; vol = lk_sx[i].vol; }
    lk_sx_unlock();
    if (!c) return 0;
    float lev = num >= 0x41 && num <= 0x7A ? (float)lk_sx_ref[num - 0x41] / pk : 1.0f; lev = (lev < 0.02f ? 0.02f : lev > 4.0f ? 4.0f : lev) * vol / 100.0f;
    lk_sx_pvb = c; lk_sx_pvfr = fr; lk_sx_pvpos = 0; lk_sx_pvlev = lev; printf("musicmod: own effect preview $%02X (x%.2f)\n", num, lev); return 1;
}
int lk_sfxmod_listen_file(int num, const char *path0, int vol) {   /* v15, the workshop's drop-down: a file of the sounds folder as the effect num would sound in the game (matched to
                                                                        the original like an own effect; before: the song preview at a fixed x0.35, louder / quieter than in the game); 1 = it plays */
    lk_mm_load();
    if (lk_sx_jingle(num)) { lk_musmod_preview(path0, vol); return lk_mm_pvon; }
    lk_musmod_preview(NULL, 0);
    char path[1024]; snprintf(path, sizeof path, "%s", path0); lk_mm_slashes(path);
    int16_t *c = NULL; int fr = 0; float pk = 1;
    if (lk_sx_decode(path, &c, &fr, &pk)) { printf("musicmod: preview: %s cannot be played\n", path); return 0; }
    float lev = num >= 0x41 && num <= 0x7A ? (float)lk_sx_ref[num - 0x41] / pk : 1.0f; lev = (lev < 0.02f ? 0.02f : lev > 4.0f ? 4.0f : lev) * vol / 100.0f;
    lk_sx_pvb = c; lk_sx_pvfr = fr; lk_sx_pvpos = 0; lk_sx_pvlev = lev; printf("musicmod: preview %s as effect $%02X (x%.2f)\n", path, num, lev); return 1;
}


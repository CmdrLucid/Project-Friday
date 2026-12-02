#!/usr/bin/env python3
"""MOD WORKSHOP, step 2 of docs/MOD_WORKSHOP_PLAN.md: a page over the whole window that only SHOWS texts (fonts test, nothing can be changed yet).
Opened only by the test switch LANDSTALKER_WSTEST=1 + key F8 (not in the menu yet); B / Esc / F8 closes, L1 / R1 (PageUp / PageDown) = letter size 2x / 3x.
Drawn like the area map (patch_roommap.py) but in the colours of the options menu / mock-ups v1 (purple, white frame; user 2026-12-02): over the paused game, at the size of the window, drawn again only when something changes.
The game music goes on while the page is open, as on the map (user 2026-12-02; patch_mapmusic.py lk_mapmus_pump, LANDSTALKER_MAPMUSIC=0 = silent).
Shows: one of our own English Friday hints in the game's dialogue font (read from the player's ROM while the game runs, MainFontPtr $022E84), and
our own texts (Friday hints, lang/*.json translations) in English, German, Russian, Korean and Japanese in Galmuri 11; (DotGothic16 dropped 2026-12-02: the user found Galmuri better for Japanese).
Font: lang/ws_galmuri11.dat (tools/wsfont.py) from <exe dir>/lang or <exe dir>/../lang, or LANDSTALKER_WSFONTDIR.  Measures the drawing time
(on the page + stdout 'modws: ...').  Test aid: LANDSTALKER_WSSHOT=f1,.. writes wsshot_FRAME.png (LANDSTALKER_OSHOT_SIZE, LANDSTALKER_WSSHOT_PAGE 0 / 1)
like LANDSTALKER_MAPSHOT.  Picture only: the game state is untouched (closed = bit exact by construction).
Needs patch_mapmusic.py before it.  Idempotent.  usage: patch_modws.py path/to/genrecomp"""
import json, os, re, sys
root = sys.argv[1]
VER = "LK_MODWS v1"
HERE = os.path.dirname(os.path.abspath(__file__))
LANG = os.path.join(HERE, "..", "lang")

def rep(s, a, b, what):
    assert s.count(a) == 1, ("anchor not found once: " + what, a[:90])
    return s.replace(a, b)

def clean(t):   # our texts: layout codes out, soft line breaks as spaces, names readable
    t = t.replace("{SoftNewLine}", " ").replace("|", " ")
    t = re.sub(r"\{=(\w+)\}", lambda m: m.group(1).capitalize(), t)
    return re.sub(r"\{[^}]*\}", "", t).strip()

def cstr(t):
    return '"' + "".join(c if c not in '"\\' and 32 <= ord(c) < 127 else ("\\" + c if c in '"\\' else "".join("\\%03o" % b for b in c.encode("utf-8"))) for c in t) + '"'

hints = json.load(open(os.path.join(LANG, "friday_hints.json"), encoding="utf-8"))["hints"]
H = hints[0]
SAMPLES = [("EN", 0, " ".join(clean(x) for x in H["en"]))]
for code in ("de", "ru", "ko"):
    st = json.load(open(os.path.join(LANG, code + ".json"), encoding="utf-8"))["strings"]
    SAMPLES.append((code.upper(), 0, clean(H[code][0]) + " " + clean(st["0100"]["t"])))
SAMPLES.append(("JA", 0, " ".join(clean(x) for x in H["ja"])))
tab = ",\n".join('    { "%s", %d, %s }' % (c, f, cstr(t)) for c, f, t in SAMPLES)

module = r'''
/* ---- ''' + VER + r''' (tools/patch_modws.py): Mod Workshop step 2, a page that only shows texts (fonts test) ---- */
typedef struct { uint8_t *d; int H, B; uint32_t n; long sz; } lk_wsf_t;
static lk_wsf_t lk_ws_f[1];   /* Galmuri 11 (tools/wsfont.py table lang/ws_galmuri11.dat); DotGothic16 dropped (user 2026-12-02: Galmuri is better for Japanese) */
static int lk_ws_open, lk_ws_dirty, lk_ws_page, lk_ws_bw, lk_ws_bh, lk_ws_tw, lk_ws_th; static uint32_t *lk_ws_buf; static SDL_Texture *lk_ws_tex; static double lk_ws_ms; static int lk_ws_cy = 1 << 30;   /* lowest drawn line + 1 (the text area ends above the footer) */
static volatile int lk_ws_req;
typedef struct { const char *lang; int font; const char *t; } lk_ws_sample_t;
static const lk_ws_sample_t lk_ws_smp[] = {   /* our own texts (Friday hints, the lang json files), written in by the patch */
''' + tab + r'''
};
static int lk_ws_test(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_WSTEST"); v = e && *e && *e != '0'; } return v; }   /* LK_MODWS v1: the Mod Workshop test page on F8 (step 2 of MOD_WORKSHOP_PLAN.md, nothing can be changed) */
static void lk_ws_loadf(lk_wsf_t *f, const char *name) {
    char dir[900], p[1000]; FILE *fp = NULL; long n;
    if (f->d) return;
    for (int k = 0; k < 3; k++) {
        const char *e = getenv("LANDSTALKER_WSFONTDIR");   /* test aid: folder of the ws_*.dat font table (default <exe dir>/lang, then <exe dir>/../lang) */
        if (k == 0) { if (!(e && *e)) continue; snprintf(dir, sizeof dir, "%s", e); }
        else { char *b = SDL_GetBasePath(); snprintf(dir, sizeof dir, k == 1 ? "%slang" : "%s../lang", b ? b : "./"); if (b) SDL_free(b); }
        snprintf(p, sizeof p, "%s/%s", dir, name); if ((fp = fopen(p, "rb")) != NULL) break;
    }
    if (!fp) { printf("modws: %s missing\n", name); return; }
    fseek(fp, 0, SEEK_END); n = ftell(fp); fseek(fp, 0, SEEK_SET);
    if (n > 12 && n < (16L << 20)) { f->d = (uint8_t *)malloc((size_t)n); if (f->d && fread(f->d, 1, (size_t)n, fp) != (size_t)n) { free(f->d); f->d = NULL; } }
    fclose(fp);
    if (!f->d || memcmp(f->d, "WSF1", 4)) { free(f->d); f->d = NULL; printf("modws: %s unreadable\n", p); return; }
    f->H = f->d[4] << 8 | f->d[5]; f->B = f->d[6] << 8 | f->d[7]; f->n = (uint32_t)f->d[8] << 24 | f->d[9] << 16 | f->d[10] << 8 | f->d[11]; f->sz = n;
    if (f->H < 1 || f->H > 32 || 12 + (long)f->n * (6 + 2 * f->H) > n) { free(f->d); f->d = NULL; printf("modws: %s damaged\n", p); return; }
    printf("modws: %s: %u glyphs, %d rows, %ld KB\n", name, f->n, f->H, n / 1024);
}
static const uint8_t *lk_ws_glyph(const lk_wsf_t *f, uint32_t cp) {   /* binary search by code point; NULL = not in the font */
    const int rs = 6 + 2 * f->H; uint32_t lo = 0, hi = f->n;
    while (lo < hi) { uint32_t m = (lo + hi) / 2; const uint8_t *r = f->d + 12 + (size_t)m * rs; uint32_t c = (uint32_t)r[0] << 24 | r[1] << 16 | r[2] << 8 | r[3];
        if (c == cp) return r;
        if (c < cp) lo = m + 1; else hi = m; }
    return NULL;
}
static uint32_t lk_ws_utf8(const char **pp) {
    const uint8_t *p = (const uint8_t *)*pp; uint32_t c = *p++;
    if (c >= 0xF0 && (p[0] & 0xC0) == 0x80 && (p[1] & 0xC0) == 0x80 && (p[2] & 0xC0) == 0x80) { c = (c & 7) << 18 | (p[0] & 63u) << 12 | (p[1] & 63u) << 6 | (p[2] & 63u); p += 3; }
    else if (c >= 0xE0 && (p[0] & 0xC0) == 0x80 && (p[1] & 0xC0) == 0x80) { c = (c & 15) << 12 | (p[0] & 63u) << 6 | (p[1] & 63u); p += 2; }
    else if (c >= 0xC0 && (p[0] & 0xC0) == 0x80) { c = (c & 31) << 6 | (p[0] & 63u); p += 1; }
    else if (c >= 0x80) c = '?';
    *pp = (const char *)p; return c;
}
static void lk_ws_fill(int x, int y, int w, int h, uint32_t c) {
    if (x < 0) { w += x; x = 0; } if (y < 0) { h += y; y = 0; } if (x + w > lk_ws_bw) w = lk_ws_bw - x; if (y + h > lk_ws_bh) h = lk_ws_bh - y; if (y + h > lk_ws_cy) h = lk_ws_cy - y;
    for (int j = 0; j < h; j++) { uint32_t *q = lk_ws_buf + (size_t)(y + j) * lk_ws_bw + x; for (int i = 0; i < w; i++) q[i] = c; }
}
static int lk_ws_adv(const lk_wsf_t *f, uint32_t cp) { const uint8_t *g = lk_ws_glyph(f, cp); if (!g) g = lk_ws_glyph(f, '?'); return g ? g[4] : 8; }
static void lk_ws_ch(const lk_wsf_t *f, int x, int y, uint32_t cp, int sc, uint32_t c) {   /* one letter, top of the cell at y (no shadow, as in the menu) */
    const uint8_t *g = lk_ws_glyph(f, cp); if (!g) g = lk_ws_glyph(f, '?'); if (!g) return;
    for (int r = 0; r < f->H; r++) { int v = g[6 + 2 * r] << 8 | g[7 + 2 * r]; if (!v) continue;
        for (int k = 0; k < 16; k++) if (v & (0x8000 >> k)) lk_ws_fill(x + k * sc, y + r * sc, sc, sc, c); }
}
static int lk_ws_text(const lk_wsf_t *f, int x, int y, int w, const char *t, int sc, uint32_t c) {   /* word wrap inside width w (a word wider than a line: by letters); returns y below the text */
    const int lh = (f->H + 2) * sc; int cx = x; const char *p = t;
    while (*p) {
        const char *q = p; int ww = 0; while (*q && *q != ' ') { const char *q0 = q; uint32_t cp = lk_ws_utf8(&q); (void)q0; ww += lk_ws_adv(f, cp) * sc; }
        if (cx > x && cx + ww > x + w) { cx = x; y += lh; }
        while (p < q) { uint32_t cp = lk_ws_utf8(&p); int a = lk_ws_adv(f, cp) * sc; if (cx + a > x + w && cx > x) { cx = x; y += lh; } lk_ws_ch(f, cx, y, cp, sc, c); cx += a; }
        while (*p == ' ') { p++; cx += lk_ws_adv(f, ' ') * sc; }
    }
    return y + lh;
}
static int lk_ws_romtext(int x, int y, int w, const char *t, int sc, uint32_t c) {   /* the game's dialogue font from the ROM (only its own letters; others = '?'), same wrap */
    extern uint16_t bus_read16(uint32_t a); extern uint32_t bus_read32(uint32_t a);
    static const char MAIN[] = " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz*.,?!/<>:-'\"%#&()=";
    const uint32_t font = bus_read32(0x022E84u); const int lh = 16 * sc; int cx = x;
    for (const char *p = t; *p; ) {
        const char *q = p; int ww = 0;
        while (*q && *q != ' ') { ww += 7 * sc; q++; }
        if (cx > x && cx + ww > x + w) { cx = x; y += lh; }
        for (; p < q; p++) { const char *m = strchr(MAIN, *p); uint16_t gi = m && *p ? (uint16_t)(m - MAIN) : (uint16_t)(strchr(MAIN, '?') - MAIN); int last = -1; uint16_t rows[15];
            for (int r = 0; r < 15; r++) { rows[r] = bus_read16(font + 30u * gi + 2u * (uint32_t)r); for (int k = 0; k < 12; k++) if ((rows[r] & (0x8000 >> k)) && k > last) last = k; }
            for (int r = 0; r < 15; r++) for (int k = 0; k < 12; k++) if (rows[r] & (0x8000 >> k)) lk_ws_fill(cx + k * sc, y + r * sc, sc, sc, c);
            cx += (last + 3) * sc; }
        while (*p == ' ') { p++; cx += 8 * sc; }
    }
    return y + lh;
}
static void lk_ws_render(int W, int H) {
    lk_ws_loadf(&lk_ws_f[0], "ws_galmuri11.dat");   /* once; not in the measured time */
    const Uint64 t0 = SDL_GetPerformanceCounter();
    if (lk_ws_bw != W || lk_ws_bh != H) { free(lk_ws_buf); lk_ws_buf = (uint32_t *)malloc((size_t)W * H * 4); lk_ws_bw = lk_ws_buf ? W : 0; lk_ws_bh = lk_ws_buf ? H : 0; }
    if (!lk_ws_buf) return;
    const uint32_t GOLD = 0xFFF0C448u, HI = 0xFF6842B2u, PUR = 0xFF442288u, TXT = 0xFFF0F0F0u, DIM = 0xFFCCC6E2u, EDGE = 0xFF5A5662u;   /* the colours of the options menu / mock-ups v1 (purple, white frame) */
    const lk_wsf_t *g = &lk_ws_f[0]; const int sc = lk_ws_page ? 3 : 2, m = 8 * sc, tw = W - 2 * m; int y = m / 2;
    for (size_t i = 0; i < (size_t)W * H; i++) lk_ws_buf[i] = PUR;   /* the whole window (plan: no margins, no Start menu bar) */
    for (int t = 0; t < 2 * sc; t++) { uint32_t c = t < sc ? EDGE : TXT; lk_ws_fill(t, t, W - 2 * t, 1, c); lk_ws_fill(t, H - 1 - t, W - 2 * t, 1, c); lk_ws_fill(t, t, 1, H - 2 * t, c); lk_ws_fill(W - 1 - t, t, 1, H - 2 * t, c); }   /* grey edge + white frame like the menu boxes */
    if (!g->d) { lk_ws_fill(m, m, tw, 4, 0xFFE02828u); lk_ws_ms = 0; return; }
    y = lk_ws_text(g, m, y, tw, "MOD WORKSHOP  -  font test (step 2)", sc, GOLD);
    lk_ws_fill(m, y, tw, sc, HI); y += 2 * sc;
    { char lb[80]; snprintf(lb, sizeof lb, "Game font (ROM), EN, %dx:", sc); y = lk_ws_text(g, m, y, tw, lb, 1 + sc / 3, DIM); }
    y = lk_ws_romtext(m, y, tw, lk_ws_smp[0].t, sc, TXT) + sc * 2;
    const int fh = (g->H + 2) * (1 + (H >= 900)), fy = H - fh - m / 2; lk_ws_cy = fy - sc;   /* the samples end above the footer (cut there; later pages scroll) */
    for (int i = 0; i < (int)(sizeof lk_ws_smp / sizeof *lk_ws_smp) && y < lk_ws_cy; i++) {
        const lk_wsf_t *f = &lk_ws_f[lk_ws_smp[i].font]; char lb[80];
        snprintf(lb, sizeof lb, "%s, %s, %dx:", "Galmuri 11", lk_ws_smp[i].lang, sc); y = lk_ws_text(g, m, y, tw, lb, 1 + sc / 3, DIM);
        if (!f->d) { y = lk_ws_text(g, m, y, tw, "(font table missing)", sc, 0xFFE02828u); continue; }
        y = lk_ws_text(f, m, y, tw, lk_ws_smp[i].t, sc, TXT) + sc;
    }
    lk_ws_cy = 1 << 30;
    lk_ws_ms = (double)(SDL_GetPerformanceCounter() - t0) * 1000.0 / (double)SDL_GetPerformanceFrequency();
    { char ft[200]; snprintf(ft, sizeof ft, "drawn in %.1f ms   |   Galmuri %u letters %ld KB   |   %d x %d   |   L1 / R1 = 2x / 3x, B = close",
               lk_ws_ms, lk_ws_f[0].n, lk_ws_f[0].sz / 1024, W, H);
      lk_ws_text(g, m, fy, tw, ft, 1 + (H >= 900), DIM); }
    printf("modws: page %dx drawn in %.2f ms (%d x %d)\n", sc, lk_ws_ms, W, H);
}
static void lk_ws_draw(int ow, int oh) {   /* called by lk_disp_present after the map while the page is open */
    if (!lk_ws_open || !s_renderer) return;
    if (lk_ws_dirty || lk_ws_bw != ow || lk_ws_bh != oh) { lk_ws_render(ow, oh); lk_ws_dirty = 0;
        if (!lk_ws_tex || lk_ws_tw != ow || lk_ws_th != oh) { if (lk_ws_tex) SDL_DestroyTexture(lk_ws_tex); lk_ws_tex = SDL_CreateTexture(s_renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, ow, oh); lk_ws_tw = ow; lk_ws_th = oh; if (lk_ws_tex) SDL_SetTextureBlendMode(lk_ws_tex, SDL_BLENDMODE_BLEND); }
        if (lk_ws_tex && lk_ws_buf) SDL_UpdateTexture(lk_ws_tex, NULL, lk_ws_buf, ow * 4); }
    if (lk_ws_tex) SDL_RenderCopy(s_renderer, lk_ws_tex, NULL, NULL);
}
static int lk_ws_modal(void) {   /* the page is open: returns 0 when the window was closed (quit) */
    extern uint32_t lk_map_pad(void); SDL_Event ev; int closing = 0; Uint32 t0 = SDL_GetTicks(), tclose = 0; uint32_t prev;
    if (!lk_rm_lastfb) return 1;
    lk_ws_open = 1; lk_ws_dirty = 1; printf("modws: open\n");
    if (s_audio_dev > 0 && !lk_mapmus_on()) { SDL_PauseAudioDevice(s_audio_dev, 1); SDL_ClearQueuedAudio(s_audio_dev); }   /* the music goes on (LK_MAPMUSIC), unless switched off */
    lk_disp_present(lk_rm_lastfb);
    prev = lk_map_pad();
    for (;;) {
        int redraw = 0, kdown = -1;
        while (SDL_PollEvent(&ev)) {
            if (ev.type == SDL_QUIT) { lk_ws_open = 0; if (s_audio_dev > 0) SDL_PauseAudioDevice(s_audio_dev, 0); return 0; }
            if (ev.type == SDL_KEYDOWN && !ev.key.repeat) kdown = ev.key.keysym.scancode;
            if (ev.type == SDL_WINDOWEVENT) redraw = 1;
        }
        uint32_t cur = lk_map_pad(), ed = cur & ~prev; prev = cur;
        if (!closing) {
            if ((ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSHOULDER)) || kdown == SDL_SCANCODE_PAGEDOWN) { if (lk_ws_page != 1) { lk_ws_page = 1; redraw = 1; } }
            else if ((ed & (1u << SDL_CONTROLLER_BUTTON_LEFTSHOULDER)) || kdown == SDL_SCANCODE_PAGEUP) { if (lk_ws_page != 0) { lk_ws_page = 0; redraw = 1; } }
            else if ((ed & (1u << SDL_CONTROLLER_BUTTON_B)) || kdown == SDL_SCANCODE_ESCAPE || kdown == SDL_SCANCODE_F8) { closing = 1; tclose = SDL_GetTicks(); }
        }
        if (closing) { const Uint8 *ks = SDL_GetKeyboardState(NULL); int anyk = 0; for (int i = 4; i < SDL_NUM_SCANCODES && !anyk; i++) anyk = ks[i]; if ((!cur && !anyk) || SDL_GetTicks() - tclose > 1500) break; }   /* the game must not see the closing press */
        lk_mapmus_pump();   /* the music goes on (LK_MAPMUSIC v1) */
        if (redraw) { lk_ws_dirty = 1; lk_disp_present(lk_rm_lastfb); } else SDL_Delay(10);
    }
    lk_ws_open = 0;
    if (s_audio_dev > 0) SDL_PauseAudioDevice(s_audio_dev, 0);
    s_frame_start = SDL_GetPerformanceCounter();
    printf("modws: closed after %.1f s\n", (SDL_GetTicks() - t0) / 1000.0);
    return 1;
}
static void lk_ws_shot(long frame) {   /* test aid LANDSTALKER_WSSHOT (like LANDSTALKER_MAPSHOT) */
    static int on = -1; static const char *ml; if (on < 0) { ml = getenv("LANDSTALKER_WSSHOT"); on = ml && *ml; }   /* test aid: frames at which the Mod Workshop test page is written as wsshot_FRAME.png */
    if (!on || !lk_shot_wanted(ml, frame)) return;
    int ow = 1280, oh = 800; { const char *z = getenv("LANDSTALKER_OSHOT_SIZE"); if (z) sscanf(z, "%dx%d", &ow, &oh); }
    { const char *e = getenv("LANDSTALKER_WSSHOT_PAGE"); lk_ws_page = e && *e == '1'; }   /* test aid: 0 = 2x, 1 = 3x */
    lk_ws_render(ow, oh);
    if (!lk_ws_buf) return;
    { const char *dir = getenv("LANDSTALKER_SHOT_DIR"); char path[700]; uint32_t *img = (uint32_t *)malloc((size_t)ow * oh * 4); if (!img) return;
      for (size_t i = 0; i < (size_t)ow * oh; i++) img[i] = 0xFF000000u | (lk_ws_buf[i] & 0xFFFFFFu);
      snprintf(path, sizeof path, "%s/wsshot_%06ld.png", dir && *dir ? dir : "shots", frame);
      printf("wsshot: %s %s (%.2f ms)\n", lk_shot_png(path, img, ow, oh, 1) ? "wrote" : "FAILED", path, lk_ws_ms); free(img); }
}
'''

p = os.path.join(root, "src/platform_sdl.c"); s = open(p).read()
if VER in s: print("platform_sdl.c already patched:", VER)
else:
    assert "LK_MAPMUSIC v1" in s, "platform_sdl.c: run patch_mapmusic.py first"
    s = rep(s, "void platform_present_frame(const uint8_t *framebuffer) {\n", module + "void platform_present_frame(const uint8_t *framebuffer) {\n", "present_frame")
    a = "    lk_rm_lastfb = framebuffer; lk_rm_note_frame(); lk_map_shot(s_frame_no);   /* LK_ROOMMAP v13 */\n"
    s = rep(s, a, a + "    lk_ws_shot(s_frame_no);   /* " + VER + " */\n", "map shot")
    a = "    lk_map_draw(ow, oh);   /* LK_ROOMMAP v13 */\n"
    s = rep(s, a, a + "    lk_ws_draw(ow, oh);   /* " + VER + " */\n", "map draw")
    a = "static void lk_map_draw(int ow, int oh);   /* LK_ROOMMAP v13 */\n"
    s = rep(s, a, a + "static void lk_ws_draw(int ow, int oh); static void lk_ws_shot(long frame);   /* " + VER + " */\n", "map draw decl")
    a = "    if (lk_rm_req) { lk_rm_req = 0; if (!lk_map_modal()) return false; }   /* LK_ROOMMAP v13: the map button was pressed */\n"
    s = rep(s, a, a + "    if (lk_ws_req) { lk_ws_req = 0; if (!lk_ws_modal()) return false; }   /* " + VER + ": F8 with LANDSTALKER_WSTEST=1 */\n", "map req")
    a = "        if (ev.type == SDL_KEYDOWN && ev.key.keysym.sym == SDLK_F6) platform_display_cycle_dither();\n"
    s = rep(s, a, a + "        if (ev.type == SDL_KEYDOWN && ev.key.keysym.sym == SDLK_F8 && !ev.key.repeat && lk_ws_test()) lk_ws_req = 1;   /* " + VER + " */\n", "F6 key")
    a = "static volatile int lk_rm_req;   /* LK_ROOMMAP v13 (defined with the map code below) */\n"
    s = rep(s, a, a + "static volatile int lk_ws_req; static int lk_ws_test(void); static int lk_ws_modal(void);   /* " + VER + " (defined below) */\n", "rm_req decl")
    s = s.replace("static volatile int lk_ws_req;\ntypedef struct { const char *lang;", "typedef struct { const char *lang;", 1)
    open(p, "w").write(s); print("platform_sdl.c patched:", VER)

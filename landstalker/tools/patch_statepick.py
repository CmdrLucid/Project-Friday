#!/usr/bin/env python3
"""Save State picker (2026-11-29, user: '4 feste Plaetze mit Auswahl, dargestellt wie unser Quick Equip'): 4 save states per file slot (LK_QSTATE v2,
tools/patch_savestate.py), chosen in a cross of 4 boxes at the bottom left (up = 1, right = 2, down = 3, left = 4) with a small picture of each state.
 * Save State button (pad L2 / key F9 by default) SHORT press (released within 20 frames) = save into the current slot at once (as before);
   HELD 20 frames = the picker opens (save mode), the game stands still (like Quick Equip), a direction picks the box, OK (since v3: the Action / Action 2 binding, Deck pad B / X, keys C / Z, or Return / Space) saves
   there (an occupied box is overwritten, user choice), back (since v3: the Jump binding, Deck pad A, key X, or Escape / Backspace) or releasing the button = nothing.
 * Load State button (pad L1 / key F10) HELD 20 frames = the picker in load mode; A loads the chosen state (an empty / unusable box: low beep, stays open).
 * The current slot = the last one saved or loaded in this file slot (start: the newest state file).  The picture is taken from the frame on screen when the
   picker opens / the short press happens (the CPU picture: without the GPU light).
 * Only while the map runs (the Quick Equip stamp: ProcessActionButton ran a moment ago); else 'NOT NOW'.  Option Off: the old hint.
 * Recordings: picker open / close are logged like Sprint ('o<frame>' / 'c<frame>' in LANDSTALKER_QSLOG), requests with their slot ('s<frame>.<slot>');
   a replay (GENRECOMP_INPUTSCRIPT) pauses / posts only from those events.  Old recordings ('s<frame>') = slot of the last request (start 0).
 * Test aid LANDSTALKER_SPSIM="f0-f1:S,f:R,f:A" (S save held, L load held, A ok, X back, U / R / D / W directions; f or f0-f1) drives the live logic also in replays.
v3 (2026-12-09, GitHub #35): OK / back = the game's own buttons as bound (pad AND keyboard; Deck default: pad B = OK, pad A = back like the game's menus), the label shows
  the real buttons of the device used last, Escape no longer quits the game while the picker is open.
v4 (2026-12-11, user): OK = Action only (Deck X; Action 2 only when Action has no button), the label too (input.c lk_role_caps).
v2 (2026-12-03, user): the middle box of the cross (SAVE STATE / LOAD STATE, A: OK  B: BACK) has the Mod Workshop's purple behind the text (was see-through: hard to read).
Needs patch_savestate.py, patch_qsrec.py, patch_keys.py, patch_equip.py, patch_display.py, patch_osdwide.py before it.  Idempotent.  usage: patch_statepick.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_STPICK v1"

# ---- input.c: the save / load buttons go through the picker logic ----
p = os.path.join(root, "src/input.c")
s = open(p).read()
if VER not in s:
    old = ("        if (d[LK_BQSAVE] && !prev[LK_BQSAVE]) platform_quick_request(1);\n"
           "        if (kq && !(prev[LK_BQLOAD] & 2)) platform_quick_request(2);\n"
           "        if (pq) { if (++hold_pad_ql == 30) platform_quick_request(2); } else hold_pad_ql = 0;\n")
    assert s.count(old) == 1, "input.c: quick save / load lines changed (patch_keys.py)"
    new = ("        { extern void lk_sp_step(long frame, int sv, int ld, int ok, int back, int dir, uint16_t *buttons);   /* LK_STPICK v1: short press save / hold = the 4-slot picker */\n"
           "          int dir = (*buttons & GEN_BTN_UP) ? 1 : (*buttons & GEN_BTN_RIGHT) ? 2 : (*buttons & GEN_BTN_DOWN) ? 3 : (*buttons & GEN_BTN_LEFT) ? 4 : 0; (void)kq; (void)pq; (void)hold_pad_ql;\n"
           "          /* LK_STPICK v3 (GitHub #35): OK / back = the game's own buttons as bound (OK = Action / Action 2 = Mega Drive A / C, back = Jump = Mega Drive B; pad AND keyboard),\n"
           "             plus the fixed keys Return / Space (OK) and Escape / Backspace (back); before: only the pad's A / B whatever was bound */\n"
           "          /* LK_STPICK v4 (user 2026-12-11: 'Action 1 bestaetigen, nicht Action 2' = X on the Deck): OK = Action only (Mega Drive A), Action 2 only when Action has no button\n"
           "             (like the Mod Workshop, input.c lk_ws_pad3); was Action OR Action 2 */\n"
           "          lk_sp_step(frame, d[LK_BQSAVE], d[LK_BQLOAD], ((lk_bind_pad[LK_BA] || lk_bind_key[LK_BA] > 0) ? d[LK_BA] : d[LK_BC]) || keys[SDL_SCANCODE_RETURN] || keys[SDL_SCANCODE_SPACE],\n"
           "                     d[LK_BB] || keys[SDL_SCANCODE_ESCAPE] || keys[SDL_SCANCODE_BACKSPACE], dir, buttons); }\n")
    s = s.replace(old, new, 1)
    open(p, "w").write(s)
    print("input.c patched:", VER)

# ---- platform_sdl.c: overlay (before lk_osd_draw2), logic (next to the quick save request), recording with slots ----
p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
if VER not in s:
    a = "static void lk_osd_draw2(int ow, int oh);\n"
    assert s.count(a) == 1, "platform_sdl.c: run patch_display.py first"
    overlay = r'''/* ---- LK_STPICK v1: the Save State picker (tools/patch_statepick.py): 4 boxes in a cross, like the Quick Equip overlay ---- */
#define LK_SP_TW 128
#define LK_SP_TH 96
extern int lk_sp_mode, lk_sp_sel, lk_sp_st[4], lk_sp_w[4], lk_sp_h[4], lk_sp_gen; extern uint8_t lk_sp_rgb[4][LK_SP_TW * LK_SP_TH * 3];
int lk_sp_wantthumb;   /* set with a save request / the picker opening: the next present reads the finished window picture (with the GPU light) as the preview */
static void lk_sp_grab(int ow, int oh) {
    extern uint8_t lk_qst_thumb[]; extern int lk_qst_thumb_w, lk_qst_thumb_h; SDL_Surface *sf; int tw = LK_SP_TW, th, x, y;
    if (!s_renderer || ow <= 0 || oh <= 0) return;
    sf = SDL_CreateRGBSurfaceWithFormat(0, ow, oh, 32, SDL_PIXELFORMAT_ARGB8888); if (!sf) return;
    if (SDL_RenderReadPixels(s_renderer, NULL, SDL_PIXELFORMAT_ARGB8888, sf->pixels, sf->pitch) == 0) {
        th = tw * oh / ow; if (th > LK_SP_TH) { th = LK_SP_TH; tw = th * ow / oh; }
        for (y = 0; y < th; y++) for (x = 0; x < tw; x++) {
            int x0 = x * ow / tw, x1 = (x + 1) * ow / tw, y0 = y * oh / th, y1 = (y + 1) * oh / th, xx, yy, n = 0; unsigned r = 0, g = 0, bl = 0;
            for (yy = y0; yy < y1; yy += 2) for (xx = x0; xx < x1; xx += 2) { uint32_t c = ((const uint32_t *)((const uint8_t *)sf->pixels + yy * sf->pitch))[xx]; r += (c >> 16) & 255; g += (c >> 8) & 255; bl += c & 255; n++; }
            if (!n) n = 1; lk_qst_thumb[(y * tw + x) * 3] = (uint8_t)(r / n); lk_qst_thumb[(y * tw + x) * 3 + 1] = (uint8_t)(g / n); lk_qst_thumb[(y * tw + x) * 3 + 2] = (uint8_t)(bl / n);
        }
        lk_qst_thumb_w = tw; lk_qst_thumb_h = th;
    }
    SDL_FreeSurface(sf);
}
static void lk_sp_overlay(int ow, int oh) {
    static SDL_Texture *tx[4]; static int tgen = -1;
    static const int cx[4] = { 1, 2, 1, 0 }, cy[4] = { 0, 1, 2, 1 };
    int ip = oh / 200; if (ip < 2) ip = 2;
    int px = oh / 120; if (px < 2) px = 2; int ts = ip > 3 ? ip / 2 : 1;
    int cw = 34 * ip, ch = 22 * ip, m = 2 * px, bh = 9 * px, x0 = m, y0 = oh - bh - 2 * m - 3 * ch - m;
    if (tgen != lk_sp_gen) { tgen = lk_sp_gen;
        for (int k = 0; k < 4; k++) if (lk_sp_st[k] == 1 && lk_sp_w[k] > 0) {
            if (!tx[k]) tx[k] = SDL_CreateTexture(s_renderer, SDL_PIXELFORMAT_RGB24, SDL_TEXTUREACCESS_STREAMING, LK_SP_TW, LK_SP_TH);
            if (tx[k]) { SDL_Rect r = { 0, 0, lk_sp_w[k], lk_sp_h[k] }; SDL_UpdateTexture(tx[k], &r, lk_sp_rgb[k], lk_sp_w[k] * 3); } } }
    SDL_SetRenderDrawBlendMode(s_renderer, SDL_BLENDMODE_BLEND);
    for (int k = 0; k < 4; k++) {
        SDL_Rect cell = { x0 + cx[k] * cw, y0 + cy[k] * ch, cw, ch }; int hl = k == lk_sp_sel;
        SDL_SetRenderDrawColor(s_renderer, 0, 0, 0, 200); SDL_RenderFillRect(s_renderer, &cell);
        if (lk_sp_st[k] == 1 && lk_sp_w[k] > 0 && tx[k]) {   /* the picture, aspect kept, inside the frame */
            int aw = cw - 4 * ip, ah = ch - 4 * ip, tw = aw, th = aw * lk_sp_h[k] / lk_sp_w[k];
            if (th > ah) { th = ah; tw = ah * lk_sp_w[k] / lk_sp_h[k]; }
            SDL_Rect sr = { 0, 0, lk_sp_w[k], lk_sp_h[k] }, dr = { cell.x + (cw - tw) / 2, cell.y + (ch - th) / 2, tw, th };
            SDL_SetTextureBlendMode(tx[k], SDL_BLENDMODE_NONE); SDL_RenderCopy(s_renderer, tx[k], &sr, &dr);
        } else {
            const char *t = lk_lang_trw(lk_sp_st[k] == 1 ? "SAVE STATE" : lk_sp_st[k] < 0 ? "?" : "EMPTY"); int n = lk_hf_w(t), sc = n * ts > cw - 4 * ip ? 1 : ts;
            lk_eq_text(cell.x + (cw - n * sc) / 2, cell.y + (ch - 7 * sc) / 2, t, sc, 150, 150, 150);
        }
        { char nb[4] = { (char)('1' + k), 0 }; SDL_Rect nbx = { cell.x + ip, cell.y + ip, 8 * ts + 2 * ip, 9 * ts + ip };   /* the box number, top left */
          SDL_SetRenderDrawColor(s_renderer, 0, 0, 0, 220); SDL_RenderFillRect(s_renderer, &nbx); lk_eq_text(nbx.x + ip + ts, nbx.y + ip, nb, ts, hl ? 255 : 230, hl ? 220 : 230, hl ? 60 : 230); }
        lk_eq_frame(cell, ip, hl ? 255 : 110, hl ? 220 : 110, hl ? 60 : 110);
    }
    {   /* the middle of the cross: what A does; LK_STPICK v2 (user 2026-12-03: the text was hard to read on bright rooms): on the Mod Workshop's purple (WS_PUR) with a light frame */
        SDL_Rect c = { x0 + cw, y0 + ch, cw, ch };
        SDL_SetRenderDrawColor(s_renderer, 0x44, 0x22, 0x88, 235); SDL_RenderFillRect(s_renderer, &c); lk_eq_frame(c, ip, 0xCC, 0xC6, 0xE2);
        const char *t1 = lk_lang_trw(lk_sp_mode == 1 ? "SAVE STATE" : "LOAD STATE"), *t2 = lk_lang_trw("A: OK  B: BACK");
        /* LK_STPICK v3 (GitHub #35): 'A' / 'B' of the translation replaced by the real buttons of the device used last (input.c lk_role_caps), e.g. 'B: OK  A: BACK' on the Deck,
           'C: OK  X: BACK' on the keyboard; too wide for the box = two lines */
        char ok[8], bk[8], l1[64], l2[64]; extern void lk_role_caps(char ok[8], char back[8]); const char *bb = strstr(t2, "  B:"); lk_role_caps(ok, bk);
        if (t2[0] == 'A' && t2[1] == ':' && bb) { snprintf(l1, sizeof l1, "%s:%.*s", ok, (int)(bb - t2 - 2), t2 + 2); snprintf(l2, sizeof l2, "%s:%s", bk, bb + 4); }
        else { snprintf(l1, sizeof l1, "%s", t2); l2[0] = 0; }
        int n1 = lk_hf_w(t1), s1 = n1 * ts > cw - 2 * ip ? 1 : ts;
        lk_eq_text(c.x + (cw - n1 * s1) / 2, c.y + ch / 2 - 9 * s1, t1, s1, 255, 255, 255);
        { char all[132]; snprintf(all, sizeof all, l2[0] ? "%s  %s" : "%s", l1, l2); int na = lk_hf_w(all);
          if (na <= cw - 2 * ip || !l2[0]) lk_eq_text(c.x + (cw - na) / 2, c.y + ch / 2 + 3 * ip, all, 1, 200, 200, 200);
          else { int n2 = lk_hf_w(l1), n3 = lk_hf_w(l2); lk_eq_text(c.x + (cw - n2) / 2, c.y + ch / 2 + 2 * ip, l1, 1, 200, 200, 200); lk_eq_text(c.x + (cw - n3) / 2, c.y + ch / 2 + 2 * ip + 10, l2, 1, 200, 200, 200); } }
    }
    (void)ow;
}
'''
    s = s.replace(a, overlay + a, 1)
    d = "    if ((lk_eq_is_held() || lk_hf_eqshow()) && lk_eq_active()) lk_eq_overlay(ow, oh);   /* LK_OSDWIDE v1: + test aid */\n"
    assert s.count(d) == 1, "platform_sdl.c: run patch_osdwide.py first"
    s = s.replace(d, "    if (lk_sp_wantthumb) { lk_sp_wantthumb = 0; lk_sp_grab(ow, oh); }   /* LK_STPICK v1: preview before any overlay is drawn */\n" + d + "    if (lk_sp_mode) lk_sp_overlay(ow, oh);   /* LK_STPICK v1 */\n", 1)
    # recording: requests with their slot, picker open / close
    r = "    if (f) { fprintf(f, \"%c%ld\\n\", what == 1 ? 's' : what == 2 ? 'l' : what == 3 ? 'p' : 'r', s_frame_no); fflush(f); }   /* 3 / 4 = Sprint pressed / released (LK_SPRINT v5) */\n"
    assert s.count(r) == 1, "platform_sdl.c: run patch_qsrec.py / patch_sprint.py first"
    s = s.replace(r, "    { extern int lk_qst_slot_req; if (f) { if (what <= 2) fprintf(f, \"%c%ld.%d\\n\", what == 1 ? 's' : 'l', s_frame_no, lk_qst_slot_req & 3); else fprintf(f, \"%c%ld\\n\", what == 3 ? 'p' : what == 4 ? 'r' : what == 5 ? 'o' : 'c', s_frame_no); fflush(f); } }   /* 3 / 4 Sprint, 5 / 6 picker open / close (LK_STPICK v1); s / l with the state slot */\n", 1)
    q = ("        if (e) { size_t cap = strlen(e) / 2 + 1; ev = (long *)malloc(cap * sizeof *ev); evk = (char *)malloc(cap); for (q = e; *q && ev && evk; q++) if ((*q == 's' || *q == 'l') && (q == e || q[-1] == ',') && (size_t)n < cap) { evk[n] = *q; ev[n] = atol(q + 1); n++; } } }\n"
         "    for (int k = 0; k < n; k++) if (ev[k] == frame) { lk_qs_req = evk[k] == 's' ? 1 : 2; lk_qs_req_frame = s_frame_no; }\n")
    assert s.count(q) == 1, "platform_sdl.c: lk_qs_play layout changed"
    s = s.replace(q,
         "        if (e) { size_t cap = strlen(e) / 2 + 1; ev = (long *)malloc(cap * sizeof *ev); evk = (char *)malloc(cap); evs = (int *)malloc(cap * sizeof *evs); for (q = e; *q && ev && evk && evs; q++) if ((*q == 's' || *q == 'l') && (q == e || q[-1] == ',') && (size_t)n < cap) { const char *dt; evk[n] = *q; ev[n] = atol(q + 1); dt = q + 1; while (*dt >= '0' && *dt <= '9') dt++; evs[n] = *dt == '.' ? atoi(dt + 1) & 3 : -1; n++; } } }\n"
         "    for (int k = 0; k < n; k++) if (ev[k] == frame) { extern int lk_qst_slot_req; if (evs[k] >= 0) lk_qst_slot_req = evs[k]; lk_qs_req = evk[k] == 's' ? 1 : 2; lk_qs_req_frame = s_frame_no; }   /* LK_STPICK v1: '.slot' */\n", 1)
    s = s.replace("void lk_qs_play(long frame) {   /* LK_QSREC v1", "void lk_qs_play(long frame) { static int *evs;   /* LK_STPICK v1: slots */ /* LK_QSREC v1", 1)
    b = "void lk_osd_say(const char *t) {"
    assert s.count(b) == 1
    logic = r'''/* ---- LK_STPICK v1: Save State picker logic (tools/patch_statepick.py) ---- */
#define LK_SP_HOLD 20
int lk_sp_mode, lk_sp_sel, lk_sp_st[4], lk_sp_w[4], lk_sp_h[4], lk_sp_gen; uint8_t lk_sp_rgb[4][LK_SP_TW * LK_SP_TH * 3];
static int lk_sp_cur[4] = { -1, -1, -1, -1 }, lk_sp_rep_open, lk_sp_replay = -1;
int lk_sp_paused(void) { return lk_sp_replay > 0 ? lk_sp_rep_open : lk_sp_mode != 0; }   /* the game side (ProcessActionButton) stands still meanwhile */
extern int lk_eq_active(void); extern int lk_qst_peek(int fs, int slot, uint8_t *rgb, int *w, int *h); extern int lk_qst_newest(int fs); extern int lk_qst_slot_req;
extern uint8_t lk_qst_thumb[]; extern int lk_qst_thumb_w, lk_qst_thumb_h; extern int lk_wide_e;
const uint8_t *lk_sp_lastfb;   /* the last presented picture (sw x 224 ARGB; platform_present_frame keeps it): the input poll comes before the next present */
static int lk_sp_fs(void) { return bus_read8(0xFF0010u) & 3; }
static int lk_sp_curslot(void) { int fs = lk_sp_fs(); if (lk_sp_cur[fs] < 0) { int k = lk_qst_newest(fs); lk_sp_cur[fs] = k < 0 ? 0 : k; } return lk_sp_cur[fs]; }
void lk_sp_set_cur(int slot) { lk_sp_cur[lk_sp_fs()] = slot & 3; }   /* the game side after a save / load */
extern int lk_sp_wantthumb;
static void lk_sp_thumb(void) {   /* the picture on screen now (input poll = the finished frame) -> the preview of the next save, box average */
    const uint32_t *fb = (const uint32_t *)lk_sp_lastfb; int sw = 320 + 2 * lk_wide_e, sh = 224, tw = LK_SP_TW, th, x, y;
    lk_sp_wantthumb = 1;   /* with a window: replaced by the finished window picture at the next present (before the save runs) */
    if (!fb) { lk_qst_thumb_w = 0; return; }
    th = tw * sh / sw; if (th > LK_SP_TH) { th = LK_SP_TH; tw = th * sw / sh; }
    for (y = 0; y < th; y++) for (x = 0; x < tw; x++) {
        int x0 = x * sw / tw, x1 = (x + 1) * sw / tw, y0 = y * sh / th, y1 = (y + 1) * sh / th, xx, yy, n = 0; unsigned r = 0, g = 0, b = 0;
        for (yy = y0; yy < y1; yy++) for (xx = x0; xx < x1; xx++) { uint32_t c = fb[yy * sw + xx]; r += (c >> 16) & 255; g += (c >> 8) & 255; b += c & 255; n++; }
        if (!n) n = 1; lk_qst_thumb[(y * tw + x) * 3] = (uint8_t)(r / n); lk_qst_thumb[(y * tw + x) * 3 + 1] = (uint8_t)(g / n); lk_qst_thumb[(y * tw + x) * 3 + 2] = (uint8_t)(b / n);
    }
    lk_qst_thumb_w = tw; lk_qst_thumb_h = th;
}
static void lk_sp_peek_all(void) { int fs = lk_sp_fs(); for (int k = 0; k < 4; k++) lk_sp_st[k] = lk_qst_peek(fs, k, lk_sp_rgb[k], &lk_sp_w[k], &lk_sp_h[k]); lk_sp_gen++; }
static void lk_sp_not_now(void) { lk_beep(); snprintf(lk_osd_text, sizeof lk_osd_text, "%s", lk_lang_trw("NOT NOW")); lk_osd_frames = 60; }
static void lk_sp_open(int mode) { lk_sp_mode = mode; lk_sp_sel = lk_sp_curslot(); if (mode == 1) lk_sp_thumb(); lk_sp_peek_all(); lk_qs_rec(5); }
static int lk_sp_block, lk_sp_hs, lk_sp_hl, lk_sp_pdir, lk_sp_pok, lk_sp_pback;
static void lk_sp_close(void) { lk_sp_mode = 0; lk_sp_block = 1; lk_sp_hs = lk_sp_hl = 0; lk_qs_rec(6); }
static int lk_sp_sim(long frame, char c) {   /* test aid LANDSTALKER_SPSIM */
    static const char *e; static int init; char l[512]; char *t;
    if (!init) { init = 1; e = getenv("LANDSTALKER_SPSIM"); }
    if (!e) return 0;
    snprintf(l, sizeof l, "%s", e);
    for (t = strtok(l, ","); t; t = strtok(NULL, ",")) { long a = -1, b2 = -1; char k = 0; if (sscanf(t, "%ld-%ld:%c", &a, &b2, &k) == 3 || (sscanf(t, "%ld:%c", &a, &k) == 2 && (b2 = a) >= 0)) if (k == c && frame >= a && frame <= b2) return 1; }
    return 0;
}
void lk_sp_step(long frame, int sv, int ld, int ok, int back, int dir, uint16_t *buttons) {
    static int init, n, pos; static long *ev; static char *evk; int sim;
    if (!init) { const char *e = getenv("LANDSTALKER_QSPLAY"), *q; init = 1; lk_sp_replay = getenv("GENRECOMP_INPUTSCRIPT") != NULL && !getenv("LANDSTALKER_SPSIM");
        if (e) { size_t cap = strlen(e) / 2 + 1; ev = (long *)malloc(cap * sizeof *ev); evk = (char *)malloc(cap); for (q = e; *q && ev && evk; q++) if ((*q == 'o' || *q == 'c') && (q == e || q[-1] == ',') && (size_t)n < cap) { evk[n] = *q; ev[n] = atol(q + 1); n++; } } }
    if (lk_sp_replay > 0) { while (pos < n && ev[pos] <= frame) { lk_sp_rep_open = evk[pos] == 'o'; pos++; } return; }   /* replays: the recorded open / close only (the requests come from lk_qs_play) */
    sim = getenv("LANDSTALKER_SPSIM") != NULL;
    if (sim) { sv |= lk_sp_sim(frame, 'S'); ld |= lk_sp_sim(frame, 'L'); ok |= lk_sp_sim(frame, 'A'); back |= lk_sp_sim(frame, 'X');
        if (lk_sp_sim(frame, 'U')) dir = 1; else if (lk_sp_sim(frame, 'R')) dir = 2; else if (lk_sp_sim(frame, 'D')) dir = 3; else if (lk_sp_sim(frame, 'W')) dir = 4; }
    if (lk_sp_block) { if (sv || ld || ok || back || dir) { *buttons = 0; lk_sp_pdir = dir; lk_sp_pok = ok; lk_sp_pback = back; return; } lk_sp_block = 0; }   /* after the picker: nothing reaches the game until all is released */
    if (!lk_sp_mode) {
        if (sv) { if (++lk_sp_hs == LK_SP_HOLD) { if (!lk_qsave_get()) lk_qs_off_hint(); else if (!lk_eq_active()) lk_sp_not_now(); else lk_sp_open(1); } }
        else { if (lk_sp_hs > 0 && lk_sp_hs < LK_SP_HOLD) { if (lk_qsave_get()) { lk_sp_thumb(); lk_qst_slot_req = lk_sp_curslot(); } platform_quick_request(1); } lk_sp_hs = 0; }   /* short press: save into the current slot */
        if (ld) { if (++lk_sp_hl == LK_SP_HOLD) { if (!lk_qsave_get()) lk_qs_off_hint(); else if (!lk_eq_active()) lk_sp_not_now(); else lk_sp_open(2); } } else lk_sp_hl = 0;
        lk_sp_pdir = dir; lk_sp_pok = ok; lk_sp_pback = back;
        if (lk_sp_mode) *buttons = 0;
        return;
    }
    if (dir && dir != lk_sp_pdir) lk_sp_sel = dir - 1;   /* up 1, right 2, down 3, left 4 */
    if (ok && !lk_sp_pok) {
        if (lk_sp_mode == 2 && lk_sp_st[lk_sp_sel] != 1) lk_beep();   /* empty / unusable box: stays open */
        else { int m = lk_sp_mode; lk_qst_slot_req = lk_sp_sel; lk_sp_cur[lk_sp_fs()] = lk_sp_sel; lk_sp_close(); platform_quick_request(m); }
    } else if ((back && !lk_sp_pback) || (lk_sp_mode == 1 && !sv) || (lk_sp_mode == 2 && !ld)) lk_sp_close();
    lk_sp_pdir = dir; lk_sp_pok = ok; lk_sp_pback = back;
    *buttons = 0;
}
'''
    s = s.replace(b, logic + b, 1)
    e = "        if (ev.type == SDL_KEYDOWN && ev.key.keysym.sym == SDLK_ESCAPE && !lk_bind_capturing()) return false;   /* LK_KEYS v1 */\n"
    assert s.count(e) == 1, "platform_sdl.c: Esc quit line changed (patch_keys.py)"
    s = s.replace(e, "        if (ev.type == SDL_KEYDOWN && ev.key.keysym.sym == SDLK_ESCAPE && !ev.key.repeat && !lk_bind_capturing() && !lk_sp_mode && !lk_sp_block) return false;   /* LK_KEYS v1; LK_STPICK v3 (GitHub #35): Esc = back while the picker is open (and until all is released after it), it quit the whole game */\n", 1)
    f = "    framebuffer = lk_ss_apply(framebuffer);   /* LK_SUBPIX v3 */\n"
    assert s.count(f) == 1, "platform_sdl.c: present layout changed"
    s = s.replace(f, f + "    { extern const uint8_t *lk_sp_lastfb; lk_sp_lastfb = framebuffer; }   /* LK_STPICK v1: the preview source */\n", 1)
    open(p, "w").write(s)
    print("platform_sdl.c patched:", VER)

# ---- func_table.c: the pause inside ProcessActionButton, the newest state, the current slot after a save / load ----
p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER not in s:
    assert "LK_QSTATE v2" in s, "func_table.c: run patch_savestate.py first"
    i = "        lk_warp_install();   /* LANDSTALKER_WARP test aid */\n"
    assert s.count(i) == 1
    s = s.replace(i, i + "        { extern void lk_sp_install(void); lk_sp_install(); }   /* LK_STPICK v1 */\n", 1)
    for a, b in (("    if (ok) lk_qst_said = lk_qst_slot;\n", "    if (ok) { extern void lk_sp_set_cur(int slot); lk_qst_said = lk_qst_slot; lk_sp_set_cur(lk_qst_slot); }   /* LK_STPICK v1 */\n"),):
        assert s.count(a) == 1, a
        s = s.replace(a, b, 1)
    s = s.rstrip("\n") + "\n\n" + r'''
/* ---- LK_STPICK v1: Save State picker, game side (tools/patch_statepick.py) ---- */
#include <sys/stat.h>
int lk_qst_newest(int fs) {   /* the slot of the newest state file of this file slot, -1 none */
    int k, best = -1; time_t bt = 0; char pth[1100]; struct stat st;
    for (k = 0; k < 4; k++) if (lk_qst_path(fs, k, pth, sizeof pth) && stat(pth, &st) == 0 && (best < 0 || st.st_mtime > bt)) { best = k; bt = st.st_mtime; }
    return best;
}
static gen_func_t lk_o_pab_sp;
static void lk_h_pab_sp(void) {   /* ProcessActionButton $0066AC: while the picker is open the game stands still (like Quick Equip); the VBlank handler goes on reading the pad */
    extern int lk_sp_paused(void); extern void lk_eq_stamp_now(void); int g = 0;
    if (bus_read16(0xFF12DEu) == 0 && bus_read16(0xFF543Eu) != 0) while (lk_sp_paused() && ++g < 36000) { lk_call(0x000B5Eu); lk_eq_stamp_now(); }   /* WaitUntilVBlank */
    lk_o_pab_sp();
}
void lk_sp_install(void) {
    static int done; if (done) return; done = 1;
    lk_o_pab_sp = func_table_lookup(0x0066AC);
    if (lk_o_pab_sp) func_table_register(0x0066AC, lk_h_pab_sp); else fprintf(stderr, "statepick: ProcessActionButton not found\n");
}
'''
    open(p, "w").write(s)
    print("func_table.c patched:", VER)

#!/usr/bin/env python3
"""MOD WORKSHOP in the game (docs/MOD_WORKSHOP_PLAN.md), drawn over the whole window like the area map (patch_roommap.py), in the colours of
the options menu / mock-ups v1 (user 2026-12-02).  v15 (code review 2026-12-02): Apply and saving replace files through lk_file_replace (Windows rename() refused an existing file);
export result read from 'modexport-file:' (Windows paths); the music folder is looked into at every opening / Music page visit; a click on the volume bar sets it;
no tab change while the import question is open; 'Not applied yet' stays for a text saved during a running Apply; the code list of the codes check is bounded; the Music page redraws when a loudness measurement ends.
v16 (second review 2026-12-02): no editing / Reset while an import runs (it rewrites the file and reloads every row: the text could land in another row);
{=name} in the list and the game preview = the name in the shown language (the preview measured '(wally)': wrong line breaks); a stray brace from a paste no longer
makes Backspace / the cursor jump over text; main character names trimmed; an Apply never takes a stale .modded / .bin of an earlier failed run; the English original cached per row (search).
v21 (GitHub #30, 2026-12-03): the Music page shows the music folder's full path (was 'Mods/music': a Windows player put his songs next to
landstalker.exe in the build folder) and opens it in the file manager (SELECT / F4 / a click on the path; SDL_OpenURL, made first when missing).
v20 (user 2026-12-02): the pad roles follow the GAME's buttons (Deck default: B = confirm (Mega Drive C), A = back (B), X = second action (A), Y = reset; with C unbound:
confirm = A's button, the second action = the first free face button; rebinding counts);
the footer shows the real caps, texts name them through [A] / [X] / [B].
v19 (user 2026-12-02): every opening starts on the Music tab (the leftmost; was Texts).
v22 (2026-12-03, GitHub #30 Paul's wish): Music page X on a piece set to Original (or on the drop-down's Original entry) plays the GAME'S OWN piece (musicmod.c lk_musmod_origpv, the sound state is saved and put back on X / another page / closing).
v23 (2026-12-04, user: the Short pieces are really sound effects): a SOUND EFFECTS tab beside Music (tab id 4, bar order lk_ws_order): the short pieces that pause
the music + the driver's effects $41..$7A with the measured original length as a guide for modders, X = listen (preview); own effects later. Fanfare 1 $04 /
Poisoned $09 dropped (never played, only the debug sound menu).
v24 (2026-12-04, user: make the effects replaceable): the Sound effects page chooses own sounds like the Music page (A drop-down of <mods>/sounds: WAV / OGG / MP3,
Y Original, left / right volume, X listen, SELECT / F4 folder; replaced rows green; LK_MUSICMOD v12 lk_sfxmod_*), saved to <mods>/sounds/sounds.json.
v25 (2026-12-04, user): the game's music is silent while the workshop is open (lk_musmod_wsopen, LK_MUSICMOD v13), so previews are heard alone.
v29 (2026-12-08, user): Music / Sound effects page + their drop-down: the SECOND action (Deck X) opens the song / sound list and takes an entry, CONFIRM (Deck B) listens; back (Deck A) as before; keyboard Enter = list / take, Space = listen as before.
v28 (2026-12-08, user rec_20261208_2052): Music page panel texts limited to the lines above the fixed lower block (the green / gold message lay over Songs found / Open folder); test aids LANDSTALKER_WSSHOT_ROW / _MSG.
v27 (2026-12-05): a preview that ends by itself redraws the Music / Sound effects page at once (the 'Listening' line stayed until a key); the Sound effects drop-down hears a file as loud as the effect would be in the game (lk_sfxmod_listen_file, LK_MUSICMOD v15); a file that cannot be played says so.
v26 (2026-12-04, user): a preview stops when the selection moves (Music / Sound effects page, drop-down), so one press of the listen button plays the new row.
v18 (user 2026-12-02): Music page: the song is chosen from a DROP-DOWN (A / click on the field: Original + every song found; up / down, A take, X listen, B close; mouse click, wheel);
Mods page: SWITCHES own music on / off (at once, lk_musmod_enable) and own texts + names on / off (every language with own texts is built again, one after the other)
= <mods>/switches.json (tools/modlayer.py switches: langbuild / jplang / musicmod.py / modwsdata.py); the files stay.
v17 (third review 2026-12-02): Enter refuses what langbuild would refuse at Apply (over 2000 letters, a missing brace, codes in Friday hints, names over 12 letters) and a long
pasted text is no longer cut silently when its line breaks become {SoftNewLine}; START applies only on the Texts / Names pages; a key that cannot run now (a job is busy)
says 'Working ...'; export failures say so (not 'nothing to export'); after an import only the imported languages are 'Not applied yet'; the import list scrolls
(more files than rows) and takes the wheel; the Music list wheel follows a flipped wheel; the list refreshes after an edit (filter 'Changed'); window events redraw while typing; refused texts whose key holds spaces (every menu word) are marked after Apply (the log was read word by word);
a text longer than the edit buffer is not opened for editing (it was cut).
Layout (user photo 2026-12-02): Galmuri's capitals are 11 px + 2 px descenders: selection bars 2 px above and below the capitals (drawn before the rows' letters), song / search / name fields 17..18 px high (letters sat on the edge).
v14: the text box preview is one list of the game's lines around the cursor (a thin line every 3 lines = where the game pushes the text up; 'Lines a-b / n').
v13: the field being typed wraps by words, keeps the cursor line in view, mouse click / Up / Down move the cursor.
v12: Music page X / Space = listening preview (the song alone, the game silent; stops on X, another page, closing).
v11: the NAMES page (main characters = charnames, then the name table = names; own name field, letter count for main characters (12), the name in a dialogue line; names left the Texts page).
v10: the helper programs run through core/lk_spawn.c (tools/modws/lk_spawn.c: Linux posix_spawn, WINDOWS CreateProcessW without a console window): Apply / Export / Import on Windows too.
v9: IMPORT on the Mods page (tools/modimport.py: <mods>/import, checked, asks before own texts are replaced: A replace / X keep mine / B cancel; the data reloads afterwards).
v8: Japanese texts (jplang.py), the Mods page (own mods per language / music, EXPORT of the own texts to <mods>/export/*.zip by tools/modexport.py (texts only, user)).
v7: APPLY without a restart (START / F5 / Ctrl+S): tools/langbuild.py --only CODE into <out>/.workshop-apply in a thread (posix_spawn, 2 min limit), files moved in only after a good build, then lk_lang_reload(); refused texts marked from its log; Linux only (Windows: next start).
v6: own pixel pointer (white arrow, dark edge, gold shade, page scale; the system pointer is off while the page is open; pad / keyboard hide it until the mouse moves).
v5: mouse (user 2026-12-02): click tabs / rows / search field / own text box / footer keys, double click = edit, wheel = scroll.
v4: search (R3 / F3 / Ctrl+F; key, current, own and original text), F2 = filter, F4 = language; opened by Options > Mods (tools/patch_modwsmenu.py).
v3: A / Enter edits the own text of a Texts row (keyboard: SDL text input, Shift+Enter new line, Ctrl+V / C / Z, Esc cancels; Y / Del = own text off), saved at once into <mods>/lang/<code>.json (the first old file kept as .before-workshop); active after the next start (Apply comes later).
v2: the workshop itself: tabs Music / Texts / Names / Mods (L1 / R1), the Texts page lists every
moddable text of a language (Original from the player's ROM, current translation, the player's mod text; X = filter, Select = language, D-pad =
move, left / right = a page); the other pages and editing come next.  v1 (step 2) was a fonts test page; the user chose Galmuri 11 for all languages.
Data: <exe dir>/lang/modws.dat (tools/modwsdata.py, written at every start by tools/modlayer.py sync; local only).  The page code is tools/modws/modws.c.
Opened only by the test switch LANDSTALKER_WSTEST=1 + key F8 (not in the menu yet); B / Esc / F8 closes.
The game music goes on while the page is open, as on the map (user 2026-12-02; patch_mapmusic.py lk_mapmus_pump, LANDSTALKER_MAPMUSIC=0 = silent).
Font: lang/ws_galmuri11.dat (tools/wsfont.py) from <exe dir>/lang or <exe dir>/../lang, or LANDSTALKER_WSFONTDIR.
Test aid: LANDSTALKER_WSSHOT=f1,.. writes wsshot_FRAME.png (LANDSTALKER_OSHOT_SIZE; LANDSTALKER_WSSHOT_TAB 0..6 (6 = Animations), LANDSTALKER_WSSHOT_SEL row,
LANDSTALKER_WSSHOT_FILTER 0..3, LANDSTALKER_WSSHOT_LANG code).  Picture only: the game state is untouched (closed = bit exact by construction).
Needs patch_mapmusic.py and patch_lang.py before it.  Idempotent.  usage: patch_modws.py path/to/genrecomp"""
import json, os, re, sys
root = sys.argv[1]
VER = "LK_MODWS v42"   # v42: editor saves, history, links and controls. v41 (2026-12-29): scenes: Question with Yes / No branches, start by / only with a switch; v40 (2026-12-29): scenes: steps Jump + Feeling, the bubbles over the heads (lk_sc_emotes); v39 (2026-12-29): the scenes' fade (veil under the workshop page, over the picture), steps Fade + Sound, skipping; v38 (2026-12-28): category Scenes in the room editor (tools/modws/roomscn.c); v37 (2026-12-17): the ANIMATIONS tab (id 6, after Sound effects): replaceable animations, first Nigel - Sprint (tools/patch_animmod.py), on / off per animation in <mods>/switches.json "animations"; v36 (2026-12-12): back walls in the room editor (Walls & heights: Heights, the cave walls of roomkit/backwalls.json, Door in the wall; room file "walls" / "wdoors"); v35 (2026-12-12): the room editor is its own page (Options > Room Editor, lk_ws_edmode: no tab bar, L1 / R1 = categories), the Rooms tab is gone from the workshop; v34 (2026-12-12): the Rooms tab shows again (LANDSTALKER_ROOMEDIT=0 hides it), up to 250 grounds in the editor, D-pad like D-Pad Alternate in the editor, black veil + reopen on Rooms for own rooms Test / End test; v33 (2026-12-11): room editor look A2 (top bar, tool rail, Selection panel, drawer with Recent + group cards, variants, SELECT = Show all) + smooth Noto font on the Rooms tab (lang/ws_aa1..4.dat); v32 (2026-12-11): room editor palette 'Grounds' (fill grounds from roomkit/grounds.json, room file "grounds"); v31 (2026-12-10): ws_text no ellipsis when the text fits
HERE = os.path.dirname(os.path.abspath(__file__))
LANG = os.path.join(HERE, "..", "lang")

def rep(s, a, b, what):
    assert s.count(a) == 1, ("anchor not found once: " + what, a[:90])
    return s.replace(a, b)

module = r'''
/* ---- ''' + VER + r''' (tools/patch_modws.py): the Mod Workshop (docs/MOD_WORKSHOP_PLAN.md) ---- */
typedef struct { uint8_t *d; int H, B; uint32_t n; long sz; } lk_wsf_t;
static lk_wsf_t lk_ws_f[1];   /* Galmuri 11 (tools/wsfont.py table lang/ws_galmuri11.dat); DotGothic16 dropped (user 2026-12-02: Galmuri is better for Japanese) */
static int lk_ws_open, lk_ws_dirty, lk_ws_bw, lk_ws_bh, lk_ws_tw, lk_ws_th; static uint32_t *lk_ws_buf; static SDL_Texture *lk_ws_tex; static double lk_ws_ms; static int lk_ws_cy = 1 << 30;   /* lowest drawn line + 1 (the text area ends above the footer) */
static volatile int lk_ws_req;
static int lk_ws_test(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_WSTEST"); v = e && *e && *e != '0'; } return v; }   /* LK_MODWS: the Mod Workshop on F8 (test switch until it is in the options menu) */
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
''' + open(os.path.join(HERE, "modws", "modws.c"), encoding="utf-8").read() + open(os.path.join(HERE, "modws", "roomed.c"), encoding="utf-8").read() + open(os.path.join(HERE, "modws", "roomscn.c"), encoding="utf-8").read() + r'''
static void lk_sc_emotes(const lk_rect *r, int sw) {   /* v40: the bubbles of a scene (func_table.c LK_OWNSCENE v3 says where): pixels of the 320 x 224 picture as rectangles, over the light, below a fade; never over an open text box */
    extern int lk_sc_emote(int i, int *x, int *y, int *kind, int *age); extern int lk_sc_boxup(void); static const signed char pop[8] = { 7, 4, 1, -2, -3, -2, -1, 0 }; int x, y, k, age, v;
    for (int i = 0; s_renderer && (v = lk_sc_emote(i, &x, &y, &k, &age)) >= 0; i++) { if (!v) continue; const int bx = x - 7 + (sw - 320) / 2, by = y - 19 + pop[age < 8 ? age : 7], lim = lk_sc_boxup() ? 165 : LK_SRC_H; SDL_SetRenderDrawBlendMode(s_renderer, SDL_BLENDMODE_NONE);
        for (int j = 0; j < 18; j++) for (int q = 0; q < 15; q++) { const uint32_t c = rs_empx(k, q, j); const int gx = bx + q, gy = by + j; if (!c || gx < 0 || gx >= sw || gy < 0 || gy >= lim) continue;
            const int x0 = r->x + r->w * gx / sw, x1 = r->x + r->w * (gx + 1) / sw, y0 = r->y + r->h * gy / LK_SRC_H, y1 = r->y + r->h * (gy + 1) / LK_SRC_H; const SDL_Rect d = { x0, y0, x1 - x0, y1 - y0 };
            SDL_SetRenderDrawColor(s_renderer, (Uint8)(c >> 16), (Uint8)(c >> 8), (Uint8)c, 255); SDL_RenderFillRect(s_renderer, &d); } }
}
static void lk_sc_veildraw(const lk_rect *r, int sw, int ow, int oh) {   /* v39: a scene's fade (func_table.c LK_OWNSCENE v2): over the whole picture, an open text box (its frame: x 13..306, lines 165..218 of the 320 x 224 picture, measured) stays free */
    lk_sc_emotes(r, sw);
    extern int lk_sc_veil(int *grey, int *box); int g = 0, box = 0; const int a = lk_sc_veil(&g, &box); if (a <= 0 || !s_renderer) return;
    SDL_SetRenderDrawBlendMode(s_renderer, SDL_BLENDMODE_BLEND); SDL_SetRenderDrawColor(s_renderer, (Uint8)g, (Uint8)g, (Uint8)g, (Uint8)(a > 255 ? 255 : a));
    if (!box) SDL_RenderFillRect(s_renderer, NULL);
    else { const int e = (sw - 320) / 2, y0 = r->y + r->h * 165 / LK_SRC_H, y1 = r->y + (r->h * 219 + LK_SRC_H - 1) / LK_SRC_H, x0 = r->x + r->w * (e + 13) / sw, x1 = r->x + (r->w * (e + 307) + sw - 1) / sw; const SDL_Rect q[4] = { { 0, 0, ow, y0 }, { 0, y0, x0, oh - y0 }, { x1, y0, ow - x1, oh - y0 }, { x0, y1, x1 - x0, oh - y1 } };
        for (int i = 0; i < 4; i++) if (q[i].w > 0 && q[i].h > 0) SDL_RenderFillRect(s_renderer, &q[i]); }
    SDL_SetRenderDrawBlendMode(s_renderer, SDL_BLENDMODE_NONE);
}
static void lk_ws_draw(int ow, int oh) {   /* called by lk_disp_present after the map while the page is open */
    { extern int lk_or_veil(void); if (s_renderer && lk_or_veil()) { SDL_SetRenderDrawColor(s_renderer, 0, 0, 0, 255); SDL_RenderFillRect(s_renderer, NULL); } }   /* v34: own rooms' Test room / End test: black until the room is in (func_table.c LK_OWNROOM v17) */
    if (!lk_ws_open || !s_renderer) return;
    if (lk_ws_dirty || lk_ws_bw != ow || lk_ws_bh != oh) { lk_ws_render(ow, oh); lk_ws_dirty = 0;
        if (!lk_ws_tex || lk_ws_tw != ow || lk_ws_th != oh) { if (lk_ws_tex) SDL_DestroyTexture(lk_ws_tex); lk_ws_tex = SDL_CreateTexture(s_renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, ow, oh); lk_ws_tw = ow; lk_ws_th = oh; if (lk_ws_tex) SDL_SetTextureBlendMode(lk_ws_tex, SDL_BLENDMODE_BLEND); }
        if (lk_ws_tex && lk_ws_buf) SDL_UpdateTexture(lk_ws_tex, NULL, lk_ws_buf, ow * 4); }
    if (lk_ws_tex) SDL_RenderCopy(s_renderer, lk_ws_tex, NULL, NULL);
}
static int lk_ws_want_rooms;
void lk_ws_request_rooms(void) { lk_ws_req = 1; lk_ws_want_rooms = 1; }
void platform_request_editor(void) { lk_ws_req = 1; lk_ws_want_rooms = 1; printf("modws: room editor requested by Options > Room Editor\n"); }   /* v35: Options > Room Editor (patch_modwsmenu.py v3) */   /* v34: after an own room's End test the workshop opens again on Rooms (func_table.c lk_or_veil) */
static int lk_ws_modal(void) {   /* the page is open: returns 0 when the window was closed (quit) */
    extern uint32_t lk_map_pad(void); SDL_Event ev; int closing = 0; Uint32 t0 = SDL_GetTicks(), tclose = 0; uint32_t prev;
    if (!lk_rm_lastfb) return 1;
    lk_ws_open = 1; lk_ws_dirty = 1; lk_ws_set_tab(3); lk_ws_edmode = 0; if (lk_ws_want_rooms) { lk_ws_edmode = 1; lk_ws_tab = 5; lk_re_enter(); } lk_ws_want_rooms = 0; { const char *e = getenv("LANDSTALKER_WSTAB"); if (e && *e) { lk_ws_set_tab(atoi(e)); if (lk_ws_tab == 5) lk_re_enter(); } }   /* test aid: open on this tab (0 music .. 5 rooms) */ lk_ws_nimp = -1; lk_ws_nsongs = -1;   /* opens on Mods, the leftmost tab (user 2026-12-10; was Music) */ { extern void lk_musmod_wsopen(int on); lk_musmod_wsopen(1); } printf("modws: open\n");   /* every opening starts on Music, the tab on the far left (user 2026-12-02) */   /* (songs copied in meanwhile are found) */
    if (s_audio_dev > 0 && !lk_mapmus_on()) { SDL_PauseAudioDevice(s_audio_dev, 1); SDL_ClearQueuedAudio(s_audio_dev); }   /* the music goes on (LK_MAPMUSIC), unless switched off */
    const int sysptr = SDL_ShowCursor(SDL_QUERY); SDL_ShowCursor(SDL_DISABLE);   /* our pixel pointer instead of the system one */
    { int x, y; SDL_GetMouseState(&x, &y); (void)x; (void)y; }
    lk_disp_present(lk_rm_lastfb);
    prev = lk_map_pad(); lk_ws_vprev = lk_ws_pad3(NULL);   /* (the opening press is still held) */
    { const char *e = getenv("LANDSTALKER_WSAUTOIMPORT"); if (e && *e) { lk_ws_tab = 3; lk_ws_dirty = 1; lk_disp_present(lk_rm_lastfb); } }   /* test aid (modws.c): ask / keep / replace = import the first good file of <mods>/import at open */
    { const char *e = getenv("LANDSTALKER_WSAUTOEXPORT"); if (e && *e == '1') { lk_ws_tab = 3; lk_ws_export_start(0); } }   /* test aid: =1 exports the own texts at open (Mods page) */
    { const char *e = getenv("LANDSTALKER_WSAUTOMOD"); if (e && *e) { char blk[40], key[80]; const char *t = strchr(e, '='); int n = 0;   /* test aid: 'block key=text' sets that own text of the shown language at open, saves and applies it */
        if (t && sscanf(e, "%39s %79[^=]%n", blk, key, &n) == 2) { lk_ws_pick_lang(); const lk_ws_lang_t *g = &lk_ws_langs[lk_ws_lang];
            for (int i = g->r0; i < g->r1; i++) if (!strcmp(lk_ws_rows[i].blk, blk) && !strcmp(lk_ws_rows[i].key, key)) { lk_ws_set_mod(&lk_ws_rows[i], t + 1); lk_ws_apply_start(); printf("modws: automod %s %s = '%s'\n", blk, key, t + 1); break; } } } }
    { const char *e = getenv("LANDSTALKER_WSCLICKS"); if (e && *e && s_window) { const char *q = e; int x, y, c, n;   /* test aid: 'x,y,clicks;..' window points = left clicks sent to the open workshop (wheel: clicks 0 and y = steps; clicks -1 = a move; clicks -2 = key, x = scancode; clicks -3 = wait x ms) */
        while (sscanf(q, "%d,%d,%d%n", &x, &y, &c, &n) == 3) { SDL_Event me; memset(&me, 0, sizeof me);
            if (c > 0) { me.type = SDL_MOUSEBUTTONDOWN; me.button.windowID = SDL_GetWindowID(s_window); me.button.button = SDL_BUTTON_LEFT; me.button.state = SDL_PRESSED; me.button.clicks = (Uint8)c; me.button.x = x; me.button.y = y; }
            else if (c == -3) { const Uint32 tw0 = SDL_GetTicks(); while (SDL_GetTicks() - tw0 < (Uint32)x) { lk_ws_apply_poll(); lk_mapmus_pump(); SDL_Delay(10); } printf("modws: test wait %d ms\n", x); q += n; if (*q == ';') q++; else break; continue; }   /* clicks -3 = wait x ms (background jobs go on) */
            else if (c == -2) { me.type = SDL_KEYDOWN; me.key.windowID = SDL_GetWindowID(s_window); me.key.state = SDL_PRESSED; me.key.keysym.scancode = (SDL_Scancode)x; me.key.keysym.sym = SDL_GetKeyFromScancode((SDL_Scancode)x); SDL_PushEvent(&me); q += n; if (*q == ';') q++; else break; continue; }   /* clicks -2 = a key press (x = SDL scancode) */
            else if (c < 0) { me.type = SDL_MOUSEMOTION; me.motion.windowID = SDL_GetWindowID(s_window); me.motion.x = x; me.motion.y = y; }
            else { me.type = SDL_MOUSEWHEEL; me.wheel.windowID = SDL_GetWindowID(s_window); me.wheel.y = y; me.wheel.preciseY = (float)y; }   /* (sdl2-compat on SteamOS rebuilds y from preciseY) */
            { int m = lk_ws_mouse(&me); printf("modws: test %s %d,%d -> %d\n", c > 0 ? "click" : "wheel", x, y, m); if (m < 0) { closing = 1; tclose = SDL_GetTicks(); } if (m > 0) { lk_ws_dirty = 1; lk_disp_present(lk_rm_lastfb); } } q += n;   /* straight to the handler (sdl2-compat drops a pushed wheel's y) */ if (*q == ';') q++; else break; } } }
    for (;;) {
        int redraw = 0, kdown = -1;
        while (SDL_PollEvent(&ev)) {
            if (ev.type == SDL_QUIT) { if (lk_ws_editing) lk_ws_edit_end(1); SDL_ShowCursor(sysptr); lk_ws_open = 0; if (s_audio_dev > 0) SDL_PauseAudioDevice(s_audio_dev, 0); return 0; }   /* closing the window keeps a text being typed */
            if (ev.type == SDL_MOUSEBUTTONDOWN || ev.type == SDL_MOUSEWHEEL || ev.type == SDL_MOUSEMOTION) { int m = lk_ws_mouse(&ev); if (m < 0 && !closing) { closing = 1; tclose = SDL_GetTicks(); } else if (m > 0) redraw = 1; continue; }   /* the mouse works on every part of the page */
            if (ev.type == SDL_WINDOWEVENT) redraw = 1;   /* (also while typing: a resized window stayed black until the next key; review 3) */
            if (lk_ws_typing()) { redraw |= lk_ws_event(&ev); continue; }   /* typing: every key goes to the text, none to the page or the game */
            if (ev.type == SDL_KEYDOWN && !ev.key.repeat) kdown = ev.key.keysym.scancode;
        }
        uint32_t cur = lk_map_pad(), ed = cur & ~prev; prev = cur;
        if ((ed || kdown >= 0) && lk_ws_mshow) { lk_ws_mshow = 0; redraw = 1; }   /* pad / keyboard: the pixel pointer hides until the mouse moves */
        if (!closing) { int r = lk_ws_input(ed, cur, kdown); if (r < 0) { closing = 1; tclose = SDL_GetTicks(); } else if (r) redraw = 1; }
        if (closing) { const Uint8 *ks = SDL_GetKeyboardState(NULL); int anyk = 0; for (int i = 4; i < SDL_NUM_SCANCODES && !anyk; i++) anyk = ks[i]; if ((!cur && !anyk) || SDL_GetTicks() - tclose > 1500) break; }   /* the game must not see the closing press */
        lk_mapmus_pump();   /* the music goes on (LK_MAPMUSIC v1) */
        { static long au = -2; if (au == -2) { const char *e = getenv("LANDSTALKER_WSAUTO"); au = e && *e ? atol(e) : -1; }   /* test aid: after N ms the open workshop writes wsauto.png (LANDSTALKER_SHOT_DIR) and closes itself */
          if (au >= 0 && !closing && !lk_ws_applying && SDL_GetTicks() - t0 >= (Uint32)au) { const char *dir = getenv("LANDSTALKER_SHOT_DIR"); char path[700]; uint32_t *img = lk_ws_buf ? (uint32_t *)malloc((size_t)lk_ws_bw * lk_ws_bh * 4) : NULL;
            if (img) { for (size_t i = 0; i < (size_t)lk_ws_bw * lk_ws_bh; i++) img[i] = 0xFF000000u | (lk_ws_buf[i] & 0xFFFFFFu); snprintf(path, sizeof path, "%s/wsauto.png", dir && *dir ? dir : "shots"); printf("modws: auto shot %s %s (%d x %d)\n", lk_shot_png(path, img, lk_ws_bw, lk_ws_bh, 1) ? "wrote" : "FAILED", path, lk_ws_bw, lk_ws_bh); free(img); }
            printf("modws: auto close after %u ms, audio queued %u bytes\n", SDL_GetTicks() - t0, s_audio_dev > 0 ? SDL_GetQueuedAudioSize(s_audio_dev) : 0u); fflush(stdout); break; } }
        if (redraw) { lk_ws_dirty = 1; lk_disp_present(lk_rm_lastfb); } else SDL_Delay(10);
    }
    { extern void lk_musmod_preview(const char *path, int vol); lk_musmod_preview(NULL, 0); }   /* a listening preview ends with the workshop */
    while (lk_ws_applying) { lk_mapmus_pump(); if (!lk_ws_apply_poll()) SDL_Delay(10); }   /* an Apply still running finishes first (it has a time limit) */
    if (lk_ws_searching) lk_ws_search_on(0);
    SDL_ShowCursor(sysptr);
    lk_ws_open = 0; lk_ws_edmode = 0;
    if (s_audio_dev > 0) SDL_PauseAudioDevice(s_audio_dev, 0);
    s_frame_start = SDL_GetPerformanceCounter();
    { extern void lk_musmod_wsopen(int on); lk_musmod_wsopen(0); }   /* (the game's music again) */
    printf("modws: closed after %.1f s\n", (SDL_GetTicks() - t0) / 1000.0);
    return 1;
}
static void lk_ws_shot(long frame) {   /* test aid LANDSTALKER_WSSHOT (like LANDSTALKER_MAPSHOT) */
    static int on = -1; static const char *ml; if (on < 0) { ml = getenv("LANDSTALKER_WSSHOT"); on = ml && *ml; }   /* test aid: frames at which the Mod Workshop is written as wsshot_FRAME.png */
    if (!on || !lk_shot_wanted(ml, frame)) return;
    int ow = 1280, oh = 800; { const char *z = getenv("LANDSTALKER_OSHOT_SIZE"); if (z) sscanf(z, "%dx%d", &ow, &oh); }
    lk_ws_loadf(&lk_ws_f[0], "ws_galmuri11.dat"); lk_ws_load_data();
    { const char *e = getenv("LANDSTALKER_WSSHOT_TAB"); if (e && *e) { lk_ws_tab = atoi(e); if (lk_ws_tab < 0 || lk_ws_tab > 6) lk_ws_tab = 0; if (lk_ws_tab == 5) lk_re_enter(); } }   /* test aid: workshop tab of the shot (0 music, 1 texts, 2 names, 3 mods, 4 sound effects, 5 rooms, 6 animations) */
    { const char *e = getenv("LANDSTALKER_WSSHOT_FILTER"); if (e && *e) lk_ws_filter = atoi(e) & 3; }   /* test aid: filter of the Texts page (0 all, 1 changed, 2 not translated, 3 refused) */
    { const char *e = getenv("LANDSTALKER_WSSHOT_LANG"); if (e && *e) for (int i = 0; i < lk_ws_nlang; i++) if (!strcmp(lk_ws_langs[i].code, e)) lk_ws_lang = i; }   /* test aid: language code of the Texts page */
    { const char *e = getenv("LANDSTALKER_WSSHOT_SEARCH"); if (e) snprintf(lk_ws_search, sizeof lk_ws_search, "%s", e); }   /* test aid: search text of the Texts page */
    { const char *e = getenv("LANDSTALKER_WSSHOT_SEL"); lk_ws_pick_lang(); lk_ws_build_vis(); if (e && *e) { lk_ws_sel = atoi(e); if (lk_ws_sel >= lk_ws_nvis) lk_ws_sel = lk_ws_nvis - 1; if (lk_ws_sel < 0) lk_ws_sel = 0; } }   /* test aid: selected row of the Texts page */
    { const char *e = getenv("LANDSTALKER_WSSHOT_TYPE"); if (e && *e) { lk_ws_edit_begin(); snprintf(lk_ws_ebuf, sizeof lk_ws_ebuf, "%s", e); lk_ws_ecur = (int)strlen(lk_ws_ebuf);   /* test aid: type this as the own text of the selected row (saved like Enter; LANDSTALKER_WSSHOT_EDIT=1: shot while still typing) */
        const char *k = getenv("LANDSTALKER_WSSHOT_EDIT"); if (!(k && *k == '1')) lk_ws_edit_end(1); } }
    { const char *e = getenv("LANDSTALKER_WSSHOT_ROW"); if (e && *e) { const int r = atoi(e); if (lk_ws_tab == 0) lk_ws_msel = r >= 0 && r < LK_WS_NP ? r : 0; else if (lk_ws_tab == 4) lk_ws_esel = r >= 0 && r < LK_WS_NE ? r : 0; } }   /* test aid: selected row of the Music / Sound effects page */
    { const char *e = getenv("LANDSTALKER_WSSHOT_MSG"); if (e && *e) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", e); lk_ws_msgcol = WS_GREEN; } }   /* test aid: this message (green) on the page, as after 'Saved' / 'Listening' */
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
    assert "LK_MODWS v" not in s, "platform_sdl.c: an older LK_MODWS is in (build.sh starts from clean sources)"
    assert "LK_MAPMUSIC v1" in s, "platform_sdl.c: run patch_mapmusic.py first"
    s = rep(s, "void platform_present_frame(const uint8_t *framebuffer) {\n", module + "void platform_present_frame(const uint8_t *framebuffer) {\n", "present_frame")
    a = "    lk_rm_lastfb = framebuffer; lk_rm_note_frame(); lk_map_shot(s_frame_no);   /* LK_ROOMMAP v13 */\n"
    s = rep(s, a, a + "    lk_ws_shot(s_frame_no);   /* " + VER + " */\n", "map shot")
    a = "    lk_map_draw(ow, oh);   /* LK_ROOMMAP v13 */\n"
    s = rep(s, a, a + "    lk_sc_veildraw(&r, sw, ow, oh);   /* " + VER + " */\n    lk_ws_draw(ow, oh);   /* " + VER + " */\n", "map draw")
    a = "static void lk_map_draw(int ow, int oh);   /* LK_ROOMMAP v13 */\n"
    s = rep(s, a, a + "static void lk_sc_veildraw(const lk_rect *r, int sw, int ow, int oh); static void lk_ws_draw(int ow, int oh); static void lk_ws_shot(long frame);   /* " + VER + " */\n", "map draw decl")
    a = "    if (lk_rm_req) { lk_rm_req = 0; if (!lk_map_modal()) return false; }   /* LK_ROOMMAP v13: the map button was pressed */\n"
    s = rep(s, a, a + "    { static long wo = -2; static int wed; if (wo == -2) { const char *e = getenv(\"LANDSTALKER_WSOPEN\"); wo = e && *e ? atol(e) : -1; wed = e && strchr(e, 'e'); } if (wo >= 0 && s_frame_no >= wo) { wo = -1; lk_ws_req = 1; if (wed) lk_ws_want_rooms = 1; } }   /* test aid: opens the Mod Workshop at frame N (Windows / Wine job tests) */\n"
                       "    { static long eo = -2; if (eo == -2) { const char *e = getenv(\"LANDSTALKER_EDOPEN\"); eo = e && *e ? atol(e) : -1; } if (eo >= 0 && s_frame_no >= eo) { eo = -1; platform_request_editor(); } }   /* test aid: opens the room editor page at frame N */\n"
                       "    if (lk_ws_req) { lk_ws_req = 0; if (!lk_ws_modal()) return false; }   /* " + VER + ": F8 with LANDSTALKER_WSTEST=1 */\n", "map req")
    a = "        if (ev.type == SDL_KEYDOWN && ev.key.keysym.sym == SDLK_F6) platform_display_cycle_dither();\n"
    s = rep(s, a, a + "        if (ev.type == SDL_KEYDOWN && ev.key.keysym.sym == SDLK_F8 && !ev.key.repeat && lk_ws_test()) lk_ws_req = 1;   /* " + VER + " */\n", "F6 key")
    a = "static volatile int lk_rm_req;   /* LK_ROOMMAP v13 (defined with the map code below) */\n"
    s = rep(s, a, a + "static volatile int lk_ws_req; static int lk_ws_test(void); static int lk_ws_modal(void); void platform_request_editor(void);   /* " + VER + " (defined below) */\n", "rm_req decl")
    s = s.replace("static volatile int lk_ws_req;\ntypedef struct { const char *lang;", "typedef struct { const char *lang;", 1)
    open(p, "w").write(s); print("platform_sdl.c patched:", VER)

p = os.path.join(root, "src/func_table.c"); s = open(p).read()
if VER in s: print("func_table.c already patched:", VER)
else:
    a = "const char *lk_lang_tr(const char *en) {"
    s = rep(s, a, "void lk_lang_reload(void) { lk_lg_apply(lk_lg_sel); }   /* " + VER + ": the Mod Workshop's Apply: the running language again from its (rebuilt) file */\n" + a, "lk_lang_reload")
    s = rep(s, a, "const char *lk_lang_curcode(void) { return lk_lg_on && lk_lg_sel >= 0 && lk_lg_sel < lk_lg_nlang ? lk_lg_codes[lk_lg_sel] : \"en\"; }   /* " + VER + ": the code of the game's language (the Mod Workshop) */\n" + a, "lk_lang_tr")
    open(p, "w").write(s); print("func_table.c patched:", VER)

# v20: the workshop's confirm / back / second action = the game's buttons (input.c lk_ws_pad3: Mega Drive C / B / A as bound; user 2026-12-02: on the Deck
# the game goes back with A, the workshop went back with B)
p = os.path.join(root, "src/input.c"); s = open(p).read()
if VER in s: print("input.c already patched:", VER)
else:
    a = "uint16_t recomp_input_read_pad(int port) {"
    s = rep(s, a, "uint32_t lk_ws_pad3(char lab[4][8]) {   /* " + VER + ": the Mod Workshop's (and the shader bar's) roles on the game's bindings: bit 0 = confirm = the pad button of Action (Mega Drive A; Action 2 when\n"
              "   Action has none) (user 2026-12-10: 'die Bestaetigen-Taste, die ich im Spiel verwende' = X on the Deck), bit 1 = back = Jump (MD B), bit 2 = second action = the first face button Y / X / B / A none of\n"
              "   them uses, bit 3 = third action = the next one (Deck default: Y second, B third; was L3, which did not react for the user), else R2; bit 4 = R2 (listen on the music / sound pages); lab = the pad caps of bits 0..3 */\n"
              "    extern void lk_pad_kick(void); uint32_t m = 0; int c[4] = { 0, 0, 0, 0 }; static const int face[4] = { LKP(SDL_CONTROLLER_BUTTON_Y), LKP(SDL_CONTROLLER_BUTTON_X), LKP(SDL_CONTROLLER_BUTTON_B), LKP(SDL_CONTROLLER_BUTTON_A) };\n"
              "    lk_bind_init(); lk_pad_kick(); if (!lk_pt_run) SDL_GameControllerUpdate();\n"
              "    c[0] = lk_bind_pad[LK_BA] ? lk_bind_pad[LK_BA] : lk_bind_pad[LK_BC]; c[1] = lk_bind_pad[LK_BB];\n"
              "    for (int k = 0; !c[2] && k < 4; k++) if (face[k] != c[0] && face[k] != c[1]) c[2] = face[k];\n"
              "    for (int k = 0; !c[3] && k < 4; k++) if (face[k] != c[0] && face[k] != c[1] && face[k] != c[2]) c[3] = face[k];\n"
              "    if (!c[3]) c[3] = LK_PT_R;\n"
              "    for (int i = 0; i < 4; i++) { if (c[i] && lk_pad_code_down(lk_pads, c[i])) m |= 1u << i; if (lab) lk_bind_padlabel(c[i], lab[i], 8); }\n"
              "    if (lk_pad_code_down(lk_pads, LK_PT_R)) m |= 16u;\n"
              "    return m;\n}\n" + a, "input.c read_pad")
    open(p, "w").write(s); print("input.c patched:", VER)

# v10: core/lk_spawn.c = running the helper programs (Linux / Windows), compiled on its own (windows.h stays out of platform_sdl.c)
import shutil
gp = os.path.join(root, "ext", "Genesis-Plus-GX", "core")
shutil.copyfile(os.path.join(HERE, "modws", "lk_spawn.c"), os.path.join(gp, "lk_spawn.c"))
cm = os.path.join(root, "CMakeLists.txt"); t = open(cm).read()
if "lk_spawn.c" not in t:
    assert t.count("${GPGX_DIR}/vdp_render.c") == 1, "genrecomp CMakeLists layout changed"
    open(cm, "w").write(t.replace("${GPGX_DIR}/vdp_render.c", "${GPGX_DIR}/vdp_render.c\n    ${GPGX_DIR}/lk_spawn.c", 1)); print("CMakeLists.txt patched:", VER, "(lk_spawn.c)")

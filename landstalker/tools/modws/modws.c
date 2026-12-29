/* ---- Mod Workshop pages (tools/modws/modws.c, put into platform_sdl.c by tools/patch_modws.py; docs/MOD_WORKSHOP_PLAN.md) ----
   Layout of the mock-ups v1 (~/Project-Friday-Test/Mockups/mod_menue, user: "Das sieht gut aus"): logical pixels (640 x 400 at 1280 x 800),
   drawn at the whole-number scale lk_ws_sc; Galmuri 11 for every letter (user 2026-12-02).  Data: <exe dir>/lang/modws.dat (tools/modwsdata.py,
   written at every start from the player's ROM + lang files + mods; local only).  Nothing here touches the game state. */
#include <dirent.h>   /* (MinGW has both on Windows) */
#include <strings.h>
extern int lk_file_replace(const char *from, const char *to);   /* core/lk_spawn.c: rename over an existing file (Windows too) */
static int lk_ws_sc = 2, lk_ws_LW = 640, lk_ws_LH = 400;
#define WS_GOLD 0xFFF0C448u
#define WS_HI   0xFF6842B2u
#define WS_PUR  0xFF442288u
#define WS_DARK 0xFF261254u
#define WS_WHITE 0xFFF0F0F0u
#define WS_GREY 0xFFCCC6E2u
#define WS_DIMG 0xFF9C94BCu
#define WS_EDGE 0xFF5A5662u
#define WS_GREEN 0xFF80DC88u
#define WS_RED  0xFFF06860u

/* ---------- data (modws.dat) ---------- */
typedef struct { const char *blk, *key, *cur, *mod, *orig; short lang; unsigned char refused; } lk_ws_row_t;   /* orig: the English original, looked up once (lk_ws_orig) */
typedef struct { const char *code, *name; int r0, r1; } lk_ws_lang_t;
typedef struct { char t; const char *a, *b, *c; } lk_ws_kv_t;   /* U / E / F / M / C lines */
static char *lk_ws_dbuf; static lk_ws_row_t *lk_ws_rows; static int lk_ws_nrows; static lk_ws_lang_t lk_ws_langs[24]; static int lk_ws_nlang;
static lk_ws_kv_t *lk_ws_kv; static int lk_ws_nkv; static int lk_ws_dstate;   /* 0 not tried, 1 ok, -1 missing */
static const char *lk_ws_modsdir = "";   /* the mods folder (P line of modws.dat) */
static int lk_ws_sw_music = 1, lk_ws_sw_texts = 1, lk_ws_sw_tex = 1;
#define LK_WS_NAN 16
static int lk_ws_sw_anim[LK_WS_NAN] = { 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1 };   /* the Animations page switches, one per animation of lk_an_cat (S anim:<id> lines; <mods>/switches.json "animations") */
extern int lk_an_count(void); extern const char *lk_an_id(int i); extern const char *lk_an_name(int i); extern void lk_an_layout(int i, int *rows, int *cols, int *fw, int *fh);
extern const uint8_t *lk_an_sheet(int i, const uint8_t **rgb); extern void lk_an_enable(int i, int on);   /* (tools/patch_animmod.py) */   /* (tex: texture mods, LK_TEXMOD v2 2026-12-13) */   /* the Mods page switches (S lines; <mods>/switches.json, tools/modlayer.py switches) */
static const char *lk_ws_py = "", *lk_ws_tools = "", *lk_ws_rom = "", *lk_ws_src = "", *lk_ws_out = "";   /* B line: how Apply runs tools/langbuild.py */

static void lk_ws_unesc(char *s) {   /* \n \t \\ in place */
    char *d = s; for (; *s; s++) { if (*s == '\\' && s[1]) { s++; *d++ = *s == 'n' ? '\n' : *s == 't' ? '\t' : *s; } else *d++ = *s; } *d = 0;
}
static int lk_ws_split(char *l, char **f, int max) { int n = 0; f[n++] = l; for (char *p = l; *p && n < max; p++) if (*p == '\t') { *p = 0; f[n++] = p + 1; } for (int i = 0; i < n; i++) lk_ws_unesc(f[i]); return n; }
static void lk_ws_load_data(void) {
    if (lk_ws_dstate) return;
    lk_ws_dstate = -1;
    char p[1000]; FILE *fp = NULL; long n;
    for (int k = 0; k < 3 && !fp; k++) {
        const char *e = getenv("LANDSTALKER_WSDATA");   /* test aid: path of modws.dat (default <exe dir>/lang/modws.dat, then <exe dir>/../build/lang/modws.dat) */
        if (k == 0) { if (!(e && *e)) continue; snprintf(p, sizeof p, "%s", e); }
        else { char *b = SDL_GetBasePath(); snprintf(p, sizeof p, k == 1 ? "%slang/modws.dat" : "%s../build/lang/modws.dat", b ? b : "./"); if (b) SDL_free(b); }
        fp = fopen(p, "rb");
    }
    if (!fp) { printf("modws: modws.dat missing (tools/modwsdata.py writes it at the start)\n"); return; }
    fseek(fp, 0, SEEK_END); n = ftell(fp); fseek(fp, 0, SEEK_SET);
    if (n < 6 || n > (64L << 20) || !(lk_ws_dbuf = (char *)malloc((size_t)n + 1)) || fread(lk_ws_dbuf, 1, (size_t)n, fp) != (size_t)n) { fclose(fp); free(lk_ws_dbuf); lk_ws_dbuf = NULL; printf("modws: %s unreadable\n", p); return; }
    fclose(fp); lk_ws_dbuf[n] = 0;
    if (strncmp(lk_ws_dbuf, "PFWS1", 5)) { printf("modws: %s: unknown format\n", p); return; }
    int nl = 0; for (long i = 0; i < n; i++) nl += lk_ws_dbuf[i] == '\n';
    lk_ws_rows = (lk_ws_row_t *)calloc((size_t)nl + 1, sizeof *lk_ws_rows); lk_ws_kv = (lk_ws_kv_t *)calloc((size_t)nl + 1, sizeof *lk_ws_kv);
    if (!lk_ws_rows || !lk_ws_kv) return;
    char *l = lk_ws_dbuf;
    while (l && *l) {
        char *nx = strchr(l, '\n'); if (nx) *nx++ = 0;
        { size_t L = strlen(l); if (L && l[L - 1] == '\r') l[L - 1] = 0; }   /* a file written with Windows line ends: the '\r' made every last field wrong (mods folder = 'Could not save!', every row an own text) */
        char *f[6]; int nf = lk_ws_split(l, f, 6); char t = f[0][0];
        if (f[0][1] == 0) {
            if (t == 'P' && nf >= 2) lk_ws_modsdir = f[1];
            else if (t == 'S' && nf >= 3) { if (!strcmp(f[1], "music")) lk_ws_sw_music = atoi(f[2]) != 0; else if (!strcmp(f[1], "texts")) lk_ws_sw_texts = atoi(f[2]) != 0; else if (!strcmp(f[1], "textures")) lk_ws_sw_tex = atoi(f[2]) != 0;
                else if (!strncmp(f[1], "anim:", 5)) { for (int i = 0; i < lk_an_count() && i < LK_WS_NAN; i++) if (!strcmp(f[1] + 5, lk_an_id(i))) lk_ws_sw_anim[i] = atoi(f[2]) != 0; } }
            else if (t == 'B' && nf >= 6) { lk_ws_py = f[1]; lk_ws_tools = f[2]; lk_ws_rom = f[3]; lk_ws_src = f[4]; lk_ws_out = f[5]; }
            else if (t == 'L' && nf >= 3 && lk_ws_nlang < 24) { lk_ws_lang_t *g = &lk_ws_langs[lk_ws_nlang++]; g->code = f[1]; g->name = f[2]; g->r0 = g->r1 = lk_ws_nrows; }
            else if (t == 'R' && nf >= 5 && lk_ws_nlang) { lk_ws_row_t *r = &lk_ws_rows[lk_ws_nrows++]; r->blk = f[1]; r->key = f[2]; r->cur = f[3]; r->mod = f[4]; r->lang = (short)(lk_ws_nlang - 1); lk_ws_langs[lk_ws_nlang - 1].r1 = lk_ws_nrows; }
            else if (t == 'X' && nf >= 3 && lk_ws_nlang) { lk_ws_lang_t *g = &lk_ws_langs[lk_ws_nlang - 1]; for (int i = g->r0; i < g->r1; i++) if (!strcmp(lk_ws_rows[i].key, f[2]) && !strcmp(lk_ws_rows[i].blk, f[1])) lk_ws_rows[i].refused = 1; }
            else if (((t == 'U' || t == 'T') && nf >= 4) || ((t == 'E' || t == 'F' || t == 'M' || t == 'C') && nf >= 3)) { lk_ws_kv_t *k = &lk_ws_kv[lk_ws_nkv++]; k->t = t; k->a = f[1]; k->b = f[2]; k->c = nf > 3 ? f[3] : ""; }
        }
        l = nx;
    }
    lk_ws_dstate = 1;
    printf("modws: %s: %d languages, %d texts\n", p, lk_ws_nlang, lk_ws_nrows);
}
static const char *lk_ws_curcode(void) { extern const char *lk_lang_curcode(void); const char *c = lk_lang_curcode(); return c && *c ? c : "en"; }
static const char *lk_ws_hero(void) {   /* the hero's name as the game prints it (2026-12-18, user: never a fixed 'Nigel'): Options > Names = Japanese -> the original (Ryle, modws.dat C line),
                                           else the game language's name (Niels in German), the player's own name of the Names page first; Japanese = the Japanese ROM's ライル */
    extern int lk_names_get(void); static char b[64]; const char *t = NULL, *c = lk_ws_curcode();
    if (lk_names_get()) { for (int i = 0; i < lk_ws_nkv && !t; i++) if (lk_ws_kv[i].t == 'C' && !strcmp(lk_ws_kv[i].a, "nigel") && lk_ws_kv[i].c && *lk_ws_kv[i].c) t = lk_ws_kv[i].c; }
    else for (int L = 0; L < lk_ws_nlang && !t; L++) { if (strcmp(lk_ws_langs[L].code, c)) continue;
        for (int i = lk_ws_langs[L].r0; i < lk_ws_langs[L].r1; i++) { const lk_ws_row_t *r = &lk_ws_rows[i]; if (!strcmp(r->blk, "charnames") && !strcmp(r->key, "nigel")) { t = *r->mod ? r->mod : *r->cur ? r->cur : NULL; break; } } }
    if ((!t || !*t) && !strcmp(c, "ja")) t = "\xE3\x83\xA9\xE3\x82\xA4\xE3\x83\xAB";
    snprintf(b, sizeof b, "%s", t && *t ? t : "Nigel"); return b; }
static const char *lk_ws_tr0(const char *en) {   /* the workshop's own words in the game's language (tools/modws/ui.json), else English */
    const char *c = lk_ws_curcode();
    for (int i = 0; i < lk_ws_nkv; i++) if (lk_ws_kv[i].t == 'U' && !strcmp(lk_ws_kv[i].a, c) && !strcmp(lk_ws_kv[i].b, en)) return lk_ws_kv[i].c;
    for (int i = 0; i < lk_ws_nkv; i++) if (lk_ws_kv[i].t == 'T' && !strcmp(lk_ws_kv[i].a, c) && !strcmp(lk_ws_kv[i].b, en)) return lk_ws_kv[i].c;   /* (2026-12-10) the options menu words (tools/modwsdata.py T lines, UTF-8) */
    return en;
}
static const char *lk_ws_tr(const char *en) {   /* (2026-12-18) + '{hero}' in a text = the hero's name (lk_ws_hero); 8 rotating buffers */
    const char *t = lk_ws_tr0(en), *p = strstr(t, "{hero}"); static char buf[8][640]; static int k; char *o; size_t n = 0;
    if (!p) return t; o = buf[k = (k + 1) & 7];
    while (*t && n + 1 < sizeof buf[0]) { if (!strncmp(t, "{hero}", 6)) { const char *h = lk_ws_hero(); while (*h && n + 1 < sizeof buf[0]) o[n++] = *h++; t += 6; } else o[n++] = *t++; }
    o[n] = 0; return o; }
extern uint32_t lk_ws_pad3(char lab[4][8]);   /* input.c (LK_MODWS v20): confirm / back / second action on the game's bindings */
static uint32_t lk_ws_vprev;
extern int lk_input_kb(void);   /* input.c (LK_KEYS v2): 1 = the player used the keyboard last */
static const char *lk_ws_kcap(const char *k);   /* below: the keyboard key of a footer role on the current page */
static const char *lk_ws_cap(const char *k) {   /* a footer cap: the roles 'A' (confirm), 'B' (back), 'X' (second action), 'Y' (reset) shown as the real pad buttons (input.c lk_ws_pad3) */
    if (lk_input_kb()) return lk_ws_kcap(k);   /* GitHub #35: keyboard players saw only pad letters; now the keys that really work on this page */
    static char lab[4][8]; const int i = !strcmp(k, "A") ? 0 : !strcmp(k, "B") ? 1 : !strcmp(k, "X") ? 2 : !strcmp(k, "Y") ? 3 : -1;
    if (i < 0) return k; lk_ws_pad3(lab); return lab[i][0] && strcmp(lab[i], "-") ? lab[i] : k;
}
static const char *lk_ws_trk(const char *en) {   /* lk_ws_tr + the caps: [A] / [B] / [X] in a text = the real buttons of these roles */
    static char out[2][400]; static int w; char *o = out[w ^= 1]; const char *t = lk_ws_tr(en); int n = 0;
    while (*t && n < 390) { if (t[0] == '[' && (t[1] == 'A' || t[1] == 'B' || t[1] == 'X') && t[2] == ']') { const char k[2] = { t[1], 0 }; n += snprintf(o + n, 400 - (size_t)n, "%s", lk_ws_cap(k)); t += 3; }
        else if (!strncmp(t, "[R2]", 4)) { n += snprintf(o + n, 400 - (size_t)n, "%s", lk_ws_cap("R2")); t += 4; } else o[n++] = *t++; }   /* [R2] = listen on the music / sound pages (2026-12-10) */
    o[n < 400 ? n : 399] = 0; return o;
}
static const char *lk_ws_orig_find(const lk_ws_row_t *r);
static const char *lk_ws_orig(const lk_ws_row_t *r) { if (!r->orig) ((lk_ws_row_t *)r)->orig = lk_ws_orig_find(r); return r->orig; }   /* cached: the search asks it for every row at every typed letter (was a scan of all lines each time) */
static int lk_ws_sub(const char *b) { return !strcmp(b, "ending_jp") || !strcmp(b, "items_jp") || !strcmp(b, "items_jp_names"); }   /* (2026-12-10) sub-blocks: Ending = Original, Items = Japanese (tools/modlayer.py NESTED) */
static int lk_ws_strlike(const char *b) { return !strcmp(b, "strings") || !strcmp(b, "ending_jp") || !strcmp(b, "items_jp"); }   /* dialogue lines (codes, text box preview, line code) */
static const char *lk_ws_orig_find(const lk_ws_row_t *r) {   /* the English original of a row ("" unknown) */
    char t = !strcmp(r->blk, "friday") ? 'F' : !strcmp(r->blk, "map_areas") ? 'M' : !strcmp(r->blk, "charnames") ? 'C' : !strcmp(r->blk, "ui_text") ? 0 : 'E';
    char sk[96]; const char *k = r->key;
    if (!t) return r->key;
    if (lk_ws_sub(r->blk)) { snprintf(sk, sizeof sk, "%s/%s", r->blk, r->key); k = sk; }   /* the sub-blocks' originals: key 'block/id' (tools/modwsdata.py) */
    for (int i = 0; i < lk_ws_nkv; i++) if (lk_ws_kv[i].t == t && !strcmp(lk_ws_kv[i].a, k)) return lk_ws_kv[i].b;
    return "";
}

/* ---------- page state ---------- */
static int lk_ws_tab = 1, lk_ws_lang = -1, lk_ws_filter, lk_ws_sel, lk_ws_top;   /* tab 0 music, 1 texts, 2 names, 3 mods, 4 sound effects (shown second: lk_ws_order) */
static int *lk_ws_vis, lk_ws_nvis, lk_ws_vlang = -2, lk_ws_vfilter = -1, lk_ws_vtab = -1;
extern void lk_musmod_preview(const char *path, int vol); extern int lk_musmod_previewing(void);
#define LK_WS_LIST() (lk_ws_tab == 1 || lk_ws_tab == 2)   /* the Texts and the Names page share the list code */
static int lk_ws_tsel[7], lk_ws_ttop[7]; static int lk_ws_nsongs = -1;   /* (songs: -1 = look into the music folder again; every opening and every visit of the Music page) */
static const int lk_ws_order_an[7] = { 3, 0, 4, 6, 1, 2, 5 }, lk_ws_order_no[7] = { 3, 0, 4, 1, 2, 5, 6 };
static int lk_ws_anon(void) { static int a = -1; if (a < 0) { const char *e = getenv("LANDSTALKER_ANIMMODS"); a = e && *e && strcmp(e, "0"); } return a; }   /* the Animations tab is hidden unless LANDSTALKER_ANIMMODS is set (user 2026-12-17: hide it for now) */
#define lk_ws_order (lk_ws_anon() ? lk_ws_order_an : lk_ws_order_no)   /* the tab bar: Mods (leftmost, user 2026-12-09), Music, Sound effects, Animations, Texts, Names, Rooms (user 2026-12-04: effects beside Music; room editor 2026-12-09; Animations 2026-12-17) */
static int re_retry(void); static int lk_re_back(void); static void lk_re_page(void); static int lk_re_input(uint32_t ed, uint32_t cur, int kdown, uint32_t ve); static int lk_re_mouse(const SDL_Event *ev); static void lk_re_enter(void);   /* tools/modws/roomed.c (appended) */
static int lk_ws_edmode;   /* v35: the room editor on its own page (Options > Room Editor): no tab bar, the page is the editor only */
static int lk_ws_ntab(void) { static int n; if (!n) { const char *e = getenv("LANDSTALKER_ROOMEDIT"); n = (e && *e == '1' ? 7 : 6) - !lk_ws_anon(); } return n; }   /* the Rooms tab is gone from the workshop (user 2026-12-12: the room editor is its own Options row); LANDSTALKER_ROOMEDIT=1 shows it again (test aid) */
static int lk_ws_tabpos(int t) { for (int i = 0; i < 7; i++) if (lk_ws_order[i] == t) return i; return 0; }
static int lk_ws_dd; static void lk_ws_set_tab(int t) { lk_ws_dd = 0; if (t != lk_ws_tab && lk_musmod_previewing()) lk_musmod_preview(NULL, 0); lk_ws_tsel[lk_ws_tab] = lk_ws_sel; lk_ws_ttop[lk_ws_tab] = lk_ws_top; lk_ws_tab = t >= 0 && t < 7 ? t : 0; if (lk_ws_tab == 5) lk_re_enter(); if (lk_ws_tab == 0 || lk_ws_tab == 4) lk_ws_nsongs = -1;   /* (the Sound effects page lists <mods>/sounds in the same table) */ lk_ws_sel = lk_ws_tsel[lk_ws_tab]; lk_ws_top = lk_ws_ttop[lk_ws_tab]; }
static char lk_ws_search[128], lk_ws_vsearch[128] = "\x01"; static int lk_ws_searching;   /* the search text (case-insensitive for A..Z) and whether it is being typed */
static void lk_ws_pick_lang(void) {
    if (lk_ws_lang >= 0 && lk_ws_lang < lk_ws_nlang) return;
    const char *c = lk_ws_curcode(); lk_ws_lang = 0;
    for (int i = 0; i < lk_ws_nlang; i++) if (!strcmp(lk_ws_langs[i].code, c)) lk_ws_lang = i;   /* the game's language; English -> the first one */
}
static int lk_ws_has(const char *hay, const char *nd) {   /* substring, A..Z case-insensitive */
    if (!*nd) return 1;
    for (; *hay; hay++) { const char *a = hay, *b = nd; while (*a && *b) { char x = *a, y = *b; if (x >= 'A' && x <= 'Z') x += 32; if (y >= 'A' && y <= 'Z') y += 32; if (x != y) break; a++; b++; } if (!*b) return 1; }
    return 0;
}
static const char *lk_ws_orig(const lk_ws_row_t *r);
static size_t lk_ws_ulen(const char *t);
static void lk_ws_build_vis(void) {   /* the rows of the Texts page for this language and filter */
    if (lk_ws_vlang == lk_ws_lang && lk_ws_vfilter == lk_ws_filter && lk_ws_vtab == lk_ws_tab && lk_ws_vis && !strcmp(lk_ws_vsearch, lk_ws_search)) return;
    free(lk_ws_vis); lk_ws_vis = NULL; lk_ws_nvis = 0; lk_ws_vlang = lk_ws_lang; lk_ws_vfilter = lk_ws_filter; lk_ws_vtab = lk_ws_tab; snprintf(lk_ws_vsearch, sizeof lk_ws_vsearch, "%s", lk_ws_search);
    if (lk_ws_lang < 0 || lk_ws_lang >= lk_ws_nlang) return;
    const lk_ws_lang_t *g = &lk_ws_langs[lk_ws_lang];
    lk_ws_vis = (int *)malloc(sizeof(int) * (size_t)(g->r1 - g->r0 + 1)); if (!lk_ws_vis) return;
    static const char *const order_t[] = { "strings", "ending_jp", "items_jp", "item_dialog", "map_areas", "ui_text", "friday" }, *const order_n[] = { "charnames", "names", "items_jp_names" };   /* Texts: dialogue first (mock-ups); Names: the main characters, then the name table */
    const char *const *order = lk_ws_tab == 2 ? order_n : order_t; const int nord = lk_ws_tab == 2 ? 3 : 7;
    for (int b = 0; b < nord; b++)
        for (int i = g->r0; i < g->r1; i++) { const lk_ws_row_t *r = &lk_ws_rows[i];
            if (strcmp(r->blk, order[b])) continue;
            if (lk_ws_filter == 1 && !*r->mod) continue;
            if (lk_ws_filter == 2 && *r->cur) continue;
            if (lk_ws_filter == 3 && !r->refused) continue;
            if (lk_ws_search[0] && !lk_ws_has(r->key, lk_ws_search) && !lk_ws_has(r->cur, lk_ws_search) && !lk_ws_has(r->mod, lk_ws_search) && !lk_ws_has(lk_ws_orig(r), lk_ws_search)) continue;
            lk_ws_vis[lk_ws_nvis++] = i; }
    if (lk_ws_sel >= lk_ws_nvis) lk_ws_sel = lk_ws_nvis ? lk_ws_nvis - 1 : 0;
    if (lk_ws_sel < 0) lk_ws_sel = 0;
}


/* ---------- editing: the player's own text (typed with a keyboard; SDL text input = umlauts, Korean / Japanese input methods) ---------- */
static short lk_ws_ex[2050], lk_ws_el[2050]; static int lk_ws_ebx, lk_ws_eby, lk_ws_etop, lk_ws_emaxl;   /* (defined with ws_edit_draw below) */
static void lk_ws_edit_click(int mx, int my);
static int lk_ws_editing, lk_ws_ecur; static char lk_ws_ebuf[2048], lk_ws_eorig[2048]; static char lk_ws_msg[200]; static uint32_t lk_ws_msgcol;
static void lk_ws_jstr(FILE *f, const char *t) {   /* a JSON string */
    fputc('"', f);
    for (const unsigned char *p = (const unsigned char *)t; *p; p++) {
        if (*p == '"' || *p == '\\') { fputc('\\', f); fputc(*p, f); } else if (*p == '\n') fputs("\\n", f); else if (*p == '\t') fputs("\\t", f); else if (*p < 0x20) fprintf(f, "\\u%04x", *p); else fputc(*p, f);
    }
    fputc('"', f);
}
static int lk_ws_save_lang(int li) {   /* writes <mods>/lang/<code>.json from every own text of the language (the same file the HTML page writes; temporary file, then rename) */
    const lk_ws_lang_t *g = &lk_ws_langs[li]; char dir[1000], path[1100], tmp[1120], bak[1120]; FILE *f;
    if (!*lk_ws_modsdir) return 0;
    snprintf(dir, sizeof dir, "%s/lang", lk_ws_modsdir);
#ifdef _WIN32
    _mkdir(lk_ws_modsdir); _mkdir(dir);
#else
    mkdir(lk_ws_modsdir, 0755); mkdir(dir, 0755);
#endif
    snprintf(path, sizeof path, "%s/%s.json", dir, g->code); snprintf(tmp, sizeof tmp, "%s.tmp", path); snprintf(bak, sizeof bak, "%s.before-workshop", path);
    { FILE *o = fopen(path, "rb"), *b = o ? fopen(bak, "rb") : NULL; if (b) fclose(b); else if (o) { FILE *w = fopen(bak, "wb"); char buf[8192]; size_t n; if (w) { while ((n = fread(buf, 1, sizeof buf, o)) > 0) fwrite(buf, 1, n, w); fclose(w); } } if (o) fclose(o); }   /* the file as it was before the workshop first wrote it: kept once */
    if (!(f = fopen(tmp, "wb"))) return 0;
    fprintf(f, "{\n \"meta\": {\"code\": "); lk_ws_jstr(f, g->code); fprintf(f, ", \"format\": 1, \"by\": \"Mod Workshop (game)\"}");
    static const char *const blocks[] = { "strings", "names", "item_dialog", "map_areas", "ui_text", "friday", "charnames", "ending_jp", "items_jp", "items_jp_names" };
    for (int b = 0; b < 10; b++) {
        int first = 1;
        for (int i = g->r0; i < g->r1; i++) { const lk_ws_row_t *r = &lk_ws_rows[i]; if (!*r->mod || strcmp(r->blk, blocks[b])) continue;
            fprintf(f, first ? ",\n " : ",\n  "); if (first) { lk_ws_jstr(f, blocks[b]); fprintf(f, ": {\n  "); first = 0; }
            lk_ws_jstr(f, r->key); fprintf(f, ": "); lk_ws_jstr(f, r->mod); }
        if (!first) fprintf(f, "\n }");
    }
    fprintf(f, "\n}\n");
    if (fclose(f)) { remove(tmp); return 0; }
    if (lk_file_replace(tmp, path)) { remove(tmp); return 0; }
    printf("modws: saved %s\n", path); return 1;
}
static int lk_ws_pending[24], lk_ws_gen[24], lk_ws_apgen;   /* languages with own texts saved since the last Apply; gen = saves per language (an edit during a running Apply keeps 'Not applied yet') */
static void lk_ws_set_mod(lk_ws_row_t *r, const char *t) {   /* the row's own text (the old one may live in the data buffer: never freed) */
    r->mod = *t ? strdup(t) : ""; lk_ws_pending[r->lang] = 1; lk_ws_gen[r->lang]++; lk_ws_vfilter = -1;   /* the list again (filter 'Changed': a text set back by editing stayed in it; review 3) */
    if (!r->mod) r->mod = "";
    int ok = lk_ws_save_lang(r->lang);
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(ok ? "Saved. START applies it now." : "Could not save!")); lk_ws_msgcol = ok ? WS_GREEN : WS_RED;
}
static lk_ws_row_t *lk_ws_selrow(void) { return lk_ws_nvis && lk_ws_sel < lk_ws_nvis ? &lk_ws_rows[lk_ws_vis[lk_ws_sel]] : NULL; }

/* layout codes (langbuild.py LAYOUT) and {=name} codes may be typed / deleted freely; every other code ({Item}, {ContinuePrompt}, ..) is
   protected: the cursor steps over it, Backspace / Delete refuse it, and a text whose protected codes differ from the original is not saved
   (langbuild refuses it: 'codes differ from the English text'). */
static int lk_ws_is_layout(const char *k, int n) {
    static const char *const L[] = { "NewLine", "SoftNewLine", "Pause1s", "Pause1sOrInput", "Pause1_5sOrInput", "Pause2sOrInput", "BreakSpace", "BreakPoint", "Hyphen" };
    if (n > 0 && k[0] == '=') return 1;
    for (int i = 0; i < 9; i++) if ((int)strlen(L[i]) == n && !strncmp(L[i], k, (size_t)n)) return 1;
    return 0;
}
static int lk_ws_tok_end(const char *s, int i) { if (s[i] != '{') return -1; int j = i + 1; while (s[j] && s[j] != '}' && s[j] != '{' && s[j] != '\n') j++; return s[j] == '}' ? j + 1 : -1; }   /* end of a code starting at i */
static int lk_ws_tok_start(const char *s, int i) { if (i <= 0 || s[i - 1] != '}') return -1; int j = i - 2; while (j >= 0 && s[j] != '{' && s[j] != '}' && s[j] != '\n') j--; return j >= 0 && s[j] == '{' ? j : -1; }   /* start of a code ending at i */
/* (only a real {Name} counts: a stray brace from a paste spanned up to the next code, which made Backspace refuse and the cursor jump over plain text; review 2026-12-02) */
static int lk_ws_protected(const char *s, int a, int b) { return !lk_ws_is_layout(s + a + 1, b - a - 2); }
static void lk_ws_codes(const char *t, char *out, int n) {   /* the protected codes of a text, sorted, as one string (for the comparison) */
    char list[64][40]; int k = 0; out[0] = 0;
    for (const char *p = t; (p = strchr(p, '{')) != NULL && k < 64; ) { const char *e = strchr(p, '}'); if (!e) break; int L = (int)(e - p - 1);
        if (!lk_ws_is_layout(p + 1, L)) snprintf(list[k++], 40, "%.*s", L < 39 ? L : 39, p + 1); p = e + 1; }
    for (int i = 1; i < k; i++) for (int j = i; j > 0 && strcmp(list[j - 1], list[j]) > 0; j--) { char t2[40]; memcpy(t2, list[j], 40); memcpy(list[j], list[j - 1], 40); memcpy(list[j - 1], t2, 40); }
    for (int i = 0, o = 0; i < k; i++) { const int L = (int)strlen(list[i]); if (o + L + 2 > n) break; memcpy(out + o, list[i], (size_t)L); o += L; out[o++] = ','; out[o] = 0; }   /* (bounded: a pasted text with many codes overflowed it; review 2026-12-02) */
}
static int lk_ws_replace_all(char *buf, int cap, const char *a, const char *b) {   /* in place, every a -> b; 0 = the result did not fit (cut) */
    char tmp[8192]; int o = 0, cut = 0; const int la = (int)strlen(a), lb = (int)strlen(b); const char *p = buf;
    while (*p) { if (o >= (int)sizeof tmp - 1) { cut = 1; break; } if (!strncmp(p, a, (size_t)la)) { if (o + lb >= (int)sizeof tmp - 1) { cut = 1; break; } memcpy(tmp + o, b, (size_t)lb); o += lb; p += la; } else tmp[o++] = *p++; }
    tmp[o] = 0; if (o >= cap) cut = 1; snprintf(buf, (size_t)cap, "%s", tmp);
    return !cut;   /* (a long pasted text with many line breaks: each became 13 bytes of {SoftNewLine} and the end was cut off silently; review 3, 2026-12-02) */
}
static const char *lk_ws_nl_code(const lk_ws_row_t *r) { return !strcmp(r->blk, "friday") || (lk_ws_strlike(r->blk) && !strcmp(lk_ws_langs[r->lang].code, "ja")) ? "|" : lk_ws_strlike(r->blk) ? "{SoftNewLine}" : NULL; }   /* Japanese: '|' line, '#' page (tools/jplang.py) */   /* what a typed line break becomes in the file */
static int lk_ws_jobkind, lk_ws_applying;
static int lk_ws_import_busy(void) {   /* an import runs: it rewrites <mods>/lang/<code>.json and reloads every row when done; an edit now could land in another row or overwrite the import (review 2026-12-02) */
    if (!(lk_ws_applying && lk_ws_jobkind == 4)) return 0;
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Working ...")); lk_ws_msgcol = WS_GOLD; return 1;
}
static void lk_ws_edit_begin(void) {
    lk_ws_row_t *r = lk_ws_selrow(); if (!r || lk_ws_import_busy()) return;
    { const char *src = *r->mod ? r->mod : *r->cur ? r->cur : lk_ws_orig(r); if (strlen(src) >= sizeof lk_ws_ebuf - 1) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("The text is too long (at most 2000 letters).")); lk_ws_msgcol = WS_RED; return; } }   /* (an imported text of up to 2000 letters can be 6000 bytes: editing cut it; Y sets it back; review 3) */
    snprintf(lk_ws_ebuf, sizeof lk_ws_ebuf, "%s", *r->mod ? r->mod : *r->cur ? r->cur : lk_ws_orig(r));
    if (lk_ws_nl_code(r)) lk_ws_replace_all(lk_ws_ebuf, sizeof lk_ws_ebuf, lk_ws_nl_code(r), "\n");   /* line breaks are typed as Enter-lines */
    snprintf(lk_ws_eorig, sizeof lk_ws_eorig, "%s", lk_ws_ebuf);
    lk_ws_ecur = (int)strlen(lk_ws_ebuf); lk_ws_etop = 0; lk_ws_editing = 1; lk_ws_msg[0] = 0; SDL_StartTextInput();
}
static int lk_ws_edit_end(int keep) {   /* 0 = stays open (a check failed, the message says why) */
    lk_ws_row_t *r = lk_ws_selrow();
    if (keep && r && strcmp(lk_ws_ebuf, lk_ws_eorig)) {
        char out[8192], a[600], b[600]; snprintf(out, sizeof out, "%s", lk_ws_ebuf);
        #define WS_REFUSE(m) do { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(m)); lk_ws_msgcol = WS_RED; return 0; } while (0)
        if (lk_ws_nl_code(r) && !lk_ws_replace_all(out, sizeof out, "\n", lk_ws_nl_code(r))) WS_REFUSE("The text is too long (at most 2000 letters).");
        if (lk_ws_ulen(out) > 2000) WS_REFUSE("The text is too long (at most 2000 letters).");   /* langbuild refuses it ('longer than 2000 characters') */
        { int nb = 0; for (const char *x = out; *x; x++) nb += *x == '{' ? 1 : *x == '}' ? -1 : 0; if (nb) WS_REFUSE("A brace { or } is missing."); }   /* (a pasted brace; langbuild refused it only at the next Apply) */
        if (!strcmp(r->blk, "friday")) for (const char *x = out; (x = strchr(x, '{')) != NULL; x++) if (x[1] != '=') WS_REFUSE("Friday hints take no codes (only {=name}).");
        if (!lk_ws_nl_code(r) && strchr(out, '\n')) WS_REFUSE("No line breaks here.");
        if (!strcmp(lk_ws_langs[r->lang].code, "ja")) {   /* Japanese (tools/jplang.py): only {Item} / {Number} must be as often as in the English text */
            int ok = 1; static const char *const need[2] = { "{Item}", "{Number}" };
            for (int q = 0; q < 2; q++) { int ce = 0, cm = 0; for (const char *x = lk_ws_orig(r); (x = strstr(x, need[q])) != NULL; x++) ce++; for (const char *x = out; (x = strstr(x, need[q])) != NULL; x++) cm++; ok &= ce == cm; }
            if (!ok) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("The codes in brackets must stay as in the original.")); lk_ws_msgcol = WS_RED; return 0; }
        }
        else if (lk_ws_strlike(r->blk)) { lk_ws_codes(lk_ws_orig(r), a, sizeof a); lk_ws_codes(out, b, sizeof b);
            if (strcmp(a, b)) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("The codes in brackets must stay as in the original.")); lk_ws_msgcol = WS_RED; return 0; } }
        if (!strcmp(r->blk, "charnames")) { char *a0 = out; while (*a0 == ' ') a0++; memmove(out, a0, strlen(a0) + 1); for (int L = (int)strlen(out); L > 0 && out[L - 1] == ' '; L--) out[L - 1] = 0; }   /* no spaces at the ends of a main character's name (langbuild refused them only at the next Apply) */
        if (!strcmp(r->blk, "charnames") && (strchr(out, '{') || strchr(out, '|'))) WS_REFUSE("A name takes no codes.");
        if (!strcmp(r->blk, "charnames") && lk_ws_ulen(out) > 12) WS_REFUSE("A name has at most 12 letters.");   /* (langbuild NAME_MAX; the page showed the red count but saved it) */
        #undef WS_REFUSE
        SDL_StopTextInput(); lk_ws_editing = 0;
        lk_ws_set_mod(r, !strcmp(out, r->cur) ? "" : out);   /* the same as the current translation = no own text */
        return 1;
    }
    SDL_StopTextInput(); lk_ws_editing = 0; return 1;
}
static int lk_ws_prevcp(const char *s, int i) { if (i <= 0) return 0; i--; while (i > 0 && ((unsigned char)s[i] & 0xC0) == 0x80) i--; return i; }
static int lk_ws_nextcp(const char *s, int i) { if (!s[i]) return i; i++; while (s[i] && ((unsigned char)s[i] & 0xC0) == 0x80) i++; return i; }
static void lk_ws_insert(const char *t) {
    int L = (int)strlen(lk_ws_ebuf), n = (int)strlen(t);
    if (L + n >= (int)sizeof lk_ws_ebuf - 1) return;
    memmove(lk_ws_ebuf + lk_ws_ecur + n, lk_ws_ebuf + lk_ws_ecur, (size_t)(L - lk_ws_ecur + 1)); memcpy(lk_ws_ebuf + lk_ws_ecur, t, (size_t)n); lk_ws_ecur += n;
}
static void lk_ws_search_on(int on) { lk_ws_searching = on; if (on) SDL_StartTextInput(); else SDL_StopTextInput(); }
static int lk_re_typing(void); static int lk_re_event(const SDL_Event *ev); static void lk_re_typedone(int keep);   /* roomed.c: renaming a room */
static int lk_ws_typing(void) { return lk_ws_editing || lk_ws_searching || lk_re_typing(); }
static int lk_ws_event(const SDL_Event *ev) {   /* keyboard while editing or searching: 1 = draw again */
    if (lk_re_typing()) return lk_re_event(ev);
    if (lk_ws_searching) {
        if (ev->type == SDL_TEXTINPUT) { size_t L = strlen(lk_ws_search), n = strlen(ev->text.text); if (L + n < sizeof lk_ws_search) { memcpy(lk_ws_search + L, ev->text.text, n + 1); lk_ws_sel = lk_ws_top = 0; } return 1; }
        if (ev->type != SDL_KEYDOWN) return 0;
        const SDL_Keycode k = ev->key.keysym.sym;
        if (k == SDLK_BACKSPACE) { int L = (int)strlen(lk_ws_search); if (L) { lk_ws_search[lk_ws_prevcp(lk_ws_search, L)] = 0; lk_ws_sel = lk_ws_top = 0; } return 1; }
        if (k == SDLK_RETURN || k == SDLK_KP_ENTER || k == SDLK_DOWN) { lk_ws_search_on(0); return 1; }   /* done: the list keeps the search */
        if (k == SDLK_ESCAPE) { lk_ws_search[0] = 0; lk_ws_sel = lk_ws_top = 0; lk_ws_search_on(0); return 1; }   /* Esc: search off */
        if ((ev->key.keysym.mod & KMOD_CTRL) && k == SDLK_v) { char *c = SDL_GetClipboardText(); if (c) { size_t L = strlen(lk_ws_search); snprintf(lk_ws_search + L, sizeof lk_ws_search - L, "%s", c); SDL_free(c); for (char *q = lk_ws_search; *q; q++) if (*q == '\n' || *q == '\r' || *q == '\t') *q = ' '; lk_ws_sel = lk_ws_top = 0; } return 1; }
        return 0;
    }
    if (!lk_ws_editing) return 0;
    if (ev->type == SDL_TEXTINPUT) { if (!strchr(ev->text.text, '{') && !strchr(ev->text.text, '}')) lk_ws_insert(ev->text.text); return 1; }   /* braces only come with the original's codes */
    if (ev->type != SDL_KEYDOWN) return 0;
    const SDL_Keycode k = ev->key.keysym.sym; const int ctrl = (ev->key.keysym.mod & KMOD_CTRL) != 0;
    if (k == SDLK_RETURN || k == SDLK_KP_ENTER) { if (ev->key.keysym.mod & KMOD_SHIFT) lk_ws_insert("\n"); else lk_ws_edit_end(1); return 1; }   /* (a line break only where the text has lines; checked at Enter) */   /* Shift+Enter = a line break */
    if (k == SDLK_ESCAPE) { lk_ws_edit_end(0); return 1; }
    if (k == SDLK_BACKSPACE && lk_ws_ecur > 0) { int a = lk_ws_tok_start(lk_ws_ebuf, lk_ws_ecur);
        if (a >= 0 && lk_ws_protected(lk_ws_ebuf, a, lk_ws_ecur)) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("This code stays (it is needed in the game).")); lk_ws_msgcol = WS_GOLD; return 1; }
        if (a < 0) a = lk_ws_prevcp(lk_ws_ebuf, lk_ws_ecur);
        memmove(lk_ws_ebuf + a, lk_ws_ebuf + lk_ws_ecur, strlen(lk_ws_ebuf + lk_ws_ecur) + 1); lk_ws_ecur = a; return 1; }
    if (k == SDLK_DELETE && lk_ws_ebuf[lk_ws_ecur]) { int b = lk_ws_tok_end(lk_ws_ebuf, lk_ws_ecur);
        if (b >= 0 && lk_ws_protected(lk_ws_ebuf, lk_ws_ecur, b)) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("This code stays (it is needed in the game).")); lk_ws_msgcol = WS_GOLD; return 1; }
        if (b < 0) b = lk_ws_nextcp(lk_ws_ebuf, lk_ws_ecur);
        memmove(lk_ws_ebuf + lk_ws_ecur, lk_ws_ebuf + b, strlen(lk_ws_ebuf + b) + 1); return 1; }
    if (k == SDLK_LEFT) { int a = lk_ws_tok_start(lk_ws_ebuf, lk_ws_ecur); lk_ws_ecur = a >= 0 ? a : lk_ws_prevcp(lk_ws_ebuf, lk_ws_ecur); return 1; }   /* a code is one step */
    if (k == SDLK_RIGHT) { int b = lk_ws_tok_end(lk_ws_ebuf, lk_ws_ecur); lk_ws_ecur = b >= 0 ? b : lk_ws_nextcp(lk_ws_ebuf, lk_ws_ecur); return 1; }
    if (k == SDLK_UP || k == SDLK_DOWN) { const int c = lk_ws_ecur, tl = lk_ws_el[c] + (k == SDLK_UP ? -1 : 1); if (tl < 0) return 1; lk_ws_edit_click(lk_ws_ebx + lk_ws_ex[c], lk_ws_eby + (tl - lk_ws_etop) * 14); return 1; }   /* a line up / down (layout of the last drawing) */
    if (k == SDLK_HOME) { lk_ws_ecur = 0; return 1; }
    if (k == SDLK_END) { lk_ws_ecur = (int)strlen(lk_ws_ebuf); return 1; }
    if (ctrl && k == SDLK_v) { char *c = SDL_GetClipboardText(); if (c) { for (char *q = c; *q; q++) if (*q == '\r') *q = ' '; lk_ws_insert(c); SDL_free(c); } return 1; }
    if (ctrl && k == SDLK_c) { SDL_SetClipboardText(lk_ws_ebuf); return 0; }
    if (ctrl && k == SDLK_z) { snprintf(lk_ws_ebuf, sizeof lk_ws_ebuf, "%s", lk_ws_eorig); lk_ws_ecur = (int)strlen(lk_ws_ebuf); return 1; }   /* back to the text before this edit */
    return 0;
}



/* ---------- Apply without a restart (MOD_WORKSHOP_PLAN 7): tools/langbuild.py builds the language into a temporary folder in the background,
   only a finished build is moved into place, then the game reloads the language (lk_lang_reload).  Any error: nothing changes. ---------- */
extern int lk_spawn_run(const char *const *argv, const char *log, const char *envname, const char *envval, volatile intptr_t *handle);   /* core/lk_spawn.c (tools/modws/lk_spawn.c): */
extern void lk_spawn_kill(intptr_t handle);   /* Linux posix_spawn, Windows CreateProcessW without a console window */
static void lk_ws_mkdir(const char *p) {
#ifdef _WIN32
    _mkdir(p);
#else
    mkdir(p, 0755);
#endif
}
typedef struct { char name[200], info[200]; int ok, nnew, ndiff, neq; } lk_ws_imp_t;   /* the files in <mods>/import (tools/modimport.py list) */
static lk_ws_imp_t lk_ws_imp[20]; static int lk_ws_nimp = -1, lk_ws_isel, lk_ws_ask, lk_ws_ihow; static char lk_ws_ifile[200];
static SDL_atomic_t lk_ws_apdone; static char lk_ws_exresult[1100]; static int lk_ws_aplang, lk_ws_apstatus; static Uint32 lk_ws_apt0; static volatile intptr_t lk_ws_appid; static char lk_ws_aptmp[1100];
static int SDLCALL lk_ws_apply_thread(void *u) {
    (void)u; lk_ws_apstatus = -1;
    char lb[1100], log[1200]; snprintf(lb, sizeof lb, "%s/langbuild.py", lk_ws_tools); snprintf(log, sizeof log, "%s/log.txt", lk_ws_aptmp);
    const int ja = lk_ws_jobkind == 1 && !strcmp(lk_ws_langs[lk_ws_aplang].code, "ja");   /* Japanese: tools/jplang.py (from the player's Japanese ROM) */
    if (ja) snprintf(lb, sizeof lb, "%s/jplang.py", lk_ws_tools);
    const char *argv_l[] = { lk_ws_py, lb, lk_ws_rom, lk_ws_src, lk_ws_aptmp, "--only", lk_ws_nlang ? lk_ws_langs[lk_ws_aplang].code : "", NULL };
    const char *argv_j[] = { lk_ws_py, lb, lk_ws_rom, lk_ws_aptmp, NULL };
    char ex[1100]; snprintf(ex, sizeof ex, "%s/modexport.py", lk_ws_tools);
    const char *argv_e[] = { lk_ws_py, ex, lk_ws_modsdir, NULL };   /* job 2: export of the own texts (tools/modexport.py) */
    char im[1100]; snprintf(im, sizeof im, "%s/modimport.py", lk_ws_tools);
    const char *argv_il[] = { lk_ws_py, im, lk_ws_src, lk_ws_modsdir, "list", NULL };   /* job 3: the import files */
    const char *argv_ia[] = { lk_ws_py, im, lk_ws_src, lk_ws_modsdir, "apply", lk_ws_ifile, lk_ws_ihow ? "replace" : "keep", lk_ws_rom, lk_ws_out, NULL };   /* job 4: import one */
    const char *const *argv = lk_ws_jobkind == 4 ? argv_ia : lk_ws_jobkind == 3 ? argv_il : lk_ws_jobkind == 2 ? argv_e : ja ? argv_j : argv_l;
    lk_ws_apstatus = lk_spawn_run(argv, log, "LANDSTALKER_MODS", lk_ws_modsdir, &lk_ws_appid);
    SDL_AtomicSet(&lk_ws_apdone, 1); return 0;
}
static int lk_ws_busy(void) {   /* a job runs: say so (a key that did nothing looked broken; review 3) */
    if (!lk_ws_applying) return 0;
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Working ...")); lk_ws_msgcol = WS_GOLD; return 1;
}
static int lk_ws_apq[24], lk_ws_napq, lk_ws_iapq;   /* languages still to build after the Texts switch changed (one after the other) */
static void lk_ws_apply_lang(int li);
static void lk_ws_apply_start(void) {
    if (lk_ws_editing || !lk_ws_nlang || lk_ws_busy()) return;
    lk_ws_pick_lang();   /* (after an import the shown language can be unset) */
    if (!lk_ws_sw_texts) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Own texts are switched off (page Mods).")); lk_ws_msgcol = WS_GOLD; return; }
    lk_ws_napq = lk_ws_iapq = 0; lk_ws_apply_lang(lk_ws_lang);
}
static void lk_ws_apply_lang(int li) {   /* builds language li in the background (langbuild / jplang; the Texts switch is read by them from <mods>/switches.json) */
    if (!*lk_ws_py || !*lk_ws_out) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Active after the next start.")); lk_ws_msgcol = WS_GOLD; return; }
    snprintf(lk_ws_aptmp, sizeof lk_ws_aptmp, "%s/.workshop-apply", lk_ws_out); lk_ws_mkdir(lk_ws_aptmp);
    { static const char *const ext[3] = { ".bin", ".jpn.bin", ".modded" }; char a[1300];   /* results of an earlier, failed run must not be taken for this one (a stale .modded) */
      for (int e = 0; e < 3; e++) { snprintf(a, sizeof a, "%s/%s%s", lk_ws_aptmp, lk_ws_langs[li].code, ext[e]); remove(a); } }
    lk_ws_jobkind = 1; lk_ws_aplang = li; lk_ws_apgen = lk_ws_gen[li]; lk_ws_applying = 1; SDL_AtomicSet(&lk_ws_apdone, 0); lk_ws_apt0 = SDL_GetTicks();
    if (lk_ws_napq > 1) snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s (%d / %d)", lk_ws_tr("Applying ..."), lk_ws_iapq, lk_ws_napq); else snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Applying ...")); lk_ws_msgcol = WS_GOLD;
    SDL_Thread *th = SDL_CreateThread(lk_ws_apply_thread, "modws-apply", NULL); if (th) SDL_DetachThread(th); else { lk_ws_applying = 0; snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Could not apply.")); lk_ws_msgcol = WS_RED; }
}
static void lk_ws_import_sel(void); static void lk_ws_import_answer(int how);
static int lk_ws_save_switches(void) {   /* <mods>/switches.json (read by tools/modlayer.py switches: langbuild / jplang / musicmod.py / modwsdata.py) */
    char p[1100], tmp[1120]; FILE *f; if (!*lk_ws_modsdir) return 0;
    lk_ws_mkdir(lk_ws_modsdir); snprintf(p, sizeof p, "%s/switches.json", lk_ws_modsdir); snprintf(tmp, sizeof tmp, "%s.tmp", p);
    if (!(f = fopen(tmp, "wb"))) return 0;
    fprintf(f, "{\n \"music\": %s,\n \"texts\": %s,\n \"textures\": %s,\n \"animations\": {", lk_ws_sw_music ? "true" : "false", lk_ws_sw_texts ? "true" : "false", lk_ws_sw_tex ? "true" : "false");
    for (int i = 0; i < lk_an_count() && i < LK_WS_NAN; i++) fprintf(f, "%s\"%s\": %s", i ? ", " : "", lk_an_id(i), lk_ws_sw_anim[i] ? "true" : "false");   /* (ids are plain ASCII names) */
    fprintf(f, "}\n}\n");
    if (fclose(f) || lk_file_replace(tmp, p)) { remove(tmp); return 0; }
    printf("modws: switches music %d texts %d textures %d\n", lk_ws_sw_music, lk_ws_sw_texts, lk_ws_sw_tex); return 1;
}
extern void lk_musmod_enable(int on); extern void lk_tx_enable(int on); extern int lk_tx_count(void);   /* (tools/patch_texmod.py) */
static void lk_ws_switch(int which) {   /* the Mods page: 0 = own music on / off (at once), 1 = own texts on / off (every language with own texts is built again), 2 = own textures (at once) */
    if (which == 2) { lk_ws_sw_tex = !lk_ws_sw_tex; if (!lk_ws_save_switches()) { lk_ws_sw_tex = !lk_ws_sw_tex; snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Could not save!")); lk_ws_msgcol = WS_RED; return; }
        lk_tx_enable(lk_ws_sw_tex); snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(lk_ws_sw_tex ? "Own textures on." : "Own textures off: the original pictures are shown.")); lk_ws_msgcol = WS_GREEN; return; }
    if (which == 1 && lk_ws_busy()) return;   /* (the music switch needs no background job: never blocked) */
    if (which == 0) { lk_ws_sw_music = !lk_ws_sw_music; lk_musmod_enable(lk_ws_sw_music); }
    else lk_ws_sw_texts = !lk_ws_sw_texts;
    if (!lk_ws_save_switches()) { if (which == 0) { lk_ws_sw_music = !lk_ws_sw_music; lk_musmod_enable(lk_ws_sw_music); } else lk_ws_sw_texts = !lk_ws_sw_texts;
        snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Could not save!")); lk_ws_msgcol = WS_RED; return; }
    if (which == 0) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(lk_ws_sw_music ? "Own music on." : "Own music off: the original music plays.")); lk_ws_msgcol = WS_GREEN; return; }
    lk_ws_napq = lk_ws_iapq = 0;
    for (int li = 0; li < lk_ws_nlang && lk_ws_napq < 24; li++) for (int i = lk_ws_langs[li].r0; i < lk_ws_langs[li].r1; i++) if (*lk_ws_rows[i].mod) { lk_ws_apq[lk_ws_napq++] = li; break; }
    if (!lk_ws_napq) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(lk_ws_sw_texts ? "Own texts on." : "Own texts off.")); lk_ws_msgcol = WS_GREEN; return; }
    if (!*lk_ws_py || !*lk_ws_out) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Active after the next start.")); lk_ws_msgcol = WS_GOLD; lk_ws_napq = 0; return; }
    lk_ws_apply_lang(lk_ws_apq[lk_ws_iapq++]);
}
static void lk_ws_job_start(int kind) {   /* 3 = list the import files, 4 = import lk_ws_ifile (keep / replace lk_ws_ihow) */
    if (lk_ws_applying || lk_ws_editing || !*lk_ws_py || !*lk_ws_modsdir) return;
    snprintf(lk_ws_aptmp, sizeof lk_ws_aptmp, "%s/.workshop-apply", lk_ws_out); lk_ws_mkdir(lk_ws_aptmp);
    { char d[1100]; snprintf(d, sizeof d, "%s/import", lk_ws_modsdir); lk_ws_mkdir(lk_ws_modsdir); lk_ws_mkdir(d); }   /* the folder the player puts other people's files into */
    lk_ws_jobkind = kind; lk_ws_applying = 1; SDL_AtomicSet(&lk_ws_apdone, 0); lk_ws_apt0 = SDL_GetTicks();
    SDL_Thread *th = SDL_CreateThread(lk_ws_apply_thread, "modws-import", NULL); if (th) SDL_DetachThread(th); else lk_ws_applying = 0;
}
static void lk_ws_reload_data(void) {   /* modws.dat again (after an import): the own texts changed */
    char code[32]; snprintf(code, sizeof code, "%s", lk_ws_nlang ? lk_ws_langs[lk_ws_lang < 0 ? 0 : lk_ws_lang].code : "");
    free(lk_ws_dbuf); lk_ws_dbuf = NULL; free(lk_ws_rows); lk_ws_rows = NULL; free(lk_ws_kv); lk_ws_kv = NULL; free(lk_ws_vis); lk_ws_vis = NULL;
    lk_ws_nrows = lk_ws_nlang = lk_ws_nkv = lk_ws_nvis = 0; lk_ws_dstate = 0; lk_ws_vlang = -2; lk_ws_lang = -1; lk_ws_modsdir = lk_ws_py = lk_ws_tools = lk_ws_rom = lk_ws_src = lk_ws_out = "";
    lk_ws_load_data();
    for (int i = 0; i < lk_ws_nlang; i++) if (!strcmp(lk_ws_langs[i].code, code)) lk_ws_lang = i;
}
static void lk_ws_export_start(int songs) {   /* the own texts into <mods>/export/*.zip (tools/modexport.py in the background) */
    if (lk_ws_editing || lk_ws_busy()) return;
    if (!*lk_ws_py || !*lk_ws_modsdir) return;
    snprintf(lk_ws_aptmp, sizeof lk_ws_aptmp, "%s/.workshop-apply", lk_ws_out); lk_ws_mkdir(lk_ws_aptmp);
    lk_ws_jobkind = 2; (void)songs; lk_ws_exresult[0] = 0; lk_ws_applying = 1; SDL_AtomicSet(&lk_ws_apdone, 0); lk_ws_apt0 = SDL_GetTicks();
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Exporting ...")); lk_ws_msgcol = WS_GOLD;
    SDL_Thread *th = SDL_CreateThread(lk_ws_apply_thread, "modws-export", NULL); if (th) SDL_DetachThread(th); else lk_ws_applying = 0;
}
static int lk_ws_apply_poll(void) {   /* every loop pass: 1 = finished now (draw again) */
    if (!lk_ws_applying) return 0;
    if (!SDL_AtomicGet(&lk_ws_apdone)) { if (SDL_GetTicks() - lk_ws_apt0 > 120000u && lk_ws_appid) lk_spawn_kill(lk_ws_appid); return 0; }   /* a time limit of 2 minutes */
    lk_ws_applying = 0;
    if (lk_ws_jobkind == 3 || lk_ws_jobkind == 4) {
        char a[1300], line[1300]; snprintf(a, sizeof a, "%s/log.txt", lk_ws_aptmp); FILE *lf = fopen(a, "r"); int done = 0; char err[300] = "", icodes[200] = "";
        if (lk_ws_jobkind == 3) lk_ws_nimp = 0;
        while (lf && fgets(line, sizeof line, lf)) {
            char *f[8]; int nf = lk_ws_split(line, f, 8); { char *nl = strchr(f[nf - 1], '\n'); if (nl) *nl = 0; }
            if (!strcmp(f[0], "F") && nf >= 4 && lk_ws_nimp < 20) { lk_ws_imp_t *m = &lk_ws_imp[lk_ws_nimp++]; memset(m, 0, sizeof *m); snprintf(m->name, sizeof m->name, "%s", f[1]); m->ok = !strcmp(f[2], "ok");
                if (m->ok && nf >= 7) { snprintf(m->info, sizeof m->info, "%s", f[3]); m->nnew = atoi(f[4]); m->ndiff = atoi(f[5]); m->neq = atoi(f[6]); } else snprintf(m->info, sizeof m->info, "%s%s%s", lk_ws_tr(f[3]), nf > 4 && *f[4] ? ": " : "", nf > 4 ? f[4] : ""); }   /* reason (translated) + detail */
            else if (!strcmp(f[0], "I") && nf >= 4) { done = 1; snprintf(icodes, sizeof icodes, ",%s,", f[1]); snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s %s: %s %s, %s %s. %s", lk_ws_tr("Imported"), f[1], f[2], lk_ws_tr("texts taken"), f[3], lk_ws_tr("own kept"), lk_ws_tr("START on the page Texts applies them.")); lk_ws_msgcol = WS_GREEN; }
            else if (!strcmp(f[0], "E") && nf >= 2) snprintf(err, sizeof err, "%s%s%s", lk_ws_tr(f[1]), nf > 2 && *f[2] ? ": " : "", nf > 2 ? f[2] : "");
        }
        if (lf) fclose(lf);
        if (lk_ws_jobkind == 4) {
            if (!done) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s %s", lk_ws_tr("Import failed, nothing changed:"), err); lk_ws_msgcol = WS_RED; }
            else { lk_ws_reload_data(); for (int i = 0; i < lk_ws_nlang; i++) { char c[40]; snprintf(c, sizeof c, ",%s,", lk_ws_langs[i].code); if (strstr(icodes, c)) lk_ws_pending[i] = 1; } }   /* only the imported languages are 'Not applied yet' (were all with own texts; review 3) */
            printf("modws: import %s: %s\n", lk_ws_ifile, done ? "done" : "FAILED");
            lk_ws_job_start(3);   /* the list again */
        }
        if (lk_ws_isel >= lk_ws_nimp) lk_ws_isel = lk_ws_nimp > 0 ? lk_ws_nimp - 1 : 0;
        { static int tst = -1; if (tst < 0) { const char *e = getenv("LANDSTALKER_WSAUTOIMPORT"); tst = !e || !*e ? 0 : !strcmp(e, "ask") ? 1 : !strcmp(e, "keep") ? 2 : !strcmp(e, "replace") ? 3 : 0; }   /* test aid: after the first list, the first good file: ask = A (asks when own texts differ), keep / replace = answered */
          if (tst && lk_ws_jobkind == 3) { int t2 = tst; tst = 0; for (int i = 0; i < lk_ws_nimp; i++) if (lk_ws_imp[i].ok) { lk_ws_isel = i; lk_ws_import_sel(); if (lk_ws_ask && t2 > 1) lk_ws_import_answer(t2 == 3); break; } } }
        return 1;
    }
    if (lk_ws_jobkind == 2) {   /* export: the 'modexport-file: <path>' line of its log (any path form: Windows 'C:\\..' too) */
        char a[1300], line[1300]; snprintf(a, sizeof a, "%s/log.txt", lk_ws_aptmp); FILE *lf = fopen(a, "r"); lk_ws_exresult[0] = 0; int nothing = 0;
        while (lf && fgets(line, sizeof line, lf)) if (!strncmp(line, "modexport: nothing to export", 28)) nothing = 1; else if (!strncmp(line, "modexport-file: ", 16)) { snprintf(lk_ws_exresult, sizeof lk_ws_exresult, "%s", line + 16); char *nl = strchr(lk_ws_exresult, '\n'); if (nl) *nl = 0; }
        if (lf) fclose(lf);
        if (lk_ws_apstatus == 0 && lk_ws_exresult[0]) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Exported:")); lk_ws_msgcol = WS_GREEN; }
        else if (nothing) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Nothing to export yet (no own texts).")); lk_ws_msgcol = WS_GOLD; }
        else { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s (%s/log.txt)", lk_ws_tr("Export failed, nothing changed."), lk_ws_aptmp); lk_ws_msgcol = WS_RED; }   /* (a full disk / no Python said 'nothing to export'; review 3) */
        printf("modws: export: status %d, %s\n", lk_ws_apstatus, lk_ws_exresult[0] ? lk_ws_exresult : "-");
        return 1;
    }
    const char *code = lk_ws_langs[lk_ws_aplang].code; char a[1300], b[1300]; int ok = 0, nref = 0;
    snprintf(a, sizeof a, "%s/%s.bin", lk_ws_aptmp, code); { FILE *t = fopen(a, "rb"); ok = lk_ws_apstatus == 0 && t; if (t) fclose(t); }
    if (ok) {
        static const char *const ext[3] = { ".bin", ".jpn.bin", ".modded" };
        for (int e = 0; e < 3; e++) { snprintf(a, sizeof a, "%s/%s%s", lk_ws_aptmp, code, ext[e]); snprintf(b, sizeof b, "%s/%s%s", lk_ws_out, code, ext[e]);
            FILE *t = fopen(a, "rb"); if (t) { fclose(t); if (lk_file_replace(a, b)) ok = 0; }   /* (Windows: plain rename() refused an existing file = Apply always failed; review 2026-12-02) */ else if (e == 2) remove(b); }   /* no .modded = built without a mod */
        /* the refused texts: 'mod text refused (the translation stays): <block> <key> - <why>' */
        const lk_ws_lang_t *g = &lk_ws_langs[lk_ws_aplang]; for (int i = g->r0; i < g->r1; i++) lk_ws_rows[i].refused = 0;
        snprintf(a, sizeof a, "%s/log.txt", lk_ws_aptmp); FILE *lf = fopen(a, "r"); char line[1200];
        while (lf && fgets(line, sizeof line, lf)) { char *q = strstr(line, "(the translation stays): "); if (!q) continue;   /* '<block> <key> - <why>': a key may hold spaces (ui_text keys are
               the English words, 'SCALE: %s'): the row whose key is followed by ' - ' (was sscanf %s = the first word only: refused menu words were never marked; review 3) */
            q += 25; const char *sp = strchr(q, ' '); if (!sp) continue; const size_t bl = (size_t)(sp - q);
            for (int i = g->r0; i < g->r1; i++) { lk_ws_row_t *w = &lk_ws_rows[i]; const size_t kl = strlen(w->key);
                if (strlen(w->blk) == bl && !strncmp(w->blk, q, bl) && !strncmp(sp + 1, w->key, kl) && !strncmp(sp + 1 + kl, " - ", 3) && !w->refused) { w->refused = 1; nref++; } } }
        if (lf) fclose(lf);
        lk_ws_vfilter = -1;
    }
    if (ok) {
        if (lk_ws_gen[lk_ws_aplang] == lk_ws_apgen) lk_ws_pending[lk_ws_aplang] = 0;   /* a text saved while it ran is not in this build */
        if (!strcmp(code, lk_ws_curcode())) { extern void lk_lang_reload(void); lk_lang_reload(); }   /* the running language: reloaded now */
        if (nref) snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s %d", lk_ws_tr("Applied. Refused (the translation stays):"), nref); else snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Applied. Active in the game now."));
        lk_ws_msgcol = nref ? WS_RED : WS_GREEN;
    } else { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s (%s/log.txt)", lk_ws_tr("Apply failed, nothing changed."), lk_ws_aptmp); lk_ws_msgcol = WS_RED; }
    printf("modws: apply %s: status %d, %s, %d refused, %u ms\n", code, lk_ws_apstatus, ok ? "applied" : "FAILED", nref, SDL_GetTicks() - lk_ws_apt0);
    if (lk_ws_iapq < lk_ws_napq) { if (ok) lk_ws_apply_lang(lk_ws_apq[lk_ws_iapq++]); else lk_ws_napq = lk_ws_iapq = 0; }   /* the next language of the Texts switch (a failure stops the row: its message stays) */
    else if (lk_ws_napq && ok) { lk_ws_napq = lk_ws_iapq = 0; snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(lk_ws_sw_texts ? "Own texts on: active in the game now." : "Own texts off: the translations are active again.")); lk_ws_msgcol = WS_GREEN; }
    return 1;
}
/* ---------- mouse: regions registered while drawing (logical pixels), looked up on a click ---------- */
typedef struct { short x0, y0, x1, y1, kind; int arg; const char *key; } lk_ws_hit_t;   /* arg int (bug test 2026-12-22): the room editor's folder rows / Test hero codes are above 32767, a click on them did nothing */
enum { WSH_TAB = 1, WSH_ROW, WSH_EDIT, WSH_SEARCH, WSH_KEY, WSH_LIST, WSH_VOL, WSH_DD, WSH_DDBOX, WSH_SW };
static lk_ws_hit_t lk_ws_hits[512]; static int lk_ws_nhit;   /* (192: the room editor's category list, 2026-12-18) */
static void ws_hit(int x0, int y0, int x1, int y1, int kind, int arg, const char *key) {
    if (lk_ws_nhit < 512) { lk_ws_hit_t *h = &lk_ws_hits[lk_ws_nhit++]; h->x0 = (short)x0; h->y0 = (short)y0; h->x1 = (short)x1; h->y1 = (short)y1; h->kind = (short)kind; h->arg = arg; h->key = key; }
}
/* ---------- drawing in logical pixels ---------- */

static void ws_rect(int x, int y, int w, int h, uint32_t c) { lk_ws_fill(x * lk_ws_sc, y * lk_ws_sc, w * lk_ws_sc, h * lk_ws_sc, c); }
static void ws_box(int x0, int y0, int x1, int y1, uint32_t fill) {   /* the menu box: grey edge, white line, fill (corners cut) */
    ws_rect(x0 + 1, y0, x1 - x0 - 1, 1, WS_EDGE); ws_rect(x0 + 1, y1, x1 - x0 - 1, 1, WS_EDGE); ws_rect(x0, y0 + 1, 1, y1 - y0 - 1, WS_EDGE); ws_rect(x1, y0 + 1, 1, y1 - y0 - 1, WS_EDGE);
    ws_rect(x0 + 1, y0 + 1, x1 - x0 - 1, y1 - y0 - 1, WS_WHITE); ws_rect(x0 + 2, y0 + 2, x1 - x0 - 3, y1 - y0 - 3, fill);
}
/* SMOOTH FONT (room editor look A2, user 2026-12-11: 'weg von der Pixelschrift, damit es uebersichtlicher wird'): Noto Sans tables lang/ws_aa<S>.dat
   (tools/wsfont_aa.py, 4 bit alpha, one per scale 1..4; larger scales stretch the 4 table).  While lk_ws_smooth is set, ws_tw / ws_text / ws_wrap use it;
   letters it lacks come from Galmuri 11. */
static int lk_ws_smooth;
typedef struct { uint8_t *d; int S, em, asc, tried; uint32_t n; long sz; } lk_wsa_t;
static lk_wsa_t lk_ws_a;
static int lk_ws_aa_ok(void) {
    const int S = lk_ws_sc < 1 ? 1 : lk_ws_sc > 4 ? 4 : lk_ws_sc;
    if (lk_ws_a.d && lk_ws_a.S == S) return 1;
    if (lk_ws_a.tried == S) return 0;
    free(lk_ws_a.d); memset(&lk_ws_a, 0, sizeof lk_ws_a); lk_ws_a.tried = S;
    char dir[900], p[1000], name[32]; FILE *fp = NULL; long n; snprintf(name, sizeof name, "ws_aa%d.dat", S);
    for (int k = 0; k < 3 && !fp; k++) { const char *e = getenv("LANDSTALKER_WSFONTDIR");
        if (k == 0) { if (!(e && *e)) continue; snprintf(dir, sizeof dir, "%s", e); }
        else { char *b = SDL_GetBasePath(); snprintf(dir, sizeof dir, k == 1 ? "%slang" : "%s../lang", b ? b : "./"); if (b) SDL_free(b); }
        snprintf(p, sizeof p, "%s/%s", dir, name); fp = fopen(p, "rb"); }
    if (!fp) { printf("modws: %s missing (pixel font instead)\n", name); return 0; }
    fseek(fp, 0, SEEK_END); n = ftell(fp); fseek(fp, 0, SEEK_SET);
    if (n > 16 && n < (32L << 20)) { lk_ws_a.d = (uint8_t *)malloc((size_t)n); if (lk_ws_a.d && fread(lk_ws_a.d, 1, (size_t)n, fp) != (size_t)n) { free(lk_ws_a.d); lk_ws_a.d = NULL; } }
    fclose(fp);
    if (!lk_ws_a.d || memcmp(lk_ws_a.d, "WSA1", 4)) { free(lk_ws_a.d); lk_ws_a.d = NULL; printf("modws: %s unreadable\n", name); return 0; }
    { const uint8_t *d = lk_ws_a.d; lk_ws_a.S = d[4] | d[5] << 8; lk_ws_a.em = d[6] | d[7] << 8; lk_ws_a.asc = d[8] | d[9] << 8; lk_ws_a.n = (uint32_t)d[10] | (uint32_t)d[11] << 8 | (uint32_t)d[12] << 16 | (uint32_t)d[13] << 24; lk_ws_a.sz = n; }
    if (16 + 8L * lk_ws_a.n > n || lk_ws_a.S != S) { free(lk_ws_a.d); lk_ws_a.d = NULL; printf("modws: %s damaged\n", name); return 0; }
    lk_ws_a.tried = 0; printf("modws: %s: %u glyphs, em %d px, %ld KB\n", name, lk_ws_a.n, lk_ws_a.em, n / 1024); return 1;
}
static const uint8_t *lk_ws_aa_glyph(uint32_t cp) {   /* the record of a code point (binary search in the index), NULL = not in the table */
    uint32_t lo = 0, hi = lk_ws_a.n; const uint8_t *d = lk_ws_a.d;
    while (lo < hi) { const uint32_t m = (lo + hi) / 2; const uint8_t *r = d + 16 + 8 * (size_t)m; const uint32_t c = (uint32_t)r[0] | (uint32_t)r[1] << 8 | (uint32_t)r[2] << 16 | (uint32_t)r[3] << 24;
        if (c == cp) { const uint32_t o = (uint32_t)r[4] | (uint32_t)r[5] << 8 | (uint32_t)r[6] << 16 | (uint32_t)r[7] << 24; return o + 8 < (uint32_t)lk_ws_a.sz ? d + o : NULL; }
        if (c < cp) lo = m + 1; else hi = m; }
    return NULL;
}
static int lk_ws_aa_adv(uint32_t cp) {   /* advance in 1/16 device pixels */
    const uint8_t *g = lk_ws_aa_glyph(cp); if (g) return (g[0] | g[1] << 8) * lk_ws_sc / lk_ws_a.S;
    return lk_ws_adv(&lk_ws_f[0], cp) * lk_ws_sc * 16;
}
static void lk_ws_aa_ch(int x16, int y, uint32_t cp, uint32_t c) {   /* one letter: pen at x16 (1/16 device px), logical text top y */
    const uint8_t *g = lk_ws_aa_glyph(cp);
    if (!g) { lk_ws_ch(&lk_ws_f[0], x16 / 16, (y - 3) * lk_ws_sc, cp, lk_ws_sc, c); return; }
    const int S = lk_ws_a.S, sc = lk_ws_sc, xo = (int16_t)(g[2] | g[3] << 8), yo = (int16_t)(g[4] | g[5] << 8), w = g[6], h = g[7], rb = (w + 1) / 2;
    const uint8_t *a = g + 8; const int px0 = (x16 + 8) / 16 + xo * sc / S, py0 = y * sc + yo * sc / S, W = w * sc / S, H = h * sc / S;
    const uint32_t cr = (c >> 16) & 255, cg = (c >> 8) & 255, cb = c & 255;
    for (int j = 0; j < H; j++) { const int Y = py0 + j; if (Y < 0 || Y >= lk_ws_bh || Y >= lk_ws_cy) continue; const int sj = j * S / sc;
        for (int i = 0; i < W; i++) { const int X = px0 + i; if (X < 0 || X >= lk_ws_bw) continue; const int si = i * S / sc;
            const int v = (a[sj * rb + si / 2] >> ((si & 1) ? 0 : 4)) & 15; if (!v) continue; const uint32_t al = (uint32_t)v * 17;
            uint32_t *q = lk_ws_buf + (size_t)Y * lk_ws_bw + X, o = *q;
            *q = 0xFF000000u | ((((o >> 16) & 255) * (255 - al) + cr * al) / 255) << 16 | ((((o >> 8) & 255) * (255 - al) + cg * al) / 255) << 8 | (((o & 255) * (255 - al) + cb * al) / 255); } }
}
static int lk_ws_aa_tw16(const char *t) { int w = 0; while (*t) w += lk_ws_aa_adv(lk_ws_utf8(&t)); return w; }
static int lk_ws_aa_text(int x, int y, const char *t, uint32_t c, int maxw) {   /* ws_text with the smooth font (logical in / out) */
    const int sc16 = lk_ws_sc * 16, ell = lk_ws_aa_adv(0x2026); int cx = x * sc16; const int lim = maxw > 0 && lk_ws_aa_tw16(t) > maxw * sc16 ? (x + maxw) * sc16 : 0;
    while (*t) { const char *q = t; uint32_t cp = lk_ws_utf8(&q); if (cp == '\n') cp = ' '; const int a = lk_ws_aa_adv(cp);
        if (lim && cx + a > lim - ell) { lk_ws_aa_ch(cx, y, 0x2026, c); cx += ell; break; }
        lk_ws_aa_ch(cx, y, cp, c); cx += a; t = q; }
    return (cx + sc16 - 1) / sc16;
}
static int lk_ws_aa_wrap(int x, int y, int w, int maxlines, const char *t, uint32_t c) {   /* ws_wrap with the smooth font */
    const int sc16 = lk_ws_sc * 16, x0 = x * sc16, x1 = (x + w) * sc16; int cx = x0, n = 1;
    while (*t && n <= maxlines) {
        if (*t == '\n') { t++; cx = x0; y += 14; n++; continue; }
        const char *q = t; int ww = 0; while (*q && *q != ' ' && *q != '\n') ww += lk_ws_aa_adv(lk_ws_utf8(&q));
        if (cx > x0 && cx + ww > x1) { cx = x0; y += 14; if (++n > maxlines) break; }
        while (t < q) { uint32_t cp = lk_ws_utf8(&t); const int a = lk_ws_aa_adv(cp); if (cx + a > x1 && cx > x0) { cx = x0; y += 14; if (++n > maxlines) return n - 1; } lk_ws_aa_ch(cx, y, cp, c); cx += a; }
        while (*t == ' ') { t++; cx += lk_ws_aa_adv(' '); } }
    return n > maxlines ? maxlines : n;
}
static int ws_tw(const char *t) { if (lk_ws_smooth && lk_ws_aa_ok()) return (lk_ws_aa_tw16(t) + lk_ws_sc * 16 - 1) / (lk_ws_sc * 16); int w = 0; while (*t) w += lk_ws_adv(&lk_ws_f[0], lk_ws_utf8(&t)); return w; }
static int ws_text(int x, int y, const char *t, uint32_t c, int maxw) {   /* one line at logical (x, y) = top of the capitals; cut with an ellipsis at maxw (0 = no limit); returns the end x */
    if (lk_ws_smooth && lk_ws_aa_ok()) return lk_ws_aa_text(x, y, t, c, maxw);
    const lk_wsf_t *f = &lk_ws_f[0]; int cx = x, ell = lk_ws_adv(f, 0x2026);
    if (!f->d) return x;
    if (maxw > 0 && ws_tw(t) <= maxw) maxw = 0;   /* the whole text fits: no ellipsis (2026-12-10: the room kept for the '...' cut 'SUCCES DEBLOQUE' that fitted) */
    while (*t) {
        const char *q = t; uint32_t cp = lk_ws_utf8(&q); if (cp == '\n') cp = ' '; int a = lk_ws_adv(f, cp);
        if (maxw > 0 && cx + a > x + maxw - (*q ? ell : 0)) { if (*q || cx + a > x + maxw) lk_ws_ch(f, cx * lk_ws_sc, (y - 3) * lk_ws_sc, 0x2026, lk_ws_sc, c), cx += ell; else { lk_ws_ch(f, cx * lk_ws_sc, (y - 3) * lk_ws_sc, cp, lk_ws_sc, c); cx += a; } break; }
        lk_ws_ch(f, cx * lk_ws_sc, (y - 3) * lk_ws_sc, cp, lk_ws_sc, c); cx += a; t = q;
    }
    return cx;
}
static int ws_wrap(int x, int y, int w, int maxlines, const char *t, uint32_t c) {   /* word wrap (real line breaks kept); returns the number of lines */
    if (lk_ws_smooth && lk_ws_aa_ok()) return lk_ws_aa_wrap(x, y, w, maxlines, t, c);
    const lk_wsf_t *f = &lk_ws_f[0]; int cx = x, n = 1;
    while (*t && n <= maxlines) {
        if (*t == '\n') { t++; cx = x; y += 14; n++; continue; }
        const char *q = t; int ww = 0; while (*q && *q != ' ' && *q != '\n') ww += lk_ws_adv(f, lk_ws_utf8(&q));
        if (cx > x && cx + ww > x + w) { cx = x; y += 14; if (++n > maxlines) break; }
        while (t < q) { const char *t0 = t; uint32_t cp = lk_ws_utf8(&t); int a = lk_ws_adv(f, cp); (void)t0; if (cx + a > x + w && cx > x) { cx = x; y += 14; if (++n > maxlines) return n - 1; } lk_ws_ch(f, cx * lk_ws_sc, (y - 3) * lk_ws_sc, cp, lk_ws_sc, c); cx += a; }
        while (*t == ' ') { t++; cx += lk_ws_adv(f, ' '); }
    }
    return n > maxlines ? maxlines : n;
}
static int ws_key(int x, int y, const char *lb) {   /* a button cap as in the mock-ups; returns the x after it */
    int w = ws_tw(lb) + 7; ws_rect(x + 1, y - 3, w - 2, 1, WS_WHITE); ws_rect(x + 1, y + 12, w - 2, 1, WS_WHITE); ws_rect(x, y - 2, 1, 14, WS_WHITE); ws_rect(x + w - 1, y - 2, 1, 14, WS_WHITE);
    ws_text(x + 4, y, lb, WS_WHITE, 0); return x + w;
}

static short lk_ws_ex[2050], lk_ws_el[2050]; static int lk_ws_ebx, lk_ws_eby, lk_ws_etop, lk_ws_emaxl;   /* layout of the text being typed: x and line per byte offset (cursor, mouse) */
static int ws_edit_unit(int at, int *next, char *lb, size_t lbn) {   /* width of the piece at byte 'at' (a code shown as (Name), or one letter); *next = the following offset */
    int e = lk_ws_tok_end(lk_ws_ebuf, at);
    if (e > 0) { snprintf(lb, lbn, "(%.*s)", e - at - 2 < 40 ? e - at - 2 : 40, lk_ws_ebuf + at + 1); *next = e; return ws_tw(lb); }
    const char *t = lk_ws_ebuf + at; uint32_t cp = lk_ws_utf8(&t); *next = (int)(t - lk_ws_ebuf); lb[0] = 0; return cp == '\n' ? 0 : lk_ws_adv(&lk_ws_f[0], cp);
}
static void ws_edit_layout(int w) {   /* word wrap like the other texts: a word that does not fit starts a new line; a word wider than the line breaks by letters */
    int cx = 0, l = 0, at = 0; const int L = (int)strlen(lk_ws_ebuf); char lb[48];
    while (at <= L && at < 2049) {
        lk_ws_ex[at] = (short)cx; lk_ws_el[at] = (short)l;
        if (at == L) break;
        if (lk_ws_ebuf[at] == '\n') { lk_ws_ex[at] = (short)cx; at++; cx = 0; l++; continue; }
        if (lk_ws_ebuf[at] != ' ' && (at == 0 || lk_ws_ebuf[at - 1] == ' ' || lk_ws_ebuf[at - 1] == '\n')) {   /* a word starts: does it fit? */
            int ww = 0, q = at, nx; while (q < L && lk_ws_ebuf[q] != ' ' && lk_ws_ebuf[q] != '\n') { ww += ws_edit_unit(q, &nx, lb, sizeof lb); q = nx; }
            if (cx > 0 && cx + ww > w && ww <= w) { cx = 0; l++; lk_ws_ex[at] = 0; lk_ws_el[at] = (short)l; }
        }
        int nx, a = ws_edit_unit(at, &nx, lb, sizeof lb);
        if (cx > 0 && cx + a > w && lk_ws_ebuf[at] != ' ') { cx = 0; l++; lk_ws_ex[at] = 0; lk_ws_el[at] = (short)l; }
        for (int k = at + 1; k < nx && k < 2049; k++) { lk_ws_ex[k] = (short)cx; lk_ws_el[k] = (short)l; }
        cx += a; at = nx;
    }
}
static void ws_edit_draw(int x, int y, int w, int maxl) {   /* the text being typed, as it is (codes shown as (Name)), word-wrapped, the cursor line always in view */
    const int L = (int)strlen(lk_ws_ebuf); char lb[48];
    ws_edit_layout(w);
    const int cl = lk_ws_el[lk_ws_ecur < 2049 ? lk_ws_ecur : 2048];
    if (cl < lk_ws_etop) lk_ws_etop = cl;
    if (cl >= lk_ws_etop + maxl) lk_ws_etop = cl - maxl + 1;
    if (lk_ws_etop < 0) lk_ws_etop = 0;
    lk_ws_ebx = x; lk_ws_eby = y; lk_ws_emaxl = maxl;
    for (int at = 0; at < L && at < 2049; ) {
        int nx, a = ws_edit_unit(at, &nx, lb, sizeof lb); const int ln = lk_ws_el[at] - lk_ws_etop; (void)a;
        if (ln >= 0 && ln < maxl && lk_ws_ebuf[at] != '\n') {
            if (lb[0]) ws_text(x + lk_ws_ex[at], y + ln * 14, lb, lk_ws_protected(lk_ws_ebuf, at, nx) ? WS_GOLD : WS_DIMG, 0);
            else { const char *t = lk_ws_ebuf + at; uint32_t cp = lk_ws_utf8(&t); lk_ws_ch(&lk_ws_f[0], (x + lk_ws_ex[at]) * lk_ws_sc, (y + ln * 14 - 3) * lk_ws_sc, cp, lk_ws_sc, WS_WHITE); }
        }
        at = nx;
    }
    { const int c = lk_ws_ecur < 2049 ? lk_ws_ecur : 2048, ln = lk_ws_el[c] - lk_ws_etop; if (ln >= 0 && ln < maxl) ws_rect(x + lk_ws_ex[c], y + ln * 14 - 2, 1, 13, WS_GOLD); }
    if (lk_ws_etop > 0) ws_text(x + w - 8, y - 4, "^", WS_DIMG, 0);
}
static void lk_ws_edit_click(int mx, int my) {   /* a click into the text being typed puts the cursor there (never inside a code) */
    const int L = (int)strlen(lk_ws_ebuf), line = (my - lk_ws_eby + 2) / 14 + lk_ws_etop; int best = L, bd = 1 << 30;
    for (int at = 0; at <= L && at < 2049; ) {
        if (lk_ws_el[at] == line) { int d = abs(lk_ws_ex[at] + lk_ws_ebx - mx); if (d < bd) { bd = d; best = at; } }
        if (at == L) break;
        char lb[48]; int nx; ws_edit_unit(at, &nx, lb, sizeof lb); at = nx;
    }
    if (bd < (1 << 30)) lk_ws_ecur = best;
}
static void ws_sel(int x0, int y0, int x1, int y1) {   /* selected row: lighter bar + golden corners */
    y0++; ws_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, WS_HI);   /* (one pixel lower: the row above keeps its letters' feet) */
    ws_rect(x0, y0, 7, 1, WS_GOLD); ws_rect(x0, y0, 1, 4, WS_GOLD); ws_rect(x1 - 6, y0, 7, 1, WS_GOLD); ws_rect(x1, y0, 1, 4, WS_GOLD);
    ws_rect(x0, y1, 7, 1, WS_GOLD); ws_rect(x0, y1 - 3, 1, 4, WS_GOLD); ws_rect(x1 - 6, y1, 7, 1, WS_GOLD); ws_rect(x1, y1 - 3, 1, 4, WS_GOLD);
}
static const char *lk_ws_namecode(const char *key) {   /* {=key} in a text = that character's name as the game prints it in the shown language (own > current > English), NULL unknown */
    if (lk_ws_lang >= 0 && lk_ws_lang < lk_ws_nlang) { const lk_ws_lang_t *g = &lk_ws_langs[lk_ws_lang];
        for (int i = g->r0; i < g->r1; i++) { const lk_ws_row_t *r = &lk_ws_rows[i]; if (!strcmp(r->blk, "charnames") && !strcmp(r->key, key)) return *r->mod ? r->mod : *r->cur ? r->cur : lk_ws_orig(r); } }
    for (int i = 0; i < lk_ws_nkv; i++) if (lk_ws_kv[i].t == 'C' && !strcmp(lk_ws_kv[i].a, key)) return lk_ws_kv[i].b;
    return NULL;
}
static void ws_clean(const char *s, char *d, int n) {   /* a text for the list: layout codes out, {Item} -> (Item), line breaks -> space */
    int o = 0;
    while (*s && o < n - 8) {
        if (*s == '{') { const char *e = strchr(s, '}'); if (!e) break; int L = (int)(e - s - 1); char k[40]; snprintf(k, sizeof k, "%.*s", L < 39 ? L : 39, s + 1); s = e + 1;
            if (!strcmp(k, "SoftNewLine") || !strcmp(k, "NewLine") || !strcmp(k, "BreakSpace")) { if (o && d[o - 1] != ' ') d[o++] = ' '; continue; }
            if (!strncmp(k, "Wait", 4) || !strncmp(k, "Continue", 8) || !strcmp(k, "Speaker") || !strncmp(k, "Ctl", 3) || !strncmp(k, "Pause", 5) || !strcmp(k, "BreakPoint") || !strcmp(k, "Hyphen")) continue;
            if (k[0] == '=') { const char *nm = lk_ws_namecode(k + 1); int L2 = (int)strlen(nm ? nm : k + 1); if (o + L2 < n - 8) { memcpy(d + o, nm ? nm : k + 1, (size_t)L2); if (!nm && d[o] >= 'a' && d[o] <= 'z') d[o] -= 32; o += L2; } continue; }   /* the name itself */
            int L2 = (int)strlen(k); if (o + L2 + 2 < n - 8) { d[o++] = '('; memcpy(d + o, k, (size_t)L2); o += L2; d[o++] = ')'; } continue; }
        if (*s == '\n' || *s == '|' || *s == '#') { if (o && d[o - 1] != ' ') d[o++] = ' '; s++; continue; }   /* (Japanese lines / pages, Friday's lines) */
        d[o++] = *s++;
    }
    d[o] = 0;
}
static const char *const lk_ws_tabs[7] = { "Music", "Texts", "Names", "Mods", "Sound effects", "Rooms", "Animations" };
static const char *const lk_ws_filters[4] = { "All", "Changed", "Not translated", "Refused" };

static void lk_ws_tabbar(void) {   /* (2026-12-17, sixth tab Animations: at 480 logical px the names did not fit - the room was measured with 'R1' while the keyboard cap reads 'PgDn';
   now: the real cap, then the gold MOD label goes, gaps down to 6, and last the other tabs' names are cut with '...', the selected one stays whole) */
    const int LW = lk_ws_LW, n = lk_ws_ntab(); ws_box(6, 4, LW - 7, 26, WS_PUR);
    int tot = 0, wsel = 0; for (int j = 0; j < n; j++) { const int w = ws_tw(lk_ws_tr(lk_ws_tabs[lk_ws_order[j]])); tot += w; if (lk_ws_order[j] == lk_ws_tab) wsel = w; }
    const int rw = ws_tw(lk_ws_cap("R1")) + 7, xmod = 16 + ws_tw("MOD") + 10 + ws_tw(lk_ws_cap("L1")) + 7 + 12, mod = tot + n * 10 <= LW - 16 - xmod - rw;
    int x = 16; if (mod) x = ws_text(x, 11, "MOD", WS_GOLD, 0) + 10;
    x = ws_key(x, 11, lk_ws_cap("L1")) + 12;
    const int room = LW - 16 - x - rw; int gap = 20, maxw = 0;
    if (tot + n * gap > room) gap = (room - tot) / n;
    if (gap < 6) { gap = 6; if (n > 1) { maxw = (room - n * gap - wsel) / (n - 1); if (maxw < 12) maxw = 12; } }   /* names still too wide: the others are cut */
    for (int j = 0; j < n; j++) { const int i = lk_ws_order[j]; const char *nm = lk_ws_tr(lk_ws_tabs[i]); int w = ws_tw(nm); const int cut = maxw && i != lk_ws_tab && w > maxw;
        if (cut) w = maxw;
        if (i == lk_ws_tab) { const int pd = gap / 2 < 5 ? gap / 2 : 5; ws_rect(x - pd, 7, w + 2 * pd, 17, WS_HI); ws_rect(x - pd, 23, w + 2 * pd, 1, WS_GOLD); }   /* (narrow gaps: the bar stays off the neighbours) */
        ws_text(x, 11, nm, i == lk_ws_tab ? WS_WHITE : WS_GREY, cut ? maxw : 0); ws_hit(x - gap / 2 + 4, 6, x + w + gap / 2 - 4, 25, WSH_TAB, i, NULL); x += w + gap; }
    ws_key(x, 11, lk_ws_cap("R1"));
}
static int lk_ws_foot_dark;   /* the room editor's footer: its own dark panel instead of the purple box (2026-12-18, user) */
static void lk_ws_footer(const char *const *keys, const char *right) {   /* keys = pairs (cap, word), NULL ends */
    const int LW = lk_ws_LW, LH = lk_ws_LH; if (lk_ws_foot_dark) { ws_rect(7, LH - 24, LW - 14, 19, 0xFF242838u); ws_rect(6, LH - 23, 1, 17, 0xFF242838u); ws_rect(LW - 7, LH - 23, 1, 17, 0xFF242838u); } else ws_box(6, LH - 24, LW - 7, LH - 5, WS_PUR);
    int n = 0; while (keys[n]) n += 2;
    int full = 12, caps = 12, wwd[32] = { 0 }; uint8_t sw[32]; for (int i = 0; i < n; i += 2) { int kw = ws_tw(lk_ws_cap(keys[i])) + 7 + 3, ww = ws_tw(lk_ws_tr(keys[i + 1])) + 12; full += kw + ww; caps += (i == 0 || i == n - 2) ? kw + ww : kw + 6; if (i / 2 < 32) { wwd[i / 2] = ww; sw[i / 2] = 1; } }
    const int room = LW - 24, mode = full <= room ? 0 : caps <= room ? 1 : 2;   /* narrow window: middle keys lose their word (1), or only the first and the last key (2) */
    if (mode == 1) { int t = full; while (t > room) { int bi = -1; for (int i = 2; i < n - 2 && i / 2 < 32; i += 2) if (sw[i / 2] && (bi < 0 || wwd[i / 2] > wwd[bi / 2])) bi = i; if (bi < 0) break; sw[bi / 2] = 0; t -= wwd[bi / 2] - 6; } }   /* bug test 2026-12-12: only as many words go as needed, the longest first (German lost all four middle words for one too many) */
    int x = 12; for (int i = 0; i < n; i += 2) { const int edge = i == 0 || i == n - 2;
        if (mode == 2 && !edge) continue;
        const int kx = x; x = ws_key(x, LH - 18, lk_ws_cap(keys[i])) + 3;   /* (the role key stays the hit key) */
        if (mode == 0 || edge || (i / 2 < 32 && sw[i / 2])) x = ws_text(x, LH - 18, lk_ws_tr(keys[i + 1]), WS_WHITE, 0) + 12; else x += 3;
        ws_hit(kx - 2, LH - 22, x - 4, LH - 6, WSH_KEY, 0, keys[i]); }
    if (right) { const char *r = lk_ws_tr(right); int rx = LW - 12 - ws_tw(r); if (rx > x) ws_text(rx, LH - 18, r, lk_ws_foot_dark ? WS_GOLD : WS_GREY, 0); }   /* only when there is room */
}

/* ---------- "how it looks in the game": the game's line breaking (PrintString_CheckLineWidth / LK_LGWRAP: a word that would end past x 276 starts a new line,
   {SoftNewLine} breaks, 3 lines per text box, {ContinuePrompt} / {NewLinePrompt} start the next box), measured with the game font's letter widths (ROM, MainFontPtr $022E84:
   the last column + 3; other letters ~ the workshop font + 1); drawn with the workshop font, so the breaks and the number of boxes are right, the letter shapes are not ---------- */
static int lk_ws_gw(uint32_t cp) {
    static const char MAIN[] = " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz*.,?!/<>:-'\"%#&()=";
    extern uint16_t bus_read16(uint32_t a); extern uint32_t bus_read32(uint32_t a);
    if (cp == ' ') return 8;
    const char *m = cp < 128 ? strchr(MAIN, (int)cp) : NULL;
    if (m && cp) { uint32_t font = bus_read32(0x022E84u); int last = -1; uint16_t gi = (uint16_t)(m - MAIN);
        for (int r = 0; r < 15; r++) { uint16_t v = bus_read16(font + 30u * gi + 2u * (uint32_t)r); for (int k = 0; k < 12; k++) if ((v & (0x8000 >> k)) && k > last) last = k; }
        return last + 3; }
    return lk_ws_adv(&lk_ws_f[0], cp) + 1;
}
static char lk_ws_pvl[200][300]; static int lk_ws_pvo[200], lk_ws_pvn;   /* the preview's lines and the byte offset each starts at */
static int ws_preview(int x, int y, int w, const char *t0, int maxh, int focus) {   /* the lines as the game breaks them, a window of them around byte 'focus' (-1 = from the top);
       the game shows 3 lines and pushes them up: a thin line marks every third; returns the height used */
    const char *t = t0; int lx = 0, indent = 0, nl = 0; const int XMAX = 268, bw = w < 296 ? w : 296;
    lk_ws_pvn = 1; lk_ws_pvl[0][0] = 0; lk_ws_pvo[0] = 0;
    if (!strncmp(t, "{Speaker}", 9)) {   /* the game writes the speaker's name first and indents the following lines (checked against the game, 2026-12-02) */
        const char *sp = getenv("LANDSTALKER_WSPREVIEW_SPEAKER"); char nm[64]; snprintf(nm, sizeof nm, "%s: ", sp && *sp ? sp : lk_ws_tr("Name"));   /* test aid: the speaker's name in the preview */
        for (const char *q = nm; *q; ) lx += lk_ws_gw(lk_ws_utf8(&q));
        snprintf(lk_ws_pvl[0], sizeof lk_ws_pvl[0], "%s", nm); indent = 16; t += 9; }
    #define WS_NEWLINE(at) do { if (lk_ws_pvn < 200) { nl = lk_ws_pvn++; lk_ws_pvo[nl] = (int)(at); snprintf(lk_ws_pvl[nl], sizeof lk_ws_pvl[nl], "%s", indent ? "  " : ""); } lx = indent; } while (0)
    #define WS_ADD(str, n) do { size_t L_ = strlen(lk_ws_pvl[nl]); if (L_ + (size_t)(n) < sizeof lk_ws_pvl[nl] - 1) { memcpy(lk_ws_pvl[nl] + L_, (str), (size_t)(n)); lk_ws_pvl[nl][L_ + (n)] = 0; } } while (0)
    const char *p = t;
    while (*p) {
        const int at = (int)(p - t0);
        if (*p == '{') { const char *e = strchr(p, '}'); if (!e) break; int L = (int)(e - p - 1); char k[40]; snprintf(k, sizeof k, "%.*s", L < 39 ? L : 39, p + 1); p = e + 1;
            if (!strcmp(k, "SoftNewLine") || !strcmp(k, "NewLine") || !strcmp(k, "ContinuePrompt") || !strcmp(k, "NewLinePrompt")) { WS_NEWLINE(p - t0); continue; }
            if (!strncmp(k, "Wait", 4) || !strcmp(k, "Speaker") || !strncmp(k, "Ctl", 3) || !strncmp(k, "Pause", 5) || !strcmp(k, "BreakPoint") || !strcmp(k, "Hyphen")) continue;
            char lb[48]; const char *nm = k[0] == '=' ? lk_ws_namecode(k + 1) : NULL; snprintf(lb, sizeof lb, nm ? "%s" : "(%s)", nm ? nm : k[0] == '=' ? k + 1 : k);   /* {=name}: the name as the game prints it (was '(wally)': wrong width = wrong line breaks; review 2026-12-02) */
            int ww = 0; for (const char *q = lb; *q; ) ww += lk_ws_gw(lk_ws_utf8(&q));
            if (lx > indent && lx + ww > XMAX) WS_NEWLINE(at);
            WS_ADD(lb, strlen(lb)); lx += ww; continue; }
        if (*p == '\n' || *p == '|' || *p == '#') { p++; WS_NEWLINE(p - t0); continue; }   /* (a typed line break; Japanese / Friday lines and pages) */
        if (*p == ' ') { if (lx > indent) { WS_ADD(" ", 1); lx += 8; } p++; continue; }
        const char *q = p; int ww = 0; while (*q && *q != ' ' && *q != '{' && *q != '|' && *q != '#' && *q != '\n') ww += lk_ws_gw(lk_ws_utf8(&q));   /* one word */
        if (lx > indent && lx + ww > XMAX) { size_t L = strlen(lk_ws_pvl[nl]); if (L && lk_ws_pvl[nl][L - 1] == ' ') lk_ws_pvl[nl][L - 1] = 0; WS_NEWLINE(at); }
        WS_ADD(p, q - p); lx += ww; p = q;
    }
    #undef WS_NEWLINE
    #undef WS_ADD
    while (lk_ws_pvn > 1 && !lk_ws_pvl[lk_ws_pvn - 1][strspn(lk_ws_pvl[lk_ws_pvn - 1], " ")]) lk_ws_pvn--;   /* no empty last line */
    int fl = 0; if (focus >= 0) for (int i = 0; i < lk_ws_pvn; i++) if (lk_ws_pvo[i] <= focus) fl = i;   /* the line with the cursor */
    int rows = (maxh - 12) / 15; if (rows < 3) rows = 3; if (rows > lk_ws_pvn) rows = lk_ws_pvn;
    int first = focus >= 0 ? fl - rows / 2 : 0; if (first + rows > lk_ws_pvn) first = lk_ws_pvn - rows; if (first < 0) first = 0;
    const int h = rows * 15 + 10;
    ws_rect(x, y, bw, h, WS_WHITE); ws_rect(x + 1, y + 1, bw - 2, h - 2, WS_DARK);
    for (int k = 0; k < rows; k++) { const int li = first + k, yy = y + 6 + k * 15;
        if (focus >= 0 && li == fl) ws_rect(x + 2, yy - 2, 2, 13, WS_GOLD);   /* the line being typed */
        ws_text(x + 6, yy, lk_ws_pvl[li], WS_WHITE, bw - 10);
        if (li % 3 == 2 && k < rows - 1) ws_rect(x + 4, yy + 12, bw - 8, 1, WS_HI); }   /* after 3 lines the game pushes the text up */
    int yy = y + h + 2;
    if (first > 0 || first + rows < lk_ws_pvn) { char m[120]; snprintf(m, sizeof m, "%s %d-%d / %d", lk_ws_tr("Lines"), first + 1, first + rows, lk_ws_pvn); ws_text(x, yy, m, WS_DIMG, w); yy += 14; }
    return yy - y;
}
static size_t lk_ws_ulen(const char *t) { size_t n = 0; while (*t) { lk_ws_utf8(&t); n++; } return n; }   /* letters (not bytes) */
static void lk_ws_page_texts(void) {
    const int LW = lk_ws_LW, LH = lk_ws_LH, y0 = 30, y1 = LH - 29, xl1 = LW * 42 / 100;
    lk_ws_pick_lang(); lk_ws_build_vis();
    /* left: search, language + filter, the list */
    ws_box(6, y0, xl1, y1, WS_PUR);
    { int x = ws_text(13, y0 + 6, lk_ws_tr("Search"), WS_WHITE, 0) + 6; ws_rect(x, y0 + 3, xl1 - 8 - x, 17, lk_ws_searching ? WS_GOLD : WS_DARK); ws_rect(x + 1, y0 + 4, xl1 - 10 - x, 15, WS_DARK);   /* 17 high around Galmuri's caps + descenders (user 2026-12-02) */
      ws_hit(x, y0 + 3, xl1 - 8, y0 + 20, WSH_SEARCH, 0, NULL); int ex = ws_text(x + 3, y0 + 6, lk_ws_search, WS_WHITE, xl1 - 16 - x); if (lk_ws_searching) ws_rect(ex, y0 + 5, 1, 13, WS_GOLD);
      else if (!lk_ws_search[0]) ws_text(x + 3, y0 + 6, "R3 / Ctrl+F", WS_DIMG, 0); }
    { char t[160]; snprintf(t, sizeof t, "%s: %s   %s: %s   (%d)", lk_ws_tr("Language"), lk_ws_nlang ? lk_ws_langs[lk_ws_lang].name : "-", lk_ws_tr("Filter"), lk_ws_tr(lk_ws_filters[lk_ws_filter]), lk_ws_nvis); ws_text(13, y0 + 23, t, WS_GREY, xl1 - 20); }
    const int ly = y0 + 41, rows = (y1 - 4 - ly) / 14;
    ws_hit(6, ly - 4, xl1, y1, WSH_LIST, 0, NULL);   /* the wheel scrolls the list */
    if (lk_ws_sel < lk_ws_top) lk_ws_top = lk_ws_sel;
    if (lk_ws_sel >= lk_ws_top + rows) lk_ws_top = lk_ws_sel - rows + 1;
    if (lk_ws_top < 0) lk_ws_top = 0;
    if (!lk_ws_nvis) ws_text(13, ly + 2, lk_ws_tr(lk_ws_dstate < 0 ? "No data (modws.dat missing)" : lk_ws_tab == 2 ? "No names for this filter" : "No texts for this filter"), WS_GREY, xl1 - 20);
    if (lk_ws_sel >= lk_ws_top && lk_ws_sel < lk_ws_top + rows && lk_ws_sel < lk_ws_nvis) { const int y = ly + (lk_ws_sel - lk_ws_top) * 14; ws_sel(9, y - 2, xl1 - 9, y + 13); }   /* bar first (it reaches 1 px into the row above: drawn under its letters): 2 px above and below the capitals (user 2026-12-02) */
    for (int k = 0; k < rows && lk_ws_top + k < lk_ws_nvis; k++) {
        const int vi = lk_ws_top + k; const lk_ws_row_t *r = &lk_ws_rows[lk_ws_vis[vi]]; const int y = ly + k * 14;
        ws_hit(9, y, xl1 - 9, y + 13, WSH_ROW, vi, NULL);
        const int kw = lk_ws_tab == 2 ? 62 : 43;   /* key column (Names: 'friday', 'prospero' ...) */
        char kb[24]; { const char *c = strrchr(r->key, ':'); snprintf(kb, sizeof kb, "%s", c ? c + 1 : r->key); } ws_text(13, y + 1, kb, vi == lk_ws_sel ? WS_GOLD : WS_GREY, kw - 4);
        char tb[400]; const char *src = *r->mod ? r->mod : *r->cur ? r->cur : lk_ws_orig(r); ws_clean(src, tb, sizeof tb);
        ws_text(13 + kw, y + 1, tb, *r->mod ? WS_GREEN : *r->cur ? WS_WHITE : WS_DIMG, xl1 - 21 - kw);
    }
    if (lk_ws_nvis > rows) { int bh = (y1 - ly - 4) * rows / lk_ws_nvis; if (bh < 6) bh = 6; int by = ly - 2 + (y1 - ly - 4 - bh) * lk_ws_top / (lk_ws_nvis - rows); ws_rect(xl1 - 6, ly - 2, 2, y1 - ly - 4, WS_DARK); ws_rect(xl1 - 6, by, 2, bh, WS_GREY); }
    /* right: original, current, own text */
    const int xr0 = xl1 + 6, xr1 = LW - 7, tw = xr1 - xr0 - 16; ws_box(xr0, y0, xr1, y1, WS_PUR);
    int y = y0 + 7;
    if (lk_ws_nvis) {
        const lk_ws_row_t *r = &lk_ws_rows[lk_ws_vis[lk_ws_sel]]; char tb[1200];
        { char h[120]; snprintf(h, sizeof h, "%s   %s %s", lk_ws_tr(lk_ws_sub(r->blk) ? "Original (English reference)" : "Original (from your ROM)"), r->blk, r->key);   /* sub-blocks: our English (lang/en_ending.json / en_items.json) */ ws_text(xr0 + 8, y, h, WS_GOLD, tw); }
        ws_clean(lk_ws_orig(r), tb, sizeof tb); y += 14 * ws_wrap(xr0 + 8, y + 14, tw, 4, tb, WS_WHITE) + 22;
        ws_text(xr0 + 8, y, lk_ws_tr("Current"), WS_GOLD, 0); ws_clean(*r->cur ? r->cur : "-", tb, sizeof tb); y += 14 * ws_wrap(xr0 + 8, y + 14, tw, 4, tb, *r->cur ? WS_WHITE : WS_DIMG) + 22;
        const int nmp = lk_ws_tab == 2, bh = nmp ? 18 : 76;   /* (texts: 5 lines of 14 + 4 above + the last line's descenders) */   /* Names: a one-line field and the name in a dialogue line */
        ws_text(xr0 + 8, y, lk_ws_tr(nmp ? "Your name" : "Your text"), WS_GOLD, 0); y += 14;
        ws_hit(xr0 + 8, y, xr0 + 8 + tw, y + bh, WSH_EDIT, 0, NULL);
        ws_rect(xr0 + 8, y, tw, bh, lk_ws_editing ? WS_GOLD : WS_GREY); ws_rect(xr0 + 9, y + 1, tw - 2, bh - 2, WS_DARK);
        const int ty = nmp ? 3 : 4;   /* names: one line centred in the 18 px field */
        if (lk_ws_editing) ws_edit_draw(xr0 + 13, y + ty, tw - 10, nmp ? 1 : 5);
        else { ws_clean(*r->mod ? r->mod : "", tb, sizeof tb); ws_wrap(xr0 + 13, y + ty, tw - 10, nmp ? 1 : 5, tb, WS_GREEN); }
        y += bh + 6;
        if (!nmp && lk_ws_strlike(r->blk) && y < y1 - 90 && (lk_ws_editing ? lk_ws_ebuf[0] : (*r->mod || *r->cur))) {   /* the text boxes as in the game (the text being typed, else the own / current one) */
            const char *raw = lk_ws_editing ? lk_ws_ebuf : *r->mod ? r->mod : r->cur;   /* (typed line breaks are '\n' in the buffer: the preview takes them as they are, offsets = the cursor's) */
            ws_text(xr0 + 8, y, lk_ws_tr("How it looks in the game"), WS_GOLD, tw); y += 14;
            y += ws_preview(xr0 + 8, y, tw, raw, y1 - 26 - y, lk_ws_editing ? lk_ws_ecur : -1);
        }
        if (nmp) {
            const char *nmv = lk_ws_editing ? lk_ws_ebuf : *r->mod ? r->mod : *r->cur ? r->cur : lk_ws_orig(r);
            if (!strcmp(r->blk, "charnames")) { char c[80]; snprintf(c, sizeof c, "%d / 12 %s", (int)strlen(nmv) ? (int)lk_ws_ulen(nmv) : 0, lk_ws_tr("letters")); ws_text(xr0 + 8, y, c, lk_ws_ulen(nmv) > 12 ? WS_RED : WS_DIMG, tw); y += 16; }
            ws_text(xr0 + 8, y, lk_ws_tr("In a dialogue"), WS_GOLD, 0); y += 14;
            ws_rect(xr0 + 8, y, tw, 34, WS_WHITE); ws_rect(xr0 + 9, y + 1, tw - 2, 32, WS_PUR);
            { char line[300]; snprintf(line, sizeof line, "%s: %s", nmv, lk_ws_tr("Nice to see you!")); ws_wrap(xr0 + 14, y + 6, tw - 12, 2, line, WS_WHITE); }
            y += 40;
            y += 14 * ws_wrap(xr0 + 8, y, tw, 2, lk_ws_tr(!strcmp(r->blk, "charnames") ? "Only for the chosen language, and only with Options > Language > Names = Localized." : !strcmp(r->blk, "ending_jp") ? "Only for the chosen language, and only with Options > Language > Ending = Original." : !strcmp(r->blk, "items_jp") || !strcmp(r->blk, "items_jp_names") ? "Only for the chosen language, and only with Options > Language > Items = Japanese." : "Only for the chosen language."), WS_DIMG) + 4;
        }
        if (lk_ws_msg[0]) y += 14 * ws_wrap(xr0 + 8, y, tw, 3, lk_ws_msg, lk_ws_msgcol) + 4;
        if (r->refused) ws_text(xr0 + 8, y, lk_ws_tr("Refused by the last build: the translation stays"), WS_RED, tw);
    }
    { int nm = 0, nr = 0; if (lk_ws_nlang) for (int i = lk_ws_langs[lk_ws_lang].r0; i < lk_ws_langs[lk_ws_lang].r1; i++) { nm += *lk_ws_rows[i].mod != 0; nr += lk_ws_rows[i].refused; }
      char t[120]; snprintf(t, sizeof t, "%d %s, %d %s", nm, lk_ws_tr(lk_ws_tab == 2 ? "changed" : "texts changed"), nr, lk_ws_tr("problems"));
      if (!lk_ws_sw_texts) ws_text(xr0 + 8, y1 - 18, lk_ws_tr("Own texts are switched off (page Mods)."), WS_GOLD, tw); else ws_text(xr0 + 8, y1 - 18, t, nr ? WS_RED : WS_GREEN, tw); }
    static const char *const keys[] = { "A", "Edit", "Y", "Reset", "X", "Filter", "SELECT", "Language", "R3", "Search", "START", "Apply", "B", "Back", NULL };
    static const char *const ekeys[] = { "Enter", "Done", "Shift+Enter", "New line", "Esc", "Cancel", "Ctrl+Z", "Undo", NULL };
    static const char *const skeys[] = { "Enter", "Done", "Esc", "Search off", NULL };
    static const char *const nekeys[] = { "Enter", "Done", "Esc", "Cancel", "Ctrl+Z", "Undo", NULL };
    if (lk_ws_editing) lk_ws_footer(lk_ws_tab == 2 ? nekeys : ekeys, NULL); else if (lk_ws_searching) lk_ws_footer(skeys, NULL); else lk_ws_footer(keys, lk_ws_applying ? "Applying ..." : lk_ws_pending[lk_ws_lang] ? "Not applied yet" : NULL);
}

/* ---------- the Music page (tools/musicmod/musicmod.c plays the songs; the list of pieces = the reference disassembly's SND_Music names) ---------- */
extern int lk_musmod_count(void), lk_musmod_vol(int num), lk_musmod_playing(void), lk_musmod_last(void), lk_musmod_save(const char *dir);
extern const char *lk_musmod_file(int num); extern float lk_musmod_level(int num); extern void lk_musmod_set(int num, const char *path, int vol);
extern void lk_musmod_preview(const char *path, int vol); extern int lk_musmod_previewing(void), lk_musmod_origpv(int num);
typedef struct { unsigned char num, kind; const char *name; } lk_ws_piece_t;   /* kind 0 loop, 1 short (the game waits for its end: original only for now), 2 scene */
static const lk_ws_piece_t lk_ws_pieces[] = {
    { 0x10, 2, "Title" }, { 0x11, 2, "Intro" }, { 0x01, 0, "Town" }, { 0x24, 0, "Happy village" }, { 0x15, 0, "Twinkle village" }, { 0x14, 0, "Empty town" }, { 0x23, 0, "Evil village" },
    { 0x0E, 0, "Harbour" }, { 0x21, 0, "Church" }, { 0x13, 0, "Overworld 1" }, { 0x12, 0, "Overworld 2" }, { 0x03, 0, "Cave" }, { 0x02, 0, "Dungeon" }, { 0x0A, 0, "Crypt" },
    { 0x2B, 0, "Labyrinth" }, { 0x25, 0, "Palace 1" }, { 0x26, 0, "Palace 2" }, { 0x2A, 0, "Kazalt" }, { 0x2F, 0, "Boss" }, { 0x29, 0, "Final boss" }, { 0x22, 0, "Final room" },
    { 0x1F, 0, "Duke chase" }, { 0x16, 0, "Kayla" }, { 0x27, 0, "Map" }, { 0x2C, 2, "Piano" }, { 0x2E, 2, "Spellbook" }, { 0x1D, 2, "Tree warp" }, { 0x28, 2, "Friday cutscene" },
    { 0x2D, 2, "Final cutscene" }, { 0x1B, 2, "Ending" } };   /* (the short pieces moved to the Sound effects page, 2026-12-04) */
#define LK_WS_NP ((int)(sizeof lk_ws_pieces / sizeof *lk_ws_pieces))
static int lk_ws_msel, lk_ws_mtop; static char lk_ws_songs[64][256];
static void lk_ws_musicdir(char *b, size_t n) { snprintf(b, n, "%s/%s", lk_ws_modsdir, lk_ws_tab == 4 ? "sounds" : lk_ws_tab == 6 ? "animations" : "music"); }   /* (the Sound effects page: <mods>/sounds; the Animations page: <mods>/animations) */
static void lk_ws_scan_songs(void) {   /* the song files in <mods>/music: plain names, allowed types (.mp3 / .ogg), sorted */
    char d[1100]; lk_ws_musicdir(d, sizeof d); lk_ws_nsongs = 0;
    DIR *dp = opendir(d); struct dirent *e;
    while (dp && (e = readdir(dp)) != NULL && lk_ws_nsongs < 64) { const char *nm = e->d_name; size_t L = strlen(nm);
        if (nm[0] == '.' || L < 5 || L > 250 || strpbrk(nm, "/\\")) continue;
        if (strcasecmp(nm + L - 4, ".mp3") && strcasecmp(nm + L - 4, ".ogg") && strcasecmp(nm + L - 4, ".wav")) continue;   /* (WAV since the own sound effects, 2026-12-04) */
        snprintf(lk_ws_songs[lk_ws_nsongs++], 256, "%s", nm); }
    if (dp) closedir(dp);
    for (int i = 1; i < lk_ws_nsongs; i++) for (int j = i; j > 0 && strcasecmp(lk_ws_songs[j - 1], lk_ws_songs[j]) > 0; j--) { char t[256]; memcpy(t, lk_ws_songs[j], 256); memcpy(lk_ws_songs[j], lk_ws_songs[j - 1], 256); memcpy(lk_ws_songs[j - 1], t, 256); }
}
static void lk_ws_musicdir_shown(char *b, size_t n) {   /* the music folder as the player's file manager writes it (GitHub #30: 'Mods/music' alone sent a player to the wrong folder) */
    lk_ws_musicdir(b, n);
#ifdef _WIN32
    for (char *q = b; *q; q++) if (*q == '/') *q = '\\';
#endif
}
static void lk_ws_open_musicdir(void) {   /* SELECT / F4 / a click on the path: the music folder in the file manager (made first when missing) */
    char d[1100], url[3400]; size_t o = 0; lk_ws_musicdir(d, sizeof d);
    if (!*lk_ws_modsdir) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Could not open the folder (path below).")); lk_ws_msgcol = WS_RED; return; }
    lk_ws_mkdir(lk_ws_modsdir); lk_ws_mkdir(d);
    o += (size_t)snprintf(url, sizeof url, "file://%s", d[0] == '/' ? "" : "/");
    for (const unsigned char *q = (const unsigned char *)d; *q && o + 4 < sizeof url; q++) {   /* percent-encode everything but plain path letters */
        const unsigned char c = *q == '\\' ? '/' : *q;
        if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || strchr("/._-~:", c)) url[o++] = (char)c;
        else o += (size_t)snprintf(url + o, sizeof url - o, "%%%02X", c);
    }
    url[o] = 0;
    const int ok = SDL_OpenURL(url) == 0;
    printf("modws: open folder %s -> %s\n", url, ok ? "ok" : SDL_GetError());
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(ok ? "The folder opens in the file manager." : "Could not open the folder (path below)."));
    lk_ws_msgcol = ok ? WS_GREEN : WS_RED;
}
static int lk_ws_dd, lk_ws_ddsel, lk_ws_ddtop;   /* the song drop-down of the Music page (user 2026-12-02: 'mit einem Dropdown arbeiten'): open, highlighted entry (0 = Original, 1.. = the songs), first shown */
static void lk_ws_music_change(int dfile, int dvol, int orig) {   /* dfile = 1 + the drop-down entry (1 = Original, 2.. = the songs), left / right: volume, Y: Original */
    const lk_ws_piece_t *pc = &lk_ws_pieces[lk_ws_msel]; char d[1100], path[1400];
    if (lk_musmod_count() < 0) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Own music is switched off (LANDSTALKER_MUSICMOD=0).")); lk_ws_msgcol = WS_GOLD; return; }
    if (pc->kind == 1) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Short pieces keep the original for now (the game waits for their end).")); lk_ws_msgcol = WS_GOLD; return; }
    lk_ws_musicdir(d, sizeof d); if (lk_ws_nsongs < 0) lk_ws_scan_songs();
    const char *cur = lk_musmod_file(pc->num); int vol = lk_musmod_vol(pc->num);
    if (orig) { if (!cur) return; lk_musmod_set(pc->num, NULL, 100); }
    else if (dfile) {
        const int k = dfile - 2;   /* -1 = Original */
        if (k < 0 || k >= lk_ws_nsongs) { if (!cur) return; lk_musmod_set(pc->num, NULL, 100); }
        else { if (cur && !strcmp(cur, lk_ws_songs[k])) return; snprintf(path, sizeof path, "%s/%s", d, lk_ws_songs[k]); lk_musmod_set(pc->num, path, cur ? vol : 100); }
    }
    else if (dvol) { if (!cur) return; vol += dvol; snprintf(path, sizeof path, "%s/%s", d, cur); lk_musmod_set(pc->num, path, vol < 0 ? 0 : vol > 200 ? 200 : vol); }
    lk_ws_mkdir(d);
    if (lk_musmod_previewing()) { lk_musmod_preview(NULL, 0); const char *nf = lk_musmod_file(pc->num); if (nf) { char pp[1400]; snprintf(pp, sizeof pp, "%s/%s", d, nf); lk_musmod_preview(pp, lk_musmod_vol(pc->num)); } else lk_musmod_origpv(pc->num); }   /* the preview follows the change (Original: the game's piece) */
    int ok = lk_musmod_save(d);
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(ok ? "Saved. Active at once." : "Could not save!")); lk_ws_msgcol = ok ? WS_GREEN : WS_RED;
}
static void lk_ws_music_origpv(int num) {   /* X on Original (GitHub #30, Paul: hear the game's own piece): the sound state is saved and put back when it stops */
    if (lk_musmod_origpv(num)) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_trk("Listening to the original ... ([X] stops it, then the game's music goes on)")); lk_ws_msgcol = WS_GOLD; }
    else { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("The original piece cannot be played here.")); lk_ws_msgcol = WS_RED; }
}
static void lk_ws_music_preview(void) {   /* X: listen to the selected piece's song alone, or the original piece (again = stop) */
    if (lk_musmod_previewing()) { lk_musmod_preview(NULL, 0); lk_ws_msg[0] = 0; return; }
    const lk_ws_piece_t *pc = &lk_ws_pieces[lk_ws_msel]; const char *f = lk_musmod_file(pc->num); char d[1100], path[1400];
    if (!f) { lk_ws_music_origpv(pc->num); return; }
    lk_ws_musicdir(d, sizeof d); snprintf(path, sizeof path, "%s/%s", d, f); lk_musmod_preview(path, lk_musmod_vol(pc->num));
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_trk("Listening ... ([X] stops it, the game is silent meanwhile)")); lk_ws_msgcol = WS_GOLD;
}
static void lk_ws_dd_open(void) {   /* A / a click on the song field: the list of the songs found (and Original) */
    const lk_ws_piece_t *pc = &lk_ws_pieces[lk_ws_msel];
    if (lk_musmod_count() < 0) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Own music is switched off (LANDSTALKER_MUSICMOD=0).")); lk_ws_msgcol = WS_GOLD; return; }
    if (pc->kind == 1) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Short pieces keep the original for now (the game waits for their end).")); lk_ws_msgcol = WS_GOLD; return; }
    lk_ws_scan_songs();   /* (songs copied in meanwhile are found) */
    if (!lk_ws_nsongs) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("No songs found: put .ogg or .mp3 files into the music folder.")); lk_ws_msgcol = WS_GOLD; return; }
    const char *cur = lk_musmod_file(pc->num); lk_ws_ddsel = 0; lk_ws_ddtop = 0;
    for (int i = 0; cur && i < lk_ws_nsongs; i++) if (!strcmp(lk_ws_songs[i], cur)) lk_ws_ddsel = i + 1;
    lk_ws_dd = 1; lk_ws_msg[0] = 0;
}
static void lk_ws_dd_take(void) { lk_ws_dd = 0; lk_ws_music_change(lk_ws_ddsel + 1, 0, 0); }
static void lk_ws_dd_listen(void) {   /* X in the drop-down: listen to the highlighted song (again = stop) */
    if (lk_musmod_previewing()) { lk_musmod_preview(NULL, 0); lk_ws_msg[0] = 0; return; }
    if (lk_ws_ddsel == 0) { lk_ws_music_origpv(lk_ws_pieces[lk_ws_msel].num); return; }   /* the Original entry: the game's piece */
    if (lk_ws_ddsel < 1 || lk_ws_ddsel > lk_ws_nsongs) return;
    const lk_ws_piece_t *pc = &lk_ws_pieces[lk_ws_msel]; const char *cur = lk_musmod_file(pc->num); char d[1100], path[1400];
    lk_ws_musicdir(d, sizeof d); snprintf(path, sizeof path, "%s/%s", d, lk_ws_songs[lk_ws_ddsel - 1]);
    lk_musmod_preview(path, cur && !strcmp(cur, lk_ws_songs[lk_ws_ddsel - 1]) ? lk_musmod_vol(pc->num) : 100);
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_trk("Listening ... ([X] stops it, the game is silent meanwhile)")); lk_ws_msgcol = WS_GOLD;
}
static int lk_ws_esel;   /* (the Sound effects row, defined with its page below) */
static int lk_ws_pvkey = -1; static char lk_ws_pvmsg[sizeof lk_ws_msg];
static void lk_ws_pvwatch(void) {   /* each frame of the Music / Sound effects page: a preview belongs to the row (and drop-down entry) it was started on.
                                       Moving the selection stops it, so ONE press of the listen button plays the new row (user 2026-12-04); a finished preview takes its 'Listening' line with it */
    const int key = lk_ws_tab * 100000 + (lk_ws_dd ? 50000 + lk_ws_ddsel : 0) + (lk_ws_tab == 4 ? lk_ws_esel : lk_ws_msel);
    if (!lk_musmod_previewing()) { if (lk_ws_pvkey >= 0 && !strcmp(lk_ws_msg, lk_ws_pvmsg)) lk_ws_msg[0] = 0; lk_ws_pvkey = -1; return; }
    if (lk_ws_pvkey < 0) { lk_ws_pvkey = key; snprintf(lk_ws_pvmsg, sizeof lk_ws_pvmsg, "%s", lk_ws_msg); return; }
    if (key != lk_ws_pvkey) { lk_musmod_preview(NULL, 0); if (!strcmp(lk_ws_msg, lk_ws_pvmsg)) lk_ws_msg[0] = 0; lk_ws_pvkey = -1; }
}
static void lk_ws_page_music(void) {
    lk_ws_pvwatch();
    const int LW = lk_ws_LW, LH = lk_ws_LH, y0 = 30, y1 = LH - 29, xl1 = LW * 58 / 100;
    if (lk_ws_nsongs < 0) lk_ws_scan_songs();
    ws_box(6, y0, xl1, y1, WS_PUR);
    const int cx1 = 14, cx2 = 14 + (xl1 - 20) * 42 / 100, cx3 = 14 + (xl1 - 20) * 60 / 100;
    ws_text(cx1, y0 + 6, lk_ws_tr("PIECE"), WS_GOLD, 0); ws_text(cx2, y0 + 6, lk_ws_tr("KIND"), WS_GOLD, 0); ws_text(cx3, y0 + 6, lk_ws_tr("YOUR SONG"), WS_GOLD, 0);
    const int ly = y0 + 22, rows = (y1 - 4 - ly) / 14, playing = lk_musmod_playing(), last = lk_musmod_last();
    if (lk_ws_msel < lk_ws_mtop) lk_ws_mtop = lk_ws_msel;
    if (lk_ws_msel >= lk_ws_mtop + rows) lk_ws_mtop = lk_ws_msel - rows + 1;
    ws_hit(6, ly - 4, xl1, y1, WSH_LIST, 0, NULL);
    if (lk_ws_msel >= lk_ws_mtop && lk_ws_msel < lk_ws_mtop + rows) { const int y = ly + (lk_ws_msel - lk_ws_mtop) * 14; ws_sel(9, y - 2, xl1 - 9, y + 13); }   /* bar first, 2 px above / below the capitals */
    for (int k = 0; k < rows && lk_ws_mtop + k < LK_WS_NP; k++) {
        const int i = lk_ws_mtop + k; const lk_ws_piece_t *pc = &lk_ws_pieces[i]; const int y = ly + k * 14; const char *f = lk_musmod_file(pc->num);
        ws_hit(9, y, xl1 - 9, y + 13, WSH_ROW, i, NULL);
        ws_text(cx1, y + 1, lk_ws_tr(pc->name), pc->num == last ? WS_GOLD : WS_WHITE, cx2 - cx1 - 4);
        ws_text(cx2, y + 1, lk_ws_tr(pc->kind == 0 ? "Loop" : pc->kind == 1 ? "Short" : "Scene"), WS_GREY, cx3 - cx2 - 4);
        ws_text(cx3, y + 1, f ? f : lk_ws_tr("Original"), f ? (pc->num == playing ? WS_GOLD : WS_GREEN) : WS_DIMG, xl1 - 12 - cx3);
    }
    if (LK_WS_NP > rows) { int bh = (y1 - ly - 4) * rows / LK_WS_NP; if (bh < 6) bh = 6; int by = ly - 2 + (y1 - ly - 4 - bh) * lk_ws_mtop / (LK_WS_NP - rows); ws_rect(xl1 - 6, ly - 2, 2, y1 - ly - 4, WS_DARK); ws_rect(xl1 - 6, by, 2, bh, WS_GREY); }
    /* right: the selected piece */
    const int xr0 = xl1 + 6, xr1 = LW - 7, tw = xr1 - xr0 - 16; const lk_ws_piece_t *pc = &lk_ws_pieces[lk_ws_msel]; const char *f = lk_musmod_file(pc->num);
    ws_box(xr0, y0, xr1, y1, WS_PUR); int y = y0 + 7; char t[300];
    /* the upper part flows down, the lower block (counts + folder) has fixed places: the upper texts get only the lines left above it
       (user 2026-12-08: the green 'Saved' / gold 'Listening' message lay over 'Songs found' / 'Open folder'; the Sound effects page did this already) */
    const int yb = y1 - 110 - (lk_ws_sw_music ? 0 : 30);
#define LK_WS_MFIT(m) ((yb - y) / 14 > 0 ? ((yb - y) / 14 < (m) ? (yb - y) / 14 : (m)) : 0)   /* lines (at most m) that still fit above the lower block */
    snprintf(t, sizeof t, "%s  ($%02X)", lk_ws_tr(pc->name), pc->num); ws_text(xr0 + 8, y, t, WS_GOLD, tw); y += 16;
    if (pc->num == last && LK_WS_MFIT(2)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_MFIT(2), lk_ws_tr("The game plays this piece now."), WS_GREY);
    y += 6; ws_text(xr0 + 8, y, lk_ws_tr("Song"), WS_WHITE, 0); y += 14;
    ws_rect(xr0 + 8, y, tw, 18, WS_GREY); ws_rect(xr0 + 9, y + 1, tw - 2, 16, WS_DARK); ws_hit(xr0 + 8, y, xr0 + 8 + tw, y + 18, WSH_EDIT, 0, NULL);   /* 18 high: Galmuri caps 11 + descenders (was 14: the letters sat on the edge, user 2026-12-02) */
    ws_text(xr0 + 12, y + 3, f ? f : lk_ws_tr("Original"), f ? WS_WHITE : WS_DIMG, tw - 16); ws_text(xr0 + 8 + tw - 9, y + 3, "v", lk_ws_dd ? WS_GOLD : WS_GREY, 0); const int ddy = y + 18; y += 26;
    if (lk_ws_dd) {}   /* (the open drop-down covers this part: nothing peeks out under it) */
    else if (f && y + 28 <= yb) {
        const int vol = lk_musmod_vol(pc->num); const float lev = lk_musmod_level(pc->num);
        ws_text(xr0 + 8, y, lk_ws_tr("Volume"), WS_WHITE, 0); y += 14;
        const int bw = tw - 40; ws_rect(xr0 + 8, y, bw, 8, WS_DARK); ws_rect(xr0 + 8, y, bw * vol / 200, 8, WS_GOLD); ws_rect(xr0 + 8 + bw / 2, y - 2, 1, 12, WS_WHITE); ws_hit(xr0 + 8, y - 3, xr0 + 8 + bw, y + 10, WSH_VOL, bw, NULL);   /* a click on the bar sets the volume (louder AND quieter by mouse) */
        snprintf(t, sizeof t, "%d%%", vol); ws_text(xr0 + 12 + bw, y - 1, t, WS_WHITE, 0); y += 14;
        if (lev > 0) snprintf(t, sizeof t, "%s x%.2f", lk_ws_tr("Matched to the original music:"), lev); else snprintf(t, sizeof t, "%s", lk_ws_tr("Loudness is being measured ..."));
        if (LK_WS_MFIT(2)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_MFIT(2), t, WS_GREY) + 4;
        if (lk_ws_msg[0] && LK_WS_MFIT(3)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_MFIT(3), lk_ws_msg, lk_ws_msgcol) + 4;   /* (the message before the dim hint: it matters more when space is short) */
        if (LK_WS_MFIT(2)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_MFIT(2), lk_ws_tr("100% = as loud as the original music."), WS_DIMG) + 4;
    } else {
        if (pc->kind == 1 && LK_WS_MFIT(3)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_MFIT(3), lk_ws_tr("Short pieces keep the original for now (the game waits for their end)."), WS_DIMG) + 4;
        if (lk_ws_msg[0] && LK_WS_MFIT(3)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_MFIT(3), lk_ws_msg, lk_ws_msgcol) + 4;
    }
#undef LK_WS_MFIT
    { int n = 0; for (int i = 0; i < LK_WS_NP; i++) n += lk_musmod_file(lk_ws_pieces[i].num) != NULL;
      if (!lk_ws_sw_music) ws_wrap(xr0 + 8, y1 - 136, tw, 2, lk_ws_tr("Own music is switched off (page Mods)."), WS_GOLD);
      snprintf(t, sizeof t, "%s: %d", lk_ws_tr("Songs found"), lk_ws_nsongs); ws_text(xr0 + 8, y1 - 106, t, WS_GREY, tw);
      snprintf(t, sizeof t, "%s: %d / %d", lk_ws_tr("replaced"), n, LK_WS_NP); ws_text(xr0 + 8, y1 - 92, t, WS_GREY, tw);
      { char d[1100]; lk_ws_musicdir_shown(d, sizeof d);   /* the music folder: full path (GitHub #30) + SELECT / F4 / a click = open it in the file manager */
        const int xk = ws_key(xr0 + 8, y1 - 76, lk_ws_cap("SELECT")); ws_text(xk + 5, y1 - 76, lk_ws_tr("Open folder"), WS_WHITE, xr0 + 8 + tw - xk - 5);
        ws_text(xr0 + 8, y1 - 60, lk_ws_tr("Folder"), WS_GREY, tw); ws_wrap(xr0 + 8, y1 - 46, tw, 3, d, WS_DIMG);
        ws_hit(xr0 + 8, y1 - 80, xr0 + 8 + tw, y1 - 4, WSH_KEY, 0, "SELECT"); } }
    if (lk_ws_dd) {   /* the drop-down over the panel: Original + every song found, the chosen one gold */
        const int n = lk_ws_nsongs + 1, x0 = xr0 + 8, w = tw; int vis = (y1 - 6 - ddy - 4) / 14; if (vis > n) vis = n; if (vis < 1) vis = 1;
        if (lk_ws_ddsel < lk_ws_ddtop) lk_ws_ddtop = lk_ws_ddsel; if (lk_ws_ddsel >= lk_ws_ddtop + vis) lk_ws_ddtop = lk_ws_ddsel - vis + 1; if (lk_ws_ddtop > n - vis) lk_ws_ddtop = n - vis; if (lk_ws_ddtop < 0) lk_ws_ddtop = 0;
        const int h = vis * 14 + 4; ws_rect(x0, ddy, w, h, WS_GOLD); ws_rect(x0 + 1, ddy + 1, w - 2, h - 2, WS_DARK);
        ws_hit(x0, ddy, x0 + w, ddy + h, WSH_DDBOX, 0, NULL);
        for (int r = 0; r < vis; r++) { const int k = lk_ws_ddtop + r, yy = ddy + 2 + r * 14; const char *nm = k == 0 ? lk_ws_tr("Original") : lk_ws_songs[k - 1];
            if (k == lk_ws_ddsel) ws_rect(x0 + 2, yy, w - 4, 14, WS_HI);
            ws_text(x0 + 6, yy + 2, nm, (k == 0 ? !f : f && !strcmp(f, nm)) ? WS_GOLD : k == 0 ? WS_DIMG : WS_WHITE, w - 18);
            ws_hit(x0 + 2, yy, x0 + w - 2, yy + 13, WSH_DD, k, NULL); }
        if (lk_ws_ddtop > 0) ws_text(x0 + w - 10, ddy + 3, "^", WS_DIMG, 0);
        if (lk_ws_ddtop + vis < n) ws_text(x0 + w - 10, ddy + h - 15, "v", WS_DIMG, 0);
        static const char *const dkeys[] = { "A", "Take", "X", "Listen", "B", "Close", NULL };
        lk_ws_footer(dkeys, lk_musmod_previewing() ? "Listening ..." : NULL); return;
    }
    static const char *const keys[] = { "A", "Song", "X", "Listen", "Y", "Original", "<>", "Volume", "B", "Back", NULL };
    lk_ws_footer(keys, lk_musmod_previewing() ? "Listening ..." : "Active at once");
}

/* ---------- the Sound effects page (user 2026-12-04): every effect the driver knows + the short pieces that pause the music; for now the originals
   with their measured length (a guide for modders) and a preview.  Lengths: LANDSTALKER_ORIGPV_TEST=600:N headless, LANDSTALKER_WAV, end = last 10 ms block
   above 1 % of the peak (effects with the music volume 0; docs/MUSIC_MOD_IDEAS.md 'Sound effect lengths').  Fanfare 1 $04 / Poisoned $09 are never played
   in the game (only the debug sound menu): not listed. ---------- */
typedef struct { unsigned char num, kind; short cs; const char *name; } lk_ws_sfx_t;   /* kind 1 = the music pauses for it (the game waits for the original's end), 3 = over the music; cs = length in 1/100 s, -1 = repeats */
static const lk_ws_sfx_t lk_ws_sfx[] = {   /* (2026-12-04: the 10 effects the game never plays left out - no inline trap #0, no behaviour script, no speech table, checked on the ROM: $4C $4E $4F $50 $60 $6D $6F $70 $73 $75; $72 is a special character's voice) */
    /* (also: dog whistle $0D left out = the looping music of the one dog scene; $5E = the landing after a jump / fall, $5D = climbing + picking up - the disassembly names of these two are swapped) */
    { 0x05, 1, 196, "Chest opened" }, { 0x06, 1, 527, "Inn rest" }, { 0x07, 1, 221, "Game saved" }, { 0x08, 1, 389, "Healed" }, { 0x0C, 1, 631, "Fanfare 2" },
    { 0x0B, 1, 1524, "Duke fanfare" }, { 0x0F, 1, 124, "Friday appears" }, { 0x53, 3, 34, "Jump" }, { 0x5E, 3, 19, "Landing" }, { 0x54, 3, 62, "Fall" },
    { 0x5D, 3, 10, "Climbing / pick up" }, { 0x51, 3, 12, "Sword swing" }, { 0x52, 3, 24, "Sword hit" }, { 0x77, 3, 25, "Slash" }, { 0x78, 3, 35, "Zak slash" },
    { 0x56, 3, 12, "Throw" }, { 0x5F, 3, 14, "Throw (scene)" }, { 0x63, 3, 23, "Put down" }, { 0x62, 3, 21, "Passage appears" }, { 0x6E, 3, 27, "Thud" },
    { 0x61, 3, 23, "{hero} hurt" }, { 0x64, 3, 28, "{hero} hurt (scene)" }, { 0x65, 3, 107, "{hero} dies" }, { 0x67, 3, 74, "Enemy hit" }, { 0x66, 3, 50, "Enemy dies" },
    { 0x57, 3, 29, "Enemy noise" }, { 0x71, 3, 108, "Fireball" }, { 0x72, 3, 143, "Voice (special character)" }, { 0x5C, 3, 40, "Ghost drains life" }, { 0x7A, 3, 161, "Poison" },
    { 0x69, 3, 70, "Healing / Friday's voice" }, { 0x5A, 3, 91, "Healing (items)" }, { 0x6A, 3, 79, "Gold picked up" }, { 0x55, 3, 51, "Door" }, { 0x58, 3, 18, "Door locked" },
    { 0x6C, 3, 61, "Switch" }, { 0x74, 3, 71, "Switch (stays)" }, { 0x59, 3, 201, "Rumble" }, { 0x4D, 3, 141, "Warp pad" }, { 0x6B, 3, 53, "Kazalt warp" },
    { 0x79, 3, 110, "Mir warp" }, { 0x76, 3, 95, "Friday magic" }, { 0x5B, 3, 39, "Dog transformation" }, { 0x68, 3, 84, "Menu opens" }, { 0x42, 3, 30, "Cursor moves" },
    { 0x43, 3, 55, "Cursor confirms" }, { 0x44, 3, 56, "Error buzz" }, { 0x41, 3, 28, "Skeleton talks" }, { 0x4B, 3, 13, "Speech blip 1" }, { 0x4A, 3, 13, "Speech blip 2" },
    { 0x49, 3, 13, "Speech blip 3" }, { 0x48, 3, 13, "Speech blip 4" }, { 0x47, 3, 12, "Speech blip 5" }, { 0x46, 3, 12, "Speech blip 6" }, { 0x45, 3, 13, "Speech blip 7" } };
#define LK_WS_NE ((int)(sizeof lk_ws_sfx / sizeof *lk_ws_sfx))
static int lk_ws_esel, lk_ws_etop;
static void lk_ws_sfx_len(char *t, size_t n, int cs) { if (cs < 0) snprintf(t, n, "%s", "\xE2\x88\x9E");   /* ∞ (every language; the panel says it repeats; the word did not fit the column) */ else snprintf(t, n, "%d.%02d\xC2\xA0s", cs / 100, cs % 100); }   /* (no-break space: the wrapped panel line kept "0.34" and "s" apart) */
extern int lk_sfxmod_count(void), lk_sfxmod_vol(int num), lk_sfxmod_save(const char *dir), lk_sfxmod_listen(int num, const char *path);
extern const char *lk_sfxmod_file(int num); extern float lk_sfxmod_level(int num); extern void lk_sfxmod_set(int num, const char *path, int vol);
static void lk_ws_sfx_listen(void) {   /* X: the own sound if one is set, else the original (again = stop a preview) */
    if (lk_musmod_previewing()) { lk_musmod_preview(NULL, 0); lk_ws_msg[0] = 0; return; }
    const lk_ws_sfx_t *e = &lk_ws_sfx[lk_ws_esel]; const char *f = lk_sfxmod_file(e->num);
    if (!f) { lk_ws_music_origpv(e->num); return; }
    char d[1100], path[1400]; lk_ws_musicdir(d, sizeof d); snprintf(path, sizeof path, "%s/%s", d, f);
    if (lk_sfxmod_listen(e->num, path)) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Listening ...")); lk_ws_msgcol = WS_GOLD; }
    else { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(lk_sfxmod_level(e->num) < 0 ? "This file cannot be played (WAV, OGG or MP3, mono or stereo)." : "The sound is still being loaded ...")); lk_ws_msgcol = WS_GOLD; }
}
static void lk_ws_sfx_change(int dfile, int dvol, int orig) {   /* dfile = 1 + the drop-down entry (1 = Original), dvol: volume step, orig: Y */
    const lk_ws_sfx_t *e = &lk_ws_sfx[lk_ws_esel]; char d[1100], path[1400];
    if (lk_sfxmod_count() < 0) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Own music is switched off (LANDSTALKER_MUSICMOD=0).")); lk_ws_msgcol = WS_GOLD; return; }
    lk_ws_musicdir(d, sizeof d); if (lk_ws_nsongs < 0) lk_ws_scan_songs();
    const char *cur = lk_sfxmod_file(e->num); int vol = lk_sfxmod_vol(e->num);
    if (orig) { if (!cur) return; lk_sfxmod_set(e->num, NULL, 100); }
    else if (dfile) {
        const int k = dfile - 2;
        if (k < 0 || k >= lk_ws_nsongs) { if (!cur) return; lk_sfxmod_set(e->num, NULL, 100); }
        else { if (cur && !strcmp(cur, lk_ws_songs[k])) return; snprintf(path, sizeof path, "%s/%s", d, lk_ws_songs[k]); lk_sfxmod_set(e->num, path, cur ? vol : 100); }
    }
    else if (dvol) { if (!cur) return; vol += dvol; snprintf(path, sizeof path, "%s/%s", d, cur); lk_sfxmod_set(e->num, path, vol < 0 ? 0 : vol > 200 ? 200 : vol); }
    if (lk_musmod_previewing()) lk_musmod_preview(NULL, 0);
    lk_ws_mkdir(lk_ws_modsdir); lk_ws_mkdir(d);
    const int ok = lk_sfxmod_save(d);
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(ok ? "Saved. Active at once." : "Could not save!")); lk_ws_msgcol = ok ? WS_GREEN : WS_RED;
}
static void lk_ws_sfx_dd_open(void) {
    if (lk_sfxmod_count() < 0) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Own music is switched off (LANDSTALKER_MUSICMOD=0).")); lk_ws_msgcol = WS_GOLD; return; }
    lk_ws_scan_songs();
    if (!lk_ws_nsongs) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("No sounds found: put .wav, .ogg or .mp3 files into the sounds folder.")); lk_ws_msgcol = WS_GOLD; return; }
    const char *cur = lk_sfxmod_file(lk_ws_sfx[lk_ws_esel].num); lk_ws_ddsel = 0; lk_ws_ddtop = 0;
    for (int i = 0; cur && i < lk_ws_nsongs; i++) if (!strcmp(lk_ws_songs[i], cur)) lk_ws_ddsel = i + 1;
    lk_ws_dd = 1; lk_ws_msg[0] = 0;
}
static void lk_ws_sfx_dd_take(void) { lk_ws_dd = 0; lk_ws_sfx_change(lk_ws_ddsel + 1, 0, 0); }
static void lk_ws_sfx_dd_listen(void) {   /* X in the drop-down: the highlighted file (Original = the game's effect) */
    if (lk_musmod_previewing()) { lk_musmod_preview(NULL, 0); return; }
    const int num = lk_ws_sfx[lk_ws_esel].num;
    if (lk_ws_ddsel == 0) { lk_ws_music_origpv(num); return; }
    if (lk_ws_ddsel < 1 || lk_ws_ddsel > lk_ws_nsongs) return;
    char d[1100], path[1400]; lk_ws_musicdir(d, sizeof d); snprintf(path, sizeof path, "%s/%s", d, lk_ws_songs[lk_ws_ddsel - 1]);
    { const char *f = lk_sfxmod_file(num); extern int lk_sfxmod_listen_file(int num, const char *path, int vol);   /* v27: as loud as it would be in the game (the chosen volume if it is this row's file) */
      if (!lk_sfxmod_listen_file(num, path, f && !strcmp(f, lk_ws_songs[lk_ws_ddsel - 1]) ? lk_sfxmod_vol(num) : 100)) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("This file cannot be played (WAV, OGG or MP3, mono or stereo).")); lk_ws_msgcol = WS_RED; return; } }
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_trk("Listening ... ([X] stops it, the game is silent meanwhile)")); lk_ws_msgcol = WS_GOLD;
}
static void lk_ws_page_sfx(void) {
    lk_ws_pvwatch();
    /* columns from the real text widths of the shown language (user 2026-12-04: nothing cut, the panel had room to spare): the list is exactly as wide as its
       longest name + length + music word, at most 72 % (the smallest window, 480 logical px); the panel gets the rest and wraps */
    const int LW = lk_ws_LW, LH = lk_ws_LH, y0 = 30, y1 = LH - 29;
    if (lk_ws_nsongs < 0) lk_ws_scan_songs();
    int wn = 0, wl = ws_tw("15.24\xC2\xA0s"), wm = 0; const int ell = ws_tw("\xE2\x80\xA6");
    for (int i = 0; i < LK_WS_NE; i++) { const int w = ws_tw(lk_ws_tr(lk_ws_sfx[i].name)); if (w > wn) wn = w; }
    { int w = ws_tw(lk_ws_tr("EFFECT")); if (w > wn) wn = w; w = ws_tw(lk_ws_tr("LENGTH")); if (w > wl) wl = w; }
    (void)wm;   /* (no music column any more: user 2026-12-04 'für Modder egal'; the panel hint says it for the 8 short pieces, where the length matters) */
    int xl1 = 14 + wn + ell + 10 + wl + ell + 14; if (xl1 > LW * 72 / 100) xl1 = LW * 72 / 100;
    const int cx3 = xl1 - 10, cx2 = cx3 - 4 - ell - wl, cx1 = 14;
    ws_box(6, y0, xl1, y1, WS_PUR);
    ws_text(cx1, y0 + 6, lk_ws_tr("EFFECT"), WS_GOLD, 0); ws_text(cx2, y0 + 6, lk_ws_tr("LENGTH"), WS_GOLD, 0);
    const int ly = y0 + 22, rows = (y1 - 4 - ly) / 14;
    if (lk_ws_esel < lk_ws_etop) lk_ws_etop = lk_ws_esel;
    if (lk_ws_esel >= lk_ws_etop + rows) lk_ws_etop = lk_ws_esel - rows + 1;
    ws_hit(6, ly - 4, xl1, y1, WSH_LIST, 0, NULL);
    if (lk_ws_esel >= lk_ws_etop && lk_ws_esel < lk_ws_etop + rows) { const int y = ly + (lk_ws_esel - lk_ws_etop) * 14; ws_sel(9, y - 2, xl1 - 9, y + 13); }
    char t[300];
    for (int k = 0; k < rows && lk_ws_etop + k < LK_WS_NE; k++) {
        const int i = lk_ws_etop + k; const lk_ws_sfx_t *e = &lk_ws_sfx[i]; const int y = ly + k * 14;
        ws_hit(9, y, xl1 - 9, y + 13, WSH_ROW, i, NULL);
        ws_text(cx1, y + 1, lk_ws_tr(e->name), !lk_sfxmod_file(e->num) ? WS_WHITE : lk_sfxmod_level(e->num) < 0 ? WS_RED : WS_GREEN, cx2 - cx1 - 4);   /* green = an own sound (v27: red = its file cannot be played, the original plays) */
        lk_ws_sfx_len(t, sizeof t, e->cs); ws_text(cx2, y + 1, t, WS_GREY, cx3 - cx2 - 4);
    }
    if (LK_WS_NE > rows) { int bh = (y1 - ly - 4) * rows / LK_WS_NE; if (bh < 6) bh = 6; int by = ly - 2 + (y1 - ly - 4 - bh) * lk_ws_etop / (LK_WS_NE - rows); ws_rect(xl1 - 6, ly - 2, 2, y1 - ly - 4, WS_DARK); ws_rect(xl1 - 6, by, 2, bh, WS_GREY); }
    const int xr0 = xl1 + 6, xr1 = LW - 7, tw = xr1 - xr0 - 16; const lk_ws_sfx_t *e = &lk_ws_sfx[lk_ws_esel]; const char *f = lk_sfxmod_file(e->num);
    ws_box(xr0, y0, xr1, y1, WS_PUR); int y = y0 + 7;
#define LK_WS_FIT(yy) ((y1 - 6 - (yy)) / 14 > 0 ? (y1 - 6 - (yy)) / 14 : 0)   /* lines that still fit in the panel */
    snprintf(t, sizeof t, "%s  ($%02X)", lk_ws_tr(e->name), e->num); y += 14 * ws_wrap(xr0 + 8, y, tw, 2, t, WS_GOLD) + 4;
    { char l[40]; lk_ws_sfx_len(l, sizeof l, e->cs); snprintf(t, sizeof t, "%s: %s", lk_ws_tr("Length of the original"), l); y += 14 * ws_wrap(xr0 + 8, y, tw, 2, t, WS_WHITE) + 4; }
    ws_text(xr0 + 8, y, lk_ws_tr("Sound"), WS_WHITE, 0); y += 14;
    ws_rect(xr0 + 8, y, tw, 18, WS_GREY); ws_rect(xr0 + 9, y + 1, tw - 2, 16, WS_DARK); ws_hit(xr0 + 8, y, xr0 + 8 + tw, y + 18, WSH_EDIT, 0, NULL);
    ws_text(xr0 + 12, y + 3, f ? f : lk_ws_tr("Original"), f ? WS_WHITE : WS_DIMG, tw - 16); ws_text(xr0 + 8 + tw - 9, y + 3, "v", lk_ws_dd ? WS_GOLD : WS_GREY, 0); const int ddy = y + 18; y += 24;
    if (lk_ws_dd) {}   /* (the open drop-down covers the rest) */
    else {
        if (f) {
            const int vol = lk_sfxmod_vol(e->num); const float lev = lk_sfxmod_level(e->num);
            ws_text(xr0 + 8, y, lk_ws_tr("Volume"), WS_WHITE, 0); y += 14;
            const int bw = tw - 40; ws_rect(xr0 + 8, y, bw, 8, WS_DARK); ws_rect(xr0 + 8, y, bw * vol / 200, 8, WS_GOLD); ws_rect(xr0 + 8 + bw / 2, y - 2, 1, 12, WS_WHITE); ws_hit(xr0 + 8, y - 3, xr0 + 8 + bw, y + 10, WSH_VOL, bw, NULL);
            snprintf(t, sizeof t, "%d%%", vol); ws_text(xr0 + 12 + bw, y - 1, t, WS_WHITE, 0); y += 14;
            if (lev < 0) snprintf(t, sizeof t, "%s", lk_ws_tr("This file cannot be played (WAV, OGG or MP3, mono or stereo)."));
            else if (lev > 0) snprintf(t, sizeof t, "%s x%.2f", lk_ws_tr("Matched to the original:"), lev); else snprintf(t, sizeof t, "%s", lk_ws_tr("Loudness is being measured ..."));
            if (LK_WS_FIT(y)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_FIT(y) < 3 ? LK_WS_FIT(y) : 3, t, lev < 0 ? WS_RED : WS_GREY) + 4;
        }
        if (lk_ws_msg[0] && LK_WS_FIT(y)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_FIT(y) < 3 ? LK_WS_FIT(y) : 3, lk_ws_msg, lk_ws_msgcol) + 4;
        const char *hint = e->cs < 0 ? "The music pauses for it. It repeats until the game stops it." :
            e->kind == 1 ? "The music pauses for it and comes back when the original ends. An own sound should be exactly this long: shorter = a short silence, longer = cut off." :
            "Plays over the music. An own sound should be about this long, so that it still fits what happens on screen (e.g. the jump).";
        if (LK_WS_FIT(y)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_FIT(y), lk_ws_tr(hint), WS_DIMG) + 6;
        if (!lk_ws_sw_music && LK_WS_FIT(y)) y += 14 * ws_wrap(xr0 + 8, y, tw, LK_WS_FIT(y), lk_ws_tr("Own music is switched off (page Mods)."), WS_GOLD) + 4;
        if (LK_WS_FIT(y) >= 3) {   /* the sounds folder (SELECT / F4 / a click opens it) */
            char d[1100]; lk_ws_musicdir_shown(d, sizeof d); const int yk = y1 - 6 - 14 * (LK_WS_FIT(y) >= 4 ? 4 : 3);
            const int xk = ws_key(xr0 + 8, yk, lk_ws_cap("SELECT")); ws_text(xk + 5, yk, lk_ws_tr("Open folder"), WS_WHITE, xr0 + 8 + tw - xk - 5);
            ws_wrap(xr0 + 8, yk + 16, tw, LK_WS_FIT(y) >= 4 ? 3 : 2, d, WS_DIMG);
            ws_hit(xr0 + 8, yk - 4, xr0 + 8 + tw, y1 - 4, WSH_KEY, 0, "SELECT"); }
    }
    if (lk_ws_dd) {   /* the drop-down: Original + every file of the sounds folder */
        const int n = lk_ws_nsongs + 1, x0 = xr0 + 8, w = tw; int vis = (y1 - 6 - ddy - 4) / 14; if (vis > n) vis = n; if (vis < 1) vis = 1;
        if (lk_ws_ddsel < lk_ws_ddtop) lk_ws_ddtop = lk_ws_ddsel; if (lk_ws_ddsel >= lk_ws_ddtop + vis) lk_ws_ddtop = lk_ws_ddsel - vis + 1; if (lk_ws_ddtop > n - vis) lk_ws_ddtop = n - vis; if (lk_ws_ddtop < 0) lk_ws_ddtop = 0;
        const int h = vis * 14 + 4; ws_rect(x0, ddy, w, h, WS_GOLD); ws_rect(x0 + 1, ddy + 1, w - 2, h - 2, WS_DARK);
        ws_hit(x0, ddy, x0 + w, ddy + h, WSH_DDBOX, 0, NULL);
        for (int r = 0; r < vis; r++) { const int k = lk_ws_ddtop + r, yy = ddy + 2 + r * 14; const char *nm = k == 0 ? lk_ws_tr("Original") : lk_ws_songs[k - 1];
            if (k == lk_ws_ddsel) ws_rect(x0 + 2, yy, w - 4, 14, WS_HI);
            ws_text(x0 + 6, yy + 2, nm, (k == 0 ? !f : f && !strcmp(f, nm)) ? WS_GOLD : k == 0 ? WS_DIMG : WS_WHITE, w - 18);
            ws_hit(x0 + 2, yy, x0 + w - 2, yy + 13, WSH_DD, k, NULL); }
        if (lk_ws_ddtop > 0) ws_text(x0 + w - 10, ddy + 3, "^", WS_DIMG, 0);
        if (lk_ws_ddtop + vis < n) ws_text(x0 + w - 10, ddy + h - 15, "v", WS_DIMG, 0);
        static const char *const dkeys[] = { "A", "Take", "X", "Listen", "B", "Close", NULL };
        lk_ws_footer(dkeys, lk_musmod_previewing() ? "Listening ..." : NULL); return;
    }
    static const char *const keys[] = { "A", "Sound", "X", "Listen", "Y", "Original", "<>", "Volume", "B", "Back", NULL };
    lk_ws_footer(keys, lk_musmod_previewing() ? "Listening ..." : "Active at once");
}
#undef LK_WS_FIT


/* ---------- the Animations page (2026-12-17, user: replaceable animations, first 'Nigel - Sprint'; tools/patch_animmod.py, tools/animmodpack.py):
   the list of lk_an_cat with an on / off switch each, a preview of the selected sheet (whole sheet + front / back view running at the game's
   pace of one frame per 3 game frames) and where the file goes / how the sheet is laid out ---------- */
static int lk_ws_asel;   /* the selected animation */
static const char *lk_ws_anim_help(const char *id) {   /* the sheet layout of an animation (English key of ui.json) */
    if (!strcmp(id, "nigel_sprint")) return "Sheet: 2 rows of 8 frames, each frame 32 x 48 pixels. Row 1 = {hero} from the front, row 2 = from the back (the game mirrors them for the other two directions). Background magenta (255, 0, 255). Colours: {hero}'s palette, best as a palette PNG (colour numbers 1..15).";
    return "";
}
static void lk_ws_anim_switch(int i) {   /* A / a click: own animation i on / off (at once; saved in <mods>/switches.json) */
    if (i < 0 || i >= lk_an_count() || i >= LK_WS_NAN) return;
    lk_ws_sw_anim[i] = !lk_ws_sw_anim[i];
    if (!lk_ws_save_switches()) { lk_ws_sw_anim[i] = !lk_ws_sw_anim[i]; snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Could not save!")); lk_ws_msgcol = WS_RED; return; }
    lk_an_enable(i, lk_ws_sw_anim[i]);
    snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr(lk_ws_sw_anim[i] ? "Own animation on." : "Own animation off: the game's animation plays.")); lk_ws_msgcol = WS_GREEN;
}
static int lk_ws_anim_tick(void) { return (int)(SDL_GetTicks() / 50u) & 0xFFFF; }   /* the preview's frame clock: 20 per second = one frame per 3 game frames */
static void lk_ws_page_anims(void) {
    const int LW = lk_ws_LW, LH = lk_ws_LH, y0 = 30, y1 = LH - 29, n = lk_an_count() < LK_WS_NAN ? lk_an_count() : LK_WS_NAN, tw = LW - 34; char t[1300]; int y = y0 + 7;
    if (lk_ws_asel >= n) lk_ws_asel = n > 0 ? n - 1 : 0;
    const int ya = y0 + 7 + 18 + n * 16 + 6;   /* end of the list box */
    ws_box(6, y0, LW - 7, ya, WS_PUR);
    ws_text(16, y, lk_ws_tr("ANIMATIONS"), WS_GOLD, 0); { char d[1100]; lk_ws_musicdir_shown(d, sizeof d); snprintf(t, sizeof t, "%s: %s", lk_ws_tr("Folder"), d); ws_text(16 + ws_tw(lk_ws_tr("ANIMATIONS")) + 16, y, t, WS_DIMG, tw - ws_tw(lk_ws_tr("ANIMATIONS")) - 16); } y += 18;
    for (int i = 0; i < n; i++) { const int yy = y + i * 16, on = lk_ws_sw_anim[i]; const uint8_t *rgb; const int have = lk_an_sheet(i, &rgb) != NULL;
        if (lk_ws_asel == i) ws_sel(9, yy - 2, LW - 10, yy + 13);
        ws_hit(9, yy, LW - 10, yy + 13, WSH_SW, i, NULL);
        ws_text(16, yy + 1, lk_ws_tr(lk_an_name(i)), WS_WHITE, LW * 28 / 100);
        ws_text(LW * 30 / 100, yy + 1, lk_ws_tr(have ? "Own sheet found." : "No own sheet yet: the game's animation plays."), have && on ? WS_GREEN : WS_DIMG, LW * 54 / 100);
        const char *st = lk_ws_tr(on ? "ON" : "OFF"); const int sx = LW - 22 - ws_tw(st); ws_rect(sx - 4, yy - 1, ws_tw(st) + 8, 15, on ? WS_GREEN : WS_DARK); ws_text(sx, yy + 1, st, on ? WS_DARK : WS_GREY, 0); }
    /* preview + help of the selected animation */
    ws_box(6, ya + 4, LW - 7, y1, WS_PUR); y = ya + 11;
    if (n > 0) { int rows, cols, fw, fh; const uint8_t *rgb = NULL, *px = lk_an_sheet(lk_ws_asel, &rgb); lk_an_layout(lk_ws_asel, &rows, &cols, &fw, &fh);
        const int sw = cols * fw, sh = rows * fh, fs = 2, gx = 16 + sw + 14, room = LW - 16 - gx, big = room >= 2 * fw * fs + 8 && px;   /* the whole sheet at 1:1 (logical), the running figures 2 x beside it when they fit */
        ws_rect(16, y, sw, sh, WS_DARK);
        for (int c = 0; c <= cols; c++) ws_rect(16 + c * fw - (c == cols), y, 1, sh, WS_EDGE);   /* the frame grid (also without a sheet: shows the layout) */
        for (int r = 0; r <= rows; r++) ws_rect(16, y + r * fh - (r == rows), sw, 1, WS_EDGE);
        if (px) for (int yy = 0; yy < sh; yy++) for (int xx = 0; xx < sw; xx++) { const int v = px[yy * sw + xx] & 15; if (v) ws_rect(16 + xx, y + yy, 1, 1, 0xFF000000u | (uint32_t)rgb[3 * v] << 16 | (uint32_t)rgb[3 * v + 1] << 8 | rgb[3 * v + 2]); }
        if (big) { const int f = lk_ws_anim_tick() % cols;
            for (int r = 0; r < rows && r < 2; r++) { const int ox = gx + r * (fw * fs + 8); ws_rect(ox, y, fw * fs, fh * fs, WS_DARK);
                for (int yy = 0; yy < fh; yy++) for (int xx = 0; xx < fw; xx++) { const int v = px[(r * fh + yy) * sw + f * fw + xx] & 15; if (v) ws_rect(ox + xx * fs, y + yy * fs, fs, fs, 0xFF000000u | (uint32_t)rgb[3 * v] << 16 | (uint32_t)rgb[3 * v + 1] << 8 | rgb[3 * v + 2]); } } }
        y += (big && fh * fs > sh ? fh * fs : sh) + 8;
        int nl = (y1 - 3 - y) / 14;   /* text lines left (a message replaces the 'shown while' line: small windows cut it) */
        snprintf(t, sizeof t, "%s %s.png", lk_ws_tr("File:"), lk_an_id(lk_ws_asel)); if (nl > 0) { ws_text(16, y, t, WS_WHITE, tw); y += 14; nl--; }   /* (in the folder named above) */
        if (nl > 0) { const int k = ws_wrap(16, y, tw, nl, lk_ws_tr(lk_ws_anim_help(lk_an_id(lk_ws_asel))), WS_DIMG); y += 14 * k; nl -= k; }
        if (nl > 0 && lk_ws_msg[0]) ws_wrap(16, y, tw, nl, lk_ws_msg, lk_ws_msgcol);   /* switched on / off, folder */
        else if (nl > 0 && !strcmp(lk_an_id(lk_ws_asel), "nigel_sprint")) ws_wrap(16, y, tw, nl, lk_ws_tr("Shown while {hero} sprints. A new or changed file counts after the next start."), WS_DIMG); }   /* (when an animation shows: one line per entry, like lk_ws_anim_help) */
    static const char *const keys[] = { "A", "On / off", "SELECT", "Open folder", "B", "Back", NULL };
    lk_ws_footer(keys, "Active at once");
}
/* ---------- the Mods page: the own files and the export ---------- */
static int lk_ws_mfocus, lk_ws_swsel;   /* Mods page: 0 = the switches (lk_ws_swsel 0 music, 1 texts, 2 textures), 1 = the import list */
static void lk_ws_page_mods(void) {
    const int LW = lk_ws_LW, LH = lk_ws_LH, y0 = 30, y1 = LH - 29, ya = y0 + (y1 - y0) * 30 / 100, yb = y0 + (y1 - y0) * 74 / 100; const int tw = LW - 34; char t[600]; int y = y0 + 7;
    if (lk_ws_nimp < 0 && !lk_ws_applying) lk_ws_job_start(3);   /* list the import folder once */
    /* your mods: the switches (user 2026-12-02: 'Musikmods an oder aus, selbiges fuer die Texte'; one switch for all texts) */
    ws_box(6, y0, LW - 7, ya - 3, WS_PUR);
    ws_text(16, y, lk_ws_tr("YOUR MODS"), WS_GOLD, 0); { snprintf(t, sizeof t, "%s: %s", lk_ws_tr("Folder"), lk_ws_modsdir); ws_text(16 + ws_tw(lk_ws_tr("YOUR MODS")) + 16, y, t, WS_DIMG, tw - ws_tw(lk_ws_tr("YOUR MODS")) - 16); } y += 18;
    for (int w = 0; w < 3; w++) {
        const int on = w == 2 ? lk_ws_sw_tex : w ? lk_ws_sw_texts : lk_ws_sw_music, yy = y + w * 16; char info[400]; info[0] = 0;
        if (w == 0) { int n = 0; for (int i = 0; i < LK_WS_NP; i++) n += lk_musmod_file(lk_ws_pieces[i].num) != NULL; snprintf(info, sizeof info, "%d / %d %s", n, LK_WS_NP, lk_ws_tr("pieces replaced")); }
        else if (w == 2) { const int n = lk_tx_count(); if (n) snprintf(info, sizeof info, "%d %s", n, lk_ws_tr("blocks replaced")); else snprintf(info, sizeof info, "%s", lk_ws_tr("No own textures yet.")); }
        else { int o = 0, any = 0; for (int li = 0; li < lk_ws_nlang; li++) { int nm = 0, nr = 0; for (int i = lk_ws_langs[li].r0; i < lk_ws_langs[li].r1; i++) { nm += *lk_ws_rows[i].mod != 0; nr += lk_ws_rows[i].refused; }
                if (!nm) continue; any = 1; o += snprintf(info + o, sizeof info - (size_t)o, "%s%s %d%s", o ? ", " : "", lk_ws_langs[li].name, nm, nr ? " (!)" : ""); if (o >= (int)sizeof info - 40) break; }
            if (!any) snprintf(info, sizeof info, "%s", lk_ws_tr("No own texts yet.")); }
        if (lk_ws_mfocus == 0 && lk_ws_swsel == w && !lk_ws_ask) ws_sel(9, yy - 2, LW - 10, yy + 13);
        ws_hit(9, yy, LW - 10, yy + 13, WSH_SW, w, NULL);
        ws_text(16, yy + 1, lk_ws_tr(w == 2 ? "Textures" : w ? "Texts and names" : "Music"), WS_WHITE, LW * 28 / 100);
        ws_text(LW * 30 / 100, yy + 1, info, on ? WS_GREEN : WS_DIMG, LW * 54 / 100);
        const char *st = lk_ws_tr(on ? "ON" : "OFF"); const int sx = LW - 22 - ws_tw(st); ws_rect(sx - 4, yy - 1, ws_tw(st) + 8, 15, on ? WS_GREEN : WS_DARK); ws_text(sx, yy + 1, st, on ? WS_DARK : WS_GREY, 0);
    }
    /* import */
    ws_box(6, ya, LW - 7, yb - 3, WS_PUR); y = ya + 7;
    ws_text(16, y, lk_ws_tr("IMPORT"), WS_GOLD, 0); ws_text(16 + ws_tw(lk_ws_tr("IMPORT")) + 16, y, lk_ws_tr("Put files from others (.zip or <language>.json) into the folder import."), WS_DIMG, tw - ws_tw(lk_ws_tr("IMPORT")) - 16); y += 16;
    if (lk_ws_nimp <= 0) ws_text(16, y + 2, lk_ws_tr(lk_ws_nimp < 0 ? "Looking ..." : "The folder import is empty."), WS_DIMG, tw);
    const int rows = (yb - 8 - y) / 14 < 1 ? 1 : (yb - 8 - y) / 14;
    static int itop; if (lk_ws_isel < itop) itop = lk_ws_isel; if (lk_ws_isel >= itop + rows) itop = lk_ws_isel - rows + 1; if (itop > lk_ws_nimp - rows) itop = lk_ws_nimp - rows; if (itop < 0) itop = 0;   /* more files than rows: the list scrolls (the selection went out of view; review 3) */
    ws_hit(6, ya, LW - 7, yb - 3, WSH_LIST, 0, NULL);   /* the wheel moves the selection */
    if (lk_ws_mfocus == 1 && lk_ws_isel < lk_ws_nimp && lk_ws_isel >= itop && lk_ws_isel < itop + rows) { const int yy = y + (lk_ws_isel - itop) * 14; ws_sel(9, yy - 2, LW - 10, yy + 13); }   /* bar first, 2 px above / below the capitals */
    for (int k = itop; k < lk_ws_nimp && k < itop + rows; k++) { const lk_ws_imp_t *m = &lk_ws_imp[k]; const int yy = y + (k - itop) * 14;
        ws_hit(9, yy, LW - 10, yy + 13, WSH_ROW, k, NULL);
        ws_text(16, yy + 1, m->name, WS_WHITE, LW * 40 / 100);
        if (k == itop && itop > 0) ws_text(LW - 18, yy + 1, "^", WS_DIMG, 0);
        if (k == itop + rows - 1 && k + 1 < lk_ws_nimp) ws_text(LW - 18, yy + 1, "v", WS_DIMG, 0);
        if (!m->ok) ws_text(LW * 42 / 100, yy + 1, m->info, WS_RED, LW * 56 / 100);
        else { snprintf(t, sizeof t, "%s  |  %d %s, %d %s, %d %s", m->info, m->nnew, lk_ws_tr("new"), m->ndiff, lk_ws_tr("differ from yours"), m->neq, lk_ws_tr("equal")); ws_text(LW * 42 / 100, yy + 1, t, m->ndiff ? WS_GOLD : WS_GREEN, LW * 56 / 100); } }
    /* export + messages */
    ws_box(6, yb, LW - 7, y1, WS_PUR); y = yb + 7;
    ws_text(16, y, lk_ws_tr("EXPORT"), WS_GOLD, 0); y += 14 * ws_wrap(16 + ws_tw(lk_ws_tr("EXPORT")) + 16, y, tw - ws_tw(lk_ws_tr("EXPORT")) - 16, 2, lk_ws_tr("Packs your own texts into one ZIP file in the folder export, to pass on. No game data and no songs go into it."), WS_DIMG) + 2;
    if (lk_ws_ask) { snprintf(t, sizeof t, "%s: %d %s", lk_ws_imp[lk_ws_isel].name, lk_ws_imp[lk_ws_isel].ndiff, lk_ws_trk("of your texts would be replaced. [A] = replace them, [X] = keep mine (only new ones come in), [B] = cancel.")); ws_wrap(16, y, tw, 3, t, WS_GOLD); }
    else if (lk_ws_msg[0]) { y += 14 * ws_wrap(16, y, tw, 2, lk_ws_msg, lk_ws_msgcol); if (lk_ws_exresult[0] && lk_ws_jobkind == 2) ws_wrap(16, y, tw, 1, lk_ws_exresult, WS_WHITE); }
    static const char *const keys[] = { "A", "Import", "X", "Export", "B", "Back", NULL };
    static const char *const skeys[] = { "A", "On / off", "X", "Export", "B", "Back", NULL };
    static const char *const akeys[] = { "A", "Replace", "X", "Keep mine", "B", "Cancel", NULL };
    lk_ws_footer(lk_ws_ask ? akeys : lk_ws_mfocus == 0 ? skeys : keys, lk_ws_applying ? "Working ..." : NULL);
}
static void lk_ws_import_sel(void) {   /* A on the Mods page: import the selected file; when own texts would change: ask first (user) */
    if (lk_ws_busy() || lk_ws_nimp <= 0) return;
    const lk_ws_imp_t *m = &lk_ws_imp[lk_ws_isel];
    if (!m->ok) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s %s", lk_ws_tr("This file cannot be imported:"), m->info); lk_ws_msgcol = WS_RED; return; }
    snprintf(lk_ws_ifile, sizeof lk_ws_ifile, "%s", m->name);
    if (m->ndiff > 0) { lk_ws_ask = 1; return; }
    lk_ws_ihow = 0; lk_ws_msg[0] = 0; lk_ws_job_start(4);
}
static void lk_ws_import_answer(int how) {   /* 1 replace, 0 keep mine, -1 cancel */
    if (how >= 0 && lk_ws_busy()) return;   /* (the question stays until the job is done) */
    lk_ws_ask = 0;
    if (how < 0) { snprintf(lk_ws_msg, sizeof lk_ws_msg, "%s", lk_ws_tr("Import cancelled, nothing changed.")); lk_ws_msgcol = WS_GOLD; return; }
    lk_ws_ihow = how; lk_ws_msg[0] = 0; lk_ws_job_start(4);
}

/* ---------- the mouse pointer: our own pixel arrow, white with a dark edge (user 2026-12-02: 'gern eine pixelartige Maus'; v2 without the gold shade, v1 looked tilted), drawn at the page's scale ---------- */
static int lk_ws_mx = -1, lk_ws_my = -1, lk_ws_mshow;   /* pointer in buffer pixels; shown after the mouse moved, hidden by the pad / keyboard */
static void ws_pointer(void) {
    static const char *const P[17] = {   /* the classic arrow: left edge upright, 45 degree side, tail down to the right (v2; v1 looked tilted, user) */
        "#..........", "##.........", "#w#........", "#ww#.......", "#www#......", "#wwww#.....", "#wwwww#....", "#wwwwww#...", "#wwwwwww#..",
        "#wwwwwwww#.", "#wwwww#####", "#ww#ww#....", "#w#.#ww#...", "##..#ww#...", ".....#ww#..", ".....#ww#..", "......##..." };
    if (!lk_ws_mshow || lk_ws_mx < 0) return;
    const int u = lk_ws_sc;
    for (int r = 0; r < 17; r++) for (int c = 0; P[r][c]; c++) { char ch = P[r][c]; if (ch == '.') continue;
        lk_ws_fill(lk_ws_mx + c * u, lk_ws_my + r * u, u, u, ch == '#' ? 0xFF140A28u : WS_WHITE); }
}
static void lk_ws_render(int W, int H) {
    lk_ws_loadf(&lk_ws_f[0], "ws_galmuri11.dat"); lk_ws_load_data();   /* once; not in the measured time */
    const Uint64 t0 = SDL_GetPerformanceCounter();
    if (lk_ws_bw != W || lk_ws_bh != H) { free(lk_ws_buf); lk_ws_buf = (uint32_t *)malloc((size_t)W * H * 4); lk_ws_bw = lk_ws_buf ? W : 0; lk_ws_bh = lk_ws_buf ? H : 0; }
    if (!lk_ws_buf) return;
    lk_ws_sc = W / 480 < H / 300 ? W / 480 : H / 300; if (lk_ws_sc < 1) lk_ws_sc = 1;   /* whole-number scale, the layout needs at least 480 x 300 logical pixels: 2 at 960 x 672 and 1280 x 800 (Steam Deck), 3 at 1920 x 1080 */
    lk_ws_LW = W / lk_ws_sc; lk_ws_LH = H / lk_ws_sc;
    for (size_t i = 0; i < (size_t)W * H; i++) lk_ws_buf[i] = 0xFF101010u;
    if (!lk_ws_f[0].d) { lk_ws_fill(0, 0, W, 8, WS_RED); return; }
    lk_ws_nhit = 0;
    lk_ws_smooth = lk_ws_tab == 5 && !LK_WS_LIST();   /* the room editor (look A2): the whole page in the smooth font, tab bar and footer too */
    if (!lk_ws_edmode) lk_ws_tabbar();   /* (the room editor on its own page: no tab bar) */
    if (LK_WS_LIST()) lk_ws_page_texts(); else if (lk_ws_tab == 0) lk_ws_page_music(); else if (lk_ws_tab == 4) lk_ws_page_sfx(); else if (lk_ws_tab == 5) lk_re_page(); else if (lk_ws_tab == 6) lk_ws_page_anims(); else lk_ws_page_mods();
    lk_ws_smooth = 0;
    ws_pointer();
    lk_ws_ms = (double)(SDL_GetPerformanceCounter() - t0) * 1000.0 / (double)SDL_GetPerformanceFrequency();
}
static const char *lk_ws_kcap(const char *k) {   /* GitHub #35: the keyboard key of a footer cap, as lk_ws_input / lk_re_input below read them (keep both in step) */
    const int dd = (lk_ws_tab == 0 || lk_ws_tab == 4) && lk_ws_dd;
    if (!strcmp(k, "B")) return "Esc";
    if (!strcmp(k, "START")) return "F5";
    if (!strcmp(k, "SELECT")) return "F4";
    if (!strcmp(k, "R3")) return "F3";
    if (!strcmp(k, "L1")) return "PgUp";
    if (!strcmp(k, "R1")) return "PgDn";
    if (lk_ws_tab == 5) return !strcmp(k, "A") ? "Enter" : !strcmp(k, "X") ? "Del" : !strcmp(k, "Y") ? "T" : k;   /* rooms (roomed.c lk_re_input) */
    if (lk_ws_tab == 0 || lk_ws_tab == 4 || dd) return !strcmp(k, "A") ? "Enter" : !strcmp(k, "X") ? "Space" : !strcmp(k, "Y") ? "Del" : k;   /* music / sound effects (+ their drop-down): confirm = list / take, second = listen, third = original (user 2026-12-10, face buttons only) */
    return !strcmp(k, "A") ? "Enter" : !strcmp(k, "X") ? "F2" : !strcmp(k, "Y") ? "Del" : k;   /* texts / names / mods */
}
static int lk_ws_input(uint32_t ed, uint32_t cur, int kdown) {   /* one pass of the page's loop: 1 = draw again, -1 = close */
    int rd = 0;
    { static int pkb = -1; const int kb = lk_input_kb(); if (kb != pkb) { pkb = kb; rd = 1; } }   /* GitHub #35: the footer caps follow the device used last */ const int pg = (lk_ws_LH - 29 - 71) / 14;
    { static int pvwas; const int pv = (lk_ws_tab == 0 || lk_ws_tab == 4) && lk_musmod_previewing(); if (pv != pvwas) { pvwas = pv; rd = 1; } }   /* v27: a preview that ends by itself redraws the page at once (its 'Listening' line stayed until the next key / mouse move: the end is only noticed while drawing) */
    const uint32_t vn = lk_ws_pad3(NULL), ve = vn & ~lk_ws_vprev; lk_ws_vprev = vn;   /* the roles on the game's buttons (Deck default: X or B confirm (Action / Action 2), A back (Jump), Y second action, L3 reset) */
#define WSB(b) (WSB_##b)
#define WSB_A (ve & 1u)
#define WSB_B (ve & 2u)
#define WSB_X (ve & 4u)
#define WSB_Y (ve & 8u)
#define WSB_R2 (ve & 16u)
#define WSB_START (ed & (1u << SDL_CONTROLLER_BUTTON_START))
#define WSB_BACK (ed & (1u << SDL_CONTROLLER_BUTTON_BACK))
#define WSB_RIGHTSTICK (ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSTICK))
#define WSB_LEFTSHOULDER (ed & (1u << SDL_CONTROLLER_BUTTON_LEFTSHOULDER))
#define WSB_RIGHTSHOULDER (ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSHOULDER))
#define WSB_DPAD_UP (ed & (1u << SDL_CONTROLLER_BUTTON_DPAD_UP))
#define WSB_DPAD_DOWN (ed & (1u << SDL_CONTROLLER_BUTTON_DPAD_DOWN))
    if (lk_ws_apply_poll()) rd = 1;   /* a background job (Apply / Export) finished */
    if (lk_ws_searching) { if (WSB(B)) { lk_ws_search[0] = 0; lk_ws_search_on(0); return 1; } if (WSB(A)) { lk_ws_search_on(0); return 1; } return 0; }   /* searching: A = done, B = search off */
    if (lk_ws_editing) { if (WSB(B)) { lk_ws_edit_end(0); return 1; } if (WSB(A)) { lk_ws_edit_end(1); return 1; } return 0; }
    if (lk_re_typing()) { { static int rs = -1; if (rs < 0) { const char *e = getenv("LANDSTALKER_RESCRIPT"); rs = e && *e; } if (rs) return lk_re_input(ed, cur, kdown, ve) | rd; }   /* test aid: the room editor's step script (pad / keys / clicks / pictures, roomed.c lk_re_input; t<text> types into a field, A ends it); 2026-12-18: its steps go on while a field is being typed */
        if (WSB(B)) { lk_re_typedone(0); return 1; } if (WSB(A)) { lk_re_typedone(1); return 1; }
        if (!(ed & ((1u << SDL_CONTROLLER_BUTTON_START) | (1u << SDL_CONTROLLER_BUTTON_BACK) | (1u << 30))) && !(ve & (4u | 8u))) return 0;
        lk_re_typedone(1); }   /* 2026-12-13 (user: START / SELECT / the tool wheel did nothing): another button ends the typing (kept) and then works as usual */   /* renaming a room: A = done, B = cancel */   /* typing: the keyboard goes to the text (lk_ws_event), A = done, B = cancel */
    if ((lk_ws_tab == 0 || lk_ws_tab == 4) && lk_ws_dd) {   /* the song / sound drop-down: confirm takes, B closes, R2 listens (user 2026-12-10; keyboard Enter / Space as before), up / down (held: repeats) */
        if (WSB(A) || kdown == SDL_SCANCODE_RETURN) { if (lk_ws_tab == 4) lk_ws_sfx_dd_take(); else lk_ws_dd_take(); return 1; }   /* (user 2026-12-10: confirm takes, the second action listens) */
        if (WSB(B) || kdown == SDL_SCANCODE_ESCAPE) { lk_ws_dd = 0; return 1; }
        if (WSB(X) || kdown == SDL_SCANCODE_SPACE) { if (lk_ws_tab == 4) lk_ws_sfx_dd_listen(); else lk_ws_dd_listen(); return 1; }
        static Uint32 trep; static int held; const Uint8 *ks = SDL_GetKeyboardState(NULL);
        const int dir = ((cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP]) ? -1 : ((cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN]) ? 1 : 0;
        if (!dir) held = 0;
        else if (!held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 300 : 80)) { held = held ? 2 : 1; trep = SDL_GetTicks(); const int s2 = lk_ws_ddsel + dir; if (s2 >= 0 && s2 <= lk_ws_nsongs) { lk_ws_ddsel = s2; rd = 1; } }
        return rd;
    }
    if (lk_ws_tab == 3 && lk_ws_ask && (WSB(B) || kdown == SDL_SCANCODE_ESCAPE)) { lk_ws_import_answer(-1); return 1; }   /* the question: B cancels it, the page stays */
    if (lk_ws_tab == 5 && (WSB(B) || kdown == SDL_SCANCODE_ESCAPE) && lk_re_back()) return 1;   /* the room editor: B leaves the pad's area first (2026-12-10) */
    if (WSB(B) || kdown == SDL_SCANCODE_ESCAPE || kdown == SDL_SCANCODE_F8) return lk_ws_tab != 5 || re_retry() ? -1 : 1;
    if (LK_WS_LIST() && (WSB(START) || kdown == SDL_SCANCODE_F5 || (kdown == SDL_SCANCODE_S && (SDL_GetModState() & KMOD_CTRL)))) { lk_ws_apply_start(); return 1; }   /* Apply: START / F5 / Ctrl+S, on the Texts / Names pages (it shows there; on the Mods page it ran during the import question and the answer then did nothing; review 3) */
    if (LK_WS_LIST() && (WSB(A) || kdown == SDL_SCANCODE_RETURN)) { lk_ws_edit_begin(); return 1; }
    if (LK_WS_LIST() && (WSB(Y) || kdown == SDL_SCANCODE_DELETE)) { lk_ws_row_t *r = lk_ws_selrow(); if (r && *r->mod && !lk_ws_import_busy()) { lk_ws_set_mod(r, ""); lk_ws_vfilter = -1; } return 1; }   /* own text off: the translation again */
    if (lk_ws_ask || lk_ws_edmode) { /* the import question first (A / X / B); the room editor page keeps L1 / R1 (categories) */ } else if (WSB(RIGHTSHOULDER) || kdown == SDL_SCANCODE_PAGEDOWN || kdown == SDL_SCANCODE_TAB) { lk_ws_set_tab(lk_ws_order[(lk_ws_tabpos(lk_ws_tab) + 1) % lk_ws_ntab()]); rd = 1; if (lk_ws_tab == 3 && !lk_ws_applying) lk_ws_nimp = -1; }   /* the Mods page lists the import folder again */
    else if (WSB(LEFTSHOULDER) || kdown == SDL_SCANCODE_PAGEUP) { lk_ws_set_tab(lk_ws_order[(lk_ws_tabpos(lk_ws_tab) + lk_ws_ntab() - 1) % lk_ws_ntab()]); rd = 1; if (lk_ws_tab == 3 && !lk_ws_applying) lk_ws_nimp = -1; }
    if (lk_ws_tab == 5) return lk_re_input(ed, cur, kdown, ve) | rd;   /* the room editor (tools/modws/roomed.c) */
    if (lk_ws_tab == 3) {   /* Mods page: A = import the selected file (asks before own texts change), X = export the own texts */
        if (lk_ws_ask) { if (WSB(A) || kdown == SDL_SCANCODE_RETURN) lk_ws_import_answer(1); else if (WSB(X) || kdown == SDL_SCANCODE_F2) lk_ws_import_answer(0);   /* F2 = 'keep mine' on the keyboard (GitHub #35: had no key) */
          else if (WSB(B) || kdown == SDL_SCANCODE_ESCAPE) lk_ws_import_answer(-1); else return rd; return 1; }
        if (WSB(A) || kdown == SDL_SCANCODE_RETURN) { if (lk_ws_mfocus == 0) lk_ws_switch(lk_ws_swsel); else lk_ws_import_sel(); return 1; }
        if (WSB(X) || kdown == SDL_SCANCODE_F2) { lk_ws_export_start(0); return 1; }
        if (WSB(DPAD_UP) || kdown == SDL_SCANCODE_UP) { if (lk_ws_mfocus == 1 && lk_ws_isel > 0) lk_ws_isel--; else if (lk_ws_mfocus == 1) { lk_ws_mfocus = 0; lk_ws_swsel = 2; } else if (lk_ws_swsel > 0) lk_ws_swsel--; return 1; }   /* the switches, then the import files: one list */
        if (WSB(DPAD_DOWN) || kdown == SDL_SCANCODE_DOWN) { if (lk_ws_mfocus == 0 && lk_ws_swsel < 2) lk_ws_swsel++; else if (lk_ws_mfocus == 0) { if (lk_ws_nimp > 0) { lk_ws_mfocus = 1; lk_ws_isel = 0; } } else if (lk_ws_isel + 1 < lk_ws_nimp) lk_ws_isel++; return 1; }
    }
    if (lk_ws_tab == 6) {   /* Animations page: A = on / off, SELECT / F4 = the folder, up / down = the animation; the preview runs (a redraw per frame of its clock) */
        { static int lt = -1; const int tk = lk_ws_anim_tick(); const uint8_t *rgb; if (tk != lt && lk_an_sheet(lk_ws_asel, &rgb)) { lt = tk; rd = 1; } }
        if (WSB(A) || kdown == SDL_SCANCODE_RETURN) { lk_ws_anim_switch(lk_ws_asel); return 1; }
        if (WSB(BACK) || kdown == SDL_SCANCODE_F4) { lk_ws_open_musicdir(); return 1; }
        if (WSB(DPAD_UP) || kdown == SDL_SCANCODE_UP) { if (lk_ws_asel > 0) { lk_ws_asel--; lk_ws_msg[0] = 0; } return 1; }
        if (WSB(DPAD_DOWN) || kdown == SDL_SCANCODE_DOWN) { if (lk_ws_asel + 1 < lk_an_count() && lk_ws_asel + 1 < LK_WS_NAN) { lk_ws_asel++; lk_ws_msg[0] = 0; } return 1; }
    }
    if (lk_ws_tab == 4) {   /* Sound effects page: X sound, A listen (user 2026-12-08), Y original, left / right volume, SELECT / F4 folder, up / down (held: repeats) */
        if (WSB(A) || kdown == SDL_SCANCODE_RETURN) { lk_ws_sfx_dd_open(); return 1; }   /* (user 2026-12-10: confirm = into the sound list, second action = listen, third = original; face buttons only) */
        if (WSB(Y) || kdown == SDL_SCANCODE_DELETE) { lk_ws_sfx_change(0, 0, 1); return 1; }
        if (WSB(X) || kdown == SDL_SCANCODE_SPACE) { lk_ws_sfx_listen(); return 1; }
        if (WSB(BACK) || kdown == SDL_SCANCODE_F4) { lk_ws_open_musicdir(); return 1; }
        { static float lastlev = -2; const float lv = lk_sfxmod_level(lk_ws_sfx[lk_ws_esel].num); if (lv != lastlev) { lastlev = lv; rd = 1; } }   /* the file was decoded: shown at once */
        static Uint32 trep; static int held; const Uint8 *ks = SDL_GetKeyboardState(NULL);
        const int dir = ((cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP]) ? -1 : ((cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN]) ? 1 : 0;
        const int dv = ((cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1) || ks[SDL_SCANCODE_LEFT]) ? -10 : ((cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1) || ks[SDL_SCANCODE_RIGHT]) ? 10 : 0;
        if (!dir && !dv) held = 0;
        else if (!held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 300 : 80)) { held = held ? 2 : 1; trep = SDL_GetTicks();
            if (dir) { const int s2 = lk_ws_esel + dir; if (s2 >= 0 && s2 < LK_WS_NE) { lk_ws_esel = s2; lk_ws_msg[0] = 0; rd = 1; } }
            else { lk_ws_sfx_change(0, dv, 0); rd = 1; } }
    }
    if (lk_ws_tab == 0) {   /* Music page */
        { static float lastlev = -1; const float lv = lk_musmod_level(lk_ws_pieces[lk_ws_msel].num); if (lv != lastlev) { lastlev = lv; rd = 1; } }   /* the loudness measurement finished: shown at once (it said 'being measured' until a key) */
        if (WSB(A) || kdown == SDL_SCANCODE_RETURN) { lk_ws_dd_open(); return 1; }   /* (user 2026-12-10: confirm = into the song list, second action = listen to what is set, third = original; face buttons only) */
        if (WSB(Y) || kdown == SDL_SCANCODE_DELETE) { lk_ws_music_change(0, 0, 1); return 1; }
        if (WSB(X) || kdown == SDL_SCANCODE_SPACE) { lk_ws_music_preview(); return 1; }
        if (WSB(BACK) || kdown == SDL_SCANCODE_F4) { lk_ws_open_musicdir(); return 1; }   /* the music folder in the file manager (GitHub #30) */
        static Uint32 trep; static int held; const Uint8 *ks = SDL_GetKeyboardState(NULL);
        int U = (cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP], D = (cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN];
        int Lf = (cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1) || ks[SDL_SCANCODE_LEFT], Rt = (cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1) || ks[SDL_SCANCODE_RIGHT];
        int dir = U ? -1 : D ? 1 : 0, dv = Lf ? -10 : Rt ? 10 : 0;
        if (!dir && !dv) held = 0;
        else if (!held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 300 : 80)) { held = held ? 2 : 1; trep = SDL_GetTicks();
            if (dir) { int s2 = lk_ws_msel + dir; if (s2 >= 0 && s2 < LK_WS_NP) { lk_ws_msel = s2; lk_ws_msg[0] = 0; rd = 1; } }
            else { lk_ws_music_change(0, dv, 0); rd = 1; } }
    }
    if (LK_WS_LIST()) {
        if (WSB(RIGHTSTICK) || kdown == SDL_SCANCODE_F3 || (kdown == SDL_SCANCODE_F && (SDL_GetModState() & KMOD_CTRL))) { lk_ws_search_on(1); return 1; }   /* search: R3 / F3 / Ctrl+F */
        if (WSB(X) || kdown == SDL_SCANCODE_F2) { lk_ws_filter = (lk_ws_filter + 1) & 3; lk_ws_sel = lk_ws_top = 0; rd = 1; }
        if (WSB(BACK) || kdown == SDL_SCANCODE_F4) { if (lk_ws_nlang) { lk_ws_lang = (lk_ws_lang + 1) % lk_ws_nlang; lk_ws_sel = lk_ws_top = 0; } rd = 1; }
        /* up / down (held: repeats after 300 ms, then every 50 ms); left / right = a page */
        static Uint32 trep; static int held; const Uint8 *ks = SDL_GetKeyboardState(NULL);
        int U = (cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP], D = (cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN];
        int Lf = (cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1) || ks[SDL_SCANCODE_LEFT], Rt = (cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1) || ks[SDL_SCANCODE_RIGHT];
        int dir = U ? -1 : D ? 1 : Lf ? -pg : Rt ? pg : 0;
        if (!dir) held = 0;
        else if (!held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 300 : 50)) { held = held ? 2 : 1; trep = SDL_GetTicks(); int s = lk_ws_sel + dir; if (s < 0) s = 0; if (s >= lk_ws_nvis) s = lk_ws_nvis - 1; if (s < 0) s = 0; if (s != lk_ws_sel) { lk_ws_sel = s; rd = 1; } }
    }
#undef WSB
#undef WSB_A
#undef WSB_B
#undef WSB_X
#undef WSB_Y
#undef WSB_R2
#undef WSB_START
#undef WSB_BACK
#undef WSB_RIGHTSTICK
#undef WSB_LEFTSHOULDER
#undef WSB_RIGHTSHOULDER
#undef WSB_DPAD_UP
#undef WSB_DPAD_DOWN
    return rd;
}

static int lk_ws_key_action(const char *k) {   /* a clicked key cap of the footer = the same as pressing it */
    if (!strcmp(k, "Enter")) { if (lk_ws_searching) lk_ws_search_on(0); else if (lk_ws_editing) lk_ws_edit_end(1); return 1; }
    if (!strcmp(k, "Esc")) { if (lk_ws_searching) { lk_ws_search[0] = 0; lk_ws_search_on(0); } else if (lk_ws_editing) lk_ws_edit_end(0); return 1; }
    if (!strcmp(k, "Shift+Enter")) { if (lk_ws_editing) lk_ws_insert("\n"); return 1; }
    if (!strcmp(k, "Ctrl+Z")) { if (lk_ws_editing) { snprintf(lk_ws_ebuf, sizeof lk_ws_ebuf, "%s", lk_ws_eorig); lk_ws_ecur = (int)strlen(lk_ws_ebuf); } return 1; }
    if (lk_ws_editing || lk_ws_searching) return 0;
    if (lk_ws_tab == 0 && lk_ws_dd) { if (!strcmp(k, "A")) lk_ws_dd_take(); else if (!strcmp(k, "B")) lk_ws_dd = 0; else if (!strcmp(k, "X")) lk_ws_dd_listen(); else return 0; return 1; }
    if (lk_ws_tab == 3 && lk_ws_ask && !strcmp(k, "B")) { lk_ws_import_answer(-1); return 1; }
    if (!strcmp(k, "B")) return -1;
    if (lk_ws_tab == 3) {
        if (lk_ws_ask) { if (!strcmp(k, "A")) lk_ws_import_answer(1); else if (!strcmp(k, "X")) lk_ws_import_answer(0); else if (!strcmp(k, "B")) lk_ws_import_answer(-1); else return 0; return 1; }
        if (!strcmp(k, "A")) { if (lk_ws_mfocus == 0) lk_ws_switch(lk_ws_swsel); else lk_ws_import_sel(); } else if (!strcmp(k, "X")) lk_ws_export_start(0); else return 0; return 1; }
    if (lk_ws_tab == 6) { if (!strcmp(k, "A")) lk_ws_anim_switch(lk_ws_asel); else if (!strcmp(k, "SELECT")) lk_ws_open_musicdir(); else return 0; return 1; }
    if (lk_ws_tab == 4 && lk_ws_dd) { if (!strcmp(k, "A")) lk_ws_sfx_dd_take(); else if (!strcmp(k, "B")) lk_ws_dd = 0; else if (!strcmp(k, "X")) lk_ws_sfx_dd_listen(); else return 0; return 1; }
    if (lk_ws_tab == 4) { if (!strcmp(k, "A")) lk_ws_sfx_dd_open(); else if (!strcmp(k, "Y")) lk_ws_sfx_change(0, 0, 1); else if (!strcmp(k, "<>")) lk_ws_sfx_change(0, 10, 0); else if (!strcmp(k, "X")) lk_ws_sfx_listen(); else if (!strcmp(k, "SELECT")) lk_ws_open_musicdir(); else return 0; return 1; }
    if (lk_ws_tab == 0) { if (!strcmp(k, "A")) lk_ws_dd_open(); else if (!strcmp(k, "Y")) lk_ws_music_change(0, 0, 1); else if (!strcmp(k, "<>")) lk_ws_music_change(0, 10, 0); else if (!strcmp(k, "X")) lk_ws_music_preview(); else if (!strcmp(k, "SELECT")) lk_ws_open_musicdir(); else return 0; return 1; }
    if (!LK_WS_LIST()) return 0;
    if (!strcmp(k, "A")) { lk_ws_edit_begin(); return 1; }
    if (!strcmp(k, "Y")) { lk_ws_row_t *r = lk_ws_selrow(); if (r && *r->mod && !lk_ws_import_busy()) { lk_ws_set_mod(r, ""); lk_ws_vfilter = -1; } return 1; }
    if (!strcmp(k, "X")) { lk_ws_filter = (lk_ws_filter + 1) & 3; lk_ws_sel = lk_ws_top = 0; return 1; }
    if (!strcmp(k, "SELECT")) { if (lk_ws_nlang) { lk_ws_lang = (lk_ws_lang + 1) % lk_ws_nlang; lk_ws_sel = lk_ws_top = 0; } return 1; }
    if (!strcmp(k, "R3")) { lk_ws_search_on(1); return 1; }
    if (!strcmp(k, "START")) { lk_ws_apply_start(); return 1; }
    return 0;
}
static int lk_ws_mouse(const SDL_Event *ev) {   /* motion / click / double click / wheel; 1 = draw again, -1 = close */
    int mx, my, ww = 0, wh = 0;
    if (ev->type == SDL_MOUSEMOTION || ev->type == SDL_MOUSEBUTTONDOWN) {   /* the pixel pointer follows (window points -> buffer pixels) */
        int x = ev->type == SDL_MOUSEMOTION ? ev->motion.x : ev->button.x, y = ev->type == SDL_MOUSEMOTION ? ev->motion.y : ev->button.y;
        SDL_GetWindowSize(SDL_GetWindowFromID(ev->type == SDL_MOUSEMOTION ? ev->motion.windowID : ev->button.windowID), &ww, &wh);
        if (ww > 0 && wh > 0 && lk_ws_bw) { lk_ws_mx = x * lk_ws_bw / ww; lk_ws_my = y * lk_ws_bh / wh; lk_ws_mshow = 1; }
        if (ev->type == SDL_MOUSEMOTION) { if (lk_ws_tab == 5) lk_re_mouse(ev); return 1; }
    }
    if (lk_ws_tab == 5 && ev->type != SDL_MOUSEMOTION) { const int r5 = lk_re_mouse(ev); if (r5) return r5; }   /* the room editor: canvas, palette, side bar (tabs / footer go on below) */
    if (ev->type == SDL_MOUSEWHEEL) {
        if (lk_ws_tab == 3) { if (lk_ws_ask || lk_ws_nimp <= 0) return 0; const float wy1 = ev->wheel.y ? (float)ev->wheel.y : ev->wheel.preciseY; int d = wy1 > 0 ? -1 : wy1 < 0 ? 1 : 0; if (ev->wheel.direction == SDL_MOUSEWHEEL_FLIPPED) d = -d;
            lk_ws_isel += d; lk_ws_mfocus = 1; if (lk_ws_isel < 0) lk_ws_isel = 0; if (lk_ws_isel >= lk_ws_nimp) lk_ws_isel = lk_ws_nimp - 1; return 1; }   /* Mods page: the import list */
        if ((lk_ws_tab == 0 || lk_ws_tab == 4) && lk_ws_dd) { const float wy2 = ev->wheel.y ? (float)ev->wheel.y : ev->wheel.preciseY; int d = wy2 > 0 ? -1 : wy2 < 0 ? 1 : 0; if (ev->wheel.direction == SDL_MOUSEWHEEL_FLIPPED) d = -d;
            lk_ws_ddsel += d; if (lk_ws_ddsel < 0) lk_ws_ddsel = 0; if (lk_ws_ddsel > lk_ws_nsongs) lk_ws_ddsel = lk_ws_nsongs; return 1; }   /* the drop-down */
        if (lk_ws_tab == 4) { const float wy4 = ev->wheel.y ? (float)ev->wheel.y : ev->wheel.preciseY; lk_ws_esel += (wy4 > 0 ? -3 : wy4 < 0 ? 3 : 0) * (ev->wheel.direction == SDL_MOUSEWHEEL_FLIPPED ? -1 : 1); if (lk_ws_esel < 0) lk_ws_esel = 0; if (lk_ws_esel >= LK_WS_NE) lk_ws_esel = LK_WS_NE - 1; return 1; }
        if (lk_ws_tab == 0) { const float wy0 = ev->wheel.y ? (float)ev->wheel.y : ev->wheel.preciseY; lk_ws_msel += (wy0 > 0 ? -3 : wy0 < 0 ? 3 : 0) * (ev->wheel.direction == SDL_MOUSEWHEEL_FLIPPED ? -1 : 1); if (lk_ws_msel < 0) lk_ws_msel = 0; if (lk_ws_msel >= LK_WS_NP) lk_ws_msel = LK_WS_NP - 1; return 1; }
        if (!LK_WS_LIST() || lk_ws_editing || !lk_ws_nvis) return 0;
        const float wy = ev->wheel.y ? (float)ev->wheel.y : ev->wheel.preciseY; int d = wy > 0 ? -3 : wy < 0 ? 3 : 0; if (ev->wheel.direction == SDL_MOUSEWHEEL_FLIPPED) d = -d;
        lk_ws_sel += d; if (lk_ws_sel < 0) lk_ws_sel = 0; if (lk_ws_sel >= lk_ws_nvis) lk_ws_sel = lk_ws_nvis - 1;
        return 1;
    }
    if (ev->type != SDL_MOUSEBUTTONDOWN || ev->button.button != SDL_BUTTON_LEFT) return 0;
    SDL_GetWindowSize(SDL_GetWindowFromID(ev->button.windowID), &ww, &wh); if (ww <= 0 || wh <= 0 || !lk_ws_bw) return 0;
    mx = ev->button.x * lk_ws_bw / ww / lk_ws_sc; my = ev->button.y * lk_ws_bh / wh / lk_ws_sc;   /* window points -> buffer pixels (HiDPI) -> logical pixels */
    for (int i = lk_ws_nhit - 1; i >= 0; i--) { const lk_ws_hit_t *h = &lk_ws_hits[i];
        if (mx < h->x0 || mx > h->x1 || my < h->y0 || my > h->y1) continue;
        if ((lk_ws_tab == 0 || lk_ws_tab == 4) && lk_ws_dd && h->kind != WSH_DD && h->kind != WSH_DDBOX && h->kind != WSH_KEY) { lk_ws_dd = 0; return 1; }   /* a click beside the open drop-down closes it */
        switch (h->kind) {
        case WSH_DD: lk_ws_ddsel = h->arg; if (lk_ws_tab == 4) lk_ws_sfx_dd_take(); else lk_ws_dd_take(); return 1;   /* a click on a song takes it */
        case WSH_DDBOX: return 0;
        case WSH_KEY: return lk_ws_key_action(h->key);
        case WSH_TAB: if (lk_ws_editing || lk_ws_searching || lk_ws_ask) return 0; lk_ws_set_tab(h->arg); if (lk_ws_tab == 3 && !lk_ws_applying) lk_ws_nimp = -1; return 1;
        case WSH_SEARCH: if (lk_ws_editing) return 0; lk_ws_search_on(1); return 1;
        case WSH_EDIT: if (lk_ws_tab == 4) { lk_ws_sfx_dd_open(); return 1; } if (lk_ws_tab == 0) { lk_ws_dd_open(); return 1; } if (lk_ws_editing) { lk_ws_edit_click(mx, my); return 1; } if (!lk_ws_searching) lk_ws_edit_begin(); return 1;
        case WSH_VOL: if (lk_ws_tab == 4 && h->arg > 0) { int v = ((mx - h->x0) * 200 / h->arg + 5) / 10 * 10; v = v < 0 ? 0 : v > 200 ? 200 : v; lk_ws_sfx_change(0, v - lk_sfxmod_vol(lk_ws_sfx[lk_ws_esel].num), 0); return 1; }
                      if (lk_ws_tab == 0 && h->arg > 0) { int v = ((mx - h->x0) * 200 / h->arg + 5) / 10 * 10; v = v < 0 ? 0 : v > 200 ? 200 : v; lk_ws_music_change(0, v - lk_musmod_vol(lk_ws_pieces[lk_ws_msel].num), 0); } return 1;
        case WSH_SW: if (lk_ws_tab == 3 && !lk_ws_ask) { lk_ws_mfocus = 0; lk_ws_swsel = h->arg; lk_ws_switch(h->arg); } if (lk_ws_tab == 6) { lk_ws_asel = h->arg; lk_ws_anim_switch(h->arg); } return 1;   /* one click switches */
        case WSH_ROW: if (lk_ws_tab == 4) { lk_ws_esel = h->arg; lk_ws_msg[0] = 0; if (ev->button.clicks >= 2) lk_ws_sfx_listen(); return 1; }
                      if (lk_ws_tab == 3) { if (!lk_ws_ask) { lk_ws_mfocus = 1; lk_ws_isel = h->arg; if (ev->button.clicks >= 2) lk_ws_import_sel(); } return 1; }
                      if (lk_ws_tab == 0) { lk_ws_msel = h->arg; lk_ws_msg[0] = 0; if (ev->button.clicks >= 2) lk_ws_dd_open(); return 1; }
                      if (lk_ws_editing) return 0; if (lk_ws_searching) lk_ws_search_on(0); lk_ws_sel = h->arg; if (ev->button.clicks >= 2) lk_ws_edit_begin(); return 1;   /* double click = edit */
        default: return 0;
        }
    }
    return 0;
}

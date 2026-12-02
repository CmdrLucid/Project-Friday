/* ---- Mod Workshop pages (tools/modws/modws.c, put into platform_sdl.c by tools/patch_modws.py; docs/MOD_WORKSHOP_PLAN.md) ----
   Layout of the mock-ups v1 (~/Project-Friday-Test/Mockups/mod_menue, user: "Das sieht gut aus"): logical pixels (640 x 400 at 1280 x 800),
   drawn at the whole-number scale lk_ws_sc; Galmuri 11 for every letter (user 2026-12-02).  Data: <exe dir>/lang/modws.dat (tools/modwsdata.py,
   written at every start from the player's ROM + lang files + mods; local only).  Nothing here touches the game state. */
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
typedef struct { const char *blk, *key, *cur, *mod; short lang; unsigned char refused; } lk_ws_row_t;
typedef struct { const char *code, *name; int r0, r1; } lk_ws_lang_t;
typedef struct { char t; const char *a, *b, *c; } lk_ws_kv_t;   /* U / E / F / M / C lines */
static char *lk_ws_dbuf; static lk_ws_row_t *lk_ws_rows; static int lk_ws_nrows; static lk_ws_lang_t lk_ws_langs[24]; static int lk_ws_nlang;
static lk_ws_kv_t *lk_ws_kv; static int lk_ws_nkv; static int lk_ws_dstate;   /* 0 not tried, 1 ok, -1 missing */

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
        char *f[6]; int nf = lk_ws_split(l, f, 6); char t = f[0][0];
        if (f[0][1] == 0) {
            if (t == 'L' && nf >= 3 && lk_ws_nlang < 24) { lk_ws_lang_t *g = &lk_ws_langs[lk_ws_nlang++]; g->code = f[1]; g->name = f[2]; g->r0 = g->r1 = lk_ws_nrows; }
            else if (t == 'R' && nf >= 5 && lk_ws_nlang) { lk_ws_row_t *r = &lk_ws_rows[lk_ws_nrows++]; r->blk = f[1]; r->key = f[2]; r->cur = f[3]; r->mod = f[4]; r->lang = (short)(lk_ws_nlang - 1); lk_ws_langs[lk_ws_nlang - 1].r1 = lk_ws_nrows; }
            else if (t == 'X' && nf >= 3 && lk_ws_nlang) { lk_ws_lang_t *g = &lk_ws_langs[lk_ws_nlang - 1]; for (int i = g->r0; i < g->r1; i++) if (!strcmp(lk_ws_rows[i].key, f[2]) && !strcmp(lk_ws_rows[i].blk, f[1])) lk_ws_rows[i].refused = 1; }
            else if ((t == 'U' && nf >= 4) || ((t == 'E' || t == 'F' || t == 'M' || t == 'C') && nf >= 3)) { lk_ws_kv_t *k = &lk_ws_kv[lk_ws_nkv++]; k->t = t; k->a = f[1]; k->b = f[2]; k->c = nf > 3 ? f[3] : ""; }
        }
        l = nx;
    }
    lk_ws_dstate = 1;
    printf("modws: %s: %d languages, %d texts\n", p, lk_ws_nlang, lk_ws_nrows);
}
static const char *lk_ws_curcode(void) { extern const char *lk_lang_curcode(void); const char *c = lk_lang_curcode(); return c && *c ? c : "en"; }
static const char *lk_ws_tr(const char *en) {   /* the workshop's own words in the game's language (tools/modws/ui.json), else English */
    const char *c = lk_ws_curcode();
    for (int i = 0; i < lk_ws_nkv; i++) if (lk_ws_kv[i].t == 'U' && !strcmp(lk_ws_kv[i].a, c) && !strcmp(lk_ws_kv[i].b, en)) return lk_ws_kv[i].c;
    return en;
}
static const char *lk_ws_orig(const lk_ws_row_t *r) {   /* the English original of a row ("" unknown) */
    char t = !strcmp(r->blk, "friday") ? 'F' : !strcmp(r->blk, "map_areas") ? 'M' : !strcmp(r->blk, "charnames") ? 'C' : !strcmp(r->blk, "ui_text") ? 0 : 'E';
    if (!t) return r->key;
    for (int i = 0; i < lk_ws_nkv; i++) if (lk_ws_kv[i].t == t && !strcmp(lk_ws_kv[i].a, r->key)) return lk_ws_kv[i].b;
    return "";
}

/* ---------- page state ---------- */
static int lk_ws_tab = 1, lk_ws_lang = -1, lk_ws_filter, lk_ws_sel, lk_ws_top;   /* tab 0 music, 1 texts, 2 names, 3 mods */
static int *lk_ws_vis, lk_ws_nvis, lk_ws_vlang = -2, lk_ws_vfilter = -1;
static void lk_ws_pick_lang(void) {
    if (lk_ws_lang >= 0 && lk_ws_lang < lk_ws_nlang) return;
    const char *c = lk_ws_curcode(); lk_ws_lang = 0;
    for (int i = 0; i < lk_ws_nlang; i++) if (!strcmp(lk_ws_langs[i].code, c)) lk_ws_lang = i;   /* the game's language; English -> the first one */
}
static void lk_ws_build_vis(void) {   /* the rows of the Texts page for this language and filter */
    if (lk_ws_vlang == lk_ws_lang && lk_ws_vfilter == lk_ws_filter && lk_ws_vis) return;
    free(lk_ws_vis); lk_ws_vis = NULL; lk_ws_nvis = 0; lk_ws_vlang = lk_ws_lang; lk_ws_vfilter = lk_ws_filter;
    if (lk_ws_lang < 0 || lk_ws_lang >= lk_ws_nlang) return;
    const lk_ws_lang_t *g = &lk_ws_langs[lk_ws_lang];
    lk_ws_vis = (int *)malloc(sizeof(int) * (size_t)(g->r1 - g->r0 + 1)); if (!lk_ws_vis) return;
    static const char *const order[] = { "strings", "item_dialog", "names", "map_areas", "ui_text", "friday" };   /* dialogue first, as in the mock-ups; charnames -> the Names page */
    for (int b = 0; b < 6; b++)
        for (int i = g->r0; i < g->r1; i++) { const lk_ws_row_t *r = &lk_ws_rows[i];
            if (strcmp(r->blk, order[b])) continue;
            if (lk_ws_filter == 1 && !*r->mod) continue;
            if (lk_ws_filter == 2 && *r->cur) continue;
            if (lk_ws_filter == 3 && !r->refused) continue;
            lk_ws_vis[lk_ws_nvis++] = i; }
    if (lk_ws_sel >= lk_ws_nvis) lk_ws_sel = lk_ws_nvis ? lk_ws_nvis - 1 : 0;
    if (lk_ws_sel < 0) lk_ws_sel = 0;
}

/* ---------- drawing in logical pixels ---------- */
static void ws_rect(int x, int y, int w, int h, uint32_t c) { lk_ws_fill(x * lk_ws_sc, y * lk_ws_sc, w * lk_ws_sc, h * lk_ws_sc, c); }
static void ws_box(int x0, int y0, int x1, int y1, uint32_t fill) {   /* the menu box: grey edge, white line, fill (corners cut) */
    ws_rect(x0 + 1, y0, x1 - x0 - 1, 1, WS_EDGE); ws_rect(x0 + 1, y1, x1 - x0 - 1, 1, WS_EDGE); ws_rect(x0, y0 + 1, 1, y1 - y0 - 1, WS_EDGE); ws_rect(x1, y0 + 1, 1, y1 - y0 - 1, WS_EDGE);
    ws_rect(x0 + 1, y0 + 1, x1 - x0 - 1, y1 - y0 - 1, WS_WHITE); ws_rect(x0 + 2, y0 + 2, x1 - x0 - 3, y1 - y0 - 3, fill);
}
static int ws_tw(const char *t) { int w = 0; while (*t) w += lk_ws_adv(&lk_ws_f[0], lk_ws_utf8(&t)); return w; }
static int ws_text(int x, int y, const char *t, uint32_t c, int maxw) {   /* one line at logical (x, y) = top of the capitals; cut with an ellipsis at maxw (0 = no limit); returns the end x */
    const lk_wsf_t *f = &lk_ws_f[0]; int cx = x, ell = lk_ws_adv(f, 0x2026);
    if (!f->d) return x;
    while (*t) {
        const char *q = t; uint32_t cp = lk_ws_utf8(&q); if (cp == '\n') cp = ' '; int a = lk_ws_adv(f, cp);
        if (maxw > 0 && cx + a > x + maxw - (*q ? ell : 0)) { if (*q || cx + a > x + maxw) lk_ws_ch(f, cx * lk_ws_sc, (y - 3) * lk_ws_sc, 0x2026, lk_ws_sc, c), cx += ell; else { lk_ws_ch(f, cx * lk_ws_sc, (y - 3) * lk_ws_sc, cp, lk_ws_sc, c); cx += a; } break; }
        lk_ws_ch(f, cx * lk_ws_sc, (y - 3) * lk_ws_sc, cp, lk_ws_sc, c); cx += a; t = q;
    }
    return cx;
}
static int ws_wrap(int x, int y, int w, int maxlines, const char *t, uint32_t c) {   /* word wrap (real line breaks kept); returns the number of lines */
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
static void ws_sel(int x0, int y0, int x1, int y1) {   /* selected row: lighter bar + golden corners */
    ws_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, WS_HI);
    ws_rect(x0, y0, 7, 1, WS_GOLD); ws_rect(x0, y0, 1, 4, WS_GOLD); ws_rect(x1 - 6, y0, 7, 1, WS_GOLD); ws_rect(x1, y0, 1, 4, WS_GOLD);
    ws_rect(x0, y1, 7, 1, WS_GOLD); ws_rect(x0, y1 - 3, 1, 4, WS_GOLD); ws_rect(x1 - 6, y1, 7, 1, WS_GOLD); ws_rect(x1, y1 - 3, 1, 4, WS_GOLD);
}
static void ws_clean(const char *s, char *d, int n) {   /* a text for the list: layout codes out, {Item} -> (Item), line breaks -> space */
    int o = 0;
    while (*s && o < n - 8) {
        if (*s == '{') { const char *e = strchr(s, '}'); if (!e) break; int L = (int)(e - s - 1); char k[40]; snprintf(k, sizeof k, "%.*s", L < 39 ? L : 39, s + 1); s = e + 1;
            if (!strcmp(k, "SoftNewLine") || !strcmp(k, "NewLine") || !strcmp(k, "BreakSpace")) { if (o && d[o - 1] != ' ') d[o++] = ' '; continue; }
            if (!strncmp(k, "Wait", 4) || !strncmp(k, "Continue", 8) || !strcmp(k, "Speaker") || !strncmp(k, "Ctl", 3) || !strncmp(k, "Pause", 5) || !strcmp(k, "BreakPoint") || !strcmp(k, "Hyphen")) continue;
            if (k[0] == '=') { int L2 = (int)strlen(k + 1); if (o + L2 < n - 8) { memcpy(d + o, k + 1, (size_t)L2); if (d[o] >= 'a' && d[o] <= 'z') d[o] -= 32; o += L2; } continue; }
            int L2 = (int)strlen(k); if (o + L2 + 2 < n - 8) { d[o++] = '('; memcpy(d + o, k, (size_t)L2); o += L2; d[o++] = ')'; } continue; }
        if (*s == '\n') { if (o && d[o - 1] != ' ') d[o++] = ' '; s++; continue; }
        d[o++] = *s++;
    }
    d[o] = 0;
}
static const char *const lk_ws_tabs[4] = { "Music", "Texts", "Names", "Mods" };
static const char *const lk_ws_filters[4] = { "All", "Changed", "Not translated", "Refused" };

static void lk_ws_tabbar(void) {
    const int LW = lk_ws_LW; ws_box(6, 4, LW - 7, 26, WS_PUR);
    int x = 16; x = ws_text(x, 11, "MOD", WS_GOLD, 0) + 10;
    x = ws_key(x, 11, "L1") + 12;
    for (int i = 0; i < 4; i++) { const char *n = lk_ws_tr(lk_ws_tabs[i]); int w = ws_tw(n);
        if (i == lk_ws_tab) { ws_rect(x - 5, 7, w + 10, 17, WS_HI); ws_rect(x - 5, 23, w + 10, 1, WS_GOLD); }
        ws_text(x, 11, n, i == lk_ws_tab ? WS_WHITE : WS_GREY, 0); x += w + 24; }
    ws_key(x, 11, "R1");
}
static void lk_ws_footer(const char *const *keys, const char *right) {   /* keys = pairs (cap, word), NULL ends */
    const int LW = lk_ws_LW, LH = lk_ws_LH; ws_box(6, LH - 24, LW - 7, LH - 5, WS_PUR);
    int x = 12; for (int i = 0; keys[i]; i += 2) { x = ws_key(x, LH - 18, keys[i]) + 3; x = ws_text(x, LH - 18, lk_ws_tr(keys[i + 1]), WS_WHITE, 0) + 12; }
    if (right) { const char *r = lk_ws_tr(right); ws_text(LW - 12 - ws_tw(r), LH - 18, r, WS_GREY, 0); }
}
static void lk_ws_page_texts(void) {
    const int LW = lk_ws_LW, LH = lk_ws_LH, y0 = 30, y1 = LH - 29, xl1 = LW * 42 / 100;
    lk_ws_pick_lang(); lk_ws_build_vis();
    /* left: search, language + filter, the list */
    ws_box(6, y0, xl1, y1, WS_PUR);
    { int x = ws_text(13, y0 + 7, lk_ws_tr("Search"), WS_WHITE, 0) + 6; ws_rect(x, y0 + 5, xl1 - 8 - x, 13, WS_DARK); }
    { char t[160]; snprintf(t, sizeof t, "%s: %s   %s: %s", lk_ws_tr("Language"), lk_ws_nlang ? lk_ws_langs[lk_ws_lang].name : "-", lk_ws_tr("Filter"), lk_ws_tr(lk_ws_filters[lk_ws_filter])); ws_text(13, y0 + 23, t, WS_GREY, xl1 - 20); }
    const int ly = y0 + 41, rows = (y1 - 4 - ly) / 14;
    if (lk_ws_sel < lk_ws_top) lk_ws_top = lk_ws_sel;
    if (lk_ws_sel >= lk_ws_top + rows) lk_ws_top = lk_ws_sel - rows + 1;
    if (lk_ws_top < 0) lk_ws_top = 0;
    if (!lk_ws_nvis) ws_text(13, ly + 2, lk_ws_tr(lk_ws_dstate < 0 ? "No data (modws.dat missing)" : "No texts for this filter"), WS_GREY, xl1 - 20);
    for (int k = 0; k < rows && lk_ws_top + k < lk_ws_nvis; k++) {
        const int vi = lk_ws_top + k; const lk_ws_row_t *r = &lk_ws_rows[lk_ws_vis[vi]]; const int y = ly + k * 14;
        if (vi == lk_ws_sel) ws_sel(9, y - 3, xl1 - 9, y + 11);
        char kb[24]; { const char *c = strrchr(r->key, ':'); snprintf(kb, sizeof kb, "%.6s", c ? c + 1 : r->key); } int kx = ws_text(13, y + 1, kb, vi == lk_ws_sel ? WS_GOLD : WS_GREY, 0); (void)kx;
        char tb[400]; const char *src = *r->mod ? r->mod : *r->cur ? r->cur : lk_ws_orig(r); ws_clean(src, tb, sizeof tb);
        ws_text(56, y + 1, tb, *r->mod ? WS_GREEN : *r->cur ? WS_WHITE : WS_DIMG, xl1 - 64);
    }
    if (lk_ws_nvis > rows) { int bh = (y1 - ly - 4) * rows / lk_ws_nvis; if (bh < 6) bh = 6; int by = ly - 2 + (y1 - ly - 4 - bh) * lk_ws_top / (lk_ws_nvis - rows); ws_rect(xl1 - 6, ly - 2, 2, y1 - ly - 4, WS_DARK); ws_rect(xl1 - 6, by, 2, bh, WS_GREY); }
    /* right: original, current, own text */
    const int xr0 = xl1 + 6, xr1 = LW - 7, tw = xr1 - xr0 - 16; ws_box(xr0, y0, xr1, y1, WS_PUR);
    int y = y0 + 7;
    if (lk_ws_nvis) {
        const lk_ws_row_t *r = &lk_ws_rows[lk_ws_vis[lk_ws_sel]]; char tb[1200];
        { char h[120]; snprintf(h, sizeof h, "%s   %s %s", lk_ws_tr("Original (from your ROM)"), r->blk, r->key); ws_text(xr0 + 8, y, h, WS_GOLD, tw); }
        ws_clean(lk_ws_orig(r), tb, sizeof tb); y += 14 * ws_wrap(xr0 + 8, y + 14, tw, 4, tb, WS_WHITE) + 22;
        ws_text(xr0 + 8, y, lk_ws_tr("Current"), WS_GOLD, 0); ws_clean(*r->cur ? r->cur : "-", tb, sizeof tb); y += 14 * ws_wrap(xr0 + 8, y + 14, tw, 4, tb, *r->cur ? WS_WHITE : WS_DIMG) + 22;
        ws_text(xr0 + 8, y, lk_ws_tr("Your text"), WS_GOLD, 0); y += 14;
        ws_rect(xr0 + 8, y, tw, 46, WS_GOLD); ws_rect(xr0 + 9, y + 1, tw - 2, 44, WS_DARK);
        ws_clean(*r->mod ? r->mod : "", tb, sizeof tb); ws_wrap(xr0 + 13, y + 5, tw - 10, 3, tb, WS_WHITE); y += 52;
        if (r->refused) ws_text(xr0 + 8, y, lk_ws_tr("Refused by the last build: the translation stays"), WS_RED, tw);
    }
    { int nm = 0, nr = 0; if (lk_ws_nlang) for (int i = lk_ws_langs[lk_ws_lang].r0; i < lk_ws_langs[lk_ws_lang].r1; i++) { nm += *lk_ws_rows[i].mod != 0; nr += lk_ws_rows[i].refused; }
      char t[120]; snprintf(t, sizeof t, "%d %s, %d %s", nm, lk_ws_tr("texts changed"), nr, lk_ws_tr("problems")); ws_text(xr0 + 8, y1 - 18, t, nr ? WS_RED : WS_GREEN, tw); }
    static const char *const keys[] = { "X", "Filter", "SELECT", "Language", "B", "Back", NULL };
    lk_ws_footer(keys, "Editing comes next");
}
static void lk_ws_page_later(void) {
    const int LW = lk_ws_LW, LH = lk_ws_LH; ws_box(6, 30, LW - 7, LH - 29, WS_PUR);
    ws_text(16, 40, lk_ws_tr(lk_ws_tabs[lk_ws_tab]), WS_GOLD, 0);
    ws_text(16, 60, lk_ws_tr("This page comes in a later step."), WS_GREY, LW - 40);
    static const char *const keys[] = { "B", "Back", NULL }; lk_ws_footer(keys, NULL);
}
static void lk_ws_render(int W, int H) {
    lk_ws_loadf(&lk_ws_f[0], "ws_galmuri11.dat"); lk_ws_load_data();   /* once; not in the measured time */
    const Uint64 t0 = SDL_GetPerformanceCounter();
    if (lk_ws_bw != W || lk_ws_bh != H) { free(lk_ws_buf); lk_ws_buf = (uint32_t *)malloc((size_t)W * H * 4); lk_ws_bw = lk_ws_buf ? W : 0; lk_ws_bh = lk_ws_buf ? H : 0; }
    if (!lk_ws_buf) return;
    lk_ws_sc = W / 640 < H / 400 ? W / 640 : H / 400; if (lk_ws_sc < 1) lk_ws_sc = 1;   /* whole-number scale: 2 at 1280 x 800 (Steam Deck) */
    lk_ws_LW = W / lk_ws_sc; lk_ws_LH = H / lk_ws_sc;
    for (size_t i = 0; i < (size_t)W * H; i++) lk_ws_buf[i] = 0xFF101010u;
    if (!lk_ws_f[0].d) { lk_ws_fill(0, 0, W, 8, WS_RED); return; }
    lk_ws_tabbar();
    if (lk_ws_tab == 1) lk_ws_page_texts(); else lk_ws_page_later();
    lk_ws_ms = (double)(SDL_GetPerformanceCounter() - t0) * 1000.0 / (double)SDL_GetPerformanceFrequency();
}
static int lk_ws_input(uint32_t ed, uint32_t cur, int kdown) {   /* one pass of the page's loop: 1 = draw again, -1 = close */
    int rd = 0; const int pg = (lk_ws_LH - 29 - 71) / 14;
#define WSB(b) (ed & (1u << SDL_CONTROLLER_BUTTON_##b))
    if (WSB(B) || kdown == SDL_SCANCODE_ESCAPE || kdown == SDL_SCANCODE_F8) return -1;
    if (WSB(RIGHTSHOULDER) || kdown == SDL_SCANCODE_PAGEDOWN || kdown == SDL_SCANCODE_TAB) { lk_ws_tab = (lk_ws_tab + 1) & 3; rd = 1; }
    if (WSB(LEFTSHOULDER) || kdown == SDL_SCANCODE_PAGEUP) { lk_ws_tab = (lk_ws_tab + 3) & 3; rd = 1; }
    if (lk_ws_tab == 1) {
        if (WSB(X) || kdown == SDL_SCANCODE_F) { lk_ws_filter = (lk_ws_filter + 1) & 3; lk_ws_sel = lk_ws_top = 0; rd = 1; }
        if (WSB(BACK) || kdown == SDL_SCANCODE_L) { if (lk_ws_nlang) { lk_ws_lang = (lk_ws_lang + 1) % lk_ws_nlang; lk_ws_sel = lk_ws_top = 0; } rd = 1; }
        /* up / down (held: repeats after 300 ms, then every 50 ms); left / right = a page */
        static Uint32 trep; static int held; const Uint8 *ks = SDL_GetKeyboardState(NULL);
        int U = (cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP], D = (cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN];
        int Lf = (cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1) || ks[SDL_SCANCODE_LEFT], Rt = (cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1) || ks[SDL_SCANCODE_RIGHT];
        int dir = U ? -1 : D ? 1 : Lf ? -pg : Rt ? pg : 0;
        if (!dir) held = 0;
        else if (!held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 300 : 50)) { held = held ? 2 : 1; trep = SDL_GetTicks(); int s = lk_ws_sel + dir; if (s < 0) s = 0; if (s >= lk_ws_nvis) s = lk_ws_nvis - 1; if (s < 0) s = 0; if (s != lk_ws_sel) { lk_ws_sel = s; rd = 1; } }
    }
#undef WSB
    return rd;
}

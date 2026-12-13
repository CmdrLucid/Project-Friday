/* ---- LK_RASHADER v2: the SHADER PANEL (Options > Shader; tools/patch_rashader.py), user 2026-12-10: 'mach B' = an own bar in the fine
   workshop font at the right window edge, the picture stays visible beside it (like RetroArch's quick menu).  Rows: our filters (Filter, xBR,
   De-Dither = the option ids, same get / step as the menu rows), the RetroArch folder + preset, the preset's parameters (librashader runtime
   parameters, changed live with set_param, kept per preset in <shaders>/Project-Friday-params.txt), Reset all.  Drawn with the Mod Workshop's
   drawing helpers (ws_box / ws_text / ws_sel) into its own buffer: the workshop's buffer globals are swapped for the drawing and put back.
   The game does not run while the bar is open (modal loop like the workshop); the picture is presented ~20 times a second so presets that
   use earlier frames settle. ---- */
static volatile int lk_shb_req, lk_shb_want; static int lk_shb_open;
static uint32_t *lk_shb_buf; static int lk_shb_bw, lk_shb_bh, lk_shb_tw, lk_shb_th; static SDL_Texture *lk_shb_tex;
static int lk_shb_sel, lk_shb_scroll, lk_shb_LW, lk_shb_LH, lk_shb_sc, lk_shb_px0;   /* px0 = the bar's left edge in window pixels */
enum { SPR_HEAD, SPR_OPT, SPR_FOLDER, SPR_PRESET, SPR_PARAM, SPR_RESET, SPR_NOTE, SPR_ONOFF };   /* SPR_ONOFF: RetroArch shader On / Off (2026-12-10) */
typedef struct { int kind, arg; } lk_shb_row_t;
static lk_shb_row_t lk_shb_rows[700]; static int lk_shb_nrows;
static const int lk_shb_ids[3] = { 2, 69, 5 };   /* Filter, xBR, De-Dither */
extern int platform_option_get(int id); extern void platform_option_step(int id);
extern const char *lk_shb_optname(int id); extern const char *lk_shb_optval(int id, int v); extern int lk_shb_optcnt(int id); extern const char *lk_shb_opthelp(int id);
extern int lk_shb_in_menu(void);
void platform_request_shader(int from_fs) {   /* Start menu: lk_shb_want (the menu is closed first, then the bar opens; at this call the menu loop is not on the
                                               recompiled call stack, so lk_shb_in_menu() can only be asked from the pad read); file select window: at once */
  if (from_fs) lk_shb_req = 1; else lk_shb_want = 1;
  printf("shaderpanel: requested by Options > Shader (%s)\n", from_fs ? "file select" : "Start menu"); }
int lk_shb_autoback(void) {   /* input.c, every pad read: the Start menu is closed first (B pulses), then the bar opens over the free picture.
                                 'Menu open' = the game loop step $001788 has not run for a few frames (lk_shb_loopf; the call-stack test lk_in_menu is false
                                 at the pad read: the first try opened the bar over the menu, user 2026-12-10) */
  static int calm; extern long lk_shb_loopf(void); const long f = platform_frame_number();
  if (!lk_shb_want) return 0;
  if (f - lk_shb_loopf() > 3) { calm = 0; return (f & 7) == 0; }   /* one-frame presses (2026-12-10: 8 frames held reached the first game frames after the menu closed: Nigel jumped) */
  { static int need = -1; if (need < 0) { const char *e = getenv("LANDSTALKER_SHBCALM"); need = e && *e ? atoi(e) : 20; } if (++calm >= need) {   /* test aid LANDSTALKER_SHBCALM: game loop frames after the menu before the bar opens */ lk_shb_want = 0; calm = 0; lk_shb_req = 1; printf("shaderpanel: menu closed, frame %ld\n", f); } }
  return 0; }
/* the folders of the preset list (the list is sorted by path, so a folder's presets are together) */
static void lk_shb_folder_of(const char *rel, char *out, size_t n) { const char *s = strrchr(rel, '/'); size_t L = s ? (size_t)(s - rel) : 0; if (L >= n) L = n - 1; memcpy(out, rel, L); out[L] = 0; }
static int lk_shb_nfolders(void) { int i, n = 0; char a[600], b[600] = "\x01"; for (i = 0; i < lk_rs_n; i++) { lk_shb_folder_of(lk_rs_list[i], a, sizeof a); if (strcmp(a, b)) { n++; snprintf(b, sizeof b, "%s", a); } } return n; }
static char lk_shb_folder[600]; static int lk_shb_folder_set;
static void lk_shb_folder_init(void) { if (lk_shb_folder_set) return; lk_shb_folder_set = 1; if (lk_rs_cur[0]) lk_shb_folder_of(lk_rs_cur, lk_shb_folder, sizeof lk_shb_folder); else if (lk_rs_n) lk_shb_folder_of(lk_rs_list[0], lk_shb_folder, sizeof lk_shb_folder); }
static void lk_shb_folder_step(int d) {   /* the next / previous folder; its first preset is chosen */
  int i, k = -1, n = 0; static char names[200][160];
  { char a[600], b[600] = "\x01"; for (i = 0; i < lk_rs_n && n < 200; i++) { lk_shb_folder_of(lk_rs_list[i], a, sizeof a); if (strcmp(a, b)) { snprintf(names[n], sizeof names[n], "%s", a); snprintf(b, sizeof b, "%s", a); n++; } } }
  if (!n) return;
  for (i = 0; i < n; i++) if (!strcmp(names[i], lk_shb_folder)) k = i;
  k = ((k < 0 ? 0 : k) + d + n) % n; snprintf(lk_shb_folder, sizeof lk_shb_folder, "%s", names[k]);
  for (i = 0; i < lk_rs_n; i++) { char a[600]; lk_shb_folder_of(lk_rs_list[i], a, sizeof a); if (!strcmp(a, lk_shb_folder)) { snprintf(lk_rs_cur, sizeof lk_rs_cur, "%s", lk_rs_list[i]); break; } }
  lk_rs_save(); lk_rs_hold = SDL_GetTicks() + 350; }
static void lk_shb_preset_step(int d) {   /* Off + the presets of the shown folder */
  int idx[4000], n = 0, i, k = 0; char a[600];
  idx[n++] = -1;
  for (i = 0; i < lk_rs_n && n < 4000; i++) { lk_shb_folder_of(lk_rs_list[i], a, sizeof a); if (!strcmp(a, lk_shb_folder)) idx[n++] = i; }
  for (i = 1; i < n; i++) if (!strcmp(lk_rs_list[idx[i]], lk_rs_cur)) k = i;
  k = (k + d + n) % n; snprintf(lk_rs_cur, sizeof lk_rs_cur, "%s", idx[k] < 0 ? "" : lk_rs_list[idx[k]]);
  lk_rs_save(); lk_rs_hold = SDL_GetTicks() + 350; }
static void lk_shb_build_rows(void) {
  int i; lk_shb_nrows = 0;
#define SPADD(k, a) do { if (lk_shb_nrows < 700) { lk_shb_rows[lk_shb_nrows].kind = (k); lk_shb_rows[lk_shb_nrows].arg = (a); lk_shb_nrows++; } } while (0)
  SPADD(SPR_HEAD, 0);
  for (i = 0; i < 3; i++) SPADD(SPR_OPT, lk_shb_ids[i]);
  SPADD(SPR_HEAD, 1);
  if (lk_rs_libst < 0) SPADD(SPR_NOTE, 0);
  else if (!lk_rs_n) SPADD(SPR_NOTE, 1);
  else {
    SPADD(SPR_ONOFF, 0);
    if (lk_shb_nfolders() > 1) SPADD(SPR_FOLDER, 0);
    SPADD(SPR_PRESET, 0);
    if (lk_rs_cur[0] && lk_rs_bad && !strcmp(lk_rs_live, lk_rs_cur)) SPADD(SPR_NOTE, 2);
    else if (lk_rs_cur[0] && lk_rs_np > 0 && !strcmp(lk_rs_live, lk_rs_cur)) {
      SPADD(SPR_HEAD, 2);
      for (i = 0; i < lk_rs_np; i++) SPADD(SPR_PARAM, i);
      SPADD(SPR_RESET, 0); }
    else if (lk_rs_cur[0] && strcmp(lk_rs_live, lk_rs_cur)) SPADD(SPR_NOTE, 3); }
#undef SPADD
  }
static int lk_shb_selectable(int r) { int k = lk_shb_rows[r].kind; if (k == SPR_HEAD || k == SPR_NOTE) return 0; if (k == SPR_PARAM && lk_rs_p[lk_shb_rows[r].arg].max <= lk_rs_p[lk_shb_rows[r].arg].min) return 0; return 1; }
static void lk_shb_fix_sel(int dir) { int g = 0; if (lk_shb_sel >= lk_shb_nrows) lk_shb_sel = lk_shb_nrows - 1; if (lk_shb_sel < 0) lk_shb_sel = 0;
  while (lk_shb_nrows && !lk_shb_selectable(lk_shb_sel) && g++ < 1400) { lk_shb_sel += dir ? dir : 1; if (lk_shb_sel >= lk_shb_nrows) { lk_shb_sel = lk_shb_nrows - 1; dir = -1; } if (lk_shb_sel < 0) { lk_shb_sel = 0; dir = 1; } } }
static void lk_shb_fmt(const lk_rs_param_t *p, float v, char *b, size_t n) {   /* as many decimals as the step has */
  int dec = 0; float s = p->step > 0 ? p->step : 0.01f; while (dec < 4 && fabsf(s - roundf(s)) > 0.0001f) { s *= 10.0f; dec++; }
  snprintf(b, n, "%.*f", dec, v); }
static int lk_shb_change(int d) {   /* left / right on the selected row; 1 = changed */
  lk_shb_row_t *r; if (lk_shb_sel < 0 || lk_shb_sel >= lk_shb_nrows) return 0; r = &lk_shb_rows[lk_shb_sel];
  if (r->kind == SPR_OPT) { int n = lk_shb_optcnt(r->arg), k, steps = d > 0 ? 1 : n - 1; for (k = 0; k < steps; k++) platform_option_step(r->arg); return 1; }
  if (r->kind == SPR_ONOFF) { lk_rs_toggle(); lk_rs_hold = SDL_GetTicks(); return 1; }
  if (r->kind == SPR_FOLDER) { lk_shb_folder_step(d); return 1; }
  if (r->kind == SPR_PRESET) { lk_shb_preset_step(d); return 1; }
  if (r->kind == SPR_PARAM) { lk_rs_param_t *p = &lk_rs_p[r->arg]; float s = p->step > 0 ? p->step : (p->max - p->min) / 100.0f, v = p->val + d * s;
    if (v < p->min) v = p->min; if (v > p->max) v = p->max; v = p->min + roundf((v - p->min) / s) * s; if (v > p->max) v = p->max;
    if (v == p->val) return 0; lk_rs_param_set(r->arg, v); return 1; }
  if (r->kind == SPR_RESET && d > 0) { int i; for (i = 0; i < lk_rs_np; i++) lk_rs_param_set(i, lk_rs_p[i].init); return 1; }
  return 0; }
static int lk_shb_reset_sel(void) { lk_shb_row_t *r = &lk_shb_rows[lk_shb_sel]; if (r->kind == SPR_PARAM) { lk_rs_param_set(r->arg, lk_rs_p[r->arg].init); return 1; } if (r->kind == SPR_RESET) return lk_shb_change(1); return 0; }
/* the pick LIST (user 2026-12-10 'ja auswahlliste'): A on Ordner / Preset opens all folders / all presets of the folder; up / down, A takes, B back */
static int lk_shb_pick, lk_shb_psel, lk_shb_pscroll, lk_shb_pn; static char lk_shb_pitem[4001][160]; static int lk_shb_pidx[4001];
static const char *lk_shb_tr(const char *en);
static void lk_shb_pick_open(int kind) {   /* 1 = folders, 2 = Off + the presets of the shown folder */
  int i; char a[600], b[600] = "\x01"; lk_shb_pn = 0; lk_shb_psel = 0;
  if (kind == 1) { for (i = 0; i < lk_rs_n && lk_shb_pn < 4000; i++) { lk_shb_folder_of(lk_rs_list[i], a, sizeof a); if (strcmp(a, b)) { snprintf(b, sizeof b, "%s", a); snprintf(lk_shb_pitem[lk_shb_pn], sizeof lk_shb_pitem[0], "%s", a); if (!strcmp(a, lk_shb_folder)) lk_shb_psel = lk_shb_pn; lk_shb_pn++; } } }
  else { lk_shb_pidx[0] = -1; snprintf(lk_shb_pitem[0], sizeof lk_shb_pitem[0], "%s", lk_shb_tr("Off")); lk_shb_pn = 1;
    for (i = 0; i < lk_rs_n && lk_shb_pn < 4000; i++) { const char *t; size_t L; lk_shb_folder_of(lk_rs_list[i], a, sizeof a); if (strcmp(a, lk_shb_folder)) continue;
      t = strrchr(lk_rs_list[i], '/'); t = t ? t + 1 : lk_rs_list[i]; L = strlen(t); L = L > 7 ? L - 7 : L; if (L > sizeof lk_shb_pitem[0] - 1) L = sizeof lk_shb_pitem[0] - 1;
      memcpy(lk_shb_pitem[lk_shb_pn], t, L); lk_shb_pitem[lk_shb_pn][L] = 0; lk_shb_pidx[lk_shb_pn] = i; if (!strcmp(lk_rs_list[i], lk_rs_cur)) lk_shb_psel = lk_shb_pn; lk_shb_pn++; } }
  lk_shb_pick = lk_shb_pn ? kind : 0; lk_shb_pscroll = lk_shb_psel - 3; if (lk_shb_pscroll < 0) lk_shb_pscroll = 0; }
static void lk_shb_pick_take(void) {   /* a folder opens its presets at once; a preset is used at once */
  if (lk_shb_pick == 1) { snprintf(lk_shb_folder, sizeof lk_shb_folder, "%s", lk_shb_pitem[lk_shb_psel]); lk_shb_pick_open(2); return; }
  { const int idx = lk_shb_pidx[lk_shb_psel]; snprintf(lk_rs_cur, sizeof lk_rs_cur, "%s", idx < 0 ? "" : lk_rs_list[idx]); lk_rs_save(); lk_rs_hold = SDL_GetTicks(); lk_shb_pick = 0; } }
static int lk_shb_confirm(void) {   /* A on a row: Ordner / Preset = the list, else the next value */
  const int k = lk_shb_nrows ? lk_shb_rows[lk_shb_sel].kind : -1;
  if (k == SPR_FOLDER) { lk_shb_pick_open(1); return 1; }
  if (k == SPR_PRESET) { lk_shb_pick_open(2); return 1; }
  return lk_shb_change(1); }
/* ---------- drawing (logical pixels, the workshop's helpers on our buffer) ---------- */
static const char *lk_shb_tr(const char *en) { return lk_ws_tr(en); }
static void lk_shb_render(int ow, int oh) {
  uint32_t *sb = lk_ws_buf; int sbw = lk_ws_bw, sbh = lk_ws_bh, ssc = lk_ws_sc, sLW = lk_ws_LW, sLH = lk_ws_LH, scy = lk_ws_cy, snh = lk_ws_nhit;
  int sc = oh / 300 < ow / 400 ? oh / 300 : ow / 400, LW, LH, y, i, top, rows, lh = 15, infoh = 50;
  if (sc < 1) sc = 1;
  LW = 232; if (LW * sc > ow * 45 / 100) LW = ow * 45 / 100 / sc; LH = oh / sc;
  if (lk_shb_bw != LW * sc || lk_shb_bh != oh) { free(lk_shb_buf); lk_shb_buf = (uint32_t *)malloc((size_t)LW * sc * oh * 4); lk_shb_bw = lk_shb_buf ? LW * sc : 0; lk_shb_bh = lk_shb_buf ? oh : 0; }
  if (!lk_shb_buf) return;
  lk_shb_LW = LW; lk_shb_LH = LH; lk_shb_sc = sc; lk_shb_px0 = ow - lk_shb_bw;
  lk_ws_loadf(&lk_ws_f[0], "ws_galmuri11.dat"); lk_ws_load_data();
  lk_ws_buf = lk_shb_buf; lk_ws_bw = lk_shb_bw; lk_ws_bh = lk_shb_bh; lk_ws_sc = sc; lk_ws_LW = LW; lk_ws_LH = LH; lk_ws_cy = 1 << 30; lk_ws_nhit = 0;
  for (i = 0; i < lk_shb_bw * lk_shb_bh; i++) lk_shb_buf[i] = WS_DARK;
  ws_box(2, 2, LW - 3, LH - 3, WS_PUR);
  ws_text(10, 8, lk_shb_tr("Shader"), WS_GOLD, LW - 20); ws_rect(8, 21, LW - 16, 1, WS_GOLD);
  lk_shb_build_rows(); lk_shb_fix_sel(1);
  top = 30; rows = (LH - top - infoh - 40) / lh;   /* 40: two footer rows (2026-12-10) */ if (rows < 3) rows = 3;
  if (lk_shb_sel < lk_shb_scroll) lk_shb_scroll = lk_shb_sel; if (lk_shb_sel >= lk_shb_scroll + rows) lk_shb_scroll = lk_shb_sel - rows + 1;
  if (lk_shb_scroll > lk_shb_nrows - rows) lk_shb_scroll = lk_shb_nrows - rows; if (lk_shb_scroll < 0) lk_shb_scroll = 0;
  if (lk_shb_sel > 0 && lk_shb_sel < 4 && lk_shb_scroll == 1) lk_shb_scroll = 0;
  for (i = 0, y = top; i < rows && lk_shb_scroll + i < lk_shb_nrows; i++, y += lh) {
    const int r = lk_shb_scroll + i; const lk_shb_row_t *R = &lk_shb_rows[r]; char v[64]; const char *nm = ""; uint32_t c = WS_WHITE; int vw;
    v[0] = 0;
    if (r == lk_shb_sel) ws_sel(6, y - 3, LW - 8, y + lh - 4);
    switch (R->kind) {
    case SPR_HEAD: ws_text(10, y + 1, lk_shb_tr(R->arg == 0 ? "Our filters" : R->arg == 1 ? "RetroArch shader" : "Parameters"), WS_GOLD, LW - 20); ws_rect(10, y + lh - 1, LW - 20, 1, WS_EDGE); continue;
    case SPR_NOTE: ws_text(12, y + 1, lk_shb_tr(R->arg == 0 ? "librashader not found" : R->arg == 1 ? "No presets in Mods/shaders" : R->arg == 2 ? "This preset does not load" : "Loading..."), WS_DIMG, LW - 22); continue;
    case SPR_OPT: nm = lk_shb_tr(lk_shb_optname(R->arg)); snprintf(v, sizeof v, "%s", lk_shb_tr(lk_shb_optval(R->arg, platform_option_get(R->arg))));   /* English keys, translated in UTF-8 (2026-12-10) */
      if (R->arg != 5 && lk_rs_active()) c = WS_DIMG; break;   /* Filter / xBR have no effect while a RetroArch preset runs */
    case SPR_ONOFF: nm = lk_shb_tr("RetroArch shader"); snprintf(v, sizeof v, "%s", lk_shb_tr(lk_rs_cur[0] ? "On" : "Off")); break;
    case SPR_FOLDER: nm = lk_shb_tr("Folder"); lk_shb_folder_init(); snprintf(v, sizeof v, "%s", lk_shb_folder[0] ? lk_shb_folder : lk_shb_tr("(top folder)")); break;
    case SPR_PRESET: nm = lk_shb_tr("Preset"); if (!lk_rs_cur[0]) snprintf(v, sizeof v, "%s", lk_shb_tr("Off")); else { const char *s = strrchr(lk_rs_cur, '/'); s = s ? s + 1 : lk_rs_cur; snprintf(v, sizeof v, "%.*s", (int)(strlen(s) > 7 ? strlen(s) - 7 : strlen(s)), s); } break;
    case SPR_PARAM: { const lk_rs_param_t *p = &lk_rs_p[R->arg]; nm = p->desc[0] ? p->desc : p->name;
      if (p->max <= p->min) { ws_text(12, y + 1, nm, WS_GREY, LW - 24); continue; }
      lk_shb_fmt(p, p->val, v, sizeof v); if (p->val != p->init) c = WS_GREEN; break; }
    case SPR_RESET: nm = lk_shb_tr("Reset all parameters"); break; }
    if (R->kind == SPR_FOLDER || R->kind == SPR_PRESET) {   /* long names: the value gets its own line width (name left, value right, value wins) */
      const int full = ws_tw(v); vw = full > LW - 70 ? LW - 70 : full;
      ws_text(12, y + 1, nm, WS_GREY, LW - 24 - vw - 8); ws_text(LW - 12 - vw, y + 1, v, c, full > vw ? vw : 0); }
    else { const int full = v[0] ? ws_tw(v) : 0; vw = full > 90 ? 90 : full;
      ws_text(12, y + 1, nm, c == WS_GREEN ? WS_WHITE : c, LW - 24 - (vw ? vw + 8 : 0)); if (v[0]) ws_text(LW - 12 - vw, y + 1, v, c, full > vw ? vw : 0); } }
  { int k; for (k = 0; k < 4; k++) {   /* more rows above / below: small golden triangles */
      if (lk_shb_scroll > 0) ws_rect(LW - 14 - k, top - 9 + k, 1 + 2 * k, 1, WS_GOLD);
      if (lk_shb_scroll + rows < lk_shb_nrows) ws_rect(LW - 14 - k, top + rows * lh + 1 - k, 1 + 2 * k, 1, WS_GOLD); } }
  if (lk_shb_pick) {   /* the list over the rows */
    int k, prow = rows; if (lk_shb_psel < lk_shb_pscroll) lk_shb_pscroll = lk_shb_psel; if (lk_shb_psel >= lk_shb_pscroll + prow) lk_shb_pscroll = lk_shb_psel - prow + 1;
    if (lk_shb_pscroll > lk_shb_pn - prow) lk_shb_pscroll = lk_shb_pn - prow; if (lk_shb_pscroll < 0) lk_shb_pscroll = 0;
    ws_box(4, top - 6, LW - 5, top + prow * lh, WS_DARK);
    for (k = 0, y = top; k < prow && lk_shb_pscroll + k < lk_shb_pn; k++, y += lh) { const int it = lk_shb_pscroll + k; const char *t = lk_shb_pitem[it];
      if (lk_shb_pick == 1 && !*t) t = lk_shb_tr("(top folder)");
      if (it == lk_shb_psel) ws_sel(8, y - 3, LW - 10, y + lh - 4);
      ws_text(14, y + 1, t, (lk_shb_pick == 1 ? !strcmp(lk_shb_pitem[it], lk_shb_folder) : (lk_shb_pidx[it] < 0 ? !lk_rs_cur[0] : !strcmp(lk_rs_list[lk_shb_pidx[it]], lk_rs_cur))) ? WS_GOLD : WS_WHITE, LW - 30); }
    for (k = 0; k < 4; k++) { if (lk_shb_pscroll > 0) ws_rect(LW - 14 - k, top - 3 + k, 1 + 2 * k, 1, WS_GOLD); if (lk_shb_pscroll + prow < lk_shb_pn) ws_rect(LW - 14 - k, top + prow * lh - 4 - k, 1 + 2 * k, 1, WS_GOLD); } }
  { /* the info box: the selected row in full (long names / descriptions), its range */
    const int iy = LH - infoh - 40; char b[700]; const lk_shb_row_t *R = lk_shb_nrows ? &lk_shb_rows[lk_shb_sel] : NULL; b[0] = 0;
    ws_box(6, iy, LW - 7, iy + infoh - 2, WS_DARK);
    if (lk_shb_pick == 1) snprintf(b, sizeof b, "Mods/shaders/%s", lk_shb_pitem[lk_shb_psel]);
    else if (lk_shb_pick == 2) snprintf(b, sizeof b, "%s", lk_shb_pidx[lk_shb_psel] < 0 ? lk_shb_tr("Our filters only") : lk_rs_list[lk_shb_pidx[lk_shb_psel]]);
    else if (R && R->kind == SPR_OPT) snprintf(b, sizeof b, "%s%s", lk_shb_tr(lk_shb_opthelp(R->arg)), R->arg != 5 && lk_rs_active() ? lk_shb_tr(" (off while a RetroArch shader runs)") : "");
    else if (R && R->kind == SPR_ONOFF) snprintf(b, sizeof b, "%s", lk_shb_tr(lk_rs_last[0] || lk_rs_cur[0] ? "Switches the RetroArch shader off and on again (the preset stays chosen)" : "Choose a preset first (row Preset)"));
    else if (R && R->kind == SPR_FOLDER) snprintf(b, sizeof b, "Mods/shaders/%s\n%s", lk_shb_folder, lk_ws_trk("[A]: list of the folders"));
    else if (R && R->kind == SPR_PRESET) snprintf(b, sizeof b, "%s\n%s", lk_rs_cur[0] ? lk_rs_cur : lk_shb_tr("Our filters only"), lk_ws_trk("[A]: list of the presets"));
    else if (R && R->kind == SPR_PARAM) { const lk_rs_param_t *p = &lk_rs_p[R->arg]; char a1[24], a2[24], a3[24]; lk_shb_fmt(p, p->min, a1, sizeof a1); lk_shb_fmt(p, p->max, a2, sizeof a2); lk_shb_fmt(p, p->init, a3, sizeof a3);
      snprintf(b, sizeof b, "%s\n%s .. %s, %s %s", p->desc[0] ? p->desc : p->name, a1, a2, lk_shb_tr("default"), a3); }
    else if (R && R->kind == SPR_RESET) snprintf(b, sizeof b, "%s", lk_shb_tr("All parameters of this preset back to its own values"));
    ws_wrap(12, iy + 7, LW - 24, 3, b, WS_GREY); }
  { /* footer: the real caps of the roles */
    const int kb = lk_input_kb(), fy = LH - 18; int x = 10;
    if (lk_shb_pick) { x = ws_key(x, fy, kb ? "Enter" : lk_ws_cap("A")) + 3; x = ws_text(x, fy, lk_shb_tr("Choose"), WS_WHITE, 0) + 9;
      x = ws_key(x, fy, kb ? "Esc" : lk_ws_cap("B")) + 3; ws_text(x, fy, lk_shb_tr("Back"), WS_WHITE, LW - x - 6); }
    else {
    x = ws_key(x, fy - 14, "<>") + 3; x = ws_text(x, fy - 14, lk_shb_tr("Change"), WS_WHITE, 0) + 6;   /* (2026-12-10) two rows: the reset cap can be 'L3' now and 'Close' was cut in the narrow bar */
    x = ws_key(x, fy - 14, kb ? "Del" : lk_ws_cap("X")) + 3; ws_text(x, fy - 14, lk_shb_tr("Default"), WS_WHITE, LW - x - 6);
    x = 10; x = ws_key(x, fy, kb ? "Esc" : lk_ws_cap("B")) + 3; ws_text(x, fy, lk_shb_tr("Close"), WS_WHITE, LW - x - 6); } }
  lk_ws_buf = sb; lk_ws_bw = sbw; lk_ws_bh = sbh; lk_ws_sc = ssc; lk_ws_LW = sLW; lk_ws_LH = sLH; lk_ws_cy = scy; lk_ws_nhit = snh;
}
static int lk_shb_dirty;
/* the picture under the bar: a COPY of the last finished frame (user rec_20261210_0400: the bar showed only a thin strip of the game: lk_rm_lastfb is the
   buffer the next frame is already being drawn into when the bar opens; the GPU path hid that, the CPU / HD drawing showed the half-drawn buffer) */
static uint8_t *lk_shb_fb; static size_t lk_shb_fbcap; static int lk_shb_fbok;
static void lk_shb_snap(const uint8_t *fb) {   /* platform_present_frame, every finished frame while the bar is wanted */
  extern int lk_wide_e; const size_t n = (size_t)(LK_SRC_W + 2 * lk_wide_e) * LK_SRC_H * 4;
  if (!fb || lk_shb_open || !(lk_shb_want || lk_shb_req)) return;
  if (lk_shb_fbcap < n) { free(lk_shb_fb); lk_shb_fb = (uint8_t *)malloc(n); lk_shb_fbcap = lk_shb_fb ? n : 0; }
  if (lk_shb_fb) { memcpy(lk_shb_fb, fb, n); lk_shb_fbok = 1; } }
int lk_shb_isopen(void) { return lk_shb_open; }
int lk_shb_wanted(void) { return lk_shb_want || lk_shb_req; }
static const uint8_t *lk_shb_pic(void) { return lk_shb_fbok ? lk_shb_fb : lk_rm_lastfb; }
static int lk_shb_grabreq; static uint32_t *lk_shb_grab; static int lk_shb_gw, lk_shb_gh;   /* test aid LANDSTALKER_SHBAUTO: the window read back before it is shown */
static void lk_shb_draw(int ow, int oh) {   /* lk_disp_present, after the picture and the other overlays */
  if (!lk_shb_open || !s_renderer) return;
  if (lk_shb_dirty || lk_shb_bh != oh || lk_shb_px0 != ow - lk_shb_bw) { lk_shb_render(ow, oh); lk_shb_dirty = 0;
    if (!lk_shb_tex || lk_shb_tw != lk_shb_bw || lk_shb_th != lk_shb_bh) { if (lk_shb_tex) SDL_DestroyTexture(lk_shb_tex); lk_shb_tex = SDL_CreateTexture(s_renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, lk_shb_bw, lk_shb_bh); lk_shb_tw = lk_shb_bw; lk_shb_th = lk_shb_bh; }
    if (lk_shb_tex && lk_shb_buf) SDL_UpdateTexture(lk_shb_tex, NULL, lk_shb_buf, lk_shb_bw * 4); }
  if (lk_shb_tex) { SDL_Rect d = { ow - lk_shb_bw, 0, lk_shb_bw, lk_shb_bh }; SDL_RenderCopy(s_renderer, lk_shb_tex, NULL, &d); }
  if (lk_shb_grabreq) { lk_shb_grabreq = 0; free(lk_shb_grab); lk_shb_grab = (uint32_t *)malloc((size_t)ow * oh * 4); lk_shb_gw = ow; lk_shb_gh = oh;
    if (lk_shb_grab && SDL_RenderReadPixels(s_renderer, NULL, SDL_PIXELFORMAT_ARGB8888, lk_shb_grab, ow * 4)) { free(lk_shb_grab); lk_shb_grab = NULL; } } }
static int lk_shb_rowat(int wx, int wy, int ww, int wh) {   /* a window point -> row index, -1 none */
  int bx, by, top = 30, lh = 15, rows;
  if (ww <= 0 || wh <= 0 || !lk_shb_bw) return -1;
  bx = wx * (lk_shb_px0 + lk_shb_bw) / ww - lk_shb_px0; by = wy * lk_shb_bh / wh; if (bx < 0) return -2;
  bx /= lk_shb_sc; by /= lk_shb_sc; rows = (lk_shb_LH - top - 50 - 40) / lh;
  if (by < top - 3 || by >= top - 3 + rows * lh) return -1;
  { int r = lk_shb_scroll + (by - top + 3) / lh; return lk_shb_pick || r < lk_shb_nrows ? r : -1; } }   /* (the list may have more rows than the bar) */
static int lk_shb_modal(void) {   /* 0 = the window was closed (quit) */
  extern uint32_t lk_map_pad(void); SDL_Event ev; uint32_t prev, vprev; int closing = 0, held = 0, hdir = 0, ok = 1; Uint32 tclose = 0, trep = 0, tpres = 0;
  if (!lk_rm_lastfb) return 1;
  lk_shb_open = 1; lk_shb_dirty = 1; lk_shb_folder_set = 0; lk_shb_pick = 0; lk_rs_scan_t = 0; lk_rs_scanned = 0; lk_rs_scan(); lk_rs_load(); lk_shb_folder_init(); lk_shb_sel = 1;
  printf("shaderpanel: open (%d presets in %s)\n", lk_rs_n, lk_rs_dir);
  lk_disp_present(lk_shb_pic());
  prev = lk_map_pad(); vprev = lk_ws_pad3(NULL);
  for (;;) {
    int redraw = 0, kdown = -1;
    while (SDL_PollEvent(&ev)) {
      if (ev.type == SDL_QUIT) { ok = 0; goto done; }
      if (ev.type == SDL_WINDOWEVENT) redraw = 1;
      if (ev.type == SDL_KEYDOWN && !ev.key.repeat) kdown = ev.key.keysym.scancode;
      if (ev.type == SDL_MOUSEWHEEL && !closing && lk_shb_pick) { lk_shb_psel -= ev.wheel.y * 3; if (lk_shb_psel < 0) lk_shb_psel = 0; if (lk_shb_psel >= lk_shb_pn) lk_shb_psel = lk_shb_pn - 1; redraw = 1; continue; }
      if (ev.type == SDL_MOUSEWHEEL && !closing) { lk_shb_scroll -= ev.wheel.y * 3; if (lk_shb_scroll < 0) lk_shb_scroll = 0; if (lk_shb_sel < lk_shb_scroll) lk_shb_sel = lk_shb_scroll; redraw = 1; }
      if (ev.type == SDL_MOUSEBUTTONDOWN && !closing) { int ww, wh, r; SDL_GetWindowSize(SDL_GetWindowFromID(ev.button.windowID), &ww, &wh); r = lk_shb_rowat(ev.button.x, ev.button.y, ww, wh);
        if (r == -2 && ev.button.button == SDL_BUTTON_LEFT) { closing = 1; tclose = SDL_GetTicks(); }   /* a click on the picture closes the bar */
        else if (lk_shb_pick) { const int it = r >= 0 ? lk_shb_pscroll + (r - lk_shb_scroll) : -1; if (it >= 0 && it < lk_shb_pn && ev.button.button == SDL_BUTTON_LEFT) { lk_shb_psel = it; lk_shb_pick_take(); } else lk_shb_pick = 0; redraw = 1; }   /* the list: a click takes, elsewhere closes it */
        else if (r >= 0 && lk_shb_selectable(r)) { if (r == lk_shb_sel || ev.button.button != SDL_BUTTON_LEFT) { if (ev.button.button == SDL_BUTTON_LEFT) lk_shb_confirm(); else lk_shb_change(-1); } lk_shb_sel = r; redraw = 1; } }
    }
    { const uint32_t cur = lk_map_pad(), ed = cur & ~prev, vn = lk_ws_pad3(NULL), ve = vn & ~vprev; const Uint8 *ks = SDL_GetKeyboardState(NULL); int ud, lr; prev = cur; vprev = vn;
      if (!closing) {
        if (lk_shb_pick && ((ve & 2u) || kdown == SDL_SCANCODE_ESCAPE || kdown == SDL_SCANCODE_BACKSPACE)) { lk_shb_pick = 0; redraw = 1; }   /* B in the list: back to the bar */
        else if ((ve & 2u) || kdown == SDL_SCANCODE_ESCAPE || kdown == SDL_SCANCODE_BACKSPACE || (ed & (1u << SDL_CONTROLLER_BUTTON_START))) { closing = 1; tclose = SDL_GetTicks(); }
        else if (lk_shb_pick) {
          if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN || kdown == SDL_SCANCODE_SPACE) { lk_shb_pick_take(); redraw = 1; }
          else { const int d = ((cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP]) ? -1 : ((cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN]) ? 1 : 0;
            if (!d) held = 0;
            else if (d != hdir || !held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 320 : 70)) { held = (d == hdir && held) ? 2 : 1; hdir = d; trep = SDL_GetTicks(); if (lk_shb_psel + d >= 0 && lk_shb_psel + d < lk_shb_pn) { lk_shb_psel += d; redraw = 1; } }
            if (ed & (1u << SDL_CONTROLLER_BUTTON_LEFTSHOULDER)) { lk_shb_psel = lk_shb_psel > 10 ? lk_shb_psel - 10 : 0; redraw = 1; }
            if (ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSHOULDER)) { lk_shb_psel = lk_shb_psel + 10 < lk_shb_pn ? lk_shb_psel + 10 : lk_shb_pn - 1; redraw = 1; } } }
        else {
          if ((ve & 4u) || kdown == SDL_SCANCODE_DELETE) redraw |= lk_shb_reset_sel();   /* the second action button = Y on the Deck (user 2026-12-10: 'Y fuer die Defaults') */
          if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN || kdown == SDL_SCANCODE_SPACE) redraw |= lk_shb_confirm();
          ud = ((cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP]) ? -1 : ((cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN]) ? 1 : 0;
          lr = ((cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1) || ks[SDL_SCANCODE_LEFT]) ? -1 : ((cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1) || ks[SDL_SCANCODE_RIGHT]) ? 1 : 0;
          { const int d = ud ? ud * 10 : lr; if (!d) held = 0;
            else if (d != hdir || !held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 320 : 70)) { held = (d == hdir && held) ? 2 : 1; hdir = d; trep = SDL_GetTicks();
              if (ud) { int s = lk_shb_sel; do s += ud; while (s >= 0 && s < lk_shb_nrows && !lk_shb_selectable(s)); if (s >= 0 && s < lk_shb_nrows) { lk_shb_sel = s; redraw = 1; } }
              else redraw |= lk_shb_change(lr); } }
          if (ed & (1u << SDL_CONTROLLER_BUTTON_LEFTSHOULDER)) { lk_shb_sel -= 10; lk_shb_fix_sel(-1); redraw = 1; }
          if (ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSHOULDER)) { lk_shb_sel += 10; lk_shb_fix_sel(1); redraw = 1; } } }
      else { int anyk = 0, i; for (i = 4; i < SDL_NUM_SCANCODES && !anyk; i++) anyk = ks[i]; if ((!cur && !anyk) || SDL_GetTicks() - tclose > 1500) break; } }   /* the game must not see the closing press */
    { static const char *ka; static int kinit; static Uint32 kt; if (!kinit) { kinit = 1; ka = getenv("LANDSTALKER_SHBKEYS"); }   /* test aid: letters done one per 150 ms in the open bar: U D L R = directions, A = confirm, Y = default, B = back */
      if (ka && *ka && !closing && SDL_GetTicks() - kt >= 150) { const char c = *ka++; kt = SDL_GetTicks(); printf("shaderpanel: test key %c\n", c);
        if (lk_shb_pick) { if (c == 'U' && lk_shb_psel > 0) lk_shb_psel--; else if (c == 'D' && lk_shb_psel + 1 < lk_shb_pn) lk_shb_psel++; else if (c == 'A') lk_shb_pick_take(); else if (c == 'B') lk_shb_pick = 0; }
        else if (c == 'U' || c == 'D') { int q = lk_shb_sel, dd = c == 'U' ? -1 : 1; do q += dd; while (q >= 0 && q < lk_shb_nrows && !lk_shb_selectable(q)); if (q >= 0 && q < lk_shb_nrows) lk_shb_sel = q; }
        else if (c == 'L' || c == 'R') lk_shb_change(c == 'L' ? -1 : 1); else if (c == 'A') lk_shb_confirm(); else if (c == 'Y') lk_shb_reset_sel(); else if (c == 'B') { closing = 1; tclose = SDL_GetTicks(); }
        lk_shb_dirty = 1; lk_disp_present(lk_shb_pic()); tpres = SDL_GetTicks(); } }
    lk_mapmus_pump();
    { static long au = -2; if (au == -2) { const char *e = getenv("LANDSTALKER_SHBAUTO"); au = e && *e ? atol(e) : -1; }   /* test aid: after N ms the open shader bar writes spauto.png (presented window, LANDSTALKER_SHOT_DIR) and closes */
      if (au >= 0 && !closing && SDL_GetTicks() - tpres > 0 && lk_shb_open) { static Uint32 t0; if (!t0) t0 = SDL_GetTicks();
        if (SDL_GetTicks() - t0 >= (Uint32)au) { int w, h; uint32_t *px;
          lk_shb_dirty = 1; lk_shb_grabreq = 1; lk_disp_present(lk_shb_pic()); px = lk_shb_grab; lk_shb_grab = NULL; w = lk_shb_gw; h = lk_shb_gh;
          if (px) { char path[700]; const char *dir = getenv("LANDSTALKER_SHOT_DIR"); size_t i; for (i = 0; i < (size_t)w * h; i++) px[i] |= 0xFF000000u;
            snprintf(path, sizeof path, "%s/spauto.png", dir && *dir ? dir : "shots"); printf("shaderpanel: auto shot %s %s\n", lk_shot_png(path, px, w, h, 1) ? "wrote" : "FAILED", path); }
          free(px); fflush(stdout); t0 = 0; break; } } }   /* (2026-12-13: au stays set: every later open of the bar closes too; was -1 = only the first, a replay that opened the bar twice waited forever) */
    if (redraw || SDL_GetTicks() - tpres >= 50) { if (redraw) lk_shb_dirty = 1; { const int n0 = lk_shb_nrows, np0 = lk_rs_np; lk_disp_present(lk_shb_pic()); tpres = SDL_GetTicks(); lk_shb_build_rows(); if (lk_shb_nrows != n0 || lk_rs_np != np0) { lk_shb_dirty = 1; lk_disp_present(lk_shb_pic()); } } }   /* (a preset that finished loading brings its parameter rows) */
    else SDL_Delay(8);
  }
done:
  lk_rs_params_save(); lk_shb_open = 0; lk_shb_fbok = 0; lk_shb_ptexok = 0; s_frame_start = SDL_GetPerformanceCounter();
  printf("shaderpanel: closed (preset %s)\n", lk_rs_cur[0] ? lk_rs_cur : "off"); fflush(stdout);
  return ok; }

#!/usr/bin/env python3
"""OWN FIGURES IN THE GAME (LK_OWNFIG v1, 2026-12-12, docs/ROOM_EDITOR_PLAN.md 'FIGURES', HANDOFF NEXT -410; user 2026-12-12: own figure table,
own colours without a palette limit (choice (b)), stage 1 = stand + turn + one text).
The room editor puts figures into a room file ("figures": [{fig, at, face, name, move, talk: [{if, pages}]}]); the composer (tools/ownroom_compose.c
lkr_compose) reads them and blocks their cells (0x4000).  This patch shows and runs them in the game:
 * FIGURE LAYER: per own room a picture-sized layer (same U / V image space as the room picture of patch_ownroom.py) with the figures' pixels
   (9-bit colours of the catalogue section FIGS, tools/roomkit_cat.py figures(): own palette per figure, 0x200 = opaque black), painted back to
   front (x + y), per pixel the figure's depth K = 8 (x + y + 1) and the picture row of its feet.  Same geometry as the editor's View
   (tools/modws/roomed.c 'own figures over the picture').
 * DRAWING (vdp_render.c, own renderer CPU loop; own rooms never take the GPU line path, patch_ownroom.py late): a figure pixel shows unless the
   scenery's 3D point is in front (z16 > K - row + 4, the rule of the game's figures in own rooms) or a game sprite pixel of a figure further in
   front (lk_or_spk > K) or an effect piece without depth (32767) is there; the text box / HUD (src 4) always wins.  Fades: the room line's
   fade level (DarkenColour, lk_o_darken), as the own room picture.  Light: drawn as a sprite pixel (no shading of the scenery kind); figure
   shadows not yet.
 * TALKING: CheckTalk $006E20 (ProcessActionButton -> the entity in front of Nigel) runs first; when it found nobody, an own figure on the cell in
   front of Nigel (8 and 14 units ahead in his facing, height within 2.5 units) turns to him, its first talk tab's pages are shown with the game's
   own text box: per page DisplayTextFromScriptWord $028DAC with a carrier string id; the next InitCompString $022FCC serves the page from the
   text layer (patch_lang.py lk_lg_cur: words = glyph codes, ~handler controls; ContinuePrompt between pages, WaitInput at the end), then
   ClearTextbox $028FB8 (script word bit 14), the figure turns back (as CheckTalk does with RotationAndSize), the action button is used up
   (loc_6F5A: g_Controller1State &= $60, g_SwordButtonMask $FF113D = $60, carry set).
Inert outside own rooms (Off = bit exact): the hooks pass through when the room has no own figures.
LANDSTALKER_OWNFIG_LOG=1 = test aid (talk probes, layer builds).
Needs patch_lang.py, patch_ownroom.py (func_table.c + vdp_render.c parts) first.  Idempotent.  usage: patch_ownfig.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_OWNFIG v1"

p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER not in s:
    assert "typedef struct { uint16_t id; uint16_t n; const uint8_t *w; } LkLgStr;" in s, "func_table.c: run patch_lang.py first"
    j = "static void lk_or_json(const char *fnm, int auto_room) {"
    assert s.count(j) == 1, "func_table.c: run patch_ownroom.py first (lk_or_json not found)"
    s = s.replace(j, "static void lk_of_take(const lk_or_t *r, lkr_room *R);   /* " + VER + " (tools/patch_ownfig.py) */\n" + j, 1)
    t = "r->ltd = lkr_lightblob(R, &bl); r->nltd = (long)bl; lkr_room_free(R);"
    assert s.count(t) == 1, "func_table.c: lk_or_json end changed"
    s = s.replace(t, "r->ltd = lkr_lightblob(R, &bl); r->nltd = (long)bl; lk_of_take(r, R); lkr_room_free(R);", 1)
    w = "        lk_or_install();   /* LK_OWNROOM v10 */\n"
    assert s.count(w) == 1, "func_table.c: lk_or_install line not found"
    s = s.replace(w, w + "        { extern void lk_of_install(void); lk_of_install(); }   /* " + VER + " */\n", 1)
    s += r'''
/* ---- LK_OWNFIG v1: own figures of own rooms in the game (tools/patch_ownfig.py, docs/ROOM_EDITOR_PLAN.md 'FIGURES') ---- */
#define LK_OF_MAXF 128
typedef struct { int fi, x, y, h, face, npage; char *page[LKR_PAGES]; } lk_of_fig;
typedef struct { int room, W, H, U0, V0, n; lk_of_fig f[LK_OF_MAXF]; uint16_t *col; int16_t *k, *gv; } lk_of_t;   /* col: 9-bit colour (0x200 black, 0xFFFF none); k: depth 8 (x + y + 1); gv: picture row (V) of the figure's feet */
static lk_of_t *lk_of_rooms[LK_OR_MAX];
static void *lk_of_grave[8]; static int lk_of_gi;   /* replaced layers / rooms are freed some replacements later (the old one may still be drawn) */
static int lk_of_log = -1;
static void lk_of_bury(void *q) { free(lk_of_grave[lk_of_gi]); lk_of_grave[lk_of_gi] = q; lk_of_gi = (lk_of_gi + 1) & 7; }
static void lk_of_paint(lk_of_t *o) {   /* the figure layer, back to front (x + y), as the editor's View */
  const size_t N = (size_t)o->W * (size_t)o->H; uint16_t *col; int16_t *k, *gv; int ord[LK_OF_MAXF], i, a, b, ox = o->U0 - 1184, oy = o->V0 - 192;
  if (!lk_or_cat || N == 0) return;
  col = (uint16_t *)malloc(N * sizeof *col); k = (int16_t *)malloc(N * sizeof *k); gv = (int16_t *)malloc(N * sizeof *gv);
  if (!col || !k || !gv) { free(col); free(k); free(gv); return; }
  for (i = 0; i < (int)N; i++) col[i] = 0xFFFF;
  for (i = 0; i < o->n; i++) ord[i] = i;
  for (a = 0; a < o->n; a++) for (b = a + 1; b < o->n; b++) if (o->f[ord[b]].x + o->f[ord[b]].y < o->f[ord[a]].x + o->f[ord[a]].y) { const int t2 = ord[a]; ord[a] = ord[b]; ord[b] = t2; }
  for (i = 0; i < o->n; i++) { const lk_of_fig *F = &o->f[ord[i]]; const struct lkc_fig *G; int r, u, v, fx, fy, K;
    if (F->fi < 0 || F->fi >= lk_or_cat->nfig) continue;
    G = &lk_or_cat->fig[F->fi]; r = F->face & 3; fx = 16 * (F->x - F->y); fy = 8 * (F->x + F->y) + 8 - 16 * F->h; K = 8 * (F->x + F->y + 1);
    if (!G->pose[r].px) continue;
    for (v = 0; v < G->pose[r].h; v++) for (u = 0; u < G->pose[r].w; u++) { const uint16_t c = G->pose[r].px[v * G->pose[r].w + u]; int pi, pj;
      if (c == 0xFFFF) continue;
      pi = fx + G->pose[r].x0 + u - ox; pj = fy + G->pose[r].y0 + v - oy;
      if (pi < 0 || pj < 0 || pi >= o->W || pj >= o->H) continue;
      col[pj * o->W + pi] = c; k[pj * o->W + pi] = (int16_t)K; gv[pj * o->W + pi] = (int16_t)(fy + 192); } }
  { uint16_t *oc = o->col; int16_t *okk = o->k, *og = o->gv; o->col = col; o->k = k; o->gv = gv; if (oc) { lk_of_bury(oc); lk_of_bury(okk); lk_of_bury(og); } }
  if (lk_of_log) printf("ownfig: room %d layer painted, %d figure(s)\n", o->room, o->n);
}
static void lk_of_take(const lk_or_t *r, lkr_room *R) {   /* lk_or_json: the composed room's figures (the pages are taken over) */
  lk_of_t *o; int i, k;
  if (lk_of_log < 0) lk_of_log = getenv("LANDSTALKER_OWNFIG_LOG") != NULL;   /* test aid: talk probes / layer builds */
  if (r->room < 816 || r->room >= LK_OR_MAX) return;
  if (lk_of_rooms[r->room]) { lk_of_t *d = lk_of_rooms[r->room]; for (i = 0; i < d->n; i++) for (k = 0; k < d->f[i].npage; k++) free(d->f[i].page[k]); lk_of_bury(d->col); lk_of_bury(d->k); lk_of_bury(d->gv); lk_of_rooms[r->room] = NULL; lk_of_bury(d); }
  if (!R->nfig) return;
  o = (lk_of_t *)calloc(1, sizeof *o); if (!o) return;
  o->room = r->room; o->W = r->W; o->H = r->H; o->U0 = r->U0; o->V0 = r->V0;
  for (i = 0; i < R->nfig && o->n < LK_OF_MAXF; i++) { lk_of_fig *F = &o->f[o->n++]; F->fi = R->fig[i].fig; F->x = R->fig[i].x; F->y = R->fig[i].y; F->h = R->fig[i].h; F->face = R->fig[i].face & 3;
    F->npage = R->fig[i].npage; for (k = 0; k < F->npage; k++) { F->page[k] = R->fig[i].page[k]; R->fig[i].page[k] = NULL; } R->fig[i].npage = 0; }
  lk_of_paint(o);
  lk_of_rooms[r->room] = o;
}
static lk_of_t *lk_of_get(int room) { return (lk_or_get(room) && lk_of_rooms[room] && lk_of_rooms[room]->n) ? lk_of_rooms[room] : NULL; }
int lk_of_px(int room, int U, int V, int *kk, int *gv) {   /* for the own renderer: figure pixel at image point (U, V), -1 = none, else 9-bit colour (0x200 = black); kk = depth, gv = picture row of the feet */
  const lk_of_t *o = lk_of_get(room); int i, j, c;
  if (!o || !o->col) return -1;
  i = U - o->U0; j = V - o->V0;
  if (i < 0 || j < 0 || i >= o->W || j >= o->H) return -1;
  c = o->col[j * o->W + i]; if (c == 0xFFFF) return -1;
  *kk = o->k[j * o->W + i]; *gv = o->gv[j * o->W + i]; return c;
}
/* talking */
static gen_func_t lk_of_o_ct, lk_of_o_ics;
static int lk_of_pend;   /* 1: the next InitCompString is our page */
static uint8_t lk_of_w[2 * 1024]; static LkLgStr lk_of_str;
static int lk_of_cp(const char **t) {   /* one UTF-8 code point */
  const unsigned char *q = (const unsigned char *)*t; int c = q[0], n = 0;
  if (c < 0x80) n = 0; else if ((c & 0xE0) == 0xC0) { c &= 0x1F; n = 1; } else if ((c & 0xF0) == 0xE0) { c &= 0x0F; n = 2; } else if ((c & 0xF8) == 0xF0) { c &= 0x07; n = 3; } else { (*t)++; return '?'; }
  (*t)++; while (n-- > 0) { if (((unsigned char)**t & 0xC0) != 0x80) return '?'; c = (c << 6) | ((unsigned char)**t & 0x3F); (*t)++; }
  return c;
}
static void lk_of_enc(const char *t, int last) {   /* a page -> the text layer's word stream (glyph code words, ~handler controls, $FFFF end) */
  int n = 0, c; const int maxw = (int)sizeof lk_of_w / 2 - 3;
#define LK_OF_PUT(v) do { if (n < maxw) { lk_of_w[2 * n] = (uint8_t)((v) >> 8); lk_of_w[2 * n + 1] = (uint8_t)(v); n++; } } while (0)
  while (t && *t) { c = lk_of_cp(&t);
    if (c == '\n') { LK_OF_PUT(0xFFFFu & ~0x0Eu); continue; }   /* SoftNewLine */
    if (c == ':' && lk_lg_on) { int q, any = 0; for (q = 0; q < 30; q += 2) any |= bus_read16(0x820000u + 30u * 0x9Au + (uint32_t)q); if (any) { LK_OF_PUT(0x9A); continue; } }   /* the language file's silent colon (tools/langbuild.py QUIET_LATIN): ProcessChar takes ':' for 'Name:' = speech blips + the next lines indented */
    if (c >= 0x20 && c < 0x7F) { int g; if (c == '"') c = '\''; g = lk_chr((char)c); if (g || c == ' ') LK_OF_PUT(g); else LK_OF_PUT(lk_chr('?')); continue; }
    { static const int um[7] = { 0xE4, 0xF6, 0xFC, 0xDF, 0xC4, 0xD6, 0xDC }; static const char *const fb[7] = { "ae", "oe", "ue", "ss", "Ae", "Oe", "Ue" }; int q;
      for (q = 0; q < 7; q++) if (c == um[q]) break;
      if (q < 7) { if (lk_lg_on) LK_OF_PUT(((const int[]){ 0x6C, 0x6D, 0x6E, 0x71, 0x72, 0x73, 0x74 })[q]); else { LK_OF_PUT(lk_chr(fb[q][0])); LK_OF_PUT(lk_chr(fb[q][1])); } }   /* the language file's extra glyphs (tools/langbuild.py EXTRA); English font: two letters */
      else LK_OF_PUT(lk_chr('?')); } }
  LK_OF_PUT(0xFFFFu & ~(last ? 0x04u : 0x0Fu));   /* WaitInput at the end, ContinuePrompt between pages */
  LK_OF_PUT(0xFFFFu);
#undef LK_OF_PUT
  lk_of_str.id = 0x004D; lk_of_str.n = (uint16_t)n; lk_of_str.w = lk_of_w;
}
static void lk_of_h_ics(void) {   /* InitCompString $022FCC: our page instead of the carrier string */
  const int p = lk_of_pend; lk_of_pend = 0;
  lk_of_o_ics();
  if (p) { lk_lg_cur = &lk_of_str; lk_lg_pos = 0; lk_lg_ext = 0; lk_lg_wstart = 1; lk_lg_lstart = 0; }
}
static void lk_of_h_ct(void) {   /* CheckTalk $006E20: the game's entities first, then an own figure in front of Nigel */
  static const int dx[4] = { 0, 1, 0, -1 }, dy[4] = { -1, 0, 1, 0 };   /* facing r (RotationAndSize >> 6): 0 NE (-Y), 1 SE (+X), 2 SW (+Y), 3 NW (-X) */
  lk_of_t *o; lk_of_fig *F = NULL; int r, xw, yw, z, d, i;
  lk_of_o_ct();
  if (g_m68k.flag_C || !(o = lk_of_get((int)bus_read16(0xFF1204u)))) return;
  if (bus_read8(0xFF542Du) & 0x30) return;   /* Player_Action $FF542C low byte: jumping / falling (CheckTalk's own test) */
  r = (bus_read8(0xFF5404u) >> 6) & 3; xw = bus_read16(0xFF5414u); yw = bus_read16(0xFF5416u); z = (int16_t)bus_read16(0xFF5412u);
  for (d = 8; d <= 14 && !F; d += 6) { const int cx = ((xw + dx[r] * d) >> 4) - 12, cy = ((yw + dy[r] * d) >> 4) - 12;
    for (i = 0; i < o->n; i++) if (o->f[i].x == cx && o->f[i].y == cy && abs(16 * o->f[i].h - z) <= 40) { F = &o->f[i]; break; }
    if (lk_of_log) printf("ownfig: talk probe frame %ld room %d facing %d pos %d,%d z %d -> cell %d,%d %s\n", platform_frame_number(), o->room, r, xw, yw, z, cx, cy, F ? "FIGURE" : "-"); }
  if (!F) return;
  { const int face0 = F->face; uint32_t sd[8], sa[7]; int k;
    for (k = 0; k < 8; k++) sd[k] = g_m68k.d[k]; for (k = 0; k < 7; k++) sa[k] = g_m68k.a[k];
    F->face = r ^ 2; lk_of_paint(o);   /* turns to Nigel */
    for (k = 0; k < F->npage; k++) { lk_of_enc(F->page[k], k == F->npage - 1); lk_of_pend = 1; g_m68k.d[0] = 0x004D; lk_call(0x028DACu); }   /* DisplayTextFromScriptWord (carrier id; InitCompString serves the page) */
    lk_of_pend = 0;
    if (F->npage) lk_call(0x028FB8u);   /* ClearTextbox (script word bit 14) */
    F->face = face0; lk_of_paint(o);   /* turns back, as CheckTalk restores RotationAndSize */
    for (k = 0; k < 8; k++) g_m68k.d[k] = sd[k]; for (k = 0; k < 7; k++) g_m68k.a[k] = sa[k]; }
  bus_write8(0xFF0F8Eu, (uint8_t)(bus_read8(0xFF0F8Eu) & 0x60)); bus_write8(0xFF113Du, 0x60);   /* loc_6F5A: the button is used up */
  g_m68k.flag_C = true;
}
void lk_of_install(void) {
  static int done; if (done) return; done = 1;
  if (lk_of_log < 0) lk_of_log = getenv("LANDSTALKER_OWNFIG_LOG") != NULL;
  lk_of_o_ct = func_table_lookup(0x006E20); lk_of_o_ics = func_table_lookup(0x022FCC);
  if (lk_of_o_ct && lk_of_o_ics) { func_table_register(0x006E20, lk_of_h_ct); func_table_register(0x022FCC, lk_of_h_ics); }
  else fprintf(stderr, "ownfig: CheckTalk / InitCompString not found\n");
}
'''
    open(p, "w").write(s)
    print("func_table.c patched:", VER)

p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER not in s:
    d = "static int16_t lk_or_spk[224][448];"
    assert s.count(d) == 1, "vdp_render.c: run patch_ownroom.py first"
    s = s.replace(d, "extern int lk_of_px(int room, int U, int V, int *kk, int *gv);   /* " + VER + " (tools/patch_ownfig.py) */\n" + d, 1)
    b = "      lk_o_shok[i] = (!black"
    assert s.count(b) == 1, "vdp_render.c: own renderer pixel loop changed"
    hook = ("      if (!black && !margin && src != 4 && lk_or_room_on(rm)) {   /* " + VER + ": own figures (their layer in the picture's image space); hidden by scenery in front (z16 rule) and by game figures further in front */\n"
            "        int U = ubase + x - lk_sm_sxn, V = vbase - lk_sm_syn, fk = 0, fg = 0, fc = lk_of_px(rm, U, V, &fk, &fg);\n"
            "        if (fc >= 0) { const int sok = sl >= 0 && sl < 224 && si >= 0 && si < 448, zs = lk_or_z(rm, U, V); int show = !(zs != -32768 && zs > fk - (V - 192) + 4);\n"
            "          if (show && src == 1 && (!sok || lk_or_spk[sl][si] == 32767 || lk_or_spk[sl][si] > fk)) show = 0;\n"
            "          if (show) { int c = fc & 0x1FF; if (c && lk_o_lvl0) { int md = lk_o_darken(((c >> 6) & 7) << 9 | ((c >> 3) & 7) << 5 | (c & 7) << 1, lk_o_lvl0); c = ((md >> 9) & 7) << 6 | ((md >> 5) & 7) << 3 | ((md >> 1) & 7); }   /* fades as the room picture */\n"
            "            col = pixel_lut[1][c]; pick = 0; if (sok) { src = 1; lk_o_sprd[sl][si] = (int16_t)(line + fg - V); } else src = 3; } } }\n")
    s = s.replace(b, hook + b, 1)
    open(p, "w").write(s)
    print("vdp_render.c patched:", VER)

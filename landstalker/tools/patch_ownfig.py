#!/usr/bin/env python3
"""OWN FIGURES IN THE GAME (LK_OWNFIG v1..v4, v4 2026-12-12 afternoon: figure cells raised by the figure height (Nigel jumps on them, user), the light reads the figure-free height map (flicker fix); 2026-12-12, docs/ROOM_EDITOR_PLAN.md 'FIGURES', HANDOFF NEXT -410; user 2026-12-12: own figure table,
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
   fade level (DarkenColour, lk_o_darken), as the own room picture.
 * WALKING AROUND (v3, stage 2, user 2026-12-12 'zuerst herumlaufende Figuren'): room file "move": "walk", "area": N (1..6 cells around its place; editor
   rows 'Movement' / 'Walk range').  One step per game loop pass (GameLoop step $001788, so nothing moves while a text box / menu runs): wait, try a
   random direction, walk one cell at 1 unit per frame (16 frames per cell) with the catalogue's walk frames (section FIGW = animation frames 1..3 of
   the standing animation, changed every 6 frames).  Only onto a free plain floor cell of the same height (height map word == height << 8: no step,
   exit, water, wall, cell type), inside its range, no other figure there, Nigel not within 16 units (cell half 8 + his box half 7.5: no overlap; the next cell stays free for figures), not next to an exit cell (bug test: Nigel must be able to walk in); the target cell is blocked ($4000 in
   g_HeightMap $FFD192) when it starts, the old one freed on arrival; after the game reloads the height map (Start menu / shop: lk_or_put) the
   blocks are set again.  Own random numbers per room (an LCG seeded by the room number): replays stay exact, the game's random state is untouched.
   Talking: the figure in front (its cell or the one it walks to) stops (the game loop does not run during the text) and turns to Nigel.
 * LIGHT + SHADOWS (v2, 'late' call after patch_gpulight.py): the own figures nearest to Nigel join the light's figure list lk_lt_f (as the
   statues of LK_STATFIG: world foot, screen anchor through Nigel's own, type -1) with tags 200 + figure index; every figure pixel carries
   its tag (lk_sf_t -> lk_gl_classify = lit as that figure, lk_gl_clstag = its silhouette), so they are lit like Nigel and cast shadows.
 * TALKING: CheckTalk $006E20 (ProcessActionButton -> the entity in front of Nigel) runs first; when it found nobody, an own figure on the cell in
   front of Nigel (8 and 14 units ahead in his facing, height within 2.5 units) turns to him, its first talk tab's pages are shown with the game's
   own text box: per page DisplayTextFromScriptWord $028DAC with a carrier string id; the next InitCompString $022FCC serves the page from the
   text layer (patch_lang.py lk_lg_cur: words = glyph codes, ~handler controls; ContinuePrompt between pages, WaitInput at the end), then
   ClearTextbox $028FB8 (script word bit 14), the figure turns back (as CheckTalk does with RotationAndSize), the action button is used up
   (loc_6F5A: g_Controller1State &= $60, g_SwordButtonMask $FF113D = $60, carry set).
Inert outside own rooms (Off = bit exact): the hooks pass through when the room has no own figures.
LANDSTALKER_OWNFIG_LOG=1 = test aid (talk probes, layer builds).
Needs patch_lang.py, patch_ownroom.py (func_table.c + vdp_render.c parts) first.  Idempotent.  usage: patch_ownfig.py path/to/genrecomp [late]"""
import os, sys
root = sys.argv[1]
VER = "LK_OWNFIG v14"   # v14 (2026-12-29, scenes): lk_of_ask, a question with the game's own Yes / No; v13 (2026-12-29, scenes): figures can hop (jz above their floor; cell, depth row and shadow stay on the floor); v12 (2026-12-29): a skipped scene shows no further page; v11 (2026-12-28, scenes, tools/patch_ownscene.py): figures follow a given way of cells (also up / down a floor step), can be hidden, come with a switch, start a scene when talked to; every room is as built again when it is entered; v10 (2026-12-19, user: Nigel standing on the fox further NW was still drawn behind it): a game figure whose feet are at or above an own figure's top (16 (h + fh) units) is in front of all its pixels (a box never hides what stands above its top); v9 (2026-12-19, user: Nigel standing on the placed fox was drawn behind it): a game figure pixel at or above the own figure pixel's height is in front (the scenery's height rule, foot height clamp of LK_OWNROOM v32); v8 (2026-12-18): lk_of_say, the text box for the trigger areas' / floor switches' action 'text' (tools/patch_ownfoe.py v30); v7 (2026-12-13): walking speed per figure (room file "speed", default roomkit/figures.json), figures without a walk animation never walk
LATE = len(sys.argv) > 2 and sys.argv[2] == "late"

p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if not LATE and VER not in s:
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
#ifndef LK_OF_RIDESPD
#define LK_OF_RIDESPD 1   /* v5: g_PlayerSpeed of the ride push (measured to match the figure's 1 unit per frame) */
#endif
typedef struct { int fi, x, y, h, face, npage; char *page[LKR_PAGES]; int hx, hy, wx, wy, tx, ty, move, area, wait, wf, fh, spd; int wz, h2, id, sw, swon, hid0, hx0, hy0, face0, spd0, hid, sct, scn, sci, scw; int jn, jf, jhigh, jz; int16_t sc[256][2]; } lk_of_fig;   /* v13: hops left, pass of this hop, high / small, height above the floor now */   /* v11: wz = height in units (16 a floor step), h2 = the step it walks to; hid = not there; hx0 .. face0 = as built; sct = the scene run that moved it, sc / scn / sci = its way (file cells), scw = passes waited for a free cell */   /* v4: fh = height in floor steps (1 small animals, 2 people): its cells are raised by it (Nigel can stand / jump on it as in the original) */   /* v3: x, y = current cell; hx, hy = its place; wx, wy = world position (units, 16 per cell, game cell = file cell + 12) of its centre; tx, ty = the cell it walks to (-1 none); wf = walk frame counter */
typedef struct { int room, W, H, U0, V0, n; lk_of_fig f[LK_OF_MAXF]; uint16_t *col; int16_t *k, *gv; uint8_t *id; uint32_t rnd; int nmove; uint16_t base[74 * 74]; uint8_t touched[74 * 74], inlight[LK_OF_MAXF]; } lk_of_t;   /* v4: base = the composed height map without figures; touched = cells a figure raised (the light reads base there) */   /* col: 9-bit colour (0x200 black, 0xFFFF none); k: depth 8 (x + y + 1); gv: picture row (V) of the figure's feet */
static lk_of_t *lk_of_rooms[LK_OR_MAX];
static void *lk_of_grave[8]; static int lk_of_gi;   /* replaced layers / rooms are freed some replacements later (the old one may still be drawn) */
static int lk_of_log = -1;
static void lk_of_bury(void *q) { free(lk_of_grave[lk_of_gi]); lk_of_grave[lk_of_gi] = q; lk_of_gi = (lk_of_gi + 1) & 7; }
static void lk_of_paint(lk_of_t *o) {   /* the figure layer, back to front (x + y), as the editor's View */
  const size_t N = (size_t)o->W * (size_t)o->H; uint16_t *col; int16_t *k, *gv; uint8_t *id; int ord[LK_OF_MAXF], i, a, b, ox = o->U0 - 1184, oy = o->V0 - 192;
  if (!lk_or_cat || N == 0) return;
  col = (uint16_t *)malloc(N * sizeof *col); k = (int16_t *)malloc(N * sizeof *k); gv = (int16_t *)malloc(N * sizeof *gv); id = (uint8_t *)malloc(N);
  if (!col || !k || !gv || !id) { free(col); free(k); free(gv); free(id); return; }
  for (i = 0; i < (int)N; i++) col[i] = 0xFFFF;
  for (i = 0; i < o->n; i++) ord[i] = i;
  for (a = 0; a < o->n; a++) for (b = a + 1; b < o->n; b++) if (o->f[ord[b]].wx + o->f[ord[b]].wy < o->f[ord[a]].wx + o->f[ord[a]].wy) { const int t2 = ord[a]; ord[a] = ord[b]; ord[b] = t2; }
  for (i = 0; i < o->n; i++) { const lk_of_fig *F = &o->f[ord[i]]; const struct lkc_fig *G; int r, u, v, fx, fy, K, x0, y0, pw, ph; const uint16_t *pp;
    if (F->hid || F->fi < 0 || F->fi >= lk_or_cat->nfig) continue;
    G = &lk_or_cat->fig[F->fi]; r = F->face & 3;
    fx = F->wx - F->wy; K = (F->wx + F->wy) / 2 - 192; fy = K - F->wz - F->jz;   /* = 16 (x - y), 8 (x + y + 1) - 16 h at a cell centre (the editor's View) */
    { const int wk = F->tx >= 0 ? (F->wf / 6) & 3 : 0;   /* v3: walk frames 1..3 of the catalogue's FIGW (frame 0 = standing) */
      if (wk && G->walk[r][wk - 1].px) { x0 = G->walk[r][wk - 1].x0; y0 = G->walk[r][wk - 1].y0; pw = G->walk[r][wk - 1].w; ph = G->walk[r][wk - 1].h; pp = G->walk[r][wk - 1].px; }
      else { x0 = G->pose[r].x0; y0 = G->pose[r].y0; pw = G->pose[r].w; ph = G->pose[r].h; pp = G->pose[r].px; } }
    if (!pp) continue;
    for (v = 0; v < ph; v++) for (u = 0; u < pw; u++) { const uint16_t c = pp[v * pw + u]; int pi, pj;
      if (c == 0xFFFF) continue;
      pi = fx + x0 + u - ox; pj = fy + y0 + v - oy;
      if (pi < 0 || pj < 0 || pi >= o->W || pj >= o->H) continue;
      col[pj * o->W + pi] = c; k[pj * o->W + pi] = (int16_t)K; gv[pj * o->W + pi] = (int16_t)(fy + F->jz + 192); id[pj * o->W + pi] = (uint8_t)ord[i]; } }
  { uint16_t *oc = o->col; int16_t *okk = o->k, *og = o->gv; uint8_t *oi = o->id; o->col = col; o->k = k; o->gv = gv; o->id = id; if (oc) { lk_of_bury(oc); lk_of_bury(okk); lk_of_bury(og); lk_of_bury(oi); } }
  if (lk_of_log && !o->nmove) printf("ownfig: room %d layer painted, %d figure(s)\n", o->room, o->n);
}
static int lk_of_away(const lk_of_fig *F) { return F->hid0 || (F->sw >= 0 && (((bus_read8(0xFF10A6u + (uint32_t)(F->sw >> 3)) >> (F->sw & 7)) & 1) != (F->swon != 0))); }   /* v11: not there when the room is entered */
static void lk_of_take(const lk_or_t *r, lkr_room *R) {   /* lk_or_json: the composed room's figures (the pages are taken over) */
  lk_of_t *o; int i, k;
  if (lk_of_log < 0) lk_of_log = getenv("LANDSTALKER_OWNFIG_LOG") != NULL;   /* test aid: talk probes / layer builds */
  if (r->room < 816 || r->room >= LK_OR_MAX) return;
  { extern void lk_of_curclear(void); lk_of_curclear(); }   /* v4: the light's figure-free map pointer goes with the old room */
  if (lk_of_rooms[r->room]) { lk_of_t *d = lk_of_rooms[r->room]; for (i = 0; i < d->n; i++) for (k = 0; k < d->f[i].npage; k++) free(d->f[i].page[k]); lk_of_bury(d->col); lk_of_bury(d->k); lk_of_bury(d->gv); lk_of_bury(d->id); lk_of_rooms[r->room] = NULL; lk_of_bury(d); }
  if (!R->nfig) return;
  o = (lk_of_t *)calloc(1, sizeof *o); if (!o) return;
  o->rnd = 0x9E3779B9u ^ (uint32_t)r->room * 2654435761u;   /* v3: own random numbers per room (replays stay exact; the game's random state is not touched) */
  o->room = r->room; o->W = r->W; o->H = r->H; o->U0 = r->U0; o->V0 = r->V0; memcpy(o->base, r->hm, sizeof o->base);
  for (i = 0; i < R->nfig && o->n < LK_OF_MAXF; i++) { lk_of_fig *F = &o->f[o->n++]; F->fi = R->fig[i].fig; F->x = R->fig[i].x; F->y = R->fig[i].y; F->h = R->fig[i].h; F->face = R->fig[i].face & 3;
    { const int bi = (F->y + 12) * 74 + F->x + 12; if (bi >= 0 && bi < 74 * 74) { o->base[bi] &= (uint16_t)~0x4000; o->touched[bi] = 1; } }   /* (the composer blocked its place) */
    { const struct lkc_fig *G = (lk_or_cat && F->fi >= 0 && F->fi < lk_or_cat->nfig) ? &lk_or_cat->fig[F->fi] : NULL; F->fh = (G && -G->pose[2].y0 - 8 <= 16) ? 1 : 2; }   /* picture top above the feet minus the box depth: dog / chicken 1 step, people 2 */
    F->hx = F->x; F->hy = F->y; F->wx = (F->x + 12) * 16 + 8; F->wy = (F->y + 12) * 16 + 8; F->tx = F->ty = -1; F->move = R->fig[i].move; F->area = R->fig[i].area; F->spd = R->fig[i].speed > 0 ? R->fig[i].speed : 1;   /* v7: units per frame (user 2026-12-13: the Massan chicken is faster) */ F->wait = 30 + 17 * i; if (F->move) o->nmove++;
    F->wz = 16 * F->h; F->h2 = F->h; F->id = R->fig[i].id; F->sw = R->fig[i].sw; F->swon = R->fig[i].swon; F->hid0 = R->fig[i].hidden; F->hx0 = F->x; F->hy0 = F->y; F->face0 = F->face; F->spd0 = F->spd; F->hid = lk_of_away(F);   /* v11 */
    F->npage = R->fig[i].npage; for (k = 0; k < F->npage; k++) { F->page[k] = R->fig[i].page[k]; R->fig[i].page[k] = NULL; } R->fig[i].npage = 0; }
  lk_of_paint(o);
  lk_of_rooms[r->room] = o;
}
static lk_of_t *lk_of_get(int room) { return (lk_or_get(room) && lk_of_rooms[room] && lk_of_rooms[room]->n) ? lk_of_rooms[room] : NULL; }
int lk_of_px(int room, int U, int V, int *kk, int *gv, int *tg) {   /* for the own renderer: figure pixel at image point (U, V), -1 = none, else 9-bit colour (0x200 = black); kk = depth, gv = picture row of the feet, tg = light tag 200 + figure index (v2) */
  const lk_of_t *o = lk_of_get(room); int i, j, c;
  if (!o || !o->col) return -1;
  i = U - o->U0; j = V - o->V0;
  if (i < 0 || j < 0 || i >= o->W || j >= o->H) return -1;
  c = o->col[j * o->W + i]; if (c == 0xFFFF) return -1;
  *kk = o->k[j * o->W + i]; *gv = o->gv[j * o->W + i]; *tg = o->id[j * o->W + i] < 40 ? 200 + o->id[j * o->W + i] : 0; return c;
}
int lk_of_top(int room, int U, int V) {   /* v10: top height (units = picture rows) of the own figure drawn at image point (U, V); 32767 = none */
  const lk_of_t *o = lk_of_get(room); int i, j, f;
  if (!o || !o->id) return 32767;
  i = U - o->U0; j = V - o->V0;
  if (i < 0 || j < 0 || i >= o->W || j >= o->H || o->col[j * o->W + i] == 0xFFFF) return 32767;
  f = o->id[j * o->W + i]; if (f >= o->n) return 32767;
  { static int off = -1; if (off < 0) off = getenv("LANDSTALKER_OWNFIG_NOTOP") != NULL; if (off) return 32767; }   /* test aid: v9 drawing (no top rule), for before / after pictures */
  return o->f[f].wz + o->f[f].jz + 16 * o->f[f].fh;
}
static int lk_of_isqrt(int v) { int r = 0; while ((r + 1) * (r + 1) <= v) r++; return r; }   /* (distances up to ~1200 units) */
int lk_of_light(int room, int16_t (*out)[4], int max) {   /* v2: the own figures for the light's figure list, nearest to Nigel first: world foot x, y, z, tag 200 + index (figures 40.. get no tag) */
  const lk_of_t *o = lk_of_get(room); int n = 0, i, j, d[LK_OF_MAXF], ord[LK_OF_MAXF]; const int px = bus_read16(0xFF5414u), py = bus_read16(0xFF5416u);
  if (!o || max <= 0) return 0;
  for (i = 0; i < o->n && i < 40; i++) if (!o->f[i].hid) { const int fx = o->f[i].wx, fy = o->f[i].wy; d[n] = lk_of_isqrt((fx - px) * (fx - px) + (fy - py) * (fy - py)) - (o->inlight[i] ? 48 : 0); ord[n++] = i; }   /* v4: the ones in the list keep their place unless another is 48 units nearer (no swapping back and forth) */
  for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) if (d[j] < d[i]) { int t = d[i]; d[i] = d[j]; d[j] = t; t = ord[i]; ord[i] = ord[j]; ord[j] = t; }
  if (n > max) n = max;
  { lk_of_t *ow = (lk_of_t *)o; memset(ow->inlight, 0, sizeof ow->inlight); for (i = 0; i < n; i++) ow->inlight[ord[i]] = 1; }
  for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) if (ord[j] < ord[i]) { int t = ord[i]; ord[i] = ord[j]; ord[j] = t; }   /* slots in figure order: a figure keeps its light slot */
  for (i = 0; i < n; i++) { const lk_of_fig *F = &o->f[ord[i]]; out[i][0] = (int16_t)F->wx; out[i][1] = (int16_t)F->wy; out[i][2] = (int16_t)F->wz; out[i][3] = (int16_t)(200 + ord[i]); }
  return n;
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
  if (last == 2) { LK_OF_PUT(0xFFFFu & ~0x0Eu); } else LK_OF_PUT(0xFFFFu & ~(last ? 0x04u : 0x0Fu));   /* (2 = a question: only a new line, Yes / No are printed there) */   /* WaitInput at the end, ContinuePrompt between pages */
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
    for (i = 0; i < o->n; i++) if (!o->f[i].hid && ((o->f[i].x == cx && o->f[i].y == cy) || (o->f[i].tx == cx && o->f[i].ty == cy)) && abs(o->f[i].wz - z) <= 40) { F = &o->f[i]; break; }
    if (lk_of_log) printf("ownfig: talk probe frame %ld room %d facing %d pos %d,%d z %d -> cell %d,%d %s\n", platform_frame_number(), o->room, r, xw, yw, z, cx, cy, F ? "FIGURE" : "-"); }
  if (!F) return;
  { const int face0 = F->face; uint32_t sd[8], sa[7]; int k;
    for (k = 0; k < 8; k++) sd[k] = g_m68k.d[k]; for (k = 0; k < 7; k++) sa[k] = g_m68k.a[k];
    F->face = r ^ 2; lk_of_paint(o);   /* turns to Nigel */
    for (k = 0; k < F->npage; k++) { lk_of_enc(F->page[k], k == F->npage - 1); lk_of_pend = 1; g_m68k.d[0] = 0x004D; lk_call(0x028DACu); }   /* DisplayTextFromScriptWord (carrier id; InitCompString serves the page) */
    lk_of_pend = 0;
    if (F->npage) lk_call(0x028FB8u);   /* ClearTextbox (script word bit 14) */
    { extern void lk_sc_talk(int room, int id); lk_sc_talk(o->room, F->id); }   /* v11: the talk may start a scene */
    F->face = face0; lk_of_paint(o);   /* turns back, as CheckTalk restores RotationAndSize */
    for (k = 0; k < 8; k++) g_m68k.d[k] = sd[k]; for (k = 0; k < 7; k++) g_m68k.a[k] = sa[k]; }
  bus_write8(0xFF0F8Eu, (uint8_t)(bus_read8(0xFF0F8Eu) & 0x60)); bus_write8(0xFF113Du, 0x60);   /* loc_6F5A: the button is used up */
  g_m68k.flag_C = true;
}
void lk_of_say(char *const *page, int n) {   /* v8: these pages in the game's text box, as a figure talks (tools/patch_ownfoe.py v30: a trigger area's / floor switch's action 'text'); called from the game loop step */
  uint32_t sd[8], sa[7]; int k;
  if (n <= 0 || !lk_of_o_ics) return;
  for (k = 0; k < 8; k++) sd[k] = g_m68k.d[k]; for (k = 0; k < 7; k++) sa[k] = g_m68k.a[k];
  for (k = 0; k < n; k++) { extern int lk_sc_skipnow(void); if (k && lk_sc_skipnow()) break; lk_of_enc(page[k], k == n - 1); lk_of_pend = 1; g_m68k.d[0] = 0x004D; lk_call(0x028DACu); }   /* DisplayTextFromScriptWord (carrier id; InitCompString serves the page) */
  lk_of_pend = 0; lk_call(0x028FB8u);   /* ClearTextbox */
  for (k = 0; k < 8; k++) g_m68k.d[k] = sd[k]; for (k = 0; k < 7; k++) g_m68k.a[k] = sa[k];
  bus_write8(0xFF0F8Eu, (uint8_t)(bus_read8(0xFF0F8Eu) & 0x60)); bus_write8(0xFF113Du, 0x60);   /* the button that closed the box is used up (as loc_6F5A after a talk) */
}
int lk_of_ask(char *const *page, int n) {   /* v14: the pages, then the game's Yes / No (GetYesNoAnswer $028FE8: prints both words in the running language, arrow, B = No); 1 = yes */
  uint32_t sd[8], sa[7]; int k, yes;
  if (!lk_of_o_ics) return 0;
  for (k = 0; k < 8; k++) sd[k] = g_m68k.d[k]; for (k = 0; k < 7; k++) sa[k] = g_m68k.a[k];
  for (k = 0; k < n; k++) { lk_of_enc(page[k], k == n - 1 ? 2 : 0); lk_of_pend = 1; g_m68k.d[0] = 0x004D; lk_call(0x028DACu); }
  lk_of_pend = 0; lk_call(0x028FE8u); yes = bus_read8(0xFF1904u) != 0;   /* g_YesNoPromptResult */
  lk_call(0x028FB8u);
  for (k = 0; k < 8; k++) g_m68k.d[k] = sd[k]; for (k = 0; k < 7; k++) g_m68k.a[k] = sa[k];
  bus_write8(0xFF0F8Eu, (uint8_t)(bus_read8(0xFF0F8Eu) & 0x60)); bus_write8(0xFF113Du, 0x60); return yes;
}
static lk_of_t *lk_of_cur;   /* v4: own room with figures the game is in (set by the game loop step) */
void lk_of_curclear(void) { lk_of_cur = NULL; }
int lk_of_hmf(uint32_t a, int w) {   /* v4: height map word for the light / renderer: on cells a figure raised, the composed figure-free word (a changing figure cell rebuilt the whole light = flicker, user 2026-12-12) */
  uint32_t i; const lk_of_t *o = lk_of_cur;
  if (!o || a < 0xFFD192u || a >= 0xFFD192u + 2u * 74u * 74u) return w;
  i = (a - 0xFFD192u) >> 1; return o->touched[i] ? (int)o->base[i] : w;
}
/* v3: walking around (room file "move": "walk", "area": N cells around its place); one step per game loop pass ($001788: not while a text box / menu runs) */
static gen_func_t lk_of_o_loop; extern int lk_sc_on(void);
static uint32_t lk_of_rand(lk_of_t *o) { o->rnd = o->rnd * 1664525u + 1013904223u; return o->rnd >> 16; }
static uint32_t lk_of_hma(int x, int y) { return 0xFFD192u + 2u * (uint32_t)((y + 12) * 74 + (x + 12)); }   /* g_HeightMap word of file cell (x, y): height << 8 | $4000 blocked | cell type */
static int lk_of_occ(const lk_of_t *o, int x, int y, int skip) { int i; for (i = 0; i < o->n; i++) if (i != skip && !o->f[i].hid && ((o->f[i].x == x && o->f[i].y == y) || (o->f[i].tx == x && o->f[i].ty == y))) return 1; return 0; }
static uint16_t lk_of_raised(const lk_of_t *o, const lk_of_fig *F, int x, int y) { const uint16_t b = o->base[(y + 12) * 74 + x + 12]; int h = ((b >> 8) & 15) + F->fh; if (h > 15) h = 15; return (uint16_t)((b & ~0x4F00) | (h << 8)); }   /* v4: the cell top = the figure's head (no $4000: Nigel can stand on it) */
static void lk_of_put(lk_of_t *o, const lk_of_fig *F, int x, int y, int on) { int i; if (x < -12 || y < -12 || x >= 62 || y >= 62) return; i = (y + 12) * 74 + x + 12; o->touched[i] = 1; bus_write16(lk_of_hma(x, y), on ? lk_of_raised(o, F, x, y) : o->base[i]); }
static int lk_of_nearexit(int x, int y) {   /* bug test 2026-12-12: a cell next to an exit cell (door / corridor type in the height map): walking figures keep off, so Nigel can always walk in */
  static const int d[4][2] = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } }; int k;
  for (k = 0; k < 4; k++) { const int a = x + d[k][0], b = y + d[k][1]; if (a < -12 || b < -12 || a >= 62 || b >= 62) continue; if (bus_read16(lk_of_hma(a, b)) & 0x20FF) return 1; }
  return 0;
}
static int lk_of_onfig(const lk_of_t *o, const lk_of_fig *F, int pxw, int pyw) {   /* v5: Nigel stands on this figure (on its cell or the one it walks to, at its head height, not jumping / falling) */
  const int cx = (pxw >> 4) - 12, cy = (pyw >> 4) - 12, z = (int16_t)bus_read16(0xFF5412u);
  (void)o; if (bus_read8(0xFF542Du) & 0x30) return 0;
  if (!((cx == F->x && cy == F->y) || (cx == F->tx && cy == F->ty))) return 0;
  return z == 16 * (F->h + F->fh);
}
static void lk_of_ride(int face, int spd) {   /* v5: one push step of the player like a moving platform: HandlePlayerLinkedEntity $0017EE with a borrowed entity slot (15) that has the figure's direction (+$2D Action1) and speed (+9) */
  static const uint8_t act[4] = { 1, 8, 2, 4 };   /* facing 0 NE (-Y) bit 0, 1 SE (+X) bit 3, 2 SW (+Y) bit 1, 3 NW (-X) bit 2 */
  const uint32_t e = 0xFF5400u + 0x780u; uint8_t s9 = bus_read8(e + 9), s2d = bus_read8(e + 0x2D); uint16_t und = bus_read16(0xFF5430u); uint32_t sd[8], sa[8]; int k;
  for (k = 0; k < 8; k++) { sd[k] = g_m68k.d[k]; sa[k] = g_m68k.a[k]; }
  bus_write8(e + 9, (uint8_t)((s9 & 0xF0) | (LK_OF_RIDESPD * spd)));   /* v7: as fast as the figure */ bus_write8(e + 0x2D, act[face & 3]); bus_write16(0xFF5430u, 0x780);
  lk_call(0x0017EEu);
  bus_write16(0xFF5430u, und); bus_write8(e + 9, s9); bus_write8(e + 0x2D, s2d);
  for (k = 0; k < 8; k++) { g_m68k.d[k] = sd[k]; if (k < 7) g_m68k.a[k] = sa[k]; }
}
static int lk_of_hop(lk_of_fig *F) {   /* v13: one pass of a hop, 1 = it moved.  High = Nigel's own curve (JumpAcceleration $00400C: 28 units in 12 passes), small = 10 units in 6; then down the same way, 4 passes on the floor */
  static const uint8_t hi[13] = { 0, 4, 8, 11, 14, 17, 19, 21, 23, 25, 26, 27, 28 }, lo[7] = { 0, 3, 5, 7, 8, 9, 10 }; const int n = F->jhigh ? 12 : 6, was = F->jz;
  if (F->jn <= 0) { F->jz = 0; return was != 0; }
  F->jf++; F->jz = F->jf <= n ? (F->jhigh ? hi : lo)[F->jf] : F->jf <= 2 * n ? (F->jhigh ? hi : lo)[2 * n - F->jf] : 0; if (F->jf >= 2 * n + 4) { F->jf = 0; F->jn--; }
  return F->jz != was; }
static void lk_of_step(void) {
  static const int dx[4] = { 0, 1, 0, -1 }, dy[4] = { -1, 0, 1, 0 };
  lk_of_t *o = lk_of_get((int)bus_read16(0xFF1204u)); int i, ch = 0, resync = 0; int pxw, pyw;
  lk_of_cur = o;   /* v4: the light reads the figure-free map of this room (lk_of_hmf) */
  if (!o) return;
  pxw = bus_read16(0xFF5414u); pyw = bus_read16(0xFF5416u);
  for (i = 0; i < o->n; i++) { const lk_of_fig *F = &o->f[i]; if (!F->hid) if (bus_read16(lk_of_hma(F->x, F->y)) != lk_of_raised(o, F, F->x, F->y) || (F->tx >= 0 && bus_read16(lk_of_hma(F->tx, F->ty)) != lk_of_raised(o, F, F->tx, F->ty))) resync = 1; }
  if (resync) {   /* first step in the room, or the game reloaded the height map (LoadRoom after the Start menu / a shop: lk_or_put writes the composed map) */
    for (i = 0; i < 74 * 74; i++) if (o->touched[i]) bus_write16(0xFFD192u + 2u * (uint32_t)i, o->base[i]);
    for (i = 0; i < o->n; i++) if (!o->f[i].hid) { lk_of_put(o, &o->f[i], o->f[i].x, o->f[i].y, 1); if (o->f[i].tx >= 0) lk_of_put(o, &o->f[i], o->f[i].tx, o->f[i].ty, 1); }
    if (lk_of_log) printf("ownfig: frame %ld height map blocks set again\n", platform_frame_number()); }
  for (i = 0; i < o->n; i++) { lk_of_fig *F = &o->f[i]; if (!F->hid && (F->jn || F->jz) && lk_of_hop(F)) ch = 1;
    if (F->hid || (F->tx < 0 && F->sci >= F->scn && (!F->move || (F->sct && lk_sc_on())))) continue;   /* (v11: a figure a running scene has used stays where the scene left it) */
    if (F->tx < 0 && F->sci < F->scn) {   /* v11: its given way: the next cell; somebody there: it waits up to 1.5 s, then walks on (a scene never hangs) */
      const int nx = F->sc[F->sci][0], ny = F->sc[F->sci][1], cx = (nx + 12) * 16 + 8, cy = (ny + 12) * 16 + 8;
      if (nx == F->x && ny == F->y) { F->sci++; continue; }
      if (nx < -12 || ny < -12 || nx >= 62 || ny >= 62) { F->sci = F->scn; continue; }
      if ((lk_of_occ(o, nx, ny, i) || (abs(cx - pxw) < 16 && abs(cy - pyw) < 16)) && F->scw++ < 90) continue;
      F->scw = 0; F->sci++; F->tx = nx; F->ty = ny; F->face = nx > F->x ? 1 : nx < F->x ? 3 : ny > F->y ? 2 : 0; F->h2 = (o->base[(ny + 12) * 74 + nx + 12] >> 8) & 15; if (F->h2 > F->h + 4 || (o->base[(ny + 12) * 74 + nx + 12] & 0x4000)) F->h2 = F->h; lk_of_put(o, F, nx, ny, 1); ch = 1;
    }
    if (F->tx < 0) {
      int d, nx, ny, cx, cy; uint16_t w;
      if (F->wait > 0) { F->wait--; continue; }
      d = (int)(lk_of_rand(o) & 3); nx = F->x + dx[d]; ny = F->y + dy[d]; cx = (nx + 12) * 16 + 8; cy = (ny + 12) * 16 + 8;
      w = (nx >= -12 && ny >= -12 && nx < 62 && ny < 62) ? bus_read16(lk_of_hma(nx, ny)) : 0x4000;
      if (abs(nx - F->hx) > F->area || abs(ny - F->hy) > F->area || w != (uint16_t)((F->h & 15) << 8) || lk_of_occ(o, nx, ny, i) || (abs(cx - pxw) < 16 && abs(cy - pyw) < 16) || lk_of_nearexit(nx, ny)) { F->wait = 12 + (int)(lk_of_rand(o) % 40); continue; }   /* only a free plain floor cell of the same height (no step, exit, water, wall), inside its range, nobody there, Nigel not near */
      F->tx = nx; F->ty = ny; F->h2 = F->h; F->face = d; F->wf = 0; lk_of_put(o, F, nx, ny, 1); ch = 1;
      if (lk_of_log) printf("ownfig: frame %ld figure %d walks %d,%d -> %d,%d\n", platform_frame_number(), i, F->x, F->y, nx, ny);
    } else {
      const int tx = (F->tx + 12) * 16 + 8, ty = (F->ty + 12) * 16 + 8;
      if (lk_of_onfig(o, F, pxw, pyw)) lk_of_ride(F->face, F->spd);   /* v5: Nigel stands on it: he rides along (the game's platform push, as HandlePlayerLinkedEntity) */
      { const int s = F->spd, ddx = tx - F->wx, ddy = ty - F->wy; F->wx += ddx > s ? s : ddx < -s ? -s : ddx; F->wy += ddy > s ? s : ddy < -s ? -s : ddy; } F->wf += F->spd; ch = 1; { int rem = abs(tx - F->wx) + abs(ty - F->wy); if (rem > 16) rem = 16; F->wz = 16 * F->h2 + (F->h - F->h2) * rem; }   /* v7: F->spd units per frame (16 / spd frames per cell); the walk frames change by distance (every 6 units, as at speed 1) */
      if (F->wx == tx && F->wy == ty) { lk_of_put(o, F, F->x, F->y, 0); F->x = F->tx; F->y = F->ty; F->tx = F->ty = -1; F->h = F->h2; F->wz = 16 * F->h; if (F->sci >= F->scn) F->wf = 0;
        F->wait = (lk_of_rand(o) & 1) ? (int)(lk_of_rand(o) % 8) : 40 + (int)(lk_of_rand(o) % 140); }   /* half the time on at once, else a pause */
    } }
  if (ch) lk_of_paint(o);
}
void lk_of_enter(int room, int run) {   /* v11, LoadRoom_SetPlayerZ (before the picture fades in): the figures as built, except those the running scene moved */
  lk_of_t *o = lk_or_get(room) ? lk_of_rooms[room] : NULL; int i; if (!o) return;
  for (i = 0; i < o->n; i++) { lk_of_fig *F = &o->f[i]; if (run && F->sct == run) continue;
    if (F->sct) { F->x = F->hx = F->hx0; F->y = F->hy = F->hy0; F->face = F->face0; F->tx = F->ty = -1; F->wx = (F->x + 12) * 16 + 8; F->wy = (F->y + 12) * 16 + 8; F->h = F->h2 = (o->base[(F->y + 12) * 74 + F->x + 12] >> 8) & 15; F->wz = 16 * F->h; F->scn = F->sci = 0; F->sct = 0; F->spd = F->spd0; F->jn = F->jf = F->jz = 0; }
    F->hid = lk_of_away(F); }
  lk_of_paint(o); }
static void lk_of_h_loop(void) { lk_of_o_loop(); lk_of_step(); }
static gen_func_t lk_of_o_sw;
static void lk_of_h_sw(void) {   /* v6: sub_6BC0 (ProcessActionButton's sword wall test: the player's box 16 units longer in the facing, height scan sub_3302; higher than Nigel = SND_SwordHit + carry): the raised figure cells
     counted as a wall (user: 'klingt als wuerde sein Schwert gegen eine Wand schlagen') -> for this one test the figure cells are back at floor height (the game's own figures are entities, never walls) */
  lk_of_t *o = lk_of_cur; int i;
  if (!o || !lk_or_get((int)bus_read16(0xFF1204u))) { lk_of_o_sw(); return; }
  for (i = 0; i < 74 * 74; i++) if (o->touched[i]) bus_write16(0xFFD192u + 2u * (uint32_t)i, o->base[i]);
  lk_of_o_sw();
  for (i = 0; i < o->n; i++) if (!o->f[i].hid) { lk_of_put(o, &o->f[i], o->f[i].x, o->f[i].y, 1); if (o->f[i].tx >= 0) lk_of_put(o, &o->f[i], o->f[i].tx, o->f[i].ty, 1); }
  if (lk_of_log) printf("ownfig: frame %ld sword wall test without figures: %s\n", platform_frame_number(), g_m68k.flag_C ? "wall" : "free");
}
void lk_of_install(void) {
  static int done; if (done) return; done = 1;
  if (lk_of_log < 0) lk_of_log = getenv("LANDSTALKER_OWNFIG_LOG") != NULL;
  lk_of_o_ct = func_table_lookup(0x006E20); lk_of_o_ics = func_table_lookup(0x022FCC);
  if (lk_of_o_ct && lk_of_o_ics) { func_table_register(0x006E20, lk_of_h_ct); func_table_register(0x022FCC, lk_of_h_ics); }
  lk_of_o_sw = func_table_lookup(0x006BC0u); if (lk_of_o_sw) func_table_register(0x006BC0u, lk_of_h_sw); else fprintf(stderr, "ownfig: sword wall test $006BC0 not found\n");   /* v6 */
  lk_of_o_loop = func_table_lookup(0x001788u); if (lk_of_o_loop) func_table_register(0x001788u, lk_of_h_loop);   /* v3: after LK_OWNROOM's wrapper (installed before): all run */
  else fprintf(stderr, "ownfig: CheckTalk / InitCompString not found\n");
}
'''
    open(p, "w").write(s)
    print("func_table.c patched:", VER)

p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if not LATE and VER not in s:
    d = "static int16_t lk_or_spk[224][448];"
    assert s.count(d) == 1, "vdp_render.c: run patch_ownroom.py first"
    s = s.replace(d, "extern int lk_of_px(int room, int U, int V, int *kk, int *gv, int *tg);   /* " + VER + " (tools/patch_ownfig.py) */\n" + "extern int lk_of_top(int room, int U, int V);\n" + d, 1)
    b = "      lk_o_shok[i] = (!black"
    assert s.count(b) == 1, "vdp_render.c: own renderer pixel loop changed"
    hook = ("      int lk_of_tg = 0;   /* v2: light tag of a drawn own figure pixel (read by the late part: lk_sf_t) */\n"
            "      if (!black && src != 4 && lk_or_room_on(rm)) {   /* " + VER + ": own figures (their layer in the picture's image space); hidden by scenery in front (z16 rule) and by game figures further in front */\n"
            "        int U = ubase + x - lk_sm_sxn, V = vbase - lk_sm_syn, fk = 0, fg = 0, ft = 0, fc = lk_of_px(rm, U, V, &fk, &fg, &ft);\n"
            "        if (fc >= 0) { const int sok = sl >= 0 && sl < 224 && si >= 0 && si < 448, zs = lk_or_z(rm, U, V); int show = !(zs != -32768 && zs > fk - (V - 192) + 4);\n"
            "          if (show && src == 1 && (!sok || lk_or_spk[sl][si] == 32767 || lk_or_spk[sl][si] >= fk)) show = 0;   /* (>=: Nigel standing on a figure shares its depth) */\n"
            "          if (show && src == 1 && sok) { int zn = lk_or_spk[sl][si] - (V - 192); if (zn < lk_or_spz[sl][si]) zn = lk_or_spz[sl][si]; if (fk - (V - 192) <= zn + 2 || lk_or_spz[sl][si] >= lk_of_top(rm, U, V) - 2) show = 0; }   /* (2026-12-19, user: Nigel standing ON a figure was drawn behind it: the height rule of the scenery - a game figure pixel at or above this figure pixel's height is in front) */\n"
            "          if (show) { int c = fc & 0x1FF; if (c && lk_o_lvl0) { int md = lk_o_darken(((c >> 6) & 7) << 9 | ((c >> 3) & 7) << 5 | (c & 7) << 1, lk_o_lvl0); c = ((md >> 9) & 7) << 6 | ((md >> 5) & 7) << 3 | ((md >> 1) & 7); }   /* fades as the room picture */\n"
            "            col = pixel_lut[1][c]; pick = 0; sp = 0; lk_of_tg = ft;   /* v5: sp = 0: the sprite under the figure is gone for the later effects (the Healing Boots glow shone through the figure, user) */ if (sok) { src = 1; lk_o_sprd[sl][si] = (int16_t)(line + fg - V); } else src = 3; } } }\n")
    s = s.replace(b, hook + b, 1)
    open(p, "w").write(s)
    print("vdp_render.c patched:", VER)

# ---- late part (v2, after patch_gpulight.py): light + shadows of own figures ----
if LATE:
    VL = "LK_OWNFIG_LATE v5"   # v5 (2026-12-13): LK_OWNFIG_TOPSIL v1, own figures keep their tags above the screen (whole shadows at the top edge)
    p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
    s = open(p).read()
    if VL not in s:
        assert "int lk_of_tg = 0;" in s, "vdp_render.c: run patch_ownfig.py (first part) first"
        a = "      int lk_sf_t = (lk_gl_real && lk_sf_n && !black && !lk_o_ovw) ? lk_sf_at(ubase + x - lk_sm_sxn, vbase - lk_sm_syn, ai) : 0;"
        assert s.count(a) == 1, "vdp_render.c: run patch_gpulight.py first (LK_STATFIG tag line not found)"
        s = s.replace(a, "      if (line == 0 && i == 0 && lk_gl_real && lk_or_room_on(rm)) { int yy, ii;   /* LK_OWNFIG_TOPSIL v1 (user 2026-12-13: shadows of own figures cut at the top edge, as LK_LTTOPSIL fixed for the game's figures): their tags in the 64 rows above the screen */\n"
            "        for (yy = -LK_LT_TOPN; yy < 0; yy++) for (ii = 0; ii < w && ii < LK_OSW; ii++) { int fk2 = 0, fg2 = 0, ft2 = 0; if (lk_of_px(rm, ubase + ii - lk_wide_e - lk_sm_sxn, vbase - lk_sm_syn + yy, &fk2, &fg2, &ft2) >= 0 && ft2 && !lk_lt_sprt[yy + LK_LT_TOPN][ii]) lk_lt_sprt[yy + LK_LT_TOPN][ii] = (uint8)ft2; } }\n"
            "      int lk_sf_t = (lk_gl_real && lk_of_tg && !lk_o_ovw) ? lk_of_tg : (lk_gl_real && lk_sf_n && !black && !lk_o_ovw) ? lk_sf_at(ubase + x - lk_sm_sxn, vbase - lk_sm_syn, ai) : 0;   /* " + VL + ": an own figure pixel carries its figure's tag */", 1)
        a = "  if (sft && (src == 2 || src == 3)) for (j = 0;"
        assert s.count(a) == 1, "vdp_render.c: lk_gl_classify statue line changed"
        s = s.replace(a, "  if (sft && (src == 2 || src == 3 || (src == 1 && sft >= 200 && sft < 240))) for (j = 0;", 1)
        a = "o[y * 448 + x] = c | (c << 8) | ((uint32_t)(sp ? (lk_lt_spre2[y][x] ? lk_lt_spre2[y][x] : sf) : 0) << 16) | ((uint32_t)(sp ? lk_lt_spre[y][x] : sf) << 24); }"
        assert s.count(a) == 1, "vdp_render.c: lk_gl_clstag changed"
        s = s.replace(a, "if (sf >= 200 && sf < 240) sp = 0;   /* " + VL + ": an own figure drawn over a game sprite: its own silhouette */ " + a, 1)
        a = "      lk_sf_q[lk_sf_n++] = q; lk_lt_nf++; } }\n"
        assert s.count(a) == 1, "vdp_render.c: LK_STATFIG figure list block changed"
        s = s.replace(a, a + r"""  { extern int lk_of_light(int room, int16_t (*o)[4], int max); int16_t of[16][4]; int nj = -1, n, k;   /* """ + VL + r""": own figures join the figure list (as the statues) */
    for (k = 0; k < lk_lt_nf; k++) if (lk_lt_f[k].tag == 1) { nj = k; break; }
    n = (nj >= 0 && lk_lt_nf < 16) ? lk_of_light(lk_o_room, of, 16 - lk_lt_nf) : 0;
    for (k = 0; k < n; k++) { const lk_lt_fig *N = &lk_lt_f[nj]; lk_lt_fig *F = &lk_lt_f[lk_lt_nf]; float du = (float)N->ax - (N->fx - N->fy), dv = (float)N->ay - ((N->fx + N->fy) * 0.5f - N->fz);
      F->fx = (float)of[k][0]; F->fy = (float)of[k][1]; F->fz = (float)of[k][2];
      F->ax = (int)lroundf(F->fx - F->fy + du); F->ay = (int)lroundf((F->fx + F->fy) * 0.5f - F->fz + dv); F->tag = of[k][3]; F->type = -1; F->bsplit = 0.0f;
      F->sun = lk_lt_sun ? lk_lt_sd[2] * fminf(lk_lt_sunvis(F->fx, F->fy, F->fz + 20.0f, 0), lk_lt_plantvis(F->fx, F->fy, F->fz + 20.0f)) : lk_lt_key ? lk_lt_keyvis(F->fx, F->fy, F->fz + 20.0f) : 0.0f;
      lk_lt_nf++; } }
""", 1)
        a = "#define UW(a) ((int)((UB(a) << 8) | UB((a) + 1)))"
        assert s.count(a) == 1, "vdp_render.c: UW macro changed"
        n0 = s.count("UW(0xFFD192")
        s = s.replace("UW(0xFFD192", "LK_OF_UW(0xFFD192")
        s = s.replace(a, a + "\nextern int lk_of_hmf(uint32_t a, int w); /* LK_OWNFIG_LATE v4: the light / renderer read the height map without own figures (tools/patch_ownfig.py) */\n#define LK_OF_UW(a) lk_of_hmf((uint32_t)(a), UW(a))", 1)
        open(p, "w").write(s)
        print("vdp_render.c patched:", VL, "-", n0, "height map reads see the room without own figures")

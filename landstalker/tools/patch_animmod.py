#!/usr/bin/env python3
"""ANIMATION MODS (2026-12-17, user: Mod Workshop tab 'Animations', first entry 'Nigel - Sprint' drawn from his own sheet, used 1:1).
Data: <exe dir>/lang/animmods.dat (tools/animmodpack.py, from the player's <mods>/animations/<id>.png at every start through tools/modlayer.py
sync; the file format and the sheet rules are in animmodpack.py).  No file / entry switched off = nothing changes (bit exact).
NIGEL - SPRINT: while Sprint really moved Nigel in this frame (lk_sprint_active, tools/patch_sprint.py) and he shows a WALK frame (animation
8 = back view, 12 = front view; the hook of tools/patch_sprintanim.py, its canvas swallows the game's pieces), the frame is drawn from the
sheet instead: row 0 (front) for animation 12, row 1 (back) for animation 8, mirrored exactly when the game mirrors its own frame (tile word
bit 11: the sheet frame becomes one 4 x 6 tile sprite piece whose x offset mirrors like the game's pieces, lk_o_pkey).  Frame = the sprint
pose's cadence (lk_sa_index: one sheet frame per 3 game frames, starting at the game's walk picture).  The frame goes through lk_o_sprpiece
like every game piece, so palette line 2 (equipment colours, fades), depth, the light / shadow tags, the text box mask and Boot Colors
(mask bit 4 of the sheet pixel, lk_bc_cur) work unchanged.  Not with HD tile packs (same rule as the sprint pose).  The variant G pose
(LANDSTALKER_SPRINTANIM=1) is used when the mod is off / missing.
Mod Workshop: page 'Animations' (tools/modws/modws.c) lists lk_an_cat; on / off at once (lk_an_enable) and saved in <mods>/switches.json
"animations": {"<id>": bool}; the pack's flag = the start state.
HIDDEN for now (user 2026-12-17, his sprint sheet does not fit yet): off unless LANDSTALKER_ANIMMODS=1 (own sheets + the workshop tab) or =file (another pack).  Keep lk_an_cat in step with ANIMS of tools/animmodpack.py.
Needs patch_texmod.py (lk_tx_path), patch_sprintanim.py and patch_bootcol.py before it.  Idempotent.  usage: patch_animmod.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_ANIMMOD v1"
p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()


def rep(s, a, b, what):
    assert s.count(a) == 1, "vdp_render.c: anchor not found once: " + what
    return s.replace(a, b, 1)


if VER not in s:
    module = r'''/* ---- LK_ANIMMOD v1: animation mods (tools/patch_animmod.py, data tools/animmodpack.py) ---- */
typedef struct { const char *id, *name; int rows, cols, fw, fh; } lk_an_cat_t;
static const lk_an_cat_t lk_an_cat[] = { { "nigel_sprint", "{hero} - Sprint", 2, 8, 32, 48 } };   /* the replaceable animations (Mod Workshop list); 0 = Nigel's sprint */
#define LK_AN_N ((int)(sizeof lk_an_cat / sizeof lk_an_cat[0]))
typedef struct { int have, off, rows, cols, fw, fh, ax, ay; uint8_t rgb[48]; const uint8_t *px; } lk_an_e;
static lk_an_e lk_an[LK_AN_N]; static int lk_an_st; static uint8_t *lk_an_data;
static void lk_an_load(void) {
  char path[1100]; FILE *f; long sz, pos = 8; int i, n; const char *e = getenv("LANDSTALKER_ANIMMODS");   /* animation mods (hidden for now, user 2026-12-17): unset / =0 off (game animations, no Animations tab), =1 on + the workshop tab, =file another pack */
  lk_an_st = -1;
  if (!e || !*e || !strcmp(e, "0")) return;
  if (strcmp(e, "1")) snprintf(path, sizeof path, "%s", e);
  else { char b[1024]; size_t L; if (!lk_tx_path(b, (int)sizeof b)) return; L = strlen(b); if (L >= 11 && !strcmp(b + L - 11, "texmods.dat")) b[L - 11] = 0; snprintf(path, sizeof path, "%sanimmods.dat", b); }
  f = fopen(path, "rb"); if (!f) return;
  fseek(f, 0, SEEK_END); sz = ftell(f); fseek(f, 0, SEEK_SET);
  if (sz < 8 || sz > (16L << 20) || !(lk_an_data = (uint8_t *)malloc((size_t)sz))) { fclose(f); return; }
  if (fread(lk_an_data, 1, (size_t)sz, f) != (size_t)sz || memcmp(lk_an_data, "LKAN", 4) || lk_an_data[4] != 1) { fclose(f); free(lk_an_data); lk_an_data = NULL; printf("animmod: %s unreadable\n", path); return; }
  fclose(f); n = lk_an_data[5];
  for (i = 0; i < n; i++) { const uint8_t *h = lk_an_data + pos; char id[25]; int k, rows, cols, fw, fh; long need;
    if (pos + 80 > sz) break;
    memcpy(id, h, 24); id[24] = 0; rows = h[25]; cols = h[26]; fw = h[27]; fh = h[28]; need = (long)rows * cols * fw * fh;
    if (pos + 80 + need > sz) break;
    for (k = 0; k < LK_AN_N; k++) if (!strcmp(id, lk_an_cat[k].id) && rows == lk_an_cat[k].rows && cols == lk_an_cat[k].cols && fw == lk_an_cat[k].fw && fh == lk_an_cat[k].fh) {
      lk_an_e *a = &lk_an[k]; a->have = 1; a->off = h[24] & 1; a->rows = rows; a->cols = cols; a->fw = fw; a->fh = fh; a->ax = h[29]; a->ay = h[30]; memcpy(a->rgb, h + 32, 48); a->px = h + 80;
      printf("animmod: %s (%d x %d frames of %d x %d)%s\n", id, rows, cols, fw, fh, a->off ? " switched off" : ""); }
    pos += 80 + need; }
  lk_an_st = 1;
}
static int lk_an_want(int i) { if (lk_an_st == 0) lk_an_load(); return lk_an_st > 0 && i >= 0 && i < LK_AN_N && lk_an[i].have && !lk_an[i].off; }
/* the Mod Workshop (tools/modws/modws.c): the list, the preview and the switch */
int lk_an_count(void) { return LK_AN_N; }
const char *lk_an_id(int i) { return i >= 0 && i < LK_AN_N ? lk_an_cat[i].id : ""; }
const char *lk_an_name(int i) { return i >= 0 && i < LK_AN_N ? lk_an_cat[i].name : ""; }
void lk_an_layout(int i, int *rows, int *cols, int *fw, int *fh) { const lk_an_cat_t *c = &lk_an_cat[i >= 0 && i < LK_AN_N ? i : 0]; *rows = c->rows; *cols = c->cols; *fw = c->fw; *fh = c->fh; }
const uint8_t *lk_an_sheet(int i, const uint8_t **rgb) { if (lk_an_st == 0) lk_an_load(); if (lk_an_st <= 0 || i < 0 || i >= LK_AN_N || !lk_an[i].have) return NULL; *rgb = lk_an[i].rgb; return lk_an[i].px; }   /* colour numbers (bit 4 = boot) of the whole sheet, row by row */
void lk_an_enable(int i, int on) { if (lk_an_st == 0) lk_an_load(); if (i >= 0 && i < LK_AN_N) lk_an[i].off = !on; printf("animmod: %s switched %s\n", lk_an_id(i), on ? "on" : "off"); }
static int lk_an_sprint(const lk_o_ent_t *e) {   /* Nigel - Sprint: the sheet frame instead of the walk frame (1 = drawn) */
  static uint8 tl[24 * 32]; static uint64_t bm[24]; const lk_an_e *a = &lk_an[0]; const uint8_t *fr; int x, y, row = e->anim == 12 ? 0 : 1, fi, hf = (e->ts >> 11) & 1, sw, boots = 0;
  if (!lk_an_want(0) || a->fw != 32 || a->fh != 48 || a->cols < 1 || row >= a->rows) return 0;   /* (nothing touched without the sheet: the variant G pose keeps its cadence) */
  fi = lk_sa_index((e->frm / 4) & 7) % a->cols; sw = a->cols * a->fw;
  fr = a->px + (size_t)row * a->fh * sw + (size_t)fi * a->fw;
  memset(tl, 0, sizeof tl); memset(bm, 0, sizeof bm);
  for (y = 0; y < 48; y++) for (x = 0; x < 32; x++) { int v = fr[(size_t)y * sw + x], t = (x / 8) * 6 + y / 8, a2 = t * 32 + (y % 8) * 4 + (x % 8) / 2;   /* 4 x 6 tiles, column by column like a VDP sprite */
    if (!(v & 15)) continue;
    tl[a2] |= (uint8)((x % 2 == 0) ? (v & 15) << 4 : (v & 15));
    if (v & 0x10) { bm[t] |= 1ull << ((y % 8) * 8 + (x % 8)); boots = 1; } }
  lk_sa_cap = 0;
  lk_bc_cur = (boots && lk_bc_curkind()) ? bm : 0;
  lk_o_sprpiece(tl, 0, e->ax + (hf ? a->ax - 32 : -a->ax) - 128, e->ay - a->ay - 128, 4, 6, (e->ts >> 13) & 3, e->prio, hf, 0);   /* foot point (ax, ay) of the frame on the figure's anchor; mirrored like lk_o_pkey: x -> -x - width */
  lk_bc_cur = 0;
  { static int lg = -1; if (lg < 0) lg = getenv("LANDSTALKER_ANIMMOD_LOG") != NULL;   /* test aid: one line per drawn sprint frame (row, sheet frame, mirror, anchor) */
    if (lg) printf("animmod: frame %ld sprint row %d sheet frame %d mirror %d game frame %d at %d,%d\n", platform_frame_number(), row, fi, hf, (e->frm / 4) & 7, e->ax - 128, e->ay - 128); }
  return 1;
}
'''
    s = rep(s, "static int lk_o_sprites(const uint8 *src, int draw, uint32 *keys, const uint8 *alt) {", module + "static int lk_o_sprites(const uint8 *src, int draw, uint32 *keys, const uint8 *alt) {", "lk_o_sprites")
    s = rep(s, "      if (draw && lk_sa_on && offs[k] == 0 && (e->anim == 8 || e->anim == 12) && !lk_o_hdwant() && lk_sprint_active()) sa = 1;\n",
            "      if (draw && (lk_sa_on || lk_an_want(0)) && offs[k] == 0 && (e->anim == 8 || e->anim == 12) && !lk_o_hdwant() && lk_sprint_active()) sa = 1;   /* LK_ANIMMOD v1: also for the Sprint sheet */\n", "sprint pose condition")
    s = rep(s, "      if (sa) { int q, ptop = 1 << 30,", "      if (sa && lk_an_sprint(e)) sa = 0;   /* LK_ANIMMOD v1: Nigel - Sprint from the mod sheet */\n      if (sa) { int q, ptop = 1 << 30,", "sprint pose draw")
    open(p, "w").write(s)
    print("vdp_render.c patched:", VER)

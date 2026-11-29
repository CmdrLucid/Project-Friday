#!/usr/bin/env python3
"""Quick Items in the Start menu (user 2026-11-29, 'wie Ocarina of Time'):
(1) Modern HUD: while the Start menu is open, the two QUICK ITEM discs (top right: Quick 1 top, Quick 2 right; icon + count + button name) stay on screen
    (before: the menu showed only the hearts, so it was not clear where an item goes). Nothing else of the Modern HUD (sword disc, gold, keys) is drawn there.
    lk_mh_begin with lk_mh_only draws the quick discs only; the disc rows below line 24 are composited in remap_line (lk_qf_row; lk_mh_menu_row covers 0..23).
(2) FLY TO THE BUTTON (Classic and Modern HUD): Y / B on an item of the Use list (patch_quick.py lk_h_rpr) -> a copy of its 32 x 32 menu icon (lk_qr_raw, the ROM
    icon) flies in a STRAIGHT line (ease out, 14 frames) from its list cell (picture x e + 32 + 136 col, y 32 + 32 row; row = $FF2C06 >> 2, col = $FF2C0A) to
    the slot's 16 x 16 icon place (classic: the HUD bar cell of LK_QUICK; modern: the disc), shrinking 32 -> 16; the slot's own icon is hidden until it arrives,
    then a white ring around it fades out (10 frames).  Clearing a slot (the same item again): the old icon fades out in place (10 frames), no flight back
    (user).  Moving an item from the other slot works as before (the other slot just empties).
Drawn into the final rows in remap_line after lk_quick_hud (the menu lines are CPU lines; pixels with alpha FF win over the GPU composition).
Needs patch_quick.py, patch_modernhud.py (lk_qr_raw, lk_mh_pix), patch_autokey.py first.  Idempotent.  usage: patch_quickfly.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_QFLY v1"

def rep(s, a, b, what):
    assert s.count(a) == 1, ("anchor not found once: " + what, a[:90])
    return s.replace(a, b)

p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER in s:
    print("vdp_render.c already patched: " + VER)
else:
    s = rep(s, "static void lk_q_cells(int compact, PIXEL_OUT_T white, PIXEL_OUT_T black) {",
            "static int lk_qf_hidden(int s); static void lk_qf_row(PIXEL_OUT_T *row, int width);   /* " + VER + " */\n"
            "static void lk_q_cells(int compact, PIXEL_OUT_T white, PIXEL_OUT_T black) {", "lk_q_cells")
    s = rep(s, "    if (id >= 0 && id < 64 && lk_q_have[id]) {\n", "    if (id >= 0 && id < 64 && lk_q_have[id] && !lk_qf_hidden(s)) {   /* " + VER + ": hidden while its icon flies in */\n", "lk_q_cells icon")
    s = rep(s, "      lk_quick_hud(lk_row0, lk_w0);   /* LK_QUICK v1 */\n", "      lk_quick_hud(lk_row0, lk_w0);   /* LK_QUICK v1 */\n      lk_qf_row(lk_row0, lk_w0);   /* " + VER + " */\n", "remap_line hook")
    # Modern HUD in the menu: the quick discs only
    a = "  if (lk_mh_only) return;   /* Start menu: the hearts only (nothing there overlaps the menu windows) */\n"
    s = rep(s, a, "  if (!lk_mh_only) {   /* " + VER + ": Start menu = hearts + the two quick discs only (user 2026-11-29: where do the items go?) */\n", "mh only")
    a = "  /* top right: the diamond, ONE disc per function at its default place"
    s = rep(s, a, "  }   /* " + VER + " */\n" + a, "mh discs")
    a = "      if (fn < 0) continue;\n      if (pass == 0) { lk_mh_disc(dcx, dcy, r, fill, white, grey); continue; }"
    s = rep(s, a, "      if (fn < 0 || (lk_mh_only && fn < 4)) continue;   /* " + VER + ": the menu shows only the quick discs */\n      if (pass == 0) { lk_mh_disc(dcx, dcy, r, fill, white, grey); continue; }", "mh disc filter")
    a = "      if (icon >= 0 && icon < 64 && lk_q_have[icon]) { lk_mh_icon(dcx, dcy, icon, fill); }"
    s = rep(s, a, "      if (icon >= 0 && icon < 64 && lk_q_have[icon] && !(qslot >= 0 && lk_qf_hidden(qslot))) { lk_mh_icon(dcx, dcy, icon, fill); }   /* " + VER + ": hidden while it flies in */", "mh icon")
    # the module after lk_qr_col (needs lk_qr_raw / lk_qr_col / lk_mh_pix / lk_q_* state)
    a = "static PIXEL_OUT_T lk_qr_col(int i) {"
    k = s.index(a); k = s.index("\n", k) + 1
    module = r'''/* ---- ''' + VER + r''': quick discs in the menu (Modern HUD) + the icon flying into its button (tools/patch_quickfly.py) ---- */
#define LK_QF_FLY 14
#define LK_QF_POP 10
#define LK_QF_FADE 10
static int lk_qf_on[2], lk_qf_mode[2], lk_qf_id[2], lk_qf_sx[2], lk_qf_sy[2]; static long lk_qf_t0[2];   /* mode 1 = fly in + ring, 2 = fade out (cleared) */
static void lk_qf_target(int s, int *tx, int *ty) {   /* top left of the slot's 16 x 16 icon in picture coordinates (row + viewport.x) */
  int w = bitmap.viewport.w;
  if (lk_nohud_get()) { *tx = w - 30 + (s ? 16 : 0) - 8; *ty = 31 - (s ? 0 : 16) - 8; return; }   /* Modern HUD discs: Quick 1 top, Quick 2 right (cx = w - 30, cy = 31, o = 16) */
  if (lk_q_hud) { *tx = lk_q_Lp + lk_q_kn + lk_q_sh + (s ? 20 + (lk_q_cellw - 36) : 2); *ty = 6; return; }   /* classic bar cells (lk_q_cells, compact) */
  *tx = w - 44 + 20 * s; *ty = 6;
}
void lk_qf_start(int s, int id, int col, int row) { int e = (bitmap.viewport.w - 320) / 2; s &= 1; lk_qr_fill();
  lk_qf_on[s] = 1; lk_qf_mode[s] = 1; lk_qf_id[s] = id; lk_qf_sx[s] = e + 32 + 136 * col; lk_qf_sy[s] = 32 + 32 * row; lk_qf_t0[s] = platform_frame_number(); }
void lk_qf_fade(int s, int id) { s &= 1; lk_qf_on[s] = 1; lk_qf_mode[s] = 2; lk_qf_id[s] = id; lk_qf_t0[s] = platform_frame_number(); }
static int lk_qf_hidden(int s) { s &= 1; return lk_qf_on[s] && lk_qf_mode[s] == 1 && platform_frame_number() - lk_qf_t0[s] < LK_QF_FLY; }
static PIXEL_OUT_T lk_qf_mix(PIXEL_OUT_T a, PIXEL_OUT_T b, int al) { PIXEL_OUT_T o = 0xFF000000u; int sh; for (sh = 0; sh < 24; sh += 8) { int va = (int)((a >> sh) & 255), vb = (int)((b >> sh) & 255); o |= (PIXEL_OUT_T)((va * al + vb * (255 - al)) / 255) << sh; } return o; }
static void lk_qf_row(PIXEL_OUT_T *row, int width) {
  int line = lk_q_line, ox = bitmap.viewport.x, Wp = bitmap.viewport.w, s, x; PIXEL_OUT_T *r;
  if (width < Wp + 2 * ox || line < 0 || line >= 240) return;
  r = row + ox;
  if (lk_nohud_get() && lk_quick_get() > 0 && line >= 24 && line <= 60 && (lk_menu_seen || lk_mh_menu()))   /* the quick discs reach below the menu's black HUD lines 0..23 */
    for (x = Wp - 60; x < Wp; x++) { int col = (int)r[x]; if (x >= 0 && lk_mh_pix(line, x, &col)) r[x] = (PIXEL_OUT_T)col | 0xFF000000u; }
  for (s = 0; s < 2; s++) if (lk_qf_on[s]) {
    long t = platform_frame_number() - lk_qf_t0[s]; int id = lk_qf_id[s], tx, ty;
    if (t < 0 || id < 0 || id > 63) { lk_qf_on[s] = 0; continue; }
    lk_qf_target(s, &tx, &ty);
    if (lk_qf_mode[s] == 1 && t < LK_QF_FLY) {   /* the flying copy: straight line, ease out, 32 -> 16 px */
      float f = (float)t / LK_QF_FLY, ez = 1.0f - (1.0f - f) * (1.0f - f);
      int S = (int)(32.0f - 16.0f * ez + 0.5f), x0 = (int)(lk_qf_sx[s] + (tx - lk_qf_sx[s]) * ez + 0.5f), y0 = (int)(lk_qf_sy[s] + (ty - lk_qf_sy[s]) * ez + 0.5f), i;
      if (S > 0 && line >= y0 && line < y0 + S && lk_qr_ok[id]) { int j = (line - y0) * 32 / S;
        for (i = 0; i < S; i++) { int v = lk_qr_raw[id][j][i * 32 / S]; x = x0 + i; if (v && x >= 0 && x < Wp) r[x] = lk_qr_col(v) | 0xFF000000u; } }
    } else if (lk_qf_mode[s] == 1 && t < LK_QF_FLY + LK_QF_POP) {   /* arrived: a white ring around the icon fades out */
      int al = (int)(230 * (LK_QF_FLY + LK_QF_POP - t) / LK_QF_POP), cx2 = 2 * tx + 15, cy2 = 2 * ty + 15, dy2 = 2 * line - cy2;
      for (x = tx - 4; x <= tx + 19; x++) { int dx2 = 2 * x - cx2, d = dx2 * dx2 + dy2 * dy2; if (x >= 0 && x < Wp && d >= 4 * 10 * 10 && d <= 4 * 12 * 12) r[x] = lk_qf_mix(0xFFFFFFu, r[x], al); }
    } else if (lk_qf_mode[s] == 2 && t < LK_QF_FADE) {   /* cleared: the old icon fades out in place */
      int al = (int)(255 * (LK_QF_FADE - t) / LK_QF_FADE), j = line - ty;
      if (j >= 0 && j < 16 && lk_q_have[id]) for (x = 0; x < 16; x++) if (lk_q_mask[id][j * 16 + x] && tx + x >= 0 && tx + x < Wp) r[tx + x] = lk_qf_mix(lk_q_px[id][j * 16 + x], r[tx + x], al);
    } else lk_qf_on[s] = 0;
  }
}
'''
    s = s[:k] + module + s[k:]
    open(p, "w").write(s)
    print("vdp_render.c patched: " + VER)

p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER in s:
    print("func_table.c already patched: " + VER)
else:
    s = rep(s, "static void lk_h_rpr(void) {", "extern void lk_qf_start(int s, int id, int col, int row); extern void lk_qf_fade(int s, int id);   /* " + VER + " (vdp_render.c) */\nstatic void lk_h_rpr(void) {", "lk_h_rpr")
    s = rep(s, "        else if (lk_quick_slot_get(slot) == id) { lk_quick_slot_set(slot, -1); lk_snd(LK_SND_MOVE); }",
            "        else if (lk_quick_slot_get(slot) == id) { lk_qf_fade(slot, id); lk_quick_slot_set(slot, -1); lk_snd(LK_SND_MOVE); }   /* " + VER + ": the old icon fades out */", "clear")
    s = rep(s, "            lk_quick_slot_set(slot, id);\n", "            lk_quick_slot_set(slot, id);\n            lk_qf_start(slot, id, (int)bus_read16(0xFF2C0Au), (int)(bus_read16(0xFF2C06u) >> 2));   /* " + VER + ": the icon flies from its list cell into the button */\n", "assign")
    open(p, "w").write(s)
    print("func_table.c patched: " + VER)

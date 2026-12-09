#!/usr/bin/env python3
"""OWN ROOMS, feasibility probe (LK_OWNROOM v1, 2026-12-09, docs/ROOM_EDITOR_PLAN.md 'Room editor in the Mod Workshop' step 1; user: room
editor in the Mod Workshop, own rooms painted from the element library).  Test switch only, nothing changes without it (Off = bit exact).
LANDSTALKER_OWNROOM=<file.lkroom> (written by tools/ownroom_export.py from a roomkit room file + the player's ROM): whenever the game loads
the file's CARRIER room, the own room replaces it:
 * height map: LoadRoom_SetPlayerZ $002896 (called by LoadRoomPath $002824 after the map is built, it reads the height map under Nigel)
   is wrapped; right before it runs the file's 74 x 74 height map words go into g_HeightMap $FFD192 and the FG / BG block arrays
   ($FF7C02 / $FFA6CA) are cleared, so collision, falls, stairs and Nigel's start height are the own room's;
 * picture: the own renderer (patch_own.py, per pixel) shows the file's picture (image coordinates U / V of the own renderer) wherever no
   figure and no window (HUD / text box) pixel is drawn; outside the picture black.  v1: figures are always in front (no occlusion yet),
   no fades of the own picture, no light (test with Lighting Off), the carrier's figures stay (not cleared yet).
Put Nigel in with the test aid LANDSTALKER_WARP=<carrier>:<X>.08,<Y>.08 (game cell = file cell + 12, tile decimal, sub-tile hex like the coordinate overlay; the game prints the start cell so).
Needs patch_own.py first.  Idempotent.  usage: patch_ownroom.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_OWNROOM v1"
p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER in s:
    print("vdp_render.c already patched:", VER); sys.exit(0)
fn = "static void lk_own_row(PIXEL_OUT_T *row, int w, int line) {\n"
assert s.count(fn) == 1, "vdp_render.c: run patch_own.py first (lk_own_row not found)"
module = r'''/* ---- LK_OWNROOM v1: own rooms, feasibility probe (tools/patch_ownroom.py, docs/ROOM_EDITOR_PLAN.md) ---- */
typedef void (*lk_or_fn_t)(void); extern void func_table_register(uint32_t m68k_addr, lk_or_fn_t func); extern lk_or_fn_t func_table_lookup(uint32_t m68k_addr);
static int lk_or_state = -1, lk_or_carrier = -1, lk_or_active, lk_or_W, lk_or_H, lk_or_U0, lk_or_V0, lk_or_sx, lk_or_sy, lk_or_sh;
static uint16_t lk_or_hm[74 * 74], *lk_or_pic;   /* picture: 9 bit GPGX colour (B << 6 | G << 3 | R), 0xFFFF = nothing */
static lk_or_fn_t lk_or_setz;
static int lk_or_rw(const uint8_t *d) { return (d[0] << 8) | d[1]; }
static void lk_or_load(void) {   /* once: read the .lkroom file */
  const char *fnm = getenv("LANDSTALKER_OWNROOM");   /* test switch: own room file (tools/ownroom_export.py) that replaces its carrier room while loaded; unset = the game is unchanged */
  FILE *f; long n; uint8_t *d; int i, W, H;
  lk_or_state = 0;
  if (!fnm || !*fnm) return;
  f = fopen(fnm, "rb"); if (!f) { fprintf(stderr, "ownroom: cannot open %s\n", fnm); return; }
  fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); d = (uint8_t *)malloc((size_t)n);
  if (!d || fread(d, 1, (size_t)n, f) != (size_t)n) { fclose(f); free(d); fprintf(stderr, "ownroom: read error %s\n", fnm); return; }
  fclose(f);
  if (n < 20 || memcmp(d, "LKRM", 4) || lk_or_rw(d + 4) != 1) { free(d); fprintf(stderr, "ownroom: %s is not a version 1 own room file\n", fnm); return; }
  lk_or_carrier = lk_or_rw(d + 6); W = lk_or_rw(d + 8); H = lk_or_rw(d + 10); lk_or_U0 = (int16_t)lk_or_rw(d + 12); lk_or_V0 = (int16_t)lk_or_rw(d + 14);
  lk_or_sx = d[16]; lk_or_sy = d[17]; lk_or_sh = d[18];
  if (n < 20 + 2L * 74 * 74 + 6L * W * H) { free(d); fprintf(stderr, "ownroom: %s is too short\n", fnm); return; }
  for (i = 0; i < 74 * 74; i++) lk_or_hm[i] = (uint16_t)lk_or_rw(d + 20 + 2 * i);
  lk_or_pic = (uint16_t *)malloc(sizeof(uint16_t) * (size_t)W * (size_t)H);
  if (!lk_or_pic) { free(d); return; }
  { const uint8_t *rgb = d + 20 + 2 * 74 * 74, *cm = rgb + 3L * W * H;
    for (i = 0; i < W * H; i++) { int r = (rgb[3 * i] + 18) / 36, g = (rgb[3 * i + 1] + 18) / 36, b = (rgb[3 * i + 2] + 18) / 36; int none = cm[3 * i] == 255 && cm[3 * i + 1] == 255 && !(r | g | b);
      lk_or_pic[i] = none ? 0xFFFF : (uint16_t)((b > 7 ? 7 : b) << 6 | (g > 7 ? 7 : g) << 3 | (r > 7 ? 7 : r)); } }
  free(d); lk_or_W = W; lk_or_H = H; lk_or_state = 1;
  printf("ownroom: %s loaded: carrier room %d, picture %d x %d at U %d V %d, start cell %d,%d height %d (game cell %d.08,%d.08 as the coordinate overlay / LANDSTALKER_WARP write it)\n", fnm, lk_or_carrier, W, H, lk_or_U0, lk_or_V0, lk_or_sx, lk_or_sy, lk_or_sh, lk_or_sx + 12, lk_or_sy + 12);
  fflush(stdout);
}
static void lk_or_apply(void) {   /* the carrier room was just built: put the own room in */
  int i, room = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205);
  lk_or_active = 0;
  if (lk_or_state != 1 || room != lk_or_carrier) return;
  for (i = 0; i < 74 * 74; i++) { bus_write8(0xFFD192u + 2u * (uint32_t)i, (uint8_t)(lk_or_hm[i] >> 8)); bus_write8(0xFFD193u + 2u * (uint32_t)i, (uint8_t)lk_or_hm[i]); }
  for (i = 0; i < 2 * 74 * 74; i++) { bus_write8(0xFF7C02u + (uint32_t)i, 0); bus_write8(0xFFA6CAu + (uint32_t)i, 0); }
  lk_or_active = 1;
  printf("ownroom: frame %ld: carrier room %d loaded, own height map in place\n", platform_frame_number(), room); fflush(stdout);
}
static void lk_or_hook_setz(void) { lk_or_apply(); lk_or_setz(); }   /* pre-hook: nothing runs after the original (LESSONS 29) */
static void lk_or_frame(int rm) {   /* line 0 of every drawn frame */
  if (lk_or_state < 0) { lk_or_load(); if (lk_or_state == 1) { lk_or_setz = func_table_lookup(0x002896u); if (lk_or_setz) func_table_register(0x002896u, lk_or_hook_setz); else { fprintf(stderr, "ownroom: LoadRoom_SetPlayerZ not found\n"); lk_or_state = 0; } } }
  if (lk_or_active && rm != lk_or_carrier) lk_or_active = 0;
}
static int lk_or_px(int U, int V) {   /* -1 = black (outside / nothing), else 9 bit colour */
  int i = U - lk_or_U0, j = V - lk_or_V0, c;
  if (i < 0 || j < 0 || i >= lk_or_W || j >= lk_or_H) return -1;
  c = lk_or_pic[j * lk_or_W + i]; return c == 0xFFFF ? -1 : c;
}
'''
s = s.replace(fn, module + fn, 1)
a = "      cam0 = US(0xFF1200); cam2 = US(0xFF1202); rm = UW(0xFF1204);\n"
assert s.count(a) == 1, "vdp_render.c: own renderer camera line changed"
s = s.replace(a, a + "      lk_or_frame(rm);   /* LK_OWNROOM v1 */\n", 1)
b = "      lk_o_shok[i] = (!black"
assert s.count(b) == 1, "vdp_render.c: own renderer pixel loop changed"
hook = ("      if (lk_or_active && rm == lk_or_carrier && !black && !margin && src != 1 && src != 4) {   /* LK_OWNROOM v1: the own room's picture (figures and windows stay in front) */\n"
        "        int oc = lk_or_px(ubase + x - lk_sm_sxn, vbase - lk_sm_syn); col = oc < 0 ? pixel_lut[1][0] : pixel_lut[1][oc]; src = oc < 0 ? 0 : 3; }\n")
s = s.replace(b, hook + b, 1)
open(p, "w").write(s)
print("vdp_render.c patched:", VER)

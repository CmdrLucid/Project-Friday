#!/usr/bin/env python3
"""CLASSIC / REMAKE (WIP) on the title screen (LK_TPICK v1, user 2026-12-23: 'wo jetzt Project Friday steht, eine Auswahl zwischen Classic und Remake', '(WIP)' behind Remake).
While the final title screen runs (WaitForStartGame $039988) and the 3D remake is on this computer, the line PROJECT FRIDAY becomes two words; left / right picks (the game's arrow and its cursor sound $42), START goes on:
  CLASSIC   the game as always
  REMAKE    the program ends the normal way (battery save written) and becomes remake/start_remake.sh, which shows the four slots of the remake; leaving it there starts this program again with the same command line
Without the remake (every release: no remake/start_remake.sh beside the game, or no Godot) nothing changes: PROJECT FRIDAY, START.  The wait loop is then our own copy of the original one (same calls, same time-out).
Needs patch_overlay.py and patch_titlesub.py.  Idempotent.  usage: patch_titlepick.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]; VER = "LK_TPICK v4"

p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c"); s = open(p).read()
if VER not in s:
    a = "static void lk_brand_row(PIXEL_OUT_T *row, int width) {\n"; assert s.count(a) == 1, "vdp_render.c: run patch_overlay.py first"
    module = r'''/* ---- LK_TPICK v4: Classic / Remake (WIP) in place of PROJECT FRIDAY (tools/patch_titlepick.py) ----
   user 2026-12-23: 'gern simpler Schriftzug und mit dem Auswahlpfeil der Classic Version, auch mit dem Sound': the words are the game's own text font, the arrow its prompt arrow, both read from the ROM by the game side */
extern int lk_tpick_have(void);   /* the remake is on this computer (func_table.c) */
int lk_tp_sel = -1, lk_tp_frame;  /* -1 = nothing picked yet, 0 = classic, 1 = remake; frame counter of the title loop (the arrow blinks) */
uint8 lk_tp_text[2][16][160]; int lk_tp_w[2]; uint8 lk_tp_arrow[16][16];
#define LK_TP_H 16
static void lk_tp_row(PIXEL_OUT_T *r, int y, int Wp) {
  int k, x, x0 = (Wp - lk_tp_w[0] - lk_tp_w[1] - 68) / 2 + 20;
  for (k = 0; k < 2; k++) {
    /* LK_TPICK v3 / v4: nothing picked yet = BOTH words breathe (grey <-> white, 64 pictures), no arrow: it comes only once left or right was pressed (user 2026-12-25: 'nur blinken lassen ohne Pfeil') */
    int none = lk_tp_sel < 0, t = lk_tp_frame & 63, tri = t < 32 ? t : 63 - t; uint32 c = (uint32)(0x92 + 0x5C * tri / 31), pul = 0xFF000000u | c << 16 | c << 8 | (c + 8 > 255 ? 255 : c + 8);
    for (x = 0; x < lk_tp_w[k]; x++) if (lk_tp_text[k][y][x]) r[x0 + x] = (r[x0 + x] & 0xFF000000u) | (k == lk_tp_sel ? 0xFFEEEEEEu : none ? (pul & 0x00FFFFFFu) : 0xFF92929Au);
    /* LK_TPICK v2: the arrow's ink (rows 6..14 of RightArrowGfx) sits 4 up: its middle on row 6, the middle of the words (capitals 0..10, small letters 4..10); was 5 too low (user 2026-12-25) */
    if (k == lk_tp_sel && !(lk_tp_frame & 0x10)) for (x = 0; x < 16; x++) if (y + 4 < 16 && lk_tp_arrow[y + 4][x]) r[x0 - 20 + x] = (r[x0 - 20 + x] & 0xFF000000u) | 0xFFEEEEEEu;
    x0 += lk_tp_w[k] + 48;
  }
}
'''
    s = s.replace(a, module + a, 1)
    b = "  if (Wp < 320 || width < Wp + 2 * ox) return;\n  r = row + ox; x0 = (Wp - LK_BR_W) / 2;\n"; assert s.count(b) == 1
    s = s.replace(b, "  if (Wp < 320 || width < Wp + 2 * ox) return;\n  if (lk_tpick_have()) { lk_tp_row(row + ox, y, Wp); return; }   /* LK_TPICK v1 */\n  r = row + ox; x0 = (Wp - LK_BR_W) / 2;\n", 1)
    open(p, "w").write(s); print("vdp_render.c patched:", VER)

p = os.path.join(root, "src/func_table.c"); s = open(p).read()
if VER not in s:
    a = "static void lk_h_title(void) { lk_brand_on = 1; lk_o_title(); lk_brand_on = 0; }"; assert s.count(a) == 1, "func_table.c: run patch_overlay.py first"
    module = r'''/* ---- LK_TPICK v4: Classic / Remake (WIP) on the title screen (tools/patch_titlepick.py) ---- */
#ifndef _WIN32
#include <fcntl.h>
#endif
#include <unistd.h>   /* _exit (mingw has it too) */
extern void platform_request_quit(void);
static int lk_tp_prev; static char lk_tp_script[1024]; static char lk_tp_cmd[8192]; static long lk_tp_ncmd; static int lk_tp_go, lk_tp_wait;
#define LK_TP_EXIT 11   /* LK_TPICK v4: exit code 'the remake was picked' for a starter that waits (firstrun.py run_game, Windows and Linux alike) */
static void lk_tp_exec(void) {   /* the very last thing of the program: it becomes the starter of the remake; its arguments = our own command line, to come back with */
  char *v[64]; int n = 0; long i = 0; static int once;
  if (once || !lk_tp_go) return;
  once = 1;
  if (lk_tp_wait) { fflush(NULL); _exit(LK_TP_EXIT); }
#ifndef _WIN32
  v[n++] = (char *)"/bin/bash"; v[n++] = lk_tp_script;
  while (i < lk_tp_ncmd && n < 63) { v[n++] = lk_tp_cmd + i; i += (long)strlen(lk_tp_cmd + i) + 1; }
  v[n] = NULL; fflush(NULL); execv(v[0], v); perror("title: remake/start_remake.sh");
#else
  (void)v; (void)n; (void)i;
#endif
}
__attribute__((constructor)) static void lk_tp_init(void) { atexit(lk_tp_exec); }   /* registered first = runs last, after everything that still has to be written */
int lk_tpick_have(void) {
  static int have = -1;
  if (have < 0) {
    { const char *w = getenv("LANDSTALKER_REMAKE_WAIT"), *o = getenv("LANDSTALKER_REMAKE_START"); lk_tp_wait = w && *w == '1' && !(o && !strcmp(o, "0")); }   /* LANDSTALKER_REMAKE_WAIT=1 = the program that started the game waits for it and starts the remake itself when it ends with code 11 (set by firstrun.py when the package holds the remake) */
    have = lk_tp_wait;
#ifndef _WIN32
    if (!have)
    { const char *e = getenv("LANDSTALKER_REMAKE_START"), *h = getenv("HOME"), *g = getenv("LANDSTALKER_GODOT"); char god[1024]; int f;   /* LANDSTALKER_REMAKE_START = path of the starter of the 3D remake (default ../remake/start_remake.sh), 0 = title screen without the choice; LANDSTALKER_GODOT = the Godot program (default ~/.local/bin/godot) */
      snprintf(lk_tp_script, sizeof lk_tp_script, "%s", e && *e ? e : "../remake/start_remake.sh"); snprintf(god, sizeof god, "%s", g && *g ? g : ""); if (!*god) snprintf(god, sizeof god, "%s/.local/bin/godot", h ? h : "");
      if (strcmp(lk_tp_script, "0") && access(lk_tp_script, R_OK) == 0 && access(god, X_OK) == 0 && (f = open("/proc/self/cmdline", O_RDONLY)) >= 0) { lk_tp_ncmd = (long)read(f, lk_tp_cmd, sizeof lk_tp_cmd - 1); close(f); have = lk_tp_ncmd > 0; } }
#endif
  }
  return have;
}
extern int lk_tp_sel, lk_tp_frame, lk_tp_w[2]; extern unsigned char lk_tp_text[2][16][160], lk_tp_arrow[16][16];
static void lk_tp_words(void) {   /* the two words in the game's text font (MainFont: 15 rows of a word per letter, 12 pixels; codes: A..Z 11.., a..z 37.., brackets 78 / 79), the arrow = RightArrowGfx $0249B4 */
  static const char *t[2] = { "Classic", "Remake (WIP)" }; static int done; int k, i, r, c;
  uint32_t font = ((uint32_t)bus_read16(0x022E84u) << 16) | bus_read16(0x022E86u);
  if (done) return;
  done = 1;
  for (k = 0; k < 2; k++) { int x = 0;
    for (i = 0; t[k][i]; i++) { char ch = t[k][i]; int code = ch >= 'A' && ch <= 'Z' ? 11 + ch - 'A' : ch >= 'a' && ch <= 'z' ? 37 + ch - 'a' : -1, w = 0;
      if (ch == ' ') { x += 6; continue; }
      if (code < 0) code = ch == '(' ? 78 : 79;
      for (r = 0; r < 15; r++) { unsigned v = bus_read16(font + 30u * (uint32_t)code + 2u * (uint32_t)r); for (c = 0; c < 12; c++) if (v & (0x8000u >> c)) { if (x + c < 160) lk_tp_text[k][r][x + c] = 1; if (c + 1 > w) w = c + 1; } }
      x += w + 1; }
    lk_tp_w[k] = x; }
  for (r = 0; r < 16; r++) for (c = 0; c < 16; c++) { int tile = (c >> 3) * 2 + (r >> 3), b = bus_read8(0x0249B4u + 32u * (uint32_t)tile + 4u * (uint32_t)(r & 7) + (uint32_t)((c & 7) >> 1)); lk_tp_arrow[r][c] = (unsigned char)((c & 1 ? b : b >> 4) & 15); }
}
static void lk_tpick_loop(void) {   /* WaitForStartGame $039988 again, with left / right and the cursor sound: first until no button is held, then until START; 3600 pictures without one = the demo (carry clear) */
  int n = 3600, start = 0, first = 1;
  lk_tp_words(); lk_tp_prev = 0xFF;
  lk_tp_sel = -1;       /* LK_TPICK v2: nothing picked, no arrow: CLASSIC or REMAKE has to be chosen on purpose before START goes on (user 2026-12-25: 'klicke haeufig versehentlich auf Classic') */
  while (n-- > 0) { int s, d;
    lk_call(0x00033Eu);   /* j_UpdateControllerInputs */
    s = bus_read8(0xFF0F8Eu); d = s & ~lk_tp_prev; lk_tp_prev = s;
    if (first) { if (s & 0xF0) { lk_call(0x000272u); continue; } first = 0; }
    if ((s & 0x80) && lk_tp_sel >= 0) { start = 1; break; }
    if (((d & 4) && lk_tp_sel != 0) || ((d & 8) && lk_tp_sel != 1)) { lk_tp_sel = (d & 4) ? 0 : 1; lk_tp_frame = 0; n = 3600; lk_snd(LK_SND_MOVE); }      /* left = CLASSIC, right = REMAKE */
    lk_tp_frame++;
    lk_call(0x000272u);   /* j_WaitUntilVBlank */
  }
  if (start && lk_tp_sel == 1) lk_snd(LK_SND_SELECT);
  g_m68k.flag_C = (uint8_t)start; func_table_rts();
}
static void lk_tpick_go(void) {   /* the title loop has ended: by START with REMAKE picked? */
  if (lk_tpick_have() && lk_tp_sel == 1 && (bus_read8(0xFF0F8Eu) & 0x80)) { lk_tp_go = 1; platform_request_quit(); }
}
'''
    s = s.replace(a, module + "static void lk_h_title(void) { lk_brand_on = 1; if (lk_tpick_have()) lk_tpick_loop(); else lk_o_title(); lk_brand_on = 0; lk_tpick_go(); }   /* " + VER + " */", 1)
    open(p, "w").write(s); print("func_table.c patched:", VER)

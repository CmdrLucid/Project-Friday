#!/usr/bin/env python3
"""LK_GL5PRE v1 (2026-11-30, user: 'im schwarzen Bild vorbereiten'): the GPU light of a NEW ROOM is prepared during the BLACK frames of a room change.

Before: the own renderer and the light took the new room in its first visible frame; the visible light blocks without data (Mercator 631: 104) were computed
during the fade-in, 7 per frame = 15 frames of 30..36 ms.
Measured (rec_20261129_1043, changes to 631 and 31): WarpToRoom $00620E -> LoadRoomPath $002824 -> InitVDPAndFadeIn $008E9C -> InitBlocks $0090C4, which builds
the planes in 12 steps with one WaitUntilVBlank $000B5E each = 12 black frames.  The block table $FF5C02, both layers $FF7C02 / $FFA6CA, the height map $FFD192,
the camera $FF1200 and the tile animation state $FF1134 have their final values before InitBlocks starts (RAM dumps, both changes).

Now: in the first black frame with InitBlocks on the call stack the room's layers + light world are built once (with the first Day / Night sun step, the clock
itself is put back), then the renderer's room number is put back: the picture decision, the camera votes and the normal room load in the first visible frame
stay as they were.  Every InitBlocks frame the present computes up to LANDSTALKER_GL5_PRECAP (10) visible light blocks; nothing is drawn.
The first lit frame compares both layers with the prepared ones: different = the light world is rebuilt as before.
Only with the GPU light on, the VBlank RAM snapshot (lk_o_vbmode), no HD picture and no seamless transition.  The emulation is not touched.
LK_GL5FADERING v1 (2026-11-30): no look-ahead ring blocks while FadeInFromDarkness $008EB4 runs (LANDSTALKER_GL5_FADERING=1 = old).
LK_LPSPLIT v1 (2026-11-30, user: 'muss ja nicht alles im selben schwarzen Bild passieren'): the light world (24 ms in Mercator) in 3 stages, one per black
frame, from InitVDPAndFadeIn $008E9C on; the GPU blocks start after the last stage (LANDSTALKER_GL5_PRESPLIT=0 = old).
LANDSTALKER_GL5_PRE=0 = old behaviour.  Run after patch_gpucomp.py.  Idempotent."""
import os, sys

VER = "LK_GL5PRE v1"


def rep(s, old, new, what):
    assert s.count(old) == 1, "%s: anchor found %d times" % (what, s.count(old))
    return s.replace(old, new)


STEP_HELP = r'''/* LK_GL5PRE v1 (tools/patch_lightpre.py): light world prepared in the black frames of a room change */
#define LK_LP_NST 3   /* LK_LPSPLIT v1: stages of lk_lt_newroom_s */
static int lk_lp_stage = -1; static int lk_lp_room = -1, lk_lp_go, lk_lp_newrm = -1, lk_lp_keep, lk_lp_u, lk_lp_v; static uint32_t lk_lp_sig;
static uint32_t lk_lp_mapsig(void) { uint32_t h = 2166136261u; int x, y; for (y = 0; y < 152; y++) for (x = 0; x < 304; x++) { h = (h ^ lk_o_pa[y][x]) * 16777619u; h = (h ^ lk_o_pb[y][x]) * 16777619u; } return h; }
'''

PRE = r'''/* LK_GL5PRE v1 (tools/patch_lightpre.py) */
static int lk_lp_split(void) { static int v = -1; if (v < 0) { const char *e = getenv("LANDSTALKER_GL5_PRESPLIT"); v = !(e && *e == '0'); } return v; }   /* LK_LPSPLIT v1: 0 = the light world in one black frame, from InitBlocks on (old) */
static int lk_lp_inblocks(void) { int i, d = func_table_depth(); for (i = 0; i < d; i++) { uint32_t f = func_table_stack(d - 1 - i); if (f == 0x0090C4u || (f == 0x008E9Cu && lk_lp_split())) return 1; } return 0; }   /* InitBlocks $0090C4; LK_LPSPLIT v1: from InitVDPAndFadeIn $008E9C on (LoadRoomPath has returned, about 2 black frames earlier) */
static void lk_lp_frame(int rm, int cam0, int cam2) {   /* line 0 of a frame with the display off */
  static int en = -1, dbg; static long last = -9; long fr = platform_frame_number(); int first;
  if (en < 0) { const char *e = getenv("LANDSTALKER_GL5_PRE"), *t = getenv("LANDSTALKER_GL5_TIME"); en = !(e && *e == '0'); dbg = t && atoi(t) > 1; }   /* LK_GL5PRE v1: 0 = the new room's light starts in its first visible frame (old) */
  if (!en || rm < 0 || rm > 815 || lk_sm_state || lk_hd_n || !lk_o_vbmode || !lk_vb_n || lk_lt_frame < 0 || !lk_lt_get() || !lk_gl_lighton() || !lk_lp_inblocks()) return;
  first = fr != last + 1 || rm != lk_lp_newrm; last = fr;
  if (first || lk_lp_stage >= 0) { int keep = lk_o_room, x, y, st0; const uint8 *ksp = lk_o_sp; static uint32_t h;   /* LK_LPSPLIT v1: one stage of the light world per black frame */
    struct timespec t0; double t1; clock_gettime(CLOCK_MONOTONIC, &t0);
    lk_o_sp = lk_o_r;
    if (first) { lk_lp_stage = -1; lk_lp_room = -1; lk_lp_newrm = rm; lk_o_room_load(rm); lk_o_layers(); h = 2166136261u;
      for (y = 0; y < 74; y++) for (x = 0; x < 74; x++) h = (h ^ (uint32_t)UW(0xFFD192 + 148 * y + 2 * x)) * 16777619u;   /* the key of lk_lt_step */
      if (rm != lk_lt_room || h != lk_lt_hash) { lk_lp_stage = 0; lk_lt_room = -2; } }   /* not valid until the last stage: a lit frame before that builds everything itself */
    else lk_o_room = rm;
    t1 = lk_sm_ms_since(&t0); st0 = lk_lp_stage;
    while (lk_lp_stage >= 0) { lk_lt_newroom_s(lk_lp_stage++);
      if (lk_lp_stage >= LK_LP_NST) { lk_lp_stage = -1; lk_lt_room = rm; lk_lt_hash = h; lk_lt_retry = 12;
        if (lk_dn_get() && lk_lt_sun && lk_dn_fast <= 0 && lk_dn_scrub == 0.0 && lk_dn_t >= 0.0) { double t = lk_dn_t; lk_dn_frame(fr, 1); lk_dn_t = t; } }   /* the sun step the first lit frame would start; that frame moves the clock itself */
      if (lk_lp_split()) break; }
    if (dbg && st0 >= 0) printf("gl5pre: frame %ld room %d stage %d%s: load + layers %.1f, light world %.1f ms\n", fr, rm, st0, lk_lp_stage < 0 ? " (last) light world prepared" : "", t1, lk_sm_ms_since(&t0) - t1);
    if (lk_lp_stage < 0) { lk_lp_room = rm; lk_lp_sig = lk_lp_mapsig(); }
    lk_o_room = keep; lk_o_sp = ksp;
    if (lk_lp_stage >= 0) return; }   /* the GPU blocks start when the light world is complete */
  lk_lp_u = 1184 - (cam2 - cam0 + 160) - lk_wide_e; lk_lp_v = ((cam0 + cam2) >> 1) - 104; lk_lp_go = 1; }
int lk_lp_begin(int *u, int *v) { if (!lk_lp_go) return 0; lk_lp_go = 0; lk_lp_keep = lk_o_room; lk_o_room = lk_lp_newrm; *u = lk_lp_u; *v = lk_lp_v; return 1; }   /* the GPU world and its keys read lk_o_room */
void lk_lp_end(void) { lk_o_room = lk_lp_keep; }
'''

PASS = r'''/* LK_GL5PRE v1 (tools/patch_lightpre.py): light blocks of the new room in its black frames; nothing is drawn */
static void lk_lp_pass(void) {
  extern int lk_lp_begin(int *u, int *v); extern void lk_lp_end(void); extern uint32_t lk_gl_row[224]; extern long lk_gl_rowfr[224], lk_gl_capfr; extern int lk_gl_w;
  static float fu[64], lp[96 * 4], lc[96 * 4], lf[96 * 4], fg[16 * 4], fa[16 * 4]; static int iu[32], pc = -1; static uint32_t bt[38 * 76], bl0[38 * 76], bl1[38 * 76];
  lkGLint tb[19], fb0 = 0; int u, v, i, x, y;
  if (!lk_lp_begin(&u, &v)) return;
  if (pc < 0) { const char *e = getenv("LANDSTALKER_GL5_PRECAP"); pc = e ? atoi(e) : 10; if (pc < 1) pc = 1; if (pc > 96) pc = 96; }   /* LK_GL5PRE v1: visible light blocks per black frame */
  if (lk_glt_st == 1 && lk_g5_st == 1 && lk_gl_w >= 1 && lk_g5_realon()) {
    for (i = 0; i < 224; i++) { lk_gl_row[i] = ((uint32_t)(uint16_t)(int16_t)u) | ((uint32_t)(uint16_t)(int16_t)(v + i) << 16); lk_gl_rowfr[i] = -5; }
    lk_gl_capfr = -5;   /* no real frame number: the light pass of this present stays off */
    if (lk_gl_frame(-4, fu, iu, lp, lc, lf, fg, fa)) {
      for (i = 0; i < 19; i++) { lk_glActiveTexture(0x84C0 + i); lk_glGetIntegerv(0x8069, &tb[i]); }
      lk_glGetIntegerv(0x8CA6, &fb0);
      Uint64 c0 = SDL_GetPerformanceCounter(), c1; lk_g5_prep();
      for (y = 0; y < 38; y++) for (x = 0; x < 76; x++) { bt[y * 76 + x] = lk_g5_bt[y][x]; bl0[y * 76 + x] = lk_g5_l0[y][x]; bl1[y * 76 + x] = lk_g5_l1[y][x]; }
      lk_g5_lf = lf; lk_lp_cap = pc; lk_g5_real(0, 0, 0, 0, lp, lc, bt, bl0, bl1); lk_lp_cap = 0; c1 = SDL_GetPerformanceCounter();
      if (lk_g5_tdbg > 1) printf("gl5pre: frame %ld pass %.1f ms (CPU side)\n", platform_frame_number(), (double)(c1 - c0) * 1e3 / (double)SDL_GetPerformanceFrequency());
      lk_glBindFramebuffer(0x8D40, (lkGLuint)fb0);
      for (i = 18; i >= 0; i--) { lk_glActiveTexture(0x84C0 + i); lk_glBindTexture(0x0DE1, (lkGLuint)tb[i]); } } }
  lk_lp_end(); }
'''


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else ".deps/genrecomp"
    p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c"); s = open(p).read()
    if VER in s: print("vdp_render.c already patched:", VER)
    else:
        # the layer part of lk_o_build becomes its own function
        a = "static void lk_o_build(void) {"
        i = s.index(a); b0 = s.index("  /* tiles + animation */\n", i); end = "   /* LK_GLUNPAINT v1: painted furniture shadows off under the GPU light (tools/patch_gpulight.py) */\n"
        b1 = s.index(end, b0) + len(end); body = s[b0:b1]
        assert s.count(a) == 1 and "lk_om_apply();" in body and "lk_gl_unpaint();" in body and "lk_o_sprites(" not in body, "lk_o_build layout changed"
        s = s[:i] + "static void lk_o_layers(void) {   /* %s: tiles, tile animation and both layers of the room */\n  int x, y, k;\n" % VER + body + "}\n" + s[i:b0] + "  lk_o_layers(); (void)x; (void)y; (void)k;\n" + s[b1:]
        # LK_LPSPLIT v1: lk_lt_newroom as 3 stages (only top level statement borders; what crosses them is static, x / y / k are loop counters)
        a = "static void lk_lt_newroom(void) {"; i = s.index(a + "   /* (v8 MT"); j = s.index("\n}\n", i) + 3; f = s[i:j]
        for old, new in ((a, "static void lk_lt_newroom_s(int stage) {"),
                         ("  int x, y, k; static uint8 seen[152][304];\n", "  int x, y, k; static uint8 seen[152][304];\n  switch (stage) { case 0:   /* LK_LPSPLIT v1: heights, water, objects' heights, flames */\n"),
                         ('  { const char *e = getenv("LANDSTALKER_LT_THINRAY");', '  break; case 1:   /* LK_LPSPLIT v1: thin columns, trees / bushes / room model */\n  { const char *e = getenv("LANDSTALKER_LT_THINRAY");'),
                         ("  lk_lt_nfl = lk_lt_nl;   /* LK_DAYNIGHT v3:", "  break; case 2:   /* LK_LPSPLIT v1: window / door lights, key light, shafts, particles */\n  lk_lt_nfl = lk_lt_nl;   /* LK_DAYNIGHT v3:")):
            f = rep(f, old, new, "lk_lt_newroom stage")
        assert "return;" not in f and f.endswith("\n}\n"), "lk_lt_newroom: a return would skip a stage"
        f = f[:-2] + "  }\n}\nstatic void lk_lt_newroom(void) { int q; for (q = 0; q < 3; q++) lk_lt_newroom_s(q); }   /* LK_LPSPLIT v1 */\n"
        s = s[:i] + f + s[j:]
        a = "static void lk_lt_step(void) {"
        s = rep(s, a, STEP_HELP + a, "lk_lt_step")
        a = "  if (lk_o_room != lk_lt_room || h != lk_lt_hash) { lk_lt_room = lk_o_room;"
        s = rep(s, a, '  if (lk_lp_room >= 0) { if (lk_o_room == lk_lp_room && lk_o_room == lk_lt_room && lk_lp_mapsig() != lk_lp_sig) { if (getenv("LANDSTALKER_GL5_TIME")) printf("gl5pre: frame %ld room %d the map changed since, rebuilt\\n", fr, lk_o_room); lk_lt_room = -2; } lk_lp_room = -1; } lk_lp_stage = -1;   /* ' + VER + " */\n" + a, "room change test")
        a = "void lk_gl_unpaint(void) {"
        s = rep(s, a, PRE + a, "lk_gl_unpaint")
        a = "else if (!(LK_REG(1) & 0x40)) { fr_done = 0; lk_o_why = 4; }"
        s = rep(s, a, "else if (!(LK_REG(1) & 0x40)) { fr_done = 0; lk_o_why = 4; lk_lp_frame(rm, cam0, cam2); }", "display off")
        open(p, "w").write(s); print("patched vdp_render.c:", VER)
    p = os.path.join(root, "src/platform_sdl.c"); s = open(p).read()
    if VER in s: print("platform_sdl.c already patched:", VER); return
    a = "static void lk_g5_real(int u0,"
    s = rep(s, a, "static int lk_lp_cap;   /* %s: > 0 = black frame of a room change, only the visible blocks, this many */\n" % VER + a, "lk_g5_real")
    a = "    cap = pass < 2 ? lk_g5_vc : base + lk_g5_rc;"
    s = rep(s, a, "    if (lk_lp_cap > 0) { if (pass >= 2) break; lk_g5_vc = lk_lp_cap; }   /* %s */\n" % VER +
            '    if (pass >= 2) { static int fr2 = -1; extern int lk_fadein_on(void); if (fr2 < 0) { const char *e = getenv("LANDSTALKER_GL5_FADERING"); fr2 = e && atoi(e) != 0; }   /* LK_GL5FADERING v1: 1 = look-ahead ring blocks also during a room fade-in (old) */\n'
            '      if (!fr2 && lk_fadein_on()) break; }   /* LK_GL5FADERING v1: nobody walks during the fade-in, the ring (not visible) waits until it is over: it made the fade frames late and drained the sound queue */\n' + a, "block budget")
    a = "static int lk_gpu_present(const uint8_t *fb,"
    s = rep(s, a, PASS + a, "lk_gpu_present")
    a = "  lk_gc_pass();   /* LK_GPUCOMP"
    s = rep(s, a, "  lk_lp_pass();   /* %s */\n" % VER + a, "present call")
    open(p, "w").write(s); print("patched platform_sdl.c:", VER)


main()

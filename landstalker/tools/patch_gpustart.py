#!/usr/bin/env python3
"""LK_GPUSTART v1 (2026-11-30): which graphics card, and the GPU light set up at the start instead of in the first lit frame.

1. WINDOWS, two graphics chips (user: a Windows player reports stutter in Mercator): the exe exports NvOptimusEnablement = 1 and
   AmdPowerXpressRequestHighPerformance = 1, the documented way to ask the NVIDIA / AMD driver for the fast card.  It is a request: the per-app setting in
   Windows / the driver panel can still decide otherwise, and it changes nothing on a PC with one card.  Not proven to be the cause of the report.
2. One console line 'gpu: vendor | renderer | OpenGL version' when the GPU path starts, so a report can say which card was used.
3. First lit frame after loading a save: 188..192 ms (rec_20261130_0714 frame 390, 3 of 3 runs, warm shader cache).  patch_shaderwarm.py deletes its programs
   after compiling them, the real initialisations (light, block pass + model buffer + sword shadow map, bounce, composition) ran in that frame.
   Now they run once in the first present (before the SEGA logo), inside lk_gpu_present's saved GL state; only with Lighting On (else on first use as before).
   LANDSTALKER_GPUSTART=0 = old (point 3 only).
Run after patch_shaderwarm.py (needs patch_lightpre.py).  Idempotent."""
import os, sys

VER = "LK_GPUSTART v1"

EXPORTS = r'''#ifdef _WIN32   /* LK_GPUSTART v1: ask for the fast graphics card on PCs with two (read by the NVIDIA / AMD driver from the exe's export table) */
__declspec(dllexport) unsigned long NvOptimusEnablement = 1;
__declspec(dllexport) int AmdPowerXpressRequestHighPerformance = 1;
#endif
'''

INIT = r'''/* LK_GPUSTART v1 (tools/patch_gpustart.py) */
static void lk_gst_first(void) {   /* first present, SDL's GL state is saved */
  extern int lk_lt_get(void); extern int lk_bl_get(void); static int done; lkGLint tb[19], fb0 = 0, pr = 0, vp[4]; int i; Uint64 t0; const char *e;
  if (done) return; done = 1;
  { const unsigned char *(*gs)(lkGLenum) = 0; const char *a, *b, *c; *(void **)&gs = lk_gpu_fn("glGetString");
    if (gs) { a = (const char *)gs(0x1F00); b = (const char *)gs(0x1F01); c = (const char *)gs(0x1F02); printf("gpu: %s | %s | OpenGL %s\n", a ? a : "?", b ? b : "?", c ? c : "?"); fflush(stdout); } }
  e = getenv("LANDSTALKER_GPUSTART");   /* LK_GPUSTART v1: 0 = the GPU light is set up in the first lit frame (old) */
  if ((e && *e == '0') || !lk_lt_get()) return;
  t0 = SDL_GetPerformanceCounter();
  for (i = 0; i < 19; i++) { lk_glActiveTexture(0x84C0 + i); lk_glGetIntegerv(0x8069, &tb[i]); }
  lk_glGetIntegerv(0x8CA6, &fb0); lk_glGetIntegerv(0x8B8D, &pr); lk_glGetIntegerv(0x0BA2, vp); lk_glActiveTexture(0x84C0);
  if (lk_gc_st == 0) lk_gc_st = lk_gc_init();
  if (lk_glt_st == 0) lk_glt_st = lk_glt_init();
  if (lk_glt_st > 0 && lk_g5_st == 0) lk_g5_st = lk_g5_init();
  if (lk_glt_st > 0 && lk_gb_st == 0) lk_gb_st = lk_gb_init();   /* 2026-12-05: always (the bounce program is also the post pass for the sword glow, fireflies, figures, sprint blend; with Bounce Light off by default it was compiled after the file select: 0.8 + 0.5 s frames with a cold cache) */
  lk_glBindFramebuffer(0x8D40, (lkGLuint)fb0); lk_glUseProgram((lkGLuint)pr); lk_glViewport(vp[0], vp[1], vp[2], vp[3]);
  for (i = 18; i >= 0; i--) { lk_glActiveTexture(0x84C0 + i); lk_glBindTexture(0x0DE1, (lkGLuint)tb[i]); }
  printf("gpustart: light set up in %.0f ms (light %d, blocks %d, bounce %d, composition %d)\n", (double)(SDL_GetPerformanceCounter() - t0) * 1e3 / (double)SDL_GetPerformanceFrequency(), lk_glt_st, lk_g5_st, lk_gb_st, lk_gc_st); }
'''


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else ".deps/genrecomp"
    p = os.path.join(root, "src/platform_sdl.c"); s = open(p).read()
    if VER in s: print("platform_sdl.c already patched:", VER); return
    assert "LK_SHWARM v1" in s and "LK_GL5PRE v1" in s, "platform_sdl.c: run patch_shaderwarm.py / patch_lightpre.py first"
    for a, b, what in (("static SDL_AudioDeviceID s_audio_dev = 0;\n", None, "globals"),
                       ("static int lk_gpu_present(const uint8_t *fb,", INIT, "lk_gpu_present"),
                       ("  lk_lp_pass();   /* LK_GL5PRE v1 */\n", "  lk_gst_first();   /* %s */\n" % VER, "present call")):
        assert s.count(a) == 1, "platform_sdl.c: %s anchor found %d times" % (what, s.count(a))
        s = s.replace(a, a + EXPORTS if b is None else b + a)
    open(p, "w").write(s); print("patched platform_sdl.c:", VER)


main()

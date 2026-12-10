#!/usr/bin/env python3
"""Options > Display > RetroArch Shader (2026-12-10, user: 'koennten wir RetroArch Shader kompatibel machen?' -> 'zielen eher auf die Slang-Shader').
RetroArch slang presets (*.slangp, the libretro slang-shaders collection) run on the picture through librashader (SnowflakePowered/librashader, MPL-2.0,
loaded at run time from the game folder: librashader.so / librashader.dll; not linked, the game runs without it).
Feasibility test 2026-12-10 (docs/DEBUGGING.md 'RetroArch shaders'): SDL's OpenGL renderer gives a 4.6 compatibility context on the Deck, librashader's GL
runtime works inside it; 1280 x 800 per frame: crt-easymode 0.9 ms, crt-geom 2.1, crt-royale 2.9, crt-guest-advanced 4.2, crt-lottes 6.1.
How: lk_gpu_present (tools/patch_gpu.py) hands the 1x picture (sw x 224) to lk_rs_draw before its own shader; when a preset is chosen and its chain
is ready, the picture goes (flipped to GL's bottom-up order) into an own texture of exactly sw x 224, the chain renders into an own texture of the
destination size, a framebuffer blit puts it into the destination rectangle; every GL state librashader may touch is saved and restored (SDL caches its
state: a texture / sampler / VAO / framebuffer / clear colour / blend change it does not know about breaks SDL's next draws).
The preset replaces our filters (Filter / xBR / sub-pixel scroll) while it is on; light, widescreen, overlays (map, OSD, menus) stay.
Presets: <mods folder>/shaders (the Mods folder of the Mod Workshop, modlayer.py makes it), searched recursively (sorted by path, up to 4000);
env LANDSTALKER_SHADERS=dir wins. The choice (path relative to that folder) is kept in ~/.landstalker_rashader; env LANDSTALKER_RASHADER=path|0 wins.
No shader cache on disk (filter_chain_gl_opt_t.disable_cache: librashader would write ~/.cache/librashader; rule: nothing outside our folders).
GPU only: GPU Filters off or no OpenGL = the row does nothing.  A preset that fails (parse / compile) is reported once on the console and skipped
(our own filters) until another preset is chosen.  Option id 70 after xBR.
Needs patch_gpu.py (LK_GPU v3), patch_xbr.py (id 69 rows), patch_modws.py (lk_ws_mods_path).  Idempotent.  usage: patch_rashader.py .deps/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_RASHADER v1"


def rep(s, old, new, what):
    assert s.count(old) == 1, ("anchor not found once: " + what, old[:90], s.count(old))
    return s.replace(old, new)


MODULE = r'''
/* ---- LK_RASHADER v1: RetroArch slang presets through librashader (tools/patch_rashader.py) ---- */
#include <dirent.h>
#include <sys/stat.h>
typedef struct { unsigned handle, format, width, height; } lk_rs_img;   /* libra_image_gl_t */
typedef struct { size_t version; uint16_t glsl_version; uint8_t use_dsa, force_no_mipmaps, disable_cache; } lk_rs_copt;   /* filter_chain_gl_opt_t (API version 2) */
typedef void *lk_rs_err;
static lk_rs_err (*lk_rs_preset_create)(const char *, void **); static lk_rs_err (*lk_rs_preset_free)(void **);
static lk_rs_err (*lk_rs_chain_create)(void **, const void *(*)(const char *), const lk_rs_copt *, void **);
static lk_rs_err (*lk_rs_chain_frame)(void **, size_t, lk_rs_img, lk_rs_img, const void *, const float *, const void *);
static lk_rs_err (*lk_rs_chain_free)(void **); static int32_t (*lk_rs_err_write)(lk_rs_err, char **); static int32_t (*lk_rs_err_free)(lk_rs_err *);
static int32_t (*lk_rs_err_free_str)(char **); static size_t (*lk_rs_abi)(void);
static void *lk_rs_lib; static int lk_rs_libst;   /* 0 not tried, 1 loaded, -1 missing */
static char lk_rs_dir[1000]; static char **lk_rs_list; static int lk_rs_n; static Uint32 lk_rs_scan_t; static int lk_rs_scanned;
static char lk_rs_cur[1000]; static int lk_rs_curok = -1;   /* chosen preset (relative path; "" = Off) */
static char lk_rs_live[1000]; static void *lk_rs_chain; static int lk_rs_bad;   /* the preset whose chain exists / failed */
static unsigned lk_rs_tin, lk_rs_tout, lk_rs_fbo; static int lk_rs_iw, lk_rs_ow, lk_rs_oh; static uint32_t *lk_rs_flip; static size_t lk_rs_frame;
const char *lk_ws_mods_path(void);
static const void *lk_rs_gl(const char *n) { return SDL_GL_GetProcAddress(n); }
static int lk_rs_load(void) {
  char p[1100]; const char *e = getenv("LANDSTALKER_RASHADER_LIB");   /* test aid: path of librashader.so / .dll (default: next to the game, then the system's) */
#ifdef _WIN32
  const char *nm = "librashader.dll";
#else
  const char *nm = "librashader.so";
#endif
  if (lk_rs_libst) return lk_rs_libst > 0;
  lk_rs_libst = -1;
  if (e && *e) lk_rs_lib = SDL_LoadObject(e);
  if (!lk_rs_lib) { char *b = SDL_GetBasePath(); snprintf(p, sizeof p, "%s%s", b ? b : "./", nm); if (b) SDL_free(b); lk_rs_lib = SDL_LoadObject(p); }
  if (!lk_rs_lib) lk_rs_lib = SDL_LoadObject(nm);
  if (!lk_rs_lib) { printf("rashader: %s not found (RetroArch shaders off)\n", nm); return 0; }
#define LK_RS_FN(v, n) if (!(*(void **)&v = SDL_LoadFunction(lk_rs_lib, n))) { printf("rashader: %s missing\n", n); return 0; }
  LK_RS_FN(lk_rs_preset_create, "libra_preset_create") LK_RS_FN(lk_rs_preset_free, "libra_preset_free") LK_RS_FN(lk_rs_chain_create, "libra_gl_filter_chain_create")
  LK_RS_FN(lk_rs_chain_frame, "libra_gl_filter_chain_frame") LK_RS_FN(lk_rs_chain_free, "libra_gl_filter_chain_free") LK_RS_FN(lk_rs_err_write, "libra_error_write")
  LK_RS_FN(lk_rs_err_free, "libra_error_free") LK_RS_FN(lk_rs_err_free_str, "libra_error_free_string") LK_RS_FN(lk_rs_abi, "libra_instance_abi_version")
#undef LK_RS_FN
  if (lk_rs_abi() != 2) { printf("rashader: librashader ABI %u, expected 2 (RetroArch shaders off)\n", (unsigned)lk_rs_abi()); return 0; }
  lk_rs_libst = 1; return 1; }
static void lk_rs_report(lk_rs_err e, const char *what) { char *m = NULL; if (!e) return; if (lk_rs_err_write(e, &m) == 0 && m) { printf("rashader: %s: %s\n", what, m); lk_rs_err_free_str(&m); } else printf("rashader: %s failed\n", what); lk_rs_err_free(&e); }
static int lk_rs_cmp(const void *a, const void *b) { return SDL_strcasecmp(*(char *const *)a, *(char *const *)b); }
static void lk_rs_walk(const char *rel, int depth) {
  char d[1100]; DIR *dp; struct dirent *de;
  snprintf(d, sizeof d, "%s%s%s", lk_rs_dir, *rel ? "/" : "", rel);
  if (depth > 6 || !(dp = opendir(d))) return;
  while ((de = readdir(dp)) && lk_rs_n < 4000) {
    char r[1000], f[1100]; struct stat st; size_t L = strlen(de->d_name);
    if (de->d_name[0] == '.') continue;
    snprintf(r, sizeof r, "%s%s%s", rel, *rel ? "/" : "", de->d_name); snprintf(f, sizeof f, "%s/%s", lk_rs_dir, r);
    if (stat(f, &st)) continue;
    if (S_ISDIR(st.st_mode)) lk_rs_walk(r, depth + 1);
    else if (L > 7 && !SDL_strcasecmp(de->d_name + L - 7, ".slangp")) { char **nl = (char **)realloc(lk_rs_list, sizeof *nl * (size_t)(lk_rs_n + 1)); if (!nl) break; lk_rs_list = nl; lk_rs_list[lk_rs_n++] = SDL_strdup(r); }
  }
  closedir(dp); }
static void lk_rs_scan(void) {   /* the preset list; again when the Options menu asks after a pause of 3 s (a new visit: files may have been added) */
  Uint32 now = SDL_GetTicks(); int i;
  if (lk_rs_scanned && now - lk_rs_scan_t < 3000) { lk_rs_scan_t = now; return; }
  lk_rs_scanned = 1; lk_rs_scan_t = now;
  for (i = 0; i < lk_rs_n; i++) SDL_free(lk_rs_list[i]); lk_rs_n = 0;
  { const char *e = getenv("LANDSTALKER_SHADERS"), *m;   /* the folder of the RetroArch presets (default <mods folder>/shaders) */
    if (e && *e) snprintf(lk_rs_dir, sizeof lk_rs_dir, "%s", e);
    else if ((m = lk_ws_mods_path()) && *m) snprintf(lk_rs_dir, sizeof lk_rs_dir, "%s/shaders", m);
    else { char *b = SDL_GetBasePath(); snprintf(lk_rs_dir, sizeof lk_rs_dir, "%sshaders", b ? b : "./"); if (b) SDL_free(b); } }
  lk_rs_walk("", 0);
  if (lk_rs_n > 1) qsort(lk_rs_list, (size_t)lk_rs_n, sizeof *lk_rs_list, lk_rs_cmp); }
static void lk_rs_cfg(void) {
  if (lk_rs_curok >= 0) return;
  { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_RASHADER"); char pth[600]; FILE *f; lk_rs_cur[0] = 0;
    snprintf(pth, sizeof pth, "%s/.landstalker_rashader", h ? h : "."); f = fopen(pth, "r");
    if (f) { if (fgets(lk_rs_cur, sizeof lk_rs_cur, f)) lk_rs_cur[strcspn(lk_rs_cur, "\r\n")] = 0; fclose(f); }
    if (e) snprintf(lk_rs_cur, sizeof lk_rs_cur, "%s", strcmp(e, "0") ? e : "");   /* LANDSTALKER_RASHADER=preset (relative to the shaders folder or absolute) | 0 = off */
    lk_rs_curok = 1; } }
static void lk_rs_save(void) { const char *h = getenv("HOME"); char pth[600]; FILE *f; snprintf(pth, sizeof pth, "%s/.landstalker_rashader", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%s\n", lk_rs_cur); fclose(f); } }
int lk_rs_count(void) { lk_rs_scan(); return 1 + (lk_rs_load() ? lk_rs_n : 0); }
int lk_rs_get(void) { int i; lk_rs_cfg(); lk_rs_scan(); if (!lk_rs_cur[0]) return 0; for (i = 0; i < lk_rs_n; i++) if (!strcmp(lk_rs_list[i], lk_rs_cur)) return i + 1; return 0; }
void lk_rs_step(void) { int n = lk_rs_count(), v = lk_rs_get(); v = (v + 1) % (n > 0 ? n : 1); snprintf(lk_rs_cur, sizeof lk_rs_cur, "%s", v ? lk_rs_list[v - 1] : ""); lk_rs_save(); }
const char *lk_rs_name(int v) {   /* the value column: the preset's file name without .slangp, at most 12 letters (the value column ends at the window edge) */
  static char b[24]; const char *s, *t; size_t L;
  if (v <= 0 || v > lk_rs_n) return "Off";
  s = lk_rs_list[v - 1]; t = strrchr(s, '/'); t = t ? t + 1 : s; L = strlen(t) - 7; if (L > 12) L = 12;
  memcpy(b, t, L); b[L] = 0; return b; }
static int lk_rs_draw(const uint8_t *fb, int sw, const lk_rect *r, int oh) {   /* 1 = the destination rectangle is drawn */
  lkGLint dfb = 0, rfb = 0, vao = 0, ebo = 0, act = 0, tex[16], smp[16], bsr, bdr, bsa, bda, beq, bea, packal; lkGLfloat cc[4]; lkGLboolean cull, dep, srgb, blend; int i, y; lk_rs_err e;
  static void (*glGenFB)(lkGLsizei, lkGLuint *); static void (*glBindFB)(lkGLenum, lkGLuint); static void (*glFBTex)(lkGLenum, lkGLenum, lkGLenum, lkGLuint, lkGLint);
  static void (*glBlitFB)(lkGLint, lkGLint, lkGLint, lkGLint, lkGLint, lkGLint, lkGLint, lkGLint, unsigned, lkGLenum); static void (*glBindVA)(lkGLuint); static void (*glBindSmp)(lkGLuint, lkGLuint);
  static void (*glClearCol)(lkGLfloat, lkGLfloat, lkGLfloat, lkGLfloat); static void (*glBlendFS)(lkGLenum, lkGLenum, lkGLenum, lkGLenum); static void (*glBlendES)(lkGLenum, lkGLenum); static void (*glDelTex)(lkGLsizei, const lkGLuint *);
  static int fnok;
  lk_rs_cfg();
  if (!lk_rs_cur[0]) { if (lk_rs_chain) { lk_rs_chain_free(&lk_rs_chain); lk_rs_chain = NULL; lk_rs_live[0] = 0; } return 0; }
  if (lk_rs_bad && !strcmp(lk_rs_live, lk_rs_cur)) return 0;
  if (!lk_rs_load()) return 0;
  if (!fnok) {
#define LK_RS_GL(v, n) if (!(*(void **)&v = SDL_GL_GetProcAddress(n))) { printf("rashader: GL %s missing\n", n); fnok = -1; return 0; }
    LK_RS_GL(glGenFB, "glGenFramebuffers") LK_RS_GL(glBindFB, "glBindFramebuffer") LK_RS_GL(glFBTex, "glFramebufferTexture2D") LK_RS_GL(glBlitFB, "glBlitFramebuffer")
    LK_RS_GL(glBindVA, "glBindVertexArray") LK_RS_GL(glBindSmp, "glBindSampler") LK_RS_GL(glClearCol, "glClearColor") LK_RS_GL(glBlendFS, "glBlendFuncSeparate")
    LK_RS_GL(glBlendES, "glBlendEquationSeparate") LK_RS_GL(glDelTex, "glDeleteTextures")
#undef LK_RS_GL
    fnok = 1; }
  if (fnok < 0) return 0;
  /* save what librashader may change (the caller saves program, viewport, scissor, blend on / off, units 0 / 1, arrays, unpack) */
  lk_glGetIntegerv(0x8CA6, &dfb); lk_glGetIntegerv(0x8CAA, &rfb); lk_glGetIntegerv(0x85B5, &vao); lk_glGetIntegerv(0x8895, &ebo); lk_glGetIntegerv(0x84E0, &act);
  for (i = 0; i < 16; i++) { lk_glActiveTexture(0x84C0 + i); lk_glGetIntegerv(0x8069, &tex[i]); lk_glGetIntegerv(0x8919, &smp[i]); }
  lk_glActiveTexture(0x84C0);
  lk_glGetFloatv(0x0C22, cc); lk_glGetIntegerv(0x80C9, &bsr); lk_glGetIntegerv(0x80C8, &bdr); lk_glGetIntegerv(0x80CB, &bsa); lk_glGetIntegerv(0x80CA, &bda);
  lk_glGetIntegerv(0x8009, &beq); lk_glGetIntegerv(0x883D, &bea); lk_glGetIntegerv(0x0D05, &packal);
  cull = lk_glIsEnabled(0x0B44); dep = lk_glIsEnabled(0x0B71); srgb = lk_glIsEnabled(0x8DB9); blend = lk_glIsEnabled(0x0BE2);
  if (strcmp(lk_rs_live, lk_rs_cur)) {   /* a new preset: build its chain (a few ms .. 3 s, once) */
    char full[2100]; void *pr = NULL; lk_rs_copt o; Uint32 t0 = SDL_GetTicks();
    if (lk_rs_chain) { lk_rs_chain_free(&lk_rs_chain); lk_rs_chain = NULL; }
    snprintf(lk_rs_live, sizeof lk_rs_live, "%s", lk_rs_cur); lk_rs_bad = 0;
    if (lk_rs_cur[0] == '/' || (lk_rs_cur[0] && lk_rs_cur[1] == ':')) snprintf(full, sizeof full, "%s", lk_rs_cur); else { lk_rs_scan(); snprintf(full, sizeof full, "%s/%s", lk_rs_dir, lk_rs_cur); }
    memset(&o, 0, sizeof o); o.version = 2; o.disable_cache = 1;
    if ((e = lk_rs_preset_create(full, &pr))) { lk_rs_report(e, full); lk_rs_bad = 1; }
    else { if ((e = lk_rs_chain_create(&pr, lk_rs_gl, &o, &lk_rs_chain))) { lk_rs_report(e, full); lk_rs_bad = 1; lk_rs_chain = NULL; } if (pr) lk_rs_preset_free(&pr); }
    if (!lk_rs_bad) printf("rashader: %s ready (%u ms)\n", lk_rs_cur, (unsigned)(SDL_GetTicks() - t0));
    lk_rs_frame = 0; }
  if (!lk_rs_bad && lk_rs_chain) {
    if (!lk_rs_tin) { lk_glGenTextures(1, &lk_rs_tin); lk_glGenTextures(1, &lk_rs_tout); glGenFB(1, &lk_rs_fbo); }
    lk_glActiveTexture(0x84C0);
    if (lk_rs_iw != sw) { lk_rs_iw = sw; lk_glBindTexture(0x0DE1, lk_rs_tin); lk_glTexImage2D(0x0DE1, 0, 0x8058, sw, 224, 0, 0x80E1, 0x1401, 0);
      lk_glTexParameteri(0x0DE1, 0x2801, 0x2600); lk_glTexParameteri(0x0DE1, 0x2800, 0x2600); lk_glTexParameteri(0x0DE1, 0x813D, 0);   /* MAX_LEVEL 0: librashader samples with mip filters (black picture otherwise) */
      free(lk_rs_flip); lk_rs_flip = (uint32_t *)malloc((size_t)sw * 224 * 4); }
    if (lk_rs_ow != r->w || lk_rs_oh != r->h) { lk_rs_ow = r->w; lk_rs_oh = r->h; lk_glBindTexture(0x0DE1, lk_rs_tout); lk_glTexImage2D(0x0DE1, 0, 0x8058, r->w, r->h, 0, 0x1908, 0x1401, 0);
      lk_glTexParameteri(0x0DE1, 0x2801, 0x2600); lk_glTexParameteri(0x0DE1, 0x2800, 0x2600); lk_glTexParameteri(0x0DE1, 0x813D, 0); }
    if (lk_rs_flip) {
      for (y = 0; y < 224; y++) memcpy(lk_rs_flip + (size_t)y * sw, fb + (size_t)(223 - y) * sw * 4, (size_t)sw * 4);   /* GL order: bottom row first (LUT images / bezels of the presets are loaded that way) */
      lk_glBindTexture(0x0DE1, lk_rs_tin); lk_glTexSubImage2D(0x0DE1, 0, 0, 0, sw, 224, 0x80E1, 0x1401, lk_rs_flip);
      { lk_rs_img in = { lk_rs_tin, 0x8058, (unsigned)sw, 224 }, out = { lk_rs_tout, 0x8058, (unsigned)r->w, (unsigned)r->h };
        if ((e = lk_rs_chain_frame(&lk_rs_chain, lk_rs_frame++, in, out, NULL, NULL, NULL))) { lk_rs_report(e, "frame"); lk_rs_bad = 1; } }
      if (!lk_rs_bad) {
        glBindFB(0x8CA8, lk_rs_fbo); glFBTex(0x8CA8, 0x8CE0, 0x0DE1, lk_rs_tout, 0); glBindFB(0x8CA9, (lkGLuint)dfb); lk_glDisable(0x0C11);
        glBlitFB(0, 0, r->w, r->h, r->x, oh - r->y - r->h, r->x + r->w, oh - r->y, 0x4000, 0x2600); } } }
  /* restore */
  glBindFB(0x8CA8, (lkGLuint)rfb); glBindFB(0x8CA9, (lkGLuint)dfb); glBindVA((lkGLuint)vao); lk_glBindBuffer(0x8893, (lkGLuint)ebo);
  for (i = 15; i >= 0; i--) { lk_glActiveTexture(0x84C0 + i); lk_glBindTexture(0x0DE1, (lkGLuint)tex[i]); glBindSmp((lkGLuint)i, (lkGLuint)smp[i]); }
  lk_glActiveTexture((lkGLenum)act);
  glClearCol(cc[0], cc[1], cc[2], cc[3]); glBlendFS((lkGLenum)bsr, (lkGLenum)bdr, (lkGLenum)bsa, (lkGLenum)bda); glBlendES((lkGLenum)beq, (lkGLenum)bea); lk_glPixelStorei(0x0D05, packal);
  if (cull) lk_glEnable(0x0B44); else lk_glDisable(0x0B44); if (dep) lk_glEnable(0x0B71); else lk_glDisable(0x0B71); if (srgb) lk_glEnable(0x8DB9); else lk_glDisable(0x8DB9);
  if (blend) lk_glEnable(0x0BE2); else lk_glDisable(0x0BE2);
  (void)glDelTex; return !lk_rs_bad && lk_rs_chain; }
'''

p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
if VER in s:
    print("platform_sdl.c already patched: " + VER)
else:
    assert "LK_GPU v3" in s and "LK_XBR v1" in s, "platform_sdl.c: patch_gpu.py / patch_xbr.py first"
    a = "static long lk_gpu_frames;\n"
    s = rep(s, a, MODULE + a, "platform_sdl.c module")
    # the RetroArch chain draws instead of our shader (the state save / restore of lk_gpu_present around it stays)
    a = "  lk_glUseProgram(lk_gpu_prog);\n  exact = "
    s = rep(s, a, "  if (lk_rs_draw(fb, sw, r, oh)) goto lk_rs_done;   /* " + VER + " */\n" + a, "platform_sdl.c rs hook")
    a = "lk_glActiveTexture(0x84C0);   /* LK_SSHARP2 v1: restore units 2 / 3 */\n"
    s = rep(s, a, a + "  lk_rs_done:;   /* " + VER + ": the presented-picture test aid below works for both */\n", "platform_sdl.c rs label")
    a = "extern int lk_xbr_get(void); extern void lk_xbr_step(void);"
    s = rep(s, a, a + " extern int lk_rs_get(void); extern void lk_rs_step(void);   /* " + VER + " */", "platform_sdl.c extern")
    s = rep(s, "case 69: return lk_xbr_get();", "case 69: return lk_xbr_get(); case 70: return lk_rs_get();", "platform_sdl.c get")
    s = rep(s, "case 69: lk_xbr_step(); break;", "case 69: lk_xbr_step(); break; case 70: lk_rs_step(); break;", "platform_sdl.c step")
    # the mods folder (P line of modws.dat) for <mods>/shaders
    a = "static void lk_ws_load_data(void) {"
    i = s.index(a); j = s.index("\n}\n", i) + 3
    s = s[:j] + "const char *lk_ws_mods_path(void) { lk_ws_load_data(); return lk_ws_modsdir; }   /* " + VER + ": <mods>/shaders */\n" + s[j:]
    open(p, "w").write(s)
    print("platform_sdl.c patched: " + VER)

p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER in s:
    print("func_table.c already patched: " + VER)
else:
    assert "LK_XBR v1" in s, "func_table.c: run patch_xbr.py first"
    s = rep(s, "static const char *lk_id_name[70] = {", "static const char *lk_id_name[71] = {", "func_table.c lk_id_name size")
    s = rep(s, '"Auto Key Doors", "xBR" };', '"Auto Key Doors", "xBR", "RetroArch Shader" };   /* 70: ' + VER + ' */', "func_table.c lk_id_name")
    s = rep(s, 'case 69: return "Smooth pixel edges (GPU Filters)";', 'case 69: return "Smooth pixel edges (GPU Filters)"; case 70: return "Slang shader from Mods/shaders";', "func_table.c help")
    s = rep(s, "static const int lk_ids_video[9] = { 0, 1, 67, 4, 2, 69, 5, 55, 3 };", "static const int lk_ids_video[10] = { 0, 1, 67, 4, 2, 69, 70, 5, 55, 3 };   /* " + VER + ": + RetroArch Shader after xBR */", "func_table.c lk_ids_video")
    s = rep(s, "= { 10, 9, 12, 5, 6, 9, 3, 20, 4 };", "= { 10, 10, 12, 5, 6, 9, 3, 20, 4 };   /* " + VER + ": Display + RetroArch Shader */", "func_table.c lk_pg_cnt")
    a = "    if (id == 0) return wide[v & 3];\n"
    s = rep(s, a, "    if (id == 70) { extern const char *lk_rs_name(int); return lk_rs_name(v); }   /* " + VER + " */\n" + a, "func_table.c value")
    a = "if (id == 37) return lk_lang_count() > 1 ? lk_lang_count() : 1; return (id >= 0"
    s = rep(s, a, "if (id == 70) { extern int lk_rs_count(void); return lk_rs_count(); } " + a, "func_table.c count")
    open(p, "w").write(s)
    print("func_table.c patched: " + VER)

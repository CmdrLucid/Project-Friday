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
HERE = os.path.dirname(os.path.abspath(__file__))
VER = "LK_RASHADER v2"   # v2 (2026-12-10, user: own SHADER bar in the fine font): Options > Shader (root row) opens tools/rashader/panel.c; Filter / xBR / De-Dither / RetroArch rows leave the Display page; preset parameters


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
static char lk_rs_cur[1000], lk_rs_last[1000]; static int lk_rs_curok = -1;   /* lk_rs_last: the preset to switch on again (2026-12-10: On / Off row; line 2 of ~/.landstalker_rashader) */   /* chosen preset (relative path; "" = Off) */
static char lk_rs_live[1000]; static int lk_rs_bad;   /* the preset whose chain exists / failed */
typedef struct { char name[64], desc[160]; float init, min, max, step, val; } lk_rs_param_t;   /* v2: the live preset's parameters (libra_preset_param_t copied) */
static lk_rs_param_t lk_rs_p[600]; static int lk_rs_np; static Uint32 lk_rs_hold;   /* hold: a preset chosen in the bar is built only when the choice rests 350 ms */
typedef struct { const char *name, *description; float initial, minimum, maximum, step; } lk_rs_lparam;
typedef struct { const lk_rs_lparam *parameters; uint64_t length; } lk_rs_lplist;
static lk_rs_err (*lk_rs_get_params)(void *const *, lk_rs_lplist *); static lk_rs_err (*lk_rs_free_params)(lk_rs_lplist); static lk_rs_err (*lk_rs_set_param)(void **, const char *, float); static lk_rs_err (*lk_rs_get_param)(void **, const char *, float *); static lk_rs_err (*lk_rs_preset_getp)(void **, const char *, float *);
typedef struct { char *preset, *name; float v; } lk_rs_saved_t; static lk_rs_saved_t *lk_rs_sv; static int lk_rs_nsv, lk_rs_svload; static char lk_rs_svpath[1100];
static unsigned lk_rs_tin, lk_rs_tout, lk_rs_fbo; static int lk_rs_iw, lk_rs_ow, lk_rs_oh; static size_t lk_rs_frame;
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
  *(void **)&lk_rs_get_params = SDL_LoadFunction(lk_rs_lib, "libra_preset_get_runtime_params"); *(void **)&lk_rs_free_params = SDL_LoadFunction(lk_rs_lib, "libra_preset_free_runtime_params"); *(void **)&lk_rs_set_param = SDL_LoadFunction(lk_rs_lib, "libra_gl_filter_chain_set_param"); *(void **)&lk_rs_get_param = SDL_LoadFunction(lk_rs_lib, "libra_gl_filter_chain_get_param"); *(void **)&lk_rs_preset_getp = SDL_LoadFunction(lk_rs_lib, "libra_preset_get_param");   /* v2 (no parameters without them) */
  if (lk_rs_abi() != 2) { printf("rashader: librashader ABI %u, expected 2 (RetroArch shaders off)\n", (unsigned)lk_rs_abi()); return 0; }
  lk_rs_libst = 1; return 1; }
static void lk_rs_params_load(void) {   /* <shaders>/Project-Friday-params.txt: preset TAB parameter TAB value (only values that differ from the preset's own) */
  char l[1400]; FILE *f; if (lk_rs_svload) return; lk_rs_svload = 1; snprintf(lk_rs_svpath, sizeof lk_rs_svpath, "%s/Project-Friday-params.txt", lk_rs_dir);
  if (!(f = fopen(lk_rs_svpath, "r"))) return;
  while (fgets(l, sizeof l, f)) { char *a = l, *b = strchr(a, '\t'), *c; lk_rs_saved_t *n; if (!b) continue; *b++ = 0; if (!(c = strchr(b, '\t'))) continue; *c++ = 0;
    if (!(n = (lk_rs_saved_t *)realloc(lk_rs_sv, sizeof *n * (size_t)(lk_rs_nsv + 1)))) break; lk_rs_sv = n; lk_rs_sv[lk_rs_nsv].preset = SDL_strdup(a); lk_rs_sv[lk_rs_nsv].name = SDL_strdup(b); lk_rs_sv[lk_rs_nsv].v = (float)atof(c); lk_rs_nsv++; }
  fclose(f); }
static int lk_rs_saved_find(const char *pre, const char *name) { int i; for (i = 0; i < lk_rs_nsv; i++) if (!strcmp(lk_rs_sv[i].preset, pre) && !strcmp(lk_rs_sv[i].name, name)) return i; return -1; }
static int lk_rs_svdirty;
static void lk_rs_params_save(void) { FILE *f; int i; if (!lk_rs_svdirty || !lk_rs_svpath[0]) return; lk_rs_svdirty = 0; if (!(f = fopen(lk_rs_svpath, "w"))) { printf("rashader: cannot write %s\n", lk_rs_svpath); return; }
  for (i = 0; i < lk_rs_nsv; i++) if (lk_rs_sv[i].preset[0]) fprintf(f, "%s\t%s\t%.6g\n", lk_rs_sv[i].preset, lk_rs_sv[i].name, lk_rs_sv[i].v); fclose(f); }
static void *lk_rs_chain;
static void lk_rs_param_set(int i, float v) {   /* the bar changed parameter i of the live preset: into the chain at once, remembered for the preset */
  int k; if (i < 0 || i >= lk_rs_np) return; lk_rs_p[i].val = v;
  if (lk_rs_chain && lk_rs_set_param) { extern void lk_rs_report_ext(lk_rs_err e, const char *what); lk_rs_report_ext(lk_rs_set_param(&lk_rs_chain, lk_rs_p[i].name, v), lk_rs_p[i].name); }   /* (errors were ignored: 'UnknownShaderParameter', 2026-12-10) */
  k = lk_rs_saved_find(lk_rs_live, lk_rs_p[i].name);
  if (v == lk_rs_p[i].init) { if (k >= 0) lk_rs_sv[k].preset[0] = 0; }
  else if (k >= 0) lk_rs_sv[k].v = v;
  else { lk_rs_saved_t *n = (lk_rs_saved_t *)realloc(lk_rs_sv, sizeof *n * (size_t)(lk_rs_nsv + 1)); if (n) { lk_rs_sv = n; lk_rs_sv[lk_rs_nsv].preset = SDL_strdup(lk_rs_live); lk_rs_sv[lk_rs_nsv].name = SDL_strdup(lk_rs_p[i].name); lk_rs_sv[lk_rs_nsv].v = v; lk_rs_nsv++; } }
  lk_rs_svdirty = 1; }
void lk_rs_report_ext(lk_rs_err e, const char *what);
static int lk_rs_lists(const char *path, const char *name, int depth) {   /* 1 = the preset file (or one it #references) sets 'name = ...' */
  FILE *f = fopen(path, "r"); char l[2048]; size_t n = strlen(name); int hit = 0; if (!f) return 0;
  while (!hit && fgets(l, sizeof l, f)) { char *t = l; while (*t == ' ' || *t == '\t') t++;
    if (!strncmp(t, name, n) && (t[n] == ' ' || t[n] == '\t' || t[n] == '=')) { char *e = t + n; while (*e == ' ' || *e == '\t') e++; if (*e == '=') hit = 1; }
    else if (!strncmp(t, "#reference", 10) && depth < 6) { char *a = strchr(t, '"'), *b = a ? strchr(a + 1, '"') : NULL, rp[2100];
      if (a && b) { *b = 0; if (a[1] == '/' || (a[1] && a[2] == ':')) snprintf(rp, sizeof rp, "%s", a + 1); else { const char *sl = strrchr(path, '/'); int dl = sl ? (int)(sl - path) : 0; snprintf(rp, sizeof rp, "%.*s/%s", dl, path, a + 1); }
        hit = lk_rs_lists(rp, name, depth + 1); } } }
  fclose(f); return hit; }
static void lk_rs_report(lk_rs_err e, const char *what) { char *m = NULL; if (!e) return; if (lk_rs_err_write(e, &m) == 0 && m) { printf("rashader: %s: %s\n", what, m); lk_rs_err_free_str(&m); } else printf("rashader: %s failed\n", what); lk_rs_err_free(&e); }
void lk_rs_report_ext(lk_rs_err e, const char *what) { lk_rs_report(e, what); }
static int lk_rs_cmp(const void *a, const void *b) {   /* folder first, then the file name: a folder's presets stay together (sub-folders sorted between them split a folder in the bar's list) */
  const char *x = *(char *const *)a, *y = *(char *const *)b, *sx = strrchr(x, '/'), *sy = strrchr(y, '/'); size_t lx = sx ? (size_t)(sx - x) : 0, ly = sy ? (size_t)(sy - y) : 0; int c;
  { char fx[1000], fy[1000]; memcpy(fx, x, lx < 999 ? lx : 999); fx[lx < 999 ? lx : 999] = 0; memcpy(fy, y, ly < 999 ? ly : 999); fy[ly < 999 ? ly : 999] = 0; c = SDL_strcasecmp(fx, fy); }
  return c ? c : SDL_strcasecmp(sx ? sx + 1 : x, sy ? sy + 1 : y); }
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
  lk_rs_walk("", 0); lk_rs_params_save(); lk_rs_svload = 0; for (i = 0; i < lk_rs_nsv; i++) { SDL_free(lk_rs_sv[i].preset); SDL_free(lk_rs_sv[i].name); } lk_rs_nsv = 0; lk_rs_params_load();
  if (lk_rs_n > 1) qsort(lk_rs_list, (size_t)lk_rs_n, sizeof *lk_rs_list, lk_rs_cmp); }
static void lk_rs_cfg(void) {
  if (lk_rs_curok >= 0) return;
  { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_RASHADER"); char pth[600]; FILE *f; lk_rs_cur[0] = 0;
    snprintf(pth, sizeof pth, "%s/.landstalker_rashader", h ? h : "."); f = fopen(pth, "r");
    if (f) { if (fgets(lk_rs_cur, sizeof lk_rs_cur, f)) lk_rs_cur[strcspn(lk_rs_cur, "\r\n")] = 0; if (fgets(lk_rs_last, sizeof lk_rs_last, f)) lk_rs_last[strcspn(lk_rs_last, "\r\n")] = 0; fclose(f); }
    if (lk_rs_cur[0]) snprintf(lk_rs_last, sizeof lk_rs_last, "%s", lk_rs_cur);
    if (e) snprintf(lk_rs_cur, sizeof lk_rs_cur, "%s", strcmp(e, "0") ? e : "");   /* LANDSTALKER_RASHADER=preset (relative to the shaders folder or absolute) | 0 = off */
    lk_rs_curok = 1; } }
static void lk_rs_save(void) { const char *h = getenv("HOME"); char pth[600]; FILE *f; if (lk_rs_cur[0]) snprintf(lk_rs_last, sizeof lk_rs_last, "%s", lk_rs_cur); snprintf(pth, sizeof pth, "%s/.landstalker_rashader", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%s\n%s\n", lk_rs_cur, lk_rs_last); fclose(f); } }   /* line 1 = in use ("" = off), line 2 = the last preset (On / Off row) */
static void lk_rs_toggle(void) { lk_rs_cfg(); if (lk_rs_cur[0]) lk_rs_cur[0] = 0; else if (lk_rs_last[0]) snprintf(lk_rs_cur, sizeof lk_rs_cur, "%s", lk_rs_last); else return; lk_rs_save(); }   /* the bar's On / Off row (user 2026-12-10: 'eine einfache Moeglichkeit, die CRT-Shader wieder auszuschalten') */
static int lk_rs_active(void) { return lk_rs_chain && !lk_rs_bad && lk_rs_cur[0] && !strcmp(lk_rs_live, lk_rs_cur); }
int lk_rs_count(void) { lk_rs_scan(); return 1 + (lk_rs_load() ? lk_rs_n : 0); }
int lk_rs_get(void) { int i; lk_rs_cfg(); lk_rs_scan(); if (!lk_rs_cur[0]) return 0; for (i = 0; i < lk_rs_n; i++) if (!strcmp(lk_rs_list[i], lk_rs_cur)) return i + 1; return 0; }
void lk_rs_step(void) { int n = lk_rs_count(), v = lk_rs_get(); v = (v + 1) % (n > 0 ? n : 1); snprintf(lk_rs_cur, sizeof lk_rs_cur, "%s", v ? lk_rs_list[v - 1] : ""); lk_rs_save(); }
const char *lk_rs_name(int v) {   /* the value column: the preset's file name without .slangp, at most 12 letters (the value column ends at the window edge) */
  static char b[24]; const char *s, *t; size_t L;
  if (v <= 0 || v > lk_rs_n) return "Off";
  s = lk_rs_list[v - 1]; t = strrchr(s, '/'); t = t ? t + 1 : s; L = strlen(t) - 7; if (L > 12) L = 12;
  memcpy(b, t, L); b[L] = 0; return b; }
static void (*glGenFB)(lkGLsizei, lkGLuint *); static void (*glBindFB)(lkGLenum, lkGLuint); static void (*glFBTex)(lkGLenum, lkGLenum, lkGLenum, lkGLuint, lkGLint);
static void (*glBlitFB)(lkGLint, lkGLint, lkGLint, lkGLint, lkGLint, lkGLint, lkGLint, lkGLint, unsigned, lkGLenum); static void (*glBindVA)(lkGLuint); static void (*glBindSmp)(lkGLuint, lkGLuint);
static void (*glClearCol)(lkGLfloat, lkGLfloat, lkGLfloat, lkGLfloat); static void (*glBlendFS)(lkGLenum, lkGLenum, lkGLenum, lkGLenum); static void (*glBlendES)(lkGLenum, lkGLenum); static void (*glDelTex)(lkGLsizei, const lkGLuint *);
static int lk_rs_glload(void) {   /* the GL 3 functions (framebuffers, samplers ..), once */
  static int fnok;
  if (!fnok) {
#define LK_RS_GL(v, n) if (!(*(void **)&v = SDL_GL_GetProcAddress(n))) { printf("rashader: GL %s missing\n", n); fnok = -1; return 0; }
    LK_RS_GL(glGenFB, "glGenFramebuffers") LK_RS_GL(glBindFB, "glBindFramebuffer") LK_RS_GL(glFBTex, "glFramebufferTexture2D") LK_RS_GL(glBlitFB, "glBlitFramebuffer")
    LK_RS_GL(glBindVA, "glBindVertexArray") LK_RS_GL(glBindSmp, "glBindSampler") LK_RS_GL(glClearCol, "glClearColor") LK_RS_GL(glBlendFS, "glBlendFuncSeparate")
    LK_RS_GL(glBlendES, "glBlendEquationSeparate") LK_RS_GL(glDelTex, "glDeleteTextures")
#undef LK_RS_GL
    fnok = 1; }
  return fnok > 0; }
/* v2: the picture under the shader bar (user rec_20261210_0400: only a thin strip of the game showed): the GPU composes the picture from line data
   of the frame being emulated; while the bar is open no frame runs, so a new composition gives a strip. The last finished picture (texture unit 0
   right before our filter shader) is copied while the bar is wanted, and bound instead while it is open (our filters and the presets both read unit 0) */
static unsigned lk_shb_ptex, lk_shb_pfbo[2]; static int lk_shb_ptexok;
int lk_shb_isopen(void); int lk_shb_wanted(void);
static void lk_shb_gpupic(void) {
  lkGLint t0 = 0, rfb = 0, dfb = 0;
  if (!lk_rs_glload()) return;
  lk_glActiveTexture(0x84C0); lk_glGetIntegerv(0x8069, &t0);
  if (lk_shb_isopen()) { if (lk_shb_ptexok) lk_glBindTexture(0x0DE1, lk_shb_ptex); return; }
  if (!lk_shb_wanted() || !t0) return;
  if (!lk_shb_ptex) { lk_glGenTextures(1, &lk_shb_ptex); glGenFB(2, lk_shb_pfbo); lk_glBindTexture(0x0DE1, lk_shb_ptex); lk_glTexImage2D(0x0DE1, 0, 0x8058, 448, 224, 0, 0x1908, 0x1401, 0);
    lk_glTexParameteri(0x0DE1, 0x2801, 0x2600); lk_glTexParameteri(0x0DE1, 0x2800, 0x2600); lk_glTexParameteri(0x0DE1, 0x2802, 0x812F); lk_glTexParameteri(0x0DE1, 0x2803, 0x812F); lk_glTexParameteri(0x0DE1, 0x813D, 0);
    lk_glBindTexture(0x0DE1, (lkGLuint)t0); }
  lk_glGetIntegerv(0x8CA6, &dfb); lk_glGetIntegerv(0x8CAA, &rfb);
  glBindFB(0x8CA8, lk_shb_pfbo[0]); glFBTex(0x8CA8, 0x8CE0, 0x0DE1, (lkGLuint)t0, 0); glBindFB(0x8CA9, lk_shb_pfbo[1]); glFBTex(0x8CA9, 0x8CE0, 0x0DE1, lk_shb_ptex, 0);
  glBlitFB(0, 0, 448, 224, 0, 0, 448, 224, 0x4000, 0x2600);
  glBindFB(0x8CA8, (lkGLuint)rfb); glBindFB(0x8CA9, (lkGLuint)dfb); lk_shb_ptexok = 1; }
static int lk_rs_draw(const uint8_t *fb, int sw, const lk_rect *r, int oh) {   /* 1 = the destination rectangle is drawn */
  lkGLint dfb = 0, rfb = 0, vao = 0, ebo = 0, act = 0, tex[16], smp[16], bsr, bdr, bsa, bda, beq, bea, packal; lkGLfloat cc[4]; lkGLboolean cull, dep, srgb, blend; int i; lk_rs_err e; (void)fb;
  lk_rs_cfg();
  if (!lk_rs_cur[0]) { if (lk_rs_chain) { lk_rs_chain_free(&lk_rs_chain); lk_rs_chain = NULL; lk_rs_live[0] = 0; } return 0; }
  if (lk_rs_bad && !strcmp(lk_rs_live, lk_rs_cur)) return 0;
  if (!lk_rs_load()) return 0;
  { int want_new = strcmp(lk_rs_live, lk_rs_cur) != 0;
  if (want_new && (Sint32)(SDL_GetTicks() - lk_rs_hold) < 0) { if (!lk_rs_chain || lk_rs_bad) return 0; want_new = 0; }   /* v2: still choosing in the bar: the old chain (or our filters) meanwhile */
  if (!lk_rs_glload()) return 0;
  /* save what librashader may change (the caller saves program, viewport, scissor, blend on / off, units 0 / 1, arrays, unpack) */
  lk_glGetIntegerv(0x8CA6, &dfb); lk_glGetIntegerv(0x8CAA, &rfb); lk_glGetIntegerv(0x85B5, &vao); lk_glGetIntegerv(0x8895, &ebo); lk_glGetIntegerv(0x84E0, &act);
  for (i = 0; i < 16; i++) { lk_glActiveTexture(0x84C0 + i); lk_glGetIntegerv(0x8069, &tex[i]); lk_glGetIntegerv(0x8919, &smp[i]); }
  lk_glActiveTexture(0x84C0);
  lk_glGetFloatv(0x0C22, cc); lk_glGetIntegerv(0x80C9, &bsr); lk_glGetIntegerv(0x80C8, &bdr); lk_glGetIntegerv(0x80CB, &bsa); lk_glGetIntegerv(0x80CA, &bda);
  lk_glGetIntegerv(0x8009, &beq); lk_glGetIntegerv(0x883D, &bea); lk_glGetIntegerv(0x0D05, &packal);
  cull = lk_glIsEnabled(0x0B44); dep = lk_glIsEnabled(0x0B71); srgb = lk_glIsEnabled(0x8DB9); blend = lk_glIsEnabled(0x0BE2);
  if (want_new) {   /* a new preset: build its chain (a few ms .. 3 s, once) */
    char full[2100]; void *pr = NULL; lk_rs_copt o; Uint32 t0 = SDL_GetTicks();
    if (lk_rs_chain) { lk_rs_chain_free(&lk_rs_chain); lk_rs_chain = NULL; }
    snprintf(lk_rs_live, sizeof lk_rs_live, "%s", lk_rs_cur); lk_rs_bad = 0;
    if (lk_rs_cur[0] == '/' || (lk_rs_cur[0] && lk_rs_cur[1] == ':')) snprintf(full, sizeof full, "%s", lk_rs_cur); else { lk_rs_scan(); snprintf(full, sizeof full, "%s/%s", lk_rs_dir, lk_rs_cur); }
    memset(&o, 0, sizeof o); o.version = 2; o.disable_cache = 1;
    if ((e = lk_rs_preset_create(full, &pr))) { lk_rs_report(e, full); lk_rs_bad = 1; }
    else { lk_rs_np = 0; lk_rs_scan(); lk_rs_params_load();
      if (lk_rs_get_params && lk_rs_free_params) { lk_rs_lplist pl; memset(&pl, 0, sizeof pl);   /* v2: the preset's parameters (before the chain takes the preset) */
        if (!lk_rs_get_params(&pr, &pl)) { uint64_t j; for (j = 0; j < pl.length && lk_rs_np < 600; j++) { lk_rs_param_t *q = &lk_rs_p[lk_rs_np++]; int k;
            snprintf(q->name, sizeof q->name, "%s", pl.parameters[j].name ? pl.parameters[j].name : ""); snprintf(q->desc, sizeof q->desc, "%s", pl.parameters[j].description ? pl.parameters[j].description : "");
            { char *d = q->desc; while (*d == ' ') d++; if (d != q->desc) memmove(q->desc, d, strlen(d) + 1); }
            q->init = q->val = pl.parameters[j].initial; { float pv; if (lk_rs_preset_getp && lk_rs_lists(full, q->name, 0) && !lk_rs_preset_getp(&pr, q->name, &pv)) q->init = q->val = pv; }   /* the preset's own value when it (or a #reference of it) lists one: get_param answers 0 for the others */ q->min = pl.parameters[j].minimum; q->max = pl.parameters[j].maximum; q->step = pl.parameters[j].step;
            if ((k = lk_rs_saved_find(lk_rs_cur, q->name)) >= 0 && lk_rs_sv[k].preset[0]) q->val = lk_rs_sv[k].v < q->min ? q->min : lk_rs_sv[k].v > q->max ? q->max : lk_rs_sv[k].v; }
          lk_rs_free_params(pl); } }
      if (lk_rs_np > 0) {   /* 2026-12-10: librashader's chain knows only the parameters its preset LISTS (set_param answered 'UnknownShaderParameter' for all others: the bar's
                               parameters changed nothing, preset_set_param does not add any): a hidden wrapper preset '#reference <preset>' that lists every parameter with its value */
        char wp[1200], rf[2100]; FILE *wf; size_t z; int j; snprintf(wp, sizeof wp, "%s/.Project-Friday-live.slangp", lk_rs_dir); snprintf(rf, sizeof rf, "%s", full); for (z = 0; rf[z]; z++) if (rf[z] == '\\') rf[z] = '/';
        if ((wf = fopen(wp, "w"))) { void *pw = NULL; lk_rs_err we;
          fprintf(wf, "#reference \"%s\"\nparameters = \"", rf); for (j = 0; j < lk_rs_np; j++) fprintf(wf, "%s%s", j ? ";" : "", lk_rs_p[j].name); fprintf(wf, "\"\n");
          for (j = 0; j < lk_rs_np; j++) fprintf(wf, "%s = \"%.6g\"\n", lk_rs_p[j].name, lk_rs_p[j].val);
          fclose(wf);
          if ((we = lk_rs_preset_create(wp, &pw))) lk_rs_report(we, wp); else { if (pr) lk_rs_preset_free(&pr); pr = pw; } } }
      if ((e = lk_rs_chain_create(&pr, lk_rs_gl, &o, &lk_rs_chain))) { lk_rs_report(e, full); lk_rs_bad = 1; lk_rs_chain = NULL; } if (pr) lk_rs_preset_free(&pr); }
    if (!lk_rs_bad) { int j; for (j = 0; j < lk_rs_np && lk_rs_get_param; j++) if (lk_rs_p[j].val != lk_rs_p[j].init) { float g = -999; lk_rs_report(lk_rs_get_param(&lk_rs_chain, lk_rs_p[j].name, &g), "get_param"); printf("rashader: parameter %s = %g\n", lk_rs_p[j].name, g); }   /* the saved values (set through the preset above) */
      printf("rashader: %s ready (%u ms, %d parameters)\n", lk_rs_cur, (unsigned)(SDL_GetTicks() - t0), lk_rs_np); }
    else lk_rs_np = 0;
    lk_rs_frame = 0; }
  if (!lk_rs_bad && lk_rs_chain) {
    if (!lk_rs_tin) { lk_glGenTextures(1, &lk_rs_tin); lk_glGenTextures(1, &lk_rs_tout); glGenFB(1, &lk_rs_fbo); }
    lk_glActiveTexture(0x84C0);
    if (lk_rs_iw != sw) { lk_rs_iw = sw; lk_glBindTexture(0x0DE1, lk_rs_tin); lk_glTexImage2D(0x0DE1, 0, 0x8058, sw, 224, 0, 0x80E1, 0x1401, 0);
      lk_glTexParameteri(0x0DE1, 0x2801, 0x2600); lk_glTexParameteri(0x0DE1, 0x2800, 0x2600); lk_glTexParameteri(0x0DE1, 0x813D, 0); }   /* MAX_LEVEL 0: librashader samples with mip filters (black picture otherwise) */
    if (lk_rs_ow != r->w || lk_rs_oh != r->h) { lk_rs_ow = r->w; lk_rs_oh = r->h; lk_glBindTexture(0x0DE1, lk_rs_tout); lk_glTexImage2D(0x0DE1, 0, 0x8058, r->w, r->h, 0, 0x1908, 0x1401, 0);
      lk_glTexParameteri(0x0DE1, 0x2801, 0x2600); lk_glTexParameteri(0x0DE1, 0x2800, 0x2600); lk_glTexParameteri(0x0DE1, 0x813D, 0); }
    if (tex[0]) {   /* v2: the FINISHED picture = the texture on unit 0 (lk_gpu_tex with fb, or the GPU-composed / lit picture: with Lighting the CPU fb holds only parts);
                       its rows are top first: the blit turns them into GL order (bottom row first; LUT images / bezels of the presets are loaded that way) */
      static unsigned fbo2; if (!fbo2) glGenFB(1, &fbo2);
      glBindFB(0x8CA8, fbo2); glFBTex(0x8CA8, 0x8CE0, 0x0DE1, (lkGLuint)tex[0], 0); glBindFB(0x8CA9, lk_rs_fbo); glFBTex(0x8CA9, 0x8CE0, 0x0DE1, lk_rs_tin, 0); lk_glDisable(0x0C11);
      glBlitFB(0, 0, sw, 224, 0, 224, sw, 0, 0x4000, 0x2600);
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
  (void)glDelTex; return !lk_rs_bad && lk_rs_chain; } }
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
    s = rep(s, a, "  lk_shb_gpupic(); if (lk_rs_draw(fb, sw, r, oh)) goto lk_rs_done;   /* " + VER + " */\n" + a, "platform_sdl.c rs hook")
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
    # v2: the shader bar (tools/rashader/panel.c), after the workshop code (it draws with ws_box / ws_text ..)
    a = "void platform_present_frame(const uint8_t *framebuffer) {\n"
    s = rep(s, a, open(os.path.join(HERE, "rashader", "panel.c"), encoding="utf-8").read() + a, "platform_sdl.c panel")
    a = "    lk_rm_lastfb = framebuffer; lk_rm_note_frame();"
    s = rep(s, a, "    lk_shb_snap(framebuffer);   /* " + VER + ": the bar's picture */\n" + a, "platform_sdl.c snap")
    a = "static void lk_ws_draw(int ow, int oh); static void lk_ws_shot(long frame);"
    s = rep(s, a, a + " static void lk_shb_draw(int ow, int oh);   /* " + VER + " */", "platform_sdl.c sp decl")
    a = "    lk_ws_draw(ow, oh);   /* LK_MODWS"
    s = rep(s, a, "    lk_shb_draw(ow, oh);   /* " + VER + ": the shader bar */\n" + a, "platform_sdl.c sp draw")
    a = "    if (lk_ws_req) { lk_ws_req = 0; if (!lk_ws_modal()) return false; }"
    s = rep(s, a, "    { static long so = -2; if (so == -2) { const char *e = getenv(\"LANDSTALKER_SHBOPEN\"); so = e && *e ? atol(e) : -1; } if (so >= 0 && s_frame_no >= so) { so = -1; lk_shb_req = 1; } }   /* test aid: opens the shader bar at frame N */\n"
                  "    if (lk_shb_req) { lk_shb_req = 0; if (!lk_shb_modal()) return false; }   /* " + VER + ": Options > Shader */\n" + a, "platform_sdl.c sp req")
    a = "static volatile int lk_ws_req; static int lk_ws_test(void); static int lk_ws_modal(void);"
    s = rep(s, a, a + " static volatile int lk_shb_req; static int lk_shb_modal(void);   /* " + VER + " (shader bar, defined below) */", "platform_sdl.c sp req decl")
    s = s.replace("static volatile int lk_shb_req, lk_shb_want; static int lk_shb_open;", "static volatile int lk_shb_want; static int lk_shb_open;", 1)
    open(p, "w").write(s)
    print("platform_sdl.c patched: " + VER)

p = os.path.join(root, "src/input.c")
s = open(p).read()
if VER in s:
    print("input.c already patched: " + VER)
else:
    a = "    { extern int lk_or_autoback(void); if (lk_or_autoback()) buttons |= GEN_BTN_B; }"
    s = rep(s, a, a + "\n    { extern int lk_shb_autoback(void); if (lk_shb_autoback()) buttons |= GEN_BTN_B; }   /* " + VER + ": Options > Shader leaves the Start menu, then the bar opens */", "input.c autoback")
    open(p, "w").write(s)
    print("input.c patched: " + VER)

p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER in s:
    print("func_table.c already patched: " + VER)
else:
    assert "LK_XBR v1" in s, "func_table.c: run patch_xbr.py first"
    s = rep(s, "static const char *lk_id_name[70] = {", "static const char *lk_id_name[71] = {", "func_table.c lk_id_name size")
    s = rep(s, '"Auto Key Doors", "xBR" };', '"Auto Key Doors", "xBR", "RetroArch Shader" };   /* 70: ' + VER + ' */', "func_table.c lk_id_name")
    s = rep(s, 'case 69: return "Smooth pixel edges (GPU Filters)";', 'case 69: return "Smooth pixel edges (GPU Filters)"; case 70: return "Slang shader from Mods/shaders";', "func_table.c help")
    s = rep(s, "static const int lk_ids_video[9] = { 0, 1, 67, 4, 2, 69, 5, 55, 3 };", "static const int lk_ids_video[6] = { 0, 1, 67, 4, 55, 3 };   /* " + VER + ": Filter / xBR / De-Dither moved to the shader bar (Options > Shader) */", "func_table.c lk_ids_video")
    s = rep(s, "= { 10, 9, 12, 5, 6, 9, 3, 20, 4 };", "= { 11, 6, 12, 5, 6, 9, 3, 20, 4 };   /* " + VER + ": root + Shader, Display - 3 rows */", "func_table.c lk_pg_cnt")
    # root row 'Shader' right under Display and Graphics (user 2026-12-10: 'gehoert da schon dazu'): root rows 0 Display, 1 Graphics, 2 Shader,
    # 3..8 the other pages (Audio .. Language), 9 Mods, 10 Quit Game; row id of Shader = -60 (pages keep -1 - page index)
    s = rep(s, "#define LK_RMODS 8 ", "#define LK_RSHADER 2   /* " + VER + ": Shader = the shader bar, the third root row */\n#define LK_RSHID (-60)   /* its row id */\n#define LK_RPAGE(r) ((r) < LK_RSHADER ? 1 + (r) : (r))   /* root row (not Shader) -> page number */\n#define LK_RMODS 9 ", "func_table.c LK_RMODS")
    s = rep(s, "#define LK_RQUIT 9\n", "#define LK_RQUIT 10\n", "func_table.c LK_RQUIT")
    s = rep(s, "(r < LK_NPG ? -1 - r : r == LK_RLANG", "(r == LK_RSHADER ? LK_RSHID : r >= 0 && r <= LK_NPG ? -LK_RPAGE(r) : r == LK_RLANG", "func_table.c rowid0 pages")
    s = rep(s, ': id == -1 - LK_RMODS ? "Mods" : id == -50', ': id == LK_RSHID ? "Shader" : id == -1 - LK_RMODS ? "Mods" : id == -50', "func_table.c rowname")
    a = "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RMODS) {"
    s = rep(s, a, "    if (lk_opt_rowid(lk_opt_row) == LK_RSHID) { extern void platform_request_shader(int from_fs); platform_request_shader(0); return; }   /* " + VER + " */\n" + a, "func_table.c opt_enter")
    s = rep(s, "lk_opt_rootrow = lk_opt_row; lk_opt_pg = 1 + lk_opt_row;", "lk_opt_rootrow = lk_opt_row; lk_opt_pg = -lk_opt_rowid(lk_opt_row);   /* " + VER + " (Shader between the pages) */", "func_table.c enter page")
    s = rep(s, 'lk_win_text(r, ar < LK_NPG ? lk_pg_name[1 + ar] : ar == LK_RMODS ? "Mods" : "Quit Game",', 'lk_win_text(r, ar == LK_RSHADER ? "Shader" : ar <= LK_NPG ? lk_pg_name[LK_RPAGE(ar)] : ar == LK_RMODS ? "Mods" : "Quit Game",', "func_table.c win rowtext")
    a = "            else if (pg == 0 && row == LK_RMODS) {"
    s = rep(s, a, "            else if (pg == 0 && row == LK_RSHADER) { extern void platform_request_shader(int from_fs); platform_request_shader(1); blink = 0; lk_snd(0x00FA54u); }   /* " + VER + ": the shader bar */\n" + a, "func_table.c fs enter")
    s = rep(s, "else if (pg == 0) { rootrow = row; pg = 1 + row;", "else if (pg == 0) { rootrow = row; pg = LK_RPAGE(row);", "func_table.c fs enter page")
    s += ("\n/* " + VER + ": for the shader bar (platform_sdl.c tools/rashader/panel.c): the option rows it shows, in plain UTF-8 */\n"
          "const char *lk_shb_optname(int id) { return lk_id_name[id]; }   /* English: the bar translates them in UTF-8 (tools/modwsdata.py T lines; lk_lang_tr gives the menu font's bytes: 'R?hren', 2026-12-10) */\n"
          "const char *lk_shb_optval(int id, int v) { return lk_opt_val0(id, v); }\n"
          "int lk_shb_optcnt(int id) { return lk_opt_cnt(id); }\n"
          "const char *lk_shb_opthelp(int id) { const char *h = lk_opt_help(id); return h ? h : \"\"; }\n"
          "int lk_shb_in_menu(void) { return lk_in_menu(); }\n"
          "long lk_shb_loopf(void) { return lk_or_loopf; }   /* the frame of the last game loop step (patch_ownroom.py) */\n")
    a = "    if (id == 0) return wide[v & 3];\n"
    s = rep(s, a, "    if (id == 70) { extern const char *lk_rs_name(int); return lk_rs_name(v); }   /* " + VER + " */\n" + a, "func_table.c value")
    a = "if (id == 37) return lk_lang_count() > 1 ? lk_lang_count() : 1; return (id >= 0"
    s = rep(s, a, "if (id == 70) { extern int lk_rs_count(void); return lk_rs_count(); } " + a, "func_table.c count")
    open(p, "w").write(s)
    print("func_table.c patched: " + VER)

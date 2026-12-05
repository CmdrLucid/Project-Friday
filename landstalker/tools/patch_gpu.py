#!/usr/bin/env python3
"""GPU presentation step 1 (2026-11-06, user: 'nutzen wir die GPU ueberhaupt?' -> 'was leicht zu aendern ist, wuerde ich jetzt schon machen' -> 'ja mach Schritt 1').
The scaling and the display filters (Off = sharp-bilinear / nearest, Scanlines, CRT, CRT Pro, CRT Curved, plus the LK_SSHARP world pixel shift) run as ONE fragment shader
on the GPU instead of the CPU bands (lk_fx_render_mt).  The 1x picture (sw x 224, after de-dither / depth blur, which stay on the CPU) is uploaded as a texture; the
shader writes the destination rectangle straight into SDL's OpenGL context; SDL then draws the overlays (room map, OSD, coordinates) as before.
How: SDL's renderer must be 'opengl' (default on Linux / Steam Deck; with the option on, the hint SDL_RENDER_DRIVER=opengl is set before the renderer is made, so
Windows uses OpenGL too).  The GL functions come from SDL_GL_GetProcAddress (no extra library).  Our draw flushes SDL (SDL_RenderFlush), saves every GL state it
touches (program, textures of units 0 / 1, viewport, scissor, blend, client arrays / pointers, array buffer, pixel store) and restores it afterwards.
Fallback: no OpenGL renderer, a GL function missing, a shader compile / link error or a GL error after the first draw -> the CPU path, for the rest of the run.
Not on the GPU: the HD picture and the 3D room paths (unchanged), the de-dither and the depth blur (1x, CPU).
Option: Options > Display > GPU Filters (id 55, ~/.landstalker_gpu, env LANDSTALKER_GPU=0|1 wins), default On.  Off = the old CPU path, unchanged.
Test aids: LANDSTALKER_GPU_DBG=1 (renderer / init / errors), LANDSTALKER_PRESENT_SHOT=frame,.. writes the PRESENTED picture (destination rectangle, CPU or GPU)
to LANDSTALKER_SHOT_DIR as present_<frame>_<gpu|cpu>.png (compare the two paths).
v3 (2026-12-02, GitHub #31): xBR smoothing in the same shader (uniform uXbr; Options > Display > xBR, id 69, tools/patch_xbr.py: ~/.landstalker_xbr, env LANDSTALKER_XBR=0|1 wins);
mixable with every filter (under Scanlines / CRT the smoothed picture, under CRT Pro / Curved the smoothed picture with the beam).  GPU only (no CPU xBR).
Needs patch_display.py, patch_subpix.py, patch_shot.py, patch_options.py before it.  Idempotent.  usage: patch_gpu.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_GPU v3"

p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, ("platform_sdl.c: anchor not found once", a[:80], s.count(a))
    s = s.replace(a, b)

SHADER = r'''
uniform sampler2D src; uniform sampler2D okm;
uniform vec2 texSize; uniform vec2 srcSize; uniform vec2 dstSize; uniform vec2 origin;
uniform int mode; uniform float whole; uniform float ssh; uniform float exact; uniform float uXbr; uniform sampler2D clsT; uniform sampler2D hudT; uniform float uCls; uniform float uNig; uniform float uHud;
vec3 px(float ix, float iy) { return texture2D(src, (vec2(ix, iy) + 0.5) / texSize).rgb; }
float okAt(float x, float y) {
  float cx = min(floor((2.0 * x + 1.0) * srcSize.x / (2.0 * dstSize.x)), srcSize.x - 1.0), ry = min(floor((2.0 * y + 1.0) * 224.0 / (2.0 * dstSize.y)), 223.0);
  vec2 tq = (vec2(cx, ry) + 0.5) / vec2(448.0, 224.0);
  if (uCls > 0.5) { float c = floor(texture2D(clsT, vec2(tq.x, (ry + 0.5) / 288.0)).r * 255.0 + 0.5); bool w = (c > 0.5 && c < 3.5) || (c > 15.5 && c != 16.0 + uNig); if (uHud > 0.5 && texture2D(hudT, tq).r > 0.5 / 255.0) w = false; return w ? 1.0 / 255.0 : 0.0; }   /* LK_SSCLS v1 (2026-11-28, rec_20261128_1023 room 458: the bottom ~50 rows did not take the sprint shift = a tear line): the class texture has 288 rows since LK_LTTOPSIL v1 (rows 0..223 = screen, 64 more after them), so sample row ry of 288, not ry / 224 of it (that read row 1.29 ry: from screen row ~174 on the extra rows = no world = no shift, above it the classes of a lower row). */ /* LK_SSHARP2 v1: with the GPU light the world = its light classes (scenery 1..3, figures but Nigel) minus the HUD mask: complete for the GPU composed lines too (the CPU world flags reached row ~136 only) */
  return texture2D(okm, tq).r; }
vec3 lin(vec3 c) { return pow(c, vec3(2.2)); }
vec3 hrow(float r, float x0, float f) {   /* CRT Pro horizontal pass: gaussian (sigma 0.42) over 4 taps in linear light */
  vec3 acc = vec3(0.0); float ws = 0.0;
  for (int k = 0; k < 4; k++) { float d = f - float(k - 1), w = exp(-d * d / (2.0 * 0.42 * 0.42)); acc += w * lin(px(clamp(x0 + float(k - 1), 0.0, srcSize.x - 1.0), r)); ws += w; }
  return acc / ws; }
float beam(float fr8, vec3 h) {   /* vertical beam weight: distance class of the CPU table, sigma 0.20 (dark) .. 0.42 (bright) rows */
  float lum = dot(h, vec3(54.0, 183.0, 19.0) / 256.0), b = floor(pow(clamp(lum, 0.0, 1.0), 1.0 / 2.2) * 255.0 / 8.0), sg = 0.20 + 0.22 * (b / 31.0), d = (floor(fr8 / 4.0) + 0.5) / 64.0;
  return exp(-d * d / (2.0 * sg * sg)); }
/* xBR (LK_GPU v3, GitHub #31, user 2026-12-02: own row 'xBR', mixable with the filters): edge-directed smoothing after Hyllian's xBR level 2, OUR code (xBRZ = GPL, not used).
   For the source pixel E under sp and the corner of E nearest to sp (d = direction): a corner edge when the colour distances along F-H are smaller than across E-I,
   then 45 deg / shallow / steep lines through the corner; the new colour (F or H, the nearer to E) covers the part beyond the line, ramped over one screen pixel. */
vec3 yuv(vec3 c) { return vec3(dot(c, vec3(0.299, 0.587, 0.114)), dot(c, vec3(-0.169, -0.331, 0.5)), dot(c, vec3(0.5, -0.419, -0.081))); }
float df(vec3 a, vec3 b) { vec3 d = abs(yuv(a) - yuv(b)); return 48.0 * d.x + 7.0 * d.y + 6.0 * d.z; }
bool eq(vec3 a, vec3 b) { return df(a, b) < 2.8; }   /* ~15 / 255 luma */
vec3 xq(vec2 p, vec2 d, float a, float b) { return px(clamp(p.x + d.x * a, 0.0, srcSize.x - 1.0), clamp(p.y + d.y * b, 0.0, 223.0)); }
vec3 xbr(vec2 sp, float S) {
  vec2 p = floor(sp), f = sp - p, d = vec2(f.x < 0.5 ? -1.0 : 1.0, f.y < 0.5 ? -1.0 : 1.0), u = (f - 0.5) * d + 0.5;
  vec3 E = xq(p, d, 0.0, 0.0), F = xq(p, d, 1.0, 0.0), H = xq(p, d, 0.0, 1.0), I = xq(p, d, 1.0, 1.0), D = xq(p, d, -1.0, 0.0), B = xq(p, d, 0.0, -1.0);
  vec3 C = xq(p, d, 1.0, -1.0), G = xq(p, d, -1.0, 1.0), F4 = xq(p, d, 2.0, 0.0), H5 = xq(p, d, 0.0, 2.0), I4 = xq(p, d, 2.0, 1.0), I5 = xq(p, d, 1.0, 2.0);
  float e = df(E, C) + df(E, G) + df(I, F4) + df(I, H5) + 4.0 * df(H, F), i = df(H, D) + df(H, I5) + df(F, I4) + df(F, B) + 4.0 * df(E, I);
  bool edge = e < i && !eq(E, F) && !eq(E, H) && ((!eq(F, B) && !eq(H, D)) || (eq(E, I) && !eq(F, I4) && !eq(H, I5)) || eq(E, G) || eq(E, C));
  if (!edge) return E;
  bool sh = df(F, G) * 2.0 <= df(H, C) && !eq(E, G) && !eq(D, G), st = df(H, C) * 2.0 <= df(F, G) && !eq(E, C) && !eq(B, C);
  float w = clamp((u.x + u.y - 1.5) / 1.4142 * S + 0.5, 0.0, 1.0);   /* 45 deg */
  if (sh) w = max(w, clamp((u.y + 0.5 * u.x - 1.0) / 1.118 * S + 0.5, 0.0, 1.0));   /* shallow (along x) */
  if (st) w = max(w, clamp((u.x + 0.5 * u.y - 1.0) / 1.118 * S + 0.5, 0.0, 1.0));   /* steep (along y) */
  return mix(E, df(E, F) <= df(E, H) ? F : H, w); }
void main() {
  float x = floor(gl_FragCoord.x - origin.x), y = dstSize.y - 1.0 - floor(gl_FragCoord.y - origin.y), yy = y;
  if (ssh != 0.0) { float y2 = clamp(y + ssh, 0.0, dstSize.y - 1.0); if (okAt(x, y) * 255.0 > 0.5 && okAt(x, y2) * 255.0 > 0.5) yy = y2; }   /* LK_SSHARP: world pixels sample like the output row y2 (v2: the mask holds 0 / 1, i.e. 1 / 255 as a texture; v1 tested > 0.5 = the shift never ran: sprint wobble with GPU Filters On, user 2026-11-06) */
  vec3 c;
  float S = min(dstSize.x / srcSize.x, dstSize.y / 224.0);
  if (mode == 0 && uXbr > 0.5) c = xbr(vec2((x + 0.5) * srcSize.x / dstSize.x, (yy + 0.5) * 224.0 / dstSize.y), S);
  else if (mode == 0) {
    if (exact > 0.5) c = px(floor((x + 0.5) * srcSize.x / dstSize.x), floor((yy + 0.5) * 224.0 / dstSize.y));
    else {   /* exact sharp-bilinear */
      float S = dstSize.x / srcSize.x, p = (x + 0.5) * srcSize.x / dstSize.x - 0.5, i0 = floor(p), wx = clamp((p - i0 - 0.5) * S + 0.5, 0.0, 1.0);
      float T = dstSize.y / 224.0, q = (yy + 0.5) * 224.0 / dstSize.y - 0.5, j0 = floor(q), wy = clamp((q - j0 - 0.5) * T + 0.5, 0.0, 1.0);
      float ax = clamp(i0, 0.0, srcSize.x - 1.0), bx = clamp(i0 + 1.0, 0.0, srcSize.x - 1.0), ay = clamp(j0, 0.0, 223.0), by = clamp(j0 + 1.0, 0.0, 223.0);
      c = mix(mix(px(ax, ay), px(bx, ay), wx), mix(px(ax, by), px(bx, by), wx), wy); }
  } else if (mode == 1 || mode == 2) {   /* SCANLINES / CRT */
    float f = max((x + 0.5) * srcSize.x / dstSize.x - 0.5, 0.0), x0 = min(floor(f), srcSize.x - 1.0), x1 = min(x0 + 1.0, srcSize.x - 1.0), wx = mode == 2 ? floor((f - x0) * 256.0) / 256.0 : 0.0;
    float sy = (yy + 0.5) * 224.0 / dstSize.y, row = min(floor(sy), 223.0), a = mode == 2 ? 0.65 : 0.50, ws = 0.0;
    if (whole < 0.5) a *= 0.70;
    if (whole > 0.5) { float d = abs(fract(sy) - 0.5) * 2.0; ws = 1.0 - a * d * d; }
    else for (int k = 0; k < 8; k++) { float s2 = (yy + (float(k) + 0.5) / 8.0) * 224.0 / dstSize.y, d = abs(fract(s2) - 0.5) * 2.0; ws += (1.0 - a * d * d) / 8.0; }
    float wy = floor(256.0 * ws / (1.0 - a / 3.0)) / 256.0, ph = mod(x, 3.0);
    vec3 m = vec3(1.0);
    if (mode == 2) { float mc = 1.0 / ((1.0 + 2.0 * 0.70) / 3.0); m = mc * vec3(ph == 0.0 ? 1.0 : 0.70, ph == 1.0 ? 1.0 : 0.70, ph == 2.0 ? 1.0 : 0.70); }
    c = (uXbr > 0.5 ? xbr(vec2((x + 0.5) * srcSize.x / dstSize.x, sy), S) : mix(px(x0, row), px(x1, row), wx)) * wy * m;   /* xBR: the smoothed picture under the scanline / mask */
  } else {   /* CRT PRO / CRT CURVED */
    float k = mode == 4 ? 0.025 : 0.0, z = 1.0 / (1.0 + k), g = 1.0;
    float u = 2.0 * (x + 0.5) / dstSize.x - 1.0, v = 2.0 * (y + 0.5) / dstSize.y - 1.0, v2 = 2.0 * (yy + 0.5) / dstSize.y - 1.0;
    float uu = u * z * (1.0 + k * v * v), vv = v * z * (1.0 + k * u * u), vs = v2 * z * (1.0 + k * u * u);
    if (mode == 4) { float e = min((1.0 - abs(uu)) * dstSize.x * 0.5, (1.0 - abs(vv)) * dstSize.y * 0.5); g = e <= 0.0 ? 0.0 : min(e / 1.5, 1.0); g *= 1.0 - 0.28 * (uu * uu + vv * vv) * 0.5; }
    float mx = floor(clamp((uu + 1.0) * 0.5 * dstSize.x, 0.0, dstSize.x - 1.0)), sy = floor(clamp((vs + 1.0) * 0.5 * 224.0 - 0.5, 0.0, 223.0) * 256.0 + 0.5);
    float pp = max(floor((2.0 * mx + 1.0) * srcSize.x * 128.0 / dstSize.x) - 128.0, 0.0), x0 = floor(pp / 256.0), f = mod(pp, 256.0) / 256.0;
    if (x0 > srcSize.x - 1.0) { x0 = srcSize.x - 1.0; f = 0.0; }
    float r0 = floor(sy / 256.0), fr = mod(sy, 256.0), r1 = min(r0 + 1.0, 223.0);
    vec3 ha = hrow(r0, x0, f), hb = hrow(r1, x0, f);
    if (uXbr > 0.5) { ha = lin(xbr(vec2((mx + 0.5) * srcSize.x / dstSize.x, (vs + 1.0) * 0.5 * 224.0), S)); hb = ha; }   /* xBR: the smoothed picture, the beam keeps the scanlines */
    vec3 vl = ha * beam(fr, ha) + hb * beam(255.0 - fr, hb);
    float ph = mod(x, 3.0); vec3 m = 1.38 * vec3(ph == 0.0 ? 1.0 : 0.62, ph == 1.0 ? 1.0 : 0.62, ph == 2.0 ? 1.0 : 0.62);
    c = pow(clamp(vl * m * g, 0.0, 1.0), vec3(1.0 / 2.2));
  }
  gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0); }
'''

if VER not in s:
    MODULE = r'''/* ---- %s: the display filters on the GPU (tools/patch_gpu.py) ---- */
static int lk_gpu_o = -1;
int lk_gpu_get(void) { if (lk_gpu_o < 0) { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_GPU"); char pth[512]; FILE *f; int v = 1; snprintf(pth, sizeof pth, "%%s/.landstalker_gpu", h ? h : "."); f = fopen(pth, "r"); if (f) { if (fscanf(f, "%%d", &v) != 1) v = 1; fclose(f); } if (e) v = atoi(e); lk_gpu_o = v ? 1 : 0; } return lk_gpu_o; }
void lk_gpu_set(int v) { const char *h = getenv("HOME"); char pth[512]; FILE *f; lk_gpu_get(); lk_gpu_o = v ? 1 : 0; snprintf(pth, sizeof pth, "%%s/.landstalker_gpu", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%%d\n", lk_gpu_o); fclose(f); } }
static int lk_xbr_o = -1;   /* LK_GPU v3: Options > Display > xBR (id 69, tools/patch_xbr.py), ~/.landstalker_xbr 0|1, default Off */
int lk_xbr_get(void) { if (lk_xbr_o < 0) { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_XBR"); char pth[512]; FILE *f; int v = 0; snprintf(pth, sizeof pth, "%%s/.landstalker_xbr", h ? h : "."); f = fopen(pth, "r"); if (f) { if (fscanf(f, "%%d", &v) != 1) v = 0; fclose(f); } if (e && *e) v = atoi(e); lk_xbr_o = v ? 1 : 0; } return lk_xbr_o; }   /* LANDSTALKER_XBR=0|1: xBR off / on (wins over the saved choice) */
void lk_xbr_step(void) { const char *h = getenv("HOME"); char pth[512]; FILE *f; lk_xbr_o = !lk_xbr_get(); snprintf(pth, sizeof pth, "%%s/.landstalker_xbr", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%%d\n", lk_xbr_o); fclose(f); } }
typedef unsigned int lkGLenum; typedef unsigned int lkGLuint; typedef int lkGLint; typedef int lkGLsizei; typedef float lkGLfloat; typedef unsigned char lkGLboolean; typedef char lkGLchar;
#define LKGL_FN(ret, name, args) static ret (*lk_##name) args
LKGL_FN(lkGLuint, glCreateShader, (lkGLenum)); LKGL_FN(void, glShaderSource, (lkGLuint, lkGLsizei, const lkGLchar *const *, const lkGLint *)); LKGL_FN(void, glCompileShader, (lkGLuint));
LKGL_FN(void, glGetShaderiv, (lkGLuint, lkGLenum, lkGLint *)); LKGL_FN(void, glGetShaderInfoLog, (lkGLuint, lkGLsizei, lkGLsizei *, lkGLchar *)); LKGL_FN(lkGLuint, glCreateProgram, (void));
LKGL_FN(void, glAttachShader, (lkGLuint, lkGLuint)); LKGL_FN(void, glLinkProgram, (lkGLuint)); LKGL_FN(void, glGetProgramiv, (lkGLuint, lkGLenum, lkGLint *)); LKGL_FN(void, glGetProgramInfoLog, (lkGLuint, lkGLsizei, lkGLsizei *, lkGLchar *));
LKGL_FN(void, glUseProgram, (lkGLuint)); LKGL_FN(lkGLint, glGetUniformLocation, (lkGLuint, const lkGLchar *)); LKGL_FN(void, glUniform1i, (lkGLint, lkGLint)); LKGL_FN(void, glUniform1f, (lkGLint, lkGLfloat)); LKGL_FN(void, glUniform2f, (lkGLint, lkGLfloat, lkGLfloat));
LKGL_FN(void, glActiveTexture, (lkGLenum)); LKGL_FN(void, glGenTextures, (lkGLsizei, lkGLuint *)); LKGL_FN(void, glBindTexture, (lkGLenum, lkGLuint)); LKGL_FN(void, glTexImage2D, (lkGLenum, lkGLint, lkGLint, lkGLsizei, lkGLsizei, lkGLint, lkGLenum, lkGLenum, const void *));
LKGL_FN(void, glTexSubImage2D, (lkGLenum, lkGLint, lkGLint, lkGLint, lkGLsizei, lkGLsizei, lkGLenum, lkGLenum, const void *)); LKGL_FN(void, glTexParameteri, (lkGLenum, lkGLenum, lkGLint)); LKGL_FN(void, glPixelStorei, (lkGLenum, lkGLint));
LKGL_FN(void, glViewport, (lkGLint, lkGLint, lkGLsizei, lkGLsizei)); LKGL_FN(void, glGetIntegerv, (lkGLenum, lkGLint *)); LKGL_FN(lkGLboolean, glIsEnabled, (lkGLenum)); LKGL_FN(void, glEnable, (lkGLenum)); LKGL_FN(void, glDisable, (lkGLenum));
LKGL_FN(void, glScissor, (lkGLint, lkGLint, lkGLsizei, lkGLsizei)); LKGL_FN(void, glDrawArrays, (lkGLenum, lkGLint, lkGLsizei)); LKGL_FN(void, glEnableClientState, (lkGLenum)); LKGL_FN(void, glDisableClientState, (lkGLenum));
LKGL_FN(void, glVertexPointer, (lkGLint, lkGLenum, lkGLsizei, const void *)); LKGL_FN(void, glGetPointerv, (lkGLenum, void **)); LKGL_FN(void, glBindBuffer, (lkGLenum, lkGLuint)); LKGL_FN(lkGLenum, glGetError, (void));
LKGL_FN(void, glClientActiveTexture, (lkGLenum)); LKGL_FN(void, glGetVertexAttribiv, (lkGLuint, lkGLenum, lkGLint *)); LKGL_FN(void, glEnableVertexAttribArray, (lkGLuint)); LKGL_FN(void, glDisableVertexAttribArray, (lkGLuint));
LKGL_FN(void, glReadPixels, (lkGLint, lkGLint, lkGLsizei, lkGLsizei, lkGLenum, lkGLenum, void *)); LKGL_FN(void, glGetFloatv, (lkGLenum, lkGLfloat *));
static int lk_gpu_st;   /* 0 not tried, 1 ready, -1 failed (CPU path for the rest of the run) */
static int lk_gpu_dbg = -1; static lkGLuint lk_gpu_prog, lk_gpu_tex, lk_gpu_okt; static lkGLint lk_gpu_u[20]; static lkGLint lk_gpu_t23[2];
static const char *lk_gpu_fs = "#version 120\n" @SHADER@;
static void *lk_gpu_fn(const char *n) { void *f = SDL_GL_GetProcAddress(n); if (!f && lk_gpu_dbg) printf("gpu: missing %%s\n", n); return f; }
static int lk_gpu_init(void) {   /* once, inside SDL's GL context */
  SDL_RendererInfo ri; lkGLint ok = 0; lkGLuint vs, fs; char log[1024]; int miss = 0;
  if (lk_gpu_dbg < 0) { const char *e = getenv("LANDSTALKER_GPU_DBG"); lk_gpu_dbg = e ? atoi(e) : 0; }
  if (SDL_GetRendererInfo(s_renderer, &ri) != 0 || strcmp(ri.name, "opengl") != 0) { if (lk_gpu_dbg) printf("gpu: renderer '%%s' is not opengl: CPU filters\n", ri.name ? ri.name : "?"); return -1; }
  #define LKGL_LOAD(n) do { *(void **)&lk_##n = lk_gpu_fn(#n); if (!lk_##n) miss++; } while (0)
  LKGL_LOAD(glCreateShader); LKGL_LOAD(glShaderSource); LKGL_LOAD(glCompileShader); LKGL_LOAD(glGetShaderiv); LKGL_LOAD(glGetShaderInfoLog); LKGL_LOAD(glCreateProgram); LKGL_LOAD(glAttachShader);
  LKGL_LOAD(glLinkProgram); LKGL_LOAD(glGetProgramiv); LKGL_LOAD(glGetProgramInfoLog); LKGL_LOAD(glUseProgram); LKGL_LOAD(glGetUniformLocation); LKGL_LOAD(glUniform1i); LKGL_LOAD(glUniform1f); LKGL_LOAD(glUniform2f);
  LKGL_LOAD(glActiveTexture); LKGL_LOAD(glGenTextures); LKGL_LOAD(glBindTexture); LKGL_LOAD(glTexImage2D); LKGL_LOAD(glTexSubImage2D); LKGL_LOAD(glTexParameteri); LKGL_LOAD(glPixelStorei); LKGL_LOAD(glViewport);
  LKGL_LOAD(glGetIntegerv); LKGL_LOAD(glIsEnabled); LKGL_LOAD(glEnable); LKGL_LOAD(glDisable); LKGL_LOAD(glScissor); LKGL_LOAD(glDrawArrays); LKGL_LOAD(glEnableClientState); LKGL_LOAD(glDisableClientState);
  LKGL_LOAD(glVertexPointer); LKGL_LOAD(glGetPointerv); LKGL_LOAD(glBindBuffer); LKGL_LOAD(glGetError); LKGL_LOAD(glClientActiveTexture); LKGL_LOAD(glGetVertexAttribiv); LKGL_LOAD(glEnableVertexAttribArray);
  LKGL_LOAD(glDisableVertexAttribArray); LKGL_LOAD(glReadPixels); LKGL_LOAD(glGetFloatv);
  #undef LKGL_LOAD
  if (miss) { if (lk_gpu_dbg) printf("gpu: %%d GL functions missing: CPU filters\n", miss); return -1; }
  { static const char *vsrc = "#version 120\nvoid main() { gl_Position = gl_Vertex; }\n"; vs = lk_glCreateShader(0x8B31); lk_glShaderSource(vs, 1, &vsrc, 0); lk_glCompileShader(vs); lk_glGetShaderiv(vs, 0x8B81, &ok);
    if (!ok) { lk_glGetShaderInfoLog(vs, sizeof log, 0, log); printf("gpu: vertex shader failed: %%s\n", log); return -1; } }
  fs = lk_glCreateShader(0x8B30); lk_glShaderSource(fs, 1, &lk_gpu_fs, 0); lk_glCompileShader(fs); lk_glGetShaderiv(fs, 0x8B81, &ok);
  if (!ok) { lk_glGetShaderInfoLog(fs, sizeof log, 0, log); printf("gpu: fragment shader failed: %%s\n", log); return -1; }
  lk_gpu_prog = lk_glCreateProgram(); lk_glAttachShader(lk_gpu_prog, vs); lk_glAttachShader(lk_gpu_prog, fs); lk_glLinkProgram(lk_gpu_prog); lk_glGetProgramiv(lk_gpu_prog, 0x8B82, &ok);
  if (!ok) { lk_glGetProgramInfoLog(lk_gpu_prog, sizeof log, 0, log); printf("gpu: link failed: %%s\n", log); return -1; }
  { static const char *un[20] = { "src", "okm", "texSize", "srcSize", "dstSize", "origin", "mode", "whole", "ssh", "exact", "clsT", "hudT", "uCls", "uNig", "uHud", "uXbr", 0 }; int i; for (i = 0; un[i]; i++) lk_gpu_u[i] = lk_glGetUniformLocation(lk_gpu_prog, un[i]); }
  { lkGLint t0 = 0; lk_glGetIntegerv(0x8069, &t0); lk_glGenTextures(1, &lk_gpu_tex); lk_glGenTextures(1, &lk_gpu_okt);
    lk_glBindTexture(0x0DE1, lk_gpu_tex); lk_glTexImage2D(0x0DE1, 0, 0x1908, 448, 224, 0, 0x80E1, 0x1401, 0);
    lk_glTexParameteri(0x0DE1, 0x2801, 0x2600); lk_glTexParameteri(0x0DE1, 0x2800, 0x2600); lk_glTexParameteri(0x0DE1, 0x2802, 0x812F); lk_glTexParameteri(0x0DE1, 0x2803, 0x812F);
    lk_glBindTexture(0x0DE1, lk_gpu_okt); lk_glTexImage2D(0x0DE1, 0, 0x1909, 448, 224, 0, 0x1909, 0x1401, 0);
    lk_glTexParameteri(0x0DE1, 0x2801, 0x2600); lk_glTexParameteri(0x0DE1, 0x2800, 0x2600); lk_glTexParameteri(0x0DE1, 0x2802, 0x812F); lk_glTexParameteri(0x0DE1, 0x2803, 0x812F);
    lk_glBindTexture(0x0DE1, (lkGLuint)t0); }
  if (lk_gpu_dbg) printf("gpu: ready (renderer %%s)\n", ri.name);
  return 1; }
static long lk_gpu_frames;
/* returns 1 when the destination rectangle was drawn by the GPU (the caller skips the CPU filters) */
static int lk_gpu_present(const uint8_t *fb, int sw, const lk_rect *r, int ow, int oh, int fx) {
  lkGLint prog, act, tex0, tex1, vp[4], sc[4], abuf, vsize, vtype, vstride, unrow, unal, attr[8]; void *vptr; lkGLboolean scis, blend, va, ca, ta0, ta1; int i, exact;
  static const lkGLfloat quad[8] = { -1, -1, 1, -1, -1, 1, 1, 1 };
  if (!lk_gpu_get() || lk_gpu_st < 0 || sw > 448 || r->w < 1 || r->h < 1) return 0;
  if (lk_gpu_st == 0) { SDL_RenderFlush(s_renderer); lk_gpu_st = lk_gpu_init(); if (lk_gpu_st < 0) return 0; }
  SDL_RenderFlush(s_renderer);   /* SDL's queued commands (the clear) first */
  lk_glGetIntegerv(0x8B8D, &prog); lk_glGetIntegerv(0x84E0, &act); lk_glGetIntegerv(0x0BA2, vp); lk_glGetIntegerv(0x0C10, sc); lk_glGetIntegerv(0x8894, &abuf);
  lk_glGetIntegerv(0x0CF2, &unrow); lk_glGetIntegerv(0x0CF5, &unal); scis = lk_glIsEnabled(0x0C11); blend = lk_glIsEnabled(0x0BE2);
  va = lk_glIsEnabled(0x8074); ca = lk_glIsEnabled(0x8076); lk_glGetIntegerv(0x807A, &vsize); lk_glGetIntegerv(0x807B, &vtype); lk_glGetIntegerv(0x807C, &vstride); lk_glGetPointerv(0x808E, &vptr);
  lk_glClientActiveTexture(0x84C0); ta0 = lk_glIsEnabled(0x8078); lk_glClientActiveTexture(0x84C1); ta1 = lk_glIsEnabled(0x8078); lk_glClientActiveTexture(0x84C0);
  for (i = 0; i < 8; i++) { attr[i] = 0; lk_glGetVertexAttribiv((lkGLuint)i, 0x8622, &attr[i]); }
  lk_glActiveTexture(0x84C1); lk_glGetIntegerv(0x8069, &tex1); lk_glActiveTexture(0x84C0); lk_glGetIntegerv(0x8069, &tex0);
  /* our state */
  lk_glBindBuffer(0x8892, 0); lk_glDisable(0x0C11); lk_glDisable(0x0BE2);
  if (ca) lk_glDisableClientState(0x8076); if (ta0) lk_glDisableClientState(0x8078); if (ta1) { lk_glClientActiveTexture(0x84C1); lk_glDisableClientState(0x8078); lk_glClientActiveTexture(0x84C0); }
  for (i = 0; i < 8; i++) if (attr[i]) lk_glDisableVertexAttribArray((lkGLuint)i);
  lk_glPixelStorei(0x0CF2, 0); lk_glPixelStorei(0x0CF5, 4);
  lk_glActiveTexture(0x84C0); lk_glBindTexture(0x0DE1, lk_gpu_tex); lk_glTexSubImage2D(0x0DE1, 0, 0, 0, sw, 224, 0x80E1, 0x1401, fb);
  lk_glActiveTexture(0x84C1); lk_glBindTexture(0x0DE1, lk_gpu_okt); if (lk_ssh_d) lk_glTexSubImage2D(0x0DE1, 0, 0, 0, 448, 224, 0x1909, 0x1401, lk_ssh_ok);
  lk_glUseProgram(lk_gpu_prog);
  exact = (r->w %% sw == 0) && (r->h %% LK_SRC_H == 0);
  lk_glUniform1i(lk_gpu_u[0], 0); lk_glUniform1i(lk_gpu_u[1], 1); lk_glUniform2f(lk_gpu_u[2], 448.0f, 224.0f); lk_glUniform2f(lk_gpu_u[3], (float)sw, 224.0f); lk_glUniform2f(lk_gpu_u[4], (float)r->w, (float)r->h);
  lk_glUniform2f(lk_gpu_u[5], (float)r->x, (float)(oh - r->y - r->h)); lk_glUniform1i(lk_gpu_u[6], fx); lk_glUniform1f(lk_gpu_u[7], (r->h %% LK_SRC_H) == 0 ? 1.0f : 0.0f);
  lk_glUniform1f(lk_gpu_u[8], lk_ssh_d ? (float)(lk_ssh_d * lk_ssh_k) : 0.0f); lk_glUniform1f(lk_gpu_u[9], exact ? 1.0f : 0.0f);
  { extern unsigned lk_ssw_tex(int which); extern int lk_lt_nigfig(void); unsigned ct = lk_ssh_d ? lk_ssw_tex(0) : 0u, ht = ct ? lk_ssw_tex(1) : 0u;   /* LK_SSHARP2 v1: unit 2 = light classes, unit 3 = HUD mask */
    lk_glActiveTexture(0x84C2); lk_glGetIntegerv(0x8069, &lk_gpu_t23[0]); if (ct) lk_glBindTexture(0x0DE1, (lkGLuint)ct); lk_glActiveTexture(0x84C3); lk_glGetIntegerv(0x8069, &lk_gpu_t23[1]); if (ht) lk_glBindTexture(0x0DE1, (lkGLuint)ht); lk_glActiveTexture(0x84C0);
    lk_glUniform1i(lk_gpu_u[10], 2); lk_glUniform1i(lk_gpu_u[11], 3); lk_glUniform1f(lk_gpu_u[12], ct ? 1.0f : 0.0f); lk_glUniform1f(lk_gpu_u[13], (float)lk_lt_nigfig()); lk_glUniform1f(lk_gpu_u[14], ht ? 1.0f : 0.0f); }
  { extern int lk_xbr_get(void); lk_glUniform1f(lk_gpu_u[15], lk_xbr_get() ? 1.0f : 0.0f); }   /* LK_GPU v3: xBR */
  lk_glViewport(r->x, oh - r->y - r->h, r->w, r->h);
  if (!va) lk_glEnableClientState(0x8074);
  lk_glVertexPointer(2, 0x1406, 0, quad); lk_glDrawArrays(0x0005, 0, 4);
  lk_glActiveTexture(0x84C2); lk_glBindTexture(0x0DE1, (lkGLuint)lk_gpu_t23[0]); lk_glActiveTexture(0x84C3); lk_glBindTexture(0x0DE1, (lkGLuint)lk_gpu_t23[1]); lk_glActiveTexture(0x84C0);   /* LK_SSHARP2 v1: restore units 2 / 3 */
  { static int shot = -1; static const char *list; static int fn;   /* test aid LANDSTALKER_PRESENT_SHOT: the presented GPU picture */
    if (shot < 0) { list = getenv("LANDSTALKER_PRESENT_SHOT"); shot = list != 0; }
    extern long lk_ltd_shot_at;   /* LK_LTDATABIN v1 (tools/patch_lights.py): also a picture N frames after each light data load (LANDSTALKER_LIGHTDATA_SHOT) */
    if ((shot && lk_shot_wanted(list, platform_frame_number())) || (lk_ltd_shot_at >= 0 && platform_frame_number() >= lk_ltd_shot_at && (lk_ltd_shot_at = -1, 1))) { uint32_t *b = (uint32_t *)malloc((size_t)r->w * r->h * 4), *t = (uint32_t *)malloc((size_t)r->w * r->h * 4); char pth[700]; const char *d = getenv("LANDSTALKER_SHOT_DIR");
      if (b && t) { int yy; lk_glPixelStorei(0x0D02, 0); lk_glPixelStorei(0x0D05, 4); lk_glReadPixels(r->x, oh - r->y - r->h, r->w, r->h, 0x80E1, 0x1401, b);
        for (yy = 0; yy < r->h; yy++) memcpy(t + (size_t)yy * r->w, b + (size_t)(r->h - 1 - yy) * r->w, (size_t)r->w * 4);
        snprintf(pth, sizeof pth, "%%s/present_%%06ld_gpu.png", d ? d : ".", platform_frame_number()); lk_shot_png(pth, t, r->w, r->h, 1); fn++; }
      free(b); free(t); } }
  /* restore SDL's state */
  lk_glVertexPointer(vsize, (lkGLenum)vtype, vstride, vptr); if (!va) lk_glDisableClientState(0x8074);
  if (ca) lk_glEnableClientState(0x8076); if (ta0) lk_glEnableClientState(0x8078); if (ta1) { lk_glClientActiveTexture(0x84C1); lk_glEnableClientState(0x8078); lk_glClientActiveTexture(0x84C0); }
  for (i = 0; i < 8; i++) if (attr[i]) lk_glEnableVertexAttribArray((lkGLuint)i);
  lk_glUseProgram((lkGLuint)prog);
  lk_glActiveTexture(0x84C1); lk_glBindTexture(0x0DE1, (lkGLuint)tex1); lk_glActiveTexture(0x84C0); lk_glBindTexture(0x0DE1, (lkGLuint)tex0); lk_glActiveTexture((lkGLenum)act);
  lk_glViewport(vp[0], vp[1], vp[2], vp[3]); lk_glScissor(sc[0], sc[1], sc[2], sc[3]); if (scis) lk_glEnable(0x0C11); if (blend) lk_glEnable(0x0BE2);
  lk_glBindBuffer(0x8892, (lkGLuint)abuf); lk_glPixelStorei(0x0CF2, unrow); lk_glPixelStorei(0x0CF5, unal);
  if (lk_gpu_frames++ < 3) { lkGLenum e = lk_glGetError(); if (e) { printf("gpu: GL error %%04X after the first draws: CPU filters from now on\n", (unsigned)e); lk_gpu_st = -1; return 0; } }
  (void)ow; return 1; }

''' % VER
    MODULE = MODULE.replace("@SHADER@", "\n".join('"%s\\n"' % l.replace("\\", "\\\\").replace('"', '\\"') for l in SHADER.strip("\n").split("\n")))
    a = "static void lk_disp_present(const uint8_t *framebuffer) {\n"
    rep(a, "static int lk_shot_png(const char *path, const uint32_t *px, int w, int h, int scale); static int lk_shot_wanted(const char *list, long n);   /* (LK_SHOT, defined below) */\n" + MODULE + a)
    # the GPU draws the destination rectangle instead of the CPU filter bands
    a = "    if ((lk_fx_mode != LK_FX_OFF || lk_sb_cpu) && r.w <= LK_MAXDIM && r.h <= LK_MAXDIM && r.w >= LK_SRC_W && r.h >= LK_SRC_H) {\n        if (!lk_fx_tex || lk_fx_tw != r.w || lk_fx_th != r.h) {"
    rep(a, "    if (lk_gpu_present(framebuffer, sw, &r, ow, oh, (lk_fx_mode != LK_FX_OFF && r.w >= LK_SRC_W && r.h >= LK_SRC_H) ? lk_fx_mode : 0)) { }   /* %s */\n    else " % VER + a.lstrip())
    # test aid: the presented CPU picture
    a = "            SDL_UpdateTexture(lk_fx_tex, NULL, lk_fx_buf, r.w * 4);\n            SDL_Rect d = { r.x, r.y, r.w, r.h }; SDL_RenderCopy(s_renderer, lk_fx_tex, NULL, &d);"
    rep(a, "            { static int shot = -1; static const char *list; if (shot < 0) { list = getenv(\"LANDSTALKER_PRESENT_SHOT\"); shot = list != 0; }   /* %s test aid: the presented CPU picture */\n" % VER +
           "              if (shot && lk_shot_wanted(list, platform_frame_number())) { char pth[700]; const char *dd = getenv(\"LANDSTALKER_SHOT_DIR\"); snprintf(pth, sizeof pth, \"%s/present_%06ld_cpu.png\", dd ? dd : \".\", platform_frame_number()); lk_shot_png(pth, lk_fx_buf, r.w, r.h, 1); } }\n" + a)
    # LK_NOINLINE v1: the Deck's radeonsi driver must not recompile shaders in the background when uniform values change
    a = "    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_AUDIO | SDL_INIT_GAMECONTROLLER) < 0) {"
    rep(a, "#ifndef _WIN32\n    if (!getenv(\"LANDSTALKER_INLINEUNI\")) setenv(\"radeonsi_inline_uniforms\", \"false\", 0);   /* LK_NOINLINE v1 (2026-12-05, user rec_20261205_1853 'erst Betreten ruckelt und knackt, Mercator haengt nachts'): perf showed Mesa's sh_opt threads (LLVM)\n"
           "       recompiling 'inline uniforms' shader variants whenever uniform values change (light counts, sun, key light): emulation time 8..13 ms per frame on the Deck's 4 cores = runs of 20..34 ms frames + empty sound queue;\n"
           "       radeonsi_inline_uniforms=false (driconf option, the env wins; set before SDL creates the GL screen; a player's own value is kept): Mercator walking frames > 20 ms 26 -> 2, sound under-runs 11 -> 1, pictures identical.\n"
           "       LANDSTALKER_INLINEUNI=1 = the driver default (test aid). */\n"
           "    if (!getenv(\"LANDSTALKER_SHADERLLVM\")) setenv(\"AMD_DEBUG\", \"useaco\", 0);   /* LK_ACO v1 (2026-12-05, user: 95 s 'Preparing Lighting' after the build): radeonsi compiles with ACO instead of LLVM:\n"
           "       cold shader cache 67 s -> 17 s on the Deck, pictures identical (7 frames of rec_20261205_1853), frame times equal or better; a player's own AMD_DEBUG is kept; other drivers ignore it.\n"
           "       LANDSTALKER_SHADERLLVM=1 = the driver default (test aid). */\n#endif\n" + a)
    # OpenGL renderer when the option is on (Windows defaults to Direct3D)
    a = "    s_renderer = SDL_CreateRenderer(s_window, -1,\n        SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC);"
    rep(a, "    { extern int lk_gpu_get(void); if (lk_gpu_get() && !getenv(\"SDL_RENDER_DRIVER\")) SDL_SetHint(SDL_HINT_RENDER_DRIVER, \"opengl\"); }   /* %s: the GPU filters need SDL's OpenGL renderer */\n" % VER + a +
           "\n    if (!s_renderer) { SDL_SetHint(SDL_HINT_RENDER_DRIVER, \"\"); s_renderer = SDL_CreateRenderer(s_window, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC); }   /* (no OpenGL: any renderer, CPU filters) */")
    open(p, "w").write(s)
    print("platform_sdl.c patched:", VER)
else:
    print("platform_sdl.c already patched:", VER)

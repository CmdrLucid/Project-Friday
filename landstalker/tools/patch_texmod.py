#!/usr/bin/env python3
"""LK_TEXMOD v1 (2026-12-13, user: 'direkt mit dem Einbau anfangen'; HANDOFF NEXT -429): TEXTURE MODS in the game, stage R1 = whole room BLOCKS replaced
at the normal picture size (1x), on the GPU picture path AND the CPU one, light / water / clouds / Day & Night stay on (the replaced colour goes in
where the palette colour went in; the light classes keep the ORIGINAL pixel's palette index).
Data: <exe dir>/lang/texmods.dat (tools/texmodpack.py, from the player's <mods>/textures/**/<key>.png at every start through tools/modlayer.py sync;
LANDSTALKER_TEXMODS=<file> = another pack, =0 = off).  No file = nothing changes (bit exact: every new path is behind lk_tx_rn > 0).
- Room load (lk_o_room_load): the room's block table is its group's PRIMARY list followed by one SECONDARY list (room table entry byte 4 = group, byte 7 >> 5
  = secondary; the primary count = the first word of the compressed primary list, as romgfx.bigtiles); every block id 0..1023 -> (group, list, index) ->
  the pack entry -> lk_tx_atl (1024 x 256 RGBA, block b at ((b & 63) * 16, (b >> 6) * 16); a 2x / 4x entry is box-averaged down, a pixel is opaque when at
  least half of its sub pixels are).  Own editor rooms use their template room's lists (lk_or_tpl), so a mod reaches them too.
- lk_o_build: lk_tx_cell[layer][row][column] = block id * 4 + quarter + 1 for every placed tile (layer 0 = plane A / FG $FF7C02, 1 = plane B / BG $FFA6CA).
- Colour: a layer pixel (src 2 / 3) whose block has an opaque replacement pixel there takes that colour times the FADE FACTOR of the frame
  (per channel: sum of the shown room colours 2..14 / sum of the room's base colours 2..14, x256, 0..1024), so fades / flashes still darken / brighten it.
  CPU: lk_own_row after its colour pick.  GPU (patch_gpucomp.py shader): the same after the palette lookup, cell map on texture unit 19 (txc), atlas on 20 (txa),
  uTx / uTf; the atlas is uploaded only when a room changes it (lk_tx_ver).  GPUs with fewer than 21 texture units: the GPU lines leave mods out (printed once).
Not yet: the HD picture (2x / 4x shown at full detail; HANDOFF -429 way B), screens outside the map renderer, palette animation of replaced pixels (only the
fade factor follows the palette).  Run after patch_gpucomp.py, patch_ownroom.py, patch_lightpre.py.  Idempotent.  usage: patch_texmod.py path/to/genrecomp"""
import os, sys

VER = "LK_TEXMOD v2"   # v2 (2026-12-13, user: 'den Ein-/Ausschalter machen'): on / off at once from the Mod Workshop (lk_tx_enable), pack flag = start state
root = sys.argv[1]


def rep(s, old, new, what, after_line=False):
    assert s.count(old) == 1, "%s: anchor found %d times" % (what, s.count(old))
    if after_line:   # insert `new` after the whole line that contains `old`
        i = s.index(old); j = s.index("\n", i) + 1
        return s[:j] + new + s[j:]
    return s.replace(old, new)


# ---------------------------------------------------------------- vdp_render.c: pack, room table, cells, CPU colour
p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER not in s:
    CORE = r'''/* LK_TEXMOD v2 (tools/patch_texmod.py): texture mods, whole blocks replaced at 1x (lk_tx_*) */
extern int lk_tx_path(char *b, int n);   /* platform_sdl.c: <exe dir>/lang/texmods.dat */
typedef struct { uint32_t key; int n; const uint8_t *px; } lk_tx_e;   /* key = group << 24 | list << 16 | index (list 0xFF = primary) */
static lk_tx_e *lk_tx_ent; static int lk_tx_ne, lk_tx_st, lk_tx_off, lk_tx_last = -2;   /* st: 0 = not loaded yet, 1 = loaded, -1 = no pack; off: switched off (Mod Workshop, pack flag); last: the room of the atlas */
int lk_tx_rn;   /* replaced blocks of the current room (0 = every texmod path is skipped) */
long lk_tx_ver;   /* +1 every time lk_tx_atl changes (the GPU uploads it then) */
uint8_t lk_tx_atl[256 * 1024 * 4];   /* the room's replacement blocks at 1x, RGBA */
uint16_t lk_tx_cell[2][152][304];   /* block id * 4 + quarter + 1 of every placed tile (0 = none); [0] = plane A (lk_o_pa), [1] = plane B */
static int lk_tx_base[13][3], lk_tx_f[3] = { 256, 256, 256 }; static long lk_tx_ffr = -9;   /* the room's base colours 2..14 (RGB), the fade factor x256 (for lk_tx_ver lk_tx_ffr) */
static void lk_tx_load(void) {
  char path[1024]; FILE *f; long sz; uint8_t *d; int i, n, ok = 1; const char *e = getenv("LANDSTALKER_TEXMODS");   /* texture mods: =file another pack (test aid), =0 off */
  lk_tx_st = -1;
  if (e && !strcmp(e, "0")) return;
  if (e && *e) snprintf(path, sizeof path, "%s", e); else if (!lk_tx_path(path, (int)sizeof path)) return;
  f = fopen(path, "rb"); if (!f) return;
  fseek(f, 0, SEEK_END); sz = ftell(f); fseek(f, 0, SEEK_SET);
  if (sz < 12 || sz > (1L << 30) || !(d = (uint8_t *)malloc((size_t)sz))) { fclose(f); return; }
  if (fread(d, 1, (size_t)sz, f) != (size_t)sz || memcmp(d, "LKTX", 4) || d[4] != 1) { fclose(f); free(d); printf("texmod: %s unreadable\n", path); return; }
  fclose(f); n = d[8] | d[9] << 8 | d[10] << 16 | d[11] << 24;
  if (n <= 0 || n > 200000 || !(lk_tx_ent = (lk_tx_e *)calloc((size_t)n, sizeof *lk_tx_ent))) { free(d); return; }
  { long pos = 12; for (i = 0; i < n; i++) { int N; if (pos + 8 > sz) { ok = 0; break; } N = d[pos + 4]; if (N != 1 && N != 2 && N != 4) { ok = 0; break; }
      lk_tx_ent[i].key = (uint32_t)d[pos] << 24 | (uint32_t)d[pos + 1] << 16 | (uint32_t)(d[pos + 2] | d[pos + 3] << 8); lk_tx_ent[i].n = N; lk_tx_ent[i].px = d + pos + 8;
      pos += 8 + 256L * N * N * 4; if (pos > sz) { ok = 0; break; } } }
  if (!ok) { printf("texmod: %s is damaged (entry %d)\n", path, i); free(lk_tx_ent); lk_tx_ent = 0; free(d); return; }
  lk_tx_ne = n; lk_tx_st = 1; lk_tx_off = d[5] & 1; printf("texmod: %d replaced blocks from %s%s\n", n, path, lk_tx_off ? " (switched off)" : ""); }
static const lk_tx_e *lk_tx_find(uint32_t key) { int lo = 0, hi = lk_tx_ne - 1; while (lo <= hi) { int m = (lo + hi) / 2; if (lk_tx_ent[m].key == key) return &lk_tx_ent[m]; if (lk_tx_ent[m].key < key) lo = m + 1; else hi = m - 1; } return 0; }
static void lk_tx_room(int room) {   /* lk_o_room_load: the room's replacement atlas */
  uint32_t e, bl, lst, prim; int grp, sec, np, b, had = lk_tx_rn > 0;
  if (lk_tx_st == 0) lk_tx_load();
  if (lk_tx_st < 0 || room == lk_tx_last) return;
  if (lk_tx_off) { lk_tx_last = -2; if (had) { lk_tx_rn = 0; lk_tx_ver++; } return; }
  lk_tx_last = room; lk_tx_rn = 0; memset(lk_tx_atl, 0, sizeof lk_tx_atl);
  e = OL(0xA0A00) + 8u * (uint32_t)lk_or_tpl(room); grp = OB(e + 4); sec = OB(e + 7) >> 5;
  bl = OL(0x1AF800); lst = OL(bl + 4u * (uint32_t)grp); prim = OL(lst); np = OW(prim);
  for (b = 0; b < 1024; b++) {
    const lk_tx_e *t = lk_tx_find(b < np ? ((uint32_t)grp << 24 | 0xFFu << 16 | (uint32_t)b) : ((uint32_t)grp << 24 | (uint32_t)sec << 16 | (uint32_t)(b - np))); int x, y, N;
    if (!t) continue; N = t->n;
    for (y = 0; y < 16; y++) for (x = 0; x < 16; x++) { int sx, sy, r = 0, g = 0, bb = 0, a = 0; uint8_t *o = &lk_tx_atl[(((b >> 6) * 16 + y) * 1024 + (b & 63) * 16 + x) * 4];
      for (sy = 0; sy < N; sy++) for (sx = 0; sx < N; sx++) { const uint8_t *q = t->px + (((size_t)(y * N + sy) * 16 * N) + x * N + sx) * 4; if (q[3]) { r += q[0]; g += q[1]; bb += q[2]; a++; } }
      if (a * 2 >= N * N && a) { o[0] = (uint8_t)(r / a); o[1] = (uint8_t)(g / a); o[2] = (uint8_t)(bb / a); o[3] = 255; } }
    lk_tx_rn++; }
  if (lk_tx_rn || had) lk_tx_ver++;
  if (getenv("LANDSTALKER_TEXMOD_LOG")) printf("texmod: room %d (group %02X, secondary %d, %d primary blocks): %d blocks replaced\n", room, grp, sec, np, lk_tx_rn); }   /* test aid: one line per room load */
int lk_tx_count(void) { if (lk_tx_st == 0) lk_tx_load(); return lk_tx_st > 0 ? lk_tx_ne : 0; }   /* the Mod Workshop's Mods page: replaced blocks in the pack */
int lk_tx_on(void) { if (lk_tx_st == 0) lk_tx_load(); return !lk_tx_off; }
void lk_tx_enable(int on) {   /* the Mod Workshop's Textures switch: at once (the atlas of the current room is built / dropped now) */
  if (lk_tx_st == 0) lk_tx_load(); lk_tx_off = !on; lk_tx_last = -2;
  if (!on) { if (lk_tx_rn) { lk_tx_rn = 0; lk_tx_ver++; } } else if (lk_o_room >= 0) lk_tx_room(lk_o_room);
  printf("texmod: switched %s (%d blocks in this room)\n", on ? "on" : "off", lk_tx_rn); }
static void lk_tx_setbase(const int *pal) { int i; for (i = 0; i < 13; i++) { int c = pal[2 + i]; uint32_t v = (uint32_t)pixel_lut[1][((c >> 9) & 7) << 6 | ((c >> 5) & 7) << 3 | ((c >> 1) & 7)]; lk_tx_base[i][0] = (int)(v >> 16 & 255); lk_tx_base[i][1] = (int)(v >> 8 & 255); lk_tx_base[i][2] = (int)(v & 255); } lk_tx_ffr = -9; }
'''
    s = rep(s, "static void lk_o_room_load(int room) {", CORE + "static void lk_o_room_load(int room) {", "room_load def")
    s = rep(s, "  lk_o_room = room;\n}", "  lk_o_room = room;\n  lk_tx_room(room);   /* " + VER + " */\n}", "room_load end")
    s = rep(s, "memset(lk_o_pa, 0, sizeof lk_o_pa); memset(lk_o_pb, 0, sizeof lk_o_pb);",
            "memset(lk_o_pa, 0, sizeof lk_o_pa); memset(lk_o_pb, 0, sizeof lk_o_pb); if (lk_tx_rn) memset(lk_tx_cell, 0, sizeof lk_tx_cell);   /* " + VER + " */", "build clear")
    s = rep(s, "(lay ? lk_o_pa : lk_o_pb)[rr][cc] = 0x10000u | (uint32_t)w;",
            "{ (lay ? lk_o_pa : lk_o_pb)[rr][cc] = 0x10000u | (uint32_t)w; if (lk_tx_rn) lk_tx_cell[lay ? 0 : 1][rr][cc] = (uint16_t)(id * 4 + k + 1); }   /* " + VER + " */", "build cell")
    s = rep(s, "  for (i = 0; i < 13; i++) pal[2 + i] = OW(pbase + 2u * (uint32_t)i);",
            "  for (i = 0; i < 13; i++) pal[2 + i] = OW(pbase + 2u * (uint32_t)i);\n  if (lk_tx_rn) lk_tx_setbase(pal);   /* " + VER + ": the room's base colours (fade factor of replaced pixels) */", "palette base")
    PX = r'''static PIXEL_OUT_T lk_o_pix[64];
static void lk_tx_fade(void) {   /* LK_TEXMOD v2: the frame's fade factor (shown room colours 2..14 / base colours) x256 per channel */
  static PIXEL_OUT_T last[13]; int i, c, sc[3] = { 0, 0, 0 }, sb[3] = { 0, 0, 0 }; if (lk_tx_ffr == lk_tx_ver && !memcmp(last, &lk_o_pix[2], sizeof last)) return; lk_tx_ffr = lk_tx_ver; memcpy(last, &lk_o_pix[2], sizeof last);   /* again whenever the shown colours change (not once per frame: the CPU lines and the GPU upload must see the same factor) */
  for (i = 0; i < 13; i++) { uint32_t v = (uint32_t)lk_o_pix[2 + i]; sc[0] += (int)(v >> 16 & 255); sc[1] += (int)(v >> 8 & 255); sc[2] += (int)(v & 255); for (c = 0; c < 3; c++) sb[c] += lk_tx_base[i][c]; }
  for (c = 0; c < 3; c++) { int f = sb[c] > 0 ? (int)((long)sc[c] * 256 / sb[c]) : 256; lk_tx_f[c] = f < 0 ? 0 : f > 1024 ? 1024 : f; } }
int lk_tx_gpu(const uint8_t **atl, long *ver, int *f) { if (lk_tx_rn <= 0) return 0; lk_tx_fade(); *atl = lk_tx_atl; *ver = lk_tx_ver; f[0] = lk_tx_f[0]; f[1] = lk_tx_f[1]; f[2] = lk_tx_f[2]; return 1; }   /* for the GPU picture (platform_sdl.c lk_tx_gcup) */
const uint16_t *lk_tx_cells(void) { return &lk_tx_cell[0][0][0]; }
static PIXEL_OUT_T lk_tx_px(int lay, int U, int V, PIXEL_OUT_T col) {   /* the colour of a layer pixel at picture position (U, V): its block's replacement, or col */
  int v, b, k; const uint8_t *q; if (U < 0 || V < 0 || U >= 2432 || V >= 1216) return col;
  v = lk_tx_cell[lay][V >> 3][U >> 3]; if (!v) return col; v--; b = v >> 2; k = v & 3;
  q = &lk_tx_atl[(((b >> 6) * 16 + (k >> 1) * 8 + (V & 7)) * 1024 + (b & 63) * 16 + (k & 1) * 8 + (U & 7)) * 4]; if (!q[3]) return col;
  lk_tx_fade();
  { int r = q[0] * lk_tx_f[0] >> 8, g = q[1] * lk_tx_f[1] >> 8, bb = q[2] * lk_tx_f[2] >> 8; if (r > 255) r = 255; if (g > 255) g = 255; if (bb > 255) bb = 255;
    return (PIXEL_OUT_T)(((uint32_t)col & 0xFF000000u) | (uint32_t)r << 16 | (uint32_t)g << 8 | (uint32_t)bb); } }
'''
    s = rep(s, "static PIXEL_OUT_T lk_o_pix[64];", PX, "lk_o_pix def")
    s = rep(s, "      col = black ? (margin ? (lk_o_regvdp ?",
            "      if (lk_tx_rn && !black && (src == 2 || src == 3)) col = (int)lk_tx_px(src - 2, ubase + x - lk_sm_sxn, vbase - lk_sm_syn, (PIXEL_OUT_T)col);   /* " + VER + ": a replaced block pixel (before the light / water / clouds) */\n",
            "cpu colour", after_line=True)
    open(p, "w").write(s); print("patch_texmod: vdp_render.c patched")
else:
    print("patch_texmod: vdp_render.c already patched")

# ---------------------------------------------------------------- platform_sdl.c: pack path, GPU shader + upload
p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
if VER not in s:
    s = rep(s, '"uniform float uMode; uniform vec4 uFig[8];',
            '"uniform sampler2D txc; uniform sampler2D txa; uniform float uTx; uniform vec3 uTf;\\n"   /* ' + VER + ' */\n"uniform float uMode; uniform vec4 uFig[8];', "shader uniforms")
    SH = ('"  if (uTx > 0.5 && !black && (src == 2.0 || src == 3.0)) { float Ux = U0 + i; if (Ux >= 0.0 && V >= 0.0 && Ux < 2432.0 && V < 1216.0) { float tc = floor(Ux / 8.0), tr = floor(V / 8.0);\\n"\n'
          '"    vec4 cv = texture2D(txc, vec2((tc + 0.5) / 304.0, (tr + (src - 2.0) * 152.0 + 0.5) / 304.0)); float cn = by(cv.r) + 256.0 * by(cv.g);\\n"\n'
          '"    if (cn > 0.5) { cn -= 1.0; float bn = floor(cn / 4.0), kq = cn - 4.0 * bn; vec2 ap = vec2(mod(bn, 64.0) * 16.0 + mod(kq, 2.0) * 8.0 + Ux - tc * 8.0, floor(bn / 64.0) * 16.0 + floor(kq / 2.0) * 8.0 + V - tr * 8.0);\\n"\n'
          '"      vec4 tx = texture2D(txa, (ap + 0.5) / vec2(1024.0, 256.0)); if (tx.a > 0.5) col = min(floor(by3(tx.rgb) * uTf / 256.0), vec3(255.0)); } } }\\n"   /* ' + VER + ': a replaced block pixel (lk_tx_px) */\n')
    s = rep(s, '"  vec3 col = black ? by3(margin ? rowt(5.0, line).rgb : rowt(6.0, line).rgb) : by3(texture2D(pal, vec2((pick + 0.5) / 64.0, (line + 0.5) / 224.0)).rgb);\\n"',
            SH, "shader colour", after_line=True)
    UP = r'''/* LK_TEXMOD v2 (tools/patch_texmod.py) */
int lk_tx_path(char *b, int n) { char *bp = SDL_GetBasePath(); snprintf(b, (size_t)n, "%slang/texmods.dat", bp ? bp : "./"); if (bp) SDL_free(bp); return 1; }
extern int lk_tx_gpu(const uint8_t **atl, long *ver, int *f); extern const uint16_t *lk_tx_cells(void);
static void lk_tx_gcup(void) {   /* inside lk_gc_upload (program in use): cell map unit 19, atlas unit 20, uTx / uTf */
  static int st = 0; static lkGLuint tc, ta; static lkGLint ux = -1, uf = -1, us0 = -1, us1 = -1; static long upv = -1; static uint8_t cb[304 * 304 * 4];
  const uint8_t *atl; long ver; int f[3], i, on;
  if (st == 0) { lkGLint mu = 0; lk_glGetIntegerv(0x8872, &mu); ux = lk_glGetUniformLocation(lk_gc_prog, "uTx"); uf = lk_glGetUniformLocation(lk_gc_prog, "uTf"); us0 = lk_glGetUniformLocation(lk_gc_prog, "txc"); us1 = lk_glGetUniformLocation(lk_gc_prog, "txa");
    if (mu < 21) { st = -1; printf("texmod: the GPU has %d texture units (21 needed): the GPU picture shows no texture mods\n", (int)mu); }
    else { lkGLint act = 0; lk_glGetIntegerv(0x84E0, &act); lk_glActiveTexture(0x84D3); tc = lk_glt_tex(304, 304, 0x1908, 0x1908); lk_glActiveTexture(0x84D4); ta = lk_glt_tex(1024, 256, 0x1908, 0x1908); lk_glActiveTexture((lkGLenum)act); st = 1; } }
  on = st > 0 && lk_tx_gpu(&atl, &ver, f);
  if (ux >= 0) lk_glUniform1f(ux, on ? 1.0f : 0.0f);
  if (!on) return;
  { const uint16_t *c = lk_tx_cells(); for (i = 0; i < 2 * 152 * 304; i++) { cb[4 * i] = (uint8_t)c[i]; cb[4 * i + 1] = (uint8_t)(c[i] >> 8); cb[4 * i + 2] = 0; cb[4 * i + 3] = 255; } }
  { lkGLint act = 0; lk_glGetIntegerv(0x84E0, &act);
    lk_glActiveTexture(0x84D3); lk_glBindTexture(0x0DE1, tc); lk_glTexSubImage2D(0x0DE1, 0, 0, 0, 304, 304, 0x1908, 0x1401, cb);
    lk_glActiveTexture(0x84D4); lk_glBindTexture(0x0DE1, ta); if (ver != upv) { upv = ver; lk_glTexSubImage2D(0x0DE1, 0, 0, 0, 1024, 256, 0x1908, 0x1401, atl); }
    lk_glActiveTexture((lkGLenum)act); }
  if (us0 >= 0) lk_glUniform1i(us0, 19); if (us1 >= 0) lk_glUniform1i(us1, 20); if (uf >= 0) lk_glUniform3f(uf, (float)f[0], (float)f[1], (float)f[2]); }
'''
    s = rep(s, "static void lk_gc_upload(void) {", UP + "static void lk_gc_upload(void) {", "upload def")
    s = rep(s, "lk_glUseProgram(lk_gc_prog); for (i = 0; i < LK_GC_NT; i++) lk_glUniform1i(lk_gc_u[i], i);",
            "lk_glUseProgram(lk_gc_prog); for (i = 0; i < LK_GC_NT; i++) lk_glUniform1i(lk_gc_u[i], i); lk_tx_gcup();   /* " + VER + " */", "upload call")
    open(p, "w").write(s); print("patch_texmod: platform_sdl.c patched")
else:
    print("patch_texmod: platform_sdl.c already patched")

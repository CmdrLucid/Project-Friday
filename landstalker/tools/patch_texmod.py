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

VER = "LK_TEXMOD v5"   # v5 (2026-12-13, user: 'Textur muss auch im eigenen Raumeditor'): own rooms (pixel origins from the room kit catalogue BORG)
# v4   # v4 (2026-12-13, material mods): pack v2 = per block flags (ground layer only, tint to the room palette), colour mask, reference palette
# v3   # v3 (2026-12-13, user: 'die hoehere Aufloesung ... die machen wir zuerst', CRT filters must keep working): the HD picture (2x / 4x replaced blocks at full detail after the light)
VER2 = "LK_TEXMOD v2"   # v2 (2026-12-13, user: 'den Ein-/Ausschalter machen'): on / off at once from the Mod Workshop (lk_tx_enable), pack flag = start state
root = sys.argv[1]


def rep(s, old, new, what, after_line=False):
    assert s.count(old) == 1, "%s: anchor found %d times" % (what, s.count(old))
    if after_line:   # insert `new` after the whole line that contains `old`
        i = s.index(old); j = s.index("\n", i) + 1
        return s[:j] + new + s[j:]
    return s.replace(old, new)


# ---------------------------------------------------------------- late (after patch_rashader.py): RetroArch presets get the HD picture
if len(sys.argv) > 2 and sys.argv[2] == "late":
    p = os.path.join(root, "src/platform_sdl.c")
    s = open(p).read()
    if VER + " late" not in s:
        s = rep(s, "static unsigned lk_rs_tin, lk_rs_tout, lk_rs_fbo;", "static int lk_tx_hdcur;   /* " + VER + " late: scale of the picture on unit 0 (1 or the HD picture's N) */\nstatic unsigned lk_rs_tin, lk_rs_tout, lk_rs_fbo;", "hdcur decl")
        s = rep(s, "if (lk_rs_iw != sw) { lk_rs_iw = sw; lk_glBindTexture(0x0DE1, lk_rs_tin); lk_glTexImage2D(0x0DE1, 0, 0x8058, sw, 224, 0, 0x80E1, 0x1401, 0);",
                "if (lk_rs_iw != sw * lk_tx_hdcur) { lk_rs_iw = sw * lk_tx_hdcur; lk_glBindTexture(0x0DE1, lk_rs_tin); lk_glTexImage2D(0x0DE1, 0, 0x8058, sw * lk_tx_hdcur, 224 * lk_tx_hdcur, 0, 0x80E1, 0x1401, 0);   /* " + VER + " late: the HD picture */", "rs tin")
        s = rep(s, "glBlitFB(0, 0, sw, 224, 0, 224, sw, 0, 0x4000, 0x2600);", "glBlitFB(0, 0, sw * lk_tx_hdcur, 224 * lk_tx_hdcur, 0, 224 * lk_tx_hdcur, sw * lk_tx_hdcur, 0, 0x4000, 0x2600);", "rs blit")
        s = rep(s, "lk_rs_img in = { lk_rs_tin, 0x8058, (unsigned)sw, 224 }", "lk_rs_img in = { lk_rs_tin, 0x8058, (unsigned)(sw * lk_tx_hdcur), (unsigned)(224 * lk_tx_hdcur) }", "rs in")
        open(p, "w").write(s); print("patch_texmod: platform_sdl.c late part patched")
    else:
        print("patch_texmod: platform_sdl.c late part already patched")
    sys.exit(0)

# ---------------------------------------------------------------- vdp_render.c: pack, room table, cells, CPU colour
p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER not in s:
    CORE = r'''/* LK_TEXMOD v2 (tools/patch_texmod.py): texture mods, whole blocks replaced at 1x (lk_tx_*) */
extern int lk_tx_path(char *b, int n);   /* platform_sdl.c: <exe dir>/lang/texmods.dat */
typedef struct { uint32_t key; int n, fl, cm; uint16_t ref[13]; const uint8_t *px; } lk_tx_e;   /* v4: fl 1 = ground (BG) layer only, 2 = tint to the room's palette; cm = the surface's colours; ref = colours 2..14 it was matched to */   /* key = group << 24 | list << 16 | index (list 0xFF = primary) */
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
  if (fread(d, 1, (size_t)sz, f) != (size_t)sz || memcmp(d, "LKTX", 4) || (d[4] != 1 && d[4] != 2)) { fclose(f); free(d); printf("texmod: %s unreadable\n", path); return; }
  fclose(f); n = d[8] | d[9] << 8 | d[10] << 16 | d[11] << 24;
  if (n <= 0 || n > 200000 || !(lk_tx_ent = (lk_tx_e *)calloc((size_t)n, sizeof *lk_tx_ent))) { free(d); return; }
  { long pos = 12, hs = d[4] >= 2 ? 36 : 8; for (i = 0; i < n; i++) { int N, q; if (pos + hs > sz) { ok = 0; break; } N = d[pos + 4]; if (N != 1 && N != 2 && N != 4) { ok = 0; break; }
      if (hs == 36) { lk_tx_ent[i].fl = d[pos + 5]; lk_tx_ent[i].cm = d[pos + 6] | d[pos + 7] << 8; for (q = 0; q < 13; q++) lk_tx_ent[i].ref[q] = (uint16_t)(d[pos + 8 + 2 * q] | d[pos + 9 + 2 * q] << 8); }
      lk_tx_ent[i].key = (uint32_t)d[pos] << 24 | (uint32_t)d[pos + 1] << 16 | (uint32_t)(d[pos + 2] | d[pos + 3] << 8); lk_tx_ent[i].n = N; lk_tx_ent[i].px = d + pos + hs;
      pos += hs + 256L * N * N * 4; if (pos > sz) { ok = 0; break; } } }
  if (!ok) { printf("texmod: %s is damaged (entry %d)\n", path, i); free(lk_tx_ent); lk_tx_ent = 0; free(d); return; }
  lk_tx_ne = n; lk_tx_st = 1; lk_tx_off = d[5] & 1; printf("texmod: %d replaced blocks from %s%s\n", n, path, lk_tx_off ? " (switched off)" : ""); }
static const lk_tx_e *lk_tx_find(uint32_t key) { int lo = 0, hi = lk_tx_ne - 1; while (lo <= hi) { int m = (lo + hi) / 2; if (lk_tx_ent[m].key == key) return &lk_tx_ent[m]; if (lk_tx_ent[m].key < key) lo = m + 1; else hi = m - 1; } return 0; }
int lk_tx_hn = 1; uint8_t *lk_tx_atlh;   /* LK_TEXMOD v3: the room's HD scale (largest painted scale of its blocks, 1 / 2 / 4) and its HD atlas (1024 N x 256 N RGBA) */
uint8_t lk_tx_idb[224 * 448 * 4]; long lk_tx_idfr[224];   /* the CPU lines' replaced pixels: atlas position (x | (x >> 8) + 8 | y) per screen pixel, frame stamp per line */
static uint8_t lk_tx_gonly[1024]; static int lk_tx_tint[1024][3];   /* v4: per block of the room: ground layer only; tint x256 per channel */
static void lk_tx_tintof(const lk_tx_e *t, const int *cur, int *f) {   /* the room's colours / the reference colours of the surface's palette entries, x256 (64..1024) */
  int c, i, sc[3] = { 0, 0, 0 }, sr[3] = { 0, 0, 0 }; f[0] = f[1] = f[2] = 256; if (!(t->fl & 2) || !t->cm) return;
  for (i = 0; i < 13; i++) if (t->cm >> (i + 2) & 1) { int w = t->ref[i]; uint32_t vr = (uint32_t)pixel_lut[1][((w >> 9) & 7) << 6 | ((w >> 5) & 7) << 3 | ((w >> 1) & 7)], vc = (uint32_t)pixel_lut[1][((cur[i] >> 9) & 7) << 6 | ((cur[i] >> 5) & 7) << 3 | ((cur[i] >> 1) & 7)];
    for (c = 0; c < 3; c++) { sr[c] += (int)(vr >> (16 - 8 * c) & 255); sc[c] += (int)(vc >> (16 - 8 * c) & 255); } }
  for (c = 0; c < 3; c++) { int v = sr[c] > 0 ? (int)((long)sc[c] * 256 / sr[c]) : 256; f[c] = v < 64 ? 64 : v > 1024 ? 1024 : v; } }
static void lk_tx_room(int room);
/* LK_TEXMOD v5: OWN ROOMS (room editor): the game draws them from a composed picture; the composer keeps per pixel its ORIGIN (room kit catalogue BORG:
   key of the source block + pixel in it + layer, tools/roomkit_cat.py / ownroom_compose.c); here every used source block with a pack entry gets an
   atlas slot (tinted to its source room's palette) and lk_tx_omap says per picture pixel where its replacement is (ax | ay << 10 | 1 << 20, 0 = none) */
extern int lk_or_orgs(int room, const uint32_t **org, int *W, int *H, int *U0, int *V0); extern int lk_or_borgkey(uint32_t ref, uint32_t *key, int *palroom);
static uint32_t *lk_tx_omap; static const uint32_t *lk_tx_oro; static int lk_tx_oW, lk_tx_oH, lk_tx_oU0, lk_tx_oV0, lk_tx_oroom = -1;
static int lk_tx_ownroom(int room) {   /* 1 = room is an own room (handled here) */
  const uint32_t *org; int W, H, U0, V0, i, N = 1, ns = 0, had = lk_tx_rn > 0; static int16_t slot[65536]; static uint32_t skey[1024]; static int spal[1024]; static uint8_t sused[1024];
  if (!lk_or_orgs(room, &org, &W, &H, &U0, &V0)) { if (lk_tx_omap) { free(lk_tx_omap); lk_tx_omap = 0; lk_tx_oro = 0; lk_tx_oroom = -1; } return 0; }
  if (org == lk_tx_oro && room == lk_tx_oroom) return 1;
  free(lk_tx_omap); lk_tx_omap = 0; lk_tx_oro = org; lk_tx_oroom = room; lk_tx_last = -2; lk_tx_rn = 0; lk_tx_hn = 1;
  memset(lk_tx_atl, 0, sizeof lk_tx_atl); memset(lk_tx_gonly, 0, sizeof lk_tx_gonly); memset(sused, 0, sizeof sused);
  for (i = 0; i < 65536; i++) slot[i] = -2;   /* -2 not looked up, -1 no replacement */
  for (i = 0; i < W * H; i++) { uint32_t o = org[i], ref = o >> 9; uint32_t key; int pr; const lk_tx_e *t;
    if (!o || ref >= 65536 || slot[ref] != -2) continue; slot[ref] = -1;
    if (ns >= 1024 || !lk_or_borgkey(ref, &key, &pr) || !(t = lk_tx_find(key))) continue;
    slot[ref] = (int16_t)ns; skey[ns] = key; spal[ns] = pr; if (t->n > N) N = t->n; ns++; }
  if (!ns) { if (had) lk_tx_ver++; return 1; }
  { const char *e = getenv("LANDSTALKER_TEXMOD_HD"); if (e && *e == '0') N = 1; }
  free(lk_tx_atlh); lk_tx_atlh = N > 1 ? (uint8_t *)calloc((size_t)1024 * N * 256 * N, 4) : 0; if (!lk_tx_atlh) N = 1;
  for (i = 0; i < ns; i++) { const lk_tx_e *t = lk_tx_find(skey[i]); int x, y, n = t->n, cur[13], q; uint32_t e = OL(0xA0A00) + 8u * (uint32_t)spal[i], pb = 0x11C926u + 26u * (uint32_t)OB(e + 5);
    for (q = 0; q < 13; q++) cur[q] = OW(pb + 2u * (uint32_t)q); lk_tx_tintof(t, cur, lk_tx_tint[i]); lk_tx_gonly[i] = (uint8_t)(t->fl & 1);
    for (y = 0; y < 16; y++) for (x = 0; x < 16; x++) { int sx, sy, r = 0, g = 0, bb = 0, a = 0; uint8_t *o = &lk_tx_atl[(((i >> 6) * 16 + y) * 1024 + (i & 63) * 16 + x) * 4];
      for (sy = 0; sy < n; sy++) for (sx = 0; sx < n; sx++) { const uint8_t *qq = t->px + (((size_t)(y * n + sy) * 16 * n) + x * n + sx) * 4; if (qq[3]) { r += qq[0]; g += qq[1]; bb += qq[2]; a++; } }
      if (a * 2 >= n * n && a) { int v0 = r / a * lk_tx_tint[i][0] >> 8, v1 = g / a * lk_tx_tint[i][1] >> 8, v2 = bb / a * lk_tx_tint[i][2] >> 8; o[0] = (uint8_t)(v0 > 255 ? 255 : v0); o[1] = (uint8_t)(v1 > 255 ? 255 : v1); o[2] = (uint8_t)(v2 > 255 ? 255 : v2); o[3] = 255; } }
    if (N > 1) for (y = 0; y < 16 * N; y++) for (x = 0; x < 16 * N; x++) { uint8_t *o = &lk_tx_atlh[(((size_t)(i >> 6) * 16 * N + y) * 1024 * N + (size_t)(i & 63) * 16 * N + x) * 4]; const uint8_t *qq = t->px + (((size_t)(y * n / N) * 16 * n) + x * n / N) * 4; int c;
      for (c = 0; c < 3; c++) { int v = qq[c] * lk_tx_tint[i][c] >> 8; o[c] = (uint8_t)(v > 255 ? 255 : v); } o[3] = qq[3]; } }
  lk_tx_omap = (uint32_t *)calloc((size_t)W * H, 4);
  if (lk_tx_omap) for (i = 0; i < W * H; i++) { uint32_t o = org[i], ref = o >> 9; int sl, uv;
    if (!o || ref >= 65536 || (sl = slot[ref]) < 0) continue; if (lk_tx_gonly[sl] && (o >> 8 & 1)) continue;   /* ground-only material on a front-layer pixel */
    uv = (int)(o & 255); lk_tx_omap[i] = (uint32_t)((sl & 63) * 16 + (uv & 15)) | (uint32_t)((sl >> 6) * 16 + (uv >> 4)) << 10 | 1u << 20; }
  lk_tx_oW = W; lk_tx_oH = H; lk_tx_oU0 = U0; lk_tx_oV0 = V0; lk_tx_rn = ns; lk_tx_hn = N; lk_tx_ver++;
  if (getenv("LANDSTALKER_TEXMOD_LOG")) printf("texmod: own room %d: %d source blocks replaced (HD x%d)\n", room, ns, N);
  return 1; }
static void lk_tx_room(int room) {   /* lk_o_room_load: the room's replacement atlas */
  uint32_t e, bl, lst, prim; int grp, sec, np, b, had = lk_tx_rn > 0;
  if (lk_tx_st == 0) lk_tx_load();
  if (lk_tx_st < 0) return;
  if (!lk_tx_off && lk_tx_ownroom(room)) return;   /* v5: an own room */
  if (room == lk_tx_last) return;
  if (lk_tx_off) { lk_tx_last = -2; lk_tx_hn = 1; if (had) { lk_tx_rn = 0; lk_tx_ver++; } return; }
  lk_tx_last = room; lk_tx_rn = 0; memset(lk_tx_atl, 0, sizeof lk_tx_atl); memset(lk_tx_gonly, 0, sizeof lk_tx_gonly);
  e = OL(0xA0A00) + 8u * (uint32_t)lk_or_tpl(room); grp = OB(e + 4); sec = OB(e + 7) >> 5;
  bl = OL(0x1AF800); lst = OL(bl + 4u * (uint32_t)grp); prim = OL(lst); np = OW(prim);
  for (b = 0; b < 1024; b++) {
    const lk_tx_e *t = lk_tx_find(b < np ? ((uint32_t)grp << 24 | 0xFFu << 16 | (uint32_t)b) : ((uint32_t)grp << 24 | (uint32_t)sec << 16 | (uint32_t)(b - np))); int x, y, N;
    if (!t) continue; N = t->n; lk_tx_gonly[b] = (uint8_t)(t->fl & 1); { int cur[13], q; uint32_t pb = 0x11C926u + 26u * (uint32_t)OB(e + 5); for (q = 0; q < 13; q++) cur[q] = OW(pb + 2u * (uint32_t)q); lk_tx_tintof(t, cur, lk_tx_tint[b]); }   /* v4 */
    for (y = 0; y < 16; y++) for (x = 0; x < 16; x++) { int sx, sy, r = 0, g = 0, bb = 0, a = 0; uint8_t *o = &lk_tx_atl[(((b >> 6) * 16 + y) * 1024 + (b & 63) * 16 + x) * 4];
      for (sy = 0; sy < N; sy++) for (sx = 0; sx < N; sx++) { const uint8_t *q = t->px + (((size_t)(y * N + sy) * 16 * N) + x * N + sx) * 4; if (q[3]) { r += q[0]; g += q[1]; bb += q[2]; a++; } }
      if (a * 2 >= N * N && a) { int v0 = r / a * lk_tx_tint[b][0] >> 8, v1 = g / a * lk_tx_tint[b][1] >> 8, v2 = bb / a * lk_tx_tint[b][2] >> 8; o[0] = (uint8_t)(v0 > 255 ? 255 : v0); o[1] = (uint8_t)(v1 > 255 ? 255 : v1); o[2] = (uint8_t)(v2 > 255 ? 255 : v2); o[3] = 255; } }
    lk_tx_rn++; }
  { int N = 1, b2; for (b2 = 0; b2 < 1024; b2++) { const lk_tx_e *t = lk_tx_find(b2 < np ? ((uint32_t)grp << 24 | 0xFFu << 16 | (uint32_t)b2) : ((uint32_t)grp << 24 | (uint32_t)sec << 16 | (uint32_t)(b2 - np))); if (t && t->n > N) N = t->n; }   /* v3: the HD atlas at the largest painted scale */
    { const char *e = getenv("LANDSTALKER_TEXMOD_HD"); if (e && *e == '0') N = 1; }   /* test aid: =0 = the 1x picture only (HD off) */
    lk_tx_hn = N; free(lk_tx_atlh); lk_tx_atlh = 0;
    if (N > 1 && (lk_tx_atlh = (uint8_t *)calloc((size_t)1024 * N * 256 * N, 4)) != 0)
      for (b2 = 0; b2 < 1024; b2++) { const lk_tx_e *t = lk_tx_find(b2 < np ? ((uint32_t)grp << 24 | 0xFFu << 16 | (uint32_t)b2) : ((uint32_t)grp << 24 | (uint32_t)sec << 16 | (uint32_t)(b2 - np))); int x, y, n;
        if (!t) continue; n = t->n;
        for (y = 0; y < 16 * N; y++) for (x = 0; x < 16 * N; x++) { uint8_t *o = &lk_tx_atlh[(((size_t)(b2 >> 6) * 16 * N + y) * 1024 * N + (size_t)(b2 & 63) * 16 * N + x) * 4]; const uint8_t *q = t->px + (((size_t)(y * n / N) * 16 * n) + x * n / N) * 4; int c;
          for (c = 0; c < 3; c++) { int v = q[c] * lk_tx_tint[b2][c] >> 8; o[c] = (uint8_t)(v > 255 ? 255 : v); } o[3] = q[3]; } }   /* v4: tinted to the room's palette */
    else lk_tx_hn = 1; }
  if (lk_tx_rn || had) lk_tx_ver++;
  if (getenv("LANDSTALKER_TEXMOD_LOG")) printf("texmod: room %d (group %02X, secondary %d, %d primary blocks): %d blocks replaced\n", room, grp, sec, np, lk_tx_rn); }   /* test aid: one line per room load */
int lk_tx_count(void) { if (lk_tx_st == 0) lk_tx_load(); return lk_tx_st > 0 ? lk_tx_ne : 0; }   /* the Mod Workshop's Mods page: replaced blocks in the pack */
int lk_tx_on(void) { if (lk_tx_st == 0) lk_tx_load(); return !lk_tx_off; }
void lk_tx_enable(int on) {   /* the Mod Workshop's Textures switch: at once (the atlas of the current room is built / dropped now) */
  if (lk_tx_st == 0) lk_tx_load(); lk_tx_off = !on; lk_tx_last = -2; lk_tx_oro = 0;   /* (v5: an own room is built again too) */
  if (!on) { lk_tx_hn = 1; if (lk_tx_rn) { lk_tx_rn = 0; lk_tx_ver++; } } else if (lk_o_room >= 0) lk_tx_room(lk_o_room);
  printf("texmod: switched %s (%d blocks in this room)\n", on ? "on" : "off", lk_tx_rn); }
static void lk_tx_setbase(const int *pal) { int i; for (i = 0; i < 13; i++) { int c = pal[2 + i]; uint32_t v = (uint32_t)pixel_lut[1][((c >> 9) & 7) << 6 | ((c >> 5) & 7) << 3 | ((c >> 1) & 7)]; lk_tx_base[i][0] = (int)(v >> 16 & 255); lk_tx_base[i][1] = (int)(v >> 8 & 255); lk_tx_base[i][2] = (int)(v & 255); } lk_tx_ffr = -9; }
'''
    s = rep(s, "static void lk_o_room_load(int room) {", CORE + "static void lk_o_room_load(int room) {", "room_load def")
    s = rep(s, "  lk_o_room = room;\n}", "  lk_o_room = room;\n  lk_tx_room(room);   /* " + VER + " */\n}", "room_load end")
    s = rep(s, "memset(lk_o_pa, 0, sizeof lk_o_pa); memset(lk_o_pb, 0, sizeof lk_o_pb);",
            "memset(lk_o_pa, 0, sizeof lk_o_pa); memset(lk_o_pb, 0, sizeof lk_o_pb); if (lk_tx_rn) memset(lk_tx_cell, 0, sizeof lk_tx_cell);   /* " + VER + " */", "build clear")
    s = rep(s, "(lay ? lk_o_pa : lk_o_pb)[rr][cc] = 0x10000u | (uint32_t)w;",
            "{ (lay ? lk_o_pa : lk_o_pb)[rr][cc] = 0x10000u | (uint32_t)w; if (lk_tx_rn && !(lay && lk_tx_gonly[id])) lk_tx_cell[lay ? 0 : 1][rr][cc] = (uint16_t)(id * 4 + k + 1); }   /* v4: material blocks only on the ground (BG) layer */   /* " + VER + " */", "build cell")
    s = rep(s, "  for (i = 0; i < 13; i++) pal[2 + i] = OW(pbase + 2u * (uint32_t)i);",
            "  for (i = 0; i < 13; i++) pal[2 + i] = OW(pbase + 2u * (uint32_t)i);\n  if (lk_tx_rn) lk_tx_setbase(pal);   /* " + VER + ": the room's base colours (fade factor of replaced pixels) */", "palette base")
    PX = r'''static PIXEL_OUT_T lk_o_pix[64];
static void lk_tx_fade(void) {   /* LK_TEXMOD v2: the frame's fade factor (shown room colours 2..14 / base colours) x256 per channel */
  static PIXEL_OUT_T last[13]; int i, c, sc[3] = { 0, 0, 0 }, sb[3] = { 0, 0, 0 }; if (lk_tx_ffr == lk_tx_ver && !memcmp(last, &lk_o_pix[2], sizeof last)) return; lk_tx_ffr = lk_tx_ver; memcpy(last, &lk_o_pix[2], sizeof last);   /* again whenever the shown colours change (not once per frame: the CPU lines and the GPU upload must see the same factor) */
  for (i = 0; i < 13; i++) { uint32_t v = (uint32_t)lk_o_pix[2 + i]; sc[0] += (int)(v >> 16 & 255); sc[1] += (int)(v >> 8 & 255); sc[2] += (int)(v & 255); for (c = 0; c < 3; c++) sb[c] += lk_tx_base[i][c]; }
  for (c = 0; c < 3; c++) { int f = sb[c] > 0 ? (int)((long)sc[c] * 256 / sb[c]) : 256; lk_tx_f[c] = f < 0 ? 0 : f > 1024 ? 1024 : f; } }
int lk_tx_gpu(const uint8_t **atl, long *ver, int *f) { if (lk_tx_rn <= 0) return 0; lk_tx_fade(); *atl = lk_tx_atl; *ver = lk_tx_ver; f[0] = lk_tx_f[0]; f[1] = lk_tx_f[1]; f[2] = lk_tx_f[2]; return 1; }   /* for the GPU picture (platform_sdl.c lk_tx_gcup) */
const uint16_t *lk_tx_cells(void) { return &lk_tx_cell[0][0][0]; }
int lk_tx_hd(const uint8_t **a1, const uint8_t **ah, long *ver, const uint8_t **idb, const long **idfr) { if (lk_tx_rn <= 0 || lk_tx_hn < 2 || !lk_tx_atlh) return 1; *a1 = lk_tx_atl; *ah = lk_tx_atlh; *ver = lk_tx_ver; *idb = lk_tx_idb; *idfr = lk_tx_idfr; return lk_tx_hn; }   /* v3: for the HD pass (platform_sdl.c lk_tx_hdpass); 1 = no HD picture */
static PIXEL_OUT_T lk_tx_px(int lay, int U, int V, PIXEL_OUT_T col, uint32_t *id) {   /* the colour of a layer pixel at picture position (U, V): its block's replacement, or col; *id = its atlas position (v3) */
  int v, b, k, ax, ay; const uint8_t *q; if (U < 0 || V < 0 || U >= 2432 || V >= 1216) return col;
  v = lk_tx_cell[lay][V >> 3][U >> 3]; if (!v) return col; v--; b = v >> 2; k = v & 3;
  ax = (b & 63) * 16 + (k & 1) * 8 + (U & 7); ay = (b >> 6) * 16 + (k >> 1) * 8 + (V & 7);
  q = &lk_tx_atl[(ay * 1024 + ax) * 4]; if (!q[3]) return col;
  *id = (uint32_t)(ax & 255) | (uint32_t)((ax >> 8) + 8) << 8 | (uint32_t)ay << 16 | 0xFF000000u;
  lk_tx_fade();
  { int r = q[0] * lk_tx_f[0] >> 8, g = q[1] * lk_tx_f[1] >> 8, bb = q[2] * lk_tx_f[2] >> 8; if (r > 255) r = 255; if (g > 255) g = 255; if (bb > 255) bb = 255;
    return (PIXEL_OUT_T)(((uint32_t)col & 0xFF000000u) | (uint32_t)r << 16 | (uint32_t)g << 8 | (uint32_t)bb); } }
static PIXEL_OUT_T lk_tx_ownpx(int U, int V, PIXEL_OUT_T col, uint32_t *id) {   /* LK_TEXMOD v5: an own room's picture pixel at (U, V): its replacement (with the fade factor), or col */
  int ii = U - lk_tx_oU0, jj = V - lk_tx_oV0, ax, ay; uint32_t m; const uint8_t *q;
  if (!lk_tx_omap || ii < 0 || jj < 0 || ii >= lk_tx_oW || jj >= lk_tx_oH || !(m = lk_tx_omap[jj * lk_tx_oW + ii])) return col;
  ax = (int)(m & 1023); ay = (int)((m >> 10) & 255); q = &lk_tx_atl[(ay * 1024 + ax) * 4]; if (!q[3]) return col;
  *id = (uint32_t)(ax & 255) | (uint32_t)((ax >> 8) + 8) << 8 | (uint32_t)ay << 16 | 0xFF000000u;
  lk_tx_fade();
  { int r = q[0] * lk_tx_f[0] >> 8, g = q[1] * lk_tx_f[1] >> 8, bb = q[2] * lk_tx_f[2] >> 8; if (r > 255) r = 255; if (g > 255) g = 255; if (bb > 255) bb = 255;
    return (PIXEL_OUT_T)(((uint32_t)col & 0xFF000000u) | (uint32_t)r << 16 | (uint32_t)g << 8 | (uint32_t)bb); } }
'''
    s = rep(s, "static PIXEL_OUT_T lk_o_pix[64];", PX, "lk_o_pix def")
    s = rep(s, "      lk_o_shok[i] = (!black",
            "      if (lk_tx_rn && !black && src == 3 && lk_or_room_on(rm)) { uint32_t tid = 0; if (lk_tx_oro) { const uint32_t *og; int w2, h2, u2, v2; if (lk_or_orgs(rm, &og, &w2, &h2, &u2, &v2) && og != lk_tx_oro) lk_tx_ownroom(rm); }   /* " + VER + ": own room: replaced pixels (the editor may compose the room again) */\n"
            "        col = (int)lk_tx_ownpx(ubase + x - lk_sm_sxn, vbase - lk_sm_syn, (PIXEL_OUT_T)col, &tid); if (tid && lk_tx_hn > 1 && i < 448 && line < 224) { memcpy(&lk_tx_idb[(line * 448 + i) * 4], &tid, 4); lk_tx_idfr[line] = platform_frame_number(); } }\n"
            "      lk_o_shok[i] = (!black", "own room hook")
    s = rep(s, "      col = black ? (margin ? (lk_o_regvdp ?",
            "      if (lk_tx_rn) { uint32_t tid = 0; if (!black && (src == 2 || src == 3)) col = (int)lk_tx_px(src - 2, ubase + x - lk_sm_sxn, vbase - lk_sm_syn, (PIXEL_OUT_T)col, &tid);   /* " + VER + ": a replaced block pixel (before the light / water / clouds) */\n        if (lk_tx_hn > 1 && i < 448 && line < 224) { memcpy(&lk_tx_idb[(line * 448 + i) * 4], &tid, 4); lk_tx_idfr[line] = platform_frame_number(); } }   /* v3: its atlas position for the HD picture (little endian: x low, (x >> 8) + 8, y, 255) */\n",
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
    # ---- v3: the HD picture
    s = rep(s, '"  if (uMode > 5.5) { vec4 st = texture2D(spr',
            '"  if (uMode > 6.5) { vec4 io = vec4(0.0); if (uTx > 0.5 && !black && (src == 2.0 || src == 3.0)) { float Ux = U0 + i; if (Ux >= 0.0 && V >= 0.0 && Ux < 2432.0 && V < 1216.0) { float tc = floor(Ux / 8.0), tr = floor(V / 8.0);\\n"\n'
            '"    vec4 cv = texture2D(txc, vec2((tc + 0.5) / 304.0, (tr + (src - 2.0) * 152.0 + 0.5) / 304.0)); float cn = by(cv.r) + 256.0 * by(cv.g);\\n"\n'
            '"    if (cn > 0.5) { cn -= 1.0; float bn = floor(cn / 4.0), kq = cn - 4.0 * bn; vec2 ap = vec2(mod(bn, 64.0) * 16.0 + mod(kq, 2.0) * 8.0 + Ux - tc * 8.0, floor(bn / 64.0) * 16.0 + floor(kq / 2.0) * 8.0 + V - tr * 8.0);\\n"\n'
            '"      if (texture2D(txa, (ap + 0.5) / vec2(1024.0, 256.0)).a > 0.5) io = vec4(mod(ap.x, 256.0) / 255.0, (floor(ap.x / 256.0) + 8.0) / 255.0, ap.y / 255.0, 1.0); } } }\\n"\n'
            '"    gl_FragColor = io; return; }\\n"   /* ' + VER + ': uMode 7 = the atlas position of a replaced pixel (lk_tx_px id) for the HD picture */\n'
            '"  if (uMode > 5.5) { vec4 st = texture2D(spr', "shader mode 7")
    HDC = r'''/* LK_TEXMOD v3 (tools/patch_texmod.py): the HD picture: after the light, every replaced block pixel at N x N from the HD atlas, lit with the light of its 1x pixel
   (colour x (lit + 2) / (1x replacement + 2) per channel, at most x4); the rest = the lit 1x pixel.  The filters (lk_gpu_fs uHd) and RetroArch presets read it. */
static int lk_tx_hdcur = 1;   /* scale of the picture on unit 0 (1 or the HD picture's N); also read by the RetroArch presets (late part) */
static void lk_gc_draws(int yoff);
extern int lk_tx_hd(const uint8_t **a1, const uint8_t **ah, long *ver, const uint8_t **idb, const long **idfr);
static lkGLuint lk_txh_idt, lk_txh_a1, lk_txh_ah, lk_txh_out, lk_txh_fbo, lk_txh_prog; static int lk_txh_st, lk_txh_n, lk_txh_on; static long lk_txh_upv = -1, lk_txh_idup = -9;
static void lk_txh_idupload(void) {   /* the CPU lines' ids -> lk_txh_idt (lines not drawn by the CPU this frame = 0); once per frame */
  static uint8_t buf[224 * 448 * 4]; const uint8_t *a1, *ah, *idb; const long *idfr; long ver, fr = platform_frame_number(); int L;
  if (lk_txh_idup == fr || lk_tx_hd(&a1, &ah, &ver, &idb, &idfr) < 2) return; lk_txh_idup = fr;
  for (L = 0; L < 224; L++) { if (idfr[L] >= fr - 1) memcpy(buf + L * 448 * 4, idb + L * 448 * 4, 448 * 4); else memset(buf + L * 448 * 4, 0, 448 * 4); }
  if (!lk_txh_idt) lk_txh_idt = lk_glt_tex(448, 224, 0x1908, 0x1908); else lk_glBindTexture(0x0DE1, lk_txh_idt);
  lk_glTexSubImage2D(0x0DE1, 0, 0, 0, 448, 224, 0x1908, 0x1401, buf); }
static void lk_tx_idpass(void) {   /* inside lk_gc_real1 (FBO, program, viewport, quad set): the GPU lines' ids (uMode 7) over the CPU ids */
  lkGLint act = 0; const uint8_t *a1, *ah, *idb; const long *idfr; long ver;
  if (lk_tx_hd(&a1, &ah, &ver, &idb, &idfr) < 2) return;
  lk_glGetIntegerv(0x84E0, &act); lk_glActiveTexture(0x84C0 + 21); lk_txh_idupload(); lk_glActiveTexture((lkGLenum)act);
  lk_glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, lk_txh_idt, 0); lk_glUniform1f(lk_gc_u[LK_GC_NT], 7.0f); lk_gc_draws(0); lk_glUniform1f(lk_gc_u[LK_GC_NT], 5.0f); }
static const char *lk_txh_fs = "#version 120\n"
"uniform sampler2D lit; uniform sampler2D idt; uniform sampler2D at1; uniform sampler2D atn; uniform float uN;\n"
"void main() { vec2 fc = floor(gl_FragCoord.xy), p = floor(fc / uN), s = fc - p * uN; vec4 L = texture2D(lit, (p + 0.5) / vec2(448.0, 224.0)), id = texture2D(idt, (p + 0.5) / vec2(448.0, 224.0));\n"
"  float g = floor(id.g * 255.0 + 0.5); if (g < 7.5) { gl_FragColor = vec4(L.rgb, 1.0); return; }\n"
"  vec2 a = vec2(floor(id.r * 255.0 + 0.5) + 256.0 * (g - 8.0), floor(id.b * 255.0 + 0.5)); vec4 A = texture2D(at1, (a + 0.5) / vec2(1024.0, 256.0)), H = texture2D(atn, (a * uN + s + 0.5) / (vec2(1024.0, 256.0) * uN));\n"
"  if (H.a < 0.5 || A.a < 0.5) { gl_FragColor = vec4(L.rgb, 1.0); return; }\n"
"  vec3 k = min((L.rgb * 255.0 + 2.0) / (A.rgb * 255.0 + 2.0), vec3(4.0)); gl_FragColor = vec4(clamp(H.rgb * k, 0.0, 1.0), 1.0); }\n";
static void lk_tx_hdpass(void) {   /* in lk_gpu_present after the light (unit 0 = the lit picture): the HD picture -> unit 0, lk_tx_hdcur = N */
  static const lkGLfloat quad[8] = { -1, -1, 1, -1, -1, 1, 1, 1 }; const uint8_t *a1, *ah, *idb; const long *idfr; long ver; int N; lkGLint lit = 0, fb0 = 0, vp[4], prog = 0, tb[4], i;
  lk_tx_hdcur = 1; N = lk_tx_hd(&a1, &ah, &ver, &idb, &idfr); if (N < 2 || lk_txh_st < 0) return;
  if (!lk_glGenFramebuffers) { *(void **)&lk_glGenFramebuffers = lk_gpu_fn("glGenFramebuffers"); *(void **)&lk_glBindFramebuffer = lk_gpu_fn("glBindFramebuffer"); *(void **)&lk_glFramebufferTexture2D = lk_gpu_fn("glFramebufferTexture2D"); *(void **)&lk_glCheckFramebufferStatus = lk_gpu_fn("glCheckFramebufferStatus"); }
  if (lk_txh_st == 0) { lkGLuint vs, fs; lkGLint ok = 0; char log[1024]; static const char *vsrc = "#version 120\nvoid main() { gl_Position = gl_Vertex; }\n";
    lk_txh_st = -1; if (!lk_glGenFramebuffers || !lk_glBindFramebuffer || !lk_glFramebufferTexture2D) { printf("texmod: HD picture: GL functions missing\n"); return; }
    vs = lk_glCreateShader(0x8B31); lk_glShaderSource(vs, 1, &vsrc, 0); lk_glCompileShader(vs); fs = lk_glCreateShader(0x8B30); lk_glShaderSource(fs, 1, &lk_txh_fs, 0); lk_glCompileShader(fs); lk_glGetShaderiv(fs, 0x8B81, &ok);
    if (!ok) { lk_glGetShaderInfoLog(fs, sizeof log, 0, log); printf("texmod: HD shader failed: %s\n", log); return; }
    lk_txh_prog = lk_glCreateProgram(); lk_glAttachShader(lk_txh_prog, vs); lk_glAttachShader(lk_txh_prog, fs); lk_glLinkProgram(lk_txh_prog); lk_glGetProgramiv(lk_txh_prog, 0x8B82, &ok); if (!ok) { printf("texmod: HD program link failed\n"); return; }
    lk_glGenFramebuffers(1, &lk_txh_fbo); lk_txh_st = 1; printf("texmod: HD picture ready\n"); }
  lk_glActiveTexture(0x84C0); lk_glGetIntegerv(0x8069, &lit); lk_glGetIntegerv(0x8CA6, &fb0); lk_glGetIntegerv(0x0BA2, vp); lk_glGetIntegerv(0x8B8D, &prog);
  for (i = 0; i < 4; i++) { lk_glActiveTexture(0x84C0 + 21 + i); lk_glGetIntegerv(0x8069, &tb[i]); }
  lk_glActiveTexture(0x84C0 + 21); lk_txh_idupload(); lk_glBindTexture(0x0DE1, lk_txh_idt);
  if (lk_txh_n != N) { lk_glActiveTexture(0x84C0 + 24);   /* (a new size: the textures are specified again) */
    if (!lk_txh_out) lk_txh_out = lk_glt_tex(448 * N, 224 * N, 0x1908, 0x1908); else { lk_glBindTexture(0x0DE1, lk_txh_out); lk_glTexImage2D(0x0DE1, 0, 0x1908, 448 * N, 224 * N, 0, 0x1908, 0x1401, 0); }
    if (!lk_txh_ah) lk_txh_ah = lk_glt_tex(1024 * N, 256 * N, 0x1908, 0x1908); else { lk_glBindTexture(0x0DE1, lk_txh_ah); lk_glTexImage2D(0x0DE1, 0, 0x1908, 1024 * N, 256 * N, 0, 0x1908, 0x1401, 0); }
    lk_txh_n = N; lk_txh_upv = -1; }
  if (!lk_txh_a1) { lk_glActiveTexture(0x84C0 + 22); lk_txh_a1 = lk_glt_tex(1024, 256, 0x1908, 0x1908); }
  lk_glActiveTexture(0x84C0 + 22); lk_glBindTexture(0x0DE1, lk_txh_a1); if (lk_txh_upv != ver) lk_glTexSubImage2D(0x0DE1, 0, 0, 0, 1024, 256, 0x1908, 0x1401, a1);
  lk_glActiveTexture(0x84C0 + 23); lk_glBindTexture(0x0DE1, lk_txh_ah); if (lk_txh_upv != ver) lk_glTexSubImage2D(0x0DE1, 0, 0, 0, 1024 * N, 256 * N, 0x1908, 0x1401, ah);
  lk_txh_upv = ver;
  lk_glActiveTexture(0x84C0 + 24); lk_glBindTexture(0x0DE1, (lkGLuint)lit);
  lk_glUseProgram(lk_txh_prog); lk_glUniform1i(lk_glGetUniformLocation(lk_txh_prog, "lit"), 24); lk_glUniform1i(lk_glGetUniformLocation(lk_txh_prog, "idt"), 21); lk_glUniform1i(lk_glGetUniformLocation(lk_txh_prog, "at1"), 22); lk_glUniform1i(lk_glGetUniformLocation(lk_txh_prog, "atn"), 23); lk_glUniform1f(lk_glGetUniformLocation(lk_txh_prog, "uN"), (float)N);
  lk_glBindFramebuffer(0x8D40, lk_txh_fbo); lk_glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, lk_txh_out, 0); lk_glViewport(0, 0, 448 * N, 224 * N); lk_glEnableClientState(0x8074); lk_glVertexPointer(2, 0x1406, 0, quad); lk_glDrawArrays(0x0005, 0, 4);
  lk_glBindFramebuffer(0x8D40, (lkGLuint)fb0); lk_glViewport(vp[0], vp[1], vp[2], vp[3]); lk_glUseProgram((lkGLuint)prog);
  for (i = 3; i >= 0; i--) { lk_glActiveTexture(0x84C0 + 21 + i); lk_glBindTexture(0x0DE1, (lkGLuint)tb[i]); }
  lk_glActiveTexture(0x84C0); lk_glBindTexture(0x0DE1, lk_txh_out); lk_tx_hdcur = N;
  { static int dbg = -1; if (dbg < 0) dbg = getenv("LANDSTALKER_TEXMOD_LOG") != 0; if (dbg && !lk_txh_on) printf("texmod: HD picture on (x%d)\n", N); } lk_txh_on = 1; }
'''
    s = rep(s, "static void lk_gc_real1(void) {", HDC + "static void lk_gc_real1(void) {", "hd code")
    s = rep(s, "lk_glDrawArrays(0x0005, 0, 4);\n  lk_glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, lk_gc_out, 0); lk_glBindFramebuffer(0x8D40, (lkGLuint)fb0);",
            "lk_glDrawArrays(0x0005, 0, 4);\n  lk_tx_idpass();   /* " + VER + " */\n  lk_glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, lk_gc_out, 0); lk_glBindFramebuffer(0x8D40, (lkGLuint)fb0);", "real1 idpass")
    s = rep(s, "if (lk_glt_pass(1)) { int lk_gbok = lk_gb_run(); lk_glBindTexture(0x0DE1, lk_gbok ? lk_gb_out : lk_glt_out); }",
            "if (lk_glt_pass(1)) { int lk_gbok = lk_gb_run(); lk_glBindTexture(0x0DE1, lk_gbok ? lk_gb_out : lk_glt_out); }\n  lk_tx_hdpass();   /* " + VER + ": the HD picture (unit 0) */", "present hdpass")
    FS = ('"uniform float uHd;\\n"   /* ' + VER + ': the scale of the source picture (1 or the HD picture N) */\n'
          '"vec3 phd(float ix, float iy) { return texture2D(src, (vec2(ix, iy) + 0.5) / (texSize * uHd)).rgb; }\\n"\n'
          '"vec3 hdsharp(float x, float yy) { float G = uHd, W = srcSize.x * G, Hh = 224.0 * G, S = dstSize.x / W, p = (x + 0.5) * W / dstSize.x - 0.5, i0 = floor(p), wx = clamp((p - i0 - 0.5) * S + 0.5, 0.0, 1.0);\\n"\n'
          '"  float T = dstSize.y / Hh, q = (yy + 0.5) * Hh / dstSize.y - 0.5, j0 = floor(q), wy = clamp((q - j0 - 0.5) * T + 0.5, 0.0, 1.0);\\n"\n'
          '"  float ax = clamp(i0, 0.0, W - 1.0), bx = clamp(i0 + 1.0, 0.0, W - 1.0), ay = clamp(j0, 0.0, Hh - 1.0), b2y = clamp(j0 + 1.0, 0.0, Hh - 1.0);\\n"\n'
          '"  return mix(mix(phd(ax, ay), phd(bx, ay), wx), mix(phd(ax, b2y), phd(bx, b2y), wx), wy); }\\n"\n'
          '"vec3 hdrow(float x, float sy, float l2) { float G = uHd, W = srcSize.x * G, hx = max((x + 0.5) * W / dstSize.x - 0.5, 0.0), x0 = min(floor(hx), W - 1.0), x1 = min(x0 + 1.0, W - 1.0), ry = min(floor(sy * G), 224.0 * G - 1.0);\\n"\n'
          '"  return l2 > 0.5 ? mix(phd(x0, ry), phd(x1, ry), hx - floor(hx)) : phd(min(floor(hx + 0.5), W - 1.0), ry); }\\n"\n')
    s = rep(s, '"uniform int mode; uniform float whole;', FS, "filter helpers", after_line=True)
    s = rep(s, "    if (exact > 0.5) c = px(floor((x + 0.5) * srcSize.x / dstSize.x), floor((yy + 0.5) * 224.0 / dstSize.y));",
            "    if (uHd > 1.5) c = hdsharp(x, yy);\\n\"   /* " + VER + " */\n\"    else if (exact > 0.5) c = px(floor((x + 0.5) * srcSize.x / dstSize.x), floor((yy + 0.5) * 224.0 / dstSize.y));", "filter mode 0")
    s = rep(s, "    c = (uXbr > 0.5 ? xbr(vec2((x + 0.5) * srcSize.x / dstSize.x, sy), S) : mix(px(x0, row), px(x1, row), wx)) * wy * m;",
            "    c = (uXbr > 0.5 ? xbr(vec2((x + 0.5) * srcSize.x / dstSize.x, sy), S) : uHd > 1.5 ? hdrow(x, sy, mode == 2 ? 1.0 : 0.0) : mix(px(x0, row), px(x1, row), wx)) * wy * m;   /* " + VER + ": HD: the fine row under the scanline */", "filter scanlines")
    s = rep(s, '"  return acc / ws; }\\n"', '"  return acc / ws; }\\n"\n"vec3 hrowh(float ry, float x0, float f) {   /* ' + VER + ': CRT Pro on the HD picture: the same beam over the fine pixels (sigma 0.42 of a fine pixel: the detail stays) */\\n"\n"  vec3 acc = vec3(0.0); float ws = 0.0, W = srcSize.x * uHd;\\n"\n"  for (int k = 0; k < 4; k++) { float d = f - float(k - 1), w = exp(-d * d / (2.0 * 0.42 * 0.42)); acc += w * lin(phd(clamp(x0 + float(k - 1), 0.0, W - 1.0), ry)); ws += w; }\\n"\n"  return acc / ws; }\\n"', "crt pro hrowh")
    s = rep(s, '"    vec3 ha = hrow(r0, x0, f), hb = hrow(r1, x0, f);\\n"',
            '"    vec3 ha, hb; if (uHd > 1.5) { float G = uHd, pq = max(floor((2.0 * mx + 1.0) * srcSize.x * G * 128.0 / dstSize.x) - 128.0, 0.0), xh = min(floor(pq / 256.0), srcSize.x * G - 1.0), fh = mod(pq, 256.0) / 256.0, yc = floor((sy / 256.0 + 0.5) * G);\\n"\n"      ha = hrowh(clamp(yc, r0 * G, r0 * G + G - 1.0), xh, fh); hb = hrowh(clamp(yc, r1 * G, r1 * G + G - 1.0), xh, fh); } else { ha = hrow(r0, x0, f); hb = hrow(r1, x0, f); }\\n"   /* ' + VER + ': HD: the fine pixels inside the two beam rows */', "crt pro rows")
    s = rep(s, "  { extern int lk_xbr_get(void); lk_glUniform1f(lk_gpu_u[15], lk_xbr_get() ? 1.0f : 0.0f); }",
            "  { extern int lk_xbr_get(void); lk_glUniform1f(lk_gpu_u[15], lk_xbr_get() ? 1.0f : 0.0f); }\n  { static lkGLint lhd = -2; if (lhd == -2) lhd = lk_glGetUniformLocation(lk_gpu_prog, \"uHd\"); if (lhd >= 0) lk_glUniform1f(lhd, (float)lk_tx_hdcur); }   /* " + VER + " */", "filter uniform")
    open(p, "w").write(s); print("patch_texmod: platform_sdl.c patched")
else:
    print("patch_texmod: platform_sdl.c already patched")

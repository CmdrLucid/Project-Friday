#!/usr/bin/env python3
"""OWN ROOMS with OWN ROOM NUMBERS (LK_OWNROOM v2, 2026-12-09, docs/ROOM_EDITOR_PLAN.md 'Room editor in the Mod Workshop' step 1; user: room
editor in the Mod Workshop, own rooms painted from the element library, 'brauchen wir den Traegerraum? ... generell einen neuen aufsetzen').
Test switch only, nothing changes without it (Off = bit exact).
LANDSTALKER_OWNROOM=<file.lkroom or folder of *.lkroom> (tools/ownroom_export.py: a roomkit room file + the player's ROM -> room number N in
816..1023 (after the game's 0..815; the game compares warp / exit room words masked with $3FF, so numbers stay below 1024), a TEMPLATE room
T (an original room whose tileset / blocks / palette / music the own room borrows for now), height map, picture).  When the game loads room N
(g_RmNum1 $FF1204, e.g. LANDSTALKER_WARP=N:X.08,Y.08):
 * LoadRoomParams $002B4E (d0 = room; RoomDataPtr $0A0A00 is indexed by it): pre-hook, d0 = T (tileset, blocks, palette, heights, music of T);
 * SetRoomVisited $00293C (RoomVisitedFlagLookup $00C74E is indexed by it, a number past the table would set a bit somewhere in RAM): skipped;
 * InitialiseSprites $01953A (RoomSpriteTableOffset $01B090 is indexed by g_RmNum1): run with g_RmNum1 = an original room WITHOUT figures
   (the first with offset 0), g_RmNum1 = N again afterwards -> the own room has no figures yet;
 * LoadRoom_SetPlayerZ $002896 (called by LoadRoom_0 after the map is built, reads the height map under Nigel): pre-hook writes the room's
   74 x 74 height map words into g_HeightMap $FFD192 and clears the FG / BG block arrays ($FF7C02 / $FFA6CA);
 * own renderer (patch_own.py): draws room N like an original room (tiles of T) and shows the file's picture wherever no figure and no window
   (HUD / text box) pixel is drawn; outside it black.  Not yet: figures behind scenery, fades of the own picture, light (test with Lighting Off),
   exits, figures / chests.
The other room tables are searched lists (exits, transitions, fall / climb targets, dialogue, gfx swaps): an own number is simply not found.
Needs patch_own.py first (vdp_render.c part) and the install chain of func_table.c (patch_warp.py's lk_warp_install line).  Idempotent.
usage: patch_ownroom.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_OWNROOM v2"

# ---- func_table.c: the own rooms (files, hooks into the game's room load) ----
p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER not in s:
    anchor = "void func_table_init(void) {\n"
    assert s.count(anchor) == 1, "func_table.c: func_table_init not found"
    module = r'''/* ---- LK_OWNROOM v2: own rooms with own room numbers (tools/patch_ownroom.py, docs/ROOM_EDITOR_PLAN.md) ---- */
#include <dirent.h>
typedef struct { int room, tpl, W, H, U0, V0, sx, sy, sh; uint16_t hm[74 * 74]; uint16_t *pic; } lk_or_t;   /* pic: 9 bit GPGX colour (B << 6 | G << 3 | R), 0xFFFF = nothing */
static lk_or_t *lk_or_rooms[1024];
static int lk_or_n, lk_or_state = -1, lk_or_empty = -1, lk_or_applied = -1;
static gen_func_t lk_or_o_params, lk_or_o_visit, lk_or_o_isp, lk_or_o_setz;
static int lk_or_rw(const uint8_t *d) { return (d[0] << 8) | d[1]; }
static void lk_or_file(const char *fnm) {   /* one .lkroom file (tools/ownroom_export.py, version 2) */
  FILE *f = fopen(fnm, "rb"); long n; uint8_t *d; int i, W, H, room; lk_or_t *r;
  if (!f) { fprintf(stderr, "ownroom: cannot open %s\n", fnm); return; }
  fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); d = (uint8_t *)malloc((size_t)n);
  if (!d || fread(d, 1, (size_t)n, f) != (size_t)n) { fclose(f); free(d); fprintf(stderr, "ownroom: read error %s\n", fnm); return; }
  fclose(f);
  if (n < 22 || memcmp(d, "LKRM", 4) || lk_or_rw(d + 4) != 2) { free(d); fprintf(stderr, "ownroom: %s is not a version 2 own room file (export it again)\n", fnm); return; }
  room = lk_or_rw(d + 6); W = lk_or_rw(d + 10); H = lk_or_rw(d + 12);
  if (room < 816 || room > 1023 || lk_or_rw(d + 8) > 815 || n < 22 + 2L * 74 * 74 + 6L * W * H) { free(d); fprintf(stderr, "ownroom: %s: room %d / template %d out of range or file too short\n", fnm, room, lk_or_rw(d + 8)); return; }
  r = (lk_or_t *)calloc(1, sizeof *r); if (!r) { free(d); return; }
  r->room = room; r->tpl = lk_or_rw(d + 8); r->W = W; r->H = H; r->U0 = (int16_t)lk_or_rw(d + 14); r->V0 = (int16_t)lk_or_rw(d + 16); r->sx = d[18]; r->sy = d[19]; r->sh = d[20];
  for (i = 0; i < 74 * 74; i++) r->hm[i] = (uint16_t)lk_or_rw(d + 22 + 2 * i);
  r->pic = (uint16_t *)malloc(sizeof(uint16_t) * (size_t)W * (size_t)H);
  if (!r->pic) { free(r); free(d); return; }
  { const uint8_t *rgb = d + 22 + 2 * 74 * 74, *cm = rgb + 3L * W * H;
    for (i = 0; i < W * H; i++) { int cr = (rgb[3 * i] + 18) / 36, cg = (rgb[3 * i + 1] + 18) / 36, cb = (rgb[3 * i + 2] + 18) / 36, none = cm[3 * i] == 255 && cm[3 * i + 1] == 255 && !(cr | cg | cb);
      r->pic[i] = none ? 0xFFFF : (uint16_t)((cb > 7 ? 7 : cb) << 6 | (cg > 7 ? 7 : cg) << 3 | (cr > 7 ? 7 : cr)); } }
  free(d);
  if (lk_or_rooms[room]) { free(lk_or_rooms[room]->pic); free(lk_or_rooms[room]); } else lk_or_n++;
  lk_or_rooms[room] = r;
  printf("ownroom: %s: room %d (template %d), picture %d x %d, start cell %d,%d height %d = LANDSTALKER_WARP=%d:%d.08,%d.08\n", fnm, room, r->tpl, W, H, r->sx, r->sy, r->sh, room, r->sx + 12, r->sy + 12);
  fflush(stdout);
}
static void lk_or_load(void) {
  const char *e = getenv("LANDSTALKER_OWNROOM");   /* test switch: own room file (tools/ownroom_export.py) or a folder of them; the rooms get their own room numbers 816..1023; unset = the game is unchanged */
  DIR *dd; struct dirent *de; char pth[1024]; int i;
  lk_or_state = 0;
  if (!e || !*e) return;
  if ((dd = opendir(e)) != NULL) {
    while ((de = readdir(dd)) != NULL) { size_t L = strlen(de->d_name); if (L > 7 && !strcmp(de->d_name + L - 7, ".lkroom")) { snprintf(pth, sizeof pth, "%s/%s", e, de->d_name); lk_or_file(pth); } }
    closedir(dd);
  } else lk_or_file(e);
  for (i = 0; i <= 815; i++) if (bus_read8(0x01B090u + 2u * (uint32_t)i) == 0 && bus_read8(0x01B091u + 2u * (uint32_t)i) == 0) { lk_or_empty = i; break; }   /* RoomSpriteTableOffset: first room without figures */
  if (lk_or_n) lk_or_state = 1;
  printf("ownroom: %d own room(s); figures-free stand-in room for InitialiseSprites: %d\n", lk_or_n, lk_or_empty); fflush(stdout);
}
static int lk_or_cur(void) { return (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); }
static const lk_or_t *lk_or_get(int room) { return (lk_or_state == 1 && room >= 816 && room <= 1023) ? lk_or_rooms[room] : NULL; }
static void lk_or_h_params(void) {   /* LoadRoomParams: d0 = room -> the template room for the ROM tables */
  const lk_or_t *r = lk_or_get((int)(g_m68k.d[0] & 0xFFFF));
  if (r) g_m68k.d[0] = (g_m68k.d[0] & 0xFFFF0000u) | (uint32_t)r->tpl;
  lk_or_o_params();
}
static void lk_or_h_visit(void) {   /* SetRoomVisited: own rooms have no bit in RoomVisitedFlagLookup */
  if (lk_or_get((int)(g_m68k.d[0] & 0xFFFF))) { func_table_rts(); return; }
  lk_or_o_visit();
}
static void lk_or_h_isp(void) {   /* InitialiseSprites: an own room has no figures (yet): run it as a room without any */
  int rm = lk_or_cur(); uint32_t ret;
  if (!lk_or_get(rm) || lk_or_empty < 0) { lk_or_o_isp(); return; }
  ret = bus_read32(g_m68k.a[7]);
  bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8)); bus_write8(0xFF1205, (uint8_t)lk_or_empty);
  func_table_register(0x01953Au, lk_or_o_isp); func_table_jsr(0x01953Au, ret); func_table_register(0x01953Au, lk_or_h_isp);
  bus_write8(0xFF1204, (uint8_t)(rm >> 8)); bus_write8(0xFF1205, (uint8_t)rm);
  func_table_rts();
}
static void lk_or_h_setz(void) {   /* LoadRoom_SetPlayerZ: the map is built: put the own height map in (pre-hook, nothing runs after the original) */
  int rm = lk_or_cur(), i; const lk_or_t *r = lk_or_get(rm);
  lk_or_applied = -1;
  if (r) {
    for (i = 0; i < 74 * 74; i++) { bus_write8(0xFFD192u + 2u * (uint32_t)i, (uint8_t)(r->hm[i] >> 8)); bus_write8(0xFFD193u + 2u * (uint32_t)i, (uint8_t)r->hm[i]); }
    for (i = 0; i < 2 * 74 * 74; i++) { bus_write8(0xFF7C02u + (uint32_t)i, 0); bus_write8(0xFFA6CAu + (uint32_t)i, 0); }
    lk_or_applied = rm;
    printf("ownroom: frame %ld: own room %d loaded (template %d)\n", platform_frame_number(), rm, r->tpl); fflush(stdout);
  }
  lk_or_o_setz();
}
static void lk_or_install(void) {
  static int done; if (done) return; done = 1;
  lk_or_load(); if (lk_or_state != 1) return;
  lk_or_o_params = func_table_lookup(0x002B4Eu); lk_or_o_visit = func_table_lookup(0x00293Cu); lk_or_o_isp = func_table_lookup(0x01953Au); lk_or_o_setz = func_table_lookup(0x002896u);
  if (!lk_or_o_params || !lk_or_o_visit || !lk_or_o_isp || !lk_or_o_setz) { fprintf(stderr, "ownroom: a room load function was not found, own rooms off\n"); lk_or_state = 0; return; }
  func_table_register(0x002B4Eu, lk_or_h_params); func_table_register(0x00293Cu, lk_or_h_visit); func_table_register(0x01953Au, lk_or_h_isp); func_table_register(0x002896u, lk_or_h_setz);
}
/* for the own renderer (vdp_render.c) */
int lk_or_tpl(int room) { const lk_or_t *r = lk_or_get(room); return r ? r->tpl : room; }   /* the ROM room whose tables stand in for `room` */
int lk_or_room_on(int room) { return lk_or_get(room) != NULL && lk_or_applied == room; }   /* an own room is loaded and its height map in place */
int lk_or_px(int room, int U, int V) {   /* picture pixel at image point (U, V): -1 = nothing (black), else 9 bit colour */
  const lk_or_t *r = lk_or_get(room); int i, j, c;
  if (!r) return -1;
  i = U - r->U0; j = V - r->V0;
  if (i < 0 || j < 0 || i >= r->W || j >= r->H) return -1;
  c = r->pic[j * r->W + i]; return c == 0xFFFF ? -1 : c;
}
'''
    s = s.replace(anchor, module + anchor, 1)
    w = "        lk_warp_install();   /* LANDSTALKER_WARP test aid */\n"
    assert s.count(w) == 1, "func_table.c: run patch_warp.py first (install chain)"
    s = s.replace(w, w + "        lk_or_install();   /* LK_OWNROOM v2 */\n", 1)
    open(p, "w").write(s)
    print("func_table.c patched:", VER)

# ---- vdp_render.c: the own renderer draws own rooms ----
p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER not in s:
    decl = "extern int lk_or_tpl(int room); extern int lk_or_room_on(int room); extern int lk_or_px(int room, int U, int V);   /* " + VER + " (tools/patch_ownroom.py) */\n"
    fl = "static void lk_o_room_load(int room) {"
    assert s.count(fl) == 1, "vdp_render.c: run patch_own.py first (lk_o_room_load not found)"
    s = s.replace(fl, decl + fl, 1)
    t = "  uint32_t tab = OL(0xA0A00), e = tab + 8u * (uint32_t)room, tp = OL(0x44010);\n"
    assert s.count(t) == 1, "vdp_render.c: lk_o_room_load layout changed"
    s = s.replace(t, "  uint32_t tab = OL(0xA0A00), e = tab + 8u * (uint32_t)lk_or_tpl(room), tp = OL(0x44010);   /* LK_OWNROOM v2: an own room uses its template's tileset */\n", 1)
    c = "      else if (rm >= 0 && rm <= 815) {"
    assert s.count(c) == 1, "vdp_render.c: own renderer room range changed"
    s = s.replace(c, "      else if ((rm >= 0 && rm <= 815) || lk_or_room_on(rm)) {   /* LK_OWNROOM v2: own rooms 816..1023 */", 1)
    b = "      lk_o_shok[i] = (!black"
    assert s.count(b) == 1, "vdp_render.c: own renderer pixel loop changed"
    hook = ("      if (!black && !margin && src != 1 && src != 4 && lk_or_room_on(rm)) {   /* LK_OWNROOM v2: the own room's picture (figures and windows stay in front) */\n"
            "        int oc = lk_or_px(rm, ubase + x - lk_sm_sxn, vbase - lk_sm_syn); col = oc < 0 ? pixel_lut[1][0] : pixel_lut[1][oc]; src = oc < 0 ? 0 : 3; }\n")
    s = s.replace(b, hook + b, 1)
    open(p, "w").write(s)
    print("vdp_render.c patched:", VER)

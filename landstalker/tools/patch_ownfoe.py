#!/usr/bin/env python3
"""FIGHTING ENEMIES IN OWN ROOMS (LK_OWNFOE v1, 2026-12-14; user: enemies in the room editor, placed like a figure, either talking like an
NPC or fighting as a real enemy; way 1 = the ORIGINAL enemy code runs them, no own enemy logic, no game code in git).
A room file figure with "fight": true (room editor tab 'Enemies') is no own figure: the composer (tools/ownroom_compose.c, lkr_room.foe) hands it
over as (entity type, cell, floor height, facing, wave).  This patch makes the game load them as its own entities:
 * InitialiseSprites $01953A reads a room's entity records from RoomSpriteData $01B932 + RoomSpriteTableOffset[$01B090 + 2 * room] - 1
   (8 bytes each, $FFFF ends; format of landstalker-lib / tools/roomgraph.py).  For an own room with fighting enemies the hook of
   tools/patch_ownroom.py (lk_or_h_isp) runs it, as for every own room, with g_RmNum1 = the figure-free stand-in room (lk_or_empty); for that one
   call its offset word points at the records of a DONOR room (the original room with the longest list, 15 records), which are replaced IN THE
   ROM IMAGE by ours; both are put back right after (lk_rom_poke8, bus.c).  So the game's own loader sets up
   everything an enemy needs: graphics into VRAM, palette lines, behaviour, stats, flags.
 * OUR RECORD per enemy = the record of the first placement of that entity type in the original (behaviour, speed, flags, palette field,
   dialogue) with its position replaced: byte 0 = (cell x + 12) | facing << 6, byte 1 = (cell y + 12) | the template's palette bits, byte 3 =
   the template's flags with both 'half' bits set (the centre of the cell, like own figures), byte 6 = the template's high nibble | floor height.
 * STAGE 1 LIMITS (stage 2 = swapping groups of a bigger own table through the game's slots every frame, user 2026-12-14 'Weg 1'):
   at most 15 fighting enemies per room (the game's slots, waves included).
 * WAVES (v3, user 2026-12-15): "wave": true enemies are loaded with the others (after them, record j -> slot j + 1), then each one's fresh
   128 byte slot is kept at the first game loop step in the room (the load has finished then) and the entity list END mark (X = $FF, the
   game's and the renderer's loops stop there) is written into the first waiting slot: the game does not know the waiting ones at all.
   (First try, hidden like HideSprite with Flags1 bit 0 + X / Y $7F: invisible and inert after the reveal; the brown rocks seen in those
   tests were the Gaia sword's charged attack, not this.)  The game loop step (GameLoop step $001788 wrapped like
   LK_OWNROOM / LK_OWNFIG) watches the fighting ones: one counts as defeated when its slot is hidden (Flags1 bit 0), off the map (X $7F) or holds
   another type (+3B, e.g. the money bag it dropped); for each defeated one the next waiting wave enemy gets its kept slot back = it stands at
   its own cell as freshly loaded and fights.
 * OWN COLOURS (v2, user 2026-12-15): kinds that share a palette line in the original (ninja red + lizard blue: both line 3 lo) would show each
   other's colours.  Per enemy type of the room lk_fo_mkpal builds the 16 colours the ORIGINAL shows for its first placement (that room's entity
   list through SpritePaletteLUT $1A453A lo / hi in order, as InitSpritePalettes / GetSpritePalette; line 0 = that room's palette RoomPals
   $11C926; line 3 colours 10..14 = StatusBarPal $903C); palette field 2 (Nigel's line, always the same) keeps the game's colours.  The own
   renderer (vdp_render.c) tags every sprite pixel of such an entity (lk_fo_spc, read from the entity's type +3B while lk_o_sprites draws it) and
   paints it from that table, faded with the room line's level like the own room picture.
Off = bit exact: nothing changes for original rooms or own rooms without fighting enemies.  Needs tools/patch_ownroom.py first.  Idempotent.
usage: patch_ownfoe.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_OWNFOE v3"   # v3 (2026-12-15): waves (loaded hidden with HideSprite's marks, revealed one per defeated enemy by the game loop step); v2 (2026-12-15): own colours per enemy type (lk_fo_mkpal, vdp_render.c lk_fo_spc); v1 (2026-12-14): stage 1 loader

p = os.path.join(root, "src/bus.c"); s = open(p).read()
if "lk_rom_poke8" not in s:
    a = "uint8_t bus_read8(uint32_t addr) {\n"
    assert s.count(a) == 1, "bus.c: bus_read8 not found"
    s = s.replace(a, "/* " + VER + " (tools/patch_ownfoe.py): write one byte of the ROM image (cartridge memory map), returns the old byte; only for a load hook that puts the bytes back */\n"
                     "int lk_rom_poke8(uint32_t addr, uint8_t v) {\n    cpu_memory_map *map; uint8_t o;\n    addr &= 0xFFFFFF; if (addr >= 0x400000) return -1;\n"
                     "    map = &m68k.memory_map[(addr >> 16) & 0xFF]; if (!map->base) return -1;\n    o = READ_BYTE(map->base, addr & 0xFFFF); WRITE_BYTE(map->base, addr & 0xFFFF, v); return o;\n}\n" + a, 1)
    open(p, "w").write(s); print("bus.c patched: " + VER)

p = os.path.join(root, "src/func_table.c"); s = open(p).read()
if VER not in s:
    a = "uint32_t *org; } lk_or_t;"
    assert s.count(a) == 1, "func_table.c: run patch_ownroom.py first (lk_or_t not found)"
    s = s.replace(a, "uint32_t *org; int nfoe; int16_t foe[64][6]; } lk_or_t;   /* foe: fighting enemies (" + VER + ", tools/patch_ownfoe.py): entity type, cell x, y, floor height, facing, wave */", 1)
    a = "  r->anim = R->anim; R->anim = NULL;"
    assert s.count(a) == 1, "func_table.c: lk_or_json changed"
    s = s.replace(a, "  { int q; r->nfoe = R->nfoe; for (q = 0; q < R->nfoe && q < 64; q++) { r->foe[q][0] = (int16_t)R->foe[q].type; r->foe[q][1] = (int16_t)R->foe[q].x; r->foe[q][2] = (int16_t)R->foe[q].y; r->foe[q][3] = (int16_t)R->foe[q].h; r->foe[q][4] = (int16_t)R->foe[q].face; r->foe[q][5] = (int16_t)R->foe[q].wave; } }   /* " + VER + " */\n" + a, 1)
    a = "static void lk_or_h_isp(void) {"
    assert s.count(a) == 1, "func_table.c: lk_or_h_isp not found"
    s = s.replace(a, r'''extern int lk_rom_poke8(uint32_t addr, uint8_t v); static void lk_or_h_isp(void);
static int lk_fo_donor = -2; static uint32_t lk_fo_dadr; static int lk_fo_dlen;   /* the donor room: its record address and length (records) */
static uint8_t lk_fo_tpl[256][8]; static uint8_t lk_fo_has[256]; static int16_t lk_fo_troom[256];   /* per entity type: the record of its first placement in the original + that room */
static int lk_fo_proom = -1, lk_fo_pn; static uint8_t lk_fo_ptype[16]; static uint16_t lk_fo_ppal[16][16];   /* v2: own colours of the enemy types of room lk_fo_proom (MD colour words) */
static void lk_fo_scan(void) {   /* once: templates + the donor (the first room with the longest list) */
  int room, n; uint32_t a;
  if (lk_fo_donor != -2) return; lk_fo_donor = -1; lk_fo_dlen = 0;
  for (room = 0; room <= 815; room++) {
    const uint32_t off = ((uint32_t)bus_read8(0x01B090u + 2u * (uint32_t)room) << 8) | bus_read8(0x01B091u + 2u * (uint32_t)room);
    if (!off) continue;
    a = 0x01B932u + off - 1u;
    for (n = 0; n < 16 && !(bus_read8(a + 8u * (uint32_t)n) == 0xFF && bus_read8(a + 8u * (uint32_t)n + 1u) == 0xFF); n++) {
      const uint8_t t = bus_read8(a + 8u * (uint32_t)n + 5u); int k;
      if (!lk_fo_has[t]) { for (k = 0; k < 8; k++) lk_fo_tpl[t][k] = bus_read8(a + 8u * (uint32_t)n + (uint32_t)k); lk_fo_has[t] = 1; lk_fo_troom[t] = (int16_t)room; } }
    if (n > lk_fo_dlen) { lk_fo_dlen = n; lk_fo_donor = room; lk_fo_dadr = a; } }
  printf("ownfoe: donor room %d (%d records at $%06X)\n", lk_fo_donor, lk_fo_dlen, (unsigned)lk_fo_dadr); fflush(stdout);
}
static int lk_fo_w(uint32_t a) { return (bus_read8(a) << 8) | bus_read8(a + 1u); }
static void lk_fo_mkpal(int t, uint16_t *p) {   /* v2: the 16 colours type t shows at its first placement in the original (MD colour words) */
  const int room = lk_fo_troom[t], pf = lk_fo_tpl[t][1] >> 6; int i;
  memset(p, 0, 16 * sizeof *p); p[1] = 0x0CCC;
  if (pf == 0) { const uint32_t tab = ((uint32_t)lk_fo_w(0xA0A00u) << 16) | (uint32_t)lk_fo_w(0xA0A02u), pb = 0x11C926u + 26u * bus_read8(tab + 8u * (uint32_t)room + 5u);
    for (i = 0; i < 13; i++) p[2 + i] = (uint16_t)lk_fo_w(pb + 2u * (uint32_t)i); return; }
  if (pf == 3) for (i = 0; i < 5; i++) p[10 + i] = (uint16_t)lk_fo_w(0x903Cu + 2u * (uint32_t)i);
  { const uint32_t off = (uint32_t)lk_fo_w(0x01B090u + 2u * (uint32_t)room), a = 0x01B932u + off - 1u; int n;
    for (n = 0; n < 16 && off && lk_fo_w(a + 8u * (uint32_t)n) != 0xFFFF; n++) {
      const int f = bus_read8(a + 8u * (uint32_t)n + 1u) >> 6, ty = bus_read8(a + 8u * (uint32_t)n + 5u); uint32_t l = 0x1A453Au;
      if (f != pf) continue;
      for (; bus_read8(l) != 0xFF; l += 2u) { int v; if (bus_read8(l) != ty) continue; v = bus_read8(l + 1u);
        if (v & 0x80) { if (pf == 1) for (i = 0; i < 7; i++) p[8 + i] = (uint16_t)lk_fo_w(0x1A4BA0u + 14u * (uint32_t)(v & 0x7F) + 2u * (uint32_t)i); }
        else for (i = 0; i < 6; i++) p[2 + i] = (uint16_t)lk_fo_w(0x1A47E0u + 12u * (uint32_t)(v & 0x7F) + 2u * (uint32_t)i); } } }
}
static int lk_fo_dbg = -1;
int lk_fo_pal_for(int room, int type) {   /* v2, vdp_render.c: 1.. = own colour table of this enemy type in this own room, 0 = the game's colours */
  int k; if (lk_fo_dbg < 0) lk_fo_dbg = getenv("LANDSTALKER_OWNFOE_LOG") != NULL;   /* test aid: the own colour tables and the renderer's asks */
  if (lk_fo_dbg) { static long last; if (platform_frame_number() != last && platform_frame_number() % 60 == 0) { last = platform_frame_number(); printf("ownfoe: frame %ld asks room %d type %d (table room %d, %d types)\n", last, room, type, lk_fo_proom, lk_fo_pn); fflush(stdout); } }
  if (room != lk_fo_proom || room < 816) return 0;
  for (k = 0; k < lk_fo_pn; k++) if (lk_fo_ptype[k] == (uint8_t)type) return k + 1;
  return 0;
}
const uint16_t *lk_fo_palp(int k) { return (k >= 1 && k <= 16) ? lk_fo_ppal[k - 1] : lk_fo_ppal[0]; }
static int lk_fo_wroom = -1, lk_fo_nr; static uint8_t lk_fo_st[16], lk_fo_ty[16], lk_fo_snap[16][128];   /* v3: per loaded record (slot j + 1): 0 fighting, 1 waiting (wave), 2 defeated; its type; a waiting one's fresh slot */
static gen_func_t lk_fo_o_loop; static int lk_fo_wnew;
static int lk_fo_gone(int j) {   /* v3: the fighting enemy of record j is defeated */
  const uint32_t a = 0xFF5480u + 0x80u * (uint32_t)j;
  return (bus_read8(a + 8u) & 1) || bus_read8(a) == 0x7F || bus_read8(a + 0x3Bu) != lk_fo_ty[j];
}
static void lk_fo_step(void) {   /* v3: once per game loop step in the room the waves belong to */
  int j, w, free = 0; const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205);
  if (rm != lk_fo_wroom) return;
  if (lk_fo_wnew) { lk_fo_wnew = 0; for (j = 0; j < lk_fo_nr; j++) if (lk_fo_st[j] == 1) {   /* first step in the room: keep each wave's slot as the finished load left it, then hide it (HideSprite's marks) */
      const uint32_t a = 0xFF5480u + 0x80u * (uint32_t)j; int k; for (k = 0; k < 128; k++) lk_fo_snap[j][k] = bus_read8(a + (uint32_t)k); }
    for (j = 0; j < lk_fo_nr; j++) if (lk_fo_st[j] == 1) { bus_write8(0xFF5480u + 0x80u * (uint32_t)j, 0xFF); break; }   /* the entity list ends before the first waiting wave: the game does not know the waiting ones at all */
    return; }
  for (j = 0; j < lk_fo_nr; j++) if (lk_fo_st[j] == 0 && lk_fo_gone(j)) { lk_fo_st[j] = 2; free++; }
  for (w = 0; w < lk_fo_nr && free > 0; w++) if (lk_fo_st[w] == 1) {
    const uint32_t a = 0xFF5480u + 0x80u * (uint32_t)w; int k;
    for (k = 0; k < 128; k++) bus_write8(a + (uint32_t)k, lk_fo_snap[w][k]);
    lk_fo_st[w] = 0; free--;
    if (w + 1 < lk_fo_nr && lk_fo_st[w + 1] == 1) bus_write8(a + 0x80u, 0xFF);   /* the list end moves behind it (the waves come in load order) */
    if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld wave enemy %d (type %d) comes\n", platform_frame_number(), w, lk_fo_ty[w]); fflush(stdout); } }
}
static void lk_fo_h_loop(void) { lk_fo_o_loop(); lk_fo_step(); }
static int lk_fo_isp(const lk_or_t *r, int rm, uint32_t ret) {   /* ''' + VER + r''': load the room's fighting enemies through the game's own loader; 0 = none (the caller runs the figure-free room) */
  uint8_t save[16 * 8 + 2]; int n = 0, i, k;
  if (!r->nfoe) return 0;
  lk_fo_scan(); if (lk_fo_donor < 0 || lk_or_empty < 0) return 0;
  for (i = 0; i < lk_fo_dlen * 8 + 2; i++) save[i] = bus_read8(lk_fo_dadr + (uint32_t)i);
  lk_fo_proom = rm; lk_fo_pn = 0;
  if (!lk_fo_o_loop) { lk_fo_o_loop = func_table_lookup(0x001788u); if (lk_fo_o_loop) func_table_register(0x001788u, lk_fo_h_loop); }   /* v3: after LK_OWNROOM's / LK_OWNFIG's wrappers: all run */
  lk_fo_wroom = -1; lk_fo_nr = 0; if (lk_fo_dbg < 0) lk_fo_dbg = getenv("LANDSTALKER_OWNFOE_LOG") != NULL;
  for (i = 0; i < 2 * r->nfoe && n < lk_fo_dlen && n < 15; i++) {   /* v3: the fighting ones first, then the waves */
    const int q2 = i % r->nfoe, wave = i >= r->nfoe, t = r->foe[q2][0] & 0xFF; uint8_t rec[8];
    if (!lk_fo_has[t] || (r->foe[q2][5] != 0) != wave) continue;   /* (a type the original never places) */
    if ((lk_fo_tpl[t][1] >> 6) != 2) { int q; for (q = 0; q < lk_fo_pn && lk_fo_ptype[q] != t; q++) ; if (q == lk_fo_pn && lk_fo_pn < 16) { lk_fo_ptype[lk_fo_pn] = (uint8_t)t; lk_fo_mkpal(t, lk_fo_ppal[lk_fo_pn]); lk_fo_pn++; } }   /* v2: own colours (not for Nigel's line 2) */
    memcpy(rec, lk_fo_tpl[t], 8);
    rec[0] = (uint8_t)(((r->foe[q2][1] + 12) & 0x3F) | ((r->foe[q2][4] & 3) << 6));
    rec[1] = (uint8_t)(((r->foe[q2][2] + 12) & 0x3F) | (rec[1] & 0xC0));
    rec[3] = (uint8_t)(rec[3] | 0xC0);
    rec[6] = (uint8_t)((rec[6] & 0xF0) | (r->foe[q2][3] & 0x0F));
    for (k = 0; k < 8; k++) lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + (uint32_t)k, rec[k]);
    lk_fo_st[n] = (uint8_t)wave; lk_fo_ty[n] = (uint8_t)t; n++; }
  lk_fo_nr = n;
  lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n, 0xFF); lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + 1u, 0xFF);
  {   /* the game sees the usual figure-free stand-in room (lk_or_empty, as without enemies), whose offset word points at the donor's records for this call only
         (no room-specific code of the donor room, e.g. the Swamp Shrine boss room 28, sees its own number) */
    const uint32_t oa = 0x01B090u + 2u * (uint32_t)lk_or_empty, off = lk_fo_dadr - 0x01B932u + 1u; const int o0 = bus_read8(oa), o1 = bus_read8(oa + 1u);
    lk_rom_poke8(oa, (uint8_t)(off >> 8)); lk_rom_poke8(oa + 1u, (uint8_t)off);
    bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8)); bus_write8(0xFF1205, (uint8_t)lk_or_empty);
    func_table_register(0x01953Au, lk_or_o_isp); func_table_jsr(0x01953Au, ret); func_table_register(0x01953Au, lk_or_h_isp);
    bus_write8(0xFF1204, (uint8_t)(rm >> 8)); bus_write8(0xFF1205, (uint8_t)rm);
    lk_rom_poke8(oa, (uint8_t)o0); lk_rom_poke8(oa + 1u, (uint8_t)o1); }
  for (i = 0; i < lk_fo_dlen * 8 + 2; i++) lk_rom_poke8(lk_fo_dadr + (uint32_t)i, save[i]);
  { int nw = 0; for (i = 0; i < n; i++) nw += lk_fo_st[i] == 1;   /* v3: the waves are kept + hidden at the first game loop step in the room (lk_fo_step: the room load has finished then) */
    if (nw) { lk_fo_wroom = rm; lk_fo_wnew = 1; }
    printf("ownfoe: room %d: %d of them wait as waves\n", rm, nw); }
  printf("ownfoe: room %d: %d fighting enem%s loaded (of %d), %d own colour table(s)\n", rm, n, n == 1 ? "y" : "ies", r->nfoe, lk_fo_pn); fflush(stdout);
  if (getenv("LANDSTALKER_OWNFOE_LOG")) for (i = 0;   /* test aid (see lk_fo_pal_for): the own colour tables of the room */ i < lk_fo_pn; i++) { printf("ownfoe: type %d (first in room %d):", lk_fo_ptype[i], lk_fo_troom[lk_fo_ptype[i]]); for (k = 0; k < 16; k++) printf(" %03X", lk_fo_ppal[i][k]); printf("\n"); }
  func_table_rts(); return 1;
}
''' + a, 1)
    a = "  ret = bus_read32(g_m68k.a[7]);\n  bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8));"
    assert s.count(a) == 1, "func_table.c: lk_or_h_isp body changed"
    s = s.replace(a, "  ret = bus_read32(g_m68k.a[7]);\n  if (lk_fo_isp(lk_or_get(rm), rm, ret)) return;   /* " + VER + ": fighting enemies */\n  bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8));", 1)
    open(p, "w").write(s); print("func_table.c patched: " + VER)

p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c"); s = open(p).read()
if VER not in s:
    a = "static void lk_o_room_load(int room) {"
    assert s.count(a) == 1, "vdp_render.c: lk_o_room_load not found"
    s = s.replace(a, "extern int lk_fo_pal_for(int room, int type); extern const uint16_t *lk_fo_palp(int k);   /* " + VER + " (tools/patch_ownfoe.py): own colours of fighting enemies */\n"
                     "static uint8 lk_fo_spc[224][448]; static int lk_fo_curp;   /* per sprite pixel: its enemy's own colour table (0 = the game's colours) */\n" + a, 1)
    a = "      lk_or_curk = (xw + yw) / 2 - 192; }"
    assert s.count(a) == 1, "vdp_render.c: run patch_ownroom.py first (entity depth line not found)"
    s = s.replace(a, a + "\n    { const int orm = (src[0x1204 ^ 1] << 8) | src[0x1205 ^ 1]; lk_fo_curp = (offs[k] && orm >= 816) ? lk_fo_pal_for(orm, src[((0xFF543Bu + (uint32_t)offs[k]) & 0xFFFF) ^ 1]) : 0; }   /* " + VER + ": the entity's own colours (type +3B) */", 1)
    a = "    lk_or_curk = 32767;   /* LK_OWNROOM: effect pieces drawn outside a figure have no depth (always in front) */\n"
    assert s.count(a) == 1, "vdp_render.c: entity loop end not found"
    s = s.replace(a, a + "    lk_fo_curp = 0;   /* " + VER + " */\n", 1)
    a = "    if (X < 448) lk_or_spk[Y][X] = (int16_t)lk_or_curk;   /* LK_OWNROOM */\n"
    assert s.count(a) == 2, "vdp_render.c: sprite pixel depth writes not found"
    s = s.replace(a, a + "    if (X < 448) lk_fo_spc[Y][X] = (uint8)lk_fo_curp;   /* " + VER + " */\n")
    a = "      lk_o_shok[i] = (!black"
    assert s.count(a) == 1, "vdp_render.c: own renderer pixel loop changed"
    s = s.replace(a, "      if (!black && src == 1 && (sp & 0x200) && sl >= 0 && sl < 224 && si >= 0 && si < 448 && lk_fo_spc[sl][si] && lk_or_room_on(rm)) {   /* " + VER + ": a fighting enemy's pixel in its own colours, faded like the room picture */\n"
                     "        int md = lk_fo_palp(lk_fo_spc[sl][si])[sp & 15]; if (lk_o_lvl0) md = lk_o_darken(md, lk_o_lvl0); col = pixel_lut[1][((md >> 9) & 7) << 6 | ((md >> 5) & 7) << 3 | ((md >> 1) & 7)]; }\n" + a, 1)
    open(p, "w").write(s); print("vdp_render.c patched: " + VER)


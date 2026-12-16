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
   at most 15 fighting enemies per room (the game's slots); colours = the game's palette lines (own colours come later); "wave": true ones
   are not loaded yet.
Off = bit exact: nothing changes for original rooms or own rooms without fighting enemies.  Needs tools/patch_ownroom.py first.  Idempotent.
usage: patch_ownfoe.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_OWNFOE v1"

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
static int lk_of_donor = -2; static uint32_t lk_of_dadr; static int lk_of_dlen;   /* the donor room: its record address and length (records) */
static uint8_t lk_of_tpl[256][8]; static uint8_t lk_of_has[256];   /* per entity type: the record of its first placement in the original */
static void lk_of_scan(void) {   /* once: templates + the donor (the first room with the longest list) */
  int room, n; uint32_t a;
  if (lk_of_donor != -2) return; lk_of_donor = -1; lk_of_dlen = 0;
  for (room = 0; room <= 815; room++) {
    const uint32_t off = ((uint32_t)bus_read8(0x01B090u + 2u * (uint32_t)room) << 8) | bus_read8(0x01B091u + 2u * (uint32_t)room);
    if (!off) continue;
    a = 0x01B932u + off - 1u;
    for (n = 0; n < 16 && !(bus_read8(a + 8u * (uint32_t)n) == 0xFF && bus_read8(a + 8u * (uint32_t)n + 1u) == 0xFF); n++) {
      const uint8_t t = bus_read8(a + 8u * (uint32_t)n + 5u); int k;
      if (!lk_of_has[t]) { for (k = 0; k < 8; k++) lk_of_tpl[t][k] = bus_read8(a + 8u * (uint32_t)n + (uint32_t)k); lk_of_has[t] = 1; } }
    if (n > lk_of_dlen) { lk_of_dlen = n; lk_of_donor = room; lk_of_dadr = a; } }
  printf("ownfoe: donor room %d (%d records at $%06X)\n", lk_of_donor, lk_of_dlen, (unsigned)lk_of_dadr); fflush(stdout);
}
static int lk_of_isp(const lk_or_t *r, int rm, uint32_t ret) {   /* ''' + VER + r''': load the room's fighting enemies through the game's own loader; 0 = none (the caller runs the figure-free room) */
  uint8_t save[16 * 8 + 2]; int n = 0, i, k;
  if (!r->nfoe) return 0;
  lk_of_scan(); if (lk_of_donor < 0 || lk_or_empty < 0) return 0;
  for (i = 0; i < lk_of_dlen * 8 + 2; i++) save[i] = bus_read8(lk_of_dadr + (uint32_t)i);
  for (i = 0; i < r->nfoe && n < lk_of_dlen && n < 15; i++) {
    const int t = r->foe[i][0] & 0xFF; uint8_t rec[8];
    if (!lk_of_has[t] || r->foe[i][5]) continue;   /* (a type the original never places; waves: later) */
    memcpy(rec, lk_of_tpl[t], 8);
    rec[0] = (uint8_t)(((r->foe[i][1] + 12) & 0x3F) | ((r->foe[i][4] & 3) << 6));
    rec[1] = (uint8_t)(((r->foe[i][2] + 12) & 0x3F) | (rec[1] & 0xC0));
    rec[3] = (uint8_t)(rec[3] | 0xC0);
    rec[6] = (uint8_t)((rec[6] & 0xF0) | (r->foe[i][3] & 0x0F));
    for (k = 0; k < 8; k++) lk_rom_poke8(lk_of_dadr + 8u * (uint32_t)n + (uint32_t)k, rec[k]);
    n++; }
  lk_rom_poke8(lk_of_dadr + 8u * (uint32_t)n, 0xFF); lk_rom_poke8(lk_of_dadr + 8u * (uint32_t)n + 1u, 0xFF);
  {   /* the game sees the usual figure-free stand-in room (lk_or_empty, as without enemies), whose offset word points at the donor's records for this call only
         (no room-specific code of the donor room, e.g. the Swamp Shrine boss room 28, sees its own number) */
    const uint32_t oa = 0x01B090u + 2u * (uint32_t)lk_or_empty, off = lk_of_dadr - 0x01B932u + 1u; const int o0 = bus_read8(oa), o1 = bus_read8(oa + 1u);
    lk_rom_poke8(oa, (uint8_t)(off >> 8)); lk_rom_poke8(oa + 1u, (uint8_t)off);
    bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8)); bus_write8(0xFF1205, (uint8_t)lk_or_empty);
    func_table_register(0x01953Au, lk_or_o_isp); func_table_jsr(0x01953Au, ret); func_table_register(0x01953Au, lk_or_h_isp);
    bus_write8(0xFF1204, (uint8_t)(rm >> 8)); bus_write8(0xFF1205, (uint8_t)rm);
    lk_rom_poke8(oa, (uint8_t)o0); lk_rom_poke8(oa + 1u, (uint8_t)o1); }
  for (i = 0; i < lk_of_dlen * 8 + 2; i++) lk_rom_poke8(lk_of_dadr + (uint32_t)i, save[i]);
  printf("ownfoe: room %d: %d fighting enem%s loaded (of %d)\n", rm, n, n == 1 ? "y" : "ies", r->nfoe); fflush(stdout);
  func_table_rts(); return 1;
}
''' + a, 1)
    a = "  ret = bus_read32(g_m68k.a[7]);\n  bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8));"
    assert s.count(a) == 1, "func_table.c: lk_or_h_isp body changed"
    s = s.replace(a, "  ret = bus_read32(g_m68k.a[7]);\n  if (lk_of_isp(lk_or_get(rm), rm, ret)) return;   /* " + VER + ": fighting enemies */\n  bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8));", 1)
    open(p, "w").write(s); print("func_table.c patched: " + VER)

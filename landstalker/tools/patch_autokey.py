#!/usr/bin/env python3
"""Key comfort (user 2026-11-29, 'wie Zelda'):
(1) Option 'Auto Key Doors' (Options > Comfort, id 68, ~/.landstalker_autokey 0|1, env LANDSTALKER_AUTOKEY wins; default 1, 0 = the original: keys only from the menu):
    Nigel pushes against a KEY DOOR (he stands on its door cell = Player_GroundType $FF5423 & $3F in $1A..$1C or $26 / $27, the cells ItemUseKey $008B04
    accepts) with a direction held and does not move for 20 map passes, and he owns a key (inventory nibble of item $32 KEY at g_Inventory $FF1040 + $19,
    low nibble = quantity + 1) -> the game's own key use runs as from the menu: UseItemDispatch $0085F2 with d0 = $32 (ItemUseKey: checks the cell,
    j_CheckUnlockDoor for $26 / $27, ConsumeItem) and, when it succeeded (g_UsedItemId $FF1152 bit 7 = ReturnSuccessAndEnablePostUse), the post-use
    dispatcher PostUseItemDispatch $008BC8 (PostUseItemTable -> PostUseKey $008CB6: sound + door opening), then bit 7 is cleared (the menu path would
    run it after the menu closes). Menu drawing / the 'can't use' text box are suppressed like Quick Items (lk_q_active). A cool-down of 60 passes
    follows every try. Hook: patch_quick.py's ProcessActionButton wrapper lk_h_pab (once per map pass).
(2) Modern HUD: in DUNGEON rooms (the room map areas, roommap/layout.txt, whose name is one of the ten dungeons with key doors: swamp shrine,
    Mercator dungeon, KN cave, waterfall shrine, thieves' hideout, Verla mines, Destel well, lake shrine, KN labyrinth, Mir's tower; found by a scan of
    all room height maps for the key door floor types) the key count (also 0) + a 10 x 4 key icon (user picked variant A of
    ~/Project-Friday-Test/Mockups/hud_schluessel.png, icon right of the number like the money bag) one line above the gold.
Test aid: LANDSTALKER_AUTOKEY_GIVE=n sets n keys once (first pass in the game); LANDSTALKER_AUTOKEY_DBG=1 prints every try.
Needs patch_quick.py, patch_roommap.py, patch_modernhud.py (LK_MHBAG v2), patch_centre.py (option id 67) first.  Idempotent.  usage: patch_autokey.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_AUTOKEY v5"   # v4: own rooms with key doors show the key count; v5 (2026-12-20, user: key picked up in an own room not shown): own rooms checked every frame, without the story flag, also while Nigel holds a key

def rep(s, a, b, what):
    assert s.count(a) == 1, ("anchor not found once: " + what, a[:90])
    return s.replace(a, b)

# ---- func_table.c: option storage, the push detection + key use, menu row ---------------------------------------------
p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER in s:
    print("func_table.c already patched: " + VER)
else:
    assert "static int lk_q_active" in s and '"Centered View" };' in s, "func_table.c: run patch_quick.py and patch_centre.py first"
    module = r'''/* ---- ''' + VER + r''': key doors open when Nigel pushes against them with a key (tools/patch_autokey.py) ---- */
static int lk_ak_o = -1, lk_ak_cnt, lk_ak_px = -1, lk_ak_py = -1, lk_ak_dbg = -1, lk_ak_give = -2;
int lk_ak_get(void) { if (lk_ak_o < 0) { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_AUTOKEY"); char pth[512]; FILE *f; int v = 1;
    snprintf(pth, sizeof pth, "%s/.landstalker_autokey", h ? h : "."); f = fopen(pth, "r"); if (f) { if (fscanf(f, "%d", &v) != 1) v = 1; fclose(f); }
    if (e && *e) v = atoi(e); lk_ak_o = v ? 1 : 0; } return lk_ak_o; }
void lk_ak_step(void) { const char *h = getenv("HOME"); char pth[512]; FILE *f; lk_ak_get(); lk_ak_o = !lk_ak_o;
    snprintf(pth, sizeof pth, "%s/.landstalker_autokey", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%d\n", lk_ak_o); fclose(f); } }
static void lk_ak_noflags(void) { }   /* test aid LANDSTALKER_DOORS_SHUT=1: CheckLockedDoorSpriteFlags $01A446 does nothing = every original key door stands (reference pictures, 2026-12-19) */
static void lk_ak_tick(void) {   /* once per map pass (ProcessActionButton wrapper) */
    int gt, door, keys, x, y, dir, v;
    { static int dt; if (!dt) { dt = 1; if (getenv("LANDSTALKER_DOORS_SHUT")) { if (func_table_lookup(0x01A446u)) { func_table_register(0x01A446u, lk_ak_noflags); printf("autokey: test aid - original key doors always shut\n"); } else printf("autokey: CheckLockedDoorSpriteFlags not a function\n"); } } }
    if (lk_ak_give == -2) { const char *e = getenv("LANDSTALKER_AUTOKEY_GIVE"); lk_ak_give = e ? atoi(e) : -1; const char *d = getenv("LANDSTALKER_AUTOKEY_DBG"); lk_ak_dbg = d ? atoi(d) : 0; }
    if (lk_ak_give >= 0 && bus_read16(0xFF543Eu) != 0) { v = bus_read8(0xFF1059u); bus_write8(0xFF1059u, (uint8_t)((v & 0xF0) | ((lk_ak_give + 1) & 15))); lk_ak_give = -1; }   /* test aid only: n keys once, in the game */
    if (!lk_ak_get()) { lk_ak_cnt = 0; return; }
    if (lk_ak_cnt < 0) { lk_ak_cnt++; return; }   /* cool-down after a try */
    gt = bus_read8(0xFF5423u) & 0x3F; door = (gt >= 0x1A && gt <= 0x1C) || gt == 0x26 || gt == 0x27;
    keys = (bus_read8(0xFF1059u) & 15) - 1;
    dir = recomp_input_read_pad(0) & (GEN_BTN_UP | GEN_BTN_DOWN | GEN_BTN_LEFT | GEN_BTN_RIGHT);
    x = bus_read16(0xFF5414u); y = bus_read16(0xFF5416u);
    if (door && keys > 0 && dir && x == lk_ak_px && y == lk_ak_py && bus_read16(0xFF12DEu) == 0 && bus_read16(0xFF543Eu) != 0) lk_ak_cnt++; else lk_ak_cnt = 0;
    lk_ak_px = x; lk_ak_py = y;
    if (lk_ak_cnt < 10) return;   /* v2: 10 passes (~1/6 s; v1 20, user: 'noch kuerzer') */
    lk_ak_cnt = -60;
    { M68kContext sv = g_m68k; int ok;
      lk_q_active = 1; lk_q_failed = 0;
      g_m68k.d[0] = 0x32u; lk_call(0x0085F2u);   /* UseItemDispatch -> ItemUseKey $008B04 (cell check, j_CheckUnlockDoor, ConsumeItem) */
      lk_q_active = 0; g_m68k = sv;
      ok = !lk_q_failed && (bus_read8(0xFF1152u) & 0x80);
      if (lk_ak_dbg) printf("autokey: floor %02X keys %d -> %s, keys now %d\n", gt, keys, ok ? "door opens" : "refused", (bus_read8(0xFF1059u) & 15) - 1);
      if (ok) { sv = g_m68k; lk_call(0x008BC8u); g_m68k = sv;   /* PostUseItemDispatch -> PostUseKey $008CB6: sound + door */
                bus_write8(0xFF1152u, (uint8_t)(bus_read8(0xFF1152u) & 0x7F)); } }
}
'''
    s = rep(s, "static void lk_h_pab(void) {", module + "static void lk_h_pab(void) {", "func_table.c lk_h_pab")
    s = rep(s, "    lk_o_pab();\n}\nstatic void lk_h_dil(void)", "    lk_ak_tick();   /* " + VER + " */\n    lk_o_pab();\n}\nstatic void lk_h_dil(void)", "func_table.c lk_h_pab body")
    s = rep(s, "static const char *lk_id_name[68] = {", "static const char *lk_id_name[69] = {", "func_table.c lk_id_name size")
    s = rep(s, '"Centered View" };', '"Centered View", "Auto Key Doors" };   /* 68: ' + VER + ' */', "func_table.c lk_id_name")
    s = rep(s, 'case 67: return "Full Height: hero in the middle";', 'case 67: return "Full Height: hero in the middle"; case 68: return "Push a key door to open it";', "func_table.c help")
    s = rep(s, "static const int lk_ids_comf[8] = { 14, 10, 35,", "static const int lk_ids_comf[9] = { 14, 10, 68, 35,", "func_table.c lk_ids_comf")
    s = rep(s, "= { 9, 8, 12, 5, 6, 8, 3, 20, 4 };", "= { 9, 8, 12, 5, 6, 9, 3, 20, 4 };   /* " + VER + ": Comfort + Auto Key Doors */", "func_table.c lk_pg_cnt")
    open(p, "w").write(s)
    print("func_table.c patched: " + VER)

# ---- platform_sdl.c: option id 68 + the dungeon room list for the HUD ---------------------------------------------------
p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
if VER in s:
    print("platform_sdl.c already patched: " + VER)
else:
    a = "extern int lk_ctr_get(void); extern void lk_ctr_step(void);"
    s = rep(s, a, a + " extern int lk_ak_get(void); extern void lk_ak_step(void);   /* " + VER + " */", "platform_sdl.c extern")
    s = rep(s, "case 67: return lk_ctr_get();", "case 67: return lk_ctr_get(); case 68: return lk_ak_get();", "platform_sdl.c get")
    s = rep(s, "case 67: lk_ctr_step(); break;", "case 67: lk_ctr_step(); break; case 68: lk_ak_step(); break;", "platform_sdl.c step")
    dun = r'''/* ---- ''' + VER + r''': is a room part of a dungeon with key doors? (room map areas, roommap/layout.txt; own parse, read once) ---- */
static volatile int lk_akd_ready; static uint8_t lk_akd_room[1024];
int lk_ak_dungeon(int room) {
    if (room >= 816) { extern int lk_fo_haskey(int room); return lk_fo_haskey(room); }   /* v4 (2026-12-19): own rooms with a key door (tools/patch_ownfoe.py v39) */
    if (!lk_akd_ready) {
        static const char *D[] = { "SWAMP_SHRINE", "MERCATOR_DUNGEON", "KN_CAVE", "WATERFALL_SHRINE", "THIEVES_HIDEOUT", "VERLA_MINES", "DESTEL_WELL", "LAKE_SHRINE", "KN_LABYRINTH", "MIR_TOWER" };
        static uint8_t isd[256]; char dir[700], path[760], l[256], nm[64]; FILE *f; int a, b, i;
        const char *e = getenv("LANDSTALKER_MAPDIR"); if (e && *e) snprintf(dir, sizeof dir, "%s", e); else { char *bp = SDL_GetBasePath(); snprintf(dir, sizeof dir, "%sroommap", bp ? bp : "./"); if (bp) SDL_free(bp); }
        snprintf(path, sizeof path, "%s/layout.txt", dir); f = fopen(path, "r");
        if (f) { while (fgets(l, sizeof l, f)) {
            if (l[0] == 'A' && sscanf(l + 2, "%d %*d %63s", &a, nm) == 2 && a >= 0 && a < 256) { for (i = 0; i < 10; i++) if (!strcmp(nm, D[i])) isd[a] = 1; }
            else if (l[0] == 'R' && sscanf(l + 2, "%d %d", &a, &b) == 2 && a >= 0 && a < 1024 && b >= 0 && b < 256) lk_akd_room[a] = (uint8_t)(1 + isd[b]); }
          fclose(f); }
        lk_akd_ready = 1; }
    return room >= 0 && room < 1024 && lk_akd_room[room] == 2;
}
'''
    s = rep(s, "void lk_map_request(void) {", dun + "void lk_map_request(void) {", "platform_sdl.c lk_map_request")
    open(p, "w").write(s)
    print("platform_sdl.c patched: " + VER)

# ---- vdp_render.c: key count + key icon above the gold in dungeon rooms (Modern HUD) -----------------------------------
p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER in s:
    print("vdp_render.c already patched: " + VER)
else:
    a = "static void lk_mh_bag(int x, int y) {"
    key = r'''int lk_ak_dungeon(int room);   /* ''' + VER + r''' (platform_sdl.c) */
static void lk_mh_key(int x, int y) {   /* ''' + VER + r''': 10 x 4 key (user picked variant A): round bow left with a hole, shaft, two bits; silver grey with a highlight, dark outline */
  static const char *g[4] = { ".GGG......", "GL.GGGGGGG", "G..GDDGDGD", ".GDD...D.D" };
  int i, j, i2, j2;
  for (j = -1; j <= 4; j++) for (i = -1; i <= 10; i++) { int me = i >= 0 && j >= 0 && i < 10 && j < 4 && g[j][i] != '.', n = 0;
    if (me) continue; for (j2 = -1; j2 <= 1; j2++) for (i2 = -1; i2 <= 1; i2++) { int xx = i + i2, yy = j + j2; if (xx >= 0 && yy >= 0 && xx < 10 && yy < 4 && g[yy][xx] != '.') n = 1; }
    if (n) lk_mh_put(x + i, y + j, 0x0A0814u, 255); }   /* LK_MHSOLID v1 */
  for (j = 0; j < 4; j++) for (i = 0; i < 10; i++) { char c = g[j][i]; if (c == '.') continue;
    lk_mh_put(x + i, y + j, c == 'L' ? 0xF4F4FAu : c == 'D' ? 0x6E6E7Au : 0xB4B4BEu, 255); }   /* v2: silver grey like the key item (user 2026-11-29) */
}
'''
    s = rep(s, a, key + a, "vdp_render.c lk_mh_bag")
    b = "    lk_mh_otext(gx, gy, gt, white); lk_mh_bag(gx + gw + 3, gy); }"
    s = rep(s, b, b + r'''
  { static int ak_room = -2, ak_dun; int nk, kq; char kt[4];   /* ''' + VER + r''': dungeon rooms: key count + key icon one line above the gold, right aligned with the money bag */
    const int ak_own = lk_o_room >= 816; kq = (SW(0xFF1058) & 15) - 1; if (kq < 0) kq = 0;
    if (lk_o_room != ak_room || ak_own) { ak_room = lk_o_room; ak_dun = lk_ak_dungeon(ak_room); }   /* v5: own rooms every frame (the own room data may load after the first frame of the room) */
    if (ak_own ? (ak_dun || kq > 0) : (ak_dun && (SW(0xFF1000) & 0x8000))) {   /* v5: own rooms: a key door here or a key in the bag, no story flag (test games start before it) */ int kx, ky, gr = w - 6;   /* v3: only after story flag NIGEL_AWOKEN_FROM_KNC_WATERFALL ($FF1000 bit 7, FLAGS.md): the intro's raft ride passes KN cave rooms, the key count there would spoil that it is a dungeon (user 2026-11-29) */ kq = (SW(0xFF1058) & 15) - 1; if (kq < 0) kq = 0; nk = snprintf(kt, sizeof kt, "%d", kq);
      kx = gr - 10 - 3 - (nk * 6 - 1); ky = bottom - 6 - 7 - 11; lk_mh_otext(kx, ky, kt, white); lk_mh_key(gr - 10, ky + 2);   /* v2: last digit on the gold's last digit column, key 3 px right of it */ } }''', "vdp_render.c gold")
    open(p, "w").write(s)
    print("vdp_render.c patched: " + VER)

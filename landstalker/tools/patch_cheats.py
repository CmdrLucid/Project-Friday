#!/usr/bin/env python3
"""CHEATS (2026-12-26, GitHub #37 Yui12; user: list and rules agreed): Options > Cheats, a page of its own (root row after Language / Region), ids 75..95.
 75 Infinite Health   what enemies and poison take from Nigel is 0 (RemoveHealth $017830 with a5 = Nigel; calls out of the story scripts $012000..$014FFF
                      stay as they are); switching it on also fills the health
 76 Full Sword Charge  the game's own charging step IncrementSwordCharge $017858 (runs only with a magic sword equipped) fills the meter at once
 77 Enemy Gold         1x / 2x / 5x / 10x: the call of AddGold for money picked up from the ground (return address $018870); chests, sales, the ending untouched
 78 Fill Gold          9999 (action)
 79 Fill Supplies      9 of every item that is used up: EkeEke, Detox Grass, Gaia Statue, Golden Statue, Mind Repair, Anti Paralyze, Dahl, Restoration (action);
                      keys, casino tickets and everything the story asks for are left out on purpose (a run could be broken)
 80..95 items $01..$10 the four swords, boots, armours and rings one by one (action)
WHERE THE SWITCHES LIVE: in the SAVE, not in a settings file: $FF10A1 (own achievement marks, LK_ACH; unused tail of g_ChestOpenFlags, saved with the slot, cleared by
New Game): bit 3 = cheats were used in this run, bit 4 = Infinite Health, bit 5 = Full Sword Charge, bits 6-7 = Enemy Gold step.  So a New Game is always clean and
another slot is not touched.  Everything off = every hook calls the original at once = bit exact.
ACHIEVEMENTS: with bit 3 set the run unlocks nothing any more (tools/achieve/achieve.c LK_ACH v6).  The first cheat of a run therefore asks SURE? (help line: 'No more
achievements in this run'), a second press does it.  In the file select no game runs: the rows show '-' and do nothing.
Test aid LANDSTALKER_CHEATS=health,sword,gold (e.g. 1,1,3).  Needs patch_achieve.py and patch_ending.py right before it (id 74, page table).  Idempotent.
usage: patch_cheats.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_CHEATS v1"
GEAR = ["Magic Sword", "Sword of Ice", "Thunder Sword", "Sword of Gaia", "Fireproof Boots", "Iron Boots", "Healing Boots", "Snow Spikes",
        "Steel Breast", "Chrome Breast", "Shell Breast", "Hyper Breast", "Mars Stone", "Moon Stone", "Saturn Stone", "Venus Stone"]
IDS = list(range(75, 96))


def rep(s, old, new, what):
    assert s.count(old) == 1, ("anchor not found once: " + what, old[:90], s.count(old))
    return s.replace(old, new)


p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER in s:
    print("func_table.c already patched: " + VER)
else:
    assert "LK_ENDING v1" in s and "LK_ACH v" in s, "func_table.c: run patch_achieve.py / patch_ending.py first"
    # ---- menu tables ----
    s = rep(s, "static const char *lk_id_name[75] = {", "static const char *lk_id_name[96] = {", "lk_id_name size")
    s = rep(s, '"Achievement List", "Ending" };', '"Achievement List", "Ending", "Infinite Health", "Full Sword Charge", "Enemy Gold", "Fill Gold", "Fill Supplies", '
            + ", ".join('"%s"' % g for g in GEAR) + " };   /* 75..95: " + VER + " */", "lk_id_name")
    s = rep(s, "#define LK_NPG 8 ", "#define LK_NPG 9   /* " + VER + ": page 9 = Cheats */ ", "LK_NPG")
    s = rep(s, "#define LK_RMODS 9 ", "#define LK_RMODS 10 ", "LK_RMODS")
    s = rep(s, "#define LK_RACH 10 ", "#define LK_RACH 11 ", "LK_RACH")
    s = rep(s, "#define LK_RQUIT 11\n", "#define LK_RQUIT 12\n#define LK_PGCHEAT 9   /* " + VER + " */\n", "LK_RQUIT")
    s = rep(s, "= { 12, 6, 12, 5, 6, 11, 3, 20, 5 };", "= { 13, 6, 12, 5, 6, 11, 3, 20, 5, %d };   /* %s: + Cheats */" % (len(IDS), VER), "pg_cnt")
    a = "static const int *const lk_pg_ids[LK_NPG + 1] = {"
    s = rep(s, a, "static const int lk_ids_cheat[%d] = { %s };   /* %s */\n" % (len(IDS), ", ".join(map(str, IDS)), VER) + a, "cheat ids")
    s = rep(s, "lk_ids_diff, 0, lk_ids_lang };", "lk_ids_diff, 0, lk_ids_lang, lk_ids_cheat };", "pg_ids")
    s = rep(s, '"Keybindings", "Language / Region" };', '"Keybindings", "Language / Region", "Cheats" };', "pg_name")
    # ---- values, help, change ----
    a = "static const char *lk_opt_val0(int id, int v) {\n"
    s = rep(s, a, "int lk_ch_state(int id); void lk_ch_change(int id, int dir); static void lk_ch_page(int id);   /* " + VER + " */\n" + a, "val0 proto")
    a = '    if (id == 73) return ">";'
    s = rep(s, a, "    if (id >= 75 && id <= 95) {   /* " + VER + " */\n"
            "        if (v < 0) return \"-\";   /* file select: no game runs */\n"
            "        if (lk_ch_state(id) == 1) return \"SURE?\";\n"
            "        if (id == 77) return v == 0 ? \"1x\" : v == 1 ? \"2x\" : v == 2 ? \"5x\" : \"10x\";\n"
            "        if (id == 78) { snprintf(buf, sizeof buf, \"%d\", v > 9999 ? 9999 : v); return buf; }\n"
            "        if (id == 79) return v ? \"Full\" : \"Fill\";\n"
            "        if (id >= 80) return v ? \"Owned\" : \"Take\"; }\n" + a, "val0")
    a = "static const char *lk_opt_help(int id) {\n"
    s = rep(s, a, a + "    if (id >= 75 && id <= 95) {   /* " + VER + " */\n"
            "        if (lk_ch_state(id) == 2) return \"Only while a game is running\";\n"
            "        if (lk_ch_state(id) == 1) return \"No more achievements in this run\";\n"
            "        if (id == 75) return \"Enemies cannot hurt Nigel\";\n"
            "        if (id == 76) return \"Magic swords are always charged\";\n"
            "        if (id == 77) return \"Coins from enemies count more\";\n"
            "        if (id == 78) return \"9999 gold at once\";\n"
            "        if (id == 79) return \"9 of every item you use up\";\n"
            "        return \"Puts it into the Equip menu\"; }\n", "help")
    a = "static void lk_opt_change_body(int id, int dir) {\n    int n, k, steps;\n"
    s = rep(s, a, a + "    if (id >= 75 && id <= 95) { lk_ch_change(id, dir); return; }   /* " + VER + " */\n", "change")
    a = "static void lk_opt_page(void) {   /* the whole page: labels, values, and the frame when inside the list; uploaded to the window plane */\n"   # patch_uiwide.py needs the next lines as they are
    s = rep(s, a, a + "    lk_ch_page(lk_opt_pg == LK_PGCHEAT ? lk_opt_rowid(lk_opt_row) : -1);   /* " + VER + ": another row = the question is gone */\n", "page")
    # ---- the module ----
    a = "  lk_or_loopf = platform_frame_number();\n"
    s = rep(s, a, a + "  { extern void lk_ch_tick(void); lk_ch_tick(); }   /* " + VER + " */\n", "loop tick")
    module = r'''/* ---- ''' + VER + r''': cheats (tools/patch_cheats.py); the switches live in the save: $FF10A1 bit 3 used, 4 health, 5 sword, 6-7 gold step ---- */
#define LK_CHB() bus_read8(0xFF10A1u)
static int lk_ch_arm = -1, lk_ch_hud;   /* the row that asks SURE?; 1 = redraw the HUD numbers when the game goes on */
static const uint8_t lk_ch_sup[8] = { 0x00, 0x12, 0x13, 0x14, 0x15, 0x1C, 0x2D, 0x2E };   /* EkeEke, Detox Grass, Gaia Statue, Golden Statue, Mind Repair, Anti Paralyze, Dahl, Restoration */
static int lk_ch_nib(int it) { const int b = bus_read8(0xFF1040u + (uint32_t)(it >> 1)); return (it & 1) ? b >> 4 : b & 15; }   /* g_Inventory: quantity + 1, 0 = never had */
static void lk_ch_setnib(int it, int n) { const uint32_t a = 0xFF1040u + (uint32_t)(it >> 1); const int b = bus_read8(a); bus_write8(a, (uint8_t)((it & 1) ? (b & 15) | n << 4 : (b & 0xF0) | n)); }
int lk_ch_state(int id) { return lk_fs_genp ? 2 : lk_ch_arm == id ? 1 : 0; }   /* 2 = file select (no game), 1 = asks SURE? */
int lk_ch_get(int id) {   /* platform_option_get */
    int i;
    if (lk_fs_genp) return -1;
    if (id == 75) return LK_CHB() >> 4 & 1;
    if (id == 76) return LK_CHB() >> 5 & 1;
    if (id == 77) return LK_CHB() >> 6 & 3;
    if (id == 78) return bus_read16(0xFF120Eu);
    if (id == 79) { for (i = 0; i < 8; i++) if (lk_ch_nib(lk_ch_sup[i]) < 10) return 0; return 1; }
    return lk_ch_nib(id - 79) >= 2; }
static void lk_ch_rehelp(int id) {   /* the help line of this row changes: its cached picture goes */
    const int k = lk_ii_slot(0x100 + id);
    free(lk_ii_cache[k]); lk_ii_cache[k] = NULL; lk_ii_job.on = 0; lk_ii_cur = -2; }
static void lk_ch_page(int id) { if (lk_ch_arm >= 0 && lk_ch_arm != id) { const int o = lk_ch_arm; lk_ch_arm = -1; lk_ch_rehelp(o); } }
void lk_ch_change(int id, int dir) {
    int b, i;
    if (lk_fs_genp) return;
    b = LK_CHB();
    if (id >= 78 && (dir < 0 || (id == 78 ? bus_read16(0xFF120Eu) >= 9999 : lk_ch_get(id)))) return;   /* actions: A / RIGHT only, nothing left to do */
    if (!(b & 8) && lk_ch_arm != id) { lk_ch_arm = id; lk_ch_rehelp(id); return; }   /* first cheat of this run: SURE? */
    if (lk_ch_arm >= 0) { lk_ch_arm = -1; lk_ch_rehelp(id); }
    if (!(b & 8)) { extern void lk_ach_cheated(void); lk_ach_cheated(); }
    b |= 8;
    if (id == 75) { b ^= 0x10; if (b & 0x10) bus_write16(0xFF543Eu, bus_read16(0xFF547Eu)); }
    else if (id == 76) b ^= 0x20;
    else if (id == 77) b = (b & 0x3F) | (((b >> 6) + (dir > 0 ? 1 : 3)) & 3) << 6;
    else if (id == 78) bus_write16(0xFF120Eu, 9999);
    else if (id == 79) { for (i = 0; i < 8; i++) lk_ch_setnib(lk_ch_sup[i], 10); }
    else lk_ch_setnib(id - 79, 2);
    bus_write8(0xFF10A1u, (uint8_t)b); lk_ch_hud = 1;
    printf("cheats: frame %ld row %d (%s), marks $%02X, gold %u\n", platform_frame_number(), id, lk_id_name[id], b, (unsigned)bus_read16(0xFF120Eu)); fflush(stdout); }
void lk_ch_tick(void) {   /* start of a game loop step */
    static int env = -1; static int eh, es, eg;   /* test aid LANDSTALKER_CHEATS=health,sword,gold: the switches of the running game (0/1, 0/1, 0..3) */
    if (env < 0) { const char *e = getenv("LANDSTALKER_CHEATS"); env = e && sscanf(e, "%d,%d,%d", &eh, &es, &eg) == 3; }
    if (env) bus_write8(0xFF10A1u, (uint8_t)((LK_CHB() & 7) | 8 | (eh ? 0x10 : 0) | (es ? 0x20 : 0) | (eg & 3) << 6));
    if (lk_ch_hud) { M68kContext sv = g_m68k; lk_ch_hud = 0; lk_call(0x016928u); lk_call(0x016C6Eu); lk_call(0x029072u); g_m68k = sv; } }   /* RefreshCurrentHealthHUD, RefreshGoldHUD, UpdateEkeEke */
static gen_func_t lk_ch_o_rem, lk_ch_o_inc, lk_ch_o_add;
static void lk_ch_h_rem(void) {   /* RemoveHealth $017830: d0 = amount, a5 = who */
    if ((LK_CHB() & 0x10) && (g_m68k.a[5] & 0xFFFFFFu) == 0xFF5400u) { const uint32_t ret = bus_read32(g_m68k.a[7]) & 0xFFFFFFu;
        if (ret < 0x012000u || ret >= 0x015000u) { const uint32_t d0 = g_m68k.d[0]; g_m68k.d[0] = d0 & 0xFFFF0000u; lk_ch_o_rem(); g_m68k.d[0] = d0; return; } }
    lk_ch_o_rem(); }
static void lk_ch_h_inc(void) {   /* IncrementSwordCharge $017858 */
    if ((LK_CHB() & 0x20) && bus_read16(0xFF120Au) < 0x3200u) { M68kContext sv = g_m68k; bus_write16(0xFF120Au, 0x3200u); lk_call(0x016CC6u); g_m68k = sv; }   /* + RefreshSwordChargeHUD */
    lk_ch_o_inc(); }
static void lk_ch_h_add(void) {   /* AddGold $0177DC: coins on the ground = the call at $01886A */
    const int k = LK_CHB() >> 6 & 3;
    if (k && (bus_read32(g_m68k.a[7]) & 0xFFFFFFu) == 0x018870u) { static const int f[4] = { 1, 2, 5, 10 }; const uint32_t d0 = g_m68k.d[0]; uint32_t n = (d0 & 0xFFFFu) * (uint32_t)f[k]; if (n > 0xFFFFu) n = 0xFFFFu;
        g_m68k.d[0] = (d0 & 0xFFFF0000u) | n; lk_ch_o_add(); g_m68k.d[0] = d0; return; }
    lk_ch_o_add(); }
void lk_ch_install(void) {
    static int done; if (done) return; done = 1;
    lk_ch_o_rem = func_table_lookup(0x017830u); lk_ch_o_inc = func_table_lookup(0x017858u); lk_ch_o_add = func_table_lookup(0x0177DCu);
    if (lk_ch_o_rem && lk_ch_o_inc && lk_ch_o_add) { func_table_register(0x017830u, lk_ch_h_rem); func_table_register(0x017858u, lk_ch_h_inc); func_table_register(0x0177DCu, lk_ch_h_add); }
    else fprintf(stderr, "cheats: game routines not found\n"); }
'''
    s = rep(s, "void func_table_init(void) {", "void lk_ch_install(void);   /* " + VER + " */\nvoid func_table_init(void) {", "func_table.c init")
    s = s.rstrip("\n") + "\n" + module   # at the end: it uses the menu and the item info code
    h = "        lk_end_install();   /* LK_ENDING v1 */\n"
    s = rep(s, h, h + "        lk_ch_install();   /* " + VER + ": after the ending's AddGold hook */\n", "install hook")
    open(p, "w").write(s)
    print("func_table.c patched: " + VER)

p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
if VER in s:
    print("platform_sdl.c already patched: " + VER)
else:
    s = rep(s, "case 74: { extern int lk_end_get(void); return lk_end_get(); }",
            "case 74: { extern int lk_end_get(void); return lk_end_get(); } "
            + " ".join("case %d:" % i for i in IDS) + " { extern int lk_ch_get(int id); return lk_ch_get(id); }   /* " + VER + " */\n                  ", "get")
    open(p, "w").write(s)
    print("platform_sdl.c patched: " + VER)

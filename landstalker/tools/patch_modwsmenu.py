#!/usr/bin/env python3
"""Options > Mods: a root row of the options menu that opens the Mod Workshop (tools/patch_modws.py; user 2026-12-02 'ja mach das').
In both option menus (Start menu tab lk_opt_* and the file select window lk_win_* / lk_fs_modal): the row 'Mods' sits above 'Quit Game'
(root rows: 0..7 the pages, 8 Mods, 9 Quit Game); A / C / Right asks the platform layer to open the workshop (platform_request_workshop ->
lk_ws_req, served in platform_poll_events like the map).  Nothing changes in the game while the workshop is open (it runs in the VBlank callback).
Runs after the other menu patches (patch_langpage / kbdir / altpad / jumpsnd / centre / autokey, which change the same lines).  Idempotent.
usage: patch_modwsmenu.py path/to/genrecomp"""
import os, re, sys
root = sys.argv[1]
VER = "LK_MODWSMENU v1"

def rep(s, a, b, what):
    assert s.count(a) == 1, ("anchor not found once: " + what, a[:90])
    return s.replace(a, b)

p = os.path.join(root, "src/func_table.c"); s = open(p).read()
if VER in s: print("func_table.c already patched:", VER)
else:
    assert "LK_LGPAGE v1" in s and "LK_AUTOKEY" in s, "func_table.c: run patch_langpage.py ... patch_autokey.py first"
    s = rep(s, "#define LK_RQUIT 8\n", "#define LK_RMODS 8   /* " + VER + ": Mods = the Mod Workshop (tools/patch_modwsmenu.py) */\n#define LK_RQUIT 9\n", "LK_RQUIT")
    s, n = re.subn(r"(static const int lk_pg_cnt\[LK_NPG \+ 1\] = \{ )9,", r"\g<1>10,", s); assert n == 1, "lk_pg_cnt root 9"
    s = s.replace("static const int lk_pg_cnt[LK_NPG + 1] = { 10,", "static const int lk_pg_cnt[LK_NPG + 1] = { 10,", 1)
    s = rep(s, "r == LK_RITEMS ? 62 : -1 - LK_RQUIT); }", "r == LK_RITEMS ? 62 : r == LK_RMODS ? -1 - LK_RMODS : -1 - LK_RQUIT); }   /* " + VER + ": -9 Mods, -10 Quit Game */", "rowid")
    s = rep(s, 'id >= -LK_NPG ? lk_pg_name[-id] : "Quit Game"; }', 'id >= -LK_NPG ? lk_pg_name[-id] : id == -1 - LK_RMODS ? "Mods" : "Quit Game"; }', "rowname")
    a = "    if (lk_opt_row == LK_RQUIT) { if (lk_opt_quitarm) platform_request_quit(); else lk_opt_quitarm = 1; lk_opt_page(); return; }\n"
    s = rep(s, a, "    if (lk_opt_row == LK_RMODS) { extern void platform_request_workshop(void); platform_request_workshop(); return; }   /* " + VER + " */\n" + a, "opt_enter")
    s = rep(s, 'lk_win_text(r, ar < LK_NPG ? lk_pg_name[1 + ar] : "Quit Game",', 'lk_win_text(r, ar < LK_NPG ? lk_pg_name[1 + ar] : ar == LK_RMODS ? "Mods" : "Quit Game",', "win rowtext")
    a = "            else if (pg == 0 && LK_ROWVID(row) >= 0) {"
    s = rep(s, a, "            else if (pg == 0 && row == LK_RMODS) { extern void platform_request_workshop(void); platform_request_workshop(); blink = 0; lk_snd(0x00FA54u); }   /* " + VER + ": the Mod Workshop */\n" + a, "fs_modal enter")
    open(p, "w").write(s); print("func_table.c patched:", VER)

# v2 (2026-12-09, user: a way out of the room editor's test room): root row 'End Test' above 'Mods' in the Start menu tab, ONLY while Nigel is in a test room
# (func_table.c lk_or_testing, patch_ownroom.py v14); id -50; the rows after it move down by one; the file select window is unchanged (no game there)
p = os.path.join(root, "src/func_table.c"); s = open(p).read()
V2 = "LK_MODWSMENU v2"
if V2 in s: print("func_table.c already patched:", V2)
else:
    s = rep(s, "static int lk_opt_nrows(void) { return lk_pg_cnt[lk_opt_pg]; }",
            "extern int lk_or_testing(void), lk_or_end_test(void);\nstatic int lk_opt_tst(void) { return lk_or_testing(); }   /* " + V2 + ": the row 'End Test' is shown */\n"
            "static int lk_opt_nrows(void) { return lk_pg_cnt[lk_opt_pg] + (!lk_opt_pg && lk_opt_tst()); }", "nrows")
    s = rep(s, "static int lk_opt_rowid(int r) { return lk_opt_pg ?", "static int lk_opt_rowid0(int r) { return lk_opt_pg ?", "rowid0")
    i = s.index("static int lk_opt_rowid0(int r) {"); j = s.index("\n", i) + 1
    s = s[:j] + "static int lk_opt_rowid(int r) { if (!lk_opt_pg && lk_opt_tst()) { if (r == LK_RMODS) return -50; if (r > LK_RMODS) r--; } return lk_opt_rowid0(r); }   /* " + V2 + ": -50 = End Test */\n" + s[j:]
    s = rep(s, ': id == -1 - LK_RMODS ? "Mods" : "Quit Game"; }', ': id == -1 - LK_RMODS ? "Mods" : id == -50 ? "End Test" : "Quit Game"; }', "rowname v2")
    s = rep(s, "    if (lk_opt_row == LK_RMODS) { extern void platform_request_workshop(void); platform_request_workshop(); return; }   /* " + VER + " */\n"
               "    if (lk_opt_row == LK_RQUIT) {",
               "    if (lk_opt_rowid(lk_opt_row) == -50) { lk_or_end_test(); return; }   /* " + V2 + ": End Test (the Start menu closes by itself: patch_ownroom.py lk_or_autoback) */\n"
               "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RMODS) { extern void platform_request_workshop(void); platform_request_workshop(); return; }   /* " + VER + " */\n"
               "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RQUIT) {", "opt_enter v2")
    open(p, "w").write(s); print("func_table.c patched:", V2)

# v3 (2026-12-12) added a root row 'Room Editor' to the Start menu; REMOVED 2026-12-18 (user: the room editor only at the file select, bar 'Editor', tools/patch_options.py)
# v4 (2026-12-18, user: 'zurueck zur Spielauswahl ueber Quit Game'): in the GAME's Start menu 'Quit Game' (second A) goes back to the file select (patch_ownroom.py v24
# lk_or_to_filesel: EndGame without logo / title); the file select's own Options window still quits the program
p = os.path.join(root, "src/func_table.c"); s = open(p).read()
V4 = "LK_MODWSMENU v4"
if V4 in s: print("func_table.c already patched:", V4)
else:
    s = rep(s, "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RQUIT) { if (lk_opt_quitarm) platform_request_quit();",
            "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RQUIT) { if (lk_opt_quitarm) { extern void lk_or_to_filesel(void); lk_or_to_filesel(); lk_opt_quitarm = 0; return; }   /* " + V4 + ": back to the file select */", "quit v4")
    open(p, "w").write(s); print("func_table.c patched:", V4)

# v5 (2026-12-20, user: 'Quit Game should quit the game again; I need a separate back to the file select row right above Quit Game'): in the GAME's Start menu
# a root row 'To File Select' (id -51, lk_or_to_filesel) directly above 'Quit Game'; Quit Game (second A) quits the program again (v4 undone); both ask 'SURE?'
# first (lk_opt_quitarm 2 = the file select row, 1 = Quit Game). The file select's own Options window is unchanged (no row there: it IS the file select).
p = os.path.join(root, "src/func_table.c"); s = open(p).read()
V5 = "LK_MODWSMENU v5"
if V5 in s: print("func_table.c already patched:", V5)
else:
    s = rep(s, "static int lk_opt_nrows(void) { return lk_pg_cnt[lk_opt_pg] + (!lk_opt_pg && lk_opt_tst()); }",
            "static int lk_opt_nrows(void) { return lk_pg_cnt[lk_opt_pg] + (!lk_opt_pg && lk_opt_tst()) + !lk_opt_pg; }   /* " + V5 + ": + 'To File Select' */", "nrows v5")
    s = rep(s, "static int lk_opt_rowid(int r) { if (!lk_opt_pg && lk_opt_tst()) {",
            "static int lk_opt_rowid(int r) { if (!lk_opt_pg) { const int nr = lk_opt_nrows(); if (r == nr - 2) return -51; if (r == nr - 1) r = nr - 2; }   /* " + V5 + ": -51 = To File Select, the row above Quit Game */\n  if (!lk_opt_pg && lk_opt_tst()) {", "rowid v5")
    s = rep(s, 'id == -50 ? "End Test" : "Quit Game"; }', 'id == -50 ? "End Test" : id == -51 ? "To File Select" : "Quit Game"; }', "rowname v5")
    s = rep(s, "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RQUIT) { if (lk_opt_quitarm) { extern void lk_or_to_filesel(void); lk_or_to_filesel(); lk_opt_quitarm = 0; return; }   /* " + V4 + ": back to the file select */ else lk_opt_quitarm = 1;",
            "    if (lk_opt_rowid(lk_opt_row) == -51) { if (lk_opt_quitarm == 2) { extern void lk_or_to_filesel(void); lk_or_to_filesel(); lk_opt_quitarm = 0; return; } lk_opt_quitarm = 2; lk_opt_page(); return; }   /* " + V5 + ": back to the file select (second A) */\n"
            "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RQUIT) { if (lk_opt_quitarm == 1) platform_request_quit();   /* " + V5 + ": Quit Game quits again */ else lk_opt_quitarm = 1;", "enter v5")
    s = rep(s, 'else if (id == -1 - LK_RQUIT) lk_opt_put(22, lk_opt_rowy(r), lk_opt_quitarm ? "SURE?" : "");',
            'else if (id == -1 - LK_RQUIT) lk_opt_put(22, lk_opt_rowy(r), lk_opt_quitarm == 1 ? "SURE?" : ""); else if (id == -51) lk_opt_put(22, lk_opt_rowy(r), lk_opt_quitarm == 2 ? "SURE?" : "");   /* ' + V5 + ' */', "page v5")
    open(p, "w").write(s); print("func_table.c patched:", V5)

p = os.path.join(root, "src/platform_sdl.c"); s = open(p).read()
if VER in s: print("platform_sdl.c already patched:", VER)
else:
    assert "LK_MODWS v" in s, "platform_sdl.c: run patch_modws.py first"
    a = "static volatile int lk_ws_req; static int lk_ws_test(void); static int lk_ws_modal(void);"
    s = rep(s, a, a + "\nvoid platform_request_workshop(void) { lk_ws_req = 1; printf(\"modws: requested by Options > Mods\\n\"); }   /* " + VER + ": Options > Mods */", "ws_req decl")
    open(p, "w").write(s); print("platform_sdl.c patched:", VER)

#!/usr/bin/env python3
"""LK_UITALK v1 (2026-11-30, found while fixing GitHub #28): our own menu texts never start the speech blips.

ProcessChar ($0230CA) switches the blips on at every ':' (glyph $47, CHR_BEGIN_TALK; g_TalkSfxCounter $FF1155) and plays the LAST speaker's blip (g_TalkSoundEffect $FF1154).
Our help lines and item descriptions print through ProcessChar, so every text with a colon beeped in every language, English too ('Select: Friday says where to go').
All three print loops in func_table.c (lk_menu_print, its variant without DMA, lk_ii_putchars) now call lk_ui_char(): while it runs lk_talk_enabled() says no
(the trap at $023132 is skipped, tools/patch_talk.py), and a counter left on by a colon is cleared again, so nothing carries over.
The game's own texts are handled in tools/langbuild.py (LK_LGQCOLON v1).  New code that prints through ProcessChar must use lk_ui_char(); this patch stops the build
when it finds another direct call.
Run after patch_options / patch_iteminfo / patch_uiwide / patch_iicenter and patch_sndsep.  Idempotent.  usage: patch_uitalk.py path/to/genrecomp"""
import os, re, sys

VER = "LK_UITALK v1"
root = sys.argv[1] if len(sys.argv) > 1 else ".deps/genrecomp"

p = os.path.join(root, "src/func_table.c"); s = open(p).read()
if VER in s: print("func_table.c already patched:", VER)
else:
    n = s.count("lk_call(0x0230CAu);")
    assert n == 3, "func_table.c: %d direct ProcessChar calls (3 expected): use lk_ui_char() for a new one and update this patch" % n
    s = s.replace("lk_call(0x0230CAu);", "lk_ui_char();")
    a = "static void lk_call(uint32_t a) { func_table_jsr(a, 0x0248B2u); }\n"
    assert s.count(a) == 1, "func_table.c: lk_call layout changed"
    s = s.replace(a, a + "int lk_ui_quiet;   /* " + VER + " (tools/patch_uitalk.py): > 0 while one of our own menu texts prints = no speech blips */\n"
        "static void lk_ui_char(void) { lk_ui_quiet++; lk_call(0x0230CAu); lk_ui_quiet--; if (bus_read8(0xFF1155u)) bus_write8(0xFF1155u, 0); }   /* ProcessChar for our texts; D0 = glyph */\n")
    open(p, "w").write(s); print("patched func_table.c:", VER)

p = os.path.join(root, "ext/Genesis-Plus-GX/core/sound/sound.c"); s = open(p).read()
if VER in s: print("sound.c already patched:", VER)
else:
    a = "int lk_talk_enabled(void) { lk_vol_load(); return lk_talk_on; }"
    assert s.count(a) == 1, "sound.c: lk_talk_enabled layout changed (run patch_sndsep.py first)"
    s = s.replace(a, "extern int lk_ui_quiet;   /* " + VER + " */\nint lk_talk_enabled(void) { lk_vol_load(); return lk_talk_on && !lk_ui_quiet; }")
    open(p, "w").write(s); print("patched sound.c:", VER)

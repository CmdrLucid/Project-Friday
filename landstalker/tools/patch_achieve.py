#!/usr/bin/env python3
"""OWN ACHIEVEMENTS (2026-12-10, docs/ACHIEVEMENTS_IDEAS.md; user: 16 achievements for the whole profile, challenges locked by easier difficulty,
retroactive, look B, sound D, on by default and switchable).  The C code is tools/achieve/achieve.c (included into platform_sdl.c after the Mod Workshop
and the shader bar).  Here: the hooks (every frame, the message in every presentation path, the list over the whole window, the sound in the output,
Quick Load), Options > Comfort rows 71 Achievements, 72 Achievement Sound, 73 Achievement List (>), their help lines.
Needs patch_modws.py, patch_rashader.py (lk_shb_loopf, id 70), patch_options.py.  Idempotent.  usage: patch_achieve.py .deps/genrecomp"""
import os, sys
root = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
VER = "LK_ACH v6"   # v6 (2026-12-26): a run with cheats unlocks nothing (tools/patch_cheats.py); v2 (2026-12-10): test aid LANDSTALKER_ACHPOKE; v3: the list is a root row above Quit Game (user: under Comfort it makes no sense); v5: the ending's gold rain ($015914) does not count for Wealthy; v4: progress (have / need + bar) of Life Stocks, chests, gold, gear in the list


def rep(s, old, new, what):
    assert s.count(old) == 1, ("anchor not found once: " + what, old[:90], s.count(old))
    return s.replace(old, new)


p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
if VER in s:
    print("platform_sdl.c already patched: " + VER)
else:
    assert "LK_RASHADER v2" in s and "LK_MODWS v" in s, "platform_sdl.c: patch_modws.py / patch_rashader.py first"
    a = "void platform_present_frame(const uint8_t *framebuffer) {\n"
    s = rep(s, a, "#include <time.h>\n#include <math.h>\n#include \"genrecomp/func_table.h\"\n" + open(os.path.join(HERE, "achieve", "achieve.c"), encoding="utf-8").read() + a, "module")
    a = "static void lk_osd_draw(int ow, int oh) {\n    lk_osd_draw2(ow, oh);"
    s = rep(s, a, "static void lk_ach_draw(int ow, int oh); static void lk_ach_ldraw(int ow, int oh);   /* " + VER + " (achievements, below) */\n"
            "static void lk_osd_draw(int ow, int oh) {\n    lk_ach_draw(ow, oh); lk_osd_draw2(ow, oh); lk_ach_ldraw(ow, oh);   /* " + VER + ": the message, the list over everything */", "osd draw")
    a = "    lk_shb_snap(framebuffer);"
    s = rep(s, a, "    lk_ach_frame();   /* " + VER + " */\n" + a, "frame")
    a = "    if (lk_shb_req) { lk_shb_req = 0; if (!lk_shb_modal()) return false; }"
    s = rep(s, a, "    { static long ao = -2; if (ao == -2) { const char *e = getenv(\"LANDSTALKER_ACHLIST\"); ao = e && *e ? atol(e) : -1; } if (ao >= 0 && s_frame_no >= ao) { ao = -1; lk_ach_req = 1; } }   /* test aid: opens the achievement list at frame N */\n"
            "    if (lk_ach_req) { lk_ach_req = 0; if (!lk_ach_lmodal()) return false; }   /* " + VER + ": Options > Achievement List */\n" + a, "req")
    a = "    platform_wav_write(samples, sample_count);   /* LANDSTALKER_WAV */"
    s = rep(s, a, "    { static int16_t lk_ach_out[4096 * 2]; if (samples && sample_count > 0 && sample_count <= 4096 && lk_ach_wpos >= 0) { memcpy(lk_ach_out, samples, (size_t)sample_count * 4); if (lk_ach_mix(lk_ach_out, sample_count)) samples = lk_ach_out; } }   /* " + VER + ": the sound */\n" + a, "audio")
    a = "extern int lk_rs_get(void); extern void lk_rs_step(void);"
    s = rep(s, a, a + " extern int lk_ach_get(int w); extern void lk_ach_step(int w); extern void platform_request_achlist(void);   /* " + VER + " */", "extern")
    s = rep(s, "case 70: return lk_rs_get();", "case 70: return lk_rs_get(); case 71: return lk_ach_get(0); case 72: return lk_ach_get(1); case 73: return 0;", "get")
    s = rep(s, "case 70: lk_rs_step(); break;", "case 70: lk_rs_step(); break; case 71: lk_ach_step(0); break; case 72: lk_ach_step(1); break; case 73: platform_request_achlist(); break;", "step")
    open(p, "w").write(s)
    print("platform_sdl.c patched: " + VER)

p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER in s:
    print("func_table.c already patched: " + VER)
else:
    assert "LK_RASHADER v2" in s, "func_table.c: run patch_rashader.py first"
    s = rep(s, "static const char *lk_id_name[71] = {", "static const char *lk_id_name[74] = {", "lk_id_name size")
    s = rep(s, '"xBR", "RetroArch Shader" };', '"xBR", "RetroArch Shader", "Achievements", "Achievement Sound", "Achievement List" };   /* 71..73: ' + VER + ' */', "lk_id_name")
    s = rep(s, 'case 70: return "Slang shader from Mods/shaders";', 'case 70: return "Slang shader from Mods/shaders"; case 71: return "Unlock and show achievements"; case 72: return "A sound with the message"; case 73: return "All achievements and your progress";', "help")
    s = rep(s, "static const int lk_ids_comf[9] = { 14, 10, 68, 35, 16, 17, 36, 15, 20 };", "static const int lk_ids_comf[11] = { 14, 10, 68, 35, 16, 17, 36, 15, 20, 71, 72 };   /* " + VER + ": + Achievements, Achievement Sound */", "comfort ids")
    s = rep(s, "= { 11, 6, 12, 5, 6, 9, 3, 20, 4 };", "= { 12, 6, 12, 5, 6, 11, 3, 20, 4 };   /* " + VER + ": root + Achievements (the list), Comfort + 2 achievement rows */", "pg_cnt")
    # the list = a root row 'Achievements' between 'Mods' and 'Quit Game' (user 2026-12-10), in the Start menu tab and the file select window
    s = rep(s, "#define LK_RQUIT 10\n", "#define LK_RACH 10   /* " + VER + ": Achievements = the achievement list */\n#define LK_RQUIT 11\n", "LK_RQUIT")
    s = rep(s, "r == LK_RMODS ? -1 - LK_RMODS :", "r == LK_RMODS ? -1 - LK_RMODS : r == LK_RACH ? -1 - LK_RACH :", "rowid")
    s = rep(s, 'id == -1 - LK_RMODS ? "Mods" :', 'id == -1 - LK_RMODS ? "Mods" : id == -1 - LK_RACH ? "Achievements" :', "rowname")
    a = "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RMODS) {"
    s = rep(s, a, "    if (lk_opt_rowid(lk_opt_row) == -1 - LK_RACH) { extern void platform_request_achlist(void); platform_request_achlist(); return; }   /* " + VER + " */\n" + a, "opt_enter")
    s = rep(s, 'ar == LK_RMODS ? "Mods" : "Quit Game"', 'ar == LK_RMODS ? "Mods" : ar == LK_RACH ? "Achievements" : "Quit Game"', "win rowtext")
    a = "            else if (pg == 0 && row == LK_RMODS) {"
    s = rep(s, a, "            else if (pg == 0 && row == LK_RACH) { extern void platform_request_achlist(void); platform_request_achlist(); blink = 0; lk_snd(0x00FA54u); }   /* " + VER + ": the achievement list */\n" + a, "fs_modal enter")
    a = "    if (id == 70) { extern const char *lk_rs_name(int); return lk_rs_name(v); }"
    s = rep(s, a, "    if (id == 73) return \">\";   /* " + VER + ": opens the list */\n" + a, "value")
    s = rep(s, 'case 12: return "How much enemies hurt Nigel"; case 13: return "How much health enemies have";',
            'case 12: { extern int lk_ach_warn(int id); return lk_ach_warn(12) ? "Below 100 %: no more challenges" : "How much enemies hurt Nigel"; } case 13: { extern int lk_ach_warn(int id); return lk_ach_warn(13) ? "Below 100 %: no more challenges" : "How much health enemies have"; }   /* ' + VER + ' */', "difficulty help")
    a = "    } else if (req == 2) {\n"
    s = rep(s, a, a + "        { extern void lk_ach_quickload(void); lk_ach_quickload(); }   /* " + VER + ": 'No Safety Net' needs a run without Quick Load */\n", "quick load")
    open(p, "w").write(s)
    print("func_table.c patched: " + VER)

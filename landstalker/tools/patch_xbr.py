#!/usr/bin/env python3
"""Options > Display > xBR (2026-12-02, GitHub #31 'Please add the Xbrz filter ... Sharp textures hurt my eyes'; user: an own row, separate from the
Filter row, so it can be mixed with Scanlines / CRT; name 'xBR' = the published algorithm, our own shader code (xBRZ is a GPL library, not used)).
The smoothing itself is in tools/patch_gpu.py (LK_GPU v3: uniform uXbr, lk_xbr_get / lk_xbr_step, ~/.landstalker_xbr 0|1, env LANDSTALKER_XBR wins).
Here: option id 69 'xBR' on the Display page right after Filter, its help line, get / step.  GPU only: with GPU Filters off the row has no effect
(the help line says so).  Off = the picture as before (the shader takes the old path).
Needs patch_gpu.py (LK_GPU v3) and patch_autokey.py (ids / anchors).  Idempotent.  usage: patch_xbr.py .deps/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_XBR v1"


def rep(s, old, new, what):
    assert s.count(old) == 1, ("anchor not found once: " + what, old[:90], s.count(old))
    return s.replace(old, new)


p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER in s:
    print("func_table.c already patched: " + VER)
else:
    assert "LK_AUTOKEY v" in s, "func_table.c: run patch_autokey.py first"
    s = rep(s, "static const char *lk_id_name[69] = {", "static const char *lk_id_name[70] = {", "func_table.c lk_id_name size")
    s = rep(s, '"Centered View", "Auto Key Doors" };', '"Centered View", "Auto Key Doors", "xBR" };   /* 69: ' + VER + ' */', "func_table.c lk_id_name")
    s = rep(s, 'case 68: return "Push a key door to open it";', 'case 68: return "Push a key door to open it"; case 69: return "Smooth pixel edges (GPU Filters)";', "func_table.c help")
    s = rep(s, "static const int lk_ids_video[8] = { 0, 1, 67, 4, 2, 5, 55, 3 };", "static const int lk_ids_video[9] = { 0, 1, 67, 4, 2, 69, 5, 55, 3 };   /* " + VER + ": + xBR after Filter */", "func_table.c lk_ids_video")
    s = rep(s, "= { 10, 8, 12, 5, 6, 9, 3, 20, 4 };", "= { 10, 9, 12, 5, 6, 9, 3, 20, 4 };   /* " + VER + ": Display + xBR */", "func_table.c lk_pg_cnt")
    open(p, "w").write(s)
    print("func_table.c patched: " + VER)

p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
if VER in s:
    print("platform_sdl.c already patched: " + VER)
else:
    assert "LK_GPU v3" in s, "platform_sdl.c: patch_gpu.py LK_GPU v3 first"
    a = "extern int lk_ak_get(void); extern void lk_ak_step(void);"
    s = rep(s, a, a + " extern int lk_xbr_get(void); extern void lk_xbr_step(void);   /* " + VER + " */", "platform_sdl.c extern")
    s = rep(s, "case 68: return lk_ak_get();", "case 68: return lk_ak_get(); case 69: return lk_xbr_get();", "platform_sdl.c get")
    s = rep(s, "case 68: lk_ak_step(); break;", "case 68: lk_ak_step(); break; case 69: lk_xbr_step(); break;", "platform_sdl.c step")
    open(p, "w").write(s)
    print("platform_sdl.c patched: " + VER)

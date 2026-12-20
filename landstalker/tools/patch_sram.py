#!/usr/bin/env python3
"""genrecomp: persist the cartridge's battery RAM (SRAM) to a file (idempotent).

Landstalker saves via the church book into SRAM ($200001..). genrecomp keeps it only in memory (GPGX sram.sram), so saves vanished when the
program quit. This patch loads `<rom path without extension>.srm` (or $LANDSTALKER_SAVE) after the hard reset, writes it back whenever it
changed (checked every 120 frames) and at shutdown. Prints `genrecomp: SRAM ...` lines.
usage: patch_sram.py path/to/genrecomp
"""
import sys, os
p = os.path.join(sys.argv[1], "src/genrecomp.c")
s = open(p).read()
V2 = "LK_SRAMTEST v1"   # 2026-12-18 (user: a test game from the room editor saves into its OWN test save, never into the real slots)
V2_CODE = r'''/* LK_SRAMTEST v1 (tools/patch_sram.py): the room editor's test game (patch_ownroom.py v24) swaps the battery RAM: the real one is kept aside (its file
   is written first), the test game reads / writes <save file without .srm>_test.srm; back at the file select the real one returns.  The church book in a test
   game therefore saves into the test file only. */
static uint8_t s_srm_real[0x10000]; static char s_srm_realpath[MAXPATHLEN + 8]; static int s_srm_test;
void lk_sram_test(int on) {
    if (on == s_srm_test || !sram.on || !s_srm_path[0]) return;
    lk_sram_flush();
    if (on) {
        char *dot; FILE *f;
        memcpy(s_srm_real, sram.sram, sizeof(s_srm_real)); snprintf(s_srm_realpath, sizeof(s_srm_realpath), "%s", s_srm_path);
        dot = strrchr(s_srm_path, '.'); if (dot && !strcmp(dot, ".srm")) *dot = 0;
        strncat(s_srm_path, "_test.srm", sizeof(s_srm_path) - strlen(s_srm_path) - 1);
        memset(sram.sram, 0, sizeof(s_srm_real));
        if ((f = fopen(s_srm_path, "rb"))) { size_t n = fread(sram.sram, 1, sizeof(s_srm_real), f); fclose(f); fprintf(stderr, "genrecomp: SRAM test save %s (%zu bytes)\n", s_srm_path, n); }
        else fprintf(stderr, "genrecomp: SRAM test save will be %s\n", s_srm_path);
    } else {
        memcpy(sram.sram, s_srm_real, sizeof(s_srm_real)); snprintf(s_srm_path, sizeof(s_srm_path), "%s", s_srm_realpath);
        fprintf(stderr, "genrecomp: SRAM back to %s\n", s_srm_path);
    }
    memcpy(s_srm_saved, sram.sram, sizeof(s_srm_saved)); s_srm_test = on;
}
'''
if "LANDSTALKER_SRAM" in s:
    if V2 in s: print("genrecomp.c already patched:", V2); sys.exit(0)
    i = s.index("bool genrecomp_load_rom(const char *path) {\n"); s = s[:i] + V2_CODE + s[i:]
    open(p, "w").write(s); print("genrecomp.c patched:", V2); sys.exit(0)

def rep(old, new):
    global s
    assert old in s, f"genrecomp.c: layout changed ({old[:50]!r})"
    s = s.replace(old, new, 1)

HELPERS = r'''/* LANDSTALKER_SRAM: battery RAM persistence */
static char s_srm_path[MAXPATHLEN + 8];
static uint8_t s_srm_saved[0x10000];
static int s_srm_frames;

static void lk_sram_flush(void) {
    if (!sram.on || !s_srm_path[0]) return;
    if (memcmp(sram.sram, s_srm_saved, sizeof(s_srm_saved)) == 0) return;
    FILE *f = fopen(s_srm_path, "wb");
    if (!f) { fprintf(stderr, "genrecomp: SRAM: cannot write %s\n", s_srm_path); return; }
    fwrite(sram.sram, 1, sizeof(s_srm_saved), f);
    fclose(f);
    memcpy(s_srm_saved, sram.sram, sizeof(s_srm_saved));
    fprintf(stderr, "genrecomp: SRAM saved to %s\n", s_srm_path);
}

/* the save file name is worked out BEFORE the Genesis Plus GX init calls and kept in a static buffer: on Windows (CI, issue #5) the `path` argument of
   genrecomp_load_rom was no longer valid after system_reset() and the snprintf below crashed (0xC0000005 inside the C runtime) */
static void lk_sram_path(const char *rom_path) {
    const char *env = getenv("LANDSTALKER_SAVE");
    if (env && *env) {
        snprintf(s_srm_path, sizeof(s_srm_path), "%s", env);
    } else {
        snprintf(s_srm_path, sizeof(s_srm_path), "%s", rom_path);
        char *dot = strrchr(s_srm_path, '.'), *slash = strrchr(s_srm_path, '/'), *bslash = strrchr(s_srm_path, '\\');
        if (bslash && (!slash || bslash > slash)) slash = bslash;
        if (dot && (!slash || dot > slash)) *dot = 0;
        strncat(s_srm_path, ".srm", 5);
    }
}

static void lk_sram_load(void) {
    if (!sram.on) { fprintf(stderr, "genrecomp: SRAM: cartridge reports no battery RAM (saving disabled)\n"); s_srm_path[0] = 0; return; }
    FILE *f = fopen(s_srm_path, "rb");
    if (f) {
        size_t n = fread(sram.sram, 1, sizeof(s_srm_saved), f);
        fclose(f);
        fprintf(stderr, "genrecomp: SRAM loaded from %s (%zu bytes)\n", s_srm_path, n);
    } else {
        fprintf(stderr, "genrecomp: SRAM: new save file will be %s\n", s_srm_path);
    }
    memcpy(s_srm_saved, sram.sram, sizeof(s_srm_saved));
}

'''
rep("bool genrecomp_load_rom(const char *path) {\n", HELPERS + "bool genrecomp_load_rom(const char *path) {\n")
rep("    /* GenPlusGX's load_rom expects a mutable char* */\n", "    lk_sram_path(path);\n    /* GenPlusGX's load_rom expects a mutable char* */\n")
rep("    /* Hard reset everything */\n    system_reset();\n", "    /* Hard reset everything */\n    system_reset();\n    lk_sram_load();\n")
rep("void genrecomp_end_frame(void) {\n", "void genrecomp_end_frame(void) {\n    if (++s_srm_frames >= 120) { s_srm_frames = 0; lk_sram_flush(); }\n")
rep("void genrecomp_shutdown(void) {\n    if (!s_initialized) return;\n", "void genrecomp_shutdown(void) {\n    if (!s_initialized) return;\n    lk_sram_flush();\n")
i = s.index("bool genrecomp_load_rom(const char *path) {\n"); s = s[:i] + V2_CODE + s[i:]
open(p, "w").write(s); print("genrecomp.c patched: LANDSTALKER_SRAM + " + V2)

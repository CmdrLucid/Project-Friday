#!/usr/bin/env python3
"""The two endings of Landstalker (2026-12-10, user: 'die vom englischen Release und die vom urspruenglichen japanischen, wo der Schatz eigentlich verloren geht').
Facts (docs/DEBUGGING.md 'Ending: Original / Alternate'): every version runs the SAME ending cutscene (script ids $144..$14D, the same speakers, the gold rain
GoldRain $015914 falls everywhere); only two things differ:
 * the text: Japan (and the German ROM) say the treasure sank into the depths ('not a single coin left', Nigel: 'that happens to treasure hunters'),
   the English releases (US / Europe, the French text too) made it 'We're rich!';
 * the gold: in the US / Europe code every gold rain step calls AddGold $0177DC with 13 (disassembly ENABLE_GOLD_COUNT / REFRESH_GOLD_CTR), Japan, Germany and
   France do not.
Option: Options > Language / Region > Ending  Original / Alternate (id 74; ~/.landstalker_ending, env LANDSTALKER_ENDING=0|1 wins; default 0 = Original, user 2026-12-10).
 * Original: the language file's block 'ending_jp' (tools/langbuild.py: string id | $4000, strings $086B..$0875) wins over the normal line; English loads
   lang/en.ending.bin (or en.items.bin / en.jpn.bin, which carry the block too); AddGold does nothing when the gold rain loop calls it (return address $015948; the coins still fall).
 * Alternate = the game as the US release = bit exact (no block, AddGold untouched).
Needs patch_lang.py, patch_langpage.py, patch_bath.py and patch_achieve.py (id 74 after 71..73).  Idempotent.  usage: patch_ending.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_ENDING v1"

def rep(s, old, new, what):
    assert s.count(old) == 1, what + " layout changed: " + old[:90]
    return s.replace(old, new, 1)

p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER in s:
    print("func_table.c already patched: " + VER)
else:
    assert "LK_ACH v" in s and "LK_LGPAGE v1" in s and "LK_BATH v1" in s, "func_table.c: run patch_achieve.py / patch_langpage.py / patch_bath.py first"
    module = r'''/* ---- ''' + VER + r''': the two endings, Original (treasure lost, Japan / Germany) and Alternate (US / Europe: 'We're rich', gold counted) (tools/patch_ending.py) ---- */
static int lk_end_o = -1;
int lk_end_get(void) {   /* Options > Language / Region > Ending (id 74): 0 = Original, 1 = Alternate; ~/.landstalker_ending, env LANDSTALKER_ENDING=0|1 wins; default Original (user 2026-12-10) */
    if (lk_end_o < 0) { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_ENDING"); char pth[512]; FILE *f; int v = 0;
        snprintf(pth, sizeof pth, "%s/.landstalker_ending", h ? h : "."); f = fopen(pth, "r"); if (f) { if (fscanf(f, "%d", &v) != 1) v = 0; fclose(f); }
        if (e && *e) v = atoi(e); lk_end_o = v ? 1 : 0; }
    return lk_end_o; }
void lk_end_step(void) { const char *h = getenv("HOME"); char pth[512]; FILE *f; extern void lk_lang_reapply(void);
    lk_end_o = lk_end_get() ? 0 : 1;
    snprintf(pth, sizeof pth, "%s/.landstalker_ending", h ? h : "."); f = fopen(pth, "w"); if (f) { fprintf(f, "%d\n", lk_end_o); fclose(f); }
    lk_lang_reapply(); }   /* English: en.ending.bin in / out */
static gen_func_t lk_end_o_add;
static void lk_end_h_add(void) {   /* AddGold $0177DC: in the Original ending the gold rain adds nothing (Japan / Germany / France have no AddGold in the rain loop).
       The rain loop of GoldRain $015914 calls it with return address $015948 (func_table_jsr pushed it); a flag set around GoldRain would stay set:
       GoldRain leaves by popping its own return address, so code after the call in a wrapper never runs (LK_ACH v5 note) */
    if ((bus_read32(g_m68k.a[7]) & 0xFFFFFFu) == 0x015948u && !lk_end_get()) { static int said; if (!said) { said = 1; fprintf(stderr, "ending: Original - the gold rain adds no gold\n"); } func_table_rts(); return; }   /* AddGold ends with RTS: pop the return address */
    lk_end_o_add(); }
static void lk_end_install(void) {   /* once per run (a second wrap would call itself) */
    static int done; if (done) return; done = 1;
    lk_end_o_add = func_table_lookup(0x0177DCu);
    if (lk_end_o_add) func_table_register(0x0177DCu, lk_end_h_add); else fprintf(stderr, "ending: AddGold not found\n");
}
'''
    a = "void func_table_init(void) {"
    s = rep(s, a, module + a, "func_table.c init")
    h = "        lk_bath_install();   /* LK_BATH v1 */\n"
    s = rep(s, h, h + "        lk_end_install();   /* " + VER + " */\n", "func_table.c install hook")
    # text layer (patch_lang.py module in this file): block 'ending_jp' = string id | $4000 while Original is chosen
    a = "        if (lk_items_get()) { key.id = (uint16_t)(id | 0x8000u);"
    s = rep(s, a, "        if (id >= 0x086Bu && id <= 0x0875u && !lk_end_get()) { key.id = (uint16_t)(id | 0x4000u); r = bsearch(&key, lk_lg_str, (size_t)lk_lg_nstr, sizeof *lk_lg_str, lk_lg_cmp); key.id = id; }   /* " + VER + ": the Original ending */\n"
            "        if (!r && lk_items_get()) { key.id = (uint16_t)(id | 0x8000u);", "lang ics")
    a = "        if (lk_items_get() && lk_lg_exists(path)) { lk_lg_load(path); lk_lg_sel = 0; return; }\n        lk_lg_unload(); return; }"
    s = rep(s, a, "        if (lk_items_get() && lk_lg_exists(path)) { lk_lg_load(path); lk_lg_sel = 0; return; }\n"
            "        snprintf(path, sizeof path, \"%s/en.ending.bin\", lk_lg_dir);   /* " + VER + ": the original English + the Original ending (block ending_jp) */\n"
            "        if (!lk_end_get() && lk_lg_exists(path)) { lk_lg_load(path); lk_lg_sel = 0; return; }\n"
            "        lk_lg_unload(); return; }", "lang apply en")
    s = rep(s, "    if (want || lk_names_get() || lk_items_get()) lk_lg_apply(want);",
            "    if (want || lk_names_get() || lk_items_get() || !lk_end_get()) lk_lg_apply(want);   /* " + VER + ": English + Original ending = en.ending.bin */", "lang install")
    a = "void lk_lang_step(void) {"
    s = rep(s, a, "void lk_lang_reapply(void) { lk_lg_apply(lk_lg_sel); }   /* " + VER + ": the Ending option changed */\n" + a, "lang reapply")
    s = rep(s, "int lk_items_get(void);\n", "int lk_items_get(void);\nint lk_end_get(void);   /* " + VER + " */\n", "proto")
    # options menu: id 74 on the Language / Region page
    s = rep(s, "static const char *lk_id_name[74] = {", "static const char *lk_id_name[75] = {", "lk_id_name size")
    s = rep(s, '"Achievements", "Achievement Sound", "Achievement List" };', '"Achievements", "Achievement Sound", "Achievement List", "Ending" };   /* 74: ' + VER + ' */', "lk_id_name")
    s = rep(s, 'case 73: return "All achievements and your progress";',
            'case 73: return "All achievements and your progress"; case 74: return lk_end_get() ? "As in US / UK: gold is counted" : "Treasure lost, as in JP / DE";', "help")
    s = rep(s, '    if (id == 64) return v ? "Alternate" : "Original";',
            '    if (id == 74) { const char *k = v ? "Alternate ending" : "Original ending", *t = lk_lang_tr(k); return t != k ? t : v ? "Alternate" : "Original"; }   /* ' + VER + ': own keys (the word Alternate of id 64 means diagonal in some languages) */\n    if (id == 64) return v ? "Alternate" : "Original";', "value words")
    s = rep(s, "static const int lk_ids_lang[4] = { 37, 61, 62, 63 };", "static const int lk_ids_lang[5] = { 37, 61, 62, 63, 74 };   /* " + VER + ": + Ending */", "lang ids")
    s = rep(s, "= { 12, 6, 12, 5, 6, 11, 3, 20, 4 };", "= { 12, 6, 12, 5, 6, 11, 3, 20, 5 };   /* " + VER + ": Language / Region + Ending */", "pg_cnt")
    open(p, "w").write(s)
    print("func_table.c patched: " + VER)

p = os.path.join(root, "src/platform_sdl.c")
s = open(p).read()
if VER in s:
    print("platform_sdl.c already patched: " + VER)
else:
    s = rep(s, "case 73: return 0;", "case 73: return 0; case 74: { extern int lk_end_get(void); return lk_end_get(); }", "get")
    s = rep(s, "case 73: platform_request_achlist(); break;", "case 73: platform_request_achlist(); break; case 74: { extern void lk_end_step(void); lk_end_step(); } break;", "step")
    open(p, "w").write(s)
    print("platform_sdl.c patched: " + VER)

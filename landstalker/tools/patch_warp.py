#!/usr/bin/env python3
"""Test aid: LANDSTALKER_WARP="610:12.08,20.04[,Z]" puts Nigel into a room at a spot, like the game's own cutscene warps do
(CSA_010D: write the room number to g_RmNum1 $FF1204 / $FF1206, the player position to $FF5400.., then WarpToRoom $00620E).
Room and X.sub,Y.sub exactly as the coordinate overlay (R4 / F5) prints them (tile . sub-tile in hex); optional third number Z as the overlay's 'Z xxxx' (hex word,
default: keep the current Z). LANDSTALKER_WARP_AT=frame (default 880, after the load replay prefix of docs/replays/massan.txt): the warp is done the first time the game
loop runs at or after that frame. Several warps: "610:12.08,20.04;603:37.02,36.02" with LANDSTALKER_WARP_AT="880,1500". At most 64 warps.
Hook: wrapper of the game loop step $001788 (plain function, called once per game loop pass); the original runs afterwards.
Console: `warp: frame F -> room R X x.xx Y y.yy Z zzzz`. No effect without the env var. Idempotent.  usage: patch_warp.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if "LANDSTALKER_WARP" in s:
    print("func_table.c already patched: LANDSTALKER_WARP"); sys.exit(0)
a = "static void lk_strip_extend(uint32_t a);\n"
assert s.count(a) == 1, "func_table.c: layout changed (lk_strip_extend forward declaration)"
module = r'''/* ---- LANDSTALKER_WARP: put Nigel into a room at a spot (tools/patch_warp.py) ---- */
extern long platform_frame_number(void);
extern int lk_wide_refill;
static gen_func_t lk_w_orig;
static int lk_w_n, lk_w_next, lk_w_room[64], lk_w_x[64], lk_w_y[64], lk_w_z[64]; static long lk_w_at[64];   /* 64 warps (2026-11-25, was 16: the lightedges sweep with 40 per run silently lost 24) */
static long lk_refill_at = -1;   /* LANDSTALKER_REFILL_AT=frame: reload the margin / full-height strips once (test: do holes at rest vanish?) */
/* LANDSTALKER_POKE="frame:addr:orbits[:andmask][,...]" (hex addr / bits): ANDs the byte with andmask (default FF), then ORs orbits, at that RAM address once when the game loop first runs at or after that frame (test aid, e.g. the lantern flag of room 389: 1000:FF103E:10) */
static void lk_poke_step(void) {
    static const char *spec; static int init; static unsigned done_mask; int ti = 0;
    if (!init) { init = 1; spec = getenv("LANDSTALKER_POKE"); }
    if (spec && *spec) {
        char buf[256], *tok, *sv; long f; unsigned a, v, am;
        snprintf(buf, sizeof buf, "%s", spec);
        for (tok = strtok_r(buf, ",", &sv); tok; tok = strtok_r(NULL, ",", &sv), ti++)
            if ((am = 0xFF, sscanf(tok, "%ld:%x:%x:%x", &f, &a, &v, &am) >= 3) && platform_frame_number() >= f && ti < 32 && !(done_mask >> ti & 1u)) {
                bus_write8(a, (uint8_t)((bus_read8(a) & am) | v)); done_mask |= 1u << ti; printf("poke: frame %ld byte %06X = (old & %02X) | %02X\n", platform_frame_number(), a, am, v);
            }
    }
}
static long lk_pad_at = -1;   /* LANDSTALKER_PAD_AT=frame: run HandleFloorWarpPad $0062C6 once (with the 'last floor type' byte cleared) = step onto the warp pad Nigel stands on; in room 170 / 173 that is the Nole warp (test aid, together with LANDSTALKER_WARP=170:11.08,11.08,10) */
static void lk_h_warp(void) {
    lk_poke_step();
    if (lk_pad_at >= 0 && platform_frame_number() >= lk_pad_at) {
        M68kContext sv = g_m68k; lk_pad_at = -1;
        printf("pad: frame %ld HandleFloorWarpPad\n", platform_frame_number());
        printf("pad: Z %04X ground height %02X type %02X last type %02X\n", bus_read16(0xFF5412u), bus_read8(0xFF5422u), bus_read8(0xFF5423u), bus_read8(0xFF1209u));
        bus_write16(0xFF5412u, (uint16_t)((bus_read8(0xFF5422u) & 15) << 4));   /* Nigel stands on the ground (HandleFloorWarpPad wants Z = ground height * 16) */
        bus_write8(0xFF1209u, 0); func_table_jsr(0x0062C6u, 0x0016ECu);
        printf("pad: frame %ld returned\n", platform_frame_number());
        g_m68k = sv;
    }   /* LANDSTALKER_POKE (before a warp of the same frame) */
    if (lk_refill_at >= 0 && platform_frame_number() >= lk_refill_at) { lk_refill_at = -1; lk_wide_refill = 1; printf("refill: frame %ld\n", platform_frame_number()); }
    if (lk_w_next < lk_w_n && platform_frame_number() >= lk_w_at[lk_w_next]) {
        int i = lk_w_next++; M68kContext sv = g_m68k;
        bus_write16(0xFF1204u, (uint16_t)lk_w_room[i]); bus_write16(0xFF1206u, (uint16_t)lk_w_room[i]);
        bus_write8(0xFF5400u, (uint8_t)(lk_w_x[i] >> 4)); bus_write8(0xFF5401u, (uint8_t)(lk_w_y[i] >> 4));
        bus_write8(0xFF5402u, (uint8_t)(lk_w_x[i] & 15)); bus_write8(0xFF5403u, (uint8_t)(lk_w_y[i] & 15));
        if (lk_w_z[i] >= 0) bus_write16(0xFF5412u, (uint16_t)lk_w_z[i]);
        printf("warp: frame %ld -> room %d X %d.%02X Y %d.%02X Z %04X\n", platform_frame_number(), lk_w_room[i], lk_w_x[i] >> 4, lk_w_x[i] & 15, lk_w_y[i] >> 4, lk_w_y[i] & 15, bus_read16(0xFF5412u));
        func_table_jsr(0x00620Eu, 0x0016ECu);   /* WarpToRoom: fade out, load, fade in */
        g_m68k = sv;
    }
    lk_w_orig();
}
/* LANDSTALKER_LITHO_AT=frame: shows the lithograph picture the way the game does after 'Found Lithograph.' (CSA_0068 $0136BE: CSA_015A, text $26, DisplayLithograph $03860C, text $27;
   the room transition at its end is left out) from INSIDE UpdateSprites ($0178C8), where cutscene actions run - to test the picture with the widescreen / full-height code without the story trigger */
static gen_func_t lk_l_orig; static long lk_l_at = -1, lk_cr_at = -1;
static long lk_rain_at = -1;   /* LANDSTALKER_GOLDRAIN_AT=frame: calls the ending's gold rain $015914 (CSA_0154 after the last boss; AddGold 13 per step) in the current room - test aid for the achievements (Wealthy ignores the rain) */
static long lk_es_at = -1;   /* LANDSTALKER_ENDSCENE_AT=frame: the whole ending cutscene CSA_0154 $01556C (gold rain, Friday's dialogue $144..$14D, credits) from any room, a0 = EntitySlot_1 (test aid for the two endings, tools/patch_ending.py) */
static long lk_go_at = -1;   /* LANDSTALKER_GAMEOVER_AT=frame: calls GameOver $0004DC the way RunGameLoop $0016CA does after a death (test aid for the achievement game over hook, LK_ACH) */
static long lk_imap_at = -1;   /* LANDSTALKER_IMAP_AT=frame: the inn's island map (HandleMap $0250B2: DisplayIslandMap mode 3 via $038610, then LoadRoom $000494 + InitVDPAndFadeIn $0003E0; it waits for a button press) = test of the place name label (GitHub #18, LK_LGWNAME v3) */
static long lk_vfx_at = -1; static int lk_vfx_n[8], lk_vfx_cnt;   /* LANDSTALKER_VFX_AT=frame LANDSTALKER_VFX="7,8": DoVisualEffect $00E110 with those numbers in a row (7 / 8 = Nole warp out / in, 9 / 10 = Kazalt cutscene warps, 4 / 5 / 6 = black / white / red flash), test aid for the own renderer */
static void lk_h_litho(void) {
    if (lk_cr_at >= 0 && platform_frame_number() >= lk_cr_at) {   /* LANDSTALKER_CREDITS_AT: the ending script from FadeToBlack on (CSA_0154 $0156F8) */
        M68kContext sv = g_m68k; lk_cr_at = -1;
        printf("credits: frame %ld starting the end credits\n", platform_frame_number());
        func_table_jsr(0x000254u, 0x0178CEu);
        g_m68k.d[0] = 0x78; func_table_jsr(0x000278u, 0x0178CEu);
        g_m68k.d[0] = 0; g_m68k.d[1] = 0xEF; func_table_jsr(0x00031Au, 0x0178CEu);
        func_table_jsr(0x09B004u, 0x0178CEu);
        printf("credits: frame %ld credits returned\n", platform_frame_number());
        g_m68k = sv;
    }
    if (lk_es_at >= 0 && platform_frame_number() >= lk_es_at) {
        M68kContext sv = g_m68k; lk_es_at = -1;
        printf("endscene: frame %ld starting the ending cutscene\n", platform_frame_number());
        g_m68k.a[0] = 0xFF5480u; func_table_jsr(0x01556Cu, 0x0178CEu);
        printf("endscene: frame %ld ending cutscene returned\n", platform_frame_number());
        g_m68k = sv;
    }
    if (lk_rain_at >= 0 && platform_frame_number() >= lk_rain_at) {
        M68kContext sv = g_m68k; lk_rain_at = -1;
        printf("goldrain: frame %ld calling the gold rain\n", platform_frame_number());
        func_table_jsr(0x015914u, 0x0178CEu);
        printf("goldrain: frame %ld gold rain returned\n", platform_frame_number());
        g_m68k = sv;
    }
    if (lk_go_at >= 0 && platform_frame_number() >= lk_go_at) {
        M68kContext sv = g_m68k; lk_go_at = -1;
        printf("gameover: frame %ld calling GameOver\n", platform_frame_number());
        func_table_jsr(0x0004DCu, 0x0178CEu);
        printf("gameover: frame %ld GameOver returned\n", platform_frame_number());
        g_m68k = sv;
    }
    if (lk_vfx_at >= 0 && platform_frame_number() >= lk_vfx_at) {
        M68kContext sv = g_m68k; int k; lk_vfx_at = -1;
        for (k = 0; k < lk_vfx_cnt; k++) {
            printf("vfx: frame %ld DoVisualEffect(%d)\n", platform_frame_number(), lk_vfx_n[k]);
            g_m68k.d[0] = (uint32_t)lk_vfx_n[k]; func_table_jsr(0x00E110u, 0x0178CEu);
        }
        printf("vfx: frame %ld done\n", platform_frame_number());
        g_m68k = sv;
    }
    if (lk_imap_at >= 0 && platform_frame_number() >= lk_imap_at) {
        M68kContext sv = g_m68k; lk_imap_at = -1;
        printf("imap: frame %ld showing the island map\n", platform_frame_number());
        g_m68k.d[0] = 3; func_table_jsr(0x038610u, 0x0178CEu);
        func_table_jsr(0x000494u, 0x0178CEu); func_table_jsr(0x0003E0u, 0x0178CEu);
        printf("imap: frame %ld island map closed\n", platform_frame_number());
        g_m68k = sv;
    }
    if (lk_l_at >= 0 && platform_frame_number() >= lk_l_at) {
        M68kContext sv = g_m68k; lk_l_at = -1;
        printf("litho: frame %ld showing the lithograph picture\n", platform_frame_number());
        func_table_jsr(0x015838u, 0x0178CEu);
        g_m68k.d[0] = 0x26; func_table_jsr(0x012674u, 0x0178CEu);
        bus_write8(0xFF114Bu, 0);
        func_table_jsr(0x03860Cu, 0x0178CEu);
        g_m68k.d[0] = 0x27; func_table_jsr(0x012674u, 0x0178CEu);
        g_m68k = sv;
    }
    lk_l_orig();
}
static void lk_warp_install(void) {
    static int done; const char *e, *at;
    if (done) return;
    done = 1;
    { const char *c = getenv("LANDSTALKER_CREDITS_AT"); if (c && *c) lk_cr_at = atol(c); }
    { const char *c = getenv("LANDSTALKER_ENDSCENE_AT"); if (c && *c) lk_es_at = atol(c); }
    { const char *g = getenv("LANDSTALKER_GAMEOVER_AT"); if (g && *g) lk_go_at = atol(g); }
    { const char *g = getenv("LANDSTALKER_GOLDRAIN_AT"); if (g && *g) lk_rain_at = atol(g); }
    { const char *pa = getenv("LANDSTALKER_PAD_AT"); if (pa && *pa) lk_pad_at = atol(pa); }
    { const char *v = getenv("LANDSTALKER_VFX"), *va = getenv("LANDSTALKER_VFX_AT");
      if (v && *v) { char vb[64], *t, *sv2; snprintf(vb, sizeof vb, "%s", v);
          for (t = strtok_r(vb, ",", &sv2); t && lk_vfx_cnt < 8; t = strtok_r(NULL, ",", &sv2)) lk_vfx_n[lk_vfx_cnt++] = atoi(t);
          lk_vfx_at = (va && *va) ? atol(va) : 880; } }
    { const char *l = getenv("LANDSTALKER_LITHO_AT"); lk_l_orig = func_table_lookup(0x0178C8);
      { const char *im = getenv("LANDSTALKER_IMAP_AT"); if (im && *im) lk_imap_at = atol(im); }
      if ((lk_cr_at >= 0 || lk_es_at >= 0 || lk_go_at >= 0 || lk_rain_at >= 0 || lk_vfx_at >= 0 || lk_imap_at >= 0) && !(l && *l)) l = "999999999";
      if (l && *l && lk_l_orig) { lk_l_at = atol(l); func_table_register(0x0178C8, lk_h_litho); printf("litho: armed at frame %ld\n", lk_l_at); } }
    { const char *r = getenv("LANDSTALKER_REFILL_AT"); if (r && *r && !getenv("LANDSTALKER_WARP")) { lk_refill_at = atol(r); lk_w_orig = func_table_lookup(0x001788); if (lk_w_orig) { func_table_register(0x001788, lk_h_warp); printf("refill: armed at frame %ld\n", lk_refill_at); } return; } else if (r && *r) lk_refill_at = atol(r); }
    e = getenv("LANDSTALKER_WARP");
    if (!e || !*e) return;
    { char buf[4096]; char *tok, *sv; long first = 880; snprintf(buf, sizeof(buf), "%s", e);
      at = getenv("LANDSTALKER_WARP_AT"); if (at && *at) first = atol(at);
      for (tok = strtok_r(buf, ";", &sv); tok && lk_w_n < 64; tok = strtok_r(NULL, ";", &sv)) {
          int rm = 0, xt = 0, xs = 0, yt = 0, ys = 0, z = -1; const char *c = strchr(tok, ':');
          if (!c) continue;
          rm = atoi(tok);
          if (sscanf(c + 1, "%d.%x,%d.%x,%x", &xt, &xs, &yt, &ys, &z) >= 4) {
              lk_w_room[lk_w_n] = rm; lk_w_x[lk_w_n] = xt * 16 + (xs & 15); lk_w_y[lk_w_n] = yt * 16 + (ys & 15); lk_w_z[lk_w_n] = z; lk_w_at[lk_w_n] = first; lk_w_n++;
          }
      }
      if (at && *at) { const char *q = at; int k; for (k = 0; k < lk_w_n; k++) { lk_w_at[k] = atol(q); q = strchr(q, ','); if (!q) break; q++; } }
    }
    lk_w_orig = func_table_lookup(0x001788);
    if (lk_w_n && lk_w_orig) { func_table_register(0x001788, lk_h_warp); printf("warp: %d warp(s) armed\n", lk_w_n); }
    else fprintf(stderr, "warp: not armed (bad LANDSTALKER_WARP or $001788 missing)\n");
}
'''
s = s.replace(a, module + a, 1)
h = "        lk_strip_extend(m68k_addr);   /* LANDSTALKER_WIDE_STRIPS */\n"
assert s.count(h) == 1, "func_table.c: strip hook layout changed"
s = s.replace(h, "        lk_warp_install();   /* LANDSTALKER_WARP test aid */\n" + h, 1)
open(p, "w").write(s)
print("func_table.c patched: LANDSTALKER_WARP")

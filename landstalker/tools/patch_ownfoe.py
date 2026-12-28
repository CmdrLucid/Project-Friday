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
   at most 15 fighting enemies per room (the game's slots, waves included).
 * WAVES (v3, user 2026-12-15): "wave": true enemies are loaded with the others (after them, record j -> slot j + 1), then each one's fresh
   128 byte slot is kept at the first game loop step in the room (the load has finished then) and the entity list END mark (X = $FF, the
   game's and the renderer's loops stop there) is written into the first waiting slot: the game does not know the waiting ones at all.
   (First try, hidden like HideSprite with Flags1 bit 0 + X / Y $7F: invisible and inert after the reveal; the brown rocks seen in those
   tests were the Gaia sword's charged attack, not this.)  The game loop step (GameLoop step $001788 wrapped like
   LK_OWNROOM / LK_OWNFIG) watches the fighting ones: one counts as defeated when its slot is hidden (Flags1 bit 0), off the map (X $7F) or holds
   another type (+3B, e.g. the money bag it dropped); for each defeated one the next waiting wave enemy gets its kept slot back = it stands at
   its own cell as freshly loaded and fights.
 * OWN COLOURS (v2, user 2026-12-15): kinds that share a palette line in the original (ninja red + lizard blue: both line 3 lo) would show each
   other's colours.  Per enemy type of the room lk_fo_mkpal builds the 16 colours the ORIGINAL shows for its first placement (that room's entity
   list through SpritePaletteLUT $1A453A lo / hi in order, as InitSpritePalettes / GetSpritePalette; line 0 = that room's palette RoomPals
   $11C926; line 3 colours 10..14 = StatusBarPal $903C); palette field 2 (Nigel's line, always the same) keeps the game's colours.  The own
   renderer (vdp_render.c) tags every sprite pixel of such an entity (lk_fo_spc, read from the entity's type +3B while lk_o_sprites draws it) and
   paints it from that table, faded with the room line's level like the own room picture.
Off = bit exact: nothing changes for original rooms or own rooms without fighting enemies.  Needs tools/patch_ownroom.py first.  Idempotent.
usage: patch_ownfoe.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
# v26 (2026-12-17): the enemies of the pages not in the slots, drawn ONCE after the figure loop of the own renderer (late part, after patch_subpix.py).
# Until v25 this sat at the end of the loop body under k == n - 1: when the LAST figure of the list was not drawn (Nigel blinking after a hit, a figure off
# screen) the loop continued before it = the whole second group of enemies flickered (7 of 20 Miros in room 1025); it also ran with the subpixel
# 'Nigel' mark of the last figure. Now after the loop: lk_ss_cur = 0, k == n.
FOEXTRA = ("    if (draw) { const int orm = (src[0x1204 ^ 1] << 8) | src[0x1205 ^ 1]; static uint8 fsnap[0x10000], ftl[0x4000]; uint8_t ent[128], cch[64]; int fi, fw = 0;   /* v4: the enemies of the pages not in the slots (ENEMY_SWAP_PLAN.md): each one in slot 1 of a copy of this pass state, placed by the game's own screen formula, drawn like the figures above; once, after the figure loop (v26; was: at the end of the loop body for k == n - 1) */\n"
           "      static int fno = -1; if (fno < 0) fno = getenv(\"LANDSTALKER_OWNFOE_NOEXTRA\") != NULL;   /* test aid: the other pages are not drawn (before / after pictures) */\n"
           "      if (lk_fo_rlog < 0) lk_fo_rlog = getenv(\"LANDSTALKER_OWNFOE_LOG\") != NULL; if (lk_fo_rfront < 0) lk_fo_rfront = getenv(\"LANDSTALKER_OWNFOE_FRONT\") != NULL;   /* test aid LANDSTALKER_OWNFOE_FRONT: the other pages' enemies always in front (depth test off for them) */\n"
           "      { int d2[80], ix[80], ne = 0, a2, b2, px0 = (src[0x5414 ^ 1] << 8) | src[0x5415 ^ 1], py0 = (src[0x5416 ^ 1] << 8) | src[0x5417 ^ 1]; lk_fo_ltn = 0;   /* v7: the 12 nearest to Nigel get light tags 244..255 */\n"
           "        for (fi = 0; !fno && orm >= 816 && ne < 80 && lk_fo_extra(orm, fi, ent, cch); fi++) { const int ex = (ent[0x14] << 8) | ent[0x15], ey = (ent[0x16] << 8) | ent[0x17]; if (!(ent[0x0C] & 0x80) && ent[0x3B] == 10) continue; d2[ne] = abs(ex - px0) + abs(ey - py0); ix[ne++] = fi; }\n"
           "        for (a2 = 0; a2 < ne && lk_fo_ltn < 12; a2++) { int bi = a2; for (b2 = a2 + 1; b2 < ne; b2++) if (d2[b2] < d2[bi]) bi = b2; { int t = d2[a2]; d2[a2] = d2[bi]; d2[bi] = t; t = ix[a2]; ix[a2] = ix[bi]; ix[bi] = t; }\n"
           "          if (lk_fo_extra(orm, ix[a2], ent, cch)) { lk_fo_lt[lk_fo_ltn][0] = (int16_t)((ent[0x14] << 8) | ent[0x15]); lk_fo_lt[lk_fo_ltn][1] = (int16_t)((ent[0x16] << 8) | ent[0x17]); lk_fo_lt[lk_fo_ltn][2] = (int16_t)((ent[0x12] << 8) | ent[0x13]); lk_fo_lt[lk_fo_ltn][3] = (int16_t)ix[a2]; lk_fo_ltn++; } } }\n"
           "      for (fi = 0; !fno && orm >= 816 && lk_fo_vent(orm, fi, ent, cch); fi++) { lk_o_ent_t fe; int fx, fy, q, cm = 0, xw, yw, tg = 0, keepc = lk_lt_ecur;   /* v10: + the sparkle stars */\n"
           "        for (q = 0; q < lk_fo_ltn; q++) if (lk_fo_lt[q][3] == fi) tg = 244 + q;   /* (its pixels carry the tag the light list gets) */\n"
           "        if (!fw) { memcpy(fsnap, src, sizeof fsnap); fw = 1; }\n"
           "        for (q = 0; q < 128; q++) fsnap[((0xFF5480u + (uint32_t)q) & 0xFFFF) ^ 1] = ent[q]; for (q = 0; q < 64; q++) fsnap[((0xFF1440u + (uint32_t)q) & 0xFFFF) ^ 1] = cch[q];\n"
           "        if (!lk_o_formula(fsnap, 0x80, &fx, &fy)) { static int nf; if (lk_fo_rlog && ++nf % 600 == 0) { printf(\"ownfoe: renderer: off screen x %d y %d cx %d cy %d z %d f1 %d f2 %d cam %d %d\\n\", ent[0], ent[1], (ent[0x14] << 8) | ent[0x15], (ent[0x16] << 8) | ent[0x17], (ent[0x12] << 8) | ent[0x13], ent[8], ent[0x0C], (src[0x1200 ^ 1] << 8) | src[0x1201 ^ 1], (src[0x1202 ^ 1] << 8) | src[0x1203 ^ 1]); fflush(stdout); } continue; }\n"
           "        lk_o_entload(fsnap, 0x80, &fe, ftl, 1, 0); if (!fe.vis && !fe.np) continue; fe.ax = fx; fe.ay = fy; fe.prio = 1;   /* (its $FF1400 part is only filled by LoadSprites for the page in the slots; own rooms hide figures by the depth rule) */\n"
           "        { static int nd; if (lk_fo_rlog && ++nd % 997 == 0) { printf(\"ownfoe: renderer: draws x %d y %d at screen %d,%d vis %d np %d sgi %d\\n\", ent[0], ent[1], fx - 128, fy - 128, fe.vis, fe.np, fe.sgi); fflush(stdout); } }\n"
           "        xw = (ent[0x14] << 8) | ent[0x15]; yw = (ent[0x16] << 8) | ent[0x17]; lk_or_curk = lk_fo_rfront ? 32767 : (xw + yw) / 2 - 192; lk_fo_curp = lk_fo_pal_for(orm, ent[0x3B]);\n"
           "        lk_lt_ecur = tg;\n"
           "        for (q = 0; q < fe.np; q++) { int xx; (void)lk_o_pkey(&fe, q, &xx); lk_o_sprpiece(fe.tiles, cm, fe.ax + xx - 128, fe.ay + fe.pys[q] - 128, fe.pws[q], fe.phs[q], (fe.ts >> 13) & 3, fe.prio, (fe.ts >> 11) & 1, (fe.ts >> 12) & 1); cm += fe.pws[q] * fe.phs[q]; }\n"
           "        { static int nd2; if (lk_fo_rlog && ++nd2 % 997 == 0) { int yy, xx2, cnt2 = 0; for (yy = 0; yy < 224; yy++) for (xx2 = 0; xx2 < LK_OSW; xx2++) cnt2 += (lk_o_spr[yy][xx2] & 0x200) != 0; printf(\"ownfoe: renderer: after drawing, %d sprite pixels in the buffer (np %d, tile bytes %d)\\n\", cnt2, fe.np, cm); fflush(stdout); } }\n"
           "        lk_or_curk = 32767; lk_fo_curp = 0; lk_lt_ecur = keepc; }\n"
           "      { static int dbg = -1, cnt; if (dbg < 0) dbg = getenv(\"LANDSTALKER_OWNFOE_LOG\") != NULL; if (dbg && fi && ++cnt % 120 == 0) { printf(\"ownfoe: renderer: %d entities of other pages\\n\", fi); fflush(stdout); } } }\n"
)

if len(sys.argv) > 2 and sys.argv[2] == "late":   # v6: at the end of build.sh (after the light patches wrote the 'pixel already drawn' test): own rooms draw overlapping figures by depth
    VL = "LK_OWNFOE_LATE v4"   # v4 (2026-12-17): the other pages' enemies drawn after the figure loop (FOEXTRA)
    p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c"); s = open(p).read()
    if VL not in s:
        a = "if (lk_o_spr[Y][X] & 0x200) { if (lk_lt_hide"
        n = s.count(a); assert n >= 2, "vdp_render.c: the sprite pixel 'already drawn' test changed"
        s = s.replace(a, "if ((lk_o_spr[Y][X] & 0x200) && !lk_fo_front(Y, X)) { if (lk_lt_hide")
        s = s.replace("static int lk_fo_own;   /* v6:", "static int lk_fo_own;   /* " + VL + " (%d sprite pixel writers) v6:" % n, 1)
        a = "  lk_lt_nfb = 0;\n"
        assert s.count(a) == 1, "vdp_render.c: light figure list end changed"
        s = s.replace(a, """  { int nj = -1, k; static float du0, dv0; static int have0;   /* LK_OWNFOE_LATE v2 (v7): the other pages' enemies nearest to Nigel join the figure list (tags 244.., as their pixels) */
    for (k = 0; k < lk_lt_nf; k++) if (lk_lt_f[k].tag == 1) { nj = k; break; }
    if (nj >= 0) { const lk_lt_fig *N = &lk_lt_f[nj]; du0 = (float)N->ax - (N->fx - N->fy); dv0 = (float)N->ay - ((N->fx + N->fy) * 0.5f - N->fz); have0 = 1; }   /* world -> screen offset through Nigel; kept for the frames his hurt blink hides him (else their light would flicker) */
    static int nol = -1; if (nol < 0) nol = getenv("LANDSTALKER_OWNFOE_NOLIGHT") != NULL;   /* test aid: the other pages' enemies stay out of the light list (before / after pictures of their light + shadows) */
    for (k = 0; !nol && have0 && lk_or_room_on(lk_o_room) && k < lk_fo_ltn && lk_lt_nf < 16; k++) { lk_lt_fig *F = &lk_lt_f[lk_lt_nf]; const float du = du0, dv = dv0;
      F->fx = (float)lk_fo_lt[k][0]; F->fy = (float)lk_fo_lt[k][1]; F->fz = (float)lk_fo_lt[k][2];
      F->ax = (int)lroundf(F->fx - F->fy + du); F->ay = (int)lroundf((F->fx + F->fy) * 0.5f - F->fz + dv); F->tag = 244 + k; F->type = -1; F->bsplit = 0.0f;
      F->sun = lk_lt_sun ? lk_lt_sd[2] * fminf(lk_lt_sunvis(F->fx, F->fy, F->fz + 20.0f, 0), lk_lt_plantvis(F->fx, F->fy, F->fz + 20.0f)) : lk_lt_key ? lk_lt_keyvis(F->fx, F->fy, F->fz + 20.0f) : 0.0f;
      lk_lt_nf++; }
    { static int dbg = -1, c; if (dbg < 0) dbg = getenv("LANDSTALKER_OWNFOE_LOG") != NULL; if (dbg && lk_fo_ltn && ++c % 120 == 0) { int q, ne = 0; for (q = 0; q < lk_lt_nf; q++) ne += lk_lt_f[q].tag >= 244; printf("ownfoe: light list %d figures, %d of them from other pages (%d wanted)\\n", lk_lt_nf, ne, lk_fo_ltn); fflush(stdout); } } }
""" + a, 1)
        MOD = r"""/* ---- LK_FOPART v1 (tools/patch_ownfoe.py late, v11): the 'magic' before a waiting enemy comes: light gathers at its place, a short burst when it is there.
   Screen particles relative to the place's screen point (recomputed every frame from the world place + camera: they stay with the room), mixed in like LK_DISSOLVE. */
extern int lk_fo_sparkq(int room, int i, int *x, int *y, int *z, int *t); extern int lk_fo_finpop(int room, int *x, int *y, int *z);
#define LK_FP_N 900
typedef struct { int16_t wx, wy, wz; float ox, oy, vx, vy; uint32_t rgb; uint8 age, life, in; } lk_fp_p;
static lk_fp_p lk_fp_ps[LK_FP_N]; static int lk_fp_np, lk_fp_room = -1; static long lk_fp_frame = -1; static uint32_t lk_fp_rng = 4711u;
static uint32_t lk_fp_buf[224][LK_OSW]; static uint8 lk_fp_line[224];
static float lk_fp_rnd(void) { lk_fp_rng = lk_fp_rng * 1664525u + 1013904223u; return (float)((lk_fp_rng >> 8) & 0xFFFF) / 65536.0f; }
static const uint32_t lk_fp_col[4] = { 0xFFE89Au, 0xFFFFFFu, 0xA8ECFFu, 0xFFC860u };   /* gold, white, light cyan, deep gold */
static int lk_fp_scr(int wx, int wy, int wz, float *sx, float *sy) {   /* world point -> screen pixel (as lk_o_formula: CheckEntityOnScreen sub_4144) */
  const int a = (int16_t)(wx - wz - (int16_t)SW(0xFF1200)), b = (int16_t)(wy - wz - (int16_t)SW(0xFF1202));
  *sx = (float)(a - b + 0x120 - 128 + lk_wide_e); *sy = (float)(((((uint16_t)(a + b)) >> 1) + 0xE8) & 0x7FF) - 128.0f; return 1; }   /* (& $7FF as the game's formula: a + b may be negative) */
static void lk_fp_put(int x, int y, uint32_t rgb, float a) {
  if (y < 0 || y >= 224 || x < 0 || x >= LK_OSW || a <= 0.0f) return; if (a > 1.0f) a = 1.0f;
  { uint32_t al = (uint32_t)(a * 255.0f); if ((lk_fp_buf[y][x] >> 24) < al) lk_fp_buf[y][x] = (al << 24) | (rgb & 0xFFFFFF); lk_fp_line[y] = 1; } }
static void lk_fp_add(int wx, int wy, int wz, float ox, float oy, float vx, float vy, int life, int in) {
  lk_fp_p *P; if (lk_fp_np >= LK_FP_N) return; P = &lk_fp_ps[lk_fp_np++];
  P->wx = (int16_t)wx; P->wy = (int16_t)wy; P->wz = (int16_t)wz; P->ox = ox; P->oy = oy; P->vx = vx; P->vy = vy; P->rgb = lk_fp_col[(int)(lk_fp_rnd() * 4.0f) & 3]; P->age = 0; P->life = (uint8)life; P->in = (uint8)in; }
static void lk_fp_step(void) {   /* once per frame (first composed line) */
  int y, k, keep, room = SW(0xFF1204), x0, y0, z0, t, i;
  lk_fp_frame = platform_frame_number();
  for (y = 0; y < 224; y++) if (lk_fp_line[y]) { memset(lk_fp_buf[y], 0, sizeof lk_fp_buf[y]); lk_fp_line[y] = 0; }
  if (room != lk_fp_room) { lk_fp_room = room; lk_fp_np = 0; }
  if (room < 816) return;
  for (i = 0; lk_fo_sparkq(room, i, &x0, &y0, &z0, &t); i++) { int q; const float f = (float)t / 40.0f;   /* gathering: new light from a ring, flying to the middle of the body */
    static int plog = -1; if (plog < 0) plog = getenv("LANDSTALKER_OWNFOE_LOG") != NULL;
    if (t % 10 == 2 && plog) { float sx, sy; lk_fp_scr(x0, y0, z0, &sx, &sy); printf("ownfoe: particles %d at screen %.0f,%.0f (cam %d,%d, %d particles)\n", i, sx, sy, (int16_t)SW(0xFF1200), (int16_t)SW(0xFF1202), lk_fp_np); fflush(stdout); }
    for (q = 0; q < 6 + (int)(f * 8.0f); q++) { const float an = lk_fp_rnd() * 6.2832f, r = 26.0f + lk_fp_rnd() * 18.0f - f * 10.0f, life = 12.0f + lk_fp_rnd() * 8.0f;
      const float ox = cosf(an) * r, oy = sinf(an) * r * 0.75f - 16.0f; lk_fp_add(x0, y0, z0, ox, oy, -ox / life, -(oy + 16.0f) / life, (int)life, 1); }
    { float sx, sy; int dx, dy; const float rr = 2.0f + f * 7.0f; lk_fp_scr(x0, y0, z0, &sx, &sy); sy -= 16.0f;   /* a soft glowing core that grows */
      for (dy = -(int)rr - 1; dy <= (int)rr + 1; dy++) for (dx = -(int)rr - 1; dx <= (int)rr + 1; dx++) { const float d = sqrtf((float)(dx * dx) + (float)(dy * dy) * 1.6f) / rr; if (d < 1.0f) lk_fp_put((int)sx + dx, (int)sy + dy, d < 0.4f ? 0xFFFFFFu : 0xFFF0B0u, (1.0f - d) * (0.35f + 0.5f * f)); } } }
  while (lk_fo_finpop(room, &x0, &y0, &z0)) { int q;   /* it came: a short burst */
    for (q = 0; q < 110; q++) { const float an = lk_fp_rnd() * 6.2832f, sp = 0.8f + lk_fp_rnd() * 2.2f; lk_fp_add(x0, y0, z0, 0.0f, -16.0f, cosf(an) * sp, sinf(an) * sp * 0.75f - 0.3f, 10 + (int)(lk_fp_rnd() * 10.0f), 0); } }
  for (k = 0, keep = 0; k < lk_fp_np; k++) { lk_fp_p *P = &lk_fp_ps[k]; float sx, sy, a;
    if (++P->age >= P->life) continue;
    P->ox += P->vx; P->oy += P->vy; if (!P->in) { P->vx *= 0.92f; P->vy *= 0.92f; }
    a = P->in ? (float)P->age / (float)P->life : 1.0f - (float)P->age / (float)P->life;   /* gathering ones grow brighter, burst ones fade */
    lk_fp_scr(P->wx, P->wy, P->wz, &sx, &sy);
    { const int px = (int)(sx + P->ox), py = (int)(sy + P->oy); const float al = 0.5f + 0.5f * a;   /* 2 x 2 pixels, a dimmer cross around the bright ones */
      lk_fp_put(px, py, P->rgb, al); lk_fp_put(px + 1, py, P->rgb, al); lk_fp_put(px, py + 1, P->rgb, al); lk_fp_put(px + 1, py + 1, P->rgb, al);
      if (a > 0.5f) { lk_fp_put(px - 1, py, P->rgb, 0.4f * a); lk_fp_put(px + 2, py + 1, P->rgb, 0.4f * a); lk_fp_put(px, py - 1, P->rgb, 0.4f * a); lk_fp_put(px + 1, py + 2, P->rgb, 0.4f * a); } }
    lk_fp_ps[keep++] = *P; }
  lk_fp_np = keep; }
static int lk_fp_linebegin(int line) { if (lk_fp_frame != platform_frame_number()) lk_fp_step(); return line >= 0 && line < 224 && lk_fp_line[line]; }
static int lk_fp_pix(int line, int i, int col) { uint32_t b; if (i < 0 || i >= LK_OSW) return col; b = lk_fp_buf[line][i]; if (!(b >> 24)) return col; return lk_sfx_mix(col, b, b >> 24); }
"""
        a = "static void lk_own_row(PIXEL_OUT_T *row, int w, int line) {\n"
        assert s.count(a) == 1, "vdp_render.c: lk_own_row not found"
        s = s.replace(a, MOD + a, 1)
        a = "    int lk_dz_ln = lk_dz_linebegin(line);"
        assert s.count(a) == 1, "vdp_render.c: run patch_dissolve.py first"
        s = s.replace(a, "    int lk_fp_ln = lk_fp_linebegin(line);   /* LK_FOPART v1 */\n" + a, 1)
        a = "else col = lk_dz_pix(line, i, col); }   /* LK_GPULT v5 */   /* LK_DISSOLVE v2 */"
        assert s.count(a) == 1, "vdp_render.c: LK_DISSOLVE pixel line (GPU light form) not found"
        s = s.replace(a, a + "\n      if (lk_fp_ln && !black && src != 4) { if (lk_gl_k) { if (lk_fp_pix(line, i, col) != col) { lk_gl_p0 = (uint32_t)lk_fp_pix(line, i, (int)(0xFF000000u | lk_gl_p0)) & 0xFFFFFFu; lk_gl_p1 = (uint32_t)lk_fp_pix(line, i, (int)(0xFF000000u | lk_gl_p1)) & 0xFFFFFFu; } } else col = lk_fp_pix(line, i, col); }   /* LK_FOPART v1 (as LK_DISSOLVE with the GPU light) */", 1)
        a = "  lk_ss_cur = 0;\n  return nk;\n}\n"
        assert s.count(a) == 1, "vdp_render.c: end of the own renderer's figure loop (patch_subpix.py) not found"
        s = s.replace(a, "  lk_ss_cur = 0;\n" + FOEXTRA + "  return nk;\n}\n", 1)
        open(p, "w").write(s); print("vdp_render.c patched: %s (%d sprite pixel writers draw nearer figures over farther ones in own rooms; light list; LK_FOPART v1)" % (VL, n))
    sys.exit(0)
VER = "LK_OWNFOE v45"   # v45 (2026-12-28): trigger areas / floor switches start a scene (action "scene", tools/patch_ownscene.py); v44 (2026-12-28, room editor): a gate that shuts LATER (switch let go, trigger area) no longer shuts on an enemy that walked into its reach (it stuck there for good): it is pushed into the room, or the gate waits while there is no room for it (lk_fo_gateclear); v43 (2026-12-22, second editor bug test): a gate waits until Nigel, coming in through its exit, stands clear of it (it shut in front of him: a room with fighting enemies could not be entered through a locked exit; lk_fo_inway); an enemy placed on a cell the gate reaches into (half a cell into the room) moves to the nearest free cell, it stuck there for good (lk_fo_ungate); v42 (2026-12-22, editor bug test): iron gates / "room cleared" also in rooms whose enemies all stand there from the start (no wave); v41 (2026-12-19, user: pits under platforms): HandleFloorPit $00634A in an own room without a "below" room (g_RoomFallDest $FFFF): Nigel on the pit floor -> back on his last firm cell (on the ground, not a pit, not riding; kept every game loop step) in place (sub_1038E, no room reload: enemies / waves stay), one heart less (at least 1 left); with a "below" room the original falls into it (LK_OWNROOM v34); v40 (2026-12-19, user: moving platforms): catalogue group 6 (wooden 76 / yellow 21) loaded with the lifted things (their template, gravity off, behaviour 0); at the first step each gets its composed behaviour script (room file "path" -> lkr_pl_script) poked into the free ROM tail $1FFAB1 + 128 n and its script pointer (+$32, init +$72) / command (+$2B / +$2A) set: the original OnTick moves it, Nigel rides with the original code; v39 (2026-12-19, user: key doors): an exit with "key" (composer: lock[2] bit 8 = its door here, 16 = the exit's other cells) gets the original locked door (type 108, template room 21) instead of a gate, open while its switch is on; CheckUnlockDoor $01A4A4 / UnlockDoor $01A4BC answer for own rooms (Nigel on the key floor cell in front: carry = still shut; unlock = the switch on) - ItemUseKey, PostUseKey and Auto Key Doors run unchanged; v38 (2026-12-19, user: the Harpy hardly attacks): its made record takes behaviour 895 (EB_LoadSpecialAI) instead of 1 - with 1 the Harpy AI never left its idle state; v37 (2026-12-18, user: switch kinds stay on / toggle / only while pressed): room file plate "mode": "toggle" (composer hold 2): every new press flips the switch, off runs the action backwards; v36 (2026-12-18, user): floor switches (types 84 / 85) count one cell further back in the figure depth order (Nigel standing on the back half vanished behind the switch); v35 (2026-12-18, user): the HARPY 1..3 (types 125..127, never placed in the original; AI, stats, colours and graphics are in the ROM) can be placed as a fighting enemy: a made record (the Spectre's with the Harpy type, palette field 1) + colours from SpritePaletteLUT; v34 (2026-12-18, user: picking up a gold bag an enemy dropped crashed the game): a time-free enemy group (lk_fo_callf) gets emulated time while it waits in WaitUntilVBlank $000B5E (the pickup EB_Loot $018774 plays its sound + text box: no frame ever came, watchdog abort in room 1025), and loot next to Nigel brings its page into the slots (lk_fo_h_loot, lk_fo_pickhome); v33 (2026-12-18, church bug test, user: 'gleich alle 3 beheben'): the church priest stands at its CELL CENTRE (sub 8,8 as in room 597; the editor draws him there; CheckTalk $006E20 looks across a counter cell by exactly one cell, so a priest at the corner never answered over the lectern), and the shop theft check at a room exit (sub_9BD0 $009BD0 / sub_9BFE $009BFE read g_RmNum1 $FF1204 against the Shops list) treats an own church as a Shops room without changing g_RmNum1 ('Stop! That belongs to the goddess' / the farewell 'Take care, now').   # v32 (2026-12-18, user: church books + priest as in the original): lift list + church books (209, 225..228, liftable) and the church priest 16 (real entity from the first placement = Massan church 597, not liftable); an own room with that priest is a church: GetDialogueForRoom / FindShopScriptEntry / RunShopSpecialItemScript see room 597 (lk_fo_dlcall); v31 v31 (2026-12-18, user: crates, vases, everything Nigel can lift and set down; they keep a floor switch pressed while they stand on it, as in the original): room "lifts" (catalogue group 4: types 22 crate / 17 vase; the stone ball 19 rolls away by itself and stays out) loaded as original entities with their liftable bit (state 7, with the chests / floor switches), lk_fo_platestep counts any entity whose +30 link names the switch or that stands on its cell, lk_fo_pickhome keeps the page while Nigel carries something (g_CarriedEntity $FF120C). v30 (2026-12-18, user's wish list for trigger areas / floor switches: 'text appears'): action "text" (LKR_TA_TEXT 8) shows the area's / floor switch's "text" pages in the game's text box (lk_fo_taketext keeps them per room, lk_fo_acts -> lk_of_say of tools/patch_ownfig.py v8). v29 (2026-12-18, user: floor switches you jump on - brown, then red - that trigger things in this or other rooms; RPG Maker style switches on / off): switch bits n (0..207) in the $FF10A6.. pool; room file "plates" (original entities 85 round / 84 square, behaviour 0, pressed = Nigel's SpriteUnderneath +30 names the slot -> facing SW + UpdateEntityFacingAnim + switch sound $018C26), actions switch_on / switch_off / fight; exits "switch" + "open_when", chests "switch" + "show_when" follow their switch every step (lk_fo_lockstep per exit, lk_fo_chupd); trigger areas get the switch actions. v28 (2026-12-17, user: trigger areas - Nigel steps on an area, the gates shut and the fight starts; general for later actions): room file "triggers" [{"area": [x0,y0,x1,y1], "do": ["fight"]}], lk_fo_trigstep / lk_fo_hold. v27 (2026-12-17, user: Miros move without walk frames now and then): lk_fo_loaded clears Unk0A bit 7 of the other pages' enemies after their UpdateFrames (only LoadSprites did, for the page in the slots). v26 (2026-12-17, user: 'with the 20 Miros things still flash after a while'; 2-minute circle run in room 1025): the per-line scroll of the own renderer (lk_o_fx path) also takes the game's own table $FF0100 instead of the VRAM mirror in own rooms with fighting enemies (v24 had fixed only the frame value; the mirror's hscroll table holds Miro pixels while the game lags = the floor jumped against the figures for 1..5 frames); the other pages' enemies are drawn ONCE after the figure loop (late part, FOEXTRA) instead of at its last figure: when that figure was not drawn (Nigel blinking after a hit) the whole second group flickered; v25 (2026-12-17, user: a glow + spark cloud inside the crowd long after the wave came): a wave enemy whose cell stays taken moves after half a second to the nearest free cell of the same height (lk_fo_relocate) instead of sparkling for good; v24 v24 (2026-12-17): own rooms with fighting enemies take the scroll from the game's variables, not the VRAM mirror (tile uploads overran the hscroll table: one-to-several-frame view jumps) (lk_fo_ramscroll); v23 v23 (2026-12-16, user): a wave enemy appears only when its cell is free (two Miros stuck inside each other), a Cave Miro standing still for 45 steps turns to Nigel (lk_fo_turnstep); v22 v22 (2026-12-16, user: big parts flash for a moment with 27 enemies): own rooms with fighting enemies take no VBlank snapshot in a lag frame (pass not done: g_InterruptFlags bit 7 clear, as the original sends no new sprite table) or while another page sits in the slots (lk_fo_vbskip); v21 v21 (2026-12-16, user: black sprites / stripes / room bits flashing with 20 Miros): sprite table extras that are the body of our fighting enemy (slot cache +4 attribute) are no longer drawn from the stale VRAM (lk_fo_bodyx); v20 v20 (2026-12-16, user: Miro (type 0, as in Mir Tower) in a wave had wrong colours + never attacked): the template of type 0 skips room 0's type-0 record without behaviour (Mir Tower 758 is his first real one); page slots keep type + 1 (type 0 counted as "none" before); v19 v19 (2026-12-16, user: numbered waves instead of one-per-defeat): "wave" = wave number 1..9 (0 = from the start); a wave comes WHOLE (every enemy sparkles, then appears) when every enemy before it is defeated and nothing sparkles; rooms with pages get empty pages for the biggest wave; the one-per-defeat refill is gone; v18 (2026-12-16, user: fix the two known limits): the chest hooks read the room's current composition (lk_fo_crr) instead of a pointer kept from the load; v17 (2026-12-16, bug test of chests): rooms with pages: Nigel next to a chest brings its page into the slots (it could not be opened while another page was there); v16 (2026-12-16, user: chests in own rooms with a chosen content - an item, gold with its amount, whatever the game's chests hold): room file "chests" -> the original chest entity (type 18) loaded with the room's other entities; LookupChestContents / CheckIfChestOpened / OpenChest (via j_ $09B008 / $09B010 / $09B00C) answer for own rooms from our list and our marks ($FF10A6.., shared with the room-cleared bits); gold of any amount (content $3A, j_AddGold $010328 called from CheckOpenChest $0070F6 gets our amount); "after_clear" chests stay hidden until the room is cleared; v15 (2026-12-16, bug test of room cleared): gates idle (their own script opened them in the pause before a wave), shown by us; v14 (2026-12-16, user: 'Raum geschafft' = exits locked until all enemies of the room (waves included) are defeated, an original gate stands in them, the room remembers it): exits with "locked": true get the original gate entity (gate_south 103 / gate_north 104, the game's own room-clear gates) on their door cell + the cell blocked; when every fighting enemy and wave is defeated the gates go (as UnlockDoor $01A4BC moves its door away), the cells open and the room's bit (room file "clear_flag" 0..207 at $FF10A6.., the unused tail of g_ChestOpenFlags: travels with each save slot) is set; a cleared room loads without enemies and gates; v13 (2026-12-16, bug test of the enemy part): the Gaia / charged 'hit all' swing (HandleAttack_HitAllEnemies $0160B6 hits only enemies with a screen position +0E, which LoadSprites -> BuildVisibleEntityList $0040F2 writes only for the page in the slots) now also hits the other pages' enemies that are on screen (their +0E computed as CheckEntityOnScreen $004144 for that call, put back after); GaiaEffect $016712 (rock rain) runs at most once per swing (before: once more per page with a hit); up to 64 own colour tables per room (was 16: a room with more enemy kinds showed the extra kinds in wrong colours); a room without enemies forgets the last room's colour tables; v12 (2026-12-16, code review of the enemy part): state reset on every own room load, real cells >= 52 (records hold 6 bits), 72 enemies, waiting waves never lost, small-room waves into a free slot, all-waves rooms, cheaper drawing; v11 (2026-12-16, user: 'sonst mach selbst einen Partikeleffekt wie beim Schwert oder Gegner sterben'): the sparkle phase is an own particle effect (gold / white / light cyan light gathering at the place, a short burst when the enemy comes; late part LK_FOPART, mixed in like LK_DISSOLVE); the Ifrit fire stars of v10 are gone; v10 (2026-12-16, user: blinking alone is not enough, chose 'Magisches Funkeln'): six gold sparkle stars (graphic 104 = the Ifrit's fire star, its own colours) spiral in for 40 steps before a wave enemy comes, then a short blink; v9 (2026-12-16): a wave enemy blinks for 48 game loop steps when it comes (Flags2 bit 6 = hidden, the game's own blink bit); v8 (2026-12-16): the pages not in the slots cost no Mega Drive time (lk_no_charge): 72 enemies slowed the emulated game loop (40.1 s instead of 36 s for 2100 frames); v7 (2026-12-15): light + shadows for the other pages' enemies (the 12 nearest to Nigel: tags 244..255); v6 (2026-12-15): own rooms: overlapping figures are drawn by depth (the nearer one wins), late part; v5 (2026-12-15): waves with pages (a pool loaded first, one per defeated enemy into a free page slot) + no overlap between pages (cells of the other pages' enemies raised + blocked while a page moves and while Nigel moves); v4 (2026-12-15): PAGES for more than 15 (docs/ENEMY_SWAP_PLAN.md: per-page wrappers of the per-group GameLoop parts, resident page = nearest to Nigel); v3 (2026-12-15): waves (loaded hidden with HideSprite's marks, revealed one per defeated enemy by the game loop step); v2 (2026-12-15): own colours per enemy type (lk_fo_mkpal, vdp_render.c lk_fo_spc); v1 (2026-12-14): stage 1 loader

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
    s = s.replace(a, "uint32_t *org; int nfoe; int16_t foe[72][6]; int nlock, cflag; int16_t lock[32][4]; int nchest; int16_t chest[16][8]; int ntrig; int16_t trig[16][5]; int16_t lock2[32][3], chest2[16][2], trsw[16]; int nplate; int16_t plate[16][7]; int nlift; int16_t lift[12][4]; int nplat; int16_t plat[8][4]; uint8_t pscr[8][128]; int16_t scn[32]; } lk_or_t;   /* foe: fighting enemies (" + VER + ", tools/patch_ownfoe.py): entity type, cell x, y, floor height, facing, wave */", 1)
    a = "  r->anim = R->anim; R->anim = NULL;"
    assert s.count(a) == 1, "func_table.c: lk_or_json changed"
    s = s.replace(a, "  { int q; r->nfoe = R->nfoe; for (q = 0; q < R->nfoe && q < 72; q++) { r->foe[q][0] = (int16_t)R->foe[q].type; r->foe[q][1] = (int16_t)R->foe[q].x; r->foe[q][2] = (int16_t)R->foe[q].y; r->foe[q][3] = (int16_t)R->foe[q].h; r->foe[q][4] = (int16_t)R->foe[q].face; r->foe[q][5] = (int16_t)R->foe[q].wave; } r->nlock = R->nlock < 32 ? R->nlock : 32; r->cflag = R->cflag; memcpy(r->lock, R->lock, sizeof r->lock); r->nchest = R->nchest < 16 ? R->nchest : 16; for (q = 0; q < r->nchest; q++) { r->chest[q][0] = (int16_t)R->chest[q].x; r->chest[q][1] = (int16_t)R->chest[q].y; r->chest[q][2] = (int16_t)R->chest[q].h; r->chest[q][3] = (int16_t)R->chest[q].face; r->chest[q][4] = (int16_t)R->chest[q].content; r->chest[q][5] = (int16_t)R->chest[q].gold; r->chest[q][6] = (int16_t)R->chest[q].mark; r->chest[q][7] = (int16_t)R->chest[q].after; } r->ntrig = R->ntrig < 16 ? R->ntrig : 16; for (q = 0; q < r->ntrig; q++) { r->trig[q][0] = (int16_t)R->trig[q].x0; r->trig[q][1] = (int16_t)R->trig[q].y0; r->trig[q][2] = (int16_t)R->trig[q].x1; r->trig[q][3] = (int16_t)R->trig[q].y1; r->trig[q][4] = (int16_t)R->trig[q].acts; r->trsw[q] = (int16_t)R->trig[q].sw; } memcpy(r->lock2, R->lock2, sizeof r->lock2); for (q = 0; q < r->nchest; q++) { r->chest2[q][0] = (int16_t)R->chest[q].sw; r->chest2[q][1] = (int16_t)R->chest[q].swon; } r->nplate = R->nplate < 16 ? R->nplate : 16; for (q = 0; q < r->nplate; q++) { r->plate[q][0] = (int16_t)R->plate[q].x; r->plate[q][1] = (int16_t)R->plate[q].y; r->plate[q][2] = (int16_t)R->plate[q].h; r->plate[q][3] = (int16_t)R->plate[q].kind; r->plate[q][4] = (int16_t)R->plate[q].sw; r->plate[q][5] = (int16_t)R->plate[q].hold; r->plate[q][6] = (int16_t)R->plate[q].acts; } }   /* " + VER + " (v14: + locked exits, clear flag; v28: + trigger areas) */\n" + a, 1)
    a = "  r->anim = R->anim; R->anim = NULL;"
    assert s.count(a) == 1, "func_table.c: lk_or_json changed (v30)"
    s = s.replace(a, "  lk_fo_taketext(room, R);   /* " + VER + ": the text pages of trigger areas / floor switches */\n"
                     "  { int q; r->nlift = R->nlift < 12 ? R->nlift : 12; for (q = 0; q < r->nlift; q++) { r->lift[q][0] = (int16_t)R->lift[q].type; r->lift[q][1] = (int16_t)R->lift[q].x; r->lift[q][2] = (int16_t)R->lift[q].y; r->lift[q][3] = (int16_t)R->lift[q].h; } }   /* v31: things Nigel lifts */\n"
                     "  { int q; r->nplat = R->nplat < 8 ? R->nplat : 8; for (q = 0; q < r->nplat; q++) { r->plat[q][0] = (int16_t)R->plat[q].type; r->plat[q][1] = (int16_t)R->plat[q].x; r->plat[q][2] = (int16_t)R->plat[q].y; r->plat[q][3] = (int16_t)R->plat[q].h; memcpy(r->pscr[q], R->plat[q].scr, 128); } }   /* v40: moving platforms */\n"
                     "  { int q; for (q = 0; q < 16; q++) { r->scn[q] = (int16_t)(q < r->ntrig ? R->trig[q].scene : 0); r->scn[16 + q] = (int16_t)(q < r->nplate ? R->plate[q].scene : 0); } }   /* v45: the scene a trigger area / floor switch starts */\n"
                     "  lk_fo_ungate(r);   /* v43 */\n" + a, 1)
    a = "static void lk_or_json(const char *fnm, int auto_room) {"
    assert s.count(a) == 1, "func_table.c: lk_or_json not found"
    s = s.replace(a, "static void lk_fo_taketext(int room, lkr_room *R); static void lk_fo_ungate(lk_or_t *r);   /* " + VER + " (tools/patch_ownfoe.py) */\n" + a, 1)
    a = "static void lk_or_h_isp(void) {"
    assert s.count(a) == 1, "func_table.c: lk_or_h_isp not found"
    s = s.replace(a, r'''extern int lk_rom_poke8(uint32_t addr, uint8_t v); static void lk_or_h_isp(void);
static int lk_fo_donor = -2; static uint32_t lk_fo_dadr; static int lk_fo_dlen;   /* the donor room: its record address and length (records) */
static uint8_t lk_fo_tpl[256][8]; static uint8_t lk_fo_has[256]; static int16_t lk_fo_troom[256];   /* per entity type: the record of its first placement in the original + that room */
#define LK_FO_NPAL 64   /* v13: own colour tables per room (one per enemy kind; was 16) */
static int lk_fo_proom = -1, lk_fo_pn; static uint8_t lk_fo_ptype[LK_FO_NPAL]; static uint16_t lk_fo_ppal[LK_FO_NPAL][16];   /* v2: own colours of the enemy types of room lk_fo_proom (MD colour words) */
static void lk_fo_scan(void) {   /* once: templates + the donor (the first room with the longest list) */
  int room, n; uint32_t a;
  if (lk_fo_donor != -2) return; lk_fo_donor = -1; lk_fo_dlen = 0;
  for (room = 0; room <= 815; room++) {
    const uint32_t off = ((uint32_t)bus_read8(0x01B090u + 2u * (uint32_t)room) << 8) | bus_read8(0x01B091u + 2u * (uint32_t)room);
    if (!off) continue;
    a = 0x01B932u + off - 1u;
    for (n = 0; n < 16 && !(bus_read8(a + 8u * (uint32_t)n) == 0xFF && bus_read8(a + 8u * (uint32_t)n + 1u) == 0xFF); n++) {
      const uint8_t t = bus_read8(a + 8u * (uint32_t)n + 5u); int k;
      if (!t && room != 784) continue;   /* v20: type 0 = Miro as in Mir Tower (Mir the wizard is 124): room 0 has a type-0 record without behaviour (wrong colours, never attacks), Mir Tower 758..783 hold his vanishing apparitions; the template is his record in room 784; he has 0 HP there too, so the editor never lets him fight */
      if (!lk_fo_has[t]) { for (k = 0; k < 8; k++) lk_fo_tpl[t][k] = bus_read8(a + 8u * (uint32_t)n + (uint32_t)k); lk_fo_has[t] = 1; lk_fo_troom[t] = (int16_t)room; } }
    if (n > lk_fo_dlen) { lk_fo_dlen = n; lk_fo_donor = room; lk_fo_dadr = a; } }
  for (n = 125; n <= 127; n++) if (!lk_fo_has[n]) { static const uint8_t hr[8] = { 0x00, 0x40, 0x81, 0x00, 0x03, 0x00, 0x01, 0x7F };   /* v38: behaviour 895 (byte 4 bits 0-1 = 3, byte 7 = $7F) = the script "2B 00" = EB_LoadSpecialAI (as spectre_purple): the Harpy AI starts (EnemyAI_Harpy1 sets its state $10); behaviour 1 (the Spectre's usual) only wandered, the AI stayed in its idle state 0 (user: 'very passive') */   /* v35 (2026-12-18, user: 'mach gleich mal die Harpy'): the HARPY 1..3 (types 125..127, 'bird' in landstalker-lib) is never placed in the original, but the ROM holds all it needs: AI (EnemyAI_Harpy1..3, by type), stats (EnemyStats $01B0xx: 12 / 15 / 17 HP), colours (SpritePaletteLUT 52..54), graphics 18. Its record: the Spectre's (type 149, the AI list's neighbour: fightable, speed 1, z 1, behaviour 1), palette field 1, own type; troom -1 = colours straight from the LUT */
    int k; for (k = 0; k < 8; k++) lk_fo_tpl[n][k] = hr[k]; lk_fo_tpl[n][5] = (uint8_t)n; { const char *hb = getenv("LANDSTALKER_HARPY_BEH"); if (hb && *hb) { const int b = atoi(hb) & 0x3FF; lk_fo_tpl[n][4] = (uint8_t)((lk_fo_tpl[n][4] & 0xFC) | (b >> 8)); lk_fo_tpl[n][7] = (uint8_t)b; } }   /* test aid: another behaviour id for the made Harpy record (1 = the v35 record) */ lk_fo_has[n] = 1; lk_fo_troom[n] = -1; }
  printf("ownfoe: donor room %d (%d records at $%06X)\n", lk_fo_donor, lk_fo_dlen, (unsigned)lk_fo_dadr); fflush(stdout);
}
static int lk_fo_w(uint32_t a) { return (bus_read8(a) << 8) | bus_read8(a + 1u); }
static void lk_fo_lutpal(int t, uint16_t *p);
static void lk_fo_mkpal(int t, uint16_t *p) {   /* v2: the 16 colours type t shows at its first placement in the original (MD colour words) */
  const int room = lk_fo_troom[t], pf = lk_fo_tpl[t][1] >> 6; int i;
  if (room < 0) { lk_fo_lutpal(t, p); return; }   /* v35: a type never placed in the original (Harpy): its own LUT colours */
  memset(p, 0, 16 * sizeof *p); p[1] = 0x0CCC;
  if (pf == 0) { const uint32_t tab = ((uint32_t)lk_fo_w(0xA0A00u) << 16) | (uint32_t)lk_fo_w(0xA0A02u), pb = 0x11C926u + 26u * bus_read8(tab + 8u * (uint32_t)room + 5u);
    for (i = 0; i < 13; i++) p[2 + i] = (uint16_t)lk_fo_w(pb + 2u * (uint32_t)i); return; }
  if (pf == 3) for (i = 0; i < 5; i++) p[10 + i] = (uint16_t)lk_fo_w(0x903Cu + 2u * (uint32_t)i);
  { const uint32_t off = (uint32_t)lk_fo_w(0x01B090u + 2u * (uint32_t)room), a = 0x01B932u + off - 1u; int n;
    for (n = 0; n < 16 && off && lk_fo_w(a + 8u * (uint32_t)n) != 0xFFFF; n++) {
      const int f = bus_read8(a + 8u * (uint32_t)n + 1u) >> 6, ty = bus_read8(a + 8u * (uint32_t)n + 5u); uint32_t l = 0x1A453Au;
      if (f != pf) continue;
      for (; bus_read8(l) != 0xFF; l += 2u) { int v; if (bus_read8(l) != ty) continue; v = bus_read8(l + 1u);
        if (v & 0x80) { if (pf == 1) for (i = 0; i < 7; i++) p[8 + i] = (uint16_t)lk_fo_w(0x1A4BA0u + 14u * (uint32_t)(v & 0x7F) + 2u * (uint32_t)i); }
        else for (i = 0; i < 6; i++) p[2 + i] = (uint16_t)lk_fo_w(0x1A47E0u + 12u * (uint32_t)(v & 0x7F) + 2u * (uint32_t)i); } } }
}
static void lk_fo_lutpal(int t, uint16_t *p) {   /* v10: the colours of type t straight from SpritePaletteLUT (lo 2..7, hi 8..14): for the sparkle stars (type 161, never placed in a room) */
  uint32_t l = 0x1A453Au; int i; memset(p, 0, 16 * sizeof *p); p[1] = 0x0CCC;
  for (; bus_read8(l) != 0xFF; l += 2u) { int v; if (bus_read8(l) != t) continue; v = bus_read8(l + 1u);
    if (v & 0x80) for (i = 0; i < 7; i++) p[8 + i] = (uint16_t)lk_fo_w(0x1A4BA0u + 14u * (uint32_t)(v & 0x7F) + 2u * (uint32_t)i);
    else for (i = 0; i < 6; i++) p[2 + i] = (uint16_t)lk_fo_w(0x1A47E0u + 12u * (uint32_t)(v & 0x7F) + 2u * (uint32_t)i); }
}
static void lk_fo_sparkpal(void) { int q; for (q = 0; q < lk_fo_pn && lk_fo_ptype[q] != 161; q++) ; if (q == lk_fo_pn && lk_fo_pn < LK_FO_NPAL) { lk_fo_ptype[lk_fo_pn] = 161; lk_fo_lutpal(161, lk_fo_ppal[lk_fo_pn]); lk_fo_pn++; } }
static int lk_fo_dbg = -1;
int lk_fo_pal_for(int room, int type) {   /* v2, vdp_render.c: 1.. = own colour table of this enemy type in this own room, 0 = the game's colours */
  int k; if (lk_fo_dbg < 0) lk_fo_dbg = getenv("LANDSTALKER_OWNFOE_LOG") != NULL;   /* test aid: the own colour tables and the renderer's asks */
  if (lk_fo_dbg) { static long last; if (platform_frame_number() != last && platform_frame_number() % 60 == 0) { last = platform_frame_number(); printf("ownfoe: frame %ld asks room %d type %d (table room %d, %d types)\n", last, room, type, lk_fo_proom, lk_fo_pn); fflush(stdout); } }
  if (room != lk_fo_proom || room < 816) return 0;
  for (k = 0; k < lk_fo_pn; k++) if (lk_fo_ptype[k] == (uint8_t)type) return k + 1;
  return 0;
}
const uint16_t *lk_fo_palp(int k) { return (k >= 1 && k <= LK_FO_NPAL) ? lk_fo_ppal[k - 1] : lk_fo_ppal[0]; }
int lk_fo_bodyx(int attr) {   /* v21, vdp_render.c (user 2026-12-16: black sprites / stripes with 20 Miros): a sprite table entry no figure piece accounts for (the renderer's 'extras', drawn from the game's VRAM) that is the BODY of one of our fighting enemies = its slot cache +4 attribute (palette + tile base, written by the game when it builds the table): our renderer draws that body from the ROM already; the VRAM tiles / palette of enemies loaded in batches are stale (Miro 2: $A3FC = line 1, tile $3FC: a black blob) -> skip it. Own rooms with fighting enemies only (original rooms unchanged) */
  const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); int i;
  if (rm < 816 || rm != lk_fo_proom) return 0;
  for (i = 1; i < 16; i++) { const uint32_t b = 0xFF5400u + 128u * (uint32_t)i; int ca, t;
    if (bus_read8(b) & 0x80) break;
    t = bus_read8(b + 0x3Bu); { int q, ours = 0; for (q = 0; q < lk_fo_pn; q++) ours |= lk_fo_ptype[q] == (uint8_t)t; if (!ours && !(t < 256 && lk_fo_has[t] && (bus_read8(b + 0x0Cu) & 0x80))) continue; }   /* (our types: own colour table, or a live enemy Flags2 bit 7) */
    ca = (bus_read8(0xFF1400u + 64u * (uint32_t)i + 4u) << 8) | bus_read8(0xFF1400u + 64u * (uint32_t)i + 5u);
    if (((ca ^ attr) & 0x6000) == 0 && (attr & 0x7FF) >= (ca & 0x7FF) && (attr & 0x7FF) < (ca & 0x7FF) + 64) { if (lk_fo_dbg > 0) { static long lf; if (platform_frame_number() - lf >= 60) { lf = platform_frame_number(); printf("ownfoe: frame %ld sprite table extra %04X = body of slot %d (cache %04X): skipped\n", platform_frame_number(), attr, i, ca); fflush(stdout); } } return 1; } }
  return 0;
}
static int lk_fo_hold, lk_fo_trm = -1, lk_fo_trn, lk_fo_tfired; static int16_t lk_fo_tr[16][5], lk_fo_trsw[16];   /* v28 trigger areas (room file "triggers"): hold = a 'fight' area not stepped on yet: no wave comes, the gates wait, the room cannot count as cleared */
static uint8_t lk_fo_wnr[16];   /* v19: wave number per loaded record (0 = from the start) */
static int lk_fo_wroom = -1, lk_fo_nr, lk_fo_pend; static uint8_t lk_fo_st[16], lk_fo_ty[16], lk_fo_sl[16], lk_fo_snap[16][128];   /* (v12: lk_fo_sl = the slot record j sits in now; lk_fo_pend = defeats still owed a wave) */   /* v3: per loaded record (slot j + 1): 0 fighting, 1 waiting (wave), 2 defeated; its type; a waiting one's fresh slot */
static gen_func_t lk_fo_o_loop; static int lk_fo_wnew;
static int lk_fo_bn, lk_fo_tick; static int16_t lk_fo_bl[16][3];   /* v9: blinking newcomers: page (-1 = no pages), slot, steps left */
static void lk_fo_blink_add(int p, int k) { if (lk_fo_bn < 16) { lk_fo_bl[lk_fo_bn][0] = (int16_t)p; lk_fo_bl[lk_fo_bn][1] = (int16_t)k; lk_fo_bl[lk_fo_bn][2] = 18; lk_fo_bn++; } }
static uint8_t *lk_fo_pagebyte(int p, int k, int off);
static void lk_fo_blink_step(void) {   /* v9: once per game loop step: the newcomers blink (Flags2 +0C bit 6, as the game's own hurt blink), visible again at the end */
  int i; lk_fo_tick++;
  for (i = 0; i < lk_fo_bn; i++) { const int p = lk_fo_bl[i][0], k = lk_fo_bl[i][1]; uint8_t *pb = p >= 0 ? lk_fo_pagebyte(p, k, 0x0C) : NULL; const uint32_t a = 0xFF5480u + 128u * (uint32_t)k + 0x0Cu; int v = pb ? *pb : bus_read8(a);
    lk_fo_bl[i][2]--; v = (lk_fo_bl[i][2] > 0 && ((lk_fo_tick / 3) & 1)) ? (v | 0x40) : (v & ~0x40);
    if (pb) *pb = (uint8_t)v; else bus_write8(a, (uint8_t)v);
    if (lk_fo_bl[i][2] <= 0) { lk_fo_bl[i][0] = lk_fo_bl[lk_fo_bn - 1][0]; lk_fo_bl[i][1] = lk_fo_bl[lk_fo_bn - 1][1]; lk_fo_bl[i][2] = lk_fo_bl[lk_fo_bn - 1][2]; lk_fo_bn--; i--; } }
}
static int lk_fo_gone(int j) {   /* v3: the fighting enemy of record j is defeated (v12: in its current slot lk_fo_sl) */
  const uint32_t a = 0xFF5480u + 0x80u * (uint32_t)lk_fo_sl[j];
  return (bus_read8(a + 8u) & 1) || bus_read8(a) == 0x7F || bus_read8(a + 0x3Bu) != lk_fo_ty[j];
}
#define LK_FO_SPN 40   /* v10: steps of the sparkle before the enemy comes */
static int lk_fo_sn; static int16_t lk_fo_sq[16][6];   /* v10: sparkles: world centre x, y, z, steps done, kind (0 small room wave index, 1 page pool index), index */
static uint8_t lk_fo_sbase[16][128];   /* the enemy's slot bytes (the virtual sparkle entities are built from them) */
static int lk_fo_sroom = -1;
static void lk_fo_spark_add(const uint8_t *e, int kind, int idx, int room) {
  if (lk_fo_sn >= 16) return; lk_fo_sroom = room;
  lk_fo_sq[lk_fo_sn][0] = (int16_t)(e[0] * 16 + e[2]); lk_fo_sq[lk_fo_sn][1] = (int16_t)(e[1] * 16 + e[3]);   /* (from the cell + sub cell: the centre words of a kept slot can still be 0) */ lk_fo_sq[lk_fo_sn][2] = (int16_t)((e[0x12] << 8) | e[0x13]);
  lk_fo_sq[lk_fo_sn][3] = 0; lk_fo_sq[lk_fo_sn][4] = (int16_t)kind; lk_fo_sq[lk_fo_sn][5] = (int16_t)idx; memcpy(lk_fo_sbase[lk_fo_sn], e, 128); lk_fo_sn++; (void)lk_fo_sparkpal;   /* (v13: no colour table for the v10 sprite stars any more: the sparkle is a particle effect since v11) */
}
static int16_t lk_fo_fin[16][3]; static int lk_fo_nfin;   /* v11: places where a waiting enemy just came (the burst) */
int lk_fo_sparkq(int room, int i, int *x, int *y, int *z, int *t) {   /* v11, vdp_render.c: the i-th gathering sparkle: world place + steps done (of 40) */
  if (room != lk_fo_sroom || i < 0 || i >= lk_fo_sn) return 0;
  *x = lk_fo_sq[i][0]; *y = lk_fo_sq[i][1]; *z = lk_fo_sq[i][2]; *t = lk_fo_sq[i][3];
  if (lk_fo_dbg > 0 && *t % 10 == 1) { printf("ownfoe: sparkle %d at world %d,%d,%d step %d\n", i, *x, *y, *z, *t); fflush(stdout); }
  return 1;
}
int lk_fo_finpop(int room, int *x, int *y, int *z) {   /* v11, vdp_render.c: one 'it came' event (the burst), 0 = none */
  if (!lk_fo_nfin) return 0; lk_fo_nfin--; if (room != lk_fo_sroom) return 0;
  *x = lk_fo_fin[lk_fo_nfin][0]; *y = lk_fo_fin[lk_fo_nfin][1]; *z = lk_fo_fin[lk_fo_nfin][2]; return 1;
}
static void lk_fo_spark_del2(int s);
static void lk_fo_spark_del(int s) { if (s >= 0 && s < lk_fo_sn && lk_fo_nfin < 16) { lk_fo_fin[lk_fo_nfin][0] = lk_fo_sq[s][0]; lk_fo_fin[lk_fo_nfin][1] = lk_fo_sq[s][1]; lk_fo_fin[lk_fo_nfin][2] = lk_fo_sq[s][2]; lk_fo_nfin++; }
  lk_fo_spark_del2(s); }
static void lk_fo_spark_del2(int s) { if (s < 0 || s >= lk_fo_sn) return; lk_fo_sn--; if (s != lk_fo_sn) { memcpy(lk_fo_sq[s], lk_fo_sq[lk_fo_sn], sizeof lk_fo_sq[0]); memcpy(lk_fo_sbase[s], lk_fo_sbase[lk_fo_sn], 128); } }
int lk_fo_sparks(int room, int i, uint8_t *ent) {   /* v10, vdp_render.c: the i-th sparkle star now (6 per waiting enemy): a virtual entity = the enemy's bytes with graphic 104, its animation frame, its place */
  int s, j, t, f, dx, dy, x, y, z; double an, r;
  if (room != lk_fo_sroom || i < 0) return 0; s = i / 6; j = i % 6; if (s >= lk_fo_sn) return 0;
  t = lk_fo_sq[s][3]; an = (j * 60.0 + t * 9.0) * 3.14159265 / 180.0; r = 28.0 * (1.0 - (double)t / LK_FO_SPN) + 3.0;
  dx = (int)(r * __builtin_cos(an)); dy = (int)(r * __builtin_sin(an)); f = ((t / 3) + j) & 3;
  memcpy(ent, lk_fo_sbase[s], 128);
  x = lk_fo_sq[s][0] + dx; y = lk_fo_sq[s][1] + dy; z = lk_fo_sq[s][2] + 10 + (int)(10.0 * (double)t / LK_FO_SPN) + ((j & 1) ? 6 : 0);
  ent[0x14] = (uint8_t)(x >> 8); ent[0x15] = (uint8_t)x; ent[0x16] = (uint8_t)(y >> 8); ent[0x17] = (uint8_t)y; ent[0x12] = (uint8_t)(z >> 8); ent[0x13] = (uint8_t)z;
  ent[0x0B] = 104; ent[0x24] = 0; ent[0x25] = 0; ent[0x26] = 0; ent[0x27] = (uint8_t)(4 * f); ent[0x3B] = 161; ent[0x08] &= (uint8_t)~1; ent[0x0C] &= (uint8_t)~0x40; ent[0x06] &= (uint8_t)~0x18;
  ent[0x0E] = 0; ent[0x0F] = 1; ent[0x10] = 0; ent[0x11] = 1;   /* (a non-zero screen position: lk_o_entload skips 0,0; the renderer places it by the world position) */
  return 1;
}
static int lk_fo_occupied(const uint8_t *e);   /* v23 (below) */
static int lk_fo_relocate(uint8_t *e);   /* v25 (below) */
static void lk_fo_step(void) {   /* v3: once per game loop step in the room the waves belong to */
  int j, w, free = 0; const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205);
  if (rm != lk_fo_wroom) return;
  if (lk_fo_wnew) { lk_fo_wnew = 0; for (j = 0; j < lk_fo_nr; j++) if (lk_fo_st[j] == 1) {   /* first step in the room: keep each wave's slot as the finished load left it, then hide it (HideSprite's marks) */
      const uint32_t a = 0xFF5480u + 0x80u * (uint32_t)j; int k; for (k = 0; k < 128; k++) lk_fo_snap[j][k] = bus_read8(a + (uint32_t)k); lk_fo_snap[j][0x0C] &= (uint8_t)~0x40; }
    for (j = 0; j < lk_fo_nr; j++) if (lk_fo_st[j] == 1) { bus_write8(0xFF5480u + 0x80u * (uint32_t)j, 0xFF); break; }   /* the entity list ends before the first waiting wave: the game does not know the waiting ones at all */
    return; }
  for (j = 0; j < lk_fo_nr; j++) if (lk_fo_st[j] == 0 && lk_fo_gone(j)) { lk_fo_st[j] = 2; free++; }
  { static long tf = -2; if (tf == -2) { const char *e = getenv("LANDSTALKER_OWNFOE_WAVETEST"); tf = e ? atol(e) : -1; }   /* test aid: from this frame on every waiting wave comes as if an enemy had been defeated (pictures of the appear effect without fighting) */
    if (tf >= 0 && platform_frame_number() >= tf) free = 99; }
  { int fighting = 0, sparkling = 0, nextw = 99;   /* v19: the next WAVE comes whole when nothing fights or sparkles any more (test aid WAVETEST: at once) */
    for (w = 0; w < lk_fo_nr; w++) { fighting += lk_fo_st[w] == 0; sparkling += lk_fo_st[w] == 3; if (lk_fo_st[w] == 1 && lk_fo_wnr[w] < nextw) nextw = lk_fo_wnr[w]; }
    if (!lk_fo_hold && (free >= 99 || (!fighting && !sparkling)) && nextw < 99) for (w = 0; w < lk_fo_nr && lk_fo_sn < 16; w++) if (lk_fo_st[w] == 1 && lk_fo_wnr[w] == nextw) { lk_fo_st[w] = 3; lk_fo_spark_add(lk_fo_snap[w], 0, w, rm); }   /* v10: it sparkles first (state 3) */
    if (lk_fo_dbg > 0 && !lk_fo_hold && nextw < 99 && (free >= 99 || (!fighting && !sparkling))) { printf("ownfoe: frame %ld wave %d comes\n", platform_frame_number(), nextw); fflush(stdout); } }
  for (j = 0; j < lk_fo_sn; j++) if (lk_fo_sq[j][4] == 0 && ++lk_fo_sq[j][3] >= LK_FO_SPN) {   /* the sparkle is over: the enemy comes (its kept slot back) */
    int k, sl = -1, last = 0, q; uint32_t a;
    w = lk_fo_sq[j][5]; if (w < 0 || w >= lk_fo_nr || lk_fo_st[w] != 3) { lk_fo_spark_del2(j); j--; continue; }
    if (lk_fo_occupied(lk_fo_snap[w])) { const int ox = lk_fo_snap[w][0], oy = lk_fo_snap[w][1];   /* v23: its cell is taken: it keeps sparkling (v25: at most half a second, then it moves to a free cell) */
      if (lk_fo_sq[j][3] < LK_FO_SPN + 30 || !lk_fo_relocate(lk_fo_snap[w])) continue;
      lk_fo_sq[j][0] = (int16_t)(lk_fo_sq[j][0] + 16 * (lk_fo_snap[w][0] - ox)); lk_fo_sq[j][1] = (int16_t)(lk_fo_sq[j][1] + 16 * (lk_fo_snap[w][1] - oy)); }
    for (k = 0; k < 14 && sl < 0; k++) { const uint32_t b = 0xFF5480u + 0x80u * (uint32_t)k; int ours = 0;   /* v12: a FREE slot by the game's own rule (the list end, or a hidden one no live enemy of ours holds): projectiles / rocks may sit in the wave's old slot */
      for (q = 0; q < lk_fo_nr; q++) if (lk_fo_st[q] == 0 && lk_fo_sl[q] == k) ours = 1;
      if (bus_read8(b) & 0x80) { sl = k; last = 1; } else if (bus_read8(b) == 0x7F && (bus_read8(b + 8u) & 1) && !ours) sl = k; }
    if (sl < 0) { lk_fo_sq[j][3] = LK_FO_SPN; continue; }   /* (no free slot yet: it keeps sparkling) */
    lk_fo_spark_del(j); j--; a = 0xFF5480u + 0x80u * (uint32_t)sl;
    for (k = 0; k < 128; k++) bus_write8(a + (uint32_t)k, lk_fo_snap[w][k]);
    lk_fo_st[w] = 0; lk_fo_sl[w] = (uint8_t)sl; lk_fo_blink_add(-1, sl);   /* v9 */
    if (last && sl + 1 < 15) bus_write8(a + 0x80u, 0xFF);   /* it took the list end: the end moves behind it */
    if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld wave enemy %d (type %d) comes\n", platform_frame_number(), w, lk_fo_ty[w]); fflush(stdout); } }
}
static void lk_fo_lockstep(void);   /* v14 (below the page state) */
static const int lk_fo_ox[4] = { 0, 1, 0, -1 }, lk_fo_oy[4] = { -1, 0, 1, 0 };   /* v39: one cell OUT of the room per exit direction NE / SE / SW / NW (key doors: the door + its block stand there, on the edge line as the original) */
static void lk_fo_turnstep(void);   /* v23 (below) */
static void lk_fo_trigstep(void);   /* v28 (below) */
static int lk_fo_pitgo, lk_fo_frm = -1, lk_fo_fx, lk_fo_fy, lk_fo_fsx, lk_fo_fsy, lk_fo_fz; static gen_func_t lk_fo_o_pit;   /* v41: a pit fall waiting for the next step; the last firm cell of this room */
static void lk_fo_h_pit(void) { const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205);   /* v41 HandleFloorPit $00634A */
  if (lk_or_get(rm) && bus_read16(0xFF12DAu) == 0xFFFF && ((bus_read8(0xFF5422u) & 15) << 4) == (int)bus_read16(0xFF5412u) && lk_fo_frm == rm) { lk_fo_pitgo = 1; return; }   /* on the pit floor, no room below: back to the last firm cell (next step, from the game loop) */
  lk_fo_o_pit(); }
static void lk_fo_pitstep(void) { const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205);   /* v41: once per game loop step in own rooms */
  static int lastrm = -1;
  if (!lk_or_get(rm)) { lk_fo_frm = -1; lk_fo_pitgo = 0; lastrm = rm; return; }
  if (rm != lastrm) { int x0 = bus_read8(0xFF5400u), y0 = bus_read8(0xFF5401u), r2, bx = -1, by = -1; lastrm = rm;   /* first step in an own room (user 2026-12-19: rooms above / below of other sizes): Nigel landed on no floor (a wall / hole / pit cell, e.g. after a fall into a smaller room) -> the nearest free floor cell */
    { const uint16_t w0 = (x0 < 74 && y0 < 74) ? (uint16_t)lk_fo_w(0xFFD192u + 2u * (uint32_t)(y0 * 74 + x0)) : 0x4000;
      if ((w0 & 0x4000) || (w0 & 0x3F) == 0x07) { for (r2 = 1; r2 < 40 && bx < 0; r2++) { int dx, dy; for (dy = -r2; dy <= r2 && bx < 0; dy++) for (dx = -r2; dx <= r2 && bx < 0; dx++) { const int x = x0 + dx, y = y0 + dy; uint16_t w; if ((dx != -r2 && dx != r2 && dy != -r2 && dy != r2) || x < 0 || y < 0 || x >= 74 || y >= 74) continue;
            w = (uint16_t)lk_fo_w(0xFFD192u + 2u * (uint32_t)(y * 74 + x)); if (!(w & 0x4000) && (w & 0x3F) != 0x07) { bx = x; by = y; } } }
        if (bx >= 0) { M68kContext sv = g_m68k; const uint32_t sa = g_m68k.a[1]; bus_write8(0xFF5400u, (uint8_t)bx); bus_write8(0xFF5401u, (uint8_t)by); bus_write8(0xFF5402u, 8); bus_write8(0xFF5403u, 8);
          g_m68k.a[1] = 0xFF5400u; func_table_jsr(0x01038Eu, 0x0016ECu); g_m68k.a[1] = sa; g_m68k = sv; printf("ownfoe: frame %ld room %d: Nigel arrived on no floor at %d,%d -> moved to %d,%d\n", platform_frame_number(), rm, x0, y0, bx, by); fflush(stdout); } } } }
  if (lk_fo_pitgo) { M68kContext sv = g_m68k; int hp = (int)bus_read16(0xFF543Eu); lk_fo_pitgo = 0;
    bus_write8(0xFF5400u, (uint8_t)lk_fo_fx); bus_write8(0xFF5401u, (uint8_t)lk_fo_fy); bus_write8(0xFF5402u, 8); bus_write8(0xFF5403u, 8);   /* (the middle of that cell, not its edge he walked off from) */ bus_write16(0xFF5412u, (uint16_t)lk_fo_fz);
    hp -= 0x100; if (hp < 1) hp = 1; bus_write16(0xFF543Eu, (uint16_t)hp);
    printf("ownfoe: frame %ld room %d: fell into a pit -> back on %d,%d (health %d)\n", platform_frame_number(), rm, lk_fo_fx, lk_fo_fy, hp); fflush(stdout);
    { const uint32_t sa = g_m68k.a[1]; g_m68k.a[1] = 0xFF5400u; func_table_jsr(0x01038Eu, 0x0016ECu); g_m68k.a[1] = sa; }   /* sub_1038E: centre, hit box, height map offset from the new cell (no room reload: the enemies / waves of the room stay as they are) */
    bus_write8(0xFF5440u, (uint8_t)lk_fo_fx); bus_write8(0xFF5441u, (uint8_t)lk_fo_fy);
    g_m68k = sv; return; }
  if (lk_fo_frm != rm) lk_fo_frm = -1;
  if (((bus_read8(0xFF5422u) & 15) << 4) == (int)bus_read16(0xFF5412u) && (bus_read8(0xFF5423u) & 0x3F) != 0x07 && (int16_t)bus_read16(0xFF5430u) < 0) {   /* on firm ground, not riding */
    lk_fo_frm = rm; lk_fo_fx = bus_read8(0xFF5400u); lk_fo_fy = bus_read8(0xFF5401u); lk_fo_fsx = bus_read8(0xFF5402u); lk_fo_fsy = bus_read8(0xFF5403u); lk_fo_fz = (int)bus_read16(0xFF5412u); } }
static void lk_fo_h_loop(void) { lk_fo_pitstep(); lk_fo_o_loop(); lk_fo_trigstep(); lk_fo_step(); lk_fo_lockstep(); lk_fo_turnstep(); if (((bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205)) == lk_fo_wroom) lk_fo_blink_step(); }
#define LK_FO_PG 12   /* v4: enemies per page (3 slots stay free for projectiles / the charged shot) */
#define LK_FO_MAXP 8   /* (v19: 6 for 72 enemies + 2 for waves; money bags of the dead keep their slots) */
static int lk_fo_np, lk_fo_res, lk_fo_proom2 = -1, lk_fo_home; static uint8_t lk_fo_page[LK_FO_MAXP][15 * 128], lk_fo_pcache[LK_FO_MAXP][15 * 64];   /* v4: page = slots 1..15 + their $FF1400 part */
static int lk_fo_inf, lk_fo_lootreq = -1; static long lk_fo_lootf; static gen_func_t lk_fo_o_wvb, lk_fo_o_loot;   /* v34: lk_fo_inf = an enemy group runs time-free (lk_fo_callf) */
static void lk_fo_pcopy(int p, int out) {   /* v4: slots 1..15 (+ cache) <-> page p (out = 1: slots -> page) */
  int i;
  for (i = 0; i < 15 * 128; i++) { if (out) lk_fo_page[p][i] = bus_read8(0xFF5480u + (uint32_t)i); else bus_write8(0xFF5480u + (uint32_t)i, lk_fo_page[p][i]); }
  for (i = 0; i < 15 * 64; i++) { if (out) lk_fo_pcache[p][i] = bus_read8(0xFF1440u + (uint32_t)i); else bus_write8(0xFF1440u + (uint32_t)i, lk_fo_pcache[p][i]); }
}
static void lk_fo_swap(int p) { if (p == lk_fo_res || p < 0 || p >= lk_fo_np) return; lk_fo_pcopy(lk_fo_res, 1); lk_fo_pcopy(p, 0); lk_fo_res = p; }
static int lk_fo_wn;   /* (v5, below) */
static int lk_fo_pon(void) { return (lk_fo_np > 1 || (lk_fo_np == 1 && lk_fo_wn > 0)) && ((bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205)) == lk_fo_proom2; }
int lk_fo_midswap(void) {   /* v22, patch_ownvb.py's VBlank snapshot (user 2026-12-16: 'whole big parts flash for a moment' with 27 enemies): when the game's pass runs past the frame (heavy charged swing over all pages), VBlank can come while ANOTHER page sits in the slots: the snapshot then shows that page's visible list (only Nigel, or enemies without him) for one frame -> keep the previous snapshot instead */
  const int m = lk_fo_np > 0 && lk_fo_res != lk_fo_home && lk_fo_pon();
  return m; }
static void lk_fo_vbshot(void);   /* (below) */
int lk_fo_vbskip(int ready) {   /* v22: the original's VBlank handler sends the new sprite table only when the pass is DONE (WaitUntilVBlank set g_InterruptFlags $FF0F8B bit 7); a lag frame shows the old picture. Our snapshot was taken every VBlank, so with many enemies (the pass runs past the frame) it caught half-built states: a visible list with only Nigel, or enemies without him, for one frame each (user: 'big parts flash'). Own rooms with fighting enemies: no snapshot in a lag frame (the previous one stays) */
  const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); static int lg = -1; int skip;
  if (rm < 816 || rm != lk_fo_proom) return 0;
  skip = !ready || lk_fo_midswap(); if (lg < 0) lg = getenv("LANDSTALKER_OWNFOE_LOG") != NULL;
  if (skip && lg) { static long n; if (++n % 50 == 1) { printf("ownfoe: frame %ld lag frame (pass not done at VBlank): previous snapshot kept (%ld so far)\n", platform_frame_number(), n); fflush(stdout); } }
  if (!skip) lk_fo_vbshot();
  return skip; }
int lk_fo_ramscroll(void) { const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); return rm >= 816 && rm == lk_fo_proom; }   /* v24 (user 2026-12-17: 'flashes while walking through the Miros'): with many big enemies the game's sprite tile uploads overrun into the VDP's hscroll table (seen: $DEAD / $DDED = Miro pixels) and lag frames keep that for frames = the whole view jumps; own rooms with fighting enemies take the scroll from the game's own variables ($FF0100 / $FF0500 of the snapshot) instead of the VRAM mirror */
static int lk_fo_islift(int t);   /* v31 (below) */
static int lk_fo_pickhome(void) {   /* v4: the page whose live enemy (Flags2 bit 7) is nearest to Nigel */
  const int px = bus_read8(0xFF5400), py = bus_read8(0xFF5401); int p, i, best = 1 << 30, bp = lk_fo_res;
  if ((bus_read8(0xFF120Cu) << 8 | bus_read8(0xFF120Du)) != 0) return lk_fo_res;
  if (lk_fo_lootreq >= 0 && lk_fo_lootreq < lk_fo_np && platform_frame_number() - lk_fo_lootf < 20) return lk_fo_lootreq;   /* v34: loot next to Nigel (lk_fo_h_loot) */   /* v31: Nigel carries something (g_CarriedEntity $FF120C): its page stays in the slots (swapped out, the carried thing would be left in the page memory) */
  for (p = 0; p < lk_fo_np; p++) for (i = 0; i < 15; i++) {
    const uint8_t *e = p == lk_fo_res ? NULL : lk_fo_page[p] + 128 * i; int x, y, f2, d;
    x = e ? e[0] : bus_read8(0xFF5480u + 128u * (uint32_t)i); if (x & 0x80) break;
    y = e ? e[1] : bus_read8(0xFF5481u + 128u * (uint32_t)i); f2 = e ? e[0x0C] : bus_read8(0xFF548Cu + 128u * (uint32_t)i);
    if (!(f2 & 0x80) || x == 0x7F) continue;
    d = (x - px) * (x - px) + (y - py) * (y - py); if (d < best) { best = d; bp = p; } }
  for (p = 0; p < lk_fo_np; p++) for (i = 0; i < 15; i++) {   /* v17 (bug test of chests): Nigel next to a chest (at most 2 cells) -> its page goes into the slots, else CheckOpenChest $007052 (slots only) never finds it */
    const uint8_t *e = p == lk_fo_res ? NULL : lk_fo_page[p] + 128 * i; const int x = e ? e[0] : bus_read8(0xFF5480u + 128u * (uint32_t)i); int y, t, f1;
    if (x & 0x80) break; y = e ? e[1] : bus_read8(0xFF5481u + 128u * (uint32_t)i); t = e ? e[0x3B] : bus_read8(0xFF54BBu + 128u * (uint32_t)i); f1 = e ? e[8] : bus_read8(0xFF5488u + 128u * (uint32_t)i);
    if ((t == 18 || t == 84 || t == 85 || lk_fo_islift(t)) && x != 0x7F && !(f1 & 1) && abs(x - px) <= 2 && abs(y - py) <= 2) return p; }   /* (v31: + crates / vases: Nigel picks them up from the slots only) */   /* (v29 bug test: floor switches too - in another page Nigel walked over it, no SpriteUnderneath link) */
  return bp;
}
static int lk_fo_end(void) { int i; for (i = 0; i < 15; i++) if (bus_read8(0xFF5480u + 128u * (uint32_t)i) & 0x80) return i; return 15; }
static uint16_t lk_fo_pt[LK_FO_MAXP][15];   /* v5: type + 1 of OUR fighting enemy in page slot k (0 = none / defeated; v20: + 1, type 0 = Miro was taken for 'none') */
static uint8_t lk_fo_wv[72][128], lk_fo_wc[72][64], lk_fo_wt[72]; static int lk_fo_wnext; static uint8_t lk_fo_wno[72], lk_fo_wst[72];   /* v19: pool entry's wave number; state 0 waiting, 1 called, 2 sparkling / in */   /* v5: waves of a room with pages: loaded, waiting */
static uint32_t lk_fo_ba[288]; static uint16_t lk_fo_bv[288]; static int lk_fo_nb;   /* v5: height map words raised for the other pages (restored after) */
static uint8_t *lk_fo_ent(int p, int k, uint8_t *tmp) {   /* v5: page p slot k: the slot itself (page in the slots) or the page copy */
  int q; if (p != lk_fo_res) return lk_fo_page[p] + 128 * k;
  for (q = 0; q < 128; q++) tmp[q] = bus_read8(0xFF5480u + 128u * (uint32_t)k + (uint32_t)q); return tmp;
}
static void lk_fo_block(void) {   /* v5: the live enemies of the pages NOT in the slots become obstacles (cell raised by 2 + blocked $4000) for the page / Nigel moving now */
  int p, k; static int nob = -1; lk_fo_nb = 0; if (nob < 0) nob = getenv("LANDSTALKER_OWNFOE_NOBLOCK") != NULL;   /* test aid: no obstacles between pages (before / after) */
  if (nob) return;
  for (p = 0; p < lk_fo_np; p++) { if (p == lk_fo_res) continue;
    for (k = 0; k < 15 && !(lk_fo_page[p][128 * k] & 0x80); k++) { const uint8_t *e = lk_fo_page[p] + 128 * k; int cx, cy, x0, x1, y0, y1, xx, yy;
      if (e[0] == 0x7F || (e[8] & 1) || !(e[0x0C] & 0x80) || e[0] >= 74 || e[1] >= 74) continue;
      cx = e[0] * 16 + e[2]; cy = e[1] * 16 + e[3]; x0 = (cx - 7) >> 4; x1 = (cx + 7) >> 4; y0 = (cy - 7) >> 4; y1 = (cy + 7) >> 4;   /* every cell its 16 x 16 box touches (it may stand between cells) */
      for (yy = y0; yy <= y1; yy++) for (xx = x0; xx <= x1; xx++) { uint32_t a; uint16_t w; int h, q, dup = 0;
        if (xx < 0 || yy < 0 || xx >= 74 || yy >= 74 || lk_fo_nb >= 288) continue;
        a = 0xFFD192u + 2u * (uint32_t)(yy * 74 + xx); for (q = 0; q < lk_fo_nb; q++) if (lk_fo_ba[q] == a) dup = 1; if (dup) continue;
        w = (uint16_t)((bus_read8(a) << 8) | bus_read8(a + 1u)); lk_fo_ba[lk_fo_nb] = a; lk_fo_bv[lk_fo_nb++] = w; h = ((w >> 8) & 15) + 2; if (h > 15) h = 15;
        w = (uint16_t)((w & ~0x0F00) | 0x4000 | (h << 8)); bus_write8(a, (uint8_t)(w >> 8)); bus_write8(a + 1u, (uint8_t)w); } } }
}
static void lk_fo_unblock(void) { while (lk_fo_nb > 0) { lk_fo_nb--; bus_write8(lk_fo_ba[lk_fo_nb], (uint8_t)(lk_fo_bv[lk_fo_nb] >> 8)); bus_write8(lk_fo_ba[lk_fo_nb] + 1u, (uint8_t)lk_fo_bv[lk_fo_nb]); } }
static uint8_t *lk_fo_pagebyte(int p, int k, int off) { return p == lk_fo_res ? NULL : lk_fo_page[p] + 128 * k + off; }   /* v9: NULL = the page is in the slots (RAM) */
static int lk_fo_occupied(const uint8_t *e) {   /* v23 (user 2026-12-16: two Miros stood still for good until one died): a wave enemy came onto its planned cell although a walking enemy stood (half) there = two hit boxes inside each other, every step of both collides. Is anyone live (Nigel, any enemy of the slots or the other pages) within one hit box (16) of this entity's centre? */
  const int cx = e[0] * 16 + e[2], cy = e[1] * 16 + e[3]; int i, p;   /* (v25: from the cell + sub cell: a kept slot's centre words can still be 0) */
  for (i = 0; i < 16; i++) { const uint32_t b = 0xFF5400u + 128u * (uint32_t)i; int ox, oy;
    if (bus_read8(b) & 0x80) break;
    if (i > 0 && (bus_read8(b) == 0x7F || (bus_read8(b + 8u) & 1) || !(bus_read8(b + 0x0Cu) & 0x80))) continue;
    ox = (bus_read8(b + 0x14u) << 8) | bus_read8(b + 0x15u); oy = (bus_read8(b + 0x16u) << 8) | bus_read8(b + 0x17u);
    if (abs(ox - cx) < 16 && abs(oy - cy) < 16) return 1; }
  for (p = 0; p < lk_fo_np; p++) { if (p == lk_fo_res) continue;
    for (i = 0; i < 15 && !(lk_fo_page[p][128 * i] & 0x80); i++) { const uint8_t *o = lk_fo_page[p] + 128 * i; int ox, oy;
      if (o[0] == 0x7F || (o[8] & 1) || !(o[0x0C] & 0x80)) continue;
      ox = (o[0x14] << 8) | o[0x15]; oy = (o[0x16] << 8) | o[0x17]; if (abs(ox - cx) < 16 && abs(oy - cy) < 16) return 1; } }
  return 0;
}
static void lk_fo_add16(uint8_t *e, int o, int d) { const int v = ((e[o] << 8) | e[o + 1]) + d; e[o] = (uint8_t)(v >> 8); e[o + 1] = (uint8_t)v; }
static int lk_fo_relocate(uint8_t *e) {   /* v25 (user 2026-12-17: a white glow + a cloud of sparks inside the crowd while the Miros are long there): a wave enemy whose cell stays taken waited (sparkling) for good. Move it to the nearest free cell (rings up to 6) with EXACTLY the same height map word (height + floor type), shifting every field InitEntityBoundsAndHeightPtr $019AC8 derives from the cell: X / Y, InitX / InitY, CentreX / Y, hit box X / Y, HeightmapOffset (+2 per x, +148 per y); 1 = moved */
  const int x0 = e[0], y0 = e[1]; int r, dx, dy; uint16_t w0;
  if (x0 >= 74 || y0 >= 74) return 0;
  w0 = (uint16_t)((bus_read8(0xFFD192u + 148u * (uint32_t)y0 + 2u * (uint32_t)x0) << 8) | bus_read8(0xFFD192u + 148u * (uint32_t)y0 + 2u * (uint32_t)x0 + 1u));
  for (r = 1; r <= 6; r++) for (dy = -r; dy <= r; dy++) for (dx = -r; dx <= r; dx++) { const int x = x0 + dx, y = y0 + dy; uint8_t t[128]; uint16_t w;
      if ((dx > -r && dx < r && dy > -r && dy < r) || x < 0 || y < 0 || x >= 74 || y >= 74) continue;
      w = (uint16_t)((bus_read8(0xFFD192u + 148u * (uint32_t)y + 2u * (uint32_t)x) << 8) | bus_read8(0xFFD192u + 148u * (uint32_t)y + 2u * (uint32_t)x + 1u));
      if (w != w0) continue;
      memcpy(t, e, 128); t[0] = (uint8_t)x; t[1] = (uint8_t)y; if (lk_fo_occupied(t)) continue;
      e[0] = (uint8_t)x; e[1] = (uint8_t)y; e[0x40] = (uint8_t)(e[0x40] + dx); e[0x41] = (uint8_t)(e[0x41] + dy);
      if (e[0x14] | e[0x15]) { lk_fo_add16(e, 0x14, 16 * dx); lk_fo_add16(e, 0x18, 16 * dx); lk_fo_add16(e, 0x1A, 16 * dx); }
      if (e[0x16] | e[0x17]) { lk_fo_add16(e, 0x16, 16 * dy); lk_fo_add16(e, 0x1C, 16 * dy); lk_fo_add16(e, 0x1E, 16 * dy); }
      if (e[0x28] | e[0x29]) lk_fo_add16(e, 0x28, 2 * dx + 148 * dy);
      if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld wave enemy waited on a taken cell %d,%d: moved to %d,%d\n", platform_frame_number(), x0, y0, x, y); fflush(stdout); }
      return 1; }
  return 0;
}
static int16_t lk_fo_tlc[LK_FO_MAXP + 1][16][2];   /* v23: centre at the last turn check per page (LK_FO_MAXP = no pages) and slot */
static void lk_fo_turn1(uint8_t *e, uint32_t ram, int pg, int k, int px, int py) {   /* one entity: e = page copy, or NULL + ram = its slot address */
  #define LK_FO_B(o) (e ? e[o] : bus_read8(ram + (uint32_t)(o)))
  int cx, cy, dx, dy, f; uint8_t r;
  if (LK_FO_B(0x3B) != 159 || LK_FO_B(0) == 0x7F || (LK_FO_B(8) & 1) || !(LK_FO_B(0x0C) & 0x80)) { lk_fo_tlc[pg][k][0] = -1; return; }
  cx = (LK_FO_B(0x14) << 8) | LK_FO_B(0x15); cy = (LK_FO_B(0x16) << 8) | LK_FO_B(0x17);
  if (lk_fo_tlc[pg][k][0] != cx || lk_fo_tlc[pg][k][1] != cy) { lk_fo_tlc[pg][k][0] = (int16_t)cx; lk_fo_tlc[pg][k][1] = (int16_t)cy; return; }   /* (it moved: leave it alone) */
  dx = px - cx; dy = py - cy; f = abs(dx) >= abs(dy) ? (dx > 0 ? 0x40 : 0xC0) : (dy > 0 ? 0x80 : 0x00);   /* facing bits 7-6 of +04 as sub_1A8964 reads them: $00 -Y, $40 +X, $80 +Y, $C0 -X */
  r = (uint8_t)((LK_FO_B(4) & 0x3F) | f); if (r == LK_FO_B(4)) return;
  if (e) { e[4] = r; e[0x48] |= 0x80; } else { bus_write8(ram + 4u, r); bus_write8(ram + 0x48u, (uint8_t)(bus_read8(ram + 0x48u) | 0x80)); }   /* (+48 bit 7: sprite refresh, as the Mir AI does after turning) */
  if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld Miro page %d slot %d stood still: turned to Nigel (facing %02X)\n", platform_frame_number(), pg, k, f); fflush(stdout); }
  #undef LK_FO_B
}
static void lk_fo_turnstep(void) {   /* v23 (user 2026-12-16, option 1): the Cave Miro (159) acts only when Nigel stands in a box IN FRONT of him (miro.asm sub_1ABC8E.. -> sub_1A8964); in a crowd some face away for good. In own rooms a Miro that has not moved for 45 game loop steps turns to Nigel (the rest of his AI unchanged; original rooms unchanged) */
  static int tick; const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205), px = (bus_read8(0xFF5414) << 8) | bus_read8(0xFF5415), py = (bus_read8(0xFF5416) << 8) | bus_read8(0xFF5417); int i, p;
  if (rm < 816 || rm != lk_fo_proom || ++tick % 45) return;
  { const int rpg = lk_fo_np > 0 ? lk_fo_res : LK_FO_MAXP;
    for (i = 1; i < 16 && !(bus_read8(0xFF5400u + 128u * (uint32_t)i) & 0x80); i++) lk_fo_turn1(NULL, 0xFF5400u + 128u * (uint32_t)i, rpg < 0 ? LK_FO_MAXP : rpg, i, px, py); }
  for (p = 0; p < lk_fo_np; p++) if (p != lk_fo_res) for (i = 0; i < 15 && !(lk_fo_page[p][128 * i] & 0x80); i++) lk_fo_turn1(lk_fo_page[p] + 128 * i, 0, p, i + 1, px, py);
}
static void lk_fo_waves(void) {   /* v5: once per frame (after the animation part): defeated ones counted, as many waiting waves sparkle (v10) and then go into free page slots */
  int p, k, pend = 0, j; uint8_t tmp[128]; const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205);
  for (p = 0; p < lk_fo_np; p++) for (k = 0; k < 15; k++) if (lk_fo_pt[p][k]) { const uint8_t *e = lk_fo_ent(p, k, tmp);
      if ((e[8] & 1) || e[0] == 0x7F || e[0x3B] != lk_fo_pt[p][k] - 1) { if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld page %d slot %d defeated: flags1 %02X x %02X type %d (ours %d) f2 %02X hp %d\n", platform_frame_number(), p, k, e[8], e[0], e[0x3B], lk_fo_pt[p][k] - 1, e[0x0C], e[0x3E]); fflush(stdout); } lk_fo_pt[p][k] = 0; pend++; } }
  { int live = 0, busy = 0, nextw = 99, i; static long tf = -2; (void)pend;   /* v19: the next wave comes whole when no enemy of ours lives and nothing sparkles */
    if (tf == -2) { const char *e = getenv("LANDSTALKER_OWNFOE_WAVETEST"); tf = e ? atol(e) : -1; }
    for (p = 0; p < lk_fo_np; p++) for (k = 0; k < 15; k++) live += lk_fo_pt[p][k] != 0;
    for (i = 0; i < lk_fo_sn; i++) busy += lk_fo_sq[i][4] == 1;
    for (i = 0; i < lk_fo_wn; i++) { busy += lk_fo_wst[i] == 1; if (lk_fo_wst[i] == 0 && lk_fo_wno[i] < nextw) nextw = lk_fo_wno[i]; }
    if (!lk_fo_hold && ((tf >= 0 && platform_frame_number() >= tf) || (!live && !busy)) && nextw < 99) { for (i = 0; i < lk_fo_wn; i++) if (lk_fo_wst[i] == 0 && lk_fo_wno[i] == nextw) lk_fo_wst[i] = 1;
      if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld wave %d comes (pages)\n", platform_frame_number(), nextw); fflush(stdout); } }
    for (i = 0; i < lk_fo_wn && lk_fo_sn < 16; i++) if (lk_fo_wst[i] == 1) { lk_fo_spark_add(lk_fo_wv[i], 1, i, rm); lk_fo_wst[i] = 2; } }   /* (more than 16 at once: the rest follow as sparkles end) */
  for (j = 0; j < lk_fo_sn; j++) { int q, slot = -1, fp = -1, last, wi;
    if (lk_fo_sq[j][4] != 1) continue;
    if (lk_fo_sq[j][3] < LK_FO_SPN) { lk_fo_sq[j][3]++; continue; }
    if (lk_fo_sq[j][5] >= 0 && lk_fo_sq[j][5] < 72 && lk_fo_occupied(lk_fo_wv[lk_fo_sq[j][5]])) {   /* v23: its cell is taken: it keeps sparkling (v25: at most half a second, then it moves to a free cell) */
      uint8_t *we = lk_fo_wv[lk_fo_sq[j][5]]; const int ox = we[0], oy = we[1];
      if (++lk_fo_sq[j][3] < LK_FO_SPN + 30 || !lk_fo_relocate(we)) continue;
      lk_fo_sq[j][0] = (int16_t)(lk_fo_sq[j][0] + 16 * (we[0] - ox)); lk_fo_sq[j][1] = (int16_t)(lk_fo_sq[j][1] + 16 * (we[1] - oy)); }
    for (q = 0; q < lk_fo_np && slot < 0; q++) for (k = 0; k < 13; k++) { const uint8_t *e = lk_fo_ent(q, k, tmp);
        if (e[0] & 0x80) { slot = k; fp = q; break; }   /* the list end (a free slot after it is kept for projectiles: k < 13) */
        if (e[0] == 0x7F && (e[8] & 1) && !lk_fo_pt[q][k]) { slot = k; fp = q; break; } }   /* a hidden one (picked-up money bag): the game's own free-slot rule */
    if (slot < 0) continue;   /* (no free slot yet: it keeps sparkling at full size) */
    wi = lk_fo_sq[j][5]; lk_fo_spark_del(j); j--;
    { const uint8_t *e = lk_fo_ent(fp, slot, tmp); last = (e[0] & 0x80) != 0; }
    if (fp == lk_fo_res) { int i; for (i = 0; i < 128; i++) bus_write8(0xFF5480u + 128u * (uint32_t)slot + (uint32_t)i, lk_fo_wv[wi][i]); for (i = 0; i < 64; i++) bus_write8(0xFF1440u + 64u * (uint32_t)slot + (uint32_t)i, lk_fo_wc[wi][i]);
      if (last && slot + 1 < 15) bus_write8(0xFF5480u + 128u * (uint32_t)(slot + 1), 0xFF); }
    else { memcpy(lk_fo_page[fp] + 128 * slot, lk_fo_wv[wi], 128); memcpy(lk_fo_pcache[fp] + 64 * slot, lk_fo_wc[wi], 64); if (last && slot + 1 < 15) lk_fo_page[fp][128 * (slot + 1)] = 0xFF; }
    lk_fo_pt[fp][slot] = (uint16_t)(lk_fo_wt[wi] + 1); lk_fo_blink_add(fp, slot);   /* v9 */
    if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld wave %d (type %d) comes into page %d slot %d\n", platform_frame_number(), wi, lk_fo_wt[wi], fp, slot); fflush(stdout); } }
}
static gen_func_t lk_fo_o_hdi;
static void lk_fo_h_hdi(void) { int on; if (!lk_fo_o_hdi) return; on = lk_fo_pon(); if (on) lk_fo_block(); lk_fo_o_hdi(); if (on) lk_fo_unblock(); }   /* v5: Nigel's move (HandleDirectionalInput $0018C4, after LK_ORLADDER's wrapper): the other pages' enemies are solid */
static const uint32_t lk_fo_addr[8] = { 0x010348u, 0x010358u, 0x0024F4u, 0x0021DEu, 0x010300u, 0x002540u, 0x0103D8u, 0x010310u };   /* j_HandleAttack, sub_10358 (drops), sub_24F4 (stand on), sub_21DE (gravity), j_UpdateEntities (AI), sub_2540, sub_103D8 (riders), j_UpdateFrames */
static gen_func_t lk_fo_orig[8]; static void (*lk_fo_hk[8])(void);
extern int lk_no_charge;
static void lk_fo_h_wvb(void) { if (lk_fo_inf && lk_no_charge) { lk_no_charge = 0; lk_fo_o_wvb(); lk_no_charge = 1; return; } lk_fo_o_wvb(); }   /* v34 WaitUntilVBlank $000B5E: a time-free group that waits for a frame gets emulated time for it (Nigel picking up a dropped gold bag / item = EB_Loot sound + text box: no time passed, no VBlank ever came, watchdog abort) */
static void lk_fo_h_loot(void) {   /* v34 EB_Loot $018774 (a dropped gold bag / item): loot next to Nigel brings its page into the slots for a while; on another page it waits (its pickup runs the text box, which must run with its page drawn) */
  if (lk_fo_inf && lk_fo_np > 1) { const uint32_t a = g_m68k.a[5]; const int x = bus_read8(a), y = bus_read8(a + 1u), px = bus_read8(0xFF5400), py = bus_read8(0xFF5401);
    if (!(x & 0x80) && abs(x - px) <= 2 && abs(y - py) <= 2) { lk_fo_lootreq = lk_fo_res; lk_fo_lootf = platform_frame_number(); if (lk_fo_res != lk_fo_home) { func_table_rts(); return; } } }
  lk_fo_o_loot(); }
static void lk_fo_callf(int k, uint32_t ret);
static void lk_fo_call(int k, uint32_t ret) { if (k == 4) lk_fo_block(); func_table_register(lk_fo_addr[k], lk_fo_orig[k]); func_table_jsr(lk_fo_addr[k], ret); func_table_register(lk_fo_addr[k], lk_fo_hk[k]); if (k == 4) lk_fo_unblock(); }   /* v5: while a page's AI moves, the other pages' enemies are obstacles */
static gen_func_t lk_fo_o_gaia; static int lk_fo_gseq, lk_fo_gdone;   /* v13: GaiaEffect once per swing over all pages */
int lk_fo_gpass(void) { return lk_fo_gseq && lk_fo_gdone; }   /* v13, tools/patch_gaia.py lk_h_hatk: the rocks of THIS swing fall already (started by an earlier page): the other pages are still hit */
static void lk_fo_h_gaia(void) { if (lk_fo_gseq) { if (lk_fo_gdone) { func_table_rts(); return; } lk_fo_gdone = 1; } lk_fo_o_gaia(); }
static void lk_fo_scrpos(uint8_t (*keep)[4], int put) {   /* v13: the slots' screen position +0E / +10 as CheckEntityOnScreen $004144 (via BuildVisibleEntityList: d4 $100, d5 $200, a5 = g_VScrollPhase ^ 1) computes it, for the 'hit all' test of HandleAttack $0160B6; put = 0: keep the old 4 bytes + write the new, 1: put them back */
  int i, q; const uint16_t cx = (uint16_t)lk_fo_w(0xFF1200u), cy = (uint16_t)lk_fo_w(0xFF1202u), ph = (uint16_t)(lk_fo_w(0xFF1180u) ^ 1);
  for (i = 0; i < 15; i++) { const uint32_t a = 0xFF5480u + 128u * (uint32_t)i; uint16_t z, d0, d1, d2, d3; int on = 0;
    if (bus_read8(a) & 0x80) break;
    if (put) { for (q = 0; q < 4; q++) bus_write8(a + 0x0Eu + (uint32_t)q, keep[i][q]); continue; }
    for (q = 0; q < 4; q++) keep[i][q] = bus_read8(a + 0x0Eu + (uint32_t)q);
    if (!(bus_read8(a + 0x0Cu) & 0x40) && !(bus_read8(a + 8u) & 1)) {
      z = (uint16_t)lk_fo_w(a + 0x12u); d0 = (uint16_t)(lk_fo_w(a + 0x14u) - z - cx); d1 = (uint16_t)(lk_fo_w(a + 0x16u) - z - cy); d2 = d0; d3 = d1;
      d0 = (uint16_t)(d0 + d1 + 0x100u); d2 = (uint16_t)(d2 - d3 + 0x100u);
      if (d0 < 0x200u && d2 < 0x200u) { d2 = (uint16_t)(d2 - 0x100u + 0x120u);
        if (d2 >= 0x60u && d2 < 0x1E0u) { d0 = (uint16_t)(((uint16_t)(d0 - 0x100u + ph) >> 1) + 0xE8u) & 0x7FFu;
          if (d0 >= 0x80u && d0 < 0x1E0u) { on = 1; bus_write8(a + 0x0Eu, (uint8_t)(d2 >> 8)); bus_write8(a + 0x0Fu, (uint8_t)d2); bus_write8(a + 0x10u, (uint8_t)(d0 >> 8)); bus_write8(a + 0x11u, (uint8_t)d0); } } } }
    if (!on) for (q = 0; q < 4; q++) bus_write8(a + 0x0Eu + (uint32_t)q, 0); }
}
static void lk_fo_loaded(void) {   /* v27 (user 2026-12-17: 'Miros move but have no walk animation, now and then'): Unk0A ($0A) bit 7 = 'sprite to load'; while it is set UpdateSpriteFrame $0103E6.. shows only the
  idle frame. Only LoadSprites $00401C (loc_433E) / CheckEntityOnScreen $004144 clear it, and they run for the page in the slots only: the other pages' enemies walked frozen (circle run: 94 % of their
  passes). After a page's UpdateFrames its live enemies count as loaded (Unk48 bit 7, the 'reload tiles' request, stays for when the page comes into the slots; the own renderer draws them from the ROM) */
  int i; for (i = 1; i < 16; i++) { const uint32_t b = 0xFF5400u + 128u * (uint32_t)i; const uint8_t x = bus_read8(b); if (x & 0x80) break; if (x == 0x7F || !(bus_read8(b + 0x0Cu) & 0x80)) continue;
    bus_write8(b + 0x0Au, (uint8_t)(bus_read8(b + 0x0Au) & 0x7F)); }
}
static void lk_fo_run(int k) {   /* v4: one per-page part of GameLoop for every page; the resident (home) page runs last and stays (first for HandleAttack: its side effects count) */
  uint32_t ret; int p;
  if (!lk_fo_pon()) { lk_fo_orig[k](); return; }
  ret = bus_read32(g_m68k.a[7]);
  if (k == 0) {   /* HandleAttack: every page is tested against the swing; byte_FF1157 (Gaia / charged latch), g_SwordCharge $FF12E5, byte_FF113F as before for every page, the home page's result kept; a shot spawned by another page goes */
    const uint8_t s57 = bus_read8(0xFF1157), sch = bus_read8(0xFF12E5), s3f = bus_read8(0xFF113F); uint8_t t57, tch, t3f, keep[15][4]; const int lsr = lk_fo_res;   /* (v13: lsr = the page LoadSprites saw last frame: its screen positions are the game's own) */
    lk_fo_home = lk_fo_pickhome(); lk_fo_swap(lk_fo_home); lk_fo_gseq = 1; lk_fo_gdone = 0;
    if (lk_fo_home != lsr) lk_fo_scrpos(keep, 0); lk_fo_call(k, ret); if (lk_fo_home != lsr) lk_fo_scrpos(keep, 1);
    t57 = bus_read8(0xFF1157); tch = bus_read8(0xFF12E5); t3f = bus_read8(0xFF113F);
    for (p = 0; p < lk_fo_np; p++) if (p != lk_fo_home) { int e0, e1;
      lk_fo_swap(p); e0 = lk_fo_end(); bus_write8(0xFF1157, s57); bus_write8(0xFF12E5, sch); bus_write8(0xFF113F, s3f);
      if (p != lsr) lk_fo_scrpos(keep, 0);
      if (lk_fo_dbg > 0 && s3f == 0x0B) { int i, on = 0, lv = 0, hp = 0; for (i = 0; i < 15 && !(bus_read8(0xFF5480u + 128u * (uint32_t)i) & 0x80); i++) { const uint32_t a = 0xFF5480u + 128u * (uint32_t)i; lv += (bus_read8(a + 0x0Cu) & 0x82) == 0x80; on += lk_fo_w(a + 0x0Eu) || lk_fo_w(a + 0x10u); hp += lk_fo_w(a + 0x3Eu); }
        printf("ownfoe: frame %ld charged swing, page %d (home %d, last drawn %d): live %d on screen %d hp sum %d, nigel +2C %04X state %d\n", platform_frame_number(), p, lk_fo_home, lsr, lv, on, hp, lk_fo_w(0xFF542Cu), bus_read8(0xFF12E5)); fflush(stdout); }   /* test aid (LANDSTALKER_OWNFOE_LOG): a charged swing per page */
      lk_fo_callf(k, ret);
      if (lk_fo_dbg > 0 && s3f == 0x0B) { int i, hp = 0, on = 0; for (i = 0; i < 15 && !(bus_read8(0xFF5480u + 128u * (uint32_t)i) & 0x80); i++) { hp += lk_fo_w(0xFF5480u + 128u * (uint32_t)i + 0x3Eu); on += bus_read8(0xFF5480u + 128u * (uint32_t)i + 0x38u) & 1; } printf("ownfoe:   after: hp sum %d, +38 bit0 set %d, state %d counter %d\n", hp, on, bus_read8(0xFF12E5), bus_read8(0xFF113F)); fflush(stdout); }   /* test aid */
      if (p != lsr) lk_fo_scrpos(keep, 1);   /* v13 */
      e1 = lk_fo_end(); if (e1 > e0 && e0 < 15) bus_write8(0xFF5480u + 128u * (uint32_t)e0, 0xFF); }
    lk_fo_gseq = 0;
    bus_write8(0xFF1157, t57); bus_write8(0xFF12E5, tch); bus_write8(0xFF113F, t3f);
    lk_fo_swap(lk_fo_home); func_table_rts(); return; }
  for (p = 0; p < lk_fo_np; p++) if (p != lk_fo_home) { lk_fo_swap(p); lk_fo_callf(k, ret); if (k == 7) lk_fo_loaded(); }
  lk_fo_swap(lk_fo_home); { static int fc = -1; if (fc < 0) { const char *e = getenv("LANDSTALKER_OWNFOE_CHARGE"); fc = e && *e == '1'; }   /* v23 (user 2026-12-17: '20 Miros should not stutter on a Steam Deck'): the home page's enemy work is free in Mega Drive time too (lag frames = the 68000 budget, not the Deck); test aid LANDSTALKER_OWNFOE_CHARGE=1 = charged as before */
    if (fc) lk_fo_call(k, ret); else lk_fo_callf(k, ret); }
  if (k == 7) { lk_fo_waves(); lk_fo_blink_step(); }
  if (k == 7) { static int al = -1; if (al < 0) al = getenv("LANDSTALKER_OWNFOE_ANIMLOG") != NULL;   /* test aid: one line per game pass, every live enemy of every page: page.slot:centre x,y anim +24 frame +26 action +2C flags2 +0C +0A (finds enemies that move without their walk frames) */
    if (al) { int pp, ii; printf("fa %ld res %d home %d", platform_frame_number(), lk_fo_res, lk_fo_home);
      for (pp = -1; pp < lk_fo_np; pp++) for (ii = 0; ii < 15; ii++) { uint8_t t[128]; int q; const uint8_t *e;
        if (pp < 0) { for (q = 0; q < 128; q++) t[q] = bus_read8(0xFF5480u + 128u * (uint32_t)ii + (uint32_t)q); e = t; } else { if (pp == lk_fo_res) break; e = lk_fo_page[pp] + 128 * ii; }
        if (e[0] & 0x80) break; if (e[0] == 0x7F || !(e[0x0C] & 0x80)) continue;
        printf(" %d.%d:%d,%d,%d,%d,%d,%d,%d,%d", pp, ii, (e[0x14] << 8) | e[0x15], (e[0x16] << 8) | e[0x17], (e[0x24] << 8) | e[0x25], (e[0x26] << 8) | e[0x26 + 1], (e[0x2C] << 8) | e[0x2D], e[0x0C], e[0x0A], e[0x3B]); }
      printf("\n"); fflush(stdout); } }   /* v5, v9 */
  static int lk_fo_lc; if (k == 7 && lk_fo_dbg > 0 && ++lk_fo_lc % 30 == 0) {   /* test aid (LANDSTALKER_OWNFOE_LOG): per page live enemies and the nearest one's distance (cells) */
    const int px = bus_read8(0xFF5400), py = bus_read8(0xFF5401); int i; lk_fo_pcopy(lk_fo_res, 1);
    printf("ownfoe: frame %ld home %d health %d |", platform_frame_number(), lk_fo_home, bus_read8(0xFF543E));
    for (p = 0; p < lk_fo_np; p++) { int live = 0, best = 999; for (i = 0; i < 15 && !(lk_fo_page[p][128 * i] & 0x80); i++) { const uint8_t *e = lk_fo_page[p] + 128 * i; int d; if (!(e[0x0C] & 0x80) || e[0] == 0x7F) continue; live++; d = abs(e[0] - px) + abs(e[1] - py); if (d < best) best = d; }
      printf(" p%d live %d near %d", p, live, best);
      { static int cl = -1; if (cl < 0) cl = getenv("LANDSTALKER_OWNFOE_CELLS") != NULL;   /* test aid: every live enemy of every page: slot:cell x,y anim (finds ones that never move) */
        if (cl) { printf(" ["); for (i = 0; i < 15 && !(lk_fo_page[p][128 * i] & 0x80); i++) { const uint8_t *e = lk_fo_page[p] + 128 * i; if (!(e[0x0C] & 0x80) || e[0] == 0x7F) continue; printf(" %d:%d,%d a%d", i, e[0], e[1], (e[0x24] << 8) | e[0x25]); } printf(" ]"); } } }
    { int same = 0, p2, i2, j2; for (p = 0; p < lk_fo_np; p++) for (p2 = p + 1; p2 < lk_fo_np; p2++) for (i = 0; i < 15 && !(lk_fo_page[p][128 * i] & 0x80); i++) for (j2 = 0; j2 < 15 && !(lk_fo_page[p2][128 * j2] & 0x80); j2++) { const uint8_t *a2 = lk_fo_page[p] + 128 * i, *b2 = lk_fo_page[p2] + 128 * j2; (void)i2;
        if ((a2[0x0C] & 0x80) && (b2[0x0C] & 0x80) && a2[0] != 0x7F && b2[0] != 0x7F && a2[0] == b2[0] && a2[1] == b2[1]) same++; }
      printf(" | same cell across pages %d", same); }
    printf("\n"); fflush(stdout); }
  func_table_rts();
}
static uint8_t lk_fo_spage[LK_FO_MAXP][15 * 128], lk_fo_spcache[LK_FO_MAXP][15 * 64]; static int lk_fo_snp, lk_fo_sres = -1, lk_fo_sroom2 = -1;   /* v22: the other pages AS THEY WERE at the VBlank snapshot the renderer draws (lk_fo_vbshot) */
static void lk_fo_vbshot(void) { int p; lk_fo_snp = lk_fo_np; lk_fo_sres = lk_fo_res; lk_fo_sroom2 = lk_fo_proom2; for (p = 0; p < lk_fo_np && p < LK_FO_MAXP; p++) if (p != lk_fo_res) { memcpy(lk_fo_spage[p], lk_fo_page[p], sizeof lk_fo_spage[p]); memcpy(lk_fo_spcache[p], lk_fo_pcache[p], sizeof lk_fo_spcache[p]); } }
int lk_fo_extra(int room, int i, uint8_t *ent, uint8_t *cache) {   /* v4, vdp_render.c: the i-th entity of the pages NOT in the slots (its 128 bytes + its $FF1400 part); 0 = no more (v22: from the copy taken with the VBlank snapshot: the live pages and the snapshot's slots disagreed when the home page changed in between = a group drawn twice or missing, jumping groups) */
  int p, k, j; static int mi = -1, mp, mk;   /* v12: the next index continues where the last one stopped (callers go 0, 1, 2, ...): linear instead of quadratic */
  if (lk_fo_snp < 2 || room != lk_fo_sroom2) return 0;
  if (i == mi + 1 && i > 0) { p = mp; k = mk + 1; j = i; } else { p = 0; k = 0; j = 0; }
  for (; p < lk_fo_snp; p++, k = 0) { if (p == lk_fo_sres) continue;
    for (; k < 15 && !(lk_fo_spage[p][128 * k] & 0x80); k++) { if (lk_fo_spage[p][128 * k] == 0x7F) continue;
      if (j++ == i) { memcpy(ent, lk_fo_spage[p] + 128 * k, 128); memcpy(cache, lk_fo_spcache[p] + 64 * k, 64); mi = i; mp = p; mk = k; return 1; } } }
  mi = -1; return 0;
}
static void lk_fo_callf(int k, uint32_t ret) { const int nc = lk_no_charge, inf = lk_fo_inf; lk_no_charge = 1; lk_fo_inf = 1; lk_fo_call(k, ret); lk_no_charge = nc; lk_fo_inf = inf; }   /* v8: a page not in the slots: free in Mega Drive time (the page in the slots costs what the original's room would) */
int lk_fo_vent(int room, int i, uint8_t *ent, uint8_t *cache) {   /* v10, vdp_render.c: what the renderer draws beside the slots: the other pages' entities, then the sparkle stars */
  (void)lk_fo_sparks; return lk_fo_extra(room, i, ent, cache);   /* v11: the sparkle is a particle effect now (late part LK_FOPART), no sprite stars; v12: no recount per call */
}
#define LK_FO_HK(n) static void lk_fo_hk##n(void) { lk_fo_run(n); }
LK_FO_HK(0) LK_FO_HK(1) LK_FO_HK(2) LK_FO_HK(3) LK_FO_HK(4) LK_FO_HK(5) LK_FO_HK(6) LK_FO_HK(7)
static void lk_fo_hookall(void) { static int done; int k; if (done) return; done = 1;
  lk_fo_hk[0] = lk_fo_hk0; lk_fo_hk[1] = lk_fo_hk1; lk_fo_hk[2] = lk_fo_hk2; lk_fo_hk[3] = lk_fo_hk3; lk_fo_hk[4] = lk_fo_hk4; lk_fo_hk[5] = lk_fo_hk5; lk_fo_hk[6] = lk_fo_hk6; lk_fo_hk[7] = lk_fo_hk7;
  lk_fo_o_gaia = func_table_lookup(0x016712u); if (lk_fo_o_gaia) func_table_register(0x016712u, lk_fo_h_gaia);   /* v13 (after the Gaia rock wrapper lk_h_gaia: both run) */
  lk_fo_o_hdi = func_table_lookup(0x0018C4u); if (lk_fo_o_hdi) func_table_register(0x0018C4u, lk_fo_h_hdi);   /* v5 */
  lk_fo_o_wvb = func_table_lookup(0x000B5Eu); if (lk_fo_o_wvb) func_table_register(0x000B5Eu, lk_fo_h_wvb); lk_fo_o_loot = func_table_lookup(0x018774u); if (lk_fo_o_loot) func_table_register(0x018774u, lk_fo_h_loot);   /* v34 */
  for (k = 0; k < 8; k++) { lk_fo_orig[k] = func_table_lookup(lk_fo_addr[k]); if (lk_fo_orig[k]) func_table_register(lk_fo_addr[k], lk_fo_hk[k]); else fprintf(stderr, "ownfoe: $%06X not found, pages off\n", (unsigned)lk_fo_addr[k]); }
}
/* ---- v14: ROOM CLEARED (locked exits with the original gates, the room's bit) ---- */
static int lk_fo_skip;   /* v16: the room was cleared before (chests only) */
static int lk_fo_lroom = -1, lk_fo_lnew, lk_fo_nlk, lk_fo_cf = -1, lk_fo_lnb, lk_fo_open; static int16_t lk_fo_lk[32][4]; static uint32_t lk_fo_lba[32]; static uint16_t lk_fo_lbv[32];
static int lk_fo_cbit(int f) { return f >= 0 && f < 208 && ((bus_read8(0xFF10A6u + (uint32_t)(f >> 3)) >> (f & 7)) & 1); }   /* the room's 'cleared' bit ($FF10A6..$FF10BF: never used by the chest code, saved with the slot) */
static const uint8_t lk_fo_gty[4] = { 103, 104, 104, 103 }, lk_fo_gfc[4] = { 0, 1, 0, 1 };   /* gate type + facing per exit direction NE / SE / SW / NW (measured 2026-12-16 on pictures, lktest/foebug gates_*.png: gate_south 103 stands in a TOP-edge opening, gate_north 104 in a bottom one; facing 0 = along the NE / SW edges, 1 = along SE / NW; the template's own facing put the bars across the opening) */
static int lk_fo_one(int k) { return !(k + 1 < lk_fo_nlk && (lk_fo_lk[k + 1][2] & 16) && (lk_fo_lk[k + 1][2] & 3) == (lk_fo_lk[k][2] & 3)); }   /* 1 = key door k stands in an opening one cell wide */
static void lk_fo_gatecell(int g, int16_t *c) {   /* the cell of a gate / key door entity (the same rule as lk_fo_gaterec, one place since 2026-12-22) */
  const int ko = (lk_fo_lk[g][2] & 8) != 0, d = lk_fo_lk[g][2] & 3, one = ko && lk_fo_one(g); c[0] = (int16_t)(lk_fo_lk[g][0] + (ko ? (d == 1 ? 2 : 0) + ((d == 0 || d == 2) ? !one : 0) : 0)); c[1] = (int16_t)(lk_fo_lk[g][1] + (ko ? (d == 2 ? 2 : 0) + ((d == 1 || d == 3) ? !one : 0) : 0)); }
static int lk_fo_gatezone(const lk_or_t *r, int x, int y, int *dir) { int k; for (k = 0; k < r->nlock; k++) if (!(r->lock[k][2] & 24) && (x == r->lock[k][0] || x == r->lock[k][0] + 1) && (y == r->lock[k][1] || y == r->lock[k][1] + 1)) { *dir = r->lock[k][2] & 3; return 1; } return 0; }   /* v43: an enemy on this cell stands inside a gate (gate = its cell's middle, enemy = its cell's corner: 8 units apart, boxes +-15 and +-7) */
static void lk_fo_ungate(lk_or_t *r) {   /* v43: such enemies (waves too) move to the nearest free cell with the same height map word */
  static const int in[4][2] = { { 0, 1 }, { -1, 0 }, { 0, -1 }, { 1, 0 } }; int q, i, rr, dx, dy, dg = 0, d2, ps;
  for (q = 0; q < r->nfoe; q++) { const int x0 = r->foe[q][1] + 12, y0 = r->foe[q][2] + 12; int done = 0; if (x0 < 0 || y0 < 0 || x0 >= 74 || y0 >= 74 || !lk_fo_gatezone(r, x0, y0, &dg)) continue;
    for (ps = 0; ps < 2 && !done; ps++)   /* straight into the room first, then rings */
    for (rr = 1; rr <= 4 && !done; rr++) for (dy = -rr; dy <= rr && !done; dy++) for (dx = -rr; dx <= rr && !done; dx++) { const int x = x0 + dx, y = y0 + dy; int bad = 0;
      if ((ps ? abs(dx) < rr && abs(dy) < rr : dx != rr * in[dg][0] || dy != rr * in[dg][1]) || x < 0 || y < 0 || x >= 74 || y >= 74 || r->hm[y * 74 + x] != r->hm[y0 * 74 + x0] || lk_fo_gatezone(r, x, y, &d2)) continue;
      for (i = 0; i < r->nfoe; i++) bad |= i != q && r->foe[i][1] + 12 == x && r->foe[i][2] + 12 == y && r->foe[i][5] == r->foe[q][5];
      for (i = 0; i < r->nchest; i++) bad |= r->chest[i][0] == x && r->chest[i][1] == y;
      for (i = 0; i < r->nplate; i++) bad |= r->plate[i][0] == x && r->plate[i][1] == y;
      for (i = 0; i < r->nlift; i++) bad |= r->lift[i][1] == x && r->lift[i][2] == y;
      if (bad) continue;
      printf("ownfoe: room %d: enemy %d at %d,%d stood inside a gate: moved to %d,%d\n", r->room, q, x0, y0, x, y); r->foe[q][1] = (int16_t)(x - 12); r->foe[q][2] = (int16_t)(y - 12); done = 1; } } }
static int lk_fo_gaterec(int k, uint8_t *rec) {   /* our record of the gate of locked exit k (template = its first placement in the original, as the enemies) */
  static int gt[4] = { -1 }, gf[4]; const int d = lk_fo_lk[k][2] & 3; int t, x = lk_fo_lk[k][0], y = lk_fo_lk[k][1];
  if (gt[0] == -1) { const char *e = getenv("LANDSTALKER_OWNFOE_GATES"); int q; for (q = 0; q < 4; q++) { gt[q] = lk_fo_gty[q]; gf[q] = lk_fo_gfc[q]; }   /* test aid "t0:f0,t1:f1,t2:f2,t3:f3": gate type + facing per exit direction NE / SE / SW / NW (f -1 = the template's) */
    if (e) sscanf(e, "%d:%d,%d:%d,%d:%d,%d:%d", &gt[0], &gf[0], &gt[1], &gf[1], &gt[2], &gf[2], &gt[3], &gf[3]); }
  t = gt[d];
  if (lk_fo_lk[k][2] & 16) return 0;   /* v39: a key door's other cells: no second door */
  if (lk_fo_lk[k][2] & 8) { static int kf[4] = { -1 }; if (kf[0] == -1) { const char *e = getenv("LANDSTALKER_OWNFOE_KEYFACE"); kf[0] = 0; kf[1] = 3; kf[2] = 0; kf[3] = 3; if (e) sscanf(e, "%d,%d,%d,%d", &kf[0], &kf[1], &kf[2], &kf[3]); }   /* v39 test aid "NE,SE,SW,NW": the door's facing per exit direction (the original: SW 0, SE 3; NE / NW look like SW / SE from the camera) */
    if (!lk_fo_has[108]) return 0; memcpy(rec, lk_fo_tpl[108], 8);
    const int one = lk_fo_one(k);   /* (2026-12-22) an opening ONE cell wide: the door's middle on that cell's middle (half a cell less; it stood half beside a narrow door frame) */
    x += (d == 1 ? 2 : 0) + ((d == 0 || d == 2) ? !one : 0); y += (d == 2 ? 2 : 0) + ((d == 1 || d == 3) ? !one : 0);   /* (SE / SW as the originals, RAM-measured in rooms 21 / 179: the door's point = the corridor cell's OUTER edge; NE / NW (no original): the room edge = the door cell's own corner, user 2026-12-19 on pictures) */ rec[0] = (uint8_t)((x & 0x3F) | ((kf[d] & 3) << 6));   /* (the door's middle on the middle of the 2-cell opening: its corner = the second cell's) */ rec[1] = (uint8_t)((y & 0x3F) | (rec[1] & 0xC0)); rec[3] = (uint8_t)((rec[3] & 0x3F) | (d == 0 ? 0x40 : d == 3 ? 0x80 : 0) | (one ? (d == 0 || d == 2 ? 0x80 : 0x40) : 0));   /* NE / NW: half a cell further into the room (user 2026-12-19: 'still a little too far in the exit') */ { int z = lk_fo_lk[k][3]; if (k + 1 < lk_fo_nlk && (lk_fo_lk[k + 1][2] & 16) && lk_fo_lk[k + 1][3] < z) z = lk_fo_lk[k + 1][3]; rec[6] = (uint8_t)((rec[6] & 0xE0) | 0x10 | (z & 0x0F)); } rec[7] = 0; rec[4] = (uint8_t)(rec[4] & ~3);   /* (z = the lower of the opening's cells; can_pass_through: the block is the height map's corridor cell, so Nigel reaches the key floor also where the door's box would reach over it - NE / NW) (half a cell out across the opening: its block leaves the door cell free, Nigel stands on the key floor right in front - measured: the box is +-15 units) */
    return 1; }
  if (!lk_fo_has[t]) return 0; memcpy(rec, lk_fo_tpl[t], 8);
  rec[0] = (uint8_t)((x & 0x3F) | (gf[d] >= 0 ? (gf[d] & 3) << 6 : (rec[0] & 0xC0))); rec[1] = (uint8_t)((y & 0x3F) | (rec[1] & 0xC0)); rec[3] = (uint8_t)(rec[3] | 0xC0); rec[6] = (uint8_t)((rec[6] & 0xF0) | (lk_fo_lk[k][3] & 0x0F));
  rec[7] = 0; rec[4] = (uint8_t)(rec[4] & ~3);   /* v15 (bug test): behaviour 0 = idle (behaviour id = byte 7 | (byte 4 & 3) << 8, landstalker-lib entity.cpp): the gate's own script ($6A) waited for TA_02 $010FE8 and opened it as soon as the 15 slots held no live enemy - in the pause before a wave */
  return 1;
}
static int lk_fo_live(void) {   /* fighting enemies / waves of the room still to defeat */
  int j, p, k, n = 0;
  if (lk_fo_proom2 >= 0) { uint8_t tmp[128];   /* v15: the page entities themselves (lk_fo_pt is only brought up to date by lk_fo_waves, which runs only with more than one page or waves) */
    for (p = 0; p < lk_fo_np; p++) for (k = 0; k < 15; k++) if (lk_fo_pt[p][k]) { const uint8_t *e = lk_fo_ent(p, k, tmp); n += !((e[8] & 1) || e[0] == 0x7F || e[0x3B] != lk_fo_pt[p][k] - 1); }
    { int i; for (i = 0; i < lk_fo_wn; i++) n += lk_fo_wst[i] < 2; } n += lk_fo_sn; return n; }   /* (v19: waves not yet in) */
  for (j = 0; j < lk_fo_nr; j++) n += lk_fo_st[j] <= 1 || lk_fo_st[j] == 3; return n;
}
static void lk_fo_gatesgo(void) {   /* the gates go: hidden by the game's own marks (X / Y $7F, Flags1 bit 0), in the slots and in every page copy */
  int k, p;
  for (k = 0; k < 15; k++) { const uint32_t a = 0xFF5480u + 128u * (uint32_t)k; const int t = bus_read8(a + 0x3Bu); if (bus_read8(a) & 0x80) break;
    if (t == 103 || t == 104) { bus_write8(a, 0x7F); bus_write8(a + 1u, 0x7F); bus_write8(a + 8u, (uint8_t)(bus_read8(a + 8u) | 1)); } }
  for (p = 0; p < lk_fo_np; p++) if (p != lk_fo_res) for (k = 0; k < 15 && !(lk_fo_page[p][128 * k] & 0x80); k++) { uint8_t *e = lk_fo_page[p] + 128 * k;
    if (e[0x3B] == 103 || e[0x3B] == 104) { e[0] = 0x7F; e[1] = 0x7F; e[8] |= 1; } }
}
/* ---- v16: CHESTS in own rooms ---- */
static const lk_or_t *lk_fo_cr; static int lk_fo_loading;   /* the own room whose chests are loaded / open; 1 while our loader runs InitialiseSprites (the game sees the stand-in room number then) */
static int lk_fo_chrec(const lk_or_t *r, int c, uint8_t *rec, int16_t *cell) {   /* our record of chest c (template = the first chest of the original) */
  if (!lk_fo_has[18]) return 0; memcpy(rec, lk_fo_tpl[18], 8);
  rec[0] = (uint8_t)((r->chest[c][0] & 0x3F) | ((r->chest[c][3] & 3) << 6));   /* (facing 0 / 3 = the wooden chest's NE / NW side, 1 / 2 = its flat side) */ rec[1] = (uint8_t)((r->chest[c][1] & 0x3F) | (rec[1] & 0xC0)); rec[3] = (uint8_t)(rec[3] | 0xC0);
  rec[6] = (uint8_t)((rec[6] & 0xF0) | (r->chest[c][2] & 0x0F)); cell[0] = r->chest[c][0]; cell[1] = r->chest[c][1];
  { static int ty = -2; if (ty == -2) { const char *e = getenv("LANDSTALKER_OWNFOE_CHESTTYPE"); ty = e ? atoi(e) : -1; } if (ty >= 0) rec[5] = (uint8_t)ty; }   /* test aid: another entity type with the chest's record (pictures of the item box 96) */
  return 1;
}
static const lk_or_t *lk_fo_crr(void) { const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); return lk_fo_loading ? lk_fo_cr : rm >= 816 ? lk_or_get(rm) : NULL; }   /* v18 (bug test 2): the room's CURRENT composition (a stored pointer could outlive a recomposed room) */
static int lk_fo_chfind(int x, int y, int wrap) {   /* our chest at this cell (wrap: compare the 6-bit record cells) */
  int c; const lk_or_t *lk_fo_cr = lk_fo_crr(); if (!lk_fo_cr) return -1;
  for (c = 0; c < lk_fo_cr->nchest; c++) if (wrap ? ((lk_fo_cr->chest[c][0] & 0x3F) == (x & 0x3F) && (lk_fo_cr->chest[c][1] & 0x3F) == (y & 0x3F)) : (lk_fo_cr->chest[c][0] == x && lk_fo_cr->chest[c][1] == y)) return c;
  return -1;
}
static int lk_fo_own(void) { return lk_fo_crr() != NULL; }   /* v18: an own room (or our loader running) */
static gen_func_t lk_fo_o_lcc, lk_fo_o_cco, lk_fo_o_och, lk_fo_o_gold;
static void lk_fo_h_lcc(void) {   /* j_LookupChestContents: a1 = the chest being set up */
  const uint32_t a1 = g_m68k.a[1]; int c;
  if (!lk_fo_own() || !lk_fo_cr || (c = bus_read8(0xFF183Cu)) >= lk_fo_cr->nchest) { lk_fo_o_lcc(); return; }   /* (by order, as the original: g_chestCount = the n-th chest of the call; its cell is not set yet here) */
  bus_write8(a1 + 0x36u, (uint8_t)lk_fo_cr->chest[c][4]); bus_write8(a1 + 0x37u, (uint8_t)(lk_fo_cr->chest[c][6] >= 0 ? lk_fo_cr->chest[c][6] : 0xFF));
  bus_write8(0xFF183Cu, (uint8_t)(bus_read8(0xFF183Cu) + 1)); func_table_rts();   /* (g_chestCount as the original) */
}
static int lk_fo_mbit(int m) { return m >= 0 && m < 208 && ((bus_read8(0xFF10A6u + (uint32_t)(m >> 3)) >> (m & 7)) & 1); }
static void lk_fo_h_cco(void) {   /* j_CheckIfChestOpened: Z = not opened */
  if (!lk_fo_own()) { lk_fo_o_cco(); return; }
  g_m68k.flag_Z = !lk_fo_mbit(bus_read8(g_m68k.a[1] + 0x37u)); func_table_rts();
}
static void lk_fo_h_och(void) {   /* j_OpenChest: a4 = the chest */
  int m; if (!lk_fo_own()) { lk_fo_o_och(); return; }
  bus_write8(g_m68k.a[4] + 0x36u, 0xFF); m = bus_read8(g_m68k.a[4] + 0x37u);
  if (m < 208) { const uint32_t a = 0xFF10A6u + (uint32_t)(m >> 3); bus_write8(a, (uint8_t)(bus_read8(a) | (1 << (m & 7)))); }
  func_table_rts();
}
static void lk_fo_h_gold(void) {   /* j_AddGold: called from CheckOpenChest ($0070F6, returns to $0070FC) for an own chest = our amount (the original knows 5 / 20 / 50 / 200) */
  if (lk_fo_own() && (bus_read32(g_m68k.a[7]) & 0xFFFFFFu) == 0x0070FCu) { const uint32_t a4 = g_m68k.a[4]; const int c = lk_fo_chfind(bus_read8(a4), bus_read8(a4 + 1u), 0);
    const lk_or_t *lk_fo_cr = lk_fo_crr(); if (c >= 0 && lk_fo_cr && lk_fo_cr->chest[c][5] > 0) { const uint32_t v = (uint32_t)lk_fo_cr->chest[c][5]; g_m68k.d[0] = v; bus_write32(0xFF1878u, v); } }
  lk_fo_o_gold();
}
static void lk_fo_chhook(void) { static int done; if (done) return; done = 1;
  lk_fo_o_lcc = func_table_lookup(0x09B008u); lk_fo_o_cco = func_table_lookup(0x09B010u); lk_fo_o_och = func_table_lookup(0x09B00Cu); lk_fo_o_gold = func_table_lookup(0x010328u);
  if (lk_fo_o_lcc && lk_fo_o_cco && lk_fo_o_och && lk_fo_o_gold) { func_table_register(0x09B008u, lk_fo_h_lcc); func_table_register(0x09B010u, lk_fo_h_cco); func_table_register(0x09B00Cu, lk_fo_h_och); func_table_register(0x010328u, lk_fo_h_gold); }
  else fprintf(stderr, "ownfoe: chest functions not found, own chests off\n"); }
static void lk_fo_chshow(int show) {   /* 'after_clear' chests: hidden (Flags1 bit 0: not drawn, CheckOpenChest skips it) until the room is cleared */
  int k, p, c; const lk_or_t *lk_fo_cr = lk_fo_crr(); if (!lk_fo_cr) return;
  for (k = 0; k < 15; k++) { const uint32_t a = 0xFF5480u + 128u * (uint32_t)k; if (bus_read8(a) & 0x80) break;
    if (bus_read8(a + 0x3Bu) == 18 && (c = lk_fo_chfind(bus_read8(a), bus_read8(a + 1u), 0)) >= 0 && lk_fo_cr->chest[c][7]) bus_write8(a + 8u, (uint8_t)(show ? (bus_read8(a + 8u) & ~1) : (bus_read8(a + 8u) | 1))); }
  for (p = 0; p < lk_fo_np; p++) if (p != lk_fo_res) for (k = 0; k < 15 && !(lk_fo_page[p][128 * k] & 0x80); k++) { uint8_t *e = lk_fo_page[p] + 128 * k;
    if (e[0x3B] == 18 && (c = lk_fo_chfind(e[0], e[1], 0)) >= 0 && lk_fo_cr->chest[c][7]) e[8] = (uint8_t)(show ? (e[8] & ~1) : (e[8] | 1)); }
}
void lk_fo_forget(int f) { if (f >= 0 && f < 208) { const uint32_t a = 0xFF10A6u + (uint32_t)(f >> 3); bus_write8(a, (uint8_t)(bus_read8(a) & ~(1 << (f & 7)))); } }   /* v15, room editor 'Test room': the room's 'cleared' bit off */
static void lk_fo_gatesshow(void) {   /* v15: the gates are loaded hidden (Flags1 bit 0; their own script showed them, it is idle now): visible from the first game loop step */
  int k, p;
  for (k = 0; k < 15; k++) { const uint32_t a = 0xFF5480u + 128u * (uint32_t)k; const int t = bus_read8(a + 0x3Bu); if (bus_read8(a) & 0x80) break;
    if ((t == 103 || t == 104) && bus_read8(a) != 0x7F) bus_write8(a + 8u, (uint8_t)(bus_read8(a + 8u) & ~1)); }
  for (p = 0; p < lk_fo_np; p++) if (p != lk_fo_res) for (k = 0; k < 15 && !(lk_fo_page[p][128 * k] & 0x80); k++) { uint8_t *e = lk_fo_page[p] + 128 * k;
    if ((e[0x3B] == 103 || e[0x3B] == 104) && e[0] != 0x7F) e[8] &= (uint8_t)~1; }
}
/* ---- v29 (2026-12-18, user: floor switches you jump on, brown -> red, that trigger things in this or another room; RPG Maker style 'switches' on / off): SWITCHES ----
   A switch = bit n (0..207) of the $FF10A6.. pool (saved with the slot, shared with the cleared / chest marks; the editor hands out free numbers).
   Floor switches (room file "plates") are the original entities 85 (round) / 84 (square) with behaviour 0; pressed = Nigel stands on it (his +30 SpriteUnderneath link
   names its slot) -> facing SW ($80, the red picture, as EB_ActivateSwitch $018C1C) + the game's switch sound (inline word $018C26) + its actions; 'hold' ones go back
   (facing NE, as EB_ResetSwitch $018C2C) when he steps off. Exits (lock2) / chests (chest2) follow their switch every step. */
static uint32_t lk_fo_kca[32]; static uint16_t lk_fo_kcw[32]; static int lk_fo_kty[32], lk_fo_ksh[32], lk_fo_gex[32], lk_fo_gey[32];   /* v39 key doors: door cell address / word / floor type */
static int lk_fo_lk2[32][3], lk_fo_lsh[32], lk_fo_gp[32], lk_fo_gs[32], lk_fo_clr; static uint8_t lk_fo_gsv[32][128]; static uint32_t lk_fo_lca[32]; static uint16_t lk_fo_lcw[32];   /* per locked exit: clear / switch / open-when, shut now, its gate (page, slot; -1 = none), the gate's bytes, door cell address + word; clr = the room runs the 'cleared' check */
static int lk_fo_npl, lk_fo_pl[16][7], lk_fo_pp[16], lk_fo_ps[16], lk_fo_pdn[16], lk_fo_pfired, lk_fo_pct[16];   /* v37: pct = something stands on a TOGGLE switch now (pl[5] == 2; pdn = its state) */
static int lk_fo_chrm = -1;   /* v32 CHURCH (user 2026-12-18: books + priest as in the original, saving / cures): the own room that holds a church priest (type 16 as a real entity) */
static gen_func_t lk_fo_o_dl[5]; static const uint32_t lk_fo_dla[5] = { 0x025272u, 0x024D0Cu, 0x024B48u, 0x009BD0u, 0x009BFEu };   /* GetDialogueForRoom, FindShopScriptEntry, RunShopSpecialItemScript: they read g_RmNum2 $FF1206; v33: the shop theft checks at a room exit (sub_9BD0 / sub_9BFE) read g_RmNum1 $FF1204 */
static void lk_fo_dlcall(int k) {   /* v32: in an own church these look the ROOM up as the Massan church 597 (its dialogue table: the priest = shopkeeper; its shop script entry; the books are generic $FFFF shop entries) */
  if (k >= 3) {   /* v33: the shop exit checks of RoomTransitionHandler $0061EC, as sub_9BD0 / sub_9BFE do, with 'room in the Shops list' = 'this is the own church'; g_RmNum1 itself
                     is NOT changed (the text runs for many frames inside the call and the own-room renderer reads g_RmNum1: a swapped number blanked the room) */
    const int r1 = (bus_read8(0xFF1204u) << 8) | bus_read8(0xFF1205u), f = (bus_read8(0xFF5404u) + 0x40) & 0xC0;   /* Player_RotationAndSize + $40 */
    if (lk_fo_chrm < 0 || r1 != lk_fo_chrm) { lk_fo_o_dl[k](); return; }
    if (k == 3) { if (f < 0x80) func_table_jsr(0x022EA4u, 0x009BFAu); return; }   /* facing A: sub_22EA4 -> sub_24A3C */
    if (f >= 0x80) { if ((bus_read8(0xFF542Du) & 0xC0) == 0xC0) func_table_jsr(0x022EB4u, 0x009C38u); else func_table_jsr(0x022EA8u, 0x009C40u); }   /* facing B: carrying = theft (sub_22EB4), else the farewell (sub_22EA8) */
    return; }
  { const int cur = (bus_read8(0xFF1206u) << 8) | bus_read8(0xFF1207u), sw = lk_fo_chrm >= 0 && cur == lk_fo_chrm;
  if (sw) bus_write16(0xFF1206u, 597); lk_fo_o_dl[k](); if (sw) bus_write16(0xFF1206u, (uint16_t)cur); } }
static void lk_fo_dl0(void) { lk_fo_dlcall(0); } static void lk_fo_dl1(void) { lk_fo_dlcall(1); } static void lk_fo_dl2(void) { lk_fo_dlcall(2); } static void lk_fo_dl3(void) { lk_fo_dlcall(3); } static void lk_fo_dl4(void) { lk_fo_dlcall(4); }
static void lk_fo_dlhook(void) { static int done; int k; static void (*const dh[5])(void) = { lk_fo_dl0, lk_fo_dl1, lk_fo_dl2, lk_fo_dl3, lk_fo_dl4 }; if (done) return; done = 1;   /* v32: once, when the first own church loads */
  for (k = 0; k < 5; k++) { lk_fo_o_dl[k] = func_table_lookup(lk_fo_dla[k]); if (lk_fo_o_dl[k]) func_table_register(lk_fo_dla[k], dh[k]); else fprintf(stderr, "ownfoe: $%06X not found, own churches off\n", (unsigned)lk_fo_dla[k]); } }
static int lk_fo_nli; static int16_t lk_fo_li[12][4]; static int8_t lk_fo_lisc[12]; static uint8_t lk_fo_pscr[8][128];   /* v40: lisc = the platform index of a list entry (-1 = a lifted thing) + the platforms' scripts */   /* v31: things Nigel lifts (type, cell x, y, floor height) */
static int lk_fo_islift(int t) { return t == 22 || t == 17 || t == 19 || t == 209 || (t >= 225 && t <= 228); }   /* v32: + the church books (item entities $C0 + item: awakening $11, detox $21, anti-curse $22, record $23, spell $24) */   /* v31: crate / vase (the catalogue's group 4) + the small grey ball 19 (liftable in the original, but with behaviour 0 it rolls off NE at 4 units per frame in an open room: not in the catalogue yet, 2026-12-18) */   /* floor switches of the room: record (cell x, y, h, kind, switch, hold, acts), page / slot, down now */
static void lk_fo_swset(int f, int v) { if (f >= 0 && f < 208) { const uint32_t a = 0xFF10A6u + (uint32_t)(f >> 3); bus_write8(a, (uint8_t)(v ? (bus_read8(a) | (1 << (f & 7))) : (bus_read8(a) & ~(1 << (f & 7))))); } }
static uint8_t lk_fo_eget(int p, int k, int o) { return (p < 0 || p == lk_fo_res) ? bus_read8(0xFF5480u + 128u * (uint32_t)k + (uint32_t)o) : lk_fo_page[p][128 * k + o]; }   /* an entity of a page (p -1 = the slots of a one-page room) */
static void lk_fo_eset(int p, int k, int o, uint8_t v) { if (p < 0 || p == lk_fo_res) bus_write8(0xFF5480u + 128u * (uint32_t)k + (uint32_t)o, v); else lk_fo_page[p][128 * k + o] = v; }
static int lk_fo_efind(int t0, int t1, int x, int y, int *pp, int *ps) {   /* the entity of type t0 / t1 at this cell: its page + slot */
  int p, k; const int np = lk_fo_np > 0 ? lk_fo_np : 1;
  for (p = 0; p < np; p++) for (k = 0; k < 15; k++) { const int pg = lk_fo_np > 0 ? p : -1, t = lk_fo_eget(pg, k, 0x3B); if (lk_fo_eget(pg, k, 0) & 0x80) break;
    if ((t == t0 || t == t1) && lk_fo_eget(pg, k, 0) == x && lk_fo_eget(pg, k, 1) == y) { *pp = pg; *ps = k; return 1; } }
  *pp = -1; *ps = -1; return 0;
}
static void lk_fo_snd(uint32_t pc) { M68kContext sv = g_m68k; g_m68k.pc = pc; recomp_m68k_exception(32 + 0); g_m68k = sv; }   /* the game's own trap #0 sound site (inline sound word at pc) */
static void lk_fo_face(int p, int k, uint8_t f) {   /* a floor switch's facing (bits 7-6 of +4) + its picture, as EB_TurnSW / EB_TurnNE -> UpdateEntityFacingAnim $017F0A */
  lk_fo_eset(p, k, 4, (uint8_t)((lk_fo_eget(p, k, 4) & 0x3F) | f));
  if (p < 0 || p == lk_fo_res) { M68kContext sv = g_m68k; g_m68k.a[5] = 0xFF5480u + 128u * (uint32_t)k; func_table_jsr(0x017F0Au, 0x0248B2u); g_m68k = sv; }
  else { lk_fo_eset(p, k, 0x0A, (uint8_t)(lk_fo_eget(p, k, 0x0A) | 0x80)); lk_fo_eset(p, k, 0x48, (uint8_t)(lk_fo_eget(p, k, 0x48) | 0x80)); }
}
static void lk_fo_gate(int k, int show) {   /* the gate of locked exit k: shown (its bytes as loaded, drawn) or gone (X / Y $7F + Flags1 bit 0, as the original hides) */
  int o; const int p = lk_fo_gp[k], sl = lk_fo_gs[k]; if (sl < 0) return;
  if (show) { for (o = 0; o < 128; o++) lk_fo_eset(p, sl, o, lk_fo_gsv[k][o]); lk_fo_eset(p, sl, 8, (uint8_t)(lk_fo_gsv[k][8] & ~1)); }
  else { lk_fo_eset(p, sl, 0, 0x7F); lk_fo_eset(p, sl, 1, 0x7F); lk_fo_eset(p, sl, 8, (uint8_t)(lk_fo_eget(p, sl, 8) | 1)); }
}
static int lk_fo_wantshut(int k) {   /* exit k should be shut now */
  if (lk_fo_lk2[k][0] && !lk_fo_open && !lk_fo_hold) return 1;   /* "locked": until the room is cleared (not while a trigger holds the fight) */
  if (lk_fo_lk2[k][1] >= 0 && lk_fo_cbit(lk_fo_lk2[k][1]) != (lk_fo_lk2[k][2] != 0)) return 1;   /* "switch": open only while the switch is on / off */
  return 0;
}
/* v39: KEY DOORS - the game's own key use (ItemUseKey $008B04 -> CheckUnlockDoor, PostUseKey -> UnlockDoor; both read LockedDoorSpriteFlags, original rooms only) answered for own rooms */
static gen_func_t lk_fo_o_cud, lk_fo_o_ud;
static int lk_fo_keyat(void) {   /* the key door whose floor cell (in front, inside the room) Nigel stands on; -1 none */
  int k; const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205), px = bus_read8(0xFF5400u), py = bus_read8(0xFF5401u);
  if (rm != lk_fo_lroom) return -1;
  for (k = 0; k < lk_fo_nlk; k++) if ((lk_fo_lk[k][2] & 24) && lk_fo_lk[k][0] == px && lk_fo_lk[k][1] == py) return k;   /* (the door cell = the key door floor while shut) */
  return -1;
}
int lk_fo_haskey(int room) { int k; if (room != lk_fo_lroom) return 0; for (k = 0; k < lk_fo_nlk; k++) if (lk_fo_lk[k][2] & 8) return 1; return 0; }   /* v39: the Modern HUD shows the key count here (patch_autokey.py lk_ak_dungeon) */
static void lk_fo_h_cud(void) { const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); int k;
  if (!lk_or_get(rm)) { lk_fo_o_cud(); return; }
  k = lk_fo_keyat(); g_m68k.flag_C = (k >= 0 && lk_fo_wantshut(k)) ? 1 : 0;
  printf("ownfoe: frame %ld room %d: key door check at %d,%d -> %s\n", platform_frame_number(), rm, bus_read8(0xFF5400u), bus_read8(0xFF5401u), g_m68k.flag_C ? "locked door" : "none"); fflush(stdout); }
static void lk_fo_h_ud(void) { const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); int k;
  if (!lk_or_get(rm)) { lk_fo_o_ud(); return; }
  k = lk_fo_keyat(); if (k >= 0 && lk_fo_lk2[k][1] >= 0) { lk_fo_swset(lk_fo_lk2[k][1], 1); printf("ownfoe: frame %ld room %d: key door %d unlocked (switch %d on)\n", platform_frame_number(), rm, k, lk_fo_lk2[k][1]); fflush(stdout); } }
static void lk_fo_keyhook(void) { if (!lk_fo_o_pit) { lk_fo_o_pit = func_table_lookup(0x00634Au); if (lk_fo_o_pit) func_table_register(0x00634Au, lk_fo_h_pit); }   /* v41 */
  if (lk_fo_o_cud) return; lk_fo_o_cud = func_table_lookup(0x01A4A4u); lk_fo_o_ud = func_table_lookup(0x01A4BCu);
  if (lk_fo_o_cud && lk_fo_o_ud) { func_table_register(0x01A4A4u, lk_fo_h_cud); func_table_register(0x01A4BCu, lk_fo_h_ud); } else { lk_fo_o_cud = NULL; fprintf(stderr, "ownfoe: CheckUnlockDoor / UnlockDoor not found (key doors)\n"); } }
static void lk_fo_chupd(void) {   /* chests: 'after_clear' ones hidden until cleared, 'switch' ones only while their switch is on / off (Flags1 bit 0: not drawn, CheckOpenChest skips it) */
  int k, p, c; const lk_or_t *lk_fo_cr = lk_fo_crr(); const int np = lk_fo_np > 0 ? lk_fo_np : 1; if (!lk_fo_cr) return;
  for (p = 0; p < np; p++) for (k = 0; k < 15; k++) { const int pg = lk_fo_np > 0 ? p : -1; if (lk_fo_eget(pg, k, 0) & 0x80) break;
    if (lk_fo_eget(pg, k, 0x3B) == 18 && (c = lk_fo_chfind(lk_fo_eget(pg, k, 0), lk_fo_eget(pg, k, 1), 0)) >= 0) {
      const int show = (!lk_fo_cr->chest[c][7] || lk_fo_open) && (lk_fo_cr->chest2[c][0] < 0 || lk_fo_cbit(lk_fo_cr->chest2[c][0]) == (lk_fo_cr->chest2[c][1] != 0));
      const uint8_t f = lk_fo_eget(pg, k, 8), nf = (uint8_t)(show ? (f & ~1) : (f | 1)); if (nf != f) lk_fo_eset(pg, k, 8, nf); } }
}
typedef struct { int n[32]; char *p[32][LKR_PAGES]; } lk_fo_tx_t;   /* v30: the "text" pages per own room: trigger area t = [t], floor switch q = [16 + q] (the same order as lk_or_t trig / plate) */
static lk_fo_tx_t *lk_fo_tx[LK_OR_MAX];
static void lk_fo_taketext(int room, lkr_room *R) {   /* lk_or_json: the composed room's pages are taken over (the old ones of this room freed: no text box is open while a room file is read) */
  lk_fo_tx_t *o; int i, k, any = 0;
  if (room < 0 || room >= LK_OR_MAX) return;
  if ((o = lk_fo_tx[room])) { for (i = 0; i < 32; i++) for (k = 0; k < o->n[i]; k++) free(o->p[i][k]); free(o); lk_fo_tx[room] = NULL; }
  for (i = 0; i < 16; i++) any |= R->trig[i].npage | R->plate[i].npage; if (!any) return;
  o = (lk_fo_tx_t *)calloc(1, sizeof *o); if (!o) return;
  for (i = 0; i < 16; i++) { o->n[i] = R->trig[i].npage; memcpy(o->p[i], R->trig[i].page, sizeof o->p[i]); R->trig[i].npage = 0;
    o->n[16 + i] = R->plate[i].npage; memcpy(o->p[16 + i], R->plate[i].page, sizeof o->p[16 + i]); R->plate[i].npage = 0; }
  lk_fo_tx[room] = o;
}
extern void lk_of_say(char *const *page, int n);   /* tools/patch_ownfig.py v8 */
extern void lk_sc_start(int n); extern int lk_sc_on(void);   /* tools/patch_ownscene.py */
static void lk_fo_acts(int acts, int sw, int undo, const char *who, int i) {   /* the actions of a trigger area / floor switch (undo: a 'hold' floor switch let go: its switch back) */
  if (acts & LKR_TA_SWON) lk_fo_swset(sw, !undo);
  if (acts & LKR_TA_SWOFF) lk_fo_swset(sw, undo);
  if ((acts & LKR_TA_FIGHT) && !undo) lk_fo_hold = 0;   /* 'fight': the gates shut (lk_fo_lockstep, this step) and wave 1 comes */
  printf("ownfoe: frame %ld: %s %d %s: actions %d, switch %d now %s\n", platform_frame_number(), who, i, undo ? "let go" : "fired", acts, sw, sw < 0 ? "-" : lk_fo_cbit(sw) ? "on" : "off"); fflush(stdout);
  if ((acts & LKR_TA_TEXT) && !undo) {   /* v30 'text': the pages in the text box (the game loop waits until the last page is closed) */
    const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205), ix = (who[0] == 'f' ? 16 : 0) + i; const lk_fo_tx_t *o = rm >= 0 && rm < LK_OR_MAX ? lk_fo_tx[rm] : NULL;
    if (o && ix >= 0 && ix < 32 && o->n[ix] > 0) { printf("ownfoe: frame %ld: %s %d: text box, %d page(s)\n", platform_frame_number(), who, i, o->n[ix]); fflush(stdout); lk_of_say(o->p[ix], o->n[ix]); } }
  if ((acts & LKR_TA_SCENE) && !undo) { const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205), ix = (who[0] == 'f' ? 16 : 0) + i; const lk_or_t *r = lk_or_get(rm); if (r && ix >= 0 && ix < 32) lk_sc_start(r->scn[ix]); }   /* v45 */
}
static void lk_fo_platestep(void) {   /* floor switches: Nigel on one = pressed */
  int q; const int link = (bus_read8(0xFF5430u) << 8) | bus_read8(0xFF5431u);
  { static int ol = -1; if (lk_fo_dbg > 0 && link != ol) { printf("ownfoe: frame %ld: Nigel's SpriteUnderneath (+30) = %04X\n", platform_frame_number(), link); fflush(stdout); } ol = link; }   /* test aid (LANDSTALKER_OWNFOE_LOG) */
  if (lk_fo_dbg > 0 && lk_fo_npl && platform_frame_number() % 20 == 0) { printf("ownfoe: frame %ld: floor switch 0 in page %d slot %d (slots hold page %d of %d), Nigel at %d,%d\n", platform_frame_number(), lk_fo_pp[0], lk_fo_ps[0], lk_fo_res, lk_fo_np, bus_read8(0xFF5400u), bus_read8(0xFF5401u)); fflush(stdout); }   /* test aid (LANDSTALKER_OWNFOE_LOG) */
  for (q = 0; q < lk_fo_npl; q++) { int on; if (lk_fo_ps[q] < 0) continue;
    on = (lk_fo_pp[q] < 0 || lk_fo_pp[q] == lk_fo_res) && link == 0x80 * (lk_fo_ps[q] + 1);
    if (!on && bus_read8(0xFF5400u) == lk_fo_pl[q][0] && bus_read8(0xFF5401u) == lk_fo_pl[q][1]) {   /* (bug test: in a room with enemy pages the +30 link never came although Nigel stood on the switch's cell; the switch is 1 unit high: his cell + his Z at its height (not in a jump over it) count too) */
      const int nz = (bus_read8(0xFF5412u) << 8) | bus_read8(0xFF5413u), pz = (lk_fo_eget(lk_fo_pp[q], lk_fo_ps[q], 0x12) << 8) | lk_fo_eget(lk_fo_pp[q], lk_fo_ps[q], 0x13); on = nz >= pz - 2 && nz <= pz + 4; }   /* (+30 = the offset from $FF5400 of the entity he stands on, $FFFF none; measured: slot 6 -> $0380) */
    if (!on) { int k; const int pg = lk_fo_pp[q], res = pg < 0 || pg == lk_fo_res;   /* v31: any other entity of the switch's page standing on it presses it too (a crate / vase set down on it, as in the original): its +30 link names the switch's slot, or it stands on the switch's cell at its height and nobody carries it; a page out of the slots is read from its page memory (its crate stays on the switch there: the switch must not let go when the slots change page) */
      const int pz = (lk_fo_eget(pg, lk_fo_ps[q], 0x12) << 8) | lk_fo_eget(pg, lk_fo_ps[q], 0x13), cr = res ? (bus_read8(0xFF120Cu) << 8) | bus_read8(0xFF120Du) : 0;
      for (k = 0; k < 15 && !on; k++) { int ez;
        if (lk_fo_eget(pg, k, 0) & 0x80) break; if (k == lk_fo_ps[q] || lk_fo_eget(pg, k, 0) == 0x7F || (lk_fo_eget(pg, k, 8) & 1) || cr == 0x80 * (k + 1)) continue;
        if (((lk_fo_eget(pg, k, 0x30) << 8) | lk_fo_eget(pg, k, 0x31)) == 0x80 * (lk_fo_ps[q] + 1)) { on = 1; break; }
        ez = (lk_fo_eget(pg, k, 0x12) << 8) | lk_fo_eget(pg, k, 0x13);
        if (lk_fo_islift(lk_fo_eget(pg, k, 0x3B)) && lk_fo_eget(pg, k, 0) == lk_fo_pl[q][0] && lk_fo_eget(pg, k, 1) == lk_fo_pl[q][1] && ez >= pz - 2 && ez <= pz + 4) on = 1; }
      if (on && lk_fo_dbg > 0 && !lk_fo_pdn[q]) { printf("ownfoe: frame %ld: floor switch %d pressed by an entity\n", platform_frame_number(), q); fflush(stdout); } }   /* test aid (LANDSTALKER_OWNFOE_LOG) */
    if (lk_fo_pl[q][5] == 2) { if (on && !lk_fo_pct[q]) { lk_fo_pdn[q] = !lk_fo_pdn[q]; lk_fo_face(lk_fo_pp[q], lk_fo_ps[q], lk_fo_pdn[q] ? 0x80 : 0x00); lk_fo_snd(0x018C26u); lk_fo_acts(lk_fo_pl[q][6], lk_fo_pl[q][4], !lk_fo_pdn[q], "floor switch", q); if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld: toggle floor switch %d now %s\n", platform_frame_number(), q, lk_fo_pdn[q] ? "on" : "off"); fflush(stdout); } }   /* v37 TOGGLE (user 2026-12-18): every new press flips it; off = the action backwards */
      lk_fo_pct[q] = on; continue; }
    if (on && !lk_fo_pdn[q]) { lk_fo_pdn[q] = 1; lk_fo_face(lk_fo_pp[q], lk_fo_ps[q], 0x80); lk_fo_snd(0x018C26u);
      if (lk_fo_pl[q][5] || !((lk_fo_pfired >> q) & 1)) lk_fo_acts(lk_fo_pl[q][6], lk_fo_pl[q][4], 0, "floor switch", q); lk_fo_pfired |= 1 << q; }   /* (a 'stay' one acts once per visit) */
    if (lk_fo_dbg > 0 && platform_frame_number() % 20 == 10) { printf("ownfoe: frame %ld: floor switch %d kind %d down %d on %d\n", platform_frame_number(), q, lk_fo_pl[q][5], lk_fo_pdn[q], on); fflush(stdout); }   /* test aid (LANDSTALKER_OWNFOE_LOG): the switch state */
    else if (!on && lk_fo_pdn[q] && lk_fo_pl[q][5]) { lk_fo_pdn[q] = 0; lk_fo_face(lk_fo_pp[q], lk_fo_ps[q], 0x00); lk_fo_acts(lk_fo_pl[q][6], lk_fo_pl[q][4], 1, "floor switch", q); } }
}
static int lk_fo_inway(int k) {   /* v43: Nigel stands in the opening of exit k or outside it (he is just coming in): the gate must not shut yet.  A gate's middle = its cell's middle, its hit box reaches 15 to each side, Nigel's 7 (RAM +18..+1E): he is clear of it from 23 units further in (nearer = both stuck for good), so 24; 48 to the side = both lanes of an exit wait together.  Not for key doors */
  const int d = lk_fo_lk[k][2] & 3, dx = lk_fo_w(0xFF5414u) - (lk_fo_lk[k][0] * 16 + 8), dy = lk_fo_w(0xFF5416u) - (lk_fo_lk[k][1] * 16 + 8);
  if (lk_fo_lk[k][2] & 24) return 0;
  return d == 0 ? dy < 24 && abs(dx) < 48 : d == 2 ? dy > -24 && abs(dx) < 48 : d == 3 ? dx < 24 && abs(dy) < 48 : dx > -24 && abs(dy) < 48; }
static int lk_fo_gateclear(int k) {   /* v44: gate k is about to shut: every live enemy in its reach is pushed straight into the room until it is clear; 0 = no place for one now, the gate waits (tried again next step).  Reach = the gate's 15 + the enemy's own half box, as lk_fo_inway */
  static const int in[4][2] = { { 0, 1 }, { -1, 0 }, { 0, -1 }, { 1, 0 } }; const int d = lk_fo_lk[k][2] & 3, gx = lk_fo_lk[k][0] * 16 + 8, gy = lk_fo_lk[k][1] * 16 + 8, np = lk_fo_np > 0 ? lk_fo_np : 1; int p, j, ok = 1;
  #define LK_FO_G(o) lk_fo_eget(pg, j, o)
  #define LK_FO_G2(o) ((LK_FO_G(o) << 8) | LK_FO_G((o) + 1))
  if (lk_fo_lk[k][2] & 24) return 1;   /* key doors: their block stands outside the room */
  for (p = 0; p < np; p++) for (j = 0; j < 15; j++) { const int pg = lk_fo_np > 0 ? p : -1; int cx, cy, h, push, nx, ny, q, i, bad = 0, sx, sy; uint16_t w0;
    if (LK_FO_G(0) & 0x80) break;
    if (LK_FO_G(0) == 0x7F || (LK_FO_G(8) & 1) || !(LK_FO_G(0x0C) & 0x80) || LK_FO_G(0) >= 74 || LK_FO_G(1) >= 74) continue;
    cx = LK_FO_G(0) * 16 + LK_FO_G(2); cy = LK_FO_G(1) * 16 + LK_FO_G(3); h = abs(LK_FO_G2(0x1A) - LK_FO_G2(0x18)) / 2; if (h < 7 || h > 24) h = 7;
    if (abs(cx - gx) > 15 + h || abs(cy - gy) > 15 + h) continue;
    push = 15 + h + 2 - ((cx - gx) * in[d][0] + (cy - gy) * in[d][1]); nx = cx + in[d][0] * push; ny = cy + in[d][1] * push;
    w0 = (uint16_t)lk_fo_w(0xFFD192u + 2u * (uint32_t)(LK_FO_G(1) * 74 + LK_FO_G(0)));
    for (q = 0; q < 5 && !bad; q++) { const int x = (nx + (q == 4 ? 0 : (q & 1) ? h : -h)) >> 4, y = (ny + (q == 4 ? 0 : (q & 2) ? h : -h)) >> 4; uint16_t w; if (x < 0 || y < 0 || x >= 74 || y >= 74) { bad = 1; break; }
      w = (uint16_t)lk_fo_w(0xFFD192u + 2u * (uint32_t)(y * 74 + x)); bad |= (w & 0x4000) != 0 || ((w ^ w0) & 0x0F00) != 0; }   /* the same height, not blocked */
    if (abs(lk_fo_w(0xFF5414u) - nx) < h + 8 && abs(lk_fo_w(0xFF5416u) - ny) < h + 8) bad = 1;   /* Nigel there */
    for (q = 0; q < np && !bad; q++) { const int qg = lk_fo_np > 0 ? q : -1; for (i = 0; i < 15; i++) { if (lk_fo_eget(qg, i, 0) & 0x80) break; if ((q == p && i == j) || lk_fo_eget(qg, i, 0) == 0x7F || (lk_fo_eget(qg, i, 8) & 1) || lk_fo_eget(qg, i, 0x3B) == 103 || lk_fo_eget(qg, i, 0x3B) == 104) continue;
        if (abs(lk_fo_eget(qg, i, 0) * 16 + lk_fo_eget(qg, i, 2) - nx) < h + 8 && abs(lk_fo_eget(qg, i, 1) * 16 + lk_fo_eget(qg, i, 3) - ny) < h + 8) { bad = 1; break; } } }
    if (bad) { ok = 0; continue; }
    sx = nx - cx; sy = ny - cy; { const int hx = (nx >> 4) - (cx >> 4), hy = (ny >> 4) - (cy >> 4); int v;   /* every field that comes from the place (as lk_fo_relocate), here by units */
      lk_fo_eset(pg, j, 0, (uint8_t)(nx >> 4)); lk_fo_eset(pg, j, 1, (uint8_t)(ny >> 4)); lk_fo_eset(pg, j, 2, (uint8_t)(nx & 15)); lk_fo_eset(pg, j, 3, (uint8_t)(ny & 15));
      { static const uint8_t ox[3] = { 0x14, 0x18, 0x1A }, oy[3] = { 0x16, 0x1C, 0x1E }; for (i = 0; i < 3; i++) { v = LK_FO_G2(ox[i]) + sx; lk_fo_eset(pg, j, ox[i], (uint8_t)(v >> 8)); lk_fo_eset(pg, j, ox[i] + 1, (uint8_t)v); v = LK_FO_G2(oy[i]) + sy; lk_fo_eset(pg, j, oy[i], (uint8_t)(v >> 8)); lk_fo_eset(pg, j, oy[i] + 1, (uint8_t)v); } }
      v = LK_FO_G2(0x28) + 2 * hx + 148 * hy; lk_fo_eset(pg, j, 0x28, (uint8_t)(v >> 8)); lk_fo_eset(pg, j, 0x29, (uint8_t)v); }
    printf("ownfoe: frame %ld room %d: gate %d shuts, enemy (type %d) pushed from %d,%d to %d,%d\n", platform_frame_number(), lk_fo_lroom, k, LK_FO_G(0x3B), cx, cy, nx, ny); fflush(stdout); }
  #undef LK_FO_G
  #undef LK_FO_G2
  return ok; }
static void lk_fo_lockstep(void) {   /* once per game loop step in an own room with locked exits / switch exits / chests that wait / floor switches (v29: every exit for itself) */
  int k; const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205);
  if (rm != lk_fo_lroom) return;
  if (lk_fo_lnew) { lk_fo_lnew = 0;   /* first step (the height map is loaded): find the gates / floor switches */
    for (k = 0; k < lk_fo_nlk; k++) { int x = lk_fo_lk[k][0], y = lk_fo_lk[k][1]; int o;
      lk_fo_lca[k] = 0; lk_fo_lsh[k] = 0; if (x < 0 || y < 0 || x >= 74 || y >= 74) continue;
      if (lk_fo_lk[k][2] & 24) { const int d = lk_fo_lk[k][2] & 3; lk_fo_kca[k] = 0xFFD192u + 2u * (uint32_t)(y * 74 + x); lk_fo_kcw[k] = (uint16_t)lk_fo_w(lk_fo_kca[k]); lk_fo_kty[k] = (d == 1 || d == 3) ? 0x26 : 0x27; lk_fo_ksh[k] = -1;   /* v39 key door: its door cell (the exit's typed cell) becomes the key door floor while shut */
        x += lk_fo_ox[d]; y += lk_fo_oy[d]; } else lk_fo_kca[k] = 0;
      { int ex = lk_fo_lk[k][0], ey = lk_fo_lk[k][1]; if (lk_fo_lk[k][2] & 8) { const int d = lk_fo_lk[k][2] & 3; ex += (d == 1 ? 2 : 0) + ((d == 0 || d == 2) ? 1 : 0); ey += (d == 2 ? 2 : 0) + ((d == 1 || d == 3) ? 1 : 0); } lk_fo_gex[k] = ex; lk_fo_gey[k] = ey; }   /* (the door's cell as gaterec placed it) */
      lk_fo_lca[k] = 0xFFD192u + 2u * (uint32_t)(y * 74 + x); lk_fo_lcw[k] = (uint16_t)lk_fo_w(lk_fo_lca[k]);
      if ((lk_fo_lk[k][2] & 8) ? lk_fo_efind(108, 108, lk_fo_gex[k], lk_fo_gey[k], &lk_fo_gp[k], &lk_fo_gs[k]) : lk_fo_efind(103, 104, x, y, &lk_fo_gp[k], &lk_fo_gs[k])) { for (o = 0; o < 128; o++) lk_fo_gsv[k][o] = lk_fo_eget(lk_fo_gp[k], lk_fo_gs[k], o); lk_fo_gate(k, 0); } }
    for (k = 0; k < lk_fo_npl; k++) lk_fo_efind(84, 85, lk_fo_pl[k][0], lk_fo_pl[k][1], &lk_fo_pp[k], &lk_fo_ps[k]);
    for (k = 0; k < lk_fo_nli; k++) if (lk_fo_lisc[k] >= 0) { int pp, ps, b; const int q = lk_fo_lisc[k], t = lk_fo_li[k][0] & 0xFF; const uint32_t sa = 0x1FFAB1u + 128u * (uint32_t)q;   /* v40: the platform's script into the free ROM tail, its pointer set */
      if (!lk_fo_efind(t, t, lk_fo_li[k][1], lk_fo_li[k][2], &pp, &ps)) { printf("ownfoe: platform %d (type %d) not found at %d,%d\n", q, t, lk_fo_li[k][1], lk_fo_li[k][2]); continue; }
      for (b = 0; b < 128; b++) lk_rom_poke8(sa + (uint32_t)b, lk_fo_pscr[q][b]);
      for (b = 0; b < 4; b++) { lk_fo_eset(pp, ps, 0x32 + b, (uint8_t)(sa >> (24 - 8 * b))); lk_fo_eset(pp, ps, 0x72 + b, (uint8_t)(sa >> (24 - 8 * b))); }
      lk_fo_eset(pp, ps, 0x2B, lk_fo_pscr[q][0]); lk_fo_eset(pp, ps, 0x2A, lk_fo_pscr[q][1]);
      printf("ownfoe: frame %ld room %d: platform %d (type %d) at %d,%d moves (script %d bytes at $%06X)\n", platform_frame_number(), rm, q, t, lk_fo_li[k][1], lk_fo_li[k][2], 0, (unsigned)sa); fflush(stdout); }
    if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld room %d: %d exit(s) with gates, %d floor switch(es)\n", platform_frame_number(), rm, lk_fo_nlk, lk_fo_npl); fflush(stdout); } }   /* test aid */
  lk_fo_platestep();
  if (lk_fo_clr && !lk_fo_open && !lk_fo_hold && lk_fo_live() == 0) {   /* cleared: the room's bit */
    lk_fo_open = 1; if (lk_fo_cf >= 0 && lk_fo_cf < 208) lk_fo_swset(lk_fo_cf, 1);
    printf("ownfoe: frame %ld room %d cleared: clear flag %d set\n", platform_frame_number(), rm, lk_fo_cf); fflush(stdout); }
  for (k = 0; k < lk_fo_nlk; k++) { const int sh = lk_fo_wantshut(k) && !(!lk_fo_lsh[k] && (lk_fo_inway(k) || !lk_fo_gateclear(k))); uint16_t w; if (sh == lk_fo_lsh[k] || !lk_fo_lca[k]) continue;
    lk_fo_lsh[k] = sh; w = sh ? (uint16_t)(lk_fo_lcw[k] | 0x4000) : lk_fo_lcw[k];
    if (lk_fo_kca[k]) { const uint16_t kw = sh ? (uint16_t)((lk_fo_kcw[k] & 0x0F00) | lk_fo_kty[k]) : lk_fo_kcw[k]; bus_write8(lk_fo_kca[k], (uint8_t)(kw >> 8)); bus_write8(lk_fo_kca[k] + 1u, (uint8_t)kw); }   /* v39 */ bus_write8(lk_fo_lca[k], (uint8_t)(w >> 8)); bus_write8(lk_fo_lca[k] + 1u, (uint8_t)w); lk_fo_gate(k, sh);
    if (lk_fo_dbg > 0) { printf("ownfoe: frame %ld room %d: exit %d (%d,%d) %s\n", platform_frame_number(), rm, k, lk_fo_lk[k][0], lk_fo_lk[k][1], sh ? "shut" : "open"); fflush(stdout); } }
  lk_fo_chupd();
}
static void lk_fo_trigstep(void) {   /* v28 (2026-12-17, user: 'Nigel steps on an area -> the doors shut and everything starts'; areas are general: more actions later): once per game loop step, Nigel's cell against the room's trigger areas; each area fires once per visit */
  const int rm = (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); int t, x, y;
  if (rm != lk_fo_trm || !lk_fo_trn) return;
  x = bus_read8(0xFF5400u); y = bus_read8(0xFF5401u);   /* the player's cell (entity 0 +0 / +1) */
  for (t = 0; t < lk_fo_trn; t++) if (!((lk_fo_tfired >> t) & 1) && x >= lk_fo_tr[t][0] && x <= lk_fo_tr[t][2] && y >= lk_fo_tr[t][1] && y <= lk_fo_tr[t][3]) {
    lk_fo_tfired |= 1 << t; if ((lk_fo_tr[t][4] & LKR_TA_SCENE) && lk_sc_on()) continue;   /* v45: Nigel led over it by a running scene: used up (else the scene would start itself again at its end) */
    printf("ownfoe: frame %ld room %d: trigger area %d (%d,%d..%d,%d) stepped on at %d,%d\n", platform_frame_number(), rm, t, lk_fo_tr[t][0], lk_fo_tr[t][1], lk_fo_tr[t][2], lk_fo_tr[t][3], x, y);
    lk_fo_acts(lk_fo_tr[t][4], lk_fo_trsw[t], 0, "trigger area", t); }
}
static void lk_fo_fixcells(int n, const int16_t (*cell)[2], uint32_t ret) {   /* v12: slots 0..n-1 at their REAL cells (a record holds 6 bits: room cells >= 52 wrapped), InitX / InitY too, then sub_1038E (centre, hit box, height map offset) */
  int q; for (q = 0; q < n; q++) { const uint32_t a = 0xFF5480u + 128u * (uint32_t)q, sa = g_m68k.a[1];
    bus_write8(a, (uint8_t)cell[q][0]); bus_write8(a + 1u, (uint8_t)cell[q][1]); bus_write8(a + 0x40u, (uint8_t)cell[q][0]); bus_write8(a + 0x41u, (uint8_t)cell[q][1]);
    g_m68k.a[1] = a; func_table_jsr(0x01038Eu, ret); g_m68k.a[1] = sa; }
}
static int lk_fo_loadrec(const uint8_t (*recs)[8], int n, int rm, uint32_t ret) {   /* v4: one call of InitialiseSprites with these records (as v1: donor records + the stand-in room's offset word, both put back) */
  uint8_t save[16 * 8 + 2]; int i, k;
  for (i = 0; i < lk_fo_dlen * 8 + 2; i++) save[i] = bus_read8(lk_fo_dadr + (uint32_t)i);
  for (i = 0; i < n; i++) for (k = 0; k < 8; k++) lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)i + (uint32_t)k, recs[i][k]);
  lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n, 0xFF); lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + 1u, 0xFF);
  { const uint32_t oa = 0x01B090u + 2u * (uint32_t)lk_or_empty, off = lk_fo_dadr - 0x01B932u + 1u; const int o0 = bus_read8(oa), o1 = bus_read8(oa + 1u);
    lk_rom_poke8(oa, (uint8_t)(off >> 8)); lk_rom_poke8(oa + 1u, (uint8_t)off);
    bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8)); bus_write8(0xFF1205, (uint8_t)lk_or_empty);
    lk_fo_loading = 1; bus_write8(0xFF183Cu, 0); func_table_register(0x01953Au, lk_or_o_isp); func_table_jsr(0x01953Au, ret); func_table_register(0x01953Au, lk_or_h_isp); lk_fo_loading = 0;
    bus_write8(0xFF1204, (uint8_t)(rm >> 8)); bus_write8(0xFF1205, (uint8_t)rm);
    lk_rom_poke8(oa, (uint8_t)o0); lk_rom_poke8(oa + 1u, (uint8_t)o1); }
  for (i = 0; i < lk_fo_dlen * 8 + 2; i++) lk_rom_poke8(lk_fo_dadr + (uint32_t)i, save[i]);
  return n;
}
static void lk_fo_rec(const lk_or_t *r, int q2, uint8_t *rec, int16_t *cell) {   /* our record for enemy q2: the template + position (+ v12: its real cell) */
  const int t = r->foe[q2][0] & 0xFF; cell[0] = (int16_t)(r->foe[q2][1] + 12); cell[1] = (int16_t)(r->foe[q2][2] + 12);
  memcpy(rec, lk_fo_tpl[t], 8);
  rec[0] = (uint8_t)(((r->foe[q2][1] + 12) & 0x3F) | ((r->foe[q2][4] & 3) << 6));
  rec[1] = (uint8_t)(((r->foe[q2][2] + 12) & 0x3F) | (rec[1] & 0xC0));
  rec[3] = (uint8_t)(rec[3] | 0xC0);
  rec[6] = (uint8_t)((rec[6] & 0xF0) | (r->foe[q2][3] & 0x0F));
}
static int lk_fo_plrec(int q, uint8_t *rec, int16_t *cell) {   /* v29: our record of floor switch q (template = the first placement of 85 round / 84 square in the original, behaviour 0); pressed look when its switch is on already (a 'stay' one with switch_on) */
  const int t = lk_fo_pl[q][3] ? 84 : 85; int down;
  if (!lk_fo_has[t]) return 0; memcpy(rec, lk_fo_tpl[t], 8);
  lk_fo_pct[q] = 1;   /* v37: a toggle switch needs a step off before the next press counts (Nigel may arrive standing on it) */
  down = lk_fo_pl[q][5] != 1 && lk_fo_pl[q][4] >= 0 && (lk_fo_pl[q][6] & LKR_TA_SWON) && lk_fo_cbit(lk_fo_pl[q][4]);   /* (bug test: not for 'switch_off' ones - every switch starts off, they looked pressed from the start) */
  lk_fo_pdn[q] = down; if (down) lk_fo_pfired |= 1 << q;
  rec[0] = (uint8_t)((lk_fo_pl[q][0] & 0x3F) | (down ? 0x80 : 0x00)); rec[1] = (uint8_t)((lk_fo_pl[q][1] & 0x3F) | (rec[1] & 0xC0)); rec[3] = (uint8_t)(rec[3] | 0xC0);
  rec[6] = (uint8_t)((rec[6] & 0xF0) | (lk_fo_pl[q][2] & 0x0F)); rec[7] = 0; rec[4] = (uint8_t)(rec[4] & ~3);
  cell[0] = (int16_t)lk_fo_pl[q][0]; cell[1] = (int16_t)lk_fo_pl[q][1]; return 1;
}
static int lk_fo_lirec(int q, uint8_t *rec, int16_t *cell) {   /* v31: our record of lifted thing q: the first placement of its type in the original (its liftable bit $40 of byte 2 and its behaviour kept) at this cell / height */
  const int t = lk_fo_li[q][0] & 0xFF;
  if (!lk_fo_has[t]) return 0; memcpy(rec, lk_fo_tpl[t], 8);
  if (lk_fo_lisc[q] >= 0) { rec[0] = (uint8_t)((lk_fo_li[q][1] & 0x3F) | (rec[0] & 0xC0)); rec[1] = (uint8_t)((lk_fo_li[q][2] & 0x3F) | (rec[1] & 0xC0)); rec[3] = (uint8_t)(rec[3] & 0x30);   /* v40 a platform: the template's sub position (corner, as the originals), its own height, gravity off, behaviour 0 (the script comes at the first step) */
    rec[6] = (uint8_t)((rec[6] & 0x40) | 0x80 | (lk_fo_li[q][3] & 0x0F));   /* (not the template's 'appears after the player moved away' bit $20: the wooden platform of room 1 stayed hidden) */ rec[7] = 0; rec[4] = (uint8_t)(rec[4] & ~3); rec[2] = (uint8_t)((rec[2] & ~0x47) | 1);   /* speed 1 (the room 1 template had 0: it 'moved' without moving), not liftable */ cell[0] = lk_fo_li[q][1]; cell[1] = lk_fo_li[q][2]; return 1; }
  rec[0] = (uint8_t)((lk_fo_li[q][1] & 0x3F) | (rec[0] & 0xC0)); rec[1] = (uint8_t)((lk_fo_li[q][2] & 0x3F) | (rec[1] & 0xC0)); rec[3] = (uint8_t)(t == 16 ? (rec[3] & 0x3F) : (rec[3] | 0xC0));   /* (v33: the church priest at the cell centre, sub 8,8 as in room 597) */
  if (lk_fo_islift(t)) rec[2] = (uint8_t)(rec[2] | 0x40); rec[6] = (uint8_t)((rec[6] & 0xF0) | (lk_fo_li[q][3] & 0x0F));   /* (v32: the church priest 16 of this list is not liftable) */
  cell[0] = lk_fo_li[q][1]; cell[1] = lk_fo_li[q][2]; return 1;
}
static int lk_fo_isp_pages(const lk_or_t *r, int rm, uint32_t ret) {   /* v4: more than 15 fighting enemies: one InitialiseSprites call per page */
  uint8_t recs[15][8]; int16_t cells[15][2];   /* (v14: up to 13 with gates) */ int i, n = 0, p = 0, tot = 0;
  lk_fo_hookall(); lk_fo_bn = 0; lk_fo_sn = 0; lk_fo_np = 0; lk_fo_proom2 = -1; lk_fo_wn = 0; lk_fo_wnext = 0; memset(lk_fo_pt, 0, sizeof lk_fo_pt); memset(lk_fo_wst, 0, sizeof lk_fo_wst);
  for (i = 0; i <= r->nfoe; i++) {   /* v5: the waves first, in batches, into the waiting pool */
    const int t = i < r->nfoe ? (r->foe[i][0] & 0xFF) : 0;
    if (i < r->nfoe && (!lk_fo_has[t] || !r->foe[i][5] || lk_fo_wn + n >= 72)) continue;
    if (i < r->nfoe) { if ((lk_fo_tpl[t][1] >> 6) != 2) { int q; for (q = 0; q < lk_fo_pn && lk_fo_ptype[q] != t; q++) ; if (q == lk_fo_pn && lk_fo_pn < LK_FO_NPAL) { lk_fo_ptype[lk_fo_pn] = (uint8_t)t; lk_fo_mkpal(t, lk_fo_ppal[lk_fo_pn]); lk_fo_pn++; } }
      lk_fo_wt[lk_fo_wn + n] = (uint8_t)t; lk_fo_wno[lk_fo_wn + n] = (uint8_t)r->foe[i][5]; lk_fo_rec(r, i, recs[n], cells[n]); n++; }
    if (n == LK_FO_PG || (i == r->nfoe && n > 0)) { int q, j;
      lk_fo_loadrec((const uint8_t (*)[8])recs, n, rm, ret); lk_fo_fixcells(n, (const int16_t (*)[2])cells, ret);
      for (q = 0; q < n; q++) {
        for (j = 0; j < 128; j++) lk_fo_wv[lk_fo_wn][j] = bus_read8(0xFF5480u + 128u * (uint32_t)q + (uint32_t)j); for (j = 0; j < 64; j++) lk_fo_wc[lk_fo_wn][j] = bus_read8(0xFF1440u + 64u * (uint32_t)q + (uint32_t)j); lk_fo_wn++; }
      n = 0; } }
  n = 0;
  for (i = 0; i <= r->nfoe; i++) {
    const int t = i < r->nfoe ? (r->foe[i][0] & 0xFF) : 0;
    if (i < r->nfoe && (!lk_fo_has[t] || r->foe[i][5])) continue;   /* (waves: the pool above) */
    if (i < r->nfoe) { if ((lk_fo_tpl[t][1] >> 6) != 2) { int q; for (q = 0; q < lk_fo_pn && lk_fo_ptype[q] != t; q++) ; if (q == lk_fo_pn && lk_fo_pn < LK_FO_NPAL) { lk_fo_ptype[lk_fo_pn] = (uint8_t)t; lk_fo_mkpal(t, lk_fo_ppal[lk_fo_pn]); lk_fo_pn++; } }
      lk_fo_pt[p < LK_FO_MAXP ? p : 0][n] = (uint16_t)(t + 1); lk_fo_rec(r, i, recs[n], cells[n]); n++; tot++; }
    if (i == r->nfoe) {   /* v31 (bug test 2026-12-18: 4 gates + a floor switch + 12 crates = 5 crates left out): the room's other entities - floor switches + crates / vases first (one page: a crate only presses a switch of its own page), then chests, then gates - fill the last enemy page up to 13; what does not fit goes onto new pages (lk_fo_pickhome brings a page with a chest / switch / crate within 2 cells into the slots) */
      const int nx = lk_fo_npl + lk_fo_nli + r->nchest + lk_fo_nlk; int x, left = 0;
      if (n > 0 && n + lk_fo_npl + lk_fo_nli > 13 && lk_fo_npl + lk_fo_nli <= 13 && p + 1 < LK_FO_MAXP) { lk_fo_loadrec((const uint8_t (*)[8])recs, n, rm, ret); lk_fo_fixcells(n, (const int16_t (*)[2])cells, ret); lk_fo_pcopy(p, 1); p++; n = 0; }   /* (switches + crates together on a fresh page) */
      for (x = 0; x < nx; x++) { int ok;
        if (n == 13) { if (p + 1 >= LK_FO_MAXP) { left = nx - x; break; } lk_fo_loadrec((const uint8_t (*)[8])recs, n, rm, ret); lk_fo_fixcells(n, (const int16_t (*)[2])cells, ret); lk_fo_pcopy(p, 1); p++; n = 0; }
        if (x < lk_fo_npl) ok = lk_fo_plrec(x, recs[n], cells[n]);
        else if (x < lk_fo_npl + lk_fo_nli) ok = lk_fo_lirec(x - lk_fo_npl, recs[n], cells[n]);
        else if (x < lk_fo_npl + lk_fo_nli + r->nchest) ok = lk_fo_chrec(r, x - lk_fo_npl - lk_fo_nli, recs[n], cells[n]);
        else { const int g = x - lk_fo_npl - lk_fo_nli - r->nchest; ok = lk_fo_gaterec(g, recs[n]); if (ok) { lk_fo_gatecell(g, cells[n]); } }   /* (gates: their slots are not ours, lk_fo_pt stays 0; the exits stay shut without them all the same) */
        if (ok) n++; }
      if (left) { printf("ownfoe: %d floor switches / crates / chests / gates left out (all %d pages full)\n", left, LK_FO_MAXP); fflush(stdout); } }
    if ((n == LK_FO_PG || (i == r->nfoe && n > 0)) && p < LK_FO_MAXP) { int q, cx0;
      lk_fo_loadrec((const uint8_t (*)[8])recs, n, rm, ret); lk_fo_fixcells(n, (const int16_t (*)[2])cells, ret);   /* (v12: real cells, then) sub_1038E -> sub_19AC8: centre, hit box, height map offset from the cell (as LoadRoom_0 does for Nigel): the pages not in the slots need them for drawing and the sword test */
      cx0 = (bus_read8(0xFF5494u) << 8) | bus_read8(0xFF5495u);
      if (lk_fo_dbg > 0) { printf("ownfoe: page %d loaded: %d enemies, first at %d,%d centre %d\n", p, n, bus_read8(0xFF5480u), bus_read8(0xFF5481u), cx0); fflush(stdout); }
      lk_fo_pcopy(p, 1); p++; n = 0; } }
  if (p == 0 && lk_fo_wn > 0) { bus_write8(0xFF5480u, 0xFF); lk_fo_pcopy(0, 1); p = 1; }   /* v12: only waves: one empty page (v19: the first wave comes at the first step: nothing lives) */
  { const int loaded = p; int wv2, need = 0;   /* v19: enough pages for the biggest wave (13 free slots per page) */
    for (wv2 = 1; wv2 <= 9; wv2++) { int c2 = 0, i2; for (i2 = 0; i2 < lk_fo_wn; i2++) c2 += lk_fo_wno[i2] == wv2; if ((c2 + 12) / 13 > need) need = (c2 + 12) / 13; }
    need += loaded;   /* (own empty pages for the biggest wave: the loaded pages may still be full - money bags of the dead keep their slots) */
    while (p < need && p < LK_FO_MAXP) { memset(lk_fo_page[p], 0, sizeof lk_fo_page[p]); lk_fo_page[p][0] = 0xFF; memset(lk_fo_pcache[p], 0, sizeof lk_fo_pcache[p]); memset(lk_fo_pt[p], 0, sizeof lk_fo_pt[p]); p++; }
    lk_fo_np = p; lk_fo_res = loaded - 1; lk_fo_home = loaded - 1; lk_fo_proom2 = rm; }
  printf("ownfoe: room %d: %d fighting enemies in %d pages of up to %d, %d waiting as waves\n", rm, tot, p, LK_FO_PG, lk_fo_wn); fflush(stdout);
  func_table_rts(); return 1;
}
static int lk_fo_isp(const lk_or_t *r, int rm, uint32_t ret) {   /* ''' + VER + r''': load the room's fighting enemies through the game's own loader; 0 = none (the caller runs the figure-free room) */
  uint8_t save[16 * 8 + 2]; int16_t cells[16][2]; int n = 0, i, k;
  lk_fo_np = 0; lk_fo_proom2 = -1; lk_fo_wroom = -1; lk_fo_nr = 0; lk_fo_sn = 0; lk_fo_bn = 0; lk_fo_nfin = 0; lk_fo_pend = 0; lk_fo_wn = 0; lk_fo_wnext = 0; lk_fo_proom = -1; lk_fo_pn = 0;   /* v12 (v13: + the colour tables): nothing of an earlier load of this or another own room survives (an emptied room had the old pages back) */
  lk_fo_lroom = -1; lk_fo_nlk = 0; lk_fo_open = 0; lk_fo_lnb = 0; lk_fo_skip = 0; lk_fo_cf = r ? r->cflag : -1;   /* v14 */
  lk_fo_hold = 0; lk_fo_trm = -1; lk_fo_tfired = 0; lk_fo_trn = r ? (r->ntrig < 16 ? r->ntrig : 16) : 0; if (r) { memcpy(lk_fo_tr, r->trig, sizeof lk_fo_tr); memcpy(lk_fo_trsw, r->trsw, sizeof lk_fo_trsw); if (lk_fo_trn) lk_fo_trm = rm; }   /* v28 (v29: every room with areas, switch actions need no fight) */
  lk_fo_npl = 0; lk_fo_pfired = 0; lk_fo_clr = 0; memset(lk_fo_pdn, 0, sizeof lk_fo_pdn); lk_fo_nli = 0; lk_fo_chrm = -1;   /* v29 (v31: + lifts; v32: church) */
  if (r && (r->ntrig || r->nplate || r->nlock || r->nplat) && !lk_fo_o_loop) { lk_fo_o_loop = func_table_lookup(0x001788u); if (lk_fo_o_loop) func_table_register(0x001788u, lk_fo_h_loop); }   /* v29: the step hook also for rooms without enemies (switch areas / exits / floor switches) */
  lk_fo_cr = r; lk_fo_chhook(); lk_fo_keyhook();   /* v16 (v39: + key doors) */
  if (!r) return 0;
  { int k, nsw = 0; for (k = 0; k < r->nlock && k < 32; k++) nsw += r->lock2[k][1] >= 0; if (!r->nfoe && !r->nchest && !r->nplate && !r->nlift && !r->nplat && !nsw) return 0; }   /* v29: switch exits need their gates, floor switches their entities */
  { int aft = 0; for (i = 0; i < r->nchest; i++) aft |= r->chest[i][7]; lk_fo_skip = lk_fo_cbit(r->cflag);
    if (lk_fo_skip) { int k, nsw = 0; for (k = 0; k < r->nlock && k < 32; k++) nsw += r->lock2[k][1] >= 0; printf("ownfoe: room %d was cleared before (flag %d): no enemies, exits open\n", rm, r->cflag); fflush(stdout); lk_fo_open = 1; if (!r->nchest && !r->nplate && !r->nlift && !r->nplat && !nsw) return 0; }   /* (v29: its switch exits / floor switches still load) */   /* v14: the room remembers (v16: its chests still load) */
    lk_fo_scan(); if (lk_fo_donor < 0 || lk_or_empty < 0) return 0;
    { int k, cl = 0, swc = 0; for (k = 0; k < r->nlock && k < 32; k++) cl |= r->lock2[k][0]; for (k = 0; k < r->nchest; k++) swc |= r->chest2[k][0] >= 0;   /* v29: the step runs for every room with exits / chests that wait or floor switches */
      if (aft || swc || r->nlock || r->nplate || r->nplat) { lk_fo_lroom = rm; lk_fo_lnew = 1; } lk_fo_clr = !lk_fo_skip && (cl || aft); }
    { int q; lk_fo_nli = r->nlift < 12 ? r->nlift : 12; for (q = 0; q < 12; q++) lk_fo_lisc[q] = -1; for (q = 0; q < r->nplat && lk_fo_nli < 12; q++) { int j; for (j = 0; j < 4; j++) lk_fo_li[lk_fo_nli][j] = r->plat[q][j]; lk_fo_lisc[lk_fo_nli] = (int8_t)q; memcpy(lk_fo_pscr[q], r->pscr[q], 128); lk_fo_nli++; }   /* v40: the platforms after the lifted things */
      for (q = 0; q < (r->nlift < 12 ? r->nlift : 12); q++) { int j; for (j = 0; j < 4; j++) lk_fo_li[q][j] = r->lift[q][j]; if ((lk_fo_li[q][0] & 0xFF) == 16) { lk_fo_chrm = rm; lk_fo_dlhook(); } } }   /* v31 (v32: a church priest makes it a church) */
    { int q; lk_fo_npl = r->nplate < 16 ? r->nplate : 16; for (q = 0; q < lk_fo_npl; q++) { int j; for (j = 0; j < 7; j++) lk_fo_pl[q][j] = r->plate[q][j]; lk_fo_ps[q] = -1; lk_fo_pp[q] = -1; } }   /* v16: 'after_clear' chests need the clear check even without locked exits */
    if (!lk_fo_skip) { int t, fi = 0; for (t = 0; t < lk_fo_trn; t++) fi |= lk_fo_tr[t][4] & 1; for (t = 0; t < lk_fo_npl; t++) fi |= lk_fo_pl[t][6] & 1;   /* (v29: a floor switch can start the fight too) */   /* v28: a 'fight' area holds the fight; the clear check runs (the room remembers being cleared: its flag) */
      if (fi) { lk_fo_hold = 1; lk_fo_trm = rm; lk_fo_lroom = rm; lk_fo_lnew = 1; lk_fo_clr = 1; printf("ownfoe: room %d: the fight waits for a trigger area\n", rm); fflush(stdout); } } }
  if (!lk_fo_o_loop) { lk_fo_o_loop = func_table_lookup(0x001788u); if (lk_fo_o_loop) func_table_register(0x001788u, lk_fo_h_loop); }   /* v3 (v14: for pages too): after LK_OWNROOM's / LK_OWNFIG's wrappers: all run */
  { int k; for (k = 0; k < r->nlock && k < 32; k++) { lk_fo_lk[k][0] = r->lock[k][0]; lk_fo_lk[k][1] = r->lock[k][1]; lk_fo_lk[k][2] = r->lock[k][2]; lk_fo_lk[k][3] = r->lock[k][3]; lk_fo_lk2[k][0] = r->lock2[k][0]; lk_fo_lk2[k][1] = r->lock2[k][1]; lk_fo_lk2[k][2] = r->lock2[k][2]; } lk_fo_nlk = r->nlock < 32 ? r->nlock : 32;
    if (lk_fo_skip) { int j = 0; for (k = 0; k < lk_fo_nlk; k++) if (lk_fo_lk2[k][1] >= 0) { int q; for (q = 0; q < 4; q++) lk_fo_lk[j][q] = lk_fo_lk[k][q]; for (q = 0; q < 3; q++) lk_fo_lk2[j][q] = lk_fo_lk2[k][q]; lk_fo_lk2[j][0] = 0; j++; } lk_fo_nlk = j; }   /* v29: a cleared room keeps only its switch exits */
    if (lk_fo_nlk) { lk_fo_lroom = rm; lk_fo_lnew = 1; } }   /* v14 */
  for (i = 0; i < lk_fo_dlen * 8 + 2; i++) save[i] = bus_read8(lk_fo_dadr + (uint32_t)i);
  if (lk_fo_dbg < 0) lk_fo_dbg = getenv("LANDSTALKER_OWNFOE_LOG") != NULL;
  lk_fo_proom = rm; lk_fo_pn = 0; lk_fo_np = 0; lk_fo_proom2 = -1;
  { int q; for (q = 0; q < lk_fo_nli; q++) { const int t = lk_fo_li[q][0] & 0xFF;   /* v31: the lifted things' own colours (of their first room in the original) */
      if (lk_fo_has[t] && (lk_fo_tpl[t][1] >> 6) != 2) { int z; for (z = 0; z < lk_fo_pn && lk_fo_ptype[z] != t; z++) ; if (z == lk_fo_pn && lk_fo_pn < LK_FO_NPAL) { lk_fo_ptype[lk_fo_pn] = (uint8_t)t; lk_fo_mkpal(t, lk_fo_ppal[lk_fo_pn]); lk_fo_pn++; } } } }
  { int q; for (q = 0; q < lk_fo_npl; q++) { const int t = lk_fo_pl[q][3] ? 84 : 85;   /* v29: the floor switches' own colours (of their first room in the original, as the enemies) */
      if (lk_fo_has[t] && (lk_fo_tpl[t][1] >> 6) != 2) { int z; for (z = 0; z < lk_fo_pn && lk_fo_ptype[z] != t; z++) ; if (z == lk_fo_pn && lk_fo_pn < LK_FO_NPAL) { lk_fo_ptype[lk_fo_pn] = (uint8_t)t; lk_fo_mkpal(t, lk_fo_ppal[lk_fo_pn]); lk_fo_pn++; } } } }
  { int nf = 0; for (i = 0; i < r->nfoe && !lk_fo_skip; i++) nf += lk_fo_has[r->foe[i][0] & 0xFF] != 0; if (nf + lk_fo_nlk + r->nchest + lk_fo_npl + lk_fo_nli > 15) return lk_fo_isp_pages(r, rm, ret); }   /* (v31: + lifts) */   /* (v29: + floor switches) */   /* (v15: the gates need slots too: before, waves past slot 15 were cut off) */   /* v4: more than one page */
  lk_fo_bn = 0; lk_fo_sn = 0; lk_fo_wroom = -1; lk_fo_nr = 0; if (lk_fo_dbg < 0) lk_fo_dbg = getenv("LANDSTALKER_OWNFOE_LOG") != NULL;
  { int ph; for (ph = 0; ph < 4; ph++) {   /* v16: fighting ones, gates, chests, waves (v3: waves last; v14 gates; v16 chests; a cleared room: chests only) */
    if (ph != 2 && ph != 1 && lk_fo_skip) continue;   /* (v29: a cleared room keeps its switch exits' gates) */
    if (ph == 1) { int g; uint8_t rec[8]; for (g = 0; g < lk_fo_nlk && n < lk_fo_dlen && n < 15; g++) { if (!lk_fo_gaterec(g, rec)) continue;
        for (k = 0; k < 8; k++) lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + (uint32_t)k, rec[k]); { lk_fo_gatecell(g, cells[n]); } lk_fo_st[n] = 4; lk_fo_ty[n] = rec[5]; lk_fo_sl[n] = (uint8_t)n; n++; } continue; }   /* v14: state 4 = a gate (never counted) */
    if (ph == 2) { int c; uint8_t rec[8]; for (c = 0; c < r->nchest && n < lk_fo_dlen && n < 15; c++) { if (!lk_fo_chrec(r, c, rec, cells[n])) continue;
        for (k = 0; k < 8; k++) lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + (uint32_t)k, rec[k]); lk_fo_st[n] = 5; lk_fo_ty[n] = rec[5]; lk_fo_sl[n] = (uint8_t)n; n++; }
      for (c = 0; c < lk_fo_npl && n < lk_fo_dlen && n < 15; c++) { if (!lk_fo_plrec(c, rec, cells[n])) continue;   /* v29: floor switches (state 6) */
        for (k = 0; k < 8; k++) lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + (uint32_t)k, rec[k]); lk_fo_st[n] = 6; lk_fo_ty[n] = rec[5]; lk_fo_sl[n] = (uint8_t)n; n++; }
      for (c = 0; c < lk_fo_nli && n < lk_fo_dlen && n < 15; c++) { if (!lk_fo_lirec(c, rec, cells[n])) continue;   /* v31: things Nigel lifts (state 7) */
        for (k = 0; k < 8; k++) lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + (uint32_t)k, rec[k]); lk_fo_st[n] = 7; lk_fo_ty[n] = rec[5]; lk_fo_sl[n] = (uint8_t)n; n++; } continue; }   /* v16: state 5 = a chest */
    for (i = 0; i < r->nfoe && n < lk_fo_dlen && n < 15; i++) { const int wave = ph == 3, t = r->foe[i][0] & 0xFF; uint8_t rec[8];
      if (!lk_fo_has[t] || (r->foe[i][5] != 0) != wave) continue;   /* (a type the original never places) */
      if ((lk_fo_tpl[t][1] >> 6) != 2) { int q; for (q = 0; q < lk_fo_pn && lk_fo_ptype[q] != t; q++) ; if (q == lk_fo_pn && lk_fo_pn < LK_FO_NPAL) { lk_fo_ptype[lk_fo_pn] = (uint8_t)t; lk_fo_mkpal(t, lk_fo_ppal[lk_fo_pn]); lk_fo_pn++; } }   /* v2: own colours (not for Nigel's line 2) */
      lk_fo_rec(r, i, rec, cells[n]);
      for (k = 0; k < 8; k++) lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + (uint32_t)k, rec[k]);
      lk_fo_st[n] = (uint8_t)wave; lk_fo_ty[n] = (uint8_t)t; lk_fo_sl[n] = (uint8_t)n; lk_fo_wnr[n] = (uint8_t)r->foe[i][5]; n++; } } }
  lk_fo_nr = n;
  lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n, 0xFF); lk_rom_poke8(lk_fo_dadr + 8u * (uint32_t)n + 1u, 0xFF);
  {   /* the game sees the usual figure-free stand-in room (lk_or_empty, as without enemies), whose offset word points at the donor's records for this call only
         (no room-specific code of the donor room, e.g. the Swamp Shrine boss room 28, sees its own number) */
    const uint32_t oa = 0x01B090u + 2u * (uint32_t)lk_or_empty, off = lk_fo_dadr - 0x01B932u + 1u; const int o0 = bus_read8(oa), o1 = bus_read8(oa + 1u);
    lk_rom_poke8(oa, (uint8_t)(off >> 8)); lk_rom_poke8(oa + 1u, (uint8_t)off);
    bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8)); bus_write8(0xFF1205, (uint8_t)lk_or_empty);
    lk_fo_loading = 1; bus_write8(0xFF183Cu, 0); func_table_register(0x01953Au, lk_or_o_isp); func_table_jsr(0x01953Au, ret); func_table_register(0x01953Au, lk_or_h_isp); lk_fo_loading = 0;
    bus_write8(0xFF1204, (uint8_t)(rm >> 8)); bus_write8(0xFF1205, (uint8_t)rm);
    lk_rom_poke8(oa, (uint8_t)o0); lk_rom_poke8(oa + 1u, (uint8_t)o1); }
  for (i = 0; i < lk_fo_dlen * 8 + 2; i++) lk_rom_poke8(lk_fo_dadr + (uint32_t)i, save[i]);
  lk_fo_fixcells(n, (const int16_t (*)[2])cells, ret);   /* v12 */
  { int nw = 0; for (i = 0; i < n; i++) if (lk_fo_st[i] == 1) { const uint32_t a6 = 0xFF5480u + 0x80u * (uint32_t)i + 0x0Cu; bus_write8(a6, (uint8_t)(bus_read8(a6) | 0x40)); nw++; }   /* v3: the waves are kept + hidden at the first game loop step in the room (lk_fo_step: the room load has finished then); v11: not drawn meanwhile (Flags2 bit 6, the blink bit: the game loop does not run while the room fades in) */
    { int ft = 0; for (i = 0; i < n; i++) ft |= lk_fo_st[i] == 0; if (nw || ft) { lk_fo_wroom = rm; lk_fo_wnew = 1; } }   /* v42 (editor bug test 2026-12-22): also without waves - the step marks the defeated enemies; a room with enemies from the start only never counted as cleared, its iron gates stayed shut */
    printf("ownfoe: room %d: %d of them wait as waves\n", rm, nw); }
  printf("ownfoe: room %d: %d fighting enem%s loaded (of %d), %d own colour table(s)\n", rm, n, n == 1 ? "y" : "ies", r->nfoe, lk_fo_pn); fflush(stdout);
  if (getenv("LANDSTALKER_OWNFOE_LOG")) for (i = 0;   /* test aid (see lk_fo_pal_for): the own colour tables of the room */ i < lk_fo_pn; i++) { printf("ownfoe: type %d (first in room %d):", lk_fo_ptype[i], lk_fo_troom[lk_fo_ptype[i]]); for (k = 0; k < 16; k++) printf(" %03X", lk_fo_ppal[i][k]); printf("\n"); }
  func_table_rts(); return 1;
}
''' + a, 1)
    a = "    if (lk_gaia_get() && lk_g.active && st == 4 && bus_read8(0xFF113Fu) == 0x0B) {"
    assert s.count(a) == 1, "func_table.c: run patch_gaia.py first (lk_h_hatk not found)"
    s = s.replace(a, "    if (lk_gaia_get() && lk_g.active && st == 4 && bus_read8(0xFF113Fu) == 0x0B && !lk_fo_gpass()) {   /* " + VER + ": not for the other enemy pages of the same swing */", 1)
    a = "static void lk_h_hatk(void) {"
    assert s.count(a) == 1
    s = s.replace(a, "int lk_fo_gpass(void);   /* " + VER + " */\n" + a, 1)
    a = "static void lk_vb_h(void) { const uint8_t *r; lk_vb_o(); r = bus_get_ram(); if (r) {"
    assert s.count(a) == 1, "func_table.c: patch_ownvb.py's VBlank snapshot (lk_vb_h) changed"
    s = s.replace(a, "int lk_fo_vbskip(int ready);   /* " + VER + " */\nstatic void lk_vb_h(void) { const uint8_t *r; const int lk_fo_rdy = (bus_read8(0xFF0F8B) & 0x80) != 0; lk_vb_o(); r = bus_get_ram(); if (r && !lk_fo_vbskip(lk_fo_rdy)) {", 1)
    a = "  ret = bus_read32(g_m68k.a[7]);\n  bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8));"
    assert s.count(a) == 1, "func_table.c: lk_or_h_isp body changed"
    s = s.replace(a, "  ret = bus_read32(g_m68k.a[7]);\n  if (lk_fo_isp(lk_or_get(rm), rm, ret)) return;   /* " + VER + ": fighting enemies */\n  bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8));", 1)
    open(p, "w").write(s); print("func_table.c patched: " + VER)

p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c"); s = open(p).read()
if VER not in s:
    a = "if (lk_o_scrram && lk_o_vmirror && !lk_o_scrvars)"
    assert s.count(a) == 1, "vdp_render.c: scroll source choice changed"
    s = s.replace(a, "if (lk_o_scrram && lk_o_vmirror && !lk_o_scrvars && !lk_fo_ramscroll())", 1)
    a = "hs2 = (lk_o_vmirror && !lk_o_scrvars) ? (int16_t)((lk_vm[hb3 + 4 * ln] << 8)"
    assert s.count(a) == 1, "vdp_render.c: per-line scroll source (lk_o_fx path) changed"
    s = s.replace(a, "hs2 = (lk_o_vmirror && !lk_o_scrvars && !lk_fo_ramscroll()) ? (int16_t)((lk_vm[hb3 + 4 * ln] << 8)", 1)   # v26
    a = "    if (covered) continue;\n    lk_o_cidx = j;\n"
    assert s.count(a) == 1, "vdp_render.c: sprite table extras loop (lk_o_extras_upto) changed"
    s = s.replace(a, "    if (covered) continue;\n    if (lk_fo_bodyx(w2)) continue;   /* " + VER + ": the body of our fighting enemy (drawn from the ROM), not an effect */\n    lk_o_cidx = j;\n", 1)
    a = "static void lk_o_room_load(int room) {"
    assert s.count(a) == 1, "vdp_render.c: lk_o_room_load not found"
    s = s.replace(a, "extern int lk_fo_extra(int room, int i, uint8_t *ent, uint8_t *cache); extern int lk_fo_vent(int room, int i, uint8_t *ent, uint8_t *cache); extern int lk_fo_pal_for(int room, int type); extern int lk_fo_bodyx(int attr); extern int lk_fo_ramscroll(void); extern const uint16_t *lk_fo_palp(int k);   /* " + VER + " (tools/patch_ownfoe.py): own colours of fighting enemies */\n"
                     "static int lk_fo_rlog = -1, lk_fo_rfront = -1;   /* v12: LANDSTALKER_OWNFOE_LOG / _FRONT read once (they were read per enemy and frame) */\n"
                     "static int lk_fo_ltn; static int16_t lk_fo_lt[12][4];   /* v7: the other pages' enemies that join the light's figure list this frame: world x, y, z, tag 244.. */\n"
                     "static int lk_fo_own;   /* v6: the figures being drawn belong to an own room */\n"
                     "static inline int lk_fo_front(int Y, int X) { return lk_fo_own && X < 448 && lk_or_curk != 32767 && lk_or_spk[Y][X] != 32767 && lk_or_curk > lk_or_spk[Y][X]; }   /* v6: this figure pixel is nearer than the one already drawn (K = (x + y) / 2 of the world position, as the scenery rule) */\n"
                     "static uint8 lk_fo_spc[224][448]; static int lk_fo_curp;   /* per sprite pixel: its enemy's own colour table (0 = the game's colours) */\n" + a, 1)
    a = "      lk_or_curk = (xw + yw) / 2 - 192; }"
    assert s.count(a) == 1, "vdp_render.c: run patch_ownroom.py first (entity depth line not found)"
    s = s.replace(a, a + "\n    { const int orm = (src[0x1204 ^ 1] << 8) | src[0x1205 ^ 1]; lk_fo_own = orm >= 816; lk_fo_curp = (offs[k] && orm >= 816) ? lk_fo_pal_for(orm, src[((0xFF543Bu + (uint32_t)offs[k]) & 0xFFFF) ^ 1]) : 0;\n      if (offs[k] && orm >= 816 && lk_or_curk != 32767) { const int ty = src[((0xFF543Bu + (uint32_t)offs[k]) & 0xFFFF) ^ 1]; if (ty == 84 || ty == 85) lk_or_curk -= 16; }\n      if (!offs[k] && orm >= 816 && lk_or_curk != 32767) { const int u = (src[0x5430 ^ 1] << 8) | src[0x5431 ^ 1]; if (u >= 0x80 && u < 0x800) { const int xp = (src[(0x5414 + u) ^ 1] << 8) | src[(0x5415 + u) ^ 1], yp = (src[(0x5416 + u) ^ 1] << 8) | src[(0x5417 + u) ^ 1], kp = (xp + yp) / 2 - 192; if (lk_or_curk <= kp) lk_or_curk = kp + 1; } }\n      if (offs[k] && orm >= 816 && lk_or_curk != 32767) { const int ty = src[((0xFF543Bu + (uint32_t)offs[k]) & 0xFFFF) ^ 1]; if (ty == 21 || ty == 76 || (ty >= 86 && ty <= 93)) { const uint32_t o = (uint32_t)offs[k]; const int u = (src[0x5430 ^ 1] << 8) | src[0x5431 ^ 1]; if (u != (int)o) {   /* v41 (user 2026-12-19: Nigel under a platform coming down was drawn over it): a platform above Nigel (its bottom over his head, its box over his centre) is drawn in front of him */\n        const int pz = (src[(0x5412 + o) ^ 1] << 8) | src[(0x5413 + o) ^ 1], nz = (src[0x5412 ^ 1] << 8) | src[0x5413 ^ 1], nx = (src[0x5414 ^ 1] << 8) | src[0x5415 ^ 1], ny = (src[0x5416 ^ 1] << 8) | src[0x5417 ^ 1];\n        const int x0 = (int)(int16_t)((src[(0x5418 + o) ^ 1] << 8) | src[(0x5419 + o) ^ 1]), x1 = (int)(int16_t)((src[(0x541A + o) ^ 1] << 8) | src[(0x541B + o) ^ 1]), y0 = (int)(int16_t)((src[(0x541C + o) ^ 1] << 8) | src[(0x541D + o) ^ 1]), y1 = (int)(int16_t)((src[(0x541E + o) ^ 1] << 8) | src[(0x541F + o) ^ 1]);\n        if (pz >= nz + 24 && nx >= x0 - 8 && nx <= x1 + 8 && ny >= y0 - 8 && ny <= y1 + 8) { const int kn = (nx + ny) / 2 - 192; if (lk_or_curk <= kn) lk_or_curk = kn + 1; } } } } }   /* v41 (user 2026-12-19: Nigel on the NW part of a platform drawn behind it): Player_SpriteUnderneath $FF5430 = the offset of the entity he stands on -> he is drawn in front of it */   /* v36 (user 2026-12-18: Nigel on the back half of a square floor switch vanished behind it): a floor switch lies flat on its cell - one cell further back in the depth order, so whoever stands on it is drawn over it */   /* " + VER + ": the entity's own colours (type +3B) */", 1)
    a = "    lk_or_curk = 32767;   /* LK_OWNROOM: effect pieces drawn outside a figure have no depth (always in front) */\n"
    assert s.count(a) == 1, "vdp_render.c: entity loop end not found"
    s = s.replace(a, a + "    lk_fo_curp = 0;   /* " + VER + " */\n", 1)   # v26: the other pages are drawn after the loop (FOEXTRA, late part)
    a = "    if (X < 448) lk_or_spk[Y][X] = (int16_t)lk_or_curk;   /* LK_OWNROOM */\n"
    assert s.count(a) == 2, "vdp_render.c: sprite pixel depth writes not found"
    s = s.replace(a, a + "    if (X < 448) lk_fo_spc[Y][X] = (uint8)lk_fo_curp;   /* " + VER + " */\n")
    a = "      lk_o_shok[i] = (!black"
    assert s.count(a) == 1, "vdp_render.c: own renderer pixel loop changed"
    s = s.replace(a, "      if (!black && src == 1 && (sp & 0x200) && sl >= 0 && sl < 224 && si >= 0 && si < 448 && lk_fo_spc[sl][si] && lk_or_room_on(rm)) {   /* " + VER + ": a fighting enemy's pixel in its own colours, faded like the room picture */\n"
                     "        int md = lk_fo_palp(lk_fo_spc[sl][si])[sp & 15]; if (lk_o_lvl0) md = lk_o_darken(md, lk_o_lvl0); col = pixel_lut[1][((md >> 9) & 7) << 6 | ((md >> 5) & 7) << 3 | ((md >> 1) & 7)]; }\n" + a, 1)
    open(p, "w").write(s); print("vdp_render.c patched: " + VER)


#!/usr/bin/env python3
"""OWN ROOMS with OWN ROOM NUMBERS (LK_OWNROOM v2, 2026-12-09, docs/ROOM_EDITOR_PLAN.md 'Room editor in the Mod Workshop' step 1; user: room
editor in the Mod Workshop, own rooms painted from the element library, 'brauchen wir den Traegerraum? ... generell einen neuen aufsetzen').
Test switch only, nothing changes without it (Off = bit exact).
LANDSTALKER_OWNROOM=<room file .json (composed in the game from the room kit catalogue, tools/ownroom_compose.c) or .lkroom, or a folder of them> (.lkroom: tools/ownroom_export.py: a roomkit room file + the player's ROM -> room number N in
816..32767 (after the game's 0..815; v10: the game compares room words in full, only the ROM's own warp list entries are masked with $3FF), a TEMPLATE room
T (an original room whose tileset / blocks / palette / music the own room borrows for now), height map, picture).  When the game loads room N
(g_RmNum1 $FF1204, e.g. LANDSTALKER_WARP=N:X.08,Y.08):
 * LoadRoomParams $002B4E (d0 = room; RoomDataPtr $0A0A00 is indexed by it): pre-hook, d0 = T (tileset, blocks, palette, heights, music of T);
 * SetRoomVisited $00293C (RoomVisitedFlagLookup $00C74E is indexed by it, a number past the table would set a bit somewhere in RAM): skipped;
 * InitialiseSprites $01953A (RoomSpriteTableOffset $01B090 is indexed by g_RmNum1): run with g_RmNum1 = an original room WITHOUT figures
   (the first with offset 0), g_RmNum1 = N again afterwards -> the own room has no figures yet;
 * LoadRoom_SetPlayerZ $002896 (called by LoadRoom_0 after the map is built, reads the height map under Nigel): pre-hook writes the room's
   74 x 74 height map words into g_HeightMap $FFD192 and clears the FG / BG block arrays ($FF7C02 / $FFA6CA);
 * own renderer (patch_own.py): draws room N like an original room (tiles of T) and shows the file's picture wherever no figure and no window
   (HUD / text box) pixel is drawn; outside it black.  Not yet: figures behind scenery, fades of the own picture, light (test with Lighting Off),
   exits, figures / chests.
The other room tables are searched lists (exits, transitions, fall / climb targets, dialogue, gfx swaps): an own number is simply not found.
Needs patch_own.py first (vdp_render.c part) and the install chain of func_table.c (patch_warp.py's lk_warp_install line).  Idempotent.
usage: patch_ownroom.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
if len(sys.argv) > 2 and sys.argv[2] == "late":   # second call at the end of build.sh (after patch_gpucomp.py): own rooms stay on the CPU picture path
    VL = "LK_OWNROOM_LATE v6"
    p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
    s = open(p).read()
    if VL not in s:
        a = "&& !lk_sm_capture_now && !lk_gc_block && lk_o_mode == 2;"
        assert s.count(a) == 1, "vdp_render.c: run patch_gpucomp.py first (GPU line test not found)"
        s = s.replace(a, "&& !lk_sm_capture_now && !lk_gc_block && lk_o_mode == 2 && !lk_or_room_on(rm);   /* " + VL + ": an own room's picture is put in by the CPU loop (the GPU light still runs on it) */", 1)
        # every read of the ROM room table (RoomDataPtr $0A0A00: tileset, palette, heights, music) by the light / day-night / window code: an own room reads its template's entry
        n0 = s.count("OL(0xA0A00) + 8u * (uint32_t)lk_o_room") + s.count("OL(0xA0A00) + 8u * (uint32_t)room") + s.count("e = tab + 8u * (uint32_t)room,")
        s = s.replace("OL(0xA0A00) + 8u * (uint32_t)lk_o_room", "OL(0xA0A00) + 8u * (uint32_t)lk_or_tpl(lk_o_room)")
        s = s.replace("OL(0xA0A00) + 8u * (uint32_t)room", "OL(0xA0A00) + 8u * (uint32_t)lk_or_tpl(room)")
        s = s.replace("e = tab + 8u * (uint32_t)room,", "e = tab + 8u * (uint32_t)lk_or_tpl(room),")
        for fn in ("static int lk_lt_isout(int room) {", "static int lk_cs_isout(int room) {"):   # v4 (2026-12-18): an own room marked 'Indoors' is an indoor room for the light and the clouds
            assert s.count(fn) == 1, "vdp_render.c: %s not found (patch_lights.py / patch_clouds.py)" % fn
            s = s.replace(fn, fn + "\n  if (lk_or_indoor(room)) return 0;   /* " + VL + ": own room marked 'Indoors' (room list) */", 1)
        sh = "lk_lt_rng = (uint32_t)(lk_o_room + 1) * 2654435761u ^ 0x9E3779B9u; lk_lt_rnd(); lk_lt_rnd(); lk_lt_shskipped = 0;"   # v5: light shafts in an own room only with 'Light shafts: On'
        assert s.count(sh) == 1, "vdp_render.c: lk_lt_shsetup not found (patch_lights.py)"
        s = s.replace(sh, "if (lk_or_noshaft(lk_o_room)) return;   /* " + VL + ": own room without 'Light shafts: On' */\n  " + sh, 1)
        fa = "  if (lk_lt_dbg == 3) { int x0 = 18, y0 = 18; const char *e = getenv(\"LANDSTALKER_LT_HMWIN\");"   # v6 (2026-12-22): the flames of an own room's objects are lights like the ROM rooms' flame tiles
        assert s.count(fa) == 1, "vdp_render.c: end of the flame light search not found (patch_lights.py)"
        s = s.replace(fa, "  if (lk_lt_get()) { int q, v[4]; unsigned int kd; for (q = 0; lk_lt_nl < LK_LT_ML && lk_or_flame(lk_o_room, q, v, &kd); q++) { lk_lt_light *L = &lk_lt_l[lk_lt_nl]; float cr, cg, cb;   /* " + VL + ": flames of placed objects */\n"
                          "      if (lk_lt_isflame(kd, &cr, &cg, &cb) != 1) continue; L->x = (float)v[0]; L->y = (float)v[1]; L->z = (float)v[2]; L->own = (float)v[3]; L->r = cr; L->g = cg; L->b = cb; L->lava = 0; L->base = kd; L->hw = L->hv = 0.0f; L->tan = 0;\n"
                          "      L->k = kd == 0x098AAA ? 1.15f : 1.0f; L->rad = kd == 0x098AAA ? 260.0f : LK_LT_RAD; lk_lt_nl++; } }\n" + fa, 1)
        s = "extern int lk_or_flame(int room, int i, int *v, unsigned int *kind); " + s
        s = "extern int lk_or_noshaft(int room); " + s
        s = "extern int lk_or_tpl(int room); extern int lk_or_indoor(int room); static void lk_or_ltswap(int room);   /* " + VL + " (tools/patch_ownroom.py late) */\n" + s
        print("vdp_render.c: %d room table reads now use the own room's template" % n0)
        t0 = "static const int16_t lk_lt_plant[][5] = { "
        assert s.count(t0) == 1, "vdp_render.c: plant table of patch_lights.py not found"
        i0 = s.index(t0); i1 = s.index("};\n", i0) + 3
        s = s[:i0] + s[i0:i1].replace("lk_lt_plant[][5]", "lk_lt_plant_b[][5]", 1) + """static const int16_t (*lk_lt_plant)[5] = lk_lt_plant_b;   /* LK_OWNROOM_LATE: the rows in use (built in, or built in + an own room's) */
static void lk_or_plantswap(int room) {   /* LK_OWNROOM_LATE: an own room's plant light models (from its file) are appended to the built in rows */
  static int last = -99; static int16_t (*buf)[5]; extern int lk_or_plants(int room, const int16_t (**rows)[5]); const int16_t (*own)[5]; int n = 0, m, k;
  static const void *lp; static int lm; m = lk_or_plants(room, &own); if (room == last && (const void *)own == lp && m == lm) return; last = room; lp = (const void *)own; lm = m;   /* v6: also when the editor saved the same room again */
  if (m <= 0) { lk_lt_plant = lk_lt_plant_b; return; }
  while (lk_lt_plant_b[n][0] >= 0) n++;
  free(buf); buf = (int16_t (*)[5])malloc(sizeof *buf * (size_t)(n + m + 1)); if (!buf) { lk_lt_plant = lk_lt_plant_b; return; }
  memcpy(buf, lk_lt_plant_b, sizeof *buf * (size_t)n); memcpy(buf + n, own, sizeof *buf * (size_t)m); for (k = 0; k < 5; k++) buf[n + m][k] = k ? 0 : -1;
  lk_lt_plant = (const int16_t (*)[5])buf;
}
""" + s[i1:]
        fk = "for (k = 0; lk_lt_plant[k][0] >= 0; k++)"
        nf = s.count(fk); assert nf >= 1, "vdp_render.c: plant room search not found"
        s = s.replace(fk, "for (k = (lk_or_plantswap(lk_o_room), 0); lk_lt_plant[k][0] >= 0; k++)")
        print("vdp_render.c: plant table swappable, %d room searches" % nf)
        m0 = "static int lk_lt_plcell(int cx, int cy) {"
        assert s.count(m0) == 1, "vdp_render.c: lk_lt_plcell not found (patch_lights.py)"
        s = s.replace(m0, r"""static void lk_or_ltswap(int room) {   /* LK_OWNROOM_LATE: an own room's light corrections + meshes (its file, light data format) appended to the built in tables while it is loaded */
  static int last = -99; static void *aux; extern int lk_or_ltblob(int room, const unsigned char **b); extern int lk_ltd_poll(void);
  static const lk_lt_corr_t *c0; static const int16_t (*const *m0)[4]; static const float *const *t0; static const int *n0; static const unsigned char *s0;
  const unsigned char *b, *p, *e; uint32_t n, nm, i, k, nb = 0, cb = 0; int L;
  static const unsigned char *lb; static int ll; L = lk_or_ltblob(room, &b); if (room == last && b == lb && L == ll) return; last = room; lb = b; ll = L;   /* v6: also when the editor saved the same room again (its shapes are new, the old ones are freed) */
  if (!c0) { c0 = lk_lt_corr; m0 = lk_lt_meshes; t0 = lk_lt_mtris; n0 = lk_lt_mtrin; s0 = lk_lt_msurf; }   /* the built in tables (the LANDSTALKER_LIGHTDATA test aid keeps its own) */
  if (getenv("LANDSTALKER_LIGHTDATA")) return;
  lk_lt_corr = c0; lk_lt_meshes = m0; lk_lt_mtris = t0; lk_lt_mtrin = n0; lk_lt_msurf = s0;
  if (L < 16 || memcmp(b, "LKLTDAT1", 8)) return;
  p = b + 8; e = b + L;
#define LK_OR_U32(v) do { if (p + 4 > e) return; memcpy(&(v), p, 4); p += 4; } while (0)
#define LK_OR_SKIP(bytes) do { p += ((bytes) + 3) & ~3u; if (p > e) return; } while (0)
  { const int16_t *r; uint32_t nr; LK_OR_U32(nr); r = (const int16_t *)p; LK_OR_SKIP(18u * nr); LK_OR_U32(nm);
    while (c0[cb].room >= 0) cb++;
    while (m0[nb]) nb++;
    free(aux); aux = calloc(1, (cb + nr + 1) * sizeof(lk_lt_corr_t) + (nb + nm + 1) * (sizeof(void *) * 2 + sizeof(int) + 1) + 16); if (!aux) return;
    { lk_lt_corr_t *corr = (lk_lt_corr_t *)aux; const int16_t (**mesh)[4] = (const int16_t (**)[4])(corr + cb + nr + 1); const float **mt = (const float **)(mesh + nb + nm + 1); int *mn = (int *)(mt + nb + nm + 1); unsigned char *ms = (unsigned char *)(mn + nb + nm + 1);
      memcpy(corr, c0, cb * sizeof(lk_lt_corr_t)); n = 0;
      for (i = 0; i < nr; i++) { if (r[9 * i] < 0) continue; corr[cb + n].room = r[9 * i]; corr[cb + n].op = (uint8)r[9 * i + 1]; for (k = 0; k < 7; k++) corr[cb + n].a[k] = r[9 * i + 2 + k]; if (corr[cb + n].op == 5) corr[cb + n].a[4] = (int16_t)(corr[cb + n].a[4] + (int)nb); n++; }   /* op 5 (mesh / prism): its mesh number moves behind the built in ones */
      corr[cb + n].room = -1;
      for (i = 0; i < nb; i++) { mesh[i] = m0[i]; mt[i] = t0[i]; mn[i] = n0[i]; ms[i] = s0[i]; }
      for (i = 0; i < nm; i++) { uint32_t su, tn, nc, nf; LK_OR_U32(su); LK_OR_U32(tn); LK_OR_U32(nc); mesh[nb + i] = (const int16_t (*)[4])p; LK_OR_SKIP(8u * nc); LK_OR_U32(nf); mt[nb + i] = nf ? (const float *)p : 0; LK_OR_SKIP(4u * nf); ms[nb + i] = (unsigned char)su; mn[nb + i] = (int)tn; }
      mesh[nb + nm] = 0;
      lk_lt_corr = corr; lk_lt_meshes = mesh; lk_lt_mtris = mt; lk_lt_mtrin = mn; lk_lt_msurf = ms; }
    printf("ownroom: room %d: %u light corrections and %u meshes appended to the light's tables\n", room, n, nm); fflush(stdout); }
#undef LK_OR_U32
#undef LK_OR_SKIP
}
""" + m0, 1)
        sg = "  int x, y, k; static uint8 seen[152][304];\n"   # v6 (2026-12-22): the call below sits in the OUTDOOR object part only: an indoor own room never got its catalogue shapes (every piece of furniture was a box)
        assert s.count(sg) == 1, "vdp_render.c: start of lk_lt_newroom not found (patch_lights.py)"
        s = s.replace(sg, sg + "  lk_or_ltswap(lk_o_room);   /* " + VL + ": indoor rooms too */\n", 1)
        q0 = "    { int q; memset(lk_lt_flat, 0, sizeof lk_lt_flat);"
        assert s.count(q0) == 1, "vdp_render.c: light corrections block not found"
        s = s.replace(q0, "    lk_or_ltswap(lk_o_room);   /* LK_OWNROOM_LATE */\n" + q0, 1)
        open(p, "w").write(s)
        print("vdp_render.c patched:", VL)
    sys.exit(0)
VER = "LK_OWNROOM v49"   # v49 (2026-12-29): an own room's music starts as LoadRoomMusic starts it (trap #0 at once): RestoreBGM waited for the end of the running piece, from one own room with music to another for ever; v48 (2026-12-29): in a scene that can be skipped START held skips it, only after that it ends the test; v47 (2026-12-28): the editor can play a scene (lk_sc_force, lk_sc_tx / ty: the test starts in the scene's room and place); v46 (2026-12-22, editor bug test): room 0 above / below = none (every room made with "New room" had it), a start cell outside the room = the usual start; v45 (2026-12-22): wall pictures on cave walls, too; 11 pictures cut along their own outline (any wall), hedge, corner stones, garden stairs, gallery on columns; v44 (2026-12-22): all kits (interiors, garden, dungeon, labyrinth, shrines): 21 kit wall sets, 60 wall pictures, step stairs, flat pieces, names from the catalogue; v43 (2026-12-22): Mercator castle: arched wall + brick wall, wall pictures, furniture with its own depth per pixel, railings, carpet stairs, castle walls on raised floors; v42 (2026-12-22): kit walls (King Nole's palace, any height, parts, wall torches with light) + whole cell grounds; v41 (2026-12-22, user: torches must give light): flames of placed objects move and are light sources (composer section FLAM, lk_or_flames); v40 (2026-12-22): town house (Mercator / Ryuma / Verla) + church; v39 (2026-12-21): extras on houses; v38: house kit Destel; v37: houses ("houses" in the room file, tools/ownroom_compose.c lkr_house; exits with "house": true)   # v36 (2026-12-20, user: no other screen between the menu and the file select): Options 'To File Select' puts the black veil on when the Start menu has faded out (InitVDPAndFadeIn $008E9C would fade the map in again) and lifts it when the file select starts (InitGameSelectScreen $00EE84, its own fade-in from black); v35 (2026-12-20): per pixel of an own room line the scenery's 3D height for the round shadows (lk_o_shz, patch_shadow.py v8: no shadow on scenery in front of it); v34 (2026-12-19, user: falling into a pit): room file "below" = the room under it, "above" = the room over it (g_RoomClimbDest $FF12DC; g_RoomMaxHeight $FF1131 = its highest walkable floor); LoadRoomFallClimbDestinations $00A114 sets g_RoomFallDest $FF12DA from it in own rooms ($FFFF without: tools/patch_ownfoe.py v41 puts Nigel back on his last firm cell); v33 (2026-12-19): per cell 'placed object footprint' (composer objc, lk_or_objcell) for the light: only those are extruded as objects; v32 (2026-12-19, user: dying Nigel's head fell through the floor): figure pixels below the foot row count at the foot height in the scenery test (lying figures, heads to the SE); v31 (2026-12-19, user: the game froze with Gola in Nymphendorf): DoTileSwap $004B52 skips a tile swap the room has no TileSwaps entry for (LoadTileSwap loops for ever then; Gola's AI swaps its arena tiles); v30 (2026-12-19, user: leaving a test flickered through game, file select, then the editor): a test game from the file select starts and ends behind the black veil (lk_or_veil_release: 45 frames after the start, when the editor is open after the end); v29 (2026-12-18, user: every song of the music folder for a room): room file "song" = a file of <mods>/music, played as a temporary own-song mapping of piece $22 (musicmod.c lk_musmod_roomsong); an original room ends it; v28 (2026-12-18, user: music per room in the editor; a room without music keeps the last one): room file "music" (sound id) played by LoadRoomMusic $0029E8 (hook lk_or_h_lrm), none = nothing is sent; the test game no longer sets the intro bit 3 of g_AdditionalFlags+7 (no room music, no drop sounds); v27 (2026-12-18): a test game from the file select skips the slot choice (GameSelectBar_Init $00EFF0 -> slot 0) and the start animation (HandleGameStartInput $00FF12); v26 (2026-12-18, user: TEST NIGEL): the test game is built in LoadSavedGame like a LOADED save (Player_X != 0: LoadRoom + LoadMagicSwordGfx) from <rooms>/test_nigel.txt (room editor, tools/modws/roomed.c re_tn): mode 0 = ClearGameData values, 1 = + own hearts / sword / armour / boots / ring / gold / items, 2 = slot 1 of the test save (empty = mode 0); v25 (2026-12-18 bug test): a test game can be ended anywhere (also after an exit into an original room: Nigel was stuck there), and EVERY way into the file select (InitGameSelectScreen $00EE84: End test, Quit Game, the church's carry-on No = EndGame, GameOver) brings the real save back (all slots showed empty after a test game ended through EndGame); v24 (2026-12-18, user: the room editor lives at the FILE SELECT): 'Test room' there starts a TEST GAME (LoadSavedGame $0015C2 loads nothing = a new game, ClearGameData $0027B2 then puts Nigel in the start room; no intro); End test / in-game Quit Game go back to the file select through EndGame $0004BE without SEGA logo / title (j_DisplaySegaLogo $038600 / j_DisplayTitle $038604 skipped), the editor opens again after an End test; v23 (2026-12-18): an unknown own room is looked for in <mods>/rooms (modws.dat P line) also before any room was composed: a save made in an own room (church) loads there after a restart (lk_or_dirdefault); v22 (2026-12-18): light shafts in own rooms only with room file "shafts": true (room list row of indoor rooms, default off; late patch v5: lk_lt_shsetup); v21 (2026-12-18): room file "indoor": true (room editor room list Light: Outdoors / Indoors) -> lk_or_indoor(): no sun, day-night or cloud shadows (late patch v4: lk_lt_isout / lk_cs_isout); v20 (2026-12-13): holding START in a test room ends the test (lk_or_starthold, input.c), hint on screen at the test start and while held; v19 (2026-12-13): LK_ORLADDER v1, Nigel is moved to the centre of an NE ladder foot while he pushes (lk_or_h_hdi); v18 (2026-12-12): back walls (room file "walls" / "wdoors", catalogue section BWAL, tools/ownroom_compose.c lkr_bw_block); v17 (2026-12-12): 256 grounds / 32 wall sets (afr LKR_NAFR from ownroom_compose.c), Test room / End test behind a black veil, End test reopens the editor; v16 (2026-12-12): wall sets per ground (WALS, magma steps 1 unit, stacked; glowing wall pixels rotate), afr 72; v15 (2026-12-11): moving grounds (water frames from the room kit catalogue, one step per game loop pass); v14 (2026-12-09): End test (lk_or_testing / lk_or_end_test: back to where the test started); v13 (2026-12-09): own maps put back after LoadRoom (Start menu close); test aid LANDSTALKER_ORTEST; v12 (2026-12-09): no test warp from the file select (lk_or_test -2); v11 (2026-12-09): START in the room editor closes the workshop + the Start menu (lk_or_autoback)

# ---- func_table.c: the own rooms (files, hooks into the game's room load) ----
import shutil
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ownroom_compose.c"), os.path.join(root, "src", "ownroom_compose.c"))   # the composer (included below)
p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER not in s:
    anchor = "void func_table_init(void) {\n"
    assert s.count(anchor) == 1, "func_table.c: func_table_init not found"
    module = r'''/* ---- LK_OWNROOM v10: own rooms with own room numbers (tools/patch_ownroom.py, docs/ROOM_EDITOR_PLAN.md) ---- */
#include <dirent.h>
#ifndef _WIN32
#include <unistd.h>
#endif
#include "ownroom_compose.c"   /* the room composer: room file (json) + room kit catalogue -> picture, heights, light (tools/ownroom_compose.c) */
typedef struct { int room, tpl, W, H, U0, V0, sx, sy, sh, nex, npl; uint8_t ex[32][6]; int16_t (*pl)[5]; unsigned char *ltd; long nltd; uint16_t hm[74 * 74]; uint16_t *pic; int16_t *z16; struct lkr_anim_px *anim; struct lkr_flame_px *fl; int nfl, ffr[LKR_NFL], nlt; struct lkr_light lt[64]; int nanim, afr[LKR_NAFR], indoor, noshaft, music, below, above; char song[96]; uint8_t *objc; uint32_t *org; } lk_or_t;   /* pic: 9 bit GPGX colour (B << 6 | G << 3 | R), 0xFFFF = nothing; z16: 16 x the height of the 3D point the pixel shows (-32768 none) */
#define LK_OR_MAX 32768   /* own room numbers 816 .. 32767 (v10, user 2026-12-09 'die Grenze gleich erweitern': the game compares room words in full (exits, transitions, fall / climb, dialogue), the ROM's own warp list masks only ITS entries; every runtime table indexed by room is bounded) */
static lk_or_t *lk_or_rooms[LK_OR_MAX];
static int lk_or_n, lk_or_state = -1, lk_or_empty = -1, lk_or_applied = -1;
static gen_func_t lk_or_o_params, lk_or_o_visit, lk_or_o_isp, lk_or_o_setz, lk_or_o_warps;
static int lk_or_rw(const uint8_t *d) { return (d[0] << 8) | d[1]; }
static void lk_or_file(const char *fnm) {   /* one .lkroom file (tools/ownroom_export.py, version 2) */
  FILE *f = fopen(fnm, "rb"); long n; uint8_t *d; int i, W, H, room; lk_or_t *r;
  if (!f) { fprintf(stderr, "ownroom: cannot open %s\n", fnm); return; }
  fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); d = (uint8_t *)malloc((size_t)n);
  if (!d || fread(d, 1, (size_t)n, f) != (size_t)n) { fclose(f); free(d); fprintf(stderr, "ownroom: read error %s\n", fnm); return; }
  fclose(f);
  if (n < 22 || memcmp(d, "LKRM", 4) || lk_or_rw(d + 4) != 7) { free(d); fprintf(stderr, "ownroom: %s is not a version 7 own room file (export it again)\n", fnm); return; }
  room = lk_or_rw(d + 6); W = lk_or_rw(d + 10); H = lk_or_rw(d + 12);
  if (room < 816 || room >= LK_OR_MAX || lk_or_rw(d + 8) > 815 || n < 23 + 2L * 74 * 74 + 5L * W * H) { free(d); fprintf(stderr, "ownroom: %s: room %d / template %d out of range or file too short\n", fnm, room, lk_or_rw(d + 8)); return; }
  r = (lk_or_t *)calloc(1, sizeof *r); if (!r) { free(d); return; }
  r->room = room; r->tpl = lk_or_rw(d + 8); r->W = W; r->H = H; r->U0 = (int16_t)lk_or_rw(d + 14); r->V0 = (int16_t)lk_or_rw(d + 16); r->sx = d[18]; r->sy = d[19]; r->sh = d[20];
  for (i = 0; i < 74 * 74; i++) r->hm[i] = (uint16_t)lk_or_rw(d + 22 + 2 * i);
  r->pic = (uint16_t *)malloc(sizeof(uint16_t) * (size_t)W * (size_t)H); r->z16 = (int16_t *)malloc(sizeof(int16_t) * (size_t)W * (size_t)H);
  if (!r->pic || !r->z16) { free(r->pic); free(r->z16); free(r); free(d); return; }
  { const uint8_t *rgb = d + 22 + 2 * 74 * 74, *cm = rgb + 3L * W * H;
    for (i = 0; i < W * H; i++) { int cr = (rgb[3 * i] + 18) / 36, cg = (rgb[3 * i + 1] + 18) / 36, cb = (rgb[3 * i + 2] + 18) / 36, z = (int16_t)lk_or_rw(cm + 2 * i), none = z == -32768 && !(cr | cg | cb);
      r->z16[i] = (int16_t)z;
      r->pic[i] = none ? 0xFFFF : (uint16_t)((cb > 7 ? 7 : cb) << 6 | (cg > 7 ? 7 : cg) << 3 | (cr > 7 ? 7 : cr)); } }
  { const uint8_t *q = d + 22 + 2 * 74 * 74 + 5L * W * H; int k; r->nex = *q++; if (r->nex > 32 || n < (q - d) + 6L * r->nex) r->nex = 0;
    for (k = 0; k < r->nex; k++, q += 6) memcpy(r->ex[k], q, 6);   /* exits: x, y, target room (word), target x, y (game cells) */
    if (q + 2 <= d + n) { r->npl = lk_or_rw(q); q += 2; if (q + 7L * r->npl > d + n) r->npl = 0; }   /* plant light models: model, x * 4, y * 4, z (rows of lk_lt_plant) */
    r->pl = r->npl ? (int16_t (*)[5])calloc((size_t)r->npl, sizeof *r->pl) : NULL; if (!r->pl) r->npl = 0;
    for (k = 0; k < r->npl; k++, q += 7) { r->pl[k][0] = (int16_t)room; r->pl[k][1] = q[0]; r->pl[k][2] = (int16_t)lk_or_rw(q + 1); r->pl[k][3] = (int16_t)lk_or_rw(q + 3); r->pl[k][4] = (int16_t)lk_or_rw(q + 5); }
    if (q + 4 <= d + n) { long L = ((long)lk_or_rw(q) << 16) | lk_or_rw(q + 2); q += 4; if (L > 0 && q + L <= d + n && (r->ltd = (unsigned char *)malloc((size_t)L)) != NULL) { memcpy(r->ltd, q, (size_t)L); r->nltd = L; } } }   /* light shapes (light data file format) */
  free(d);
  if (lk_or_rooms[room]) { free(lk_or_rooms[room]->anim); free(lk_or_rooms[room]->fl); free(lk_or_rooms[room]->org); free(lk_or_rooms[room]->pic); free(lk_or_rooms[room]->z16); free(lk_or_rooms[room]->pl); free(lk_or_rooms[room]->ltd); free(lk_or_rooms[room]); } else lk_or_n++;
  lk_or_rooms[room] = r;
  printf("ownroom: %s: room %d (template %d), picture %d x %d, %d exit(s), start cell %d,%d height %d = LANDSTALKER_WARP=%d:%d.08,%d.08\n", fnm, room, r->tpl, W, H, r->nex, r->sx, r->sy, r->sh, room, r->sx + 12, r->sy + 12);
  fflush(stdout);
}
static lkc_cat *lk_or_cat;   /* the room kit catalogue (tools/roomkit_cat.py writes it into the build folder at start) */
static const char *lk_or_catpath(void) {
  static char pth[1024]; const char *e = getenv("LANDSTALKER_ROOMKIT_CAT");   /* test aid: another room kit catalogue (default: roomkit.cat next to the game binary) */
  if (e && *e) return e;
#ifndef _WIN32
  { ssize_t n = readlink("/proc/self/exe", pth, sizeof pth - 20); if (n > 0) { char *q; pth[n] = 0; q = strrchr(pth, '/'); if (q) { strcpy(q + 1, "roomkit.cat"); return pth; } } }
#endif
  return "build/roomkit.cat";
}
static lk_or_t *lk_or_grave[2]; static int lk_or_gi;
static void lk_or_bury(lk_or_t *o) { lk_or_t *d = lk_or_grave[lk_or_gi]; if (d) { free(d->anim); free(d->fl); free(d->org); free(d->pic); free(d->z16); free(d->pl); free(d->ltd); free(d); } lk_or_grave[lk_or_gi] = o; lk_or_gi ^= 1; }
static int lk_or_lastroom = -1;   /* the room number the last lk_or_json composed (-1 = failed) */
static char lk_or_stale[LK_OR_MAX];   /* v17: own rooms composed before the last 'Test room' (their files may have changed): composed again when entered */
static char lk_or_dir[600];   /* v17: the folder of the room files (the editor's rooms / LANDSTALKER_OWNROOM) */
static int lk_or_path(int room, char *out, size_t n) {   /* v17: the room file of an own room number in the rooms folder (1 = found) */
  DIR *dd; struct dirent *de; int found = 0;
  if (!lk_or_dir[0] || !(dd = opendir(lk_or_dir))) return 0;
  while (!found && (de = readdir(dd)) != NULL) { size_t L = strlen(de->d_name); FILE *f; char buf[512]; size_t m; const char *q;
    if (L < 6 || strcmp(de->d_name + L - 5, ".json")) continue; snprintf(out, n, "%s/%s", lk_or_dir, de->d_name);
    if (!(f = fopen(out, "rb"))) continue; m = fread(buf, 1, sizeof buf - 1, f); fclose(f); buf[m] = 0;
    if ((q = strstr(buf, "\"room\":")) && atoi(q + 7) == room) found = 1; }
  closedir(dd); return found;
}
static void lk_or_link(lkj *spec, int room) {   /* v17 (user 2026-12-12: 'zwei Exits miteinander verknuepfen ... wie im Originalspiel'): the k-th exit of this room into own room B
     arrives at the k-th exit of B back into this room (its far cell, the same cell that exit warps from), whenever both exist - so the link holds both ways, whichever exit was made first */
  lkj *ex = lkj_get(spec, "exits"), *e; int idx = 0;
  if (!ex || ex->t != 3) return;
  for (e = ex->v; e; e = e->next, idx++) { lkj *to = lkj_get(e, "to"), *ta = lkj_get(e, "to_at"), *f; int b, k = 0, j = 0; char pth[1024]; FILE *fp; long n; char *txt; lkj *o, *oe, *oex;
    if (!to || to->t != 1 || !ta || ta->t != 3 || !lkj_at(ta, 1)) continue; b = (int)to->n; if (b < 816 || b == room) continue;
    if (!lk_or_path(b, pth, sizeof pth) || !(fp = fopen(pth, "rb"))) continue;
    fseek(fp, 0, SEEK_END); n = ftell(fp); fseek(fp, 0, SEEK_SET); txt = (char *)calloc(1, (size_t)n + 1); if (fread(txt, 1, (size_t)n, fp) != (size_t)n) { fclose(fp); free(txt); continue; } fclose(fp);
    { const char *sp = lkj_p; lkj_p = txt; o = lkj_val(); lkj_p = sp; }
    oex = lkj_get(o, "exits");
    { lkj *te = lkj_get(e, "to_exit"); int want = te && te->t == 1 ? (int)te->n : -1, oi = 0;   /* an exit chosen in the editor (to_exit), else one that chose this exit, else the k-th back */
      if (want < 0) for (oe = oex && oex->t == 3 ? oex->v : NULL; oe; oe = oe->next, oi++) { lkj *t2 = lkj_get(oe, "to"), *t3 = lkj_get(oe, "to_exit"); if (t2 && t2->t == 1 && (int)t2->n == room && t3 && t3->t == 1 && (int)t3->n == idx) { want = oi; break; } }
      if (want >= 0) { j = 0; k = want; }
      else { int fi = 0;   /* by order: among the exits WITHOUT a fixed link on both sides (a fixed pair never takes part) */
        for (f = ex->v; f != e; f = f->next, fi++) { lkj *t2 = lkj_get(f, "to"), *t4 = lkj_get(f, "to_exit"); int taken = 0, q2 = 0;
          if (!t2 || t2->t != 1 || (int)t2->n != b || (t4 && t4->t == 1)) continue;
          for (oe = oex && oex->t == 3 ? oex->v : NULL; oe; oe = oe->next, q2++) { lkj *t5 = lkj_get(oe, "to"), *t6 = lkj_get(oe, "to_exit"); if (t5 && t5->t == 1 && (int)t5->n == room && t6 && t6->t == 1 && (int)t6->n == fi) taken = 1; }
          if (!taken) k++; }
        k = -1 - k; } }   /* k < 0: the (-1 - k)-th free exit back into this room */
    { int oi2 = -1; for (oe = oex && oex->t == 3 ? oex->v : NULL; oe; oe = oe->next) { lkj *t2 = lkj_get(oe, "to"), *at = lkj_get(oe, "at"), *dd = lkj_get(oe, "dir"); int d; oi2++;
      if (k >= 0) { if (j++ != k || !at) continue; }
      else { lkj *t7 = lkj_get(oe, "to_exit"); int tk = 0; if (!t2 || t2->t != 1 || (int)t2->n != room || !at || (t7 && t7->t == 1)) continue;
        for (f = ex->v; f; f = f->next) { lkj *t8 = lkj_get(f, "to"), *t9 = lkj_get(f, "to_exit"); if (t8 && t8->t == 1 && (int)t8->n == b && t9 && t9->t == 1 && (int)t9->n == oi2) tk = 1; }   /* fixed by an exit of this room */
        if (tk) continue; if (j++ != -1 - k) continue; }
      d = lkr_dir(dd && dd->s ? dd->s : NULL); if (d > 3) break;
      { static int ta2 = -99; if (ta2 == -99) { const char *ev = getenv("LANDSTALKER_ORARRIVE"); ta2 = ev && *ev ? atoi(ev) : 2; }   /* test aid: arrival cells outward from a top door (default 2 = the far cell outside, like a bottom exit; lk_or_walkin walks him to the door) */
        lkj *hs = lkj_get(oe, "house"); const int st = hs && hs->t == 5 ? 0 : (d == 0 || d == 3) ? ta2 : 2;   /* a house's door (2026-12-21): ON the cell in front of it, as the original (592 <- 593: 23,29) */   /* bottom edges (SE / SW): its far cell outside, Nigel walks in; top edges (NE / NW): one cell INSIDE the door (stepping on a top door from outside sends him straight back) */
        lkj_at(ta, 0)->n = lkj_i(at, 0, 0) + st * lkr_exd[d][0] + 12; lkj_at(ta, 1)->n = lkj_i(at, 1, 0) + st * lkr_exd[d][1] + 12; }
      { char ln[32]; lkj *q, *l = lkj_at(ta, 1), *wd = lkj_get(oe, "width"); const char *sp = lkj_p; snprintf(ln, sizeof ln, "[%d, %d]", d & 1, wd && wd->t == 1 && wd->n >= 1 ? (int)wd->n : 1); lkj_p = ln; q = lkj_val(); lkj_p = sp; if (q && !l->next) { l->next = q->v; q->v = NULL; } lkj_free(q); }   /* v40: + the other exit's axis and width for the 2nd lane (ownroom_compose.c to_at) */
      printf("ownroom: room %d exit %d -> room %d arrives at its exit back (%d,%d)\n", room, idx, b, (int)lkj_at(ta, 0)->n, (int)lkj_at(ta, 1)->n); break; } }
    lkj_free(o); free(txt); }
}
static void lk_or_json(const char *fnm, int auto_room) {   /* a room file (roomkit json): composed here (start switch / the editor's 'Test room') */
  FILE *f = fopen(fnm, "rb"); long n; char *txt, err[256]; lkj *spec, *q; lkr_room *R; lk_or_t *r; int room = auto_room, tpl = 726, i; size_t bl;
  lk_or_lastroom = -1;
  if (!f) { fprintf(stderr, "ownroom: cannot open %s\n", fnm); return; }
  if (!lk_or_cat && !(lk_or_cat = lkc_load(lk_or_catpath()))) { fclose(f); fprintf(stderr, "ownroom: no room kit catalogue %s (tools/roomkit_cat.py)\n", lk_or_catpath()); return; }
  fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); txt = (char *)calloc(1, (size_t)n + 1);
  if (fread(txt, 1, (size_t)n, f) != (size_t)n) { fclose(f); free(txt); return; } fclose(f);
  lkj_p = txt; spec = lkj_val();
  if ((q = lkj_get(spec, "room")) && q->t == 1) room = (int)q->n;
  if ((q = lkj_get(spec, "template")) && q->t == 1) tpl = (int)q->n;
  int indoor = (q = lkj_get(spec, "indoor")) && q->t == 5;   /* v21 (2026-12-18, user): the room list's 'Indoors': no sun / day-night / clouds for the light */
  int above = ((q = lkj_get(spec, "above")) && q->t == 1 && q->n > 0 && q->n < 2000) ? (int)q->n : -1;   /* v34: the room a ladder / a rising platform leads up to (-1 none) */
  int below = ((q = lkj_get(spec, "below")) && q->t == 1 && q->n > 0 && q->n < 2000) ? (int)q->n : -1;   /* v34: the room Nigel falls into from a pit (-1 none) */
  int music = ((q = lkj_get(spec, "music")) && q->t == 1 && q->n >= 1 && q->n <= 0x2F) ? (int)q->n : 0;   /* v28 (2026-12-18, user: music per own room; none = the last room's music keeps playing) */
  char song[96] = ""; if ((q = lkj_get(spec, "song")) && q->s) snprintf(song, sizeof song, "%s", q->s);   /* v29: an own song of <mods>/music */
  int noshaft = !((q = lkj_get(spec, "shafts")) && q->t == 5);   /* v22 (2026-12-18, user: 'in den Haeusern will ich es ja nicht', 'standardmaessig aus'): light shafts from above only with "shafts": true (indoor rooms, room list 'Light shafts: On') */
  if (fnm) { const char *sl = strrchr(fnm, '/'); if (sl && sl - fnm < (long)sizeof lk_or_dir - 1) { memcpy(lk_or_dir, fnm, (size_t)(sl - fnm)); lk_or_dir[sl - fnm] = 0; } }
  lk_or_link(spec, room);   /* v17: exits into own rooms arrive at those rooms' exits back */
  if (room < 816 || room >= LK_OR_MAX || tpl < 0 || tpl > 815) { fprintf(stderr, "ownroom: %s: room %d / template %d out of range\n", fnm, room, tpl); lkj_free(spec); free(txt); return; }
  { long t0 = platform_frame_number(); (void)t0; }
  R = lkr_compose(lk_or_cat, spec, room, tpl, err, sizeof err); lkj_free(spec); free(txt);
  if (!R) { fprintf(stderr, "ownroom: %s: %s\n", fnm, err); return; }
  r = (lk_or_t *)calloc(1, sizeof *r);
  r->room = room; r->tpl = tpl; r->indoor = indoor; r->noshaft = noshaft; r->music = music; r->below = below; r->above = above; memcpy(r->song, song, sizeof r->song); r->objc = (uint8_t *)malloc(74 * 74); if (r->objc) memcpy(r->objc, R->objc, 74 * 74);   /* v33 */ r->W = R->W; r->H = R->H; r->U0 = R->U0; r->V0 = R->V0; r->sx = R->sx; r->sy = R->sy; r->sh = R->sh; r->nex = R->nex; memcpy(r->ex, R->ex, sizeof r->ex);
  memcpy(r->hm, R->hm, sizeof r->hm); r->pic = R->pic; R->pic = NULL; r->z16 = R->z16; R->z16 = NULL; r->org = R->org; R->org = NULL;   /* org: texture mods (tools/patch_texmod.py) */
  for (i = 0; i < r->W * r->H; i++) if (r->pic[i] == 0 && r->z16[i] == -32768) r->pic[i] = 0xFFFF;   /* never drawn = nothing (as the file loader) */
  r->npl = R->npl; r->pl = R->pl; R->pl = NULL;
  r->anim = R->anim; R->anim = NULL; r->nanim = R->nanim; memcpy(r->afr, R->afr, sizeof r->afr);   /* moving grounds (water), stepped by the game loop below */
  r->fl = R->fl; R->fl = NULL; r->nfl = R->nfl; memcpy(r->ffr, R->ffr, sizeof r->ffr); r->nlt = R->nlt; memcpy(r->lt, R->lt, sizeof r->lt);   /* v41: flames + their lights */
  r->ltd = lkr_lightblob(R, &bl); r->nltd = (long)bl; lkr_room_free(R);
  if (lk_or_rooms[room]) lk_or_bury(lk_or_rooms[room]); else lk_or_n++;   /* the old one may still be drawn this frame: freed two replacements later */
  lk_or_rooms[room] = r; lk_or_lastroom = room;
  lk_or_stale[room] = 0;
  { const char *sl = strrchr(fnm, '/'); if (sl && sl - fnm < (long)sizeof lk_or_dir - 1) { memcpy(lk_or_dir, fnm, (size_t)(sl - fnm)); lk_or_dir[sl - fnm] = 0; } }   /* v17: where the next unknown own room is looked for */
  printf("ownroom: %s composed: room %d (template %d), picture %d x %d, %d exit(s), %d plant models, start = LANDSTALKER_WARP=%d:%d.08,%d.08\n", fnm, room, tpl, r->W, r->H, r->nex, r->npl, room, r->sx + 12, r->sy + 12);
  fflush(stdout);
}
static void lk_or_load(void) {
  const char *e = getenv("LANDSTALKER_OWNROOM");   /* test switch: own room file (tools/ownroom_export.py) or a folder of them; the rooms get their own room numbers 816..1023; unset = the game is unchanged */
  DIR *dd; struct dirent *de; char pth[1024]; int i;
  lk_or_state = 0;
  for (i = 0; i <= 815; i++) if (bus_read8(0x01B090u + 2u * (uint32_t)i) == 0 && bus_read8(0x01B091u + 2u * (uint32_t)i) == 0) { lk_or_empty = i; break; }   /* RoomSpriteTableOffset: first room without figures */
  if (!e || !*e) return;
  if ((dd = opendir(e)) != NULL) {
    { int auto_room = 900; while ((de = readdir(dd)) != NULL) { size_t L = strlen(de->d_name); if (L > 7 && !strcmp(de->d_name + L - 7, ".lkroom")) { snprintf(pth, sizeof pth, "%s/%s", e, de->d_name); lk_or_file(pth); }
      else if (L > 5 && !strcmp(de->d_name + L - 5, ".json")) { snprintf(pth, sizeof pth, "%s/%s", e, de->d_name); lk_or_json(pth, auto_room++); } } }
    closedir(dd);
  } else { size_t L = strlen(e); if (L > 5 && !strcmp(e + L - 5, ".json")) lk_or_json(e, 900); else lk_or_file(e); }
  if (lk_or_n) lk_or_state = 1;
  printf("ownroom: %d own room(s); figures-free stand-in room for InitialiseSprites: %d\n", lk_or_n, lk_or_empty); fflush(stdout);
}
static int lk_or_cur(void) { return (bus_read8(0xFF1204) << 8) | bus_read8(0xFF1205); }
static const lk_or_t *lk_or_get(int room) { return (lk_or_state == 1 && room >= 816 && room < LK_OR_MAX) ? lk_or_rooms[room] : NULL; }
static void lk_or_put(const lk_or_t *r) {   /* the own height map in, the template's block / tile maps out */
  int i;
  for (i = 0; i < 74 * 74; i++) { bus_write8(0xFFD192u + 2u * (uint32_t)i, (uint8_t)(r->hm[i] >> 8)); bus_write8(0xFFD193u + 2u * (uint32_t)i, (uint8_t)r->hm[i]); }
  for (i = 0; i < 2 * 74 * 74; i++) { bus_write8(0xFF7C02u + (uint32_t)i, 0); bus_write8(0xFFA6CAu + (uint32_t)i, 0); }
}
static int lk_or_reapply;   /* v13: LoadRoomParams ran for an own room outside a full room load (LoadRoom $002996 when the Start menu / a shop closes) */
static int lk_or_orig;   /* (defined with the Test room code below) */
static void lk_or_dirdefault(void) {   /* v23 (2026-12-18, own church: a save made in an own room loads INTO that room after a restart): no room composed yet = the rooms folder of the Mods folder, read from <game dir>/lang/modws.dat (line 'P<TAB><mods>', written by tools/modlayer.py sync at every start) */
  char pth[1024], line[1024]; FILE *f; int k = 0;
  if (lk_or_dir[0]) return;
  pth[0] = 0;
#ifndef _WIN32
  { ssize_t n = readlink("/proc/self/exe", pth, sizeof pth - 40); if (n > 0) { char *q; pth[n] = 0; q = strrchr(pth, '/'); if (q) strcpy(q + 1, "lang/modws.dat"); else pth[0] = 0; } else pth[0] = 0; }
#endif
  if (!pth[0]) snprintf(pth, sizeof pth, "lang/modws.dat");
  if (!(f = fopen(pth, "rb"))) return;
  while (k++ < 8 && fgets(line, sizeof line, f)) if (line[0] == 'P' && line[1] == '\t') { size_t L = strlen(line); while (L && (line[L - 1] == '\n' || line[L - 1] == '\r')) line[--L] = 0; snprintf(lk_or_dir, sizeof lk_or_dir, "%s/rooms", line + 2); break; }
  fclose(f);
}
static int lk_or_find(int room) {   /* v17 (user 2026-12-12: an exit into a room made after the test started crashed: the game read ROM tables of 'room 1024'): compose that room from its file now */
  DIR *dd; struct dirent *de; char pth[1024]; int found = 0;
  lk_or_dirdefault();   /* v23 */
  if (!lk_or_dir[0] || !(dd = opendir(lk_or_dir))) return 0;
  while (!found && (de = readdir(dd)) != NULL) { size_t L = strlen(de->d_name); FILE *f; char buf[512]; size_t n; const char *q;
    if (L < 6 || strcmp(de->d_name + L - 5, ".json")) continue; snprintf(pth, sizeof pth, "%s/%s", lk_or_dir, de->d_name);
    if (!(f = fopen(pth, "rb"))) continue; n = fread(buf, 1, sizeof buf - 1, f); fclose(f); buf[n] = 0;
    if ((q = strstr(buf, "\"room\":")) && atoi(q + 7) == room) { int st = lk_or_state; lk_or_state = 1; lk_or_json(pth, room); if (!lk_or_rooms[room]) lk_or_state = st; found = lk_or_rooms[room] != NULL; } }
  closedir(dd); return found;
}
static void lk_or_h_params(void) {   /* LoadRoomParams: d0 = room -> the template room for the ROM tables */
  { const int rm = (int)(g_m68k.d[0] & 0xFFFF);
    if (rm >= 816 && rm < LK_OR_MAX && lk_or_stale[rm] && lk_or_get(rm)) { char pth[1024]; if (lk_or_path(rm, pth, sizeof pth)) lk_or_json(pth, rm); lk_or_stale[rm] = 0; }   /* changed in the editor since: the file again */
    if (rm >= 816 && rm < LK_OR_MAX && !lk_or_get(rm) && !lk_or_find(rm)) {   /* an own room nobody can build: never let the game read ROM tables past room 815 */
      const int back = lk_or_orig >= 0 ? lk_or_orig : 726; printf("ownroom: frame %ld: room %d is not there (no room file with that number), going to room %d instead\n", platform_frame_number(), rm, back); fflush(stdout);
      g_m68k.d[0] = (g_m68k.d[0] & 0xFFFF0000u) | (uint32_t)back; bus_write16(0xFF1204u, (uint16_t)back); bus_write16(0xFF1206u, (uint16_t)back); } }   /* (the room words too: SetRoomVisited / sprites read them) */
  { static int dbg = -1; if (dbg < 0) dbg = getenv("LANDSTALKER_ORDBG") != NULL;   /* test aid: where Nigel stands when a room loads + the warp list */
    if (dbg) { int k; printf("ordbg: frame %ld LoadRoomParams room %d, Nigel %02X.%02X %02X.%02X, cur room %d, warps:", platform_frame_number(), (int)(g_m68k.d[0] & 0xFFFF), bus_read8(0xFF5400), bus_read8(0xFF5402), bus_read8(0xFF5401), bus_read8(0xFF5403), lk_or_cur());
      for (k = 0; k < 8 && bus_read8(0xFF1218u + 6u * (uint32_t)k) != 0xFF; k++) printf(" (%d,%d)->%d@%d,%d", bus_read8(0xFF1218u + 6u * k), bus_read8(0xFF1219u + 6u * k), (bus_read8(0xFF121Au + 6u * k) << 8) | bus_read8(0xFF121Bu + 6u * k), bus_read8(0xFF121Cu + 6u * k), bus_read8(0xFF121Du + 6u * k));
      printf("\n"); fflush(stdout); } }
  const lk_or_t *r = lk_or_get((int)(g_m68k.d[0] & 0xFFFF));
  if (r) { g_m68k.d[0] = (g_m68k.d[0] & 0xFFFF0000u) | (uint32_t)r->tpl; lk_or_reapply = 1; }   /* (a full room load clears the flag again in SetPlayerZ) */
  lk_or_o_params();
  if (r && lk_or_applied == r->room) { int n = 0, i; for (i = 0; i < 74 * 74; i++) if (((bus_read8(0xFFD192u + 2u * (uint32_t)i) << 8) | bus_read8(0xFFD193u + 2u * (uint32_t)i)) != r->hm[i]) n++;
    lk_or_put(r); lk_or_reapply = 0;   /* v13: the SAME own room again (LoadRoom when the Start menu closes): the template's maps out at once, before the floor under Nigel is read */
    printf("ownroom: frame %ld: own room %d reloaded, %d height words put back\n", platform_frame_number(), r->room, n); fflush(stdout); }
}
static void lk_or_h_visit(void) {   /* SetRoomVisited: own rooms have no bit in RoomVisitedFlagLookup */
  if (lk_or_get((int)(g_m68k.d[0] & 0xFFFF))) { func_table_rts(); return; }
  lk_or_o_visit();
}
static void lk_or_h_isp(void) {   /* InitialiseSprites: an own room has no figures (yet): run it as a room without any */
  int rm = lk_or_cur(); uint32_t ret;
  if (!lk_or_get(rm) || lk_or_empty < 0) { lk_or_o_isp(); return; }
  ret = bus_read32(g_m68k.a[7]);
  bus_write8(0xFF1204, (uint8_t)(lk_or_empty >> 8)); bus_write8(0xFF1205, (uint8_t)lk_or_empty);
  func_table_register(0x01953Au, lk_or_o_isp); func_table_jsr(0x01953Au, ret); func_table_register(0x01953Au, lk_or_h_isp);
  bus_write8(0xFF1204, (uint8_t)(rm >> 8)); bus_write8(0xFF1205, (uint8_t)rm);
  func_table_rts();
}
static int lk_or_wdir, lk_or_wn, lk_or_wc[4][2]; static uint16_t lk_or_wsave[4]; static long lk_or_wfrom = -1, lk_or_wto = -1;   /* + the door cells muted during the walk (their type 1 / 4 would send him straight back) */   /* v17 (user 2026-12-12: at a top-edge exit Nigel 'laeuft nicht wie im Original in den Raum rein'): a short walk inward after arriving */
int lk_or_hmw(int x, int y, int w) {   /* patch_lights.py room hash: in an own room the floor TYPE nibble (doors, muted for a walk in) does not count - the light never uses it,
                                         and a change rebuilt the light twice at the end of the walk in (user 2026-12-12: 'als wuerde das Licht nachladen, da flackert') */
  (void)x; (void)y; return (lk_or_applied >= 816 && lk_or_get(lk_or_applied)) ? (w & ~0x000F) : w;
}
int lk_or_walkin(void) {   /* input.c: 1 = hold down + left (SW), 2 = down + right (SE), 0 = nothing */
  const long f = platform_frame_number(); int i; if (lk_or_wfrom < 0) return 0;
  if (f > lk_or_wto) { for (i = 0; i < lk_or_wn; i++) { const uint32_t a = 0xFFD192u + 2u * (uint32_t)(lk_or_wc[i][1] * 74 + lk_or_wc[i][0]); bus_write8(a, (uint8_t)(lk_or_wsave[i] >> 8)); bus_write8(a + 1, (uint8_t)lk_or_wsave[i]); }   /* the doors work again */
    lk_or_wn = 0; lk_or_wfrom = -1; return 0; }
  return f < lk_or_wfrom ? 0 : lk_or_wdir;
}
static void lk_or_h_setz(void) {   /* LoadRoom_SetPlayerZ: the map is built: put the own height map in (pre-hook, nothing runs after the original) */
  int rm = lk_or_cur(); const lk_or_t *r = lk_or_get(rm);
  lk_or_applied = -1; lk_or_reapply = 0;
  if (r) {
    lk_or_put(r);
    lk_or_applied = rm;
    { const int px = bus_read8(0xFF5400), py = bus_read8(0xFF5401); int k;   /* arrived outside a top-edge door (NE type 1: 2 cells -y of it, NW type 4: 2 cells -x): walk in to the door, as at a bottom exit */
      lk_or_wn = 0;
      for (k = 0; k < r->nex; k++) { const int dx = r->ex[k][0], dy = r->ex[k][1], t = r->hm[dy * 74 + dx] & 0x0F; if (!((t == 1 && px == dx && py == dy - 1) || (t == 4 && px == dx - 1 && py == dy))) continue;   /* (the list names the typed cell outside the edge; he arrives one further out) */
        { int j; for (j = 0; j < r->nex && lk_or_wn < 4; j++) { const int ex2 = r->ex[j][0], ey2 = r->ex[j][1]; if ((r->hm[ey2 * 74 + ex2] & 0x0F) != t || (t == 1 ? ey2 != dy || abs(ex2 - dx) > 1 : ex2 != dx || abs(ey2 - dy) > 1)) continue;   /* this exit's door cells (width 2) */
            const uint32_t a = 0xFFD192u + 2u * (uint32_t)(ey2 * 74 + ex2); lk_or_wc[lk_or_wn][0] = ex2; lk_or_wc[lk_or_wn][1] = ey2; lk_or_wsave[lk_or_wn] = (uint16_t)((bus_read8(a) << 8) | bus_read8(a + 1)); lk_or_wn++;
            bus_write8(a + 1, (uint8_t)(bus_read8(a + 1) & 0xF0)); } }   /* muted until the walk is over */
        { lk_or_wdir = t == 1 ? 1 : 2; { static int wd = -1, wl = 12; if (wd < 0) { const char *ev = getenv("LANDSTALKER_ORWALK"); wd = 40; wl = 15; if (ev) sscanf(ev, "%d,%d", &wd, &wl); }   /* 40: the fade-in is over, he walks two cells like at a bottom exit */   /* test aid: 'delay,frames' of the walk in */
            lk_or_wfrom = platform_frame_number() + wd; lk_or_wto = lk_or_wfrom + wl; } printf("ownroom: frame %ld: arrived on a top door, walking in\n", platform_frame_number()); fflush(stdout); } break; } }
    /* v40 (2026-12-22, own test: Nigel went back and forth by himself): the game plays the d-pad through a door (g_ControllerPlayback $FF12DE: direction, frames; InputPlayback $01086A) and keeps
       playing it in the new room.  In the original both exits always face each other; in own rooms any exit may lead to any other: with the wrong direction he never left the arrival cell and
       was sent straight back.  Bottom exit (type 6 cell): walk inward (NE behind a SW exit, NW behind a SE one); the cell in front of a house door: a step away from the house */
    { const int px = bus_read8(0xFF5400), py = bus_read8(0xFF5401), dir = bus_read8(0xFF12DE), tm = bus_read8(0xFF12DF); int want = 0, t = 0, k; uint32_t seq = 0;
      if (dir && px < 74 && py < 74) { const int ty = r->hm[py * 74 + px] & 0x3F;
        if (ty == 6) { if (py >= 2 && (r->hm[(py - 2) * 74 + px] & 0x3F) == 3) { want = 0x09; seq = 0x010872u; } else if (px >= 2 && (r->hm[py * 74 + px - 2] & 0x3F) == 2) { want = 0x05; seq = 0x01086Fu; } t = 0x11; }
        else if ((ty == 1 || ty == 4) && (dir == 0x09 || dir == 0x05)) for (k = 0; k < r->nex; k++) if (r->ex[k][0] == px && r->ex[k][1] == py) { want = ty == 1 ? 0x06 : 0x0A; t = 4; seq = 0x010875u; }
        if (want && want != dir) { bus_write8(0xFF12DE, (uint8_t)want); bus_write8(0xFF12DF, (uint8_t)t); for (k = 0; k < 4; k++) bus_write8(0xFF1870u + (uint32_t)k, (uint8_t)(seq >> (24 - 8 * k)));
          printf("ownroom: frame %ld: arrived at %d,%d (type %d) walking %02X for %d: turned to %02X\n", platform_frame_number(), px, py, ty, dir, tm, want); fflush(stdout); } } }
    printf("ownroom: frame %ld: own room %d loaded (template %d)\n", platform_frame_number(), rm, r->tpl); fflush(stdout);
  }
  lk_or_o_setz();
}
static void lk_or_h_warps(void) {   /* LoadAllWarps: the warp list of an own room = its exits (the ROM's connection table does not know it) */
  int rm = lk_or_cur(), k, j; const lk_or_t *r = lk_or_get(rm);
  if (!r) { lk_or_o_warps(); return; }
  { int nx = 0; char pth[1024]; for (k = 0; k < r->nex; k++) { const int to = r->ex[k][2] << 8 | r->ex[k][3];
      if (to >= 816 && !lk_or_get(to) && !lk_or_path(to, pth, sizeof pth)) { printf("ownroom: room %d: exit at %d,%d leads into room %d, which is not there: it stays without effect\n", r->room, r->ex[k][0], r->ex[k][1], to); fflush(stdout); continue; }   /* v46 (editor bug test 2026-12-22): Nigel stood in the void of an original room, unable to move */
      for (j = 0; j < 6; j++) bus_write8(0xFF1218u + 6u * (uint32_t)nx + (uint32_t)j, r->ex[k][j]); nx++; }
    bus_write8(0xFF1218u + 6u * (uint32_t)nx, 0xFF); bus_write8(0xFF1219u + 6u * (uint32_t)nx, 0xFF); }
  func_table_rts();
}
static gen_func_t lk_or_o_loop; static int lk_or_wroom = -1, lk_or_wx, lk_or_wy; static long lk_or_loopf = -1000;
static int lk_or_fstest, lk_or_tofs, lk_or_fsreopen, lk_or_skiplogo;   /* v24: a test game from the file select runs / go back to the file select at the next game loop step / open the editor there again */
static int lk_or_reload = -1;   /* 2026-12-16: >= 0 = the editor saved an own room (lk_or_stale marks which); when the game runs again and Nigel stands in it, it is entered again at his cell (its file is composed anew) */
void lk_or_touch(int room) { if (room >= 816 && room < LK_OR_MAX && lk_or_rooms[room]) { lk_or_stale[room] = 1; lk_or_reload = 1; } }   /* the room editor after every save */
static int lk_or_veiling, lk_or_reopen; static long lk_or_veil_t0, lk_or_veil_end = -1;   /* v17 (user 2026-12-12: 'zuerst wieder das Menue, dann die Spielwelt, dann springe ich in den Testraum ... bei Test beenden
   nicht wieder zurueck im Editor'): from 'Test room' / 'End test' until the warped room is in, the picture stays black (platform_sdl.c lk_ws_draw); after 'End test' the workshop opens again on Rooms */
int lk_or_veil(void) {   /* 1 = cover the picture with black (called every presented frame) */
  if (!lk_or_veiling) return 0;
  if (lk_or_wroom < 0 && lk_or_veil_end >= 0 && platform_frame_number() >= lk_or_veil_end) {
    lk_or_veiling = 0; lk_or_veil_end = -1; printf("ownroom: frame %ld: veil off%s\n", platform_frame_number(), lk_or_reopen ? ", the editor opens again" : ""); fflush(stdout);
    { extern long lk_or_hint_t; if (!lk_or_reopen) lk_or_hint_t = platform_frame_number(); }   /* v20: the test room is in: show 'hold START' for a few seconds */
    if (lk_or_reopen) { extern void lk_ws_request_rooms(void); lk_or_reopen = 0; lk_ws_request_rooms(); }   /* back in the editor where it was (same room, cursor, view) */
    return 0; }
  if (platform_frame_number() - lk_or_veil_t0 > 900) { lk_or_veiling = 0; lk_or_reopen = 0; return 0; }   /* safety: never more than 15 s black */
  return 1;
}
void lk_or_veil_release(int frames) { if (lk_or_veiling && lk_or_veil_end < 0) lk_or_veil_end = platform_frame_number() + frames; }   /* v30: the veil of a file select test game goes when the editor / the room is there */
static void lk_or_veil_on(int reopen) { lk_or_veiling = 1; lk_or_reopen = reopen; lk_or_veil_t0 = platform_frame_number(); lk_or_veil_end = -1; printf("ownroom: frame %ld: veil on\n", platform_frame_number()); fflush(stdout); }   /* v12: frame of the last game loop step (= a game is running) */
static void lk_or_h_loop(void) {   /* game loop step $001788: the editor's 'Test room' warp (as the LANDSTALKER_WARP test aid: room words, position, WarpToRoom $00620E) */
  lk_or_loopf = platform_frame_number();
  { static long steps; lk_or_t *r = (lk_or_t *)lk_or_get(lk_or_cur()); steps++;   /* moving grounds (water): one step per game loop pass, as the original's animated tiles (sub_9DBC from GameLoop) */
    if (r && r->nfl && lk_or_cat) lkr_flames(lk_or_cat, r->fl, r->nfl, r->ffr, steps, r->pic, r->z16);   /* v41 */
    if (r && r->nanim && lk_or_cat) lkr_anim_px(lk_or_cat, r->anim, r->nanim, r->afr, steps, r->pic); }
  { static int dbg = -1; if (dbg < 0) dbg = getenv("LANDSTALKER_ORDBG") != NULL;   /* test aid: every 10 frames in an own room: Nigel X / Y / Z and how many height map words differ from the own map */
    const lk_or_t *r = dbg ? lk_or_get(lk_or_cur()) : NULL;
    if (r && platform_frame_number() % 10 == 0) { int i, n = 0; for (i = 0; i < 74 * 74; i++) if (((bus_read8(0xFFD192u + 2u * (uint32_t)i) << 8) | bus_read8(0xFFD193u + 2u * (uint32_t)i)) != r->hm[i]) n++;
      printf("ordbg: frame %ld X %02X.%02X Y %02X.%02X Z %d hm diff %d applied %d\n", platform_frame_number(), bus_read8(0xFF5400), bus_read8(0xFF5402), bus_read8(0xFF5401), bus_read8(0xFF5403), (int)(int16_t)((bus_read8(0xFF5412) << 8) | bus_read8(0xFF5413)), n, lk_or_applied); fflush(stdout); } }
  if (lk_or_reapply) { const lk_or_t *r = lk_or_get(lk_or_cur()); lk_or_reapply = 0;   /* v13 (user rec_20261209_2017: after the Start menu Nigel fell through the floor, the template's
                                                                                          heights + water were back): LoadRoom reloaded the template's maps; ours go in again */
    if (r && lk_or_applied == r->room) { lk_or_put(r); printf("ownroom: frame %ld: own room %d maps put back after a reload\n", platform_frame_number(), r->room); fflush(stdout); } }
  if (lk_or_reload >= 0) { const int cr = lk_or_cur(); if (lk_or_wroom < 0 && cr >= 816 && cr < LK_OR_MAX && lk_or_stale[cr] && lk_or_get(cr)) { lk_or_wroom = cr; lk_or_wx = bus_read8(0xFF5400); lk_or_wy = bus_read8(0xFF5401);
      printf("ownroom: frame %ld: room %d was changed in the editor: entered again at %d,%d\n", platform_frame_number(), cr, lk_or_wx, lk_or_wy); fflush(stdout); } lk_or_reload = -1; }   /* 2026-12-16 */
  if (lk_or_wroom >= 0) { M68kContext sv = g_m68k; int rm = lk_or_wroom; lk_or_wroom = -1;
    bus_write16(0xFF1204u, (uint16_t)rm); bus_write16(0xFF1206u, (uint16_t)rm);
    bus_write8(0xFF5400u, (uint8_t)lk_or_wx); bus_write8(0xFF5401u, (uint8_t)lk_or_wy); bus_write8(0xFF5402u, 8); bus_write8(0xFF5403u, 8);
    printf("ownroom: frame %ld: test warp -> room %d cell %d,%d\n", platform_frame_number(), rm, lk_or_wx, lk_or_wy); fflush(stdout);
    func_table_jsr(0x00620Eu, 0x0016ECu); g_m68k = sv; lk_or_veil_end = platform_frame_number() + 30; }   /* v17: the veil lifts 30 frames after the warp (the room has faded in) */
  if (lk_or_tofs) { extern void lk_sram_test(int on); lk_sram_test(0); lk_or_tofs = 0; lk_or_skiplogo = 1; printf("ownroom: frame %ld: back to the file select (EndGame)\n", platform_frame_number()); fflush(stdout); if (!lk_or_veiling) func_table_jsr(0x000254u, 0x0016ECu); func_table_jsr(0x0004BEu, 0x0016ECu); return; }   /* (v30: behind the veil no FadeToBlack) */   /* v24: FadeToBlack $000254 first (the figures stayed on black during the music fade), EndGame never returns */
  lk_or_o_loop();
}
static int lk_in_menu(void);   /* patch_options.py: the Start menu runs (its loop $007624 is on the call stack) */
static int lk_or_orig = -1, lk_or_ox, lk_or_oy;   /* v14: the original room + cell the 'Test room' started from */
int lk_or_testing(void) { return lk_or_fstest || (lk_or_orig >= 0 && lk_or_get(lk_or_cur()) != NULL); }   /* (v25: a test game from the file select ends anywhere) */   /* Nigel is in an own room that a 'Test room' brought him to */
int lk_or_end_test(void) {   /* v14 (user 2026-12-09: a way out of the test room; Options 'End Test' + the room editor's 'End test'): back to the start spot, the Start menu closes by itself */
  if (!lk_or_testing()) return 0;
  if (lk_or_fstest) { lk_or_fstest = 0; lk_or_tofs = 1; lk_or_fsreopen = getenv("LANDSTALKER_ORNOREOPEN") == NULL; lk_or_orig = -1; if (lk_or_fsreopen) lk_or_veil_on(0); printf("ownroom: frame %ld: end test -> file select\n", platform_frame_number()); fflush(stdout); return 1; }   /* (v30, user: no flicker of game / file select before the editor: black until the editor is open, patch_options.py lk_h_fsel) */   /* v24: the test game ends at the file select, the editor opens again */
  lk_or_wroom = lk_or_orig; lk_or_wx = lk_or_ox; lk_or_wy = lk_or_oy; lk_or_orig = -1; lk_or_veil_on(getenv("LANDSTALKER_ORNOREOPEN") == NULL);   /* v17; test aid LANDSTALKER_ORNOREOPEN=1: the workshop does not open again */
  printf("ownroom: frame %ld: end test -> room %d cell %d,%d\n", platform_frame_number(), lk_or_wroom, lk_or_wx, lk_or_wy); fflush(stdout); return 1;
}
long lk_or_hint_t = -100000;   /* v20: frame the test room appeared (the hint shows for 5 s) */
void lk_or_starthold(int held) {   /* v20 (user 2026-12-13: 'Start laenger gedrueckt halten beendet den Testmodus, und das im Testmodus anzeigen'): input.c every frame with the START bit.
     In a test room: START held 60 frames (1 s) = End test (a short press still opens the Start menu; if it opened, lk_or_autoback closes it again).
     Armed only after START was seen released in the test room (the editor's START that started the test does not end it).  Outside a test room: nothing. */
  static long t0 = -1, lastsay = -1; static int armed; extern void lk_osd_say(const char *t); const long f = platform_frame_number();   /* (input is read more than once per frame: count FRAMES, not calls) */
  if (!lk_or_testing() || lk_or_veiling) { t0 = -1; armed = 0; return; }
  { extern int lk_sc_takes_start(void); if (lk_sc_takes_start()) { t0 = -1; armed = 0; return; } }   /* v48: tools/patch_ownscene.py lk_sc_pad */
  if (!held) { t0 = -1; armed = 1; }
  else if (armed) { if (t0 < 0) t0 = f;
    if (f - t0 >= 10 && f - lastsay >= 30) { lastsay = f; lk_osd_say("HOLD START: END TEST"); }
    if (f - t0 >= 60) { t0 = -1; armed = 0; lk_or_end_test(); return; } }   /* 1 s */
  if (f - lk_or_hint_t >= 0 && f - lk_or_hint_t < 300 && f - lastsay >= 60) { lastsay = f; lk_osd_say("HOLD START: END TEST"); }
}
static int lk_or_fsgo = -1, lk_or_fsx, lk_or_fsy;   /* v24: a test game is waiting to start in this own room / cell */
int lk_or_fsgo_pending(void) { return lk_or_fsgo >= 0; }
int lk_or_fs_reopen(void) { const int r = lk_or_fsreopen; lk_or_fsreopen = 0; return r; }
extern int func_table_depth(void); extern uint32_t func_table_stack(int k);
static int lk_or_in_fs(void) { int i, d = func_table_depth(); for (i = 0; i < d; i++) if (func_table_stack(i) == 0x00EE84u) return 1; return 0; }   /* InitGameSelectScreen runs */
static int lk_or_fsveil;   /* v36: the veil of 'To File Select' is on / wanted */
void lk_or_to_filesel(void) { lk_or_fstest = 0; lk_or_orig = -1; lk_or_tofs = 1; lk_or_fsveil = 1; }   /* v24: in-game Quit Game = back to the file select (patch_modwsmenu.py v4) */
static gen_func_t lk_or_o_lsg, lk_or_o_cgd, lk_or_o_logo, lk_or_o_title, lk_or_o_gss; static int lk_or_fsready;
static gen_func_t lk_or_o_fin; static void lk_or_h_fin(void) { if (lk_or_fsveil == 1 && lk_or_tofs) { lk_or_veil_on(0); lk_or_fsveil = 2; } lk_or_o_fin(); }   /* v36 InitVDPAndFadeIn $008E9C after the Start menu: the map stays behind the veil */
static void lk_or_h_gss(void) { extern void lk_sram_test(int on); lk_sram_test(0); if (lk_or_fsveil == 2) lk_or_veil_release(20); lk_or_fsveil = 0;   /* v36: until the file select is drawn (checked frame by frame: for ~18 frames after this call the picture is black with the Modern HUD fading in, then the file select stands) */ lk_or_fstest = 0; lk_or_tofs = 0; lk_or_o_gss(); }   /* v25 InitGameSelectScreen $00EE84: the file select always shows the REAL saves */
static void lk_or_h_lsg(void) {   /* v24 LoadSavedGame $0015C2 (v26: the whole test game start): the test save goes in, then either its slot 1 (mode 2) or a new game
     (every SaveGameRamPtrs range cleared, ClearGameData, the two flags LoadGame sets for a new game) with the own values (mode 1); then the own start room.  Player_X != 0
     makes LoadGame treat it as a loaded save (LoadRoom_0 + LoadMagicSwordGfx), so no intro and the magic sword graphics are there */
  uint32_t a = 0x001628u; int mode = 0, hearts = 4, eq[4] = { 0, 0, 0, 0 }, gold = 0, nit = 0, iid[64], iqt[64], loaded = 0;
  if (lk_or_fsgo < 0 || !lk_or_fsready) { lk_or_o_lsg(); return; }   /* (the slot windows of the file select load every slot through it too: only the START path, after HandleGameStartInput) */
  lk_or_fsready = 0;
  { char f[700], k[32]; FILE *fp; int v, w; snprintf(f, sizeof f, "%s/test_nigel.txt", lk_or_dir);
    if ((fp = fopen(f, "r"))) { while (fscanf(fp, "%31s", k) == 1) { if (!strcmp(k, "item")) { if (fscanf(fp, "%d %d", &v, &w) == 2 && nit < 64 && v >= 0 && v < 64) { iid[nit] = v; iqt[nit++] = w < 0 ? 0 : w > 15 ? 15 : w; } continue; }
        if (fscanf(fp, "%d", &v) != 1) break;
        if (!strcmp(k, "mode")) mode = v; else if (!strcmp(k, "hearts")) hearts = v < 1 ? 1 : v > 99 ? 99 : v; else if (!strcmp(k, "gold")) gold = v < 0 ? 0 : v > 65535 ? 65535 : v;
        else if (!strcmp(k, "sword")) eq[0] = v; else if (!strcmp(k, "armour")) eq[1] = v; else if (!strcmp(k, "boots")) eq[2] = v; else if (!strcmp(k, "ring")) eq[3] = v; }
      fclose(fp); } }
  { extern void lk_sram_test(int on); lk_sram_test(1); } bus_write8(0xFF0010u, 0);   /* g_SaveSlot 0 of the TEST save file (patch_sram.py LK_SRAMTEST): the church book never writes a real slot */
  if (mode == 2) { lk_or_o_lsg(); loaded = bus_read8(0xFF5400u) != 0; printf("ownroom: test Nigel from the test save: %s\n", loaded ? "loaded" : "empty, new game values"); }
  if (!loaded) {
    for (;;) { const uint32_t p = bus_read32(a); int n, i; if (!p) break; n = bus_read16(a + 4u); a += 6u; for (i = 0; i <= n; i++) bus_write8(p + (uint32_t)i, 0); }
    func_table_jsr(0x0027B2u, 0x0015C2u);   /* ClearGameData (through the table: it ends with RTS; the hook there is a plain pass-through) */
    bus_write8(0xFF1027u, (uint8_t)(bus_read8(0xFF1027u) & ~8)); bus_write8(0xFF103Bu, 3);   /* as LoadGame for a new game: g_AdditionalFlags+$1B = 3; v28: bit 3 of g_AdditionalFlags+7 ('intro running', LoadGame sets it, the intro's CSA_0113 clears it) stays CLEAR: LoadRoomMusic $0029E8 and some sounds skip while it is set (the test game had no music) */
    if (mode == 1) { int q; const uint16_t hp = (uint16_t)(hearts * 256 - 1);
      bus_write16(0xFF547Eu, hp); bus_write16(0xFF543Eu, hp); bus_write16(0xFF120Eu, (uint16_t)gold);
      for (q = 0; q < nit + 4; q++) { const int id = q < nit ? iid[q] : eq[q - nit], qt = q < nit ? iqt[q] : 1; uint32_t b; if (q >= nit && !id) continue; if (id < 0 || id >= 64) continue;
        b = 0xFF1040u + (uint32_t)(id >> 1); bus_write8(b, (uint8_t)((id & 1) ? ((bus_read8(b) & 0x0F) | (qt << 4)) : ((bus_read8(b) & 0xF0) | qt))); }   /* g_Inventory: a nibble per item, odd ids in the high nibble */
      for (q = 0; q < 4; q++) bus_write8(0xFF114Eu + (uint32_t)q, (uint8_t)eq[q]);   /* g_EquippedSword / Armour / Boots / Ring */
      printf("ownroom: test Nigel: own values (%d hearts, %d gold, sword %d armour %d boots %d ring %d, %d item rows)\n", hearts, gold, eq[0], eq[1], eq[2], eq[3], nit); } }
  bus_write16(0xFF1204u, (uint16_t)lk_or_fsgo); bus_write16(0xFF1206u, (uint16_t)lk_or_fsgo);
  bus_write8(0xFF5400u, (uint8_t)lk_or_fsx); bus_write8(0xFF5401u, (uint8_t)lk_or_fsy); bus_write8(0xFF5402u, 8); bus_write8(0xFF5403u, 8);
  bus_write16(0xFF12DEu, 0);   /* g_ControllerPlayback: ClearGameData set $00FE (the intro plays the pad) */
  printf("ownroom: frame %ld: test game starts in room %d (test Nigel mode %d)\n", platform_frame_number(), lk_or_fsgo, mode); fflush(stdout);
  lk_or_fsgo = -1; lk_or_fstest = 1; lk_or_hint_t = platform_frame_number(); lk_or_veil_release(45);
  if (mode != 2) func_table_rts(); }   /* (mode 2: the original LoadSavedGame ran and did its own RTS) */
static void lk_or_h_cgd(void) { lk_or_o_cgd(); }
static gen_func_t lk_or_o_dts; static void lk_or_h_dts(void) {   /* v31 DoTileSwap $004B52 (user 2026-12-19: Gola placed in an own room froze the game): LoadTileSwap $004EC6 looks in TileSwaps $00512C (16-byte entries: +$0C room word, $FFFF end; +$0E swap = d0 - 8) and, finding none, loops for ever (sound + bra). A boss AI (Gola) asks for its arena's swap in a room without one: skip the swap then */
  const int rm = (bus_read8(0xFF1204u) << 8) | bus_read8(0xFF1205u), want = (int)((g_m68k.d[0] - 8) & 0xFF); uint32_t a = 0x00512Cu; int k;
  for (k = 0; k < 512; k++, a += 16u) { const int r = (bus_read8(a + 12u) << 8) | bus_read8(a + 13u); if (r & 0x8000) break; if (r == rm && bus_read8(a + 14u) == want) { lk_or_o_dts(); return; } }
  { static int said; if (!said) { said = 1; printf("ownroom: frame %ld: tile swap %d asked in room %d, which has none: skipped (a boss AI outside its arena)\n", platform_frame_number(), want, rm); fflush(stdout); } }
  func_table_rts(); }
static gen_func_t lk_or_o_slp; static void lk_or_h_slp(void) { if (lk_or_skiplogo && bus_read32(g_m68k.a[7]) == 0x0004CEu && (g_m68k.d[0] & 0xFFFF) > 10) g_m68k.d[0] = (g_m68k.d[0] & 0xFFFF0000u) | 10u; lk_or_o_slp(); }   /* v30 Sleep $000B7A from EndGame (180 frames for the music to fade): a test game's end waits 10 frames (behind the black veil) */
static gen_func_t lk_or_o_fcd; static void lk_or_h_fcd(void) {   /* v34 LoadRoomFallClimbDestinations $00A114: an own room's pit leads to its "below" room ($FFFF none) */
  const lk_or_t *r; lk_or_o_fcd(); r = lk_or_get((int)bus_read16(0xFF1204u)); if (!r) return;
  bus_write16(0xFF12DAu, (uint16_t)(r->below >= 0 ? r->below : 0xFFFF)); if (r->below >= 0) { printf("ownroom: room %d falls into room %d\n", r->room, r->below); fflush(stdout); }
  bus_write16(0xFF12DCu, (uint16_t)(r->above >= 0 ? r->above : 0xFFFF));   /* g_RoomClimbDest: HandleFloorLadder / HandleFloorElevator (also a ride over a pit) go up when Nigel's Z passes g_RoomMaxHeight */
  if (r->above >= 0) { int i, mh = 0; for (i = 0; i < 74 * 74; i++) if (r->hm[i] && !(r->hm[i] & 0x4000) && (int)((r->hm[i] >> 8) & 15) > mh) mh = (r->hm[i] >> 8) & 15;   /* the highest WALKABLE floor: climbing / riding above it = up (a terrace ladder stays a ladder) */
    bus_write8(0xFF1131u, (uint8_t)(mh > 15 ? 0xF0 : mh << 4)); printf("ownroom: room %d leads up to room %d above height %d\n", r->room, r->above, mh); fflush(stdout); }
}
static void lk_or_bgm(int num) {   /* v49: plays piece num now (g_BGM + LoadRoomMusic's own trap #0 at $002A2C, inline word $FFFF = from d0).  Not RestoreBGM $000852: it begins with WaitUntilZ80Ready $000820, that is until a JINGLE is over; a looping piece never is */
  M68kContext sv = g_m68k; bus_write8(0xFF1156u, (uint8_t)num); g_m68k.d[0] = (g_m68k.d[0] & 0xFFFF0000u) | (uint32_t)num; g_m68k.pc = 0x002A2Eu; recomp_m68k_exception(32); g_m68k = sv; }
static gen_func_t lk_or_o_lrm; static void lk_or_h_lrm(void) {   /* v28 LoadRoomMusic $0029E8: an own room plays its own music (room file "music" = sound id, room list 'Music'); without one the music of the room before keeps playing */
  extern int lk_musmod_roomsong(const char *path, int num);
  const lk_or_t *r = lk_or_get((bus_read8(0xFF1204u) << 8) | bus_read8(0xFF1205u));
  if (!r || (bus_read8(0xFF1027u) & 8)) { lk_musmod_roomsong(NULL, 0); lk_or_o_lrm(); return; }   /* (v29: an original room ends an own room's song) */
  if (r->song[0]) { char f[800]; snprintf(f, sizeof f, "%s/../music/%s", lk_or_dir, r->song);   /* v29: an own song (<mods>/rooms/../music): mapped for now on piece $22 (Final room), played as that piece */
    if (lk_musmod_roomsong(f, 0x22)) { lk_or_bgm(0x22); } }
  else if (r->music) { lk_musmod_roomsong(NULL, 0); lk_or_bgm(r->music); }   /* (the same piece as before: the same piece goes on, as between the original's rooms) */
  printf("ownroom: room %d music %s $%02X%s%s\n", r->room, r->song[0] || r->music ? "plays" : "keeps", bus_read8(0xFF1156u), r->song[0] ? " song " : "", r->song); fflush(stdout);
  func_table_rts(); }
static gen_func_t lk_or_o_gsi, lk_or_o_gbi; static void lk_or_h_gsi(void) { if (lk_or_fsgo >= 0) { lk_or_fsready = 1; func_table_rts(); return; } lk_or_o_gsi(); }   /* v27: a test game skips the slot box move / sword slash animation */
static void lk_or_h_gbi(void) { if (lk_or_fsgo >= 0) { g_m68k.d[0] = g_m68k.d[0] & 0xFFFFFF00u; func_table_rts(); return; } lk_or_o_gbi(); }   /* v27 GameSelectBar_Init $00EFF0 (the slot choice after Start): a test game needs no slot (user 2026-12-18: 'why pick one of the 4 saves?'), d0 = slot 0 (the test save file is used anyway) */   /* v26 HandleGameStartInput $00FF12: the file select really starts a game now */   /* v24 ClearGameData $0027B2 (v26: the test game is set up in lk_or_h_lsg; a plain pass-through now) */
static void lk_or_h_logo(void) { if (!lk_or_skiplogo) { lk_or_o_logo(); return; } func_table_rts(); }   /* v24: back to the file select without the SEGA logo ... */
static void lk_or_h_title(void) { if (!lk_or_skiplogo) { lk_or_o_title(); return; } lk_or_skiplogo = 0; g_m68k.flag_C = 1; func_table_rts(); }   /* ... and the title (carry set = 'start pressed') */
int lk_sc_force, lk_sc_tx = -1, lk_sc_ty;   /* 2026-12-28 (tools/patch_ownscene.py): the editor plays scene lk_sc_force: the test starts in the room given (not in the start room), Nigel on this file cell */
int lk_or_test(const char *json) {   /* the room editor's 'Test room': compose the saved room file, Nigel goes there when the game runs again; room number, -1 = error,
                                        -2 = no game running (v12, user 2026-12-09: from the file select the warp waited until a save was loaded, much later) */
  if (lk_or_state < 0) return -1;
  const int fsel = !lk_in_menu() && platform_frame_number() - lk_or_loopf > 30;   /* no game runs */
  if (fsel && !lk_or_in_fs()) return -2;   /* v24: only the file select can start a test game */
  lk_or_reload = -1;   /* (the test warp enters the room anyway) */
  if (lk_or_cur() < 816) { lk_or_orig = lk_or_cur(); lk_or_ox = bus_read8(0xFF5400); lk_or_oy = bus_read8(0xFF5401); }   /* v14: where the test started (a new test from inside an own room keeps it) */
  { int i; for (i = 816; i < LK_OR_MAX; i++) if (lk_or_rooms[i]) lk_or_stale[i] = 1; }   /* v17: the editor may have changed any room file */
  lk_or_json(json, 900); if (lk_or_lastroom < 0) return -1;
  { char sf[700]; FILE *fp; int sr = -1; snprintf(sf, sizeof sf, "%s/start_room.txt", lk_or_dir); if ((fp = fopen(sf, "r"))) { if (fscanf(fp, "%d", &sr) != 1) sr = -1; fclose(fp); }   /* v17 (user 2026-12-12): the start room - 'Test room' always starts there */
    if (sr >= 816 && sr < LK_OR_MAX && sr != lk_or_lastroom && lk_sc_force <= 0) { char pth[1024]; const int cur = lk_or_lastroom; if (lk_or_path(sr, pth, sizeof pth)) { lk_or_json(pth, sr); if (lk_or_lastroom != sr) lk_or_lastroom = cur; } } }
  if (fsel) { const lk_or_t *r = lk_or_rooms[lk_or_lastroom]; lk_or_fsgo = r->room; lk_or_fsx = (lk_sc_tx >= 0 ? lk_sc_tx : r->sx) + 12; lk_or_fsy = (lk_sc_tx >= 0 ? lk_sc_ty : r->sy) + 12; lk_sc_tx = -1; lk_or_orig = -1;   /* v24: the file select starts the test game (patch_options.py lk_h_fsel) */
    lk_or_veil_on(0); printf("ownroom: test game from the file select -> room %d cell %d,%d\n", r->room, lk_or_fsx, lk_or_fsy); fflush(stdout); return r->room; }   /* (v30: black until the test room has faded in: no file select between the editor and the room) */
  { const lk_or_t *r = lk_or_rooms[lk_or_lastroom]; lk_or_wroom = r->room; lk_or_wx = (lk_sc_tx >= 0 ? lk_sc_tx : r->sx) + 12; lk_or_wy = (lk_sc_tx >= 0 ? lk_sc_ty : r->sy) + 12; lk_sc_tx = -1; lk_or_veil_on(0); return r->room; }   /* v17: black until Nigel stands in the room */
}
int lk_or_autoback(void) {
  { static long tf = -2; static char tp[600]; if (tf == -2) { const char *e = getenv("LANDSTALKER_ORTEST"); tf = -1; if (e && sscanf(e, "%ld:%599s", &tf, tp) != 2) tf = -1; }   /* test aid: 'frame:room.json' = the editor's START (Test room) at that frame */
    if (tf >= 0 && platform_frame_number() >= tf) { printf("ownroom: test aid ORTEST at frame %ld -> %d\n", platform_frame_number(), lk_or_test(tp)); fflush(stdout); tf = -1; } }
  { static long tt = -2; if (tt == -2) { const char *e = getenv("LANDSTALKER_ORTOUCH"); tt = e && *e ? atol(e) : -1; }   /* test aid: at this frame act as if the editor saved the room Nigel stands in (lk_or_touch: entered again at his cell) */
    if (tt >= 0 && platform_frame_number() >= tt) { tt = -1; lk_or_touch(lk_or_cur()); } }
  { static long ef = -2; if (ef == -2) { const char *e = getenv("LANDSTALKER_OREND"); ef = e && *e ? atol(e) : -1; }   /* test aid: frame of an 'End test' (as the Options row) */
    if (ef >= 0 && platform_frame_number() >= ef) { ef = -1; lk_or_end_test(); } }   /* v11 (2026-12-09, user: 'Start Raum testen ... da passiert nichts'): a 'Test room' is waiting and the Start menu is still open
                                (the workshop was opened from Options > Mods): B pulses (8 frames on / 8 off) close the menu, then the game loop warps
                                (a plain replay never sets lk_or_wroom: only the workshop's START does; the pulses are recorded like any button) */
  if ((lk_or_wroom < 0 && !lk_or_tofs) || !lk_in_menu()) return 0;   /* (v24: also for the way back to the file select) */
  return (platform_frame_number() & 8) != 0;
}
int lk_or_room_on(int room);
static gen_func_t lk_or_o_hdi;
static int lk_or_lad_push, lk_or_lad_n;
static void lk_or_h_hdi(void) {   /* LK_ORLADDER v1 (user 2026-12-13: 'ich kann dann nicht hochklettern'): HandleDirectionalInput $0018C4 in an OWN room.  The game climbs an NE ladder
     (foot floor type $0C, HandleUpRight loc $1A98) only when Nigel's SubX is 7 or 8; off centre he just pushes against the wall.  In room 462 the wall behind the
     ladder is one cell wide, so the game's corner slide carries him across the centre; in front of a long own wall nothing does.  So: while he stands on a $0C cell,
     does not climb and is pushed against something (no move in the last frame) off centre, the d-pad nibble becomes the diagonal toward the centre (SE +X or NW -X,
     speed 2 per frame) for this call only, at most 16 frames per push; centred, the player's own press climbs.  (NW ladders test SubX along the climb axis: no help needed.)
     Original rooms: untouched. */
  const uint8_t c = bus_read8(0xFF0F8Eu), sx = bus_read8(0xFF5402u);
  uint32_t before;
  const int foot = (c & 0x0F) && lk_or_room_on(lk_or_cur()) && (bus_read8(0xFF5423u) & 0x3F) == 0x0C && !(bus_read8(0xFF542Cu) & 0x10) && bus_read16(0xFF12DEu) == 0;
  if (!foot) { lk_or_lad_push = 0; lk_or_lad_n = 0; lk_or_o_hdi(); return; }
  if (lk_or_lad_push && ((sx + 1) & 0xFE) != 8 && lk_or_lad_n < 16) { lk_or_lad_n++;
    bus_write8(0xFF0F8Eu, (uint8_t)((c & 0xF0) | (sx < 7 ? 0x0A : 0x05))); lk_or_o_hdi(); bus_write8(0xFF0F8Eu, c); return; }
  if (lk_or_lad_push && lk_or_lad_n > 0 && ((sx + 1) & 0xFE) == 8) { lk_or_lad_n = 0;   /* centred after a nudge: one NE press (a plain Up would now pick its axis by the sideways facing) */
    bus_write8(0xFF0F8Eu, (uint8_t)((c & 0xF0) | 0x09)); lk_or_o_hdi(); bus_write8(0xFF0F8Eu, c); return; }
  before = ((uint32_t)bus_read8(0xFF5400u) << 24) | ((uint32_t)bus_read8(0xFF5401u) << 16) | ((uint32_t)sx << 8) | bus_read8(0xFF5403u);
  lk_or_o_hdi();
  lk_or_lad_push = before == (((uint32_t)bus_read8(0xFF5400u) << 24) | ((uint32_t)bus_read8(0xFF5401u) << 16) | ((uint32_t)bus_read8(0xFF5402u) << 8) | bus_read8(0xFF5403u));
  if (!lk_or_lad_push) lk_or_lad_n = 0;
}
static void lk_or_install(void) {
  static int done; if (done) return; done = 1;
  lk_or_load(); lk_or_state = 1;   /* v9: the hooks are always in (the room editor can add rooms any time); without own rooms every hook only runs the original */
  lk_or_o_params = func_table_lookup(0x002B4Eu); lk_or_o_visit = func_table_lookup(0x00293Cu); lk_or_o_isp = func_table_lookup(0x01953Au); lk_or_o_setz = func_table_lookup(0x002896u); lk_or_o_warps = func_table_lookup(0x009EF8u);
  if (!lk_or_o_params || !lk_or_o_visit || !lk_or_o_isp || !lk_or_o_setz || !lk_or_o_warps) { fprintf(stderr, "ownroom: a room load function was not found, own rooms off\n"); lk_or_state = 0; return; }
  func_table_register(0x002B4Eu, lk_or_h_params); func_table_register(0x00293Cu, lk_or_h_visit); func_table_register(0x01953Au, lk_or_h_isp); func_table_register(0x002896u, lk_or_h_setz); func_table_register(0x009EF8u, lk_or_h_warps);
  lk_or_o_loop = func_table_lookup(0x001788u); if (lk_or_o_loop) func_table_register(0x001788u, lk_or_h_loop);
  lk_or_o_hdi = func_table_lookup(0x0018C4u); if (lk_or_o_hdi) func_table_register(0x0018C4u, lk_or_h_hdi);
  lk_or_o_fin = func_table_lookup(0x008E9Cu); if (lk_or_o_fin) func_table_register(0x008E9Cu, lk_or_h_fin);   /* v36 (chains with patch_shadow.py lk_h_shfade) */
  lk_or_o_lsg = func_table_lookup(0x0015C2u); lk_or_o_cgd = func_table_lookup(0x0027B2u); lk_or_o_logo = func_table_lookup(0x038600u); lk_or_o_title = func_table_lookup(0x038604u); lk_or_o_gss = func_table_lookup(0x00EE84u);   /* v24 (v25: + the file select) */
  if (lk_or_o_lsg && lk_or_o_cgd && lk_or_o_logo && lk_or_o_title) { func_table_register(0x0015C2u, lk_or_h_lsg); func_table_register(0x0027B2u, lk_or_h_cgd); func_table_register(0x038600u, lk_or_h_logo); func_table_register(0x038604u, lk_or_h_title); if (lk_or_o_gss) func_table_register(0x00EE84u, lk_or_h_gss); lk_or_o_gsi = func_table_lookup(0x00FF12u); if (lk_or_o_gsi) func_table_register(0x00FF12u, lk_or_h_gsi); lk_or_o_gbi = func_table_lookup(0x00EFF0u); if (lk_or_o_gbi) func_table_register(0x00EFF0u, lk_or_h_gbi); lk_or_o_lrm = func_table_lookup(0x0029E8u); if (lk_or_o_lrm) func_table_register(0x0029E8u, lk_or_h_lrm); lk_or_o_fcd = func_table_lookup(0x00A114u); if (lk_or_o_fcd) func_table_register(0x00A114u, lk_or_h_fcd); lk_or_o_slp = func_table_lookup(0x000B7Au); if (lk_or_o_slp) func_table_register(0x000B7Au, lk_or_h_slp); lk_or_o_dts = func_table_lookup(0x004B52u); if (lk_or_o_dts) func_table_register(0x004B52u, lk_or_h_dts); }
  else fprintf(stderr, "ownroom: file select test game functions not found\n");   /* LK_ORLADDER v1: centring at an NE ladder foot (own rooms only) */   /* after the WARP test aid's wrapper (installed before): both run */
}
/* for the own renderer (vdp_render.c) */
int lk_or_z(int room, int U, int V) {   /* z16 of the picture point (U, V), -32768 = none */
  const lk_or_t *r = lk_or_get(room); int i, j;
  if (!r) return -32768;
  i = U - r->U0; j = V - r->V0;
  if (i < 0 || j < 0 || i >= r->W || j >= r->H) return -32768;
  return r->z16[j * r->W + i];
}
int lk_or_plants(int room, const int16_t (**rows)[5]) { const lk_or_t *r = lk_or_get(room); *rows = r ? (const int16_t (*)[5])r->pl : NULL; return r ? r->npl : 0; }   /* the light's plant model instances of an own room */
int lk_or_flame(int room, int i, int *v, unsigned int *kind) { const lk_or_t *r = lk_or_get(room); if (!r || i < 0 || i >= r->nlt) return 0; v[0] = r->lt[i].x; v[1] = r->lt[i].y; v[2] = r->lt[i].z; v[3] = r->lt[i].own; *kind = r->lt[i].kind; return 1; }   /* v41: light i of the room's flames (world units) */
int lk_or_ltblob(int room, const unsigned char **b) { const lk_or_t *r = lk_or_get(room); *b = r ? r->ltd : NULL; return r ? (int)r->nltd : 0; }   /* the own room's light shapes (patch_lights.py --data-bin format) */
int lk_or_orgs(int room, const uint32_t **org, int *W, int *H, int *U0, int *V0) { const lk_or_t *r = lk_or_get(room); if (!r || !r->org) return 0; *org = r->org; *W = r->W; *H = r->H; *U0 = r->U0; *V0 = r->V0; return 1; }   /* texture mods: the own room's pixel origins (catalogue BORG) */
int lk_or_borgkey(uint32_t ref, uint32_t *key, int *palroom) { const unsigned char *q; if (!lk_or_cat || !lk_or_cat->borgk || ref == 0 || ref > lk_or_cat->nborgk) return 0; q = lk_or_cat->borgk + 8 * (size_t)(ref - 1); *key = (uint32_t)q[0] | (uint32_t)q[1] << 8 | (uint32_t)q[2] << 16 | (uint32_t)q[3] << 24; *palroom = q[4] | q[5] << 8; return 1; }   /* the (group, list, index) key + palette room of an origin's key number */
int lk_or_objcell(int room, int x, int y) { const lk_or_t *r = lk_or_get(room); return r && r->objc && x >= 0 && y >= 0 && x < 74 && y < 74 && r->objc[y * 74 + x]; }   /* v33 (patch_lights.py LK_LTOWNBOX): a placed object's footprint cell */
int lk_or_tpl(int room) { const lk_or_t *r = lk_or_get(room); return r ? r->tpl : room; }   /* the ROM room whose tables stand in for `room` */
int lk_or_indoor(int room) { const lk_or_t *r = lk_or_get(room); return r && r->indoor; }
int lk_or_noshaft(int room) { const lk_or_t *r = lk_or_get(room); return r && r->noshaft; }   /* v22: own room without 'Light shafts: On' (room list; default off) */   /* v21: an own room marked 'Indoors' in the room list (light: no sun, AO + key light like the original's indoor rooms; no cloud shadows) */
int lk_or_room_on(int room) { return lk_or_get(room) != NULL && lk_or_applied == room; }   /* an own room is loaded and its height map in place */
int lk_or_px(int room, int U, int V) {   /* picture pixel at image point (U, V): -1 = nothing (black), else 9 bit colour */
  const lk_or_t *r = lk_or_get(room); int i, j, c;
  if (!r) return -1;
  i = U - r->U0; j = V - r->V0;
  if (i < 0 || j < 0 || i >= r->W || j >= r->H) return -1;
  c = r->pic[j * r->W + i]; return c == 0xFFFF ? -1 : c;
}
'''
    s = s.replace(anchor, module + anchor, 1)
    w = "        lk_warp_install();   /* LANDSTALKER_WARP test aid */\n"
    assert s.count(w) == 1, "func_table.c: run patch_warp.py first (install chain)"
    s = s.replace(w, w + "        lk_or_install();   /* LK_OWNROOM v10 */\n", 1)
    open(p, "w").write(s)
    print("func_table.c patched:", VER)

# ---- input.c (v11): the 'Test room' closes the Start menu by itself (B pulses from lk_or_autoback) ----
p = os.path.join(root, "src/input.c"); s = open(p).read()
if "lk_or_autoback" not in s:
    a = "    lk_keys_step(keys, lk_pads, &buttons);   /* LK_KEYS v1 */\n"
    assert s.count(a) == 1, "input.c: run patch_keys.py first"
    s = s.replace(a, a + "    { extern int lk_or_autoback(void); if (lk_or_autoback()) buttons |= GEN_BTN_B; }   /* LK_OWNROOM v11: the editor's 'Test room' leaves the Start menu */\n"
                  "    { extern int lk_or_walkin(void); const int w = lk_or_walkin(); if (w == 1) buttons |= GEN_BTN_DOWN | GEN_BTN_LEFT; else if (w == 2) buttons |= GEN_BTN_DOWN | GEN_BTN_RIGHT; }   /* LK_OWNROOM v17: the walk in from a top-edge exit */\n", 1)
    open(p, "w").write(s); print("input.c patched: LK_OWNROOM v11")
s = open(p).read()
if "lk_or_starthold" not in s:
    a = "    buttons |= platform_scripted_buttons();\n"
    assert s.count(a) == 1, "input.c: platform_scripted_buttons line missing"
    s = s.replace(a, a + "    { extern void lk_or_starthold(int held); lk_or_starthold((buttons & GEN_BTN_START) != 0); }   /* LK_OWNROOM v20: START held in a test room = End test (after the scripted buttons: replays too) */\n", 1)
    open(p, "w").write(s); print("input.c patched: LK_OWNROOM v20")

# ---- vdp_render.c: the own renderer draws own rooms ----
p = os.path.join(root, "ext/Genesis-Plus-GX/core/vdp_render.c")
s = open(p).read()
if VER not in s:
    decl = ("extern int lk_or_tpl(int room); extern int lk_or_room_on(int room); extern int lk_or_px(int room, int U, int V); extern int lk_or_z(int room, int U, int V);   /* " + VER + " (tools/patch_ownroom.py) */\n"
            "extern int16_t lk_o_shz[];   /* v35 (patch_shadow.py v8) */\n" "static int16_t lk_or_spk[224][448]; static int lk_or_curk = 32767;   /* " + VER + ": per figure pixel K = 8 (x + y) of its figure in room file cells (BG-relative picture rows), 32767 = unknown (always in front) */\n"
            "static int16_t lk_or_spz[224][448]; static int lk_or_curz;   /* v32: per figure pixel the figure's foot height (entity +12): a pixel BELOW the foot row (a lying figure's head) counts at the foot height, not under the floor */\n")
    fl = "static void lk_o_room_load(int room) {"
    assert s.count(fl) == 1, "vdp_render.c: run patch_own.py first (lk_o_room_load not found)"
    s = s.replace(fl, decl + fl, 1)
    t = "  uint32_t tab = OL(0xA0A00), e = tab + 8u * (uint32_t)room, tp = OL(0x44010);\n"
    assert s.count(t) == 1, "vdp_render.c: lk_o_room_load layout changed"
    s = s.replace(t, "  uint32_t tab = OL(0xA0A00), e = tab + 8u * (uint32_t)lk_or_tpl(room), tp = OL(0x44010);   /* LK_OWNROOM: an own room uses its template's tileset */\n", 1)
    pp = "pbase = 0x11C926u + 26u * (uint32_t)OB(OL(0xA0A00) + 8u * (uint32_t)room + 5);"
    assert s.count(pp) == 1, "vdp_render.c: lk_o_palette room palette line changed"
    s = s.replace(pp, "pbase = 0x11C926u + 26u * (uint32_t)OB(OL(0xA0A00) + 8u * (uint32_t)lk_or_tpl(room) + 5);   /* LK_OWNROOM: the template's room palette (fade levels are matched against it) */", 1)
    c = "      else if (rm >= 0 && rm <= 815) {"
    assert s.count(c) == 1, "vdp_render.c: own renderer room range changed"
    s = s.replace(c, "      else if ((rm >= 0 && rm <= 815) || lk_or_room_on(rm)) {   /* LK_OWNROOM: own rooms 816..1023 */", 1)
    sp = "    lk_o_spr[Y][X] = (uint16)(0x200 | (prio ? 0x100 : 0)"
    assert s.count(sp) == 2, "vdp_render.c: sprite pixel writes changed"
    s = s.replace(sp, "    if (X < 448) lk_or_spk[Y][X] = (int16_t)lk_or_curk;   /* LK_OWNROOM */\n    if (X < 448) lk_or_spz[Y][X] = (int16_t)lk_or_curz;   /* v32 */\n" + sp)
    ent = "    for (pc = 0; pc < e->np; pc++) {\n      int xx; uint32 key = lk_o_pkey(e, pc, &xx);\n"
    assert s.count(ent) == 1, "vdp_render.c: lk_o_sprites piece loop changed"
    s = s.replace(ent, "    { int xw = (src[((0xFF5414u + (uint32_t)offs[k]) & 0xFFFF) ^ 1] << 8) | src[((0xFF5415u + (uint32_t)offs[k]) & 0xFFFF) ^ 1], yw = (src[((0xFF5416u + (uint32_t)offs[k]) & 0xFFFF) ^ 1] << 8) | src[((0xFF5417u + (uint32_t)offs[k]) & 0xFFFF) ^ 1];\n"
                          "      lk_or_curz = (int16_t)((src[((0xFF5412u + (uint32_t)offs[k]) & 0xFFFF) ^ 1] << 8) | src[((0xFF5413u + (uint32_t)offs[k]) & 0xFFFF) ^ 1]);   /* v32: +12 = Z (foot height) */\n"
                          "      lk_or_curk = (xw + yw) / 2 - 192; }   /* LK_OWNROOM: entity +14 / +16 = X / Y in world units (16 per cell, game cell = file cell + 12) */\n" + ent, 1)
    pe = "      cum += e->pws[pc] * e->phs[pc];\n    }\n"
    assert s.count(pe) == 1, "vdp_render.c: lk_o_sprites piece loop end changed"
    s = s.replace(pe, pe + "    lk_or_curk = 32767;   /* LK_OWNROOM: effect pieces drawn outside a figure have no depth (always in front) */\n", 1)
    b = "      lk_o_shok[i] = (!black"
    assert s.count(b) == 1, "vdp_render.c: own renderer pixel loop changed"
    hook = ("      lk_o_shz[i] = -32768;   /* v35 */\n"
            "      if (!black && src != 4 && lk_or_room_on(rm)) {   /* LK_OWNROOM: the own room's picture (2026-12-12: also in the widescreen margins: they were black, user '16:10 greift nicht'); a figure pixel is hidden where the scenery's 3D point at this pixel is higher than the figure's (same ray: in front) */\n"
            "        int U = ubase + x - lk_sm_sxn, V = vbase - lk_sm_syn, oc = lk_or_px(rm, U, V), hide = 0;\n"
            "        if (src == 1 && oc >= 0 && sl >= 0 && sl < 224 && si >= 0 && si < 448 && lk_or_spk[sl][si] != 32767) { int zs = lk_or_z(rm, U, V), zf = lk_or_spk[sl][si] - (V - 192); if (zf < lk_or_spz[sl][si]) zf = lk_or_spz[sl][si]; if (zs != -32768 && zs > zf + 4) hide = 1; }   /* (v32: not below the foot height) */\n"
            "        if (src != 1 || hide) { if (oc >= 0 && lk_o_lvl0) { int md = lk_o_darken(((oc >> 6) & 7) << 9 | ((oc >> 3) & 7) << 5 | (oc & 7) << 1, lk_o_lvl0); oc = ((md >> 9) & 7) << 6 | ((md >> 5) & 7) << 3 | ((md >> 1) & 7); }   /* fades: the room line's fade level (DarkenColour, as the original tiles) */\n"
            "          col = oc < 0 ? pixel_lut[1][0] : pixel_lut[1][oc]; src = oc < 0 ? 0 : 3; if (oc >= 0) lk_o_shz[i] = (int16_t)lk_or_z(rm, U, V); } }   /* v35: the scenery's height at this pixel (round shadows) */\n")
    s = s.replace(b, hook + b, 1)
    open(p, "w").write(s)
    print("vdp_render.c patched:", VER)

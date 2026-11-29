#!/usr/bin/env python3
"""WORLD MAP in the game (user 2026-11-29: the isometric map replaces the schematic room map; only VISITED rooms, unvisited ones invisible).
The Map binding (pad L4, key M) opens the whole world map (every town, route and dungeon on one isometric picture, the rooms drawn from the
ROM) centred on Nigel's room, over the paused game, instead of LK_ROOMMAP's area map.  D-pad / stick / arrows scroll (held: continuous),
L1 / R1 (PageUp / PageDown, + / -) zoom; any other new button closes (as before).  Shown: the rooms the game itself marked as visited
(g_RoomVisitedFlags $FF10C0, bit per room from RoomVisitedFlagLookup $00C74E: build/worldmap/rooms.txt 'B'), a story variant counts for its
base room ('V'), a split room's piece for its room ('P'), and Nigel's room; the current room's white outline breathes slowly while the view
stands still (v3, user: 'leicht ... atmet langsam'); v6: the picture is drawn in 512 x 512 chunks (cached, up to 48, drawn ahead in pauses) so scrolling only copies; a line into an unvisited room was a short stub in v3; v4: unvisited rooms are drawn DARK (22 %) with whole lines; v5: as flat dark grey SILHOUETTES (no picture, user: no spoilers).
Code: the drawing is Project Tuesday's isomap_draw.c by opojp (MIT, tools/worldmap/; the author agreed), compiled in its own file
core/lk_worldmap.c with a small API (lk_wm_*); the data (map.bin, layout_overworld.map + .bake, rooms.txt) is built from the player's ROM
by tools/worldmap.py (<exe dir>/worldmap, LANDSTALKER_WMAPDIR overrides).  Without the data the old room map stays.  Picture only: the game
state is untouched (Off = bit exact by construction).
Test aid: LANDSTALKER_MAPSHOT=f1,.. (as LK_ROOMMAP) writes the world map as it would open (LANDSTALKER_WMAP_SIZE 0..8, default 3 = 8 x 4;
LANDSTALKER_MAPSHOT_ALL=1 every room); LANDSTALKER_WMAP=0 = the old room map.
Needs patch_roommap.py (LK_ROOMMAP v13) before it.  Idempotent.  usage: patch_worldmap.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_WMAP v6"
HERE = os.path.dirname(os.path.abspath(__file__))

def rep(s, a, b, what):
    assert s.count(a) == 1, ("anchor not found once: " + what, a[:90])
    return s.replace(a, b)

# ---- core/lk_worldmap.c: the drawing (isomap_draw.c) + our API ----------------------------------------------------------------
draw = open(os.path.join(HERE, "worldmap", "isomap_draw.c"), encoding="utf-8").read()
api = r'''
/* ---- ''' + VER + r''': Project-Friday's API over the drawing above (tools/patch_worldmap.py) ---- */
#include <stdint.h>
int lk_wmp_load(const char *dir) {   /* map.bin + the overworld layout (+ its baked outlines) -> number of rooms, 0 = none */
    char p[1200];
    imap_compass = 0; imap_longest = 0; imap_prop = 1; imap_still = 1; imap_hide_gray = 1;
    snprintf(p, sizeof p, "%s/map.bin", dir); if (imap_load(p)) return 0;
    snprintf(p, sizeof p, "%s/layout_overworld.map", dir);
    if (imap_load_layout(p)) { snprintf(p, sizeof p, "%s/layout.map", dir); if (imap_load_layout(p)) return 0; }
    { char b[1300]; snprintf(b, sizeof b, "%s.bake", p); imap_load_bake(b); }
    return NR;
}
int lk_wmp_on_map(int id) { return id >= 0 && id < 4096 && NR > 0 && R[room_ix[id]].id == id; }
int lk_wmp_prepare(int size, int cur, int (*seen)(int)) {   /* the layout at this size (0 = 64 x 32 .. 3 = 8 x 4 .. 8), cur = the map room of Nigel */
    static unsigned char *lit; static int nlit;   /* v4 (user: 'dunkle Raeume statt nichts, nicht Stummelwege'): every room drawn, an unvisited one DARK (imap_lit 2 = OTHER_DIM), the lines whole */
    if (nlit < NR) { free(lit); lit = (unsigned char *)malloc((size_t)NR); nlit = lit ? NR : 0; }
    if (lit) { for (int i = 0; i < NR; i++) lit[i] = (unsigned char)(seen(R[i].id) ? 1 : 2); }
    imap_seen = NULL; imap_lit = lit; pf_other_dim = 0.22; pf_silhouette = 1;   /* v5 (user: 'wirklich nur eine Silhouette, keine Spoiler') */ imap_stub = 0; imap_stub_unseen = 0; no_border = 0; imap_no_portal_ids = size >= 3; imap_no_checks = 1; imap_cur_box = 1;
    return imap_prepare(size, cur);
}
void lk_wmp_extent(int *w, int *h) { *w = IMAP_W; *h = IMAP_H; }
void lk_wmp_focus(int id, int nx, int ny, double *x, double *y) {   /* Nigel on the whole picture (his tile, else his room's middle) */
    int ri, j;
    imap_origin();
    *x = IMAP_W / 2.0; *y = IMAP_H / 2.0;
    if (!lk_wmp_on_map(id)) return;
    ri = room_ix[id];
    room_centre(ri, x, y);
    for (j = 0; j < R[ri].nt; j++) {
        const tile_t *t = &T[R[ri].t0 + j];
        if (t->x != nx || t->y != ny) continue;
        double X = cell_x(ri, t->x) + 0.5, Y = cell_y(ri, t->y) + 0.5;
        *x = scr_x(ri, X, Y); *y = scr_y(ri, X, Y, MODE_A ? t->z * TH / 2.0 : 0);
        break;
    }
    *x /= imap_ss; *y /= imap_ss;
}
void lk_wmp_draw(uint32_t *buf, int w, int h, double ox, double oy, int frame, int box) {   /* box: the current room's white outline (v3: 0 / 1 for the breathing) */   /* a w x h window at (ox, oy) of the whole picture -> buf (ARGB, opaque) */
    int mg = imap_outline_margin(), W0 = w, H0 = h, y, i;
    w += 2 * mg; h += 2 * mg; ox -= mg; oy -= mg;   /* (the outlines need their surroundings: drawn mg px larger, the window cut out) */
    FRAME = frame; imap_cur_box = box;
    imap_render(w, h, ox, oy, 0);
    for (y = 0; y < H0; y++) for (i = 0; i < W0; i++) buf[y * W0 + i] = 0xFF000000u | IMG[(y + mg) * w + i + mg];
}
'''
gpgx = os.path.join(root, "ext", "Genesis-Plus-GX", "core")
open(os.path.join(gpgx, "lk_worldmap.c"), "w", encoding="utf-8").write(
    "/* " + VER + ": the world map's drawing, compiled on its own (tools/patch_worldmap.py). isomap_draw.c: Project Tuesday by opojp,\n"
    "   MIT licence (tools/worldmap/LICENSE_ProjectTuesday.txt). */\n" + draw + api)
cm = os.path.join(root, "CMakeLists.txt")
if os.path.isfile(cm):
    t = open(cm).read()
    if "lk_worldmap.c" not in t:
        assert t.count("${GPGX_DIR}/vdp_render.c") == 1, "genrecomp CMakeLists layout changed"
        open(cm, "w").write(t.replace("${GPGX_DIR}/vdp_render.c", "${GPGX_DIR}/vdp_render.c\n    ${GPGX_DIR}/lk_worldmap.c", 1))

# ---- platform_sdl.c: the map binding opens the world map ----------------------------------------------------------------------------
p = os.path.join(root, "src", "platform_sdl.c")
s = open(p).read()
if VER in s:
    print("platform_sdl.c already patched: " + VER)
else:
    assert "LK_ROOMMAP v13" in s, "platform_sdl.c: run patch_roommap.py first"
    module = r'''/* ---- ''' + VER + r''': the world map (tools/patch_worldmap.py) ---- */
extern int lk_wmp_load(const char *dir); extern int lk_wmp_on_map(int id); extern int lk_wmp_prepare(int size, int cur, int (*seen)(int));
extern void lk_wmp_extent(int *w, int *h); extern void lk_wmp_focus(int id, int nx, int ny, double *x, double *y);
extern void lk_wmp_draw(uint32_t *buf, int w, int h, double ox, double oy, int frame, int box);
static int lk_wmx_st;   /* 0 not read yet, 1 ready, -1 none (the old room map) */
static short lk_wmx_bit[1024], lk_wmx_var[4096]; static short lk_wmx_pc[16][6]; static int lk_wmx_npc;
static int lk_wmx_size = 3, lk_wmx_cur = -1, lk_wmx_nx, lk_wmx_ny, lk_wmx_all;
static double lk_wmx_fx, lk_wmx_fy, lk_wmx_px, lk_wmx_py;   /* Nigel on the whole picture; the view's scroll offset (window px) */
static int lk_wmx_ready(void) {
    if (lk_wmx_st) return lk_wmx_st > 0;
    lk_wmx_st = -1;
    { const char *e = getenv("LANDSTALKER_WMAP"); if (e && *e == '0') return 0; }
    char dir[700], path[760], l[128]; FILE *f; int a, b, x0, y0, x1, y1;
    { const char *e = getenv("LANDSTALKER_WMAPDIR"); if (e && *e) snprintf(dir, sizeof dir, "%s", e); else { char *bp = SDL_GetBasePath(); snprintf(dir, sizeof dir, "%sworldmap", bp ? bp : "./"); if (bp) SDL_free(bp); } }
    for (int i = 0; i < 1024; i++) lk_wmx_bit[i] = -1;
    for (int i = 0; i < 4096; i++) lk_wmx_var[i] = -1;
    snprintf(path, sizeof path, "%s/rooms.txt", dir); f = fopen(path, "r");
    if (!f) { printf("worldmap: no map data (%s): the old room map\n", path); return 0; }
    while (fgets(l, sizeof l, f)) {
        if (l[0] == 'B' && sscanf(l + 2, "%d %d", &a, &b) == 2 && a >= 0 && a < 1024) lk_wmx_bit[a] = (short)b;
        else if (l[0] == 'V' && sscanf(l + 2, "%d %d", &a, &b) == 2 && a >= 0 && a < 4096) lk_wmx_var[a] = (short)b;
        else if (l[0] == 'P' && sscanf(l + 2, "%d %d %d %d %d %d", &a, &b, &x0, &y0, &x1, &y1) == 6 && lk_wmx_npc < 16) { short *q = lk_wmx_pc[lk_wmx_npc++]; q[0] = (short)a; q[1] = (short)b; q[2] = (short)x0; q[3] = (short)y0; q[4] = (short)x1; q[5] = (short)y1; }
    }
    fclose(f);
    Uint32 t0 = SDL_GetTicks(); int n = lk_wmp_load(dir);
    if (n <= 0) { printf("worldmap: map data in %s unreadable: the old room map\n", dir); return 0; }
    printf("worldmap: %d rooms (%u ms)\n", n, (unsigned)(SDL_GetTicks() - t0));
    { const char *e = getenv("LANDSTALKER_MAPSHOT_ALL"); lk_wmx_all = e && *e == '1'; }
    lk_wmx_st = 1; return 1;
}
static int lk_wmx_visited(int id) { const uint8_t *m = bus_get_ram(); if (id < 0 || id >= 1024 || lk_wmx_bit[id] < 0) return 0; int b = lk_wmx_bit[id]; return b < 8 * 96 && (m[((0xFF10C0 + (b >> 3)) & 0xFFFF) ^ 1] >> (b & 7) & 1); }   /* v2: the bits run to 641 ($FF10C0..$FF1110; v1 read only 0..511: Mercator's houses stayed hidden, user 2026-11-29) */
static int lk_wmx_base(int id) {   /* the room on the map for a game room: itself, else what it is a variant of */
    if (lk_wmp_on_map(id)) return id;
    if (id >= 0 && id < 4096 && lk_wmx_var[id] >= 0 && lk_wmp_on_map(lk_wmx_var[id])) return lk_wmx_var[id];
    return -1;
}
static int lk_wmx_at(int id, int x, int y) {   /* ... and its piece when Nigel's cell is in one */
    int b = lk_wmx_base(id);
    for (int i = 0; b >= 0 && i < lk_wmx_npc; i++) if (lk_wmx_pc[i][0] == b && x >= lk_wmx_pc[i][2] && x <= lk_wmx_pc[i][4] && y >= lk_wmx_pc[i][3] && y <= lk_wmx_pc[i][5] && lk_wmp_on_map(lk_wmx_pc[i][1])) return lk_wmx_pc[i][1];
    return b;
}
static int lk_wmx_seen(int id) {   /* drawn: Nigel's room, a visited room, or one of its variants / its pieces' room visited */
    if (lk_wmx_all || id == lk_wmx_cur) return 1;
    if (lk_wmx_visited(id)) return 1;
    if (id >= 0 && id < 4096 && lk_wmx_var[id] >= 0 && lk_wmx_var[id] != id && lk_wmx_seen(lk_wmx_var[id])) return 1;   /* a piece: as its room */
    for (int v = 0; v < 1024; v++) if (lk_wmx_var[v] == id && v != id && lk_wmx_visited(v)) return 1;
    return 0;
}
static int lk_wmx_state(void) {   /* Nigel's room on the map -> 1 */
    const uint8_t *m = bus_get_ram();
    int room = (m[0x1204 ^ 1] << 8) | m[0x1205 ^ 1];
    lk_wmx_nx = m[0x5400 ^ 1]; lk_wmx_ny = m[0x5401 ^ 1];
    lk_wmx_cur = lk_wmx_at(room, lk_wmx_nx, lk_wmx_ny);
    return lk_wmx_cur >= 0;
}
static void lk_wmx_layout(void) {   /* (size or Nigel changed) the layout + Nigel's place on it */
    lk_wmp_prepare(lk_wmx_size, lk_wmx_cur, lk_wmx_seen);
    lk_wmp_focus(lk_wmx_cur, lk_wmx_nx, lk_wmx_ny, &lk_wmx_fx, &lk_wmx_fy);
}
#define LK_WMC 512
#define LK_WMC_N 48
typedef struct { int cx, cy, used; uint32_t *b, *a; long t; } lk_wmc_t;   /* v6: a 512 x 512 chunk of the whole picture: b without, a with the current room's outline (NULL = the same) */
static lk_wmc_t lk_wmc[LK_WMC_N]; static long lk_wmc_tick; static int lk_wmx_bok, lk_wmx_vdirty;   /* bok: the view stands still (breathing on) */
static void lk_wmc_clear(void) { for (int i = 0; i < LK_WMC_N; i++) { free(lk_wmc[i].b); free(lk_wmc[i].a); lk_wmc[i].b = lk_wmc[i].a = NULL; lk_wmc[i].used = 0; } }
static lk_wmc_t *lk_wmc_get(int cx, int cy, int make) {   /* the chunk (cx, cy): cached, else drawn now (make) -> NULL if not there */
    int fr = -1, old = 0;
    for (int i = 0; i < LK_WMC_N; i++) { if (lk_wmc[i].used && lk_wmc[i].cx == cx && lk_wmc[i].cy == cy) { lk_wmc[i].t = ++lk_wmc_tick; return &lk_wmc[i]; }
        if (!lk_wmc[i].used && fr < 0) fr = i; if (lk_wmc[i].used && lk_wmc[i].t < lk_wmc[old].t) old = i; }
    if (!make) return NULL;
    lk_wmc_t *c = &lk_wmc[fr >= 0 ? fr : old]; free(c->b); free(c->a); c->a = NULL; c->used = 0;
    c->b = (uint32_t *)malloc((size_t)LK_WMC * LK_WMC * 4); if (!c->b) return NULL;
    lk_wmp_draw(c->b, LK_WMC, LK_WMC, (double)cx * LK_WMC, (double)cy * LK_WMC, 0, 0);
    c->a = (uint32_t *)malloc((size_t)LK_WMC * LK_WMC * 4);
    if (c->a) { lk_wmp_draw(c->a, LK_WMC, LK_WMC, (double)cx * LK_WMC, (double)cy * LK_WMC, 0, 1); if (!memcmp(c->a, c->b, (size_t)LK_WMC * LK_WMC * 4)) { free(c->a); c->a = NULL; } }
    c->cx = cx; c->cy = cy; c->used = 1; c->t = ++lk_wmc_tick;
    return c;
}
static int lk_wmc_fdiv(double v) { return (int)floor(v / LK_WMC); }
static void lk_wmx_render(int W, int H) {   /* the window = the chunks under it; the outline breathes while the view stands still (v3) */
    if (lk_rm_bw != W || lk_rm_bh != H) { free(lk_rm_buf); lk_rm_buf = (uint32_t *)malloc((size_t)W * H * 4); lk_rm_bw = lk_rm_buf ? W : 0; lk_rm_bh = lk_rm_buf ? H : 0; }
    if (!lk_rm_buf) return;
    if (lk_wmx_vdirty) { lk_wmc_clear(); lk_wmx_vdirty = 0; }   /* (a new layout: zoom, opening) */
    double vx = floor(lk_wmx_fx - W / 2.0 + lk_wmx_px), vy = floor(lk_wmx_fy - H / 2.0 + lk_wmx_py);
    int t = 256; if (lk_wmx_bok) { double ph = SDL_GetTicks() / 1000.0 * 2.0 * 3.14159265 / 2.4; t = (int)(256 * (0.62 + 0.38 * cos(ph))); }   /* a slow breath, 2.4 s, 24 .. 100 % of the outline */
    for (int cy = lk_wmc_fdiv(vy); cy <= lk_wmc_fdiv(vy + H - 1); cy++) for (int cx = lk_wmc_fdiv(vx); cx <= lk_wmc_fdiv(vx + W - 1); cx++) {
        lk_wmc_t *c = lk_wmc_get(cx, cy, 1); int x0 = (int)((double)cx * LK_WMC - vx), y0 = (int)((double)cy * LK_WMC - vy);
        for (int y = y0 < 0 ? 0 : y0; y < H && y < y0 + LK_WMC; y++) {
            uint32_t *o = lk_rm_buf + (size_t)y * W; int xs = x0 < 0 ? 0 : x0, xe = x0 + LK_WMC < W ? x0 + LK_WMC : W;
            if (!c || !c->b) { for (int x = xs; x < xe; x++) o[x] = 0xFF000000u; continue; }
            const uint32_t *b = c->b + (size_t)(y - y0) * LK_WMC - x0, *a = c->a ? c->a + (size_t)(y - y0) * LK_WMC - x0 : NULL;
            if (!a) { memcpy(o + xs, b + xs, (size_t)(xe - xs) * 4); continue; }
            if (t >= 256) { memcpy(o + xs, a + xs, (size_t)(xe - xs) * 4); continue; }
            for (int x = xs; x < xe; x++) { uint32_t pa = a[x], pb = b[x]; if (pa == pb) { o[x] = pa; continue; }
                uint32_t q = 0xFF000000u; for (int sh = 0; sh < 24; sh += 8) { int va = (int)((pa >> sh) & 255), vb = (int)((pb >> sh) & 255); q |= (uint32_t)(vb + (va - vb) * t / 256) << sh; } o[x] = q; }
        }
    }
}
static int lk_wmx_prefetch(void) {   /* v6: one missing chunk of the ring around the view drawn ahead -> 1 (nothing left: 0) */
    if (lk_rm_bw <= 0) return 0;
    double vx = floor(lk_wmx_fx - lk_rm_bw / 2.0 + lk_wmx_px), vy = floor(lk_wmx_fy - lk_rm_bh / 2.0 + lk_wmx_py);
    for (int cy = lk_wmc_fdiv(vy) - 1; cy <= lk_wmc_fdiv(vy + lk_rm_bh - 1) + 1; cy++) for (int cx = lk_wmc_fdiv(vx) - 1; cx <= lk_wmc_fdiv(vx + lk_rm_bw - 1) + 1; cx++)
        if (!lk_wmc_get(cx, cy, 0)) { lk_wmc_get(cx, cy, 1); return 1; }
    return 0;
}
static int lk_wmx_modal(void) {   /* the world map is open: returns 0 when the window was closed (quit) */
    extern uint32_t lk_map_pad(void); SDL_Event ev; int closing = 0; Uint32 t0 = SDL_GetTicks(), tclose = 0, tl = SDL_GetTicks(), tidle = t0, tbr = t0; uint32_t prev;
    if (!lk_wmx_state() || !lk_rm_lastfb) { snprintf(lk_osd_text, sizeof lk_osd_text, "%s", lk_lang_trw("NO MAP HERE")); lk_osd_frames = 90; return 1; }
    lk_wmx_px = lk_wmx_py = 0; lk_wmx_layout(); lk_rm_open = 2; lk_rm_dirty = 1; lk_wmx_vdirty = 1; lk_wmx_bok = 0;
    printf("worldmap: open (room %d, size %d)\n", lk_wmx_cur, lk_wmx_size);
    if (s_audio_dev > 0) { SDL_PauseAudioDevice(s_audio_dev, 1); SDL_ClearQueuedAudio(s_audio_dev); }
    lk_disp_present(lk_rm_lastfb);
    prev = lk_map_pad();   /* the opening press is still held: only NEW presses count */
    for (;;) {
        int redraw = 0, kdown = -1, zoom = 0;
        while (SDL_PollEvent(&ev)) {   /* keyboard / window only (controller events are switched off by LK_PADTHREAD) */
            if (ev.type == SDL_QUIT) { lk_rm_open = 0; if (s_audio_dev > 0) SDL_PauseAudioDevice(s_audio_dev, 0); return 0; }
            if (ev.type == SDL_KEYDOWN && !ev.key.repeat) kdown = ev.key.keysym.scancode;
            if (ev.type == SDL_WINDOWEVENT) redraw = 1;
        }
        uint32_t cur = lk_map_pad(), ed = cur & ~prev; prev = cur;
#define LKMB(b) (ed & (1u << SDL_CONTROLLER_BUTTON_##b))
        const uint32_t dirs = (1u << SDL_CONTROLLER_BUTTON_DPAD_UP) | (1u << SDL_CONTROLLER_BUTTON_DPAD_DOWN) | (1u << SDL_CONTROLLER_BUTTON_DPAD_LEFT) | (1u << SDL_CONTROLLER_BUTTON_DPAD_RIGHT);
        if (!closing) {
            if (LKMB(RIGHTSHOULDER) || kdown == SDL_SCANCODE_PAGEUP || kdown == SDL_SCANCODE_KP_PLUS || kdown == SDL_SCANCODE_EQUALS) zoom = -1;   /* closer (bigger tiles) */
            else if (LKMB(LEFTSHOULDER) || kdown == SDL_SCANCODE_PAGEDOWN || kdown == SDL_SCANCODE_KP_MINUS || kdown == SDL_SCANCODE_MINUS) zoom = 1;
            else if (ed & dirs) { }   /* scrolling, below */
            else if (ed || kdown == SDL_SCANCODE_ESCAPE || kdown == SDL_SCANCODE_M || kdown == SDL_SCANCODE_X || (kdown >= 0 && kdown != SDL_SCANCODE_UP && kdown != SDL_SCANCODE_DOWN && kdown != SDL_SCANCODE_LEFT && kdown != SDL_SCANCODE_RIGHT)) { closing = 1; tclose = SDL_GetTicks(); }
        }
#undef LKMB
        if (zoom) {   /* zoom about the window's middle: keep the point there */
            int ns = lk_wmx_size + zoom; if (ns < 1) ns = 1; if (ns > 6) ns = 6;
            if (ns != lk_wmx_size) { double mx = lk_wmx_fx + lk_wmx_px, my = lk_wmx_fy + lk_wmx_py; int w0, h0, w1, h1; lk_wmp_extent(&w0, &h0);
                lk_wmx_size = ns; lk_wmx_layout(); lk_wmp_extent(&w1, &h1);
                if (w0 > 0 && h0 > 0) { lk_wmx_px = mx * w1 / w0 - lk_wmx_fx; lk_wmx_py = my * h1 / h0 - lk_wmx_fy; }
                redraw = 1; lk_wmx_vdirty = 1; }
        }
        if (!closing) {   /* held direction: scroll (stick / D-pad / arrows), speed in window px per ms */
            const Uint8 *ks = SDL_GetKeyboardState(NULL); extern int lk_kbdir_down(int dir);
            int L = (cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1) || ks[SDL_SCANCODE_LEFT] || lk_kbdir_down(2), R = (cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1) || ks[SDL_SCANCODE_RIGHT] || lk_kbdir_down(3);
            int U = (cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP] || lk_kbdir_down(0), D = (cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN] || lk_kbdir_down(1);
            Uint32 now = SDL_GetTicks(); double dt = (double)(now - tl); tl = now; if (dt > 50) dt = 50;
            double v = (lk_rm_bh > 0 ? lk_rm_bh : 800) / 900.0 * dt;   /* ~a window height per second */
            if (L || R || U || D) { lk_wmx_px += (R - L) * v; lk_wmx_py += (D - U) * v; redraw = 1; lk_wmx_bok = 0; tidle = now; }   /* v6: scrolling keeps the chunks */
        }
        if (closing) { const Uint8 *ks = SDL_GetKeyboardState(NULL); int anyk = 0; for (int i = 4; i < SDL_NUM_SCANCODES && !anyk; i++) anyk = ks[i]; if ((!cur && !anyk) || SDL_GetTicks() - tclose > 1500) break; }   /* the game must not see the closing press */
        if (!redraw && !closing) { int still = SDL_GetTicks() - tidle > 150; if (still != lk_wmx_bok) { lk_wmx_bok = still; redraw = 1; }
            if (!redraw && lk_wmx_prefetch()) { }   /* v6: chunks drawn ahead in the pauses */
            else if (lk_wmx_bok && SDL_GetTicks() - tbr >= 33) { tbr = SDL_GetTicks(); redraw = 1; } }   /* v3: breathing ~30 fps while still */
        if (redraw) { lk_rm_dirty = 1; lk_disp_present(lk_rm_lastfb); } else SDL_Delay(10);
    }
    lk_rm_open = 0;
    if (s_audio_dev > 0) SDL_PauseAudioDevice(s_audio_dev, 0);
    s_frame_start = SDL_GetPerformanceCounter();
    printf("worldmap: closed after %.1f s\n", (SDL_GetTicks() - t0) / 1000.0);
    return 1;
}
static int lk_wmx_shot(long frame, int ow, int oh) {   /* test aid LANDSTALKER_MAPSHOT with the world map -> 1 done */
    if (!lk_wmx_ready()) return 0;
    if (!lk_wmx_state()) { printf("mapshot: frame %ld: Nigel's room is not on the world map\n", frame); return 1; }
    { const char *e = getenv("LANDSTALKER_WMAP_SIZE"); if (e && *e) lk_wmx_size = atoi(e); }
    lk_wmx_px = lk_wmx_py = 0; { const char *pn = getenv("LANDSTALKER_MAPSHOT_PAN"); if (pn) sscanf(pn, "%lf,%lf", &lk_wmx_px, &lk_wmx_py); }
    Uint32 t0 = SDL_GetTicks(); lk_wmx_layout(); lk_wmx_vdirty = 1; lk_wmx_bok = 0; Uint32 t1 = SDL_GetTicks(); lk_wmx_render(ow, oh); Uint32 t2 = SDL_GetTicks(); lk_wmx_px += 200; lk_wmx_render(ow, oh); Uint32 t3 = SDL_GetTicks(); lk_wmx_px -= 200; lk_wmx_render(ow, oh);   /* (v6 timing: scrolled 200 px = mostly cached chunks) */
    if (!lk_rm_buf) return 1;
    const char *dir = getenv("LANDSTALKER_SHOT_DIR"); char path[700]; snprintf(path, sizeof path, "%s/mapshot_%06ld.png", dir && *dir ? dir : "shots", frame);
    printf("mapshot: %s %s (world map, room %d, size %d, layout %u ms, first draw %u ms, scrolled draw %u ms)\n", lk_shot_png(path, lk_rm_buf, ow, oh, 1) ? "wrote" : "FAILED", path, lk_wmx_cur, lk_wmx_size, (unsigned)(t1 - t0), (unsigned)(t2 - t1), (unsigned)(t3 - t2));
    return 1;
}
'''
    s = rep(s, "static int lk_map_modal(void) {", module + "static int lk_map_modal(void) {", "lk_map_modal")
    s = rep(s, "    extern uint32_t lk_map_pad(void); SDL_Event ev; int closing = 0; Uint32 t0 = SDL_GetTicks(), tb = t0, tclose = 0; uint32_t prev;\n    if (!lk_rm_state() || !lk_rm_lastfb) {",
            "    extern uint32_t lk_map_pad(void); SDL_Event ev; int closing = 0; Uint32 t0 = SDL_GetTicks(), tb = t0, tclose = 0; uint32_t prev;\n    if (lk_wmx_ready()) return lk_wmx_modal();   /* " + VER + " */\n    if (!lk_rm_state() || !lk_rm_lastfb) {", "modal dispatch")
    s = rep(s, "static void lk_map_draw(int ow, int oh) {", "static void lk_wmx_render(int W, int H);   /* " + VER + " (below) */\nstatic void lk_map_draw(int ow, int oh) {", "draw proto")
    s = rep(s, "    if (lk_rm_dirty || lk_rm_bw != ow || lk_rm_bh != oh) { lk_rm_render(ow, oh, lk_rm_cur, lk_rm_floor, lk_rm_blink); lk_rm_dirty = 0;",
            "    if (lk_rm_dirty || lk_rm_bw != ow || lk_rm_bh != oh) { if (lk_rm_open == 2) lk_wmx_render(ow, oh); else lk_rm_render(ow, oh, lk_rm_cur, lk_rm_floor, lk_rm_blink); lk_rm_dirty = 0;   /* " + VER + ": 2 = the world map */", "draw dispatch")
    a = "    if (!lk_rm_state()) { { const uint8_t *m = bus_get_ram(); extern long lk_ss_gen;"
    s = rep(s, a, "    if (lk_wmx_shot(frame, ow, oh)) return;   /* " + VER + " */\n" + a, "mapshot dispatch")
    open(p, "w").write(s)
    print("platform_sdl.c patched: " + VER)

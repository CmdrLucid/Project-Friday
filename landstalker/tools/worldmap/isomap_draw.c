/* isomap_draw.c: the isometric map's drawing (the "Isometric Minimap Renderer Spec", 2026-11-05), shared by the PNG tool
   isomap_render.c and the game's map (src/map/patch_map.py: the pregenerated map is the data the game's map is drawn
   from). Included as source by both (#include "isomap_draw.c"); all state is static.

   The map comes from the layout's scene (imap_read_scene: layout.scene.txt + the export's tiles.bin / sides.bin / fg.bin, every size)
   or from the packed game map (imap_load: map.bin, written by imap_pack: the rooms' tiles and pictures, then imap_load_layout: a
   layout file, layout.map / a save's Seeds/<seed>.map; the tile pictures reduced to 8 x 4, drawn scaled up at the
   larger sizes). imap_prepare(size, current room) lays it out on screen; imap_render(w, h, ox, oy) draws a w x h window whose top
   left is (ox, oy) of the whole picture (IMAP_W x IMAP_H) into IMG. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef unsigned char u8;
typedef unsigned int u32;

/* ---- constants (spec: Constants) ---- */
#define RGB(r, g, b) ((u32)(r) << 16 | (u32)(g) << 8 | (u32)(b))
static const u32 C_BG = RGB(0, 0, 0), C_GRAY = RGB(80, 80, 90), C_OPEN = RGB(120, 120, 130), C_GREEN = RGB(70, 220, 90),
    C_YELLOW = RGB(245, 215, 50), C_RED = RGB(235, 60, 60), C_BLUE = RGB(80, 150, 255) /* (an Archipelago event) */, C_BLOCKED = RGB(230, 50, 50), C_LONG = RGB(178, 130, 80),
    C_STAIR = RGB(245, 215, 50);
#define AWAY_DIM 0.35
#define SIDE_LEFT 0.55
#define SIDE_RIGHT 0.4
#define RING 2
static const int MSTEP[9] = { 5, 5, 4, 4, 3, 3, 2, 2, 1 };   /* (the spec's Mode B px steps per size) */
#define TB (MODE_A ? CH : M)   /* (a border step, px down the screen: one tile in Mode A at every size (was M px: 1 tile at 8 x 4, half at
    16 x 8); borders around tiles always 1 tile) */
#define GAP 1
#define FLOOR_SHARE 0.4
#define ARC_BOW 0.3
static const double WAVE[12] = { 2.4, 2.4, 2.4, 2.4, 2.4, 2.4, 2.4, 2.4, 1.7, 1.0, 1.0, 1.7 };

/* ---- scene ---- */
typedef struct { int id, floor, px, py, gx, gy, x0, y0, x1, y1, nt, t0, cl, ramp; } room_t;   /* cl: unused since 2026-11-24 (was the floor group of the automatic layout; kept in the layout file);
    ramp: a ramp room (generate_floor_value.py's rule) */
typedef struct { int x, y, z; u32 rgb; int dl, dr, sl, sr; size_t so; } tile_t;   /* dl, dr: side steps shown (left / right half), sl, sr: their average colours (-1 none), so: offset in sides.bin */
typedef struct { int kind, mode, axis, ra, ax, ay, rb, bx, by, oneway, status, mid, jog2, mid2, row, er; } conn_t;   /* er: an entrance
    randomizer portal's seed connection + 1 (pair p: p + 1, "falls" entry f: 1025 + f), 0 none */   /* jog2: two jogs,
    across at mid to row, along it, across at mid2 */   /* mid: a bent line's crossing place (world tiles along its axis) */
enum { K_DOOR, K_STAIRS, K_DROP, K_LADDER, K_WARP };
enum { M_LINE, M_BENT, M_STAIR, M_LONG, M_PORTAL };   /* (M_PORTAL: an entrance randomizer seed's connection on the game's own layout,
    src/map/isomap_seed.py: no line, at each doorway a ring and the id of the room it leads to) */
enum { S_OPEN, S_IMPORTANT, S_MAYBE, S_BLOCKED };
typedef struct { int room, x, y; u32 col; int num, hi, zg, sx, sy, any; } mark_t;   /* any: drawn in a dimmed room too (the game: a check
    the logic reaches once the events that can be done now are done, the tracker's "after events"; dimmed as its room) */
   /* num: a number drawn next to the box, + 1 (0: none; the game's map:
    the checks a blue event opens, src/map/patch_map.py); hi: its height in tiles (0 / 1: one; Nigel on the minimap: 2,
    a box like the others, yellow, 2 tiles high); zg: its height in the game's units + 1 (16 a
    height step; 0: its tile's; Nigel's Player_Z: the minimap's Nigel jumps); sx, sy: where in its cell + 1 (1 .. 16, 9
    the middle, the game's sub-cell $FF5402 / 03; 0: the middle; moves in steps smaller than 1 tile) */

static room_t *R; static int NR;
static tile_t *T; static int NT;
static conn_t *C; static int NC;
static mark_t MK[1024]; static int NMK;
static int imap_no_portal_ids;   /* (the game's full map at 8 x 4, 4 x 2 and 2 x 1: the portals' rings without the other room's id (the 3 most
    zoomed out zooms of the world map)) */
static int imap_no_checks;   /* (the game: 1 = the checks' / events' marks not drawn, Nigel's still (4 x 2 and 2 x 1: the chests hidden at the two most zoomed out zooms); they still colour the outlines) */
static u8 *PIX;   /* tiles.bin: 32 x 16 x 3 per tile */
static u8 *FGM;   /* fg.bin: per tile, 64 bytes, a bit per top pixel (py * 32 + qx): from a high priority tile; NULL: no file */
static short *ZT;   /* per picture pixel: the height (tile z) of the tile drawn there */
static short *RID;  /* per picture pixel: the room (index) whose tile is drawn there, -1 none (a line crossing over another room is see-through over all tiles of that room) */
static int stroke_ra = -1, stroke_rb = -1;   /* (the line being painted: its own two rooms, over which it stays as it is) */
static int stroke_ends; static double stroke_xya, stroke_xyb;   /* (a line between two floors: over a tile of room a / b, the depth of
    its end in that room; in the floor they drop into, lines were drawn behind that floor (174, the
    line coming from 179): the two ends lie at other map cells (each floor offset), the depth slid from one to the other along the line,
    so over the room below it stood far back and its own room's tiles behind the landing hid it; "almost every single drop") */
static u8 *FG;    /* per picture pixel: a tile top's high priority scenery is there (lines under it see-through) */
static u8 *P8;    /* packed map: per tile its 8 x 4 top picture (3 bytes a pixel, row by row) */
static u8 *S8;    /* packed map: per tile its sides at 8 x 4: 4 columns x 4 dl rows, then 4 x 4 dr, 4 bytes each (r g b known) */
static size_t *S8O;   /* packed map: each tile's first byte in S8 */
static u32 *FG8;  /* packed map: per tile a bit per 8 x 4 top pixel (qy * 8 + qx): high priority scenery */
static u8 *BLK;   /* packed map: per tile 1 = blocked (fg.bin all set) */
static u8 *SIDE;  /* sides.bin: per tile, 16 columns x 16 dl rows, then 16 x 16 dr, 3 bytes each; (1, 0, 1): not known */
#define UNKNOWN(q) ((q)[0] == 1 && (q)[1] == 0 && (q)[2] == 1)
static int room_ix[4096];

/* ---- size ---- */
#define GENV(n) ({ static int f_; static const char *v_; if (!f_) { v_ = getenv(n); f_ = 1; } v_; })   /* (a debug switch, read once:
    getenv for every line every draw cost ms) */
static const unsigned char *imap_lit;   /* (the game, with a seed: per room (index) 1 = reachable by the seed's logic now (src/map/
    patch_map.py logic_tables); every other room and every line with an end there drawn at OTHER_DIM, without its border and marks (reachable
    rooms 100 %, unreachable ones 35 %); NULL: every room at 100 %) */
static int pf_silhouette;   /* (Project-Friday LK_WMAP v5: a dimmed (unvisited) room drawn as a flat silhouette: one dark grey top, darker sides, no picture) */
#define PF_SIL RGB(46, 46, 54)
static double pf_other_dim = 0.35;   /* (Project-Friday LK_WMAP v4: the dim factor as a variable: the world map draws unvisited rooms darker) */
#define OTHER_DIM pf_other_dim
static int imap_cur_box = 1;   /* (0: the current room's border not highlighted, a room like the others; the minimap: no white box around the
    current room) */
static int imap_hide_gray;   /* (1, the game: gray borders left out) */
static int imap_still;   /* (1, the game: nothing animated, so the map can be drawn once and kept: the current room's border bright
    instead of blinking, the one-way lines' stripes standing; no animations, so the map can be prerendered) */
static int SZ, MODE_A, TW, TH, K, M;
static int imap_prop;   /* (1, the game's map: every size below 8 x 4 is 8 x 4 in proportion (imap_prepare); 0: the spec's Mode B, the
    test pictures) */   /* Mode A: tile w x h px; Mode B: merge k, bricks on a 4 x 2 lattice */
static double LSC = 1;   /* (the line pass of the smallest sizes: px of the drawn picture -> px of the shrunk one) */
static double CW, CH;                 /* px per cell-space unit: (X - Y) * CW / 2, (X + Y) * CH / 2 */

/* ---- canvas ---- */
static int W, H;
static u32 *IMG;
static int *DEP;        /* depth: floor << 20 | (x + y + 2^19); -1 none */
static double OX, OY;   /* screen of cell space (0, 0) of floor 0 before its shift */

static void put(int x, int y, u32 c) { if (x >= 0 && y >= 0 && x < W && y < H) IMG[y * W + x] = c; }
static u32 scale(u32 c, double f) {
    int r = (int)((c >> 16 & 255) * f + 0.5), g = (int)((c >> 8 & 255) * f + 0.5), b = (int)((c & 255) * f + 0.5);
    return RGB(r > 255 ? 255 : r, g > 255 ? 255 : g, b > 255 ? 255 : b);
}
static int cur_room;
static double room_dim(int ri);
static u32 toward_white(u32 c, double f) {
    int r = c >> 16 & 255, g = c >> 8 & 255, b = c & 255;
    return RGB(r + (int)((255 - r) * f + 0.5), g + (int)((255 - g) * f + 0.5), b + (int)((255 - b) * f + 0.5));
}

/* ---- per-room cell geometry at this size ---- */
typedef struct { double X0, Y0, X1, Y1; int sx, sy; } rgeo_t;   /* tight rectangle in cell space (shift included), Mode B shift */
static rgeo_t *G;
static int floor_min, floor_max;
static int *reach;      /* per room: reachable from the current room */
static double room_dim(int ri) { return imap_lit && imap_lit[ri] != 1 && R[ri].id != cur_room ? OTHER_DIM : 1; }   /* (imap_lit 2: reached but
    not seen yet (entrance randomizer): dimmed, yet reached for the lines' red) */
static int room_out(int ri) { return imap_lit && !imap_lit[ri] && R[ri].id != cur_room; }   /* (the logic does not reach it) */
static int (*imap_portal_known)(int id);   /* (the game: an entrance randomizer connection Nigel went through (id: pair p, 1024 + falls
    entry f); NULL: all known) */
static int line_unknown(int c) { return imap_portal_known && C[c].er && !imap_portal_known(C[c].er - 1); }   /* (a portal not gone
    through yet: the map's logic does not go through it, so its far room is not reached; red only where the seed's way can't be taken) */
static int line_shut(int c) {   /* (a line from a reachable room to one the logic does not reach: not crossable now; drawn red at full
    brightness) */
    return imap_lit && !line_unknown(c) && room_out(room_ix[C[c].ra]) != room_out(room_ix[C[c].rb]);
}
/* (the ways a line can be taken now (31 -> 630 without Arthur's letter is one-way): bit 0 from its room a to b, bit 1 back; the ROM's one way (a drop: a its top) and, in the game
   with a seed, the logic's ways through it now, both rooms lit: imap_way_fn, 1 open, 0 shut, -1 not known) */
static int (*imap_way_fn)(int ra, int ax, int ay, int rb, int bx, int by);
static int imap_way_gen;   /* (the game: + 1 at every logic run, the ways cached until then) */
static int line_ways(int c) {
    static signed char *wc; static int wc_n, wc_gen = -1; static const unsigned char *wc_lit; static const conn_t *wc_c;
    int w = C[c].oneway ? 1 : 3;
    if (!imap_way_fn || !imap_lit || (!line_unknown(c) && (room_out(room_ix[C[c].ra]) || room_out(room_ix[C[c].rb])))) return w;
    if (wc_n != NC || wc_gen != imap_way_gen || wc_lit != imap_lit || wc_c != C) {
        free(wc); wc = malloc(NC ? NC : 1); wc_n = NC; wc_gen = imap_way_gen; wc_lit = imap_lit; wc_c = C;
        if (wc) memset(wc, -1, NC ? NC : 1);
    }
    if (wc && wc[c] >= 0) return w & wc[c];
    int ab = imap_way_fn(C[c].ra, C[c].ax, C[c].ay, C[c].rb, C[c].bx, C[c].by), ba = imap_way_fn(C[c].rb, C[c].bx, C[c].by, C[c].ra, C[c].ax, C[c].ay);
    int m = (ab == 0 ? 0 : 1) | (ba == 0 ? 0 : 2);
    if (wc) wc[c] = (signed char)m;
    return w & m;
}
static int ways_red(int w) { return w == 3 ? 0 : w == 1 ? 1 : w == 2 ? 2 : 3; }
static double line_dim(int c) { return room_dim(room_ix[C[c].ra]) < 1 || room_dim(room_ix[C[c].rb]) < 1 ? OTHER_DIM : 1; }

static int fdiv(int a, int b) { return a >= 0 ? a / b : -((-a + b - 1) / b); }
static int world_x(const room_t *r, int tx) { return r->px + tx; }
static int world_y(const room_t *r, int ty) { return r->py + ty; }
/* a tile's cell (Mode A: the tile itself) */
static int cell_x(int ri, int tx) { const room_t *r = &R[ri]; return MODE_A ? world_x(r, tx) : fdiv(world_x(r, tx), K) + G[ri].sx; }
static int cell_y(int ri, int ty) { const room_t *r = &R[ri]; return MODE_A ? world_y(r, ty) : fdiv(world_y(r, ty), K) + G[ri].sy; }
/* screen of a cell-space point on room ri's floor, height z (spec units) */
static double scr_x(int ri, double X, double Y) { (void)ri; return OX + (X - Y) * CW / 2; }
static double scr_y(int ri, double X, double Y, double lift_px) {
    (void)ri;
    return OY + (X + Y) * CH / 2 - lift_px;
}

static void geometry(void) {
    int i;
    for (i = 0; i < NR; i++) {
        room_t *r = &R[i];
        if (MODE_A) {
            G[i].X0 = world_x(r, r->x0); G[i].Y0 = world_y(r, r->y0); G[i].X1 = world_x(r, r->x1); G[i].Y1 = world_y(r, r->y1);
        } else {   /* spec: cell extent = floor(min tile / k) .. floor(max tile / k) + 1 */
            G[i].X0 = fdiv(world_x(r, r->x0), K) + G[i].sx; G[i].Y0 = fdiv(world_y(r, r->y0), K) + G[i].sy;
            G[i].X1 = fdiv(world_x(r, r->x1 - 1), K) + 1 + G[i].sx; G[i].Y1 = fdiv(world_y(r, r->y1 - 1), K) + 1 + G[i].sy;
        }
    }
}

/* ---- Mode B: spread (spec: Layout in Mode B) ---- */
static int spread_overlaps(double D) {
    int i, j, n = 0;
    double pad = ceil((RING + 1) * M / 2.0), gap = GAP;
    /* group shifts: the x shift per x-group (rooms joined along y, stairs), the y shift per y-group */
    static double *sxs, *sys; static int *nx, *ny; int maxg = 0;
    for (i = 0; i < NR; i++) { if (R[i].gx > maxg) maxg = R[i].gx; if (R[i].gy > maxg) maxg = R[i].gy; }
    sxs = realloc(sxs, (maxg + 1) * sizeof *sxs); sys = realloc(sys, (maxg + 1) * sizeof *sys);
    nx = realloc(nx, (maxg + 1) * sizeof *nx); ny = realloc(ny, (maxg + 1) * sizeof *ny);
    memset(sxs, 0, (maxg + 1) * sizeof *sxs); memset(sys, 0, (maxg + 1) * sizeof *sys);
    memset(nx, 0, (maxg + 1) * sizeof *nx); memset(ny, 0, (maxg + 1) * sizeof *ny);
    for (i = 0; i < NR; i++) {
        double ox = world_x(&R[i], R[i].x0), oy = world_y(&R[i], R[i].y0);   /* (world offset: the room's tight rectangle corner) */
        sxs[R[i].gx] += ox / D - ox / K; nx[R[i].gx]++;
        sys[R[i].gy] += oy / D - oy / K; ny[R[i].gy]++;
    }
    for (i = 0; i < NR; i++) {
        G[i].sx = (int)floor(sxs[R[i].gx] / nx[R[i].gx] + 0.5);
        G[i].sy = (int)floor(sys[R[i].gy] / ny[R[i].gy] + 0.5);
    }
    geometry();
    for (i = 0; i < NR; i++) for (j = i + 1; j < NR; j++) {
        if (R[i].cl != R[j].cl) continue;   /* (only within a floor group: the groups are stacked apart) */
        if (R[i].gx == R[j].gx && R[i].gy == R[j].gy) continue;   /* (one group both ways: the spread cannot move them apart) */
        if (G[i].X0 - pad < G[j].X1 + pad + gap && G[j].X0 - pad < G[i].X1 + pad + gap &&
            G[i].Y0 - pad < G[j].Y1 + pad + gap && G[j].Y0 - pad < G[i].Y1 + pad + gap) n++;
    }
    return n;
}
static int spread_overlaps(double D);
static void spread(void) {
    /* spec: D from D(k), x 0.95 while footprints overlap (stop at 0.05); a layout that has overlaps of its
    own never gets to none: the first D with the fewest */
    double D0 = K < sqrt(2.0 * K) ? K : sqrt(2.0 * K), D = D0, best = D0;
    int n, bn = 1 << 30, floor_n = spread_overlaps(1.0);   /* (D 1: the world layout's spacing; what overlaps there is the layout's
        own, so no smaller D is looked for) */
    while (D >= 1.0 - 1e-9) {
        n = spread_overlaps(D);
        if (n < bn) { bn = n; best = D; }
        if (n <= floor_n) break;
        D *= 0.95;
    }
    spread_overlaps(best);
    fprintf(stderr, "Mode B k %d: spread D %.3f (D(k) %.3f), %d footprint overlaps\n", K, best, D0, bn);
}

/* ---- reachability (spec: breadth-first search over open connections, through stairs; one-way only from its source) ---- */
static int (*imap_seen)(int id);   /* (the game: the rooms Nigel has seen, by id; set: only those and the current room are drawn) */
static unsigned char *imap_on;   /* (per room: on this map; NULL: every room. A layout of one map of src/map/map_parts.py (the overworld,
    a dungeon, a town) holds every room of map.bin, only its own on) */
static void reachability(void) {
    int *q, h = 0, t = 0, i, c;
    if (imap_seen) { for (i = 0; i < NR; i++) reach[i] = R[i].id == cur_room || imap_seen(R[i].id); return; }
    q = malloc(NR * sizeof *q);
    for (i = 0; i < NR; i++) reach[i] = 0;
    if (cur_room >= 0 && cur_room < 4096 && R[room_ix[cur_room]].id == cur_room) { reach[room_ix[cur_room]] = 1; q[t++] = room_ix[cur_room]; }   /* (-1: Nigel in a room not on the map) */
    while (h < t) {
        int u = q[h++];
        for (c = 0; c < NC; c++) {
            int a = room_ix[C[c].ra], b = room_ix[C[c].rb], v = -1;
            if (C[c].status == S_BLOCKED || C[c].status == S_MAYBE || a == b) continue;
            if (a == u) v = b; else if (b == u && !C[c].oneway) v = a;
            if (v >= 0 && !reach[v]) { reach[v] = 1; q[t++] = v; }
        }
    }
    free(q);
    /* (every room drawn, reached or not; skipping them is for when everything is correct; REACH_ONLY=1: only the rooms reached from the current room, as the game will) */
    if (!getenv("REACH_ONLY") || !atoi(getenv("REACH_ONLY"))) for (i = 0; i < NR; i++) reach[i] = 1;
    if (imap_on) for (i = 0; i < NR; i++) if (!imap_on[i]) reach[i] = 0;
}

/* ---- strokes: one polyline, m px wide (spec: every line in one stroke) ---- */
static u8 *MASK; static float *ALONG, *LXY, *LZ;
static int mk_x0, mk_y0, mk_x1, mk_y1;
static int *RX0, *RX1, RXH = -1;   /* (per row: the first and last pixel with MASK set (or wider); a stroke's box of a diagonal line is
    most of the window, paint_stroke's two passes over it took 12 of a 64 x 32 chunk's 22 ms) */
static void rx_reset(void) { int y; if (RXH != H) { free(RX0); free(RX1); RX0 = malloc((size_t)(H > 0 ? H : 1) * sizeof *RX0); RX1 = malloc((size_t)(H > 0 ? H : 1) * sizeof *RX1); RXH = H; } for (y = 0; y < H; y++) { RX0[y] = W; RX1[y] = -1; } }
/* a line's depth (a line stops drawing where something of the room is above it): its
   points' x + y on the ground (the door tile's height added back: drawn h tiles toward -x, -y, so 2h more), per stroke pixel;
   NULL: no depth test. A pixel of a tile of the line's floor that stands in front of it (x + y larger by more than OCC_TOL) hides it */
static const double *stroke_xy, *stroke_z; static int stroke_f0, stroke_f1;   /* (stroke_z: its points' height, tile z) */
static int stroke_under;   /* (a way down, a drop or a ladder down a hole: under every tile of its floors it crosses (tiles
    always count as above a way down, as in 179); pieces with nothing drawn stay solid) */   /* (the floors it passes: a floor line one, a stair line two) */
#define OCC_TOL 1.5
#define OUTLINE_SEE 0.6   /* (a see-through line's black ring: this much black over the tile) */
#define LINE_SEE 0.4   /* (a line behind a tile: this much of its colour over the tile's) */
/* (a one-way line: its first half, from the room one leaves by it, in its colour, the second half, into the room one cannot leave by
   it, red (the locked side red; was white streaks); stroke_split 0: a minimap stub, all of it from the room it is drawn from) */
static double stroke_len; static int stroke_red;   /* (1: the second half red, 2: the first half, 3: all of it) */
static void stroke(const double *px, const double *py, int n, double width) {
    int i, x, y; double cum = 0, r = width / 2;
    mk_x0 = W; mk_y0 = H; mk_x1 = -1; mk_y1 = -1;
    if (RXH != H) rx_reset();
    for (i = 0; i + 1 < n; i++) {
        double ax = px[i], ay = py[i], bx = px[i + 1], by = py[i + 1], dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy, L = sqrt(L2);
        int x0 = (int)floor((ax < bx ? ax : bx) - r - 1), x1 = (int)ceil((ax > bx ? ax : bx) + r + 1);
        int y0 = (int)floor((ay < by ? ay : by) - r - 1), y1 = (int)ceil((ay > by ? ay : by) + r + 1);
        if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 >= W) x1 = W - 1; if (y1 >= H) y1 = H - 1;
        for (y = y0; y <= y1; y++) {
          int rx0 = x0, rx1 = x1;
          if (dy != 0) {   /* (only the row's part the segment can reach: its points within r of this row, r wider; the box of a
              long diagonal line (every isometric line) is most of the window, each pixel tested took 30 of a 64 x 32 chunk's 70 ms) */
            double yc = y + 0.5, s0 = (yc - r - ay) / dy, s1 = (yc + r - ay) / dy, t_;
            if (s0 > s1) { t_ = s0; s0 = s1; s1 = t_; }
            if (s1 < 0 || s0 > 1) continue;   /* (no point of the segment within r of the row) */
            if (s0 < 0) s0 = 0; if (s1 > 1) s1 = 1;
            double xa = ax + s0 * dx, xb = ax + s1 * dx;
            if (xa > xb) { t_ = xa; xa = xb; xb = t_; }
            if ((int)floor(xa - r - 1) > rx0) rx0 = (int)floor(xa - r - 1);
            if ((int)ceil(xb + r + 1) < rx1) rx1 = (int)ceil(xb + r + 1);
          }
          for (x = rx0; x <= rx1; x++) {
            double cx = x + 0.5 - ax, cy = y + 0.5 - ay, s = L2 > 0 ? (cx * dx + cy * dy) / L2 : 0, ex, ey;
            if (s < 0) s = 0; if (s > 1) s = 1;
            ex = cx - s * dx; ey = cy - s * dy;
            if (ex * ex + ey * ey <= r * r) {
                if (!MASK[y * W + x]) { MASK[y * W + x] = 1; ALONG[y * W + x] = (float)(cum + s * L);
                    if (stroke_xy) LXY[y * W + x] = (float)(stroke_xy[i] + s * (stroke_xy[i + 1] - stroke_xy[i]));
                    if (stroke_z) LZ[y * W + x] = (float)(stroke_z[i] + s * (stroke_z[i + 1] - stroke_z[i])); }
                if (x < mk_x0) mk_x0 = x; if (y < mk_y0) mk_y0 = y; if (x > mk_x1) mk_x1 = x; if (y > mk_y1) mk_y1 = y;
                if (x < RX0[y]) RX0[y] = x; if (x > RX1[y]) RX1[y] = x;
            }
          }
        }
        cum += L;
    }
    stroke_len = cum;
}
static int floor_dep(int f, int xy);
/* colour the stroke's pixels: plain, or the one-way pulse (spec: 6 px bright every 24 px, 0.5 px / frame) */
static int FRAME;
static int px_state(int i) {   /* (a stroke pixel: 1 over nothing of its floors, 2 over a tile of them, 3 behind / under one) */
    if (RID && RID[i] >= 0 && RID[i] != stroke_ra && RID[i] != stroke_rb && (stroke_ra >= 0 || stroke_rb >= 0)) return 3;   /* (over any tile of a room not its own: see-through) */
    if (!stroke_xy || DEP[i] < 0 || (DEP[i] >> 20) < (floor_dep(stroke_f0, 0) >> 20) || (DEP[i] >> 20) > (floor_dep(stroke_f1, 0) >> 20)) return 1;
    /* (behind a tile of its floors: the tile's x + y is its corner's, + 1 its centre's; under scenery the game draws in front, a high
       priority tile's pixel or a blocked cell (426 - 177 goes under the ground of 426); a way down under
       every tile) */
    double lxy = LXY[i];
    if (stroke_ends && RID) lxy = RID[i] == stroke_ra ? stroke_xya : RID[i] == stroke_rb ? stroke_xyb : lxy;
    if ((stroke_under && (DEP[i] >> 20) == (floor_dep(stroke_f1, 0) >> 20)) || (DEP[i] & ((1 << 20) - 1)) - (1 << 19) + 1 - lxy > OCC_TOL || (FG[i] && stroke_f0 == stroke_f1)) return 3;
    return 2;
}
#define FILL_TILES 8   /* (a floor line's solid stretch over its room's tiles shorter than this, next to stretches under them: under too) */
static u8 *CORE;   /* (the pixels the line itself just painted: its outline goes round them, not under them) */
static int cur_conn = -1;   /* (debug FILL_DBG: the connection being painted) */
static int stroke_outline;   /* (painting a line's outline: solid black, only where the line is see-through: a solid 1 px
    black line around see-through lines) */
static void paint_stroke(u32 col, int pulse, double dim) {
    enum { NB = 1 << 16 };
    static u8 bin[NB], fill[NB], seeb[NB]; static float dzlo[NB], dzhi[NB];   /* (seeb: the line's step see-through somewhere, kept for
        its outline pass) */
    static int nseeb, dbg_paint;
    int x, y, nb = 0;
    double phase = imap_still ? 0 : 0.5 * FRAME;   /* (still: the one-way stripes stand) */
    /* Pass 1, along the line: each 1 px step's state, the most of its pixels across (426 - 177 had solid
       parts on its line: the floor cells of 426 it crosses, at the door's height, between bushes and cliff) */
    if (!stroke_outline) for (y = mk_y0; y <= mk_y1; y++) for (x = RX0[y] > mk_x0 ? RX0[y] : mk_x0; x <= mk_x1 && x <= RX1[y]; x++) {   /* (the ring
        (stroke_outline) uses only CORE and the line's seeb: no pass 1) */
        int i = y * W + x, k;
        if (!MASK[i]) continue;
        k = (int)ALONG[i]; if (k >= NB) k = NB - 1;
        if (k >= nb) { memset(bin + nb, 0, k + 1 - nb); for (int q = nb; q <= k; q++) { dzlo[q] = 1e9; dzhi[q] = -1e9; } nb = k + 1; }
        int st = px_state(i);
        if (st == 2 && stroke_z) { float d = ZT[i] - LZ[i]; if (d < dzlo[k]) dzlo[k] = d; if (d > dzhi[k]) dzhi[k] = d; }
        if (st > bin[k]) bin[k] = (u8)st;
    }
    if (!stroke_outline) { memset(fill, 0, nb); memset(seeb, 0, nb); nseeb = nb; }
    if (GENV("LINE_DBG") && cur_conn >= 0 && !stroke_outline) {   /* (debug: LINE_DBG=a-b, each 1 px step's state and tile z - line z) */
        int qa = -1, qb = -1;
        sscanf(GENV("LINE_DBG"), "%d-%d", &qa, &qb);
        if (C[cur_conn].ra == qa && C[cur_conn].rb == qb) for (int q = (dbg_paint = 1) - 1; q < nb; q++) fprintf(stderr, "step %d: %d dz %.1f..%.1f\n", q, bin[q], dzlo[q], dzhi[q]);
    }
    if (stroke_xy && stroke_f0 == stroke_f1 && !stroke_outline) {
        int gap = (int)(FILL_TILES * sqrt(CW * CW + CH * CH) / 2);
        for (int k = 0; k < nb;) {
            if (bin[k] != 2) { k++; continue; }
            int e = k, l = -1, r = -1, j;
            while (e < nb && bin[e] != 1 && bin[e] != 3) e++;   /* (the solid run: over its tiles, gaps of no pixel inside) */
            for (j = k - 1; j >= 0 && !bin[j]; j--) ;
            l = j < 0 ? 0 : bin[j];   /* (0: the line's end, its door) */
            r = e >= nb ? 0 : bin[e];
            if (e - k < gap && (l == 3 || r == 3)) { memset(fill + k, 1, e - k);
                if (GENV("FILL_DBG") && !stroke_outline && cur_conn >= 0) { float lo = 1e9, hi = -1e9; for (j = k; j < e; j++) { if (dzlo[j] < lo) lo = dzlo[j]; if (dzhi[j] > hi) hi = dzhi[j]; }
                    fprintf(stderr, "fill %d-%d: %d px at %d (l %d r %d) tile z - line z %.1f..%.1f\n", C[cur_conn].ra, C[cur_conn].rb, e - k, k, l, r, lo, hi); } }
            k = e;
        }
    }
    for (y = mk_y0; y <= mk_y1; y++) for (x = RX0[y] > mk_x0 ? RX0[y] : mk_x0; x <= mk_x1 && x <= RX1[y]; x++) {
        int i = y * W + x, k;
        if (!MASK[i]) continue;
        MASK[i] = 0;
        k = (int)ALONG[i]; if (k >= NB) k = NB - 1;
        if (stroke_outline) {   /* (the ring see-through where the line next to it is: OUTLINE_SEE of black over the tile; before
            the line's state, which it does not use) */
            if (CORE[i]) CORE[i] = 0;
            else if (k < nseeb && seeb[k]) { u32 b = IMG[i]; IMG[i] = scale(b, 1 - OUTLINE_SEE); }
            continue;
        }
        /* (one choice per 1 px step along the line, across its whole width: per pixel, a step half over a tile's edge came out
           half solid (180 - 181 under 180)) */
        int st = px_state(i), behind = st >= 2 && (bin[k] == 3 || (fill[k] && !(stroke_z && fabs(ZT[i] - LZ[i]) < 0.5)));   /* (a filled
            stretch's pixel over ground of the line's own height: on it, visible; 424 - 512 was see-through for a short
            while behind the tree, then solid, then see-through under the bushes) */
        u32 c;
        if (stroke_outline) {   /* (the ring see-through too: the black outline around see-through lines also see-through: OUTLINE_SEE of black over the tile) */
            /* (the ring see-through where the line next to it is: its own pixel's state drew black beside solid lines and left
               out a side of see-through ones: black
               artifacts on one side of 512 - 424, 564 - 511 missing its black line on one side) */
            if (CORE[i]) CORE[i] = 0;
            else if (k < nseeb && seeb[k]) { u32 b = IMG[i]; IMG[i] = scale(b, 1 - OUTLINE_SEE); }
            continue;
        }
        CORE[i] = 1;
        if (behind) seeb[k] = 1;
        if (stroke_red == 3 || (stroke_red == 1 && ALONG[i] > stroke_len / 2) || (stroke_red == 2 && ALONG[i] < stroke_len / 2))
            c = scale(C_RED, dim);   /* (one way: the half into the room one cannot leave by it red; was the pulse, 6 px bright every 24 px) */
        else c = scale(col, dim);
        (void)phase; (void)pulse;
        if (behind) {   /* (see-through over the tile, instead of dashed lines) */
            u32 b = IMG[i];
            int r = (int)(((b >> 16) & 255) * (1 - LINE_SEE) + ((c >> 16) & 255) * LINE_SEE);
            int g = (int)(((b >> 8) & 255) * (1 - LINE_SEE) + ((c >> 8) & 255) * LINE_SEE);
            int bl = (int)((b & 255) * (1 - LINE_SEE) + (c & 255) * LINE_SEE);
            c = RGB(r, g, bl);
        }
        if (dbg_paint) c = behind ? RGB(255, 0, 0) : RGB(0, 255, 0);   /* (debug LINE_DBG: the line red where see-through, green solid) */
        IMG[i] = c;
    }
    for (y = mk_y0; y <= mk_y1; y++) if (RX0[y] >= mk_x0 && RX1[y] <= mk_x1) { RX0[y] = W; RX1[y] = -1; }   /* (every MASK of the row cleared) */
    if (!stroke_outline) dbg_paint = 0;
}

/* ---- room borders (spec: 2m px dark band, then m px of colour, outside the tight rectangle, measured vertically) ---- */
static int no_border = 0;
static u32 border_col(int ri) {
    int i, g = 0, y = 0, r = 0;
    int bl = 0;
    for (i = 0; i < NMK; i++) if (MK[i].room == R[ri].id) { g |= MK[i].col == C_GREEN; y |= MK[i].col == C_YELLOW; r |= MK[i].col == C_RED; bl |= MK[i].col == C_BLUE; }
    return g ? C_GREEN : bl ? C_BLUE : y ? C_YELLOW : r ? C_RED : C_GRAY;   /* (a taken check's gray mark: the gray border) */
}
static void border(int ri) {
    rgeo_t *g = &G[ri];
    double e = (RING + 1) * TB / CH + 1, out_max = TB < 2 ? 1 : RING * TB + TB, out_min = TB < 2 ? 0 : RING * TB;   /* (under 2 px a
        tile: 1 px right round the room, so 1 px stays between two boxes: boxes always at least 1 px apart) */   /* (never under 1 px: borders
        keep the 1 px thickness rule) */
    double sx[4], sy[4];
    int k, x, y, x0 = W, y0 = H, x1 = -1, y1 = -1;
    u32 col = border_col(ri);
    if (imap_hide_gray && col == C_GRAY && (R[ri].id != cur_room || !imap_cur_box)) return;   /* (the game: a room with no open check or event has no border
        (gray rooms' borders hidden); the current room's always shows) */
    if (room_dim(ri) < 1) return;   /* (out of reach: no border, a sub-map's room too, as outline_col) */
    if (room_dim(ri) < 1) col = scale(col, AWAY_DIM);   /* (out of reach: dimmed as the room: the normal room
        borders for rooms out of reach, dimmed; was none) */   /* (a sub-map's box out of reach: dimmed as the room) */   /* (a dimmed room: no border, no coloured
        squares or checks; a sub-map's box always: it shows that there is a sub-map) */
    if (R[ri].id == cur_room && imap_cur_box) col = imap_still ? toward_white(col, 0.8) : scale(col, WAVE[FRAME % 12] / 2.4);   /* (still: bright, no blink) */
    double cx[4] = { g->X0 - e, g->X1 + e, g->X1 + e, g->X0 - e }, cy[4] = { g->Y0 - e, g->Y0 - e, g->Y1 + e, g->Y1 + e };
    for (k = 0; k < 4; k++) {
        sx[k] = scr_x(ri, cx[k], cy[k]); sy[k] = scr_y(ri, cx[k], cy[k], 0);
        if (sx[k] < x0) x0 = (int)floor(sx[k]); if (sx[k] > x1) x1 = (int)ceil(sx[k]);
        if (sy[k] < y0) y0 = (int)floor(sy[k]); if (sy[k] > y1) y1 = (int)ceil(sy[k]);
    }
    if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 >= W) x1 = W - 1; if (y1 >= H) y1 = H - 1;
    for (y = y0; y <= y1; y++) for (x = x0; x <= x1; x++) {
        double u = (x + 0.5 - OX) / (CW / 2), v = (y + 0.5 - OY) / (CH / 2), X = (v + u) / 2, Y = (v - u) / 2;
        double out = g->X0 - X;
        if (X - g->X1 > out) out = X - g->X1;
        if (g->Y0 - Y > out) out = g->Y0 - Y;
        if (Y - g->Y1 > out) out = Y - g->Y1;
        out *= CH;
        if (out <= 0 || out > out_max) continue;
        if (out > out_min && !(LSC < 1 && RID[y * W + x] >= 0)) IMG[y * W + x] = col;   /* (the smallest sizes: drawn on the shrunk
            picture after the rooms, only where no room is: as drawn first, under them) */   /* (the band inside it: transparent) */
    }
}

/* ---- room outlines (instead of a green / red border around rooms, that "border" drawn as their outline): the border's colour round the room's own shape, after every floor's tiles (where a room in front covers it,
   the outline follows what is seen); no box around the room any more (env BOX_BORDER=1: the old box, for comparison) ---- */
static int outline_col(int ri, u32 *col) {
    u32 c = border_col(ri);
    if (imap_hide_gray && c == C_GRAY && (R[ri].id != cur_room || !imap_cur_box)) return 0;
    if (room_dim(ri) < 1) return 0;   /* (out of reach: no outline, as no marks and no red lines there; a sub-map's room
        too: no outline of sub-maps not reached yet) */
    if (room_dim(ri) < 1) c = scale(c, AWAY_DIM);   /* (out of reach: dimmed as the room) */
    if (R[ri].id == cur_room && imap_cur_box) c = imap_still ? toward_white(c, 0.8) : scale(c, WAVE[FRAME % 12] / 2.4);
    *col = c;
    return 1;
}
static int gap_run(int x, int y, int sx, int sy, int r, int d) {   /* (room r's pixels within d px that way, before another room's) */
    int s;
    for (s = 1; s <= d; s++) {
        int v;
        x += sx; y += sy;
        if (x < 0 || y < 0 || x >= W || y >= H) return 0;
        v = RID[y * W + x];
        if (v == r) return 1;
        if (v >= 0) return 0;
    }
    return 0;
}
static int gap_in(int q, int r, int dx, int dy) {   /* (a pixel of no room in a gap of room r narrower than a tile (a see-through bit
    of its picture: under the bed, between shelf legs, between a wall's stepped tiles): r on both sides of it within a tile, left and
    right (dx px), above and below (dy px) or along either of the map's slants (2 px across, 1 down); the outline is 1
    tile wide, so it skips empty spaces inside the room smaller than 1 tile (half a tile was still too little)) */
    int x = q % W, y = q / W, ds = dx / 2 > dy ? dx / 2 : dy;
    return (gap_run(x, y, -1, 0, r, dx) && gap_run(x, y, 1, 0, r, dx)) || (gap_run(x, y, 0, -1, r, dy) && gap_run(x, y, 0, 1, r, dy))
        || (gap_run(x, y, -2, -1, r, ds) && gap_run(x, y, 2, 1, r, ds)) || (gap_run(x, y, -2, 1, r, ds) && gap_run(x, y, 2, -1, r, ds));
}
static int imap_ss;   /* (below: = 1) */
int imap_outline_margin(void) {   /* (px round a window that its outlines need from outside it: the band (2t across) and a gap's tile; the
    game's map draws its chunks this much larger: alone, a chunk lost the band of a room edge just across its seam (622, one
    zoom level: a gash in the middle of the N side)) */
    double s = 1.0 / (imap_ss > 1 ? imap_ss : 1), tb = (MODE_A ? CH : M) * s, tw = TW * s;
    int tt = tb < 2 ? 1 : (int)(tb + 0.5);
    return 2 * tt + (int)(2 * tw + 0.5) + 2;   /* (2 tw: the tile grid's band, a cell and its neighbour's pixels, cell_band) */
}
static signed char *room_pits(int ri, int *x0, int *y0, int *gw, int *gh, signed char **zg) {   /* (room ri's tile grid, once per map: per cell 1 its tile,
    2 outside it (a flood fill from round its tile box, never through a cell with its tiles both ways in its row and column), 0 inside it
    with no tile: a pit, a hole in the middle) */
    static signed char **pg, **pz; static int *px0, *py0, *pgw, *pgh, pn; static const room_t *pr;
    if (pn != NR || pr != R) {   /* (a new map: all again) */
        int k;
        for (k = 0; k < pn; k++) { free(pg[k]); free(pz[k]); }
        free(pg); free(pz); free(px0); free(py0); free(pgw); free(pgh);
        pn = NR; pr = R;
        pg = calloc(NR, sizeof *pg); pz = calloc(NR, sizeof *pz); px0 = calloc(NR, sizeof *px0); py0 = calloc(NR, sizeof *py0); pgw = calloc(NR, sizeof *pgw); pgh = calloc(NR, sizeof *pgh);
    }
    if (!pg[ri]) {
        const room_t *rm = &R[ri];
        int a0 = 1 << 30, b0 = 1 << 30, a1 = -(1 << 30), b1 = -(1 << 30), w, h, n, j, sp = 0, *stk;
        signed char *g, *zz;
        for (j = 0; j < rm->nt; j++) {
            const tile_t *q = &T[rm->t0 + j];
            if (q->x < a0) a0 = q->x;
            if (q->x > a1) a1 = q->x;
            if (q->y < b0) b0 = q->y;
            if (q->y > b1) b1 = q->y;
        }
        if (!rm->nt) { a0 = b0 = 0; a1 = b1 = -1; }
        a0--; b0--; a1++; b1++;
        w = a1 - a0 + 1; h = b1 - b0 + 1; n = w * h;
        g = calloc(n, 1); zz = calloc(n, 1); stk = malloc(n * sizeof *stk);
        for (j = 0; j < rm->nt; j++) {   /* (zz: the cell's highest tile, half-tiles) */
            int k = (T[rm->t0 + j].y - b0) * w + T[rm->t0 + j].x - a0, z = T[rm->t0 + j].z > 127 ? 127 : T[rm->t0 + j].z;
            g[k] = 1;
            if (z > zz[k]) zz[k] = (signed char)z;
        }
        for (j = 0; j < n; j++) {   /* (an empty cell with the room's tiles both ways in its row and both ways in its column: inside it,
            3; the fill from outside never passes it: 811's middle holes reach its edge through channels a cell wide, so many inner
            parts were drawn) */
            int cx = j % w, cy = j / w, k, l = 0, r = 0, u = 0, d = 0;
            if (g[j]) continue;
            for (k = 0; k < cx && !l; k++) l = g[cy * w + k] == 1;
            for (k = cx + 1; k < w && !r; k++) r = g[cy * w + k] == 1;
            for (k = 0; k < cy && !u; k++) u = g[k * w + cx] == 1;
            for (k = cy + 1; k < h && !d; k++) d = g[k * w + cx] == 1;
            if (l && r && u && d) g[j] = 3;
        }
        for (j = 0; j < n; j++) { int cx = j % w, cy = j / w; if ((cx == 0 || cy == 0 || cx == w - 1 || cy == h - 1) && !g[j]) { g[j] = 2; stk[sp++] = j; } }
        while (sp) {
            int k = stk[--sp], cx = k % w, cy = k / w, d;
            static const int ddx[4] = { -1, 1, 0, 0 }, ddy[4] = { 0, 0, -1, 1 };
            for (d = 0; d < 4; d++) {
                int ax = cx + ddx[d], ay = cy + ddy[d], m;
                if (ax < 0 || ay < 0 || ax >= w || ay >= h) continue;
                m = ay * w + ax;
                if (!g[m]) { g[m] = 2; stk[sp++] = m; }
            }
        }
        free(stk);
        for (j = 0; j < n; j++) if (g[j] == 3) g[j] = 0;   /* (inside: as a pit) */
        pg[ri] = g; pz[ri] = zz; px0[ri] = a0; py0[ri] = b0; pgw[ri] = w; pgh[ri] = h;
    }
    *x0 = px0[ri]; *y0 = py0[ri]; *gw = pgw[ri]; *gh = pgh[ri]; *zg = pz[ri];
    return pg[ri];
}
static int out_of(int ri, int a, int b) {   /* (the map grid's cell a, b (scr_x / scr_y backwards at the ground) outside room ri: at the
    ground the spot under it is outside the room's tiles (room_pits 2, or past its box), or at a height z the spot z / 2 cells on is outside
    and next to one of the room's tiles at least that high (above a raised part: 813's back right); in the middle of a room (813's pit,
    811's holes) no such height: no band there. (Any height up to the room's highest tile let a hole near 811's front through.)) */
    int x0, y0, gw, gh, z, da, db;
    signed char *zg, *g = room_pits(ri, &x0, &y0, &gw, &gh, &zg);
    int bx = a - R[ri].px - x0, by = b - R[ri].py - y0;
    for (z = 0; z <= 126; z += 2) {   /* (2 heights a cell: the spot z half-tiles up is z / 2 cells further on in x and y) */
        int tx = bx + z / 2, ty = by + z / 2, hi = 0;
        if (tx >= 0 && ty >= 0 && tx < gw && ty < gh && g[ty * gw + tx] != 2) {   /* (inside the room's area at this height) */
            if (g[ty * gw + tx] == 1 && (zg[ty * gw + tx] == z || zg[ty * gw + tx] == z + 1)) return 0;   /* (on the top of a tile this
                high: inside the room; a higher tile: the pixel is on or under its side, look higher) */
            continue;
        }
        if (!z) return 1;   /* (outside at the ground) */
        for (db = -1; db <= 1 && !hi; db++) for (da = -1; da <= 1 && !hi; da++) {
            int qx = tx + da, qy = ty + db;
            hi = qx >= 0 && qy >= 0 && qx < gw && qy < gh && g[qy * gw + qx] == 1 && zg[qy * gw + qx] >= z;
        }
        if (hi) return 1;
        if (tx >= gw + 1 || ty >= gh + 1) return 0;   /* (past the room: no tile that high next to it) */
    }
    return 0;
}
/* the outlines baked (the map build, imap_bake: OUT.bake next to the layout; the game: imap_load_bake): per cell of the map's tile
   grid (world cells, the same at every size) the room whose band colours it; drawing them is a lookup per pixel instead of the gap
   search and the band (17 of a 64 x 32 chunk's 30 ms) */
static unsigned short *BKO; static int BKO_a0, BKO_b0, BKO_w, BKO_h;   /* (room id + 1, 0 none) */
static int bake_rec, bake_x0, bake_y0, bake_x1, bake_y1;   /* (baking: the window's own part, its margin left to the next window) */
static unsigned short *BKR; static int BKR_a0, BKR_b0, BKR_w, BKR_h;   /* (the bake's grid while it is made) */
static void bko_set(int a, int b, int id) {
    a -= BKR_a0; b -= BKR_b0;
    if (a >= 0 && b >= 0 && a < BKR_w && b < BKR_h && !BKR[(size_t)b * BKR_w + a]) BKR[(size_t)b * BKR_w + a] = (unsigned short)(id + 1);
}
static void cell_band(const short *sh, signed char *ok, u32 *oc) {   /* (the band on the map's tile grid, round each room's outer edge;
    on a tile grid, so no tiny adjustments; one tile all around (813 took strange shapes and turns and coloured the middle part of the
    room), the outer edges only, not the inner ones. A pixel's cell from scr_x / scr_y backwards: (X - Y) = 2 (x - OX) / CW, (X + Y) = 2 (y - OY) / CH. A
    cell is room r's when r's shape (its pixels and small gaps, sh) fills half of it or more; the band is the cells round those, one
    ring: their empty pixels in r's colour; a cell inside r (its middle, out_of) none. The small rests of r's own cells stay black.) */
    static short *cov; static int *cnt, covcap;
    double hw = CW / 2.0, hh = CH / 2.0, half = CW * CH / 4.0;   /* (a cell: CW x CH / 2 px) */
    int x, y, cx0 = 1 << 30, cy0 = 1 << 30, cx1 = -(1 << 30), cy1 = -(1 << 30), nx, ny, k;
    #define TUE_CELL(px_, py_, cx_, cy_) do { double u_ = ((px_) + 0.5 - OX) / hw, v_ = ((py_) + 0.5 - OY) / hh;         cx_ = (int)floor((u_ + v_) / 2); cy_ = (int)floor((v_ - u_) / 2); } while (0)
    for (k = 0; k < 4; k++) {   /* (the window's cells: from its corners) */
        int a, b;
        TUE_CELL(k & 1 ? W : 0, k & 2 ? H : 0, a, b);
        if (a < cx0) cx0 = a;
        if (a > cx1) cx1 = a;
        if (b < cy0) cy0 = b;
        if (b > cy1) cy1 = b;
    }
    cx0 -= 2; cy0 -= 2; cx1 += 2; cy1 += 2;
    nx = cx1 - cx0 + 1; ny = cy1 - cy0 + 1;
    if (covcap < nx * ny) { free(cov); free(cnt); covcap = nx * ny; cov = malloc((size_t)covcap * sizeof *cov); cnt = malloc((size_t)covcap * sizeof *cnt); }
    for (k = 0; k < nx * ny; k++) { cov[k] = -1; cnt[k] = 0; }
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) {   /* (each cell's room and its pixels there: the first outlined room's) */
        int r = sh[y * W + x], a, b, c;
        if (r < 0 || !ok[r]) continue;
        TUE_CELL(x, y, a, b);
        c = (b - cy0) * nx + a - cx0;
        if (cov[c] < 0) cov[c] = (short)r;
        if (cov[c] == r) cnt[c]++;
    }
    for (k = 0; k < nx * ny; k++) if (cov[k] >= 0 && cnt[k] < half) cov[k] = -2 - cov[k];   /* (under half: not the room's cell; -2 - r) */
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) {   /* (the band: empty pixels of a cell next to a room's cell) */
        int o = y * W + x, a, b, da, db, r = -1;
        if (sh[o] >= 0 || RID[o] >= 0) continue;
        TUE_CELL(x, y, a, b);
        if (cov[(b - cy0) * nx + a - cx0] >= 0) continue;   /* (a room's own cell: its small rest stays black) */
        for (db = -1; r < 0 && db <= 1; db++) for (da = -1; r < 0 && da <= 1; da++) {
            int qa = a + da - cx0, qb = b + db - cy0;
            if (qa >= 0 && qb >= 0 && qa < nx && qb < ny) r = cov[qb * nx + qa];
        }
        if (r >= 0 && out_of(r, a, b)) { IMG[o] = oc[r]; if (bake_rec && x >= bake_x0 && x < bake_x1 && y >= bake_y0 && y < bake_y1) bko_set(a, b, R[r].id); }
    }
    #undef TUE_CELL
}
static int *nxt;   /* (outlines: per pixel the next one at or after it not tested yet and of no room; nxt[W * H] the end) */
static int nxt_find(int q) {   /* (with the path shortened) */
    int r = q, t;
    while (nxt[r] != r) r = nxt[r];
    while (nxt[q] != r) { t = nxt[q]; nxt[q] = r; q = t; }
    return r;
}
static void outlines(void) {
    /* (the border's colour as the room's outline, as wide as the box's band was, one tile). 1. the room's shape = its
       pixels and its gaps narrower than a tile (gap_in: left black, never coloured: the outline never moves into spaces
       smaller than 1 tile); 2. the band: cell_band, one ring of whole tiles on the grid round the room's outer edge only. */
    static u32 *oc; static signed char *ok; static int ncap; static unsigned char *own; static short *sh; static int owncap;
    int x, y, i, t = TB < 2 ? 1 : (int)(TB + 0.5), gx = (int)(TW * LSC + 0.5), gy = (int)(TH * LSC + 0.5);   /* (gx, gy: a gap
        narrower than a tile, gap_in) */
    if (gx < 2) gx = 2;
    if (gy < 1) gy = 1;
    if (ncap < NR) { free(oc); free(ok); ncap = NR; oc = malloc(ncap * sizeof *oc); ok = malloc(ncap); }
    if (owncap < W * H) { free(own); free(sh); free(nxt); owncap = W * H; own = malloc(owncap); sh = malloc((size_t)owncap * sizeof *sh); nxt = malloc(((size_t)owncap + 1) * sizeof *nxt); }
    for (i = 0; i < W * H; i++) nxt[i] = RID[i] < 0 ? i : i + 1;
    nxt[W * H] = W * H;
    memset(own, 0, (size_t)W * H);   /* (1: tested for a gap) */
    memcpy(sh, RID, (size_t)W * H * sizeof *sh);
    for (i = 0; i < NR; i++) ok[i] = (signed char)(!reach[i] ? 0 : bake_rec ? (oc[i] = RGB(255, 255, 255), 1) : outline_col(i, &oc[i]));   /* (baking:
        every room, its state is the game's) */
    for (y = 0; y < H; y++) for (x = 0; x < W; x++) {   /* (1: the gaps next to each outlined room's edge pixels) */
        int o = y * W + x, r = RID[o], dx, dy;
        if (r < 0 || !ok[r]) continue;
        if (!((x > 0 && RID[o - 1] < 0) || (x < W - 1 && RID[o + 1] < 0) || (y > 0 && RID[o - W] < 0) || (y < H - 1 && RID[o + W] < 0))) continue;
        for (dy = -t; dy <= t; dy++) {   /* (the diamond's row, left to right: its pixels not tested yet and of no room, found by
            nxt (each edge pixel walked its whole diamond, ~8000 pixels at 64 x 32, nearly all tested before: 24 of a chunk's 70 ms)) */
            int qy = y + dy, hw = 2 * t - 2 * abs(dy), qx0 = x - hw, qx1 = x + hw, q, e;
            if (qy < 0 || qy >= H) continue;
            if (qx0 < 0) qx0 = 0;
            if (qx1 >= W) qx1 = W - 1;
            if (qx0 > qx1) continue;
            for (q = nxt_find(qy * W + qx0), e = qy * W + qx1; q <= e; q = nxt_find(q + 1)) {
                own[q] = 1; nxt[q] = q + 1;
                if (gap_in(q, r, gx, gy)) sh[q] = (short)r;
            }
        }
    }
    cell_band(sh, ok, oc);   /* (2: the band) */
}

static void outlines_baked(void) {   /* (the band from BKO: each pixel of no room in a band cell, in its room's outline colour) */
    static u32 *oc; static signed char *ok; static int ncap;
    double hw = CW / 2.0, hh = CH / 2.0;
    int x, y, i;
    if (ncap < NR) { free(oc); free(ok); ncap = NR; oc = malloc(ncap * sizeof *oc); ok = malloc(ncap); }
    for (i = 0; i < NR; i++) ok[i] = (signed char)(reach[i] ? outline_col(i, &oc[i]) : 0);
    for (y = 0; y < H; y++) {
        double v = (y + 0.5 - OY) / hh;
        for (x = 0; x < W; x++) {
            int o = y * W + x, a, b, id, ri;
            if (RID[o] >= 0) continue;
            double u = (x + 0.5 - OX) / hw;
            a = (int)floor((u + v) / 2) - BKO_a0; b = (int)floor((v - u) / 2) - BKO_b0;
            if (a < 0 || b < 0 || a >= BKO_w || b >= BKO_h || !(id = BKO[(size_t)b * BKO_w + a])) continue;
            ri = room_ix[(id - 1) & 4095];
            if (ri >= 0 && ri < NR && R[ri].id == id - 1 && ok[ri]) IMG[o] = oc[ri];
        }
    }
}
static int imap_no_bake;   /* (1: never the baked outlines: the test pictures, the bake itself) */
static void outlines_any(void) { if (BKO && !imap_no_bake) outlines_baked(); else outlines(); }

/* ---- connection lines ---- */
static void door_point(int ri, int tx, int ty, double *X, double *Y) {
    if (MODE_A) { *X = world_x(&R[ri], tx) + 0.5; *Y = world_y(&R[ri], ty) + 0.5; }
    else { *X = cell_x(ri, tx) + 0.5; *Y = cell_y(ri, ty) + 0.5; }
}
static u32 line_col(int c, double *dim) {
    int a = room_ix[C[c].ra], b = room_ix[C[c].rb];
    *dim = 1;
    if (GENV("LINE_HI")) {   /* (debug: LINE_HI=a-b, that line drawn red) */
        int qa = -1, qb = -1;
        sscanf(GENV("LINE_HI"), "%d-%d", &qa, &qb);
        if ((C[c].ra == qa && C[c].rb == qb) || (C[c].ra == qb && C[c].rb == qa)) return RGB(255, 0, 0);
    }
    if (C[c].status == S_MAYBE && (reach[a] || reach[b])) return C_YELLOW;
    if (C[c].status == S_BLOCKED && (reach[a] || reach[b])) return C_BLOCKED;
    if (reach[a] && reach[b]) return C[c].status == S_IMPORTANT ? C_GREEN : C_OPEN;
    *dim = AWAY_DIM;
    return C_OPEN;
}
/* (a cell's height given by hand: data/ap_locks.json exit_marks "at": [x, y, z], isomap_export.py "zfix", the scene's Z lines, the
   layout file's last part; 192's exit to 196 on its waterfall: at X 22, Y 32, Z 0 the picture of 192 (with its water) has the waterfall's wall there. Room id, x, y, z in tile units (2 a height step)) */
static int zfix_n, zfix[64][4];
#define ZFRONT 1000   /* (z ZFRONT + h: a mark drawn over every tile (data/ap_locks.json mark_front), h its height by hand, -1: the tile's own;
    560's chest was floating and still behind terrain on the map) */
static int zfix_get(int id, int x, int y, int *z) {
    int i;
    for (i = 0; i < zfix_n; i++) if (zfix[i][0] == id && zfix[i][1] == x && zfix[i][2] == y) {
        if (zfix[i][3] == ZFRONT - 1) continue;   /* (in front only: the tile's own height) */
        *z = zfix[i][3] >= ZFRONT - 1 ? zfix[i][3] - ZFRONT : zfix[i][3]; return 1; }
    return 0;
}
static int zfix_front(int id, int x, int y) {
    int i;
    for (i = 0; i < zfix_n; i++) if (zfix[i][0] == id && zfix[i][1] == x && zfix[i][2] == y && zfix[i][3] >= ZFRONT - 1) return 1;
    return 0;
}
static double tile_lift(int ri, int tx, int ty);
/* a normal line's points in cell space: its two doors; a bent one (the layout could not keep it straight) out of A's door the way
   it faces, across at its crossing place, into B's door the way it faces (lines start out the way their door
   faces, at least 1 tile out) */
static int line_points(int c, double *X, double *Y) {   /* (each door where its tile is drawn: its height moves it toward -X, -Y;
    the layout lines the doors up there, so the line is straight, drawn at height 0; lines only straight) */
    int a = room_ix[C[c].ra], b = room_ix[C[c].rb];
    double la = tile_lift(a, C[c].ax, C[c].ay) / CH, lb = tile_lift(b, C[c].bx, C[c].by) / CH;
    if (GENV("LINE_LIFT") && !atoi(GENV("LINE_LIFT"))) la = lb = 0;   /* (LINE_LIFT=0: where the doors stand, I70; wrong: the lines
        were correct where they were drawn: drawn where the door tile is drawn; the layout checks them where
        they stand) */
    door_point(a, C[c].ax, C[c].ay, &X[0], &Y[0]); X[0] -= la; Y[0] -= la;
    door_point(b, C[c].bx, C[c].by, &X[3], &Y[3]); X[3] -= lb; Y[3] -= lb;
    if (C[c].mode != M_BENT) { X[1] = X[3]; Y[1] = Y[3]; return 2; }
    double m = MODE_A ? C[c].mid + 0.5 : fdiv(C[c].mid, K) + (C[c].axis < 2 ? G[a].sx : G[a].sy) + 0.5;
    if (C[c].jog2) {   /* (two jogs: 6 points, a line bends up to three times) */
        double m2 = MODE_A ? C[c].mid2 + 0.5 : fdiv(C[c].mid2, K) + (C[c].axis < 2 ? G[a].sx : G[a].sy) + 0.5;
        double w = MODE_A ? C[c].row + 0.5 : fdiv(C[c].row, K) + (C[c].axis < 2 ? G[a].sy : G[a].sx) + 0.5;
        X[5] = X[3]; Y[5] = Y[3];
        if (C[c].axis >= 0 && C[c].axis < 2) { X[1] = m; Y[1] = Y[0]; X[2] = m; Y[2] = w; X[3] = m2; Y[3] = w; X[4] = m2; Y[4] = Y[5]; }
        else { X[1] = X[0]; Y[1] = m; X[2] = w; Y[2] = m; X[3] = w; Y[3] = m2; X[4] = X[5]; Y[4] = m2; }
        return 6;
    }
    if (C[c].axis >= 0 && C[c].axis < 2) { X[1] = m; Y[1] = Y[0]; X[2] = m; Y[2] = Y[3]; }
    else { X[1] = X[0]; Y[1] = m; X[2] = X[3]; Y[2] = m; }
    return 4;
}
static int longest_conn = -1;   /* the longest floor line as drawn: blue */
static int imap_longest = 1;   /* (the longest line blue: the test pictures; the game: 0) */
static void find_longest(void) {
    int c; double best = -1;
    longest_conn = -1;
    if (!imap_longest) return;
    for (c = 0; c < NC; c++) {
        int a = room_ix[C[c].ra], b = room_ix[C[c].rb], n, i; double X[6], Y[6], len = 0;
        if ((C[c].mode != M_LINE && C[c].mode != M_BENT) || a == b || (!reach[a] && !reach[b])) continue;
        n = line_points(c, X, Y);
        for (i = 0; i + 1 < n; i++) len += fabs(X[i + 1] - X[i]) + fabs(Y[i + 1] - Y[i]);
        if (GENV("LINE_LEN")) {   /* (debug: LINE_LEN=a-b prints that line's length as drawn) */
            int qa = -1, qb = -1;
            sscanf(GENV("LINE_LEN"), "%d-%d", &qa, &qb);
            if ((C[c].ra == qa && C[c].rb == qb) || (C[c].ra == qb && C[c].rb == qa)) { fprintf(stderr, "  line %d - %d: %.0f tiles, mode %d:", C[c].ra, C[c].rb, len, C[c].mode); for (i = 0; i < n; i++) fprintf(stderr, " (%.0f,%.0f)", X[i], Y[i]); fputc(10, stderr); }
        }
        if (len > best) { best = len; longest_conn = c; }
    }
    if (longest_conn >= 0) fprintf(stderr, "  longest line: %d - %d, %.0f tiles (blue)\n", C[longest_conn].ra, C[longest_conn].rb, best);
    if (GENV("LINE_TOP")) {   /* (debug: LINE_TOP=n prints the n longest lines as drawn and all lines' total) */
        static double ln[4096]; static int ix[4096]; int m = 0, i, j, top = atoi(GENV("LINE_TOP")); double tot = 0;
        for (c = 0; c < NC && m < 4096; c++) {
            int a = room_ix[C[c].ra], b = room_ix[C[c].rb], n; double X[6], Y[6], len = 0;
            if ((C[c].mode != M_LINE && C[c].mode != M_BENT) || a == b || (!reach[a] && !reach[b])) continue;
            n = line_points(c, X, Y);
            for (i = 0; i + 1 < n; i++) len += fabs(X[i + 1] - X[i]) + fabs(Y[i + 1] - Y[i]);
            tot += len; ln[m] = len; ix[m++] = c;
        }
        for (i = 1; i < m; i++) { double t = ln[i]; int u = ix[i]; j = i; while (j > 0 && ln[j - 1] < t) { ln[j] = ln[j - 1]; ix[j] = ix[j - 1]; j--; } ln[j] = t; ix[j] = u; }
        fprintf(stderr, "  lines: total %.0f tiles; longest:", tot);
        for (i = 0; i < m && i < top; i++) fprintf(stderr, " %d-%d %.0f", C[ix[i]].ra, C[ix[i]].rb, ln[i]);
        fputc(10, stderr);
    }
}
static double *CBB; static double CBB_LSC;   /* (each floor line's box on the whole picture, px, once per imap_prepare: a window it
    misses skips it; working its points out took 7 ms a draw, a small window (the game's chunks) paid that every time) */
static double imap_stub_unseen;   /* (Project-Friday LK_WMAP v3: > 0 = a line between a drawn and an undrawn room is a stub of this many tiles from the drawn one, plain colour: the world map shows only visited rooms) */
static double imap_stub;   /* (> 0: every line drawn only this many tiles from the drawn room's door, straight, the way the line leaves it:
    the game's minimap, which draws the current room alone; the lines only 3 - 4 tiles long,
    never turning) */
static void stub_cut(double *X0, double *Y0, double X1, double Y1, double *Xe, double *Ye) {   /* (from (X0, Y0) towards (X1, Y1), imap_stub tiles) */
    double dx = X1 - *X0, dy = Y1 - *Y0, d = sqrt(dx * dx + dy * dy);
    if (d < 1e-9) { *Xe = *X0; *Ye = *Y0; return; }
    *Xe = *X0 + dx / d * imap_stub; *Ye = *Y0 + dy / d * imap_stub;
}
static double TS; static void text_s(int x, int y, const char *s, u32 col);   /* (below) */
static int stub_n;   /* (the last stub_col's count: its number at the stub's end, 0 none) */
/* (the minimap's stubs: every room reached from the current room's exits over the map's connections, never back through the current room
   and only into rooms the seed's logic reaches now (one-way ones only their way); per exit the number of rooms to the nearest green check or
   blue event that way (1: the room behind it); the line green with a green check that way, else blue with a blue event (counting checks
   per exit was dropped: on a loop any count of each check once moves between exits (221 / 1 turned into 215 / 7 one room on);
   "rooms to nearest check" instead: walking towards it counts down);
   worked out again when the room or a check's colour changed. Green / blue recursively: a green check that way turns the line
   green, a blue event and no green turns it blue) */
static int *SO_N, *SO_G, *SO_B, SO_CAP;   /* (per connection: count, green, blue) */
static int imap_stub_plain;   /* (1: the stubs in their own colours, red where shut, no green / blue for what lies behind and no
    numbers: the game's Options > Misc > Minimap Hints Off) */
static int (*imap_stub_fn)(int cur, int ax, int ay, int s, int bx, int by, int *dg, int *db);   /* (the game with a seed: the counts over the
    logic's zones (src/map/patch_map.py tlg_stub) -> 1 done, -1 not known: the rooms' own walk below) */
static void stub_prep(void) {
    static int *dist, *best, *q, cap, room0 = -2, nmk0 = -1; static unsigned key0;
    int cur = cur_room >= 0 && cur_room < 4096 ? room_ix[cur_room] : -1, c, i, e;
    unsigned key = 2166136261u;
    for (i = 0; i < NMK; i++) if (MK[i].hi <= 1) key = (key ^ (MK[i].col + 31u * (unsigned)MK[i].num + 977u * (unsigned)MK[i].room)) * 16777619u;
    if (SO_CAP < NC) { free(SO_N); free(SO_G); free(SO_B); SO_N = calloc(NC, sizeof *SO_N); SO_G = calloc(NC, sizeof *SO_G); SO_B = calloc(NC, sizeof *SO_B); SO_CAP = SO_N && SO_G && SO_B ? NC : 0; room0 = -2; }
    if (cap < NR) { free(dist); free(best); free(q); dist = malloc(NR * sizeof *dist); best = malloc(NR * sizeof *best); q = malloc(NR * sizeof *q); cap = dist && best && q ? NR : 0; room0 = -2; }
    if (!SO_CAP || !cap) return;
    if (room0 == cur_room && nmk0 == NMK && key0 == key) return;
    room0 = cur_room; nmk0 = NMK; key0 = key;
    for (c = 0; c < NC; c++) SO_N[c] = SO_G[c] = SO_B[c] = 0;
    if (cur < 0) return;
    (void)best;
    for (e = 0; e < NC; e++) {
        int dg = 1 << 30, db = 1 << 30;
        int a = room_ix[C[e].ra], b = room_ix[C[e].rb], s, h = 0, t = 0;
        if (a == b || (a != cur && b != cur)) continue;
        s = a == cur ? b : a;
        if (C[e].status == S_BLOCKED || (s == a && C[e].oneway) || room_dim(s) < 1) continue;   /* (a one-way line into this room: not out) */
        if (imap_stub_fn && imap_stub_fn(R[cur].id, a == cur ? C[e].ax : C[e].bx, a == cur ? C[e].ay : C[e].by, R[s].id,
                                         a == cur ? C[e].bx : C[e].ax, a == cur ? C[e].by : C[e].ay, &dg, &db) >= 0) {
            SO_G[e] = dg < 1 << 30; SO_B[e] = db < 1 << 30;
            SO_N[e] = dg < db ? dg : db < 1 << 30 ? db : 0;
            continue;
        }
        for (i = 0; i < NR; i++) dist[i] = -1;
        dist[cur] = 0; dist[s] = 1; q[t++] = s;
        while (h < t) {
            int u = q[h++];
            for (c = 0; c < NC; c++) {
                int ca = room_ix[C[c].ra], cb = room_ix[C[c].rb], v = -1;
                if (C[c].status == S_BLOCKED || ca == cb) continue;
                if (ca == u) v = cb; else if (cb == u && !C[c].oneway) v = ca;
                if (v >= 0 && dist[v] < 0 && room_dim(v) == 1) { dist[v] = dist[u] + 1; q[t++] = v; }
            }
        }
        for (i = 0; i < NMK; i++) {
            int r = MK[i].room >= 0 && MK[i].room < 4096 ? room_ix[MK[i].room] : -1;
            if (r < 0 || r == cur || R[r].id != MK[i].room || MK[i].hi > 1 || dist[r] <= 0) continue;   /* (hi: Nigel) */
            if (MK[i].col == C_GREEN && dist[r] < dg) dg = dist[r];
            else if (MK[i].col == C_BLUE && dist[r] < db) db = dist[r];
        }
        SO_G[e] = dg < 1 << 30; SO_B[e] = db < 1 << 30;
        SO_N[e] = dg < db ? dg : db < 1 << 30 ? db : 0;   /* (the nearest of either: green or blue: the number is always rooms from the check) */
    }
}
static u32 stub_col(int c, u32 col) {   /* (connection c's stub: its colour, stub_n its count) */
    stub_n = 0;
    if (imap_stub_plain || c < 0 || c >= SO_CAP) return col;
    stub_n = SO_N[c];
    return SO_G[c] ? C_GREEN : SO_B[c] ? C_BLUE : col;
}
static void stub_num(double x, double y) {   /* (stub_n at the stub's start (its door), white digits outlined, as a blue event's number;
    always whole inside the picture, 4 px off its edges (the minimap's frame is 3 px): at the line's
    start, never outside the minimap) */
    char t[12]; double ts = TS, k = 2.0 * TH / 7.0;
    int n, tw, th, ow, tx, ty, m = 4;
    if (stub_n <= 0) return;
    n = snprintf(t, sizeof t, "%d", stub_n);
    TS = k < 2 ? 2 : k > 4 ? 4 : k;
    ow = (int)ceil(TS / 2); tw = (int)((4 * n - 1) * TS); th = (int)(5 * TS);
    tx = (int)x + (int)ceil(TS); ty = (int)y - (int)(2.5 * TS);
    if (tx + tw + ow > W - m) tx = W - m - ow - tw;
    if (tx - ow < m) tx = m + ow;
    if (ty + th + ow > H - m) ty = H - m - ow - th;
    if (ty - ow < m) ty = m + ow;
    text_s(tx, ty, t, RGB(255, 255, 255));
    TS = ts;
}
/* (an entrance randomizer seed's portal end on the minimap, drawn as the stub of the base line that had that doorway (the stubs keep
   the direction they have without the entrance randomizer): CB / NCB the layout's own
   lines as loaded, before isomap_seedmap.c put the seed's in their place; while ps_on, conn_line / stair_line draw that base line's stub
   (its direction, length, way up / down) in the portal's colour and count: ps_red (shut, or Nigel can't leave by it), ps_g / ps_b, ps_n,
   ps_dim) */
static conn_t *CB; static int NCB;
static int ps_on, ps_red, ps_g, ps_b, ps_n, ps_new; static double ps_dim;   /* ps_new: a portal not gone through yet (purple) */
static const u32 C_UNSEEN = RGB(175, 80, 255);   /* (an entrance randomizer portal not gone through yet: line_unknown) */
static void conn_line(int c) {
    int a = room_ix[C[c].ra], b = room_ix[C[c].rb], n;
    double X[6], Y[6], px[6], py[6], dim;
    u32 col;
    if (a == b || (!reach[a] && !reach[b])) return;
    if (!CBB || CBB_LSC != LSC) { free(CBB); CBB = malloc(NC * 4 * sizeof *CBB); CBB_LSC = LSC; for (int q = 0; q < NC; q++) { CBB[4 * q] = 1; CBB[4 * q + 2] = 0; } }
    if (imap_stub <= 0 && CBB[4 * c] <= CBB[4 * c + 2] && (CBB[4 * c] + OX > W || CBB[4 * c + 2] + OX < 0 || CBB[4 * c + 1] + OY > H || CBB[4 * c + 3] + OY < 0)) return;
    double la = tile_lift(a, C[c].ax, C[c].ay) / CH, lb = tile_lift(b, C[c].bx, C[c].by) / CH, xy[6], zz[6];
    n = line_points(c, X, Y);
    int back = 0;   /* (a stub drawn from the line's second room) */
    if (imap_stub > 0 && C[c].mode == M_PORTAL) {   /* (an entrance randomizer seed's connection on the minimap: a stub as any other,
        not the full map's ring and room id (no numbers for the warps; the minimap as without the entrance randomizer: small stubs,
        coloured by how far away checks are); its other
        end lies anywhere on the layout, so it points straight out of the room through its door: from the room's middle, along the
        nearer axis, as the layout's lines leave rooms) */
        int e_ = reach[a] ? 0 : 1, r_ = e_ ? b : a;
        double cx = (G[r_].X0 + G[r_].X1) / 2, cy = (G[r_].Y0 + G[r_].Y1) / 2, dx, dy;
        X[0] = X[e_ ? n - 1 : 0]; Y[0] = Y[e_ ? n - 1 : 0];
        dx = X[0] - cx; dy = Y[0] - cy;
        if (fabs(dx) >= fabs(dy)) { dx = dx < 0 ? -1 : 1; dy = 0; } else { dy = dy < 0 ? -1 : 1; dx = 0; }
        X[1] = X[0] + dx * imap_stub; Y[1] = Y[0] + dy * imap_stub;
        if (e_) { int t_ = a; la = lb; a = b; b = t_; back = 1; } else lb = la;
        n = 2;
    } else if (imap_stub > 0) {   /* (the drawn room's end: its door and the line's first part, cut to imap_stub tiles; both ends at its height) */
        double Xe, Ye;
        if (reach[a]) { stub_cut(&X[0], &Y[0], X[1], Y[1], &Xe, &Ye); X[1] = Xe; Y[1] = Ye; lb = la; }
        else {   /* (the room is the line's second end: from its door back along the line's last part; drawn as from that room)
                    (nothing was drawn on the 31 and 78 connections in 55: X[n - 2] was X[0], overwritten first) */
            double Xd = X[n - 1], Yd = Y[n - 1], Xt = X[n - 2], Yt = Y[n - 2]; int t_ = a;
            X[0] = Xd; Y[0] = Yd; stub_cut(&X[0], &Y[0], Xt, Yt, &Xe, &Ye); X[1] = Xe; Y[1] = Ye; la = lb;
            a = b; b = t_; back = 1;
        }
        n = 2;
    }
    static int line_pts = -1; if (line_pts < 0) line_pts = getenv("LINE_PTS") != NULL;
    if (line_pts) { int q_; fprintf(stderr, "linepts %d - %d:", C[c].ra, C[c].rb); for (q_ = 0; q_ < n; q_++) fprintf(stderr, " (%.1f,%.1f)", scr_x(a, X[q_], Y[q_]), scr_y(a, X[q_], Y[q_], 0)); fprintf(stderr, "\n"); }
    for (int i = 0; i < n; i++) {
        double l = n == 2 ? (i ? lb : la) : (i < n / 2 ? la : lb);
        px[i] = scr_x(a, X[i], Y[i]); py[i] = scr_y(a, X[i], Y[i], 0); xy[i] = X[i] + Y[i] + 2 * l; zz[i] = l * CH / (TH * LSC / 2.0) / LSC;
    }
    stroke_z = zz;
    col = line_col(c, &dim);
    if (imap_stub > 0 && reach[a] != reach[b]) dim = 1;   /* (the far room is not drawn there: not "away") */
    if (line_shut(c)) { col = C_RED; dim = 1; } else dim *= line_dim(c);
    if (c == longest_conn) col = RGB(70, 140, 255);
    stub_n = 0;
    if (imap_stub > 0 && col != C_RED && col != C_BLOCKED) col = stub_col(c, col);   /* (what lies behind it: stub_prep) */
    if (ps_on) { col = ps_red ? C_RED : ps_new ? C_UNSEEN : imap_stub_plain ? C_OPEN : ps_g ? C_GREEN : ps_b ? C_BLUE : C_OPEN; dim = ps_dim; stub_n = imap_stub_plain || ps_new ? 0 : ps_n; }   /* (a portal's end; no hints: red or the line's colour, no number) */
    stroke_xy = xy; stroke_f0 = stroke_f1 = R[a].floor; cur_conn = c; stroke_ra = a; stroke_rb = b;
    if (imap_stub > 0 && R[b].floor > R[a].floor) stroke_xy = NULL;   /* (the minimap: a way up out of the room (stairs drawn as a line,
        e.g. 83 - 93) over the room's tiles, as stair_line's; rooms going up showed behind the stairs) */
    /* (one tile wide in all, its black ring included: a tile across a line along an axis, CW CH / sqrt(CW^2 + CH^2) px (7.2 at
       16 x 8, 3.6 at 8 x 4); a line's total width 1 tile; was M + 2 at every size) */
    double lw = CW * CH / sqrt(CW * CW + CH * CH);
    if (lw < 1) lw = 1;   /* (never under 1 px: fuzzy) */
    {   double m_ = lw / 2 + 4, x0 = 1e18, y0 = 1e18, x1 = -1e18, y1 = -1e18;
        for (int i = 0; i < n; i++) { if (px[i] < x0) x0 = px[i]; if (px[i] > x1) x1 = px[i]; if (py[i] < y0) y0 = py[i]; if (py[i] > y1) y1 = py[i]; }
        CBB[4 * c] = x0 - m_ - OX; CBB[4 * c + 1] = y0 - m_ - OY; CBB[4 * c + 2] = x1 + m_ - OX; CBB[4 * c + 3] = y1 + m_ - OY;
        if (x0 - m_ > W || x1 + m_ < 0 || y0 - m_ > H || y1 + m_ < 0) return;
    }
    /* (the coloured line itself one tile wide; the 1 px black ring outside it, as the stairs' (was inside the tile, which at 8 x 4 left
       1.6 px of colour: lines no longer looked 1 tile)) */
    int w_ = line_shut(c) ? 3 : line_ways(c);
    if (imap_stub > 0 && !ps_on && !(w_ & (back ? 2 : 1))) col = C_RED;   /* (a stub from the room one cannot leave by it: red) */
    stroke(px, py, n, lw);
    stroke_red = imap_stub > 0 ? 0 : ways_red(w_);
    paint_stroke(col, 0, dim);
    stroke_red = 0;
    {
        stroke(px, py, n, lw + 2);   /* (then a 1 px black ring round it where it is see-through: which line goes where
            must be seen (592); only the black part solid) */
        stroke_outline = 1; paint_stroke(RGB(0, 0, 0), 0, 1); stroke_outline = 0;
    }
    stroke_xy = NULL; stroke_z = NULL;
    if (imap_stub > 0) stub_num(px[0], py[0]);
}

/* ---- floors: tiles (Mode A diamonds with texture, Mode B bricks) ---- */
static int floor_dep(int f, int xy) { return (f - floor_min) << 20 | (xy + (1 << 19)); }
static int room_layer[4096];   /* (P room layer: drawn after every room of its floor with a lower layer (493 above 544); data/map_overworld.json "above") */
typedef struct { int key, ri, a; } item_t;   /* (a: tile index, Mode A / cell index, Mode B) */
static int cmp_item(const void *p, const void *q) { const item_t *a = p, *b = q; return a->key - b->key; }

/* the packed map's full pictures (32 x 16 tops, 16-column sides), each distinct one once, 16-bit indices into one palette of every
   colour (exact): used at the sizes above 8 x 4 (a clearer picture zoomed in) */
#define IMAP_NONE 0xFFFFFFFFu
static u32 *PAL; static unsigned short *PICS, *SIDS; static u32 *TOPI, *SIDI; static size_t *SIDO;
static void top_rgb(int ti, int x, int y, u8 *rgb) {   /* the full top picture's pixel (x 0..31, y 0..15) */
    if (PIX) { memcpy(rgb, PIX + ((size_t)ti * 512 + y * 32 + x) * 3, 3); return; }
    u32 c = TOPI[ti] == IMAP_NONE ? 0x010001 : PAL[PICS[(size_t)TOPI[ti] * 512 + y * 32 + x]];
    rgb[0] = (u8)(c >> 16); rgb[1] = (u8)(c >> 8); rgb[2] = (u8)c;
}
static void side_rgb(int ti, int right, int cx, int cy, u8 *rgb) {   /* the full side picture's pixel (column cx 0..15, row cy 0..16 d - 1) */
    const tile_t *t = &T[ti];
    int d = right ? t->dr : t->dl;
    if (SIDE) { memcpy(rgb, SIDE + t->so + (right ? (size_t)16 * 16 * t->dl * 3 : 0) + ((size_t)cx * 16 * d + cy) * 3, 3); return; }
    u32 h = SIDI[(size_t)ti * 2 + right], c = h == IMAP_NONE ? 0x010001 : PAL[SIDS[SIDO[h] + (size_t)cx * 16 * d + cy]];
    rgb[0] = (u8)(c >> 16); rgb[1] = (u8)(c >> 8); rgb[2] = (u8)c;
}
static void tex_pixel(int ti, int qx, int qy, u8 *rgb) {   /* the tile's top picture at this size, pixel (qx, qy) of TW x TH */
    if (P8 && (TW <= 8 || !PICS)) { memcpy(rgb, P8 + ((size_t)ti * 32 + qy * 4 / TH * 8 + qx * 8 / TW) * 3, 3); return; }   /* (packed: its
        8 x 4 picture up to 8 x 4) */
    if (TW == 64) { top_rgb(ti, qx / 2, qy / 2, rgb); return; }
    if (TW == 32) { top_rgb(ti, qx, qy, rgb); return; }
    { int f = 32 / TW, a, b, s[3] = { 0, 0, 0 }; u8 q[3];
      for (b = 0; b < f; b++) for (a = 0; a < f; a++) { top_rgb(ti, qx * f + a, qy * f + b, q); s[0] += q[0]; s[1] += q[1]; s[2] += q[2]; }
      rgb[0] = s[0] / (f * f); rgb[1] = s[1] / (f * f); rgb[2] = s[2] / (f * f); }
}
static int in_diamond(int qx, int qy, int w, int h) { return fabs(qx + 0.5 - w / 2.0) / (w / 2.0) + fabs(qy + 0.5 - h / 2.0) / (h / 2.0) <= 1; }

/* water: a blocked cell (fg.bin all set) with a blue top; far down, so it hides nothing: a line over it stays solid (424 - 512
   was see-through over the water) */
static int blocked_blue(int ti, int blue) {   /* (a blocked cell: fg.bin all set; blue: and its top blue) */
    if (BLK) { if (!BLK[ti]) return 0; }
    else if (!FGM) return 0;
    else for (int i = 0; i < 64; i++) if (FGM[(size_t)ti * 64 + i] != 255) return 0;
    u32 c = T[ti].rgb; int r = (c >> 16) & 255, g = (c >> 8) & 255, b = c & 255;
    return !blue || (b > g && b > r + 20);
}
static u8 *WATER;   /* per tile: water, or a blocked bank cell next to it (424 - 512: the step from water to land
    below too) */
static void find_water(void) {
    WATER = calloc((size_t)NT + 1, 1);
    for (int ri = 0; ri < NR; ri++) {
        int x0 = 1 << 30, y0 = 1 << 30, x1 = -(1 << 30), y1 = -(1 << 30), j, any = 0;
        for (j = R[ri].t0; j < R[ri].t0 + R[ri].nt; j++) {
            if (T[j].x < x0) x0 = T[j].x; if (T[j].y < y0) y0 = T[j].y; if (T[j].x > x1) x1 = T[j].x; if (T[j].y > y1) y1 = T[j].y;
            if (blocked_blue(j, 1)) { WATER[j] = 1; any = 1; }
        }
        if (!any) continue;
        int w = x1 - x0 + 1, h = y1 - y0 + 1;
        int *g = malloc((size_t)w * h * sizeof *g);
        for (j = 0; j < w * h; j++) g[j] = -1;
        for (j = R[ri].t0; j < R[ri].t0 + R[ri].nt; j++) g[(T[j].y - y0) * w + T[j].x - x0] = j;
        for (j = R[ri].t0; j < R[ri].t0 + R[ri].nt; j++) {
            if (WATER[j] || !blocked_blue(j, 0)) continue;
            static const int D[4][2] = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } };
            for (int d = 0; d < 4; d++) {
                int x = T[j].x + D[d][0] - x0, y = T[j].y + D[d][1] - y0;
                if (x >= 0 && y >= 0 && x < w && y < h && g[y * w + x] >= 0 && WATER[g[y * w + x]] == 1) { WATER[j] = 2; break; }
            }
        }
        free(g);
    }
}
static int is_water(int ti) { return WATER && WATER[ti]; }
/* a tile's side pixel at this size: column nq of its left (right) half, row nr below the top's edge; 0: not known (transparent) */
static int side_pixel(int ti, int right, int nq, int nr, u32 *out) {
    const tile_t *t = &T[ti];
    int d = right ? t->dr : t->dl;
    if (S8 && (TW <= 8 || !SIDS)) {   /* (packed: 8 x 4) */
        const u8 *q = S8 + S8O[ti] + (right ? (size_t)4 * 4 * t->dl * 4 : 0) + ((size_t)(nq * 8 / TW) * 4 * d + nr * 4 / TH) * 4;
        if (!q[3]) return 0;
        *out = RGB(q[0], q[1], q[2]); return 1;
    }
    int f = TW >= 32 ? 1 : 32 / TW, a, b, s[3] = { 0, 0, 0 }, cnt = 0;
    u8 q[3];
    if (TW == 64) { side_rgb(ti, right, nq / 2, nr / 2, q); if (UNKNOWN(q)) return 0; *out = RGB(q[0], q[1], q[2]); return 1; }
    /* (the box average of the known pixels; none known: transparent: sides not known are not drawn) */
    for (a = 0; a < f; a++) for (b = 0; b < f; b++) {
        int cx = nq * f + a, cy = nr * f + b;
        if (cx >= 16 || cy >= 16 * d) continue;
        side_rgb(ti, right, cx, cy, q);
        if (UNKNOWN(q)) continue;
        s[0] += q[0]; s[1] += q[1]; s[2] += q[2]; cnt++;
    }
    if (!cnt) return 0;
    *out = RGB(s[0] / cnt, s[1] / cnt, s[2] / cnt); return 1;
}
/* a top pixel's high priority scenery bit at this size */
static int fg_bit(int ti, int qx, int qy) {
    if (FG8) return FG8[ti] >> (qy * 4 / TH * 8 + qx * 8 / TW) & 1;
    int b = (qy * 16 / TH) * 32 + qx * 32 / TW;
    return FGM && (FGM[(size_t)ti * 64 + (b >> 3)] >> (b & 7) & 1);
}
static void draw_tile_a(int ri, int ti) {
    tile_t *t = &T[ti];
    double dm = room_dim(ri);
    int water = is_water(ti);
    int top_known = t->rgb != 0x010001;   /* (its top: none of it in the room's picture, e.g. a hole: transparent) */
    double X = world_x(&R[ri], t->x), Y = world_y(&R[ri], t->y);
    double lift = t->z * TH / 2.0;
    int left = (int)floor(scr_x(ri, X, Y) - TW / 2.0 + 0.5), top = (int)floor(scr_y(ri, X, Y, lift) + 0.5), qx, qy, L = (int)(lift + 0.5);
    int dep = floor_dep(R[ri].floor, (int)(X + Y));
    if (left > W || top > H + L || left + TW < 0 || top + TH + L < 0) return;
    for (qx = 0; qx < TW; qx++) {   /* sides: the column under the top, down to the ground; from the game's picture as deep as the
        tile stands above its front neighbour on that side (isomap_export.py), below that the spec's shading */
        int qb = -1, k, right = qx >= TW / 2, d = right ? t->dr : t->dl, rows = d * TH;   /* (TH px per height step: 2 units x h / 2) */
        for (qy = TH - 1; qy >= 0; qy--) if (in_diamond(qx, qy, TW, TH)) { qb = qy; break; }
        if (qb < 0) qb = TH / 2 - 1;   /* (the edge column has no diamond pixel: as isomap_export.py; skipping it left a gap at every corner) */
        for (k = 1; k <= L && k - 1 < rows; k++) {   /* (below the shown steps: hidden by the neighbour, not drawn) */
            int x = left + qx, y = top + qb + k;
            u32 c;
            if (!side_pixel(ti, right, qx - (right ? TW / 2 : 0), k - 1, &c)) continue;
            if (dm < 1) c = pf_silhouette ? scale(PF_SIL, right ? 0.55 : 0.72) : scale(c, dm);   /* (Project-Friday: silhouette sides) */
            if (x >= 0 && y >= 0 && x < W && y < H) { IMG[y * W + x] = c; DEP[y * W + x] = water ? -1 : dep; FG[y * W + x] = 0; ZT[y * W + x] = (short)t->z; RID[y * W + x] = (short)ri; }
        }
    }
    for (qy = 0; qy < TH; qy++) for (qx = 0; qx < TW; qx++) {
        int x = left + qx, y = top + qy; u8 c[3];
        if (!top_known || x < 0 || y < 0 || x >= W || y >= H || !in_diamond(qx, qy, TW, TH)) continue;
        tex_pixel(ti, qx, qy, c);
        IMG[y * W + x] = dm < 1 ? (pf_silhouette ? PF_SIL : scale(RGB(c[0], c[1], c[2]), dm)) : RGB(c[0], c[1], c[2]); DEP[y * W + x] = water ? -1 : dep; ZT[y * W + x] = (short)t->z; RID[y * W + x] = (short)ri;   /* (Project-Friday: silhouette top) */
        FG[y * W + x] = !water && !(pf_silhouette && dm < 1) && fg_bit(ti, qx, qy);
    }
}

/* Mode B cells of one room: merged k x k on the world grid (spec: floor test, max height, average colour, vanish guard) */
typedef struct { int X, Y, n, nc, z, nl, nr; double r, g, b, lr, lg, lb, rr, rg, rb; } cell_t;
static cell_t *CELLS; static int NCELL, CAPCELL;
static void room_cells(int ri, int *first, int *count) {
    room_t *r = &R[ri];
    int i, j, start = NCELL;
    for (i = 0; i < r->nt; i++) {
        tile_t *t = &T[r->t0 + i];
        int X = cell_x(ri, t->x), Y = cell_y(ri, t->y);
        for (j = start; j < NCELL && (CELLS[j].X != X || CELLS[j].Y != Y); j++) {}
        if (j == NCELL) {
            if (NCELL == CAPCELL) { CAPCELL = CAPCELL ? 2 * CAPCELL : 4096; CELLS = realloc(CELLS, CAPCELL * sizeof *CELLS); }
            memset(&CELLS[NCELL], 0, sizeof *CELLS); CELLS[NCELL].X = X; CELLS[NCELL].Y = Y; CELLS[NCELL].z = -1; NCELL++;
        }
        CELLS[j].n++; if (t->z > CELLS[j].z) CELLS[j].z = t->z;
        if (t->rgb != 0x010001) { CELLS[j].r += t->rgb >> 16 & 255; CELLS[j].g += t->rgb >> 8 & 255; CELLS[j].b += t->rgb & 255; CELLS[j].nc++; }
        if (t->sl >= 0 && t->dl) { CELLS[j].lr += t->sl >> 16 & 255; CELLS[j].lg += t->sl >> 8 & 255; CELLS[j].lb += t->sl & 255; CELLS[j].nl++; }
        if (t->sr >= 0 && t->dr) { CELLS[j].rr += t->sr >> 16 & 255; CELLS[j].rg += t->sr >> 8 & 255; CELLS[j].rb += t->sr & 255; CELLS[j].nr++; }
    }
    *first = start; *count = NCELL - start;
}
static int cell_drawn(int ci, int first, int count) {
    int j, best = first;
    if (CELLS[ci].n >= FLOOR_SHARE * K * K) return 1;
    for (j = first; j < first + count; j++) { if (CELLS[j].n >= FLOOR_SHARE * K * K) return 0; if (CELLS[j].n > CELLS[best].n) best = j; }
    return ci == best;   /* (vanish guard) */
}
static void draw_brick(int ri, int ci) {
    cell_t *c = &CELLS[ci];
    if (!c->nc && !c->nl && !c->nr) return;   /* (nothing known: transparent) */
    u32 col = c->nc ? RGB((int)(c->r / c->nc), (int)(c->g / c->nc), (int)(c->b / c->nc)) : 0xFFFFFFFF;   /* (no top known: the top
        transparent, the known sides drawn, as Mode A does (a wall's tiles: the brick left out made a comb of every room's walls)) */
    int lift = (int)floor(c->z / (double)K + 0.5), bx, ty, y, dep = floor_dep(R[ri].floor, c->X + c->Y);
    if (lift < 1) lift = 1;
    bx = (int)floor(scr_x(ri, c->X, c->Y) + 0.5) - 1;
    ty = (int)floor(scr_y(ri, c->X, c->Y, 0) + 0.5) - lift;
    u32 sl = c->nl ? RGB((int)(c->lr / c->nl), (int)(c->lg / c->nl), (int)(c->lb / c->nl)) : c->nc ? scale(col, SIDE_LEFT) : 0xFFFFFFFF;   /* (the sides' colours
        from the game's picture, else the spec's shading: none known left them out, black stripes through every wall) */
    u32 sr = c->nr ? RGB((int)(c->rr / c->nr), (int)(c->rg / c->nr), (int)(c->rb / c->nr)) : c->nc ? scale(col, SIDE_RIGHT) : 0xFFFFFFFF;
    if (!c->nl && c->nr) sl = sr;   /* (one side known: both columns from it; a wall shows one side of its tiles, the other column
        left out made a comb of every wall at 4 x 2 and below) */
    if (!c->nr && c->nl) sr = sl;
    for (y = ty; y <= ty + 1 + lift; y++) {
        u32 l = y < ty + 2 ? col : sl, r_ = y < ty + 2 ? col : sr;
        if (y >= 0 && y < H) {
            if (bx >= 0 && bx < W && l != 0xFFFFFFFF) { IMG[y * W + bx] = l; DEP[y * W + bx] = dep; FG[y * W + bx] = 0; }
            if (bx + 1 >= 0 && bx + 1 < W && r_ != 0xFFFFFFFF) { IMG[y * W + bx + 1] = r_; DEP[y * W + bx + 1] = dep; FG[y * W + bx + 1] = 0; }
        }
    }
}

/* ---- marks (spec: Marked tiles; hooks, no data yet) ---- */
static void mark_num(const mark_t *mk, int x, int y, int h);
static void mark_a(const mark_t *mk, int ri) {
    int ti, qx, qy, w = TW, h = TH, trim = TW == 64 ? 2 : 1, x, y;
    tile_t *t = NULL;
    for (ti = R[ri].t0; ti < R[ri].t0 + R[ri].nt; ti++) if (T[ti].x == mk->x && T[ti].y == mk->y) t = &T[ti];
    if (!t) return;
    double X = world_x(&R[ri], t->x), Y = world_y(&R[ri], t->y);
    int dxy = (int)(X + Y);   /* (its depth: the cell's own diagonal, + 1 for each way it reaches into the cell in front, so the tiles
        it stands on or over never hide it (his bottom part was behind tiles between two different floor tiles)) */
    if (mk->sx > 0) { X += (mk->sx - 9) / 16.0; dxy += mk->sx > 9; }   /* (off the cell's middle) */
    if (mk->sy > 0) { Y += (mk->sy - 9) / 16.0; dxy += mk->sy > 9; }
    int nh = mk->hi > 1 ? mk->hi : 1;   /* (its height in tiles) */
    double zt = mk->zg > 0 ? (mk->zg - 1) / 8.0 : t->z;   /* (the tiles' z: 2 units a height step of 16) */
    { int zf; if (mk->zg <= 0 && zfix_get(R[ri].id, mk->x, mk->y, &zf)) zt = zf; }   /* (a height by hand: zfix, data/ap_locks.json
        exit_marks [x, y, z]; 192's exit on the map and minimap where F5 shows it) */
    int left = (int)floor(scr_x(ri, X, Y) - w / 2.0 + 0.5), top = (int)floor(scr_y(ri, X, Y, zt * h / 2.0 + nh * h) + 0.5);
    int bh = (nh + 1) * h, dep = floor_dep(R[ri].floor, dxy), front = zfix_front(R[ri].id, mk->x, mk->y);
    /* the box: top diamond lifted h px, sides fill h px below it: w wide, 2h tall. kind: 0 none, 1 top, 2 left, 3 right */
    static int kind[128 * 256];
    if (w * bh > 128 * 256) return;
    for (qy = 0; qy < bh; qy++) for (qx = 0; qx < w; qx++) {
        int k = 0;
        if (qy < h && in_diamond(qx, qy, w, h)) k = 1;
        else if (qy >= h / 2) { /* sides: below the top diamond's lower edge, down h px */
            int qb, inside = 0;
            for (qb = h - 1; qb >= 0; qb--) if (in_diamond(qx, qb, w, h)) break;
            if (qb >= 0 && qy > qb && qy <= qb + nh * h) inside = 1;
            if (inside) k = qx < w / 2 ? 2 : 3;
        }
        kind[qy * w + qx] = k;
    }
    for (qy = 0; qy < bh; qy++) for (qx = 0; qx < w; qx++) {
        int k = kind[qy * w + qx], rim = 0, crease = 0, d;
        if (!k) continue;
        for (d = 1; d <= trim; d++) {
            int nx[4] = { qx - d, qx + d, qx, qx }, ny[4] = { qy, qy, qy - d, qy + d }, j;
            for (j = 0; j < 4; j++) if (nx[j] < 0 || ny[j] < 0 || nx[j] >= w || ny[j] >= bh || !kind[ny[j] * w + nx[j]]) rim = 1;
        }
        if (k == 1 && qy + 1 < bh && kind[(qy + 1) * w + qx] >= 2) crease = 1;
        if (k == 2 && qx + 1 < w && kind[qy * w + qx + 1] == 3) crease = 1;
        x = left + qx; y = top + qy;
        if (x < 0 || y < 0 || x >= W || y >= H) continue;
        int hidden = !front && DEP[y * W + x] >= 0 && (DEP[y * W + x] >> 20) == (dep >> 20) && DEP[y * W + x] > dep;
        if (hidden) { if (rim) IMG[y * W + x] = mk->col; continue; }
        IMG[y * W + x] = rim ? toward_white(mk->col, 0.6) : crease ? scale(mk->col, 0.5) : mk->col;
    }
    for (qy = -1; qy <= bh; qy++) for (qx = -1; qx <= w; qx++) {   /* the 1 px dark edge, always drawn */
        int in = qx >= 0 && qy >= 0 && qx < w && qy < bh && kind[qy * w + qx], j;
        if (in) continue;
        int nx[4] = { qx - 1, qx + 1, qx, qx }, ny[4] = { qy, qy, qy - 1, qy + 1 }, near = 0;
        for (j = 0; j < 4; j++) if (nx[j] >= 0 && ny[j] >= 0 && nx[j] < w && ny[j] < bh && kind[ny[j] * w + nx[j]]) near = 1;
        if (near) put(left + qx, top + qy, C_BG);
    }
    mark_num(mk, left + w + 1, top, bh);
}
static void mark_b(const mark_t *mk, int ri) {   /* 4 x 2 only (k 1) */
    int ti, x, y;
    tile_t *t = NULL;
    for (ti = R[ri].t0; ti < R[ri].t0 + R[ri].nt; ti++) if (T[ti].x == mk->x && T[ti].y == mk->y) t = &T[ti];
    if (!t) return;
    int X = cell_x(ri, t->x), Y = cell_y(ri, t->y), lift = t->z < 1 ? 1 : t->z;
    int bx = (int)floor(scr_x(ri, X, Y) + 0.5) - 1, ty = (int)floor(scr_y(ri, X, Y, 0) + 0.5) - lift;
    for (y = ty - 3; y <= ty + 2; y++) for (x = bx - 2; x <= bx + 3; x++) put(x, y, C_BG);
    for (y = ty - 2; y <= ty + 1; y++) for (x = bx - 1; x <= bx + 2; x++) put(x, y, y == ty - 2 ? toward_white(mk->col, 0.6) : mk->col);
    mark_num(mk, bx + 4, ty - 3, 6);
}

static double room_lift_px(int ri) {
    int j, z = 0;
    for (j = R[ri].t0; j < R[ri].t0 + R[ri].nt; j++) if (T[j].z > z) z = T[j].z;
    return MODE_A ? z * TH * LSC / 2.0 : (z / (double)K < 1 ? 1 : z / (double)K);
}
static int is_line(int c) { return (C[c].mode == M_LINE || C[c].mode == M_BENT) && C[c].ra != C[c].rb && reach[room_ix[C[c].ra]] && reach[room_ix[C[c].rb]]; }

/* ---- long-distance connections (spec: brown arc, rings at the ends, over everything) ---- */
static void disc(double cx, double cy, double r, u32 col) {
    int x, y;
    for (y = (int)floor(cy - r); y <= (int)ceil(cy + r); y++) for (x = (int)floor(cx - r); x <= (int)ceil(cx + r); x++)
        if ((x + 0.5 - cx) * (x + 0.5 - cx) + (y + 0.5 - cy) * (y + 0.5 - cy) <= r * r) put(x, y, col);
}
static int median_z(int ri) {
    static int zs[8192]; int i, n = R[ri].nt < 8192 ? R[ri].nt : 8192;
    for (i = 0; i < n; i++) zs[i] = T[R[ri].t0 + i].z;
    for (i = 1; i < n; i++) { int v = zs[i], j = i - 1; while (j >= 0 && zs[j] > v) { zs[j + 1] = zs[j]; j--; } zs[j + 1] = v; }
    return n ? zs[n / 2] : 0;
}
static void room_centre(int ri, double *x, double *y) {
    double X = (G[ri].X0 + G[ri].X1) / 2, Y = (G[ri].Y0 + G[ri].Y1) / 2, z = median_z(ri);
    *x = scr_x(ri, X, Y); *y = scr_y(ri, X, Y, MODE_A ? z * TH * LSC / 2.0 : z / (double)K);
}
static void long_arc(int c) {
    int a = room_ix[C[c].ra], b = room_ix[C[c].rb], i;
    double ax, ay, bx, by, L, mx, my, cx, cy, px[60], py[60];
    if (!reach[a] && !reach[b]) return;   /* (unlocked: here, reached) */
    {   /* (each end on its warp tile, where drawn (its height toward -X, -Y, as a line's door): centred on the warp point;
           they were on the rooms' centres) */
        double X, Y, l;
        door_point(a, C[c].ax, C[c].ay, &X, &Y); l = tile_lift(a, C[c].ax, C[c].ay) / CH;
        ax = scr_x(a, X - l, Y - l); ay = scr_y(a, X - l, Y - l, 0);
        door_point(b, C[c].bx, C[c].by, &X, &Y); l = tile_lift(b, C[c].bx, C[c].by) / CH;
        bx = scr_x(b, X - l, Y - l); by = scr_y(b, X - l, Y - l, 0);
    }
    L = sqrt((bx - ax) * (bx - ax) + (by - ay) * (by - ay));
    mx = (ax + bx) / 2; my = (ay + by) / 2; cx = mx; cy = my - ARC_BOW * L;
    for (i = 0; i < 60; i++) {
        double t = i / 59.0, u = 1 - t;
        px[i] = u * u * ax + 2 * u * t * cx + t * t * bx; py[i] = u * u * ay + 2 * u * t * cy + t * t * by;
    }
    stroke(px, py, 60, M);
    double ad = line_shut(c) ? 1 : line_dim(c);
    u32 cl = scale(line_shut(c) ? C_RED : C_LONG, ad);
    stroke_ra = stroke_rb = -1; paint_stroke(line_shut(c) ? C_RED : C_LONG, 0, ad);
    for (i = 0; i < 2; i++) {
        double x = i ? bx : ax, y = i ? by : ay;
        if (LSC < 1) {   /* (the smallest sizes: the ring shrunk with the map, its line at least 1 px) */
            double r = (M + 3) * LSC < 2 ? 2 : (M + 3) * LSC;
            disc(x, y, r, C_BG); disc(x, y, r - 1, cl); if (r - 1 >= 2.5) disc(x, y, r - 2, C_BG);
        } else { disc(x, y, M + 3, C_BG); disc(x, y, M + 2, cl); disc(x, y, 2, C_BG); }
    }
}

/* ---- stairs (spec: yellow, m px, straight up / down to the same tile on the other floor) ---- */
static double tile_lift(int ri, int tx, int ty) {   /* (px: the top of that tile of the room, as drawn; drops and stairs
    start at the height of the tile) */
    int j, z = 0;
    if (!zfix_get(R[ri].id, tx, ty, &z))
        for (j = R[ri].t0; j < R[ri].t0 + R[ri].nt; j++) if (T[j].x == tx && T[j].y == ty) { z = T[j].z; break; }
    if (MODE_A) return z * TH * LSC / 2.0;
    int l = (int)floor(z / (double)K + 0.5);
    return l < 1 ? 1 : l;
}
#define DROP_EVEN 2   /* (a way down (drop, ladder) this many tiles or less off straight: its landing drawn straight under its top) */
static void stair_ends(int c, double *Xa, double *Ya, double *Xb, double *Yb) {   /* (the two ends' columns; a way down a little off
    straight (its rooms placed so other stairs are straight) lands straight under its top (a crooked
    stair line on 182 - 178: a drop's exit adjusts slightly to even that out)) */
    int a = room_ix[C[c].ra], b = room_ix[C[c].rb];
    door_point(a, C[c].ax, C[c].ay, Xa, Ya); door_point(b, C[c].bx, C[c].by, Xb, Yb);
    if ((C[c].kind == 2 || C[c].kind == 3) && R[a].floor != R[b].floor) {   /* (a drop or a ladder only; stairs keep their exits,
        a drop may move its exit) */
        double lim = MODE_A ? DROP_EVEN : ceil(DROP_EVEN / (double)K);
        if (fabs(*Xa - *Xb) <= lim && fabs(*Ya - *Yb) <= lim) {
            if (R[a].floor > R[b].floor) { *Xb = *Xa; *Yb = *Ya; } else { *Xa = *Xb; *Ya = *Yb; }
        }
    }
}
static u32 stair_col(int c) {   /* (the colour of a normal exit's line: drops on the map and
    the minimap, ladders and stairs too: green / red / white as all other lines; was C_STAIR yellow) */
    double d_;
    return line_col(c, &d_);
}
static void stair_line(int c) {
    int a = room_ix[C[c].ra], b = room_ix[C[c].rb];
    double X, Y, Xb, Yb, px[2], py[2], dim = 1;
    if (!reach[a] && !reach[b]) return;
    if (!(reach[a] && reach[b]) && imap_stub <= 0) dim = AWAY_DIM;
    if (line_shut(c)) dim = 1; else dim *= line_dim(c);
    double xy[2];
    stair_ends(c, &X, &Y, &Xb, &Yb);
    int sback = 0;   /* (a stub drawn from the line's second room) */
    if (imap_stub > 0) {   /* (the drawn room's end only, imap_stub tiles towards the other, at its height: drawn as from room a) */
        double Xe, Ye;
        if (!reach[a]) { double t; int ti; t = X; X = Xb; Xb = t; t = Y; Y = Yb; Yb = t; ti = a; a = b; b = ti; sback = 1; }
        stub_cut(&X, &Y, Xb, Yb, &Xe, &Ye); Xb = Xe; Yb = Ye;
        px[0] = scr_x(a, X, Y); py[0] = scr_y(a, X, Y, tile_lift(a, a == room_ix[C[c].ra] ? C[c].ax : C[c].bx, a == room_ix[C[c].ra] ? C[c].ay : C[c].by));
        px[1] = scr_x(a, Xb, Yb); py[1] = py[0] + (scr_y(a, Xb, Yb, 0) - scr_y(a, X, Y, 0));
        xy[0] = X + Y; xy[1] = Xb + Yb;
        if (R[b].floor < R[a].floor) {   /* (a way down out of the room (drop, ladder, stairs): straight down the screen, under the room's
            tiles, to the room's lower edge at that column, 1 tile past it: on the minimap the line goes all the way to the
            edge of the current room's border; every way down, not only drops) */
            double yb = py[0] + imap_stub * CH;
            int ti;
            for (ti = R[a].t0; ti < R[a].t0 + R[a].nt; ti++) {
                double Xt = world_x(&R[a], T[ti].x), Yt = world_y(&R[a], T[ti].y), xt = scr_x(a, Xt, Yt), bt = scr_y(a, Xt, Yt, 0) + TH;
                if (fabs(xt - px[0]) <= TW / 2.0 && bt + CH > yb) yb = bt + CH;
            }
            if (yb < H + 2 * CH) yb = H + 2 * CH;   /* (and on out of the minimap's box) */
            px[1] = px[0]; py[1] = yb;
            xy[1] = xy[0] + (py[1] - py[0]) * 2 / CH;
        }
        else if (R[b].floor > R[a].floor) {   /* (a way up out of the room: straight up the screen, over the room's tiles, to the room's
            upper edge at that column (the tiles' tops at their heights), 1 tile past it, and on out of the minimap's box) */
            double yt = py[0] - imap_stub * CH;
            int ti;
            for (ti = R[a].t0; ti < R[a].t0 + R[a].nt; ti++) {
                double Xt = world_x(&R[a], T[ti].x), Yt = world_y(&R[a], T[ti].y), xt = scr_x(a, Xt, Yt),
                       tt = scr_y(a, Xt, Yt, tile_lift(a, T[ti].x, T[ti].y));
                if (fabs(xt - px[0]) <= TW / 2.0 && tt - CH < yt) yt = tt - CH;
            }
            if (yt > -2 * CH) yt = -2 * CH;
            px[1] = px[0]; py[1] = yt;
            xy[1] = xy[0];
        }
        stroke_xy = xy; stroke_ra = a; stroke_rb = a; stroke_under = C[c].kind == 2 || C[c].kind == 3;
        if (R[b].floor > R[a].floor) { stroke_xy = NULL; stroke_under = 0; }   /* (a way up out of the room: over the room's tiles, never
            behind them) */
        stroke_f0 = stroke_f1 = R[a].floor;
        stroke(px, py, 2, M);
        stub_n = 0;
        if (ps_on && (imap_stub_plain || ps_new)) paint_stroke(ps_red ? C_RED : ps_new ? C_UNSEEN : stair_col(c), 0, ps_dim);   /* (a portal's end, no hints: red or its own colour) */
        else if (ps_on) {   /* (a portal's end: its colour and count) */
            stub_n = ps_n;
            paint_stroke(ps_red ? C_RED : ps_g ? C_GREEN : ps_b ? C_BLUE : stair_col(c), 0, ps_dim);
        } else paint_stroke(line_shut(c) || !(line_ways(c) & (sback ? 2 : 1)) ? C_RED : stub_col(c, stair_col(c)), 0, dim);
        { stroke(px, py, 2, M + 2); stroke_outline = 1; paint_stroke(RGB(0, 0, 0), 0, 1); stroke_outline = 0; }
        stroke_xy = NULL; stroke_under = 0;
        if (ps_on ? ps_n > 0 && !ps_new && !imap_stub_plain : !line_shut(c)) stub_num(px[0], py[0]);
        return;
    }
    px[0] = scr_x(a, X, Y); py[0] = scr_y(a, X, Y, tile_lift(a, C[c].ax, C[c].ay));
    /* (depth: its column's x + y, the door tile's height added back; a floor group's stacking shift is a floor lower, not nearer:
       left out (804 - 803's lines went in front of 424)) */
    xy[0] = X + Y;   /* (the door's column: unlike a floor line's points not moved by its height, so nothing added back (179's
        lines down were not see-through for their first parts)) */
    X = Xb; Y = Yb; px[1] = scr_x(b, X, Y); py[1] = scr_y(b, X, Y, tile_lift(b, C[c].bx, C[c].by));
    xy[1] = X + Y;
    stroke_xy = xy; stroke_ra = a; stroke_rb = b; stroke_under = C[c].kind == 2 || C[c].kind == 3;
    stroke_ends = 1; stroke_xya = xy[0]; stroke_xyb = xy[1];
    stroke_f0 = R[a].floor < R[b].floor ? R[a].floor : R[b].floor; stroke_f1 = R[a].floor + R[b].floor - stroke_f0;
    stroke(px, py, 2, M);
    stroke_red = line_shut(c) ? 0 : ways_red(line_ways(c));
    paint_stroke(line_shut(c) ? C_RED : stair_col(c), 0, dim);
    stroke_red = 0;
    { stroke(px, py, 2, M + 2); stroke_outline = 1; paint_stroke(RGB(0, 0, 0), 0, 1); stroke_outline = 0; }   /* (its 1 px
        black ring where see-through) */
    stroke_xy = NULL; stroke_under = 0; stroke_ends = 0;
}

/* ---- small font for -ids (3 x 5) ---- */
static const char *GL[10] = { "### #.# #.# #.# ###", ".#. ##. .#. .#. ###", "##. ..# .#. #.. ###", "##. ..# .#. ..# ##.", "#.# #.# ### ..# ..#",
                              "### #.. ##. ..# ##.", ".## #.. ### #.# ###", "### ..# .#. .#. .#.", "### #.# ### #.# ###", "### #.# ### ..# ##." };
static const char *GL_F = "### #.. ##. #.. #..", *GL_PLUS = "... .#. ### .#. ...", *GL_MINUS = "... ... ### ... ...";
static const char *GL_N = "#.# ### ### ### #.#", *GL_E = "### #.. ##. #.. ###", *GL_S = ".## #.. .#. ..# ##.", *GL_W = "#.# #.# ### ### #.#";
static double TS = 2.5;   /* (text scale: each font pixel TS x TS: text at 250 % size) */
static void text_s(int x, int y, const char *s, u32 col) {   /* (3 x 5 digits, F, +, -; outlined in black) */
    int n = (int)strlen(s), i, gx, gy, pass, ow = (int)ceil(TS / 2);
    for (pass = 0; pass < 2; pass++) for (i = 0; i < n; i++) for (gy = 0; gy < 5; gy++) for (gx = 0; gx < 3; gx++) {
        const char *g = s[i] == 'F' ? GL_F : s[i] == '+' ? GL_PLUS : s[i] == '-' ? GL_MINUS : s[i] == 'N' ? GL_N : s[i] == 'E' ? GL_E : s[i] == 'S' ? GL_S : s[i] == 'W' ? GL_W : GL[s[i] - '0'];
        if (g[gy * 4 + gx] != '#') continue;
        int px0 = x + (int)((i * 4 + gx) * TS), py0 = y + (int)(gy * TS), px1 = x + (int)((i * 4 + gx + 1) * TS), py1 = y + (int)((gy + 1) * TS), a, b;
        if (!pass) { for (b = py0 - ow; b < py1 + ow; b++) for (a = px0 - ow; a < px1 + ow; a++) put(a, b, 0); }
        else for (b = py0; b < py1; b++) for (a = px0; a < px1; a++) put(a, b, col);
    }
}
static void mark_num(const mark_t *mk, int x, int y, int h) {   /* its number (mk->num - 1) right of the box, its middle at the box's
    middle; white digits outlined in black, at least 2 px a font pixel, larger with the box) */
    char s[12]; double ts = TS, k = h / 7.0;
    if (mk->num <= 0) return;
    snprintf(s, sizeof s, "%d", mk->num - 1);
    TS = k < 2 ? 2 : k > 4 ? 4 : k;
    text_s(x + (int)ceil(TS / 2), y + h / 2 - (int)(2.5 * TS), s, RGB(255, 255, 255));
    TS = ts;
}
static u32 floor_col(int f) {   /* (the old map's floor text colours, draw7.py FCOL: 0 white, 1 yellow, 2 orange, 3 red, 4+ dark red,
    -1 green, -2 light blue, -3 and below dark blue) */
    switch (f) {
    case 0: return RGB(255, 255, 255); case 1: return RGB(255, 230, 0); case 2: return RGB(255, 140, 0); case 3: return RGB(235, 40, 40);
    case -1: return RGB(60, 200, 60); case -2: return RGB(120, 200, 255);
    default: return f > 0 ? RGB(150, 0, 0) : RGB(40, 60, 200);
    }
}
static void text(int x, int y, int ri) {   /* (the room id, its floor on a line below, in the floors' colours of
    the old version) */
    char s[16], f[16];
    int n = sprintf(s, "%d", R[ri].id >= 2048 ? R[ri].id - 2048 : R[ri].id), m = R[ri].floor ? sprintf(f, "F%+d", R[ri].floor) : sprintf(f, "F0");   /* (a split room's piece, 2048 + room: its room's id; isomap_export.py PIECE) */
    x -= (int)(2 * n * TS); y -= (int)(8 * TS);   /* (x, y: the room's top corner; the id centred over it, the floor below) */
    text_s(x, y, s, RGB(255, 255, 255));
    text_s(x + (int)(2 * (n - m) * TS), y + (int)(7 * TS), f, floor_col(R[ri].floor));
}

/* ---- compass (top right of every renderer's picture, so directions can be named the same way): along the map's axes, N = -y (up-right on the picture), E = +x (down-right), S = +y (down-left), W = -x (up-left) ---- */
static void compass(void) {
    static const int dir[4][2] = { { 2, -1 }, { 2, 1 }, { -2, 1 }, { -2, -1 } };   /* (N E S W: the iso axes, 2:1) */
    static const char *lab[4] = { "N", "E", "S", "W" };
    int bw = (int)(64 * TS), bh = (int)(40 * TS), x0 = W - bw - 8, y0 = 8, cx = x0 + bw / 2, cy = y0 + bh / 2, i, a, b, t, L = (int)(16 * TS);
    if (x0 < 0) return;
    for (b = y0; b < y0 + bh; b++) for (a = x0; a < x0 + bw; a++) put(a, b, (a < x0 + 2 || a >= x0 + bw - 2 || b < y0 + 2 || b >= y0 + bh - 2) ? RGB(110, 110, 110) : RGB(0, 0, 0));
    for (i = 0; i < 4; i++) {
        double ux = dir[i][0] / sqrt(5.0), uy = dir[i][1] / sqrt(5.0);
        u32 col = i == 0 ? RGB(235, 60, 60) : RGB(220, 220, 220);   /* (N red) */
        for (t = 0; t < L; t++) for (b = -1; b <= 1; b++) for (a = -1; a <= 1; a++) put(cx + (int)(ux * t) + a, cy + (int)(uy * t) + b, col);
        text_s(cx + (int)(ux * (L + 4 * TS)) - (int)(1.5 * TS), cy + (int)(uy * (L + 4 * TS)) - (int)(2.5 * TS), lab[i], col);
    }
}


/* ---- the map's data: the layout's scene, the packed game map ---- */
static int imap_fail(const char *what) { fprintf(stderr, "isomap: %s\n", what); return 1; }

/* the layout's scene (layout.scene.txt) and the export's tile pictures (tiles.bin, sides.bin and fg.bin next to it) -> 0 ok */
static int imap_read_scene(const char *scene, const char *tiles) {
    FILE *f;
    int i, j;
    char tag[4];
    f = fopen(scene, "r");
    if (!f || fscanf(f, "%3s %d %d", tag, &NR, &NC) != 3) return imap_fail("bad scene");
    R = calloc(NR, sizeof *R); C = calloc(NC, sizeof *C); T = NULL; zfix_n = 0;
    for (i = 0; i < NR; i++) {
        room_t *r = &R[i];
        if (fscanf(f, "%3s %d %d %d %d %d %d %d %d %d %d %d %d %d %d", tag, &r->id, &r->floor, &r->px, &r->py, &r->gx, &r->gy, &r->x0, &r->y0, &r->x1, &r->y1, &r->nt, &r->t0, &r->cl, &r->ramp) != 15) return imap_fail("bad scene: room");
        room_ix[r->id] = i;
        if (r->t0 + r->nt > NT) { int o = NT; NT = r->t0 + r->nt; T = realloc(T, NT * sizeof *T); memset(T + o, 0, (NT - o) * sizeof *T); }   /* (T by
            the tile's index in tiles.bin: a capped scene has gaps) */
        for (j = 0; j < r->nt; j++) { tile_t *t = &T[r->t0 + j]; if (fscanf(f, "%3s %d %d %d %u %d %d %d %d %zu", tag, &t->x, &t->y, &t->z, &t->rgb, &t->dl, &t->dr, &t->sl, &t->sr, &t->so) != 10) return imap_fail("bad scene: tile"); }
    }
    for (i = 0; i < NC; i++) {
        conn_t *c = &C[i];
        if (fscanf(f, "%3s %d %d %d %d %d %d %d %d %d %d %d", tag, &c->kind, &c->mode, &c->axis, &c->ra, &c->ax, &c->ay, &c->rb, &c->bx, &c->by, &c->oneway, &c->mid) != 12) return imap_fail("bad scene: connection");
    }
    {   /* (optional, after the lines: J jogs, Z heights, P layers; G (an old layout's floor-group shift, always 0 since 2026-11-24): skipped) */
        int g, t, u;
        while (fscanf(f, "%3s %d %d", tag, &g, &t) == 3) {
            if (tag[0] == 'J') {   /* (J conn mid2 row: a line with two jogs) */
                if (fscanf(f, "%d", &u) != 1) break;
                if (g >= 0 && g < NC) { C[g].jog2 = 1; C[g].mid2 = t; C[g].row = u; }
            } else if (tag[0] == 'Z') {   /* (Z room x y z: a cell's height by hand, zfix) */
                int zy, zz;
                if (fscanf(f, "%d %d", &zy, &zz) != 2) break;
                if (zfix_n < 64) { zfix[zfix_n][0] = g; zfix[zfix_n][1] = t; zfix[zfix_n][2] = zy; zfix[zfix_n][3] = zz; zfix_n++; }
            } else if (tag[0] == 'P' && g >= 0 && g < 4096) room_layer[g] = t;
        }
    }
    fclose(f);
    {   /* tiles.bin */
        FILE *p = fopen(tiles, "rb");
        PIX = malloc((size_t)NT * 32 * 16 * 3);   /* (up to the last tile the scene uses) */
        if (!p || fread(PIX, 32 * 16 * 3, NT, p) != (size_t)NT) return imap_fail("bad tiles.bin");
        fclose(p);
        size_t n; char sp[1024]; int L = (int)strlen(tiles);
        snprintf(sp, sizeof sp, "%.*ssides.bin", L - (int)strlen("tiles.bin"), tiles);   /* (next to tiles.bin; the whole file: the
            scene gives each tile's offset in it) */
        p = fopen(sp, "rb");
        if (!p) return imap_fail("no sides.bin");
        fseek(p, 0, SEEK_END); n = (size_t)ftell(p); fseek(p, 0, SEEK_SET);
        SIDE = malloc(n + 1);
        if (fread(SIDE, 1, n, p) != n) return imap_fail("bad sides.bin");
        fclose(p);
        snprintf(sp, sizeof sp, "%.*sfg.bin", L - (int)strlen("tiles.bin"), tiles);   /* (optional: without it no scenery mask) */
        p = fopen(sp, "rb");
        if (p) {
            FGM = calloc((size_t)NT, 64);
            if (fread(FGM, 64, NT, p) != (size_t)NT) { fprintf(stderr, "short %s: no scenery mask\n", sp); free(FGM); FGM = NULL; }
            fclose(p);
        }
    }
    return 0;
}

/* The packed game map, split in two (so the normal map layout can also be kept in saves), little endian:
   map.bin, the pictures (the same for every layout): "TMAP", version, NR, NT, then NR rooms (3 ints: id nt t0), NT tiles (x y z rgb
   dl dr sl sr: 8 ints, then 1 byte blocked), then per tile: its 8 x 4 top (96 bytes), its scenery bits (4 bytes), its sides at 8 x 4
   (4 x 4 x (dl + dr) x 4 bytes); then the full pictures (see imap_pack). Made from the scene by imap_pack, read by imap_load.
   layout.map / Seeds/<seed>.map, a layout (src/map/isomap_seed.py write_layout, from the scene): "TMAL", version 1, NR, NC, 0, NR rooms
   (14 ints: id floor px py gx gy x0 y0 x1 y1 nt t0 cl ramp), NC connections (14 ints: kind mode axis ra ax ay rb bx by oneway mid jog2
   mid2 row), the stacking shifts (count, then group t pairs). Read by imap_load_layout (each room's id, nt, t0 as map.bin's). */
#define IMAP_VERSION 3   /* (2: the full pictures added; 3: the layout in its own file) */
static void put32(FILE *f, int v) { u8 b[4] = { (u8)v, (u8)(v >> 8), (u8)(v >> 16), (u8)(v >> 24) }; fwrite(b, 1, 4, f); }
static int imap_pack(const char *path) {   /* (after imap_read_scene) -> 0 ok */
    FILE *f = fopen(path, "wb");
    int i, j, sTW = TW, sTH = TH, qx, qy, right, nq, nr;
    if (!f) return imap_fail("cannot write the packed map");
    fwrite("TMAP", 1, 4, f); put32(f, IMAP_VERSION); put32(f, NR); put32(f, NT);
    for (i = 0; i < NR; i++) { put32(f, R[i].id); put32(f, R[i].nt); put32(f, R[i].t0); }
    for (i = 0; i < NT; i++) {
        tile_t *t = &T[i]; int v[8] = { t->x, t->y, t->z, (int)t->rgb, t->dl, t->dr, t->sl, t->sr };
        for (j = 0; j < 8; j++) put32(f, v[j]);
        fputc(blocked_blue(i, 0), f);
    }
    TW = 8; TH = 4;   /* (the pictures as drawn at 8 x 4: the same functions the drawing uses) */
    for (i = 0; i < NT; i++) {
        u8 top[96]; u32 fg = 0;
        for (qy = 0; qy < 4; qy++) for (qx = 0; qx < 8; qx++) {
            tex_pixel(i, qx, qy, top + (qy * 8 + qx) * 3);
            if (FGM && fg_bit(i, qx, qy)) fg |= 1u << (qy * 8 + qx);
        }
        fwrite(top, 1, 96, f); put32(f, (int)fg);
        for (right = 0; right < 2; right++) {
            int d = right ? T[i].dr : T[i].dl;
            for (nq = 0; nq < 4; nq++) for (nr = 0; nr < 4 * d; nr++) {
                u32 c; u8 b[4] = { 0, 0, 0, 0 };
                if (SIDE && side_pixel(i, right, nq, nr, &c)) { b[0] = (u8)(c >> 16); b[1] = (u8)(c >> 8); b[2] = (u8)c; b[3] = 1; }
                fwrite(b, 1, 4, f);
            }
        }
    }
    {   /* version 2: the full pictures, each distinct one once (55,856 tops of 322,348 tiles, 18,358 side halves), as 16-bit indices
           into one palette of every colour: ncol, ncol colours, npics, npics x 512 indices, per tile its top (u32, none IMAP_NONE),
           nhalves, per half its pixel count and indices, per tile its two side halves (u32) */
        u32 PS = 1u << 22, *pk = calloc(PS, sizeof *pk), *pv = calloc(PS, sizeof *pv), ncol = 0, *pal = malloc(65536 * sizeof *pal);
        u32 HS = 1u << 20, *hk = malloc(HS * sizeof *hk), *hv = malloc(HS * sizeof *hv), npic = 0, nh = 0, k;
        unsigned short *pics = malloc((size_t)NT * 512 * 2), *half = malloc(16 * 16 * 64 * 2);
        u32 *topi = malloc((size_t)NT * 4), *sidi = malloc((size_t)NT * 8), *hoff = malloc((size_t)NT * 2 * 4 + 4), *hlen = malloc((size_t)NT * 2 * 4 + 4);
        unsigned short *sides = malloc(1);
        size_t sn = 0, scap = 0;
        int bad = 0;
        memset(hk, 0xff, HS * sizeof *hk);
#define COLIX(c, out) do { u32 c_ = (c) + 1, h_ = (c_ * 2654435761u) & (PS - 1); while (pk[h_] && pk[h_] != c_) h_ = (h_ + 1) & (PS - 1); \
        if (!pk[h_]) { if (ncol == 65536) { bad = 1; out = 0; break; } pk[h_] = c_; pv[h_] = ncol; pal[ncol++] = (c); } out = (unsigned short)pv[h_]; } while (0)
        for (i = 0; i < NT; i++) {   /* tops */
            unsigned short *dst = pics + (size_t)npic * 512; u32 hsh = 2166136261u; int x;
            for (x = 0; x < 512; x++) { const u8 *q = PIX + ((size_t)i * 512 + x) * 3; unsigned short ix; COLIX(RGB(q[0], q[1], q[2]), ix); dst[x] = ix; hsh = (hsh ^ ix) * 16777619u; }
            if (hsh == IMAP_NONE) hsh = 0;
            k = hsh & (HS - 1);
            while (hk[k] != IMAP_NONE && memcmp(pics + (size_t)hv[k] * 512, dst, 1024)) k = (k + 1) & (HS - 1);
            if (hk[k] == IMAP_NONE) { hk[k] = hsh; hv[k] = npic++; }
            topi[i] = hv[k];
        }
        memset(hk, 0xff, HS * sizeof *hk);
        for (i = 0; i < NT; i++) for (right = 0; right < 2; right++) {   /* side halves */
            int d = right ? T[i].dr : T[i].dl, n = 16 * 16 * d, x;
            u32 hsh = 2166136261u;
            if (!d) { sidi[(size_t)i * 2 + right] = IMAP_NONE; continue; }
            for (x = 0; x < n; x++) { const u8 *q = SIDE + T[i].so + (right ? (size_t)16 * 16 * T[i].dl * 3 : 0) + (size_t)x * 3; unsigned short ix; COLIX(RGB(q[0], q[1], q[2]), ix); half[x] = ix; hsh = (hsh ^ ix) * 16777619u; }
            hsh = (hsh ^ (u32)n) * 16777619u;
            if (hsh == IMAP_NONE) hsh = 0;
            k = hsh & (HS - 1);
            while (hk[k] != IMAP_NONE && (hlen[hv[k]] != (u32)n || memcmp(sides + hoff[hv[k]], half, (size_t)n * 2))) k = (k + 1) & (HS - 1);
            if (hk[k] == IMAP_NONE) {
                if (sn + n > scap) { scap = (sn + n) * 2; sides = realloc(sides, scap * 2); }
                memcpy(sides + sn, half, (size_t)n * 2); hk[k] = hsh; hv[k] = nh; hoff[nh] = (u32)sn; hlen[nh] = (u32)n; nh++; sn += n;
            }
            sidi[(size_t)i * 2 + right] = hv[k];
        }
#undef COLIX
        if (bad) { fclose(f); return imap_fail("more than 65536 colours"); }
        put32(f, (int)ncol); for (k = 0; k < ncol; k++) put32(f, (int)pal[k]);
        put32(f, (int)npic); fwrite(pics, 2, (size_t)npic * 512, f);
        for (i = 0; i < NT; i++) put32(f, (int)topi[i]);
        put32(f, (int)nh); for (k = 0; k < nh; k++) { put32(f, (int)hlen[k]); fwrite(sides + hoff[k], 2, hlen[k], f); }
        for (i = 0; i < 2 * NT; i++) put32(f, (int)sidi[i]);
        fprintf(stderr, "packed: %u colours, %u distinct tops, %u distinct side halves\n", ncol, npic, nh);
        free(pk); free(pv); free(pal); free(hk); free(hv); free(pics); free(half); free(topi); free(sidi); free(hoff); free(hlen); free(sides);
    }
    TW = sTW; TH = sTH;
    if (fclose(f)) return imap_fail("cannot write the packed map");
    return 0;
}
static int get32(const u8 **p) { const u8 *q = *p; *p += 4; return (int)((u32)q[0] | (u32)q[1] << 8 | (u32)q[2] << 16 | (u32)q[3] << 24); }
static int imap_load(const char *path) {   /* the packed game map -> 0 ok */
    FILE *f = fopen(path, "rb");
    size_t n, so = 0;
    u8 *buf; const u8 *p, *end;
    int i;
    if (!f) return imap_fail("no packed map");
    fseek(f, 0, SEEK_END); n = (size_t)ftell(f); fseek(f, 0, SEEK_SET);
    buf = malloc(n);
    if (!buf || fread(buf, 1, n, f) != n) { fclose(f); free(buf); return imap_fail("cannot read the packed map"); }
    fclose(f);
    p = buf; end = buf + n;
    if (n < 20 || memcmp(p, "TMAP", 4)) { free(buf); return imap_fail("not a packed map"); }
    p += 4;
    if (get32(&p) != IMAP_VERSION) { free(buf); return imap_fail("packed map of another version"); }
    NR = get32(&p); NT = get32(&p); NC = 0;
    R = calloc(NR, sizeof *R); C = calloc(1, sizeof *C); T = calloc(NT + 1, sizeof *T); BLK = calloc(NT + 1, 1);
    for (i = 0; i < NR; i++) {   /* (the rooms' tiles; where each room stands: the layout, imap_load_layout) */
        room_t *r = &R[i];
        r->id = get32(&p); r->nt = get32(&p); r->t0 = get32(&p);
        if (r->id >= 0 && r->id < 4096) room_ix[r->id] = i;
    }
    for (i = 0; i < NT; i++) {
        tile_t *t = &T[i];
        t->x = get32(&p); t->y = get32(&p); t->z = get32(&p); t->rgb = (u32)get32(&p);
        t->dl = get32(&p); t->dr = get32(&p); t->sl = get32(&p); t->sr = get32(&p);
        BLK[i] = *p++;
    }
    P8 = malloc((size_t)NT * 96 + 1); FG8 = malloc((size_t)NT * 4 + 4); S8O = malloc((size_t)(NT + 1) * sizeof *S8O);
    for (i = 0; i < NT; i++) so += (size_t)16 * (T[i].dl + T[i].dr) * 4;
    S8 = malloc(so + 1); so = 0;
    for (i = 0; i < NT; i++) {
        size_t ns = (size_t)16 * (T[i].dl + T[i].dr) * 4;
        if (p + 100 + ns > end) { free(buf); return imap_fail("short packed map"); }
        memcpy(P8 + (size_t)i * 96, p, 96); p += 96;
        FG8[i] = (u32)get32(&p);
        S8O[i] = so; memcpy(S8 + so, p, ns); p += ns; so += ns;
    }
    {   /* version 2: the full pictures (imap_pack) */
        u32 n_, k;
        size_t tot = 0;
#define NEED(b) if (p + (b) > end) { free(buf); return imap_fail("short packed map"); }
        NEED(4); n_ = (u32)get32(&p); NEED((size_t)n_ * 4);
        PAL = malloc((size_t)n_ * 4 + 4); for (k = 0; k < n_; k++) PAL[k] = (u32)get32(&p);
        NEED(4); n_ = (u32)get32(&p); NEED((size_t)n_ * 1024);
        PICS = malloc((size_t)n_ * 1024 + 2); memcpy(PICS, p, (size_t)n_ * 1024); p += (size_t)n_ * 1024;
        NEED((size_t)NT * 4); TOPI = malloc((size_t)NT * 4 + 4); for (i = 0; i < NT; i++) TOPI[i] = (u32)get32(&p);
        NEED(4); n_ = (u32)get32(&p);
        {   /* (the halves: their offsets, then one block) */
            const u8 *p0 = p;
            SIDO = malloc(((size_t)n_ + 1) * sizeof *SIDO);
            for (k = 0; k < n_; k++) { u32 len; NEED(4); len = (u32)get32(&p); NEED((size_t)len * 2); SIDO[k] = tot; tot += len; p += (size_t)len * 2; }
            SIDS = malloc(tot * 2 + 2); p = p0;
            for (k = 0; k < n_; k++) { u32 len = (u32)get32(&p); memcpy(SIDS + SIDO[k], p, (size_t)len * 2); p += (size_t)len * 2; }
        }
        NEED((size_t)NT * 8); SIDI = malloc((size_t)NT * 8 + 8); for (i = 0; i < 2 * NT; i++) SIDI[i] = (u32)get32(&p);
#undef NEED
    }
    free(buf);
    return 0;
}

static int imap_load_layout_(const char *path, int apply) {   /* (apply 0: only whether it fits map.bin) -> 0 ok (else the layout stays as it was) */
    FILE *f; size_t n; u8 *buf; const u8 *p, *end; int i, j, nr, nc, ng; room_t *r2; conn_t *c2;
    if (!R || !NR) return imap_fail("no packed map loaded");
    if (!(f = fopen(path, "rb"))) return imap_fail("no layout file");
    fseek(f, 0, SEEK_END); n = (size_t)ftell(f); fseek(f, 0, SEEK_SET);
    buf = malloc(n + 1);
    if (!buf || fread(buf, 1, n, f) != n) { fclose(f); free(buf); return imap_fail("cannot read the layout"); }
    fclose(f);
    p = buf; end = buf + n;
#define LNEED(b) if (p + (b) > end) { free(buf); return imap_fail("short layout"); }
    LNEED(20);
    if (memcmp(p, "TMAL", 4)) { free(buf); return imap_fail("not a layout"); }
    p += 4;
    if (get32(&p) != 1) { free(buf); return imap_fail("layout of another version"); }
    nr = get32(&p); nc = get32(&p); (void)get32(&p);
    if (nr != NR || nc < 0 || nc > 100000) { free(buf); return imap_fail("layout of another map"); }
    LNEED((size_t)nr * 56 + (size_t)nc * 56 + 4);
    r2 = malloc((size_t)nr * sizeof *R); c2 = calloc((size_t)nc + 1, sizeof *C);
    for (i = 0; i < nr; i++) {
        room_t *r = &r2[i]; int *v[14] = { &r->id, &r->floor, &r->px, &r->py, &r->gx, &r->gy, &r->x0, &r->y0, &r->x1, &r->y1, &r->nt, &r->t0, &r->cl, &r->ramp };
        for (j = 0; j < 14; j++) *v[j] = get32(&p);
        if (r->id != R[i].id || r->nt != R[i].nt || r->t0 != R[i].t0) { free(r2); free(c2); free(buf); return imap_fail("layout of another map"); }
    }
    for (i = 0; i < nc; i++) {
        conn_t *c = &c2[i]; int *v[14] = { &c->kind, &c->mode, &c->axis, &c->ra, &c->ax, &c->ay, &c->rb, &c->bx, &c->by, &c->oneway, &c->mid, &c->jog2, &c->mid2, &c->row };
        for (j = 0; j < 14; j++) *v[j] = get32(&p);
    }
    ng = get32(&p);
    LNEED((size_t)(ng > 0 ? ng : 0) * 8);
#undef LNEED
    if (!apply) { free(r2); free(c2); free(buf); return 0; }
    memcpy(R, r2, (size_t)nr * sizeof *R); free(r2);
    free(C); C = c2; NC = nc;
    p += (size_t)(ng > 0 ? ng : 0) * 8;   /* (an old layout's floor-group shifts: always 0 since 2026-11-24, skipped) */
    zfix_n = 0;
    if (p + 4 <= end) {   /* (optional, last: the cells' heights by hand, count then room x y z; zfix) */
        int nz = get32(&p);
        for (i = 0; i < nz && p + 16 <= end; i++) {
            int v0 = get32(&p), v1 = get32(&p), v2 = get32(&p), v3 = get32(&p);
            if (zfix_n < 64) { zfix[zfix_n][0] = v0; zfix[zfix_n][1] = v1; zfix[zfix_n][2] = v2; zfix[zfix_n][3] = v3; zfix_n++; }
        }
    }
    memset(room_layer, 0, sizeof room_layer);
    if (p + 4 <= end) {   /* (optional: rooms drawn above the others of their floor, count then room layer; room_layer) */
        int np = get32(&p);
        for (i = 0; i < np && p + 8 <= end; i++) { int g = get32(&p), t = get32(&p); if (g >= 0 && g < 4096) room_layer[g] = t; }
    }
    free(imap_on); imap_on = NULL;
    if (p + 4 <= end) {   /* (optional: the rooms on this map, count then ids; 0: all) */
        int no = get32(&p);
        if (no > 0) {
            imap_on = calloc(NR ? NR : 1, 1);
            for (i = 0; i < no && p + 4 <= end; i++) { int id = get32(&p); if (id >= 0 && id < 4096 && R[room_ix[id]].id == id) imap_on[room_ix[id]] = 1; }
        }
    }
    free(buf);
    return 0;
}
static void imap_drop_bake(void);
static int imap_load_layout(const char *path) { imap_drop_bake(); return imap_load_layout_(path, 1); }   /* a layout over map.bin's rooms (call imap_prepare after it) -> 0 ok */
static int imap_layout_fits(const char *path) { return !imap_load_layout_(path, 0); }   /* 1 = a layout file of map.bin's rooms */

/* ---- on screen ---- */
static const char *SIZES[9] = { "64x32", "32x16", "16x8", "8x4", "4x2", "2x1", "1x1/2", "1/2x1/4", "1/4x1/8" };
static int imap_compass = 0;   /* (the game: 0; the test pictures too: no compass on any map) */
static int IMAP_W, IMAP_H;        /* the whole picture (every reached room), px */
static item_t *ITS; static int NIT, *ITF;   /* the drawing order (imap_render): items, each floor's first */
static double IMAP_OX, IMAP_OY;   /* its OX, OY */
static double *RBB; static u8 *RVIS;   /* (each room's box on the picture as drawn (OX = OY = 0), px; per draw: on the window) */
static int imap_ss = 1;           /* (drawn at ss times the size, then shrunk: the game's three smallest sizes) */
static double IMAP_BOX, IMAP_BOY; /* (OX, OY as drawn, before the shrink) */
static int imap_prepare(int size, int current) {   /* -> 0 ok: the layout on screen at this size (0..8, SIZES), current room */
    int i;
    SZ = size; cur_room = current; imap_ss = 1;
    MODE_A = SZ <= 3; M = MSTEP[SZ];
    if (imap_prop && SZ >= 4) {   /* (the game: every size below 8 x 4 is 8 x 4 in proportion: 4 x 2 and 2 x 1 drawn as 8 x 4 is (tiles,
        lines and borders a tile wide), the smaller ones drawn at 2 x 1 and shrunk, each picture pixel the average of ss x ss; Mode B's
        bricks rounded every room out to k x k tiles and its spread moved rooms apart unevenly and too
        wide, and a room's picture sometimes overlapped its own border) */
        if (SZ > 5) { imap_ss = 1 << (SZ - 5); SZ = 5; }
        MODE_A = 1; M = MSTEP[3] * (64 >> SZ) / 8;
    }
    if (MODE_A) { TW = 64 >> SZ; TH = TW / 2; CW = TW; CH = TH; K = 1; }
    else { K = 1 << (SZ - 4); TW = 4; TH = 2; CW = 4; CH = 2; }
    if (!WATER) find_water();
    free(G); free(reach);
    G = calloc(NR, sizeof *G); reach = calloc(NR, sizeof *reach);
    floor_min = 1 << 30; floor_max = -(1 << 30);
    for (i = 0; i < NR; i++) { if (R[i].floor < floor_min) floor_min = R[i].floor; if (R[i].floor > floor_max) floor_max = R[i].floor; }
    reachability();
    free(ITF); ITF = NULL;   /* (the drawing order: again at the next imap_render) */
    free(CBB); CBB = NULL;
    if (MODE_A) geometry(); else spread();
    {   /* picture: over all reached rooms */
        double x0 = 1e18, x1 = -1e18, y0 = 1e18, y1 = -1e18, e = (RING + 1) * TB / CH + 1;
        OX = OY = 0;
        free(RBB); RBB = calloc(NR * 4, sizeof *RBB); free(RVIS); RVIS = calloc(NR, 1);
        for (i = 0; i < NR; i++) {
            if (!reach[i]) continue;
            double a = (G[i].X0 - e - (G[i].Y1 + e)) * CW / 2, b = (G[i].X1 + e - (G[i].Y0 - e)) * CW / 2;
            double c = (G[i].X0 + G[i].Y0 - 2 * e) * CH / 2 - room_lift_px(i), d = (G[i].X1 + G[i].Y1 + 2 * e) * CH / 2;
            RBB[4 * i] = a - 2; RBB[4 * i + 1] = c - 2; RBB[4 * i + 2] = b + 2; RBB[4 * i + 3] = d + 2;
            if (a < x0) x0 = a; if (b > x1) x1 = b; if (c < y0) y0 = c; if (d > y1) y1 = d;
        }
        for (i = 0; i < NC; i++) {   /* (the lines too: a bent line's corner can lie below or beside every room: parts of the map
            were outside the image: I88's corners at the bottom were cut) */
            double X[6], Y[6], lw = CW * CH / sqrt(CW * CW + CH * CH) + 2;
            int n, a, b = 0, k;
            if (is_line(i)) { a = room_ix[C[i].ra]; n = line_points(i, X, Y); }
            else if (C[i].mode == M_STAIR) {
                a = room_ix[C[i].ra]; b = room_ix[C[i].rb];
                if (!reach[a] || !reach[b]) continue;
                stair_ends(i, &X[0], &Y[0], &X[1], &Y[1]); n = 2;
            } else continue;
            for (k = 0; k < n; k++) {
                int ri = (C[i].mode == M_STAIR && k == 1) ? b : a;
                double x = scr_x(ri, X[k], Y[k]), y = scr_y(ri, X[k], Y[k], 0);
                if (x - lw < x0) x0 = x - lw; if (x + lw > x1) x1 = x + lw; if (y - lw < y0) y0 = y - lw; if (y + lw > y1) y1 = y + lw;
            }
        }
        int arc_pad = 0;   /* (room above the map for the arcs) */
        for (i = 0; i < NC; i++) if ((C[i].mode == M_LONG || C[i].mode == M_PORTAL) && (reach[room_ix[C[i].ra]] || reach[room_ix[C[i].rb]])) { arc_pad = (int)(ARC_BOW * (x1 - x0) / 2) + 20; break; }
        if (arc_pad > y1 - y0) arc_pad = (int)(y1 - y0);
        IMAP_W = (int)(x1 - x0) + 9; IMAP_H = (int)(y1 - y0) + arc_pad + 9;
        IMAP_BOX = IMAP_OX = OX = -x0 + 4; IMAP_BOY = IMAP_OY = OY = -y0 + arc_pad + 4;
        if (imap_ss > 1) { IMAP_W = (IMAP_W + imap_ss - 1) / imap_ss; IMAP_H = (IMAP_H + imap_ss - 1) / imap_ss; IMAP_OX /= imap_ss; IMAP_OY /= imap_ss; }
    }
    return 0;
}
static void imap_origin(void) { OX = IMAP_BOX; OY = IMAP_BOY; }
/* ---- the outlines baked (isomap_render -bake: the map build, isomap_game.py; the game reads them, imap_load_bake) ----
   file: "TBK1", u32 rooms, u32 the layout's sum (bake_sum: every room's id and place), i32 a0 b0 w h (the cell grid), then the grid
   (w x h u16: room id + 1, 0 none) as runs: u16 count, u16 value */
static unsigned bake_sum(void) {
    unsigned h = 2166136261u; int i, k;
    for (i = 0; i < NR; i++) { int v[6] = { R[i].id, R[i].floor, R[i].px, R[i].py, R[i].gx, R[i].gy }; for (k = 0; k < 6; k++) { h ^= (unsigned)v[k]; h *= 16777619u; } }
    return h;
}
static void imap_drop_bake(void) { free(BKO); BKO = NULL; }
static void bk_w32(FILE *f, unsigned v) { unsigned char b[4] = { v & 255, v >> 8 & 255, v >> 16 & 255, v >> 24 & 255 }; fwrite(b, 1, 4, f); }
static unsigned bk_r32(const unsigned char *p) { return p[0] | p[1] << 8 | p[2] << 16 | (unsigned)p[3] << 24; }
static void imap_render(int w, int h, double ox, double oy, int ids);
static int imap_bake(const char *path, int size, int current) {   /* every room's outline band on the cell grid -> path; 0 ok */
    int wn = 2048, mg, k, x, y; double hw, hh; FILE *f;
    BKO = NULL;
    if (imap_prepare(size, current)) return 1;
    mg = imap_outline_margin(); hw = CW / 2.0; hh = CH / 2.0;
    BKR_a0 = BKR_b0 = 1 << 30; { int a1 = -(1 << 30), b1 = -(1 << 30);
        for (k = 0; k < 4; k++) {   /* (the whole picture's cells: from its corners) */
            double u = ((k & 1 ? IMAP_W * imap_ss : 0) - IMAP_BOX) / hw, v = ((k & 2 ? IMAP_H * imap_ss : 0) - IMAP_BOY) / hh;
            int a = (int)floor((u + v) / 2), b = (int)floor((v - u) / 2);
            if (a < BKR_a0) BKR_a0 = a; if (a > a1) a1 = a; if (b < BKR_b0) BKR_b0 = b; if (b > b1) b1 = b;
        }
        BKR_a0 -= 2; BKR_b0 -= 2; BKR_w = a1 + 3 - BKR_a0; BKR_h = b1 + 3 - BKR_b0; }
    BKR = calloc((size_t)BKR_w * BKR_h, sizeof *BKR);
    if (!BKR) return imap_fail("bake: no memory");
    bake_rec = 1; bake_x0 = bake_y0 = mg; bake_x1 = bake_y1 = mg + wn;
    for (y = 0; y < IMAP_H; y += wn) for (x = 0; x < IMAP_W; x += wn) imap_render(wn + 2 * mg, wn + 2 * mg, x - mg, y - mg, 0);
    bake_rec = 0;
    if (!(f = fopen(path, "wb"))) { free(BKR); return imap_fail("bake: cannot write"); }
    fwrite("TBK1", 1, 4, f); bk_w32(f, (unsigned)NR); bk_w32(f, bake_sum());
    bk_w32(f, (unsigned)BKR_a0); bk_w32(f, (unsigned)BKR_b0); bk_w32(f, (unsigned)BKR_w); bk_w32(f, (unsigned)BKR_h);
    {   size_t i = 0, n = (size_t)BKR_w * BKR_h;
        while (i < n) { size_t j = i; while (j < n && j - i < 65535 && BKR[j] == BKR[i]) j++;
            unsigned char b[4] = { (j - i) & 255, (j - i) >> 8 & 255, BKR[i] & 255, BKR[i] >> 8 }; fwrite(b, 1, 4, f); i = j; } }
    fclose(f); free(BKR); BKR = NULL;
    return 0;
}
static int imap_load_bake(const char *path) {   /* the outlines baked for this layout -> 0 ok (else the outlines are drawn as before) */
    FILE *f; long n; unsigned char *buf, *p, *e; size_t i = 0, cells;
    imap_drop_bake();
    if (!(f = fopen(path, "rb"))) return 1;
    fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET);
    buf = malloc(n > 0 ? (size_t)n : 1);
    if (!buf || n < 28 || fread(buf, 1, (size_t)n, f) != (size_t)n || memcmp(buf, "TBK1", 4) || (int)bk_r32(buf + 4) != NR || bk_r32(buf + 8) != bake_sum()) { fclose(f); free(buf); return 1; }
    fclose(f);
    BKO_a0 = (int)bk_r32(buf + 12); BKO_b0 = (int)bk_r32(buf + 16); BKO_w = (int)bk_r32(buf + 20); BKO_h = (int)bk_r32(buf + 24);
    cells = (size_t)BKO_w * BKO_h;
    if (BKO_w <= 0 || BKO_h <= 0 || !(BKO = malloc(cells * sizeof *BKO))) { free(buf); BKO = NULL; return 1; }
    for (p = buf + 28, e = buf + n; p + 4 <= e && i < cells; p += 4) { size_t c = p[0] | p[1] << 8; unsigned short v = (unsigned short)(p[2] | p[3] << 8); while (c-- && i < cells) BKO[i++] = v; }
    free(buf);
    if (i != cells) { imap_drop_bake(); return 1; }
    return 0;
}   /* (scr_x / scr_y on the drawn picture; / imap_ss: on the whole picture) */
/* a w x h window of the whole picture, its top left at (ox, oy) -> IMG (w x h, 0xRRGGBB); ids: the room ids on the rooms (debug) */
typedef struct { u32 *img; int *dep; u8 *fg, *core, *mask; short *zt, *rid; float *along, *lxy, *lz; int w, h; } bufs_t;
static bufs_t BUF_DRAW, BUF_OUT;   /* (the picture's per-pixel buffers: as drawn; the smallest sizes' shrunk one) */
static void use_bufs(bufs_t *b, int w, int h) {
    if (b->w != w || b->h != h || !b->img) {
        free(b->img); free(b->dep); free(b->fg); free(b->zt); free(b->core); free(b->rid); free(b->mask); free(b->along); free(b->lxy); free(b->lz);
        b->w = w; b->h = h;
        b->img = malloc((size_t)w * h * sizeof *b->img); b->dep = malloc((size_t)w * h * sizeof *b->dep); b->fg = calloc((size_t)w * h, 1);
        b->zt = calloc((size_t)w * h, sizeof *b->zt); b->core = calloc((size_t)w * h, 1); b->rid = malloc((size_t)w * h * sizeof *b->rid);
        b->mask = calloc((size_t)w * h, 1); b->along = malloc((size_t)w * h * sizeof *b->along); b->lxy = malloc((size_t)w * h * sizeof *b->lxy); b->lz = malloc((size_t)w * h * sizeof *b->lz);
    }
    IMG = b->img; DEP = b->dep; FG = b->fg; ZT = b->zt; CORE = b->core; RID = b->rid; MASK = b->mask; ALONG = b->along; LXY = b->lxy; LZ = b->lz;
    W = w; H = h;
}
static void portal_stub(int c) {   /* (the minimap: a portal's end in the drawn room as the stub of the layout's own line at that doorway
    (CB, the nearest end within 2 cells in that room), in the portal's colour and count; no such line: conn_line's own portal stub) */
    int e;
    for (e = 0; e < 2; e++) {
        int room = e ? C[c].rb : C[c].ra, x = e ? C[c].bx : C[c].ax, y = e ? C[c].by : C[c].ay, ri, k, best = -1, bd = 1 << 30, d, shut, w;
        if (room < 0 || room >= 4096 || R[ri = room_ix[room]].id != room || !reach[ri]) continue;
        for (k = 0; k < NCB; k++) {
            if (CB[k].ra == CB[k].rb) continue;
            if (CB[k].ra == room && (d = abs(CB[k].ax - x) + abs(CB[k].ay - y)) < bd) { bd = d; best = k; }
            if (CB[k].rb == room && (d = abs(CB[k].bx - x) + abs(CB[k].by - y)) < bd) { bd = d; best = k; }
        }
        if (best < 0 || bd > 2) { conn_line(c); continue; }
        w = line_ways(c); shut = line_shut(c); if (shut) w = 3;   /* (the portal's own ways cached for c first) */
        ps_red = shut || !(w & (e ? 2 : 1)); ps_new = line_unknown(c); ps_dim = shut || ps_new ? 1 : line_dim(c);
        ps_g = c < SO_CAP && SO_G[c]; ps_b = c < SO_CAP && SO_B[c]; ps_n = shut || c >= SO_CAP ? 0 : SO_N[c];
        {   conn_t sv = C[c];
            int o_ = room_ix[CB[best].ra == room ? CB[best].rb : CB[best].ra], ro_ = reach[o_];
            C[c] = CB[best]; ps_on = 1;
            reach[o_] = 0;   /* (the base line's other room counts as not drawn, so the stub starts at this room's end even when that
                room was seen too) */
            if (C[c].mode == M_STAIR) stair_line(c); else conn_line(c);
            reach[o_] = ro_; ps_on = 0; C[c] = sv;
        }
    }
}
static int draw_lines = 1;   /* (0: imap_render_at leaves the lines out, drawn later on the shrunk picture) */
static void portal(int c) {   /* (M_PORTAL: each doorway a ring, the other end's room id beside it; coloured as a line is (not
    always purple: the map's normal colours, red for not allowed): line_col, red where the line is shut, dimmed with its rooms; each ring red by itself when Nigel
    can't leave by it (line_ways: a one-way into the room, a lock not open from that side), as the minimap's stubs) */
    int e, w;
    double dim;
    u32 col0 = line_col(c, &dim);
    if (line_shut(c)) { col0 = C_RED; dim = 1; } else dim *= line_dim(c);
    w = line_shut(c) ? 3 : line_ways(c);
    for (e = 0; e < 2; e++) {
        int ri = room_ix[e ? C[c].rb : C[c].ra], to = e ? C[c].ra : C[c].rb;
        double X, Y, l, x, y;
        char s[16];
        u32 col = !(w & (e ? 2 : 1)) ? C_RED : col0;
        int known = !imap_portal_known || !C[c].er || imap_portal_known(C[c].er - 1);   /* (not gone through yet: purple, no id) */
        if (!known && col != C_RED) col = C_UNSEEN;   /* (not gone through yet: purple, red where it can't be left) */
        if (known ? dim < 1 : room_dim(ri) < 1) col = scale(col, known ? dim : OTHER_DIM);   /* (purple: dimmed only in a dimmed room of its own) */
        if (!reach[ri]) continue;
        door_point(ri, e ? C[c].bx : C[c].ax, e ? C[c].by : C[c].ay, &X, &Y);
        l = tile_lift(ri, e ? C[c].bx : C[c].ax, e ? C[c].by : C[c].ay) / CH;
        x = scr_x(ri, X - l, Y - l); y = scr_y(ri, X - l, Y - l, 0);
        disc(x, y, M + 3, C_BG); disc(x, y, M + 2, col); disc(x, y, 2, C_BG);
        if (!imap_no_portal_ids && known) {
            snprintf(s, sizeof s, "%d", to);
            text_s((int)(x + M + 4), (int)(y - 2.5 * TS), s, col);
        }
    }
}

static int route_pt(int room, int tx, int ty, double *sx, double *sy) {   /* (test route: a doorway's screen point; 0 = room not drawn) */
    int ri; double X, Y, l;
    if (room < 0 || room >= 4096 || R[ri = room_ix[room]].id != room || !reach[ri]) return 0;
    door_point(ri, tx, ty, &X, &Y);
    l = tile_lift(ri, tx, ty) / CH;
    *sx = scr_x(ri, X - l, Y - l); *sy = scr_y(ri, X - l, Y - l, 0);
    return 1;
}
static void route_seg(double x0, double y0, double x1, double y1, double r, u32 col, int dash) {
    double L = sqrt((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0)), s;
    for (s = 0; s <= L; s += 0.7) {
        if (dash && fmod(s, 3 * dash) > 2 * dash) continue;
        disc(x0 + (x1 - x0) * s / (L > 0 ? L : 1), y0 + (y1 - y0) * s / (L > 0 ? L : 1), r, col);
    }
}
static void route_pass(void) {   /* (test aid until the game picks a route, docs/archipelago.md: env IMAP_ROUTE = "ra ax ay rb bx by;..." the steps of a route: walked inside a room from its entry
    to its exit door (solid), then to the next room's door (dashed), each exit numbered) */
    const char *e = getenv("IMAP_ROUTE"), *p;
    int st[256][6], n = 0, i, pass;
    if (!e) return;
    for (p = e; n < 256 && sscanf(p, "%d %d %d %d %d %d", &st[n][0], &st[n][1], &st[n][2], &st[n][3], &st[n][4], &st[n][5]) == 6; n++) {
        p = strchr(p, ';'); if (!p) { n++; break; } p++;
    }
    for (pass = 0; pass < 2; pass++) {   /* (0: a black outline, 1: the route) */
        double px = 0, py = 0; int have = 0;
        u32 cw = pass ? RGB(255, 255, 80) : C_BG, cj = pass ? RGB(80, 255, 255) : C_BG;
        double rw = pass ? M + 1 : M + 3;
        for (i = 0; i < n; i++) {
            double ex, ey, nx, ny;
            if (!route_pt(st[i][0], st[i][1], st[i][2], &ex, &ey) || !route_pt(st[i][3], st[i][4], st[i][5], &nx, &ny)) { have = 0; continue; }
            if (have) route_seg(px, py, ex, ey, rw, cw, 0);
            route_seg(ex, ey, nx, ny, rw - 1, cj, pass ? (int)(3 * TS) : 0);
            px = nx; py = ny; have = 1;
        }
    }
    for (i = 0; i < n; i++) {
        double ex, ey; char s[8];
        if (!route_pt(st[i][0], st[i][1], st[i][2], &ex, &ey)) continue;
        disc(ex, ey, M + 4, C_BG); disc(ex, ey, M + 3, RGB(255, 255, 255));
        snprintf(s, sizeof s, "%d", i + 1);
        text_s((int)(ex - 6 * TS), (int)(ey - 6 * TS), s, RGB(255, 255, 255));
    }
}

/* Nigel (a mark of height 2) on the minimap: drawn after its exit lines and their numbers, on top of them; drawn
   with the tiles when there are no lines yet (the shrunk sizes' first pass) */
#define NIGEL_LAST(i) (MK[i].hi > 1 && imap_stub > 0 && draw_lines && MODE_A)
static double pf_s; static int pf_p;   /* (Project-Friday LK_WMAP v3: one line drawn as a stub, see imap_stub_unseen) */
static int pf_stub1(int c) { int a = room_ix[C[c].ra], b = room_ix[C[c].rb]; if (imap_stub > 0 || imap_stub_unseen <= 0 || reach[a] == reach[b]) return 0; pf_s = imap_stub; pf_p = imap_stub_plain; imap_stub = imap_stub_unseen; imap_stub_plain = 1; return 1; }
static void pf_stub0(void) { imap_stub = pf_s; imap_stub_plain = pf_p; }
static void lines_pass(int ids) {
    int i;
    if (imap_stub > 0) stub_prep();   /* (the minimap: what lies behind each exit) */
    for (i = 0; i < NC; i++) {   /* every floor's lines after every floor's tiles: on top of their rooms
        and see-through over any other room's tiles, a higher floor's too (the line 5 - 0 was invisible behind 23; drawn per
        floor, floor 2's tiles covered it) */
        if (C[i].mode == M_LINE || C[i].mode == M_BENT) { if (pf_stub1(i)) { conn_line(i); pf_stub0(); } else conn_line(i); }
    }
    for (i = 0; i < NC; i++) if (C[i].mode == M_STAIR) { if (pf_stub1(i)) { stair_line(i); pf_stub0(); } else stair_line(i); }   /* (stair lines after all floors: see-through behind the tiles of
        the floors they pass) */
    for (i = 0; i < NC; i++) if (C[i].mode == M_LONG) { if (pf_stub1(i)) { conn_line(i); pf_stub0(); } else if (imap_stub > 0) conn_line(i); else long_arc(i); }   /* (the minimap: a stub too) */
    for (i = 0; i < NC; i++) if (C[i].mode == M_PORTAL) {
        if (imap_stub <= 0 && !line_unknown(i) && (C[i].ra == cur_room || C[i].rb == cur_room)) long_arc(i);   /* (the current room's
            portals gone through: a warp's arc to the other end, under its rings) */
        if (imap_stub > 0) portal_stub(i); else portal(i);
    }   /* (the minimap: the
        stub of the layout's own line at that doorway) */
    route_pass();
    if (LSC == 1) for (i = 0; i < NMK; i++) if (NIGEL_LAST(i)) { int ri = room_ix[MK[i].room]; if (reach[ri] && (room_dim(ri) == 1 || MK[i].any)) mark_a(&MK[i], ri); }
    if (ids) for (i = 0; i < NR; i++) if (reach[i]) {
        int x = (int)scr_x(i, G[i].X0, G[i].Y0), y = (int)scr_y(i, G[i].X0, G[i].Y0, 0);
        text(x, y, i);
    }
    if (imap_compass) compass();
}
static void imap_render_at(int w, int h, double ox, double oy, int ids) {
    int i, j;
    use_bufs(&BUF_DRAW, w, h);
    OX = IMAP_BOX - ox; OY = IMAP_BOY - oy;
    memset(FG, 0, (size_t)W * H); memset(ZT, 0, (size_t)W * H * sizeof *ZT); memset(CORE, 0, (size_t)W * H); memset(MASK, 0, (size_t)W * H); rx_reset();
    memset(RID, 0xff, (size_t)W * H * sizeof *RID);
    for (i = 0; i < W * H; i++) { IMG[i] = C_BG; DEP[i] = -1; }
    /* draw: lowest floor, its stairs up, the next floor, ...; then long-distance connections */
    find_longest();
    for (i = 0; i < NR; i++) RVIS[i] = RBB[4 * i] + OX <= W && RBB[4 * i + 2] + OX >= 0 && RBB[4 * i + 1] + OY <= H && RBB[4 * i + 3] + OY >= 0;   /* (a room
        off the window: its tiles skipped, a small window (the game's chunks) walked all 322,348 every time) */
    if (!no_border && draw_lines && GENV("BOX_BORDER")) for (i = 0; i < NR; i++) if (reach[i] && RVIS[i]) border(i);   /* (a
        sub-map's box, under its outline) */   /* (every border first: a line is never under a higher floor's border) */
    if (!ITF) {   /* (the drawing order, once per imap_prepare: every floor's tiles (Mode B: cells) sorted far to near) */
        ITF = calloc(floor_max - floor_min + 2, sizeof *ITF); NIT = 0; NCELL = 0;
        int cap = 0;
        for (int fl = floor_min; fl <= floor_max; fl++) {
            int f0 = NIT;
            ITF[fl - floor_min] = f0;
            for (i = 0; i < NR; i++) {
                if (R[i].floor != fl || !reach[i]) continue;
                if (MODE_A) {
                    for (j = 0; j < R[i].nt; j++) {
                        if (NIT == cap) { cap = cap ? 2 * cap : 4096; ITS = realloc(ITS, cap * sizeof *ITS); }
                        ITS[NIT].key = world_x(&R[i], T[R[i].t0 + j].x) + world_y(&R[i], T[R[i].t0 + j].y) + room_layer[R[i].id & 4095] * 1000000; ITS[NIT].ri = i; ITS[NIT].a = R[i].t0 + j; NIT++;
                    }
                } else {
                    int first, count, c;
                    room_cells(i, &first, &count);
                    for (c = first; c < first + count; c++) {
                        if (!cell_drawn(c, first, count)) continue;
                        if (NIT == cap) { cap = cap ? 2 * cap : 4096; ITS = realloc(ITS, cap * sizeof *ITS); }
                        ITS[NIT].key = CELLS[c].X + CELLS[c].Y + room_layer[R[i].id & 4095] * 1000000; ITS[NIT].ri = i; ITS[NIT].a = c; NIT++;
                    }
                }
            }
            qsort(ITS + f0, NIT - f0, sizeof *ITS, cmp_item);
        }
        ITF[floor_max - floor_min + 1] = NIT;
    }
    for (int fl = floor_min; fl <= floor_max; fl++) {
        for (j = ITF[fl - floor_min]; j < ITF[fl - floor_min + 1]; j++) { if (!RVIS[ITS[j].ri]) continue; if (MODE_A) draw_tile_a(ITS[j].ri, ITS[j].a); else draw_brick(ITS[j].ri, ITS[j].a); }
        if (MODE_A || K == 1) {
            /* back to front (52's E1 at 29,31 and E2 at 30,31: the right one always drawn above the left
               one): a box overwrites what is drawn before it, so the marks go by their cell's depth (world x + y), the nearer last */
            static int ord[1024]; static double dk[1024]; int n = 0, a, b;
            for (i = 0; i < NMK; i++) { int ri = room_ix[MK[i].room]; if (R[ri].floor == fl && reach[ri] && (room_dim(ri) == 1 || MK[i].any) && !NIGEL_LAST(i) && !(imap_no_checks && MK[i].hi <= 1)) {
                double d = world_x(&R[ri], MK[i].x) + world_y(&R[ri], MK[i].y);
                for (a = n; a > 0 && dk[a - 1] > d; a--) { ord[a] = ord[a - 1]; dk[a] = dk[a - 1]; }   /* (insertion: equal depth keeps the data's order) */
                ord[a] = i; dk[a] = d; n++;
            } }
            for (b = 0; b < n; b++) { i = ord[b]; int ri = room_ix[MK[i].room]; mark_t mk_ = MK[i];
                if (room_dim(ri) < 1) mk_.col = scale(mk_.col, room_dim(ri));   /* (a dimmed room's mark (any: a check after events) dimmed as its room) */
                if (MODE_A) mark_a(&mk_, ri); else mark_b(&mk_, ri); }   /* (a dimmed room: no marks) */
        }
    }
    if (!no_border && draw_lines && !GENV("BOX_BORDER")) outlines_any();   /* (the rooms' outlines, under the lines) */
    if (draw_lines && !bake_rec) lines_pass(ids);
}
static void imap_render(int w, int h, double ox, double oy, int ids) {
    int x, y, a, b, f = imap_ss;
    if (f <= 1) { imap_render_at(w, h, ox, oy, ids); return; }
    /* (the rooms drawn f times larger, each pixel here the average of f x f; then the borders and lines drawn on it
       at this size, at least 1 px wide: shrunk they turned fuzzy (never under 1 px); for their see-through test each pixel takes the front-most drawn pixel of its f x f) */
    double cw = CW, ch = CH;
    draw_lines = 0; imap_render_at(w * f, h * f, ox * f, oy * f, ids); draw_lines = 1;
    bufs_t *d = &BUF_DRAW;
    use_bufs(&BUF_OUT, w, h);
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
        u32 r = 0, g = 0, bl = 0; int best = -1, o = y * w + x;
        for (b = 0; b < f; b++) {
            size_t row = (size_t)(y * f + b) * d->w + x * f;
            for (a = 0; a < f; a++) { u32 q = d->img[row + a]; r += q >> 16 & 255; g += q >> 8 & 255; bl += q & 255;
                if (best < 0 || d->dep[row + a] > d->dep[best]) best = (int)(row + a); }
        }
        IMG[o] = RGB(r / (f * f), g / (f * f), bl / (f * f));
        DEP[o] = d->dep[best]; RID[o] = d->rid[best]; ZT[o] = d->zt[best]; FG[o] = d->fg[best];
    }
    memset(CORE, 0, (size_t)w * h); memset(MASK, 0, (size_t)w * h); rx_reset();
    CW = cw / f; CH = ch / f; LSC = 1.0 / f; OX = IMAP_BOX / f - ox; OY = IMAP_BOY / f - oy;
    if (!no_border) { if (GENV("BOX_BORDER")) { for (int i = 0; i < NR; i++) if (reach[i]) border(i); } else outlines_any(); }
    lines_pass(ids);
    CW = cw; CH = ch; LSC = 1;
}

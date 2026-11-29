/* isomap_pix.c: the pixel work of src/map/isomap_export.py in C (the export ("reading each room") took minutes in
   Python, longest on Android: its per pixel loops moved here, the result byte for byte the same).

   usage: isomap_pix IN TILES.bin SIDES.bin FG.bin OUT.txt
   IN (isomap_export.py write_input, little endian int32 unless said): per room
     room id, has picture (0 / 1), cells in the region n, n x (x, y), height map cells m, m x (x, y, v),
     with a picture: tile column / row of the planes' box tc0, tr0, w, h, plane A w * h, plane B w * h
       (each: -1 none, else tile index | palette line << 11 | priority << 13 | hflip << 14 | vflip << 15),
       the 16 colours of palette line 0 (r, g, b each), tile bytes count, the bytes (4 bpp, 32 a tile; padded to 4)
   then -1. Output: the three .bin files as isomap_export.py describes them, and OUT.txt: per room "R id n", then n lines
   "x y z flags avg dl dr side_l side_r" (the tile fields of rooms.json), the kept cells in (x, y) order.
   What it does, as the Python did (see there for the reasons): a pixel of the room's picture by plane priority
   (A high, B high, A low, B low; a colour of another palette line than 0: none); a cell's top diamond, its average and how many of
   its pixels have a colour, its high priority bits; the cells kept: the region, then every height map cell joined to it through
   cells at least half of whose top has colour, or a wall whose face toward a kept cell shows; per kept cell its top, its front
   tile bits, its two sides as deep as it stands over its front neighbour.
   env TUESDAY_PROGRESS: the Android app's build screen (src/etc/lib_progress.py). env EXPORT_DBG=room: that room's cells
   (height, flags, top colour share) printed. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>

enum { TW = 32, TH = 16, G = 128 };   /* (cells: x, y 0 .. 127) */
typedef struct { int r, g, b, ok; } rgb_t;

static FILE *in;
static int rd(void) { int v; if (fread(&v, 4, 1, in) != 1) { fprintf(stderr, "isomap_pix: input ends early\n"); exit(2); } return v; }

static int haspic, tc0, tr0, pw, ph, *pla, *plb, ntb; static unsigned char *tb; static rgb_t pal[16];
static int hmv[G][G], hmh[G][G];   /* (hmh: in the height map) */
static unsigned char keep[G][G], cand[G][G];
static int diam[TH][TW], qbot[TW], NDIAMOND;

static int fdiv(int a, int b) { return a >= 0 ? a / b : -((-a + b - 1) / b); }
static int pix(int idx, int hf, int vf, int x, int y) {   /* (romrender.tile_pixels) */
    int sy = vf ? 7 - y : y, sx = hf ? 7 - x : x, o = idx * 32 + sy * 4 + sx / 2;
    if (o >= ntb) return 0;
    return sx & 1 ? tb[o] & 15 : tb[o] >> 4;
}
static rgb_t px(int u, int v, int *hi) {   /* (isomap_export.py px: the colour, or none; *hi: from a high priority tile, -1 none) */
    static const int ord[4][2] = { { 0, 1 }, { 1, 1 }, { 0, 0 }, { 1, 0 } };
    rgb_t none = { 0, 0, 0, 0 };
    int tc = fdiv(u, 8) - tc0, tr = fdiv(v, 8) - tr0, k;
    if (hi) *hi = -1;
    if (tc < 0 || tr < 0 || tc >= pw || tr >= ph) return none;
    for (k = 0; k < 4; k++) {
        int t = (ord[k][0] ? plb : pla)[tr * pw + tc], c;
        if (t < 0 || ((t >> 13) & 1) != ord[k][1]) continue;
        c = pix(t & 0x7FF, (t >> 14) & 1, (t >> 15) & 1, ((u % 8) + 8) % 8, ((v % 8) + 8) % 8);
        if (!c) continue;
        if (hi) *hi = ord[k][1];
        if (((t >> 11) & 3) == 0) return pal[c];
        return none;
    }
    return none;
}
static int H_(int x, int y) { return x >= 0 && y >= 0 && x < G && y < G && hmh[x][y] ? (hmv[x][y] >> 8) & 15 : 0; }

typedef struct { rgb_t pic[TW * TH]; unsigned char fg[64]; rgb_t avg; int n; } top_t;
static top_t *tops;   /* G * G, only the height map's cells filled */
static void top(int x, int y, top_t *t) {
    int H = (hmv[x][y] >> 8) & 15, u0 = 16 * (x - y) + 1184, v0 = 8 * (x + y) + 8 - 16 * H, py, qx;
    long acc[3] = { 0, 0, 0 };
    memset(t, 0, sizeof *t);
    if (haspic) for (py = 0; py < TH; py++) for (qx = 0; qx < TW; qx++) {
        int hi; rgb_t c;
        if (!diam[py][qx]) continue;
        c = px(u0 - TW / 2 + qx, v0 - TH / 2 + py, &hi);
        if (hi == 1) t->fg[(py * TW + qx) >> 3] |= (unsigned char)(1 << ((py * TW + qx) & 7));
        if (c.ok) { t->pic[py * TW + qx] = c; acc[0] += c.r; acc[1] += c.g; acc[2] += c.b; t->n++; }
    }
    if (t->n) { t->avg.r = (int)(acc[0] / t->n); t->avg.g = (int)(acc[1] / t->n); t->avg.b = (int)(acc[2] / t->n); t->avg.ok = 1; }
    else { t->avg.r = 1; t->avg.g = 0; t->avg.b = 1; t->avg.ok = 1; }   /* (UNKNOWN) */
}
static int face_seen(int nx, int ny, int fx, int fy) {
    int H = H_(nx, ny), d = H - H_(fx, fy), u0, v0, half, qx, k, got = 0, tot = 0;
    if (d <= 0 || !haspic) return 0;
    u0 = 16 * (nx - ny) + 1184; v0 = 8 * (nx + ny) + 8 - 16 * H;
    half = fx == nx && fy == ny + 1 ? 0 : 1;
    for (qx = 16 * half; qx < 16 * half + 16; qx += 2)
        for (k = 0; k < 16 * d; k += 2) { tot++; got += px(u0 - TW / 2 + qx, v0 - TH / 2 + qbot[qx] + 1 + k, NULL).ok; }
    return 2 * got >= tot;
}
static void progress(int done, int total, int room) {
    static const char *p; static int checked; static time_t last;
    char tmp[1024]; FILE *f;
    if (!checked) { checked = 1; p = getenv("TUESDAY_PROGRESS"); if (p && !*p) p = NULL; }
    if (!p || time(NULL) == last) return;
    last = time(NULL);
    snprintf(tmp, sizeof tmp, "%s.pix", p);
    if (!(f = fopen(tmp, "w"))) return;
    fprintf(f, "%d %d Map 1 of 3: the tiles of room %d%c", done, total, room, 10);
    fclose(f);
    remove(p); rename(tmp, p);
}

int main(int argc, char **argv) {
    FILE *ft, *fs, *ff, *fo;
    int py, qx, nrooms = 0, total;
    static int qx_[G * G], qy_[G * G];
    const char *dbg = getenv("EXPORT_DBG");
    if (argc < 6) { fprintf(stderr, "usage: isomap_pix IN TILES.bin SIDES.bin FG.bin OUT.txt\n"); return 1; }
    for (py = 0; py < TH; py++) for (qx = 0; qx < TW; qx++) {
        diam[py][qx] = fabs(qx + 0.5 - TW / 2.0) / (TW / 2.0) + fabs(py + 0.5 - TH / 2.0) / (TH / 2.0) <= 1;
        NDIAMOND += diam[py][qx];
    }
    for (qx = 0; qx < TW; qx++) { qbot[qx] = -1; for (py = 0; py < TH; py++) if (diam[py][qx]) qbot[qx] = py; if (qbot[qx] < 0) qbot[qx] = TH / 2 - 1; }
    in = fopen(argv[1], "rb"); ft = fopen(argv[2], "wb"); fs = fopen(argv[3], "wb"); ff = fopen(argv[4], "wb"); fo = fopen(argv[5], "w");
    if (!in || !ft || !fs || !ff || !fo) { fprintf(stderr, "isomap_pix: cannot open the files\n"); return 1; }
    tops = malloc(sizeof *tops * G * G);
    if (!tops) return 1;
    total = rd();
    for (;;) {
        int room = rd(), nreg, nhm, i, x, y, nq = 0, nk = 0;
        if (room < 0) break;
        progress(nrooms++, total, room);
        haspic = rd();
        memset(hmh, 0, sizeof hmh); memset(keep, 0, sizeof keep); memset(cand, 0, sizeof cand);
        nreg = rd();
        for (i = 0; i < nreg; i++) { x = rd(); y = rd(); if (x >= 0 && y >= 0 && x < G && y < G) { if (!keep[x][y]) { qx_[nq] = x; qy_[nq++] = y; } keep[x][y] = 1; } }
        nhm = rd();
        for (i = 0; i < nhm; i++) { x = rd(); y = rd(); int v = rd(); if (x >= 0 && y >= 0 && x < G && y < G) { hmv[x][y] = v; hmh[x][y] = 1; } }
        free(pla); free(plb); free(tb); pla = plb = NULL; tb = NULL; ntb = 0;
        if (haspic) {
            tc0 = rd(); tr0 = rd(); pw = rd(); ph = rd();
            pla = malloc(sizeof *pla * (size_t)(pw * ph + 1)); plb = malloc(sizeof *plb * (size_t)(pw * ph + 1));
            for (i = 0; i < pw * ph; i++) pla[i] = rd();
            for (i = 0; i < pw * ph; i++) plb[i] = rd();
            for (i = 0; i < 16; i++) { pal[i].r = rd(); pal[i].g = rd(); pal[i].b = rd(); pal[i].ok = 1; }
            ntb = rd();
            tb = malloc((size_t)ntb + 4);
            if (ntb && fread(tb, 1, (size_t)((ntb + 3) & ~3), in) != (size_t)((ntb + 3) & ~3)) { fprintf(stderr, "isomap_pix: input ends early\n"); return 2; }
        }
        if (!nreg) continue;
        for (x = 0; x < G; x++) for (y = 0; y < G; y++) if (hmh[x][y]) { top(x, y, &tops[x * G + y]); cand[x][y] = 2 * tops[x * G + y].n >= NDIAMOND; }
        if (dbg && atoi(dbg) == room) {   /* (debug: each cell's height, flags, top colour share) */
            int x0 = G, x1 = -1, y0 = G, y1 = -1;
            for (x = 0; x < G; x++) for (y = 0; y < G; y++) if (hmh[x][y]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
            for (y = y0; y <= y1; y++) { printf("%2d", y); for (x = x0; x <= x1; x++) if (hmh[x][y]) printf(" %x%x%02d", (hmv[x][y] >> 8) & 15, (hmv[x][y] >> 12) & 15, 99 * tops[x * G + y].n / NDIAMOND); else printf(" ...."); printf("\n"); }
        }
        while (nq) {   /* the cells joined to the region */
            int cx = qx_[--nq], cy = qy_[nq], d;
            static const int dx[4] = { 1, -1, 0, 0 }, dy[4] = { 0, 0, 1, -1 };
            for (d = 0; d < 4; d++) {
                int nx = cx + dx[d], ny = cy + dy[d];
                if (nx < 0 || ny < 0 || nx >= G || ny >= G || keep[nx][ny] || !hmh[nx][ny]) continue;
                if (cand[nx][ny] || ((d == 1 || d == 3) && face_seen(nx, ny, cx, cy))) { keep[nx][ny] = 1; qx_[nq] = nx; qy_[nq++] = ny; }
            }
        }
        for (x = 0; x < G; x++) for (y = 0; y < G; y++) nk += keep[x][y];
        fprintf(fo, "R %d %d\n", room, nk);
        for (x = 0; x < G; x++) for (y = 0; y < G; y++) {
            int v, H, u0, v0, dl, dr, half, sav[2];
            top_t *t;
            unsigned char buf[TW * TH * 3];
            if (!keep[x][y]) continue;
            v = hmv[x][y]; H = (v >> 8) & 15; u0 = 16 * (x - y) + 1184; v0 = 8 * (x + y) + 8 - 16 * H;
            t = &tops[x * G + y];
            if (!hmh[x][y]) { static top_t z; top(x, y, &z); t = &z; }   /* (a region cell not in the height map: as Python, height 0) */
            for (i = 0; i < TW * TH; i++) { rgb_t c = t->pic[i].ok ? t->pic[i] : t->avg; buf[3 * i] = (unsigned char)c.r; buf[3 * i + 1] = (unsigned char)c.g; buf[3 * i + 2] = (unsigned char)c.b; }
            fwrite(buf, 1, sizeof buf, ft);
            if (v & 0x4000) { unsigned char a[64]; memset(a, 255, 64); fwrite(a, 1, 64, ff); } else fwrite(t->fg, 1, 64, ff);
            dl = y + 1 < G && keep[x][y + 1] ? (H - H_(x, y + 1) > 0 ? H - H_(x, y + 1) : 0) : H;
            dr = x + 1 < G && keep[x + 1][y] ? (H - H_(x + 1, y) > 0 ? H - H_(x + 1, y) : 0) : H;
            for (half = 0; half < 2; half++) {
                int d = half ? dr : dl, k, len, n = 0;
                long acc[3] = { 0, 0, 0 };
                static rgb_t col[16 * 16];
                for (qx = 16 * half; qx < 16 * half + 16; qx++) {
                    for (k = 0; k < 16 * d; k++) col[k] = haspic ? px(u0 - TW / 2 + qx, v0 - TH / 2 + qbot[qx] + 1 + k, NULL) : (rgb_t){ 0, 0, 0, 0 };
                    len = 16 * d;
                    while (len && (!col[len - 1].ok || col[len - 1].r + col[len - 1].g + col[len - 1].b == 0)) col[--len].ok = 0;   /* (black at the foot: not known) */
                    for (k = 0; k < 16 * d; k++) {
                        unsigned char o[3] = { 1, 0, 1 };   /* (UNKNOWN) */
                        if (col[k].ok) { acc[0] += col[k].r; acc[1] += col[k].g; acc[2] += col[k].b; n++; o[0] = (unsigned char)col[k].r; o[1] = (unsigned char)col[k].g; o[2] = (unsigned char)col[k].b; }
                        fwrite(o, 1, 3, fs);
                    }
                }
                sav[half] = n ? (int)(acc[0] / n << 16 | acc[1] / n << 8 | acc[2] / n) : -1;
            }
            fprintf(fo, "%d %d %d %d %d %d %d %d %d\n", x, y, 2 * H, v & 0x3F, t->avg.r << 16 | t->avg.g << 8 | t->avg.b, dl, dr, sav[0], sav[1]);
        }
    }
    fclose(in); fclose(ft); fclose(fs); fclose(ff); fclose(fo);
    free(tops); free(pla); free(plb); free(tb);
    return 0;
}

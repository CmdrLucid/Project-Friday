/* Isometric map renderer: the PNG tool (the drawing itself: isomap_draw.c, shared with the game). Reads the scene written by
   isomap_scene.py (map_parts.py hand_scene) and the tile pictures of isomap_export.py, draws the map at one of the nine sizes and writes a PNG.

   usage: isomap_render SCENE TILES.BIN OUT.PNG SIZE CURRENT_ROOM [options]
     SIZE: 64x32 32x16 16x8 8x4 4x2 2x1 1x1/2 1/2x1/4 1/4x1/8 (or 0..8)
     -frame N      animation frame (60 ms each): one-way pulse and current-room blink
     -crop W H     a W x H picture centred on the current room (else the whole map)
     -ids          room ids on the rooms (debug; not in the spec)
     -mark R X Y C a marked tile (room R, its tile X Y, colour g / y / r), repeatable (hooks: no mark data yet)
     -status K S   connection K (scene order) status: o open, i important, m maybe, b blocked (hooks: no data yet)
   Statuses and marks have no data yet: every connection is open, no room has marks.
   MAP.BIN with TILES.BIN "-": the packed game map instead (8x4 and smaller); -pack MAP.BIN writes it from the scene (no picture). */
#include "isomap_draw.c"

/* ---- PNG (stored deflate) ---- */
static u32 crc_tab[256];
static u32 crc(u32 c, const u8 *p, size_t n) {
    if (!crc_tab[1]) for (u32 i = 0; i < 256; i++) { u32 k = i; for (int j = 0; j < 8; j++) k = k & 1 ? 0xEDB88320u ^ (k >> 1) : k >> 1; crc_tab[i] = k; }
    c ^= 0xFFFFFFFFu; while (n--) c = crc_tab[(c ^ *p++) & 255] ^ (c >> 8); return c ^ 0xFFFFFFFFu;
}
static void be32(u8 *p, u32 v) { p[0] = v >> 24; p[1] = v >> 16; p[2] = v >> 8; p[3] = v; }
static void chunk(FILE *f, const char *t, const u8 *d, size_t n) {
    u8 b[4]; u32 c; be32(b, (u32)n); fwrite(b, 1, 4, f); fwrite(t, 1, 4, f); if (n) fwrite(d, 1, n, f);
    c = crc(0, (const u8 *)t, 4); c = crc(c, d, n); be32(b, c); fwrite(b, 1, 4, f);
}
static void write_png(const char *path) {
    size_t raw_n = (size_t)H * (W * 3 + 1), i, nblk = raw_n / 65535 + 1, z_n = 2 + raw_n + nblk * 5 + 4;
    u8 *raw = malloc(raw_n), *z = malloc(z_n), hdr[13];
    u32 a = 1, b = 0;
    FILE *f = fopen(path, "wb");
    if (!f) { fprintf(stderr, "cannot write %s (open in a viewer?)\n", path); exit(1); }
    for (int y = 0; y < H; y++) {
        raw[(size_t)y * (W * 3 + 1)] = 0;
        for (int x = 0; x < W; x++) { u32 c = IMG[y * W + x]; u8 *p = raw + (size_t)y * (W * 3 + 1) + 1 + x * 3; p[0] = c >> 16; p[1] = c >> 8; p[2] = c; }
    }
    size_t o = 0; z[o++] = 0x78; z[o++] = 0x01;
    for (i = 0; i < raw_n || i == 0;) {
        size_t n = raw_n - i > 65535 ? 65535 : raw_n - i;
        z[o++] = i + n >= raw_n; z[o++] = n & 255; z[o++] = n >> 8; z[o++] = ~n & 255; z[o++] = (~n >> 8) & 255;
        memcpy(z + o, raw + i, n); o += n; i += n;
        if (!n) break;
    }
    for (i = 0; i < raw_n; i++) { a = (a + raw[i]) % 65521; b = (b + a) % 65521; }
    be32(z + o, b << 16 | a); o += 4;
    fwrite("\x89PNG\r\n\x1a\n", 1, 8, f);
    be32(hdr, W); be32(hdr + 4, H); hdr[8] = 8; hdr[9] = 2; hdr[10] = hdr[11] = hdr[12] = 0;
    chunk(f, "IHDR", hdr, 13); chunk(f, "IDAT", z, o); chunk(f, "IEND", NULL, 0);
    fclose(f); free(raw); free(z);
}

/* ---- main ---- */
int main(int argc, char **argv) {
    int i, j, crop = 0, cw = 0, chh = 0, ids = 0, size;
    const char *pack = NULL, *bake = NULL;
    if (argc < 6) { fprintf(stderr, "usage: isomap_render SCENE TILES.BIN OUT.PNG SIZE CURRENT_ROOM [-frame N] [-crop W H] [-ids] [-tscale N] [-mark R X Y g|y|r] [-status K o|i|m|b] [-pack MAP.BIN] [-game] [-layout SEED.map]\n"
                                    "       isomap_render MAP.BIN - OUT.PNG SIZE CURRENT_ROOM [-layout LAYOUT.map] [options]   (the packed game map: 8x4 and smaller;\n"
                                    "       its layout: LAYOUT.map, else layout.map next to MAP.BIN)\n"); return 2; }
    size = -1;
    for (i = 0; i < 9; i++) if (!strcmp(argv[4], SIZES[i])) size = i;
    if (size < 0) size = atoi(argv[4]);
    if (!strcmp(argv[2], "-")) {   /* (the packed map: map.bin's pictures with a layout: -layout FILE, else layout.map next to map.bin) */
        char lp[1024]; const char *sl = strrchr(argv[1], '/'), *bs = strrchr(argv[1], '\\');
        if (bs > sl) sl = bs;
        snprintf(lp, sizeof lp, "%.*slayout.map", sl ? (int)(sl - argv[1] + 1) : 0, argv[1]);
        for (i = 6; i + 1 < argc; i++) if (!strcmp(argv[i], "-layout")) snprintf(lp, sizeof lp, "%s", argv[i + 1]);
        if (imap_load(argv[1]) || imap_load_layout(lp)) return 1;
    }
    else if (imap_read_scene(argv[1], argv[2])) return 1;
    for (i = 6; i < argc; i++) {
        if (!strcmp(argv[i], "-frame") && i + 1 < argc) FRAME = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-crop") && i + 2 < argc) { crop = 1; cw = atoi(argv[++i]); chh = atoi(argv[++i]); }
        else if (!strcmp(argv[i], "-ids")) ids = 1;
        else if (!strcmp(argv[i], "-noborder")) no_border = 1;   /* (the debug map of one area, showing no borders) */
        else if (!strcmp(argv[i], "-game")) { imap_prop = 1; imap_still = 1; }   /* (as the game draws its map: nothing animated (the one-way stripes stand,
            the current room's border bright), so it lines up with how it looks in the game; the boxes round every room and
            the blue longest line stay in the preview; the compass stays) */
        else if (!strcmp(argv[i], "-prop")) imap_prop = 1;   /* (below 8 x 4: 8 x 4 in proportion, as the game's map) */
        else if (!strcmp(argv[i], "-tscale") && i + 1 < argc) TS = atof(argv[++i]);
        else if (!strcmp(argv[i], "-bake") && i + 1 < argc) bake = argv[++i];   /* (the outlines baked for this layout: OUT.bake,
            isomap_game.py; OUT.PNG is not written) */
        else if (!strcmp(argv[i], "-pack") && i + 1 < argc) pack = argv[++i];   /* (the packed game map, src/map/isomap_game.py) */
        else if (!strcmp(argv[i], "-layout") && i + 1 < argc) i++;   /* (the packed map's layout: read above; a save's Seeds/<seed>.map,
            src/map/isomap_seed.py) */
        else if (!strcmp(argv[i], "-mark") && i + 4 < argc && NMK < 1024) {
            MK[NMK].room = atoi(argv[i + 1]); MK[NMK].x = atoi(argv[i + 2]); MK[NMK].y = atoi(argv[i + 3]);
            MK[NMK].col = argv[i + 4][0] == 'g' ? C_GREEN : argv[i + 4][0] == 'y' ? C_YELLOW : argv[i + 4][0] == 'b' ? C_BLUE : argv[i + 4][0] == 'a' ? C_GRAY : C_RED; NMK++; i += 4;
        } else if (!strcmp(argv[i], "-status") && i + 2 < argc) {
            int k = atoi(argv[i + 1]); char s = argv[i + 2][0];
            if (k >= 0 && k < NC) C[k].status = s == 'i' ? S_IMPORTANT : s == 'm' ? S_MAYBE : s == 'b' ? S_BLOCKED : S_OPEN;
            i += 2;
        }
    }
    if (pack) {
        if (imap_pack(pack)) return 1;
        fprintf(stderr, "%s: packed map, %d rooms, %d tiles, %d connections\n", pack, NR, NT, NC);
        return 0;
    }
    if (bake) {   /* (at 16 x 8: the cells are the same at every size; a closer size gave no closer outlines, 4x the time) */
        imap_longest = 0;
        if (imap_bake(bake, 2, atoi(argv[5]))) return 1;
        fprintf(stderr, "%s: the outlines baked (%d x %d cells)\n", bake, BKR_w, BKR_h);
        return 0;
    }
    if (imap_prepare(size, atoi(argv[5]))) return 1;
    {
        if (getenv("ROOM_DBG")) for (i = 0; i < NR; i++) if (reach[i]) {   /* (each room's box on screen, px: to crop a picture by room id) */
            fprintf(stderr, "roombox %d %.0f %.0f %.0f %.0f\n", R[i].id, OX + (G[i].X0 - G[i].Y1) * CW / 2, OY + (G[i].X0 + G[i].Y0) * CH / 2 - room_lift_px(i),
                    OX + (G[i].X1 - G[i].Y0) * CW / 2, OY + (G[i].X1 + G[i].Y1) * CH / 2);
            fprintf(stderr, "roomorg %d %.1f %.1f\n", R[i].id, OX + (R[i].px - R[i].py) * CW / 2, OY + (R[i].px + R[i].py) * CH / 2);   /* (its
                tile 0,0's world point on screen: src/map/map_editor.py places the room's picture by it) */
        }
        for (i = 0; i < NC; i++) if (C[i].mode == M_STAIR) {   /* (each stair's length on screen) */
            int a = room_ix[C[i].ra], b = room_ix[C[i].rb];
            if (!reach[a] || !reach[b]) continue;
            double X, Y, Xb, Yb, y1, y2, x1, x2;
            stair_ends(i, &X, &Y, &Xb, &Yb);
            y1 = scr_y(a, X, Y, 0); x1 = scr_x(a, X, Y); y2 = scr_y(b, Xb, Yb, 0); x2 = scr_x(b, Xb, Yb);
            fprintf(stderr, "  stair %d - %d: %.0f px, at (%.0f, %.0f) - (%.0f, %.0f)\n", C[i].ra, C[i].rb, fabs(y2 - y1), x1, y1, x2, y2);
        }
    }
    {
        int w = IMAP_W, h = IMAP_H; double ox = 0, oy = 0;
        if (crop) {   /* centred on the current room */
            double x, y; int ci = room_ix[cur_room];
            room_centre(ci, &x, &y);
            ox = x - cw / 2; oy = y - chh / 2; w = cw; h = chh;
        }
        if ((double)w * h > 400e6) { fprintf(stderr, "picture %d x %d too big: use -crop\n", w, h); return 1; }
        imap_render(w, h, ox, oy, ids);
    }
    write_png(argv[3]);
    fprintf(stderr, "%s: %d x %d, size %s (mode %s), current room %d, %d rooms reached\n", argv[3], W, H, SIZES[SZ], MODE_A ? "A" : "B", cur_room,
            (int)({ int n = 0; for (i = 0; i < NR; i++) n += reach[i]; n; }));
    return 0;
}

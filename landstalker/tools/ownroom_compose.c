/* ownroom_compose.c -- composes an OWN ROOM in the game from a room file (roomkit/rooms/ json format) and the room kit catalogue
   (build/roomkit.cat, tools/roomkit_cat.py, cut from the player's ROM once).  C port of tools/roomstairs.py paint + roomterrain.py
   (cast / world_of / straight_block) + roomvillage.py compose + ownroom_export.py export (height map words, exits, start, light parts);
   room editor plan 'Room editor in the Mod Workshop', user decision 2026-12-09 'A' (the game draws the room itself, live for the editor).
   Must give the same room as the Python composer: tools/ownroom_compose_check.py compares both (picture after the game's 9 bit rounding,
   heights, z, height map words, exits, start, plant models, light rows).
   Standalone test build: cc -O2 -DLK_COMPOSE_MAIN tools/ownroom_compose.c -lm -o build/ownroom_compose
   Everything is static: the file is included where it is used (func_table.c: own rooms at start, platform_sdl.c: the room editor page).
   usage (test): build/ownroom_compose CAT ROOM.json OUT.lkroom [ROOM_NUMBER TEMPLATE]  -> the same .lkroom (version 7) as ownroom_export.py */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <ctype.h>
#define LKR_MAXG 256              /* grounds with a frame slot (was 64 until 2026-12-12) */
#define LKR_NAFR (LKR_MAXG + 8)       /* afr: the frame shown per ground (0 .. LKR_MAXG - 1), then per rotating wall set (8) */

/* ------------------------------------------------------------------ tiny JSON reader (objects, arrays, numbers, strings, literals) */
typedef struct lkj { int t; double n; char *s; struct lkj *k, *v, *next; int len; } lkj;   /* t: 0 null 1 num 2 str 3 arr 4 obj 5 true 6 false; arrays / objects: v = first child (objects: k = key node) */
static const char *lkj_p;
static void lkj_ws(void) { while (*lkj_p == ' ' || *lkj_p == '\n' || *lkj_p == '\r' || *lkj_p == '\t') lkj_p++; }
static lkj *lkj_val(void);
static char *lkj_str(void) { const char *a; char *o, *q; if (*lkj_p != '"') return NULL; a = ++lkj_p; while (*lkj_p && *lkj_p != '"') { if (*lkj_p == '\\' && lkj_p[1]) lkj_p++; lkj_p++; }
  o = (char *)malloc((size_t)(lkj_p - a) + 1); q = o; while (a < lkj_p) { if (*a == '\\') { a++;
      if (*a == 'u' && isxdigit((unsigned char)a[1]) && isxdigit((unsigned char)a[2]) && isxdigit((unsigned char)a[3]) && isxdigit((unsigned char)a[4])) { unsigned c = (unsigned)strtoul((char[5]){ a[1], a[2], a[3], a[4], 0 }, NULL, 16); a += 5;   /* \uXXXX (2026-12-18: files written by other tools, e.g. Python's json with its ASCII escapes) -> UTF-8; surrogate halves -> '?' */
        if (c >= 0xD800 && c < 0xE000) *q++ = '?'; else if (c < 0x80) *q++ = (char)c; else if (c < 0x800) { *q++ = (char)(0xC0 | c >> 6); *q++ = (char)(0x80 | (c & 0x3F)); } else { *q++ = (char)(0xE0 | c >> 12); *q++ = (char)(0x80 | ((c >> 6) & 0x3F)); *q++ = (char)(0x80 | (c & 0x3F)); } continue; }
      *q++ = *a == 'n' ? '\n' : *a == 't' ? '\t' : *a; a++; } else *q++ = *a++; } *q = 0; if (*lkj_p) lkj_p++; return o; }
static lkj *lkj_val(void) {
  lkj *j = (lkj *)calloc(1, sizeof *j), **tail; lkj_ws();
  if (*lkj_p == '{' || *lkj_p == '[') { int obj = *lkj_p == '{'; j->t = obj ? 4 : 3; lkj_p++; tail = &j->v; lkj_ws();
    while (*lkj_p && *lkj_p != (obj ? '}' : ']')) { lkj *key = NULL, *c; if (obj) { lkj_ws(); key = (lkj *)calloc(1, sizeof *key); key->t = 2; key->s = lkj_str(); lkj_ws(); if (*lkj_p == ':') lkj_p++; }
      c = lkj_val(); c->k = key; *tail = c; tail = &c->next; j->len++; lkj_ws(); if (*lkj_p == ',') lkj_p++; lkj_ws(); }
    if (*lkj_p) lkj_p++; return j; }
  if (*lkj_p == '"') { j->t = 2; j->s = lkj_str(); return j; }
  if (!strncmp(lkj_p, "true", 4)) { j->t = 5; lkj_p += 4; return j; }
  if (!strncmp(lkj_p, "false", 5)) { j->t = 6; lkj_p += 5; return j; }
  if (!strncmp(lkj_p, "null", 4)) { j->t = 0; lkj_p += 4; return j; }
  { char *e; j->t = 1; j->n = strtod(lkj_p, &e); if (e == lkj_p) { lkj_p++; j->t = 0; } else lkj_p = e; } return j;
}
static lkj *lkj_get(const lkj *o, const char *key) { lkj *c; if (!o || o->t != 4) return NULL; for (c = o->v; c; c = c->next) if (c->k && c->k->s && !strcmp(c->k->s, key)) return c; return NULL; }
static lkj *lkj_at(const lkj *a, int i) { lkj *c; if (!a || a->t != 3) return NULL; for (c = a->v; c && i > 0; c = c->next) i--; return c; }
static int lkj_i(const lkj *a, int i, int def) { lkj *c = lkj_at(a, i); return c && c->t == 1 ? (int)c->n : def; }
static void lkj_free(lkj *j) { lkj *c, *n; if (!j) return; for (c = j->v; c; c = n) { n = c->next; lkj_free(c); } if (j->k) { free(j->k->s); free(j->k); } free(j->s); free(j); }

/* ------------------------------------------------------------------ catalogue */
#define LKC_NONE (-128)
typedef struct { int8_t cfg[8]; uint8_t par; int n; int8_t (*off)[2]; uint16_t *blk; } lkc_piece;
typedef struct { char name[16]; int dir, width, door[2], hs, X0, Y0, N; uint16_t *blk; } lkc_exit;
typedef struct { char name[16]; int fx, fy, htop; int8_t rel[6]; uint8_t side[6]; int n; int16_t (*px)[2]; uint16_t *col; uint8_t *cop; } lkc_stair;
typedef struct { char name[24]; int g, rx, ry, w, h, nfp; uint16_t *pix; int8_t (*fpo)[2]; uint16_t *fpw; int npl, plantcells; uint8_t plm[8]; int16_t plo[8][3];
  int mesh, src[3]; int16_t a[7]; uint32_t su, tn, nc, nf; const int16_t (*cells)[4]; const float *tris; int16_t *zz; int flat, group; char label[32], card[16]; } lkc_elem;   /* flat: lies on the floor (rug, fire pit), drawn before everything; label / card / group: kit pieces (ELNM) */   /* zz (2026-12-22, castle furniture, section ELBX): depth per pixel (16 x height on the view ray, floor 0), from its box; NULL = the plane through its cell */
typedef struct { char key[24], label[32], card[24], origin[32], wall[24]; int group, area, kind, py, px, nf, delay, npic, blocked, wset; uint16_t blk[4], fb[3][4], *bidx, *bpic; int rings; const uint16_t *cpx; } lkc_ground;   /* kind 1 = a ground with a border (tools/roomkit_border.py): bidx[4][512] picture numbers by quadrant + 3 x 3 neighbourhood, bpic npic x 64 pixels */   /* nf frames (water: the room's animated tiles), delay = game loop steps per frame; fb = blocks of frames 1.. */   /* a fill ground (roomkit/grounds.json): pattern py x px (<= 2 x 2) of blocks, repeated per cell; card = variants shown as one card */
typedef struct { unsigned char *buf; int nb; const uint16_t *blocks; int grass; int np; lkc_piece *pc; int nx; lkc_exit *ex; int ns; lkc_stair *st; int ne; lkc_elem *el; char set[24]; int ng; lkc_ground *gr; int ngrp, nar; char grs[16][24], grn[16][32], arn[16][24]; int nws; struct lkc_wset { char name[24]; int step, grass, np, nrot, nrc, rdelay; uint16_t rfrom[4], rot[12][4]; lkc_piece *pc; } ws[32];
  const uint8_t *borgk, *borg; uint32_t nborgk;   /* BORG (texture mods in own rooms, tools/roomkit_cat.py Blocks.borg): keys (u32 key, u16 palette room, u16 0), per block 256 x u32 origin */
  int nld; struct lkc_ladder { char name[16], label[32]; const uint16_t *mid, *bot; } ld[8];   /* LADR (roomkit/ladders.json): ladder styles, two 16 x 16 pieces (0xFFFF = see-through) */
  int nfl; struct lkc_flame { int el, nf, delay, lx, ly, lz, own, n; uint32_t kind; const uint16_t *px; } *fl;   /* FLAM (2026-12-22): flames of elements, own part: n pixels of 2 + nf words (u, v in the element's picture, colour per frame, 0xFFFF = see-through), light point from the cell's corner */
  int nkw, nto; struct lkc_kwall { char key[24], label[32], origin[32]; int style, nt; const uint16_t *px; struct lkc_kside { int n[7]; const uint16_t *t[7], *skull, *demon; struct { int w, rows, top, ex; const uint16_t *t; } d[2]; } s[2]; } kw[32];   /* KWA3 (2026-12-22): KIT WALLS, style 0 = palace, 1 = castle hall (arches between pillars), 2 = plain bricks; back walls as a grid of 16 x 16 tiles (unfolded), side 0 = right, 1 = left; t: LKW_* lists */
  struct lkc_torch { char key[16], label[32], card[16]; int cw, ch, k0, on, x0[2], y0[2], w[2], h[2]; const uint16_t *px[2]; } to[96];   /* wall pictures: torches, castle paintings / windows / candles ... (pixels from the foot point; cw x ch cells, k0 = usual row); their flames = fl with el 0xFF00 | torch * 2 + side */
  int nks; struct { char key[16], label[32], card[16]; } ks[16];   /* KSTA: step stairs (wood, planks, logs): 2 cells wide, one row per step, elements _<key>_<k> */
  struct { int x0, y0, w, h; const uint16_t *px; } cs[5];   /* CSTR (2026-12-22): the carpet stair: start, step, under, top, post (px NULL = not in this catalogue) */
  int nhs; struct lkc_house { char key[24], label[32]; int r0, dz, foot, low, style, np; struct { int w, h, off; const uint16_t *px; } pc[56]; lkc_elem *mesh; } hs[4];   /* mesh: the light model of a building of fixed size (style 3, the church) */   /* HOUS (roomkit/houses.json, 2026-12-21): house kits, pieces in the order of LKH_* below; walls unfolded (w columns x h rows above the foot line, column by column), roof tiles / wood also column by column, rows from the top */
  int nbw; uint8_t bwp[13]; struct lkc_bwall { char key[24], label[32], origin[32], floor[24]; const uint16_t *bg, *mi, *fg; } bw[8];
  int nfig; struct lkc_fig { int type; char key[24], label[32]; struct { int x0, y0, w, h; const uint16_t *px; } pose[4], walk[4][3]; int walks, speed, group; } *fig; } lkc_cat;   /* fig: FIGURES (FIGS, roomkit/figures.json): own figure table of own rooms; pose r = facing (rotation r << 6), origin = the figure's centre on the floor */   /* bw: BACK WALLS (BWAL, roomkit/backwalls.json): bwp = F, O, NS, idx, idy, rd0, rd1, ld0, ld1, mx0, mx1, shift, N; maps N x N block ids by source block (0xFFFF none) */   /* rot: rotating palette colours (magma glow), step x colour */   /* ws: extra wall sets (WALS), a ground's wset = index or -1 */

static void lkc_free(lkc_cat *c) { int i; if (!c) return; free(c->fig); free(c->fl); for (i = 0; i < 4; i++) free(c->hs[i].mesh); for (i = 0; i < c->np; i++) { free(c->pc[i].off); free(c->pc[i].blk); } for (i = 0; i < c->nx; i++) free(c->ex[i].blk);
  for (i = 0; i < c->ns; i++) { free(c->st[i].px); free(c->st[i].col); free(c->st[i].cop); } for (i = 0; i < c->ne; i++) { free(c->el[i].zz); free(c->el[i].pix); free(c->el[i].fpo); free(c->el[i].fpw); }
  free(c->pc); free(c->ex); free(c->st); free(c->el); if (c->gr) for (i = 0; i < c->ng; i++) { free(c->gr[i].bidx); free(c->gr[i].bpic); } { int w, q; for (w = 0; w < c->nws; w++) { for (q = 0; q < c->ws[w].np; q++) { free(c->ws[w].pc[q].off); free(c->ws[w].pc[q].blk); } free(c->ws[w].pc); } } free(c->gr); free(c->buf); free(c); }
#define RD(T, v) do { if (p + sizeof(T) > e) goto bad; memcpy(&(v), p, sizeof(T)); p += sizeof(T); } while (0)
static lkc_cat *lkc_load(const char *path) {
  FILE *f = fopen(path, "rb"); long sz; lkc_cat *c; const unsigned char *p, *e, *se; int i, k;
  if (!f) return NULL; fseek(f, 0, SEEK_END); sz = ftell(f); fseek(f, 0, SEEK_SET);
  c = (lkc_cat *)calloc(1, sizeof *c); c->buf = (unsigned char *)malloc((size_t)sz);
  if (!c->buf || fread(c->buf, 1, (size_t)sz, f) != (size_t)sz || sz < 16 || memcmp(c->buf, "LKCAT001", 8)) { fclose(f); lkc_free(c); return NULL; }
  fclose(f); p = c->buf + 8; e = c->buf + sz;
  while (p + 8 <= e) { char tag[5]; uint32_t L; memcpy(tag, p, 4); tag[4] = 0; memcpy(&L, p + 4, 4); p += 8; se = p + L; if (se > e) goto bad;
    if (!strcmp(tag, "BLKS")) { uint32_t n; RD(uint32_t, n); c->nb = (int)n; c->blocks = (const uint16_t *)p; }
    else if (!strcmp(tag, "BORG")) { uint32_t n; RD(uint32_t, n); if (p + 8 * (size_t)n + 1024 * (size_t)c->nb <= se) { c->nborgk = n; c->borgk = p; c->borg = p + 8 * (size_t)n; } }   /* (an older catalogue has none: no texture mods in own rooms) */
    else if (!strcmp(tag, "TERR")) { uint16_t gr; uint32_t n; memcpy(c->set, p, 24); c->set[23] = 0; p += 24; RD(uint16_t, gr); c->grass = gr; RD(uint32_t, n); c->np = (int)n; c->pc = (lkc_piece *)calloc(n + 1, sizeof *c->pc);
      for (i = 0; i < c->np; i++) { lkc_piece *q = &c->pc[i]; uint16_t m; memcpy(q->cfg, p, 8); p += 8; RD(uint8_t, q->par); RD(uint16_t, m); q->n = m; q->off = (int8_t (*)[2])malloc(2 * (size_t)m + 1); q->blk = (uint16_t *)malloc(2 * (size_t)m + 2);
        for (k = 0; k < m; k++) { RD(int8_t, q->off[k][0]); RD(int8_t, q->off[k][1]); RD(uint16_t, q->blk[k]); } } }
    else if (!strcmp(tag, "EXIT")) { uint32_t n; RD(uint32_t, n); c->nx = (int)n; c->ex = (lkc_exit *)calloc(n + 1, sizeof *c->ex);
      for (i = 0; i < c->nx; i++) { lkc_exit *x = &c->ex[i]; uint8_t d, w; int16_t a[5]; uint16_t N; memcpy(x->name, p, 16); x->name[15] = 0; p += 16; RD(uint8_t, d); RD(uint8_t, w); for (k = 0; k < 5; k++) RD(int16_t, a[k]); RD(uint16_t, N);
        x->dir = d; x->width = w; x->door[0] = a[0]; x->door[1] = a[1]; x->hs = a[2]; x->X0 = a[3]; x->Y0 = a[4]; x->N = N; x->blk = (uint16_t *)malloc(2 * (size_t)N * N); for (k = 0; k < N * N; k++) RD(uint16_t, x->blk[k]); } }
    else if (!strcmp(tag, "STAI")) { uint32_t n; RD(uint32_t, n); c->ns = (int)n; c->st = (lkc_stair *)calloc(n + 1, sizeof *c->st);
      for (i = 0; i < c->ns; i++) { lkc_stair *s = &c->st[i]; int16_t a[3]; uint32_t m; memcpy(s->name, p, 16); s->name[15] = 0; p += 16; for (k = 0; k < 3; k++) RD(int16_t, a[k]); s->fx = a[0]; s->fy = a[1]; s->htop = a[2];
        for (k = 0; k < 6; k++) RD(int8_t, s->rel[k]); for (k = 0; k < 6; k++) RD(uint8_t, s->side[k]); RD(uint32_t, m); s->n = (int)m;
        s->px = (int16_t (*)[2])malloc(4 * (size_t)m + 4); s->col = (uint16_t *)malloc(2 * (size_t)m + 2); s->cop = (uint8_t *)malloc((size_t)m + 1);
        for (k = 0; k < s->n; k++) { RD(int16_t, s->px[k][0]); RD(int16_t, s->px[k][1]); RD(uint16_t, s->col[k]); RD(uint8_t, s->cop[k]); } } }
    else if (!strcmp(tag, "ELEM")) { uint32_t n; RD(uint32_t, n); c->ne = (int)n; c->el = (lkc_elem *)calloc(n + 1, sizeof *c->el);
      for (i = 0; i < c->ne; i++) { lkc_elem *m = &c->el[i]; int16_t a[5]; uint16_t nf; uint8_t npl, pc, me; memcpy(m->name, p, 24); m->name[23] = 0; p += 24; for (k = 0; k < 5; k++) RD(int16_t, a[k]); RD(uint16_t, nf);
        m->g = a[0]; m->rx = a[1]; m->ry = a[2]; m->w = a[3]; m->h = a[4]; m->nfp = nf; m->pix = (uint16_t *)malloc(2 * (size_t)m->w * m->h + 2); for (k = 0; k < m->w * m->h; k++) RD(uint16_t, m->pix[k]);
        m->fpo = (int8_t (*)[2])malloc(2 * (size_t)nf + 2); m->fpw = (uint16_t *)malloc(2 * (size_t)nf + 2); for (k = 0; k < (int)nf; k++) { RD(int8_t, m->fpo[k][0]); RD(int8_t, m->fpo[k][1]); RD(uint16_t, m->fpw[k]); }
        RD(uint8_t, npl); RD(uint8_t, pc); m->npl = npl > 8 ? 8 : npl; m->plantcells = pc; for (k = 0; k < npl; k++) { uint8_t md; int16_t o[3]; RD(uint8_t, md); RD(int16_t, o[0]); RD(int16_t, o[1]); RD(int16_t, o[2]); if (k < 8) { m->plm[k] = md; memcpy(m->plo[k], o, sizeof o); } }
        RD(uint8_t, me); m->mesh = me;
        if (me) { int16_t s3[3]; for (k = 0; k < 3; k++) RD(int16_t, s3[k]); m->src[0] = s3[0]; m->src[1] = s3[1]; m->src[2] = s3[2]; for (k = 0; k < 7; k++) RD(int16_t, m->a[k]);
          RD(uint32_t, m->su); RD(uint32_t, m->tn); RD(uint32_t, m->nc); m->cells = (const int16_t (*)[4])p; p += 8 * m->nc; RD(uint32_t, m->nf); m->tris = (const float *)p; p += 4 * m->nf; if (p > e) goto bad; } } }
    else if (!strcmp(tag, "FLAM")) { uint16_t n; RD(uint16_t, n); c->nfl = n; c->fl = (struct lkc_flame *)calloc((size_t)n + 1, sizeof *c->fl);
      for (i = 0; i < n; i++) { struct lkc_flame *q = &c->fl[i]; uint16_t h3[3]; int16_t l4[4]; uint32_t np; for (k = 0; k < 3; k++) RD(uint16_t, h3[k]); for (k = 0; k < 4; k++) RD(int16_t, l4[k]); RD(uint32_t, q->kind); RD(uint32_t, np);
        q->el = h3[0]; q->nf = h3[1] < 1 ? 1 : h3[1]; q->delay = h3[2] < 1 ? 1 : h3[2]; q->lx = l4[0]; q->ly = l4[1]; q->lz = l4[2]; q->own = l4[3]; q->n = (int)np; q->px = (const uint16_t *)p; p += (size_t)np * 2 * (2 + (size_t)q->nf); if (p > se) goto bad; } }
    else if (!strcmp(tag, "KWA4")) { uint8_t m; int w, q, s2; RD(uint8_t, m); c->nkw = m > 32 ? 32 : m;   /* kit walls (roomkit/kitwalls.json, tools/roomkit_cat.py kit_walls) */
      for (w = 0; w < c->nkw; w++) { struct lkc_kwall *K = &c->kw[w]; uint16_t n; if (p + 88 > se) goto bad; memcpy(K->key, p, 24); K->key[23] = 0; memcpy(K->label, p + 24, 32); K->label[31] = 0; memcpy(K->origin, p + 56, 32); K->origin[31] = 0; p += 88;
        { uint8_t st; RD(uint8_t, st); K->style = st; } RD(uint16_t, n); K->nt = n; K->px = (const uint16_t *)p; p += 512 * (size_t)n; if (p > se) goto bad;
        for (s2 = 0; s2 < 2; s2++) { struct lkc_kside *S = &K->s[s2]; uint8_t b4[4];
          for (q = 0; q < 7; q++) { uint8_t nn; RD(uint8_t, nn); S->n[q] = nn; S->t[q] = (const uint16_t *)p; p += 2 * (size_t)nn; if (p > se) goto bad; }
          S->skull = (const uint16_t *)p; p += 8; S->demon = (const uint16_t *)p; p += 50; if (p > se) goto bad; for (k = 0; k < 2; k++) { for (q = 0; q < 4; q++) RD(uint8_t, b4[q]); S->d[k].w = b4[0]; S->d[k].rows = b4[1]; S->d[k].top = b4[2]; S->d[k].ex = b4[3];   /* d: 0 = the door, 1 = the narrow one (w 0 = none) */
            S->d[k].t = (const uint16_t *)p; p += 2 * (size_t)S->d[k].w * (S->d[k].rows + (S->d[k].top ? 1 : 0)); if (p > se) goto bad; } } }
      RD(uint8_t, m); c->nto = m > 96 ? 96 : m;
      for (w = 0; w < c->nto; w++) { struct lkc_torch *T = &c->to[w]; if (p + 64 > se) goto bad; memcpy(T->key, p, 16); T->key[15] = 0; memcpy(T->label, p + 16, 32); T->label[31] = 0; memcpy(T->card, p + 48, 16); T->card[15] = 0; p += 64; { uint8_t b4[4]; for (q = 0; q < 4; q++) RD(uint8_t, b4[q]); T->cw = b4[0] < 1 ? 1 : b4[0]; T->ch = b4[1] < 1 ? 1 : b4[1]; T->k0 = b4[2]; T->on = b4[3] < c->nkw ? b4[3] : 0; }
        for (s2 = 0; s2 < 2; s2++) { int16_t a2; uint16_t b2; RD(int16_t, a2); T->x0[s2] = a2; RD(int16_t, a2); T->y0[s2] = a2; RD(uint16_t, b2); T->w[s2] = b2; RD(uint16_t, b2); T->h[s2] = b2; T->px[s2] = (const uint16_t *)p; p += 2 * (size_t)T->w[s2] * T->h[s2]; if (p > se) goto bad; } } }
    else if (!strcmp(tag, "ELBX")) { uint16_t n; RD(uint16_t, n);   /* castle furniture: the box of each piece (cells along x, y; height in px) -> depth per pixel: the nearest point of the box on the view ray; a part standing higher than the box
                                                                      (headboard, clock, mirror) lies on its back planes */
      for (i = 0; i < n; i++) { uint16_t ei; uint8_t b2[2]; int16_t bh; lkc_elem *m; int u, v; RD(uint16_t, ei); RD(uint8_t, b2[0]); RD(uint8_t, b2[1]); RD(int16_t, bh); if (ei >= c->ne) continue; m = &c->el[ei]; m->flat = bh == 0; free(m->zz); m->zz = (int16_t *)malloc(2 * (size_t)m->w * m->h + 2);
        for (v = 0; v < m->h; v++) for (u = 0; u < m->w; u++) { const double a = (m->rx + u + .5) / 16, b = (m->ry + v + .5) / 8, zx = -(b + a) / 2, zy = -(b - a) / 2; double z = bh / 16.0; if (b2[0] + zx < z) z = b2[0] + zx; if (b2[1] + zy < z) z = b2[1] + zy;
          if (z < zx + .1) z = zx + .1; if (z < zy + .1) z = zy + .1; m->zz[v * m->w + u] = (int16_t)nearbyint(16 * z); } } }
    else if (!strcmp(tag, "ELNM")) { uint16_t n, ei; RD(uint16_t, n); for (i = 0; i < n; i++) { RD(uint16_t, ei); if (p + 49 > se) goto bad; if (ei < c->ne) { lkc_elem *m = &c->el[ei]; memcpy(m->label, p, 32); m->label[31] = 0; memcpy(m->card, p + 32, 16); m->card[15] = 0; m->group = p[48]; } p += 49; } }
    else if (!strcmp(tag, "KSTA")) { uint8_t m; RD(uint8_t, m); for (i = 0; i < m; i++) { if (p + 64 > se) goto bad; if (i < 16) { memcpy(c->ks[i].key, p, 16); c->ks[i].key[15] = 0; memcpy(c->ks[i].label, p + 16, 32); c->ks[i].label[31] = 0; memcpy(c->ks[i].card, p + 48, 16); c->ks[i].card[15] = 0; c->nks = i + 1; } p += 64; } }
    else if (!strcmp(tag, "CSTR")) { uint8_t m; int w; RD(uint8_t, m); for (w = 0; w < m; w++) { int16_t a2; uint16_t b2; int q[4]; RD(int16_t, a2); q[0] = a2; RD(int16_t, a2); q[1] = a2; RD(uint16_t, b2); q[2] = b2; RD(uint16_t, b2); q[3] = b2; if (p + 2L * q[2] * q[3] > se) goto bad;
        if (w < 5) { c->cs[w].x0 = q[0]; c->cs[w].y0 = q[1]; c->cs[w].w = q[2]; c->cs[w].h = q[3]; c->cs[w].px = (const uint16_t *)p; } p += 2L * q[2] * q[3]; } }
    else if (!strcmp(tag, "GRN8")) { uint32_t n; uint8_t m; RD(uint8_t, m); c->ngrp = m > 16 ? 16 : m;
      for (i = 0; i < m; i++) { if (p + 56 > e) goto bad; if (i < 16) { memcpy(c->grs[i], p, 24); c->grs[i][23] = 0; memcpy(c->grn[i], p + 24, 32); c->grn[i][31] = 0; } p += 56; }
      RD(uint8_t, m); c->nar = m > 16 ? 16 : m; for (i = 0; i < m; i++) { if (p + 24 > e) goto bad; if (i < 16) { memcpy(c->arn[i], p, 24); c->arn[i][23] = 0; } p += 24; }
      RD(uint32_t, n); c->ng = (int)n; c->gr = (lkc_ground *)calloc(n + 1, sizeof *c->gr);
      for (i = 0; i < c->ng; i++) { lkc_ground *g = &c->gr[i]; uint8_t a5[6]; if (p + 112 > e) goto bad; memcpy(g->key, p, 24); g->key[23] = 0; memcpy(g->label, p + 24, 32); g->label[31] = 0;
        memcpy(g->card, p + 56, 24); g->card[23] = 0; memcpy(g->origin, p + 80, 32); g->origin[31] = 0; p += 112; for (k = 0; k < 6; k++) RD(uint8_t, a5[k]); g->blocked = a5[5] & 1; if (p + 24 > e) goto bad; memcpy(g->wall, p, 24); g->wall[23] = 0; p += 24; g->wset = -1;
        g->group = a5[0]; g->area = a5[1]; g->kind = a5[2]; g->py = a5[3] < 1 ? 1 : a5[3] > 2 ? 2 : a5[3]; g->px = a5[4] < 1 ? 1 : a5[4] > 2 ? 2 : a5[4]; g->nf = 1; g->delay = 1;
        if (g->kind == 2) { uint8_t b2[2]; RD(uint8_t, b2[0]); RD(uint8_t, b2[1]); g->rings = b2[0]; g->npic = b2[1]; g->cpx = (const uint16_t *)p; p += 512 * (size_t)g->npic; if (p > se) goto bad; continue; }   /* whole cell pictures (palace floors) */
        if (g->kind == 1) { uint16_t np, dl; uint8_t nf; RD(uint16_t, np); RD(uint8_t, nf); RD(uint16_t, dl); g->npic = np; g->nf = nf < 1 ? 1 : nf; g->delay = dl < 1 ? 1 : dl; if (p + 2 * 2048 + 128L * g->nf * np > e) goto bad;
          g->bidx = (uint16_t *)malloc(2 * 2048); g->bpic = (uint16_t *)malloc(128 * (size_t)g->nf * np + 2); memcpy(g->bidx, p, 2 * 2048); p += 2 * 2048; memcpy(g->bpic, p, 128 * (size_t)g->nf * np); p += 128 * (size_t)g->nf * np;
          for (k = 0; k < 2048; k++) if (g->bidx[k] >= np) g->bidx[k] = 0;
          continue; }
        for (k = 0; k < a5[3] * a5[4]; k++) { uint16_t b; RD(uint16_t, b); if (k < 4) g->blk[k] = b; }
        { uint8_t nf; uint16_t dl; int fr; RD(uint8_t, nf); RD(uint16_t, dl); g->nf = nf < 1 ? 1 : nf > 4 ? 4 : nf; g->delay = dl < 1 ? 1 : dl;
          for (fr = 1; fr < nf; fr++) for (k = 0; k < a5[3] * a5[4]; k++) { uint16_t b; RD(uint16_t, b); if (fr < 4 && k < 4) g->fb[fr - 1][k] = b; } } } }
    else if (!strcmp(tag, "WALS")) { uint8_t m; int w; RD(uint8_t, m); c->nws = m > 32 ? 32 : m;   /* up to 32 wall sets (2026-12-12: 11 with the palette swaps); only the first 8 may rotate (afr LKR_MAXG + 0..7): roomkit_cat writes the rotating ones first */
      for (w = 0; w < m && w < 32; w++) { struct lkc_wset *S = &c->ws[w]; uint8_t st; uint16_t gr; uint32_t n; if (p + 24 > e) goto bad; memcpy(S->name, p, 24); S->name[23] = 0; p += 24; RD(uint8_t, st); S->step = st < 1 ? 1 : st;
        RD(uint16_t, gr); S->grass = gr; RD(uint32_t, n); S->np = (int)n; S->pc = (lkc_piece *)calloc(n + 1, sizeof *S->pc);
        for (i = 0; i < S->np; i++) { lkc_piece *q = &S->pc[i]; uint16_t mm; memcpy(q->cfg, p, 8); p += 8; RD(uint8_t, q->par); RD(uint16_t, mm); q->n = mm; q->off = (int8_t (*)[2])malloc(2 * (size_t)mm + 1); q->blk = (uint16_t *)malloc(2 * (size_t)mm + 2);
          for (k = 0; k < mm; k++) { RD(int8_t, q->off[k][0]); RD(int8_t, q->off[k][1]); RD(uint16_t, q->blk[k]); } }
        { uint8_t nr, nc; uint16_t dl, v; int f2; RD(uint8_t, nr); RD(uint8_t, nc); RD(uint16_t, dl); S->nrot = nr > 12 ? 12 : nr; S->nrc = nc > 4 ? 4 : nc; S->rdelay = dl < 1 ? 1 : dl;
          for (k = 0; k < nc; k++) { RD(uint16_t, v); if (k < 4) S->rfrom[k] = v; }
          for (f2 = 0; f2 < nr; f2++) for (k = 0; k < nc; k++) { RD(uint16_t, v); if (f2 < 12 && k < 4) S->rot[f2][k] = v; } } } }
    else if (!strcmp(tag, "FIGS")) { uint16_t n; int f, r; RD(uint16_t, n); c->nfig = n; c->fig = (struct lkc_fig *)calloc((size_t)n + 1, sizeof *c->fig);
      for (f = 0; f < n; f++) { struct lkc_fig *F = &c->fig[f]; uint8_t t; RD(uint8_t, t); F->type = t; F->walks = 1; F->speed = 1; if (p + 56 > e) goto bad; memcpy(F->key, p, 24); F->key[23] = 0; memcpy(F->label, p + 24, 32); F->label[31] = 0; p += 56;
        for (r = 0; r < 4; r++) { int16_t x0, y0; uint16_t w, h; RD(int16_t, x0); RD(int16_t, y0); RD(uint16_t, w); RD(uint16_t, h); if (p + 2L * w * h > e) goto bad; F->pose[r].x0 = x0; F->pose[r].y0 = y0; F->pose[r].w = w; F->pose[r].h = h; F->pose[r].px = (const uint16_t *)p; p += 2L * w * h; } } }
    else if (!strcmp(tag, "FIGP") && c->fig) { uint16_t n; int f; RD(uint16_t, n); if (p + 2L * n > e) goto bad;   /* walks + speed per figure (2026-12-13, roomkit/figures.json 'walks' / 'speed'), same order as FIGS */
      for (f = 0; f < n && f < c->nfig; f++) { c->fig[f].walks = p[2 * f]; c->fig[f].speed = p[2 * f + 1] ? p[2 * f + 1] : 1; } p += 2L * n; }
    else if (!strcmp(tag, "FIGG") && c->fig) { uint16_t n; int f; RD(uint16_t, n); if (p + n > e) goto bad;   /* group per figure (2026-12-14): 0 = people (editor tab Figures), 1 = enemies (tab Enemies), same order as FIGS */
      for (f = 0; f < n && f < c->nfig; f++) c->fig[f].group = p[f]; p += n; }
    else if (!strcmp(tag, "FIGW") && c->fig) { uint16_t n; int f, r, k; RD(uint16_t, n);   /* own figures' walk frames 1..3 per facing (2026-12-12, stage 2), same order as FIGS */
      for (f = 0; f < n && f < c->nfig; f++) for (r = 0; r < 4; r++) for (k = 0; k < 3; k++) { struct lkc_fig *F = &c->fig[f]; int16_t x0, y0; uint16_t w, h; RD(int16_t, x0); RD(int16_t, y0); RD(uint16_t, w); RD(uint16_t, h); if (p + 2L * w * h > e) goto bad;
        F->walk[r][k].x0 = x0; F->walk[r][k].y0 = y0; F->walk[r][k].w = w; F->walk[r][k].h = h; F->walk[r][k].px = (const uint16_t *)p; p += 2L * w * h; } }
    else if (!strcmp(tag, "BWAL")) { uint8_t m; int w, N; RD(uint8_t, m); if (p + 13 > e) goto bad; memcpy(c->bwp, p, 13); p += 13; N = c->bwp[12]; c->nbw = m > 8 ? 8 : m;
      for (w = 0; w < m; w++) { if (p + 112 + 6L * N * N > e) goto bad; if (w < 8) { struct lkc_bwall *B = &c->bw[w]; memcpy(B->key, p, 24); B->key[23] = 0; memcpy(B->label, p + 24, 32); B->label[31] = 0; memcpy(B->origin, p + 56, 32); B->origin[31] = 0; memcpy(B->floor, p + 88, 24); B->floor[23] = 0;
          B->bg = (const uint16_t *)(p + 112); B->mi = B->bg + N * N; B->fg = B->mi + N * N; } p += 112 + 6L * N * N; } }
    else if (!strcmp(tag, "HOUS")) {   /* low = picture rows below the ground line (Destel's log stubs), style 0 = Massan (pairs of posts), 1 = Destel (corner posts in the end cells, single posts) */ uint8_t m; int w; RD(uint8_t, m);
      for (w = 0; w < m && w < 4; w++) { struct lkc_house *S = &c->hs[w]; int16_t v; uint16_t np; if (p + 64 > e) goto bad; memcpy(S->key, p, 24); S->key[23] = 0; memcpy(S->label, p + 24, 32); S->label[31] = 0; p += 56;
        RD(int16_t, v); S->r0 = v; RD(int16_t, v); S->dz = v; RD(int16_t, v); S->foot = v; RD(int16_t, v); S->low = v; RD(int16_t, v); S->style = v; RD(uint16_t, np); if (np > 56) goto bad; S->np = np;
        for (k = 0; k < (int)np; k++) { RD(int16_t, v); S->pc[k].w = v; RD(int16_t, v); S->pc[k].h = v; RD(int16_t, v); S->pc[k].off = v; S->pc[k].px = (const uint16_t *)p; p += 2L * S->pc[k].w * S->pc[k].h; if (p > e) goto bad; }
        if (S->style == 3) { lkc_elem *m = (lkc_elem *)calloc(1, sizeof *m); int16_t a; S->mesh = m; for (k = 0; k < 3; k++) { RD(int16_t, a); m->src[k] = a; } for (k = 0; k < 7; k++) RD(int16_t, m->a[k]);   /* the church: its measured light model, as in ELEM */
          RD(uint32_t, m->su); RD(uint32_t, m->tn); RD(uint32_t, m->nc); m->cells = (const int16_t (*)[4])p; p += 8 * m->nc; RD(uint32_t, m->nf); m->tris = (const float *)p; p += 4 * m->nf; if (p > e) goto bad; m->mesh = 1; }
        c->nhs = w + 1; } }
    else if (!strcmp(tag, "LADR")) { uint8_t m; int w; RD(uint8_t, m); c->nld = m > 8 ? 8 : m;
      for (w = 0; w < m; w++) { if (p + 48 + 1024 > e) goto bad; if (w < 8) { struct lkc_ladder *D = &c->ld[w]; memcpy(D->name, p, 16); D->name[15] = 0; memcpy(D->label, p + 16, 32); D->label[31] = 0;
          D->mid = (const uint16_t *)(p + 48); D->bot = D->mid + 256; } p += 48 + 1024; } }
    p = se; }
  if (c->gr) for (i = 0; i < c->ng; i++) { int w; for (w = 0; w < c->nws; w++) if (c->gr[i].wall[0] && !strcmp(c->gr[i].wall, c->ws[w].name)) c->gr[i].wset = w; }   /* a ground's own wall set */
  return c;
 bad: fprintf(stderr, "roomkit: catalogue %s damaged\n", path); lkc_free(c); return NULL;
}
#undef RD
static const uint16_t *lkc_block(const lkc_cat *c, int id) { return (id >= 0 && id < c->nb) ? c->blocks + 256 * (size_t)id : NULL; }
static uint32_t lkc_borg(const lkc_cat *c, int id, int uv) { uint32_t o = 0; if (c->borg && id >= 0 && id < c->nb && uv >= 0 && uv < 256) memcpy(&o, c->borg + 4 * ((size_t)id * 256 + (size_t)uv), 4); return o; }   /* texture mods: the origin of a catalogue block pixel ((key + 1) << 9 | layer << 8 | pixel; 0 = none) */

/* ------------------------------------------------------------------ the room being composed */
#define LKR_N 74   /* cells are kept in GAME coordinates (room file cell + 12): -12 .. 61 */
#define LKR_NFL 96   /* flames of the catalogue (elements + wall pictures) */
#define LKR_NONE (-1000)
typedef struct { int H[LKR_N][LKR_N]; } lkr_hmap;   /* floor height per cell, LKR_NONE = not part of the room */
static int lkr_get(const lkr_hmap *m, int x, int y) { x += 12; y += 12; return (x < 0 || y < 0 || x >= LKR_N || y >= LKR_N) ? LKR_NONE : m->H[x][y]; }
static void lkr_set(lkr_hmap *m, int x, int y, int h) { x += 12; y += 12; if (x >= 0 && y >= 0 && x < LKR_N && y < LKR_N) m->H[x][y] = h; }

/* height function used by cast: kinds 0 = the room map, 1 = the room map extended by one row towards +y (front edge fringe), 2 = a straight world */
typedef struct { int kind; const lkr_hmap *m; int axis, k, hi, lo; double zl; } lkr_hf;   /* zl: above every height of this function (0 = 16): the ray starts there (same result, fewer steps) */   /* straight world: axis 0 = 'x' (c.x <= k -> hi), 1 = 'y'; lo == LKR_NONE = void */
static int lkr_H(const lkr_hf *f, int x, int y) {
  int v;
  if (f->kind == 2) return ((f->axis ? y : x) <= f->k) ? f->hi : f->lo;
  v = lkr_get(f->m, x, y);
  if (v == LKR_NONE && f->kind == 1) v = lkr_get(f->m, x, y - 1);
  return v;
}
typedef struct { int ok; char kind; double z; int cx, cy; } lkr_ray;   /* kind 'T' top, 'X' face to +x, 'Y' face to +y */
static lkr_ray lkr_cast(const lkr_hf *f, double sx, double sy) {   /* roomterrain.cast */
  lkr_ray r; double a = sx / 16.0, b = sy / 8.0, x0 = (b + a) / 2.0, y0 = (b - a) / 2.0, pa[40], pb[40], seg[84]; int na = 0, nb2 = 0, ns = 0, i, j, k;
  double z0s[2], zl = (f->zl > 0 && f->zl < 16) ? f->zl : 16.0; z0s[0] = x0; z0s[1] = y0;   /* a segment above zl cannot hold a surface: starting the walk at zl gives the same hit as at 16 */
  for (j = 0; j < 2; j++) { double z0 = z0s[j]; double kk = floor(z0) + 1; double *pp = j ? pb : pa; int *np = j ? &nb2 : &na;
    while (kk - z0 < zl) { if (kk - z0 > 0 && *np < 40) pp[(*np)++] = kk - z0; kk += 1; } }
  seg[ns++] = 0.0; i = 0; k = 0;   /* merge the two ascending lists, drop exact duplicates (python set) */
  while (i < na || k < nb2) { double v; if (k >= nb2 || (i < na && pa[i] < pb[k])) v = pa[i++]; else if (i >= na || pb[k] < pa[i]) v = pb[k++]; else { v = pa[i++]; k++; }
    if (v < zl && (ns == 1 || v != seg[ns - 1])) seg[ns++] = v; }
  seg[ns++] = zl;
  r.ok = 0;
  for (i = ns - 1; i > 0; i--) { double za = seg[i - 1], zb = seg[i]; int cx = (int)floor(x0 + (za + zb) / 2), cy = (int)floor(y0 + (za + zb) / 2), h = lkr_H(f, cx, cy);
    if (h == LKR_NONE || h < za) continue;
    r.ok = 1; r.cx = cx; r.cy = cy;
    if (h < zb) { r.kind = 'T'; r.z = h; return r; }
    r.kind = fabs((x0 + zb) - nearbyint(x0 + zb)) < 1e-9 ? 'X' : 'Y'; r.z = zb; return r; }
  return r;
}
static const int lkr_nb8[8][2] = { {-1, -1}, {0, -1}, {1, -1}, {-1, 0}, {1, 0}, {-1, 1}, {0, 1}, {1, 1} };
static void lkr_config(const lkr_hf *f, int cx, int cy, int8_t *cfg) { int h = lkr_H(f, cx, cy), i; for (i = 0; i < 8; i++) { int v = lkr_H(f, cx + lkr_nb8[i][0], cy + lkr_nb8[i][1]); cfg[i] = v == LKR_NONE ? LKC_NONE : (int8_t)(v - h > 4 ? 4 : v - h < -4 ? -4 : v - h); } }
static int lkr_along(const lkr_hf *f, int cx, int cy, const int8_t *cfg) { int t = ((cfg[3] != 0 && cfg[3] != LKC_NONE) || (cfg[4] != 0 && cfg[4] != LKC_NONE)) ? cy : cx; return (t - lkr_H(f, cx, cy)) & 1; }
static const lkc_piece *lkr_piece(const lkc_cat *c, const int8_t *cfg, int par) { int i; for (i = 0; i < c->np; i++) if (c->pc[i].par == par && !memcmp(c->pc[i].cfg, cfg, 8)) return &c->pc[i]; return NULL; }
static int lkr_poff(const lkc_piece *p, int dX, int dY) { int i; for (i = 0; i < p->n; i++) if (p->off[i][0] == dX && p->off[i][1] == dY) return p->blk[i]; return -2; }   /* -2 = not in the piece */

typedef struct { int kind; int axis, k, hi, lo, foot; } lkr_world;   /* kind 0 none (plain ground), 1 skip (black), 2 world; lo == LKR_NONE + kind 2 = void edge */
static lkr_world lkr_world_of(const lkr_hf *f, const lkr_ray *r, double sx, double sy) {   /* roomterrain.world_of */
  lkr_world w; int c0 = r->cx, c1 = r->cy, h = lkr_H(f, c0, c1), n; double a, b, fx, fy, best = 1e300; lkr_world cand[2 + 4]; double cd[6]; int nc = 0, i;
  memset(&w, 0, sizeof w);
  if (r->kind == 'Y' && lkr_H(f, c0, c1 + 1) == LKR_NONE) { w.kind = 1; return w; }
  if (r->kind == 'X' && lkr_H(f, c0 + 1, c1) == LKR_NONE) { w.kind = 1; return w; }
#define LO(x, y) (lkr_H(f, x, y) != LKR_NONE && lkr_H(f, x, y) < h)
#define HI(x, y) (lkr_H(f, x, y) != LKR_NONE && lkr_H(f, x, y) > h)
#define ADD(d, ax, kk, hh, ll, ft) do { cd[nc] = (d); cand[nc].kind = 2; cand[nc].axis = ax; cand[nc].k = kk; cand[nc].hi = hh; cand[nc].lo = ll; cand[nc].foot = ft; nc++; } while (0)
  if (r->kind == 'Y') { w.kind = 2; w.axis = 1; w.k = c1; w.hi = h; w.lo = lkr_H(f, c0, c1 + 1); return w; }
  if (r->kind == 'X') { w.kind = 2; w.axis = 0; w.k = c0; w.hi = h; w.lo = lkr_H(f, c0 + 1, c1); return w; }
  a = sx / 16.0; b = sy / 8.0; fx = (b + a) / 2 + r->z - c0; fy = (b - a) / 2 + r->z - c1;
  if (lkr_H(f, c0, c1 + 1) == LKR_NONE) ADD(1 - fy, 1, c1, h, LKR_NONE, 0);
  if (LO(c0, c1 + 1)) ADD(1 - fy, 1, c1, h, lkr_H(f, c0, c1 + 1), 0);
  if (LO(c0 + 1, c1)) ADD(1 - fx, 0, c0, h, lkr_H(f, c0 + 1, c1), 0);
  if (HI(c0, c1 - 1)) ADD(fy, 1, c1 - 1, lkr_H(f, c0, c1 - 1), h, 1);
  if (HI(c0 - 1, c1)) ADD(fx, 0, c0 - 1, lkr_H(f, c0 - 1, c1), h, 1);
  if (!nc && HI(c0 - 1, c1 - 1)) { int hh = lkr_H(f, c0 - 1, c1 - 1); ADD(fy, 1, c1 - 1, hh, h, 1); ADD(fx, 0, c0 - 1, hh, h, 1); }
  if (!nc && LO(c0 + 1, c1 + 1)) { int l = lkr_H(f, c0 + 1, c1 + 1); ADD(1 - fy, 1, c1, h, l, 0); ADD(1 - fx, 0, c0, h, l, 0); }
#undef LO
#undef HI
#undef ADD
  w.kind = 0; n = -1;
  for (i = 0; i < nc; i++) {   /* python min over (distance, ('x' | 'y', k, hi, lo[, 'foot'])) */
    int better = 0;
    if (n < 0 || cd[i] < best) better = 1;
    else if (cd[i] == best) { const lkr_world *A = &cand[i], *B = &cand[n];
      if (A->axis != B->axis) better = A->axis < B->axis; else if (A->k != B->k) better = A->k < B->k; else if (A->hi != B->hi) better = A->hi < B->hi;
      else if (A->lo != B->lo) better = (A->lo != LKR_NONE && B->lo != LKR_NONE) ? A->lo < B->lo : 0; else better = A->foot < B->foot; }
    if (better) { n = i; best = cd[i]; } }
  if (n >= 0) w = cand[n];
  return w;
}
static const lkc_piece *lkr_piece_s(const lkc_piece *pcs, int np, const int8_t *cfg, int par) { int i; for (i = 0; i < np; i++) if (pcs[i].par == par && !memcmp(pcs[i].cfg, cfg, 8)) return &pcs[i]; return NULL; }
static int lkr_straight_s(const lkc_cat *c, int ws, const lkr_world *w, int X, int Y, double zf);
static int lkr_straight_s(const lkc_cat *c, int ws, const lkr_world *w, int X, int Y, double zf) {   /* roomterrain.TerrainSet.straight_block: block id, -1 = magenta (missing piece);
     ws >= 0 = a ground's own wall set (WALS, e.g. magma steps 1 unit high: a higher wall = stacked steps, the band of the pixel's height zf) */
  lkr_hf hw; lkr_ray r; int8_t cfg[8]; const lkc_piece *pc; double sx = 16.0 * (X - Y), sy = 8.0 * (X + Y) - 192; int hi = w->hi, lo = w->lo, i, any = 0; const lkc_piece *pcs = ws >= 0 ? c->ws[ws].pc : c->pc; const int npc = ws >= 0 ? c->ws[ws].np : c->np, grass = ws >= 0 ? c->ws[ws].grass : c->grass, st = ws >= 0 ? c->ws[ws].step : 4;
  if (w->kind != 2) return grass;
  hw.kind = 2; hw.m = NULL; hw.axis = w->axis; hw.k = w->k; hw.zl = 0;
  if (lo == LKR_NONE) { hw.hi = hi; hw.lo = LKR_NONE; hw.zl = hi + 1; r = lkr_cast(&hw, sx + 8, sy + 8);
    if (r.ok && r.kind == 'T') { int b; lkr_config(&hw, r.cx, r.cy, cfg); pc = lkr_piece_s(pcs, npc, cfg, lkr_along(&hw, r.cx, r.cy, cfg)); if (pc) { b = lkr_poff(pc, X - (r.cx + 12 - hi), Y - (r.cy + 12 - hi)); return b == -2 ? grass : b; } }
    return grass; }
  if (ws < 0 && hi - lo > 4 && hi - lo < 8 && !w->foot && zf < (lo + hi) / 2.0) { hi = lo + 4; }   /* a wall 5..7 units high (user 2026-12-13: 'unten eine Graswand' at walls of 5): the strip below the upper 4 unit band
       (z < hi - 4, not a foot block) hit the virtual wall's floor = grass; the LOWER HALF of the face takes the BOTTOM 4 unit band instead (the joint in the middle of both bands:
       no lip, no foot shading there; stacked bands gave a dark ledge line, the joint at hi - 4 showed the upper band's foot shading as a seam, both tried) */
  else if (ws < 0) { if (hi - lo != 4) { if (w->foot) { hi = lo + 4; } else { lo = hi - 4; } } }
  else if (hi - lo != st) { if (w->foot || hi - lo < st) { hi = lo + st; } else { int t = lo + st * (int)ceil((zf - lo) / st - 1e-9); if (t > hi) t = hi; if (t < lo + st) t = lo + st; hi = t; lo = t - st; } }
  hw.hi = hi; hw.lo = lo; hw.zl = (hi > lo ? hi : lo) + 1; r = lkr_cast(&hw, sx + 8, sy + 8);
  if (!r.ok) return grass;
  { int h = lkr_H(&hw, r.cx, r.cy); lkr_config(&hw, r.cx, r.cy, cfg); for (i = 0; i < 8; i++) if (cfg[i] != 0 && cfg[i] != LKC_NONE) any = 1;
    if (!any) return grass;
    pc = lkr_piece_s(pcs, npc, cfg, lkr_along(&hw, r.cx, r.cy, cfg)); if (!pc) return -1;
    { int b = lkr_poff(pc, X - (r.cx + 12 - h), Y - (r.cy + 12 - h)); return b == -2 ? -1 : b; } }
}

/* ------------------------------------------------------------------ composed result */
/* an own figure (room file "figures": [{"fig": key, "at": [x, y], "face": 0..3, "name": "...", "move": "stand" | "walk", "speed": 1 | 2 | 4 | 8, "talk": [{"if": "", "pages": ["...", ...]}]}]; user 2026-12-12:
   own table, any number; talk tabs: the rightmost whose flag is set wins (stage 3), stage 1 uses the first tab) */
#define LKR_PAGES 8
typedef struct lkr_figure { int fig, x, y, h, face, move, area, speed, id, sw, swon, hidden; /* 2026-12-28 scenes: id = the number scene steps name it by (0 none), sw / swon = there only while the switch is on / off (-1 always), hidden = a scene step "show" brings it */ char name[48]; int npage; char *page[LKR_PAGES]; } lkr_figure;
static void lkr_figs_free(lkr_figure *f, int n) { int i, k; if (!f) return; for (i = 0; i < n; i++) for (k = 0; k < f[i].npage; k++) free(f[i].page[k]); free(f); }
static int lkr_figure_of(const lkc_cat *c, const char *k) { int i; if (!k) return -1; for (i = 0; i < c->nfig; i++) if (!strcmp(c->fig[i].key, k)) return i; return -1; }
typedef struct { int room, tpl, W, H, U0, V0, sx, sy, sh, nex, npl; uint8_t ex[32][6]; uint16_t hm[74 * 74]; uint16_t *pic; int16_t *z16; uint32_t *org; int16_t (*pl)[5];
  int nrow; int16_t (*rows)[9]; int nmesh; struct { uint32_t su, tn, nc, nf; int16_t (*cells)[4]; float *tris; } *mesh;
  int nanim; struct lkr_anim_px { int32_t i; uint16_t g, pic; uint8_t slot, uv; } *anim; int afr[LKR_NAFR];
  int nfl; struct lkr_flame_px { int32_t i; uint16_t fl, k, bg; int16_t bgz, z; } *fl; int ffr[LKR_NFL];   /* flames (2026-12-22): room pixel, catalogue flame + its pixel, what lies behind it (colour, depth) and the flame's own depth; ffr: the frame shown per catalogue flame */
  int nlt; struct lkr_light { int16_t x, y, z, own; uint32_t kind; } lt[64];   /* the flames' lights, world units */
  int nfig; struct lkr_figure *fig;
  int nfoe; struct lkr_foe { int type, x, y, h, face, wave; } foe[72];   /* wave: 0 = from the start, 1..9 = wave number (2026-12-16) */
  int nlock, cflag; int16_t lock[32][4];
  int nchest; struct lkr_chest { int x, y, h, face, content, gold, mark, after, sw, swon; } chest[16];   /* sw / swon (2026-12-18, SWITCHES): shown only while switch sw (0..207, -1 none) is on (swon 1) / off (0) */
  int16_t lock2[32][3];   /* per locked exit (2026-12-18, SWITCHES): [0] 1 = shut until the room is cleared ("locked"), [1] switch 0..207 (-1 none), [2] the exit is OPEN while that switch is on (1) / off (0) */
  int nplate; struct lkr_plate { int x, y, h, kind, sw, hold, acts, scene, npage; char *page[LKR_PAGES]; } plate[16];   /* FLOOR SWITCHES (2026-12-18, user: 'the switches you jump on, brown then red; they trigger things, also in other rooms'): game cell, floor height, kind 0 round (entity 85) / 1 square (84), switch 0..207 (-1 none), hold 1 = only while Nigel stands on it, acts = LKR_TA_* run when pressed */
  int nplat; struct lkr_plat { int type, x, y, h, n; uint8_t scr[128]; } plat[8];   /* MOVING PLATFORMS (2026-12-19, user: the wooden and the yellow platform, several waypoints): catalogue figures of group 6, the original entity (type 76 / 21 ...) at game cell x, y, height h (floor steps); scr = its behaviour script made from the room file's "path" (the original's commands: SetDir $0A..$0D, MoveNoClip $4F n, MoveUp/DownRelative $30 / $31 n, Pause $00 n, GoTo $12 back), read by the game through the entity's script pointer (tools/patch_ownfoe.py v40) */
  int nlift; struct lkr_lift { int type, x, y, h; } lift[12];   /* THINGS NIGEL LIFTS (2026-12-18, user: crates, vases ... that also press floor switches): catalogue figures of group 4 (roomkit/figures.json 'lift'), entity type, game cell, floor height; loaded as original entities with their liftable bit (tools/patch_ownfoe.py v31) */
  int ntrig; struct lkr_trig { int x0, y0, x1, y1, acts, sw, scene, npage; char *page[LKR_PAGES]; } trig[16];
  uint8_t objc[74 * 74];   /* 2026-12-19: 1 = the cell holds a placed object's footprint (the light extrudes only those: a plain height box is terrain) */ } lkr_room;   /* npage / page (2026-12-18, action 'text'): the text box pages (strdup, freed by lkr_room_free unless taken over) */   /* TRIGGER AREAS (2026-12-17, user: 'Nigel steps on an area -> the doors shut and the fight starts'; general: an area can start any action, more actions later): game cells x0..x1 / y0..y1 (inclusive), acts = bits LKR_TA_* */
#define LKR_TA_SWON 2   /* "switch_on" / "switch_off" (2026-12-18): turn the area's / floor switch's switch on / off (saved with the slot: bit n of the $FF10A6.. pool, shared with the cleared / chest marks) */
#define LKR_TA_SWOFF 4
#define LKR_TA_SCENE 16   /* "scene" (2026-12-28): plays the scene file <rooms>/scenes/scene_<n>.json, "scene": n (tools/patch_ownscene.py) */
#define LKR_TA_TEXT 8   /* "text" (2026-12-18, user's wish list: 'text appears'): the game's text box shows the area's / floor switch's "text" pages (room file "text": ["page", ...]) */
#define LKR_TA_FIGHT 1   /* "fight": the fighting enemies (every wave one later) and the locked exits' gates wait until Nigel first steps on the area */   /* chests (2026-12-16): game cells, floor height, facing, content byte (item 0..$39, $3A gold, $3E life stock, $3F empty), gold amount, 'opened' mark 0..207 ($FF10A6.., -1 none), after = appears when the room is cleared */   /* 2026-12-16 'room cleared': exits locked until every fighting enemy is defeated (door cell in game cells x, y + direction 0 NE 1 SE 2 SW 3 NW + floor height), cflag = the room's 'cleared' bit (room file "clear_flag", 0..207; -1 none; tools/patch_ownfoe.py) */   /* (72 = 6 pages of 12, tools/patch_ownfoe.py) */   /* foe: FIGHTING enemies (2026-12-14, room file figure with "fight": true): real game entities, loaded by tools/patch_ownroom.py (InitialiseSprites) */   /* afr: frame shown per ground (0..63) and per wall set (64..71) */   /* moving ground pixels (water): picture index, ground, pattern slot, pixel in the block */
static int lkr_tpages(const lkj *e, char **page) {   /* the "text" pages of a trigger area / floor switch (2026-12-18) -> strdup'd, count */
  const lkj *tx = lkj_get(e, "text"), *pe; int n = 0;
  for (pe = tx && tx->t == 3 ? tx->v : NULL; pe && n < LKR_PAGES; pe = pe->next) if (pe->s && pe->s[0]) page[n++] = strdup(pe->s);
  return n; }
static int lkr_tacts(const lkj *dd) {   /* the action names of a trigger area / floor switch ("do": [...]) -> LKR_TA_* bits; unknown names are left out (a newer file in an older game) */
  const lkj *de; int a = 0;
  for (de = dd && dd->t == 3 ? dd->v : NULL; de; de = de->next) { if (de->s && !strcmp(de->s, "fight")) a |= LKR_TA_FIGHT; else if (de->s && !strcmp(de->s, "switch_on")) a |= LKR_TA_SWON; else if (de->s && !strcmp(de->s, "switch_off")) a |= LKR_TA_SWOFF; else if (de->s && !strcmp(de->s, "text")) a |= LKR_TA_TEXT; else if (de->s && !strcmp(de->s, "scene")) a |= LKR_TA_SCENE; else fprintf(stderr, "compose: trigger action '%s' unknown, left out\n", de->s ? de->s : "?"); }
  return a; }

/* moving platforms (2026-12-19): waypoints -> the original's behaviour script (commands of SpriteBehaviourTable $09B458; variable length: SetDir 1 byte, the others 2) */
static int lkr_pl_put(uint8_t *s, int n, int c, int p) { if (n + 2 > 120) return n; s[n++] = (uint8_t)c; if (c < 0x0A || c > 0x0D) s[n++] = (uint8_t)p; return n; }
static int lkr_pl_leg(uint8_t *s, int n, int *cx, int *cy, int *ch, int x, int y, int h, int spd, int wait) {   /* one leg to (x, y, h): up first, then x, then y, then down; 16 units per cell / floor step; MoveNoClip $4F (bug test 2026-12-19: MoveRelative $11 stopped at hole cells = walls for entities; the original uses $4F in 160 scripts) */
  int d, k;
  if (h > *ch) for (d = (h - *ch) * 16; d > 0; d -= k) { k = d > 240 ? 240 : d; n = lkr_pl_put(s, n, 0x30, k); }
  if (x != *cx) { n = lkr_pl_put(s, n, x > *cx ? 0x0B : 0x0D, 0); for (d = abs(x - *cx) * 16 / spd; d > 0; d -= k) { k = d > 240 ? 240 : d; n = lkr_pl_put(s, n, 0x4F, k); } }   /* SE = +x, NW = -x */
  if (y != *cy) { n = lkr_pl_put(s, n, y > *cy ? 0x0C : 0x0A, 0); for (d = abs(y - *cy) * 16 / spd; d > 0; d -= k) { k = d > 240 ? 240 : d; n = lkr_pl_put(s, n, 0x4F, k); } }   /* SW = +y, NE = -y */
  if (h < *ch) for (d = (*ch - h) * 16; d > 0; d -= k) { k = d > 240 ? 240 : d; n = lkr_pl_put(s, n, 0x31, k); }
  if (wait > 0) n = lkr_pl_put(s, n, 0x00, wait > 255 ? 255 : wait);
  *cx = x; *cy = y; *ch = h; return n;
}
static int lkr_pl_script(const lkj *fe, int x0, int y0, int h0, uint8_t *s) {   /* "path": [[x, y, h], ...] (file cells, floor steps), "wait": frames at each point (default 60), "loop": "back" (default) | "round", "speed": 1 | 2 */
  lkj *pa = lkj_get(fe, "path"), *wt = lkj_get(fe, "wait"), *lp = lkj_get(fe, "loop"), *sp = lkj_get(fe, "speed"), *e; int px[16], py[16], ph[16], np = 0, n = 0, i, cx = x0, cy = y0, ch = h0;
  const int wait = wt && wt->t == 1 ? (int)wt->n : 60, spd = sp && sp->t == 1 && sp->n >= 2 ? 2 : 1, round = lp && lp->s && !strcmp(lp->s, "round");
  for (e = pa && pa->t == 3 ? pa->v : NULL; e && np < 16; e = e->next) { px[np] = lkj_i(e, 0, x0); py[np] = lkj_i(e, 1, y0); ph[np] = lkj_i(e, 2, h0); np++; }
  if (!np) { s[0] = 0x00; s[1] = 0x00; return 2; }   /* no path: it stands (EB_NULL) */
  if (wait > 0) n = lkr_pl_put(s, n, 0x00, wait > 255 ? 255 : wait);
  for (i = 0; i < np; i++) n = lkr_pl_leg(s, n, &cx, &cy, &ch, px[i], py[i], ph[i], spd, wait);
  if (round) n = lkr_pl_leg(s, n, &cx, &cy, &ch, x0, y0, h0, spd, 0);
  else { for (i = np - 2; i >= 0; i--) n = lkr_pl_leg(s, n, &cx, &cy, &ch, px[i], py[i], ph[i], spd, wait); n = lkr_pl_leg(s, n, &cx, &cy, &ch, x0, y0, h0, spd, 0); }
  if (n > 126) n = 126; s[n] = 0x12; s[n + 1] = (uint8_t)(-n); return n + 2;   /* GoTo back to the start (offset from the GoTo itself, signed byte: a script is at most 128 bytes) */
}
static void lkr_room_free(lkr_room *r) { int i, k; if (!r) return; for (i = 0; i < 16; i++) { for (k = 0; k < r->trig[i].npage; k++) free(r->trig[i].page[k]); for (k = 0; k < r->plate[i].npage; k++) free(r->plate[i].page[k]); } lkr_figs_free(r->fig, r->nfig); free(r->anim); free(r->fl); free(r->pic); free(r->z16); free(r->org); free(r->pl); free(r->rows); for (i = 0; i < r->nmesh; i++) { free(r->mesh[i].cells); free(r->mesh[i].tris); } free(r->mesh); free(r); }

static const lkc_stair *lkr_stair(const lkc_cat *c, const char *n) { int i; for (i = 0; i < c->ns; i++) if (!strcmp(c->st[i].name, n)) return &c->st[i]; return NULL; }
static const lkc_exit *lkr_look(const lkc_cat *c, const char *n) { int i; if (!n) return NULL; for (i = 0; i < c->nx; i++) if (!strcmp(c->ex[i].name, n)) return &c->ex[i]; return NULL; }
static int16_t lkr_qpix[16][32];   /* screen offset (oy, ox + 16) inside a cell top -> quadrant * 64 + pixel number (roomkit_border.QPIX order), -1 = outside */
static void lkr_qpix_init(void) { static int done; int oy, ox, n[4] = { 0, 0, 0, 0 }; if (done) return; done = 1;
  for (oy = 0; oy < 16; oy++) for (ox = -16; ox < 16; ox++) { double a = (ox + 0.5) / 16.0, b = (oy + 0.5) / 8.0, fx = (b + a) / 2, fy = (b - a) / 2; int q;
    lkr_qpix[oy][ox + 16] = -1; if (fx < 0 || fx >= 1 || fy < 0 || fy >= 1) continue; q = (fx >= 0.5) + 2 * (fy >= 0.5); if (n[q] < 64) lkr_qpix[oy][ox + 16] = (int16_t)(q * 64 + n[q]++); } }
static int lkr_bpix(const lkc_cat *c, int gi, int pat, int qn) {   /* a ground with a border: colour of pixel qn (lkr_qpix) for the 3 x 3 pattern, -1 = leave the ground */
  int pic; if (gi < 0 || gi >= c->ng || c->gr[gi].kind != 1 || qn < 0 || pat < 0 || pat > 511) return -1;
  pic = c->gr[gi].bidx[(qn / 64) * 512 + pat]; if (!pic) return -1; { const uint16_t cc = c->gr[gi].bpic[(size_t)pic * c->gr[gi].nf * 64 + qn % 64]; return cc == 0xFFFF ? -1 : cc; } }
static int lkr_ground(const lkc_cat *c, const char *n) { int i; if (!n) return -1; for (i = 0; i < c->ng; i++) if (!strcmp(c->gr[i].key, n)) return i; return -1; }
static const lkc_elem *lkr_elem(const lkc_cat *c, const char *n) { int i; for (i = 0; i < c->ne; i++) if (!strcmp(c->el[i].name, n)) return &c->el[i]; return NULL; }
static int lkr_dir(const char *d) { static const char *n[5] = { "NE", "SE", "SW", "NW", "door" }; int i; if (!d) return 4; for (i = 0; i < 5; i++) if (!strcmp(d, n[i])) return i; return 4; }
static const int lkr_exd[4][2] = { {0, -1}, {1, 0}, {0, 1}, {-1, 0} };

typedef struct { int hdoor; int door[2], corr[2], warp[2], to, to_at[2], dir, i, has, lock, sw, swon, key; const lkc_exit *look; } lkr_col;   /* key (2026-12-19, user: key doors): "key": true = the original locked door (type 108) stands in it until its switch is on; the key turns it on */   /* sw / swon (2026-12-18): "switch": n + "open_when": "on" | "off" = the exit is open only while switch n is on / off */   /* lock: "locked": true = shut until the room is cleared (2026-12-16) */
typedef struct { const lkc_elem *el; int ax, ay, ord; const int16_t *z; int sh; } lkr_item;   /* sh: a stair step's foot height, -1 = the floor of its cell */   /* z: a house (own depth per pixel, lkr_house) */
static int lkr_item_cmp(const void *a, const void *b) { const lkr_item *p = (const lkr_item *)a, *q = (const lkr_item *)b; int s = q->el->flat - p->el->flat; if (s) return s; s = (p->ax + p->ay) - (q->ax + q->ay); if (s) return s; if (p->ax != q->ax) return p->ax - q->ax; return p->ord - q->ord; }

/* HOUSES (2026-12-21, user: houses of any size incl. height, ridge wood and doors / windows set separately): room file "houses": [{"kit": "massan", "at": [x, y] (the back = NW cell), "size": [w, d] (3..),
   "up": n (extra height in steps of 16 px, 0..LKH_UP), "doors": [["S" | "E", cell], ...], "windows": [["S" | "E", cell, storey], ...], "wood": [ridge places] (missing = all)}].
   Cells along a wall: S (front left) from the left end, E (front right) from the front corner.  The picture is laid from the kit's pieces (tools/housestudy) and handed on as an element. */
enum { LKH_SL, LKH_SM, LKH_SR, LKH_EL, LKH_EM, LKH_ER, LKH_SPAIR, LKH_SPAIRR, LKH_SHEAD, LKH_SWIN, LKH_SDOOR, LKH_SDOORL, LKH_EPAIR, LKH_EPOST, LKH_EWIN, LKH_EDOOR, LKH_EDOORL,
       LKH_RIML, LKH_RIMR, LKH_UNDL, LKH_STL0, LKH_STL1, LKH_STR, LKH_LOWR, LKH_FRL, LKH_FRR, LKH_FR2L, LKH_FR2R, LKH_CW0, LKH_CW1, LKH_CE0, LKH_CE1, LKH_CS0, LKH_CS1, LKH_WOOD, LKH_N, LKH_X0, LKH_XN = LKH_X0 + 9 };   /* style 2 (town house): RIML / RIMR = the two roof slopes unfolded, UNDL = the grey top */   /* LKH_N = the rolled ridge (Destel); LKH_X0.. = the EXTRAS (kit_extras.py), LKX_* */
enum { LKX_HOOD, LKX_SHUTTER, LKX_SIGN1, LKX_SIGN2, LKX_SIGN3, LKX_SIGN4, LKX_CLOTH, LKX_BELL, LKX_SKULL, LKX_SMALL, LKX_N };   /* SMALL = the small window of the town houses */
#define LKX_ISDOOR(k) ((k) == LKX_BELL || (k) == LKX_SKULL)   /* belongs to a door */
static const char *const lkx_name[LKX_N] = { "hood", "shutter", "sign_items", "sign_weapons", "sign_inn", "sign_inn_silver", "cloth", "bell", "skull", "window_small" };
#define LKH_UP 6
#define LKH_MAXW 24
typedef struct { int kit, style, x, y, w, d, up, nd, nw, nwood; struct { int8_t side, c, fl; } door[4], win[24]; uint32_t wood; int nx; struct { int8_t kind, side, c, fl; } ex[24]; } lkr_hspec;   /* ex (2026-12-21, room file "extras": [["hood", i, j] (cells of the roof from the back corner: i along the left, j along the right side) | [name, "S" | "E", cell, storey]]): hoods, shutters, signs, cloths; bell / skull belong to the door in that cell */   /* side 0 = S, 1 = E; nwood -1 = every place */
/* style 0 Massan, 1 Destel (log houses, storeys of 32), 2 TOWN HOUSE of Mercator / Ryuma / Verla (2026-12-22, tools/housestudy/town.py: whole wall cells, storeys of 48, no ridge wood, no hoods, at least 4 x 4),
   3 CHURCH of the same towns (one size: kit fields r0 x dz cells, foot / low = the picture's origin; its door = the porch, two cells wide) */
#define LKH_CHDOOR 4   /* the church's door: E wall, cells 3 + 4 from the front corner */
static int lkr_h_sh(const lkr_hspec *h) { return h->style == 2 ? 48 : 32; }   /* storey height */
static int lkr_h_fmax(const lkr_hspec *h) { return h->style == 3 ? 0 : 16 * h->up / lkr_h_sh(h); }   /* the highest storey */
static int lkr_h_min(int style) { return style == 2 ? 4 : 3; }
static int lkr_h_dw(const lkr_hspec *h) { return h->style == 3 ? 2 : 1; }   /* cells a door is wide */
static int lkr_h_has(const lkr_hspec *h, int kind) { return h->style == 3 ? 0 : h->style == 2 ? (kind >= LKX_SIGN1 && kind <= LKX_SIGN3) || kind == LKX_SMALL : kind != LKX_SMALL; }   /* does this house type have the extra? */
static int lkr_h_ridge(const lkr_hspec *h) { return abs(h->w - h->d) + 1; }   /* places for the ridge wood */
static int lkr_h_doorok(const lkr_hspec *h, int side, int c) { const int n = side ? h->d : h->w; if (h->style == 3) return side && c == LKH_CHDOOR; if (h->style) return c >= 1 && c <= n - 2; return n < 5 ? c == n / 2 : (side ? c >= 2 && c <= n - 3 : c >= 2 && c <= n - 3); }   /* clear of the corner posts */
static int lkr_h_span(const lkr_hspec *h, int what, int c, int fl, int *a, int *b) {   /* wall columns [a, b) of a thing at cell c: what -1 door, -2 window, else an extra's kind */
  int o0 = h->style == 1 ? -8 : -9, o1 = 24, i; if (h->style == 2) { o0 = 0; o1 = 16; } else if (what == -2) { o0 = h->style == 1 ? 1 : -7; o1 = 14; } else if (what == LKX_SHUTTER) { o0 = -6; o1 = 11; } else if (what >= LKX_SIGN1 && what <= LKX_SIGN4) { o0 = -8; o1 = 8; } else if (what == LKX_CLOTH) { o0 = 0; o1 = 21; }
  (void)i; (void)fl; *a = 16 * c + o0; *b = 16 * c + o1; return o0; }
static int lkr_h_doorat(const lkr_hspec *h, int side, int c) { int i; for (i = 0; i < h->nd; i++) if (h->door[i].side == side && h->door[i].c == c) return i; return -1; }
static int lkr_h_exfree(const lkr_hspec *h, int kind, int side, int c, int fl, int skipx) {   /* room for an extra */
  const int n = 16 * (side ? h->d : h->w); int a, b, p, q, i;
  if (!lkr_h_has(h, kind)) return 0;
  if (kind == LKX_HOOD) { if (side < 1 || side > h->w - 2 || c < 1 || c > h->d - 2) return 0; for (i = 0; i < h->nx; i++) if (i != skipx && h->ex[i].kind == kind && abs(h->ex[i].side - side) + abs(h->ex[i].c - c) < 2) return 0; return 1; }   /* (side = i, c = j) */
  if (LKX_ISDOOR(kind)) { if (lkr_h_doorat(h, side, c) < 0) return 0; for (i = 0; i < h->nx; i++) if (i != skipx && h->ex[i].kind == kind && h->ex[i].side == side && h->ex[i].c == c) return 0; return 1; }
  if (fl < 0 || fl > lkr_h_fmax(h) || (kind == LKX_SMALL && side)) return 0; lkr_h_span(h, kind, c, fl, &a, &b); if (h->style == 2 && (c < 0 || 16 * c >= n)) return 0;   /* (the small window is drawn for the left wall only) */
  if (h->style == 2) { if (!fl && lkr_h_doorat(h, side, c) >= 0) return 0; } else if (kind != LKX_SHUTTER && lkr_h_doorat(h, side, c) >= 0 && fl > 0) {} else {
    if (h->style == 1 || n < 80 ? (a < 7 || b > n - 6) : side ? (a < 23 || b > n - 25) : (a < 24 || b > n - 22)) return 0;   /* the corner posts */
    for (i = 0; i < h->nd; i++) if (h->door[i].side == side && (!fl || h->style != 1)) { lkr_h_span(h, -1, h->door[i].c, 0, &p, &q); if (a < q && p < b) return 0; } }
  for (i = 0; i < h->nw; i++) if (h->win[i].side == side && h->win[i].fl == fl) { lkr_h_span(h, -2, h->win[i].c, fl, &p, &q); if (a < q && p < b) return 0; }
  for (i = 0; i < h->nx; i++) if (i != skipx && h->ex[i].kind != LKX_HOOD && !LKX_ISDOOR(h->ex[i].kind) && h->ex[i].side == side && h->ex[i].fl == fl) { lkr_h_span(h, h->ex[i].kind, h->ex[i].c, fl, &p, &q); if (a < q && p < b) return 0; }
  return 1; }
static int lkr_h_free(const lkr_hspec *h, int side, int c, int fl, int skipw) {   /* room for a window: no door / window on or next to the cell in this storey */
  int i; if (h->style == 3 || (h->style == 2 ? c < 0 || c >= (side ? h->d : h->w) : !lkr_h_doorok(h, side, c)) || fl < 0 || fl > lkr_h_fmax(h)) return 0;
  for (i = 0; i < h->nd; i++) if ((!h->style || !fl) && h->door[i].side == side && abs(h->door[i].c - c) < (h->style == 2 ? 1 : 2)) return 0;   /* (every storey: the door's posts run up to the eave) */
  { int a, b, p, q; lkr_h_span(h, -2, c, fl, &a, &b); for (i = 0; i < h->nx; i++) if (h->ex[i].kind != LKX_HOOD && !LKX_ISDOOR(h->ex[i].kind) && h->ex[i].side == side && h->ex[i].fl == fl) { lkr_h_span(h, h->ex[i].kind, h->ex[i].c, fl, &p, &q); if (a < q && p < b) return 0; } }
  for (i = 0; i < h->nw; i++) if (i != skipw && h->win[i].side == side && h->win[i].fl == fl && abs(h->win[i].c - c) < (h->style ? 1 : 2)) return 0;   /* (Destel's small arched windows also in pairs) */
  return 1; }
static int lkr_h_read(const lkc_cat *c, const lkj *e, lkr_hspec *h) {   /* a "houses" entry -> 1 = usable */
  lkj *k = lkj_get(e, "kit"), *at = lkj_get(e, "at"), *sz = lkj_get(e, "size"), *up = lkj_get(e, "up"), *q; int i; memset(h, 0, sizeof *h);
  for (i = 0; i < c->nhs; i++) if (k && k->s && !strcmp(k->s, c->hs[i].key)) h->kit = i;
  h->style = c->nhs ? c->hs[h->kit].style : 0;
  h->x = lkj_i(at, 0, 0); h->y = lkj_i(at, 1, 0); h->w = lkj_i(sz, 0, 5); h->d = lkj_i(sz, 1, 5); h->up = up && up->t == 1 ? (int)up->n : 0;
  i = lkr_h_min(h->style); if (h->w < i) h->w = i; if (h->d < i) h->d = i; if (h->w > LKH_MAXW) h->w = LKH_MAXW; if (h->d > LKH_MAXW) h->d = LKH_MAXW; if (h->up < 0) h->up = 0; if (h->up > LKH_UP) h->up = LKH_UP;
  if (h->style == 3) { h->w = c->hs[h->kit].r0; h->d = c->hs[h->kit].dz; h->up = 0; h->nd = 1; h->door[0].side = 1; h->door[0].c = LKH_CHDOOR; h->nwood = -1; return c->hs[h->kit].np >= 4 && c->hs[h->kit].mesh; }
  for (q = (at = lkj_get(e, "doors")) && at->t == 3 ? at->v : NULL; q && h->nd < 4; q = q->next) { lkj *s = lkj_at(q, 0); h->door[h->nd].side = (int8_t)(s && s->s && s->s[0] == 'E'); h->door[h->nd].c = (int8_t)lkj_i(q, 1, 2); if (lkr_h_doorok(h, h->door[h->nd].side, h->door[h->nd].c)) h->nd++; }
  for (q = (at = lkj_get(e, "windows")) && at->t == 3 ? at->v : NULL; q && h->nw < 24; q = q->next) { lkj *s = lkj_at(q, 0); const int sd = s && s->s && s->s[0] == 'E', wc = lkj_i(q, 1, 2), fl = lkj_i(q, 2, 0); if (lkr_h_free(h, sd, wc, fl, -1)) { h->win[h->nw].side = (int8_t)sd; h->win[h->nw].c = (int8_t)wc; h->win[h->nw].fl = (int8_t)fl; h->nw++; } }
  for (q = (at = lkj_get(e, "extras")) && at->t == 3 ? at->v : NULL; q && h->nx < 24; q = q->next) { lkj *nm = lkj_at(q, 0), *s = lkj_at(q, 1); int kd = -1, sd, xc, fl; for (i = 0; i < LKX_N; i++) if (nm && nm->s && !strcmp(nm->s, lkx_name[i])) kd = i; if (kd < 0) continue;
    sd = kd == LKX_HOOD ? lkj_i(q, 1, 1) : s && s->s && s->s[0] == 'E'; xc = lkj_i(q, 2, 1); fl = kd == LKX_HOOD || LKX_ISDOOR(kd) ? 0 : lkj_i(q, 3, 0);
    if (lkr_h_exfree(h, kd, sd, xc, fl, -1)) { h->ex[h->nx].kind = (int8_t)kd; h->ex[h->nx].side = (int8_t)sd; h->ex[h->nx].c = (int8_t)xc; h->ex[h->nx].fl = (int8_t)fl; h->nx++; } }
  if ((at = lkj_get(e, "wood")) && at->t == 3) { for (q = at->v; q; q = q->next) if (q->t == 1 && q->n >= 0 && q->n < 32) h->wood |= 1u << (int)q->n; } else h->nwood = -1;
  return c->nhs > 0 && c->hs[h->kit].np >= LKH_N; }
typedef struct { const struct lkc_house *K; uint16_t *pic; int W, H, U0, V0, dz, nS, nE, X, Y, nx[2]; double xp[2][24]; } lkh_cv;   /* xp: the extra posts of long walls (for the light model) */
static int lkh_foot(const lkh_cv *v, int a) { const double k = v->U0 + a + .5 - 1184; return (int)floor(a < v->nS ? v->Y + k / 2 : v->X - k / 2) + v->K->foot; }   /* the lowest picture row of wall column a (S wall, then E wall) */
static void lkh_wall(lkh_cv *v, int pc, int a0, int rise, int low) {   /* low & 2: mirrored (left <-> right); 4: a town door (the bright lintel under the eave only in one storey houses) */   /* a wall piece at column a0 (0 = the left end of the S wall): rows below r0 as they are, the body repeats every 16, the rest under the eave; low: never stretched, moved up by rise */
  const int w = v->K->pc[pc].w, h = v->K->pc[pc].h, r0 = v->K->r0, kd = v->K->dz; const uint16_t *p = v->K->pc[pc].px; int a, r; const int lim = low & 4 && v->dz ? 42 : 9999;
  for (a = 0; a < w; a++) { const int x = a0 + a; int f; if (x < 0 || x >= v->W) continue; f = lkh_foot(v, x);
    for (r = 0; r < (low ? h : h - kd + v->dz); r++) { const int s = low || r < r0 ? r : r >= r0 + v->dz ? r - v->dz + kd : r0 + (r - r0) % 16; uint16_t c; const int y = f - r - rise - v->V0; if (s < 0 || s >= h || r >= lim || y < 0 || y >= v->H) continue; c = p[((low & 2) ? w - 1 - a : a) * h + s]; if (c != 0xFFFF) v->pic[y * v->W + x] = c; } } }
static void lkh_tile(lkh_cv *v, int pc, int tc, int tr) {   /* a roof piece (16 x 8) at tile column tc / row tr of the source picture */
  const int w = v->K->pc[pc].w, h = v->K->pc[pc].h; const uint16_t *p = v->K->pc[pc].px; int i, j;
  for (i = 0; i < w; i++) for (j = 0; j < h; j++) { const int x = tc * 8 + i - v->U0, y = tr * 8 + j - v->dz - v->V0; const uint16_t c = p[i * h + j]; if (c != 0xFFFF && x >= 0 && y >= 0 && x < v->W && y < v->H) v->pic[y * v->W + x] = c; } }
static int lkh_cmp(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
static void lkh_posts(lkh_cv *v, int side, int *occ, int no) {   /* long walls: one more pair of posts wherever a gap between posts / door / window is wider than 40 */
  int i, j; qsort(occ, (size_t)no, 2 * sizeof *occ, lkh_cmp);
  for (i = 0; i + 1 < no; i++) { const int g0 = occ[2 * i + 1], g1 = occ[2 * i + 2], n = g1 - g0 > 40 ? (g1 - g0) / 40 : 0;
    for (j = 1; j <= n; j++) { const double c = g0 + j * (double)(g1 - g0) / (n + 1) - 8; if (!side) { const int q = (int)floor((c - 9) / 16 + .5); if (v->nx[0] < 23) { v->xp[0][v->nx[0]++] = 288 + 16 * q + 12; v->xp[0][v->nx[0]++] = 288 + 16 * q + 19; } lkh_wall(v, LKH_SPAIR, 16 * q + v->K->pc[LKH_SPAIR].off, 0, 0); } else { const int q = (int)floor((c + 26) / 16 + .5); if (v->nx[1] < 23) { v->xp[1][v->nx[1]++] = v->Y + 3 - 16 * q + 12; v->xp[1][v->nx[1]++] = v->Y + 3 - 16 * q + 19; } lkh_wall(v, LKH_EPAIR, v->nS + 16 * q + v->K->pc[LKH_EPAIR].off, 0, 0); } } } }
static double lkh_roofz(const lkh_cv *v, double x, double y) {   /* the thatch height above the ground (measured on house A: eave 50, top 27 above it, 4 over the walls) */
  if (v->K->style == 2) { double q = x - 288; if (v->X + 3 - x < q) q = v->X + 3 - x; if (y - 432 < q) q = y - 432; if (v->Y + 3 - y < q) q = v->Y + 3 - y; return q < 0 ? -1 : 48 + v->dz + 24 * (q < 24.5 ? q / 24.5 : 1); }   /* town house: straight slopes up to the flat grey top (remake/lib/town_house.py: eave 48, top 72, 24.5 in) */
  {  const double x0 = 287, y0 = 431, x1 = v->X + 4, y1 = v->Y + 4; double t = x - x0, hs = (x1 - x0 < y1 - y0 ? x1 - x0 : y1 - y0) / 2, s, m; if (x1 - x < t) t = x1 - x; if (y - y0 < t) t = y - y0; if (y1 - y < t) t = y1 - y; if (hs > 41) hs = 41;
  if (t < 0) return -1; m = 27 * hs / 41; s = (t > hs ? hs : t) / hs; return 50 + v->dz + m * (1 - pow(1 - s, 1.25)); } }
/* the house's LIGHT MODEL: a real 3D model of any size, the same parts and measures as the user-approved Massan model (remake/lib/log_house.py, 2026-11-20): log courses r 4 every 8 (mitred
   corners), post pairs, door posts + lintel, round window rings, thatch with an eave roll and the bulged hip, crossed ridge sticks.  Game units, house A's place (NW cell 18, 27, ground 0). */
typedef struct { double (*p)[3]; int n, cap; } lkh_mesh;   /* 3 corners per triangle */
static void lkh_tri(lkh_mesh *m, const double *a, const double *b, const double *c, const double *out) {   /* turned so that its normal looks along out */
  double u[3], w[3], n[3]; int i; if (m->n + 3 > m->cap) { m->cap = m->cap ? 2 * m->cap : 6000; m->p = (double (*)[3])realloc(m->p, sizeof *m->p * (size_t)m->cap); }
  for (i = 0; i < 3; i++) { u[i] = b[i] - a[i]; w[i] = c[i] - a[i]; } n[0] = u[1] * w[2] - u[2] * w[1]; n[1] = u[2] * w[0] - u[0] * w[2]; n[2] = u[0] * w[1] - u[1] * w[0];
  if (n[0] * n[0] + n[1] * n[1] + n[2] * n[2] < 1e-12) return; if (n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0) { const double *t = b; b = c; c = t; }
  memcpy(m->p[m->n++], a, 24); memcpy(m->p[m->n++], b, 24); memcpy(m->p[m->n++], c, 24); }
static void lkh_cyl(lkh_mesh *m, const double *p, const double *q, double r, int ns, const double *mit) {   /* a round log p -> q with end faces; mit: outward direction of the wall whose corner cuts both ends on the diagonal (NULL = straight) */
  double ax[3], e1[3], e2[3], l = 0, A[16][3], B[16][3], c0[3] = { 0, 0, 0 }, c1[3] = { 0, 0, 0 }; int i, k; for (i = 0; i < 3; i++) { ax[i] = q[i] - p[i]; l += ax[i] * ax[i]; } l = sqrt(l); if (l < 1e-6) return; for (i = 0; i < 3; i++) ax[i] /= l;
  if (mit) { memcpy(e1, mit, 24); } else { const double t[3] = { fabs(ax[2]) < .9 ? 0 : 1, 0, fabs(ax[2]) < .9 ? 1 : 0 }, d = t[0] * ax[0] + t[2] * ax[2]; double s = 0; for (i = 0; i < 3; i++) { e1[i] = t[i] - d * ax[i]; s += e1[i] * e1[i]; } s = sqrt(s); for (i = 0; i < 3; i++) e1[i] /= s; }
  e2[0] = ax[1] * e1[2] - ax[2] * e1[1]; e2[1] = ax[2] * e1[0] - ax[0] * e1[2]; e2[2] = ax[0] * e1[1] - ax[1] * e1[0];
  for (k = 0; k < ns; k++) { const double t = 2 * 3.14159265358979 * k / ns, co = r * cos(t), si = r * sin(t), in = mit ? 4 - co : 0; for (i = 0; i < 3; i++) { A[k][i] = p[i] + co * e1[i] + si * e2[i] + in * ax[i]; B[k][i] = q[i] + co * e1[i] + si * e2[i] - in * ax[i]; c0[i] += A[k][i] / ns; c1[i] += B[k][i] / ns; } }
  for (k = 0; k < ns; k++) { const int j = (k + 1) % ns; double o[3], na[3]; for (i = 0; i < 3; i++) { o[i] = A[k][i] + A[j][i] - 2 * c0[i]; na[i] = -ax[i]; } { const double d = o[0] * ax[0] + o[1] * ax[1] + o[2] * ax[2]; for (i = 0; i < 3; i++) o[i] -= d * ax[i]; }
    lkh_tri(m, A[k], A[j], B[j], o); lkh_tri(m, A[k], B[j], B[k], o); lkh_tri(m, c0, A[k], A[j], na); lkh_tri(m, c1, B[k], B[j], ax); } }
static void lkh_wpos(const lkh_cv *v, int side, double a, double out, double z, double *p) {   /* 0 S, 1 E, 2 N, 3 W; a = x (S / N) or y (E / W) */
  p[2] = z; if (v->K->style == 2) out += 3;   /* (town walls stand on the cell lines) */
  if (side == 0) { p[0] = a; p[1] = v->Y + out; } else if (side == 2) { p[0] = a; p[1] = 435 - out; } else if (side == 1) { p[0] = v->X + out; p[1] = a; } else { p[0] = 291 - out; p[1] = a; } }
static void lkh_wcyl(lkh_mesh *m, const lkh_cv *v, int side, double a0, double o0, double z0, double a1, double o1, double z1, double r, int ns) { double p[3], q[3]; lkh_wpos(v, side, a0, o0, z0, p); lkh_wpos(v, side, a1, o1, z1, q); lkh_cyl(m, p, q, r, ns, NULL); }
static void lkh_plate(lkh_mesh *m, const double c[4][3], const double *n, double th) {   /* a thin plate: corners c (in a ring), th thick along n */
  double a[4][3], mid[3] = { 0, 0, 0 }, o[3], nn[3]; int i, k; for (i = 0; i < 4; i++) for (k = 0; k < 3; k++) { a[i][k] = c[i][k] + th * n[k]; mid[k] += c[i][k] / 4; } for (k = 0; k < 3; k++) nn[k] = -n[k];
  lkh_tri(m, a[0], a[1], a[2], n); lkh_tri(m, a[0], a[2], a[3], n); lkh_tri(m, c[0], c[1], c[2], nn); lkh_tri(m, c[0], c[2], c[3], nn);
  for (i = 0; i < 4; i++) { const int j = (i + 1) % 4; for (k = 0; k < 3; k++) o[k] = (c[i][k] + c[j][k]) / 2 - mid[k]; lkh_tri(m, c[i], c[j], a[j], o); lkh_tri(m, c[i], a[j], a[i], o); } }
static void lkh_wplate(lkh_mesh *m, const lkh_cv *v, int side, double a0, double a1, double z0, double z1, double o0, double o1, double th) {   /* on a wall: columns a0..a1 (as x / y), heights z0..z1, standing out o0 at the bottom, o1 at the top */
  static const double OUT[2][3] = { { 0, 1, 0 }, { 1, 0, 0 } }; double c[4][3]; lkh_wpos(v, side, a0, o0, z0, c[0]); lkh_wpos(v, side, a1, o0, z0, c[1]); lkh_wpos(v, side, a1, o1, z1, c[2]); lkh_wpos(v, side, a0, o1, z1, c[3]); lkh_plate(m, (const double (*)[3])c, OUT[side], th); }
static int lkh_vcmp(const void *a, const void *b) { const double *p = *(const double *const *)a, *q = *(const double *const *)b; int i; for (i = 0; i < 3; i++) { const long u = lround(p[i] * 100), w = lround(q[i] * 100); if (u != w) return u < w ? -1 : 1; } return p < q ? -1 : p > q; }
static void lkh_quad(lkh_mesh *m, const double *a, const double *b, const double *c, const double *d, const double *n) { lkh_tri(m, a, b, c, n); lkh_tri(m, a, c, d, n); }
static int lkh_dcmp(const void *a, const void *b) { const double p = *(const double *)a, q = *(const double *)b; return p < q ? -1 : p > q; }
/* TOWN HOUSE (2026-12-22): the user-approved Mercator type (remake/lib/town_house.py, 2026-11-20) in any size: walls on the cell lines, windows (slot + 3..16, storey + 22..38, 1.5 deep, sill 1 out),
   doors (slot + 4..16, 3..43, 2.5 deep), the small window (slot + 7..12, 24..37), hip roof with the flat top.  A wall = a grid along all edges of its openings (no T joints). */
static void lkh_town(lkh_mesh *M, const lkr_hspec *h, const lkh_cv *v) {
  static const double OUT[4][3] = { { 0, 1, 0 }, { 1, 0, 0 }, { 0, -1, 0 }, { -1, 0, 0 } }, ZU[3] = { 0, 0, 1 }, ZD[3] = { 0, 0, -1 }; const double X0 = 288, Y0 = 432, X1 = v->X + 3, Y1 = v->Y + 3, ze = 48 + v->dz, zt = ze + 24, in = 24.5; int s, i, j, k;
  for (s = 0; s < 4; s++) { const double L0 = s & 1 ? Y0 : X0, L1 = s & 1 ? Y1 : X1; struct { double a0, a1, z0, z1, d; } cut[56]; int nc = 0, na = 0, nz = 0; double as[116], zs[116];
#define CUT(o0, o1, zz0, zz1, dd, CC) do { const double b0 = s ? Y1 - 16 * ((CC) + 1) : X0 + 16 * (CC); if (nc < 56) { cut[nc].a0 = b0 + (o0); cut[nc].a1 = b0 + (o1); cut[nc].z0 = (zz0); cut[nc].z1 = (zz1); cut[nc].d = (dd); nc++; } } while (0)
    if (s < 2) {
      for (i = 0; i < h->nw; i++) if (h->win[i].side == s) { const double fz = 48 * h->win[i].fl, b0 = s ? Y1 - 16 * (h->win[i].c + 1) : X0 + 16 * h->win[i].c; CUT(3, 16, fz + 22, fz + 38, 1.5, h->win[i].c); lkh_wplate(M, v, s, b0, b0 + 16, fz + 16, fz + 21, 0, 0, 1); }
      for (i = 0; i < h->nd; i++) if (h->door[i].side == s) CUT(4, 16, 3, 43, 2.5, h->door[i].c);
      for (i = 0; i < h->nx; i++) if (h->ex[i].kind == LKX_SMALL && h->ex[i].side == s) CUT(7, 12, 48 * h->ex[i].fl + 24, 48 * h->ex[i].fl + 37, 1.5, h->ex[i].c); }
#undef CUT
    as[na++] = L0; as[na++] = L1; zs[nz++] = 0; zs[nz++] = ze; for (i = 0; i < nc; i++) { as[na++] = cut[i].a0; as[na++] = cut[i].a1; zs[nz++] = cut[i].z0; zs[nz++] = cut[i].z1; }
    qsort(as, (size_t)na, sizeof *as, lkh_dcmp); qsort(zs, (size_t)nz, sizeof *zs, lkh_dcmp); for (i = j = 1; i < na; i++) if (as[i] > as[j - 1] + 1e-6) as[j++] = as[i]; na = j; for (i = j = 1; i < nz; i++) if (zs[i] > zs[j - 1] + 1e-6) zs[j++] = zs[i]; nz = j;
    { double *D = (double *)calloc((size_t)(na * nz), sizeof *D), A[3], B[3], C[3], E[3]; const double *n = OUT[s];
      for (i = 0; i + 1 < na; i++) for (j = 0; j + 1 < nz; j++) for (k = 0; k < nc; k++) { const double a = (as[i] + as[i + 1]) / 2, z = (zs[j] + zs[j + 1]) / 2; if (a > cut[k].a0 && a < cut[k].a1 && z > cut[k].z0 && z < cut[k].z1) D[i * nz + j] = cut[k].d; }
      for (i = 0; i + 1 < na; i++) for (j = 0; j + 1 < nz; j++) { const double d = D[i * nz + j], r = i + 2 < na ? D[(i + 1) * nz + j] : d, t = j + 2 < nz ? D[i * nz + j + 1] : d;
        lkh_wpos(v, s, as[i], -d, zs[j], A); lkh_wpos(v, s, as[i + 1], -d, zs[j], B); lkh_wpos(v, s, as[i + 1], -d, zs[j + 1], C); lkh_wpos(v, s, as[i], -d, zs[j + 1], E); lkh_quad(M, A, B, C, E, n);
        if (r != d) { double q[3] = { 0, 0, 0 }; q[s & 1] = r > d ? 1 : -1; lkh_wpos(v, s, as[i + 1], -d, zs[j], A); lkh_wpos(v, s, as[i + 1], -r, zs[j], B); lkh_wpos(v, s, as[i + 1], -r, zs[j + 1], C); lkh_wpos(v, s, as[i + 1], -d, zs[j + 1], E); lkh_quad(M, A, B, C, E, q); }   /* the reveal looks into the opening */
        if (t != d) { lkh_wpos(v, s, as[i], -d, zs[j + 1], A); lkh_wpos(v, s, as[i + 1], -d, zs[j + 1], B); lkh_wpos(v, s, as[i + 1], -t, zs[j + 1], C); lkh_wpos(v, s, as[i], -t, zs[j + 1], E); lkh_quad(M, A, B, C, E, t > d ? ZU : ZD); } }
      free(D); } }
  { const double P[4][3] = { { X0, Y1, ze }, { X1, Y1, ze }, { X1, Y0, ze }, { X0, Y0, ze } }, Q[4][3] = { { X0 + in, Y1 - in, zt }, { X1 - in, Y1 - in, zt }, { X1 - in, Y0 + in, zt }, { X0 + in, Y0 + in, zt } }; double g[4][3];
    for (i = 0; i < 4; i++) { const double n[3] = { OUT[i][0], OUT[i][1], 1 }; j = (i + 1) % 4; lkh_quad(M, P[i], P[j], Q[j], Q[i], n); memcpy(g[i], P[i], 24); g[i][2] = 0; }
    lkh_quad(M, Q[0], Q[1], Q[2], Q[3], ZU); lkh_quad(M, g[0], g[1], g[2], g[3], ZD); } }
static void lkh_model(const lkr_hspec *h, const lkh_cv *v, lkc_elem *e) {
  static const double OUT[4][3] = { { 0, 1, 0 }, { 1, 0, 0 }, { 0, -1, 0 }, { -1, 0, 0 } }; lkh_mesh M = { NULL, 0, 0 }; const double ze = 50 + v->dz, X0 = 291, Y0 = 435, X1 = v->X, Y1 = v->Y; int i, j, k, s; double z;
  if (h->style == 2) lkh_town(&M, h, v); else {
  for (s = 0; s < 4; s++) { const double a0 = s & 1 ? Y0 : X0, a1 = s & 1 ? Y1 : X1; for (z = -1.5; z <= ze; z += 8) { double p[3], q[3]; const double in = h->style == 1 ? 4 : 0; lkh_wpos(v, s, a0 + in, -4, z, p); lkh_wpos(v, s, a1 - in, -4, z, q); lkh_cyl(&M, p, q, 3.6, 8, in ? NULL : OUT[s]); } }
  if (h->style == 1) for (i = 0; i < 4; i++) { const double p[3] = { i & 1 ? X1 - 4.5 : X0 + 4.5, i & 2 ? Y1 - 4.5 : Y0 + 4.5, -5.5 }, q[3] = { p[0], p[1], ze - 1 }; lkh_cyl(&M, p, q, 4.5, 12, NULL); }   /* Destel: thick round corner posts (proxy_houses_726.py: r 4.5, 4.5 inside; user 2026-11-20) */
  for (s = 0; s < 2; s++) { const int n = s ? h->d : h->w; const double L0 = s ? Y0 : X0, L1 = s ? Y1 : X1; double po[64]; int np = 0;   /* posts: the drawn pairs 9 / 16 from each corner, the front corner's E post alone; door posts */
#define POST(x) do { if (np < 64) po[np++] = (x); } while (0)
    if (h->style != 1 && n >= 5) { POST(L0 + 9); POST(L0 + 16); POST(L1 - 9); if (!s) POST(L1 - 16); }
    for (i = 0; i < v->nx[s]; i++) POST(v->xp[s][i]);
    if (h->style == 1) {   /* Destel: door frames of short log stubs, arched window frames (round top, side sticks, sill) */
      for (i = 0; i < h->nd; i++) if (h->door[i].side == s) { const double c = s ? Y1 + 3 - 16 * h->door[i].c - 10.5 : X0 - 3 + 16 * h->door[i].c + 5.5; lkh_wcyl(&M, v, s, c - 11, 1.2, 37, c + 11, 1.2, 37, 2.7, 8);
          for (j = -1; j <= 1; j += 2) for (z = 2.5; z < 41; z += 8) lkh_wcyl(&M, v, s, c + j * 12, -2, z, c + j * 12, 2.4, z, 3, 8); }
      for (i = 0; i < h->nw; i++) if (h->win[i].side == s) { const double c = s ? Y1 + 3 - 16 * h->win[i].c - 13.25 : X0 - 3 + 16 * h->win[i].c + 4.25, zb = 15 + 32 * h->win[i].fl, R = 6.9, zs = zb + 27 - R;
          for (k = 0; k < 8; k++) { const double t0 = k * 3.14159265358979 / 8, t1 = (k + 1) * 3.14159265358979 / 8; lkh_wcyl(&M, v, s, c + R * cos(t0), 1.4, zs + R * sin(t0), c + R * cos(t1), 1.4, zs + R * sin(t1), 1.6, 6); }
          for (j = -1; j <= 1; j += 2) lkh_wcyl(&M, v, s, c + j * R, 1.4, zb - 1.5, c + j * R, 1.4, zs, 1.6, 6); lkh_wcyl(&M, v, s, c - R - 1.5, 1.6, zb - 1.5, c + R + 1.5, 1.6, zb - 1.5, 1.8, 6); } }
    else for (i = 0; i < h->nd; i++) if (h->door[i].side == s) { const double c = s ? Y0 - 3 + 16 * (h->d - 1 - h->door[i].c) + 8 : X0 - 3 + 16 * h->door[i].c + 8; POST(c - 10.5); POST(c + 10.5); lkh_wcyl(&M, v, s, c - 11, 1.2, 37, c + 11, 1.2, 37, 2.7, 8); }
    for (i = 0; i < np; i++) lkh_wcyl(&M, v, s, po[i], 1.7, -1, po[i], 1.7, ze - 2.5, 2.3, 8);
#undef POST
    if (h->style != 1) for (i = 0; i < h->nw; i++) if (h->win[i].side == s) { const double c = s ? Y1 + 3 - 16 * h->win[i].c - 14 : X0 - 3 + 16 * h->win[i].c + 2, zc = 28 + 32 * h->win[i].fl;   /* the window ring (radius 7.5, 2 thick) */
        for (k = 0; k < 16; k++) for (j = 0; j < 8; j++) { double P[4][3], o[3]; int q; for (q = 0; q < 5; q++) { const double t = (k + (q == 4 ? .5 : q == 1 || q == 2)) * 3.14159265358979 / 8, f = (j + (q == 4 ? .5 : q >= 2)) * 3.14159265358979 / 4, rr = 7.5 + 2 * cos(f); double w[3], w0[3];
              lkh_wpos(v, s, c + rr * cos(t), .8 + 2 * sin(f), zc + rr * sin(t), w); if (q < 4) memcpy(P[q], w, 24); else { lkh_wpos(v, s, c + 7.5 * cos(t), .8, zc + 7.5 * sin(t), w0); o[0] = w[0] - w0[0]; o[1] = w[1] - w0[1]; o[2] = w[2] - w0[2]; } }
            lkh_tri(&M, P[0], P[1], P[2], o); lkh_tri(&M, P[0], P[2], P[3], o); } } }
  { const double hx = (X1 - X0) / 2 + 4, hy = (Y1 - Y0) / 2 + 4, CX = (X0 + X1) / 2, CY = (Y0 + Y1) / 2, lip = 3.5; double hs = hx < hy ? hx : hy, R[18][24][3], c0[3], c1[3]; const double up[3] = { 0, 0, 1 }, dn[3] = { 0, 0, -1 }; int nr = 0; if (hs > 41) hs = 41;
    for (k = 0; k < 18; k++) { double t, zz, ax, ay, rc; const double zl = lkh_roofz(v, X0 - 4 + lip, CY); if (k < 6) { const double ph = (-90 + 180.0 * k / 5) * 3.14159265358979 / 180; t = lip * (1 - cos(ph)); zz = zl - lip + lip * sin(ph); } else { t = lip + (hs - .8 - lip) * (k - 5) / 12; zz = 50 + v->dz + 27 * hs / 41 * (1 - pow(1 - t / hs, 1.25)); }
      ax = hx - t; ay = hy - t; rc = 6 - t; if (rc > ax - .05) rc = ax - .05; if (rc > ay - .05) rc = ay - .05; if (rc < 0) rc = 0;
      for (i = 0; i < 4; i++) for (j = 0; j < 6; j++) { const double a = (90 * i + 18.0 * j) * 3.14159265358979 / 180, sx = i == 0 || i == 3 ? 1 : -1, sy = i < 2 ? 1 : -1; double *p = R[k][6 * i + j]; p[0] = CX + sx * (ax - rc) + rc * cos(a); p[1] = CY + sy * (ay - rc) + rc * sin(a); p[2] = zz; } nr++; }
    for (k = 0; k + 1 < nr; k++) for (i = 0; i < 24; i++) { const int q = (i + 1) % 24; double o[3]; o[0] = (R[k][i][0] + R[k][q][0]) / 2 - CX; o[1] = (R[k][i][1] + R[k][q][1]) / 2 - CY; o[2] = 0; { const double l = sqrt(o[0] * o[0] + o[1] * o[1]) + 1e-9; o[0] /= l; o[1] /= l; } o[2] = k < 5 ? sin((-72 + 36.0 * k) * 3.14159265358979 / 180) * 1.5 : 1.5;
        lkh_tri(&M, R[k][i], R[k][q], R[k + 1][q], o); lkh_tri(&M, R[k][i], R[k + 1][q], R[k + 1][i], o); }
    for (j = 0; j < 3; j++) c0[j] = c1[j] = 0; c0[0] = c1[0] = CX; c0[1] = c1[1] = CY; c0[2] = R[0][0][2]; c1[2] = R[nr - 1][0][2];
    for (i = 0; i < 24; i++) { lkh_tri(&M, c0, R[0][i], R[0][(i + 1) % 24], dn); lkh_tri(&M, c1, R[nr - 1][i], R[nr - 1][(i + 1) % 24], up); }
    if (h->style != 1) for (i = 0; i < lkr_h_ridge(h); i++) if (h->nwood < 0 || (i < 32 && (h->wood >> i & 1))) { const double qx = X0 - 4 + hs + (h->w > h->d ? 16 * i : 0), qy = Y0 - 4 + hs + (h->w > h->d ? 0 : 16 * i), zs = 47 + v->dz + 27 * hs / 41;   /* two crossed pairs of sticks */
        for (j = -1; j <= 1; j += 2) { const double a[3] = { qx - 6.5 * j, qy + 1.4 * j, zs }, b[3] = { qx + 6.5 * j, qy + 1.4 * j, zs + 11 }, c[3] = { qx + 1.4 * j, qy - 6.5 * j, zs }, d[3] = { qx + 1.4 * j, qy + 6.5 * j, zs + 11 }; lkh_cyl(&M, a, b, 1.6, 6, NULL); lkh_cyl(&M, c, d, 1.6, 6, NULL); } } }
  }
  for (i = 0; i < h->nx; i++) { const int kd = h->ex[i].kind; int a, b;   /* the extras: hood = a square thatch cap 12 x 12 on four legs (user 2026-11-20 'eckig'), sign = a framed board, shutter = hinged at the top, propped out 6, cloth = a thin sheet hanging out; bell / skull are only drawn */
    if (kd == LKX_HOOD) { const double U = 1049 + 15 + 16 * ((h->ex[i].side - 3) - (h->ex[i].c - 1)) + .5 - 1184, V = 312 + 23 + 18 + 8 * ((h->ex[i].side - 3) + (h->ex[i].c - 1)) - v->dz; double sm, x = 0, y = 0, zr = 0, best = 1e9;   /* the roof point under its legs */
        for (sm = X1 + Y1 + 8; sm > X0 + Y0 - 8; sm -= .5) { const double q = lkh_roofz(v, (sm + U) / 2, (sm - U) / 2), d = fabs(sm / 2 - V - q); if (q < 0) continue; if (d < best) { best = d; x = (sm + U) / 2; y = (sm - U) / 2; zr = q; } if (sm / 2 - V - q <= 0) break; }
        { const double c[4][3] = { { x - 6, y - 6, zr + 4 }, { x + 6, y - 6, zr + 4 }, { x + 6, y + 6, zr + 4 }, { x - 6, y + 6, zr + 4 } }, up[3] = { 0, 0, 1 }; lkh_plate(&M, c, up, 3); for (j = 0; j < 4; j++) { const double p[3] = { c[j][0] + (j == 0 || j == 3 ? 1.5 : -1.5), c[j][1] + (j < 2 ? 1.5 : -1.5), zr - 3 }, q[3] = { p[0], p[1], zr + 4 }; lkh_cyl(&M, p, q, .8, 6, NULL); } }
        continue; }
    if (LKX_ISDOOR(kd) || kd == LKX_SMALL) continue; s = h->ex[i].side; lkr_h_span(h, kd, h->ex[i].c, h->ex[i].fl, &a, &b); if (kd >= LKX_SIGN1 && kd <= LKX_SIGN4 && h->ex[i].fl > 0 && lkr_h_doorat(h, s, h->ex[i].c) >= 0) { a += 8; b += 8; }
    { const double p = s ? Y1 + 3 - b - 2 : X0 - 3 + a + 2, q = s ? Y1 + 3 - a - 2 : X0 - 3 + b + 2, zf = lkr_h_sh(h) * h->ex[i].fl; if (h->style == 2) { const double z0 = zf + (kd == LKX_SIGN1 ? 16 : 23); lkh_wplate(&M, v, s, p - 1, q + 1, z0, z0 + 17, 0, 0, 1); } else if (kd == LKX_SHUTTER) lkh_wplate(&M, v, s, p, q - 1, 18 + zf, 40 + zf, 6, .6, 1.2); else if (kd == LKX_CLOTH) lkh_wplate(&M, v, s, p + 1, q - 1, 16 + zf, 42 + zf, 2.6, .4, .6); else lkh_wplate(&M, v, s, p + 1, q - 1, 16 + zf, 32 + zf, .4, .4, 1); } }
  /* triangles with smooth normals (neighbours within 35 degrees), as patch_lights.py mesh_tris: x y z nx ny nz per corner, turned away from the camera = normal at length 2 */
  { const int nt = M.n / 3; float *o = (float *)malloc(4 * 18 * (size_t)nt + 4); double (*fn)[3] = (double (*)[3])malloc(24 * (size_t)nt + 24); const double **ix = (const double **)malloc(sizeof *ix * (size_t)M.n + 8); int g0;
    for (i = 0; i < nt; i++) { const double *a = M.p[3 * i], *b = M.p[3 * i + 1], *c = M.p[3 * i + 2]; double u[3], w[3]; for (k = 0; k < 3; k++) { u[k] = b[k] - a[k]; w[k] = c[k] - a[k]; } fn[i][0] = u[1] * w[2] - u[2] * w[1]; fn[i][1] = u[2] * w[0] - u[0] * w[2]; fn[i][2] = u[0] * w[1] - u[1] * w[0]; }
    for (i = 0; i < M.n; i++) ix[i] = M.p[i]; qsort(ix, (size_t)M.n, sizeof *ix, lkh_vcmp);
    for (g0 = 0; g0 < M.n; ) { int g1 = g0 + 1; while (g1 < M.n && lround(ix[g1][0] * 100) == lround(ix[g0][0] * 100) && lround(ix[g1][1] * 100) == lround(ix[g0][1] * 100) && lround(ix[g1][2] * 100) == lround(ix[g0][2] * 100)) g1++;
      for (i = g0; i < g1; i++) { const int vi = (int)((const double (*)[3])ix[i] - (const double (*)[3])M.p), t = vi / 3; const double *f = fn[t], fl = sqrt(f[0] * f[0] + f[1] * f[1] + f[2] * f[2]); double sn[3] = { 0, 0, 0 }, l; const double fk = f[0] + f[1] + f[2] < 0 ? -2 : 1;
        for (j = g0; j < g1; j++) { const double *q = fn[(int)((const double (*)[3])ix[j] - (const double (*)[3])M.p) / 3], ql = sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2]); if ((q[0] * f[0] + q[1] * f[1] + q[2] * f[2]) > .819 * ql * fl) for (k = 0; k < 3; k++) sn[k] += q[k]; }
        l = sqrt(sn[0] * sn[0] + sn[1] * sn[1] + sn[2] * sn[2]) + 1e-12; for (k = 0; k < 3; k++) { o[6 * vi + k] = (float)M.p[vi][k]; o[6 * vi + 3 + k] = (float)(fk * sn[k] / l); } }
      g0 = g1; }
    e->tris = o; e->nf = (uint32_t)(18 * nt); e->tn = (uint32_t)nt; free(fn); free(ix); }
  /* the 4 unit light field: top / bottom per sub cell */
  { const int sx0 = 287 / 4, sy0 = 431 / 4, sx1 = (v->X + 4) / 4, sy1 = (v->Y + 4) / 4; int16_t (*c)[4] = (int16_t (*)[4])malloc(8 * (size_t)((sx1 - sx0 + 1) * (sy1 - sy0 + 1) + 1)); int n = 0, sx, sy;
    for (sy = sy0; sy <= sy1; sy++) for (sx = sx0; sx <= sx1; sx++) { const double x = 4 * sx + 2, y = 4 * sy + 2, zr = lkh_roofz(v, x, y); if (zr < 0) continue; c[n][0] = (int16_t)sx; c[n][1] = (int16_t)sy; c[n][2] = (int16_t)nearbyint(zr); c[n][3] = (int16_t)(h->style == 2 || (x > X0 && x < X1 && y > Y0 && y < Y1) ? 0 : 47 + v->dz); n++; }
    c[n][0] = c[n][1] = c[n][2] = c[n][3] = -1; e->cells = (const int16_t (*)[4])c; e->nc = (uint32_t)n + 1; }
  e->mesh = 1; e->su = 1; e->src[0] = 18; e->src[1] = 27; e->src[2] = 0; e->a[0] = 18; e->a[1] = 27; e->a[2] = (int16_t)(17 + h->w); e->a[3] = (int16_t)(26 + h->d); e->a[4] = 0; e->a[5] = 0; e->a[6] = 0; free(M.p); }
static lkc_elem *lkr_church(const struct lkc_house *K, int16_t **zout) {   /* the church (style 3): one picture from the three towns (pieces 0..2), its depth (3) and its light model */
  lkc_elem *m = (lkc_elem *)calloc(1, sizeof *m); const lkc_elem *L = K->mesh; const int w = K->pc[0].w, hh = K->pc[0].h; int i, x, y, k; int16_t *z; void *q;
  snprintf(m->name, sizeof m->name, "house"); m->rx = K->foot; m->ry = K->low; m->w = w; m->h = hh; m->pix = (uint16_t *)malloc(2 * (size_t)w * hh); memset(m->pix, 0xFF, 2 * (size_t)w * hh); z = (int16_t *)malloc(2 * (size_t)w * hh);
  for (i = 0; i < 4; i++) for (x = 0; x < w; x++) for (y = 0; y < hh; y++) { const uint16_t v = K->pc[i].px[x * hh + y]; if (i == 3) z[y * w + x] = (int16_t)v; else if (v != 0xFFFF) m->pix[y * w + x] = v; }
  m->fpo = (int8_t (*)[2])malloc(2 * (size_t)(K->r0 * K->dz)); m->fpw = (uint16_t *)malloc(2 * (size_t)(K->r0 * K->dz)); for (k = 0, y = 0; y < K->dz; y++) for (x = 0; x < K->r0; x++) if (x < K->r0 - 1 || (y >= 2 && y <= 5)) { m->fpo[k][0] = (int8_t)x; m->fpo[k][1] = (int8_t)y; m->fpw[k++] = 0x4300; } m->nfp = k;   /* hall + porch (632: cells 15..23 x 50..57, 24 x 52..55), as the original */
  m->mesh = 1; m->su = L->su; m->tn = L->tn; m->nc = L->nc; m->nf = L->nf; memcpy(m->src, L->src, sizeof m->src); memcpy(m->a, L->a, sizeof m->a);
  q = malloc(8 * (size_t)L->nc + 8); memcpy(q, L->cells, 8 * (size_t)L->nc); m->cells = (const int16_t (*)[4])q; q = malloc(4 * (size_t)L->nf + 4); memcpy(q, L->tris, 4 * (size_t)L->nf); m->tris = (const float *)q; *zout = z; return m; }
static void lkh_townroof(lkh_cv *v, int w, int d) {   /* tools/housestudy/town.py roofpx: U, V from the back corner at the eave; slopes 48 rows high (80 columns stored from the outer end, the last 16 repeat), above them the grey top (stored 3 x 5 cells: ends stay, whole cells between) */
  const int P = 16 * (w - 3), Q = 16 * (d - 3), hS = v->K->pc[LKH_RIML].h, tw = v->K->pc[LKH_UNDL].w, th = v->K->pc[LKH_UNDL].h, to = v->K->pc[LKH_UNDL].off; int U, V;
  for (U = -16 * d; U < 16 * w; U++) { const int r = U - 16 * (w - d), S = r < 0, ar = S ? -r - 1 : r, front = 8 * (w + d) - ar / 2 - 1, full = 16 * (S ? w : d), e = S ? U + 16 * d : full - 1 - r, au = U < 0 ? -U : U + 1;   /* au = |U + .5| + .5, ar = |r + .5| - .5 */
    for (V = au / 2; V <= front; V++) { const int t = front - V, x = U + 1040 - v->U0, y = V + 312 - v->dz - v->V0; uint16_t c = 0xFFFF;
      if (t < 48) { const int b = e < 64 || e < t + 10 ? e : 64 + e % 16; if (b >= 0 && b < 80 && t < hS) c = v->K->pc[S ? LKH_RIML : LKH_RIMR].px[b * hS + t]; }
      else { const double p = (U + .5) / 2 + V + .5, q = V + .5 - (U + .5) / 2; const int dp = p < 8 ? 0 : p > P - 8 ? 48 - P : 16 - 16 * (int)floor(p / 16), dq = q < 8 ? 0 : q > Q - 8 ? 80 - Q : 16 - 16 * (int)floor(q / 16), a = U + dp - dq - to, b = V + (dp + dq) / 2; if (a >= 0 && a < tw && b >= 0 && b < th) c = v->K->pc[LKH_UNDL].px[a * th + b]; }
      if (c != 0xFFFF && x >= 0 && x < v->W && y >= 0 && y < v->H) v->pic[y * v->W + x] = c; } } }
static lkc_elem *lkr_house(const lkc_cat *c, const lkr_hspec *h, int16_t **zout) {   /* the house as an element (picture, footprint, light model) + its depth per pixel; NULL = no kit */
  lkh_cv v; lkc_elem *m; int i, k, x, y, tc; const int ex = h->w - 5, ey = h->d - 5; int16_t *z; int occ[2 * 40], no;
  if (h->kit < c->nhs && c->hs[h->kit].style == 3) return c->hs[h->kit].np >= 4 && c->hs[h->kit].mesh ? lkr_church(&c->hs[h->kit], zout) : NULL;
  if (h->kit >= c->nhs || c->hs[h->kit].np < LKH_N) return NULL;
  v.nx[0] = v.nx[1] = 0; v.K = &c->hs[h->kit]; v.dz = 16 * h->up; v.nS = 16 * h->w; v.nE = 16 * h->d; v.W = v.nS + v.nE; v.U0 = 960 - 16 * ey; v.V0 = 304 - v.dz; v.X = 365 + 16 * ex; v.Y = 509 + 16 * ey; v.H = (v.X + v.Y) / 2 + 12 - v.V0;
  v.pic = (uint16_t *)malloc(2 * (size_t)v.W * v.H); memset(v.pic, 0xFF, 2 * (size_t)v.W * v.H);
  for (i = 0; i < h->w; i++) lkh_wall(&v, i == 0 ? LKH_SL : i == h->w - 1 ? LKH_SR : LKH_SM, 16 * i, 0, 0);
  for (i = 0; i < h->d; i++) lkh_wall(&v, i == 0 ? LKH_EL : i == h->d - 1 ? LKH_ER : LKH_EM, v.nS + 16 * i, 0, 0);
  for (x = 0; x < v.W; x++) for (y = 0; y < v.H; y++) if (lkh_foot(&v, x) - (y + v.V0) > 46 + v.K->low + v.dz) v.pic[y * v.W + x] = 0xFFFF;   /* (the strips' own thatch; the roof comes next) */
  if (h->style == 2) lkh_townroof(&v, h->w, h->d); else
  { const int hip = 130 + 2 * (ex - ey), cw = 120 - 2 * ey, ce = 138 + 2 * ex; int r;   /* the roof: tools/housestudy/roof.py */
    for (tc = cw; tc <= ce; tc += 2) { const int west = tc < 130, left = tc < hip, top = west ? 39 + (128 - tc) / 2 : 39 + (tc - 130) / 2; int bot;
      if (tc == cw || tc == ce) { const int q = tc == cw ? ey : ex; for (i = 0; i < 2; i++) lkh_tile(&v, (tc == cw ? LKH_CW0 : LKH_CE0) + i, tc, 43 + q + i); continue; }
      bot = left ? 47 + (tc - 128) / 2 + 2 * ey : 47 - (tc - 130) / 2 + 2 * ex;
      for (r = top + 1; r < bot; r++) lkh_tile(&v, left ? LKH_STL0 + (bot - 1 - r) % 2 : r == bot - 1 ? LKH_LOWR : LKH_STR, tc, r);
      if (left && west) lkh_tile(&v, LKH_UNDL, tc, top + 1);
      lkh_tile(&v, left ? LKH_FRL : LKH_FRR, tc, bot); lkh_tile(&v, left ? LKH_FR2L : LKH_FR2R, tc, bot + 1);
      if (tc == hip - 2) lkh_tile(&v, LKH_CS0, tc, bot + 1); if (tc == hip) lkh_tile(&v, LKH_CS1, tc, bot + 1);
      lkh_tile(&v, west ? LKH_RIML : LKH_RIMR, tc, top); } }
  if (h->style != 2) for (y = 0; y < 313 - v.dz - v.V0; y++) for (x = 0; x < v.W; x++) v.pic[y * v.W + x] = 0xFFFF;   /* nothing above the ridge corner */
  if (h->style != 2) for (x = 0; x < v.W; x++) { const int f = lkh_foot(&v, x) - v.V0 - v.K->low; for (y = 0; y < v.H && v.pic[y * v.W + x] == 0xFFFF; y++) {} for (; y <= f && y < v.H; y++) if (v.pic[y * v.W + x] == 0xFFFF) v.pic[y * v.W + x] = 0; }   /* a hole beside the corner beam: shadow */
#define PO(p) (v.K->pc[p].off)
#define OCC(a, b) do { if (no < 39) { occ[2 * no] = (a); occ[2 * no + 1] = (b); no++; } } while (0)
  for (k = 0; k < 2; k++) { const int o = k ? v.nS : 0, n = k ? v.nE : v.nS, big = (k ? h->d : h->w) >= 5; no = 0;
    if (h->style == 1) { int b, e = 1;   /* Destel: single posts just before the cell lines of long walls (drawn: 4 and 7 of 9), never through a door / window */
      for (b = 4; n / 16 >= 7 && b <= n / 16 - 2; b++) { int bad = b - e < 3; for (i = 0; i < h->nd; i++) if (h->door[i].side == k && b >= h->door[i].c && b <= h->door[i].c + 2) bad = 1; for (i = 0; i < h->nw; i++) if (h->win[i].side == k && h->win[i].c == b - 1) bad = 1; for (i = 0; i < h->nx; i++) if (h->ex[i].kind != LKX_HOOD && !LKX_ISDOOR(h->ex[i].kind) && h->ex[i].side == k) { int a, q; lkr_h_span(h, h->ex[i].kind, h->ex[i].c, 0, &a, &q); if (a < 16 * b && 16 * b - 7 < q) bad = 1; } if (bad) continue;
        lkh_wall(&v, k ? LKH_EPAIR : LKH_SPAIR, o + 16 * b + PO(k ? LKH_EPAIR : LKH_SPAIR), 0, 0); if (v.nx[k] < 23) v.xp[k][v.nx[k]++] = k ? v.Y + 3 - 16 * b : 288 + 16 * b - 6; e = b; } }
    else if (h->style == 2) {}   /* town houses have no posts */
    else if (big && !k) { lkh_wall(&v, LKH_SPAIR, PO(LKH_SPAIR), 0, 0); lkh_wall(&v, LKH_SPAIRR, n + PO(LKH_SPAIRR), 0, 0); lkh_wall(&v, LKH_SHEAD, n + PO(LKH_SHEAD), 0, 0); OCC(9, 25); OCC(n - 23, n - 7); }
    else if (big) { lkh_wall(&v, LKH_EPOST, o + PO(LKH_EPOST), 0, 0); lkh_wall(&v, LKH_EPAIR, o + n + PO(LKH_EPAIR), 0, 0); OCC(7, 24); OCC(n - 26, n - 9); }
    else { OCC(0, 0); OCC(n, n); }
    for (i = 0; i < h->nd; i++) if (h->door[i].side == k) OCC(16 * h->door[i].c - 9, 16 * h->door[i].c + 24);
    for (i = 0; i < h->nw; i++) if (h->win[i].side == k) { int q, dup = 0; for (q = 0; q < no; q++) if (occ[2 * q] < 16 * h->win[i].c + 14 && occ[2 * q + 1] > 16 * h->win[i].c - 7) { dup = 1; if (occ[2 * q] > 16 * h->win[i].c - 7) occ[2 * q] = 16 * h->win[i].c - 7; if (occ[2 * q + 1] < 16 * h->win[i].c + 14) occ[2 * q + 1] = 16 * h->win[i].c + 14; } if (!dup) OCC(16 * h->win[i].c - 7, 16 * h->win[i].c + 14); }
    for (i = 0; i < h->nx; i++) if (h->ex[i].kind != LKX_HOOD && !LKX_ISDOOR(h->ex[i].kind) && h->ex[i].side == k && lkr_h_doorat(h, k, h->ex[i].c) < 0) { int a, b, q, dup = 0; lkr_h_span(h, h->ex[i].kind, h->ex[i].c, 0, &a, &b); for (q = 0; q < no; q++) if (occ[2 * q] < b && a < occ[2 * q + 1]) { dup = 1; if (occ[2 * q] > a) occ[2 * q] = a; if (occ[2 * q + 1] < b) occ[2 * q + 1] = b; } if (!dup) OCC(a, b); }
    if (big && !h->style) lkh_posts(&v, k, occ, no);
    for (i = 0; i < h->nw; i++) if (h->win[i].side == k) lkh_wall(&v, k ? LKH_EWIN : LKH_SWIN, o + 16 * h->win[i].c + PO(k ? LKH_EWIN : LKH_SWIN), lkr_h_sh(h) * h->win[i].fl, 1);
    for (i = 0; i < h->nd; i++) if (h->door[i].side == k) { const int a = o + 16 * h->door[i].c; int q, r; lkh_wall(&v, k ? LKH_EDOOR : LKH_SDOOR, a + PO(k ? LKH_EDOOR : LKH_SDOOR), 0, 0); lkh_wall(&v, k ? LKH_EDOORL : LKH_SDOORL, a + PO(k ? LKH_EDOORL : LKH_SDOORL), 0, h->style == 2 ? 5 : 1);
      if (k && big && !h->style && h->door[i].c == h->d - 3) for (q = a + 23; q <= a + 25; q++) for (r = 0; r < 42 + v.dz; r++) { y = lkh_foot(&v, q) - r - v.V0; if (y >= 0 && y < v.H) v.pic[y * v.W + q] = 0; } } }   /* a door right beside the corner posts: the 3 columns of wall between them read as green dots */
  if (v.K->np >= LKH_XN) for (k = 0; k < 2; k++) for (i = 0; i < h->nx; i++) if (h->ex[i].kind != LKX_HOOD && h->ex[i].side == k) { const int o = k ? v.nS : 0, kd = h->ex[i].kind, up = h->style != 2 && kd >= LKX_SIGN1 && kd <= LKX_SIGN4 && h->ex[i].fl > 0 && lkr_h_doorat(h, k, h->ex[i].c) >= 0 ? 8 : 0;   /* (a sign above a door: over its middle) */
      /* drawn for ONE wall in the original (shutter, bell: S; cloth, skull: E): mirrored on the other one, so that they lean / look the right way (user 2026-12-21: the skull); signs stay readable */
      const int mi = kd == LKX_SHUTTER || kd == LKX_BELL ? k : kd == LKX_CLOTH || kd == LKX_SKULL ? !k : 0, po = mi && LKX_ISDOOR(kd) ? 16 - PO(LKH_X0 + kd) - v.K->pc[LKH_X0 + kd].w : PO(LKH_X0 + kd);
      if (LKH_X0 + kd < v.K->np) lkh_wall(&v, LKH_X0 + kd, o + 16 * h->ex[i].c + up + po, v.K->low + (LKX_ISDOOR(kd) ? 0 : lkr_h_sh(h) * h->ex[i].fl), mi ? 3 : 1); }
#undef PO
#undef OCC
  if (h->style == 1 && lkr_h_ridge(h) > 1 && v.K->np > LKH_N) {   /* Destel: the rolled ridge of a long roof (mirrored along x) */
    const int n = lkr_h_ridge(h) - 1, w = v.K->pc[LKH_N].w, hh = v.K->pc[LKH_N].h; const uint16_t *p = v.K->pc[LKH_N].px; int a, r;
    for (i = 0; i < n; i++) for (a = 0; a < w; a++) for (r = 0; r < hh; r++) { const int u = a + v.K->pc[LKH_N].off; x = 1040 + (ey > ex ? u - 16 * i : 16 * i - 1 - u) - v.U0; y = 312 + 8 * i + r - v.dz - v.V0; if (p[a * hh + r] != 0xFFFF && x >= 0 && y >= 0 && x < v.W && y < v.H) v.pic[y * v.W + x] = p[a * hh + r]; } }
  else if (h->style != 2) { const int n = lkr_h_ridge(h), d = ey > ex ? -1 : 1; for (i = 0; i < n; i++) if (h->style == 1 || h->nwood < 0 || (i < 32 && (h->wood >> i & 1))) { const int w = v.K->pc[LKH_WOOD].w, hh = v.K->pc[LKH_WOOD].h; const uint16_t *p = v.K->pc[LKH_WOOD].px; int a, r;
      for (a = 0; a < w; a++) for (r = 0; r < hh; r++) { x = 1040 + d * 16 * i + a + v.K->pc[LKH_WOOD].off - v.U0; y = 312 + 8 * i + r - v.dz - v.V0; if (p[a * hh + r] != 0xFFFF && x >= 0 && y >= 0 && x < v.W && y < v.H) v.pic[y * v.W + x] = p[a * hh + r]; } } }
  if (v.K->np >= LKH_XN) { int q; for (q = 0; q < 2 * (h->w + h->d); q++) for (i = 0; i < h->nx; i++) if (h->ex[i].kind == LKX_HOOD && h->ex[i].side + h->ex[i].c == q) { const int w = v.K->pc[LKH_X0].w, hh = v.K->pc[LKH_X0].h; const uint16_t *p = v.K->pc[LKH_X0].px; int a, r;   /* roof hoods, back to front (drawn at cell 3, 1 of house B: 9 / 23 px from the back corner) */
      for (a = 0; a < w; a++) for (r = 0; r < hh; r++) { x = 1049 + 16 * ((h->ex[i].side - 3) - (h->ex[i].c - 1)) + a - v.U0; y = 312 + 23 + 8 * ((h->ex[i].side - 3) + (h->ex[i].c - 1)) + r - v.dz - v.V0; if (p[a * hh + r] != 0xFFFF && x >= 0 && y >= 0 && x < v.W && y < v.H) v.pic[y * v.W + x] = p[a * hh + r]; } } }
  /* depth: the wall planes, the thatch by its measured height */
  z = (int16_t *)malloc(2 * (size_t)v.W * v.H);
  for (x = 0; x < v.W; x++) { const int f = lkh_foot(&v, x); const double kk = v.U0 + x + .5 - 1184;
    for (y = 0; y < v.H; y++) { const double V = v.V0 + y + .5; double zz;
      if (h->style == 2 && f - (y + v.V0) < 47 + v.dz) zz = (x < v.nS ? v.Y + 3 + kk / 2 : v.X + 3 - kk / 2) - V;
      else if (f - (y + v.V0) < 46 + v.K->low + v.dz) zz = (x < v.nS ? v.Y + kk / 2 : v.X - kk / 2) - V;
      else { double s, best = 1e9; zz = 50 + v.dz; for (s = v.X + v.Y + 8; s > 287 + 431; s -= 1) { const double zr = lkh_roofz(&v, (s + kk) / 2, (s - kk) / 2), d = s / 2 - V - zr; if (zr < 0) continue; if (d < best) { best = d; zz = s / 2 - V; } if (d <= 0) break; } }
      z[y * v.W + x] = (int16_t)nearbyint(zz); } }
  m = (lkc_elem *)calloc(1, sizeof *m); snprintf(m->name, sizeof m->name, "house"); m->rx = v.U0 - 1184 + 144; m->ry = v.V0 - 360; m->w = v.W; m->h = v.H; m->pix = v.pic;
  m->nfp = h->w * h->d; m->fpo = (int8_t (*)[2])malloc(2 * (size_t)m->nfp); m->fpw = (uint16_t *)malloc(2 * (size_t)m->nfp); for (k = 0, y = 0; y < h->d; y++) for (x = 0; x < h->w; x++, k++) { m->fpo[k][0] = (int8_t)x; m->fpo[k][1] = (int8_t)y; m->fpw[k] = (uint16_t)(0x4000 | (3 + h->up) << 8); }   /* as the original (592: $4300) */
  lkh_model(h, &v, m); *zout = z; return m; }
static int lkr_h_pick(const lkc_cat *c, const lkr_hspec *h, int px, int py, int *side, int *cell, int *row, int *wood) {   /* the editor: what is at picture point (px, py) of the house's element: 0 nothing, 1 a wall (side, cell, rows above the foot), 2 the roof (*wood = the ridge place there, -1 none) */
  lkh_cv v; int f, r, i, U, V, a; const int ex = h->w - 5, ey = h->d - 5, d = ey > ex ? -1 : 1; if (h->kit >= c->nhs) return 0;
  if (h->style == 3) { const struct lkc_house *K = &c->hs[h->kit]; const int x = px - 16 * h->d - K->foot, y = py - 56 - K->low; *wood = -1; *side = 1; *cell = LKH_CHDOOR; *row = 0;   /* the church: its porch = the door, the rest opens its window */
    if (K->np < 4 || x < 0 || y < 0 || x >= K->pc[0].w || y >= K->pc[0].h) return 0; for (i = 0; i < 3; i++) if (K->pc[i].px[x * K->pc[i].h + y] != 0xFFFF) return x >= 200 && x < 242 && y >= 98 ? 1 : 2; return 0; }
  v.K = &c->hs[h->kit]; v.dz = 16 * h->up; v.nS = 16 * h->w; v.nE = 16 * h->d; v.W = v.nS + v.nE; v.U0 = 960 - 16 * ey; v.V0 = 304 - v.dz; v.X = 365 + 16 * ex; v.Y = 509 + 16 * ey;
  *wood = -1; if (px < 0 || px >= v.W || py < 0) return 0; U = v.U0 + px; V = v.V0 + py; f = lkh_foot(&v, px) - v.K->low; r = f - V; if (r < -v.K->low) return 0;
  a = px < v.nS ? px : px - v.nS; *side = px >= v.nS; *cell = a / 16; *row = r; if (r < (h->style == 2 ? 47 : 46) + v.dz) return 1;
  if (h->style == 2) return V >= 312 - v.dz + abs(U - 1040) / 2 ? 2 : 0;
  for (i = 0; i < lkr_h_ridge(h); i++) if (abs(U - (1040 + d * 16 * i)) <= 9 && V + v.dz >= 308 + 8 * i && V + v.dz <= 332 + 8 * i) *wood = i;
  return 2 * V + U + 2 * v.dz >= 1660 && 2 * V - U + 2 * v.dz >= -420 ? 2 : 0; }
static void lkr_house_free(lkc_elem *m) { if (!m) return; free(m->pix); free(m->fpo); free(m->fpw); free((void *)m->cells); free((void *)m->tris); free(m); }

/* compose: spec = parsed room file; returns NULL with a message on errors */
/* BACK WALLS (user 2026-12-12): the room-boundary walls along the back edges, set per edge cell (room file "walls": [["R" | "L", a0, a1, "set"], ...],
   R = the right wall along y = 0 (cells x = a0 .. a1), L = the left wall along x = 0; "wdoors": [["R" | "L", first cell], ...]).  Block model of the
   scratch preview lktest/wand/bw2.py: a block (X, Y) above the back edge belongs to the wall cell X - Y (right) or Y - X (left); source = the same block
   of room 234 shifted to that cell's height, the along cell mapped to the corner / one of 4 repeating cells / the door / the front end.
   ov: 1 = only the FG over a floor block (foot lip), 0 = a wall block.  Returns the block id, -1 = none. */
/* KIT WALLS (2026-12-22, user: King Nole's palace): room file "walls": [["R" | "L", a0, a1, "palace", up], ...] (up = height steps above the room's ground, default 6), doors = "wdoors" as before,
   parts "wparts": [["R" | "L", q, k, "pillar" | "ornament" | "skull" | "demon" | "torch_gold" | "torch_iron"], ...]: q = first cell along the wall, k = lowest row above the ground.
   Pillars stand by themselves at both ends of a run and every 4 cells; a "pillar" part turns that column over (on / off). */
enum { LKW_PCAP, LKW_PIL, LKW_PFOOT, LKW_BCAP, LKW_BR, LKW_BFOOT, LKW_ORN };
enum { LKP_PILLAR, LKP_ORN, LKP_SKULL, LKP_DEMON, LKP_TORCH };   /* LKP_TORCH + i = catalogue torch i */
typedef struct { int8_t side, q, k, kind; } lkr_wpart;
typedef struct { int ledge; int8_t set[2][64]; int8_t up[2][64]; uint8_t door[2][64]; int np; lkr_wpart part[96]; } lkr_kwalls;   /* ledge: the face of a raised floor (rock, shrine, facade: no jagged top / roof, the rows from the foot); set: -1 none; door: 1 = a door starts here, 2 = a narrow one */
static int lkr_kwset(const lkc_cat *c, const char *n) { int i; if (!n) return -1; for (i = 0; i < c->nkw; i++) if (!strcmp(c->kw[i].key, n)) return i; return -1; }
static int lkr_wpkind(const lkc_cat *c, const char *n) { static const char *const nm[4] = { "pillar", "ornament", "skull", "demon" }; int i; if (!n) return -1; for (i = 0; i < 4; i++) if (!strcmp(nm[i], n)) return i; for (i = 0; i < c->nto; i++) if (!strcmp(c->to[i].key, n)) return LKP_TORCH + i; return -1; }
static void lkr_wpsize(const lkc_cat *c, int kind, int *w, int *h) { *w = kind == LKP_SKULL ? 2 : kind == LKP_DEMON ? 5 : 1; *h = *w; if (kind >= LKP_TORCH) { *h = 2; if (c && kind - LKP_TORCH < c->nto) { *w = c->to[kind - LKP_TORCH].cw; *h = c->to[kind - LKP_TORCH].ch; } } }   /* cells along the wall x rows */
static int lkr_kwfr(const lkc_cat *c, int set, int sd, int nar) { const int n = c->kw[set].s[sd].d[nar].w - c->kw[set].s[sd].d[nar].ex; return n > 0 ? n / 2 : 0; }   /* frame cells before a door's opening (palace, hall 1, the wooden double door 0) */
static int lkr_kwpillar(const lkc_cat *c, const lkr_kwalls *K, int sd, int q) {   /* 1 = a pillar column (before doors and pictures cover it) */
  int i, a0 = q, a1 = q, on; if (q < 0 || q > 63 || K->set[sd][q] < 0) return 0; { const int sy = c->kw[K->set[sd][q]].style; if (sy == 2 || sy >= 5) return 0; if (sy == 4) { for (i = 0; i < K->np; i++) if (K->part[i].side == sd && K->part[i].q == q && K->part[i].kind == LKP_PILLAR) return 1; return q == 0 || q == 63 || K->set[sd][q - 1] != K->set[sd][q] || K->set[sd][q + 1] != K->set[sd][q]; } if (sy == 1) { if (K->door[sd][q] || (q >= 4 && K->door[sd][q - 4])) return 1; } }   /* bricks: none; log walls: a post at both ends of a run; the castle hall: a door has one at both sides, its own ones stay 3 cells away from those and from the end */ while (a0 > 0 && K->set[sd][a0 - 1] >= 0) a0--; while (a1 < 63 && K->set[sd][a1 + 1] >= 0) a1++;
  on = q == a0 || q == a1 || ((q - a0) % 4 == 0 && a1 - q > 1);
  if (on && q != a0 && q != a1) { for (i = 1; i < 5 && q - i + 1 >= 0; i++) if (K->door[sd][q - i + 1] && i <= (K->door[sd][q - i + 1] == 2 ? 3 : 4)) on = 0;   /* an own pillar never shows behind a door or a picture */
    for (i = 0; i < K->np; i++) if (K->part[i].side == sd && (K->part[i].kind == LKP_SKULL || K->part[i].kind == LKP_DEMON) && q >= K->part[i].q && q < K->part[i].q + (K->part[i].kind == LKP_SKULL ? 2 : 5)) on = 0; else if (K->part[i].side == sd && K->part[i].kind >= LKP_TORCH) { int w, h; lkr_wpsize(c, K->part[i].kind, &w, &h); if (w > 2 && q >= K->part[i].q && q < K->part[i].q + w) on = 0; } }
  if (on && q != a0 && q != a1 && c->kw[K->set[sd][q]].style == 1) { if (a1 - q < 3) on = 0; for (i = -2; i <= 2; i++) if (q + i >= 0 && q + i < 64 && (K->door[sd][q + i] || (q + i >= 4 && K->door[sd][q + i - 4]))) on = 0; }
  for (i = 0; i < K->np; i++) if (K->part[i].side == sd && K->part[i].q == q && K->part[i].kind == LKP_PILLAR) on = !on; return on; }
static int lkr_kwdoor(const lkc_cat *c, const lkr_kwalls *K, int sd, int q, int *kd) {   /* column of a door in cell q, -1 none; *kd = 0 the door, 1 the narrow one */
  int d; for (d = 0; d < 6 && q - d >= 0; d++) if (K->door[sd][q - d] && K->set[sd][q - d] >= 0) { *kd = K->door[sd][q - d] == 2; if (d < c->kw[K->set[sd][q - d]].s[sd].d[*kd].w) return d; } return -1; }
static int lkr_kwtile(const lkc_cat *c, const lkr_kwalls *K, int sd, int q, int k, int foot, int *lint) {   /* the tile of cell q, row k (above the ground; foot = the lowest row drawn); *lint = lintel tile whose lowest px rows lie over it */
  const struct lkc_kside *S = &c->kw[K->set[sd][q]].s[sd]; int dk = 0; const int up = K->up[sd][q], d = lkr_kwdoor(c, K, sd, q, &dk); int i, w, h; unsigned v = (unsigned)(q * 7 + k * 13 + sd * 5 + (q * k) * 3); *lint = -1;
  if (d >= 0 && k >= 0 && k < S->d[dk].rows) return S->d[dk].t[k * S->d[dk].w + d];
  if (d >= 0 && S->d[dk].top && k == S->d[dk].rows) *lint = S->d[dk].t[k * S->d[dk].w + d];
  if (c->kw[K->set[sd][q]].style == 1) {   /* the castle hall: one arch between two pillars; lists = column kinds (pillar, arch left end, middle, right end; rows base, 1, body, arch top), LKW_BR = the frieze, LKW_BFOOT = a middle cell's arch top (tools/castlestudy) */
    int l = LKW_PCAP, r4 = k == foot ? 0 : k == up - 2 ? 3 : k == foot + 1 ? 1 : 2; if (k == up - 1) return S->t[LKW_BR][0];
    if (!lkr_kwpillar(c, K, sd, q)) { const int pn = q == 0 || K->set[sd][q - 1] < 0 || lkr_kwpillar(c, K, sd, q - 1), pf = q == 63 || K->set[sd][q + 1] < 0 || lkr_kwpillar(c, K, sd, q + 1);
      if (!sd) l = pn && !pf ? LKW_PIL : pf && !pn ? LKW_BCAP : LKW_PFOOT; else l = pf && !pn ? LKW_PIL : q >= 62 || K->set[sd][q + 2] < 0 || lkr_kwpillar(c, K, sd, q + 2) ? LKW_BCAP : LKW_PFOOT;   /* (left wall: the arch's left corner reaches into the next tile) */
      if (l == LKW_PFOOT && r4 == 3) return S->t[LKW_BFOOT][0]; }
    return S->t[l][r4 % S->n[l]]; }
  if (c->kw[K->set[sd][q]].style >= 6) { const int V = S->n[LKW_PIL] > 0 ? S->n[LKW_PIL] : 1, tc = c->kw[K->set[sd][q]].style == 7 ? q % V : (int)((unsigned)((q * 7 + q * q * 3) >> 1) % (unsigned)V), T = S->n[LKW_PCAP] / V, G = S->n[LKW_PFOOT] / V, j = K->ledge ? 999 : up - 1 - k, f = k - foot;   /* whole columns of the original: V of them (LKW_PIL = the row that repeats), T rows from the top, G from the foot; 6 = by a hash (rock), 7 = in order (shrines) */
    if (j < T) return S->t[LKW_PCAP][j * V + tc]; if (f < G) return S->t[LKW_PFOOT][f * V + tc]; return S->t[LKW_PIL][tc]; }
  if (c->kw[K->set[sd][q]].style == 5) { const int j = K->ledge && S->n[LKW_PCAP] > 3 ? 999 : up - 1 - k, f = k - foot;   /* rows counted: LKW_PCAP from the top, LKW_PFOOT from the foot, the middle (LKW_PIL) repeats (castle facade, rampart) */
    if (j < S->n[LKW_PCAP]) return S->t[LKW_PCAP][j]; if (f < S->n[LKW_PFOOT]) return S->t[LKW_PFOOT][f]; return S->t[LKW_PIL][(unsigned)(q * 3 + k + 64) % (unsigned)S->n[LKW_PIL]]; }
  if (c->kw[K->set[sd][q]].style == 4) { const int fe = q == 63 || K->set[sd][q + 1] != K->set[sd][q];   /* logs: LKW_PIL = post at the near / far end, LKW_PCAP = cap, cap at the far end */
    if (k == up - 1) return S->t[LKW_PCAP][fe && S->n[LKW_PCAP] > 1]; if (lkr_kwpillar(c, K, sd, q)) return S->t[LKW_PIL][fe]; return S->t[k == foot ? LKW_BFOOT : LKW_BR][v % (unsigned)S->n[k == foot ? LKW_BFOOT : LKW_BR]]; }
  for (i = K->np - 1; c->kw[K->set[sd][q]].style == 0 && i >= 0; i--) { const lkr_wpart *P = &K->part[i]; if (P->side != sd || P->kind == LKP_PILLAR || P->kind >= LKP_TORCH) continue; lkr_wpsize(c, P->kind, &w, &h);
    if (q >= P->q && q < P->q + w && k >= P->k && k < P->k + h) { const int a = q - P->q, b = k - P->k; return P->kind == LKP_ORN ? S->t[LKW_ORN][0] : P->kind == LKP_SKULL ? S->skull[b * 2 + a] : S->demon[b * 5 + a]; } }
  if (lkr_kwpillar(c, K, sd, q)) { if (k == foot) return S->t[LKW_PFOOT][q % S->n[LKW_PFOOT]]; if (k == up - 1) return S->t[LKW_PCAP][0]; return S->t[LKW_PIL][(unsigned)(k + q + 64) % 3 % (unsigned)S->n[LKW_PIL]]; }
  { const int l = k == foot ? LKW_BFOOT : k == up - 1 ? LKW_BCAP : LKW_BR; v ^= v >> 3; return S->t[l][v % (unsigned)S->n[l]]; }
}
static void lkr_kwread(const lkc_cat *c, const lkj *spec, lkr_kwalls *K) {
  lkj *a, *e; int q; memset(K, 0, sizeof *K); memset(K->set, -1, sizeof K->set); if (!c->nkw) return;
  for (e = (a = lkj_get(spec, "walls")) ? a->v : NULL; e; e = e->next) { lkj *sd = lkj_at(e, 0), *nm = lkj_at(e, 3); const int side = sd && sd->s && sd->s[0] == 'L', st = lkr_kwset(c, nm && nm->s ? nm->s : NULL); int up = lkj_i(e, 4, 6); if (st < 0) continue; if (up < 3) up = 3; if (up > 14) up = 14;
    for (q = lkj_i(e, 1, 0); q <= lkj_i(e, 2, -1); q++) if (q >= 0 && q < 64) { K->set[side][q] = (int8_t)st; K->up[side][q] = (int8_t)up; } }
  for (e = (a = lkj_get(spec, "wdoors")) ? a->v : NULL; e; e = e->next) { lkj *sd = lkj_at(e, 0); q = lkj_i(e, 1, -1); if (q >= 0 && q < 64) { const int s2 = sd && sd->s && sd->s[0] == 'L', nar = lkj_i(e, 2, 0) == 1, fr = K->set[s2][q] >= 0 ? lkr_kwfr(c, K->set[s2][q], s2, nar) : 1; if (q >= fr) K->door[s2][q - fr] = nar ? 2 : 1; } }   /* "wdoors" names the first cell of the opening (= its exit); a kit door's frame starts one cell before */
  for (e = (a = lkj_get(spec, "wparts")) ? a->v : NULL; e && K->np < 96; e = e->next) { lkj *sd = lkj_at(e, 0), *nm = lkj_at(e, 3); const int kd = lkr_wpkind(c, nm && nm->s ? nm->s : NULL); lkr_wpart *P = &K->part[K->np];
    if (kd < 0) { fprintf(stderr, "compose: unknown wall part '%s'\n", nm && nm->s ? nm->s : "?"); continue; } P->side = (int8_t)(sd && sd->s && sd->s[0] == 'L'); P->q = (int8_t)lkj_i(e, 1, 0); P->k = (int8_t)lkj_i(e, 2, 0); P->kind = (int8_t)kd; if (P->q < 0 || P->q > 63) continue; K->np++; }
}
typedef struct { int8_t set[2][64], door[2][64]; int8_t h[2][64], fl[2][64]; } lkr_bws;   /* fl: the edge cell has floor */
/* -> 1 and the block ids (BG: mirrored where the mix says so; FG: the FG block at this FG position), *fl: bit 0 left wall, bit 1 edge row (the floor row of the
   back edge cells: its BG only where no floor shows), bit 2 a door cell; 0 = no wall here */
static int lkr_bw_block(const lkc_cat *c, const lkr_bws *S, int X, int Y, int *bg, int *fg, int *fl, int pre) {   /* pre: only the 'before the start' FG (k -1), for a one-cell gap where an end piece holds the cell */
  const uint8_t *P = c->bwp; const int F = P[0], O = P[1], NS = P[2], N = P[12]; int side = X - Y >= 0 ? 0 : 1, a, k = 0, set, h, src, Xf, Yf, sx, sy, mir = 0, edge = 0, door; const struct lkc_bwall *B;
  *bg = *fg = -1; *fl = 0; if (!c->nbw) return 0;
  if (side == 0 && X == Y && S->set[0][0] < 0) side = 1;   /* the corner column goes with the left wall when there is no right wall at x = 0 */
  a = side ? Y - X : X - Y; if (a < 0 || a >= 64) return 0;
  if (pre) { if (S->set[side][a] < 0 && a + 1 < 64 && S->set[side][a + 1] >= 0) k = -1; else return 0; }
  else if (S->set[side][a] >= 0) k = 0; else if (a >= 1 && S->set[side][a - 1] >= 0) k = 1; else if (a >= 2 && S->set[side][a - 2] >= 0 && S->set[side][a - 1] < 0) k = 2;
  else if (a + 1 < 64 && S->set[side][a + 1] >= 0) k = -1; else return 0;   /* k -1: the cell before a wall's start: only its FG (the black cap that cuts the top of the first cell, user 2026-12-12 'oben schliesst es nicht sauber ab') */
  set = S->set[side][a - k]; h = S->h[side][a - k]; if (set >= c->nbw) return 0; B = &c->bw[set];
  { const int mid = k > 0 && S->fl[side][a - k + 1];   /* a wall ending INSIDE the edge (floor after it): the source's end reaches down past the floor's front edge, so here the end comes one cell earlier and nothing after it */
    if (mid && k == 2) return 0; if (mid && k == 1) k = 2 + 8; }   /* (k 10 = the left end piece on the first cell after the wall) */
  Xf = X + 5 + h; Yf = Y + 5 + h; door = !k && S->door[side][a] >= 0;
  if (k > 8) src = side ? 6 + NS + 2 : 6 + NS + 1;                                            /* mid-edge end: the end piece (left wall: source cell 22, right: 21) */
  else if (k > 0) src = 6 + NS + k;                                                          /* past the last wall cell: the front end */
  else if (k < 0) { int id0 = P[3 + side]; src = a + 7 < id0 ? a + 7 : id0 + (a + 7 - id0) % 4; }   /* before the start: the cell's own phase (FG only) */
  else if (door) src = P[side ? 7 : 5] + S->door[side][a];                                   /* a door cell */
  else { int id0 = P[3 + side]; src = a + 7 < id0 ? a + 7 : id0 + (a + 7 - id0) % 4; }     /* corner, then the 4 repeating cells */
  if (side == 0) { if (Yf < F) { sx = src - 7 + Yf; sy = Yf; } else if (Yf == F && Xf >= F && k >= 0) { sx = src + O; sy = F; edge = 1; } else return 0; }
  else { if (Xf < F) { sx = Xf; sy = src - 7 + Xf; mir = !k && !door && Xf >= P[9] && Xf <= P[10] && a + 7 >= P[4] && ((a + 7 - P[4]) / 4) % 2 == 1; }
         else if (Xf == F && Yf > F && k >= 0) { sx = F; sy = src + O; edge = 1; } else return 0; }
  if (sx < 0 || sy < 0 || sx >= N || sy >= N) return 0;
  { int b0 = (mir ? B->mi : B->bg)[sy * N + sx], f0 = B->fg[sy * N + sx]; *bg = b0 == 0xFFFF || k < 0 ? -1 : b0; *fg = f0 == 0xFFFF ? -1 : f0; }
  *fl = side | (edge ? 2 : 0) | (door ? 4 : 0) | (k > 0 ? 8 : 0); return 1;   /* bit 3: an end piece (drawn only where no floor of the room shows) */
}
static int lkr_ladder(const lkc_cat *c, const char *n) { int i; if (!n || !*n) return c->nld ? 0 : -1; for (i = 0; i < c->nld; i++) if (!strcmp(c->ld[i].name, n)) return i; return -1; }   /* "" = the first style */
static int lkr_bwset(const lkc_cat *c, const char *n) { int i; if (!n) return -1; for (i = 0; i < c->nbw; i++) if (!strcmp(c->bw[i].key, n)) return i; return -1; }

static int lkr_kstair(const lkc_cat *c, const char *n) { int i; if (!n) return -1; for (i = 0; i < c->nks; i++) if (!strcmp(c->ks[i].key, n)) return i; return -1; }
static int lkr_csfoot(const lkr_hmap *m, int x, int y, int top) {   /* the floor a carpet stair starts from: with n = top - floor steps its first carpet cell is row y + 2 (n - 1); -1 = it does not fit */
  int g; for (g = top - 2; g >= 0 && g >= top - 10; g--) if (lkr_get(m, x, y + 2 * (top - g - 1)) == g && lkr_get(m, x + 1, y + 2 * (top - g - 1)) == g) return g; return -1; }
static lkr_room *lkr_compose(const lkc_cat *c, const lkj *spec, int room, int tpl, char *err, size_t errn) {
  static lkr_hmap hm; lkr_hf HF = { 0, &hm, 0, 0, 0, 0, 0 }, HX = { 1, &hm, 0, 0, 0, 0, 0 }; lkr_room *R; int W, Hh, g, x, y, i, k, X, Y;
  lkr_col cols[32]; int ncol = 0; struct lkr_anim_px *an = NULL; int nan = 0, can = 0; struct { int shx, shy, tx, ty; const lkc_stair *s; } places[64]; int npl = 0; int cst[16][4], ncs = 0, kst[160][4], nkst = 0;
  int exmap[LKR_N][LKR_N][3]; static int16_t gmap[LKR_N][LKR_N]; static uint16_t terr[2600 * 1600]; static uint32_t torg[2600 * 1600]; static uint8_t terrset[2600 * 1600], zset[2600 * 1600], amk[2600 * 1600]; static int16_t zbuf[2600 * 1600];
  lkj *a, *e;
  int x0 = 1 << 30, y0 = 1 << 30, x1 = -(1 << 30), y1 = -(1 << 30), PW, PH, PAD = 260;
  #define FAIL(...) do { snprintf(err, errn, __VA_ARGS__); return NULL; } while (0)
  a = lkj_get(spec, "size"); W = lkj_i(a, 0, 0); Hh = lkj_i(a, 1, 0); e = lkj_get(spec, "ground"); g = e && e->t == 1 ? (int)e->n : 1;
  if (W < 1 || Hh < 1 || W > 62 || Hh > 62) FAIL("size %d x %d (1..62)", W, Hh);
  for (x = 0; x < LKR_N; x++) for (y = 0; y < LKR_N; y++) hm.H[x][y] = LKR_NONE;
  for (y = 0; y < Hh; y++) for (x = 0; x < W; x++) lkr_set(&hm, x, y, g);
  for (e = (a = lkj_get(spec, "boxes")) ? a->v : NULL; e; e = e->next) { int bx0 = lkj_i(e, 0, 0), by0 = lkj_i(e, 1, 0), bx1 = lkj_i(e, 2, -1), by1 = lkj_i(e, 3, -1), h = lkj_i(e, 4, g);
    for (y = by0; y <= by1; y++) for (x = bx0; x <= bx1; x++) lkr_set(&hm, x, y, h); }
  for (e = (a = lkj_get(spec, "holes")) ? a->v : NULL; e; e = e->next) for (y = lkj_i(e, 1, 0); y <= lkj_i(e, 3, -1); y++) for (x = lkj_i(e, 0, 0); x <= lkj_i(e, 2, -1); x++) lkr_set(&hm, x, y, LKR_NONE);   /* no floor (room editor 'Hole') */
  /* grounds (room editor 'Grounds'): [x0, y0, x1, y1, "key"] -> per cell fill ground (-1 = the set's default grass); later entries win */
  memset(gmap, -1, sizeof gmap); lkr_qpix_init();
  for (e = (a = lkj_get(spec, "grounds")) ? a->v : NULL; e; e = e->next) { lkj *nm = lkj_at(e, 4); int gi = lkr_ground(c, nm && nm->s ? nm->s : NULL);
    if (gi < 0) { fprintf(stderr, "compose: unknown ground '%s' (taken out of the catalogue?), the set's default ground there\n", nm && nm->s ? nm->s : "?"); continue; }   /* 2026-12-12: 'Leaves' (bushes) was taken out; old rooms still compose */
    for (y = lkj_i(e, 1, 0); y <= lkj_i(e, 3, -1); y++) for (x = lkj_i(e, 0, 0); x <= lkj_i(e, 2, -1); x++) if (x + 12 >= 0 && y + 12 >= 0 && x + 12 < LKR_N && y + 12 < LKR_N) gmap[x + 12][y + 12] = (int16_t)gi; }
  for (e = (a = lkj_get(spec, "stairs")) ? a->v : NULL; e; e = e->next) { lkj *nm = lkj_at(e, 3); const lkc_stair *s = lkr_stair(c, nm && nm->s ? nm->s : "");
    int tx = lkj_i(e, 0, 0), ty = lkj_i(e, 1, 0), top = lkj_i(e, 2, 0), dh, dX, dY;
    if (nm && nm->s && !strcmp(nm->s, "carpet") && c->cs[0].px) { const int gf = lkr_csfoot(&hm, tx, ty, top), n = top - gf; int r5; if (gf < 0) continue;   /* the castle's CARPET STAIR (2026-12-22): 2 cells wide + 1 cell of stone steps with the railing, 2 cells per step, from the floor in front (any height); x, y = the step below the terrace, as the other stairs */
      if (ncs < 16) { cst[ncs][0] = tx; cst[ncs][1] = ty; cst[ncs][2] = top; cst[ncs][3] = gf; ncs++; } for (r5 = 0; r5 < 2 * (n - 1); r5++) for (k = 0; k < 3; k++) lkr_set(&hm, tx + k, ty + r5, top - 1 - r5 / 2); continue; }
    { const int ki = lkr_kstair(c, nm && nm->s ? nm->s : NULL); if (ki >= 0) { int gf, r5, n; for (gf = top - 2; gf >= 0 && gf >= top - 10; gf--) if (lkr_get(&hm, tx, ty + top - gf - 1) == gf && lkr_get(&hm, tx + 1, ty + top - gf - 1) == gf) break; if (gf < 0 || gf < top - 10) continue; n = top - gf - 1;   /* step stairs (2026-12-23): 2 cells wide, one row per step, from the floor in front, any height up to 10 */
        for (r5 = 0; r5 < n; r5++) { for (k = 0; k < 2; k++) lkr_set(&hm, tx + k, ty + r5, top - 1 - r5); if (nkst < 160) { kst[nkst][0] = ki; kst[nkst][1] = tx; kst[nkst][2] = ty + r5; kst[nkst][3] = n - r5; nkst++; } } continue; } }
    if (!s) FAIL("unknown stair '%s'", nm && nm->s ? nm->s : "?");
    dh = top - s->htop; for (k = 0; k < 6; k++) lkr_set(&hm, tx + (k & 1), ty + k / 2, s->rel[k] + top);
    dX = (tx - s->fx) - dh; dY = (ty - s->fy) - dh; if (npl < 64) { places[npl].shx = 16 * (dX - dY); places[npl].shy = 8 * (dX + dY); places[npl].tx = tx; places[npl].ty = ty; places[npl].s = s; npl++; } }
  memset(exmap, -1, sizeof exmap);
  for (e = (a = lkj_get(spec, "exits")) ? a->v : NULL; e; e = e->next) { lkj *at = lkj_get(e, "at"), *dd = lkj_get(e, "dir"), *w = lkj_get(e, "width"), *lk = lkj_get(e, "look"), *to = lkj_get(e, "to"), *ta = lkj_get(e, "to_at");
    int d = lkr_dir(dd && dd->s ? dd->s : NULL), wd = w && w->t == 1 ? (int)w->n : 1;
    for (i = 0; i < wd && ncol < 32; i++) { lkr_col *q = &cols[ncol++]; int sdx = (d == 0 || d == 2) ? i : 0, sdy = (d == 0 || d == 2) ? 0 : i;
      q->door[0] = lkj_i(at, 0, 0) + sdx; q->door[1] = lkj_i(at, 1, 0) + sdy; q->to = to && to->t == 1 ? (int)to->n : 0; q->to_at[0] = lkj_i(ta, 0, 0) + sdx; q->to_at[1] = lkj_i(ta, 1, 0) + sdy; if (lkj_i(ta, 3, 0) > 0) { const int n = lkj_i(ta, 3, 0), ln = sdx + sdy < n ? sdx + sdy : n - 1; q->to_at[0] = lkj_i(ta, 0, 0) + (lkj_i(ta, 2, 0) ? 0 : ln); q->to_at[1] = lkj_i(ta, 1, 0) + (lkj_i(ta, 2, 0) ? ln : 0); }   /* (2026-12-22) linked exits (lk_or_link): the lanes of the OTHER exit (its direction and width), else the 2nd lane of a NW door arrived beside a SW exit, off the floor */
      q->dir = d; q->i = i;
      q->look = lkr_look(c, lk && lk->s ? lk->s : NULL); q->has = d < 4; { lkj *hd = lkj_get(e, "house"); q->hdoor = hd && hd->t == 5 && (d == 0 || d == 3); }   /* "house": true = the door of a house (2026-12-21): the typed cell is the free cell in FRONT of it, as the original (592: 23,29 type 4 before the door cell $2000) */ { lkj *lo = lkj_get(e, "locked"), *sw = lkj_get(e, "switch"), *ow = lkj_get(e, "open_when"); q->lock = lo && lo->t == 5; q->sw = sw && sw->t == 1 && sw->n >= 0 && sw->n < 208 ? (int)sw->n : -1; q->swon = !(ow && ow->s && !strcmp(ow->s, "off")); { lkj *ky = lkj_get(e, "key"); q->key = ky && ky->t == 5 && q->sw >= 0; if (q->key) q->swon = 1; } }
      if (q->has) { q->corr[0] = q->door[0] + lkr_exd[d][0]; q->corr[1] = q->door[1] + lkr_exd[d][1]; q->warp[0] = q->door[0] + 2 * lkr_exd[d][0]; q->warp[1] = q->door[1] + 2 * lkr_exd[d][1]; }
      else { q->warp[0] = q->door[0]; q->warp[1] = q->door[1]; } } }
  for (i = 0; i < ncol; i++) { lkr_col *q = &cols[i]; int h;
    if (!q->has || q->hdoor) continue; h = lkr_get(&hm, q->door[0], q->door[1]); if (h == LKR_NONE) FAIL("exit %d,%d is not a floor cell", q->door[0], q->door[1]);
    lkr_set(&hm, q->corr[0], q->corr[1], h); lkr_set(&hm, q->warp[0], q->warp[1], h);
    if (c->nkw && ((q->dir == 0 && q->door[1] == 0) || (q->dir == 3 && q->door[0] == 0))) { static lkr_kwalls KD; const int sd = q->dir == 3, qq = q->door[sd]; lkr_kwread(c, spec, &KD);   /* a door in a kit wall: the passage behind it has the threshold's ground (was the default grass: green dots at the sill) */
      if (qq >= 0 && qq < 64 && KD.set[sd][qq] >= 0) for (k = 0; k < 2; k++) { const int *cc = k ? q->warp : q->corr; const int gx = cc[0] + 12, gy = cc[1] + 12; if (gx >= 0 && gy >= 0 && gx < LKR_N && gy < LKR_N && gmap[gx][gy] < 0) gmap[gx][gy] = gmap[q->door[0] + 12][q->door[1] + 12]; } }
    if (q->look) { int ld = q->look->dir; int sd0 = q->look->door[0] + ((ld == 0 || ld == 2) ? q->i : 0), sd1 = q->look->door[1] + ((ld == 0 || ld == 2) ? 0 : q->i); int cl[3][2];
      cl[0][0] = q->door[0]; cl[0][1] = q->door[1]; cl[1][0] = q->corr[0]; cl[1][1] = q->corr[1]; cl[2][0] = q->warp[0]; cl[2][1] = q->warp[1];
      for (k = 0; k < 3; k++) { int gx = cl[k][0] + 12, gy = cl[k][1] + 12; if (gx < 0 || gy < 0 || gx >= LKR_N || gy >= LKR_N) continue;
        exmap[gx][gy][0] = (int)(q->look - c->ex); exmap[gx][gy][1] = sd0 + k * lkr_exd[ld][0]; exmap[gx][gy][2] = sd1 + k * lkr_exd[ld][1]; } } }
  { int mx = 0; for (x = 0; x < LKR_N; x++) for (y = 0; y < LKR_N; y++) if (hm.H[x][y] != LKR_NONE && hm.H[x][y] > mx) mx = hm.H[x][y]; HF.zl = HX.zl = mx + 1; }
  /* back walls (lkr_bw_block): per edge cell the set / door / height, then per block the BG / FG ids and flags */
  static int16_t bwb[LKR_N][LKR_N], bwf[LKR_N][LKR_N]; static int8_t bwo[LKR_N][LKR_N], bwon[2][64];   /* bwon: the edge cell carries a wall (its floor strip may be covered by the wall foot) */   /* bwo: 0 none, else 1 + flags (lkr_bw_block) */
  { lkr_bws BS; memset(BS.set, -1, sizeof BS.set); memset(BS.door, -1, sizeof BS.door); memset(BS.h, 0, sizeof BS.h); memset(BS.fl, 0, sizeof BS.fl);
    for (e = (a = lkj_get(spec, "walls")) ? a->v : NULL; e; e = e->next) { lkj *sd = lkj_at(e, 0), *nm = lkj_at(e, 3); int side = sd && sd->s && sd->s[0] == 'L', st = lkr_bwset(c, nm && nm->s ? nm->s : NULL), q;
      if (st < 0 && lkr_kwset(c, nm && nm->s ? nm->s : NULL) >= 0) continue;   /* a kit wall: drawn below */
      if (st < 0) { fprintf(stderr, "compose: unknown back wall '%s'\n", nm && nm->s ? nm->s : "?"); continue; }
      for (q = lkj_i(e, 1, 0); q <= lkj_i(e, 2, -1); q++) { int hh = side ? lkr_get(&hm, 0, q) : lkr_get(&hm, q, 0); if (q < 0 || q >= 64 || hh == LKR_NONE) continue; BS.set[side][q] = (int8_t)st; BS.h[side][q] = (int8_t)hh; } }
    { int sd, q; for (sd = 0; sd < 2; sd++) for (q = 0; q < 64; q++) bwon[sd][q] = (int8_t)(BS.set[sd][q] + 1); }   /* (1 + set index) */
    { int sd, q; for (sd = 0; sd < 2; sd++) for (q = 0; q < 64; q++) BS.fl[sd][q] = (int8_t)((sd ? lkr_get(&hm, 0, q) : lkr_get(&hm, q, 0)) != LKR_NONE); }
    for (e = (a = lkj_get(spec, "wdoors")) ? a->v : NULL; e; e = e->next) { lkj *sd = lkj_at(e, 0); int side = sd && sd->s && sd->s[0] == 'L', q0 = lkj_i(e, 1, 0), q, wd = c->nbw ? c->bwp[side ? 8 : 6] - c->bwp[side ? 7 : 5] + 1 : 0;
      for (q = 0; q < wd; q++) if (q0 + q >= 0 && q0 + q < 64) BS.door[side][q0 + q] = (int8_t)q; }
    for (X = 0; X < LKR_N; X++) for (Y = 0; Y < LKR_N; Y++) { int b0, f0, fl, on = lkr_bw_block(c, &BS, X, Y, &b0, &f0, &fl, 0); if (on && f0 < 0) { int b1, f1, fl1; if (lkr_bw_block(c, &BS, X, Y, &b1, &f1, &fl1, 1) && f1 >= 0) f0 = f1; }   /* a one-cell gap: the end piece's BG + the next wall's cap FG */
      if (!on) { on = lkr_bw_block(c, &BS, X, Y, &b0, &f0, &fl, 1); }
      bwb[X][Y] = (int16_t)b0; bwf[X][Y] = (int16_t)f0; bwo[X][Y] = (int8_t)(on ? 1 + fl : 0); } }
  int kitc = 0, kith = -1, kits = -1; static int kitn; kitn++; { static lkr_kwalls KC; int sd, q; lkr_kwread(c, spec, &KC); for (sd = 0; sd < 2; sd++) for (q = 0; q < 64; q++) if (KC.set[sd][q] >= 0) { const int st = c->kw[KC.set[sd][q]].style; if (st == 1) kith = KC.set[sd][q]; else kits = KC.set[sd][q]; } kitc = kith >= 0 || kits >= 0; }   /* kit walls in this room: raised floors get them, too (an arched wall and another one: the other one below castle slate) */
  /* the blocks to draw: any of 5 sample points shows the room (or the one row extension) */
  { static uint8_t use[LKR_N][LKR_N]; static const int sp[5][2] = { {8, 8}, {2, 2}, {14, 2}, {2, 14}, {14, 14} };
    memset(use, 0, sizeof use);
    for (X = 0; X < LKR_N; X++) for (Y = 0; Y < LKR_N; Y++) if (bwo[X][Y]) { if (bwb[X][Y] >= 0) use[X][Y] = 1; if (bwf[X][Y] >= 0) { if (Y + 1 < LKR_N) use[X][Y + 1] = 1; if (X >= 1) use[X - 1][Y] = 1; } }   /* an FG block lands on the BG blocks (X, Y + 1) (its top half) and (X - 1, Y) */
    for (X = 0; X < LKR_N; X++) for (Y = 0; Y < LKR_N; Y++) for (k = 0; k < 5; k++) { lkr_ray r = lkr_cast(&HX, 16.0 * (X - Y) + sp[k][0], 8.0 * (X + Y) - 192 + sp[k][1]);
      if (r.ok && (lkr_get(&hm, r.cx, r.cy) != LKR_NONE || lkr_get(&hm, r.cx, r.cy - 1) != LKR_NONE)) { use[X][Y] = 1; break; } }
    for (X = 0; X < LKR_N; X++) for (Y = 0; Y < LKR_N; Y++) if (use[X][Y]) { int bx = 16 * (X - Y), by = 8 * (X + Y) - 192; if (bx < x0) x0 = bx; if (by < y0) y0 = by; if (bx > x1) x1 = bx; if (by > y1) y1 = by; }
    if (x1 < x0) FAIL("empty room");
    y0 -= 48; PW = x1 - x0 + 16; PH = y1 - y0 + 16;
    if ((long)PW * (PH + PAD) > (long)sizeof terrset) FAIL("room picture too big");
    memset(terrset, 0, (size_t)PW * (PH + PAD)); memset(amk, 0, (size_t)PW * (PH + PAD)); memset(terr, 0, sizeof(uint16_t) * (size_t)PW * (PH + PAD)); memset(torg, 0, sizeof(uint32_t) * (size_t)PW * (PH + PAD)); memset(zset, 0, (size_t)PW * PH);
    for (X = 0; X < LKR_N; X++) for (Y = 0; Y < LKR_N; Y++) { int u, v; if (!use[X][Y]) continue;
      for (v = 0; v < 16; v++) for (u = 0; u < 16; u++) {
        double px = 16.0 * (X - Y) + u + .5, py = 8.0 * (X + Y) - 192 + v + .5; lkr_ray r = lkr_cast(&HF, px, py); lkr_world w; int fringe = 0, rw, col, gb, gslot = 0, gg = -1, bcol = -1, exl = 0, bpn = 0, buv = 0, wsu = -1, wgi = -1; const uint16_t *bp;
        if (r.ok) { int zx = (int)floor(px) - x0, zy = (int)floor(py) - y0; w = lkr_world_of(&HF, &r, px, py); if (zx >= 0 && zy >= 0 && zx < PW && zy < PH) { zbuf[zy * PW + zx] = (int16_t)nearbyint(16 * r.z); zset[zy * PW + zx] = 1; } } else { int zx = (int)floor(px) - x0, zy = (int)floor(py) - y0; w.kind = 0; if (zx >= 0 && zy >= 0 && zx < PW && zy < PH) { zbuf[zy * PW + zx] = -32768; zset[zy * PW + zx] = 1; } }
        { /* back wall pixel (BG of this block, FG half a block lower: rows 0..7 from the FG block above (X, Y - 1), rows 8..15 from (X + 1, Y)): a wall block wins where the ray
             shows nothing of the room, only cells behind the back edge (an exit's corridor cells) or the edge cells' own floor (the original's wall blocks reach a little over the
             floor of the back row, left wall foot); the edge row's BG only where no floor shows (a door cell: always, the dark threshold); FG pixels (lip, door arch) always */
          int wfc = 0, wbc = 0, fo = 0, lw = 0, en = 0, fen = 0, fdr = 0, edge; const uint16_t *wp; uint32_t wfo = 0, wbo = 0;   /* (wfo / wbo: texture origins) */   /* (the BG blocks have the source's floor pixels see-through: roomkit_cat combo fm) */
          if (Y >= 1 && bwo[X][Y - 1] && bwf[X][Y - 1] >= 0 && v < 8 && (wp = lkc_block(c, bwf[X][Y - 1]))) { wfc = wp[(v + 8) * 16 + u]; fo = bwo[X][Y - 1]; wfo = lkc_borg(c, bwf[X][Y - 1], (v + 8) * 16 + u); }
          if (X + 1 < LKR_N && bwo[X + 1][Y] && bwf[X + 1][Y] >= 0 && v >= 8 && (wp = lkc_block(c, bwf[X + 1][Y]))) { wfc = wp[(v - 8) * 16 + u]; fo = bwo[X + 1][Y]; wfo = lkc_borg(c, bwf[X + 1][Y], (v - 8) * 16 + u); }
          if (bwo[X][Y]) { lw = (bwo[X][Y] - 1) & 1; en = (bwo[X][Y] - 1) & 8; if (bwb[X][Y] >= 0 && (wp = lkc_block(c, bwb[X][Y]))) { wbc = wp[v * 16 + u]; wbo = lkc_borg(c, bwb[X][Y], v * 16 + u); } }
          else if (fo) lw = (fo - 1) & 1;
          if (fo) { fen = (fo - 1) & 8; fdr = (fo - 1) & 4; }
          edge = r.ok && r.kind == 'T' && (lw ? r.cx == 0 : r.cy == 0) && (lw ? r.cy : r.cx) >= 0 && (lw ? r.cy : r.cx) < 64 && bwon[lw][lw ? r.cy : r.cx] && lkr_get(&hm, r.cx, r.cy) <= (lw ? lkr_get(&hm, 0, r.cy) : lkr_get(&hm, r.cx, 0));   /* only over the floor of an edge cell that has a wall itself: the cover ends on the cell edge (user 2026-12-12: triangles at wall gaps) */
          { const int nothing = !r.ok || r.cx < 0 || r.cy < 0; int tf = wfc && (nothing || (edge && !fen && fdr)); const int tb = wbc && (nothing || (edge && !en && ((bwo[X][Y] - 1) & 4)));   /* over the edge floor only at doors (the dark threshold): elsewhere the cover gave steps at wall gaps (user 2026-12-12) */
            if (wfc && !nothing && edge && !fen && !fdr) { const int hc = lw ? r.cy : r.cx, si = hc >= 0 && hc < 64 ? bwon[lw][hc] - 1 : -1, gx = r.cx + 12, gy = r.cy + 12;   /* the foot lip only on the set's own floor (there it is the original's shadow) */
              if (si >= 0 && gx >= 0 && gy >= 0 && gx < LKR_N && gy < LKR_N && gmap[gx][gy] >= 0 && c->bw[si].floor[0] && !strcmp(c->gr[gmap[gx][gy]].key, c->bw[si].floor)) tf = 1; }
            /* else the wall's foot lip over the floor is left out (user 2026-12-12: 'olivgruene Ecken'): the original paints a shadow triangle per cell in ITS floor colours; on another
               ground it shows as olive corners, and darkening the room's floor there gave a saw-tooth edge (tried). Only door cells keep their FG over the floor (arch / threshold). */   /* end pieces only where no floor of the room shows (user 2026-12-12: 'Zacken in den Boden') */
            if (tf || tb) { const double aa = px / 16.0, bb = py / 8.0, zp = !lw ? -(bb - aa) / 2 : -(bb + aa) / 2; const int ox = (int)floor(px) - x0, oy = (int)floor(py) - y0;
              if (ox >= 0 && oy >= 0 && ox < PW && oy < PH) { const int ii = (oy + PAD) * PW + ox; terr[ii] = (uint16_t)((tf ? wfc : wbc) & 0x1FF); torg[ii] = tf ? wfo : wbo; terrset[ii] = 1; amk[ii] = 0;   /* 0x200 = opaque black (roomkit_cat combo ob) */
                zbuf[oy * PW + ox] = (int16_t)nearbyint(16 * (nothing ? zp : r.z)); zset[oy * PW + ox] = 1; }
              continue; } } }
        if (!r.ok || w.kind == 1) { r = lkr_cast(&HX, px, py); if (!(r.ok && r.kind == 'T' && lkr_get(&hm, r.cx, r.cy) == LKR_NONE)) continue;
          w.kind = 2; w.axis = 1; w.k = r.cy - 1; w.hi = lkr_H(&HX, r.cx, r.cy); w.lo = LKR_NONE; w.foot = 0; fringe = 1; }
        wsu = -1; wgi = -1;
        { int ws = -1; if (w.kind == 2 && !fringe) { const int hx = (w.axis == 0 ? w.k : r.cx) + 12, hy = (w.axis == 0 ? r.cy : w.k) + 12; if (hx >= 0 && hy >= 0 && hx < LKR_N && hy < LKR_N && gmap[hx][hy] >= 0) { ws = c->gr[gmap[hx][hy]].wset; wgi = gmap[hx][hy]; } }   /* the wall takes the set of the ground on top; NOT the front edge fringe (user 2026-12-13: magma at the front row drew a whole magma step row outside the room): the fringe keeps the main set (invisible on grass) */
          wsu = ws; rw = lkr_straight_s(c, ws, &w, X, Y, r.ok ? r.z : w.hi); } gb = -1;
        if (!fringe && r.kind == 'T') { int gx = r.cx + 12, gy = r.cy + 12; if (gx >= 0 && gy >= 0 && gx < LKR_N && gy < LKR_N && gmap[gx][gy] >= 0 && c->gr[gmap[gx][gy]].kind == 0) {
            /* a fill ground: every pixel whose ray hits this cell's TOP (also the top part of a wall piece: clean edge along the cell edge), the pattern by block
               position relative to the floor height (= by cell, the same phase on every height) */
            const lkc_ground *G = &c->gr[gmap[gx][gy]]; const int ht = lkr_get(&hm, r.cx, r.cy), iy = (((Y - ht) % G->py) + G->py) % G->py, ix = (((X - ht) % G->px) + G->px) % G->px;
            gb = G->blk[iy * G->px + ix]; if (G->nf > 1) { gg = gmap[gx][gy]; gslot = iy * G->px + ix; } } }
        if (!fringe && r.kind == 'T') { int gx = r.cx + 12, gy = r.cy + 12; if (gx >= 0 && gy >= 0 && gx < LKR_N && gy < LKR_N && exmap[gx][gy][0] >= 0) {
            const lkc_exit *L = &c->ex[exmap[gx][gy][0]]; int scx = exmap[gx][gy][1], scy = exmap[gx][gy][2], ht = lkr_get(&hm, r.cx, r.cy), hs = L->hs;   /* the look's source cells are on one height (Destel exit: all 1) */
            int SX = X + (scx - hs) - (r.cx - ht), SY = Y + (scy - hs) - (r.cy - ht);
            rw = (SX >= L->X0 && SY >= L->Y0 && SX < L->X0 + L->N && SY < L->Y0 + L->N) ? L->blk[(SY - L->Y0) * L->N + (SX - L->X0)] : 0; gb = -1; gg = -1; exl = 1; } }   /* an exit look wins over a ground */
        if (gb >= 0) rw = gb;
        if (!fringe && r.kind == 'T' && !exl) {   /* grounds with a border (rugs, path): the cell's own, else a neighbour's that reaches over (corner method) */
          const int ht = lkr_get(&hm, r.cx, r.cy), ox = (int)floor(px) - 16 * (r.cx - r.cy), oy = (int)floor(py) - (8 * (r.cx + r.cy) - 16 * ht); int done[9], nd = 0, i9, j9, qn;
          qn = (ox >= -16 && ox < 16 && oy >= 0 && oy < 16) ? lkr_qpix[oy][ox + 16] : -1;
          for (k = 0; k < 9 && qn >= 0 && bcol < 0; k++) {   /* k 0 = the cell itself, then the 8 neighbours */
            static const int o9[9][2] = { {0, 0}, {-1, -1}, {0, -1}, {1, -1}, {-1, 0}, {1, 0}, {-1, 1}, {0, 1}, {1, 1} }; int gx2 = r.cx + 12 + o9[k][0], gy2 = r.cy + 12 + o9[k][1], gi, pat = 0, seen = 0, pic;
            if (gx2 < 0 || gy2 < 0 || gx2 >= LKR_N || gy2 >= LKR_N || (gi = gmap[gx2][gy2]) < 0 || c->gr[gi].kind != 1) continue;
            for (i9 = 0; i9 < nd; i9++) if (done[i9] == gi) seen = 1; if (seen) continue; done[nd++] = gi;
            for (j9 = -1; j9 <= 1; j9++) for (i9 = -1; i9 <= 1; i9++) { int ax = r.cx + 12 + i9, ay = r.cy + 12 + j9; if (ax >= 0 && ay >= 0 && ax < LKR_N && ay < LKR_N && gmap[ax][ay] == gi) pat |= 1 << ((j9 + 1) * 3 + (i9 + 1)); }
            pic = c->gr[gi].bidx[(qn / 64) * 512 + pat]; if (pic) { const lkc_ground *G2 = &c->gr[gi]; const uint16_t *pp = G2->bpic + (size_t)pic * G2->nf * 64; const uint16_t cc = pp[qn % 64];
              if (cc != 0xFFFF) { int f2, mv = 0; bcol = cc; gg = -1; for (f2 = 1; f2 < G2->nf; f2++) if (pp[f2 * 64 + qn % 64] != cc) mv = 1;
                if (mv) { gg = gi; gslot = 255; bpn = pic; buv = qn % 64; } } } } }   /* a moving border pixel (Destel channel water) */   /* the Python reads arrays.get(.., 0) = block 0 = empty */
        if (!fringe && r.kind == 'T' && !exl && bcol < 0) { const int gx = r.cx + 12, gy = r.cy + 12, gi = gx >= 0 && gy >= 0 && gx < LKR_N && gy < LKR_N ? gmap[gx][gy] : -1;   /* whole cell pictures (palace floors): one of the variants, or nested rings by the cell's place in its area */
          if (gi >= 0 && c->gr[gi].kind == 2) { const lkc_ground *G = &c->gr[gi]; const int ht = lkr_get(&hm, r.cx, r.cy), ox = (int)floor(px) - 16 * (r.cx - r.cy), oy = (int)floor(py) - (8 * (r.cx + r.cy) - 16 * ht); int qn = -1, d2, pic = 0;
            for (d2 = 0; d2 < 5 && qn < 0; d2++) { static const int D5[5][2] = { {0, 0}, {-1, 0}, {1, 0}, {0, 1}, {0, -1} }; const int o2 = ox + D5[d2][0], p2 = oy + D5[d2][1]; if (o2 >= -16 && o2 < 16 && p2 >= 0 && p2 < 16) qn = lkr_qpix[p2][o2 + 16]; }
            if (G->rings) { int l = 0, rr = 0, uu = 0, dn = 0, m2, a2, b2; while (gx - l - 1 >= 0 && gmap[gx - l - 1][gy] == gi) l++; while (gx + rr + 1 < LKR_N && gmap[gx + rr + 1][gy] == gi) rr++; while (gy - uu - 1 >= 0 && gmap[gx][gy - uu - 1] == gi) uu++; while (gy + dn + 1 < LKR_N && gmap[gx][gy + dn + 1] == gi) dn++;
              m2 = l < rr ? l : rr; if (uu < m2) m2 = uu; if (dn < m2) m2 = dn; a2 = l == m2 ? 0 : rr == m2 ? 2 : 1; b2 = uu == m2 ? 0 : dn == m2 ? 2 : 1;   /* ring m2: its side / corner piece from the medallion's outer (even) or inner (odd) ring */
              pic = (l == m2 && rr == m2 && uu == m2 && dn == m2) || (a2 == 1 && b2 == 1) ? 12 : m2 % 2 ? (1 + b2) * 5 + 1 + a2 : 2 * b2 * 5 + 2 * a2; }
            else { unsigned v2 = (unsigned)(gx * 73856093) ^ (unsigned)(gy * 19349663); v2 ^= v2 >> 7; v2 ^= v2 >> 13; pic = G->npic > 1 && v2 % 5 == 0 ? 1 + (int)((v2 / 5) % (unsigned)(G->npic - 1)) : 0; }
            if (qn >= 0 && pic < G->npic) { bcol = G->cpx[(size_t)pic * 256 + qn]; gg = -1; } } }
        if (kitc && !fringe && (r.kind == 'X' || r.kind == 'Y') && w.kind == 2 && wsu < 0) {   /* the face of a raised floor in a castle room (2026-12-22): the castle's wall instead of the earth cliff; one lkr_kwalls per wall line */
          static lkr_kwalls KL; static int kl_sd = -1, kl_ln = -1, kl_seen = -1; const int sd = r.kind == 'X', ln = sd ? r.cx : r.cy, q = sd ? r.cy : r.cx ; if (kl_seen != kitn) { kl_seen = kitn; kl_sd = -1; }
          if (q >= 0 && q < 64) { if (kl_sd != sd || kl_ln != ln) { int t; memset(&KL, 0, sizeof KL); KL.ledge = 1; memset(KL.set, -1, sizeof KL.set); kl_sd = sd; kl_ln = ln;
              for (t = 0; t < 62; t++) { const int hh = sd ? lkr_get(&hm, ln, t) : lkr_get(&hm, t, ln), lo = sd ? lkr_get(&hm, ln + 1, t) : lkr_get(&hm, t, ln + 1), gx = (sd ? ln : t) + 12, gy = (sd ? t : ln) + 12; int ks; if (hh == LKR_NONE || lo == LKR_NONE || hh <= lo) continue;
                ks = kith < 0 ? kits : kits < 0 ? kith : gmap[gx][gy] >= 0 && !strcmp(c->gr[gmap[gx][gy]].key, "castle_slate") ? kits : kith; KL.set[sd][t] = (int8_t)ks; KL.up[sd][t] = (int8_t)(hh - lo > 14 ? 14 : hh - lo); } }
            if (KL.set[sd][q] >= 0) { const int U = (int)floor(px) + (sd ? -16 : 16) * (ln + 1), V = (int)floor(py) - 8 * (ln + 1), cc = sd ? -1 - U : U, t0 = cc / 2 - 1 - V - 16 * w.lo, t = t0 < 0 ? 0 : t0; int li;   /* (t0 -1: the rounded foot line) */
              if (cc >= 0) { const int kk = t / 16 < KL.up[sd][q] ? t / 16 : KL.up[sd][q] - 1, ti = lkr_kwtile(c, &KL, sd, q, kk, 0, &li); bcol = c->kw[KL.set[sd][q]].px[256 * (size_t)ti + (size_t)(15 - t % 16) * 16 + (size_t)(sd ? 15 - cc % 16 : cc % 16)] & 0x1FF; gg = -1; } } } }
        if (fringe && (rw < 0 || rw == c->grass)) continue;
        if (rw < 0) col = (7 << 3) | 7 | (7 << 6) ;   /* magenta in Python (255, 0, 255) -> 9 bit nearest: r 7 g 0 b 7 */
        else { bp = lkc_block(c, rw); col = bp ? bp[v * 16 + u] : 0; }
        if (rw < 0) col = (7 << 6) | 7;
        if (bcol >= 0) col = bcol;
        if (wsu >= 0 && wsu < 8 && bcol < 0 && gb < 0 && c->ws[wsu].nrot > 1) { int q; for (q = 0; q < c->ws[wsu].nrc; q++) if (col == c->ws[wsu].rfrom[q] && wgi >= 0) { gg = wgi; gslot = 254; buv = q; bpn = wsu; break; } }   /* a glowing wall pixel (magma): rotates with its ground's palette steps */
        if (fringe && col == 0) continue;
        { int ox = (int)floor(px) - x0, oy = (int)floor(py) - y0 + PAD; if (ox >= 0 && oy >= 0 && ox < PW && oy < PH + PAD) { const int ii = oy * PW + ox; terr[ii] = (uint16_t)col; torg[ii] = (rw >= 0 && bcol < 0 && gg < 0) ? lkc_borg(c, rw, v * 16 + u) : 0; terrset[ii] = 1; amk[ii] = gg >= 0;
            if (gg >= 0) { if (nan == can) { can = can ? 2 * can : 4096; an = (struct lkr_anim_px *)realloc(an, sizeof *an * (size_t)can); } an[nan].i = ii; an[nan].g = (uint16_t)gg; an[nan].slot = (uint8_t)gslot; an[nan].uv = (uint8_t)(gslot >= 254 ? buv : v * 16 + u); an[nan].pic = (uint16_t)bpn; nan++; } } } } }
    /* stairs (freed steps + railings) over the terrain */
    for (i = 0; i < npl; i++) { const lkc_stair *s = places[i].s; for (k = 0; k < s->n; k++) { int px = s->px[k][0] + places[i].shx, py = s->px[k][1] + places[i].shy; lkr_ray rr = lkr_cast(&HF, px + .5, py + .5);
        if (rr.ok && rr.kind == 'T' && lkr_get(&hm, rr.cx, rr.cy) == g && rr.cx >= places[i].tx + 2 && places[i].ty - 1 <= rr.cy && rr.cy <= places[i].ty + 4) {
          double zr = places[i].tx + 2 - ((py + .5) / 8 + (px + .5) / 16) / 2; if (zr < g && !s->cop[k]) continue; }
        { int ox = px - x0, oy = py - y0 + PAD; if (ox >= 0 && oy >= 0 && ox < PW && oy < PH + PAD) { terr[oy * PW + ox] = s->col[k]; torg[oy * PW + ox] = 0; terrset[oy * PW + ox] = 1; amk[oy * PW + ox] = 0; } }
        { /* 2026-12-09 (user rec_20261210_0124: Nigel walked THROUGH the left railing posts once their cells were walkable): a stair pixel whose ray crosses
             the stair's left edge (x = tx, rows ty .. ty + 3) in front of what the ray hits gets the depth of that edge, so a figure beside the stair is behind
             the posts.  Python twin: roomstairs.py paint (info 'stairz'). */
          const double a = (px + .5) / 16, b = (py + .5) / 8, xr = (b + a) / 2, yr = (b - a) / 2, zl = places[i].tx - xr, yl = yr + zl;
          const int zx = px - x0, zy = py - y0;
          if (zl >= 0 && yl >= places[i].ty && yl <= places[i].ty + 3 && zx >= 0 && zy >= 0 && zx < PW && zy < PH && (!rr.ok || zl > rr.z)) { zbuf[zy * PW + zx] = (int16_t)nearbyint(16 * zl); zset[zy * PW + zx] = 1; } } } }
    for (i = 0; i < ncs; i++) { const int n = cst[i][0] >= -12 ? cst[i][2] - cst[i][3] : 0, yt = cst[i][1] + 2 * (n - 1), U0 = 16 * (cst[i][0] + 1 - yt), V0 = 8 * (cst[i][0] + 1 + yt) + 16 - 16 * cst[i][3], uE = 48 + 32 * (n - 2); int u, v, ps;   /* carpet stairs: pictures from the foot point (front corner of the first carpet cell); start, step repeated every (32, -32), last tread, post (tools/castlestudy moebel.treppe) */
      for (ps = 0; ps < 5; ps++) { const int part = ps == 0 ? 2 : ps == 1 ? 0 : ps == 2 ? 1 : ps == 3 ? 3 : 4, W5 = c->cs[part].w, H5 = c->cs[part].h, X5 = c->cs[part].x0, Y5 = c->cs[part].y0; const uint16_t *q = c->cs[part].px; const int sh = 32 * (n - 3); int j, j0 = 0, j1 = 0;
        if (part == 2) { j0 = 0; j1 = (uE + 16 - 80 + 7) / 8 - 1; } else if (part == 1) { j0 = -1; j1 = n - 3; } else if (part >= 3) { j0 = j1 = n - 3; }
        for (j = j0; j <= j1; j++) for (v = 0; v < H5; v++) for (u = 0; u < W5; u++) { uint16_t cl = q[v * W5 + u]; int su = X5 + u, sv = Y5 + v, px, py, rail; lkr_ray rr; if (cl == 0xFFFF || (part == 0 && su >= uE + 16)) continue;
          if (part == 2) { su += 8 * j; sv -= 4 * j; if (su >= uE + 16) continue; }   /* the wall under the hanging steps: its rows from the 3rd on repeat (below) */
          else if (part) { su += 32 * j; sv -= 32 * j; if (part == 1) { if (su < 48 || su >= uE + 16) continue; if (su >= uE && sv < -76 - sh + (su - uE) / 2) continue; } }   /* the last block: only its lower right end, its railing ends at the post */
          px = U0 + su; py = V0 + sv; rr = lkr_cast(&HF, px + .5, py + .5); rail = part != 2 && (cl & 7) == ((cl >> 3) & 7) && (cl & 7) == ((cl >> 6) & 7);
          { int k5, nk = part == 2 && v < 16 ? n : 1; for (k5 = 0; k5 < nk; k5++) { const int y5 = py - 16 * k5, ox = px - x0, oy = y5 - y0 + PAD; if (ox < 0 || oy < 0 || ox >= PW || oy >= PH + PAD) continue;
              if (part == 2) { rr = lkr_cast(&HF, px + .5, y5 + .5); if (!rr.ok || rr.cx != cst[i][0] + 2 || rr.cy < cst[i][1] || rr.cy > yt) continue; }   /* (only on the stair's own side) */
              terr[oy * PW + ox] = cl & 0x1FF; torg[oy * PW + ox] = 0; terrset[oy * PW + ox] = 1; amk[oy * PW + ox] = 0;
              if (rail) { const double a5 = (px + .5) / 16, b5 = (y5 + .5) / 8, zl = cst[i][0] + 2 - (a5 + b5) / 2; const int zy = y5 - y0; if (zy >= 0 && zy < PH && (!rr.ok || zl > rr.z)) { zbuf[zy * PW + ox] = (int16_t)nearbyint(16 * zl); zset[zy * PW + ox] = 1; } } } } } } }   /* the railing stands on the line between carpet and stone steps: a figure on the carpet is behind it */
    /* ladders (room file "ladders": [[x, y, "NE" | "NW", style]], roomkit/ladders.json, user 2026-12-13): the FG pieces on the face of the wall cell from the foot up,
       placed like the source (NE: FG cell (gx - f - k, gy - 1 - f - k), k = 0 the bottom piece .. h = the wall height, mid pieces above); NW = the NE ladder of the swapped
       cell, mirrored; a pixel is drawn only where its ray hits that wall face (or, bottom piece, the foot cell's floor): no rails over the wall top; the depth stays the wall's */
    for (e = (a = lkj_get(spec, "ladders")) ? a->v : NULL; e; e = e->next) { lkj *dd = lkj_at(e, 2), *nm = lkj_at(e, 3); const int lx = lkj_i(e, 0, 0), ly = lkj_i(e, 1, 0), nw = dd && dd->s && !strcmp(dd->s, "NW"), li = lkr_ladder(c, nm && nm->s ? nm->s : "");
      const int wx = nw ? lx - 1 : lx, wy = nw ? ly : ly - 1, f = lkr_get(&hm, lx, ly), t = lkr_get(&hm, wx, wy), A = (nw ? ly : lx) + 12, B = (nw ? lx : ly) + 12;
      if (li < 0 || f == LKR_NONE || t == LKR_NONE || t <= f) { fprintf(stderr, "compose: ladder at %d,%d left out (no wall behind it)\n", lx, ly); continue; }
      for (k = 0; k <= t - f; k++) { const uint16_t *pc = k ? c->ld[li].mid : c->ld[li].bot; const int FX = A - f - k, FY = B - 1 - f - k, u0 = 16 * (FX - FY) - 16, v0 = 8 * (FX + FY) - 192; int u, v;
        for (v = 0; v < 16; v++) for (u = 0; u < 16; u++) { const uint16_t col = pc[v * 16 + u]; int sx = u0 + u, sy = v0 + v, ox, oy; lkr_ray rr; if (col == 0xFFFF) continue; if (nw) sx = -sx - 1;
          rr = lkr_cast(&HF, sx + .5, sy + .5); if (!rr.ok) continue;
          if (!((rr.kind == (nw ? 'X' : 'Y') && rr.cx == wx && rr.cy == wy) || (!k && rr.kind == 'T' && rr.cx == lx && rr.cy == ly))) continue;
          ox = sx - x0; oy = sy - y0 + PAD; if (ox >= 0 && oy >= 0 && ox < PW && oy < PH + PAD) { terr[oy * PW + ox] = col; torg[oy * PW + ox] = 0; terrset[oy * PW + ox] = 1; amk[oy * PW + ox] = 0; } } } }
  }
  R = (lkr_room *)calloc(1, sizeof *R); { lkj *cf = lkj_get(spec, "clear_flag"); R->cflag = cf && cf->t == 1 && cf->n >= 0 && cf->n < 208 ? (int)cf->n : -1; } R->room = room; R->tpl = tpl; R->W = PW; R->H = PH + PAD; R->U0 = x0 + 1184; R->V0 = y0 - PAD + 192;
  R->pic = (uint16_t *)malloc(sizeof(uint16_t) * (size_t)R->W * R->H); R->z16 = (int16_t *)malloc(sizeof(int16_t) * (size_t)R->W * R->H); R->org = c->borg ? (uint32_t *)malloc(sizeof(uint32_t) * (size_t)R->W * R->H) : NULL;
  for (i = 0; i < R->W * R->H; i++) { R->pic[i] = terr[i]; R->z16[i] = -32768; if (R->org) R->org[i] = torg[i]; }   /* org: texture mods (tools/patch_texmod.py) */
  for (y = 0; y < PH; y++) for (x = 0; x < PW; x++) { if (zset[y * PW + x]) { R->z16[(y + PAD) * PW + x] = zbuf[y * PW + x]; continue; } { lkr_ray r = lkr_cast(&HF, x0 + x + .5, y0 + y + .5); if (r.ok) R->z16[(y + PAD) * PW + x] = (int16_t)nearbyint(16 * r.z); } }   /* the terrain pass already cast most of them */
  /* elements, back to front */
  { lkr_item *it = NULL; int ni = 0, cap = 0, ord = 0, nho = 0; lkc_elem *hoe[16]; int16_t *hoz[16], *hzb = NULL; int32_t *fmk = NULL;   /* fmk: which flame pixel (R->fl index + 1) shows at a picture point */   /* houses (lkr_house); hzb: their depth on the picture (nothing behind a house is drawn over it) */
#define PUSH(E, X_, Y_) do { if (ni == cap) { cap = cap ? 2 * cap : 64; it = (lkr_item *)realloc(it, sizeof *it * (size_t)cap); } it[ni].el = (E); it[ni].ax = (X_); it[ni].ay = (Y_); it[ni].ord = ord++; it[ni].z = (E)->zz; it[ni].sh = -1; ni++; } while (0)
    for (e = (a = lkj_get(spec, "place")) ? a->v : NULL; e; e = e->next) { lkj *en = lkj_get(e, "el"), *at = lkj_get(e, "at"); const lkc_elem *m = lkr_elem(c, en && en->s ? en->s : ""); if (!m) { free(it); lkr_room_free(R); FAIL("unknown element '%s'", en && en->s ? en->s : "?"); } if (lkr_get(&hm, lkj_i(at, 0, 0), lkj_i(at, 1, 0)) == LKR_NONE) continue; PUSH(m, lkj_i(at, 0, 0), lkj_i(at, 1, 0)); }   /* on a hole: nothing stands there */
    for (e = (a = lkj_get(spec, "forest")) ? a->v : NULL; e; e = e->next) { lkj *en = lkj_get(e, "el"), *rc = lkj_get(e, "rect"), *stp = lkj_get(e, "step"); const lkc_elem *m = lkr_elem(c, en && en->s ? en->s : "pine"); int st = stp && stp->t == 1 ? (int)stp->n : 1;
      if (!m) { free(it); lkr_room_free(R); FAIL("unknown forest element"); }
      for (y = lkj_i(rc, 1, 0); y <= lkj_i(rc, 3, -1); y += st) for (x = lkj_i(rc, 0, 0); x <= lkj_i(rc, 2, -1); x += st) if (lkr_get(&hm, x, y) != LKR_NONE) PUSH(m, x, y); }
    for (e = (a = lkj_get(spec, "houses")) ? a->v : NULL; e && nho < 16; e = e->next) { lkr_hspec hs; lkc_elem *m; int16_t *z; if (!lkr_h_read(c, e, &hs) || lkr_get(&hm, hs.x, hs.y) == LKR_NONE || !(m = lkr_house(c, &hs, &z))) { fprintf(stderr, "compose: a house is left out (no kit in the catalogue or no floor)\n"); continue; }
      PUSH(m, hs.x, hs.y); it[ni - 1].z = z; hoe[nho] = m; hoz[nho++] = z; }
    { const lkc_elem *rr = lkr_elem(c, "castle_rail_r"), *rl = lkr_elem(c, "castle_rail_l"), *po[3]; static const char *const pn[3] = { "_rail_post_a", "_rail_post_b", "_rail_post_c" }; const int n0 = ni; int q, t;   /* railings (2026-12-22): any length, one piece per cell; a post at both free ends */
      for (k = 0; k < 3; k++) po[k] = lkr_elem(c, pn[k]);
      for (q = 0; q < n0 && po[0] && po[1] && po[2]; q++) { const int R0 = it[q].el == rr && rr, L0 = it[q].el == rl && rl, ax = it[q].ax, ay = it[q].ay; int nl = 0, nh = 0, h0; if (!R0 && !L0) continue; h0 = lkr_get(&hm, ax, ay);
        for (t = 0; t < n0; t++) if (it[t].el == it[q].el && lkr_get(&hm, it[t].ax, it[t].ay) == h0) { if (it[t].ax == ax - R0 && it[t].ay == ay + L0) nl = 1; if (it[t].ax == ax + R0 && it[t].ay == ay - L0) nh = 1; }   /* the neighbour at the left / right end of the picture */
        if (!nl) PUSH(po[R0 ? 1 : 0], ax, ay); if (!nh) PUSH(po[R0 ? 0 : 2], ax, ay); } }
    for (i = 0; i < nkst; i++) { char sn[32]; const lkc_elem *m; snprintf(sn, sizeof sn, "_%s_%d", c->ks[kst[i][0]].key, kst[i][3] > 9 ? 9 : kst[i][3]); m = lkr_elem(c, sn); if (m) { const int hs = hm.H[kst[i][1] + 12][kst[i][2] + 12]; PUSH(m, kst[i][1], kst[i][2]); it[ni - 1].sh = hs - kst[i][3]; } }   /* (drawn from the floor in front) */
#undef PUSH
    /* height map words + light parts in the Python order (place, then forests) BEFORE the drawing sort */
    { static uint16_t w[LKR_N][LKR_N]; static uint8_t inr[LKR_N][LKR_N]; const char *FTn = ""; (void)FTn;
      for (x = 0; x < LKR_N; x++) for (y = 0; y < LKR_N; y++) { int h = hm.H[x][y]; inr[x][y] = h != LKR_NONE; w[x][y] = inr[x][y] ? (uint16_t)((h & 15) << 8) : 0x4000;
        if (inr[x][y] && gmap[x][y] >= 0 && c->gr[gmap[x][y]].blocked) w[x][y] |= 0x4000; }   /* water grounds: Nigel cannot walk there (blocked like a railing cell) */
      R->pl = (int16_t (*)[5])calloc((size_t)ni * 8 + 1, sizeof *R->pl); R->rows = (int16_t (*)[9])calloc((size_t)ni * 2 + 2, sizeof *R->rows); R->mesh = calloc((size_t)ni + 1, sizeof *R->mesh);
      for (i = 0; i < ni; i++) { const lkc_elem *m = it[i].el; int ax = it[i].ax, ay = it[i].ay, base = lkr_get(&hm, ax, ay), gx = ax + 12, gy = ay + 12;
        for (k = 0; k < m->nfp; k++) { int cx = ax + m->fpo[k][0] + 12, cy = ay + m->fpo[k][1] + 12, h; if (cx < 0 || cy < 0 || cx >= LKR_N || cy >= LKR_N || !inr[cx][cy]) continue;
          h = ((m->fpw[k] >> 8) & 15) - m->g; if (h < 0) h = 0; h += base; R->objc[cy * 74 + cx] = 1; w[cx][cy] = (uint16_t)((m->fpw[k] & 0xF000) | ((h > 15 ? 15 : h) << 8) | ((m->fpw[k] & 0x3F) == 0x0E ? 0x0E : 0)); }   /* floor type $0E = shop COUNTER kept (2026-12-18, church: an item set down there makes the shopkeeper / priest ask, EB_ShopItem; the lectern of the Massan church 597 is one) */
        for (k = 0; k < m->npl; k++) { int16_t *p = R->pl[R->npl++]; p[0] = (int16_t)room; p[1] = m->plm[k]; p[2] = (int16_t)nearbyint(4.0 * (gx * 16 + m->plo[k][0])); p[3] = (int16_t)nearbyint(4.0 * (gy * 16 + m->plo[k][1])); p[4] = (int16_t)(base * 16 + m->plo[k][2]); }
        if (m->plantcells == 2) { int16_t *q = R->rows[R->nrow++]; int x0 = gx, y0 = gy, x1 = gx, y1 = gy;   /* "flat" (2026-12-18, objects without a light model yet): their cells cast and carry no shape (light op 1), no automatic box */
          for (k = 0; k < m->nfp; k++) { const int cx = gx + m->fpo[k][0], cy = gy + m->fpo[k][1]; if (cx < x0) x0 = cx; if (cx > x1) x1 = cx; if (cy < y0) y0 = cy; if (cy > y1) y1 = cy; }
          q[0] = (int16_t)room; q[1] = 1; q[2] = (int16_t)x0; q[3] = (int16_t)y0; q[4] = (int16_t)x1; q[5] = (int16_t)y1;
          q = R->rows[R->nrow++]; q[0] = (int16_t)room; q[1] = 12; q[2] = (int16_t)x0; q[3] = (int16_t)y0; q[4] = (int16_t)x1; q[5] = (int16_t)y1; q[6] = (int16_t)(base * 16); q[7] = 1; }   /* + op 12 "ground" with replace: the light sees these cells at the floor height (a raised walkable top such as the log pile cast a terrace shadow) */
        else if (m->plantcells) { int16_t *q = R->rows[R->nrow++]; q[0] = (int16_t)room; q[1] = 14; q[2] = (int16_t)gx; q[3] = (int16_t)gy; q[4] = (int16_t)gx; q[5] = (int16_t)gy; }
        if (m->mesh) { int dx = (gx - m->src[0]) * 16, dy = (gy - m->src[1]) * 16, dz = base * 16 - m->src[2], mi = R->nmesh++, n2 = 0; int16_t *q = R->rows[R->nrow++]; uint32_t t;
          q[0] = (int16_t)room; q[1] = 5; q[2] = (int16_t)(m->a[0] + dx / 16); q[3] = (int16_t)(m->a[1] + dy / 16); q[4] = (int16_t)(m->a[2] + dx / 16); q[5] = (int16_t)(m->a[3] + dy / 16); q[6] = (int16_t)mi; q[7] = m->a[5]; q[8] = (int16_t)(m->a[6] == -999 ? -999 : m->a[6] + dz);
          R->mesh[mi].su = m->su; R->mesh[mi].tn = m->tn; R->mesh[mi].cells = (int16_t (*)[4])calloc(m->nc + 1, sizeof *R->mesh[mi].cells);
          for (t = 0; t < m->nc; t++) { const int16_t *cc = m->cells[t]; int sx2, sy2; if (cc[0] == -1 && cc[1] == -1) break; sx2 = cc[0] + dx / 4; sy2 = cc[1] + dy / 4; if (sx2 < 0 || sy2 < 0 || sx2 >= 296 || sy2 >= 296) continue;
            R->mesh[mi].cells[n2][0] = (int16_t)sx2; R->mesh[mi].cells[n2][1] = (int16_t)sy2; R->mesh[mi].cells[n2][2] = (int16_t)(cc[2] + dz); R->mesh[mi].cells[n2][3] = (int16_t)(cc[3] + dz); n2++; }
          R->mesh[mi].cells[n2][0] = R->mesh[mi].cells[n2][1] = R->mesh[mi].cells[n2][2] = R->mesh[mi].cells[n2][3] = -1; R->mesh[mi].nc = (uint32_t)n2 + 1;
          R->mesh[mi].nf = m->nf; R->mesh[mi].tris = (float *)malloc(4 * (size_t)m->nf + 4);
          for (t = 0; t < m->nf; t++) { float v = m->tris[t]; int comp = (int)(t % 6); if (comp == 0) v += (float)dx; else if (comp == 1) v += (float)dy; else if (comp == 2) v += (float)dz; R->mesh[mi].tris[t] = v; } } }
      /* stair railings: the source's blocked side cells -- OFF since 2026-12-09 (user rec_20261209_2017: beside 'Stairs 2' Nigel stopped one cell early;
         the railing is drawn ON the edge between the step and its neighbour, a whole blocked neighbour cell made the side unwalkable; now the sides are walkable
         like at a stair without railing; stepping off a stair sideways is a drop like at any edge).  Python twin: ownroom_export.py RAILS. */
      if (0) for (e = (a = lkj_get(spec, "stairs")) ? a->v : NULL; e; e = e->next) { lkj *nm = lkj_at(e, 3); const lkc_stair *s = lkr_stair(c, nm->s); int tx = lkj_i(e, 0, 0), ty = lkj_i(e, 1, 0);
        for (k = 0; k < 6; k++) { int dx = (k & 1) ? 2 : -1, dy = k / 2, cx = tx + dx + 12, cy = ty + dy + 12, h; if (!s->side[k] || cx < 0 || cy < 0 || cx >= LKR_N || cy >= LKR_N || !inr[cx][cy]) continue;
          h = lkr_get(&hm, tx, ty + dy) + 2; w[cx][cy] = (uint16_t)(0x4000 | ((h > 15 ? 15 : h) << 8)); } }
      for (i = 0; i < ncs; i++) for (k = 0; k < 2 * (cst[i][2] - cst[i][3] - 1); k++) { const int cx = cst[i][0] + 2 + 12, cy = cst[i][1] + k + 12; if (cx >= 0 && cy >= 0 && cx < LKR_N && cy < LKR_N) w[cx][cy] |= 0x4000; }   /* carpet stairs: the stone steps with the railing */
      for (e = (a = lkj_get(spec, "ladders")) ? a->v : NULL; e; e = e->next) { lkj *dd = lkj_at(e, 2); const int lx = lkj_i(e, 0, 0), ly = lkj_i(e, 1, 0), nw = dd && dd->s && !strcmp(dd->s, "NW"), f = lkr_get(&hm, lx, ly), t = lkr_get(&hm, nw ? lx - 1 : lx, nw ? ly : ly - 1);
        if (f == LKR_NONE || t == LKR_NONE || t <= f || lx + 12 < 0 || ly + 12 < 0 || lx + 12 >= LKR_N || ly + 12 >= LKR_N || (w[lx + 12][ly + 12] & 0x4000)) continue;
        w[lx + 12][ly + 12] = (uint16_t)((w[lx + 12][ly + 12] & 0x0F00) | (nw ? 0x0B : 0x0C)); }   /* the foot cell: floor type ladder ($0B NW / $0C NE, FORMATS) = the game's own climbing */
      { lkj *bl = lkj_get(spec, "below"); if (bl && bl->t == 1 && bl->n > 0) { int px2, py2;   /* a room below (2026-12-19, user: 'holes made with the Room eraser, a room below set, cannot fall in'): EVERY hole inside the room becomes FLOOR_PIT $07 (as the original's pits: walkable, the fall leads into the room below) */
          for (px2 = 0; px2 < W; px2++) for (py2 = 0; py2 < Hh; py2++) { const int cx = px2 + 12, cy = py2 + 12; if (cx < LKR_N && cy < LKR_N && !inr[cx][cy] && w[cx][cy] == 0x4000) w[cx][cy] = 0x0007; } } }
      static uint8_t exd[LKR_N][LKR_N]; memset(exd, 0, sizeof exd);   /* the exits' door cells (figures are left out there: Nigel walks through them) */
      /* exits: door / corridor / warp cells */
      for (i = 0; i < ncol; i++) { lkr_col *q = &cols[i]; int cx = q->door[0] + 12, cy = q->door[1] + 12, h8; static const int FT[5] = { 1, 2, 3, 4, 6 };
        if (cx < 0 || cy < 0 || cx >= LKR_N || cy >= LKR_N || !inr[cx][cy] || (w[cx][cy] & 0x4000)) { free(it); lkr_room_free(R); FAIL("exit %d,%d is not a free floor cell", q->door[0], q->door[1]); } exd[cx][cy] = 1;
        const int up = q->has && (q->dir == 0 || q->dir == 3);   /* top edges (NE / NW): the door type goes on the cell OUTSIDE the edge, as the original (451: the edge row $2001 / $2101) - the transition fires there, not one cell early (user rec_20261211_2309) */
        h8 = w[cx][cy] & 0x0F00; w[cx][cy] = (uint16_t)(h8 | (up ? 0 : FT[q->dir]));
        if (q->hdoor) { const int a1 = q->corr[0] + 12, b1 = q->corr[1] + 12; w[cx][cy] = (uint16_t)(h8 | FT[q->dir]); if (a1 >= 0 && b1 >= 0 && a1 < LKR_N && b1 < LKR_N) w[a1][b1] = (uint16_t)(0x2000 | h8);
          if (R->nex < 32) { uint8_t *xe = R->ex[R->nex++]; xe[0] = (uint8_t)cx; xe[1] = (uint8_t)cy; xe[2] = (uint8_t)(q->to >> 8); xe[3] = (uint8_t)q->to; xe[4] = (uint8_t)q->to_at[0]; xe[5] = (uint8_t)q->to_at[1]; } continue; }
        if (q->has) { int a1 = q->corr[0] + 12, b1 = q->corr[1] + 12, a2 = q->warp[0] + 12, b2 = q->warp[1] + 12; if (a1 >= 0 && b1 >= 0 && a1 < LKR_N && b1 < LKR_N) w[a1][b1] = (uint16_t)(0x2000 | h8 | (up ? FT[q->dir] : 0)); if (a2 >= 0 && b2 >= 0 && a2 < LKR_N && b2 < LKR_N) w[a2][b2] = (uint16_t)(0x2006 | h8); }   /* corridor / warp cell: flag $2 + the door's height (warp: type 6 = ApplyWarpAtPlayerTile) (2026-12-12: was 0x2100 | h8 = the height OR 1 -> one step too high on even floors, user had to jump) */
        /* key door (2026-12-19): the runtime (patch_ownfoe.py v39) types this door cell as the key door floor while it is shut and puts the door + the block one cell further out (as the original: the door on the edge line) */
        if ((q->lock || q->sw >= 0) && q->has && R->nlock < 32) { R->lock[R->nlock][0] = (int16_t)cx; R->lock[R->nlock][1] = (int16_t)cy; R->lock[R->nlock][2] = (int16_t)(q->dir | (q->key ? (q->i == 0 ? 8 : 16) : 0));   /* key door: 8 = its door stands here (the exit's first cell, as the original), 16 = the exit's other cells (no second door) */ R->lock[R->nlock][3] = (int16_t)(h8 >> 8); R->lock2[R->nlock][0] = (int16_t)q->lock; R->lock2[R->nlock][1] = (int16_t)q->sw; R->lock2[R->nlock][2] = (int16_t)q->swon; R->nlock++; }   /* (2026-12-16) */
        if (R->nex < 32) { uint8_t *xe = R->ex[R->nex++]; xe[0] = (uint8_t)((up ? q->corr[0] : q->warp[0]) + 12); xe[1] = (uint8_t)((up ? q->corr[1] : q->warp[1]) + 12);   /* NE / NW: the walk-out fires while Nigel is ON the typed cell (outside the edge), and ApplyWarpAtPlayerTile $00A0C2 compares his tile with the list: that cell */ xe[2] = (uint8_t)(q->to >> 8); xe[3] = (uint8_t)q->to; xe[4] = (uint8_t)q->to_at[0]; xe[5] = (uint8_t)q->to_at[1]; } }
      { lkj *ca = lkj_get(spec, "chests"), *ce;   /* chests (2026-12-16): {"at": [x, y], "face": 0..3, "item": id | "gold": amount, "mark": n, "after_clear": true} */
        for (ce = ca && ca->t == 3 ? ca->v : NULL; ce && R->nchest < 12; ce = ce->next) { lkj *at = lkj_get(ce, "at"), *fc = lkj_get(ce, "face"), *it = lkj_get(ce, "item"), *gd = lkj_get(ce, "gold"), *mk = lkj_get(ce, "mark"), *af = lkj_get(ce, "after_clear"), *cs = lkj_get(ce, "switch"), *cw = lkj_get(ce, "show_when");
          const int cx = lkj_i(at, 0, -1), cy = lkj_i(at, 1, -1); struct lkr_chest *C = &R->chest[R->nchest];
          if (cx < 0 || cy < 0 || cx + 12 >= LKR_N || cy + 12 >= LKR_N || !inr[cx + 12][cy + 12] || (w[cx + 12][cy + 12] & 0x4000) || exd[cx + 12][cy + 12]) { fprintf(stderr, "compose: chest at %d,%d left out (no free floor cell)\n", cx, cy); continue; }
          C->x = cx + 12; C->y = cy + 12; C->h = lkr_get(&hm, cx, cy); C->face = fc && fc->t == 1 ? ((int)fc->n & 3) : 1;
          C->gold = gd && gd->t == 1 ? (int)gd->n : 0; if (C->gold < 0) C->gold = 0; if (C->gold > 30000) C->gold = 30000;
          C->content = C->gold > 0 ? 0x3A : it && it->t == 1 && it->n >= 0 && it->n <= 0x3F && !(it->n >= 0x3A && it->n <= 0x3D) ? (int)it->n : 0x3F;
          C->mark = mk && mk->t == 1 && mk->n >= 0 && mk->n < 208 ? (int)mk->n : -1; C->after = af && af->t == 5; C->sw = cs && cs->t == 1 && cs->n >= 0 && cs->n < 208 ? (int)cs->n : -1; C->swon = !(cw && cw->s && !strcmp(cw->s, "off")); R->nchest++; } }
      { lkj *ta = lkj_get(spec, "triggers"), *te;   /* trigger areas (2026-12-17): {"area": [x0, y0, x1, y1], "do": ["fight", ...]} in editor cells; unknown action names are left out (a newer file in an older game) */
        for (te = ta && ta->t == 3 ? ta->v : NULL; te && R->ntrig < 16; te = te->next) { lkj *ar = lkj_get(te, "area"), *dd = lkj_get(te, "do"), *de; struct lkr_trig *T = &R->trig[R->ntrig];
          int x0 = lkj_i(ar, 0, -1), y0 = lkj_i(ar, 1, -1), x1 = lkj_i(ar, 2, -1), y1 = lkj_i(ar, 3, -1), t;
          if (x0 > x1) { t = x0; x0 = x1; x1 = t; } if (y0 > y1) { t = y0; y0 = y1; y1 = t; }
          if (x0 < 0 || y0 < 0 || x1 + 12 >= LKR_N || y1 + 12 >= LKR_N) { fprintf(stderr, "compose: trigger area %d,%d..%d,%d left out (outside the room)\n", x0, y0, x1, y1); continue; }
          T->x0 = x0 + 12; T->y0 = y0 + 12; T->x1 = x1 + 12; T->y1 = y1 + 12; T->acts = lkr_tacts(dd); { lkj *sw = lkj_get(te, "switch"); T->sw = sw && sw->t == 1 && sw->n >= 0 && sw->n < 208 ? (int)sw->n : -1; }
          if (T->sw < 0) T->acts &= ~(LKR_TA_SWON | LKR_TA_SWOFF);
          { lkj *sn = lkj_get(te, "scene"); T->scene = sn && sn->t == 1 && sn->n >= 1 && sn->n <= 999 ? (int)sn->n : 0; if (!T->scene) T->acts &= ~LKR_TA_SCENE; }
          T->npage = 0; if (T->acts & LKR_TA_TEXT) T->npage = lkr_tpages(te, T->page); if (!T->npage) T->acts &= ~LKR_TA_TEXT;   /* 'text' without a page does nothing */
          if (T->acts) R->ntrig++; else { for (t = 0; t < T->npage; t++) free(T->page[t]); T->npage = 0; } } }
      { lkj *pa = lkj_get(spec, "plates"), *pe;   /* FLOOR SWITCHES (2026-12-18): {"at": [x, y], "kind": "round" | "square", "switch": n, "hold": true, "do": ["switch_on", "fight", ...]} in editor cells; without "do" a plate with a switch turns it on */
        for (pe = pa && pa->t == 3 ? pa->v : NULL; pe && R->nplate < 12; pe = pe->next) { lkj *at = lkj_get(pe, "at"), *kd = lkj_get(pe, "kind"), *sw = lkj_get(pe, "switch"), *hd = lkj_get(pe, "hold"), *dd = lkj_get(pe, "do"), *md = lkj_get(pe, "mode");
          const int px = lkj_i(at, 0, -1), py = lkj_i(at, 1, -1); struct lkr_plate *P = &R->plate[R->nplate];
          if (px < 0 || py < 0 || px + 12 >= LKR_N || py + 12 >= LKR_N || !inr[px + 12][py + 12] || (w[px + 12][py + 12] & 0x4000) || exd[px + 12][py + 12]) { fprintf(stderr, "compose: floor switch at %d,%d left out (no free floor cell)\n", px, py); continue; }
          P->x = px + 12; P->y = py + 12; P->h = lkr_get(&hm, px, py); P->kind = kd && kd->s && !strcmp(kd->s, "square"); P->sw = sw && sw->t == 1 && sw->n >= 0 && sw->n < 208 ? (int)sw->n : -1; P->hold = hd && hd->t == 5 ? 1 : md && md->s && !strcmp(md->s, "toggle") ? 2 : 0;   /* 0 stays on, 1 only while pressed, 2 (2026-12-18, user) toggles at every new press */
          P->acts = dd ? lkr_tacts(dd) : LKR_TA_SWON; if (P->sw < 0) P->acts &= ~(LKR_TA_SWON | LKR_TA_SWOFF);
          { lkj *sn = lkj_get(pe, "scene"); P->scene = sn && sn->t == 1 && sn->n >= 1 && sn->n <= 999 ? (int)sn->n : 0; if (!P->scene) P->acts &= ~LKR_TA_SCENE; }
          P->npage = 0; if (P->acts & LKR_TA_TEXT) P->npage = lkr_tpages(pe, P->page); if (!P->npage) P->acts &= ~LKR_TA_TEXT; R->nplate++; } }
      { lkj *fa = lkj_get(spec, "figures"), *fe; int nf = fa && fa->t == 3 ? fa->len : 0, k;   /* own figures: their cells are blocked (stage 1: standing figures; Nigel walks around them); 2026-12-12 bug test: after exits / stairs / objects, a figure on a cell that is not free plain floor (exit door / corridor, stair, object, water, wall) is left out (on the cell behind a top exit it made the exit check FAIL the whole room) */
        R->fig = (lkr_figure *)calloc((size_t)nf + 1, sizeof *R->fig);
        for (fe = fa && fa->t == 3 ? fa->v : NULL; fe; fe = fe->next) { lkj *fk = lkj_get(fe, "fig"), *at = lkj_get(fe, "at"), *fc = lkj_get(fe, "face"), *nm = lkj_get(fe, "name"), *tk = lkj_get(fe, "talk"); lkr_figure *F = &R->fig[R->nfig];
          int fi = lkr_figure_of(c, fk && fk->s ? fk->s : NULL), fx = lkj_i(at, 0, -1), fy = lkj_i(at, 1, -1);
          if (fi < 0 || fx < 0 || fy < 0 || fx + 12 >= LKR_N || fy + 12 >= LKR_N || (c->fig[fi].group != 6 && (!inr[fx + 12][fy + 12] || (w[fx + 12][fy + 12] & 0x60FF) || exd[fx + 12][fy + 12]))) {   /* (2026-12-19: a moving platform may hover over a hole) */ fprintf(stderr, "compose: figure %s at %d,%d left out\n", fk && fk->s ? fk->s : "?", fx, fy); continue; }
          if (c->fig[fi].group == 2) {   /* a chest (2026-12-16, room editor tab 'Chests'): the original wooden chest, loaded with the room's entities (tools/patch_ownfoe.py v16) */
            lkj *it = lkj_get(fe, "item"), *gd = lkj_get(fe, "gold"), *mk = lkj_get(fe, "mark"), *af = lkj_get(fe, "after_clear"), *cs = lkj_get(fe, "switch"), *cw = lkj_get(fe, "show_when");
            if (R->nchest >= 12) { fprintf(stderr, "compose: chest at %d,%d left out (at most 12 per room)\n", fx, fy); continue; }
            { struct lkr_chest *C = &R->chest[R->nchest++]; C->x = fx + 12; C->y = fy + 12; C->h = lkr_get(&hm, fx, fy); C->face = fc && fc->t == 1 ? ((int)fc->n & 3) : 0;
              { const int box = !strcmp(c->fig[fi].key, "chest_box"); if (box) C->face = (C->face == 0 || C->face == 1) ? 1 : 2; else C->face = (C->face == 0 || C->face == 1) ? 0 : 3; }   /* the wooden chest = facing 0 / 3 (its NE / NW side), 'chest_box' = 1 / 2 (the flat side); measured 2026-12-16 */
              C->gold = gd && gd->t == 1 ? (int)gd->n : 0; if (C->gold < 0) C->gold = 0; if (C->gold > 30000) C->gold = 30000;
              C->content = C->gold > 0 ? 0x3A : it && it->t == 1 && it->n >= 0 && it->n <= 0x3F && !(it->n >= 0x3A && it->n <= 0x3D) ? (int)it->n : 0x3F;
              C->mark = mk && mk->t == 1 && mk->n >= 0 && mk->n < 208 ? (int)mk->n : -1; C->after = af && af->t == 5; C->sw = cs && cs->t == 1 && cs->n >= 0 && cs->n < 208 ? (int)cs->n : -1; C->swon = !(cw && cw->s && !strcmp(cw->s, "off")); }
            continue; }
          if (c->fig[fi].group == 6) {   /* a moving platform (2026-12-19): the original entity + a script from its path */
            lkj *hh = lkj_get(fe, "h"); if (R->nplat >= 8) { fprintf(stderr, "compose: platform at %d,%d left out (at most 8 per room)\n", fx, fy); continue; }
            { lkj *pa = lkj_get(fe, "path"), *pe; int px[18], py[18], np = 0, k2;   /* pits (2026-12-19, user): the HOLE cells along the path (+1 around) become FLOOR_PIT $07 at height 0 (walkable; the game's pit = a fall into the room "below", else back to the last firm cell) - holes are walls, Nigel could not ride across */
              px[np] = fx; py[np++] = fy; for (pe = pa && pa->t == 3 ? pa->v : NULL; pe && np < 17; pe = pe->next) { px[np] = lkj_i(pe, 0, fx); py[np++] = lkj_i(pe, 1, fy); } px[np] = fx; py[np++] = fy;
              for (k2 = 0; k2 + 1 < np; k2++) { const int sx[2] = { px[k2], px[k2 + 1] }, sy[2] = { py[k2], py[k2 + 1] }; int seg, gx, gy;   /* each leg: x first, then y (as lkr_pl_leg) */
                for (seg = 0; seg < 2; seg++) { const int ax = seg ? sx[1] : sx[0], bx = sx[1], ay = sy[0], by = seg ? sy[1] : sy[0];
                  for (gx = (ax < bx ? ax : bx) - 1; gx <= (ax > bx ? ax : bx) + 1; gx++) for (gy = (ay < by ? ay : by) - 1; gy <= (ay > by ? ay : by) + 1; gy++) { const int cx = gx + 12, cy = gy + 12;
                    if (cx >= 0 && cy >= 0 && cx < LKR_N && cy < LKR_N && !inr[cx][cy] && w[cx][cy] == 0x4000) w[cx][cy] = 0x0007; } } } }
            { struct lkr_plat *P = &R->plat[R->nplat++]; P->type = c->fig[fi].type; P->x = fx + 12; P->y = fy + 12; P->h = hh && hh->t == 1 ? (int)hh->n : lkr_get(&hm, fx, fy); P->n = lkr_pl_script(fe, fx, fy, P->h, P->scr); }
            continue; }
          if (c->fig[fi].group == 4) {   /* a thing Nigel lifts (2026-12-18): crate / vase, loaded with the room's entities (its cell stays free: the game's entity blocks it) */
            if (R->nlift >= 12) { fprintf(stderr, "compose: %s at %d,%d left out (at most 12 per room)\n", c->fig[fi].key, fx, fy); continue; }
            { struct lkr_lift *L = &R->lift[R->nlift++]; L->type = c->fig[fi].type; L->x = fx + 12; L->y = fy + 12; L->h = lkr_get(&hm, fx, fy); }
            continue; }
          { lkj *ft = lkj_get(fe, "fight"), *wv = lkj_get(fe, "wave"); if (ft && ft->t == 5) {   /* (2026-12-16: "miro_1" fighting = type 159 "miro_2", see E->type) */   /* a fighting enemy (2026-12-14): no own figure, the game's entity code runs it; its cell stays free */
              { lkj *cn = lkj_get(fe, "count"); const int wn = wv && wv->t == 5 ? 1 : wv && wv->t == 1 && wv->n > 0 ? (wv->n > 9 ? 9 : (int)wv->n) : 0, cnt = cn && cn->t == 1 ? (cn->n < 1 ? 1 : cn->n > 20 ? 20 : (int)cn->n) : 1;
                /* 2026-12-16 (user: numbered waves, a placed enemy = a troop with a count): "wave": 0 = from the start, 1..9 = comes when everything before it is defeated (old files: true = 1); "count": 1..20 copies on the nearest free floor cells around its cell */
                int got = 0, rr;
                for (rr = 0; rr <= 8 && got < cnt; rr++) { int dx, dy; for (dy = -rr; dy <= rr && got < cnt; dy++) for (dx = -rr; dx <= rr && got < cnt; dx++) { const int cx2 = fx + dx, cy2 = fy + dy, gx = cx2 + 12, gy = cy2 + 12; int q, taken = 0;
                    if ((dx > -rr && dx < rr && dy > -rr && dy < rr) || gx < 0 || gy < 0 || gx >= LKR_N || gy >= LKR_N || !inr[gx][gy] || (w[gx][gy] & 0x60FF) || exd[gx][gy]) continue;   /* (the ring rr only; free floor, no exit / stairs / object / water) */
                    for (q = 0; q < R->nfoe; q++) if (R->foe[q].x == cx2 && R->foe[q].y == cy2) taken = 1;
                    for (q = 0; q < R->nchest; q++) if (R->chest[q].x == gx && R->chest[q].y == gy) taken = 1;
                    { lkj *f2; for (f2 = fa->v; f2 && !taken; f2 = f2->next) { lkj *a2 = lkj_get(f2, "at"), *g2 = lkj_get(f2, "fight"); if (f2 != fe && !(g2 && g2->t == 5) && lkj_i(a2, 0, -1) == cx2 && lkj_i(a2, 1, -1) == cy2) taken = 1; } }   /* (an own figure stands there) */
                    if (taken) continue;
                    if (R->nfoe >= 72) { fprintf(stderr, "compose: fighting enemy %s at %d,%d left out (at most 72 per room)\n", fk && fk->s ? fk->s : "?", cx2, cy2); got = cnt; break; }
                    { struct lkr_foe *E = &R->foe[R->nfoe++]; E->type = !strcmp(c->fig[fi].key, "miro_1") ? 159 : c->fig[fi].type;   /* (Miro of Mir Tower, type 0, has 0 HP: a fighting Miro is the Cave Miro, same picture; user 2026-12-16) */ E->x = cx2; E->y = cy2; E->h = lkr_get(&hm, cx2, cy2); E->face = fc && fc->t == 1 ? ((int)fc->n & 3) : 2; E->wave = wn; } got++; } }
                if (got < cnt) fprintf(stderr, "compose: enemy %s at %d,%d: only %d of %d found free floor around it\n", fk && fk->s ? fk->s : "?", fx, fy, got, cnt); }
              continue; } }
          F->fig = fi; F->x = fx; F->y = fy; F->h = lkr_get(&hm, fx, fy); F->face = fc && fc->t == 1 ? ((int)fc->n & 3) : 2;
          { lkj *mv = lkj_get(fe, "move"), *ar = lkj_get(fe, "area"); F->move = mv && mv->s && !strcmp(mv->s, "walk"); F->area = ar && ar->t == 1 ? (int)ar->n : 2; if (F->area < 1) F->area = 1; if (F->area > 6) F->area = 6; }   /* stage 2: "move": "walk" = walks around within "area" cells of its place */
          { lkj *sp = lkj_get(fe, "speed"); const int v = sp && sp->t == 1 ? (int)sp->n : c->fig[fi].speed; F->speed = v >= 8 ? 8 : v >= 4 ? 4 : v >= 2 ? 2 : 1;   /* "speed": units per frame 1 / 2 / 4 / 8 (the original's SpeedLUT steps; default: the figure's own, roomkit/figures.json) */
            if (!c->fig[fi].walks) F->move = 0; }   /* a figure without a real walk animation in the original never walks (user 2026-12-13: the girl only slid) */
          snprintf(F->name, sizeof F->name, "%s", nm && nm->s ? nm->s : "");
          { lkj *q1 = lkj_get(fe, "id"), *q2 = lkj_get(fe, "switch"), *q3 = lkj_get(fe, "show_when"), *q4 = lkj_get(fe, "hidden");   /* scenes (2026-12-28) */
            F->id = q1 && q1->t == 1 && q1->n > 0 ? (int)q1->n : 0; F->sw = q2 && q2->t == 1 && q2->n >= 0 && q2->n < 208 ? (int)q2->n : -1; F->swon = !(q3 && q3->s && !strcmp(q3->s, "off")); F->hidden = q4 && q4->t == 5; }
          { lkj *t0 = tk && tk->t == 3 ? tk->v : NULL, *pg = t0 ? lkj_get(t0, "pages") : NULL, *pe; for (pe = pg && pg->t == 3 ? pg->v : NULL; pe && F->npage < LKR_PAGES; pe = pe->next) if (pe->s) F->page[F->npage++] = strdup(pe->s); }
          w[fx + 12][fy + 12] |= 0x4000; R->nfig++; } (void)k; }
      { int t, fight = 0; for (t = 0; t < R->ntrig; t++) fight |= R->trig[t].acts & LKR_TA_FIGHT;
        if (fight) for (t = 0; t < R->nfoe; t++) R->foe[t].wave++; }   /* a 'fight' trigger: nobody is there from the start, every wave comes one later (wave 1 = the old 'from the start'); the game holds them until the area is stepped on */
      for (y = 0; y < LKR_N; y++) for (x = 0; x < LKR_N; x++) R->hm[y * 74 + x] = w[x][y];
      /* start: the room file's, else the cell nearest the front centre with 2 free cells all around */
      { lkj *st = lkj_get(spec, "start"); const int s0 = lkj_i(st, 0, -99), s1 = lkj_i(st, 1, -99); if (st && st->t == 3 && s0 >= -12 && s1 >= -12 && s0 + 12 < LKR_N && s1 + 12 < LKR_N && inr[s0 + 12][s1 + 12]) { R->sx = s0; R->sy = s1; }   /* (fuzz test 2026-12-22: a start outside the room read past the height map; now the usual start is taken) */
        else { int best = 1 << 30, bx = 0, by = 0, dx, dy; for (x = -12; x < 62; x++) for (y = -12; y < 62; y++) { int ok = 1, d; if (!inr[x + 12][y + 12]) continue;
            for (dx = -2; dx <= 2 && ok; dx++) for (dy = -2; dy <= 2 && ok; dy++) { int a2 = x + dx + 12, b2 = y + dy + 12; if (a2 < 0 || b2 < 0 || a2 >= LKR_N || b2 >= LKR_N || !inr[a2][b2] || (w[a2][b2] & 0xF000)) ok = 0; }
            if (!ok) continue; d = abs(x - W / 2) + (Hh - 1 - y); if (d < best || (d == best && (x < bx || (x == bx && y < by)))) { best = d; bx = x; by = y; } }
          R->sx = bx; R->sy = by; }
        R->sh = (w[R->sx + 12][R->sy + 12] >> 8) & 15; } }
    qsort(it, (size_t)ni, sizeof *it, lkr_item_cmp);
    if (c->nfl) { fmk = (int32_t *)calloc((size_t)R->W * R->H, sizeof *fmk); }
    if (c->nkw) { static lkr_kwalls KW; int sd, q; lkr_kwread(c, spec, &KW);   /* kit walls: over everything behind the back edges, in front of nothing of the room */
#define KWPUT(U_, V_, COL_, ZP_) do { const int bx_ = (U_), by_ = (V_), tx_ = bx_ - x0, ty_ = by_ - y0 + PAD; if (tx_ >= 0 && ty_ >= 0 && tx_ < R->W && ty_ < R->H) { const lkr_ray r_ = lkr_cast(&HF, bx_ + .5, by_ + .5); \
          if (!(r_.ok && r_.cx >= 0 && r_.cy >= 0)) { const int i_ = ty_ * R->W + tx_; R->pic[i_] = (COL_); if (R->org) R->org[i_] = 0; amk[i_] = 0; R->z16[i_] = (int16_t)(ZP_); } } } while (0)
#define KWZ(U_, V_) ((int)nearbyint(16 * (sd ? -(((V_) + .5) / 8 + ((U_) + .5) / 16) / 2 : -(((V_) + .5) / 8 - ((U_) + .5) / 16) / 2)))
      for (sd = 0; sd < 2; sd++) for (q = 0; q < 64; q++) if (KW.set[sd][q] >= 0) { const struct lkc_kwall *K = &c->kw[KW.set[sd][q]]; const int hq = sd ? lkr_get(&hm, 0, q) : lkr_get(&hm, q, 0), foot = hq == LKR_NONE || hq > g ? 0 : hq - g; int kk, a2, b2, li;
          if (hq == LKR_NONE) continue;
          for (kk = foot; kk < KW.up[sd][q]; kk++) { const int t = lkr_kwtile(c, &KW, sd, q, kk, foot, &li);
            for (b2 = 0; b2 < 16; b2++) for (a2 = 0; a2 < 16; a2++) { const int cc = 16 * q + (sd ? 15 - a2 : a2), uu = sd ? -1 - cc : cc, vv = cc / 2 - 1 - (16 * kk + 15 - b2) - 16 * g; const uint16_t *tp = K->px + 256 * (size_t)(li >= 0 && b2 >= 16 - K->s[sd].d[0].top ? li : t); KWPUT(uu, vv, tp[b2 * 16 + a2] & 0x1FF, KWZ(uu, vv)); } } }
      for (i = 0; i < KW.np; i++) if (KW.part[i].kind >= LKP_TORCH && KW.part[i].kind - LKP_TORCH < c->nto) { const lkr_wpart *P = &KW.part[i]; const int ti = P->kind - LKP_TORCH; const struct lkc_torch *T = &c->to[ti]; int a2, b2, cu, cv, t; sd = P->side; if (KW.set[sd][P->q] < 0 && !bwon[sd][P->q]) continue;   /* (cave walls carry pictures, too: user 2026-12-22 'auf jede beliebige Wand') */
          const int qm = P->q + T->cw / 2; cu = sd ? -(16 * qm + 8) : 16 * qm + 8; cv = (16 * qm + 8) / 2 - 16 * P->k - 16 * g;   /* the foot point: the middle of the (middle) cell */
          { int hf = 0; for (k = 0; k < c->nfl && k < LKR_NFL; k++) if (c->fl[k].el == (0xFF00 | (ti * 2 + sd))) hf = 1;
            if (!hf) for (b2 = 0; b2 < T->h[sd]; b2++) for (a2 = 0; a2 < T->w[sd]; a2++) { const uint16_t cl = T->px[sd][b2 * T->w[sd] + a2]; if (cl != 0xFFFF) KWPUT(cu + T->x0[sd] + a2, cv + T->y0[sd] + b2, cl, KWZ(cu + T->x0[sd] + a2, cv + T->y0[sd] + b2)); } }   /* a picture without a light */
          for (k = 0; k < c->nfl && k < LKR_NFL; k++) if (c->fl[k].el == (0xFF00 | (ti * 2 + sd))) { const struct lkc_flame *F = &c->fl[k];
              for (b2 = 0; b2 < T->h[sd]; b2++) for (a2 = 0; a2 < T->w[sd]; a2++) { const uint16_t cl = T->px[sd][b2 * T->w[sd] + a2]; int mv = 0; for (t = 0; t < F->n && !mv; t++) mv = F->px[(size_t)t * (2 + F->nf)] == a2 && F->px[(size_t)t * (2 + F->nf) + 1] == b2; if (cl != 0xFFFF && !mv) KWPUT(cu + T->x0[sd] + a2, cv + T->y0[sd] + b2, cl, KWZ(cu + T->x0[sd] + a2, cv + T->y0[sd] + b2)); }
              R->fl = (struct lkr_flame_px *)realloc(R->fl, sizeof *R->fl * (size_t)(R->nfl + F->n + 1));
              for (t = 0; t < F->n; t++) { const uint16_t *w2 = F->px + (size_t)t * (2 + F->nf); const int bx = cu + T->x0[sd] + w2[0], by = cv + T->y0[sd] + w2[1], tx = bx - x0, ty = by - y0 + PAD; const lkr_ray r2 = lkr_cast(&HF, bx + .5, by + .5); struct lkr_flame_px *E;
                if (tx < 0 || ty < 0 || tx >= R->W || ty >= R->H || (r2.ok && r2.cx >= 0 && r2.cy >= 0)) continue;
                E = &R->fl[R->nfl++]; E->i = ty * R->W + tx; E->fl = (uint16_t)k; E->k = (uint16_t)t; E->bg = R->pic[E->i]; E->bgz = R->z16[E->i]; E->z = (int16_t)KWZ(bx, by); if (w2[2] != 0xFFFF) R->pic[E->i] = w2[2]; fmk[E->i] = R->nfl; amk[E->i] = 0; }
              if (F->kind && R->nlt < 64) { struct lkr_light *L = &R->lt[R->nlt++]; L->x = (int16_t)(sd ? 192 + F->lx : (qm + 12) * 16 + F->lx); L->y = (int16_t)(sd ? (qm + 12) * 16 + F->ly : 192 + F->ly); L->z = (int16_t)((g + P->k) * 16 + F->lz); L->own = 0; L->kind = F->kind; } } } }
#undef KWPUT
#undef KWZ
    for (i = 0; i < ni; i++) { const lkc_elem *m = it[i].el; int ax = it[i].ax, ay = it[i].ay, h = it[i].sh >= 0 ? it[i].sh : lkr_get(&hm, ax, ay), shx = 16 * (ax - ay), shy = 8 * (ax + ay) - 16 * h, u, v; const int fl0 = R->nfl; int fx1 = 1, fy1 = 1; for (k = 0; k < m->nfp; k++) { if (m->fpo[k][0] + 1 > fx1) fx1 = m->fpo[k][0] + 1; if (m->fpo[k][1] + 1 > fy1) fy1 = m->fpo[k][1] + 1; }
      for (k = 0; fmk && k < c->nfl && k < LKR_NFL; k++) if (c->fl[k].el < c->ne && m == &c->el[c->fl[k].el]) { const struct lkc_flame *q = &c->fl[k]; int t;   /* the element's flame: remember what lies behind it, then the element is drawn (frame 0) as usual */
        R->fl = (struct lkr_flame_px *)realloc(R->fl, sizeof *R->fl * (size_t)(R->nfl + q->n + 1));
        for (t = 0; t < q->n; t++) { const uint16_t *w = q->px + (size_t)t * (2 + q->nf); const int bx = m->rx + w[0] + shx, by = m->ry + w[1] + shy, tx = bx - x0, ty = by - y0 + PAD, zz = m->zz ? m->zz[w[1] * m->w + w[0]] + 16 * h : (int)nearbyint(8.0 * (ax + ay + 1) - (by + .5)); const lkr_ray r = lkr_cast(&HF, bx + .5, by + .5); struct lkr_flame_px *P;
          if (tx < 0 || ty < 0 || tx >= R->W || ty >= R->H || (m->zz ? r.ok && 16 * r.z > zz + 4 : r.ok && r.cx + r.cy > ax + ay && lkr_get(&hm, r.cx, r.cy) > h) || (hzb && hzb[ty * R->W + tx] > zz)) continue;
          P = &R->fl[R->nfl++]; P->i = ty * R->W + tx; P->fl = (uint16_t)k; P->k = (uint16_t)t; P->bg = R->pic[P->i]; P->bgz = R->z16[P->i]; P->z = (int16_t)zz; }
        if (R->nlt < 64) { struct lkr_light *L = &R->lt[R->nlt++]; L->x = (int16_t)((ax + 12) * 16 + q->lx); L->y = (int16_t)((ay + 12) * 16 + q->ly); L->z = (int16_t)(h * 16 + q->lz); L->own = (int16_t)q->own; L->kind = q->kind; } }
      for (v = 0; v < m->h; v++) for (u = 0; u < m->w; u++) { uint16_t col = m->pix[v * m->w + u]; int bx, by; lkr_ray r; if (col == 0xFFFF) continue;
        bx = m->rx + u + shx; by = m->ry + v + shy; r = lkr_cast(&HF, bx + .5, by + .5);
        if (it[i].z) { const int zz = it[i].z[v * m->w + u] + 16 * h, tx = bx - x0, ty = by - y0 + PAD; if (tx < 0 || ty < 0 || tx >= R->W || ty >= R->H || (r.ok && 16 * r.z > zz + 4)) continue;   /* a house: its own depth per pixel */
          if (!hzb) { int q; hzb = (int16_t *)malloc(2 * (size_t)R->W * R->H); for (q = 0; q < R->W * R->H; q++) hzb[q] = -32768; }
          if (zz < hzb[ty * R->W + tx]) continue; hzb[ty * R->W + tx] = (int16_t)zz; if (fmk) fmk[ty * R->W + tx] = 0; R->pic[ty * R->W + tx] = col; if (R->org) R->org[ty * R->W + tx] = 0; amk[ty * R->W + tx] = 0; R->z16[ty * R->W + tx] = (int16_t)zz; continue; }
        if (r.ok && r.cx + r.cy > ax + ay && lkr_get(&hm, r.cx, r.cy) > h) continue;
        if (hzb) { const int tx = bx - x0, ty = by - y0 + PAD; if (tx >= 0 && ty >= 0 && tx < R->W && ty < R->H && hzb[ty * R->W + tx] > (int)nearbyint(8.0 * (ax + ay + 1) - (by + .5))) { double zf = -1e9; if (m->nfp > 1) { const double a5 = (m->rx + u + .5) / 16, b5 = (m->ry + v + .5) / 8, zx = fx1 - (b5 + a5) / 2, zy = fy1 - (b5 - a5) / 2; zf = 16 * ((zx < zy ? zx : zy) + h); } if (hzb[ty * R->W + tx] > (int)nearbyint(zf)) continue; } }   /* behind a house / a piece of furniture (2026-12-22: a piece of several cells counts with the front faces of its footprint, a long table in front of a shelf went behind it) */
        { int tx = bx - x0, ty = by - y0 + PAD; if (tx >= 0 && ty >= 0 && tx < R->W && ty < R->H) { if (fmk) fmk[ty * R->W + tx] = 0; R->pic[ty * R->W + tx] = col; if (R->org) R->org[ty * R->W + tx] = 0; amk[ty * R->W + tx] = 0; R->z16[ty * R->W + tx] = (int16_t)nearbyint(8.0 * (ax + ay + 1) - (by + .5)); } } }
      for (k = fl0; k < R->nfl; k++) { fmk[R->fl[k].i] = k + 1; amk[R->fl[k].i] = 0; } }
    if (fmk) { int k2 = 0; for (i = 0; i < R->nfl; i++) if (fmk[R->fl[i].i] == i + 1) R->fl[k2++] = R->fl[i]; R->nfl = k2; free(fmk); }   /* flame pixels that a later piece covers go */
    free(it); free(hzb); for (i = 0; i < nho; i++) { lkr_house_free(hoe[i]); free(hoz[i]); } }
  /* moving ground pixels that nothing covered */
  { int k2 = 0; for (i = 0; i < nan; i++) if (amk[an[i].i]) an[k2++] = an[i]; R->nanim = k2; R->anim = an; an = NULL; for (i = 0; i < LKR_NAFR; i++) R->afr[i] = 0; }
  return R;
  #undef FAIL
}

/* moving grounds (water): the picture of game loop step `tick` (the original copies the next frame of animated tiles every `delay` steps,
   sub_9DBC); only grounds whose frame changed are redrawn; returns 1 when the picture changed */
static int lkr_anim_px(const lkc_cat *c, const struct lkr_anim_px *an, int nanim, int *afr, long tick, uint16_t *pic);
static int lkr_anim(lkr_room *R, const lkc_cat *c, long tick, uint16_t *pic) { return R ? lkr_anim_px(c, R->anim, R->nanim, R->afr, tick, pic) : 0; }
static int lkr_anim_px(const lkc_cat *c, const struct lkr_anim_px *an, int nanim, int *afr, long tick, uint16_t *pic) {   /* (the game keeps the list without the composed room) */
  int i, ch = 0, fr[LKR_NAFR]; if (!an || !nanim || !c) return 0;
  for (i = 0; i < 8; i++) { fr[LKR_MAXG + i] = (i < c->nws && c->ws[i].nrot > 1) ? (int)((tick / c->ws[i].rdelay) % c->ws[i].nrot) : 0; if (fr[LKR_MAXG + i] != afr[LKR_MAXG + i]) ch = 1; }   /* wall sets with a rotating palette */
  for (i = 0; i < LKR_MAXG && i < c->ng; i++) { const lkc_ground *G = &c->gr[i]; fr[i] = G->nf > 1 ? (int)((tick / G->delay) % G->nf) : 0; if (fr[i] != afr[i]) ch = 1; }
  if (!ch) return 0;
  for (i = 0; i < nanim; i++) { const struct lkr_anim_px *a = &an[i]; const lkc_ground *G; int f; const uint16_t *b;
    if (a->slot == 254) { const int w = a->pic < 8 ? a->pic : 0; const struct lkc_wset *S = &c->ws[w]; if (S->nrot > 1 && fr[LKR_MAXG + w] != afr[LKR_MAXG + w]) pic[a->i] = S->rot[fr[LKR_MAXG + w]][a->uv & 3]; continue; }   /* glowing wall pixel: the set's palette step = its ground's frame */
    if (a->g >= LKR_MAXG || a->g >= c->ng) continue; G = &c->gr[a->g]; f = fr[a->g]; if (f == afr[a->g]) continue;
    if (a->slot == 255) { if (G->kind == 1 && G->bpic) pic[a->i] = G->bpic[((size_t)a->pic * G->nf + f) * 64 + a->uv]; continue; }   /* border pixel: the same spot of the frame's picture */
    b = lkc_block(c, f ? G->fb[f - 1][a->slot] : G->blk[a->slot]); if (b) pic[a->i] = b[a->uv]; }
  for (i = 0; i < LKR_MAXG && i < c->ng; i++) afr[i] = fr[i];
  for (i = 0; i < 8; i++) afr[LKR_MAXG + i] = fr[LKR_MAXG + i];
  return 1;
}

/* the flames of game loop step `tick`: pixels of flames whose frame changed; a see-through pixel shows what lies behind (colour and depth); 1 = changed */
static int lkr_flames(const lkc_cat *c, const struct lkr_flame_px *fl, int n, int *ffr, long tick, uint16_t *pic, int16_t *z16) {
  int i, ch = 0, fr[LKR_NFL]; if (!c || !fl || !n) return 0;
  for (i = 0; i < LKR_NFL; i++) { fr[i] = i < c->nfl ? (int)((tick / c->fl[i].delay) % c->fl[i].nf) : 0; if (fr[i] != ffr[i]) ch = 1; }
  if (!ch) return 0;
  for (i = 0; i < n; i++) { const struct lkr_flame_px *P = &fl[i]; const struct lkc_flame *q = &c->fl[P->fl]; uint16_t col; if (fr[P->fl] == ffr[P->fl]) continue;
    col = q->px[(size_t)P->k * (2 + q->nf) + 2 + fr[P->fl]]; pic[P->i] = col == 0xFFFF ? P->bg : col; z16[P->i] = col == 0xFFFF ? P->bgz : P->z; }
  memcpy(ffr, fr, sizeof fr); return 1;
}

/* the room's light rows + meshes in the patch_lights.py --data-bin format (what the light appends while the room is loaded); NULL / 0 = none */
static unsigned char *lkr_lightblob(const lkr_room *R, size_t *len) {
  unsigned char *b = NULL; size_t bl = 0, cap = 0; uint32_t u; int16_t s16; int i, k;
#define PUT(p, l) do { if (bl + (l) > cap) { cap = (bl + (l)) * 2 + 1024; b = (unsigned char *)realloc(b, cap); } memcpy(b + bl, (p), (l)); bl += (l); } while (0)
#define PAD4() do { static const unsigned char z[4] = { 0 }; PUT(z, (4 - bl % 4) % 4); } while (0)
  *len = 0; if (!R->nrow) return NULL;
  PUT("LKLTDAT1", 8); u = (uint32_t)R->nrow + 1; PUT(&u, 4);
  for (i = 0; i < R->nrow; i++) PUT(R->rows[i], 18); { int16_t endr[9] = { -1, 0, 0, 0, 0, 0, 0, 0, 0 }; PUT(endr, 18); } PAD4();
  u = (uint32_t)R->nmesh; PUT(&u, 4);
  for (i = 0; i < R->nmesh; i++) { PUT(&R->mesh[i].su, 4); PUT(&R->mesh[i].tn, 4); PUT(&R->mesh[i].nc, 4); PUT(R->mesh[i].cells, 8 * R->mesh[i].nc); PAD4(); PUT(&R->mesh[i].nf, 4); PUT(R->mesh[i].tris, 4 * R->mesh[i].nf); }
  { int w2[3] = { 9, 3, 6 }; for (k = 0; k < 3; k++) { int q; u = 1; PUT(&u, 4); s16 = -1; PUT(&s16, 2); s16 = 0; for (q = 1; q < w2[k]; q++) PUT(&s16, 2); PAD4(); } }
  { int32_t sf[24]; memset(sf, 0, sizeof sf); sf[0] = -1; u = 1; PUT(&u, 4); PUT(sf, 96); }
  PUT("END1", 4);
#undef PUT
#undef PAD4
  *len = bl; return b;
}

#ifdef LK_COMPOSE_MAIN
static void be16(FILE *f, int v) { fputc((v >> 8) & 255, f); fputc(v & 255, f); }
int main(int argc, char **argv) {
  lkc_cat *c; FILE *f; long n; char *txt, err[256]; lkj *spec; lkr_room *R; int i, room = argc > 4 ? atoi(argv[4]) : 900, tpl = argc > 5 ? atoi(argv[5]) : 726;
  if (argc < 4) { fprintf(stderr, "usage: %s CAT ROOM.json OUT.lkroom [ROOM TEMPLATE]\n", argv[0]); return 2; }
  if (!(c = lkc_load(argv[1]))) { fprintf(stderr, "no catalogue %s\n", argv[1]); return 1; }
  f = fopen(argv[2], "rb"); if (!f) return 1; fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); txt = (char *)calloc(1, (size_t)n + 1); if (fread(txt, 1, (size_t)n, f) != (size_t)n) return 1; fclose(f);
  lkj_p = txt; spec = lkj_val();
  R = lkr_compose(c, spec, room, tpl, err, sizeof err); if (!R) { fprintf(stderr, "compose: %s\n", err); return 1; }
  { const char *e = getenv("LKC_ANIM_TICK"); if (e && *e) { long t = atol(e); R->afr[0] = -1; for (i = 0; i < LKR_MAXG; i++) R->afr[i] = -1; lkr_anim(R, c, t, R->pic); for (i = 0; i < LKR_NFL; i++) R->ffr[i] = -1; lkr_flames(c, R->fl, R->nfl, R->ffr, t, R->pic, R->z16); printf("ownroom_compose: %d flame pixels, %d lights\n", R->nfl, R->nlt); printf("ownroom_compose: %d moving pixels, tick %ld\n", R->nanim, t); } }   /* test: the picture of game loop step N (moving grounds) */
  f = fopen(argv[3], "wb"); fwrite("LKRM", 1, 4, f); be16(f, 7); be16(f, room); be16(f, tpl); be16(f, R->W); be16(f, R->H); be16(f, R->U0); be16(f, R->V0);
  fputc(R->sx, f); fputc(R->sy, f); fputc(R->sh, f); fputc(0, f);
  for (i = 0; i < 74 * 74; i++) be16(f, R->hm[i]);
  for (i = 0; i < R->W * R->H; i++) { int col = R->pic[i]; fputc((col & 7) * 36, f); fputc(((col >> 3) & 7) * 36, f); fputc(((col >> 6) & 7) * 36, f); }
  for (i = 0; i < R->W * R->H; i++) be16(f, R->z16[i]);
  fputc(R->nex, f); for (i = 0; i < R->nex; i++) fwrite(R->ex[i], 1, 6, f);
  be16(f, R->npl); for (i = 0; i < R->npl; i++) { fputc(R->pl[i][1], f); be16(f, R->pl[i][2]); be16(f, R->pl[i][3]); be16(f, R->pl[i][4]); }
  { size_t bl; unsigned char *b = lkr_lightblob(R, &bl); fputc((int)(bl >> 24) & 255, f); fputc((int)(bl >> 16) & 255, f); fputc((int)(bl >> 8) & 255, f); fputc((int)bl & 255, f); if (bl) fwrite(b, 1, bl, f); free(b); }
  fclose(f);
  printf("ownroom_compose: %s: room %d, picture %d x %d, %d exits, %d plant models, %d light rows, %d meshes, start %d,%d height %d\n", argv[3], room, R->W, R->H, R->nex, R->npl, R->nrow, R->nmesh, R->sx, R->sy, R->sh);
  lkr_room_free(R); lkj_free(spec); free(txt); lkc_free(c); return 0;
}
#endif

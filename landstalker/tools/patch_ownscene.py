#!/usr/bin/env python3
"""SCENES (cutscenes) in own rooms (LK_OWNSCENE v1, 2026-12-28, user: 'a way to play cutscenes as in the original: characters speak, walk given ways at a given moment of the
sequence script, e.g. after text xy; a sequence must work over several rooms as in the original').
A scene = one file <rooms>/scenes/scene_<n>.json (written by the room editor):
  {"scene": n, "name": "...", "once": true, "mark": m, "steps": [ ... ]}      once + mark = plays one time per save (bit m of the $FF10A6.. pool, set when it starts)
steps run one after the other; a step with "with_next": true does not wait for its end (the next one starts at the same time):
  {"do": "walk", "who": W, "path": [[x, y], ...], "speed": 1 | 2 | 4}   to the cells in turn; the way between them is found round walls and people, up and down steps
  {"do": "face", "who": W, "dir": 0..3}  (0 NE, 1 SE, 2 SW, 3 NW)  or  "at": W2 (looks at that one)
  {"do": "say", "who": W, "text": ["page", ...]}                         waits until everybody has arrived, then the game's text box
  {"do": "wait", "frames": n}
  {"do": "room", "to": room, "at": [x, y], "dir": 0..3}                  Nigel (and the camera) into another own room; "to": 0 = back to where the scene started
  {"do": "show" | "hide", "who": W[, "at": [x, y]]}                      a figure appears / goes; W = hero: Nigel unseen (the camera stays with him)
  {"do": "switch", "switch": n, "on": true | false}
  {"do": "music", "music": id}
W = "hero" or the "id" of a figure of the room the scene is in at that moment.  Cells = the room's editor cells.
Started by its own "start": {"room": r, "when": "enter" | "area" | "talk" | "cleared" | "none"[, "area": [x0, y0, x1, y1]][, "who": figure id]} (every scene file is looked at
when a room is entered) or by a trigger area / floor switch action "scene" (tools/patch_ownfoe.py lk_fo_acts).  The editor's 'Play' = lk_sc_force (once does not count).
How: the pad is locked as the original's cutscenes do it (g_PlaybackLock $FF12DE = direction << 8 | $FE: ProcessControlScript $001788 plays that direction, menus / actions get nothing);
Nigel walks by the game's own movement (collision, stairs, animation; stuck: he jumps, after 1.5 s he is set there); figures walk by lk_of_step (tools/patch_ownfig.py v11).
Into another room: the step "room" (a walk onto an exit cell stops on it and does not go through, tested 2026-12-28).
Figures a scene moved stay where it left them until the room is entered again (then: as built; permanent changes = switches).  One scene at a time.
Inert outside own rooms.  Needs patch_ownroom.py, patch_ownfoe.py, patch_ownfig.py first.  Idempotent.  usage: patch_ownscene.py path/to/genrecomp"""
import os, sys
root = sys.argv[1]
VER = "LK_OWNSCENE v1"
p = os.path.join(root, "src/func_table.c")
s = open(p).read()
if VER not in s:
    w = "        lk_or_install();   /* LK_OWNROOM v10 */\n"
    assert s.count(w) == 1 and "void lk_of_enter(int room, int run)" in s and "extern void lk_sc_start(int n);" in s, "func_table.c: run patch_ownroom.py, patch_ownfoe.py, patch_ownfig.py first"
    s = s.replace("lk_of_install(); }   /* LK_OWNFIG", "lk_of_install(); } { extern void lk_sc_install(void); lk_sc_install(); }   /* " + VER + " */   /* LK_OWNFIG", 1)
    assert "lk_sc_install(); }" in s, "func_table.c: lk_of_install line not found"
    s += r'''
/* ---- LK_OWNSCENE v1: scenes in own rooms (tools/patch_ownscene.py) ---- */
enum { LK_SC_WALK = 1, LK_SC_FACE, LK_SC_SAY, LK_SC_WAIT, LK_SC_ROOM, LK_SC_SHOW, LK_SC_HIDE, LK_SC_SWITCH, LK_SC_MUSIC };
#define LK_SC_MAX 256
typedef struct { int op, who, npt, spd, dir, at, par, n, on, x, y, npage; int16_t pt[16][2]; char *page[LKR_PAGES]; } lk_sc_step;   /* who / at: 0 = the hero, > 0 = figure id, -1 = none; x, y: file cell (-1 none) */
static lk_sc_step *lk_sc_s; static int lk_sc_n, lk_sc_pc = -1, lk_sc_run, lk_sc_num, lk_sc_sub, lk_sc_pend, lk_sc_room, lk_sc_bk[3];
static int16_t lk_sc_hp[512][2]; static int lk_sc_hn, lk_sc_hi, lk_sc_hst, lk_sc_hlx, lk_sc_hly;   /* the hero's way (file cells) */
static gen_func_t lk_sc_o_loop, lk_sc_o_setz;
int lk_sc_on(void) { return lk_sc_pc >= 0 || lk_sc_pend > 0; }
void lk_sc_start(int n) { if (n > 0 && !lk_sc_on()) lk_sc_pend = n; }
static void lk_sc_free(void) { int i, k; for (i = 0; i < lk_sc_n; i++) for (k = 0; k < lk_sc_s[i].npage; k++) free(lk_sc_s[i].page[k]); free(lk_sc_s); lk_sc_s = NULL; lk_sc_n = 0; lk_sc_pc = -1; }
static int lk_sc_int(const lkj *o, const char *k, int def) { const lkj *q = lkj_get(o, k); return q && q->t == 1 ? (int)q->n : def; }
static int lk_sc_who(const lkj *o, const char *k, int def) { const lkj *q = lkj_get(o, k); return !q ? def : q->t == 1 ? (int)q->n : q->s && !strcmp(q->s, "hero") ? 0 : def; }
static lkj *lk_sc_file(int num, char **txt) {   /* the parsed file (free both), NULL = none */
  char pth[1100]; FILE *f; long n; lk_or_dirdefault(); snprintf(pth, sizeof pth, "%s/scenes/scene_%d.json", lk_or_dir, num); *txt = NULL;
  if (!(f = fopen(pth, "rb"))) return NULL;
  fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); if (n < 0) n = 0; *txt = (char *)calloc(1, (size_t)n + 1); if (!*txt) { fclose(f); return NULL; }
  if (n > 0 && fread(*txt, 1, (size_t)n, f) != (size_t)n) { fclose(f); free(*txt); *txt = NULL; return NULL; } fclose(f);
  lkj_p = *txt; return lkj_val(); }
#define LK_SC_STARTS 32
static struct { int num, when, a[4], who, mark, fired; } lk_sc_st[LK_SC_STARTS]; static int lk_sc_nst, lk_sc_stroom = -1, lk_sc_seen, lk_sc_age;   /* the scenes that start in the room entered: when 1 enter, 2 area, 3 talk, 4 cleared */
static void lk_sc_scan(int room) {
  char d[1100]; DIR *dd; struct dirent *de; lk_sc_nst = 0; lk_sc_stroom = room; lk_sc_seen = 0; lk_sc_age = 0; if (!lk_or_get(room)) return;
  lk_or_dirdefault(); snprintf(d, sizeof d, "%s/scenes", lk_or_dir); if (!(dd = opendir(d))) return;
  while ((de = readdir(dd)) != NULL && lk_sc_nst < LK_SC_STARTS) { int num = 0, k; char *txt; lkj *J, *st; const lkj *w, *a; if (sscanf(de->d_name, "scene_%d.json", &num) != 1 || num < 1 || !strstr(de->d_name, ".json") || strcmp(strstr(de->d_name, ".json"), ".json")) continue;
    if (!(J = lk_sc_file(num, &txt))) { free(txt); continue; }
    if ((st = lkj_get(J, "start")) && lk_sc_int(st, "room", -1) == room && (w = lkj_get(st, "when")) && w->s) { const int on = !strcmp(w->s, "enter") ? 1 : !strcmp(w->s, "area") ? 2 : !strcmp(w->s, "talk") ? 3 : !strcmp(w->s, "cleared") ? 4 : 0;
      if (on) { const lkj *q = lkj_get(J, "once"); lk_sc_st[lk_sc_nst].num = num; lk_sc_st[lk_sc_nst].when = on; a = lkj_get(st, "area"); for (k = 0; k < 4; k++) lk_sc_st[lk_sc_nst].a[k] = lkj_i(a, k, -1); lk_sc_st[lk_sc_nst].who = lk_sc_int(st, "who", 0); lk_sc_st[lk_sc_nst].mark = q && q->t == 5 ? lk_sc_int(J, "mark", -1) : -1; lk_sc_st[lk_sc_nst].fired = 0; lk_sc_nst++; } }
    lkj_free(J); free(txt); }
  closedir(dd); if (lk_sc_nst) { printf("ownscene: room %d: %d scene(s) can start here\n", room, lk_sc_nst); fflush(stdout); } }
static int lk_sc_done(int i) { return lk_sc_st[i].fired || (lk_sc_st[i].mark >= 0 && lk_fo_cbit(lk_sc_st[i].mark)); }
void lk_sc_talk(int room, int id) { int i; if (id > 0 && room == lk_sc_stroom) for (i = 0; i < lk_sc_nst; i++) if (lk_sc_st[i].when == 3 && lk_sc_st[i].who == id && !lk_sc_done(i)) { lk_sc_start(lk_sc_st[i].num); return; } }   /* tools/patch_ownfig.py: after a figure's own text */
static void lk_sc_look(int rm) {   /* once per pass: does a scene start here now? */
  int i; const int x = bus_read8(0xFF5400u) - 12, y = bus_read8(0xFF5401u) - 12; const lk_or_t *r = lk_or_get(rm); if (rm != lk_sc_stroom || !r || !lk_sc_nst) return;
  lk_sc_age++; if (r->nfoe && lk_fo_live() > 0) lk_sc_seen = 1;
  for (i = 0; i < lk_sc_nst; i++) { const int in = lk_sc_st[i].when == 2 && x >= lk_sc_st[i].a[0] && y >= lk_sc_st[i].a[1] && x <= lk_sc_st[i].a[2] && y <= lk_sc_st[i].a[3];
    if (lk_sc_on()) { if (in) lk_sc_st[i].fired = 1; continue; }   /* led over it by a running scene: used up for this visit */
    if (lk_sc_done(i)) continue;
    if (in || (lk_sc_st[i].when == 1 && lk_sc_age > 2) || (lk_sc_st[i].when == 4 && lk_sc_seen && !lk_fo_hold && lk_fo_live() == 0)) { lk_sc_st[i].fired = 1; lk_sc_start(lk_sc_st[i].num); } } }
static int lk_sc_load(int num, int force) {   /* 1 = loaded, its steps wait */
  static const struct { const char *n; int op; } O[] = { { "walk", LK_SC_WALK }, { "face", LK_SC_FACE }, { "say", LK_SC_SAY }, { "wait", LK_SC_WAIT }, { "room", LK_SC_ROOM }, { "show", LK_SC_SHOW }, { "hide", LK_SC_HIDE }, { "switch", LK_SC_SWITCH }, { "music", LK_SC_MUSIC } };
  char *txt; lkj *J, *e, *q; int k, mark;
  if (!(J = lk_sc_file(num, &txt))) { free(txt); printf("ownscene: scene %d: no file in %s/scenes\n", num, lk_or_dir); fflush(stdout); return 0; } mark = lk_sc_int(J, "mark", -1);
  if ((q = lkj_get(J, "once")) && q->t == 5 && mark >= 0 && mark < 208) { if (lk_fo_cbit(mark) && !force) { printf("ownscene: scene %d was played before (mark %d)\n", num, mark); fflush(stdout); lkj_free(J); free(txt); return 0; } lk_fo_swset(mark, 1); }
  lk_sc_free(); lk_sc_s = (lk_sc_step *)calloc(LK_SC_MAX, sizeof *lk_sc_s); if (!lk_sc_s) { lkj_free(J); free(txt); return 0; }
  for (e = (q = lkj_get(J, "steps")) && q->t == 3 ? q->v : NULL; e && lk_sc_n < LK_SC_MAX; e = e->next) { lk_sc_step *S = &lk_sc_s[lk_sc_n]; const lkj *d = lkj_get(e, "do"), *a = lkj_get(e, "at"), *pa = lkj_get(e, "path"), *pe;
    memset(S, 0, sizeof *S); for (k = 0; k < (int)(sizeof O / sizeof O[0]); k++) if (d && d->s && !strcmp(d->s, O[k].n)) S->op = O[k].op;
    if (!S->op) { printf("ownscene: scene %d: step '%s' unknown, left out\n", num, d && d->s ? d->s : "?"); continue; }   /* (a newer file in an older game) */
    S->who = lk_sc_who(e, "who", 0); S->dir = lk_sc_int(e, "dir", -1); S->at = a && a->t != 3 ? lk_sc_who(e, "at", -1) : -1; S->x = a && a->t == 3 ? lkj_i(a, 0, -1) : -1; S->y = a && a->t == 3 ? lkj_i(a, 1, -1) : -1;
    { const lkj *w = lkj_get(e, "with_next"); S->par = w && w->t == 5; } { const lkj *w = lkj_get(e, "on"); S->on = !(w && w->t == 6); }
    { const int v = lk_sc_int(e, "speed", 0); S->spd = v >= 4 ? 4 : v >= 2 ? 2 : v == 1 ? 1 : 0; }   /* 0 = the figure's own */
    S->n = S->op == LK_SC_WAIT ? lk_sc_int(e, "frames", 60) : S->op == LK_SC_ROOM ? lk_sc_int(e, "to", 0) : S->op == LK_SC_SWITCH ? lk_sc_int(e, "switch", -1) : S->op == LK_SC_MUSIC ? lk_sc_int(e, "music", 0) : 0;
    for (pe = pa && pa->t == 3 ? pa->v : NULL; pe && S->npt < 16; pe = pe->next) { S->pt[S->npt][0] = (int16_t)lkj_i(pe, 0, 0); S->pt[S->npt++][1] = (int16_t)lkj_i(pe, 1, 0); }
    if (S->op == LK_SC_SAY) S->npage = lkr_tpages(e, S->page);
    lk_sc_n++; }
  lkj_free(J); free(txt);
  printf("ownscene: frame %ld room %d: scene %d starts, %d step(s)\n", platform_frame_number(), lk_or_cur(), num, lk_sc_n); fflush(stdout); return 1;
}
static lk_of_t *lk_sc_figs(void) { const int rm = lk_or_cur(); return lk_or_get(rm) ? lk_of_rooms[rm] : NULL; }
static lk_of_fig *lk_sc_fig(int id) { lk_of_t *o = lk_sc_figs(); int i; if (o && id > 0) for (i = 0; i < o->n; i++) if (o->f[i].id == id) return &o->f[i]; return NULL; }
/* the way from one cell to another: breadth first over the height map; try 0 round people, 1 through them, then the straight line */
static int lk_sc_hw(const lk_of_t *o, int x, int y) { int i; if (x < 0 || y < 0 || x >= 74 || y >= 74) return 0x4000; i = y * 74 + x; return o && o->touched[i] ? (int)o->base[i] : (int)bus_read16(0xFFD192u + 2u * (uint32_t)i); }
static int lk_sc_way(int x0, int y0, int x1, int y1, const lk_of_fig *self, int16_t (*out)[2], int max) {   /* file cells; without the start, with the goal; number of cells */
  static const int dx[4] = { 0, 1, 0, -1 }, dy[4] = { -1, 0, 1, 0 }; static int16_t ds[74 * 74]; static int qu[74 * 74]; const lk_of_t *o = lk_sc_figs(); int t, i, k, n = 0, a, b;
  x0 += 12; y0 += 12; x1 += 12; y1 += 12; if (x0 == x1 && y0 == y1) return 0;
  if (x0 >= 0 && y0 >= 0 && x0 < 74 && y0 < 74 && x1 >= 0 && y1 >= 0 && x1 < 74 && y1 < 74) for (t = 0; t < 2; t++) { int qa = 0, qb = 0;
    for (i = 0; i < 74 * 74; i++) ds[i] = -1; ds[y1 * 74 + x1] = 0; qu[qb++] = y1 * 74 + x1;
    while (qa < qb && ds[y0 * 74 + x0] < 0) { const int c = qu[qa++], cx = c % 74, cy = c / 74, hc = (lk_sc_hw(o, cx, cy) >> 8) & 15;
      for (k = 0; k < 4; k++) { const int nx = cx + dx[k], ny = cy + dy[k], w = lk_sc_hw(o, nx, ny), up = hc - ((w >> 8) & 15), st = nx == x0 && ny == y0; int busy = 0, ty = w & 0x3F;
        if (nx < 0 || ny < 0 || nx >= 74 || ny >= 74 || ds[ny * 74 + nx] >= 0) continue;
        if (!st && ((w & 0x4000) || (ty >= 1 && ty <= 7))) continue;   /* walls; doors, exits, pits only as the goal */
        if (self ? (up > 1 || up < -1) : up > 2) continue;   /* people: one step at a time; the hero jumps up to 2, falls any depth */
        if (!t && !st) { if (o) for (i = 0; i < o->n; i++) if (&o->f[i] != self && !o->f[i].hid && o->f[i].scn <= o->f[i].sci && o->f[i].x + 12 == nx && o->f[i].y + 12 == ny) busy = 1; if (self && bus_read8(0xFF5400u) == nx && bus_read8(0xFF5401u) == ny) busy = 1; }
        if (busy) continue; ds[ny * 74 + nx] = (int16_t)(ds[c] + 1); qu[qb++] = ny * 74 + nx; } }
    if (ds[y0 * 74 + x0] > 0) { int cx = x0, cy = y0, dr = -1; while ((cx != x1 || cy != y1) && n < max) { const int d0 = ds[cy * 74 + cx], h0 = (lk_sc_hw(o, cx, cy) >> 8) & 15; int pick = -1;
          for (k = 0; k < 4; k++) { const int nx = cx + dx[k], ny = cy + dy[k]; int up; if (nx < 0 || ny < 0 || nx >= 74 || ny >= 74 || ds[ny * 74 + nx] != d0 - 1) continue; up = ((lk_sc_hw(o, nx, ny) >> 8) & 15) - h0; if (self ? (up > 1 || up < -1) : up > 2) continue; if (pick < 0 || k == dr) pick = k; }   /* few turns */
          if (pick < 0) break; dr = pick; cx += dx[pick]; cy += dy[pick]; out[n][0] = (int16_t)(cx - 12); out[n++][1] = (int16_t)(cy - 12); }
      return n; } }
  printf("ownscene: no way from %d,%d to %d,%d: straight\n", x0 - 12, y0 - 12, x1 - 12, y1 - 12); fflush(stdout);
  for (a = x0; a != x1 && n < max; ) { a += a < x1 ? 1 : -1; out[n][0] = (int16_t)(a - 12); out[n++][1] = (int16_t)(y0 - 12); }
  for (b = y0; b != y1 && n < max; ) { b += b < y1 ? 1 : -1; out[n][0] = (int16_t)(x1 - 12); out[n++][1] = (int16_t)(b - 12); }
  return n;
}
static void lk_sc_heroset(int x, int y) {   /* the hero onto a game cell, on its floor */
  M68kContext sv = g_m68k; const int h = (lk_sc_hw(lk_sc_figs(), x, y) >> 8) & 15;
  bus_write8(0xFF5400u, (uint8_t)x); bus_write8(0xFF5401u, (uint8_t)y); bus_write8(0xFF5402u, 8); bus_write8(0xFF5403u, 8); bus_write16(0xFF5412u, (uint16_t)(16 * h));
  g_m68k.a[1] = 0xFF5400u; func_table_jsr(0x01038Eu, 0x0016ECu); g_m68k = sv; }
static int lk_sc_herogo(void) {   /* the hero's pad direction for this pass; 0 = he stands (arrived) */
  int dx = 0, dy = 0, bits; const int cx = bus_read8(0xFF5400u) * 16 + (bus_read8(0xFF5402u) & 15), cy = bus_read8(0xFF5401u) * 16 + (bus_read8(0xFF5403u) & 15);
  while (lk_sc_hi < lk_sc_hn) { dx = (lk_sc_hp[lk_sc_hi][0] + 12) * 16 + 8 - cx; dy = (lk_sc_hp[lk_sc_hi][1] + 12) * 16 + 8 - cy; if (abs(dx) > 1 || abs(dy) > 1) break; lk_sc_hi++; }
  if (lk_sc_hi >= lk_sc_hn) { lk_sc_hst = 0; return 0; }
  if (cx == lk_sc_hlx && cy == lk_sc_hly) lk_sc_hst++; else lk_sc_hst = 0; lk_sc_hlx = cx; lk_sc_hly = cy;
  if (lk_sc_hst > 90) { printf("ownscene: frame %ld: the hero is stuck at %d,%d: set to %d,%d\n", platform_frame_number(), (cx >> 4) - 12, (cy >> 4) - 12, lk_sc_hp[lk_sc_hi][0], lk_sc_hp[lk_sc_hi][1]); fflush(stdout); lk_sc_hst = 0; lk_sc_heroset(lk_sc_hp[lk_sc_hi][0] + 12, lk_sc_hp[lk_sc_hi][1] + 12); return 0; }
  if (abs(dx) > 1 && (abs(dy) <= 1 || abs(dx) < abs(dy))) bits = dx > 0 ? 0x0A : 0x05; else bits = dy > 0 ? 0x06 : 0x09;   /* the four axes = two buttons each; across the way first (into the middle of the cell) */
  if (lk_sc_hst > 5 && lk_sc_hst % 16 < 10) bits |= 0x10;   /* a step in the way: he jumps */
  return bits; }
static int lk_sc_busy(int who) { const lk_of_fig *F; if (who == 0) return lk_sc_hi < lk_sc_hn; F = lk_sc_fig(who); return F && (F->sci < F->scn || F->tx >= 0) && F->sct == lk_sc_run; }
static int lk_sc_anybusy(void) { const lk_of_t *o = lk_sc_figs(); int i; if (lk_sc_hi < lk_sc_hn) return 1; if (o) for (i = 0; i < o->n; i++) if (!o->f[i].hid && o->f[i].sct == lk_sc_run && (o->f[i].sci < o->f[i].scn || o->f[i].tx >= 0)) return 1; return 0; }
static void lk_sc_herohide(int on) { const uint8_t f = bus_read8(0xFF5408u); bus_write8(0xFF5408u, (uint8_t)(on ? f | 1 : f & ~1)); }
static void lk_sc_pos(int who, int *x, int *y) { const lk_of_fig *F = who > 0 ? lk_sc_fig(who) : NULL; if (F) { *x = F->wx; *y = F->wy; } else { *x = bus_read16(0xFF5414u); *y = bus_read16(0xFF5416u); } }
static int lk_sc_do(lk_sc_step *S) {   /* 1 = done (or runs on beside the next step), 0 = called again next pass */
  lk_of_t *o = lk_sc_figs(); lk_of_fig *F = S->who > 0 ? lk_sc_fig(S->who) : NULL; int k, first = lk_sc_sub <= 0, again = lk_sc_sub < 0; lk_sc_sub = first ? 1 : lk_sc_sub + 1;
  if (first && !again) { printf("ownscene: frame %ld room %d: step %d op %d who %d\n", platform_frame_number(), lk_or_cur(), lk_sc_pc + 1, S->op, S->who); fflush(stdout); }
  if (S->who > 0 && !F && S->op <= LK_SC_HIDE && S->op != LK_SC_SAY && S->op != LK_SC_WAIT && S->op != LK_SC_ROOM) { printf("ownscene: no figure %d in room %d\n", S->who, lk_or_cur()); fflush(stdout); return 1; }
  switch (S->op) {
  case LK_SC_WALK: {
    if (first && lk_sc_busy(S->who)) { lk_sc_sub = -1; return 0; }   /* still on the way of an earlier step 'at the same time': first arrive */
    if (!first) return !lk_sc_busy(S->who);
    int x, y, n = 0; int16_t (*w)[2] = F ? F->sc : lk_sc_hp; const int max = F ? 256 : 512;
    if (F) { x = F->tx >= 0 ? F->tx : F->x; y = F->tx >= 0 ? F->ty : F->y; F->scn = F->sci = 0; F->scw = 0; F->sct = lk_sc_run; if (S->spd) F->spd = S->spd; } else { x = bus_read8(0xFF5400u) - 12; y = bus_read8(0xFF5401u) - 12; lk_sc_hst = 0; }
    for (k = 0; k < S->npt; k++) { n += lk_sc_way(x, y, S->pt[k][0], S->pt[k][1], F, w + n, max - n); x = S->pt[k][0]; y = S->pt[k][1]; }
    if (F) F->scn = n; else { lk_sc_hn = n; lk_sc_hi = 0; }
    return S->par || !n; }
  case LK_SC_FACE: { int d = S->dir; if (lk_sc_busy(S->who)) return 0;
    if (S->at >= 0) { int ax, ay, bx, by; lk_sc_pos(S->who, &ax, &ay); lk_sc_pos(S->at, &bx, &by); bx -= ax; by -= ay; d = abs(bx) >= abs(by) ? (bx > 0 ? 1 : 3) : by > 0 ? 2 : 0; }
    if (d < 0 || d > 3) return 1;
    if (F) { F->face = d; F->sct = lk_sc_run; lk_of_paint(o); } else { M68kContext sv = g_m68k; bus_write8(0xFF5404u, (uint8_t)((bus_read8(0xFF5404u) & 0x3F) | (d << 6))); g_m68k.a[5] = 0xFF5400u; func_table_jsr(0x017F0Au, 0x0248B2u); g_m68k = sv; }   /* UpdateEntityFacingAnim */
    return 1; }
  case LK_SC_SAY: if (lk_sc_anybusy()) { lk_sc_sub = 1; return 0; } if (lk_sc_sub < 5) return 0;   /* everybody has arrived and stands */
    if (S->npage) lk_of_say(S->page, S->npage); return 1;
  case LK_SC_WAIT: return S->par || lk_sc_sub > S->n;
  case LK_SC_ROOM: { int to = S->n, x = S->x + 12, y = S->y + 12; if (lk_sc_anybusy()) { lk_sc_sub = 1; return 0; }
    if (to <= 0) { to = lk_sc_bk[0]; x = lk_sc_bk[1]; y = lk_sc_bk[2]; }
    if (!lk_or_get(to) && !lk_or_find(to)) { printf("ownscene: room %d is not there: step left out\n", to); fflush(stdout); return 1; }
    { M68kContext sv = g_m68k; const uint8_t hid = bus_read8(0xFF5408u) & 1; if (S->n > 0 && (S->x < 0 || S->y < 0)) { x = lk_or_get(to)->sx + 12; y = lk_or_get(to)->sy + 12; }
      bus_write16(0xFF1204u, (uint16_t)to); bus_write16(0xFF1206u, (uint16_t)to); bus_write8(0xFF5400u, (uint8_t)x); bus_write8(0xFF5401u, (uint8_t)y); bus_write8(0xFF5402u, 8); bus_write8(0xFF5403u, 8);
      if (S->dir >= 0 && S->dir < 4) bus_write8(0xFF5404u, (uint8_t)((bus_read8(0xFF5404u) & 0x3F) | (S->dir << 6)));
      bus_write16(0xFF12DEu, 0); lk_sc_room = to; func_table_jsr(0x00620Eu, 0x0016ECu); g_m68k = sv; if (hid) lk_sc_herohide(1); }
    return 1; }
  case LK_SC_SHOW: case LK_SC_HIDE: { const int hide = S->op == LK_SC_HIDE; if (lk_sc_busy(S->who)) return 0;
    if (!F) { if (!hide && S->x >= 0) lk_sc_heroset(S->x + 12, S->y + 12); lk_sc_herohide(hide); return 1; }
    if (!F->hid) { lk_of_put(o, F, F->x, F->y, 0); if (F->tx >= 0) lk_of_put(o, F, F->tx, F->ty, 0); }
    F->tx = F->ty = -1; F->scn = F->sci = 0; F->sct = lk_sc_run; F->hid = hide;
    if (!hide) { if (S->x >= 0 && S->y >= 0 && S->x < 62 && S->y < 62) { F->x = S->x; F->y = S->y; } if (S->dir >= 0 && S->dir < 4) F->face = S->dir; F->h = F->h2 = (o->base[(F->y + 12) * 74 + F->x + 12] >> 8) & 15; F->wz = 16 * F->h; F->wf = 0; lk_of_put(o, F, F->x, F->y, 1); }
    F->wx = (F->x + 12) * 16 + 8; F->wy = (F->y + 12) * 16 + 8; lk_of_paint(o); return 1; }
  case LK_SC_SWITCH: lk_fo_swset(S->n, S->on); return 1;
  case LK_SC_MUSIC: if (S->n > 0 && S->n <= 0x2F) { M68kContext sv = g_m68k; extern int lk_musmod_roomsong(const char *path, int num); lk_musmod_roomsong(NULL, 0); bus_write8(0xFF1156u, (uint8_t)S->n); func_table_jsr(0x000852u, 0x0029E8u); g_m68k = sv; } return 1;
  }
  return 1;
}
static void lk_sc_end(const char *why) { lk_of_t *o = lk_sc_figs(); int i;
  if (o) for (i = 0; i < o->n; i++) if (o->f[i].sct == lk_sc_run) { o->f[i].hx = o->f[i].x; o->f[i].hy = o->f[i].y; }
  lk_sc_herohide(0); if ((bus_read16(0xFF12DEu) & 0xFF) == 0xFE) { bus_write16(0xFF12DEu, 0); bus_write8(0xFF0F8Eu, 0); bus_write8(0xFF113Du, 0x60); }   /* the pad is the player's again; a held button does not act at once */
  lk_sc_hn = lk_sc_hi = 0; printf("ownscene: frame %ld room %d: scene %d %s\n", platform_frame_number(), lk_or_cur(), lk_sc_num, why); fflush(stdout); lk_sc_free(); }
extern int lk_sc_force;   /* tools/patch_ownroom.py: the editor's 'Play' */
static void lk_sc_pass(void) {   /* once per game loop pass */
  int bits, w, g = 0, force = 0; const int rm = lk_or_cur();
  if (lk_or_veiling) return;   /* behind the black veil of a test start nothing is seen */
  if (lk_sc_force > 0 && lk_or_get(rm) && rm == lk_sc_stroom && lk_sc_pc < 0 && ++lk_sc_age > 12) { lk_sc_pend = lk_sc_force; lk_sc_force = 0; force = 1; }
  if (lk_sc_force <= 0) lk_sc_look(rm);
  if (lk_sc_pend) { const int n = lk_sc_pend; if (lk_sc_pc < 0 && lk_sc_load(n, force)) { lk_sc_num = n; lk_sc_run++; lk_sc_pc = 0; lk_sc_sub = 0; lk_sc_room = rm; lk_sc_bk[0] = rm; lk_sc_bk[1] = bus_read8(0xFF5400u); lk_sc_bk[2] = bus_read8(0xFF5401u); lk_sc_hn = lk_sc_hi = 0; } lk_sc_pend = 0; }
  if (lk_sc_pc < 0) return;
  if (!lk_or_get(rm)) { lk_sc_end("left (no own room)"); return; }
  w = bus_read16(0xFF12DEu); if (w && (w & 0xFF) != 0xFE) return;   /* the game itself walks him through a door */
  if (rm != lk_sc_room) { lk_sc_room = rm; lk_sc_hn = lk_sc_hi = 0; }   /* he went through a door: that way is done */
  if (bus_read8(0xFF542Du) & 0x30) { if (lk_sc_hi < lk_sc_hn || lk_sc_sub == 0) { bits = lk_sc_herogo() & 0x0F; goto pad; } }   /* in the air (the scene began in a jump): first down */
  (void)lk_sc_herogo;
  while (lk_sc_pc < lk_sc_n && g++ < 64) { if (!lk_sc_do(&lk_sc_s[lk_sc_pc])) break; lk_sc_pc++; lk_sc_sub = 0; if (lk_or_cur() != rm) break; }
  if (lk_sc_pc >= lk_sc_n && !lk_sc_anybusy()) { lk_sc_end("ends"); return; }
  bits = lk_sc_herogo();
pad: bus_write8(0xFF0F8Eu, (uint8_t)bits); bus_write16(0xFF12DEu, (uint16_t)((bits << 8) | 0xFE)); }   /* as ProcessControlScript plays it; $FE = until told otherwise */
static void lk_sc_h_loop(void) { lk_sc_o_loop(); lk_sc_pass(); }
static void lk_sc_h_setz(void) { lk_sc_scan(lk_or_cur()); lk_of_enter(lk_or_cur(), lk_sc_pc >= 0 ? lk_sc_run : 0); lk_sc_o_setz(); }
void lk_sc_install(void) {
  static int done; if (done) return; done = 1;
  lk_sc_o_loop = func_table_lookup(0x001788u); lk_sc_o_setz = func_table_lookup(0x002896u);
  if (lk_sc_o_loop && lk_sc_o_setz) { func_table_register(0x001788u, lk_sc_h_loop); func_table_register(0x002896u, lk_sc_h_setz); } else fprintf(stderr, "ownscene: game loop / room load not found\n");
}
'''
    open(p, "w").write(s)
    print("func_table.c patched:", VER)

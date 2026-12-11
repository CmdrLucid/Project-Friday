/* ---------- ROOM EDITOR page of the Mod Workshop (tab 5 'Rooms'; docs/ROOM_EDITOR_PLAN.md 'Room editor in the Mod Workshop', mock-up 2 2026-12-09):
   palette left (Gelände / Objekte / Treppen / Ausgänge / Figuren + the room list), the room as the game draws it in the middle (grid, golden cursor,
   ghost of the element), the tool side bar right (icons + labels, collapsible: Stift / Rechteck / Füllen / Radierer / Pipette, Bodenhöhe 1..4,
   Ebenen, Rückgängig / Wiederholen).  Rooms are files in <mods>/rooms/*.json (the roomkit format); the picture comes from the room composer
   (tools/ownroom_compose.c, the same code the game uses) after every change.  'Test room' (START) saves the file, the game composes it and puts
   Nigel there when the workshop closes (func_table.c lk_or_test, LK_OWNROOM v9).  Appended to modws.c by tools/patch_modws.py. ---------- */
#include "ownroom_compose.c"
#include <dirent.h>
static const char *lk_or_catpath_ws(void) {   /* the room kit catalogue: LANDSTALKER_ROOMKIT_CAT, else roomkit.cat next to the game binary */
    static char p[1024]; const char *e = getenv("LANDSTALKER_ROOMKIT_CAT"); char *b;
    if (e && *e) return e;
    b = SDL_GetBasePath(); snprintf(p, sizeof p, "%sroomkit.cat", b ? b : "./"); if (b) SDL_free(b); return p;
}
#define RE_N 62                         /* room side, cells */
#define RE_MAXP 600
typedef struct { char el[24]; int x, y; } re_place;
typedef struct { int x, y, top; char name[16]; } re_stair;
typedef struct { int x, y, dir, width, to, tx, ty; char look[16]; } re_exit;
typedef struct { int room, tpl, W, H, g; uint8_t h[RE_N][RE_N], gd[RE_N][RE_N]; int np, ns, ne; re_place p[RE_MAXP]; re_stair s[16]; re_exit e[16]; char name[48]; } re_model;
static re_model re_m, *re_undo; static int re_nundo, re_iundo, re_have;   /* undo: snapshots (re_iundo = the current one) */
static lkc_cat *re_cat; static lkr_room *re_R; static int re_dirty = 1, re_cx = 10, re_cy = 10, re_vx, re_vy, re_view = 0;
static int re_cat_sel = 1, re_item = 0, re_tool = 0, re_hsel = 1, re_coll, re_lay[4] = { 1, 1, 1, 1 }, re_rect = 0, re_rx, re_ry;   /* layers: Boden, Objekte, Figuren, Raster */
static char re_files[512][256]; static int re_froom[512]; static char re_fname[512][48]; static int re_nfiles = -1, re_fsel, re_ftop, re_tsel, re_typing; static char re_tbuf[48];
static SDL_mutex *re_mx; static lkr_room *re_newR; static volatile int re_busy, re_want; static int re_ly0, re_ly1;   /* background composing; room list rows (logical y) */ static char re_msg[160]; static uint32_t re_msgc; static int re_from_room = -1, re_from_x, re_from_y;
#define RE_NCAT 6
static const char *const re_cats[RE_NCAT] = { "Terrain", "Objects", "Stairs", "Exits", "Figures", "Grounds" };
static const int re_cord[RE_NCAT] = { 0, 5, 1, 2, 3, 4 };   /* the palette's order: Grounds (2026-12-11) right after Terrain */
static int re_catstep(int d) { int i; for (i = 0; i < RE_NCAT; i++) if (re_cord[i] == re_cat_sel) break; return re_cord[(i + d + RE_NCAT) % RE_NCAT]; }
static char re_gk[64][24]; static int re_ngk;   /* ground keys seen (model gd = 1 + index here, 0 = the set's default grass); the table only grows, so undo snapshots stay valid */
static int re_gid(const char *k) { for (int i = 0; i < re_ngk; i++) if (!strcmp(re_gk[i], k)) return i + 1; if (re_ngk >= 64) return 0; snprintf(re_gk[re_ngk], 24, "%s", k); return ++re_ngk; }
static int re_gtop, re_gy0, re_gy1;   /* first shown row of the Grounds palette (scrolls) */
static const char *const re_tools[5] = { "Pen", "Rectangle", "Fill", "Eraser", "Picker" };
static const char *const re_layers[4] = { "Ground", "Objects", "Figures", "Grid" };
static const char *re_elname(const char *n) {   /* the editor's names of the elements (user 2026-12-09: the pine is just 'Tree') */
    static const char *const t[][2] = { { "pine", "Tree" }, { "bush", "Bush" }, { "stone_pillar", "Pillar" }, { "big_tree", "Big tree" }, { "tree_house", "Warp tree" }, { "v1", "Stairs 1" }, { "v2", "Stairs 2" }, { "path_sw", "Dirt path" } };
    for (size_t i = 0; i < sizeof t / sizeof t[0]; i++) if (!strcmp(n, t[i][0])) return lk_ws_tr(t[i][1]);
    return n;
}
#define RE_HOLE (-100)   /* re_hsel: no floor */
static int re_hval(int k) { return k == RE_HOLE ? 0 : re_m.g + k; }   /* Bodenhöhe = height units above the start floor (2026-12-10, user: 'Startfläche ist Bodenhöhe 0', one unit per step, also below 0); was 1..4 = 1 / 5 / 9 / 13 */
static int re_hlevel(int h) { return h ? h - re_m.g : RE_HOLE; }
static int re_z;   /* zoom: 0 = 1:1, 1 = 1/2, 2 = 1/4 (2026-12-10, user) */
static int re_focus, re_lsel;   /* pad areas (R2): 0 = the room, 1 = the palette, 2 = the room list (re_lsel: files .., 'New room', 'End test') */
static void re_say(const char *m, uint32_t c) { snprintf(re_msg, sizeof re_msg, "%s", lk_ws_tr(m)); re_msgc = c; }

/* ---------- files ---------- */
static int re_load(const char *file); static void re_compose(void); static int re_poll(void); static int lk_re_typing(void); static void lk_re_typedone(int keep);
static void re_roomsdir(char *b, size_t n) { snprintf(b, n, "%s/rooms", lk_ws_modsdir); }
static void re_scan(void) {
    char d[600]; DIR *dd; struct dirent *de; re_nfiles = 0; re_roomsdir(d, sizeof d);
    if (!(dd = opendir(d))) return;
    while ((de = readdir(dd)) != NULL && re_nfiles < 512) { size_t L = strlen(de->d_name); if (L > 5 && !strcmp(de->d_name + L - 5, ".json")) snprintf(re_files[re_nfiles++], 256, "%s", de->d_name); }
    closedir(dd);
    for (int i = 0; i < re_nfiles; i++) for (int j = i + 1; j < re_nfiles; j++) if (strcmp(re_files[j], re_files[i]) < 0) { char t[256]; memcpy(t, re_files[i], 256); memcpy(re_files[i], re_files[j], 256); memcpy(re_files[j], t, 256); }
    for (int i = 0; i < re_nfiles; i++) { static re_model keep; keep = re_m; re_froom[i] = -1; snprintf(re_fname[i], 48, "%s", re_files[i]); if (re_load(re_files[i])) { re_froom[i] = re_m.room; snprintf(re_fname[i], 48, "%s", re_m.name); } re_m = keep; }   /* the list shows names; exit targets need the numbers */
}
static char *re_json(const re_model *m, int objects) {   /* the room file text (roomkit json; boxes = runs of one row) */
    size_t cap = 65536, n = 0; char *b = (char *)malloc(cap);
#define AP(...) do { int k_ = snprintf(b + n, cap - n, __VA_ARGS__); if (k_ < 0) k_ = 0; if (n + (size_t)k_ + 256 >= cap) { cap = cap * 2 + (size_t)k_; b = (char *)realloc(b, cap); k_ = snprintf(b + n, cap - n, __VA_ARGS__); } n += (size_t)k_; } while (0)
    AP("{\n \"about\": \"own room made in the Mod Workshop room editor\",\n \"name\": \""); for (const char *q = m->name; *q; q++) { if (*q == '"' || *q == '\\') AP("\\"); AP("%c", *q); }
    AP("\",\n \"room\": %d,\n \"template\": %d,\n \"set\": \"destel_terrace\",\n \"size\": [%d, %d],\n \"ground\": %d,\n \"boxes\": [", m->room, m->tpl, m->W, m->H, m->g);
    int first = 1;
    for (int y = 0; y < m->H; y++) for (int x = 0; x < m->W; ) { int h = m->h[x][y]; if (h == m->g || !h) { x++; continue; } int x1 = x; while (x1 + 1 < m->W && m->h[x1 + 1][y] == h) x1++;
        AP("%s[%d, %d, %d, %d, %d]", first ? "" : ", ", x, y, x1, y, h); first = 0; x = x1 + 1; }
    AP("],\n \"holes\": ["); first = 1;
    for (int y = 0; y < m->H; y++) for (int x = 0; x < m->W; ) { if (m->h[x][y]) { x++; continue; } int x1 = x; while (x1 + 1 < m->W && !m->h[x1 + 1][y]) x1++;
        AP("%s[%d, %d, %d, %d]", first ? "" : ", ", x, y, x1, y); first = 0; x = x1 + 1; }
    AP("],\n \"grounds\": ["); first = 1;   /* fill grounds (2026-12-11): runs of one row, [x0, y0, x1, y1, key] */
    for (int y = 0; y < m->H; y++) for (int x = 0; x < m->W; ) { const int gq = m->gd[x][y]; if (!gq) { x++; continue; } int x1 = x; while (x1 + 1 < m->W && m->gd[x1 + 1][y] == gq) x1++;
        AP("%s[%d, %d, %d, %d, \"%s\"]", first ? "" : ", ", x, y, x1, y, re_gk[gq - 1]); first = 0; x = x1 + 1; }
    AP("],\n \"stairs\": ["); for (int i = 0; i < m->ns; i++) AP("%s[%d, %d, %d, \"%s\"]", i ? ", " : "", m->s[i].x, m->s[i].y, m->s[i].top, m->s[i].name);
    AP("],\n \"place\": ["); if (objects) for (int i = 0; i < m->np; i++) AP("%s{\"el\": \"%s\", \"at\": [%d, %d]}", i ? ", " : "", m->p[i].el, m->p[i].x, m->p[i].y);
    AP("],\n \"exits\": ["); for (int i = 0; i < m->ne; i++) { static const char *const D[5] = { "NE", "SE", "SW", "NW", "door" };
        AP("%s{\"at\": [%d, %d], \"dir\": \"%s\", \"width\": %d, %s%s%s\"to\": %d, \"to_at\": [%d, %d]}", i ? ", " : "", m->e[i].x, m->e[i].y, D[m->e[i].dir], m->e[i].width, *m->e[i].look ? "\"look\": \"" : "", m->e[i].look, *m->e[i].look ? "\", " : "", m->e[i].to, m->e[i].tx, m->e[i].ty); }
    AP("]\n}\n");
#undef AP
    return b;
}
static int re_load(const char *file) {   /* a room file -> the model (boxes -> heights, forests -> single elements) */
    char p[900]; FILE *f; long n; char *t; lkj *j, *a, *e; re_model *m = &re_m;
    char d[600]; re_roomsdir(d, sizeof d); snprintf(p, sizeof p, "%s/%s", d, file);
    if (!(f = fopen(p, "rb"))) return 0; fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); t = (char *)calloc(1, (size_t)n + 1); if (fread(t, 1, (size_t)n, f) != (size_t)n) { fclose(f); free(t); return 0; } fclose(f);
    if (!re_mx) re_mx = SDL_CreateMutex(); SDL_LockMutex(re_mx); lkj_p = t; j = lkj_val(); SDL_UnlockMutex(re_mx); memset(m, 0, sizeof *m);   /* (the composer thread parses with the same reader) */
    a = lkj_get(j, "size"); m->W = lkj_i(a, 0, 24); m->H = lkj_i(a, 1, 24); if (m->W < 4) m->W = 4; if (m->H < 4) m->H = 4; if (m->W > RE_N) m->W = RE_N; if (m->H > RE_N) m->H = RE_N;
    e = lkj_get(j, "ground"); m->g = e && e->t == 1 ? (int)e->n : 1; e = lkj_get(j, "room"); m->room = e && e->t == 1 ? (int)e->n : 900; e = lkj_get(j, "template"); m->tpl = e && e->t == 1 ? (int)e->n : 726;
    e = lkj_get(j, "name"); snprintf(m->name, sizeof m->name, "%s", e && e->s ? e->s : file);
    for (int x = 0; x < RE_N; x++) for (int y = 0; y < RE_N; y++) m->h[x][y] = (uint8_t)m->g;
    for (e = (a = lkj_get(j, "boxes")) ? a->v : NULL; e; e = e->next) for (int y = lkj_i(e, 1, 0); y <= lkj_i(e, 3, -1); y++) for (int x = lkj_i(e, 0, 0); x <= lkj_i(e, 2, -1); x++) if (x >= 0 && y >= 0 && x < RE_N && y < RE_N) m->h[x][y] = (uint8_t)lkj_i(e, 4, m->g);
    for (e = (a = lkj_get(j, "holes")) ? a->v : NULL; e; e = e->next) for (int y = lkj_i(e, 1, 0); y <= lkj_i(e, 3, -1); y++) for (int x = lkj_i(e, 0, 0); x <= lkj_i(e, 2, -1); x++) if (x >= 0 && y >= 0 && x < RE_N && y < RE_N) m->h[x][y] = 0;   /* no floor */
    for (e = (a = lkj_get(j, "grounds")) ? a->v : NULL; e; e = e->next) { lkj *k = lkj_at(e, 4); const int gq = k && k->s ? re_gid(k->s) : 0;
        for (int y = lkj_i(e, 1, 0); y <= lkj_i(e, 3, -1); y++) for (int x = lkj_i(e, 0, 0); x <= lkj_i(e, 2, -1); x++) if (x >= 0 && y >= 0 && x < RE_N && y < RE_N) m->gd[x][y] = (uint8_t)gq; }
    for (e = (a = lkj_get(j, "stairs")) ? a->v : NULL; e && m->ns < 16; e = e->next) { re_stair *s = &m->s[m->ns++]; lkj *nm = lkj_at(e, 3); s->x = lkj_i(e, 0, 0); s->y = lkj_i(e, 1, 0); s->top = lkj_i(e, 2, 5); snprintf(s->name, sizeof s->name, "%s", nm && nm->s ? nm->s : "v1"); }
    for (e = (a = lkj_get(j, "place")) ? a->v : NULL; e && m->np < RE_MAXP; e = e->next) { re_place *q = &m->p[m->np++]; lkj *el = lkj_get(e, "el"), *at = lkj_get(e, "at"); snprintf(q->el, sizeof q->el, "%s", el && el->s ? el->s : "pine"); q->x = lkj_i(at, 0, 0); q->y = lkj_i(at, 1, 0); }
    for (e = (a = lkj_get(j, "forest")) ? a->v : NULL; e; e = e->next) { lkj *el = lkj_get(e, "el"), *rc = lkj_get(e, "rect"), *st = lkj_get(e, "step"); int s1 = st && st->t == 1 ? (int)st->n : 1;
        for (int y = lkj_i(rc, 1, 0); y <= lkj_i(rc, 3, -1); y += s1) for (int x = lkj_i(rc, 0, 0); x <= lkj_i(rc, 2, -1); x += s1) if (m->np < RE_MAXP) { re_place *q = &m->p[m->np++]; snprintf(q->el, sizeof q->el, "%s", el && el->s ? el->s : "pine"); q->x = x; q->y = y; } }
    for (e = (a = lkj_get(j, "exits")) ? a->v : NULL; e && m->ne < 16; e = e->next) { re_exit *q = &m->e[m->ne++]; lkj *at = lkj_get(e, "at"), *dd = lkj_get(e, "dir"), *w = lkj_get(e, "width"), *lk = lkj_get(e, "look"), *to = lkj_get(e, "to"), *ta = lkj_get(e, "to_at");
        q->x = lkj_i(at, 0, 0); q->y = lkj_i(at, 1, 0); q->dir = lkr_dir(dd && dd->s ? dd->s : NULL); q->width = w && w->t == 1 ? (int)w->n : 1; snprintf(q->look, sizeof q->look, "%s", lk && lk->s ? lk->s : "");
        q->to = to && to->t == 1 ? (int)to->n : 726; q->tx = lkj_i(ta, 0, 0); q->ty = lkj_i(ta, 1, 0); }
    lkj_free(j); free(t); return 1;
}
static void re_newroom(void) {
    re_model *m = &re_m;   /* new rooms get numbers from 1024 on (own rooms 816..32767, LK_OWNROOM v10) */
    if (re_nfiles < 0) re_scan();
    memset(m, 0, sizeof *m); m->room = 1024;
    for (int again = 1; again; ) { again = 0; for (int i = 0; i < re_nfiles; i++) if (re_froom[i] == m->room) { m->room++; again = 1; } }
    m->tpl = 726; m->W = 24; m->H = 24; m->g = 1; snprintf(m->name, sizeof m->name, "%s %d", lk_ws_tr("New room"), m->room);
    for (int x = 0; x < RE_N; x++) for (int y = 0; y < RE_N; y++) m->h[x][y] = 1;
}
int re_save_q(char *path, size_t pn);
static int re_save(char *path, size_t pn) {
    char d[600], fn[64]; re_roomsdir(d, sizeof d); lk_ws_mkdir(d); snprintf(fn, sizeof fn, "room_%d.json", re_m.room); snprintf(path, pn, "%s/%s", d, fn);
    char *t = re_json(&re_m, 1); FILE *f = fopen(path, "wb"); int ok = f && fwrite(t, 1, strlen(t), f) == strlen(t); if (f) fclose(f); free(t);
    if (ok && re_nfiles >= 0) { int k = -1; const char *b = strrchr(path, '/'); b = b ? b + 1 : path; for (int i = 0; i < re_nfiles; i++) if (!strcmp(re_files[i], b)) k = i; if (k < 0) re_nfiles = -1; else re_fsel = k; }
    return ok;
}
int re_save_q(char *path, size_t pn) { return re_save(path, pn); }

/* ---------- edits ---------- */
static void re_snap(void) {   /* after an edit: a new undo step */
    if (!re_undo) re_undo = (re_model *)calloc(40, sizeof *re_undo);
    if (!re_undo) return;
    if (re_iundo + 1 >= 40) { memmove(re_undo, re_undo + 1, 39 * sizeof *re_undo); re_iundo--; }
    if (re_nundo) re_iundo++; re_undo[re_iundo] = re_m; re_nundo = re_iundo + 1; re_dirty = 1;
    { char p[900]; extern int re_save_q(char *, size_t); re_save_q(p, sizeof p); }   /* every change is saved at once (<mods>/rooms/room_N.json) */
}
static void re_undo_go(int d) { int i = re_iundo + d; if (!re_undo || i < 0 || i >= re_nundo) return; re_iundo = i; re_m = re_undo[i]; re_dirty = 1; { char p[900]; extern int re_save_q(char *, size_t); re_save_q(p, sizeof p); } }
static int re_elat(int x, int y) { for (int i = re_m.np - 1; i >= 0; i--) if (re_m.p[i].x == x && re_m.p[i].y == y) return i; return -1; }
static const char *re_items(int cat, int k) {   /* palette item k of a category (NULL = past the end) */
    if (!re_cat) return NULL;
    if (cat == 0) return k == 0 ? "ground" : NULL;
    if (cat == 1) { static const char *const pref[] = { "pine", "bush", "stone_pillar", "big_tree", "tree_house" }; int n = 0;   /* the palette order of the mock-up, then any other element */
        for (size_t i = 0; i < sizeof pref / sizeof pref[0]; i++) if (lkr_elem(re_cat, pref[i])) { if (n == k) return pref[i]; n++; }
        for (int i = 0; i < re_cat->ne; i++) { int known = 0; for (size_t q = 0; q < sizeof pref / sizeof pref[0]; q++) if (!strcmp(re_cat->el[i].name, pref[q])) known = 1; if (known) continue; if (n == k) return re_cat->el[i].name; n++; }
        return NULL; }
    if (cat == 2) return k < re_cat->ns ? re_cat->st[k].name : NULL;
    if (cat == 3) return k < re_cat->nx ? re_cat->ex[k].name : NULL;
    if (cat == 5) return k < re_cat->ng ? re_cat->gr[k].key : NULL;
    return NULL;
}
static int re_target(int k, int *to, int *tx, int *ty) {   /* exit target k: 0 = back to where the workshop was opened, 1.. = the own rooms of the list (not this one) */
    if (k == 0) { if (re_from_room < 0) return 0; *to = re_from_room; *tx = re_from_x; *ty = re_from_y; return 1; }
    int n = 0; for (int i = 0; i < re_nfiles; i++) { if (re_froom[i] < 0 || re_froom[i] == re_m.room) continue;
        if (++n != k) continue;
        static re_model keep, o; keep = re_m; if (!re_load(re_files[i])) { re_m = keep; return 0; } o = re_m; re_m = keep;
        *to = o.room; *tx = o.W / 2 + 12; *ty = o.H - 3 + 12;   /* default: the front middle of the target room */
        for (int e = 0; e < o.ne; e++) if (o.e[e].to == re_m.room && o.e[e].dir < 4) { static const int D[4][2] = { {0, -1}, {1, 0}, {0, 1}, {-1, 0} }; *tx = o.e[e].x + 2 * D[o.e[e].dir][0] + 12; *ty = o.e[e].y + 2 * D[o.e[e].dir][1] + 12; break; }   /* its exit back to this room: arrive on that one's warp cell */
        return 1; }
    return 0;
}
static const char *re_target_name(int k, char *b, size_t n) {
    if (k == 0) { snprintf(b, n, "%s", lk_ws_tr("Back (where the workshop opened)")); return b; }
    int c = 0; for (int i = 0; i < re_nfiles; i++) { if (re_froom[i] < 0 || re_froom[i] == re_m.room) continue; if (++c == k) { snprintf(b, n, "%s", re_fname[i]); return b; } }
    return NULL;
}
static void re_apply(int x, int y, int erase) {   /* the tool at a cell (A / a click; erase = X / right click) */
    re_model *m = &re_m; const int cat = re_cat_sel, tool = erase ? 3 : re_tool; const char *it = re_items(cat, re_item);
    if (x < 0 || y < 0 || x >= m->W || y >= m->H) return;
    if (cat == 5) {   /* grounds (2026-12-11): pen / rectangle / fill (the connected area of the same ground) / eraser (back to the default) / picker */
        if (tool == 4) { if (m->gd[x][y]) for (int i = 0; re_items(5, i); i++) if (!strcmp(re_items(5, i), re_gk[m->gd[x][y] - 1])) re_item = i; re_tool = 0; return; }
        const int gq = tool == 3 ? 0 : (it ? re_gid(it) : -1); if (gq < 0) return;
        if (tool == 1) { if (!re_rect) { re_rect = 1; re_rx = x; re_ry = y; re_say("Rectangle: now the other corner.", WS_GOLD); return; }
            re_rect = 0; for (int yy = (re_ry < y ? re_ry : y); yy <= (re_ry > y ? re_ry : y); yy++) for (int xx = (re_rx < x ? re_rx : x); xx <= (re_rx > x ? re_rx : x); xx++) m->gd[xx][yy] = (uint8_t)gq; re_snap(); return; }
        if (tool == 2) { const int from = m->gd[x][y]; if (from == gq) return; static int st[RE_N * RE_N]; int sp = 0; st[sp++] = x * RE_N + y; m->gd[x][y] = (uint8_t)gq;
            while (sp) { int c = st[--sp], cx = c / RE_N, cy = c % RE_N; static const int D[4][2] = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} };
                for (int d = 0; d < 4; d++) { int nx = cx + D[d][0], ny = cy + D[d][1]; if (nx < 0 || ny < 0 || nx >= m->W || ny >= m->H || m->gd[nx][ny] != from || !m->h[nx][ny]) continue; m->gd[nx][ny] = (uint8_t)gq; st[sp++] = nx * RE_N + ny; } }
            re_snap(); return; }
        if (m->gd[x][y] == gq) return; m->gd[x][y] = (uint8_t)gq; re_snap(); return; }
    if (tool == 4) {   /* picker */
        int k = re_elat(x, y); if (k >= 0) { re_cat_sel = 1; for (int i = 0; re_items(1, i); i++) if (!strcmp(re_items(1, i), m->p[k].el)) re_item = i; re_tool = 0; return; }
        re_hsel = re_hlevel(m->h[x][y]); re_cat_sel = 0; re_item = 0; re_tool = 0; return; }   /* (a hole -> RE_HOLE) */
    if (cat == 0) {
        int h = tool == 3 ? m->g : re_hval(re_hsel);
        if (h > 15) { re_say("Too high: the floor goes up to 15 units.", WS_RED); return; }
        if (re_hsel != RE_HOLE && h < 1) {   /* below the lowest floor: the whole room goes up (the start floor too) */
            int mx = 0; for (int xx = 0; xx < RE_N; xx++) for (int yy = 0; yy < RE_N; yy++) if (m->h[xx][yy] > mx) mx = m->h[xx][yy];
            const int d = 1 - h; if (mx + d > 15) { re_say("Too high: the floor goes up to 15 units.", WS_RED); return; }
            for (int xx = 0; xx < RE_N; xx++) for (int yy = 0; yy < RE_N; yy++) if (m->h[xx][yy]) m->h[xx][yy] = (uint8_t)(m->h[xx][yy] + d);
            for (int i = 0; i < m->ns; i++) m->s[i].top += d;
            m->g += d; h = re_hval(re_hsel); }
        if (tool == 1) { if (!re_rect) { re_rect = 1; re_rx = x; re_ry = y; re_say("Rectangle: now the other corner.", WS_GOLD); return; }
            re_rect = 0; for (int yy = (re_ry < y ? re_ry : y); yy <= (re_ry > y ? re_ry : y); yy++) for (int xx = (re_rx < x ? re_rx : x); xx <= (re_rx > x ? re_rx : x); xx++) m->h[xx][yy] = (uint8_t)h; re_snap(); return; }
        if (tool == 2) { const int from = m->h[x][y]; if (from == h) return; static int st[RE_N * RE_N]; int sp = 0; st[sp++] = x * RE_N + y; m->h[x][y] = (uint8_t)h;
            while (sp) { int c = st[--sp], cx = c / RE_N, cy = c % RE_N; static const int D[4][2] = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} };
                for (int d = 0; d < 4; d++) { int nx = cx + D[d][0], ny = cy + D[d][1]; if (nx < 0 || ny < 0 || nx >= m->W || ny >= m->H || m->h[nx][ny] != from) continue; m->h[nx][ny] = (uint8_t)h; st[sp++] = nx * RE_N + ny; } }
            re_snap(); return; }
        if (m->h[x][y] == h) return; m->h[x][y] = (uint8_t)h; re_snap(); return; }
    if (tool == 3) {   /* eraser: element, then stair, then exit at the cell */
        int k = re_elat(x, y); if (k >= 0) { memmove(&m->p[k], &m->p[k + 1], (size_t)(m->np - k - 1) * sizeof m->p[0]); m->np--; re_snap(); return; }
        for (int i = 0; i < m->ns; i++) if (x >= m->s[i].x && x <= m->s[i].x + 1 && y >= m->s[i].y && y <= m->s[i].y + 2) { memmove(&m->s[i], &m->s[i + 1], (size_t)(m->ns - i - 1) * sizeof m->s[0]); m->ns--; re_snap(); return; }
        for (int i = 0; i < m->ne; i++) if (abs(x - m->e[i].x) <= 1 && abs(y - m->e[i].y) <= 1) { memmove(&m->e[i], &m->e[i + 1], (size_t)(m->ne - i - 1) * sizeof m->e[0]); m->ne--; re_snap(); return; }
        return; }
    if (!it) return;
    if (cat == 1) {
        if (tool == 1) { if (!re_rect) { re_rect = 1; re_rx = x; re_ry = y; re_say("Rectangle: now the other corner.", WS_GOLD); return; }
            re_rect = 0; for (int yy = (re_ry < y ? re_ry : y); yy <= (re_ry > y ? re_ry : y); yy++) for (int xx = (re_rx < x ? re_rx : x); xx <= (re_rx > x ? re_rx : x); xx++) if (re_elat(xx, yy) < 0 && m->np < RE_MAXP) { re_place *q = &m->p[m->np++]; snprintf(q->el, sizeof q->el, "%s", it); q->x = xx; q->y = yy; }
            re_snap(); return; }
        int k = re_elat(x, y); if (k >= 0 && !strcmp(m->p[k].el, it)) return;
        if (k >= 0) snprintf(m->p[k].el, sizeof m->p[k].el, "%s", it); else if (m->np < RE_MAXP) { re_place *q = &m->p[m->np++]; snprintf(q->el, sizeof q->el, "%s", it); q->x = x; q->y = y; }
        re_snap(); return; }
    if (cat == 2) {   /* stairs: the first step cell in front of a higher terrace (the cell behind it) */
        const int top = y > 0 ? m->h[x][y - 1] : 0;
        if (y < 1 || x + 1 >= m->W || y + 3 > m->H || !m->h[x][y] || top - m->h[x][y] != 4 || m->h[x + 1][y - 1] != top) { re_say("Stairs go in front of a terrace wall one floor height up (the cell behind the cursor).", WS_RED); return; }
        if (m->ns >= 16) return; re_stair *s = &m->s[m->ns++]; s->x = x; s->y = y; s->top = top; snprintf(s->name, sizeof s->name, "%s", it); re_snap(); return; }
    if (cat == 3) {   /* exits: at the room's edge; the target = the one chosen in the palette (back to where the workshop opened, or an own room) */
        int to, tx, ty; if (!re_target(re_tsel, &to, &tx, &ty)) { re_say("Choose a target for the exit first.", WS_RED); return; }
        for (int i = 0; i < m->ne; i++) if (abs(x - m->e[i].x) <= 1 && abs(y - m->e[i].y) <= 1) { m->e[i].to = to; m->e[i].tx = tx; m->e[i].ty = ty; re_snap(); re_say("Exit target changed.", WS_GREEN); return; }   /* the pen on an exit: a new target */
        int dir = y == m->H - 1 ? 2 : x == m->W - 1 ? 1 : y == 0 ? 0 : x == 0 ? 3 : -1;
        if (dir < 0) { re_say("Exits go on the edge of the room.", WS_RED); return; }
        if (!m->h[x][y]) { re_say("An exit needs floor.", WS_RED); return; }
        if (m->ne >= 16) return;
        re_exit *q = &m->e[m->ne++]; q->x = x; q->y = y; q->dir = dir; q->width = (dir == 0 || dir == 2) ? (x + 1 < m->W && m->h[x + 1][y] ? 2 : 1) : (y + 1 < m->H && m->h[x][y + 1] ? 2 : 1);
        snprintf(q->look, sizeof q->look, "%s", re_cat->ex[re_item].dir == dir ? it : ""); q->to = to; q->tx = tx; q->ty = ty; re_snap();
        re_say("Exit set.", WS_GREEN); return; }
}

/* ---------- composing + drawing ---------- */
static char re_cerr[200]; static volatile int re_cfail;
static int SDLCALL re_worker(void *arg) {   /* composes one room file text in the background (the page stays responsive; the last picture stays until the new one is there) */
    char *t = (char *)arg, err[200]; lkj *j; lkr_room *R; int room = re_m.room, tpl = re_m.tpl;
    SDL_LockMutex(re_mx); lkj_p = t; j = lkj_val(); R = lkr_compose(re_cat, j, room, tpl, err, sizeof err); lkj_free(j); SDL_UnlockMutex(re_mx); free(t);
    SDL_LockMutex(re_mx); if (re_newR) lkr_room_free(re_newR); re_newR = R; if (!R) { snprintf(re_cerr, sizeof re_cerr, "%s", err); re_cfail = 1; } re_busy = 0; SDL_UnlockMutex(re_mx);
    return 0;
}
static void re_compose(void) {
    if (!re_mx) re_mx = SDL_CreateMutex();
    if (!re_cat) { if (!(re_cat = lkc_load(lk_or_catpath_ws()))) { re_say("The room kit catalogue is missing (roomkit.cat).", WS_RED); re_dirty = 0; return; } }
    re_dirty = 0;
    if (re_busy) { re_want = 1; return; }   /* one at a time: the newest state follows when this one is done */
    re_busy = 1; re_want = 0;
    { SDL_Thread *th = SDL_CreateThread(re_worker, "roomcompose", re_json(&re_m, re_lay[1])); if (th) SDL_DetachThread(th); else re_busy = 0; }
}
static int re_poll(void) {   /* each page pass: a finished picture is taken over; 1 = draw again */
    int got = 0; if (!re_mx) return 0;
    SDL_LockMutex(re_mx);
    if (re_newR) { if (re_R) lkr_room_free(re_R); re_R = re_newR; re_newR = NULL; got = 1; }
    if (re_cfail) { re_cfail = 0; snprintf(re_msg, sizeof re_msg, "%s", re_cerr); re_msgc = WS_RED; got = 1; }
    const int idle = !re_busy; SDL_UnlockMutex(re_mx);
    if (idle && re_want) { re_want = 0; re_dirty = 1; got = 1; }
    return got;
}
static void re_blend(int x, int y, uint32_t c, int a) {   /* one logical pixel, alpha 0..255 */
    for (int j = 0; j < lk_ws_sc; j++) for (int i = 0; i < lk_ws_sc; i++) { int X = x * lk_ws_sc + i, Y = y * lk_ws_sc + j; if (X < 0 || Y < 0 || X >= lk_ws_bw || Y >= lk_ws_bh) continue;
        uint32_t *q = lk_ws_buf + (size_t)Y * lk_ws_bw + X, o = *q; uint32_t r = (((o >> 16) & 255) * (255 - a) + ((c >> 16) & 255) * a) / 255, g = (((o >> 8) & 255) * (255 - a) + ((c >> 8) & 255) * a) / 255, b = ((o & 255) * (255 - a) + (c & 255) * a) / 255;
        *q = 0xFF000000u | r << 16 | g << 8 | b; }
}
static void re_line(int x0, int y0, int x1, int y1, uint32_t c, int a, int cx0, int cy0, int cx1, int cy1) {
    int dx = abs(x1 - x0), dy = -abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1, e = dx + dy;
    for (;;) { if (x0 >= cx0 && y0 >= cy0 && x0 < cx1 && y0 < cy1) re_blend(x0, y0, c, a); if (x0 == x1 && y0 == y1) break; int e2 = 2 * e; if (e2 >= dy) { e += dy; x0 += sx; } if (e2 <= dx) { e += dx; y0 += sy; } }
}
static uint32_t re_rgb(int c9) { return 0xFF000000u | (uint32_t)((c9 & 7) * 36) << 16 | (uint32_t)(((c9 >> 3) & 7) * 36) << 8 | (uint32_t)(((c9 >> 6) & 7) * 36); }
static void re_cellpt(int x, int y, int h, int *px, int *py) { *px = 16 * (x - y); *py = 8 * (x + y) - 16 * h; }   /* BG-relative picture point of a cell corner */
static void re_diamond(int x, int y, uint32_t c, int a, int fill, int cx0, int cy0, int cx1, int cy1) {
    int h = re_m.h[x][y], p[4][2]; re_cellpt(x, y, h, &p[0][0], &p[0][1]); re_cellpt(x + 1, y, h, &p[1][0], &p[1][1]); re_cellpt(x + 1, y + 1, h, &p[2][0], &p[2][1]); re_cellpt(x, y + 1, h, &p[3][0], &p[3][1]);
    const int Z = 1 << re_z; for (int k = 0; k < 4; k++) { p[k][0] = (int)floor((double)(p[k][0] - re_vx) / Z) + cx0; p[k][1] = (int)floor((double)(p[k][1] - re_vy) / Z) + cy0; }
    if (fill) for (int yy = p[0][1]; yy <= p[2][1]; yy++) { int d = yy - p[0][1] <= (p[2][1] - p[0][1]) / 2 ? yy - p[0][1] : p[2][1] - yy; for (int xx = p[0][0] - 2 * d; xx <= p[0][0] + 2 * d; xx++) if (xx >= cx0 && yy >= cy0 && xx < cx1 && yy < cy1) re_blend(xx, yy, c, fill); }
    for (int k = 0; k < 4; k++) re_line(p[k][0], p[k][1], p[(k + 1) % 4][0], p[(k + 1) % 4][1], c, a, cx0, cy0, cx1, cy1);
}
static void re_follow(int cw, int ch) {   /* keep the cursor cell in view */
    int px, py; re_cellpt(re_cx, re_cy, re_m.h[re_cx][re_cy], &px, &py); py += 8;
    const int Z = 1 << re_z;   /* (view offsets are picture pixels; the canvas shows Z picture pixels per logical pixel) */
    if (!re_view) { re_vx = px - cw * Z / 2; re_vy = py - ch * Z / 2; re_view = 1; }
    if (px - re_vx < 40 * Z) re_vx = px - 40 * Z; if (px - re_vx > (cw - 40) * Z) re_vx = px - (cw - 40) * Z; if (py - re_vy < 50 * Z) re_vy = py - 50 * Z; if (py - re_vy > (ch - 30) * Z) re_vy = py - (ch - 30) * Z;
}
static int re_cx0, re_cy0, re_cx1, re_cy1;   /* the canvas (logical pixels) of the last drawing */
enum { REH_CAT = 1, REH_ITEM, REH_TOOL, REH_H, REH_LAY, REH_UNDO, REH_REDO, REH_COLL, REH_FILE, REH_NEW, REH_TGT, REH_NAME, REH_END };
extern int lk_or_testing(void), lk_or_end_test(void);   /* func_table.c (LK_OWNROOM v14): Nigel is in a test room / back to where the test started */
#define WSH_RE 60
static void re_icon(int x, int y, const char *name, int dim) {   /* 12 x 12 pixel icons (own drawings, mock-up 2) */
    static const struct { const char *n; const char *r[12]; } I[] = {
     { "Pen", { "..........##", ".........#gg", "........#ggo", ".......#ggo#", "......#ggo#.", ".....#ggo#..", "....#ggo#...", "...#ggo#....", "..#wwo#.....", "..#ww#......", "..##........", "............" } },
     { "Rectangle", { "............", ".##########.", ".#........#.", ".#........#.", ".#........#.", ".#........#.", ".#........#.", ".#........#.", ".#........#.", ".##########.", "............", "............" } },
     { "Fill", { "....#.......", "...#o#......", "..#ooo#.....", ".#ooooo#....", "#ooooooo#...", ".#ooooo#g...", "..#ooo#.gg..", "...#o#..ggg.", "....#...ggg.", "........ggg.", ".........g..", "............" } },
     { "Eraser", { "............", "......####..", ".....#wwww#.", "....#wwww#..", "...#wwww#...", "..#gggg#....", ".#gggg#.....", ".#ggg#......", "..###.......", "............", "..########..", "............" } },
     { "Picker", { "........###.", ".......#ggg#", "......##ggg#", ".....#o##g#.", "....#oo#.#..", "...#oo#.....", "..#oo#......", ".#oo#.......", ".#o#........", "#.#.........", "............", "............" } },
     { "Undo", { "............", "...#........", "..##........", ".#g######...", "#ggggggggg#.", ".#g######g#.", "..##.....#g#", "...#.....#g#", ".........#g#", "....######g#", "....#ggggg#.", "....#####..." } },
     { "Redo", { "............", "........#...", "........##..", "...######g#.", ".#ggggggggg#", ".#g######g#.", "#g#.....##..", "#g#.....#...", "#g#.........", "#g######....", ".#ggggg#....", "..#####....." } },
     { "Collapse", { "............", "............", "...#....#...", "..##...##...", ".#g#..#g#...", "#gg#.#gg#...", ".#g#..#g#...", "..##...##...", "...#....#...", "............", "............", "............" } },
     { "Expand", { "............", "............", "...#....#...", "...##...##..", "...#g#..#g#.", "...#gg#.#gg#", "...#g#..#g#.", "...##...##..", "...#....#...", "............", "............", "............" } },
     { "Ground", { "............", ".....##.....", "...##oo##...", ".##oooooo##.", "#oooooooooo#", ".##oooooo##.", "...##oo##...", ".....##.....", "............", "............", "............", "............" } },
     { "Objects", { ".....##.....", "....#oo#....", "...#oooo#...", "..#oooooo#..", "...#oooo#...", "..#oooooo#..", ".#oooooooo#.", "..########..", ".....gg.....", ".....gg.....", "............", "............" } },
     { "Figures", { "....####....", "...#gggg#...", "...#wwww#...", "....#ww#....", "...#oooo#...", "..#oooooo#..", "..#.oooo.#..", "....#oo#....", "....#..#....", "...##..##...", "............", "............" } },
     { "Grid", { "#...#...#...", ".#.#.#.#.#..", "..#...#...#.", ".#.#.#.#.#..", "#...#...#...", ".#.#.#.#.#..", "..#...#...#.", ".#.#.#.#.#..", "#...#...#...", "............", "............", "............" } } };
    for (size_t k = 0; k < sizeof I / sizeof I[0]; k++) if (!strcmp(I[k].n, name)) {
        for (int j = 0; j < 12; j++) for (int i = 0; i < 12; i++) { char ch = I[k].r[j][i]; uint32_t c;
            if (ch == '#') c = 0xFF261254u; else if (ch == 'o') c = WS_GREY; else if (ch == 'g') c = WS_GOLD; else if (ch == 'w') c = WS_WHITE; else continue;
            if (dim && ch != '#') c = 0xFF000000u | (((c >> 16) & 255) * 3 / 4) << 16 | (((c >> 8) & 255) * 3 / 4) << 8 | ((c & 255) * 3 / 4);
            ws_rect(x + i, y + j, 1, 1, c); }
        return; }
}
static void re_thumb(int x, int y, int w, int h, const char *name, int cat) {   /* an element / stair / exit look picture fitted into a palette cell */
    if (cat == 1) { const lkc_elem *e = lkr_elem(re_cat, name); if (!e) return; int s = 1; while (e->w / s > w || e->h / s > h) s++;
        int ox = x + (w - e->w / s) / 2, oy = y + h - e->h / s;
        for (int j = 0; j < e->h / s; j++) for (int i = 0; i < e->w / s; i++) { uint16_t c = e->pix[(j * s) * e->w + i * s]; if (c != 0xFFFF) ws_rect(ox + i, oy + j, 1, 1, re_rgb(c)); } return; }
    if (cat == 5) { const int gi = lkr_ground(re_cat, name); if (gi < 0) return; const lkc_ground *G = &re_cat->gr[gi];   /* the pattern tiled 1:1 */
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { const uint16_t *b = lkc_block(re_cat, G->blk[((j / 16) % G->py) * G->px + (i / 16) % G->px]); if (b) ws_rect(x + i, y + j, 1, 1, re_rgb(b[(j % 16) * 16 + i % 16])); } return; }
    if (cat == 2) { const lkc_stair *st = lkr_stair(re_cat, name); if (!st || !st->n) return; int mnx = 1 << 30, mny = 1 << 30, mxx = -(1 << 30), mxy = -(1 << 30);
        for (int k = 0; k < st->n; k++) { if (st->px[k][0] < mnx) mnx = st->px[k][0]; if (st->px[k][1] < mny) mny = st->px[k][1]; if (st->px[k][0] > mxx) mxx = st->px[k][0]; if (st->px[k][1] > mxy) mxy = st->px[k][1]; }
        int s = 1; while ((mxx - mnx + 1) / s > w || (mxy - mny + 1) / s > h) s++;
        for (int k = 0; k < st->n; k++) if ((st->px[k][0] - mnx) % s == 0 && (st->px[k][1] - mny) % s == 0) ws_rect(x + (w - (mxx - mnx) / s) / 2 + (st->px[k][0] - mnx) / s, y + (h - (mxy - mny) / s) / 2 + (st->px[k][1] - mny) / s, 1, 1, re_rgb(st->col[k])); return; }
    if (cat == 3) { const lkc_exit *L = lkr_look(re_cat, name); if (!L) return;   /* the source's blocks around the door cell, 2 x 3 cells */
        const uint16_t *b; for (int Y = 0; Y < L->N; Y++) for (int X = 0; X < L->N; X++) { int gx = 16 * (X - Y), gy = 8 * (X + Y); (void)gx; (void)gy; }
        int cx = x + w / 2, cy = y + 4;
        for (int dY = 6; dY <= 12; dY++) for (int dX = 6; dX <= 12; dX++) { b = lkc_block(re_cat, L->blk[dY * L->N + dX]); if (!b) continue; int bx = cx + 8 * (dX - dY) - 4, by = cy + 4 * (dX + dY - 12);
            for (int v = 0; v < 16; v += 2) for (int u = 0; u < 16; u += 2) if (b[v * 16 + u] && bx + u / 2 >= x && bx + u / 2 < x + w && by + v / 2 >= y && by + v / 2 < y + h) ws_rect(bx + u / 2, by + v / 2, 1, 1, re_rgb(b[v * 16 + u])); } }
}
static void lk_re_page(void) {
    const int LW = lk_ws_LW, LH = lk_ws_LH, PW = 168, TW = re_coll ? 24 : 104;
    if (re_nfiles < 0) re_scan();
    { static int once; const char *e = once ? NULL : getenv("LANDSTALKER_REPAD"); once = 1;   /* test aid: 'zoom,area,listrow,height[,kind]' set once for pictures (e.g. 1,2,1,3) */
      if (e) { int z = 0, f = 0, l = 0, h = 1, c = -1; if (sscanf(e, "%d,%d,%d,%d,%d", &z, &f, &l, &h, &c) >= 1) { re_z = z; re_focus = f; re_lsel = l; re_hsel = h; if (c >= 0 && c < RE_NCAT) re_cat_sel = c; } } }   /* (5th: palette kind) */
    if (!re_have) { if (re_nfiles > 0 && re_load(re_files[re_fsel < re_nfiles ? re_fsel : 0])) re_have = 1; else { re_newroom(); re_have = 1; } re_nundo = 0; re_iundo = 0; re_snap(); re_view = 0; }
    if (re_dirty) re_compose();
    re_poll(); if (!re_R && re_busy) { Uint32 t0 = SDL_GetTicks(); while (re_busy && SDL_GetTicks() - t0 < 3000) SDL_Delay(5); re_poll(); }   /* the first picture of a room: wait for it (later changes show when ready) */
    if (re_cx >= re_m.W) re_cx = re_m.W - 1; if (re_cy >= re_m.H) re_cy = re_m.H - 1;
    /* left: palette */
    ws_box(6, 29, PW, LH - 26, WS_PUR); int y = 34;
    for (int o = 0; o < RE_NCAT; o++) { const int i = re_cord[o]; if (i == re_cat_sel) ws_rect(10, y - 1, PW - 14, 13, WS_HI); ws_text(14, y, lk_ws_tr(re_cats[i]), i == re_cat_sel ? WS_WHITE : WS_GREY, 0); ws_hit(10, y - 1, PW - 4, y + 11, WSH_RE, REH_CAT * 100 + i, NULL); y += 14; }
    ws_rect(10, y + 1, PW - 14, 1, WS_HI); y += 5;
    { const int cw = 76, chh = 52; const int ystop = LH - 26 - 66;
        if (re_cat_sel == 0) { ws_text(14, y + 2, lk_ws_tr("Paint the floor height with the tools on the right."), WS_GREY, PW - 20); ws_text(14, y + 16, lk_ws_tr("'Hole' = no floor there."), WS_GREY, PW - 20); }
        else if (re_cat_sel == 3) {   /* exit looks (one row), then the target list */
            for (int k = 0; re_items(3, k) && k < 2; k++) { const int cx = 12 + k * (cw + 4), cy = y; ws_rect(cx, cy, cw, chh, WS_DARK);
                if (k == re_item) { ws_rect(cx, cy, cw, 1, WS_GOLD); ws_rect(cx, cy + chh - 1, cw, 1, WS_GOLD); ws_rect(cx, cy, 1, chh, WS_GOLD); ws_rect(cx + cw - 1, cy, 1, chh, WS_GOLD); }
                re_thumb(cx + 3, cy + 2, cw - 6, chh - 17, re_items(3, k), 3); const char *t = re_elname(re_items(3, k)); ws_text(cx + (cw - ws_tw(t)) / 2, cy + chh - 13, t, k == re_item ? WS_WHITE : WS_GREY, cw - 2);
                ws_hit(cx, cy, cx + cw, cy + chh, WSH_RE, REH_ITEM * 100 + k, NULL); }
            int ty = y + chh + 6; ws_text(14, ty, lk_ws_tr("Target"), WS_GOLD, 0); ty += 14;
            char nb[64]; for (int k = 0; k < 40 && re_target_name(k, nb, sizeof nb) && ty + 12 < ystop; k++) { if (k == re_tsel) ws_rect(10, ty - 1, PW - 14, 13, WS_HI);
                ws_text(14, ty, nb, k == re_tsel ? WS_WHITE : WS_GREY, PW - 20); ws_hit(10, ty - 1, PW - 4, ty + 11, WSH_RE, REH_TGT * 100 + k, NULL); ty += 13; } }
        else if (re_cat_sel == 4) { ws_text(14, y + 2, lk_ws_tr("Figures come later."), WS_GREY, PW - 20); }
        else if (re_cat_sel == 5) {   /* grounds: 4 tiles per row, the chosen one's name above, scrolls with the choice / the wheel */
            const int gw = 33, gh = 24, gx = 4, gy = 3; int n = 0; while (re_items(5, n)) n++;
            const char *nm = re_item < n ? lk_ws_tr(re_cat->gr[re_item].label) : ""; ws_text(14, y + 1, nm, WS_GOLD, PW - 20); y += 15;
            const int vis = (ystop - y) / (gh + gy) < 1 ? 1 : (ystop - y) / (gh + gy), rows = (n + 3) / 4, sel = re_item / 4;
            if (sel < re_gtop) re_gtop = sel; if (sel >= re_gtop + vis) re_gtop = sel - vis + 1; if (re_gtop > rows - vis) re_gtop = rows - vis; if (re_gtop < 0) re_gtop = 0;
            for (int k = re_gtop * 4; k < n && k < (re_gtop + vis) * 4; k++) { const int cx = 12 + (k % 4) * (gw + gx), cy = y + (k / 4 - re_gtop) * (gh + gy);
                re_thumb(cx, cy, gw, gh, re_items(5, k), 5);
                if (k == re_item) { ws_rect(cx - 1, cy - 1, gw + 2, 1, WS_GOLD); ws_rect(cx - 1, cy + gh, gw + 2, 1, WS_GOLD); ws_rect(cx - 1, cy - 1, 1, gh + 2, WS_GOLD); ws_rect(cx + gw, cy - 1, 1, gh + 2, WS_GOLD); }
                ws_hit(cx, cy, cx + gw, cy + gh, WSH_RE, REH_ITEM * 100 + k, NULL); }
            if (rows > vis) { char t[16]; snprintf(t, sizeof t, "%d/%d", re_gtop + 1, rows - vis + 1); ws_text(PW - 6 - ws_tw(t), y - 15, t, WS_DIMG, 0); }
            re_gy0 = y; re_gy1 = y + vis * (gh + gy); }
        else for (int k = 0; re_items(re_cat_sel, k); k++) { const int cx = 12 + (k % 2) * (cw + 4), cy = y + (k / 2) * (chh + 4); if (cy + chh > ystop) break;
            ws_rect(cx, cy, cw, chh, WS_DARK); if (k == re_item) { ws_rect(cx, cy, cw, 1, WS_GOLD); ws_rect(cx, cy + chh - 1, cw, 1, WS_GOLD); ws_rect(cx, cy, 1, chh, WS_GOLD); ws_rect(cx + cw - 1, cy, 1, chh, WS_GOLD); }
            re_thumb(cx + 3, cy + 2, cw - 6, chh - 17, re_items(re_cat_sel, k), re_cat_sel);
            const char *t = re_elname(re_items(re_cat_sel, k)); ws_text(cx + (cw - ws_tw(t)) / 2, cy + chh - 13, t, k == re_item ? WS_WHITE : WS_GREY, cw - 2);
            ws_hit(cx, cy, cx + cw, cy + chh, WSH_RE, REH_ITEM * 100 + k, NULL); } }
    { int yy = LH - 26 - 76; const int rows = 3; ws_rect(10, yy, PW - 14, 1, WS_HI); ws_text(14, yy + 3, lk_ws_tr("Rooms"), WS_GOLD, 0); yy += 17; re_ly0 = yy;   /* the room list: 3 rows, wheel / arrows scroll */
        if (re_ftop > re_nfiles - rows) re_ftop = re_nfiles - rows; if (re_ftop < 0) re_ftop = 0;
        for (int i = re_ftop; i < re_nfiles && i < re_ftop + rows; i++) { int on = re_have && re_froom[i] == re_m.room; char t[64]; snprintf(t, sizeof t, "%d  %s", re_froom[i], re_fname[i]);
            if (on) ws_rect(10, yy - 1, PW - 14, 13, WS_HI); ws_text(14, yy, t, on ? WS_WHITE : WS_GREY, PW - 30); ws_hit(10, yy - 1, PW - 4, yy + 11, WSH_RE, REH_FILE * 1000 + i, NULL); yy += 13; }
        if (re_nfiles > rows) { char t[16]; snprintf(t, sizeof t, "%d/%d", re_ftop + 1, re_nfiles); ws_text(PW - 6 - ws_tw(t), re_ly0 - 14, t, WS_DIMG, 0); }
        re_ly1 = yy; yy = re_ly0 + rows * 13;
        { const int xn = ws_text(14, yy, lk_ws_tr("New room ..."), WS_GREEN, 0); ws_hit(10, yy - 1, xn + 4, yy + 11, WSH_RE, REH_NEW * 100, NULL);
          int xe = PW; if (lk_or_testing()) { const char *et = lk_ws_tr("End test"); xe = PW - 8 - ws_tw(et);   /* 2026-12-09 (user): out of the test room, back to where the test started */
              if (xe > xn + 6) { ws_text(xe, yy, et, WS_GOLD, 0); ws_hit(xe - 4, yy - 1, PW - 4, yy + 11, WSH_RE, REH_END * 100, NULL); } }
          if (re_focus == 2) {   /* the pad's choice in the room list (2026-12-10) */
              int fx0 = 10, fx1 = PW - 5, fy = -1;
              if (re_lsel < re_nfiles) { if (re_lsel >= re_ftop && re_lsel < re_ftop + rows) fy = re_ly0 + (re_lsel - re_ftop) * 13 - 1; }
              else if (re_lsel == re_nfiles) { fy = yy - 1; fx1 = xn + 3; } else { fy = yy - 1; fx0 = xe - 4; }
              if (fy >= 0) { ws_rect(fx0, fy, fx1 - fx0, 1, WS_GOLD); ws_rect(fx0, fy + 12, fx1 - fx0, 1, WS_GOLD); ws_rect(fx0, fy, 1, 13, WS_GOLD); ws_rect(fx1 - 1, fy, 1, 13, WS_GOLD); } } } }
    if (re_focus == 1) { const int fy1 = LH - 26 - 78; ws_rect(8, 31, PW - 10, 1, WS_GOLD); ws_rect(8, fy1, PW - 10, 1, WS_GOLD); ws_rect(8, 31, 1, fy1 - 31, WS_GOLD); ws_rect(PW - 3, 31, 1, fy1 - 31, WS_GOLD); }   /* the palette is the pad's area */
    /* middle: the room */
    const int cx0 = PW + 4, cy0 = 29, cx1 = LW - 7 - TW - 3, cy1 = LH - 26; ws_box(cx0, cy0, cx1, cy1, WS_DARK);
    re_cx0 = cx0 + 3; re_cy0 = cy0 + 3; re_cx1 = cx1 - 3; re_cy1 = cy1 - 3; const int cw = re_cx1 - re_cx0, ch = re_cy1 - re_cy0;
    re_follow(cw, ch);
    if (re_R) { const int ox = re_R->U0 - 1184, oy = re_R->V0 - 192;
        const int Z = 1 << re_z; for (int j = 0; j < ch; j++) for (int i = 0; i < cw; i++) { int px = re_vx + i * Z - ox, py = re_vy + j * Z - oy; uint32_t c = 0xFF101010u;
            if (px >= 0 && py >= 0 && px < re_R->W && py < re_R->H) { int k = py * re_R->W + px; if (!(re_R->pic[k] == 0 && re_R->z16[k] == -32768)) c = re_rgb(re_R->pic[k]); }
            if (!re_lay[0] && px >= 0 && py >= 0 && px < re_R->W && py < re_R->H && re_R->z16[py * re_R->W + px] != -32768) c = 0xFF1C1430u;
            ws_rect(re_cx0 + i, re_cy0 + j, 1, 1, c); } }
    if (re_lay[3]) for (int yy = 0; yy < re_m.H; yy++) for (int xx = 0; xx < re_m.W; xx++) if (re_m.h[xx][yy]) re_diamond(xx, yy, 0xFFFFFFFFu, 60, 0, re_cx0, re_cy0, re_cx1, re_cy1);
    if (re_rect) { for (int yy = (re_ry < re_cy ? re_ry : re_cy); yy <= (re_ry > re_cy ? re_ry : re_cy); yy++) for (int xx = (re_rx < re_cx ? re_rx : re_cx); xx <= (re_rx > re_cx ? re_rx : re_cx); xx++) re_diamond(xx, yy, WS_GOLD, 140, 40, re_cx0, re_cy0, re_cx1, re_cy1); }
    /* ghost of the element at the cursor */
    if (re_cat_sel == 1 && re_tool == 0 && re_items(1, re_item)) { const lkc_elem *e = lkr_elem(re_cat, re_items(1, re_item)); if (e) { int h = re_m.h[re_cx][re_cy], shx = 16 * (re_cx - re_cy), shy = 8 * (re_cx + re_cy) - 16 * h;
            const int Z = 1 << re_z; for (int j = 0; j < e->h; j += Z) for (int i = 0; i < e->w; i += Z) { uint16_t c = e->pix[j * e->w + i]; if (c == 0xFFFF) continue; int X = (int)floor((double)(e->rx + i + shx - re_vx) / Z) + re_cx0, Y = (int)floor((double)(e->ry + j + shy - re_vy) / Z) + re_cy0; if (X >= re_cx0 && Y >= re_cy0 && X < re_cx1 && Y < re_cy1) re_blend(X, Y, re_rgb(c), 150); } } }
    re_diamond(re_cx, re_cy, WS_GOLD, 255, 60, re_cx0, re_cy0, re_cx1, re_cy1);
    { char t[160]; if (re_m.h[re_cx][re_cy]) snprintf(t, sizeof t, "%s %d,%d  %s %d", lk_ws_tr("Cell"), re_cx, re_cy, lk_ws_tr("Floor height"), re_hlevel(re_m.h[re_cx][re_cy])); else snprintf(t, sizeof t, "%s %d,%d  %s", lk_ws_tr("Cell"), re_cx, re_cy, lk_ws_tr("Hole"));
      if (re_m.gd[re_cx][re_cy] && re_cat) { const int gi = lkr_ground(re_cat, re_gk[re_m.gd[re_cx][re_cy] - 1]); if (gi >= 0) { int n = (int)strlen(t); snprintf(t + n, sizeof t - n, "  %s", lk_ws_tr(re_cat->gr[gi].label)); } }   /* the cell's ground */
      for (int i = 0; i < re_m.ne; i++) if (abs(re_cx - re_m.e[i].x) <= 1 && abs(re_cy - re_m.e[i].y) <= 1) { int n = (int)strlen(t); const char *tn = lk_ws_tr("back"); for (int f = 0; f < re_nfiles; f++) if (re_froom[f] == re_m.e[i].to) tn = re_fname[f]; snprintf(t + n, sizeof t - n, "  -> %s", re_m.e[i].to == re_from_room ? lk_ws_tr("back") : tn); break; } int w = ws_tw(t); ws_rect(re_cx1 - w - 8, re_cy1 - 14, w + 8, 14, WS_DARK); ws_text(re_cx1 - w - 4, re_cy1 - 13, t, WS_GREY, 0); }
    if (re_msg[0]) { const int tw = ws_tw(re_msg), two = tw > cw - 8;   /* a long message wraps to two lines (2026-12-09: it was cut off and the user missed the hint) */
        const int nl = two ? (tw / (cw - 24) + 1 > 3 ? 3 : tw / (cw - 24) + 1) : 1;   /* (estimate: word wrap may need a little more than the plain width) */
        ws_rect(re_cx0, re_cy0, (two ? cw - 8 : tw) + 8, 14 * nl + 1, WS_DARK); ws_wrap(re_cx0 + 4, re_cy0 + 1, cw - 8, nl, re_msg, re_msgc); }
    if (!re_msg[0] || ws_tw(re_msg) <= cw - 8) { /* the room's name, top right of the picture (2026-12-09: it sat in the tab bar and covered the tabs 'Rooms' / R1); a click on it = rename */
      const char *nm = re_typing ? re_tbuf : re_m.name; const int w = ws_tw(nm) + (re_typing ? 6 : 0), x = re_cx1 - 4 - w, mw = re_msg[0] ? ws_tw(re_msg) + 12 : 0;
      if (re_typing || re_cx0 + mw < x - 4) { ws_rect(x - 4, re_cy0, w + 8, 14, WS_DARK); if (re_typing) ws_rect(x - 3, re_cy0 + 13, w + 6, 1, WS_GOLD);
          const int xe = ws_text(x, re_cy0 + 1, nm, re_typing ? WS_WHITE : WS_GOLD, 0); if (re_typing && (SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, re_cy0, 1, 12, WS_GOLD);
          ws_hit(x - 4, re_cy0, re_cx1, re_cy0 + 14, WSH_RE, REH_NAME * 100, NULL); } }
    /* right: tool side bar */
    const int tx0 = LW - 7 - TW, tx1 = LW - 7; ws_box(tx0, 29, tx1, LH - 26, WS_PUR); y = 34;
    if (!re_coll) ws_text(tx0 + 6, y, lk_ws_tr("Tool"), WS_GOLD, 0);
    re_icon(tx1 - 16, y + 1, re_coll ? "Expand" : "Collapse", 0); ws_hit(tx1 - 18, y - 1, tx1 - 2, y + 13, WSH_RE, REH_COLL * 100, NULL); y += 16;
    for (int i = 0; i < 5; i++) { if (i == re_tool) ws_rect(tx0 + 4, y - 1, tx1 - tx0 - 8, 13, WS_HI); re_icon(tx0 + 7, y, re_tools[i], i != re_tool); if (!re_coll) ws_text(tx0 + 23, y, lk_ws_tr(re_tools[i]), i == re_tool ? WS_WHITE : WS_GREY, 0);
        ws_hit(tx0 + 3, y - 1, tx1 - 3, y + 12, WSH_RE, REH_TOOL * 100 + i, NULL); y += 15; }
    ws_rect(tx0 + 4, y + 1, tx1 - tx0 - 8, 1, WS_HI); y += 6;
    if (!re_coll) { ws_text(tx0 + 6, y, lk_ws_tr("Floor height"), WS_GOLD, 0); y += 15;
        { const int bx = tx0 + 8, ho = re_hsel == RE_HOLE; char t[8]; if (ho) snprintf(t, sizeof t, "-"); else snprintf(t, sizeof t, "%d", re_hsel);   /* [-] level [+] (2026-12-10: units above the start floor) */
          ws_rect(bx, y, 17, 14, WS_DARK); ws_text(bx + 6, y + 1, "-", WS_WHITE, 0); ws_hit(bx, y, bx + 16, y + 13, WSH_RE, REH_H * 100 + 1, NULL);
          ws_rect(bx + 20, y, 36, 14, WS_DARK); if (!ho) { ws_rect(bx + 20, y, 36, 1, WS_GOLD); ws_rect(bx + 20, y + 13, 36, 1, WS_GOLD); ws_rect(bx + 20, y, 1, 14, WS_GOLD); ws_rect(bx + 55, y, 1, 14, WS_GOLD); }
          ws_text(bx + 20 + (36 - ws_tw(t)) / 2, y + 1, t, ho ? WS_GREY : WS_GOLD, 0);
          ws_rect(bx + 59, y, 17, 14, WS_DARK); ws_text(bx + 64, y + 1, "+", WS_WHITE, 0); ws_hit(bx + 59, y, bx + 75, y + 13, WSH_RE, REH_H * 100 + 2, NULL);
          const int w = ws_tw(lk_ws_tr("Hole")) + 8; ws_rect(bx, y + 17, w, 14, WS_DARK); if (ho) { ws_rect(bx, y + 17, w, 1, WS_GOLD); ws_rect(bx, y + 30, w, 1, WS_GOLD); ws_rect(bx, y + 17, 1, 14, WS_GOLD); ws_rect(bx + w - 1, y + 17, 1, 14, WS_GOLD); }
          ws_text(bx + 4, y + 18, lk_ws_tr("Hole"), ho ? WS_GOLD : WS_GREY, 0); ws_hit(bx, y + 17, bx + w, y + 30, WSH_RE, REH_H * 100, NULL); y += 38; } }
    else { char t[8]; if (re_hsel == RE_HOLE) snprintf(t, sizeof t, "-"); else snprintf(t, sizeof t, "%d", re_hsel); ws_rect(tx0 + 4, y, tx1 - tx0 - 8, 14, WS_DARK); ws_text(tx0 + 9, y + 1, t, WS_GOLD, 0); ws_hit(tx0 + 3, y, tx1 - 3, y + 13, WSH_RE, REH_H * 100 + 2, NULL); y += 20; }
    ws_rect(tx0 + 4, y, tx1 - tx0 - 8, 1, WS_HI); y += 5;
    if (!re_coll) { ws_text(tx0 + 6, y, lk_ws_tr("Layers"), WS_GOLD, 0); y += 15; }
    for (int i = 0; i < 4; i++) { re_icon(tx0 + 7, y + 1, re_layers[i], !re_lay[i]); if (!re_lay[i]) for (int k = 0; k < 12; k++) ws_rect(tx0 + 7 + k, y + 12 - k, 1, 1, WS_RED);
        if (!re_coll) ws_text(tx0 + 23, y, lk_ws_tr(re_layers[i]), re_lay[i] ? WS_WHITE : WS_GREY, 0); ws_hit(tx0 + 3, y - 1, tx1 - 3, y + 12, WSH_RE, REH_LAY * 100 + i, NULL); y += 14; }
    ws_rect(tx0 + 4, y + 2, tx1 - tx0 - 8, 1, WS_HI); y += 7;
    re_icon(tx0 + 7, y, "Undo", re_iundo <= 0); if (!re_coll) ws_text(tx0 + 23, y, lk_ws_tr("Undo"), re_iundo > 0 ? WS_WHITE : WS_GREY, 0); ws_hit(tx0 + 3, y - 1, tx1 - 3, y + 12, WSH_RE, REH_UNDO * 100, NULL); y += 15;
    re_icon(tx0 + 7, y, "Redo", re_iundo + 1 >= re_nundo); if (!re_coll) ws_text(tx0 + 23, y, lk_ws_tr("Redo"), re_iundo + 1 < re_nundo ? WS_WHITE : WS_GREY, 0); ws_hit(tx0 + 3, y - 1, tx1 - 3, y + 12, WSH_RE, REH_REDO * 100, NULL);
    { static const char *const keys[] = { "A", "Set", "X", "Erase", "Y", "Tool", "L2", "Height / zoom", "R2", "Area", "B", "Back", NULL };   /* L2 / R2: 2026-12-10 */
      static const char *const fkeys[] = { "A", "Choose", "R2", "Area", "B", "Back", NULL };
      static const char *const kkeys[] = { "A", "Set", "X", "Erase", "Y", "Tool", "+/-", "Height", "B", "Back", NULL };
      const char *const *ks = lk_input_kb() ? kkeys : re_focus ? fkeys : keys; const char *rt = lk_ws_tr("START  Test room"); static char rk[120];   /* GitHub #35: the keyboard key F5 instead of START for keyboard players */
      if (lk_input_kb() && !strncmp(rt, "START", 5)) { snprintf(rk, sizeof rk, "F5%s", rt + 5); rt = rk; }
      lk_ws_footer(ks, rt); }
}
static void re_hstep(int d) { if (re_hsel == RE_HOLE) re_hsel = 0; else re_hsel += d; if (re_hsel < -14) re_hsel = -14; if (re_hsel > 14) re_hsel = 14; }   /* the floor height one unit up / down */
static void re_zoom(int d) { const int z = re_z + d; if (z < 0 || z > 2) return; re_z = z; re_view = 0; }   /* d > 0 = out; the view centres on the cursor again */
static int re_hit(int code) {   /* a click on a palette / side bar entry */
    if (code >= REH_FILE * 1000 && code < REH_FILE * 1000 + 1000) { int i = code - REH_FILE * 1000; if (i < re_nfiles && re_load(re_files[i])) { re_fsel = i; re_nundo = 0; re_iundo = 0; re_snap(); re_view = 0; re_tsel = 0; } return 1; }   /* (a room of the list: up to 999) */
    const int kind = code / 100, arg = code % 100;
    switch (kind) {
    case REH_CAT: re_cat_sel = arg; re_item = 0; re_rect = 0; return 1;
    case REH_ITEM: re_item = arg; if (re_tool == 3 || re_tool == 4) re_tool = 0; return 1;
    case REH_TOOL: re_tool = arg; re_rect = 0; return 1;
    case REH_H: if (arg == 0) re_hsel = RE_HOLE; else re_hstep(arg == 1 ? -1 : 1); if (re_cat_sel != 0) { re_cat_sel = 0; re_item = 0; } return 1;   /* 0 = hole, 1 = lower, 2 = higher */
    case REH_LAY: re_lay[arg] = !re_lay[arg]; if (arg == 1) re_dirty = 1; return 1;
    case REH_UNDO: re_undo_go(-1); return 1;
    case REH_REDO: re_undo_go(1); return 1;
    case REH_COLL: re_coll = !re_coll; return 1;
    case REH_TGT: re_tsel = arg; return 1;
    case REH_NAME: re_typing = 1; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_m.name); SDL_StartTextInput(); return 1;
    case REH_END: return lk_or_end_test() ? -1 : 1;   /* -1 = the workshop closes, Nigel goes back */
    case REH_NEW: re_newroom(); re_nundo = 0; re_iundo = 0; re_snap(); re_view = 0; re_fsel = -1; re_tsel = 0; return 1;
    }
    return 0;
}
static int re_test(void) {   /* START: save, compose in the game; 1 = the workshop closes and Nigel goes there (2026-12-09, user: START showed only 'Saved',
                               one had to close the workshop AND the Start menu by hand; now the workshop closes itself and func_table.c lk_or_autoback closes the menu) */
    char p[900]; extern int lk_or_test(const char *json);
    if (!re_save(p, sizeof p)) { re_say("Could not save!", WS_RED); return 0; }
    { const int rc = lk_or_test(p);
      if (rc == -2) { re_say("Saved. Load a game first to test the room.", WS_GOLD); return 0; }   /* file select: no game running yet */
      if (rc < 0) { re_say("The room could not be built (see the console).", WS_RED); return 0; } }
    return 1;
}
static int lk_re_input(uint32_t ed, uint32_t cur, int kdown, uint32_t ve) {   /* one pass of the page loop: 1 = draw again */
    int rd = 0;
    if (re_from_room < 0) { extern uint8_t bus_read8(uint32_t a); re_from_room = bus_read8(0xFF1204) << 8 | bus_read8(0xFF1205); re_from_x = bus_read8(0xFF5400); re_from_y = bus_read8(0xFF5401); if (re_from_room > 815) re_from_room = -1; }
    if (re_typing) { if (ve & 1u) { lk_re_typedone(1); return 1; } if (ve & 2u) { lk_re_typedone(0); return 1; } return re_poll(); }
    {   /* 2026-12-10 (user: the left side could not be used with the pad): R2 = next area (room -> palette -> room list), L2 held + up / down = floor height, + left / right = zoom */
        const uint32_t U = 1u << SDL_CONTROLLER_BUTTON_DPAD_UP, D = 1u << SDL_CONTROLLER_BUTTON_DPAD_DOWN, Lf = 1u << SDL_CONTROLLER_BUTTON_DPAD_LEFT, Rt = 1u << SDL_CONTROLLER_BUTTON_DPAD_RIGHT;
        if (ed & (1u << 30)) { re_focus = (re_focus + 1) % 3; if (re_focus == 2) re_lsel = re_fsel >= 0 && re_fsel < re_nfiles ? re_fsel : 0; return 1; }
        if (cur & (1u << 29)) { if (ed & U) re_hstep(1); else if (ed & D) re_hstep(-1); else if (ed & Lf) re_zoom(1); else if (ed & Rt) re_zoom(-1); else return re_poll(); if (re_cat_sel != 0 && (ed & (U | D))) { re_cat_sel = 0; re_item = 0; } return 1; }
        if (re_focus == 1) {   /* palette: up / down = kind, left / right = item (exits: the target), A = back to the room */
            if (ed & U) return re_hit(REH_CAT * 100 + re_catstep(-1)); if (ed & D) return re_hit(REH_CAT * 100 + re_catstep(1));
            if (ed & (Lf | Rt)) { const int d = (ed & Rt) ? 1 : -1;
                if (re_cat_sel == 3) { char nb[64]; int n = 0; while (n < 40 && re_target_name(n, nb, sizeof nb)) n++; if (n) re_tsel = (re_tsel + d + n) % n; }
                else { int n = 0; while (re_items(re_cat_sel, n)) n++; if (n) re_item = (re_item + d + n) % n; } return 1; }
            if (ve & 1u) { re_focus = 0; return 1; } return re_poll(); }
        if (re_focus == 2) {   /* room list: up / down, A = open / new room / end test */
            const int n = re_nfiles + 1 + (lk_or_testing() ? 1 : 0);
            if (ed & U) { if (re_lsel > 0) re_lsel--; } else if (ed & D) { if (re_lsel + 1 < n) re_lsel++; }
            if (ed & (U | D)) { if (re_lsel < re_nfiles) { if (re_lsel < re_ftop) re_ftop = re_lsel; if (re_lsel > re_ftop + 2) re_ftop = re_lsel - 2; } return 1; }
            if (ve & 1u) { int r; if (re_lsel < re_nfiles) r = re_hit(REH_FILE * 1000 + re_lsel); else if (re_lsel == re_nfiles) r = re_hit(REH_NEW * 100); else r = re_hit(REH_END * 100); if (r >= 0) re_focus = 0; return r; }
            return re_poll(); } }
    if ((ed & (1u << SDL_CONTROLLER_BUTTON_START)) || kdown == SDL_SCANCODE_F5) return re_test() ? -1 : 1;
    if (kdown == SDL_SCANCODE_E && lk_or_testing()) return lk_or_end_test() ? -1 : 1;   /* E = End test (the pad: Options > End Test) */   /* -1 = the workshop closes */
    if ((ed & (1u << SDL_CONTROLLER_BUTTON_LEFTSTICK)) || kdown == SDL_SCANCODE_F2) { re_typing = 1; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_m.name); SDL_StartTextInput(); return 1; }   /* rename */
    if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN || kdown == SDL_SCANCODE_SPACE) { re_msg[0] = 0; re_apply(re_cx, re_cy, 0); return 1; }
    if ((ve & 4u) || kdown == SDL_SCANCODE_DELETE) { re_msg[0] = 0; re_apply(re_cx, re_cy, 1); return 1; }
    if ((ve & 8u) || kdown == SDL_SCANCODE_T) { re_tool = (re_tool + 1) % 5; re_rect = 0; return 1; }
    if ((ed & (1u << SDL_CONTROLLER_BUTTON_BACK)) || kdown == SDL_SCANCODE_C) { re_cat_sel = re_catstep(1); re_item = 0; re_rect = 0; return 1; }
    if ((ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSTICK)) || kdown == SDL_SCANCODE_I) { int n = 0; while (re_items(re_cat_sel, n)) n++; if (n) re_item = (re_item + 1) % n; return 1; }
    { const int ctrl = (SDL_GetModState() & KMOD_CTRL) != 0;   /* 2026-12-10: 0..9 = floor height, - / + one unit, H = hole; Ctrl + - / + = zoom */
      if (kdown == SDL_SCANCODE_0) { re_hsel = 0; return 1; }
      if (kdown >= SDL_SCANCODE_1 && kdown <= SDL_SCANCODE_9) { re_hsel = kdown - SDL_SCANCODE_1 + 1; return 1; }
      if (kdown == SDL_SCANCODE_MINUS || kdown == SDL_SCANCODE_KP_MINUS) { if (ctrl) re_zoom(1); else re_hstep(-1); return 1; }
      if (kdown == SDL_SCANCODE_EQUALS || kdown == SDL_SCANCODE_KP_PLUS || kdown == SDL_SCANCODE_RIGHTBRACKET) { if (ctrl) re_zoom(-1); else re_hstep(1); return 1; }
      if (kdown == SDL_SCANCODE_H) { re_hsel = RE_HOLE; return 1; } }
    if (kdown == SDL_SCANCODE_Z && (SDL_GetModState() & KMOD_CTRL)) { re_undo_go(-1); return 1; }
    if (kdown == SDL_SCANCODE_Y && (SDL_GetModState() & KMOD_CTRL)) { re_undo_go(1); return 1; }
    { static Uint32 trep; static int held; const Uint8 *ks = SDL_GetKeyboardState(NULL);   /* the cursor moves like Nigel: up = -x -y, right = +x -y, down = +x +y, left = -x +y (diagonals = one axis) */
        int U = (cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP], D = (cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN];
        int L = (cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1) || ks[SDL_SCANCODE_LEFT], R = (cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1) || ks[SDL_SCANCODE_RIGHT];
        int dx = -U + D - L + R, dy = -U + D + L - R; if (dx > 1) dx = 1; if (dx < -1) dx = -1; if (dy > 1) dy = 1; if (dy < -1) dy = -1;
        if (!dx && !dy) held = 0;
        else if (!held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 260 : 70)) { held = held ? 2 : 1; trep = SDL_GetTicks();
            int nx = re_cx + dx, ny = re_cy + dy; if (nx >= 0 && ny >= 0 && nx < re_m.W && ny < re_m.H) { re_cx = nx; re_cy = ny; rd = 1; } } }
    if (re_poll()) rd = 1;
    if (re_dirty) rd = 1;
    return rd;
}
static int re_cellat(int mx, int my, int *ox, int *oy) {   /* the cell under a logical canvas point: the highest floor whose top the point shows */
    if (mx < re_cx0 || my < re_cy0 || mx >= re_cx1 || my >= re_cy1) return 0;
    double sx = re_vx + (mx - re_cx0) * (1 << re_z) + .5, sy = re_vy + (my - re_cy0) * (1 << re_z) + .5;
    for (int h = 15; h >= 0; h--) { double a = sx / 16.0, b = (sy + 16.0 * h) / 8.0; int x = (int)floor((b + a) / 2), y = (int)floor((b - a) / 2);
        if (x >= 0 && y >= 0 && x < re_m.W && y < re_m.H && re_m.h[x][y] == h) { *ox = x; *oy = y; return 1; } }
    return 0;
}
static int lk_re_mouse(const SDL_Event *ev) {   /* 1 = draw again, 0 = not ours (the workshop handles tabs / footer) */
    int ww = 0, wh = 0, mx, my, x, y; static int drag, dmx, dmy, dvx, dvy;
    if (ev->type == SDL_MOUSEWHEEL) { const float wy = ev->wheel.y ? (float)ev->wheel.y : ev->wheel.preciseY; int d = wy > 0 ? 1 : wy < 0 ? -1 : 0; if (ev->wheel.direction == SDL_MOUSEWHEEL_FLIPPED) d = -d;
        const int lx = lk_ws_mx / lk_ws_sc, ly = lk_ws_my / lk_ws_sc;
        if (lx < 168 && ly >= re_ly0 - 16 && ly <= re_ly1 + 2) { re_ftop -= d; if (re_ftop < 0) re_ftop = 0; return 1; }   /* over the room list: scroll it */
        if (lx < 168 && re_cat_sel == 5 && ly >= re_gy0 && ly < re_gy1) { int n = 0; while (re_items(5, n)) n++; re_item -= 4 * d; if (re_item < 0) re_item = 0; if (re_item >= n) re_item = n - 1; return 1; }   /* over the grounds: one row up / down */
        if (SDL_GetModState() & KMOD_CTRL) re_zoom(-d); else re_hstep(d); return 1; }   /* wheel = floor height, Ctrl + wheel = zoom */
    if (ev->type == SDL_MOUSEMOTION) { SDL_GetWindowSize(SDL_GetWindowFromID(ev->motion.windowID), &ww, &wh); if (ww <= 0 || wh <= 0 || !lk_ws_bw) return 0;
        mx = ev->motion.x * lk_ws_bw / ww / lk_ws_sc; my = ev->motion.y * lk_ws_bh / wh / lk_ws_sc;
        if (drag) { re_vx = dvx - (mx - dmx) * (1 << re_z); re_vy = dvy - (my - dmy) * (1 << re_z); return 1; }
        if (re_cellat(mx, my, &x, &y) && (x != re_cx || y != re_cy)) { re_cx = x; re_cy = y; if (ev->motion.state & SDL_BUTTON_LMASK && re_tool == 0) re_apply(x, y, 0); return 1; }
        return 0; }
    if (ev->type == SDL_MOUSEBUTTONUP) { drag = 0; return 0; }
    if (ev->type != SDL_MOUSEBUTTONDOWN) return 0;
    SDL_GetWindowSize(SDL_GetWindowFromID(ev->button.windowID), &ww, &wh); if (ww <= 0 || wh <= 0 || !lk_ws_bw) return 0;
    mx = ev->button.x * lk_ws_bw / ww / lk_ws_sc; my = ev->button.y * lk_ws_bh / wh / lk_ws_sc;
    for (int i = lk_ws_nhit - 1; i >= 0; i--) { const lk_ws_hit_t *h = &lk_ws_hits[i]; if (h->kind != WSH_RE || mx < h->x0 || mx > h->x1 || my < h->y0 || my > h->y1) continue; re_msg[0] = 0; return re_hit(h->arg); }
    if (mx >= re_cx0 && my >= re_cy0 && mx < re_cx1 && my < re_cy1) {
        if (ev->button.button == SDL_BUTTON_MIDDLE) { drag = 1; dmx = mx; dmy = my; dvx = re_vx; dvy = re_vy; return 0; }
        if (re_cellat(mx, my, &x, &y)) { re_cx = x; re_cy = y; re_msg[0] = 0; re_apply(x, y, ev->button.button == SDL_BUTTON_RIGHT); }
        return 1; }
    return 0;
}
static void lk_re_enter(void) { re_from_room = -1; re_nfiles = -1; }   /* every visit: where Nigel stands now (the exits' target), the room list again */
static int lk_re_typing(void) { return lk_ws_tab == 5 && re_typing; }
static void lk_re_typedone(int keep) {   /* rename finished: Enter / confirm keeps, Esc / back cancels */
    re_typing = 0; SDL_StopTextInput();
    if (keep && re_tbuf[0] && strcmp(re_tbuf, re_m.name)) { snprintf(re_m.name, sizeof re_m.name, "%s", re_tbuf); re_snap(); re_nfiles = -1; re_say("Renamed.", WS_GREEN); }
}
static int lk_re_event(const SDL_Event *ev) {   /* keyboard while renaming: 1 = draw again */
    if (ev->type == SDL_TEXTINPUT) { size_t L = strlen(re_tbuf), n = strlen(ev->text.text); if (L + n < sizeof re_tbuf && !strpbrk(ev->text.text, "\"\\")) memcpy(re_tbuf + L, ev->text.text, n + 1); return 1; }
    if (ev->type != SDL_KEYDOWN) return 0;
    const SDL_Keycode k = ev->key.keysym.sym;
    if (k == SDLK_BACKSPACE) { int L = (int)strlen(re_tbuf); if (L) re_tbuf[lk_ws_prevcp(re_tbuf, L)] = 0; return 1; }
    if (k == SDLK_RETURN || k == SDLK_KP_ENTER) { lk_re_typedone(1); return 1; }
    if (k == SDLK_ESCAPE) { lk_re_typedone(0); return 1; }
    return 0;
}
static int lk_re_back(void) { if (!re_focus) return 0; re_focus = 0; return 1; }   /* B / Escape in the palette or the room list: back to the room (not out of the workshop) */

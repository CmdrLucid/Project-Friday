#include <sys/stat.h>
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
typedef struct { int x, y, nw; char name[16]; } re_ladder;   /* a ladder (2026-12-13): the foot cell, NW (wall at x - 1) or NE (wall at y - 1), the style (roomkit/ladders.json) */
typedef struct { int x, y, dir, width, to, tx, ty, toe, lock, swp, swoff, key, hd, swk, swkoff; char look[16]; } re_exit;   /* swk / swkoff (2026-12-22): the switch chosen before a key door took its place */   /* hd (2026-12-21): the door of a house (its cell = the free cell in front of the door) */   /* key (2026-12-19, user): a key door (the original locked door) until its switch swp is on - the key turns it on */   /* swp / swoff (2026-12-18, SWITCHES): open only while switch swp - 1 is on (swoff 0) / off (1); swp 0 = no switch */   /* lock (2026-12-16): shut (an original gate) until every fighting enemy of the room is defeated */   /* toe: the target room's exit it is linked with (-1 = by order; 2026-12-12) */
#define RE_MAXF 128   /* own figures per room in the editor (the game's own figure table has no fixed limit) */
#define RE_FPG 8
typedef struct { char fig[24]; int x, y, face, move, area, speed, fight, wave, count, item, gold, after, mark, swp, swoff; char name[48];   /* swp / swoff (2026-12-18): a chest shown only while switch swp - 1 is on / off (0 = always) */   /* wave: 0 from the start, 1..9 wave number; count 1..20 (2026-12-16) */ int npage; char page[RE_FPG][200]; int ph, np, pt[16][3], pwait, ploop, pspd; int id, hid; } re_fig;   /* id (2026-12-28): the number scenes name a person by; hid: not there until a scene step lets it appear */   /* ph .. pspd (2026-12-19, moving platforms): start height (floor steps), waypoints x y h, wait (frames), loop 0 there and back / 1 round, speed 1 / 2 */   /* an own figure (user 2026-12-12): stage 1 = one text tab 'Always' with pages */
/* TRIGGER AREAS (2026-12-18, user: 'Nigel steps on an area -> something happens'; general: an area holds a LIST of actions, more come later: sound, open a door, a chest appears, a text ...):
   a rectangle of editor cells (the same cells as a figure's "at") + a bit set of the actions below.  A new action = one more row in re_tacts (its JSON name must be one the
   composer tools/ownroom_compose.c knows, LKR_TA_*); the window, save and load loop over the table.  Room file: "triggers": [{"area": [x0, y0, x1, y1], "do": ["fight"]}] */
#define RE_MAXT 16   /* areas per room (the composer's lkr_room.trig[16]) */
typedef struct { int x0, y0, x1, y1, acts, swp, plate, hold, scene, npage; char page[RE_FPG][200]; } re_trig;   /* npage / page (2026-12-18, action 'text'): the text box pages (room file "text": [...]) */   /* x0 <= x1, y0 <= y1; acts: bit k = re_tacts[k]; swp = the switch of 'switch_on / off' + 1 (0 none); plate (2026-12-18): 0 = a trigger area, 1 / 2 = a FLOOR SWITCH (round / square, one cell, room file "plates"), hold = it goes back up when Nigel steps off */
static const struct { const char *json, *label, *help; } re_tacts[] = {
    { "fight", "Start fight", "Gates of locked exits shut and the enemies come when {hero} steps on this area" },   /* LKR_TA_FIGHT (tools/patch_ownfoe.py lk_fo_trigstep) */
    { "switch_on", "Switch on", "The switch chosen below goes on (saved). Exits and chests in any room can wait for it." },   /* LKR_TA_SWON (2026-12-18, patch_ownfoe.py v29 lk_fo_acts) */
    { "switch_off", "Switch off", "The switch chosen below goes off (saved)." },   /* LKR_TA_SWOFF */
    { "text", "Show text", "The game's text box shows the pages below (an area: once each time {hero} enters the room)." },   /* LKR_TA_TEXT (2026-12-18, patch_ownfoe.py v30 lk_fo_acts -> patch_ownfig.py lk_of_say) */
    { "scene", "Play scene", "Plays the scene chosen below (category Scenes)." },   /* LKR_TA_SCENE (2026-12-28, tools/patch_ownscene.py) */
};
#define RE_NTACT ((int)(sizeof re_tacts / sizeof re_tacts[0]))
static void re_tload_pages(re_trig *T, const lkj *e) { const lkj *tx = lkj_get(e, "text"), *pe; T->npage = 0; for (pe = tx && tx->t == 3 ? tx->v : NULL; pe && T->npage < RE_FPG; pe = pe->next) if (pe->s && pe->s[0]) snprintf(T->page[T->npage++], sizeof T->page[0], "%s", pe->s); }   /* the 'text' pages of a trigger area / floor switch (2026-12-18) */
static int re_tbit(const char *json) { for (int k = 0; k < RE_NTACT; k++) if (!strcmp(re_tacts[k].json, json)) return 1 << k; return 0; }   /* an action's bit in re_trig.acts */
typedef struct { int room, tpl, W, H, g, has_start, sx, sy; uint8_t h[RE_N][RE_N], gd[RE_N][RE_N], wl[2][RE_N], wdr[2][RE_N]; int np, ns, ne; re_place p[RE_MAXP]; re_stair s[16]; re_exit e[16]; int nl; re_ladder l[16]; int nf; re_fig f[RE_MAXF]; char name[48]; char folder[48]; int cflag; int below, above;   /* below (2026-12-19): the room a pit fall leads to (-1 none: back to the last firm cell) */ int indoor, shafts, music; char song[96]; int nt; re_trig t[RE_MAXT]; int nh; lkr_hspec ho[16]; int wup, nwp; lkr_wpart wp[96]; } re_model;   /* wup / nwp / wp (2026-12-22): kit walls: height (0 = 6), parts */   /* nh / ho (2026-12-21): houses (tab Houses, composer lkr_house) */   /* nt / t: trigger areas (2026-12-18; inside the model, so undo keeps them) */   /* cflag (2026-12-16): the room's 'cleared' bit 0..207 (-1 none; given when an exit is locked, never reused by another room) */   /* folder: the room list's folder ('' = none; user 2026-12-13: rooms of a dungeon together) */
static re_model re_m, *re_undo; static int re_nundo, re_iundo, re_have;   /* undo: snapshots (re_iundo = the current one) */
static lkc_cat *re_cat; static lkr_room *re_R; static int re_dirty = 1, re_cx = 10, re_cy = 10, re_vx, re_vy, re_view = 0;
static int re_cat_sel = 5, re_item = 0, re_tool = 0, re_hsel = 1, re_coll, re_lay[5] = { 1, 1, 1, 1, 0 }, re_rect = 0, re_rx, re_ry;   /* layers: Boden, Objekte, Figuren, Raster */
static int rs_on(void); static int rs_canundo(int d); static void rs_undogo(int d); static void rs_marks(void); static void rs_goroom(void); static int rs_dragok(int x, int y); static void rs_apply(int x, int y, int erase); static void rs_col(int LX, int CY, int IW, int DX1, int DY1); static int rs_play(void); static int rs_hit(int a); static int rs_pick(int mx, int my, int *x, int *y); static int rs_typeclick(int mx, int my); static void rs_stepsel(int d);
static int rs_input(uint32_t ed, int kdown, uint32_t ve); static int rs_back(void); static int rs_wheel(int lx, int ly, int d); static int rs_typedone(int kind, int keep); static void rs_scstep(int *num, int d); static const char *rs_scname(int num);   /* roomscn.c: the category 'Scenes' (2026-12-28) */
static int re_xpop, re_xtop;   /* the exit window (user 2026-12-12: 'diesen Exit anklicken und dann die Optionen, wo der hinfuehren soll'): open while an exit is chosen */
static int re_ppop, re_ppi = -1, re_pprow, re_padd = -1;   /* the PLATFORM window (2026-12-19): open, figure index, pad row; re_padd = the platform getting waypoints by clicks (-1 none) */
static int re_selt = -1, re_tpop, re_tprow, re_tdrag, re_tclick = -1, re_tswn = -1;   /* re_tswn: the switch whose name is being typed (2026-12-18) */   /* trigger areas (2026-12-18): the area chosen in 'Triggers', its window open, the pad's row there, a mouse drag drawing a new area */
static int re_hkit;   /* the house type drawn / clicked last (never the church): the door / window / extras cards show its parts */
static int re_hpop, re_hoi = -1, re_hprow;   /* the HOUSE window (2026-12-21): open, house index, pad row */
static int re_hdrag(void); static int re_hexit(const lkr_hspec *h, int k); static void re_hexdel(int i); static void re_happly(int x, int y, int tool); static void re_hfront(const lkr_hspec *h, int k, int *x, int *y, int *dir);
static int re_selx = -1;   /* the exit chosen with a click in 'Exits' (its target and Delete in the panel; user 2026-12-12) */
static void re_exit_retarget(void);   /* (below) */
static int re_stlen(const re_model *m, const re_stair *s);
static int re_stbusy(const re_model *m, int x, int y, int top, const char *name) {   /* (bug test 2026-12-22) 1 = the cells of a new stair touch another stair (the same stair could be set twice, neighbours overlapped) */
    re_stair n; n.x = x; n.y = y; n.top = top; snprintf(n.name, sizeof n.name, "%s", name); const int w = !strcmp(name, "carpet") ? 3 : 2, L = re_stlen(m, &n);
    for (int i = 0; i < m->ns; i++) { const re_stair *q = &m->s[i]; const int w2 = !strcmp(q->name, "carpet") ? 3 : 2; if (x < q->x + w2 && q->x < x + w && y < q->y + re_stlen(m, q) && q->y < y + L) return 1; } return 0; }
static void re_tdel(int i);
static void re_door_of_exit(int i);   /* (below) a cave door's door goes with its exit */
static char re_ffold[512][48];   /* per file: its folder */
static int re_rowk[1100], re_nrow, re_nfold; static char re_foldn[64][48]; static unsigned char re_fopen[64]; static char re_opened[64][48]; static int re_nopened;   /* the list's rows: >= 0 a file, < 0 folder -(k + 1); open folders by name */
/* Capture validation data during the existing room scan. */
static struct { int above, below, ns, scenes[RE_MAXT]; } re_refs[512];
static char re_files[512][256]; static int re_froom[512], re_fne[512], re_feto[512][16]; static signed char re_fedir[512][16];   /* per file: its exits' directions (the target list offers single exits, 2026-12-12) */
static int re_fpi = -1, re_fpop, re_fprow, re_tpage, re_ftop;   /* the figure window: figure index, open, pad row, page being typed, first figure card shown */
static int re_fgtop, re_fglast = -1, re_fgcat = -1, re_fgnc = 3, re_fgx0, re_fgy0, re_fgx1, re_fgy1;   /* the figure / enemy cards in the drawer (2026-12-14, own scroll position: re_ftop is the room list's): first card shown, the choice it followed, columns, area (the wheel scrolls there) */
static int re_atop, re_alast = -1, re_anc = 1, re_anv = 1;   /* 'Show all' of the other tabs (2026-12-14): first card shown, the choice it followed, columns, cards that fit */
static int re_startroom = -2;   /* the start room for 'Test room' (<rooms>/start_room.txt; -1 none, -2 not read yet) */ static char re_fname[512][48]; static int re_nfiles = -1, re_fsel, re_ftop, re_tsel, re_typing; static char re_tbuf[200];   /* re_typing: 1 room name, 2 figure name, 3 figure page re_tpage, 9 a trigger area's / floor switch's 'text' page re_tpage (2026-12-18) */
static SDL_mutex *re_mx; static lkr_room *re_newR; static volatile int re_busy, re_want; static int re_ly0, re_ly1;   /* background composing; room list rows (logical y) */ static char re_msg[260]; static uint32_t re_msgc; static int re_from_room = -1, re_from_x, re_from_y;
#define RE_NCAT 13
static const char *const re_cats[RE_NCAT] = { "Walls & heights", "Scenery", "Stairs", "Exits", "Figures", "Grounds", "Enemies", "Chests", "Triggers", "Interactive", "Houses", "Wall parts", "Scenes" };   /* Scenes (2026-12-28): roomscn.c */   /* Wall parts (2026-12-22): what is set on a kit wall */   /* Houses (2026-12-21, user: houses of any size, ridge wood / doors / windows set separately) */   /* (2026-12-20, user: "Objects" / "Game objects" not clear) Scenery = to look at, Interactive = signposts, statue, boulder, crate, vase, books, platforms */   /* Game objects (2026-12-18, user: signposts, goddess statue, sacred tree, boulder ... are no figures for a modder): figures.json group "thing" (FIGG 5), placed and saved like figures */   /* Triggers (2026-12-18): trigger areas (re_trig) */   /* Chests (2026-12-16): the wooden chest, its content in its window */   /* Enemies (user 2026-12-14): the enemy pictures, placed like figures (roomkit/figures.json group "enemy") */
#define RE_FIG(c) ((c) == 4 || (c) == 6 || (c) == 7 || (c) == 9)   /* 7 = chests (2026-12-16) */   /* the two figure tabs: 4 = people, 6 = enemies */   /* (A2: tab "Walls & heights", was "Terrain") */
#define RE_SCR(c) (RE_FIG(c) || (c) == 0 || (c) == 2 || (c) == 1 || (c) == 10 || (c) == 11)   /* tabs whose cards scroll in the drawer: the figure tabs + Objects (2026-12-18: 30 objects, the furniture) */
static const int re_cord[RE_NCAT] = { 5, 0, 11, 2, 3, 10, 1, 9, 7, 4, 6, 8, 12 };   /* 2026-12-18 (user: one drop-down list instead of the tab rows): grouped Terrain (grounds, walls, stairs, exits), Things (objects, game objects, chests), Beings (figures, enemies), Logic (triggers) */
static const int re_cgrp[RE_NCAT] = { 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 3, 3 };   /* the group of re_cord[i] */
static const char *const re_cgrpn[4] = { "Terrain", "Things", "Beings", "Logic" };
static int re_ddopen, re_ddx, re_ddy, re_ddw; static Uint32 re_ddshow;   /* the category list is open (click / A) or shown for a moment after a pad step */   /* the drawer's tab order (look A2, 2026-12-11): Grounds first, then Walls & heights */
static int re_catstep(int d) { int i; for (i = 0; i < RE_NCAT; i++) if (re_cord[i] == re_cat_sel) break; return re_cord[(i + d + RE_NCAT) % RE_NCAT]; }
/* back walls (2026-12-12): wl[side][cell] = 1 + index in re_wk (0 none; side 0 = the right wall along y = 0, 1 = the left wall along x = 0), wdr = 1 where a door starts */
static char re_wk[40][24]; static int re_nwk;
static int re_wid(const char *k) { for (int i = 0; i < re_nwk; i++) if (!strcmp(re_wk[i], k)) return i + 1; if (re_nwk >= 40) return 0; snprintf(re_wk[re_nwk], 24, "%s", k); return ++re_nwk; }
#define RE_NWP (4 + (re_cat ? re_cat->nto : 0))   /* wall part kinds = the composer's LKP_* / LKP_TORCH + catalogue picture (torches, then roomkit/castle.json, interior.json ... pictures) */
#define RE_WPH 999   /* card "kp:999": the wall height */
static const char *re_wpn(int k) { static const char *const n[4] = { "pillar", "ornament", "skull", "demon" }; return k >= 0 && k < 4 ? n[k] : re_cat && k >= 4 && k - 4 < re_cat->nto ? re_cat->to[k - 4].key : "?"; }
static int re_wup(const re_model *m) { return m->wup ? m->wup : 6; }
static int re_stcar(const re_stair *s) { return !strcmp(s->name, "carpet"); }
static int re_stlen(const re_model *m, const re_stair *s) { const int n = s->x < RE_N && s->y < RE_N ? s->top - m->h[s->x][s->y] : 0; return re_stcar(s) ? n >= 2 ? 2 * n - 1 : 1 : re_cat && lkr_kstair(re_cat, s->name) >= 0 ? n >= 2 ? n : 1 : 3; }   /* rows of a stair (carpet stairs: 2 per step + the carpet in front; step stairs: 1 per step + the free row in front) */
static void re_wpclean(void);
static int re_kwset(int sd, int q);
static int re_dwidth(int side) { return re_cat && re_cat->nbw ? re_cat->bwp[side ? 8 : 6] - re_cat->bwp[side ? 7 : 5] + 1 : (side ? 3 : 4); }
#define RE_MAXG 250   /* grounds the editor handles (was 64; 58 on 2026-12-12); <= 255: room cells keep 1 + key index in a byte (gd) */
static char re_gk[RE_MAXG][24]; static int re_ngk;   /* ground keys seen (model gd = 1 + index here, 0 = the set's default grass); the table only grows, so undo snapshots stay valid */
static void re_recent(int gi);   /* (look A2 page below) */
static int re_glast;
static void re_tocat(int c) { if (re_cat_sel == 5) re_glast = re_item; if (re_cat_sel != c) re_item = c == 5 ? re_glast : 0; re_cat_sel = c; re_rect = 0; }   /* the chosen ground stays when the Grounds tab comes back */
static int re_gid(const char *k) { for (int i = 0; i < re_ngk; i++) if (!strcmp(re_gk[i], k)) return i + 1; if (re_ngk >= RE_MAXG) return 0; snprintf(re_gk[re_ngk], 24, "%s", k); return ++re_ngk; }
static const char *const re_tools[5] = { "Pen", "Rectangle", "Fill", "Eraser", "Picker" };
static const char *const re_layers[5] = { "Ground", "Objects", "Figures", "Grid", "Plan" };   /* Plan = the canvas as a flat plan from above (re_plan, 2026-12-12), not a layer: a view */
static const char *re_elname(const char *n) {   /* the editor's names of the elements (user 2026-12-09: the pine is just 'Tree') */
    static const char *const t[][2] = { { "pine", "Tree" }, { "bush", "Bush" }, { "stone_pillar", "Pillar" }, { "big_tree", "Big tree" }, { "tree_house", "Warp tree" }, { "well", "Well" }, { "stone_block", "Stone block" }, { "bollard", "Bollard" }, { "stone_face", "Stone face" }, { "stone_cube", "Stone cube" }, { "lighthouse", "Lighthouse" }, { "statue_bear", "Bear statue" }, { "well_round", "Round well" }, { "dog_house", "Dog house" }, { "planters", "Planters" }, { "statue_plinth", "Statue on plinth" }, { "crystal_orb", "Orb on a stand" }, { "dragon_statue", "Dragon statue" }, { "cauldron", "Fire cauldron" }, { "fire_cup", "Fire cup" }, { "fire_chalice", "Fire chalice" }, { "crystal", "Crystal" }, { "tentacles", "Tentacle eye" }, { "logs", "Log pile" }, { "stone_stack_tall", "Stone stack" }, { "reed_tuft", "Reeds" }, { "stone_pier", "Stone pier" }, { "jetty", "Jetty" }, { "flower_row", "Tulip row" },   /* furniture (2026-12-18, roomkit/elements.json group "inside"): */ { "barrel", "Barrel" }, { "jar", "Jar" }, { "table_long", "Long table" }, { "table", "Table" }, { "table_small", "Small table" }, { "table_gold", "Gold table" }, { "table_laid", "Laid table" }, { "table_boat", "Ship table" }, { "stool", "Stool" }, { "bench", "Bench" }, { "sofa", "Sofa" }, { "bed", "Bed" }, { "wardrobe", "Wardrobe" }, { "bookshelf", "Bookshelf" }, { "crystal_ball", "Crystal ball" }, { "lectern", "Lectern" }, { "altar", "Altar" }, { "angel", "Angel statue" }, { "knight", "Knight" }, { "armour", "Armour" }, { "brazier", "Brazier" }, { "sack", "Sack" }, { "box_low", "Low box" }, { "plate_rack", "Plate rack" }, { "spear_rack", "Spear rack" }, { "wardrobe_double", "Double wardrobe" }, { "drawers", "Chest of drawers" }, { "table_cloth", "Covered table" }, { "glass_cabinet", "Glass cabinet" }, { "bunk", "Ship bunk" }, /* Mercator castle (2026-12-22, roomkit/castle.json): */ { "castle_books_r", "Bookcase 1" }, { "castle_books_l", "Bookcase 2" }, { "castle_ward_l", "Cupboard 1" }, { "castle_ward_r", "Cupboard 2" }, { "castle_ward_big", "Large wardrobe" }, { "castle_low_l", "Low sideboard" }, { "castle_low_r", "Sideboard" }, { "castle_plates_r", "Plate cupboard" }, { "castle_drawers", "Drawers" }, { "castle_dresser", "Dresser" }, { "castle_pool", "Pool" }, { "castle_spears_r", "Weapon rack 1" }, { "castle_spears_l", "Weapon rack 2" }, { "castle_bed", "Single bed" }, { "castle_bed_big", "Large bed" }, { "castle_chair_r", "Armchair 1" }, { "castle_chair_l", "Armchair 2" }, { "castle_sofa", "Gold sofa" }, { "castle_stool", "Gold stool" }, { "castle_vanity", "Dressing table" }, { "castle_fire_l", "Fireplace 1" }, { "castle_fire_r", "Fireplace 2" }, { "castle_bed_l", "Barracks bed" }, { "castle_night", "Night stand" }, { "castle_plate", "Hot plate" }, { "castle_counter", "Kitchen counter" }, { "castle_grill", "Grill" }, { "castle_stove", "Stove" }, { "castle_piano", "Grand piano" }, { "castle_feast", "Laid banquet" }, { "castle_banquet", "Banquet table" }, { "castle_side_table", "Side table" }, { "castle_crate", "Plank crate" }, { "castle_rail_r", "Railing 1" }, { "castle_rail_l", "Railing 2" }, { "carpet", "Carpet stairs" }, { "v1", "Stairs 1" }, { "v2", "Stairs 2" }, { "path_sw", "Dirt path" } };
    for (size_t i = 0; i < sizeof t / sizeof t[0]; i++) if (!strcmp(n, t[i][0])) return lk_ws_tr(t[i][1]);
    if (re_cat) { const lkc_elem *m = lkr_elem(re_cat, n); const int k = lkr_kstair(re_cat, n); if (m && m->label[0]) return lk_ws_tr(m->label); if (k >= 0) return lk_ws_tr(re_cat->ks[k].label); }   /* kit pieces, step stairs: the catalogue's names */
    if (!strncmp(n, "lad:", 4) && re_cat) { const int i = lkr_ladder(re_cat, n + 4); if (i >= 0) return lk_ws_tr(re_cat->ld[i].label); }
    if (!strcmp(n, "exit")) return lk_ws_tr("Exit");
    if (!strncmp(n, "house:", 6) && re_cat) { for (int i = 0; i < re_cat->nhs; i++) if (!strcmp(re_cat->hs[i].key, n + 6)) return lk_ws_tr(re_cat->hs[i].label); }   /* one card per house kit */
    if (!strncmp(n, "house_x", 7)) { static const char *const xn[LKX_N] = { "Roof hood", "Shutter", "Sign: items", "Sign: weapons", "Sign: inn (gold)", "Sign: inn (silver)", "Blue cloth", "Door bell", "Door skull", "Small window" }; const int i = n[7] - '0'; return i >= 0 && i < LKX_N ? lk_ws_tr(xn[i]) : n; }
    if (!strcmp(n, "house_door")) return lk_ws_tr("Door");
    if (!strcmp(n, "house_window")) return lk_ws_tr("Window");
    if (!strcmp(n, "house_wood")) return lk_ws_tr("Ridge wood");
    if (!strcmp(n, "trigger")) return lk_ws_tr("Trigger area");
    if (!strcmp(n, "ground")) return lk_ws_tr("Heights");
    if (re_cat) { const int fi = lkr_figure_of(re_cat, n); if (fi >= 0) return lk_ws_tr(re_cat->fig[fi].label); }
    if (!strcmp(n, "bw_door") || !strcmp(n, "cave_door")) return lk_ws_tr("Door in the wall");
    if (!strcmp(n, "narrow_door")) return lk_ws_tr("Narrow door");
    if (!strncmp(n, "kw:", 3) && re_cat) { const int i = lkr_kwset(re_cat, n + 3); if (i >= 0) return lk_ws_tr(re_cat->kw[i].label); }
    if (!strncmp(n, "kp:", 3)) { static const char *const kn[4] = { "Pillar", "Ornament", "Skull relief", "Demon picture" }; const int i = atoi(n + 3); return lk_ws_tr(i >= 0 && i < 4 ? kn[i] : i < RE_NWP ? re_cat->to[i - 4].label : "Wall height"); }
    if (!strncmp(n, "bw:", 3) && re_cat) { const int i = lkr_bwset(re_cat, n + 3); if (i >= 0) return lk_ws_tr(re_cat->bw[i].label); }
    return n;
}
static const char *re_cardname(const char *n) {   /* a card's short name: back walls only their colour ('Cave wall (green)' -> 'Green'), the door 'Door' (2026-12-12: the long names did not fit the cards) */
    static char b[48]; snprintf(b, sizeof b, "card:%s", n); { const char *t = lk_ws_tr(b); if (strncmp(t, "card:", 5)) return t; }   /* (2026-12-22) any item may have a card word in ui.json */ if (!strcmp(n, "bw_door") || !strcmp(n, "cave_door")) return lk_ws_tr("Door in the wall");
    { static const char *const ck[][2] = { { "trigger", "Trigger area" }, { "chest", "Wooden" }, { "chest_box", "Flat" }, { "crate", "Crate" }, { "switch_round", "Round" }, { "switch_square", "Square" }, { "house_wood", "Ridge" }, { "kp:1", "Pattern" }, { "kp:2", "Skull" }, { "kp:3", "Demon" }, { "kp:4", "Gold" }, { "kp:5", "Iron" }, { "kp:999", "Height" }, { "carpet", "Carpet" }, { "castle_piano", "Piano" }, { "castle_feast", "Feast 1" }, { "castle_banquet", "Feast 2" }, { "castle_side_table", "Table" }, { "castle_chair_r", "Chair 1" }, { "castle_chair_l", "Chair 2" }, { "castle_sofa", "Sofa" }, { "castle_stool", "Stool" }, { "castle_fire_l", "Fire 1" }, { "castle_fire_r", "Fire 2" }, { "castle_books_r", "Books 1" }, { "castle_books_l", "Books 2" }, { "castle_ward_big", "Ward 1" }, { "castle_ward_l", "Ward 2" }, { "castle_ward_r", "Ward 3" }, { "castle_low_r", "Buffet 1" }, { "castle_low_l", "Buffet 2" }, { "castle_bed_big", "Bed 1" }, { "castle_bed", "Bed 2" }, { "castle_bed_l", "Bed 3" }, { "castle_vanity", "Mirror" }, { "castle_pool", "Pool" }, { "castle_rail_r", "Rail 1" }, { "castle_rail_l", "Rail 2" }, { "castle_plate", "Stove 1" }, { "castle_stove", "Stove 2" }, { "castle_counter", "Counter" }, { "castle_plates_r", "Plates" }, { "castle_dresser", "Shelf" }, { "castle_drawers", "Drawers" }, { "castle_crate", "Crate" }, { "castle_night", "Stand" }, { "castle_spears_r", "Spears 1" }, { "castle_spears_l", "Spears 2" }, { "house_x0", "Hood" }, { "house_x1", "Shutter" }, { "house_x2", "Items" }, { "house_x3", "Arms" }, { "house_x4", "Inn" }, { "house_x5", "Inn 2" }, { "house_x6", "Cloth" }, { "house_x7", "Bell" }, { "house_x8", "Skull" }, { "house_x9", "Small" }, { "house:town", "Town" }, { "house:church", "Church" }, /* the walls (2026-12-22: only the English cards had no short word, "Log w..." five times): */ { "kw:palace", "Palace" }, { "kw:castle_hall", "Arches1" }, { "kw:castle_hall_rose", "Arches2" }, { "kw:castle_hall_grey", "Arches3" }, { "kw:castle_stone", "Bricks" }, { "kw:house_brick", "House" }, { "kw:log_wall", "Logs 1" }, { "kw:log_wall_destel", "Logs 2" }, { "kw:log_wall_kazalt", "Logs 3" }, { "kw:log_wall_helga", "Logs 4" }, { "kw:shop_stone", "Shop" }, { "kw:church", "Church" }, { "kw:castle_facade", "Facade" }, { "kw:rampart", "Fort" }, { "kw:dungeon", "Cell" }, { "kw:labyrinth", "Rock 1" }, { "kw:labyrinth_red", "Rock 2" }, { "kw:swamp_shrine", "Shrine1" }, { "kw:falls_shrine", "Shrine2" }, /* two lines (\xC2\xAD = soft hyphen, re_cardsplit): */ { "lighthouse", "Light\xC2\xAD" "house" }, { "statue_plinth", "Plinth statue" }, { "wardrobe", "Ward\xC2\xAD" "robe" }, { "wardrobe_double", "Double ward." }, { "bookshelf", "Book\xC2\xAD" "shelf" }, { "cauldron", "Caul\xC2\xAD" "dron" }, { "massan_bear_male", "Massan man" }, { "massan_bear_child", "Massan child" }, { "gumi_bear_female", "Gumi woman" }, { "madame_yard", "Mme Yard" }, { "gumi_bear_male", "Gumi man" }, { "gumi_bear_child", "Gumi child" }, { "gumi_bear_praying", "Gumi prayer" }, { "massan_bear_praying", "Massan prayer" }, { "massan_bear_female", "Massan woman" }, { "man_blue_shirt", "Blue shirt" }, { "mushroom_green", "Mush\xC2\xAD" "room" }, { "mushroom_red", "Mush\xC2\xAD" "room" }, { "mushroom_black", "Mush\xC2\xAD" "room" } };   /* cards whose full names did not fit (user 2026-12-18: 'where something is cut off, fix it'): own short card words, ui.json key "card:<item>" (2026-12-18: the box chest's card is 'Flat': in most languages 'box' = the new crate's word) */
      for (size_t i = 0; i < sizeof ck / sizeof ck[0]; i++) if (!strcmp(n, ck[i][0])) { snprintf(b, sizeof b, "card:%s", n); const char *t = lk_ws_tr(b); if (strncmp(t, "card:", 5)) return t; if (!strcmp(lk_ws_tr("Window"), "Window")) return ck[i][1]; break; } }   /* (2026-12-22) the words of this table only in English; another language without a card word takes the full name */
    if (re_cat) { const int kd = !strncmp(n, "kp:", 3) ? atoi(n + 3) : -1, ks = lkr_kstair(re_cat, n); const lkc_elem *m = kd < 0 && ks < 0 ? lkr_elem(re_cat, n) : NULL;   /* kit things: "card:<key>" of ui.json, else the catalogue's English card word */
        const char *cw = kd >= 4 && kd < RE_NWP ? re_cat->to[kd - 4].card : ks >= 0 ? re_cat->ks[ks].card : m ? m->card : ""; if (cw[0]) { snprintf(b, sizeof b, "card:%s", kd >= 4 ? re_cat->to[kd - 4].key : n); const char *t = lk_ws_tr(b); return strncmp(t, "card:", 5) ? t : cw; } }
    if (!strncmp(n, "kw:", 3) || (n[0] == 'v' && (n[1] == '1' || n[1] == '2') && !n[2]) || !strcmp(n, "lad:wood")) { snprintf(b, sizeof b, "card:%s", n); const char *t = lk_ws_tr(b); if (strncmp(t, "card:", 5)) return t; }   /* walls and stairs: three narrow columns since the kits */
    if (!strncmp(n, "bw:", 3) || !strncmp(n, "house:", 6)) { const char *l = re_elname(n), *o = strchr(l, '('), *c = o ? strchr(o, ')') : NULL; if (o && c && c > o + 1) { snprintf(b, sizeof b, "%.*s", (int)(c - o - 1), o + 1); if (b[0] >= 'a' && b[0] <= 'z') b[0] -= 32; return b; } return l; }
    return re_elname(n);
}
static int re_names;   /* test aid (LANDSTALKER_RESCRIPT step 'names'): the next drawing of a three column tab prints every card name that is too long (measured while drawing: outside of it the font size is another one) */
static int re_ogrp = -1;   /* the Objects tab's filter (2026-12-19, user: groups as the grounds have): -1 all, else re_ogn[] */
#define RE_NOG 11   /* 6.. = the kits' groups (tools/roomkit_cat.py GROUPS) */
static const char *const re_ogn[RE_NOG] = { "Plants", "Stone", "Buildings", "Furniture", "Storage", "Other", "Castle", "Houses inside", "Garden", "Dungeon", "Labyrinth" };
static int re_objgroup(const char *n) {   /* an object's group by its key (catalogue keys, roomkit/elements) */
    static const char *const kw[5][14] = { { "pine", "bush", "tree", "reed", "flower", "plant", "palm", "hedge", "grass", "leaf", NULL },
        { "stone", "pillar", "bollard", "rock", "statue", "plinth", "pier", "boulder", NULL }, { "well", "lighthouse", "house", "jetty", "bridge", "fence", "gate", "sign", "tower", "hut", "tent", NULL },
        { "table", "stool", "bench", "sofa", "bed", "bunk", "chair", "shelf", "cupboard", "wardrobe", "counter", "desk", "piano", NULL }, { "barrel", "jar", "sack", "box", "crate", "basket", "pot", "log", NULL } };
    { const lkc_elem *m = re_cat ? lkr_elem(re_cat, n) : NULL; if (m && m->group) return m->group; } for (int g = 0; g < 5; g++) for (int i = 0; kw[g][i]; i++) if (strstr(n, kw[g][i])) return g; return 5; }   /* 6: Mercator castle (2026-12-22) */
static const char *re_items(int cat, int k);
static int re_cardvis(int cat, int k) { const char *it = re_items(cat, k); return it && (cat != 1 || re_ogrp < 0 || re_objgroup(it) == re_ogrp); }
#define RE_HOLE (-100)   /* re_hsel: no floor */
static int re_hval(int k) { return k == RE_HOLE ? 0 : re_m.g + k; }   /* Bodenhöhe = height units above the start floor (2026-12-10, user: 'Startfläche ist Bodenhöhe 0', one unit per step, also below 0); was 1..4 = 1 / 5 / 9 / 13 */
static int re_hlevel(int h) { return h ? h - re_m.g : RE_HOLE; }
static int re_z;   /* zoom: 0 = 1:1, 1 = 1/2, 2 = 1/4 (2026-12-10, user) */
static int re_focus, re_lsel, re_szsel;   /* pad areas (R2): 0 = the room, 1 = the palette, 2 = the room list (re_lsel: files .., 'New room', 'End test'), 3 = the room size in 'Selection' (re_szsel 0 = width, 1 = length; 2026-12-12) */
static void re_snap(void); static void re_rows(void);   /* (folders, 2026-12-13) */
static void re_say(const char *m, uint32_t c) { snprintf(re_msg, sizeof re_msg, "%s", lk_ws_tr(m)); re_msgc = c; }
static const char *re_hero(void) { return lk_ws_hero(); }   /* (modws.c) */
static const char *re_fmt1(const char *key, const char *arg) {   /* the translated text of key with its one '%s' replaced by arg (a translation is never used as a format) */
    static char b[400]; const char *t = lk_ws_tr(key), *p = strstr(t, "%s"); if (!p) { snprintf(b, sizeof b, "%s", t); return b; }
    snprintf(b, sizeof b, "%.*s%s%s", (int)(p - t), t, arg, p + 2); return b; }
static void re_sayh(const char *key, uint32_t c) { snprintf(re_msg, sizeof re_msg, "%s", re_fmt1(key, re_hero())); re_msgc = c; }   /* a message with the hero's name */
static const char *re_mvname(const re_fig *F); static void re_mvstep(re_fig *F, int d);
static int re_isplat(const re_fig *F); static void re_miroset(re_fig *F);   /* one Miro in the editor (below) */ static int re_isfoe(const re_fig *F); static const char *re_foename(const re_fig *F); static void re_foestep(re_fig *F, int d);   /* enemies (2026-12-14): the Behaviour row = talks (stands / walks) or fights (at once / as a wave) */   /* figure Movement row (speeds, 2026-12-13) */

/* ---------- files ---------- */
static int re_freenum(void); static int re_load(const char *file); static void re_compose(void); static int re_poll(void); static int lk_re_typing(void); static void lk_re_typedone(int keep);
static void re_roomsdir(char *b, size_t n) { snprintf(b, n, "%s/rooms", lk_ws_modsdir); }
/* the room's music (2026-12-18, user): one list = none (the last room's music keeps playing), the game's looping pieces (Music page order), the songs of <mods>/music */
static int re_mus_n(void) { int n = 1; for (int i = 0; i < LK_WS_NP; i++) n += lk_ws_pieces[i].kind == 0; if (lk_ws_nsongs < 0) lk_ws_scan_songs(); return n + (lk_ws_nsongs > 0 ? lk_ws_nsongs : 0); }
static int re_mus_at(int k, int *num, const char **song) {   /* entry k: 0 none, 1 game piece (*num), 2 own song (*song) */
    *num = 0; *song = NULL; if (k <= 0) return 0; k--;
    for (int i = 0; i < LK_WS_NP; i++) if (lk_ws_pieces[i].kind == 0) { if (!k) { *num = lk_ws_pieces[i].num; return 1; } k--; }
    if (lk_ws_nsongs > 0 && k < lk_ws_nsongs) { *song = lk_ws_songs[k]; return 2; } return 0; }
static int re_mus_cur(void) { const int n = re_mus_n(); for (int k = 1; k < n; k++) { int num; const char *sg; const int t = re_mus_at(k, &num, &sg); if ((t == 1 && !re_m.song[0] && num == re_m.music) || (t == 2 && re_m.song[0] && !strcmp(sg, re_m.song))) return k; } return 0; }
static const char *re_mus_label(int k) { static char b[128]; int num; const char *sg; const int t = re_mus_at(k, &num, &sg);
    if (t == 0) return lk_ws_tr("None (keeps playing)");
    if (t == 1) { for (int i = 0; i < LK_WS_NP; i++) if (lk_ws_pieces[i].num == num) return lk_ws_tr(lk_ws_pieces[i].name); return "?"; }
    snprintf(b, sizeof b, "%s", sg); { char *d = strrchr(b, '.'); if (d) *d = 0; } return b; }
static void re_mus_take(int k) { int num; const char *sg; const int t = re_mus_at(k, &num, &sg); re_m.music = t == 1 ? num : 0; snprintf(re_m.song, sizeof re_m.song, "%s", t == 2 ? sg : ""); }
static void re_mus_listen(int k) { int num; const char *sg; const int t = re_mus_at(k, &num, &sg);   /* the dropdown's preview: the piece / song under the cursor */
    if (t == 1) lk_musmod_origpv(num); else if (t == 2) { char d[1100], f[1400]; lk_ws_musicdir(d, sizeof d); snprintf(f, sizeof f, "%s/%s", d, sg); lk_musmod_preview(f, 100); } else lk_musmod_preview(NULL, 0); }
static const int re_svo[10] = { 2, 7, 0, 1, 3, 4, 5, 9, 8, 6 };   /* + 9 room above, 8 room below (2026-12-19) */   /* + 8 room below (2026-12-19) */   /* the settings window's lines as shown (user 2026-12-18: the folder first, then the name): 2 folder, 7 name, 0 width, 1 length, 3 light, 4 shafts, 5 music, 6 test hero */
static uint32_t re_held;   /* the pad buttons held (lk_re_input) */
static int re_fightwait(void) { int t = 0, e = 0; for (int i = 0; i < re_m.nt; i++) if (re_m.t[i].acts & (1 << 0)) t = 1; for (int i = 0; i < re_m.nf; i++) if (re_m.f[i].fight) e = 1; return t && e; }   /* (2026-12-19, user: 'I forgot the switch and thought it was a bug') a 'Start fight' area / switch + fighting enemies = the enemies wait for it (re_tacts[0] = fight) */
static int re_rdelarm = -1; static Uint32 re_rdelt;   /* a room's delete: armed by the first x (room, until) */
static int re_cdd, re_cdsel, re_cdtop, re_cddx, re_cddy, re_cddw, re_cddh;   /* (2026-12-20, user: 'the chest content as a drop-down again'; stepping through 55 entries hid the key) the chest's content list open, its cursor, first visible row, place */
static int re_setw, re_mdd, re_mdsel, re_mdtop, re_mddx, re_mddy, re_mddw;   /* the room settings window (2026-12-18, user: 'one line per setting'), its music list open, the entry under the cursor */
static void re_start_read(void) { char d[600], f[700]; FILE *fp; re_roomsdir(d, sizeof d); snprintf(f, sizeof f, "%s/start_room.txt", d); re_startroom = -1; if ((fp = fopen(f, "r"))) { int r; if (fscanf(fp, "%d", &r) == 1) re_startroom = r; fclose(fp); } }   /* <rooms>/start_room.txt: the room 'Test room' starts in (user 2026-12-12) */
/* TEST NIGEL (2026-12-18, user: 'Raum testen' from the file select needs a Nigel; one setting for ALL rooms): <rooms>/test_nigel.txt, read by the game when a
   test game starts (tools/patch_ownroom.py v26 lk_or_tn): mode 0 = the values of a new game, 1 = own values (hearts, equipment, gold, items), 2 = Nigel of the test save
   (slot 1 of <save>_test.srm; a new game when it is empty).  Lines 'key value', items 'item <id> <count>'. */
#define RE_TNI 8
static const char *re_itemname(int id, char *b, size_t n);
static const int re_tn_iid[RE_TNI] = { 0x00, 0x2D, 0x2E, 0x12, 0x1C, 0x14, 0x13, 0x15 };   /* EkeEke, Dahl, Restoration, Detox Grass, Anti Paralyze, Golden Statue, Gaia Statue, Mind Repair */
static const int re_tn_eq[4][5] = { { 0, 1, 2, 3, 4 }, { 0, 0x09, 0x0A, 0x0B, 0x0C }, { 0, 0x05, 0x06, 0x07, 0x08 }, { 0, 0x0D, 0x0E, 0x0F, 0x10 } };   /* sword / armour / boots / ring: 0 = none */
static const int re_tn_gold[12] = { 0, 10, 50, 100, 200, 300, 500, 1000, 2000, 5000, 9999, 65535 };
static struct { int mode, hearts, eq[4], gold, it[RE_TNI]; } re_tn = { 0, 4, { 0, 0, 0, 0 }, 0, { 0 } }; static int re_tn_read = 0, re_tnpop, re_tnrow;
static void re_tn_load(void) { char d[600], f[700], k[32]; FILE *fp; int a, b; re_tn_read = 1; re_roomsdir(d, sizeof d); snprintf(f, sizeof f, "%s/test_nigel.txt", d); if (!(fp = fopen(f, "r"))) return;
    while (fscanf(fp, "%31s", k) == 1) { if (!strcmp(k, "item")) { if (fscanf(fp, "%d %d", &a, &b) == 2) for (int q = 0; q < RE_TNI; q++) if (re_tn_iid[q] == a) re_tn.it[q] = b < 0 ? 0 : b > 9 ? 9 : b; continue; }
        if (fscanf(fp, "%d", &a) != 1) break;
        if (!strcmp(k, "mode")) re_tn.mode = a >= 0 && a <= 2 ? a : 0; else if (!strcmp(k, "hearts")) re_tn.hearts = a < 1 ? 1 : a > 99 ? 99 : a; else if (!strcmp(k, "gold")) re_tn.gold = a < 0 ? 0 : a > 65535 ? 65535 : a;
        else { static const char *const en[4] = { "sword", "armour", "boots", "ring" }; for (int q = 0; q < 4; q++) if (!strcmp(k, en[q])) for (int v = 0; v < 5; v++) if (re_tn_eq[q][v] == a) re_tn.eq[q] = a; } }
    fclose(fp); }
static void re_tn_save(void) { char d[600], f[700]; FILE *fp; re_roomsdir(d, sizeof d); lk_ws_mkdir(d); snprintf(f, sizeof f, "%s/test_nigel.txt", d); if (!(fp = fopen(f, "w"))) return;
    fprintf(fp, "mode %d\nhearts %d\nsword %d\narmour %d\nboots %d\nring %d\ngold %d\n", re_tn.mode, re_tn.hearts, re_tn.eq[0], re_tn.eq[1], re_tn.eq[2], re_tn.eq[3], re_tn.gold);
    for (int q = 0; q < RE_TNI; q++) fprintf(fp, "item %d %d\n", re_tn_iid[q], re_tn.it[q]); fclose(fp); }
static void re_tn_step(int row, int d) {   /* row 0 hearts, 1..4 sword / armour / boots / ring, 5 gold, 6.. items */
    if (row == 0) { re_tn.hearts += d; if (re_tn.hearts < 1) re_tn.hearts = 1; if (re_tn.hearts > 99) re_tn.hearts = 99; }
    else if (row <= 4) { int v = 0; for (int q = 0; q < 5; q++) if (re_tn_eq[row - 1][q] == re_tn.eq[row - 1]) v = q; v = (v + d + 5) % 5; re_tn.eq[row - 1] = re_tn_eq[row - 1][v]; }
    else if (row == 5) { int v = 0; for (int q = 0; q < 12; q++) if (re_tn_gold[q] <= re_tn.gold) v = q; v += d; if (v < 0) v = 0; if (v > 11) v = 11; re_tn.gold = re_tn_gold[v]; }
    else { int *c = &re_tn.it[row - 6]; *c += d; if (*c < 0) *c = 0; if (*c > 9) *c = 9; }
    re_tn_save(); }
static void re_start_set(int room) { char d[600], f[700]; FILE *fp; re_roomsdir(d, sizeof d); lk_ws_mkdir(d); snprintf(f, sizeof f, "%s/start_room.txt", d);
    if (room < 0) { remove(f); re_startroom = -1; return; } if ((fp = fopen(f, "w"))) { fprintf(fp, "%d\n", room); fclose(fp); re_startroom = room; } }
static void re_scan(void) {
    char d[600]; DIR *dd; struct dirent *de; re_nfiles = 0; re_roomsdir(d, sizeof d);
    if (!(dd = opendir(d))) return;
    while ((de = readdir(dd)) != NULL && re_nfiles < 512) { size_t L = strlen(de->d_name); if (L > 5 && !strcmp(de->d_name + L - 5, ".json")) snprintf(re_files[re_nfiles++], 256, "%s", de->d_name); }
    closedir(dd);
    for (int i = 0; i < re_nfiles; i++) for (int j = i + 1; j < re_nfiles; j++) if (strcmp(re_files[j], re_files[i]) < 0) { char t[256]; memcpy(t, re_files[i], 256); memcpy(re_files[i], re_files[j], 256); memcpy(re_files[j], t, 256); }
    for (int i = 0; i < re_nfiles; i++) { static re_model keep; keep = re_m; re_froom[i] = -1; re_ffold[i][0] = 0; snprintf(re_fname[i], 48, "%s", re_files[i]); re_fne[i] = 0; if (re_load(re_files[i])) { re_froom[i] = re_m.room; snprintf(re_fname[i], 48, "%s", re_m.name); snprintf(re_ffold[i], 48, "%s", re_m.folder); re_fne[i] = re_m.ne; for (int e = 0; e < re_m.ne; e++) { re_fedir[i][e] = (signed char)re_m.e[e].dir; re_feto[i][e] = re_m.e[e].to; }
        re_refs[i].above = re_m.above; re_refs[i].below = re_m.below; re_refs[i].ns = 0;
        for (int k = 0; k < re_m.nt; k++) if (re_m.t[k].acts & re_tbit("scene"))
            re_refs[i].scenes[re_refs[i].ns++] = re_m.t[k].scene;
    } re_m = keep; }   /* the list shows names; exit targets need the numbers */
    re_rows();
}
static char re_curfold[48];   /* the folder last opened / made: 'New room' goes into it while it is open */
static void re_fdir_path(char *b, size_t n) { char d[600]; re_roomsdir(d, sizeof d); snprintf(b, n, "%s/folders.txt", d); }   /* <rooms>/folders.txt: folders made with 'New folder' (they may still be empty), one name per line */
static int re_isopen(const char *f) { for (int k = 0; k < re_nopened; k++) if (!strcmp(re_opened[k], f)) return 1; return 0; }
static void re_rows(void) {   /* the room list: folders (sorted, + / -) with their rooms indented when open, then the rooms without a folder */
    re_nfold = 0; re_nrow = 0;
    { char fp[700], ln[64]; FILE *f; re_fdir_path(fp, sizeof fp); if ((f = fopen(fp, "r"))) { while (fgets(ln, sizeof ln, f) && re_nfold < 64) { size_t L = strlen(ln); while (L && (ln[L - 1] == '\n' || ln[L - 1] == '\r' || ln[L - 1] == ' ')) ln[--L] = 0;
          int k; for (k = 0; k < re_nfold; k++) if (!strcmp(re_foldn[k], ln)) break; if (ln[0] && k == re_nfold) snprintf(re_foldn[re_nfold++], 48, "%s", ln); } fclose(f); } }
    for (int i = 0; i < re_nfiles; i++) if (re_ffold[i][0]) { int k; for (k = 0; k < re_nfold; k++) if (!strcmp(re_foldn[k], re_ffold[i])) break; if (k == re_nfold && re_nfold < 64) snprintf(re_foldn[re_nfold++], 48, "%s", re_ffold[i]); }
    for (int a = 0; a < re_nfold; a++) for (int b = a + 1; b < re_nfold; b++) if (SDL_strcasecmp(re_foldn[b], re_foldn[a]) < 0) { char t[48]; memcpy(t, re_foldn[a], 48); memcpy(re_foldn[a], re_foldn[b], 48); memcpy(re_foldn[b], t, 48); }
    for (int k = 0; k < re_nfold; k++) { re_fopen[k] = (unsigned char)re_isopen(re_foldn[k]); re_rowk[re_nrow++] = -(k + 1);
        if (re_fopen[k]) for (int i = 0; i < re_nfiles; i++) if (!strcmp(re_ffold[i], re_foldn[k])) re_rowk[re_nrow++] = i; }
    for (int i = 0; i < re_nfiles; i++) if (!re_ffold[i][0]) re_rowk[re_nrow++] = i; }
static void re_newfolder(const char *nm) {   /* 'New folder': into folders.txt (unless it is there), open, 'New room' goes into it */
    char fp[700]; FILE *f; int have = 0; if (!nm[0]) return; re_fdir_path(fp, sizeof fp);
    for (int k = 0; k < re_nfold; k++) if (!strcmp(re_foldn[k], nm)) have = 1;
    if (!have) { char d[600]; re_roomsdir(d, sizeof d); lk_ws_mkdir(d); if ((f = fopen(fp, "a"))) { fprintf(f, "%s\n", nm); fclose(f); } }
    if (!re_isopen(nm) && re_nopened < 64) snprintf(re_opened[re_nopened++], 48, "%s", nm); snprintf(re_curfold, sizeof re_curfold, "%s", nm); re_rows(); }
static void re_toggle(int k) {   /* open / close folder k */
    if (k < 0 || k >= re_nfold) return; int w = -1; for (int q = 0; q < re_nopened; q++) if (!strcmp(re_opened[q], re_foldn[k])) w = q;
    if (w >= 0) { memmove(re_opened[w], re_opened[w + 1], (size_t)(re_nopened - w - 1) * 48); re_nopened--; if (!strcmp(re_curfold, re_foldn[k])) re_curfold[0] = 0; } else { if (re_nopened < 64) snprintf(re_opened[re_nopened++], 48, "%s", re_foldn[k]); snprintf(re_curfold, sizeof re_curfold, "%s", re_foldn[k]); }
    re_rows(); }
static char *re_json(const re_model *m, int objects);   /* (below) */
static int re_wfile(const char *path, const char *t) {   /* (bug test 2026-12-22) a room file is written beside the old one and then takes its place: a crash / full disk while saving never leaves half a room; 1 = ok */
    char tmp[920]; const size_t n = strlen(t); snprintf(tmp, sizeof tmp, "%s.tmp", path); FILE *f = fopen(tmp, "wb"); if (!f) return 0;
    int ok = fwrite(t, 1, n, f) == n; if (fclose(f)) ok = 0; if (ok && lk_file_replace(tmp, path)) ok = 0; if (!ok) remove(tmp); return ok; }
static int re_chn(void); static int re_chval(int k); static int re_chpos(const re_fig *F); static void re_chset(re_fig *F, int k);   /* the chest content list (below; 2026-12-20) */
static int re_ischest(const re_fig *F); static int re_islift(const re_fig *F); static int re_isbook(const re_fig *F); static int re_nbook(const re_fig *f, int n, int *pr);   /* (below; 2026-12-16) */
static const char *re_chname(const re_fig *F, char *b, size_t n); static void re_chstep(re_fig *F, int d); static void re_goldstep(re_fig *F, int d);
static char re_openmsg[160];   /* re_open: the room got a new number */
static int re_renfold = -1;   /* the folder being renamed (typing kind 6) */
static int re_unsaved, rs_unsaved;
static int re_retry(void);
static int re_links(int deleting, int scene);
static int re_rooms, re_actions, re_action_row;
static int re_refolder(const char *from, const char *to) {   /* every room in folder `from` -> `to` ('' = out of any folder; the rooms themselves stay), folders.txt and the open / current names follow */
    char d[600], pth[900]; re_roomsdir(d, sizeof d);
    if (!re_retry()) return 0;
    for (int i = 0; i < re_nfiles; i++) { if (strcmp(re_ffold[i], from)) continue; static re_model keep; keep = re_m;
        if (re_load(re_files[i])) { snprintf(re_m.folder, sizeof re_m.folder, "%s", to); snprintf(pth, sizeof pth, "%s/%s", d, re_files[i]); { char *t = re_json(&re_m, 1); const int ok = re_wfile(pth, t); free(t);
            if (!ok) { re_m = keep; re_nfiles = -1; re_say("Could not save!", WS_RED); return 0; } } }   /* (written to its own file: re_save would name it room_N.json) */
        re_m = keep; }
    for (int i = 0; i < re_nundo; i++) if (!strcmp(re_undo[i].folder, from))
        snprintf(re_undo[i].folder, sizeof re_undo[i].folder, "%s", to);
    if (re_have && !strcmp(re_m.folder, from)) snprintf(re_m.folder, sizeof re_m.folder, "%s", to);
    { char fp[700], ln[64], out[64][48]; int n = 0, have = 0; FILE *f; re_fdir_path(fp, sizeof fp);
      if ((f = fopen(fp, "r"))) { while (fgets(ln, sizeof ln, f) && n < 64) { size_t L = strlen(ln); while (L && (ln[L - 1] == '\n' || ln[L - 1] == '\r' || ln[L - 1] == ' ')) ln[--L] = 0; if (!ln[0]) continue;
          if (!strcmp(ln, from)) { if (!to[0]) continue; snprintf(ln, sizeof ln, "%s", to); } if (!strcmp(ln, to)) { if (have) continue; have = 1; } snprintf(out[n++], 48, "%s", ln); } fclose(f); }
      if (to[0] && !have && n < 64) snprintf(out[n++], 48, "%s", to);   /* (a renamed folder stays even when it is empty) */
      if ((f = fopen(fp, "w"))) { for (int k = 0; k < n; k++) fprintf(f, "%s\n", out[k]); fclose(f); } }
    for (int q = 0; q < re_nopened; q++) if (!strcmp(re_opened[q], from)) { if (to[0]) snprintf(re_opened[q], 48, "%s", to); else { memmove(re_opened[q], re_opened[q + 1], (size_t)(re_nopened - q - 1) * 48); re_nopened--; q--; } }
    if (!strcmp(re_curfold, from)) snprintf(re_curfold, sizeof re_curfold, "%s", to);
    re_nfiles = -1; return 1; }
static void re_setfolder(const char *f) {   /* the open room into folder f ('' = none): saved at once, the folder opens */
    snprintf(re_m.folder, sizeof re_m.folder, "%s", f); if (f[0] && !re_isopen(f) && re_nopened < 64) snprintf(re_opened[re_nopened++], 48, "%s", f);
    re_snap(); re_nfiles = -1; }
static const char *re_esc(const char *q) {   /* (bug test 2026-12-22) a name / text for the room file: quotes and backslashes of files written by other tools stay (they cut the text and broke the file); one call per AP */
    static char b[2 * sizeof ((re_fig *)0)->page[0] + 128]; size_t n = 0; for (; *q && n + 3 < sizeof b; q++) { if (*q == '"' || *q == '\\') b[n++] = '\\'; b[n++] = *q; } b[n] = 0; return b; }
static char *re_json(const re_model *m, int objects) {   /* the room file text (roomkit json; boxes = runs of one row) */
    if (!re_cat) re_cat = lkc_load(lk_or_catpath_ws());   /* bug 2026-12-18: the first save (opening the editor) came before the catalogue was loaded: re_ischest() was 0 and chests lost their content, mark, 'after_clear' and switch */
    size_t cap = 65536, n = 0; char *b = (char *)malloc(cap);
#define AP(...) do { int k_ = snprintf(b + n, cap - n, __VA_ARGS__); if (k_ < 0) k_ = 0; if (n + (size_t)k_ + 256 >= cap) { cap = cap * 2 + (size_t)k_; b = (char *)realloc(b, cap); k_ = snprintf(b + n, cap - n, __VA_ARGS__); } n += (size_t)k_; } while (0)
    AP("{\n \"about\": \"own room made in the Mod Workshop room editor\",\n \"name\": \""); for (const char *q = m->name; *q; q++) { if (*q == '"' || *q == '\\') AP("\\"); AP("%c", *q); }
    if (m->folder[0]) { AP("\",\n \"folder\": \""); for (const char *q = m->folder; *q; q++) { if (*q == '"' || *q == '\\') AP("\\"); AP("%c", *q); } }
    AP("\",\n \"room\": %d,\n", m->room); if (m->cflag >= 0) AP(" \"clear_flag\": %d,\n", m->cflag);   /* (2026-12-16) */
    if (m->has_start) AP(" \"start\": [%d, %d],\n", m->sx, m->sy);
    if (m->song[0]) { AP(" \"song\": \""); for (const char *q = m->song; *q; q++) { if (*q == '"' || *q == '\\') AP("\\"); AP("%c", *q); } AP("\",\n"); }   /* an own song of <mods>/music (2026-12-18, user: every song of the music folder) */
    else if (m->music) AP(" \"music\": %d,\n", m->music);
    if (m->below >= 0) AP(" \"below\": %d,\n", m->below);
    if (m->above >= 0) AP(" \"above\": %d,\n", m->above);   /* a ladder / a rising platform leads up there (2026-12-19) */   /* a pit fall leads there (2026-12-19) */   /* the room's music (sound id; none = the last room's music keeps playing, user 2026-12-18) */
    if (m->indoor) AP(" \"indoor\": true,\n"); if (m->indoor && m->shafts) AP(" \"shafts\": true,\n");   /* light shafts from above (indoor rooms; default off, user 2026-12-18) */   /* (2026-12-18, user) an indoor room: the light has no sun / day-night / clouds there (LK_OWNROOM v21) */
    AP(" \"template\": %d,\n \"set\": \"destel_terrace\",\n \"size\": [%d, %d],\n \"ground\": %d,\n \"boxes\": [", m->tpl, m->W, m->H, m->g);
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
    AP("],\n \"ladders\": ["); for (int i = 0; i < m->nl; i++) AP("%s[%d, %d, \"%s\", \"%s\"]", i ? ", " : "", m->l[i].x, m->l[i].y, m->l[i].nw ? "NW" : "NE", m->l[i].name);
    AP("],\n \"exits\": ["); for (int i = 0; i < m->ne; i++) { static const char *const D[5] = { "NE", "SE", "SW", "NW", "door" };
        AP("%s{\"at\": [%d, %d], \"dir\": \"%s\", \"width\": %d, %s%s%s\"to\": %d, \"to_at\": [%d, %d]", i ? ", " : "", m->e[i].x, m->e[i].y, D[m->e[i].dir], m->e[i].width, *m->e[i].look ? "\"look\": \"" : "", m->e[i].look, *m->e[i].look ? "\", " : "", m->e[i].to, m->e[i].tx, m->e[i].ty);
        if (m->e[i].hd) AP(", \"house\": true"); if (m->e[i].toe >= 0) AP(", \"to_exit\": %d", m->e[i].toe); if (m->e[i].lock) AP(", \"locked\": true"); if (m->e[i].key && m->e[i].swp > 0) AP(", \"key\": true"); if (m->e[i].swp > 0) AP(", \"switch\": %d%s", m->e[i].swp - 1, m->e[i].swoff ? ", \"open_when\": \"off\"" : ""); AP("}"); }
    if (m->nh) AP("],\n \"houses\": ["); for (int i = 0; i < m->nh; i++) { const lkr_hspec *h = &m->ho[i];   /* houses (2026-12-21) */
        AP("%s\n  {\"kit\": \"%s\", \"at\": [%d, %d], \"size\": [%d, %d], \"up\": %d, \"doors\": [", i ? "," : "", re_cat && h->kit < re_cat->nhs ? re_cat->hs[h->kit].key : "massan", h->x, h->y, h->w, h->d, h->up);
        for (int k = 0; k < h->nd; k++) AP("%s[\"%s\", %d]", k ? ", " : "", h->door[k].side ? "E" : "S", h->door[k].c); AP("], \"extras\": ["); for (int k = 0; k < h->nx; k++) { if (h->ex[k].kind == LKX_HOOD) AP("%s[\"hood\", %d, %d]", k ? ", " : "", h->ex[k].side, h->ex[k].c); else AP("%s[\"%s\", \"%s\", %d, %d]", k ? ", " : "", lkx_name[h->ex[k].kind], h->ex[k].side ? "E" : "S", h->ex[k].c, h->ex[k].fl); }
        AP("], \"windows\": [");
        for (int k = 0; k < h->nw; k++) AP("%s[\"%s\", %d, %d]", k ? ", " : "", h->win[k].side ? "E" : "S", h->win[k].c, h->win[k].fl); AP("]");
        if (h->nwood >= 0) { int c = 0; AP(", \"wood\": ["); for (int k = 0; k < 32; k++) if (h->wood >> k & 1) AP("%s%d", c++ ? ", " : "", k); AP("]"); } AP("}"); }
    AP("],\n \"walls\": ["); first = 1;   /* back walls: runs of one set per side, ["R" | "L", a0, a1, key] */
    for (int sd = 0; sd < 2; sd++) for (int a = 0; a < RE_N; ) { const int w = m->wl[sd][a]; if (!w) { a++; continue; } int a1 = a; while (a1 + 1 < RE_N && m->wl[sd][a1 + 1] == w) a1++;
        if (strncmp(re_wk[w - 1], "cave_", 5)) AP("%s[\"%s\", %d, %d, \"%s\", %d]", first ? "" : ", ", sd ? "L" : "R", a, a1, re_wk[w - 1], re_wup(m)); else AP("%s[\"%s\", %d, %d, \"%s\"]", first ? "" : ", ", sd ? "L" : "R", a, a1, re_wk[w - 1]); first = 0; a = a1 + 1; }
    AP("],\n \"wdoors\": ["); first = 1;
    for (int sd = 0; sd < 2; sd++) for (int a = 0; a < RE_N; a++) if (m->wdr[sd][a]) { AP("%s[\"%s\", %d%s]", first ? "" : ", ", sd ? "L" : "R", a, m->wdr[sd][a] == 2 ? ", 1" : ""); first = 0; }
    if (m->nwp) { AP("],\n \"wparts\": ["); for (int i = 0; i < m->nwp; i++) AP("%s[\"%s\", %d, %d, \"%s\"]", i ? ", " : "", m->wp[i].side ? "L" : "R", m->wp[i].q, m->wp[i].k, re_wpn(m->wp[i].kind)); }   /* parts of kit walls (2026-12-22) */
    AP("],\n \"figures\": [");   /* own figures (stage 1: stand, one tab 'Always'); the text has no quote / backslash (the typing filter) */
    for (int i = 0; i < m->nf; i++) { const re_fig *F = &m->f[i]; AP("%s\n  {\"fig\": \"%s\", \"at\": [%d, %d], \"face\": %d, \"name\": \"%s\", \"move\": \"%s\", \"area\": %d, ", i ? "," : "", F->fig, F->x, F->y, F->face, re_esc(F->name), F->move ? "walk" : "stand", F->area > 0 ? F->area : 2);
        if (F->move && F->speed > 0) AP("\"speed\": %d, ", F->speed);
        if (F->fight) { AP("\"fight\": true, "); if (F->wave > 0) AP("\"wave\": %d, ", F->wave); if (F->count > 1) AP("\"count\": %d, ", F->count); }   /* numbered waves + count (2026-12-16) */
        if (re_ischest(F)) { if (F->gold > 0) AP("\"gold\": %d, ", F->gold); else AP("\"item\": %d, ", F->item); if (F->after) AP("\"after_clear\": true, "); if (F->mark >= 0) AP("\"mark\": %d, ", F->mark); if (F->swp > 0) AP("\"switch\": %d, %s", F->swp - 1, F->swoff ? "\"show_when\": \"off\", " : ""); }   /* a chest (2026-12-16) */   /* a fighting enemy (2026-12-14, tools/patch_ownfoe.py) */   /* walking speed in units per frame (2026-12-13; missing = the figure's own, roomkit/figures.json) */
        if (re_isplat(F)) { AP("\"h\": %d, \"path\": [", F->ph); for (int k = 0; k < F->np; k++) AP("%s[%d, %d, %d]", k ? ", " : "", F->pt[k][0], F->pt[k][1], F->pt[k][2]); AP("], \"wait\": %d, \"loop\": \"%s\", \"speed\": %d, ", F->pwait, F->ploop ? "round" : "back", F->pspd > 1 ? 2 : 1); }   /* a moving platform (2026-12-19; tools/ownroom_compose.c lkr_pl_script) */
        if (!re_ischest(F)) { if (F->id > 0) AP("\"id\": %d, ", F->id); if (F->hid) AP("\"hidden\": true, "); if (F->swp > 0) AP("\"switch\": %d, %s", F->swp - 1, F->swoff ? "\"show_when\": \"off\", " : ""); }   /* people in scenes / that come with a switch (2026-12-28) */
        AP("\"talk\": [{\"if\": \"\", \"pages\": [");
        for (int k = 0; k < F->npage; k++) AP("%s\"%s\"", k ? ", " : "", re_esc(F->page[k])); AP("]}]}"); }
    AP("]");
    for (int pl = 0; pl < 2; pl++) { int c = 0;   /* trigger areas (2026-12-18): only when there are some; the action names from re_tacts; pl 1 = the floor switches ("plates", same actions) */
        for (int i = 0; i < m->nt && i < RE_MAXT; i++) { const re_trig *T = &m->t[i]; int first2 = 1; if ((T->plate > 0) != pl) continue;
            if (!c++) AP(pl ? ",\n \"plates\": [" : ",\n \"triggers\": [");
            if (pl) AP("%s\n  {\"at\": [%d, %d], \"kind\": \"%s\", \"do\": [", c > 1 ? "," : "", T->x0, T->y0, T->plate == 2 ? "square" : "round");
            else AP("%s\n  {\"area\": [%d, %d, %d, %d], \"do\": [", c > 1 ? "," : "", T->x0 < T->x1 ? T->x0 : T->x1, T->y0 < T->y1 ? T->y0 : T->y1, T->x0 > T->x1 ? T->x0 : T->x1, T->y0 > T->y1 ? T->y0 : T->y1);
            for (int k = 0; k < RE_NTACT; k++) if (T->acts >> k & 1) { AP("%s\"%s\"", first2 ? "" : ", ", re_tacts[k].json); first2 = 0; }
            AP("]"); if (T->swp > 0) AP(", \"switch\": %d", T->swp - 1); if (T->scene > 0) AP(", \"scene\": %d", T->scene); if (pl && T->hold == 1) AP(", \"hold\": true"); if (pl && T->hold == 2) AP(", \"mode\": \"toggle\"");
            if (T->npage > 0) { AP(", \"text\": ["); for (int k = 0; k < T->npage; k++) AP("%s\"%s\"", k ? ", " : "", re_esc(T->page[k])); AP("]"); }   /* the 'text' pages (2026-12-18; kept while the action is off, the game reads them only with it) */
            AP("}"); }
        if (c) AP("]"); }
    AP("\n}\n");
#undef AP
    return b;
}
static int re_load(const char *file) {   /* a room file -> the model (boxes -> heights, forests -> single elements) */
    char p[900]; FILE *f; long n; char *t; lkj *j, *a, *e; re_model *m = &re_m;
    char d[600]; re_roomsdir(d, sizeof d); snprintf(p, sizeof p, "%s/%s", d, file);
    if (!(f = fopen(p, "rb"))) return 0; fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); t = (char *)calloc(1, (size_t)n + 1); if (fread(t, 1, (size_t)n, f) != (size_t)n) { fclose(f); free(t); return 0; } fclose(f);
    if (!re_mx) re_mx = SDL_CreateMutex(); SDL_LockMutex(re_mx); lkj_p = t; j = lkj_val(); SDL_UnlockMutex(re_mx); if (!j || j->t != 4 || !lkj_get(j, "size")) { lkj_free(j); free(t); return 0; }   /* (bug test 2026-12-22) an empty / damaged file is no room (it became an empty room 900 and could be saved over the real one) */
    memset(m, 0, sizeof *m);   /* (the composer thread parses with the same reader) */
    a = lkj_get(j, "size"); m->W = lkj_i(a, 0, 24); m->H = lkj_i(a, 1, 24); if (m->W < 4) m->W = 4; if (m->H < 4) m->H = 4; if (m->W > RE_N) m->W = RE_N; if (m->H > RE_N) m->H = RE_N;
    a = lkj_get(j, "start");
    if (a && a->t == 3) {
        m->sx = lkj_i(a, 0, -99); m->sy = lkj_i(a, 1, -99);
        m->has_start = m->sx >= -12 && m->sy >= -12 && m->sx < LKR_N - 12 && m->sy < LKR_N - 12;
    }
    e = lkj_get(j, "ground"); m->g = e && e->t == 1 ? (int)e->n : 1; e = lkj_get(j, "room"); m->room = e && e->t == 1 ? (int)e->n : 900; e = lkj_get(j, "template"); m->tpl = e && e->t == 1 ? (int)e->n : 726;
    e = lkj_get(j, "name"); snprintf(m->name, sizeof m->name, "%s", e && e->s ? e->s : file);
    e = lkj_get(j, "folder"); snprintf(m->folder, sizeof m->folder, "%s", e && e->s ? e->s : "");
    e = lkj_get(j, "below"); m->below = e && e->t == 1 && e->n > 0 ? (int)e->n : -1;   /* 2026-12-19 */
    e = lkj_get(j, "above"); m->above = e && e->t == 1 && e->n > 0 ? (int)e->n : -1;
    e = lkj_get(j, "music"); m->music = e && e->t == 1 && e->n >= 1 && e->n <= 0x2F ? (int)e->n : 0;
    e = lkj_get(j, "song"); snprintf(m->song, sizeof m->song, "%s", e && e->s ? e->s : "");
    e = lkj_get(j, "indoor"); m->indoor = e && e->t == 5; e = lkj_get(j, "shafts"); m->shafts = e && e->t == 5;
    e = lkj_get(j, "clear_flag"); m->cflag = e && e->t == 1 && e->n >= 0 && e->n < 208 ? (int)e->n : -1;
    for (int x = 0; x < RE_N; x++) for (int y = 0; y < RE_N; y++) m->h[x][y] = (uint8_t)m->g;
    for (e = (a = lkj_get(j, "boxes")) ? a->v : NULL; e; e = e->next) for (int y = lkj_i(e, 1, 0); y <= lkj_i(e, 3, -1); y++) for (int x = lkj_i(e, 0, 0); x <= lkj_i(e, 2, -1); x++) if (x >= 0 && y >= 0 && x < RE_N && y < RE_N) m->h[x][y] = (uint8_t)lkj_i(e, 4, m->g);
    for (e = (a = lkj_get(j, "holes")) ? a->v : NULL; e; e = e->next) for (int y = lkj_i(e, 1, 0); y <= lkj_i(e, 3, -1); y++) for (int x = lkj_i(e, 0, 0); x <= lkj_i(e, 2, -1); x++) if (x >= 0 && y >= 0 && x < RE_N && y < RE_N) m->h[x][y] = 0;   /* no floor */
    for (e = (a = lkj_get(j, "grounds")) ? a->v : NULL; e; e = e->next) { lkj *k = lkj_at(e, 4); const int gq = k && k->s ? re_gid(k->s) : 0;
        for (int y = lkj_i(e, 1, 0); y <= lkj_i(e, 3, -1); y++) for (int x = lkj_i(e, 0, 0); x <= lkj_i(e, 2, -1); x++) if (x >= 0 && y >= 0 && x < RE_N && y < RE_N) m->gd[x][y] = (uint8_t)gq; }
    for (e = (a = lkj_get(j, "stairs")) ? a->v : NULL; e && m->ns < 16; e = e->next) { re_stair *s = &m->s[m->ns++]; lkj *nm = lkj_at(e, 3); s->x = lkj_i(e, 0, 0); s->y = lkj_i(e, 1, 0); s->top = lkj_i(e, 2, 5); snprintf(s->name, sizeof s->name, "%s", nm && nm->s ? nm->s : "v1"); }
    for (e = (a = lkj_get(j, "ladders")) ? a->v : NULL; e && m->nl < 16; e = e->next) { re_ladder *L = &m->l[m->nl++]; lkj *dd = lkj_at(e, 2), *nm = lkj_at(e, 3); L->x = lkj_i(e, 0, 0); L->y = lkj_i(e, 1, 0); L->nw = dd && dd->s && !strcmp(dd->s, "NW"); snprintf(L->name, sizeof L->name, "%s", nm && nm->s ? nm->s : ""); }
    for (e = (a = lkj_get(j, "place")) ? a->v : NULL; e && m->np < RE_MAXP; e = e->next) { re_place *q = &m->p[m->np++]; lkj *el = lkj_get(e, "el"), *at = lkj_get(e, "at"); snprintf(q->el, sizeof q->el, "%s", el && el->s ? el->s : "pine"); q->x = lkj_i(at, 0, 0); q->y = lkj_i(at, 1, 0); }
    for (e = (a = lkj_get(j, "forest")) ? a->v : NULL; e; e = e->next) { lkj *el = lkj_get(e, "el"), *rc = lkj_get(e, "rect"), *st = lkj_get(e, "step"); int s1 = st && st->t == 1 ? (int)st->n : 1;
        for (int y = lkj_i(rc, 1, 0); y <= lkj_i(rc, 3, -1); y += s1) for (int x = lkj_i(rc, 0, 0); x <= lkj_i(rc, 2, -1); x += s1) if (m->np < RE_MAXP) { re_place *q = &m->p[m->np++]; snprintf(q->el, sizeof q->el, "%s", el && el->s ? el->s : "pine"); q->x = x; q->y = y; } }
    for (e = (a = lkj_get(j, "exits")) ? a->v : NULL; e && m->ne < 16; e = e->next) { re_exit *q = &m->e[m->ne++]; memset(q, 0, sizeof *q); lkj *at = lkj_get(e, "at"), *dd = lkj_get(e, "dir"), *w = lkj_get(e, "width"), *lk = lkj_get(e, "look"), *to = lkj_get(e, "to"), *ta = lkj_get(e, "to_at");
        q->x = lkj_i(at, 0, 0); q->y = lkj_i(at, 1, 0); q->dir = lkr_dir(dd && dd->s ? dd->s : NULL); q->width = w && w->t == 1 ? (int)w->n : 1; snprintf(q->look, sizeof q->look, "%s", lk && lk->s ? lk->s : "");
        q->to = to && to->t == 1 ? (int)to->n : 726; q->tx = lkj_i(ta, 0, 0); q->ty = lkj_i(ta, 1, 0); { lkj *te = lkj_get(e, "to_exit"); q->toe = te && te->t == 1 ? (int)te->n : -1; } { lkj *hd = lkj_get(e, "house"); q->hd = hd && hd->t == 5; } { lkj *lo = lkj_get(e, "locked"); q->lock = lo && lo->t == 5; } { lkj *ky = lkj_get(e, "key"); q->key = ky && ky->t == 5; } { lkj *sw = lkj_get(e, "switch"), *ow = lkj_get(e, "open_when"); q->swp = sw && sw->t == 1 && sw->n >= 0 && sw->n < 208 ? (int)sw->n + 1 : 0; q->swoff = ow && ow->s && !strcmp(ow->s, "off"); } }
    if (!re_cat) re_cat = lkc_load(lk_or_catpath_ws());   /* (the kit names) */
    for (e = (a = lkj_get(j, "houses")) ? a->v : NULL; e && m->nh < 16; e = e->next) if (re_cat && lkr_h_read(re_cat, e, &m->ho[m->nh])) m->nh++;
    for (e = (a = lkj_get(j, "walls")) ? a->v : NULL; e; e = e->next) { lkj *sd = lkj_at(e, 0), *k = lkj_at(e, 3); const int side = sd && sd->s && sd->s[0] == 'L', w = k && k->s ? re_wid(k->s) : 0;
        for (int q = lkj_i(e, 1, 0); q <= lkj_i(e, 2, -1); q++) if (q >= 0 && q < RE_N) m->wl[side][q] = (uint8_t)w; if (lkj_i(e, 4, 0) > 0) m->wup = lkj_i(e, 4, 6) < 4 ? 4 : lkj_i(e, 4, 6) > 14 ? 14 : lkj_i(e, 4, 6); }
    for (e = (a = lkj_get(j, "wparts")) ? a->v : NULL; e && m->nwp < 96; e = e->next) { lkj *sd = lkj_at(e, 0), *k = lkj_at(e, 3); int kd = -1; for (int i = 0; i < RE_NWP; i++) if (k && k->s && !strcmp(k->s, re_wpn(i))) kd = i;
        const int q = lkj_i(e, 1, -1); if (kd < 0 || q < 0 || q >= RE_N) continue; lkr_wpart *P = &m->wp[m->nwp++]; P->side = (int8_t)(sd && sd->s && sd->s[0] == 'L'); P->q = (int8_t)q; P->k = (int8_t)lkj_i(e, 2, 0); P->kind = (int8_t)kd; }
    for (e = (a = lkj_get(j, "figures")) ? a->v : NULL; e && m->nf < RE_MAXF; e = e->next) { re_fig *F = &m->f[m->nf]; lkj *fk = lkj_get(e, "fig"), *at = lkj_get(e, "at"), *fc = lkj_get(e, "face"), *nm = lkj_get(e, "name"), *tk = lkj_get(e, "talk");
        if (!fk || !fk->s) continue; memset(F, 0, sizeof *F); snprintf(F->fig, sizeof F->fig, "%s", fk->s); F->x = lkj_i(at, 0, 0); F->y = lkj_i(at, 1, 0); F->face = fc && fc->t == 1 ? ((int)fc->n & 3) : 2; snprintf(F->name, sizeof F->name, "%s", nm && nm->s ? nm->s : "");
        { lkj *mv = lkj_get(e, "move"), *ar = lkj_get(e, "area"); F->move = mv && mv->s && !strcmp(mv->s, "walk"); F->area = ar && ar->t == 1 ? (int)ar->n : 2; if (F->area < 1 || F->area > 6) F->area = 2; }   /* stage 2 (2026-12-12): walks around */
        { lkj *sp = lkj_get(e, "speed"); F->speed = sp && sp->t == 1 ? (int)sp->n : 0; }   /* 0 = the figure's own speed */
        { lkj *ft = lkj_get(e, "fight"), *wv = lkj_get(e, "wave"), *cn = lkj_get(e, "count"); F->fight = ft && ft->t == 5; re_miroset(F); F->wave = !F->fight ? 0 : wv && wv->t == 5 ? 1 : wv && wv->t == 1 ? (wv->n < 0 ? 0 : wv->n > 9 ? 9 : (int)wv->n) : 0; F->count = cn && cn->t == 1 ? (cn->n < 1 ? 1 : cn->n > 20 ? 20 : (int)cn->n) : 1; }   /* (old files: "wave": true = wave 1) */
        { lkj *it = lkj_get(e, "item"), *gd = lkj_get(e, "gold"), *af = lkj_get(e, "after_clear"), *mk = lkj_get(e, "mark"); F->gold = gd && gd->t == 1 ? (int)gd->n : 0; F->item = F->gold > 0 ? 0x3A : it && it->t == 1 ? (int)it->n : 0x3F; F->after = af && af->t == 5; F->mark = mk && mk->t == 1 ? (int)mk->n : -1; { lkj *sw = lkj_get(e, "switch"), *sh = lkj_get(e, "show_when"); F->swp = sw && sw->t == 1 && sw->n >= 0 && sw->n < 208 ? (int)sw->n + 1 : 0; F->swoff = sh && sh->s && !strcmp(sh->s, "off"); } }   /* chests (2026-12-16) */   /* fighting enemy (2026-12-14) */
        { lkj *q1 = lkj_get(e, "id"), *q2 = lkj_get(e, "hidden"); F->id = q1 && q1->t == 1 && q1->n > 0 ? (int)q1->n : 0; F->hid = q2 && q2->t == 5; }
        { lkj *ph = lkj_get(e, "h"), *pa = lkj_get(e, "path"), *wt = lkj_get(e, "wait"), *lp = lkj_get(e, "loop"), *sp = lkj_get(e, "speed"), *pe2;   /* a moving platform (2026-12-19) */
          F->ph = ph && ph->t == 1 ? (int)ph->n : -1; F->pwait = wt && wt->t == 1 ? (int)wt->n : 60; F->ploop = lp && lp->s && !strcmp(lp->s, "round"); F->pspd = sp && sp->t == 1 && sp->n >= 2 ? 2 : 1;
          for (pe2 = pa && pa->t == 3 ? pa->v : NULL; pe2 && F->np < 16; pe2 = pe2->next) { F->pt[F->np][0] = lkj_i(pe2, 0, 0); F->pt[F->np][1] = lkj_i(pe2, 1, 0); F->pt[F->np][2] = lkj_i(pe2, 2, 0); F->np++; } }
        { lkj *t0 = tk && tk->t == 3 ? tk->v : NULL, *pg = t0 ? lkj_get(t0, "pages") : NULL, *pe; for (pe = pg && pg->t == 3 ? pg->v : NULL; pe && F->npage < RE_FPG; pe = pe->next) if (pe->s) snprintf(F->page[F->npage++], sizeof F->page[0], "%s", pe->s); }
        m->nf++; }
    for (e = (a = lkj_get(j, "wdoors")) ? a->v : NULL; e; e = e->next) { lkj *sd = lkj_at(e, 0); const int side = sd && sd->s && sd->s[0] == 'L', q = lkj_i(e, 1, -1); if (q >= 0 && q < RE_N) m->wdr[side][q] = lkj_i(e, 2, 0) == 1 ? 2 : 1; }
    for (e = (a = lkj_get(j, "triggers")) ? a->v : NULL; e && m->nt < RE_MAXT; e = e->next) { lkj *ar = lkj_get(e, "area"), *dd = lkj_get(e, "do"), *de; re_trig *T = &m->t[m->nt];   /* trigger areas (2026-12-18): actions the editor does not know are dropped (a newer file) */
        int x0 = lkj_i(ar, 0, -1), y0 = lkj_i(ar, 1, -1), x1 = lkj_i(ar, 2, -1), y1 = lkj_i(ar, 3, -1); if (x1 < x0) { const int t2 = x0; x0 = x1; x1 = t2; } if (y1 < y0) { const int t2 = y0; y0 = y1; y1 = t2; }
        if (x0 < 0 || y0 < 0 || x1 >= RE_N || y1 >= RE_N) continue; T->x0 = x0; T->y0 = y0; T->x1 = x1; T->y1 = y1; T->acts = 0; T->plate = 0; T->hold = 0;
        for (de = dd && dd->t == 3 ? dd->v : NULL; de; de = de->next) for (int k = 0; k < RE_NTACT; k++) if (de->s && !strcmp(de->s, re_tacts[k].json)) T->acts |= 1 << k;
        { lkj *sn = lkj_get(e, "scene"); T->scene = sn && sn->t == 1 ? (int)sn->n : 0; } { lkj *sw = lkj_get(e, "switch"); T->swp = sw && sw->t == 1 && sw->n >= 0 && sw->n < 208 ? (int)sw->n + 1 : 0; }
        re_tload_pages(T, e); m->nt++; }
    for (e = (a = lkj_get(j, "plates")) ? a->v : NULL; e && m->nt < RE_MAXT; e = e->next) { lkj *at = lkj_get(e, "at"), *dd = lkj_get(e, "do"), *kd = lkj_get(e, "kind"), *sw = lkj_get(e, "switch"), *hd = lkj_get(e, "hold"), *de; re_trig *T = &m->t[m->nt];   /* floor switches (2026-12-18): one cell, the same actions as an area */
        const int x0 = lkj_i(at, 0, -1), y0 = lkj_i(at, 1, -1); if (x0 < 0 || y0 < 0 || x0 >= RE_N || y0 >= RE_N) continue;
        T->x0 = T->x1 = x0; T->y0 = T->y1 = y0; T->plate = kd && kd->s && !strcmp(kd->s, "square") ? 2 : 1; T->hold = hd && hd->t == 5 ? 1 : 0; { lkj *md = lkj_get(e, "mode"); if (md && md->s && !strcmp(md->s, "toggle")) T->hold = 2; } T->swp = sw && sw->t == 1 && sw->n >= 0 && sw->n < 208 ? (int)sw->n + 1 : 0; T->acts = dd ? 0 : re_tbit("switch_on"); { lkj *sn = lkj_get(e, "scene"); T->scene = sn && sn->t == 1 ? (int)sn->n : 0; }
        for (de = dd && dd->t == 3 ? dd->v : NULL; de; de = de->next) for (int k = 0; k < RE_NTACT; k++) if (de->s && !strcmp(de->s, re_tacts[k].json)) T->acts |= 1 << k;
        re_tload_pages(T, e); m->nt++; }
    lkj_free(j); free(t); return 1;
}
static int re_freenum(void) {   /* the next room number nothing uses: no room, no file of that name, no deleted room (bug test 2026-12-22: exits that led into a deleted room led into the next new one) */
    char d[600], f[700], w[64]; struct stat st; int nr = 1024; if (re_nfiles < 0) re_scan(); re_roomsdir(d, sizeof d);
    for (;; nr++) { int used = 0; snprintf(w, sizeof w, "room_%d.json", nr); for (int i = 0; i < re_nfiles && !used; i++) used = re_froom[i] == nr || !strcmp(re_files[i], w);
        if (used) continue; snprintf(f, sizeof f, "%s/%s.deleted", d, w); if (stat(f, &st) != 0) return nr; } }
static void re_newroom(void) {
    re_model *m = &re_m;   /* new rooms get numbers from 1024 on (own rooms 816..32767, LK_OWNROOM v10) */
    if (re_nfiles < 0) re_scan();
    memset(m, 0, sizeof *m); m->room = re_freenum(); m->cflag = -1; m->below = m->above = -1;   /* (bug test 2026-12-22: were 0 = every new room led up and down into room 0) */
    m->tpl = 726; m->W = 24; m->H = 24; m->g = 1; snprintf(m->name, sizeof m->name, "%s %d", lk_ws_tr("New room"), m->room);
    if (re_curfold[0] && re_isopen(re_curfold)) snprintf(m->folder, sizeof m->folder, "%s", re_curfold);   /* (2026-12-13: into the open folder last opened / made) */
    for (int x = 0; x < RE_N; x++) for (int y = 0; y < RE_N; y++) m->h[x][y] = 1;
}
static void re_marks_io(uint8_t *used, int write) {   /* <rooms>/marks_used.txt (2026-12-16, user: a deleted chest / room must not give its number to a new one - old saves remember it): read = mark every listed number; write = the list = used[] */
    char d[600], f[700]; FILE *fp; re_roomsdir(d, sizeof d); snprintf(f, sizeof f, "%s/marks_used.txt", d);
    if (!write) { char ln[64]; int v; if ((fp = fopen(f, "r"))) { while (fgets(ln, sizeof ln, fp)) if (ln[0] != '#' && sscanf(ln, "%d", &v) == 1 && v >= 0 && v < 208) used[v] = 1; fclose(fp); } return; }   /* (line by line: the # comment line stopped a plain fscanf at once - bug test 2026-12-16) */
    lk_ws_mkdir(d); if ((fp = fopen(f, "w"))) { fprintf(fp, "# numbers of 'room cleared' / opened-chest marks ever given in this mod (never given again; saves remember them)\n"); for (int v = 0; v < 208; v++) if (used[v]) fprintf(fp, "%d\n", v); fclose(fp); }
}
/* SWITCHES (2026-12-18, user: 'like the RPG Maker: switches on / off'; floor switches and trigger areas turn them on / off, exits and chests in ANY room wait for them):
   a switch = a number 0..207 of the saved pool (the same numbers as 'room cleared' / opened-chest marks; once given never given again: marks_used.txt), its name in <rooms>/switches.txt */
static char re_swn[208][48]; static int re_swl;   /* names ("" = not a switch of this mod), read once */
static void re_sw_io(int write) {
    char d[600], f[700]; FILE *fp; re_roomsdir(d, sizeof d); snprintf(f, sizeof f, "%s/switches.txt", d);
    if (!write) { char ln[160]; int v, o; memset(re_swn, 0, sizeof re_swn); re_swl = 1;
        if ((fp = fopen(f, "r"))) { while (fgets(ln, sizeof ln, fp)) if (ln[0] != '#' && sscanf(ln, "%d %n", &v, &o) == 1 && v >= 0 && v < 208) { char *e = ln + o; size_t L = strlen(e); while (L && (e[L - 1] == '\n' || e[L - 1] == '\r' || e[L - 1] == ' ')) e[--L] = 0; snprintf(re_swn[v], sizeof re_swn[v], "%s", *e ? e : "?"); } fclose(fp); }
        return; }
    lk_ws_mkdir(d); if ((fp = fopen(f, "w"))) { fprintf(fp, "# switches of this mod: number (the saved bit) and name\n"); for (int v = 0; v < 208; v++) if (re_swn[v][0]) fprintf(fp, "%d %s\n", v, re_swn[v]); fclose(fp); }
}
static const char *re_sw_name(int n) { static char b[64]; if (!re_swl) re_sw_io(0); if (n >= 0 && n < 208 && re_swn[n][0]) return re_swn[n]; snprintf(b, sizeof b, "%s %d", lk_ws_tr("Switch"), n + 1); return b; }
static int re_sw_new(void) {   /* a new switch: the lowest number nothing uses (kept for good: saves remember it) */
    static uint8_t used[208]; memset(used, 0, sizeof used); re_marks_io(used, 0); if (!re_swl) re_sw_io(0);
    for (int v = 0; v < 208; v++) if (re_swn[v][0]) used[v] = 1;
    if (re_m.cflag >= 0 && re_m.cflag < 208) used[re_m.cflag] = 1; for (int k = 0; k < re_m.nf; k++) if (re_m.f[k].mark >= 0 && re_m.f[k].mark < 208) used[re_m.f[k].mark] = 1;
    int v = 0, cnt = 0; while (v < 208 && used[v]) v++; if (v >= 208) { re_say("All 208 numbers for switches and marks are taken.", WS_RED); return -1; }
    for (int q = 0; q < 208; q++) cnt += re_swn[q][0] != 0;
    snprintf(re_swn[v], sizeof re_swn[v], "%s %d", lk_ws_tr("Switch"), cnt + 1); re_sw_io(1); used[v] = 1; re_marks_io(used, 1); return v;
}
static int re_sw_list(int *L) { int n = 0; if (!re_swl) re_sw_io(0); for (int v = 0; v < 208; v++) if (re_swn[v][0]) L[n++] = v; return n; }
static void re_sw_step(int *swp, int *swoff, int d) {   /* the switch chooser: (no switch) -> each switch (with swoff: 'is on', 'is off') -> 'New switch' (makes one) -> (no switch) ... */
    int L[208]; const int n = re_sw_list(L), per = swoff ? 2 : 1, np = 1 + n * per + 1; int pos = 0;
    for (int i = 0; i < n; i++) if (*swp == L[i] + 1) pos = 1 + i * per + (swoff && *swoff ? 1 : 0);
    pos = (pos + d + np) % np; if (d < 0 && pos == np - 1) pos = np - 2;   /* (bug test: going back never makes a new switch; only 'next' after the last one does) */
    if (pos == 0) { *swp = 0; if (swoff) *swoff = 0; return; }
    if (pos == np - 1) { const int v = re_sw_new(); if (v >= 0) { *swp = v + 1; if (swoff) *swoff = 0; re_say("New switch made. Click its name to rename it.", WS_GREEN); } else *swp = 0; return; }
    *swp = L[(pos - 1) / per] + 1; if (swoff) *swoff = (pos - 1) % per;
}
static void re_sw_text(char *b, size_t bn, int swp, const int *swoff) {   /* the chooser's text */
    if (swp <= 0) { snprintf(b, bn, "%s", lk_ws_tr(swoff ? "(always)" : "(no switch)")); return; }
    if (swoff) snprintf(b, bn, "%s %s", re_sw_name(swp - 1), lk_ws_tr(*swoff ? "is off" : "is on")); else snprintf(b, bn, "%s", re_sw_name(swp - 1));
}
static int re_sw_inuse(int v, int skip_exit) {   /* (2026-12-20, user: 'Key door 6, 7 ... counts up every time'): switch v is used by this room (but exit skip_exit) or another room file */
    for (int i = 0; i < re_m.ne; i++) if (i != skip_exit && re_m.e[i].swp == v + 1) return 1;
    for (int i = 0; i < re_m.nt; i++) if (re_m.t[i].swp == v + 1) return 1;
    for (int i = 0; i < re_m.nf; i++) if (re_m.f[i].swp == v + 1) return 1;
    if (re_nfiles < 0) re_scan();
    static re_model keep; keep = re_m; int used = 0;
    for (int i = 0; i < re_nfiles && !used; i++) { if (re_froom[i] == keep.room) continue; if (!re_load(re_files[i])) continue;
        for (int k = 0; k < re_m.ne && !used; k++) used = re_m.e[k].swp == v + 1;
        for (int k = 0; k < re_m.nt && !used; k++) used = re_m.t[k].swp == v + 1;
        for (int k = 0; k < re_m.nf && !used; k++) used = re_m.f[k].swp == v + 1; }
    re_m = keep; return used;
}
static void re_marks_keep(void) {   /* after a save: this room's numbers go into the list (kept even when the chest / room is deleted later) */
    static uint8_t u[208]; int add = 0; memset(u, 0, sizeof u); re_marks_io(u, 0);
    if (re_m.cflag >= 0 && re_m.cflag < 208 && !u[re_m.cflag]) { u[re_m.cflag] = 1; add = 1; }
    for (int k = 0; k < re_m.nf; k++) if (re_m.f[k].mark >= 0 && re_m.f[k].mark < 208 && !u[re_m.f[k].mark]) { u[re_m.f[k].mark] = 1; add = 1; }
    { int L[208]; const int n = re_sw_list(L); for (int k = 0; k < n; k++) if (!u[L[k]]) { u[L[k]] = 1; add = 1; } }   /* (2026-12-18: the switches too) */
    if (add) re_marks_io(u, 1);
}
static void re_needflag(void) {   /* 2026-12-16: the room's 'cleared' bit (a locked exit or a chest that appears when cleared) and every chest's 'opened' mark: the lowest numbers 0..207 no other room of the list uses (kept for good: saves remember them) */
    int need = 0, nch = 0; for (int i = 0; i < re_m.ne; i++) need |= re_m.e[i].lock;
    for (int i = 0; i < re_m.nt; i++) if (re_m.t[i].acts & re_tbit("fight")) need = 1;   /* a 'fight' trigger area (2026-12-18): a cleared room stays open (the game checks the room's clear flag) */
    for (int i = 0; i < re_m.nf; i++) if (re_ischest(&re_m.f[i])) { if (re_m.f[i].after) need = 1; if (re_m.f[i].mark < 0) nch++; }
    if ((!need || re_m.cflag >= 0) && !nch) return;
    if (re_nfiles < 0) re_scan();
    static uint8_t used[208]; memset(used, 0, sizeof used); static re_model keep; keep = re_m; re_marks_io(used, 0);   /* (2026-12-16: every number ever given stays taken: <rooms>/marks_used.txt) */
    for (int i = 0; i < re_nfiles; i++) { if (re_froom[i] == keep.room) continue; if (!re_load(re_files[i])) continue;
        if (re_m.cflag >= 0 && re_m.cflag < 208) used[re_m.cflag] = 1; for (int k = 0; k < re_m.nf; k++) if (re_m.f[k].mark >= 0 && re_m.f[k].mark < 208) used[re_m.f[k].mark] = 1; }
    re_m = keep; if (re_m.cflag >= 0 && re_m.cflag < 208) used[re_m.cflag] = 1; for (int k = 0; k < re_m.nf; k++) if (re_m.f[k].mark >= 0 && re_m.f[k].mark < 208) used[re_m.f[k].mark] = 1;
    int f = 0, full = 0;
    if (need && re_m.cflag < 0) { while (f < 208 && used[f]) f++; if (f < 208) { re_m.cflag = f; used[f] = 1; } else full = 1; }
    for (int k = 0; k < re_m.nf; k++) if (re_ischest(&re_m.f[k]) && re_m.f[k].mark < 0) { while (f < 208 && used[f]) f++; if (f < 208) { re_m.f[k].mark = f; used[f] = 1; } else full = 1; }
    if (full) re_say("All 208 marks for 'room cleared' and opened chests are taken: some will not be remembered.", WS_GOLD);
}
static int re_open(int i) {   /* (bug test 2026-12-22) opens file i of the list for editing.  Every change is saved as room_<number>.json, so a shared file with another name takes that name; is its number taken by another room it gets the next free one (a mere click on a shared room wrote over the own room of the same number) */
    if (!re_retry() || i < 0 || i >= re_nfiles || !re_load(re_files[i])) return 0;
    char d[600], a[900], b[900], want[64]; int taken = 0; re_roomsdir(d, sizeof d); snprintf(want, sizeof want, "room_%d.json", re_m.room); if (!strcmp(want, re_files[i])) return 1;
    for (int q = 0; q < re_nfiles; q++) if (q != i && !strcmp(re_files[q], want)) taken = 1;
    if (taken) { const int old = re_m.room; const int nr = re_freenum();
        re_m.room = nr; re_m.cflag = -1; for (int k = 0; k < re_m.nf; k++) re_m.f[k].mark = -1; snprintf(want, sizeof want, "room_%d.json", nr); snprintf(re_openmsg, sizeof re_openmsg, "%s %d > %d", lk_ws_tr("This room number was taken, the room has a new one:"), old, nr); }
    snprintf(a, sizeof a, "%s/%s", d, re_files[i]); snprintf(b, sizeof b, "%s/%s", d, want); rename(a, b); re_nfiles = -1; return 1;
}
static int re_openany(int first) {   /* file `first`, else the next one that can be read; 0 = none */
    const int n = re_nfiles; for (int k = 0; k < n; k++) if (re_open((first + k) % n)) return 1; return 0; }
static int re_save(char *path, size_t pn) {
    char d[600], fn[64]; re_roomsdir(d, sizeof d); re_needflag(); lk_ws_mkdir(d); snprintf(fn, sizeof fn, "room_%d.json", re_m.room); snprintf(path, pn, "%s/%s", d, fn);
    char *t = re_json(&re_m, 1); const int ok = re_wfile(path, t); free(t);
    if (ok) { extern void lk_or_touch(int room); re_marks_keep(); lk_or_touch(re_m.room); }   /* 2026-12-16: numbers kept for good; the game enters this room again if Nigel stands in it */
    if (ok && re_nfiles >= 0) { int k = -1; const char *b = strrchr(path, '/'); b = b ? b + 1 : path; for (int i = 0; i < re_nfiles; i++) if (!strcmp(re_files[i], b)) k = i; if (k < 0) re_nfiles = -1; else re_fsel = k; }
    re_unsaved = !ok;
    return ok;
}
static int rs_retry(void);
static int re_retry(void) {
    char p[900];
    if ((re_unsaved && !re_save(p, sizeof p)) || !rs_retry()) {
        re_rooms = re_actions = 0;
        if (re_focus == 2) re_focus = 0;
        re_say("Could not save!", WS_RED);
        return 0;
    }
    return 1;
}

static void re_opensay(void) { for (int i = 0; i < re_nfiles; i++) if (re_froom[i] == re_m.room) re_fsel = i;   /* (the list may be a new one) */
    if (re_openmsg[0]) { snprintf(re_msg, sizeof re_msg, "%s", re_openmsg); re_msgc = WS_GOLD; re_openmsg[0] = 0; } }
/* ---------- edits ---------- */
static void re_offholes(const re_model *o) {   /* (2026-12-22) after an edit, o = the state before it: what has no floor any more goes, undo brings it back.  Objects, floor switches, ladders and houses on a hole were left out by the composer unseen (and came back with the next floor); stairs floated: they go when one of their cells BECOMES a hole (a stair set beside an old hole stays) */
    re_model *m = &re_m; int n = 0;
#define RE_NOFLOOR(x, y) ((x) >= 0 && (y) >= 0 && (x) < m->W && (y) < m->H && !m->h[x][y])
#define RE_NEWHOLE(x, y) (RE_NOFLOOR(x, y) && (x) < o->W && (y) < o->H && o->h[x][y])
    for (int i = m->np - 1; i >= 0; i--) if (RE_NOFLOOR(m->p[i].x, m->p[i].y)) { memmove(&m->p[i], &m->p[i + 1], (size_t)(m->np - i - 1) * sizeof m->p[0]); m->np--; n++; }
    for (int i = m->nt - 1; i >= 0; i--) if (m->t[i].plate && RE_NOFLOOR(m->t[i].x0, m->t[i].y0)) { re_tdel(i); n++; }
    for (int i = m->nl - 1; i >= 0; i--) { const re_ladder *L = &m->l[i]; if (RE_NOFLOOR(L->x, L->y) || RE_NOFLOOR(L->x - !!L->nw, L->y - !L->nw)) { memmove(&m->l[i], &m->l[i + 1], (size_t)(m->nl - i - 1) * sizeof m->l[0]); m->nl--; n++; } }
    for (int i = m->ns - 1; i >= 0; i--) { const re_stair *S = &m->s[i]; const int w = 2 + re_stcar(S), len = re_stlen(o, S); int bad = 0;   /* its cells and the edge of the floor above (y - 1) */
        for (int y = S->y - 1; y < S->y + len && !bad; y++) for (int x = S->x; x < S->x + w; x++) if (RE_NEWHOLE(x, y)) bad = 1;
        if (bad) { memmove(&m->s[i], &m->s[i + 1], (size_t)(m->ns - i - 1) * sizeof m->s[0]); m->ns--; n++; } }
    for (int i = m->nh - 1; i >= 0; i--) if (RE_NOFLOOR(m->ho[i].x, m->ho[i].y)) { for (int k = 0; k < m->ho[i].nd; k++) re_hexdel(re_hexit(&m->ho[i], k)); memmove(&m->ho[i], &m->ho[i + 1], (size_t)(m->nh - i - 1) * sizeof m->ho[0]); m->nh--; re_hoi = -1; re_hpop = 0; n++; }
    if (n) re_say("What stood there is taken out (no floor there any more).", WS_GOLD);
#undef RE_NOFLOOR
#undef RE_NEWHOLE
}
static void re_snap(void) {   /* after an edit: a new undo step */
    { const int n0 = re_m.nf; int j = 0;   /* bug test 2026-12-12: figures outside the room (size made smaller) or on a hole go (the game left them out unseen); undo brings them back */
      for (int i = 0; i < re_m.nf; i++) { const re_fig *F = &re_m.f[i]; if (F->x >= 0 && F->y >= 0 && F->x < re_m.W && F->y < re_m.H && (re_m.h[F->x][F->y] || re_isplat(F))) { if (j != i) re_m.f[j] = *F; j++; } }   /* (bug test 2026-12-19: a moving platform may hover over a hole) */
      { int mx = 0; for (int i = 0; i < j; i++) if (re_m.f[i].id > mx) mx = re_m.f[i].id; for (int i = 0; i < j; i++) if (!re_m.f[i].id && !re_ischest(&re_m.f[i]) && !re_islift(&re_m.f[i]) && !re_isplat(&re_m.f[i])) re_m.f[i].id = ++mx; }   /* every person has a number for scenes (2026-12-28) */
      re_m.nf = j; if (j < n0) { re_fpi = -1; re_fpop = 0; re_say("Figure taken out (no floor there any more).", WS_GOLD); } }
    for (int i = re_m.ne - 1; i >= 0; i--) { re_exit *q = &re_m.e[i]; int ok = 1; if (q->dir > 3) continue;   /* (bug test 2026-12-22) an exit without floor made the whole room unbuildable ('exit 6,0 is not a floor cell'): one lane left = a narrow exit, else it goes; undo brings it back */
        for (int k = 0; k < q->width && ok; k++) { const int x = q->x + ((q->dir == 0 || q->dir == 2) ? k : 0), y = q->y + ((q->dir == 1 || q->dir == 3) ? k : 0); if (x < 0 || y < 0 || x >= re_m.W || y >= re_m.H || !re_m.h[x][y]) { if (k && !q->hd && !(q->dir == 0 && q->y == 0 && re_m.wdr[0][q->x]) && !(q->dir == 3 && q->x == 0 && re_m.wdr[1][q->y])) q->width = k; else ok = 0; } }
        if (!ok) { re_door_of_exit(i); memmove(&re_m.e[i], &re_m.e[i + 1], (size_t)(re_m.ne - i - 1) * sizeof re_m.e[0]); re_m.ne--; re_selx = -1; re_xpop = 0; re_say("Exit taken out (no floor there any more).", WS_GOLD); } }
    if (re_undo && re_nundo) re_offholes(&re_undo[re_iundo]);
    /* Assign persistent chest and clear marks before recording the edit. */
    { char p[900]; re_save(p, sizeof p); }
    if (!re_undo) re_undo = (re_model *)calloc(40, sizeof *re_undo);
    if (!re_undo) return;
    if (re_iundo + 1 >= 40) { memmove(re_undo, re_undo + 1, 39 * sizeof *re_undo); re_iundo--; }
    if (re_nundo) re_iundo++; re_undo[re_iundo] = re_m; re_nundo = re_iundo + 1; re_dirty = 1;
}
static void re_undo_go(int d) { if (rs_on()) { rs_undogo(d); return; } int i = re_iundo + d; if (!re_undo || i < 0 || i >= re_nundo) return; re_iundo = i; re_m = re_undo[i]; re_fpop = 0; re_fpi = -1; re_xpop = 0; re_tpop = 0; re_ppop = 0; re_hpop = 0; re_padd = -1; if (re_selt >= re_m.nt) re_selt = -1;   /* (an open figure / exit / trigger window would show another one after undo) */ re_dirty = 1; { char p[900]; re_save(p, sizeof p); re_nfiles = -1; } }
static int re_tat(int x, int y) { for (int i = re_m.nt - 1; i >= 0; i--) { const re_trig *T = &re_m.t[i]; if (x >= T->x0 && x <= T->x1 && y >= T->y0 && y <= T->y1) return i; } return -1; }   /* the trigger area at a cell (the last one drawn on top) */
static void re_tdel(int i) { if (i < 0 || i >= re_m.nt) return; memmove(&re_m.t[i], &re_m.t[i + 1], (size_t)(re_m.nt - i - 1) * sizeof re_m.t[0]); re_m.nt--; re_selt = -1; re_tpop = 0; }
static int re_tidle(void) {   /* 2026-12-18: 1 = there are trigger areas but nothing for them to start (no fighting enemy, no locked exit) */
    { int any = 0; for (int i = 0; i < re_m.nt; i++) any |= re_m.t[i].acts & re_tbit("fight"); if (!any) return 0; } for (int i = 0; i < re_m.nf; i++) if (re_m.f[i].fight) return 0;   /* (2026-12-18: only areas / floor switches that start the fight) */ for (int i = 0; i < re_m.ne; i++) if (re_m.e[i].lock) return 0; return 1; }
static int re_figat(int x, int y) { for (int i = re_m.nf - 1; i >= 0; i--) if (re_m.f[i].x == x && re_m.f[i].y == y) return i; return -1; }
static int re_elat(int x, int y) { for (int i = re_m.np - 1; i >= 0; i--) if (re_m.p[i].x == x && re_m.p[i].y == y) return i; return -1; }
static const char *re_items(int cat, int k) {   /* palette item k of a category (NULL = past the end) */
    if (!re_cat) return NULL;
    if (cat == 0) { static char bn[8][28]; if (k == 0) return "ground"; if (k - 1 < re_cat->nbw && k - 1 < 8) { snprintf(bn[k - 1], 28, "bw:%s", re_cat->bw[k - 1].key); return bn[k - 1]; } { static char kn[32][28]; const int w = k - 1 - (re_cat->nbw < 8 ? re_cat->nbw : 8); if (w >= 0 && w < re_cat->nkw) { snprintf(kn[w], 28, "kw:%s", re_cat->kw[w].key); return kn[w]; } } return NULL; }
    if (cat == 11) { static char kp[128][12]; const int n = RE_NWP < 127 ? RE_NWP : 127; if (!re_cat->nkw || k < 0 || k > n) return NULL; snprintf(kp[k], 12, "kp:%d", k == n ? RE_WPH : k); return kp[k]; }   /* pillar, ornament, skull, demon, torches + castle pictures, height */   /* heights, the back walls (the door is an exit card since 2026-12-12: 'Cave door') */
    if (cat == 1) { static const char *const pref[] = { "pine", "bush", "stone_pillar", "big_tree", "tree_house", "well", "stone_block", "stone_cube", "stone_face", "bollard", "lighthouse", "well_round", "statue_bear", "statue_plinth", "dog_house", "planters", "flower_row", "stone_stack_tall", "stone_pier", "jetty", "reed_tuft", "barrel", "jar", "sack", "box_low", "table", "table_long", "table_small", "table_gold", "table_laid", "table_cloth", "table_boat", "stool", "bench", "sofa", "bed", "bunk", "wardrobe", "wardrobe_double", "drawers", "glass_cabinet", "plate_rack", "spear_rack", "bookshelf", "crystal_ball", "lectern", "altar", "angel", "knight", "armour", "brazier", "cauldron", "fire_cup", "fire_chalice", "dragon_statue", "crystal_orb", "crystal", "tentacles", "logs", "castle_piano", "castle_feast", "castle_banquet", "castle_side_table", "castle_chair_r", "castle_chair_l", "castle_sofa", "castle_stool", "castle_fire_l", "castle_fire_r", "castle_books_r", "castle_books_l", "castle_ward_big", "castle_ward_l", "castle_ward_r", "castle_low_r", "castle_low_l", "castle_bed_big", "castle_bed", "castle_vanity", "castle_pool", "castle_rail_r", "castle_rail_l", "castle_plate", "castle_counter", "castle_grill", "castle_stove", "castle_plates_r", "castle_dresser", "castle_drawers", "castle_crate", "castle_bed_l", "castle_night", "castle_spears_r", "castle_spears_l" }; int n = 0;   /* the palette order of the mock-up, then any other element */
        for (size_t i = 0; i < sizeof pref / sizeof pref[0]; i++) if (lkr_elem(re_cat, pref[i])) { if (n == k) return pref[i]; n++; }
        for (int i = 0; i < re_cat->ne; i++) { int known = re_cat->el[i].name[0] == '_'; for (size_t q = 0; q < sizeof pref / sizeof pref[0]; q++) if (!strcmp(re_cat->el[i].name, pref[q])) known = 1; if (known) continue; if (n == k) return re_cat->el[i].name; n++; }
        return NULL; }
    if (cat == 2) { static char ln[8][24]; if (k < re_cat->ns) return re_cat->st[k].name; k -= re_cat->ns; if (re_cat->cs[0].px && k-- == 0) return "carpet"; if (k < re_cat->nks) return re_cat->ks[k].key; k -= re_cat->nks; if (k < re_cat->nld && k < 8) { snprintf(ln[k], 24, "lad:%s", re_cat->ld[k].name); return ln[k]; } return NULL; }   /* stairs, then the ladder styles (2026-12-13) */
    if (cat == 3) return k == 0 ? "exit" : k == 1 && re_cat->nbw ? "cave_door" : k == 2 && re_cat->nkw ? "narrow_door" : NULL;   /* 'Cave door' (user 2026-12-12): the door in a back wall + its exit in one step */   /* one card 'Exit': an exit looks like the ground it joins (user 2026-12-12); the Destel dirt path look is no longer offered */
    if (cat == 10) { static char hn[4][32]; static const char *const hk[3] = { "house_door", "house_window", "house_wood" }; if (k < re_cat->nhs && k < 4) { snprintf(hn[k], 32, "house:%s", re_cat->hs[k].key); return hn[k]; } k -= re_cat->nhs; if (!re_cat->nhs || k < 0) return NULL; { const lkr_hspec t = { .style = re_cat->hs[re_hkit].style }; if (k < 2) return hk[k]; k -= 2; if (!t.style && k-- == 0) return hk[2]; if (re_cat->hs[re_hkit].np < LKH_XN) return NULL;   /* (2026-12-22) only the parts the house type drawn last has */
        for (int q = 0; q < LKX_N; q++) if (lkr_h_has(&t, q) && k-- == 0) { static char xn[LKX_N][12]; snprintf(xn[q], 12, "house_x%d", q); return xn[q]; } } return NULL; }   /* the house types, then door / window / ridge wood */
    if (cat == 5) return k < re_cat->ng ? re_cat->gr[k].key : NULL;
    if (cat == 8) { static const char *const tk[3] = { "trigger", "switch_round", "switch_square" }; if (k == 0) return tk[0]; for (int q = 1, n = 1; q < 3; q++) if (re_cat && lkr_figure_of(re_cat, tk[q]) >= 0 && n++ == k) return tk[q]; return NULL; }   /* 'Trigger area' (2026-12-18) + the floor switches (2026-12-18, catalogue figures 85 / 84, roomkit/figures.json group 'switch') */
    if (RE_FIG(cat)) { const int g = cat == 6 ? 1 : cat == 7 ? 2 : cat == 9 ? 5 : 0; for (int i = 0; i < re_cat->nfig; i++) if (re_cat->fig[i].group == g && strcmp(re_cat->fig[i].key, "miro_2") && k-- == 0) return re_cat->fig[i].key;
        if (cat == 4) for (int i = 0; i < re_cat->nfig; i++) if (re_cat->fig[i].group == 4 && !strcmp(re_cat->fig[i].key, "church_priest") && k-- == 0) return re_cat->fig[i].key;   /* (2026-12-20, user: the priest is no chest) the church priest with the figures */
        if (cat == 9) for (int i = 0; i < re_cat->nfig; i++) if (re_cat->fig[i].group == 4 && strcmp(re_cat->fig[i].key, "church_priest") && k-- == 0) return re_cat->fig[i].key;   /* (2026-12-20) crate, vase, church books with the game objects; the Chests tab holds only chests */
        if (cat == 9) for (int i = 0; i < re_cat->nfig; i++) if (re_cat->fig[i].group == 6 && k-- == 0) return re_cat->fig[i].key;   /* 2026-12-19: after the game objects the moving platforms */   /* 2026-12-18: after the chests the things Nigel lifts (crate, vase; catalogue group 4) */
        return NULL; }   /* own figures (2026-12-12); tab 6 = the enemies (2026-12-14) */
    return NULL;
}
static int re_trow(int k, int *fi, int *ei) {   /* target row k (k >= 1): own room file fi, its exit ei (-1 = the room itself: linked by order); 0 = past the end */
    int n = 0; for (int i = 0; i < re_nfiles; i++) { if (re_froom[i] < 0 || re_froom[i] == re_m.room) continue;
        if (++n == k) { *fi = i; *ei = -1; return 1; }
        for (int e = 0; e < re_fne[i]; e++) if (++n == k) { *fi = i; *ei = e; return 1; } }
    return 0;
}
static int re_target(int k, int *to, int *tx, int *ty, int *toe) {   /* exit target k: 0 = back to where the workshop was opened, 1.. = the own rooms (and each of their exits) of the list (not this one) */
    *toe = -1;
    if (k == 0) { if (re_from_room < 0) return 0; *to = re_from_room; *tx = re_from_x; *ty = re_from_y; return 1; }
    int i, ei; if (!re_trow(k, &i, &ei)) return 0;
    static re_model keep, o; keep = re_m; if (!re_load(re_files[i])) { re_m = keep; return 0; } o = re_m; re_m = keep;
    *to = o.room; *tx = o.W / 2 + 12; *ty = o.H - 3 + 12;   /* default: the front middle of the target room */
    static const int D[4][2] = { {0, -1}, {1, 0}, {0, 1}, {-1, 0} };
    int e = -1; if (ei >= 0) { e = ei; *toe = ei; } else for (int q = 0; q < o.ne; q++) if (o.e[q].to == re_m.room && o.e[q].dir < 4) { e = q; break; }   /* a chosen exit, else its first exit back to this room */
    if (e >= 0 && o.e[e].dir < 4) { const int st = (o.e[e].dir == 0 || o.e[e].dir == 3) ? -1 : 2; *tx = o.e[e].x + st * D[o.e[e].dir][0] + 12; *ty = o.e[e].y + st * D[o.e[e].dir][1] + 12; }   /* arrive at that exit (bottom edges: its far cell; top edges: one cell inside); the game links both ways at start (LK_OWNROOM v17 lk_or_link) */
    return 1;
}
static int re_nshut(void) { int n = 0; for (int i = 0; i < re_m.ne; i++) n += !re_m.e[i].hd; return n; }   /* exits an iron gate can shut (2026-12-22: not the doors of houses, the composer gives them none) */
static int re_gone(int room) { if (room < 816) return 0; if (re_nfiles < 0) re_scan(); if (room == re_m.room) return 0; for (int f = 0; f < re_nfiles; f++) if (re_froom[f] == room) return 0; return 1; }   /* (bug test 2026-12-22) an own room that is not there (any more) */
static const char *re_target_name(int k, char *b, size_t n) {
    if (k == 0) { snprintf(b, n, "%s", lk_ws_tr("Back to entry")); return b; }
    int i, ei; if (!re_trow(k, &i, &ei)) return NULL;
    static const char *const D[5] = { "NE", "SE", "SW", "NW", "door" };
    if (ei < 0) snprintf(b, n, "%s", re_fname[i]);
    else { const char *tn = NULL; char num[16]; for (int f = 0; f < re_nfiles; f++) if (re_froom[f] == re_feto[i][ei]) tn = re_fname[f]; if (!tn) { snprintf(num, sizeof num, "%d", re_feto[i][ei]); tn = num; }   /* where that exit leads (the way back is easy to see) */
        snprintf(b, n, "   %s %d · %s  > %s", lk_ws_tr("Exit"), ei + 1, D[re_fedir[i][ei] >= 0 && re_fedir[i][ei] < 5 ? re_fedir[i][ei] : 4], tn); }
    return b;
}
static void re_resize(int dw, int dh) {   /* room size (user 2026-12-12: 'Feld rechts'): the room grows / shrinks at its FRONT edges (x = W - 1, y = H - 1); the back edges with the back walls stay */
    re_model *m = &re_m; const int W0 = m->W, H0 = m->H; int W = W0 + dw, H = H0 + dh; if (W < 4) W = 4; if (H < 4) H = 4; if (W > RE_N) W = RE_N; if (H > RE_N) H = RE_N;
    if (W == W0 && H == H0) { re_say(dw + dh < 0 ? "The room is as small as it gets (4 cells)." : "The room is as big as it gets (62 cells).", WS_RED); return; }
    for (int x = 0; x < RE_N; x++) for (int y = 0; y < RE_N; y++) if ((x >= W0 || y >= H0) && x < W && y < H) { const int sx = x < W0 ? x : W0 - 1, sy = y < H0 ? y : H0 - 1; m->h[x][y] = m->h[sx][sy]; m->gd[x][y] = m->gd[sx][sy]; }   /* new cells: ground and height of the old front row (the room is stretched) */
    for (int i = m->ne - 1; i >= 0; i--) { re_exit *q = &m->e[i];   /* exits on a front edge move with it; exits now outside go */
        if (q->dir == 1 && q->x == W0 - 1) q->x = W - 1; if (q->dir == 2 && q->y == H0 - 1) q->y = H - 1;
        const int x1 = q->x + ((q->dir == 0 || q->dir == 2) ? q->width - 1 : 0), y1 = q->y + ((q->dir == 1 || q->dir == 3) ? q->width - 1 : 0);
        if (x1 >= W || y1 >= H) { re_door_of_exit(i); memmove(&m->e[i], &m->e[i + 1], (size_t)(m->ne - i - 1) * sizeof m->e[0]); m->ne--; if (re_selx == i) re_selx = -1; } }
    for (int i = m->nt - 1; i >= 0; i--) { re_trig *T = &m->t[i];   /* trigger areas (2026-12-18): cut at the new edge, gone when nothing is left */
        if (T->x0 >= W || T->y0 >= H) { memmove(&m->t[i], &m->t[i + 1], (size_t)(m->nt - i - 1) * sizeof m->t[0]); m->nt--; if (re_selt == i) { re_selt = -1; re_tpop = 0; } else if (re_selt > i) re_selt--; continue; }
        if (T->x1 >= W) T->x1 = W - 1; if (T->y1 >= H) T->y1 = H - 1; }
    for (int i = m->nh - 1; i >= 0; i--) if (m->ho[i].x + m->ho[i].w > W || m->ho[i].y + m->ho[i].d > H) { for (int k = 0; k < m->ho[i].nd; k++) re_hexdel(re_hexit(&m->ho[i], k)); memmove(&m->ho[i], &m->ho[i + 1], (size_t)(m->nh - i - 1) * sizeof m->ho[0]); m->nh--; re_hpop = 0; re_hoi = -1; }
    for (int i = m->np - 1; i >= 0; i--) if (m->p[i].x >= W || m->p[i].y >= H) { memmove(&m->p[i], &m->p[i + 1], (size_t)(m->np - i - 1) * sizeof m->p[0]); m->np--; }
    for (int i = m->nl - 1; i >= 0; i--) if (m->l[i].x >= W || m->l[i].y >= H) { memmove(&m->l[i], &m->l[i + 1], (size_t)(m->nl - i - 1) * sizeof m->l[0]); m->nl--; }
    for (int i = m->ns - 1; i >= 0; i--) if (m->s[i].x + 1 + re_stcar(&m->s[i]) >= W || m->s[i].y + re_stlen(m, &m->s[i]) - 1 >= H) { memmove(&m->s[i], &m->s[i + 1], (size_t)(m->ns - i - 1) * sizeof m->s[0]); m->ns--; }
    for (int a = 0; a < RE_N; a++) { if (a >= W) { m->wl[0][a] = 0; } if (a >= H) { m->wl[1][a] = 0; } }
    for (int sd = 0; sd < 2; sd++) for (int a = 0; a < RE_N; a++) if (m->wdr[sd][a] && a + re_dwidth(sd) > (sd ? H : W)) m->wdr[sd][a] = 0;   /* a door that no longer fits its wall */
    re_wpclean();
    m->W = W; m->H = H; if (re_cx >= W) re_cx = W - 1; if (re_cy >= H) re_cy = H - 1; re_view = 0;   /* bug test 2026-12-12: the view centres again (a 4 x 17 room sat in the corner) */
    { const int nf0 = m->nf; re_snap(); if (m->nf == nf0) { snprintf(re_msg, sizeof re_msg, "%s %d x %d", lk_ws_tr("Room size"), W, H); re_msgc = WS_GREEN; } }   /* (a figure that went keeps its message) */
}
static int re_inframe(void) {   /* 1 = the floor pen may paint outside the room (user 2026-12-13: 'der Raum ist da, wo Boden ist'; the rectangle is only an invisible frame up to RE_N) */
    const char *it = re_cat ? re_items(0, re_item) : NULL; return re_cat_sel == 0 && re_hsel != RE_HOLE && re_tool != 3 && re_tool != 4 && !(it && !strncmp(it, "bw", 2)); }
static void re_grow(int x, int y) {   /* floor painted outside: the frame grows to the cell; the new cells are no room (nothing moves, unlike re_resize which stretches the front row) */
    re_model *m = &re_m; int W = x + 1 > m->W ? x + 1 : m->W, H = y + 1 > m->H ? y + 1 : m->H; if (W > RE_N) W = RE_N; if (H > RE_N) H = RE_N;
    for (int xx = 0; xx < RE_N; xx++) for (int yy = 0; yy < RE_N; yy++) if ((xx >= m->W || yy >= m->H) && xx < W && yy < H) { m->h[xx][yy] = 0; m->gd[xx][yy] = 0; }
    m->W = W; m->H = H; }
/* HOUSES (tab 10, 2026-12-21): card House = a rectangle (drag; pad: A on two corners), a click on a house = its window; cards Door / Window / Ridge wood = a click on a wall / the ridge sets one, again = away */
static struct { int on, h, kind, side, cell, row, wood, px, hi, hj; } re_hp;   /* hi, hj: the roof cell of a hood there */   /* what the mouse points at (re_hpick); on 0 = the pad: from the cursor cell */
static int re_hpart(void) { const char *n = re_cat ? re_items(10, re_item) : NULL; return !n || !strncmp(n, "house:", 6) ? 0 : !strcmp(n, "house_door") ? 1 : !strcmp(n, "house_window") ? 2 : !strcmp(n, "house_wood") ? 3 : 4 + n[7] - '0'; }   /* the chosen card: 0 a house type, 1 door, 2 window, 3 ridge wood, 4.. an extra (LKX_*) */
static int re_hchurch(void) { return re_cat && re_item < re_cat->nhs && re_cat->hs[re_item].style == 3; }   /* the church card: one size, one click */
static void re_hsetkit(int k) {   /* the cards change with the house type: the chosen card stays chosen if the new type has it */
    char n[32]; const char *q = re_items(10, re_item); if (!re_cat || k < 0 || k >= re_cat->nhs || re_cat->hs[k].style == 3 || k == re_hkit) return; snprintf(n, sizeof n, "%s", q ? q : ""); re_hkit = k;
    if (re_cat_sel != 10 || re_item < re_cat->nhs) return; for (int i = 0; (q = re_items(10, i)); i++) if (!strcmp(q, n)) { re_item = i; return; } re_item = re_cat->nhs; }
static int re_hdrag(void) { return re_cat_sel == 8 || (re_cat_sel == 12 && (re_rect || rs_dragok(re_cx, re_cy))) || (re_cat_sel == 10 && re_hpart() == 0 && !re_hchurch()); }   /* tabs whose rectangle is dragged */
static void re_hfront(const lkr_hspec *h, int k, int *x, int *y, int *dir) { if (h->door[k].side) { *x = h->x + h->w; *y = h->y + h->d - 1 - h->door[k].c; *dir = 3; } else { *x = h->x + h->door[k].c; *y = h->y + h->d; *dir = 0; } }   /* the free cell in front of door k */
static int re_hexit(const lkr_hspec *h, int k) { int x, y, d; re_hfront(h, k, &x, &y, &d); for (int i = 0; i < re_m.ne; i++) if (re_m.e[i].hd && re_m.e[i].x == x && re_m.e[i].y == y && re_m.e[i].dir == d) return i; return -1; }
static void re_hexdel(int i) { if (i < 0) return; memmove(&re_m.e[i], &re_m.e[i + 1], (size_t)(re_m.ne - i - 1) * sizeof re_m.e[0]); re_m.ne--; re_selx = -1; re_xpop = 0; }
static int re_hat(int x, int y) { for (int i = re_m.nh - 1; i >= 0; i--) { const lkr_hspec *h = &re_m.ho[i]; if (x >= h->x && y >= h->y && x < h->x + h->w && y < h->y + h->d) return i; } return -1; }
static const char *re_hcan(const lkr_hspec *h, int skip) {   /* why a house cannot stand there (NULL = it can) */
    const re_model *m = &re_m; if (h->w < lkr_h_min(h->style) || h->d < lkr_h_min(h->style)) return h->style == 2 ? "A town house needs at least 4 x 4 cells." : "A house needs at least 3 x 3 cells."; if (h->w > LKH_MAXW || h->d > LKH_MAXW) return "A house has at most 24 cells per side.";
    if (h->x < 0 || h->y < 0 || h->x + h->w > m->W || h->y + h->d > m->H) return "The house does not fit into the room.";
    for (int y = h->y; y < h->y + h->d; y++) for (int x = h->x; x < h->x + h->w; x++) if (!m->h[x][y] || m->h[x][y] != m->h[h->x][h->y]) return "A house needs level floor.";
    for (int i = 0; i < m->nh; i++) { const lkr_hspec *q = &m->ho[i]; if (i != skip && h->x < q->x + q->w && q->x < h->x + h->w && h->y < q->y + q->d && q->y < h->y + h->d) return "Another house stands there."; }
    for (int i = 0; i < m->ne; i++) { const re_exit *q = &m->e[i]; if (q->hd && skip >= 0) { int own = 0; for (int k = 0; k < m->ho[skip].nd; k++) if (re_hexit(&m->ho[skip], k) == i) own = 1; if (own) continue; }
        for (int k = 0; k < q->width; k++) { const int x = q->x + ((q->dir == 0 || q->dir == 2) ? k : 0), y = q->y + ((q->dir == 1 || q->dir == 3) ? k : 0); if (x >= h->x && y >= h->y && x < h->x + h->w && y < h->y + h->d) return "An exit is in the way."; } }
    return NULL; }
static int re_hfrontok(const lkr_hspec *h, int k) { int x, y, d; re_hfront(h, k, &x, &y, &d); for (int q = 0; q < lkr_h_dw(h); q++) if (x >= re_m.W || y + q >= re_m.H || re_m.h[x][y + q] != re_m.h[h->x][h->y] || re_hat(x, y + q) >= 0) return 0; return 1; }
static int re_hclamp(const lkr_hspec *h, int side, int c);
static int re_hchange(int i, const lkr_hspec *n) {   /* house i gets a new size / height: doors, their exits and windows go along, what no longer fits goes */
    lkr_hspec o = re_m.ho[i], r = *n; int ex[4]; const char *w = re_hcan(n, i); if (w) { re_say(w, WS_RED); return 0; }
    for (int k = 0; k < o.nd; k++) ex[k] = re_hexit(&o, k);
    r.nd = r.nw = r.nx = 0; re_m.ho[i] = r;
    for (int k = 0; k < o.nd; k++) { r.door[r.nd] = o.door[k]; if (r.style != o.style) { int c = re_hclamp(&r, o.door[k].side, o.door[k].c), near = 0; for (int q = 0; q < r.nd; q++) if (r.door[q].side == o.door[k].side && abs(r.door[q].c - c) < 3) near = 1; if (!near) r.door[r.nd].c = o.door[k].c = (int8_t)c; }   /* another house type: a door too close to a corner moves along (its target stays) */
        const int ok = lkr_h_doorok(&r, o.door[k].side, o.door[k].c) && re_hfrontok(&r, r.nd);
        if (ok) { if (ex[k] >= 0) { int x, y, d; re_hfront(&r, r.nd, &x, &y, &d); re_m.e[ex[k]].x = x; re_m.e[ex[k]].y = y; } r.nd++; }
        else if (ex[k] >= 0) { re_hexdel(ex[k]); for (int q = k + 1; q < o.nd; q++) if (ex[q] > ex[k]) ex[q]--; } }
    for (int k = 0; k < o.nw; k++) if (lkr_h_free(&r, o.win[k].side, o.win[k].c, o.win[k].fl, -1)) r.win[r.nw++] = o.win[k];
    for (int k = 0; k < o.nx; k++) if (lkr_h_exfree(&r, o.ex[k].kind, o.ex[k].side, o.ex[k].c, o.ex[k].fl, -1)) r.ex[r.nx++] = o.ex[k];
    re_m.ho[i] = r; re_snap(); return 1; }
static void re_hdel(int i) { if (i < 0 || i >= re_m.nh) return; for (int k = 0; k < re_m.ho[i].nd; k++) re_hexdel(re_hexit(&re_m.ho[i], k)); memmove(&re_m.ho[i], &re_m.ho[i + 1], (size_t)(re_m.nh - i - 1) * sizeof re_m.ho[0]); re_m.nh--; re_hoi = -1; re_hpop = 0; re_snap(); re_say("House taken away.", WS_GREEN); }
static uint32_t re_hwood(const lkr_hspec *h) { const int n = lkr_h_ridge(h); return (h->nwood < 0 ? 0xFFFFFFFFu : h->wood) & (n >= 32 ? 0xFFFFFFFFu : (1u << n) - 1); }   /* the ridge places with wood */
static int re_hclamp(const lkr_hspec *h, int side, int c) { if (h->style == 3) return LKH_CHDOOR; if (h->style == 2) { const int m = side ? h->d : h->w; return c < 0 ? 0 : c >= m ? m - 1 : c; } const int n = side ? h->d : h->w, lo = h->style == 1 ? 1 : n < 5 ? n / 2 : 2, hi = h->style == 1 ? n - 2 : n < 5 ? n / 2 : n - 3; return c < lo ? lo : c > hi ? hi : c; }
static void re_hdoorexit(int i, int k) {   /* a door's exit: its window opens; none yet = a new one to the target chosen last / the first possible one */
    re_model *m = &re_m; int e = re_hexit(&m->ho[i], k), to, tx, ty, toe;
    if (e < 0) { if (m->ne >= 16) { re_say("At most 16 exits per room.", WS_RED); return; }
        if (!re_target(re_tsel, &to, &tx, &ty, &toe)) { to = -1; for (int q = 1; q < 200 && to < 0; q++) if (re_target(q, &to, &tx, &ty, &toe)) re_tsel = q; else break; }
        if (to < 0) { re_say("This door stays shut: there is no other room to lead to yet. Make one, then click the door.", WS_GOLD); return; }
        re_exit *q = &m->e[m->ne]; memset(q, 0, sizeof *q); re_hfront(&m->ho[i], k, &q->x, &q->y, &q->dir); q->width = lkr_h_dw(&m->ho[i]); q->to = to; q->tx = tx; q->ty = ty; q->toe = toe; q->hd = 1; e = m->ne++; re_snap(); }
    re_selx = e; re_tsel = 0; { char nb[64]; for (int q = 0; q < 200 && re_target_name(q, nb, sizeof nb); q++) { int t2, a2, b2, e2; if (re_target(q, &t2, &a2, &b2, &e2) && t2 == m->e[e].to && e2 == m->e[e].toe) { re_tsel = q; break; } } }
    re_xpop = 1; re_msg[0] = 0; }
static int re_hextra(int i, int kind, int side, int cell, int fl, int kd, int tool, int x, int y) {   /* the EXTRAS cards (2026-12-21): set / take away; tool 3 (eraser) 1 = something was under it */
    lkr_hspec *h = &re_m.ho[i]; int hi = 1, hj = 1, a, b, best = -1;
    if (kind == 2) { if (re_hp.on) { hi = re_hp.hi; hj = re_hp.hj; } else { hi = x - h->x; hj = y - h->y; } }   /* (pad: the house cell under the cursor) */
    if (hi < 1) hi = 1; if (hj < 1) hj = 1; if (hi > h->w - 2) hi = h->w - 2; if (hj > h->d - 2) hj = h->d - 2;
    for (int q = 0; q < h->nx; q++) { const int k = h->ex[q].kind; if (tool != 3 && k != kd) continue;
        if (k == LKX_HOOD) { if (kind == 2 && abs(h->ex[q].side - hi) + abs(h->ex[q].c - hj) < 1) best = q; continue; }
        if (kind != 1 || h->ex[q].side != side) continue;
        if (LKX_ISDOOR(k)) { const int col = re_hp.on ? 16 * cell + re_hp.px : 16 * cell + 8; if (col >= 16 * h->ex[q].c - 8 && col < 16 * h->ex[q].c + 24 && fl == 0 && (tool != 3 || !re_hp.on || (re_hp.row > 24 && k == LKX_BELL) || re_hp.row > 34)) best = q; continue; }
        lkr_h_span(h, k, h->ex[q].c, h->ex[q].fl, &a, &b); { const int col = re_hp.on ? 16 * cell + re_hp.px : 16 * cell + 4; if (h->ex[q].fl == fl && col >= a && col < b + 8) best = q; } }
    if (best >= 0) { memmove(&h->ex[best], &h->ex[best + 1], (size_t)(h->nx - best - 1) * sizeof h->ex[0]); h->nx--; re_snap(); return 1; }
    if (tool == 3) return 0;
    if (!lkr_h_has(h, kd)) { re_say("This house type does not have this part.", WS_GOLD); return 1; }
    if (kd == LKX_SMALL && kind == 1 && side) { re_say("The small window only fits the left wall.", WS_GOLD); return 1; }
    if (kd == LKX_HOOD ? kind != 2 : kind != 1) { re_say(kd == LKX_HOOD ? "This goes on the roof: click the roof." : "Click a wall of the house.", WS_RED); return 1; }
    if (h->nx >= 24) { re_say("No room for this here.", WS_RED); return 1; }
    if (kd == LKX_HOOD) { side = hi; cell = hj; fl = 0; }
    else if (LKX_ISDOOR(kd)) { int d = -1; const int col = re_hp.on ? 16 * cell + re_hp.px : 16 * cell + 8; for (int q = 0; q < h->nd; q++) if (h->door[q].side == side && col >= 16 * h->door[q].c - 8 && col < 16 * h->door[q].c + 24) d = q; if (d < 0) { re_say("This belongs to a door: click a door.", WS_RED); return 1; } cell = h->door[d].c; fl = 0; }
    else { static const int dc[5] = { 0, 1, -1, 2, -2 }; int ok = 0; if (fl > lkr_h_fmax(h)) fl = lkr_h_fmax(h); if (h->style != 2 && kd >= LKX_SIGN1 && kd <= LKX_SIGN4 && re_hp.on && re_hp.px >= 8 && !(fl > 0 && lkr_h_doorat(h, side, cell) >= 0)) cell++;   /* (a sign is centred on a cell line) */
        for (int q = 0; q < 5 && !ok; q++) if (lkr_h_exfree(h, kd, side, cell + dc[q], fl, -1)) { cell += dc[q]; ok = 1; } }
    if (!lkr_h_exfree(h, kd, side, cell, fl, -1)) { re_say("No room for this here.", WS_RED); return 1; }
    h->ex[h->nx].kind = (int8_t)kd; h->ex[h->nx].side = (int8_t)side; h->ex[h->nx].c = (int8_t)cell; h->ex[h->nx].fl = (int8_t)fl; h->nx++; re_snap(); return 1; }
static void re_happly(int x, int y, int tool) {
    re_model *m = &re_m; int i = -1, kind = 0, side = 0, cell = 0, fl = 0, wood = -1, part = re_hpart();
    if (tool == 4) return;
    if (re_hp.on) { i = re_hp.h; kind = re_hp.kind; side = re_hp.side; cell = re_hp.cell; fl = i >= 0 && m->ho[i].style == 2 ? re_hp.row / 48 : re_hp.row < 44 ? 0 : (re_hp.row - 12) / 32; wood = re_hp.wood; }
    else { i = re_hat(x, y); if (i >= 0) kind = 2;   /* the pad: on the house = its roof, on the cell in front of a wall = that wall */
        else for (int q = 0; q < m->nh && i < 0; q++) { const lkr_hspec *h = &m->ho[q]; if (y == h->y + h->d && x >= h->x && x < h->x + h->w) { i = q; kind = 1; side = 0; cell = x - h->x; } else if (x == h->x + h->w && y >= h->y && y < h->y + h->d && (h->style != 3 || (y >= h->y + 3 && y <= h->y + 4))) { i = q; kind = 1; side = 1; cell = h->y + h->d - 1 - y; } } }
    if (re_rect) i = -1;
    if (i >= 0 && (part >= 4 || tool == 3) && re_hextra(i, kind, side, cell, fl, part - 4, tool, x, y)) return;
    if (i < 0) {
        if (part || tool == 3) { re_rect = 0; if (tool != 3) re_say(m->nh ? "Click a wall or the ridge of a house." : "First draw a house.", WS_RED); return; }
        if (re_hchurch()) { lkr_hspec h; const char *w; if (m->nh >= 16) { re_say("At most 16 houses per room.", WS_RED); return; }   /* the church: one click = its middle; kept inside the room with a free row in front of the porch */
          memset(&h, 0, sizeof h); h.kit = re_item; h.style = 3; h.w = re_cat->hs[re_item].r0; h.d = re_cat->hs[re_item].dz; h.nwood = -1; h.nd = 1; h.door[0].side = 1; h.door[0].c = LKH_CHDOOR; if (m->W < h.w + 1 || m->H < h.d) { re_say("The church needs a room of at least 11 x 8 cells.", WS_RED); return; }
          h.x = x - h.w / 2; h.y = y - h.d / 2; if (h.x + h.w + 1 > m->W) h.x = m->W - h.w - 1; if (h.y + h.d > m->H) h.y = m->H - h.d; if (h.x < 0) h.x = 0; if (h.y < 0) h.y = 0;
          if ((w = re_hcan(&h, -1))) { re_say(w, WS_RED); return; } if (!re_hfrontok(&h, 0)) { re_say("A door needs free floor in front of it.", WS_RED); return; }
          m->ho[m->nh++] = h; re_snap(); re_hoi = m->nh - 1; re_hpop = 1; re_hprow = 1;   /* 'Done': a second A must not delete it */ re_msg[0] = 0; return; }
        if (!re_rect) { if (m->nh >= 16) { re_say("At most 16 houses per room.", WS_RED); return; } re_rect = 1; re_rx = x; re_ry = y; re_say("House: now the other corner.", WS_GOLD); return; }
        { lkr_hspec h; const char *w; memset(&h, 0, sizeof h); re_rect = 0; h.x = re_rx < x ? re_rx : x; h.y = re_ry < y ? re_ry : y; h.w = abs(re_rx - x) + 1; h.d = abs(re_ry - y) + 1; h.nwood = -1; h.kit = re_item < re_cat->nhs ? re_item : 0; h.style = re_cat->hs[h.kit].style; re_hsetkit(h.kit);
          if ((w = re_hcan(&h, -1))) { re_say(w, WS_RED); return; }
          m->ho[m->nh++] = h; re_snap(); re_hoi = m->nh - 1; re_hpop = 1; re_hprow = 0; re_msg[0] = 0; } return; }
    { lkr_hspec *h = &m->ho[i]; int k = -1; cell = re_hclamp(h, side, cell);
      if (kind == 1) for (int q = 0; q < h->nd; q++) if (h->door[q].side == side && abs(h->door[q].c - cell) < 1 && fl == 0) k = q;
      if (tool == 3) {   /* the eraser: the door / window / wood under it, else the house */
          if (h->style == 3) { if (kind == 1 && k >= 0 && re_hexit(h, k) >= 0) { re_hexdel(re_hexit(h, k)); re_snap(); } else if (part == 0) re_hdel(i); return; }   /* the church keeps its porch, only where it leads goes */
          if (kind == 1 && k >= 0) { re_hexdel(re_hexit(h, k)); memmove(&h->door[k], &h->door[k + 1], (size_t)(h->nd - k - 1) * sizeof h->door[0]); h->nd--; re_snap(); return; }
          if (kind == 1) for (int q = 0; q < h->nw; q++) if (h->win[q].side == side && h->win[q].fl == fl && h->win[q].c == cell) { memmove(&h->win[q], &h->win[q + 1], (size_t)(h->nw - q - 1) * sizeof h->win[0]); h->nw--; re_snap(); return; }
          if (kind == 2 && wood >= 0 && (re_hwood(h) >> wood & 1)) { h->wood = re_hwood(h) & ~(1u << wood); h->nwood = 0; re_snap(); return; }
          if (part == 0) re_hdel(i); return; }
      if (kind == 1 && k >= 0 && part <= 1) { re_hdoorexit(i, k); return; }   /* a click on a door: where it leads */
      if (kind == 1 && !h->style && part == 2) for (int q = 0; q < h->nw; q++) if (h->win[q].side == side && h->win[q].fl == fl && h->win[q].c == cell + 1 && re_hp.on && re_hp.px >= 9) cell++;   /* (Massan's round window reaches 7 columns into the cell before) */
      if (part == 0) { re_hsetkit(h->kit); re_hoi = i; re_hpop = 1; re_hprow = h->style == 3; re_msg[0] = 0; return; }
      if (h->style == 3) { re_say("The church stays as it is; its porch is the door.", WS_GOLD); return; }
      if (part == 3 && h->style) { re_say("This house type has no ridge wood.", WS_GOLD); return; }
      if (part == 3) { uint32_t w = re_hwood(h); const int n = lkr_h_ridge(h); if (kind != 2) { re_say("Ridge wood goes on the ridge, the top of the roof.", WS_RED); return; }
          if (wood < 0 && re_hp.on) { re_say("Ridge wood goes on the ridge, the top of the roof.", WS_RED); return; }
          if (wood < 0) { int c = 0; while (c < n && (w >> c & 1)) c++; if (c >= n) w = 0; else w |= 1u << c; } else w ^= 1u << wood;   /* (pad: one more each time, after the last none) */
          h->wood = w; h->nwood = 0; re_snap(); return; }
      if (kind != 1) { re_say("Click a wall of the house.", WS_RED); return; }
      if (part == 1) { if (h->style == 2) { const int n = side ? h->d : h->w; if (cell < 1) cell = 1; if (cell > n - 2) cell = n - 2; } if (h->nd >= 4) { re_say("At most 4 doors per house.", WS_RED); return; }
          h->door[h->nd].side = (int8_t)side; h->door[h->nd].c = (int8_t)cell; h->door[h->nd].fl = 0;
          for (int q = 0; q < h->nd; q++) if (h->door[q].side == side && abs(h->door[q].c - cell) < 3) { re_say("Too close to the other door.", WS_RED); return; }
          if (!re_hfrontok(h, h->nd)) { re_say("A door needs free floor in front of it.", WS_RED); return; }
          for (int q = h->nw - 1; q >= 0; q--) if (h->win[q].side == side && (!h->style || !h->win[q].fl) && abs(h->win[q].c - cell) < (h->style == 2 ? 1 : 2)) { memmove(&h->win[q], &h->win[q + 1], (size_t)(h->nw - q - 1) * sizeof h->win[0]); h->nw--; }   /* the window there goes */
          if (h->style == 2) for (int q = h->nx - 1; q >= 0; q--) if (h->ex[q].side == side && !h->ex[q].fl && h->ex[q].c == cell) { memmove(&h->ex[q], &h->ex[q + 1], (size_t)(h->nx - q - 1) * sizeof h->ex[0]); h->nx--; }   /* (and a sign / small window) */
          h->nd++; { const int ne0 = m->ne; re_hdoorexit(i, h->nd - 1); if (m->ne == ne0) re_snap(); } return; }   /* (2026-12-22: the door and its exit = ONE undo step; re_hdoorexit snaps when it makes the exit) */
      for (int q = 0; q < h->nw; q++) if (h->win[q].side == side && h->win[q].fl == fl && h->win[q].c == cell) {   /* again = away (pad: the next storey first) */
          if (!re_hp.on && lkr_h_free(h, side, cell, fl + 1, -1)) { fl++; break; }
          memmove(&h->win[q], &h->win[q + 1], (size_t)(h->nw - q - 1) * sizeof h->win[0]); h->nw--; re_snap(); return; }
      if (fl > lkr_h_fmax(h)) fl = lkr_h_fmax(h); if (h->nw >= 24 || !lkr_h_free(h, side, cell, fl, -1)) { re_say("No room for a window here (door or window beside it).", WS_RED); return; }
      h->win[h->nw].side = (int8_t)side; h->win[h->nw].c = (int8_t)cell; h->win[h->nw].fl = (int8_t)fl; h->nw++; re_snap(); } }
static int re_hhit(int a) {   /* the house window's lines: 2 r / 2 r + 1 = line r less / more; 10 delete, 11 done */
    if (re_hoi < 0 || re_hoi >= re_m.nh) { re_hpop = 0; return 1; } lkr_hspec h = re_m.ho[re_hoi]; const int d = a & 1 ? 1 : -1; re_msg[0] = 0;
    if (a == 10) { re_hdel(re_hoi); return 1; } if (a == 11) { re_hpop = 0; return 1; }
    if (h.style == 3) return 1;
    if (a / 2 == 0) h.w += d; else if (a / 2 == 1) h.d += d; else if (a / 2 == 2) { h.up += d; if (h.up < 0 || h.up > LKH_UP) return 1; }
    else if (a / 2 == 3) { const int n = re_cat ? re_cat->nhs : 1; do h.kit = (h.kit + d + n) % n; while (re_cat && re_cat->hs[h.kit].style == 3); h.style = re_cat ? re_cat->hs[h.kit].style : 0; { const int q = lkr_h_min(h.style); if (h.w < q) h.w = q; if (h.d < q) h.d = q; } if (re_hchange(re_hoi, &h)) re_hsetkit(h.kit); re_hprow = 3; return 1; }
    else { uint32_t w = re_hwood(&h); const int n = lkr_h_ridge(&h); int k; if (d > 0) { for (k = 0; k < n && (w >> k & 1); k++) {} if (k < n) w |= 1u << k; } else { for (k = n - 1; k >= 0 && !(w >> k & 1); k--) {} if (k >= 0) w &= ~(1u << k); } h.wood = w; h.nwood = 0; re_m.ho[re_hoi] = h; re_snap(); return 1; }
    re_hprow = a / 2; re_hchange(re_hoi, &h); return 1; }
static int re_hrows(const lkr_hspec *h) { return h->style == 3 ? 0 : h->style ? 4 : 5; }   /* lines of the house window */
static void re_hpick(int mx, int my);
/* KIT WALLS (2026-12-22, King Nole's palace): the wall itself is a back wall set ("kw:<key>", wl / re_wk), one height per room (wup, 0 = 6); parts wp: composer lkr_wpart, kinds by this fixed table
   (the same order as the catalogue: roomkit/kitwalls.json torches) */
static int re_kwset(int sd, int q) { return re_cat && q >= 0 && q < RE_N && re_m.wl[sd][q] ? lkr_kwset(re_cat, re_wk[re_m.wl[sd][q] - 1]) : -1; }   /* the kit set of an edge cell, -1 = none / a cave wall */
#define RE_CAVEUP 5   /* rows of a cave wall (always the same height) */
static int re_wrows(int sd, int q) { return re_kwset(sd, q) >= 0 ? re_wup(&re_m) : q >= 0 && q < RE_N && re_m.wl[sd][q] ? RE_CAVEUP : 0; }   /* rows of the wall at an edge cell, 0 = no wall (2026-12-22: pictures and torches go on cave walls, too) */
static void re_kwdoor(int sd, int q, int nar, int *f, int *w) {   /* a kit wall's door whose opening starts at q: frame cells before it, whole width */
    const int st = re_kwset(sd, q); *f = 1; *w = nar ? 3 : 4; if (st >= 0) { *f = lkr_kwfr(re_cat, st, sd, nar); if (re_cat->kw[st].s[sd].d[nar].w) *w = re_cat->kw[st].s[sd].d[nar].w; } }
static struct { int on, sd, q, k; } re_wp;   /* the wall place under the mouse */
static void re_wpdel(int i) { memmove(&re_m.wp[i], &re_m.wp[i + 1], (size_t)(re_m.nwp - i - 1) * sizeof re_m.wp[0]); re_m.nwp--; }
static void re_wpclean(void) {   /* parts that lost their wall, stick out of it or lie on a door go */
    for (int i = re_m.nwp - 1; i >= 0; i--) { const lkr_wpart *P = &re_m.wp[i]; int w, h, ok = 1; lkr_wpsize(re_cat, P->kind, &w, &h);
        for (int a = P->q; a < P->q + w; a++) { if (re_kwset(P->side, a) < 0 && (P->kind < LKP_TORCH || !re_wrows(P->side, a))) ok = 0; if (P->kind != LKP_PILLAR && P->k + h > re_wrows(P->side, a)) ok = 0; for (int d = a - 2; d <= a + 1; d++) if (d >= 0 && d < RE_N && re_m.wdr[P->side][d]) { int f0, fw; re_kwdoor(P->side, d, re_m.wdr[P->side][d] == 2, &f0, &fw); if (a >= d - f0 && a < d - f0 + fw && P->k < 4) ok = 0; } }
        if (!ok) re_wpdel(i); } }
static void re_wpapply(int x, int y, int tool) {   /* tab 'Wall parts': set a part, the same part again (or the eraser) = away; pad: on the edge cell in front of the wall, at the part's usual height */
    static const int K0[4] = { 0, 1, 99, 99 }; const char *it = re_items(11, re_item); const int kd = it ? atoi(it + 3) : 0; int sd, q, k, w, h, best = -1; re_model *m = &re_m;
    if (tool == 4) return; if (re_wp.on) { sd = re_wp.sd; q = re_wp.q; k = re_wp.k; } else { sd = y == 0 ? 0 : x == 0 ? 1 : -1; q = sd == 1 ? y : x; k = -1; }
    if (sd < 0 || !re_wrows(sd, q)) { re_say("Put a wall there first (Walls & heights).", WS_RED); return; }
    const int cave = re_kwset(sd, q) < 0, up = re_wrows(sd, q); if (cave && kd == RE_WPH) { re_say("A cave wall always has the same height.", WS_RED); return; }
    if (kd == RE_WPH) { const int u = re_wup(m) + (tool == 3 ? -1 : 1); if (u < 4 || u > 14) { re_say("A wall is 4 to 14 steps high.", WS_RED); return; }   /* the height: all palace walls of the room */
        const int d = u - re_wup(m); m->wup = u; for (int i = 0; i < m->nwp; i++) { lkr_wpsize(re_cat, m->wp[i].kind, &w, &h); if (m->wp[i].kind != LKP_PILLAR && re_kwset(m->wp[i].side, m->wp[i].q) >= 0 && m->wp[i].k + h > u) m->wp[i].k = (int8_t)(m->wp[i].k + d); if (m->wp[i].k < 0) m->wp[i].k = 0; } re_wpclean(); re_snap();
        { char b[80]; snprintf(b, sizeof b, "%s: %d", lk_ws_tr("Wall height"), u); snprintf(re_msg, sizeof re_msg, "%s", b); re_msgc = WS_GREEN; } return; }
    for (int i = 0; i < m->nwp; i++) { lkr_wpsize(re_cat, m->wp[i].kind, &w, &h); if (m->wp[i].side != sd || q < m->wp[i].q || q >= m->wp[i].q + w || (tool != 3 && m->wp[i].kind != kd)) continue; if (k >= 0 && m->wp[i].kind != LKP_PILLAR && (k < m->wp[i].k || k >= m->wp[i].k + h)) continue; best = i; }   /* (the last = the top one) */
    if (best >= 0) { re_wpdel(best); re_snap(); return; } if (tool == 3) return;
    if (m->nwp >= 96) { re_say("No room for this here.", WS_RED); return; }
    { const int sy = cave ? 2 : re_cat->kw[re_kwset(sd, q)].style; if ((kd >= LKP_ORN && kd <= LKP_DEMON && sy) || (kd == LKP_PILLAR && (sy == 2 || sy >= 5))) { re_say(kd == LKP_PILLAR ? "This wall has no pillars." : "This part only fits the palace wall.", WS_RED); return; } }
    lkr_wpsize(re_cat, kd, &w, &h); if (k < 0) k = kd >= LKP_TORCH ? re_cat->to[kd - LKP_TORCH].k0 : K0[kd] == 99 ? up - h - (kd == LKP_SKULL) : K0[kd]; else if (w > 1 || h > 2) k -= h / 2; if (k + h > up) k = up - h; if (k < 0) k = 0; if (kd == LKP_PILLAR) k = 0;
    if (h > up && kd != LKP_PILLAR) { re_say(cave ? "A cave wall is too low for this." : "The wall is too low for this (card 'Wall height').", WS_RED); return; }
    if (w > 1) q -= w / 2; { int a0 = q < 0 ? 0 : q; q = a0; static const int D[7] = { 0, 1, -1, 2, -2, 3, -3 }; int ok = 0;   /* the nearest place where it fits */
        for (int t = 0; t < 7 && !ok; t++) { const int c = a0 + D[t]; ok = c >= 0; for (int a = c; a < c + w && ok; a++) if (re_wrows(sd, a) < k + h) ok = 0;
            for (int i = 0; i < m->nwp && ok; i++) { int w2, h2; const lkr_wpart *P = &m->wp[i]; lkr_wpsize(re_cat, P->kind, &w2, &h2); if (P->side != sd || P->kind == LKP_PILLAR || kd == LKP_PILLAR || (P->kind >= LKP_TORCH) != (kd >= LKP_TORCH)) continue; if (c < P->q + w2 && P->q < c + w && k < P->k + h2 && P->k < k + h) ok = 0; }
            if (ok) { m->wp[m->nwp].side = (int8_t)sd; m->wp[m->nwp].q = (int8_t)c; m->wp[m->nwp].k = (int8_t)k; m->wp[m->nwp].kind = (int8_t)kd; const int n0 = ++m->nwp; re_wpclean(); if (m->nwp < n0) ok = 0; } if (w == 1) break; }
        if (!ok) { re_say("No room for this here.", WS_RED); return; } }
    re_snap(); }
static void re_apply(int x, int y, int erase) {   /* the tool at a cell (A / a click; erase = X / right click) */
    if (re_cat_sel == 12) { rs_apply(x, y, erase); return; }   /* scenes (roomscn.c) */
    re_model *m = &re_m; const int cat = re_cat_sel, tool = erase ? 3 : re_tool; const char *it = re_items(cat, re_item);
    if (re_tnpop) { re_tnpop = 0; return; }   /* (the Test Nigel window, 2026-12-18) */
    if (re_xpop) { re_xpop = 0; return; }   /* a click beside the exit window closes it */
    if (re_fpop) { re_fpop = 0; return; }   /* (the figure window as well) */
    if (re_tpop) { re_tpop = 0; return; }   /* (and the trigger window, 2026-12-18) */
    if (re_ppop) { re_ppop = 0; return; }   /* (the platform window, 2026-12-19) */
    if (re_hpop) { re_hpop = 0; return; }   /* (the house window) */
    if (re_padd >= 0 && re_padd < m->nf && !erase) { re_fig *P = &m->f[re_padd];   /* waypoints by clicks (2026-12-19) */
        if (x < 0 || y < 0 || x >= m->W || y >= m->H) return; if (P->np >= 16) { re_say("At most 16 waypoints.", WS_RED); return; }
        { const int lx = P->np ? P->pt[P->np - 1][0] : P->x, ly = P->np ? P->pt[P->np - 1][1] : P->y, lh = P->np ? P->pt[P->np - 1][2] : P->ph; const int same = x == lx && y == ly;   /* the same cell again = straight up one step (user 2026-12-19: a platform that only goes up and down) */
        P->pt[P->np][0] = x; P->pt[P->np][1] = y; P->pt[P->np][2] = same ? (lh < 15 ? lh + 1 : 15) : lh; P->np++; } re_snap(); { char b[120]; snprintf(b, sizeof b, lk_ws_tr("Waypoint %d set. Click the next cell, B = done."), P->np); re_say(b, WS_GREEN); } return; }
    if (!erase && tool == 0 && cat != 0 && cat != 2 && cat != 3 && cat != 5) for (int i = m->nf - 1; i >= 0; i--) { const re_fig *P = &m->f[i];   /* a click on a platform opens its window from every tab but the terrain ones (user 2026-12-19: 'I must know it lies in Game objects'); its picture covers its cell and the ones NW / NE of it */
        if (re_isplat(P) && x >= P->x - 1 && x <= P->x && y >= P->y - 1 && y <= P->y) { re_ppi = i; re_ppop = 1; re_pprow = 0; re_msg[0] = 0; return; } }
    if (!erase && tool == 0 && cat != 0 && cat != 2 && cat != 3 && cat != 5) { const int k = re_figat(x, y);   /* user 2026-12-19: a click on ANY placed figure / enemy / chest opens its window, whatever tab is open (in Triggers an area / floor switch there comes first) */
        if (k >= 0 && !(cat == 8 && re_tat(x, y) >= 0) && !re_isplat(&m->f[k])) { if (re_islift(&m->f[k])) { re_say("{hero} can lift it, carry it and set it down; on a floor switch it keeps the switch pressed. The eraser takes it away.", WS_GOLD); return; } re_fpi = k; re_fpop = 1; re_fprow = 0; re_msg[0] = 0; return; } }
    if (x >= m->W || y >= m->H) {   /* outside the room (only the floor pen gets here): the room grows, a rectangle at its second corner */
        if (x >= RE_N || y >= RE_N || erase || !re_inframe()) { re_say("Outside the room: paint floor there first (Floor, a height).", WS_RED); return; }
        if (tool != 1) re_grow(x, y); }
    if (RE_FIG(cat)) {   /* own figures (2026-12-12): pen = set (a click on a figure opens its window), eraser = away, picker = its kind */
        const int k = re_figat(x, y);
        if (tool == 3) { if (k >= 0) { int pr; memmove(&m->f[k], &m->f[k + 1], (size_t)(m->nf - k - 1) * sizeof m->f[0]); m->nf--; re_fpi = -1; re_snap(); if (re_nbook(m->f, m->nf, &pr) && !pr) re_say("Taken out. Without a priest {hero} takes the church books as items.", WS_GOLD); else re_say("Figure taken out.", WS_GREEN); } return; }   /* (2026-12-18: books without a priest) */
        if (tool == 4) { if (k >= 0) for (int c = 4; c <= 9; c++) if (RE_FIG(c)) for (int i = 0; re_items(c, i); i++) if (!strcmp(re_items(c, i), m->f[k].fig)) { re_cat_sel = c; re_item = i; } re_tool = 0; return; }   /* (picker: the tab of its kind) */
        if (k >= 0 && !strcmp(m->f[k].fig, "church_priest")) { re_say("The church priest: a book on the lectern in front of him = save / cure.", WS_GOLD); return; }
        if (k >= 0 && re_isbook(&m->f[k])) { int pr; re_nbook(m->f, m->nf, &pr); if (pr) re_sayh("A church book: %s lays it on the lectern in front of the priest.", WS_GOLD); else re_say("Without a priest this book is a plain item. Add the church priest.", WS_RED); return; }   /* (2026-12-18 church bug test) */
        if (k >= 0 && re_islift(&m->f[k])) { re_say("{hero} can lift it, carry it and set it down; on a floor switch it keeps the switch pressed. The eraser takes it away.", WS_GOLD); return; }   /* (2026-12-18: nothing to set, no window) */
        if (k >= 0 && re_isplat(&m->f[k])) { re_ppi = k; re_ppop = 1; re_pprow = 0; re_msg[0] = 0; return; }   /* a platform: its own window (2026-12-19) */
        if (k >= 0) { re_fpi = k; re_fpop = 1; re_fprow = 0; re_msg[0] = 0; return; }
        if (it && re_cat && lkr_figure_of(re_cat, it) >= 0 && re_cat->fig[lkr_figure_of(re_cat, it)].group == 6) {   /* a moving platform (2026-12-19): also over a hole; its window gives it waypoints */
            int np = 0; for (int i = 0; i < m->nf; i++) np += re_isplat(&m->f[i]); if (np >= 8) { re_say("At most 8 platforms per room.", WS_RED); return; } if (m->nf >= RE_MAXF) return;
            re_fig *P = &m->f[m->nf++]; memset(P, 0, sizeof *P); snprintf(P->fig, sizeof P->fig, "%s", it); P->x = x; P->y = y; P->face = 0; P->area = 2; P->ph = m->h[x][y] ? m->h[x][y] : m->g; P->pwait = 60; P->pspd = 1; snprintf(P->name, sizeof P->name, "%s", re_elname(it));
            re_snap(); re_ppi = m->nf - 1; re_ppop = 1; re_pprow = 1; re_say("Platform set. 'Waypoints': click the cells it moves to.", WS_GREEN); return; }
        if (!it) return; if (!m->h[x][y]) { re_say("A figure needs floor.", WS_RED); return; }
        { int bad = 0;   /* bug test 2026-12-12: only free plain floor (the composer leaves a figure out on an exit door, stairs, an object, water or a wall cell) */
          for (int i = 0; i < m->ne && !bad; i++) { const re_exit *q = &m->e[i]; for (int j = 0; j < q->width; j++) if (q->x + ((q->dir == 0 || q->dir == 2) ? j : 0) == x && q->y + ((q->dir == 1 || q->dir == 3) ? j : 0) == y) bad = 1; }
          if (!bad && re_R && x + 12 < 74 && y + 12 < 74) { const uint16_t w = re_R->hm[(y + 12) * 74 + x + 12]; int was = 0; for (int i = 0; i < re_R->nfig; i++) if (re_R->fig[i].x == x && re_R->fig[i].y == y) was = 1;   /* (the composed picture may still hold an erased figure here) */
            if ((w & 0x20FF) || ((w & 0x4000) && !was)) bad = 1; }
          if (!bad) for (int i = 0; i < m->nt; i++) if (m->t[i].plate && m->t[i].x0 == x && m->t[i].y0 == y) bad = 1;   /* (2026-12-18: not on a floor switch) */
          if (bad) { re_say("A figure needs free floor (no exit, stairs, object or water).", WS_RED); return; } }
        if (m->nf >= RE_MAXF) { re_say("The editor holds 128 figures per room.", WS_RED); return; }
        re_fig *F = &m->f[m->nf]; memset(F, 0, sizeof *F); snprintf(F->fig, sizeof F->fig, "%s", it); F->x = x; F->y = y; F->face = 2; F->area = 2; snprintf(F->name, sizeof F->name, "%s", re_elname(it));
        if (re_islift(F)) { int nl = 0; for (int i = 0; i < m->nf; i++) nl += re_islift(&m->f[i]); F->face = 0;   /* a crate / vase (2026-12-18) */
            m->nf++; re_snap();
            if (nl < 12 && !strcmp(F->fig, "church_priest")) { re_say("Set: the church priest. A book on the lectern in front of him = save / cure.", WS_GREEN); return; }   /* (not liftable) */
            if (nl < 12 && re_isbook(F)) { int pr; re_nbook(m->f, m->nf, &pr); if (pr) re_sayh("Set: %s lays the book on the lectern in front of the priest.", WS_GREEN); else re_say("Set. Without a priest this book is a plain item: add the priest.", WS_GOLD); return; }   /* (2026-12-18 church bug test) */
            re_say(nl >= 12 ? "Set. At most 12 things to lift per room; this one is left out." : "Set: {hero} can lift it and set it down, also onto a floor switch.", nl >= 12 ? WS_RED : WS_GREEN); return; }
        if (cat == 7) { int nch = 0; for (int i = 0; i < m->nf; i++) nch += re_ischest(&m->f[i]); F->item = 0x3A; F->gold = 100; F->mark = -1; F->face = strcmp(F->fig, "chest_box") ? 0 : 1;   /* (wood: NE, box: SE) */   /* a chest (2026-12-16): 100 gold until its window says otherwise */
            m->nf++; re_snap(); re_say(nch >= 12 ? "Chest set. At most 12 chests per room; this one is left out." : "Chest set (100 gold). Click it to choose what is inside.", nch >= 12 ? WS_RED : WS_GREEN); return; }
        if (cat == 6) { int nfo = 0; for (int i = 0; i < m->nf; i++) if (m->f[i].fight) nfo += m->f[i].count > 0 ? m->f[i].count : 1; F->fight = 1; F->count = 1; F->wave = 0; re_miroset(F);   /* an enemy fights by default (user 2026-12-14); click it to make it talk or come as a wave */
            m->nf++; re_snap(); re_say(nfo >= 72 ? "Enemy set. At most 72 enemies fight per room; this one is left out." : "Enemy set: it fights. Click it for its wave and count.", nfo >= 72 ? WS_RED : WS_GREEN);   /* 6 pages of 12 (tools/patch_ownfoe.py v4) */ return; }
        m->nf++; re_snap(); re_say("Figure set. Click it for its name and text.", WS_GREEN); return; }
    if (x < 0 || y < 0 || x >= m->W || y >= m->H) return;
    if (cat == 10) { re_happly(x, y, tool); return; }
    if (cat == 11) { re_wpapply(x, y, tool); return; }
    if (cat == 8) {   /* trigger areas (2026-12-18): a rectangle like the grounds' Rectangle tool (pad: A = corner 1, A = corner 2; mouse: press, drag, release); a click on an area = its window; eraser = away */
        const int k = re_tat(x, y);
        if (tool == 3) { re_rect = 0; if (k >= 0) { re_tdel(k); re_snap(); re_say("Trigger area deleted.", WS_GREEN); } return; }
        if (tool == 4) return;
        if (re_item > 0 && !re_rect) {   /* a FLOOR SWITCH card (2026-12-18): a click on the floor sets one (with a new switch it turns on), a click on an area / floor switch opens its window */
            if (k >= 0) { re_selt = k; re_tpop = 1; re_tprow = 0; re_msg[0] = 0; return; }
            if (!m->h[x][y]) { re_say("A floor switch needs floor.", WS_RED); return; }
            { int bad = re_figat(x, y) >= 0;   /* (bug test 2026-12-18: the composer leaves a floor switch out on an exit door, an object, stairs, water or a figure's cell) */
              for (int i = 0; i < m->ne && !bad; i++) { const re_exit *q = &m->e[i]; for (int j = 0; j < q->width; j++) if (q->x + ((q->dir == 0 || q->dir == 2) ? j : 0) == x && q->y + ((q->dir == 1 || q->dir == 3) ? j : 0) == y) bad = 1; }
              if (!bad && re_R && x + 12 < 74 && y + 12 < 74) { const uint16_t w = re_R->hm[(y + 12) * 74 + x + 12]; int was = 0; for (int i = 0; i < re_R->nfig; i++) if (re_R->fig[i].x == x && re_R->fig[i].y == y) was = 1; if ((w & 0x20FF) || ((w & 0x4000) && !was)) bad = 1; }
              if (bad) { re_say("A floor switch needs free floor (no exit, stairs, object, water or figure).", WS_RED); return; } }
            if (m->nt >= RE_MAXT) { re_say("At most 16 trigger areas and floor switches per room.", WS_RED); return; }
            { const char *it8 = re_items(8, re_item); re_trig *T = &m->t[m->nt++]; T->x0 = T->x1 = x; T->y0 = T->y1 = y; T->plate = it8 && !strcmp(it8, "switch_square") ? 2 : 1; T->hold = 0; T->npage = 0; T->acts = re_tbit("switch_on"); T->swp = 0;
              { const int v = re_sw_new(); if (v >= 0) T->swp = v + 1; } }
            re_selt = m->nt - 1; re_tpop = 1; re_tprow = 0; re_snap(); re_say("Floor switch set: jumping onto it turns its switch on. Exits and chests can wait for that switch.", WS_GREEN); return; }
        if (re_rect) { re_rect = 0; if (m->nt >= RE_MAXT) { re_say("At most 16 trigger areas per room.", WS_RED); return; }
            re_trig *T = &m->t[m->nt++]; T->x0 = re_rx < x ? re_rx : x; T->x1 = re_rx > x ? re_rx : x; T->y0 = re_ry < y ? re_ry : y; T->y1 = re_ry > y ? re_ry : y; T->acts = 0; T->swp = 0; T->plate = 0; T->hold = 0; T->npage = 0;   /* a new area does nothing until an action is chosen in its window (user 2026-12-19: a forgotten 'Start fight' default made all enemies wait; was 'fight' since 2026-12-17) */
            re_selt = m->nt - 1; re_tpop = 1; re_tprow = 0; re_snap(); re_say("Trigger area set.", WS_GREEN); return; }
        if (k >= 0 && !(re_selt == k && !re_tpop)) { re_selt = k; re_tpop = 1; re_tprow = 0; re_msg[0] = 0; return; }   /* (A again on the chosen area after its window was closed = a new area begins there: areas may overlap, 2026-12-18 late) */
        if (m->nt >= RE_MAXT) { re_say("At most 16 trigger areas per room.", WS_RED); return; }
        re_rect = 1; re_rx = x; re_ry = y; re_selt = -1; re_say("Trigger area: now the other corner.", WS_GOLD); return; }
    if (cat == 5) {   /* grounds (2026-12-11): pen / rectangle / fill (the connected area of the same ground) / eraser (back to the default) / picker */
        if (tool == 4) { if (m->gd[x][y]) for (int i = 0; re_items(5, i); i++) if (!strcmp(re_items(5, i), re_gk[m->gd[x][y] - 1])) re_item = i; re_tool = 0; return; }
        const int gq = tool == 3 ? 0 : (it ? re_gid(it) : -1); if (gq < 0) return; if (gq) re_recent(lkr_ground(re_cat, it));
        if (tool == 1) { if (!re_rect) { re_rect = 1; re_rx = x; re_ry = y; re_say("Rectangle: now the other corner.", WS_GOLD); return; }
            re_rect = 0; for (int yy = (re_ry < y ? re_ry : y); yy <= (re_ry > y ? re_ry : y); yy++) for (int xx = (re_rx < x ? re_rx : x); xx <= (re_rx > x ? re_rx : x); xx++) { m->gd[xx][yy] = (uint8_t)gq; if (gq && !m->h[xx][yy] && xx < m->W && yy < m->H) m->h[xx][yy] = (uint8_t)m->g; } re_snap(); return; }   /* (holes inside get floor too, 2026-12-19) */
        if (tool == 2) { const int from = m->gd[x][y]; if (from == gq) return; static int st[RE_N * RE_N]; int sp = 0; st[sp++] = x * RE_N + y; m->gd[x][y] = (uint8_t)gq;
            while (sp) { int c = st[--sp], cx = c / RE_N, cy = c % RE_N; static const int D[4][2] = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} };
                for (int d = 0; d < 4; d++) { int nx = cx + D[d][0], ny = cy + D[d][1]; if (nx < 0 || ny < 0 || nx >= m->W || ny >= m->H || m->gd[nx][ny] != from || !m->h[nx][ny]) continue; m->gd[nx][ny] = (uint8_t)gq; st[sp++] = nx * RE_N + ny; } }
            re_snap(); return; }
        if (gq && !m->h[x][y]) { m->h[x][y] = (uint8_t)m->g; m->gd[x][y] = (uint8_t)gq; re_snap(); re_say("The hole is floor again (at the room's ground height).", WS_GREEN); return; }   /* user 2026-12-19: a ground painted onto a hole fills it (no need to know the Heights pen) */
        if (m->gd[x][y] == gq) return; m->gd[x][y] = (uint8_t)gq; re_snap(); return; }
    if (tool == 4) {   /* picker */
        int k = re_elat(x, y); if (k >= 0) { re_cat_sel = 1; for (int i = 0; re_items(1, i); i++) if (!strcmp(re_items(1, i), m->p[k].el)) re_item = i; re_tool = 0; return; }
        re_hsel = re_hlevel(m->h[x][y]); re_cat_sel = 0; re_item = 0; re_tool = 0; return; }   /* (a hole -> RE_HOLE) */
    if (cat == 0 && it && (!strncmp(it, "bw", 2) || !strncmp(it, "kw", 2))) {   /* back walls (2026-12-12, user: set by hand, only at the room's end = the two back edges) */
        const int w = re_wid(it + 3);
        int x0 = x, y0 = y, x1 = x, y1 = y, any = 0;
        if (tool == 1) { if (!re_rect) { re_rect = 1; re_rx = x; re_ry = y; re_say("Rectangle: now the other corner.", WS_GOLD); return; }
            re_rect = 0; x0 = re_rx < x ? re_rx : x; x1 = re_rx > x ? re_rx : x; y0 = re_ry < y ? re_ry : y; y1 = re_ry > y ? re_ry : y; }
        for (int yy = y0; yy <= y1; yy++) for (int xx = x0; xx <= x1; xx++) for (int sd = 0; sd < 2; sd++) { const int a = sd ? yy : xx; if ((sd ? xx : yy) != 0 || !m->h[xx][yy]) continue;
            const int nv = tool == 3 ? 0 : w; if (nv != m->wl[sd][a] && (re_kwset(sd, a) >= 0 || (it[0] == 'k' && m->wl[sd][a]))) for (int q = a - 3; q <= a + 1; q++) if (q >= 0 && q < RE_N && m->wdr[sd][q] && (re_kwset(sd, a) < 0 || a <= q - 1 + (m->wdr[sd][q] == 2 ? 2 : 3))) { m->wdr[sd][q] = 0;   /* another kind of wall / none: a kit door reaches from one cell before its opening */
                for (int i = m->ne - 1; i >= 0; i--) if (m->e[i].dir == (sd ? 3 : 0) && (sd ? m->e[i].y : m->e[i].x) == q && (sd ? m->e[i].x : m->e[i].y) == 0) { memmove(&m->e[i], &m->e[i + 1], (size_t)(m->ne - i - 1) * sizeof m->e[0]); m->ne--; re_selx = -1; } }
            if (m->wl[sd][a] != nv) { m->wl[sd][a] = (uint8_t)nv; any = 1; }
            if (!nv) for (int q = a - re_dwidth(sd) + 1; q <= a; q++) if (q >= 0 && m->wdr[sd][q]) { m->wdr[sd][q] = 0;   /* no wall: its door goes too, and the cave door's exit */
                for (int i = m->ne - 1; i >= 0; i--) if (m->e[i].dir == (sd ? 3 : 0) && (sd ? m->e[i].y : m->e[i].x) == q && (sd ? m->e[i].x : m->e[i].y) == 0) { memmove(&m->e[i], &m->e[i + 1], (size_t)(m->ne - i - 1) * sizeof m->e[0]); m->ne--; re_selx = -1; } } }
        if (!any) { if (x0 != 0 && y0 != 0 && x1 != 0 && y1 != 0) re_say("Back walls go on the back edges of the room (top left / top right).", WS_RED); return; }
        re_wpclean(); re_snap(); return; }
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
            re_rect = 0; re_grow(re_rx > x ? re_rx : x, re_ry > y ? re_ry : y); for (int yy = (re_ry < y ? re_ry : y); yy <= (re_ry > y ? re_ry : y); yy++) for (int xx = (re_rx < x ? re_rx : x); xx <= (re_rx > x ? re_rx : x); xx++) if (xx < m->W && yy < m->H) m->h[xx][yy] = (uint8_t)h; re_snap(); return; }
        if (tool == 2) { const int from = m->h[x][y]; if (from == h) return; static int st[RE_N * RE_N]; int sp = 0; st[sp++] = x * RE_N + y; m->h[x][y] = (uint8_t)h;
            while (sp) { int c = st[--sp], cx = c / RE_N, cy = c % RE_N; static const int D[4][2] = { {1, 0}, {-1, 0}, {0, 1}, {0, -1} };
                for (int d = 0; d < 4; d++) { int nx = cx + D[d][0], ny = cy + D[d][1]; if (nx < 0 || ny < 0 || nx >= m->W || ny >= m->H || m->h[nx][ny] != from) continue; m->h[nx][ny] = (uint8_t)h; st[sp++] = nx * RE_N + ny; } }
            re_snap(); return; }
        if (m->h[x][y] == h) return; m->h[x][y] = (uint8_t)h; re_snap(); return; }
    if (tool == 3) {   /* eraser: element, then ladder, then stair, then exit at the cell */
        int k = re_elat(x, y); if (k >= 0) { memmove(&m->p[k], &m->p[k + 1], (size_t)(m->np - k - 1) * sizeof m->p[0]); m->np--; re_snap(); return; }
        for (int i = 0; i < m->nl; i++) if (x == m->l[i].x && y == m->l[i].y) { memmove(&m->l[i], &m->l[i + 1], (size_t)(m->nl - i - 1) * sizeof m->l[0]); m->nl--; re_snap(); return; }
        for (int i = 0; i < m->ns; i++) if (x >= m->s[i].x && x <= m->s[i].x + 1 + re_stcar(&m->s[i]) && y >= m->s[i].y && y < m->s[i].y + re_stlen(m, &m->s[i])) { memmove(&m->s[i], &m->s[i + 1], (size_t)(m->ns - i - 1) * sizeof m->s[0]); m->ns--; re_snap(); return; }
        for (int i = 0; i < m->ne; i++) if (abs(x - m->e[i].x) <= 1 && abs(y - m->e[i].y) <= 1) { re_door_of_exit(i); memmove(&m->e[i], &m->e[i + 1], (size_t)(m->ne - i - 1) * sizeof m->e[0]); m->ne--; re_snap(); return; }
        return; }
    if (!it) return;
    if (cat == 1) {
        if (tool == 1) { if (!re_rect) { re_rect = 1; re_rx = x; re_ry = y; re_say("Rectangle: now the other corner.", WS_GOLD); return; }
            re_rect = 0; for (int yy = (re_ry < y ? re_ry : y); yy <= (re_ry > y ? re_ry : y); yy++) for (int xx = (re_rx < x ? re_rx : x); xx <= (re_rx > x ? re_rx : x); xx++) if (xx < m->W && yy < m->H && m->h[xx][yy] && re_elat(xx, yy) < 0 && m->np < RE_MAXP) { re_place *q = &m->p[m->np++]; snprintf(q->el, sizeof q->el, "%s", it); q->x = xx; q->y = yy; }
            re_snap(); if (m->np >= RE_MAXP) re_say("At most 600 objects per room.", WS_RED); return; }
        int k = re_elat(x, y); if (k >= 0 && !strcmp(m->p[k].el, it)) return; if (!m->h[x][y]) { re_say("An object needs floor.", WS_RED); return; }
        if (k >= 0) snprintf(m->p[k].el, sizeof m->p[k].el, "%s", it); else if (m->np >= RE_MAXP) { re_say("At most 600 objects per room.", WS_RED); return; } else { re_place *q = &m->p[m->np++]; snprintf(q->el, sizeof q->el, "%s", it); q->x = x; q->y = y; }
        re_snap(); return; }
    if (cat == 2 && !strncmp(it, "lad:", 4)) {   /* ladder (2026-12-13): the foot cell in front of a higher wall: NE = the cell behind (y - 1), NW = the cell to the left (x - 1); a second click on a ladder with both walls turns it */
        const int f = m->h[x][y], ne = y > 0 && f && m->h[x][y - 1] > f, nw = x > 0 && f && m->h[x - 1][y] > f; int k = -1;
        for (int i = 0; i < m->nl; i++) if (m->l[i].x == x && m->l[i].y == y) k = i;
        if (!ne && !nw) { re_say("A ladder goes in front of a higher wall (the cell behind or left of the cursor).", WS_RED); return; }
        if (k >= 0) { re_ladder *L = &m->l[k]; const int want = (ne && nw) ? !L->nw : nw; if (want == L->nw && !strcmp(L->name, it + 4)) return; L->nw = want; snprintf(L->name, sizeof L->name, "%s", it + 4); re_snap(); return; }
        if (m->nl >= 16) { re_say("At most 16 ladders per room.", WS_RED); return; } re_ladder *L = &m->l[m->nl++]; L->x = x; L->y = y; L->nw = !ne; snprintf(L->name, sizeof L->name, "%s", it + 4); re_snap(); return; }
    if (cat == 2 && lkr_kstair(re_cat, it) >= 0) {   /* step stairs (2026-12-23: wood, planks, logs): 2 cells wide, one row per step, any height from 2 to 10 */
        const int top = y > 0 ? m->h[x][y - 1] : 0, n = top ? top - m->h[x][y] : 0; int ok = m->h[x][y] && n >= 2 && n <= 10 && x + 1 < m->W && y + n <= m->H;
        for (int a = 0; a < 2 && ok; a++) { if (m->h[x + a][y - 1] != top) ok = 0; for (int b = 0; b < n && ok; b++) if (m->h[x + a][y + b] != m->h[x][y]) ok = 0; }
        if (!ok) { static char b[200]; if (n >= 2 && n <= 10) { snprintf(b, sizeof b, "%s 2 x %d", lk_ws_tr("These stairs need more free floor in front of the wall:"), n); snprintf(re_msg, sizeof re_msg, "%s", b); re_msgc = WS_RED; } else re_say("These stairs go in front of a floor that is 2 to 10 steps higher.", WS_RED); return; }
        if (re_stbusy(m, x, y, top, it)) { re_say("Another stair stands there.", WS_RED); return; } if (m->ns >= 16) { re_say("At most 16 stairs per room.", WS_RED); return; } re_stair *s = &m->s[m->ns++]; s->x = x; s->y = y; s->top = top; snprintf(s->name, sizeof s->name, "%s", it); re_snap(); return; }
    if (cat == 2 && !strcmp(it, "carpet")) {   /* the castle's carpet stairs (2026-12-22): 3 cells wide (2 of carpet, 1 of stone steps with the railing), 2 cells per step, any height from 2 on */
        const int top = y > 0 ? m->h[x][y - 1] : 0, n = top ? top - m->h[x][y] : 0, len = 2 * n - 1; int ok = m->h[x][y] && n >= 2 && n <= 10 && x + 2 < m->W && y + len <= m->H && y >= 2;
        for (int a = 0; a < 3 && ok; a++) { if (m->h[x + a][y - 1] != top || (a < 2 && m->h[x + a][y - 2] != top)) ok = 0; for (int b = 0; b < len && ok; b++) if (m->h[x + a][y + b] != m->h[x][y]) ok = 0; }
        if (!ok) { static char b[200]; if (n >= 2 && n <= 10) { snprintf(b, sizeof b, "%s 3 x %d", lk_ws_tr("Carpet stairs need more free floor in front of the wall:"), len); snprintf(re_msg, sizeof re_msg, "%s", b); re_msgc = WS_RED; } else re_say("Carpet stairs go in front of a floor that is 2 to 10 steps higher.", WS_RED); return; }
        if (re_stbusy(m, x, y, top, it)) { re_say("Another stair stands there.", WS_RED); return; } if (m->ns >= 16) { re_say("At most 16 stairs per room.", WS_RED); return; } re_stair *s = &m->s[m->ns++]; s->x = x; s->y = y; s->top = top; snprintf(s->name, sizeof s->name, "%s", it); re_snap(); return; }
    if (cat == 2) {   /* stairs: the first step cell in front of a higher terrace (the cell behind it) */
        const int top = y > 0 ? m->h[x][y - 1] : 0;
        if (y < 1 || x + 1 >= m->W || y + 3 > m->H || !m->h[x][y] || top - m->h[x][y] != 4 || m->h[x + 1][y - 1] != top) { re_say("Stairs go in front of a terrace wall one floor height up (the cell behind the cursor).", WS_RED); return; }
        if (re_stbusy(m, x, y, top, it)) { re_say("Another stair stands there.", WS_RED); return; } if (m->ns >= 16) { re_say("At most 16 stairs per room.", WS_RED); return; } re_stair *s = &m->s[m->ns++]; s->x = x; s->y = y; s->top = top; snprintf(s->name, sizeof s->name, "%s", it); re_snap(); return; }
    if (cat == 3) {   /* exits: at the room's edge; the target = the one chosen in the palette (back to where the workshop opened, or an own room) */
        int to, tx, ty, toe; if (!re_target(re_tsel, &to, &tx, &ty, &toe)) { to = -1; }
        for (int i = 0; i < m->ne; i++) if (x >= m->e[i].x && y >= m->e[i].y && x <= m->e[i].x + ((m->e[i].dir == 0 || m->e[i].dir == 2) ? m->e[i].width - 1 : 0) && y <= m->e[i].y + ((m->e[i].dir == 1 || m->e[i].dir == 3) ? m->e[i].width - 1 : 0)) {   /* a click on an exit: choose it */
            re_selx = i; re_tsel = 0; { char nb[64]; for (int k = 0; k < 200 && re_target_name(k, nb, sizeof nb); k++) { int t2, a2, b2, e2; if (re_target(k, &t2, &a2, &b2, &e2) && t2 == m->e[i].to && e2 == m->e[i].toe) { re_tsel = k; break; } } }
            re_xpop = 1; re_msg[0] = 0; return; }   /* a click on an exit: it is chosen and its window opens (target list + delete) */
        if (to < 0) { for (int k = 1; k < 200 && to < 0; k++) if (re_target(k, &to, &tx, &ty, &toe)) re_tsel = k; else break; }   /* no target chosen yet: the first possible one; the window that opens lets you change it */
        if (to < 0) { re_say("There is no room to lead to yet (make a second room first).", WS_RED); return; }
        if (!strcmp(it, "narrow_door") && (x != 0 || re_kwset(1, y) < 0 || !re_cat->kw[re_kwset(1, y)].s[1].d[1].w)) { re_say("The narrow door only fits the left palace wall.", WS_RED); return; }
        if ((!strcmp(it, "cave_door") || !strcmp(it, "narrow_door")) && (x == 0 || y == 0) && re_kwset(y == 0 && it[0] == 'c' ? 0 : 1, y == 0 && it[0] == 'c' ? x : y) >= 0) {   /* a door in a kit wall: its opening at the click (2 cells wide, the narrow one 1), the frame reaches one cell further on both sides */
            const int nar = it[0] == 'n', side = y == 0 && !nar ? 0 : 1, ks = re_kwset(side, side ? y : x), wd = ks >= 0 ? re_cat->kw[ks].s[side].d[nar].ex : 0; int q = side ? y : x, f0, fw; if (wd < 1) { re_say("This wall has no door.", WS_RED); return; } re_kwdoor(side, q, nar, &f0, &fw); if (q < f0) q = f0;
            for (int a = q - f0; a < q - f0 + fw; a++) if (a >= RE_N || re_kwset(side, a) < 0) { re_say("No room for this here.", WS_RED); return; }
            for (int a = q - 4; a <= q + 4; a++) if (a >= 0 && a < RE_N && m->wdr[side][a]) { re_say("Too close to the other door.", WS_RED); return; }
            for (int a = 0; a < wd; a++) if ((side ? q + a >= m->H : q + a >= m->W) || !m->h[side ? 0 : q + a][side ? q + a : 0]) { re_say("An exit needs floor.", WS_RED); return; }
            if (m->ne >= 16) { re_say("At most 16 exits per room.", WS_RED); return; }
            m->wdr[side][q] = nar ? 2 : 1; re_wpclean(); re_exit *e = &m->e[m->ne++]; memset(e, 0, sizeof *e); e->x = side ? 0 : q; e->y = side ? q : 0; e->dir = side ? 3 : 0; e->width = wd; e->to = to; e->tx = tx; e->ty = ty; e->toe = toe;
            re_snap(); re_selx = m->ne - 1; re_xpop = 1; re_say("Door set.", WS_GREEN); return; }
        if (!strcmp(it, "cave_door")) {   /* the door in a back wall + an exit 2 cells wide under its opening (the door's 2nd and 3rd cell = the click and the next) */
            const int side = y == 0 ? 0 : x == 0 ? 1 : -1, dw = re_dwidth(side < 0 ? 0 : side), a0 = side ? y : x, a = a0 >= 1 ? a0 - 1 : 0;
            if (side < 0) { re_say("A door goes into a back wall (the top left or top right edge).", WS_RED); return; }
            for (int q = a; q < a + dw; q++) if (q >= RE_N || !m->wl[side][q]) { re_say("Put a back wall there first (Walls & heights).", WS_RED); return; }
            for (int q = a - dw + 1; q < a + dw; q++) if (q >= 0 && q < RE_N && m->wdr[side][q]) { re_say("Too close to the other door.", WS_RED); return; }
            const int ex = side ? 0 : a, ey = side ? a : 0;   /* the exit on the door's 1st and 2nd cell, as in the source room 234 (height map: door type on x 13, 14 / y 13, 14 for doors starting at 13) */
            if ((side ? ey + 1 >= m->H : ex + 1 >= m->W) || !m->h[ex][ey] || !m->h[ex + !side][ey + side]) { re_say("An exit needs floor.", WS_RED); return; }
            if (m->ne >= 16) { re_say("At most 16 exits per room.", WS_RED); return; }
            m->wdr[side][a] = 1; re_exit *q = &m->e[m->ne++]; memset(q, 0, sizeof *q); q->x = ex; q->y = ey; q->dir = side ? 3 : 0; q->width = 2; q->look[0] = 0; q->to = to; q->tx = tx; q->ty = ty; q->toe = toe;
            re_snap(); re_selx = m->ne - 1; re_xpop = 1; re_say("Door set.", WS_GREEN); return; }
        int dir = y == m->H - 1 ? 2 : x == m->W - 1 ? 1 : y == 0 ? 0 : x == 0 ? 3 : -1;
        if (dir < 0) { re_say("Exits go on the edge of the room.", WS_RED); return; }
        if (!m->h[x][y]) { re_say("An exit needs floor.", WS_RED); return; }
        if (m->ne >= 16) { re_say("At most 16 exits per room.", WS_RED); return; }
        re_exit *q = &m->e[m->ne++]; memset(q, 0, sizeof *q); q->x = x; q->y = y; q->dir = dir; q->width = (dir == 0 || dir == 2) ? (x + 1 < m->W && m->h[x + 1][y] ? 2 : 1) : (y + 1 < m->H && m->h[x][y + 1] ? 2 : 1);
        q->look[0] = 0;   /* no look: the ground painted there (2026-12-12) */ q->to = to; q->tx = tx; q->ty = ty; q->toe = toe; re_snap(); re_selx = m->ne - 1; re_xpop = 1;
        re_say("Exit set.", WS_GREEN); return; }
}

static void re_door_of_exit(int i) {
    if (re_m.e[i].hd) { int k; for (int h = 0; h < re_m.nh; h++) for (k = re_m.ho[h].nd - 1; k >= 0; k--) { int x, y, d; re_hfront(&re_m.ho[h], k, &x, &y, &d); if (x == re_m.e[i].x && y == re_m.e[i].y && d == re_m.e[i].dir) { memmove(&re_m.ho[h].door[k], &re_m.ho[h].door[k + 1], (size_t)(re_m.ho[h].nd - k - 1) * sizeof re_m.ho[h].door[0]); re_m.ho[h].nd--; } } return; }   /* a house's door goes with its exit */   /* an exit on a back edge under a door (a cave door: the exit starts on the door's first cell): the door goes with it */
    const re_exit *q = &re_m.e[i]; if (q->dir == 0 && q->y == 0 && re_m.wdr[0][q->x]) re_m.wdr[0][q->x] = 0; if (q->dir == 3 && q->x == 0 && re_m.wdr[1][q->y]) re_m.wdr[1][q->y] = 0;
}
static void re_exit_retarget(void) {   /* the chosen exit takes the target row re_tsel */
    int to, tx, ty, toe; if (re_selx < 0 || re_selx >= re_m.ne || !re_target(re_tsel, &to, &tx, &ty, &toe)) return;
    re_exit *q = &re_m.e[re_selx]; if (q->to == to && q->toe == toe) return; q->to = to; q->tx = tx; q->ty = ty; q->toe = toe; re_snap(); re_say("Exit target changed.", WS_GREEN);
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
    if (re_cfail) { re_cfail = 0; { int ex, ey; if (sscanf(re_cerr, "exit %d,%d", &ex, &ey) == 2) snprintf(re_msg, sizeof re_msg, "%s %d,%d", lk_ws_tr("Something stands in this exit, the room cannot be shown or tested:"), ex, ey); else snprintf(re_msg, sizeof re_msg, "%s", re_cerr); } re_msgc = WS_RED; got = 1; }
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
#define re_plan (re_lay[4])   /* the PLAN view (user 2026-12-12, mock-up C 'Plan + Ansicht' kept isometric: 'komplett aus der Vogelperspektive, so dass ich dort vernuenftig setzen kann'):
                                   every cell flat at height 0, nothing hidden behind walls; colour = ground, tint + number = floor height, symbols for objects / stairs / exits */
static uint32_t re_hcol(int lv) {   /* Plan: one clearly own colour per floor height = per jumpable step (user 2026-12-12: 'Hoehe 1, 2, 3' must be told apart at a glance) */
    static const uint32_t neg[3] = { 0xFF7FB2E6u, 0xFF3C78C8u, 0xFF243C7Cu };   /* -1 light blue, -2 blue, -3 and below navy */
    static const uint32_t pos[13] = { 0xFF2F6D4Au, 0xFF4FA04Fu, 0xFF9CCB4Eu, 0xFFE2D45Au, 0xFFEFA548u, 0xFFE0705Au, 0xFFC85A9Eu, 0xFF8C6AD6u,
                                      0xFFC9CDD8u, 0xFFA87C52u, 0xFFF2EEAAu, 0xFFF2C6C6u, 0xFFFFFFFFu };   /* 0 dark green, 1 green, 2 lime, 3 yellow, 4 orange, 5 coral, 6 magenta, 7 violet, 8 silver, 9 brown, 10..12 pale */
    if (lv < 0) return neg[-lv - 1 < 2 ? -lv - 1 : 2];
    return pos[lv < 12 ? lv : 12];
}
static int re_wkind(int x, int y) {   /* Plan: 1 = water (rivers / channels / lakes, the 'Water' group without ice), 2 = lava, 0 = other (user 2026-12-12: 'Wasser sollte erkennbar sein, auch in der Planuebersicht') */
    if (!re_cat || !re_m.gd[x][y]) return 0; const int gi = lkr_ground(re_cat, re_gk[re_m.gd[x][y] - 1]); if (gi < 0) return 0; const lkc_ground *G = &re_cat->gr[gi];
    if (G->group >= 0 && G->group < re_cat->ngrp && !strcmp(re_cat->grs[G->group], "Lava")) return 2;
    if ((G->group >= 0 && G->group < re_cat->ngrp && !strcmp(re_cat->grs[G->group], "Water") && strcmp(G->key, "ice")) || G->blocked) return 1;
    return 0; }
static uint32_t re_wpat(int k, int ex, int ey) {   /* Plan: water / lava pattern inside a cell (ex, ey 0..31 along x / y): waves, so it is not taken for the blue minus heights */
    const int wv = (ey + ((ex >> 2) & 1 ? 1 : 0) * 2 + ((ex >> 3) & 1 ? 1 : 0)) & 7;
    if (k == 2) return wv == 0 ? 0xFFFFD27Au : 0xFFC8461Eu;
    return wv == 0 ? 0xFFA8DCFAu : 0xFF1E5FB4u; }
static int re_hdark(uint32_t c) { return (((c >> 16) & 255) * 3 + ((c >> 8) & 255) * 6 + (c & 255)) / 10 > 140; }   /* a light colour: dark text on it */
static int re_hh(int x, int y) { return re_plan ? 0 : (x >= re_m.W || y >= re_m.H) ? re_m.g : re_m.h[x][y]; }   /* outside the room (the floor pen on the frame): at the start floor */
static void re_cellpt(int x, int y, int h, int *px, int *py) { *px = 16 * (x - y); *py = 8 * (x + y) - 16 * h; }   /* BG-relative picture point of a cell corner */
static void re_diamond(int x, int y, uint32_t c, int a, int fill, int cx0, int cy0, int cx1, int cy1) {
    int h = re_hh(x, y), p[4][2]; re_cellpt(x, y, h, &p[0][0], &p[0][1]); re_cellpt(x + 1, y, h, &p[1][0], &p[1][1]); re_cellpt(x + 1, y + 1, h, &p[2][0], &p[2][1]); re_cellpt(x, y + 1, h, &p[3][0], &p[3][1]);
    const int Z = 1 << re_z; for (int k = 0; k < 4; k++) { p[k][0] = (int)floor((double)(p[k][0] - re_vx) / Z) + cx0; p[k][1] = (int)floor((double)(p[k][1] - re_vy) / Z) + cy0; }
    if (fill) for (int yy = p[0][1]; yy <= p[2][1]; yy++) { int d = yy - p[0][1] <= (p[2][1] - p[0][1]) / 2 ? yy - p[0][1] : p[2][1] - yy; for (int xx = p[0][0] - 2 * d; xx <= p[0][0] + 2 * d; xx++) if (xx >= cx0 && yy >= cy0 && xx < cx1 && yy < cy1) re_blend(xx, yy, c, fill); }
    for (int k = 0; k < 4; k++) re_line(p[k][0], p[k][1], p[(k + 1) % 4][0], p[(k + 1) % 4][1], c, a, cx0, cy0, cx1, cy1);
}
static int re_hidden(int x, int y) {   /* a house stands in front of the cell in the picture: no grid over it (2026-12-21) */
    int px, py, k; if (!re_m.nh || !re_R) return 0; re_cellpt(x, y, re_m.h[x][y], &px, &py); px -= re_R->U0 - 1184; py += 8 - (re_R->V0 - 192); if (px < 0 || py < 0 || px >= re_R->W || py >= re_R->H) return 0;
    k = re_R->z16[py * re_R->W + px]; return k != -32768 && k > 16 * re_m.h[x][y] + 6; }
static void re_tdraw(int x0, int y0, int x1, int y1, uint32_t c, int a, int fill, int cx0, int cy0, int cx1, int cy1) {   /* a trigger area (2026-12-18): its floor cells filled see-through, an outline only around the whole area (each cell at its own height) */
    if (x0 > x1) { const int t2 = x0; x0 = x1; x1 = t2; } if (y0 > y1) { const int t2 = y0; y0 = y1; y1 = t2; }
    const int Z = 1 << re_z;
    for (int y = y0; y <= y1 && y < re_m.H; y++) for (int x = x0; x <= x1 && x < re_m.W; x++) {
        int h = re_hh(x, y), p[4][2]; re_cellpt(x, y, h, &p[0][0], &p[0][1]); re_cellpt(x + 1, y, h, &p[1][0], &p[1][1]); re_cellpt(x + 1, y + 1, h, &p[2][0], &p[2][1]); re_cellpt(x, y + 1, h, &p[3][0], &p[3][1]);
        for (int k = 0; k < 4; k++) { p[k][0] = (int)floor((double)(p[k][0] - re_vx) / Z) + cx0; p[k][1] = (int)floor((double)(p[k][1] - re_vy) / Z) + cy0; }
        if (fill) for (int yy = p[0][1]; yy < p[2][1]; yy++) { int d = yy - p[0][1] <= (p[2][1] - p[0][1]) / 2 ? yy - p[0][1] : p[2][1] - yy; for (int xx = p[0][0] - 2 * d; xx < p[0][0] + 2 * d; xx++) if (xx >= cx0 && yy >= cy0 && xx < cx1 && yy < cy1) re_blend(xx, yy, c, fill); }
        const int edge[4] = { y == y0, x == x1 || x == re_m.W - 1, y == y1 || y == re_m.H - 1, x == x0 };   /* back-right, front-right, front-left, back-left edge of the cell */
        for (int k = 0; k < 4; k++) if (edge[k]) { re_line(p[k][0], p[k][1], p[(k + 1) % 4][0], p[(k + 1) % 4][1], c, a, cx0, cy0, cx1, cy1); if (a >= 200) re_line(p[k][0], p[k][1] + 1, p[(k + 1) % 4][0], p[(k + 1) % 4][1] + 1, c, a * 2 / 3, cx0, cy0, cx1, cy1); } }
}
static int re_nlines(const char *t, int w) {   /* lines ws_wrap needs for t at width w (the trigger window sizes itself before drawing) */
    int n = 1, cx = 0; const int sp = ws_tw(" "); char wd[160];
    while (*t) { while (*t == ' ') t++; if (!*t) break; size_t L = 0; while (t[L] && t[L] != ' ' && L + 1 < sizeof wd) { wd[L] = t[L]; L++; } wd[L] = 0; t += L;
        const int ww = ws_tw(wd); if (cx > 0 && cx + ww > w) { n++; cx = 0; } if (ww > w) { n += ww / w; cx = ww % w; } else cx += ww; cx += sp; }
    return n; }
static void re_follow(int cw, int ch) {   /* keep the cursor cell in view */
    int px, py; re_cellpt(re_cx, re_cy, re_hh(re_cx, re_cy), &px, &py); py += 8;
    const int Z = 1 << re_z;   /* (view offsets are picture pixels; the canvas shows Z picture pixels per logical pixel) */
    if (!re_view) { re_vx = px - cw * Z / 2; re_vy = py - ch * Z / 2; re_view = 1; }
    if (px - re_vx < 40 * Z) re_vx = px - 40 * Z; if (px - re_vx > (cw - 40) * Z) re_vx = px - (cw - 40) * Z; { int mt = 50 * Z; if ((!re_cy && re_kwset(0, re_cx) >= 0) || (!re_cx && re_kwset(1, re_cy) >= 0)) { mt += 16 * re_wup(&re_m); if (mt > (ch - 40) * Z) mt = (ch - 40) * Z; } if (py - re_vy < mt) re_vy = py - mt; }   /* (on the edge cells of a kit wall its top stays in sight) */ if (py - re_vy > (ch - 30) * Z) re_vy = py - (ch - 30) * Z;
}
static int re_cx0, re_cy0, re_cx1, re_cy1;   /* the canvas (logical pixels) of the last drawing */
enum { REH_CAT = 1, REH_ITEM, REH_TOOL, REH_H, REH_LAY, REH_UNDO, REH_REDO, REH_COLL, REH_FILE, REH_NEW, REH_TGT, REH_NAME, REH_END, REH_GRP, REH_REC, REH_VAR, REH_ALL, REH_AREA, REH_ROOMS, REH_TEST, REH_CLOSE, REH_PIN, REH_START, REH_DELX, REH_SIZE, REH_XT, REH_XOK, REH_FNAME, REH_FFACE, REH_FPG, REH_FPDEL, REH_FPADD, REH_FDEL, REH_FOK, REH_FMOVE, REH_FAREA, REH_FOLD, REH_FSET, REH_FREN, REH_FDELF, REH_XLOCK, REH_TACT, REH_TDEL, REH_TOK, REH_TSW, REH_THOLD, REH_XSW, REH_FSW, REH_TPG, REH_TPDEL, REH_TN, REH_RCOPY, REH_RDEL, REH_XKEY, REH_PL, REH_HS, REH_SC, REH_ACTIONS, REH_RETRY };   /* REH_TPG * 1000 + k: type page k of the chosen area's 'text' (k = npage: a new page), REH_TPDEL * 1000 + k: delete it (2026-12-18) */   /* (2026-12-18) switch choosers (* 100 + 0 back, 1 next, 2 rename) of the trigger / floor switch window, its 'only while standing on it', the exit's and the chest's switch */   /* REH_TACT * 1000 + k: switch action k of the chosen trigger area (2026-12-18) */   /* REH_FREN / REH_FDELF * 1000 + k: rename / delete folder k (2026-12-13) */   /* REH_FOLD * 1000 + k: open / close folder k; REH_FSET: the open room's folder (0 previous, 1 next, 2 type a name) */
extern int lk_or_testing(void), lk_or_end_test(void);   /* func_table.c (LK_OWNROOM v14): Nigel is in a test room / back to where the test started */
#define WSH_RE 60
static uint32_t re_icon_ink = 0xFF261254u;   /* the icons' outline: dark on the old purple, light on the A2 panels */
/* ---- smooth drawing on device pixels (user 2026-12-12: the room editor's tools as in the mock-up, not pixel icons; anti-aliased like the Noto font) ---- */
static void re_dpx(int X, int Y, uint32_t c, int a) {   /* one DEVICE pixel, alpha 0..255 */
    if (X < 0 || Y < 0 || X >= lk_ws_bw || Y >= lk_ws_bh || a <= 0) return; if (a > 255) a = 255;
    uint32_t *q = lk_ws_buf + (size_t)Y * lk_ws_bw + X, o = *q;
    *q = 0xFF000000u | ((((o >> 16) & 255) * (255 - a) + ((c >> 16) & 255) * a) / 255) << 16 | ((((o >> 8) & 255) * (255 - a) + ((c >> 8) & 255) * a) / 255) << 8 | (((o & 255) * (255 - a) + (c & 255) * a) / 255);
}
static void re_aa_seg(double x0, double y0, double x1, double y1, double w, uint32_t c, int a) {   /* a round-capped line, logical coordinates, width w logical */
    const double S = lk_ws_sc, X0 = x0 * S, Y0 = y0 * S, X1 = x1 * S, Y1 = y1 * S, hw = w * S / 2, dx = X1 - X0, dy = Y1 - Y0, L2 = dx * dx + dy * dy;
    const int bx0 = (int)floor((X0 < X1 ? X0 : X1) - hw - 1), bx1 = (int)ceil((X0 > X1 ? X0 : X1) + hw + 1), by0 = (int)floor((Y0 < Y1 ? Y0 : Y1) - hw - 1), by1 = (int)ceil((Y0 > Y1 ? Y0 : Y1) + hw + 1);
    for (int Y = by0; Y <= by1; Y++) for (int X = bx0; X <= bx1; X++) { const double px = X + .5 - X0, py = Y + .5 - Y0; double t = L2 > 0 ? (px * dx + py * dy) / L2 : 0; if (t < 0) t = 0; if (t > 1) t = 1;
        const double ex = px - t * dx, ey = py - t * dy, d = sqrt(ex * ex + ey * ey), cov = hw + .5 - d; if (cov > 0) re_dpx(X, Y, c, (int)(a * (cov > 1 ? 1 : cov))); }
}
static void re_aa_disc(double cx, double cy, double r, uint32_t c, int a) {   /* a filled circle (logical) */
    const double S = lk_ws_sc, CX = cx * S, CY = cy * S, R = r * S;
    for (int Y = (int)floor(CY - R - 1); Y <= (int)ceil(CY + R + 1); Y++) for (int X = (int)floor(CX - R - 1); X <= (int)ceil(CX + R + 1); X++) { const double d = sqrt((X + .5 - CX) * (X + .5 - CX) + (Y + .5 - CY) * (Y + .5 - CY)), cov = R + .5 - d;
        if (cov > 0) re_dpx(X, Y, c, (int)(a * (cov > 1 ? 1 : cov))); }
}
static void re_aa_ring(double cx, double cy, double r, double w, uint32_t c, int a) {   /* a circle line (logical) */
    const double S = lk_ws_sc, CX = cx * S, CY = cy * S, R = r * S, hw = w * S / 2;
    for (int Y = (int)floor(CY - R - hw - 1); Y <= (int)ceil(CY + R + hw + 1); Y++) for (int X = (int)floor(CX - R - hw - 1); X <= (int)ceil(CX + R + hw + 1); X++) { const double d = fabs(sqrt((X + .5 - CX) * (X + .5 - CX) + (Y + .5 - CY) * (Y + .5 - CY)) - R), cov = hw + .5 - d;
        if (cov > 0) re_dpx(X, Y, c, (int)(a * (cov > 1 ? 1 : cov))); }
}
static void re_aa_rrect(double x, double y, double w, double h, double r, uint32_t c, int a) {   /* a filled rounded rectangle (logical) */
    const double S = lk_ws_sc, X0 = x * S, Y0 = y * S, X1 = (x + w) * S, Y1 = (y + h) * S, R = r * S;
    for (int Y = (int)floor(Y0); Y < (int)ceil(Y1); Y++) for (int X = (int)floor(X0); X < (int)ceil(X1); X++) { const double px = X + .5, py = Y + .5;
        const double qx = px < X0 + R ? X0 + R - px : px > X1 - R ? px - (X1 - R) : 0, qy = py < Y0 + R ? Y0 + R - py : py > Y1 - R ? py - (Y1 - R) : 0;
        const double cov = (qx > 0 && qy > 0) ? R + .5 - sqrt(qx * qx + qy * qy) : 1;   /* inside the straight parts: full, the corners: round */
        if (cov > 0) re_dpx(X, Y, c, (int)(a * (cov > 1 ? 1 : cov))); }
}
/* outline icons on a 24 x 24 grid (the mock-up's SVG paths); a list of polylines: n points, closed flag */
typedef struct { const char *n; int np[6], cl[6]; float pt[6][12][2]; } re_vicon_t;
static const re_vicon_t re_vicons[] = {
    { "Pen",       { 5, 2 }, { 1, 0 }, { { {4,20},{8,19},{19,8},{16,5},{5,16} }, { {14,7},{17,10} } } },
    { "Rectangle", { 4 }, { 1 }, { { {4.5f,4.5f},{19.5f,4.5f},{19.5f,19.5f},{4.5f,19.5f} } } },
    { "Fill",      { 4, 3 }, { 1, 0 }, { { {3,12},{10,5},{17,12},{10,19} }, { {20,13},{21.5f,17},{20,19} } } },
    { "Eraser",    { 5, 2 }, { 1, 0 }, { { {5,14},{13,5},{19,11},{11,20},{8,20} }, { {8,20},{20,20} } } },
    { "Picker",    { 5, 4 }, { 1, 0 }, { { {4,20},{5,16},{13,8},{16,11},{8,19} }, { {13,8},{16,4.5f},{19.5f,8},{16,11} } } },
    { "Undo",      { 3, 6 }, { 0, 0 }, { { {8.5f,13.5f},{4,9},{8.5f,4.5f} }, { {4,9},{14,9},{18,10.5f},{20,14},{18,17.5f},{14,19} } } },
    { "Redo",      { 3, 6 }, { 0, 0 }, { { {15.5f,13.5f},{20,9},{15.5f,4.5f} }, { {20,9},{10,9},{6,10.5f},{4,14},{6,17.5f},{10,19} } } },
    { "Ground",    { 4 }, { 1 }, { { {2,12},{12,6},{22,12},{12,18} } } },
    { "Objects",   { 3, 2 }, { 1, 0 }, { { {12,3},{19,16},{5,16} }, { {12,16},{12,21} } } },
    { "Figures",   { 5, 2 }, { 1, 0 }, { { {12,4},{15,6.5f},{12,10},{9,6.5f},{12,4} }, { {6,21},{12,12} } } },
    { "Grid",      { 2, 2, 2, 2 }, { 0, 0, 0, 0 }, { { {9,3},{9,21} }, { {15,3},{15,21} }, { {3,9},{21,9} }, { {3,15},{21,15} } } },
    { "Plan",      { 4, 2, 2 }, { 1, 0, 0 }, { { {2,12},{12,6},{22,12},{12,18} }, { {7,9},{17,15} }, { {17,9},{7,15} } } },
};
static int re_vicon(double x, double y, double size, const char *name, uint32_t c, int a) {   /* 1 = drawn */
    for (size_t k = 0; k < sizeof re_vicons / sizeof re_vicons[0]; k++) if (!strcmp(re_vicons[k].n, name)) { const double f = size / 24.0, w = 1.9 * f < 1.0 ? 1.0 : 1.9 * f;
        for (int l = 0; l < 6 && re_vicons[k].np[l]; l++) { const int n = re_vicons[k].np[l];
            for (int i = 0; i + 1 < n + (re_vicons[k].cl[l] ? 1 : 0); i++) { const float *p0 = re_vicons[k].pt[l][i], *p1 = re_vicons[k].pt[l][(i + 1) % n]; re_aa_seg(x + p0[0] * f, y + p0[1] * f, x + p1[0] * f, y + p1[1] * f, w, c, a); } }
        if (!strcmp(name, "Figures")) re_aa_seg(x + 18 * f, y + 21 * f, x + 12 * f, y + 12 * f, w, c, a);
        return 1; }
    return 0;
}
static void re_icon(int x, int y, const char *name, int dim) {   /* 12 x 12 pixel icons (own drawings, mock-up 2) */
    { const uint32_t vc = re_icon_ink == 0xFF1B1E2Au ? 0xFF1B1E2Au : (dim ? 0xFF9AA0B8u : 0xFFE8EAF2u);   /* (RE_INK / RE_DIM / RE_TXT, defined further down) */
      if (re_vicon(x - 1, y - 1, 14, name, vc, 255)) return; }   /* smooth outline icon (2026-12-12); the pixel table below = fallback */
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
     { "Plan", { "............", ".....##.....", "...##gg##...", ".##gggwgg##.", "#gggwwwgggg#", ".##ggwgg##..", "...##gg##...", ".....##.....", "............", "............", "............", "............" } },
     { "Ground", { "............", ".....##.....", "...##oo##...", ".##oooooo##.", "#oooooooooo#", ".##oooooo##.", "...##oo##...", ".....##.....", "............", "............", "............", "............" } },
     { "Objects", { ".....##.....", "....#oo#....", "...#oooo#...", "..#oooooo#..", "...#oooo#...", "..#oooooo#..", ".#oooooooo#.", "..########..", ".....gg.....", ".....gg.....", "............", "............" } },
     { "Figures", { "....####....", "...#gggg#...", "...#wwww#...", "....#ww#....", "...#oooo#...", "..#oooooo#..", "..#.oooo.#..", "....#oo#....", "....#..#....", "...##..##...", "............", "............" } },
     { "Grid", { "#...#...#...", ".#.#.#.#.#..", "..#...#...#.", ".#.#.#.#.#..", "#...#...#...", ".#.#.#.#.#..", "..#...#...#.", ".#.#.#.#.#..", "#...#...#...", "............", "............", "............" } } };
    for (size_t k = 0; k < sizeof I / sizeof I[0]; k++) if (!strcmp(I[k].n, name)) {
        for (int j = 0; j < 12; j++) for (int i = 0; i < 12; i++) { char ch = I[k].r[j][i]; uint32_t c;
            if (ch == '#') c = re_icon_ink; else if (ch == 'o') c = WS_GREY; else if (ch == 'g') c = WS_GOLD; else if (ch == 'w') c = WS_WHITE; else continue;
            if (dim && ch != '#') c = 0xFF000000u | (((c >> 16) & 255) * 3 / 4) << 16 | (((c >> 8) & 255) * 3 / 4) << 8 | ((c & 255) * 3 / 4);
            ws_rect(x + i, y + j, 1, 1, c); }
        return; }
}
static void re_figdraw(int fi, int r, int cx, int cy, int bw, int bh, int kx0, int ky0, int kx1, int ky1) {   /* a figure pose with its origin (the centre on the floor) at screen (cx, cy), scaled down to fit bw x bh when bigger (cards / plan symbols), clipped to (kx0, ky0)-(kx1, ky1) */
    if (!re_cat || fi < 0 || fi >= re_cat->nfig) return; const struct lkc_fig *F = &re_cat->fig[fi]; const int w = F->pose[r & 3].w, h = F->pose[r & 3].h;
    int q = 256; if (bw > 0 && w > bw && bw * 256 / w < q) q = bw * 256 / w; if (bh > 0 && h > bh && bh * 256 / h < q) q = bh * 256 / h; if (q < 16) q = 16;   /* scale in 1/256 (2026-12-14: was whole steps 1/2, 1/3: a knight one pixel taller than its card came out at half size) */
    const int x0 = cx + F->pose[r & 3].x0 * q / 256, y0 = cy + F->pose[r & 3].y0 * q / 256, ow = w * q / 256, oh = h * q / 256;
    for (int j = 0; j < oh; j++) for (int i = 0; i < ow; i++) { const int si = i * 256 / q, sj = j * 256 / q; if (si >= w || sj >= h) continue; const uint16_t c = F->pose[r & 3].px[sj * w + si]; if (c == 0xFFFF) continue; const int X = x0 + i, Y = y0 + j; if (X < kx0 || Y < ky0 || X >= kx1 || Y >= ky1) continue; ws_rect(X, Y, 1, 1, (c & 0x1FF) ? re_rgb(c & 0x1FF) : 0xFF000000u); } }
static void re_thumb(int x, int y, int w, int h, const char *name, int cat) {   /* an element / stair / exit look picture fitted into a palette cell */
    if (cat == 3 && !strcmp(name, "cave_door")) { cat = 0; name = "bw_door"; }
    if (cat == 3 && !strcmp(name, "narrow_door") && re_cat && re_cat->nkw) {   /* the narrow door: a piece of left wall */
        static lkr_kwalls KW; memset(&KW, 0, sizeof KW); memset(KW.set, -1, sizeof KW.set); for (int q = 0; q < 13; q++) { KW.set[1][q] = 0; KW.up[1][q] = 6; } KW.door[1][5] = 2; ws_rect(x, y, w, h, 0xFF101218u);
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { const int c = 16 * 6 + 8 - (i - w / 2), v = (16 * 6 + 8) / 2 - 30 + (j - h / 2), rr = (c >= 0 ? c / 2 : 0) - 1 - v, q = c / 16, k = rr / 16; int li; if (c < 0 || rr < 0 || q > 12 || k >= 6) continue;
            const int t = lkr_kwtile(re_cat, &KW, 1, q, k, 0, &li); ws_rect(x + i, y + j, 1, 1, re_rgb(re_cat->kw[0].px[256 * t + (15 - rr % 16) * 16 + 15 - c % 16] & 0x1FF)); }
        return; }
    if ((cat == 0 && !strncmp(name, "kw:", 3)) || cat == 11) {   /* a kit wall / one of its parts: a piece of right wall, drawn as the game does */
        static lkr_kwalls KW; const int kd = cat == 11 ? atoi(name + 3) : -1, pic = kd >= LKP_TORCH && kd < RE_NWP; int S = kd < 0 || kd == 3 || kd == RE_WPH || (pic && re_cat->to[kd - LKP_TORCH].ch > 2) ? 2 : 1, cq = 3, ck = 2, si = cat == 0 ? lkr_kwset(re_cat, name + 3) : pic ? re_cat->to[kd - LKP_TORCH].on : 0; if (si < 0 || !re_cat->nkw) return;   /* the castle's parts on their own wall */
        memset(&KW, 0, sizeof KW); memset(KW.set, -1, sizeof KW.set); for (int q = 0; q < 13; q++) { KW.set[0][q] = (int8_t)si; KW.up[0][q] = kd == RE_WPH ? 4 : 6; }
        if (kd >= 0 && kd < RE_NWP) { int pw, ph; lkr_wpsize(re_cat, kd, &pw, &ph); lkr_wpart *P = &KW.part[KW.np++]; P->kind = (int8_t)kd; P->q = kd == 0 ? 6 : pic ? 6 - pw / 2 : 5; P->k = kd == 0 ? 0 : 2 - (kd == 3 || (pic && ph > 2)); cq = P->q + (pic ? pw / 2 : 0); ck = P->k + (kd == 0 ? 3 : 0); }
        ws_rect(x, y, w, h, 0xFF101218u); { int pw = 1, ph = 1; if (kd > 0 && kd < RE_NWP) lkr_wpsize(re_cat, kd, &pw, &ph); if (pic) pw = 1; const int u0 = 16 * cq + 8 * pw, v0 = u0 / 2 - 16 * ck - 8 * ph + (kd == RE_WPH ? 16 : 0);
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { const int u = u0 + (i - w / 2) * S, v = v0 + (j - h / 2) * S, r = (u >= 0 ? u / 2 : 0) - 1 - v, q = u / 16, k = r / 16; int li, col = -1; if (u < 0 || r < 0 || q > 12 || k >= KW.up[0][q]) continue;
            if (pic && kd - 4 < re_cat->nto) { const struct lkc_torch *T = &re_cat->to[kd - 4]; const int a = u - (16 * cq + 8) - T->x0[0], b = v - ((16 * cq + 8) / 2 - 16 * ck) - T->y0[0]; if (a >= 0 && b >= 0 && a < T->w[0] && b < T->h[0] && T->px[0][b * T->w[0] + a] != 0xFFFF) col = T->px[0][b * T->w[0] + a]; }
            if (col < 0) { const int t = lkr_kwtile(re_cat, &KW, 0, q, k, 0, &li); col = re_cat->kw[si].px[256 * t + (15 - r % 16) * 16 + u % 16] & 0x1FF; } ws_rect(x + i, y + j, 1, 1, re_rgb(col)); } }
        if (kd == RE_WPH) { ws_rect(x + w / 2 - 14, y + h / 2 - 8, 28, 15, 0xC0101218u); ws_text(x + w / 2 - 11, y + h / 2 - 7, "+ / -", WS_GOLD, 0); }
        return; }
    if (cat == 0 && re_cat && re_cat->nbw && (!strncmp(name, "bw", 2))) {   /* a back wall / its door: a piece of the source wall at half size (BG, FG half a block lower) */
        const int door = !strcmp(name, "bw_door"), si = door ? 0 : lkr_bwset(re_cat, name + 3), N = re_cat->bwp[12]; if (si < 0) return; const struct lkc_bwall *B = &re_cat->bw[si];
        const int X0 = door ? 23 : 18, Y0 = 13; ws_rect(x, y, w, h, 0xFF101218u);
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) {   /* pixel (i, j) of the card at half scale -> source picture point */
            const int sx = (i - w / 2) * 2 + 16 * (X0 - Y0), sy = (j - h / 2) * 2 + 8 * (X0 + Y0); int X, Y, u, v, c = 0;
            for (int pass = 0; pass < 2 && !c; pass++) {   /* FG first (the FG plane is drawn one block to the left), then BG; blocks in the brick pattern: column X - Y, row X + Y */
                const int px = pass == 0 ? sx + 16 : sx, ca = px >= 0 ? px / 16 : (px - 15) / 16, b0 = sy >= 0 ? sy / 8 : (sy - 7) / 8, rb = ((b0 - ca) & 1) ? b0 - 1 : b0;
                X = (ca + rb) / 2; Y = (rb - ca) / 2; u = px - 16 * ca; v = sy - 8 * rb;
                if (X < 0 || Y < 0 || X >= N || Y >= N || u < 0 || u > 15 || v < 0 || v > 15) continue; const int id = (pass == 0 ? B->fg : B->bg)[Y * N + X]; const uint16_t *bp = id != 0xFFFF ? lkc_block(re_cat, id) : NULL;
                if (bp) c = bp[v * 16 + u] & 0x1FF ? bp[v * 16 + u] & 0x1FF : (bp[v * 16 + u] & 0x200 ? -1 : 0); }
            if (c > 0) ws_rect(x + i, y + j, 1, 1, re_rgb(c)); }
        return; }
    if (cat == 0 && !strcmp(name, "ground")) {   /* 'Heights': three terrace steps */
        for (int k = 0; k < 3; k++) { const int bx = x + 8 + k * (w - 16) / 3, bh = 8 + k * (h - 20) / 2, bw = (w - 16) / 3 - 2; ws_rect(bx, y + h - 4 - bh, bw, bh, 0xFF5A6A48u); ws_rect(bx, y + h - 4 - bh, bw, 3, 0xFF9AB070u); }
        return; }
    if (cat == 3 && !strcmp(name, "exit")) { const double cx = x + w / 2.0, cy = y + h / 2.0 + 2, r = (w < h * 2 ? w / 2.0 : h) - 4;   /* the 'Exit' card: a floor diamond with an arrow out */
        re_aa_seg(cx - r, cy, cx, cy - r / 2, 1.6, 0xFF40D0F0u, 255); re_aa_seg(cx, cy - r / 2, cx + r, cy, 1.6, 0xFF40D0F0u, 255); re_aa_seg(cx + r, cy, cx, cy + r / 2, 1.6, 0xFF40D0F0u, 255); re_aa_seg(cx, cy + r / 2, cx - r, cy, 1.6, 0xFF40D0F0u, 255);
        re_aa_seg(cx - r / 3, cy + r / 6, cx + r / 2, cy - r / 4, 1.6, 0xFFE8EAF2u, 255); re_aa_seg(cx + r / 2, cy - r / 4, cx + r / 5, cy - r / 4, 1.6, 0xFFE8EAF2u, 255); re_aa_seg(cx + r / 2, cy - r / 4, cx + r / 3, cy, 1.6, 0xFFE8EAF2u, 255); return; }
    if (cat == 8 && !strncmp(name, "switch_", 7)) { const int fi = re_cat ? lkr_figure_of(re_cat, name) : -1; if (fi >= 0) re_figdraw(fi, 0, x + w / 2, y + h - 10, w, h, x, y, x + w, y + h); return; }   /* a floor switch card: its brown (up) picture */
    if (cat == 8 && !strcmp(name, "trigger")) { const double cx = x + w / 2.0, cy = y + h / 2.0 + 2, r = (w < h * 2 ? w / 2.0 : h) - 4, q = r * 0.55;   /* the 'Trigger area' card (2026-12-18): a floor diamond, an amber area in it with a dashed edge, two footprints */
        re_aa_seg(cx - r, cy, cx, cy - r / 2, 1.4, 0xFF6A7290u, 255); re_aa_seg(cx, cy - r / 2, cx + r, cy, 1.4, 0xFF6A7290u, 255); re_aa_seg(cx + r, cy, cx, cy + r / 2, 1.4, 0xFF6A7290u, 255); re_aa_seg(cx, cy + r / 2, cx - r, cy, 1.4, 0xFF6A7290u, 255);
        for (int j = (int)(-q / 2); j <= (int)(q / 2); j++) for (int i = (int)-q; i <= (int)q; i++) if (fabs((double)i) / q + fabs((double)j) / (q / 2) <= 1.0) re_blend((int)cx + i, (int)cy + j, 0xFFF0A020u, 90);
        { const double P[4][2] = { { cx - q, cy }, { cx, cy - q / 2 }, { cx + q, cy }, { cx, cy + q / 2 } };   /* the dashed edge: 4 dashes per side */
          for (int k = 0; k < 4; k++) for (int d = 0; d < 4; d++) { const double a0 = d / 4.0, a1 = a0 + 0.14; const double *A = P[k], *B = P[(k + 1) % 4];
              re_aa_seg(A[0] + (B[0] - A[0]) * a0, A[1] + (B[1] - A[1]) * a0, A[0] + (B[0] - A[0]) * a1, A[1] + (B[1] - A[1]) * a1, 1.5, 0xFFFFC040u, 255); } }
        for (int f = 0; f < 2; f++) { const double fx = cx - 4 + f * 7, fy = cy + 1 - f * 3; re_aa_seg(fx, fy - 2, fx, fy + 1, 2.4, 0xFFE8EAF2u, 255); re_aa_seg(fx, fy + 3, fx, fy + 3.4, 2.0, 0xFFE8EAF2u, 255); }
        return; }
    if (RE_FIG(cat)) { const int fi = lkr_figure_of(re_cat, name); if (fi < 0) return; re_figdraw(fi, 2, x + w / 2, y + h - 6, w, h, x, y, x + w, y + h);   /* a figure: its front pose, fitted */
        return; }
    if (cat == 10) { static lkc_elem *Ek[4]; static const lkc_cat *Ec; int kt = !strcmp(name, "house_wood") ? 0 : re_hkit; for (int q = 0; q < re_cat->nhs; q++) if (!strncmp(name, "house:", 6) && !strcmp(name + 6, re_cat->hs[q].key)) kt = q; if (kt < 0 || kt > 3) return;
        if (Ec != re_cat) { for (int q = 0; q < 4; q++) { lkr_house_free(Ek[q]); Ek[q] = NULL; } Ec = re_cat; } lkc_elem *E = Ek[kt]; if (!E) { lkr_hspec h; int16_t *z = NULL; memset(&h, 0, sizeof h); h.w = h.d = 5; if (re_cat->hs[kt].style == 3) { h.w = re_cat->hs[kt].r0; h.d = re_cat->hs[kt].dz; } h.nwood = -1; h.nd = h.nw = 1; h.door[0].side = 1; h.door[0].c = 2; h.win[0].c = 2; h.kit = kt; h.style = re_cat->hs[kt].style; Ek[kt] = E = lkr_house(re_cat, &h, &z); free(z); }   /* the house cards: a small house / a piece of it */
        if (!strncmp(name, "house_x", 7)) { const int xk = LKH_X0 + (name[7] - '0'), hood = name[7] == '0'; if (xk >= re_cat->hs[kt].np) return; const int pw = re_cat->hs[kt].pc[xk].w, ph = re_cat->hs[kt].pc[xk].h; const uint16_t *pp = re_cat->hs[kt].pc[xk].px; int r0 = ph, r1 = 0;   /* an extra: its piece alone */
            for (int a = 0; a < pw; a++) for (int r = 0; r < ph; r++) if (pp[a * ph + r] != 0xFFFF) { if (r < r0) r0 = r; if (r > r1) r1 = r; } const int hh = r1 - r0 + 1, s2 = pw * 2 <= w && hh * 2 <= h ? 2 : 1;
            for (int r = 0; r < hh * s2 && r < h; r++) for (int a = 0; a < pw * s2; a++) { const uint16_t c = pp[(a / s2) * ph + (hood ? r0 + r / s2 : r1 - r / s2)]; if (c != 0xFFFF) ws_rect(x + (w - pw * s2) / 2 + a, y + (h - hh * s2) / 2 + r, 1, 1, re_rgb(c)); } return; }
        if (!E) return; const int st = re_cat->hs[kt].style, k = !strcmp(name, "house_door") ? 1 : !strcmp(name, "house_window") ? 2 : !strcmp(name, "house_wood") ? 3 : 0; static const int R0[4][4] = { { 0, 0, 160, 134 }, { 96, 56, 144, 116 }, { 12, 56, 60, 112 }, { 52, 4, 108, 40 } }; int R[4][4]; memcpy(R, R0, sizeof R); if (st >= 2) { R[0][2] = E->w; R[0][3] = st == 3 ? E->h : 148; } if (st == 2) { static const int D2[4] = { 96, 64, 144, 128 }, W2[4] = { 16, 60, 64, 116 }; memcpy(R[1], D2, sizeof D2); memcpy(R[2], W2, sizeof W2); }
        const int rw = R[k][2] - R[k][0], rh = R[k][3] - R[k][1]; const double f = (double)rw / w > (double)rh / h ? (double)rw / w : (double)rh / h; const int tw = (int)(rw / f), th = (int)(rh / f);
        for (int j = 0; j < th; j++) for (int i = 0; i < tw; i++) { const int ex = R[k][0] + (int)((i + .5) * f), ey = R[k][1] + (int)((j + .5) * f); if (ex >= E->w || ey >= E->h) continue; const uint16_t c = E->pix[ey * E->w + ex]; if (c != 0xFFFF) ws_rect(x + (w - tw) / 2 + i, y + (h - th) / 2 + j, 1, 1, re_rgb(c)); } return; }
    if (cat == 1) { const lkc_elem *e = lkr_elem(re_cat, name); if (!e) return; int s = 1; while (e->w / s > w || e->h / s > h) s++;
        int ox = x + (w - e->w / s) / 2, oy = y + h - e->h / s;
        for (int j = 0; j < e->h / s; j++) for (int i = 0; i < e->w / s; i++) { uint16_t c = e->pix[(j * s) * e->w + i * s]; if (c != 0xFFFF) ws_rect(ox + i, oy + j, 1, 1, re_rgb(c)); } return; }
    if (cat == 5 && lkr_ground(re_cat, name) >= 0 && re_cat->gr[lkr_ground(re_cat, name)].kind == 2) {   /* whole cell pictures (palace floors): the floor from above as in the room; the rings: a 5 x 5 medallion fitted */
        const lkc_ground *G = &re_cat->gr[lkr_ground(re_cat, name)]; lkr_qpix_init(); ws_rect(x, y, w, h, 0xFF2E3347u); const double S = G->rings ? (160.0 / w > 80.0 / h ? 160.0 / w : 80.0 / h) : 1.0;
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { const double px = (i - w / 2.0) * S, py = (j - h / 2.0) * S + (G->rings ? 40 : 800), a = px / 16.0, b = py / 8.0; const int cx = (int)floor((b + a) / 2), cy = (int)floor((b - a) / 2); if (G->rings && (cx < 0 || cy < 0 || cx > 4 || cy > 4)) continue;
            const int ox = (int)floor(px) - 16 * (cx - cy), oy = (int)floor(py) - 8 * (cx + cy); int qn = ox >= -16 && ox < 16 && oy >= 0 && oy < 16 ? lkr_qpix[oy][ox + 16] : -1; if (qn < 0 && ox + 1 < 16 && oy >= 0 && oy < 16) qn = lkr_qpix[oy][ox + 17]; if (qn < 0) continue;
            ws_rect(x + i, y + j, 1, 1, re_rgb(G->cpx[(size_t)(G->rings ? cy * 5 + cx : 0) * 256 + qn])); }
        return; }
    if (cat == 5 && lkr_ground(re_cat, name) >= 0 && re_cat->gr[lkr_ground(re_cat, name)].kind == 1) {   /* a ground with a border: a 3 x 3 patch of it in the middle of a 5 x 5 field, drawn like the game, fitted */
        const int gi = lkr_ground(re_cat, name); lkr_qpix_init(); ws_rect(x, y, w, h, 0xFF2E3347u);
        const double S = 160.0 / w > 80.0 / h ? 160.0 / w : 80.0 / h;   /* 5 cells = 160 x 80 picture pixels */
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { const double px = (i - w / 2.0) * S, py = (j - h / 2.0) * S + 40; const double a = px / 16.0, b = py / 8.0;
            const int cx = (int)floor((b + a) / 2), cy = (int)floor((b - a) / 2); if (cx < 0 || cy < 0 || cx > 4 || cy > 4) continue;
            const int ox = (int)floor(px) - 16 * (cx - cy), oy = (int)floor(py) - 8 * (cx + cy); if (ox < -16 || ox >= 16 || oy < 0 || oy >= 16) continue;
            int pat = 0; for (int q = 0; q < 9; q++) { const int nx = cx + q % 3 - 1, ny = cy + q / 3 - 1; if (nx >= 1 && nx <= 3 && ny >= 1 && ny <= 3) pat |= 1 << q; }
            const int col = lkr_bpix(re_cat, gi, pat, lkr_qpix[oy][ox + 16]); ws_rect(x + i, y + j, 1, 1, col >= 0 ? re_rgb(col) : 0xFF3A4058u); }
        return; }
    if (cat == 5) { const int gi = lkr_ground(re_cat, name); if (gi < 0) return; const lkc_ground *G = &re_cat->gr[gi];   /* the pattern tiled 1:1 */
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { const uint16_t *b = lkc_block(re_cat, G->blk[((j / 16) % G->py) * G->px + (i / 16) % G->px]); if (b) ws_rect(x + i, y + j, 1, 1, re_rgb(b[(j % 16) * 16 + i % 16])); } return; }
    if (cat == 2 && !strncmp(name, "lad:", 4)) { const int li = lkr_ladder(re_cat, name + 4); if (li < 0) return; const struct lkc_ladder *D = &re_cat->ld[li];   /* the ladder: the bottom piece + mid pieces up the card, 1:1 */
        for (int j = 0; j < h; j++) for (int i = 0; i < 16 && i < w; i++) { const int up = h - 1 - j, k = up / 16, v = 15 - up % 16; const uint16_t c = (k ? D->mid : D->bot)[v * 16 + i]; if (c != 0xFFFF) ws_rect(x + (w - 16) / 2 + i, y + j, 1, 1, re_rgb(c)); } return; }
    if (cat == 2 && lkr_kstair(re_cat, name) >= 0) {   /* step stairs: three steps, back to front, fitted */
        const int S = 2; ws_rect(x, y, w, h, 0xFF101218u); for (int k = 3; k >= 1; k--) { char sn[32]; snprintf(sn, sizeof sn, "_%s_%d", name, k); const lkc_elem *m = lkr_elem(re_cat, sn); if (!m) return; const int ox = 16 * (k - 1), oy = -8 * (k - 1);
            for (int v = 0; v < m->h; v += S) for (int u = 0; u < m->w; u += S) { const uint16_t c = m->pix[v * m->w + u]; const int X = x + w / 2 + (m->rx + u + ox - 24) / S, Y = y + h - 4 + (m->ry + v + oy - 24) / S; if (c != 0xFFFF && X >= x && X < x + w && Y >= y && Y < y + h) ws_rect(X, Y, 1, 1, re_rgb(c)); } } return; }
    if (cat == 2 && !strcmp(name, "carpet")) {   /* the carpet stairs: start + one more step, fitted */
        const int S = 2; ws_rect(x, y, w, h, 0xFF101218u); for (int ps = 0; ps < 2; ps++) { const uint16_t *q = re_cat->cs[ps].px; const int W5 = re_cat->cs[ps].w, H5 = re_cat->cs[ps].h; if (!q) return; for (int v = 0; v < H5; v += S) for (int u = 0; u < W5; u += S) { const uint16_t c = q[v * W5 + u]; const int su = re_cat->cs[ps].x0 + u - (ps ? 32 : 0), sv = re_cat->cs[ps].y0 + v + (ps ? 32 : 0), X = x + w / 2 + (su - 24) / S, Y = y + h - 4 + sv / S; if (c == 0xFFFF || (ps && (su < 48 || su >= 80))) continue; if (X >= x && X < x + w && Y >= y && Y < y + h) ws_rect(X, Y, 1, 1, re_rgb(c)); } } return; }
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
/* ---------- the page, look A2 (user choice 2026-12-11, mock-up lktest/boden/mock2.png): top bar (rooms, name, undo / redo, height, test), tool rail
   left, the room in the middle, 'Selection' panel right, drawer below (tabs; Grounds: 'Recent' + group cards, a group's cards with variants);
   SELECT = 'Show all' (every ground on one page, grouped, area filter). Calm dark panels, gold accent. */
#define RE_BG    0xFF1B1E2Au
#define RE_PANEL 0xFF242838u
#define RE_CARD  0xFF2E3347u
#define RE_LINE  0xFF3A4058u
#define RE_TXT   0xFFE8EAF2u
#define RE_DIM   0xFF9AA0B8u
#define RE_INK   0xFF1B1E2Au
static int re_cfirst[RE_MAXG], re_ccount[RE_MAXG], re_ncards, re_cardof[RE_MAXG], re_cvar[RE_MAXG];   /* ground cards: variants of one card follow each other in the catalogue */
static int re_rec[3], re_nrec;   /* 'Recent': ground indices, newest first, one per card */
static int re_nrs = 3, re_gview = -1, re_all, re_area = -1, re_dslot, re_lrows = 10;   /* group shown in the drawer (-1 = the groups), 'Show all' open, its area filter, room list open, the pad's slot in the groups view */
static int re_vx0[RE_MAXG], re_vy0[RE_MAXG], re_vx1[RE_MAXG], re_vy1[RE_MAXG], re_nvr, re_vcard[RE_MAXG];   /* variant cards on screen (the wheel flips them) */
static int re_ox0, re_oy0, re_ox1, re_oy1;   /* the room list panel (a click outside closes it) */
static void re_buildcards(void) {
    re_ncards = 0; if (!re_cat) return;
    for (int i = 0; i < re_cat->ng && i < RE_MAXG; i++) { const lkc_ground *g = &re_cat->gr[i];
        if (re_ncards && g->card[0] && !strcmp(g->card, re_cat->gr[re_cfirst[re_ncards - 1]].card)) { re_ccount[re_ncards - 1]++; re_cardof[i] = re_ncards - 1; continue; }
        if (re_ncards >= RE_MAXG) break; re_cfirst[re_ncards] = i; re_ccount[re_ncards] = 1; re_cvar[re_ncards] = 0; re_cardof[i] = re_ncards; re_ncards++; }
}
static const char *re_glabel(int gi) { return re_cat && gi >= 0 && gi < re_cat->ng ? lk_ws_tr(re_cat->gr[gi].card[0] ? re_cat->gr[gi].card : re_cat->gr[gi].label) : ""; }
static void re_recent(int gi) {   /* a ground was used: to the front of 'Recent' (one entry per card) */
    if (!re_cat || gi < 0 || gi >= re_cat->ng) return; int n = 0, out[3]; out[n++] = gi;
    for (int i = 0; i < re_nrec && n < 3; i++) if (re_cardof[re_rec[i]] != re_cardof[gi]) out[n++] = re_rec[i];
    memcpy(re_rec, out, sizeof out); re_nrec = n;
}
static void re_frame(int x, int y, int w, int h, uint32_t c) { ws_rect(x, y, w, 1, c); ws_rect(x, y + h - 1, w, 1, c); ws_rect(x, y, 1, h, c); ws_rect(x + w - 1, y, 1, h, c); }
static void re_pill(int x, int y, int w, int h, uint32_t c) { ws_rect(x + 1, y, w - 2, h, c); ws_rect(x, y + 1, 1, h - 2, c); ws_rect(x + w - 1, y + 1, 1, h - 2, c); }   /* corners cut */
static void re_tri(int x, int y, int dir, uint32_t c) { for (int k = 0; k < 4; k++) ws_rect(dir < 0 ? x + k : x + 3 - k, y + 3 - k, 1, 2 * k + 1, c); }   /* small arrow, 4 x 7 (dir < 0 = left) */
static void re_srow(int px, int yy, int pw, int RH, const char *label, const char *val, int sel, int off, int hl, int hr, int hm, int hlab, uint32_t vc) {   /* one SETTINGS-STYLE line (2026-12-18, user: label left, < value > right, the chosen line marked gold): hits hl / hr = the value's left / right third, hm = its middle, hlab = the label */
    const int vx0 = px + pw / 2 - 10, vx1 = px + pw - 8, third = (vx1 - vx0) / 3; const uint32_t ac = off ? RE_LINE : sel ? WS_GOLD : RE_DIM;
    ws_rect(px + 1, yy, pw - 2, 1, RE_LINE); if (sel) { ws_rect(px + 1, yy + 1, pw - 2, RH - 1, RE_CARD); ws_rect(px + 1, yy + 1, 2, RH - 1, WS_GOLD); }
    ws_text(px + 10, yy + 4, label, off ? RE_LINE : RE_DIM, vx0 - px - 14);
    if (hl >= 0) re_tri(vx0, yy + 6, -1, ac); if (hr >= 0) re_tri(vx1 - 4, yy + 6, 1, ac);
    { const int tw = ws_tw(val), mw = vx1 - vx0 - 24; ws_text(vx0 + 12 + (tw < mw ? (mw - tw) / 2 : 0), yy + 4, val, off ? RE_LINE : vc, mw); }
    if (hl >= 0) ws_hit(vx0 - 4, yy + 1, vx0 + third, yy + RH - 1, WSH_RE, hl, NULL); if (hr >= 0) ws_hit(vx1 - third, yy + 1, vx1 + 4, yy + RH - 1, WSH_RE, hr, NULL);
    if (hm >= 0) ws_hit(vx0 + third, yy + 1, vx1 - third, yy + RH - 1, WSH_RE, hm, NULL); if (hlab >= 0) ws_hit(px + 1, yy + 1, vx0 - 6, yy + RH - 1, WSH_RE, hlab, NULL); }
static void re_sw_row(int px, int yy, int pw, int lx, const char *label, int swp, const int *swoff, int hit, int sel) {   /* one chooser row: label, < value >; a click on the value = rename the switch */
    char nb[120]; re_sw_text(nb, sizeof nb, swp, swoff); const int ty = re_typing == 8 && swp > 0 && re_tswn == swp - 1;
    ws_text(px + 8, yy, label, RE_DIM, lx - 12); re_pill(px + lx, yy - 1, 14, 13, RE_CARD); re_tri(px + lx + 4, yy + 2, -1, RE_TXT);
    if (ty) { re_pill(px + lx + 16, yy - 1, pw - lx - 40, 13, RE_LINE); const int xe = ws_text(px + lx + 20, yy, re_tbuf, RE_TXT, pw - lx - 48); if ((SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, yy, 1, 11, WS_GOLD); }
    else ws_text(px + lx + 20, yy, nb, swp > 0 ? WS_GOLD : RE_DIM, pw - lx - 48);
    re_pill(px + pw - 22, yy - 1, 14, 13, RE_CARD); re_tri(px + pw - 17, yy + 2, 1, RE_TXT);
    ws_hit(px + lx, yy - 1, px + lx + 14, yy + 12, WSH_RE, hit * 1000, NULL); ws_hit(px + lx + 15, yy - 1, px + pw - 23, yy + 12, WSH_RE, hit * 1000 + 2, NULL); ws_hit(px + pw - 22, yy - 1, px + pw - 8, yy + 12, WSH_RE, hit * 1000 + 1, NULL);
    if (sel) re_frame(px + 4, yy - 2, pw - 8, 15, WS_GOLD);
}
static int re_btn(int x, int y, const char *t, int on, int hit) {   /* a top bar button; returns its right edge */
    const int w = ws_tw(t) + 12; re_pill(x, y, w, 16, on ? WS_GOLD : RE_CARD); ws_text(x + 6, y + 2, t, on ? RE_INK : RE_TXT, 0);
    if (hit) ws_hit(x, y, x + w, y + 15, WSH_RE, hit, NULL); return x + w;
}
static void re_gthumb(int x, int y, int w, int h, int gi) { if (gi >= 0) re_thumb(x, y, w, h, re_cat->gr[gi].key, 5); else { ws_rect(x, y, w, h, RE_CARD); for (int k = 0; k < w + h; k += 6) for (int j = 0; j < h; j++) { int i = k - j; if (i >= 0 && i < w) ws_rect(x + i, y + j, 1, 1, RE_LINE); } } }
static int re_card_shown(int c) {   /* the variant a card shows: the chosen ground if it is on this card, else the card's last variant */
    if (re_cat_sel == 5 && re_item >= 0 && re_item < re_cat->ng && re_cardof[re_item] == c) return re_item;
    return re_cfirst[c] + (re_cvar[c] < re_ccount[c] ? re_cvar[c] : 0);
}
static void re_gcard(int x, int y, int w, int th, int c, int sel, int sub) {   /* one ground card: picture, name, (origin); variant cards: n/N + arrows */
    const int gi = re_card_shown(c); re_gthumb(x, y, w, th, gi);
    re_frame(x - 1, y - 1, w + 2, th + 2, sel ? WS_GOLD : RE_LINE); if (sel) re_frame(x - 2, y - 2, w + 4, th + 4, WS_GOLD);
    const char *nm = re_glabel(gi); ws_text(x + 1, y + th + 2, nm, sel ? WS_GOLD : RE_TXT, w - 1);
    if (re_ccount[c] > 1) { char t[16]; snprintf(t, sizeof t, "%d/%d", gi - re_cfirst[c] + 1, re_ccount[c]); const int tw = ws_tw(t);
        ws_rect(x + w - tw - 4, y + th - 13, tw + 4, 13, 0xC0000000u | (RE_INK & 0xFFFFFF)); ws_text(x + w - tw - 2, y + th - 12, t, RE_TXT, 0);
        if (th >= 20) { re_tri(x + 2, y + 3, -1, RE_TXT); re_tri(x + w - 6, y + 3, 1, RE_TXT); }   /* (flat cards in small windows: no arrows over the n/N) */
        ws_hit(x, y, x + 9, y + 12, WSH_RE, REH_VAR * 1000 + 2 * c, NULL); ws_hit(x + w - 9, y, x + w, y + 12, WSH_RE, REH_VAR * 1000 + 2 * c + 1, NULL);
        if (re_nvr < RE_MAXG) { re_vx0[re_nvr] = x; re_vy0[re_nvr] = y; re_vx1[re_nvr] = x + w; re_vy1[re_nvr] = y + th; re_vcard[re_nvr++] = c; } }
    if (sub) ws_text(x + 1, y + th + 14, re_cat->gr[gi].origin, RE_DIM, w - 1);
}
static void re_row(int x, int w, int *y, const char *k, const char *v, uint32_t vc) {   /* a 'Selection' row: name left, value right */
    ws_text(x + 6, *y, lk_ws_tr(k), RE_DIM, 0); const int kw = ws_tw(lk_ws_tr(k)) + 12, vw = ws_tw(v), mw = w - kw - 6;
    ws_text(vw <= mw ? x + w - 6 - vw : x + kw, *y, v, vc, mw); ws_rect(x + 4, *y + 12, w - 8, 1, RE_LINE); *y += 14;
}
static void re_page_all(int X0, int Y0, int X1, int Y1) {   /* SELECT: every ground on one page, grouped, area filter */
    ws_rect(X0, Y0, X1 - X0, Y1 - Y0, RE_BG); re_nvr = 0;
    char t[96]; int x = X0 + 10, y = Y0 + 6; x = ws_text(x, y, lk_ws_tr("Grounds"), WS_GOLD, 0);
    { int ng = 0; for (int g = 0; g < re_cat->ngrp; g++) ng++; snprintf(t, sizeof t, "  %d %s · %d %s", re_cat->ng, lk_ws_tr("grounds"), ng, lk_ws_tr("groups")); ws_text(x, y, t, RE_DIM, 0); }
    { const char *ct = lk_ws_tr("Close"); const int w = ws_tw(ct) + 22, bx = X1 - 8 - w; re_pill(bx, y - 2, w, 16, RE_CARD); for (int k = 0; k < 7; k++) { ws_rect(bx + 5 + k, y + 2 + k, 1, 1, RE_TXT); ws_rect(bx + 11 - k, y + 2 + k, 1, 1, RE_TXT); }
      ws_text(bx + 16, y, ct, RE_TXT, 0); ws_hit(bx, y - 2, bx + w, y + 14, WSH_RE, REH_ALL * 1000 + 1, NULL); }
    y += 18; x = X0 + 10;
    for (int a = -1; a < re_cat->nar; a++) { const char *at = a < 0 ? lk_ws_tr("All areas") : lk_ws_tr(re_cat->arn[a]); const int w = ws_tw(at) + 12; if (x + w > X1 - 8) { x = X0 + 10; y += 20; }   /* (narrow windows: a second row) */
        re_pill(x, y, w, 16, a == re_area ? WS_GOLD : RE_CARD); ws_text(x + 6, y + 2, at, a == re_area ? RE_INK : RE_TXT, 0); ws_hit(x, y, x + w, y + 15, WSH_RE, REH_AREA * 1000 + a + 1, NULL); x += w + 4; }
    y += 24;
    const int colw = (X1 - X0 - 20) / 2, cw = 50, step = cw + 5; int th = 28;
    for (int pass = 0; pass < 3; pass++) {   /* small windows (bug test 2026-12-11, 512 x 358 logical): flatter cards until every group fits */
        th = pass == 0 ? 28 : pass == 1 ? 20 : 12; int hy[2] = { y, y };
        for (int g = 0, col = 0; g < re_cat->ngrp; g++) { int nv = 0, total = 0; for (int c = 0; c < re_ncards; c++) { if (re_cat->gr[re_cfirst[c]].group != g) continue; total++; int ok = re_area < 0; for (int k = 0; k < re_ccount[c] && !ok; k++) ok = re_cat->gr[re_cfirst[c] + k].area == re_area; nv += ok; }
            if (!nv && (total || re_area >= 0)) continue; const int per = colw / step < 1 ? 1 : colw / step; hy[col] += 15 + (nv ? ((nv + per - 1) / per) * (th + 18) : 0) + 6; col = hy[0] <= hy[1] ? 0 : 1; }
        if ((hy[0] > hy[1] ? hy[0] : hy[1]) <= Y1 - 2) break; }
    int cy[2] = { y, y };
    for (int g = 0, col = 0; g < re_cat->ngrp; g++) {
        int vis[RE_MAXG], nv = 0, total = 0; for (int c = 0; c < re_ncards; c++) { if (re_cat->gr[re_cfirst[c]].group != g) continue; total++; int ok = re_area < 0; for (int k = 0; k < re_ccount[c] && !ok; k++) ok = re_cat->gr[re_cfirst[c] + k].area == re_area; if (ok && nv < RE_MAXG) vis[nv++] = c; }
        if (!nv && (total || re_area >= 0)) continue;
        const int cx0 = X0 + 10 + col * (colw + 10); int yy = cy[col];
        snprintf(t, sizeof t, "%s · %d", lk_ws_tr(re_cat->grn[g]), nv); if (!total) snprintf(t, sizeof t, "%s · %s", lk_ws_tr(re_cat->grn[g]), lk_ws_tr("comes later"));
        ws_text(cx0, yy, t, total ? WS_GOLD : RE_DIM, colw); yy += 15;
        const int per = colw / step < 1 ? 1 : colw / step;
        for (int k = 0; k < nv; k++) { const int c = vis[k], xx = cx0 + (k % per) * step, ty = yy + (k / per) * (th + 18);
            if (re_area >= 0 && re_cardof[re_item] != c && re_cat->gr[re_card_shown(c)].area != re_area) for (int v = 0; v < re_ccount[c]; v++) if (re_cat->gr[re_cfirst[c] + v].area == re_area) { re_cvar[c] = v; break; }   /* (filtered: a variant of this area) */
            re_gcard(xx, ty, cw, th, c, re_cardof[re_item] == c, 0); ws_hit(xx, ty, xx + cw, ty + th + 14, WSH_RE, REH_ITEM * 1000 + re_card_shown(c), NULL); }
        if (nv) yy += ((nv + per - 1) / per) * (th + 18); yy += 6; cy[col] = yy; col = cy[0] <= cy[1] ? 0 : 1; }
    { static const char *const keys[] = { "A", "Choose", "Y", "Region", "B", "Close", NULL }; lk_ws_foot_dark = 1; lk_ws_footer(keys, lk_ws_tr("SELECT  Close")); lk_ws_foot_dark = 0; }
}
static void re_page_items(int X0, int Y0, int X1, int Y1) {   /* SELECT on the other tabs (user 2026-12-14: 'Show all' = always the tab I am in): every card of the tab on one page */
    ws_rect(X0, Y0, X1 - X0, Y1 - Y0, RE_BG); re_nvr = 0;
    int n = 0; while (re_items(re_cat_sel, n)) n++;
    char t[96]; int x = X0 + 10, y = Y0 + 6; x = ws_text(x, y, lk_ws_tr(re_cats[re_cat_sel]), WS_GOLD, 0);
    snprintf(t, sizeof t, "  %d", n); const int xn = ws_text(x, y, t, RE_DIM, 0);
    { const char *ct = lk_ws_tr("Close"); const int w = ws_tw(ct) + 22, bx = X1 - 8 - w; re_pill(bx, y - 2, w, 16, RE_CARD); for (int k = 0; k < 7; k++) { ws_rect(bx + 5 + k, y + 2 + k, 1, 1, RE_TXT); ws_rect(bx + 11 - k, y + 2 + k, 1, 1, RE_TXT); }
      ws_text(bx + 16, y, ct, RE_TXT, 0); ws_hit(bx, y - 2, bx + w, y + 14, WSH_RE, REH_ALL * 1000 + 1, NULL); }
    y += 22;
    const int fig = RE_FIG(re_cat_sel), cw = fig ? 72 : 86, th = fig ? 52 : 46, chh = th + 26, step = cw + 6, rh = chh + 6;   /* (2026-12-19: wider cards, names in two lines instead of cut) */
    const int nc = (X1 - X0 - 20 + 6) / step < 1 ? 1 : (X1 - X0 - 20 + 6) / step, nrow = (Y1 - 4 - y) / rh < 1 ? 1 : (Y1 - 4 - y) / rh, nvis = nc * nrow;
    re_anc = nc; re_anv = nvis;
    if (re_item != re_alast) { if (re_item < re_atop) re_atop = re_item - re_item % nc; if (re_item >= re_atop + nvis) re_atop = (re_item / nc - nrow + 1) * nc; re_alast = re_item; }
    if (re_atop > (n + nc - 1) / nc * nc - nvis) re_atop = (n + nc - 1) / nc * nc - nvis; if (re_atop < 0) re_atop = 0;
    const int x0 = X0 + 10 + (X1 - X0 - 20 - (nc * step - 6)) / 2;
    for (int k = re_atop; k < n && k < re_atop + nvis; k++) { const int px = x0 + ((k - re_atop) % nc) * step, py = y + ((k - re_atop) / nc) * rh; const char *it = re_items(re_cat_sel, k);
        re_pill(px, py, cw, chh, RE_CARD); if (k == re_item) { re_frame(px - 1, py - 1, cw + 2, chh + 2, WS_GOLD); re_frame(px - 2, py - 2, cw + 4, chh + 4, WS_GOLD); }
        re_thumb(px + 3, py + 2, cw - 6, th - 2, it, re_cat_sel);
        { char a[64], b[64] = ""; snprintf(a, sizeof a, "%s", re_elname(it)); char *q = strstr(a, " ("); if (q) { snprintf(b, sizeof b, "%s", q + 1); *q = 0; }   /* 'Knight (teal)': the colour on a second line (names were cut) */
          const int ta = ws_tw(a), tb = ws_tw(b); if (!b[0] && ta > cw - 4) ws_wrap(px + 2, py + chh - 24, cw - 4, 2, a, k == re_item ? WS_GOLD : RE_TXT); else ws_text(px + (ta < cw - 2 ? (cw - ta) / 2 : 2), py + chh - 24, a, k == re_item ? WS_GOLD : RE_TXT, cw - 4);
          if (b[0]) ws_text(px + (tb < cw - 2 ? (cw - tb) / 2 : 2), py + chh - 12, b, RE_DIM, cw - 4); }
        ws_hit(px, py, px + cw, py + chh, WSH_RE, REH_ITEM * 1000 + k, NULL); }
    if (n > nvis) { snprintf(t, sizeof t, "%d-%d / %d", re_atop + 1, re_atop + nvis < n ? re_atop + nvis : n, n); ws_text(xn + 12, Y0 + 6, t, RE_DIM, 0); }   /* (more than fit: the wheel / the pad scroll) */
    { static const char *const keys[] = { "A", "Choose", "B", "Close", NULL }; lk_ws_foot_dark = 1; lk_ws_footer(keys, lk_ws_tr("SELECT  Close")); lk_ws_foot_dark = 0; }
}
static int re_pin;   /* the drawer stays open (clicked open); otherwise it folds in while the pad works in the room (user 2026-12-12: 'wenig Raum zu sehen am Deck') */
static int re_bhold; static Uint32 re_bt;   /* Back pressed with nothing left to close: held ~1 s = leave the workshop (user 2026-12-12: Back must not throw out of the room editor by accident) */
static int re_wheel, re_wheel_hold, re_wheel_hover = -1; static Uint32 re_wheel_t;   /* the tool wheel (mock-up B, user 2026-12-12): hold Tool (pad) = wheel, stick / D-pad picks, release takes it; a short press = next tool as before */
static uint32_t re_gcol(int gi) {   /* average colour of a ground (or the set's grass, gi < 0) for the overview map */
    static int cached[RE_MAXG + 1]; static uint32_t col[RE_MAXG + 1]; const int k = gi < 0 ? RE_MAXG : gi;
    if (!re_cat || k > RE_MAXG) return 0xFF406040u;
    if (!cached[k]) { long r = 0, g = 0, b = 0, n = 0; int blk = gi < 0 ? re_cat->grass : (re_cat->gr[gi].kind == 0 ? re_cat->gr[gi].blk[0] : -1);
        if (blk >= 0 && blk < re_cat->nb) for (int i = 0; i < 256; i++) { const int c9 = re_cat->blocks[(size_t)blk * 256 + i]; if (!c9) continue; r += (c9 & 7) * 36; g += ((c9 >> 3) & 7) * 36; b += ((c9 >> 6) & 7) * 36; n++; }
        col[k] = n ? 0xFF000000u | (uint32_t)(r / n) << 16 | (uint32_t)(g / n) << 8 | (uint32_t)(b / n) : (gi >= 0 && re_cat->gr[gi].kind == 1 ? 0xFF8A5A3Au : 0xFF406040u); cached[k] = 1; }
    return col[k];
}
static uint32_t re_shade(uint32_t c, int pct) { int r = (int)((c >> 16) & 255) * pct / 100, g = (int)((c >> 8) & 255) * pct / 100, b = (int)(c & 255) * pct / 100;
    return 0xFF000000u | (uint32_t)(r > 255 ? 255 : r) << 16 | (uint32_t)(g > 255 ? 255 : g) << 8 | (uint32_t)(b > 255 ? 255 : b); }
static const char *const re_wheel_items[6] = { "Pen", "Rectangle", "Fill", "Eraser", "Picker", "Undo" };   /* clockwise from the top, as mock-up B (Undo = a step back on release) */
static int re_wheel_ang(int i) { return -90 + 60 * i; }
static void re_wheel_draw(void) {   /* the tool wheel over the canvas (mock-up B: a round dark disc, the centre says what it is, the tools as round buttons around it) */
    { static int t = -2; if (t == -2) { const char *e = getenv("LANDSTALKER_REWHEEL"); t = e && *e ? atoi(e) : -1; if (t >= 0) { re_wheel = 1; re_wheel_hover = t % 6; } } }   /* test aid: the wheel open, this tool hovered (pictures) */
    if (!re_wheel) return;
    const double mx = (re_cx0 + re_cx1) / 2.0, my = (re_cy0 + re_cy1) / 2.0 + 6, R = 74, RI = 52;
    const int cur = re_wheel_hover >= 0 ? re_wheel_hover : re_tool;
    re_aa_disc(mx, my, R, 0xFF1A1E2Au, 225); re_aa_ring(mx, my, R, 1.2, 0xFF3A4058u, 255);
    re_aa_disc(mx, my, 33, 0xFF2A3042u, 255);
    { const char *a = lk_ws_tr("Tool"), *b = lk_ws_tr("Stick: choose"); ws_text((int)mx - ws_tw(a) / 2, (int)my - 11, a, RE_TXT, 0); ws_text((int)mx - ws_tw(b) / 2, (int)my + 2, b, RE_DIM, 0); }
    for (int i = 0; i < 6; i++) { const double an = re_wheel_ang(i) * 3.14159265 / 180.0, tx = mx + RI * cos(an), ty = my + RI * sin(an); const int on = i == cur;
        re_aa_rrect(tx - 12, ty - 12, 24, 24, 6, on ? WS_GOLD : 0xFF323850u, 255);
        re_vicon(tx - 8, ty - 8, 16, re_wheel_items[i], on ? 0xFF1B1E2Au : RE_TXT, 255); }
    { const char *nm = lk_ws_tr(re_wheel_items[cur]); ws_text((int)mx - ws_tw(nm) / 2, (int)(my - R - 14), nm, WS_GOLD, 0); }   /* the chosen tool's name above the wheel */
}
static int re_cardsplit(const char *t, int w, char *a, char *b, size_t n) {   /* (2026-12-22) a card's name on one or two lines: 1 = a holds it, 2 = a / b.  It breaks at a space, after a hyphen or at a soft hyphen (U+00AD, only in the "card:..." words of ui.json: 'Stein|block' -> 'Stein-' / 'block'); a name that does not fit even so takes the best break and is cut by ws_text */
    char one[96]; size_t o = 0; int best = 1 << 30; for (const char *q = t; *q && o + 1 < sizeof one; q++) { if ((uint8_t)q[0] == 0xC2 && (uint8_t)q[1] == 0xAD) { q++; continue; } one[o++] = *q; } one[o] = 0;
    snprintf(a, n, "%s", one); b[0] = 0; if (ws_tw(one) <= w) return 1;
    for (const char *q = t; *q; q++) { const int sh = (uint8_t)q[0] == 0xC2 && (uint8_t)q[1] == 0xAD; const int jp = (uint8_t)q[0] >= 0xE3 && (uint8_t)q[0] < 0xEA && !strstr("ーぁぃぅぇぉゃゅょっァィゥェォャュョッ", (char[4]){ q[0], q[1], q[2], 0 });   /* Japanese: a break before any sign but the small ones */
        if (q == t || !(sh || jp || *q == ' ' || *q == '-') || !q[sh ? 2 : 1]) continue;
        char l[96], r[96]; size_t k = 0; for (const char *p = t; p < q && k + 2 < sizeof l; p++) { if ((uint8_t)p[0] == 0xC2 && (uint8_t)p[1] == 0xAD) { p++; continue; } l[k++] = *p; } if (*q != ' ' && !jp) l[k++] = '-'; l[k] = 0;
        k = 0; for (const char *p = q + (sh ? 2 : jp ? 0 : 1); *p && k + 1 < sizeof r; p++) { if ((uint8_t)p[0] == 0xC2 && (uint8_t)p[1] == 0xAD) { p++; continue; } r[k++] = *p; } r[k] = 0;
        const int wl = ws_tw(l), wr = ws_tw(r), m = wl > wr ? wl : wr; if (m < best) { best = m; snprintf(a, n, "%s", l); snprintf(b, n, "%s", r); } }
    return b[0] ? 2 : 1; }
static void re_namesout(int w) { int nc = 0; re_names = 0; for (int c = 0; c < RE_NCAT; c++) if (c != 3 && c != 5) for (int k = 0; re_items(c, k); k++) {
    char nm[96], a[96], b[96]; snprintf(nm, sizeof nm, "%s", re_cardname(re_items(c, k))); if (RE_FIG(c)) { char *pp = strstr(nm, " ("); if (pp && pp > nm) *pp = 0; }
    re_cardsplit(nm, w, a, b, sizeof a); if (re_items(c, 1) && (ws_tw(a) > w || ws_tw(b) > w)) { printf("retest: cut name\t%d\t%s\t%s\t%d\t%d\n", c, re_items(c, k), nm, ws_tw(a) > ws_tw(b) ? ws_tw(a) : ws_tw(b), w); nc++; } }
    printf("retest: %d names cut (width %d)\n", nc, w); fflush(stdout); }
static void lk_re_page(void) {
    { static int t = -2; if (t == -2) { const char *e = getenv("LANDSTALKER_REPLAN"); t = e && *e ? atoi(e) : -1; if (t >= 0) { re_lay[4] = 1; if (t > 0) re_z = t - 1; re_view = 0; } } }   /* test aid: open in the Plan view (N > 0: zoom level N - 1) for pictures */
    const int LW = lk_ws_LW, LH = lk_ws_LH, X0 = 6, X1 = LW - 7, Y0 = lk_ws_edmode ? 4 : 29, Y1 = LH - 26;   /* own page: the tab bar's height for the room */
    re_icon_ink = RE_DIM;
    if (re_typing >= 4 && re_typing <= 6 && !(re_typing == 4 && re_setw)) re_rooms = 1;   /* (bug test 2026-12-19: the folder typed in the room settings window shows there; the room list stayed open after it) */   /* a folder name being typed: the room list stays open (an invisible typing state blocked the pad, 2026-12-13) */
    if (re_nfiles < 0) re_scan();
    { static int once2; const char *e = once2 ? NULL : getenv("LANDSTALKER_RECUR"); once2 = 1; if (e) sscanf(e, "%d,%d", &re_cx, &re_cy); }   /* test aid: the cursor cell 'x,y' at the first drawing */
    { static int once; const char *e = once ? NULL : getenv("LANDSTALKER_REPAD"); once = 1;   /* test aid: 'zoom,area,listrow,height[,kind[,group[,all]]]' set once for pictures (e.g. 1,2,1,3) */
      if (e) { int z = 0, f = 0, l = 0, h = 1, c = -1, gv = -1, al = 0; if (sscanf(e, "%d,%d,%d,%d,%d,%d,%d", &z, &f, &l, &h, &c, &gv, &al) >= 1) { re_z = z; re_focus = f; re_lsel = l; re_hsel = h; if (c >= 0 && c < RE_NCAT) re_cat_sel = c; re_gview = gv; re_all = al; } } }   /* (5th: palette kind, 6th: group in the drawer, 7th: 'Show all') */
    if (!re_have && re_nfiles > 0) {   /* the first opening: the room changed last (2026-12-12; was the first file by name, a new empty room 1024 came before room 900) */
        char d[600], fp[900]; long best = -1; re_roomsdir(d, sizeof d);
        for (int i = 0; i < re_nfiles; i++) { struct stat st; snprintf(fp, sizeof fp, "%s/%s", d, re_files[i]); if (stat(fp, &st) == 0 && (long)st.st_mtime > best) { best = (long)st.st_mtime; re_fsel = i; } } }
    if (!re_have) { if (re_nfiles > 0 && re_openany(re_fsel < re_nfiles ? re_fsel : 0)) re_have = 1; else { re_newroom(); re_have = 1; } re_nundo = 0; re_iundo = 0; re_snap(); re_view = 0; if (re_nfiles < 0) re_scan(); re_opensay(); }
    if (re_dirty) re_compose();
    re_poll(); if (!re_R && re_busy) { Uint32 t0 = SDL_GetTicks(); while (re_busy && SDL_GetTicks() - t0 < 3000) SDL_Delay(5); re_poll(); }   /* the first picture of a room: wait for it (later changes show when ready) */
    if (re_cat && !re_ncards) { re_buildcards();   /* 'Recent' starts with the grounds of the room */
        for (int y = re_m.H - 1; y >= 0; y--) for (int x = re_m.W - 1; x >= 0; x--) if (re_m.gd[x][y]) { int gi = lkr_ground(re_cat, re_gk[re_m.gd[x][y] - 1]); int dup = 0; for (int i = 0; i < re_nrec; i++) if (gi >= 0 && re_cardof[re_rec[i]] == re_cardof[gi]) dup = 1; if (gi >= 0 && !dup && re_nrec < 3) re_rec[re_nrec++] = gi; } }
    { const int lw = re_inframe() ? RE_N : re_m.W, lh = re_inframe() ? RE_N : re_m.H; if (re_cx >= lw) re_cx = lw - 1; if (re_cy >= lh) re_cy = lh - 1; }   /* the floor pen may stand outside the room (re_frame) */
    if (re_cat_sel == 12) re_all = 0;
    if (re_all && re_cat) { if (re_cat_sel == 5) re_page_all(X0, Y0, X1, Y1); else re_page_items(X0, Y0, X1, Y1); return; }
    ws_rect(X0, Y0, X1 - X0, Y1 - Y0, RE_BG); re_nvr = 0;
    char t[200];
    /* top bar */
    const int ty = Y0 + 4; int x = X0 + 4;
    { const char *rt = lk_ws_tr("Rooms"); const int w = ws_tw(rt) + 18; re_pill(x, ty, w, 16, (re_rooms || re_focus == 2) ? RE_LINE : RE_CARD); re_tri(x + 5, ty + 4, -1, RE_TXT); ws_text(x + 13, ty + 2, rt, RE_TXT, 0); ws_hit(x, ty, x + w, ty + 15, WSH_RE, REH_ROOMS * 1000, NULL); x += w + 6; }
    const int xname = x;
    int xr = X1 - 4;
    { const char *ct = lk_ws_tr("Close"); const int w = ws_tw(ct) + 22; xr -= w; re_pill(xr, ty, w, 16, RE_CARD); re_aa_seg(xr + 6, ty + 5, xr + 12, ty + 11, 1.4, RE_TXT, 255); re_aa_seg(xr + 12, ty + 5, xr + 6, ty + 11, 1.4, RE_TXT, 255);
      ws_text(xr + 16, ty + 2, ct, RE_TXT, 0); ws_hit(xr, ty, xr + w, ty + 15, WSH_RE, REH_CLOSE * 1000, NULL); xr -= 6; }   /* leaves the workshop (Back does not, 2026-12-12) */
    { const char *tt = lk_ws_tr("Test room"); const char *cap = lk_input_kb() ? "F5" : "START"; const int nocap = rs_on(), cw2 = nocap ? 0 : ws_tw(cap) + 8, w = 16 + ws_tw(tt) + 6 + cw2 + 4; xr -= w;
      re_pill(xr, ty, w, 16, WS_GOLD); re_tri(xr + 6, ty + 4, 1, RE_INK); ws_text(xr + 14, ty + 2, tt, RE_INK, 0); if (!nocap) { re_pill(xr + w - cw2 - 3, ty + 2, cw2, 12, 0xFFC89A2Eu); ws_text(xr + w - cw2 + 1, ty + 2, cap, RE_INK, 0); }   /* (in a scene START plays the scene) */
      ws_hit(xr, ty, xr + w, ty + 15, WSH_RE, REH_TEST * 1000, NULL); xr -= 8; }
    if (re_cat_sel == 0 || re_cat_sel == 5) {   /* height: [-] level [+]  Hole  (units above the start floor; L2 + up / down); 2026-12-19: only in Grounds / Walls & heights */
      const int ho = re_hsel == RE_HOLE; char v[8]; if (ho) snprintf(v, sizeof v, "-"); else snprintf(v, sizeof v, "%d", re_hsel);
      const char *hl = lk_ws_tr("Room eraser"), *hn = lk_ws_tr("Height"); const int wh = ws_tw(hl) + 12, wn = ws_tw(hn), w = 6 + wn + 6 + 14 + 26 + 14 + 6 + wh + 4; xr -= w; int bx = xr;
      re_pill(bx, ty, w, 16, RE_CARD); ws_text(bx + 6, ty + 2, hn, RE_DIM, 0); bx += 12 + wn;
      ws_rect(bx + 3, ty + 7, 7, 2, RE_TXT); ws_hit(bx, ty, bx + 13, ty + 15, WSH_RE, REH_H * 1000 + 1, NULL); bx += 14;
      ws_text(bx + (26 - ws_tw(v)) / 2, ty + 2, v, ho ? RE_DIM : WS_GOLD, 0); bx += 26;
      ws_rect(bx + 3, ty + 7, 7, 2, RE_TXT); ws_rect(bx + 5, ty + 5, 2, 6, RE_TXT); ws_rect(bx + 6, ty + 4, 1, 1, RE_BG); ws_rect(bx + 5, ty + 4, 2, 8, RE_TXT); ws_hit(bx, ty, bx + 13, ty + 15, WSH_RE, REH_H * 1000 + 2, NULL); bx += 20;
      re_pill(bx, ty + 2, wh, 12, ho ? WS_GOLD : RE_LINE); ws_text(bx + 6, ty + 2, hl, ho ? RE_INK : RE_TXT, 0); ws_hit(bx, ty, bx + wh, ty + 15, WSH_RE, REH_H * 1000, NULL); xr -= 8; }
    for (int k = 1; k >= 0; k--) { const int on = rs_on() ? rs_canundo(k ? 1 : -1) : k ? re_iundo + 1 < re_nundo : re_iundo > 0; xr -= 20; re_pill(xr, ty, 18, 16, RE_CARD); re_icon(xr + 3, ty + 2, k ? "Redo" : "Undo", !on); ws_hit(xr, ty, xr + 18, ty + 15, WSH_RE, (k ? REH_REDO : REH_UNDO) * 1000, NULL); xr -= 2; }
    /* Autosave is synchronous. Keep the error visible even over open dialogs. */
    { const int failed = re_unsaved || rs_unsaved;
      const char *label = lk_ws_tr(failed ? "Retry" : "Saved");
      const int full = ws_tw(label) + 18, space = xr - xname - 43;
      const int sw = space >= full ? full : 16;
      if (space >= 16) {
          xr -= sw;
          re_pill(xr, ty, sw, 16, failed ? 0xFF842B35u : RE_PANEL);
          if (failed) ws_text(xr + 5, ty + 2, "!", RE_TXT, 0);
          else {
              re_aa_seg(xr + 3, ty + 8, xr + 6, ty + 11, 1.5, WS_GREEN, 255);
              re_aa_seg(xr + 6, ty + 11, xr + 12, ty + 5, 1.5, WS_GREEN, 255);
          }
          if (sw == full) ws_text(xr + 14, ty + 2, label, failed ? RE_TXT : WS_GREEN, 0);
          if (failed) ws_hit(xr, ty, xr + sw, ty + 15, WSH_RE, REH_RETRY * 1000, NULL);
          xr -= 2;
      } }
    { const char *nm = re_typing == 1 ? re_tbuf : re_m.name; int w = ws_tw(nm) + 14 + (re_typing == 1 ? 4 : 0); x = xname; if (w > xr - 6 - x) w = xr - 6 - x;   /* the name takes what the right side leaves (narrow windows) */
      w += 12; if (w > xr - 6 - x) w = xr - 6 - x;
      if (w > 20) { re_pill(x, ty, w, 16, (re_setw || re_focus == 3) ? RE_LINE : RE_CARD); if (re_typing == 1) ws_rect(x + 3, ty + 14, w - 6, 1, WS_GOLD);
        const int xe = ws_text(x + 7, ty + 2, nm, RE_TXT, w - 24); if (re_typing == 1 && (SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, ty + 2, 1, 12, WS_GOLD);
        for (int k = 0; k < 4; k++) ws_rect(x + w - 13 + k, ty + 6 + k, 7 - 2 * k, 1, WS_GOLD);   /* the room's name opens its settings (2026-12-18) */
        ws_hit(x, ty, x + w, ty + 15, WSH_RE, REH_ROOMS * 1000 + 1, NULL); }
      else if (xr - 6 - x >= 18) { re_pill(x, ty, 18, 16, (re_setw || re_focus == 3) ? RE_LINE : RE_CARD); for (int k = 0; k < 4; k++) ws_rect(x + 5 + k, ty + 6 + k, 7 - 2 * k, 1, WS_GOLD); ws_hit(x, ty, x + 18, ty + 15, WSH_RE, REH_ROOMS * 1000 + 1, NULL); } }   /* (a narrow window: only the arrow) */
    /* tool rail */
    if (re_cat_sel != 12) for (int i = 0; i < 5; i++) { const int ry = Y0 + 26 + i * 28, rx = X0 + 4; re_pill(rx, ry, 26, 24, i == re_tool ? WS_GOLD : RE_PANEL); re_icon_ink = i == re_tool ? RE_INK : RE_DIM; re_icon(rx + 7, ry + 6, re_tools[i], 0); re_icon_ink = RE_DIM;
        ws_hit(rx, ry, rx + 26, ry + 24, WSH_RE, REH_TOOL * 1000 + i, NULL); }
    { const char *tn = lk_ws_tr(re_tools[re_tool]); (void)tn; }
    /* LAYOUT A (user 2026-12-13: 'Materialien lieber rechts', the room as big as possible): the right column = the palette (category tabs, cards in a grid),
       the room takes the full height, a STATUS LINE under it (the choice + the cell), the layer switches = small icons in the tool rail */
    for (int i = 0; i < 5; i++) { const int ry = Y0 + 26 + 5 * 28 + 8 + i * 20, rx = X0 + 4; re_pill(rx, ry, 26, 18, re_lay[i] ? RE_CARD : RE_PANEL); re_icon(rx + 7, ry + 3, re_layers[i], !re_lay[i]);
        if (!re_lay[i]) for (int k = 0; k < 12; k++) ws_rect(rx + 7 + k, ry + 14 - k, 1, 1, WS_RED);
        ws_hit(rx, ry, rx + 26, ry + 18, WSH_RE, REH_LAY * 1000 + i, NULL); }
    const int RW = re_hpop && LW >= 540 ? 216 : 168, DX0 = X1 - 4 - RW, DX1 = X1 - 4, DY0 = Y0 + 26, DY1 = Y1 - 4;   /* the palette column */
    re_pill(DX0, DY0, DX1 - DX0, DY1 - DY0, RE_PANEL);
    if (!re_hpop) {
    if (re_focus == 1) re_frame(DX0 - 1, DY0 - 1, DX1 - DX0 + 2, DY1 - DY0 + 2, WS_GOLD);   /* the palette is the pad's area */
    x = DX0 + 8; { int yt = DY0 + 5;
      { int o = 0; while (o < RE_NCAT && re_cord[o] != re_cat_sel) o++; if (o >= RE_NCAT) o = 0;   /* one line: the category (its group small above), a click / A opens the list (2026-12-18, user) */
        const char *alt = lk_ws_tr("All"); const int noall = re_cat_sel == 12, aw = noall ? -4 : ws_tw(alt) + 14, bx = DX0 + 6, bw = DX1 - DX0 - 12 - aw - 4, by = yt - 2; re_pill(bx, by, bw, 26, RE_CARD); ws_rect(bx, by + 2, 2, 22, WS_GOLD);
        if (!noall) { re_pill(bx + bw + 4, by, aw, 26, re_all ? RE_LINE : RE_CARD); ws_text(bx + bw + 11, by + 7, alt, RE_TXT, 0); ws_hit(bx + bw + 4, by, bx + bw + 4 + aw, by + 26, WSH_RE, REH_ALL * 1000, NULL); }   /* 'Show all' (2026-12-19: a small button beside the line; SELECT stays in the footer) */
        if (SDL_GetTicks() < re_ddshow) re_frame(bx - 1, by - 1, bw + 2, 28, WS_GOLD);   /* (a pad step marks the line for a moment instead of opening the list) */
        ws_text(bx + 8, by + 1, lk_ws_tr(re_cgrpn[re_cgrp[o]]), RE_DIM, bw - 24); ws_text(bx + 8, by + 12, lk_ws_tr(re_cats[re_cat_sel]), RE_TXT, bw - 24);
        for (int k = 0; k < 4; k++) ws_rect(bx + bw - 14 + k, by + 11 + k, 7 - 2 * k, 1, WS_GOLD);   /* small down arrow */
        ws_hit(bx, by, bx + bw, by + 26, WSH_RE, REH_CAT * 1000 + 99, NULL); re_ddx = bx; re_ddy = by + 28; re_ddw = bw; yt += 26; }
      yt -= 12;
    const int CY = yt + 22, IW = DX1 - DX0 - 16, LX = DX0 + 8;   /* the content: from CY down to DY1, IW wide */
    if (re_cat_sel == 5 && re_cat && re_gview >= 0 && re_item >= 0 && re_item < re_cat->ng) re_gview = re_cat->gr[re_item].group;   /* a group shown follows the ground chosen elsewhere (picker, Show all, Recent; bug test 2026-12-11) */
    if (re_cat_sel == 5 && re_cat) {
        if (re_gview < 0 || re_gview >= re_cat->ngrp) { re_gview = -1;
            int nc = 3, cw = (IW - 2 * 4) / 3, th = cw * 26 / 46, rec = 1; const int ng = re_cat->ngrp;   /* small windows: first without 'Recent', then 4 per row (every group stays reachable) */
            for (int tries = 0; tries < 3; tries++) { const int need = (rec ? 13 + th + 18 : 0) + 13 + ((ng + nc - 1) / nc) * (th + 28); if (CY + need <= DY1) break; if (rec) rec = 0; else { nc = 4; cw = (IW - 3 * 4) / 4; th = cw * 26 / 46; } }
            const int step = cw + 4; int yy = CY; re_nrs = rec ? 3 : 0;
            if (rec) { ws_text(LX, yy, lk_ws_tr("Recent"), RE_DIM, 0); yy += 13; }
            if (rec && !re_nrec) { ws_text(LX, yy, "-", RE_DIM, 0); }
            for (int k = 0; rec && k < re_nrec && k < 3; k++) { const int px = LX + k * step, gi = re_rec[k];
                re_gthumb(px, yy, cw, th, gi); re_frame(px - 1, yy - 1, cw + 2, th + 2, gi == re_item ? WS_GOLD : RE_LINE);
                ws_text(px + 1, yy + th + 2, re_glabel(gi), gi == re_item ? WS_GOLD : RE_TXT, cw - 1);
                ws_hit(px, yy, px + cw, yy + th + 14, WSH_RE, REH_REC * 1000 + k, NULL);
                if (re_focus == 1 && re_dslot == k) re_frame(px - 3, yy - 3, cw + 6, th + 6, RE_TXT); }
            if (rec) yy += th + 18; ws_text(LX, yy, lk_ws_tr("Groups"), RE_DIM, 0); yy += 13;
            for (int g = 0; g < re_cat->ngrp; g++) { const int px = LX + (g % nc) * step, py = yy + (g / nc) * (th + 28); int first = -1, n = 0; if (py + th + 26 > DY1) break;
                for (int c = 0; c < re_ncards; c++) if (re_cat->gr[re_cfirst[c]].group == g) { if (first < 0) first = re_card_shown(c); n++; }
                const int on = re_item >= 0 && re_item < re_cat->ng && re_cat->gr[re_item].group == g;
                re_gthumb(px, py, cw, th, first); re_frame(px - 1, py - 1, cw + 2, th + 2, on ? WS_GOLD : RE_LINE);
                ws_text(px + 1, py + th + 2, lk_ws_tr(re_cat->grs[g]), n ? (on ? WS_GOLD : RE_TXT) : RE_DIM, cw - 1);
                if (n) { snprintf(t, sizeof t, "%d", n); const int tw = ws_tw(t) + 8; re_pill(px + cw - tw - 2, py + 2, tw, 12, 0xC0000000u | (RE_INK & 0xFFFFFF)); ws_text(px + cw - tw + 2, py + 2, t, RE_TXT, 0); } else ws_text(px + 1, py + th + 13, lk_ws_tr("later"), RE_DIM, cw - 1);   /* (2026-12-19: the count as a small badge on the card: how many grounds the group holds) */
                if (n) ws_hit(px, py, px + cw, py + th + 26, WSH_RE, REH_GRP * 1000 + g, NULL);
                if (re_focus == 1 && re_dslot == 3 + g) re_frame(px - 3, py - 3, cw + 6, th + 6, RE_TXT); } }
        else {   /* one group: its cards (variants on one card) in a grid */
            const char *bt = lk_ws_tr("Groups"); const int bw = ws_tw(bt) + 16; re_pill(LX, CY - 2, bw, 14, RE_CARD); re_tri(LX + 4, CY + 1, -1, RE_TXT); ws_text(LX + 11, CY - 1, bt, RE_TXT, 0);
            ws_hit(LX, CY - 2, LX + bw, CY + 12, WSH_RE, REH_GRP * 1000 + 99, NULL); ws_text(LX + bw + 6, CY - 1, lk_ws_tr(re_cat->grn[re_gview]), WS_GOLD, IW - bw - 6);
            const int cw = (IW - 6) / 2, th = cw * 40 / 56, step = cw + 6; int k = 0;
            for (int c = 0; c < re_ncards; c++) { if (re_cat->gr[re_cfirst[c]].group != re_gview) continue; const int px = LX + (k % 2) * step, py = CY + 16 + (k / 2) * (th + 30); k++; if (py + th + 26 > DY1) break;
                re_gcard(px, py, cw, th, c, re_item >= 0 && re_item < re_cat->ng && re_cardof[re_item] == c, 0);
                ws_hit(px + 9, py, px + cw - 9, py + th + 26, WSH_RE, REH_ITEM * 1000 + re_card_shown(c), NULL); ws_hit(px, py + 12, px + cw, py + th + 26, WSH_RE, REH_ITEM * 1000 + re_card_shown(c), NULL); } } }
    else if (re_cat_sel == 0 && re_cat->nkw < 2) {   /* cards: Heights, the back walls, the door; under them the help of the chosen card */
        int n0 = 0; while (re_items(0, n0)) n0++;
        const int cw = (IW - 6) / 2, chh = n0 > 6 ? 47 : cw * 56 / 72 + 13, step = cw + 6; int k = 0, yy = CY;   /* (2026-12-22: 7 cards with the castle walls: lower cards, 4 rows + the help) */
        for (; re_items(0, k); k++) { const int px = LX + (k % 2) * step, py = CY + (k / 2) * (chh + 6); if (py + chh > DY1) break;
            re_pill(px, py, cw, chh, RE_CARD); if (k == re_item) re_frame(px - 1, py - 1, cw + 2, chh + 2, WS_GOLD);
            re_thumb(px + 3, py + 2, cw - 6, chh - 17, re_items(0, k), 0);
            const char *nm = re_cardname(re_items(0, k)); { const int tw = ws_tw(nm); ws_text(px + (tw < cw - 2 ? (cw - tw) / 2 : 2), py + chh - 13, nm, k == re_item ? WS_GOLD : RE_TXT, cw - 4); }
            ws_hit(px, py, px + cw, py + chh, WSH_RE, REH_ITEM * 1000 + k, NULL); yy = py + chh + 8; }
        { const char *it = re_items(0, re_item); const char *h1 = it && (!strncmp(it, "bw:", 3) || !strncmp(it, "kw:", 3)) ? "Back walls go on the back edges of the room (top left / top right)." : "Paint walls and terraces with the floor height (top bar) and the tools on the left.";
          if (yy + 40 <= DY1) ws_wrap(LX, yy, IW, (DY1 - yy) / 14 > 4 ? 4 : (DY1 - yy) / 14, lk_ws_tr(h1), RE_DIM); } }
    else if (re_cat_sel == 12) rs_col(LX, CY, IW, DX1, DY1);   /* scenes (roomscn.c) */
    else {   /* objects, stairs, exit looks, figures: cards in a grid; exits: the target list under them */
        int CYo = CY, fxe = 0; if (re_cat_sel == 1) { int x = LX, y = CY; for (int g = -1; g < RE_NOG; g++) { if (g >= 6) { int any = 0; for (int q = 0; q < re_cat->ne; q++) any |= re_cat->el[q].group == g; if (!any) continue; } const char *gn = lk_ws_tr(g < 0 ? "All" : re_ogn[g]); const int w = ws_tw(gn) + 10; if (x + w > DX1 - 6) { x = LX; y += 15; }   /* the Objects filter (2026-12-19) */
              re_pill(x, y, w, 13, re_ogrp == g ? WS_GOLD : RE_CARD); ws_text(x + 5, y, gn, re_ogrp == g ? RE_INK : RE_TXT, 0); ws_hit(x, y, x + w, y + 13, WSH_RE, REH_ALL * 1000 + 20 + g, NULL); x += w + 4; } CYo = y + 18; fxe = x; }
        const int CY = CYo;
        const int nc = RE_FIG(re_cat_sel) || re_cat_sel == 0 || re_cat_sel == 2 || re_cat_sel == 1 || re_cat_sel == 10 || re_cat_sel == 11 ? 3 : 2, cw = (IW - (nc - 1) * 6) / nc, chh0 = RE_FIG(re_cat_sel) ? cw + 13 : re_cat_sel == 0 || re_cat_sel == 2 || re_cat_sel == 1 || re_cat_sel == 10 || re_cat_sel == 11 ? cw + 13 : cw * 50 / 70 + 13, step = cw + 6; int k = 0, yy = CY;   /* (2026-12-19: objects in 3 columns too: 15 visible instead of 6) */
        int vis[512], nvs = 0; for (int q = 0; re_items(re_cat_sel, q) && nvs < 512; q++) if (re_cardvis(re_cat_sel, q)) vis[nvs++] = q;   /* the cards shown (the Objects filter) */
        int vsel = 0; for (int q = 0; q < nvs; q++) if (vis[q] == re_item) vsel = q;
        int chh = chh0; const int nrow = (DY1 - CY + 6) / (chh0 + 6) > 0 ? (DY1 - CY + 6) / (chh0 + 6) : 1;
        if (RE_SCR(re_cat_sel) && nvs > nrow * nc && !(fxe && fxe < DX1 - 14 - ws_tw("000-000 / 000"))) { const int lack = 15 - (DY1 - (CY + nrow * (chh0 + 6) - 6)); if (lack > 0) chh -= (lack + nrow - 1) / nrow; }   /* (bug test 2026-12-22) a little lower cards: the counter 'x-y / n' below them covered the last row's names */
        const int rh = chh + 6;   /* (+ 6: the last row needs no gap below it; it was drawn but not counted, a click on it scrolled the list) */
        int nall = 0; if (RE_SCR(re_cat_sel)) { const int nvis = nrow * nc; nall = nvs;   /* figures: the rows scroll with the choice, the wheel / a drag scroll them (2026-12-14: the user saw only the first rows); positions = places in vis[] */
            if (re_item != re_fglast || re_cat_sel != re_fgcat) { if (vsel < re_fgtop) re_fgtop = vsel - vsel % nc; if (vsel >= re_fgtop + nvis) re_fgtop = (vsel / nc - nrow + 1) * nc; re_fglast = re_item; re_fgcat = re_cat_sel; }
            if (re_fgtop > (nall + nc - 1) / nc * nc - nvis) re_fgtop = (nall + nc - 1) / nc * nc - nvis; if (re_fgtop < 0) re_fgtop = 0; re_fgnc = nc; k = re_fgtop;
            re_fgx0 = DX0; re_fgy0 = CY; re_fgx1 = DX1; re_fgy1 = DY1; }
        const int k0 = k, one = !RE_FIG(re_cat_sel) && !re_items(re_cat_sel, 1), cwk = one ? IW : cw; if (nc == 3 && !one && re_names) re_namesout(cw - 2);   /* a tab with one card (Triggers, 2026-12-18): the card as wide as the drawer (German 'Auslösefläche' was cut) */
        for (; k < nvs && (re_cat_sel != 3 || k < 3); k++) { const int ki = vis[k], px = LX + ((k - k0) % nc) * step, py = CY + ((k - k0) / nc) * rh; if (py + chh > DY1) break;
            re_pill(px, py, cwk, chh, RE_CARD); if (ki == re_item) re_frame(px - 1, py - 1, cwk + 2, chh + 2, WS_GOLD);
            const char *nm = re_cardname(re_items(re_cat_sel, ki)); char sn[48]; if (RE_FIG(re_cat_sel)) { snprintf(sn, sizeof sn, "%s", nm); char *pp = strstr(sn, " ("); if (pp && pp > sn) { *pp = 0; nm = sn; } }   /* (2026-12-19: 'Orc (yellow)' -> 'Orc' on the card; the full name in the status line) */
            { char l[2][96]; const int nl = re_cardsplit(nm, cwk - 2, l[0], l[1], sizeof l[0]);   /* (2026-12-22) long names on two lines, the picture a little lower */
              re_thumb(px + 3, py + 2, cwk - 6, chh - 17 - (nl > 1 ? 11 : 0), re_items(re_cat_sel, ki), re_cat_sel);
              for (int q = 0; q < nl; q++) { const int tw = ws_tw(l[q]); ws_text(px + (tw < cwk ? (cwk - tw) / 2 : 1), py + chh - 13 - (nl - 1 - q) * 11, l[q], ki == re_item ? WS_GOLD : RE_TXT, cwk - 2); } }
            ws_hit(px, py, px + cwk, py + chh, WSH_RE, REH_ITEM * 1000 + ki, NULL); yy = py + rh; }
        if (RE_SCR(re_cat_sel) && nall > k - k0) { char t[48]; snprintf(t, sizeof t, "%d-%d / %d", k0 + 1, k, nall); const int tw = ws_tw(t);   /* more cards than fit: which ones are shown */
            const int cy0 = fxe && fxe < DX1 - 14 - tw ? CY - 17 : DY1 - 14;   /* beside the filter when there is room (it covered the last row's names) */
            ws_rect(DX1 - 8 - tw - 4, cy0 - 1, tw + 6, 13, 0xD0000000u | (RE_INK & 0xFFFFFF)); ws_text(DX1 - 8 - tw - 1, cy0, t, RE_DIM, 0); }
        if (re_cat_sel == 8) { char nb[64]; yy += 2;   /* trigger areas (2026-12-18): how to place, how many, a warning when they start nothing */
            const char *h1 = lk_ws_trk(re_item > 0 ? "Click the floor to set a floor switch. Click it again for its switch and what it does." : "Drag a rectangle on the floor (pad: [A] on two corners). Click an area to choose what it does."); const int n1 = re_nlines(h1, IW);
            if (yy + 14 * n1 <= DY1) { ws_wrap(LX, yy, IW, n1, h1, RE_DIM); yy += 14 * n1 + 4; }
            snprintf(nb, sizeof nb, "%s: %d / %d", lk_ws_tr("Trigger areas"), re_m.nt, RE_MAXT); if (yy + 14 <= DY1) { ws_text(LX, yy, nb, RE_TXT, IW); yy += 18; }
            if (re_tidle()) { const char *h2 = lk_ws_tr("This area starts nothing yet: place enemies or lock an exit"); const int n2 = re_nlines(h2, IW); if (yy + 14 * n2 <= DY1) ws_wrap(LX, yy, IW, n2, h2, WS_GOLD); } }
        if (re_cat_sel == 10) { char nb[64]; static const char *const H[5] = { "Drag a rectangle on the floor (pad: [A] on two corners). Click a house to change it.", "Click a wall to set a door, click the door to choose where it leads.", "Click a wall to set a window, click it again to take it away.", "Click the ridge of a roof to set wood, click it again to take it away.", "Click a wall or the roof to set it, click it again to take it away." };
            yy += 2; const char *h1 = lk_ws_trk(H[re_hpart() < 4 ? re_hpart() : 4]); const int n1 = re_nlines(h1, IW); if (yy + 14 * n1 <= DY1) { ws_wrap(LX, yy, IW, n1, h1, RE_DIM); yy += 14 * n1 + 4; }
            snprintf(nb, sizeof nb, "%s: %d / 16", lk_ws_tr("Houses"), re_m.nh); if (yy + 14 <= DY1) ws_text(LX, yy, nb, RE_TXT, IW); }
        if (re_cat_sel == 3) { char nb[64]; yy += 4; ws_text(LX, yy, lk_ws_tr("Target"), RE_DIM, 0); yy += 14;
            int n = 0; while (n < 200 && re_target_name(n, nb, sizeof nb)) n++; const int rows = (DY1 - 4 - yy) / 13, top = re_tsel >= rows ? re_tsel - rows + 1 : 0;
            for (int i = top; i < n && i < top + rows; i++) { re_target_name(i, nb, sizeof nb); if (i == re_tsel) re_pill(LX - 4, yy - 1, IW + 8, 13, RE_LINE);
                ws_text(LX, yy, nb, i == re_tsel ? WS_GOLD : RE_TXT, IW); ws_hit(LX - 4, yy - 1, DX1 - 4, yy + 11, WSH_RE, REH_TGT * 1000 + i, NULL); yy += 13; } } }
    }
    }
    /* the STATUS LINE under the room: what is chosen + the cell under the cursor (was the 'Selection' panel) */
    const int RX0 = DX0, SY = Y1 - 4 - 14;
    { char sb[400]; int o = 0; sb[0] = 0;
      if (re_tool != 0 && !(re_fpop || re_tpop || re_xpop)) o += snprintf(sb + o, sizeof sb - (size_t)o, "%s · ", lk_ws_tr(re_tools[re_tool]));   /* (2026-12-19: the tool by name; the pen is the normal case) */
      if (re_fpop && re_fpi >= 0 && re_fpi < re_m.nf) o += snprintf(sb + o, sizeof sb - (size_t)o, "%s", re_m.f[re_fpi].name[0] ? re_m.f[re_fpi].name : re_elname(re_m.f[re_fpi].fig));   /* (2026-12-19: an open window names what it edits) */
      else if (re_cat_sel == 5 && re_cat && re_item >= 0 && re_item < re_cat->ng) { const lkc_ground *g = &re_cat->gr[re_item]; const int c = re_cardof[re_item];
          o += snprintf(sb + o, sizeof sb - (size_t)o, "%s (%s", re_glabel(re_item), lk_ws_tr(re_cat->grn[g->group])); if (re_ccount[c] > 1) o += snprintf(sb + o, sizeof sb - (size_t)o, ", %d/%d", re_item - re_cfirst[c] + 1, re_ccount[c]); if (re_held & (1u << SDL_CONTROLLER_BUTTON_LEFTSTICK)) o += snprintf(sb + o, sizeof sb - (size_t)o, ", %s)", g->origin); else o += snprintf(sb + o, sizeof sb - (size_t)o, ")"); }   /* (2026-12-19: the source room only while L3 is held) */
      else if (re_cat_sel == 0 && re_item > 0 && re_items(0, re_item)) o += snprintf(sb + o, sizeof sb - (size_t)o, "%s: %s", lk_ws_tr("Wall"), re_elname(re_items(0, re_item)));
      else if (re_cat_sel == 0) { if (re_hsel == RE_HOLE) o += snprintf(sb + o, sizeof sb - (size_t)o, "%s", lk_ws_tr("Room eraser")); else o += snprintf(sb + o, sizeof sb - (size_t)o, "%s %d", lk_ws_tr("Floor height"), re_hsel); }
      else if (re_items(re_cat_sel, re_item)) o += snprintf(sb + o, sizeof sb - (size_t)o, "%s", re_elname(re_items(re_cat_sel, re_item)));
      if (re_cat_sel == 3) { char nb[64]; if (re_target_name(re_tsel, nb, sizeof nb)) { const char *p2 = nb; while (*p2 == ' ') p2++; o += snprintf(sb + o, sizeof sb - (size_t)o, " -> %s", p2); } }
      if (RE_FIG(re_cat_sel)) { int n = 0, mx = re_cat_sel == 6 ? 72 : re_cat_sel == 7 ? 12 : 0; for (int i = 0; i < re_m.nf; i++) { const int fi = re_cat ? lkr_figure_of(re_cat, re_m.f[i].fig) : -1; const int g = fi >= 0 ? re_cat->fig[fi].group : 0;   /* 2026-12-19 (user: the count of THIS kind, named as the category) */
            n += re_cat_sel == 6 ? (g == 1 ? (re_m.f[i].fight && re_m.f[i].count > 0 ? re_m.f[i].count : 1) : 0) : re_cat_sel == 7 ? g == 2 : re_cat_sel == 9 ? g == 5 : (g == 0 || g == 1) && !(g == 1 && re_m.f[i].fight); }
          if (mx) o += snprintf(sb + o, sizeof sb - (size_t)o, "  (%s %d / %d)", lk_ws_tr(re_cats[re_cat_sel]), n, mx); else o += snprintf(sb + o, sizeof sb - (size_t)o, "  (%s %d)", lk_ws_tr(re_cats[re_cat_sel]), n); }
      if (re_cat_sel == 12) o += snprintf(sb + o, sizeof sb - (size_t)o, "%s", re_m.name);
      if (re_cat_sel == 8) o += snprintf(sb + o, sizeof sb - (size_t)o, "  (%d / %d)", re_m.nt, RE_MAXT);   /* trigger areas (2026-12-18) */
      const int sx0 = X0 + 36; const int xe = ws_text(sx0 + 4, SY, sb, WS_GOLD, (RX0 - 4 - sx0) * 55 / 100);
      char cb[200]; int q = snprintf(cb, sizeof cb, "%s %d, %d  ·  ", lk_ws_tr("Cell"), re_cx, re_cy);
      if (re_cx < re_m.W && re_cy < re_m.H && re_m.h[re_cx][re_cy]) q += snprintf(cb + q, sizeof cb - (size_t)q, "%s %d", lk_ws_tr("Height here"), re_hlevel(re_m.h[re_cx][re_cy])); else q += snprintf(cb + q, sizeof cb - (size_t)q, "%s", lk_ws_tr("No room"));
      { int gi = re_m.gd[re_cx][re_cy] && re_cat ? lkr_ground(re_cat, re_gk[re_m.gd[re_cx][re_cy] - 1]) : -1; if (gi >= 0) q += snprintf(cb + q, sizeof cb - (size_t)q, "  ·  %s", re_glabel(gi)); }
      for (int i = 0; i < re_m.ne; i++) if (abs(re_cx - re_m.e[i].x) <= 1 && abs(re_cy - re_m.e[i].y) <= 1) { const char *tn = lk_ws_tr("back"); for (int f = 0; f < re_nfiles; f++) if (re_froom[f] == re_m.e[i].to) tn = re_fname[f]; q += snprintf(cb + q, sizeof cb - (size_t)q, "  ·  %s: %s", lk_ws_tr("Exit"), re_m.e[i].to == re_from_room ? lk_ws_tr("back") : tn); if (re_gone(re_m.e[i].to)) q += snprintf(cb + q, sizeof cb - (size_t)q, " (? %d)", re_m.e[i].to); break; }
      const int cwid = ws_tw(cb); ws_text(RX0 - 8 - cwid > xe + 10 ? RX0 - 8 - cwid : xe + 10, SY, cb, RE_TXT, RX0 - 8 - (xe + 10)); }
    /* middle: the room */
    const int cx0 = X0 + 36, cy0 = Y0 + 26, cx1 = RX0 - 4, cy1 = SY - 4;   /* (layout A: the full height down to the status line) */ re_pill(cx0, cy0, cx1 - cx0, cy1 - cy0, 0xFF101218u);
    re_cx0 = cx0 + 2; re_cy0 = cy0 + 2; re_cx1 = cx1 - 2; re_cy1 = cy1 - 2; const int cw = re_cx1 - re_cx0, ch = re_cy1 - re_cy0;
    re_follow(cw, ch);
    if (re_plan && re_m.W > 0) {   /* PLAN: flat cells */
        const int Z = 1 << re_z;
        for (int j = 0; j < ch; j++) for (int i = 0; i < cw; i++) { const double sx = re_vx + i * Z + .5, sy = re_vy + j * Z + .5, a = sx / 16.0, b = sy / 8.0, fx = (b + a) / 2, fy = (b - a) / 2;
            const int x = (int)floor(fx), y = (int)floor(fy); uint32_t c = 0xFF101218u;
            if (x >= 0 && y >= 0 && x < RE_N && y < RE_N && (x >= re_m.W || y >= re_m.H)) { const int ex = (int)((fx - x) * 32), ey = (int)((fy - y) * 32); if (ex < Z || ey < Z) c = 0xFF1E2028u; }   /* the invisible frame (up to 62 x 62): the floor pen paints there and the room grows */
            else if (x >= 0 && y >= 0 && x < re_m.W && y < re_m.H) { const int h = re_m.h[x][y], ex = (int)((fx - x) * 32), ey = (int)((fy - y) * 32);
                if (!h) c = ((x + y) & 1) ? 0xFF16161Cu : 0xFF1C1C24u;   /* a hole: dark checker */
                else { const int wk = re_wkind(x, y); c = wk ? re_wpat(wk, ex, ey) : re_hcol(h - re_m.g); }   /* one colour per height (the ground is in the View); water / lava: their wave pattern */
                const int wx = x + 1 < re_m.W ? re_m.h[x + 1][y] : -1, wy = y + 1 < re_m.H ? re_m.h[x][y + 1] : -1, vx = x > 0 ? re_m.h[x - 1][y] : -1, vy = y > 0 ? re_m.h[x][y - 1] : -1;
                if ((ex >= 30 && wx >= 0 && wx != h) || (ey >= 30 && wy >= 0 && wy != h) || (ex <= 1 && vx >= 0 && vx != h) || (ey <= 1 && vy >= 0 && vy != h)) c = 0xFFF0E6C8u;   /* a height step: a light line */
                else if (ex < Z || ey < Z) c = re_shade(c, 72); }   /* the grid (one logical pixel wide at every zoom) */
            ws_rect(re_cx0 + i, re_cy0 + j, 1, 1, c); }
        { int px, py; char nb[8];   /* numbers (floor height) and symbols */

          #define RE_SYM(X, Y) (re_cellpt((X), (Y), 0, &px, &py), px = (px - re_vx) / Z + re_cx0, py = (py + 8 - re_vy) / Z + re_cy0, px > re_cx0 - 12 && py > re_cy0 + 3 && px < re_cx1 + 12 && py < re_cy1 + 24)
          if (re_lay[1] && re_cat) for (int i = 0; i < re_m.np; i++) if (RE_SYM(re_m.p[i].x, re_m.p[i].y)) {   /* object: a small picture of the object itself (user 2026-12-12: trees, bushes and pillars must look different) */
              const lkc_elem *e = lkr_elem(re_cat, re_m.p[i].el); const int B = 24 / Z < 14 ? 14 : 24 / Z;   /* thumbnail box (logical px) */
              if (!e || !e->pix || e->w <= 0 || e->h <= 0) { ws_rect(px - 3, py - 3, 7, 7, 0xFF0C0E14u); ws_rect(px - 2, py - 2, 5, 5, 0xFF7CD070u); continue; }
              const double f = (double)(e->w > e->h ? e->w : e->h) / B; const int tw = (int)(e->w / f), th = (int)(e->h / f), x0 = px - tw / 2, y0 = py - th + 3;
              for (int yy = -1; yy <= th; yy++) for (int xx = -1; xx <= tw; xx++) {   /* a dark outline, then the picture */
                  int any = 0; for (int k = 0; k < 9 && !any; k++) { const int sx = (int)((xx + k % 3 - 1 + .5) * f), sy = (int)((yy + k / 3 - 1 + .5) * f); if (sx >= 0 && sy >= 0 && sx < e->w && sy < e->h && e->pix[sy * e->w + sx] != 0xFFFF) any = 1; }
                  const int sx = (int)((xx + .5) * f), sy = (int)((yy + .5) * f); const int in = xx >= 0 && yy >= 0 && xx < tw && yy < th && sx < e->w && sy < e->h && e->pix[sy * e->w + sx] != 0xFFFF;
                  if (x0 + xx < re_cx0 || y0 + yy < re_cy0 || x0 + xx >= re_cx1 || y0 + yy >= re_cy1) continue;   /* inside the canvas only */
                  if (in) ws_rect(x0 + xx, y0 + yy, 1, 1, re_rgb(e->pix[sy * e->w + sx])); else if (any) ws_rect(x0 + xx, y0 + yy, 1, 1, 0xFF0C0E14u); } }
          if (re_lay[2] && re_cat) for (int i = 0; i < re_m.nf; i++) if (RE_SYM(re_m.f[i].x, re_m.f[i].y)) { const int fi = lkr_figure_of(re_cat, re_m.f[i].fig), B = 24 / Z < 14 ? 14 : 24 / Z;   /* own figures: a small picture, facing as set */
              re_figdraw(fi, re_m.f[i].face, px, py + 2, B, B + 4, re_cx0, re_cy0, re_cx1, re_cy1); }
          if (re_lay[2] && re_cat) for (int i = 0; i < re_m.nt; i++) if (re_m.t[i].plate && RE_SYM(re_m.t[i].x0, re_m.t[i].y0)) { const int fi = lkr_figure_of(re_cat, re_m.t[i].plate == 2 ? "switch_square" : "switch_round"), B = 24 / Z < 14 ? 14 : 24 / Z;   /* floor switches (2026-12-18) */
              if (fi >= 0) re_figdraw(fi, 0, px, py + 2, B, B + 4, re_cx0, re_cy0, re_cx1, re_cy1); }
          for (int i = 0; i < re_m.nl; i++) if (RE_SYM(re_m.l[i].x, re_m.l[i].y) && px > re_cx0 + 5 && px < re_cx1 - 5 && py > re_cy0 + 6 && py < re_cy1 - 6) { ws_rect(px - 4, py - 6, 9, 13, 0xFF0C0E14u); ws_rect(px - 3, py - 5, 1, 11, WS_GOLD); ws_rect(px + 3, py - 5, 1, 11, WS_GOLD); for (int k = 0; k < 3; k++) ws_rect(px - 2, py - 3 + 3 * k, 5, 1, WS_GOLD); }   /* ladder: a small gold ladder */
          for (int i = 0; i < re_m.ns; i++) if (RE_SYM(re_m.s[i].x, re_m.s[i].y) && px > re_cx0 + 6 && px < re_cx1 - 6 && py < re_cy1 - 3) for (int k = 0; k < 5; k++) { ws_rect(px - k - 1, py - 3 + k, 2 * k + 3, 1, 0xFF0C0E14u); ws_rect(px - k, py - 3 + k, 2 * k + 1, 1, WS_GOLD); }   /* stairs: gold triangle */
          for (int i = 0; i < re_m.ne; i++) if (RE_SYM(re_m.e[i].x, re_m.e[i].y) && px > re_cx0 + 5 && px < re_cx1 - 5 && py < re_cy1 - 3) { ws_rect(px - 4, py - 2, 9, 5, 0xFF0C0E14u); ws_rect(px - 3, py - 1, 7, 3, 0xFF40D0F0u); }   /* exit: cyan bar */
          #undef RE_SYM
          { int seen[64], ns = 0; for (int y = 0; y < re_m.H; y++) for (int x = 0; x < re_m.W; x++) if (re_m.h[x][y]) { const int lv = re_m.h[x][y] - re_m.g; int k = 0; while (k < ns && seen[k] != lv) k++; if (k == ns && ns < 64) seen[ns++] = lv; }   /* legend: the heights in this room */
            for (int a = 0; a < ns; a++) for (int b = a + 1; b < ns; b++) if (seen[b] < seen[a]) { const int t2 = seen[a]; seen[a] = seen[b]; seen[b] = t2; }
            int lx = re_cx0 + 6; const int ly = re_cy1 - 20; int hw = 0, hl = 0, cww = 0;   /* water / lava chips first (2026-12-12), then 'Height' and the heights */
            for (int y = 0; y < re_m.H; y++) for (int x = 0; x < re_m.W; x++) if (re_m.h[x][y]) { const int k = re_wkind(x, y); hw |= k == 1; hl |= k == 2; }
            if (hw) cww += ws_tw(lk_ws_tr("Water")) + 14; if (hl) cww += ws_tw(lk_ws_tr("Lava")) + 14;
            const int lw = cww + ws_tw(lk_ws_tr("Height")) + 10 + ns * 30; if (lw < re_cx1 - re_cx0 - 12) { re_pill(lx - 3, ly - 3, lw + 2, 20, RE_PANEL);
              for (int k = 1; k <= 2; k++) if (k == 1 ? hw : hl) { const char *wl = lk_ws_tr(k == 1 ? "Water" : "Lava"); const int ww = ws_tw(wl) + 10;
                  for (int j = 0; j < 14; j++) for (int i = 0; i < ww; i++) ws_rect(lx + i, ly + j, 1, 1, re_wpat(k, i * 2, j * 2)); ws_rect(lx + 3, ly + 1, ww - 6, 12, k == 1 ? 0xFF1E5FB4u : 0xFFC8461Eu); ws_text(lx + 5, ly + 1, wl, 0xFFF0F0F0u, 0); lx += ww + 4; }
              ws_text(lx, ly + 1, lk_ws_tr("Height"), RE_DIM, 0); lx += ws_tw(lk_ws_tr("Height")) + 6;
              for (int a = 0; a < ns; a++) { snprintf(nb, sizeof nb, "%d", seen[a]); re_pill(lx, ly, 26, 14, re_hcol(seen[a])); ws_text(lx + 13 - ws_tw(nb) / 2, ly + 1, nb, re_hdark(re_hcol(seen[a])) ? 0xFF0C0E14u : 0xFFF0F0F0u, 0); if (seen[a] == re_hsel) re_frame(lx - 1, ly - 1, 28, 16, WS_GOLD); lx += 30; } } }
        } }
    else if (re_R) { const int ox = re_R->U0 - 1184, oy = re_R->V0 - 192;
        const int Z = 1 << re_z; for (int j = 0; j < ch; j++) for (int i = 0; i < cw; i++) { int px = re_vx + i * Z - ox, py = re_vy + j * Z - oy; uint32_t c = 0xFF101218u;
            if (px >= 0 && py >= 0 && px < re_R->W && py < re_R->H) { int k = py * re_R->W + px; if (!(re_R->pic[k] == 0 && re_R->z16[k] == -32768)) c = re_rgb(re_R->pic[k]); }
            if (!re_lay[0] && px >= 0 && py >= 0 && px < re_R->W && py < re_R->H && re_R->z16[py * re_R->W + px] != -32768) c = 0xFF1C1430u;
            ws_rect(re_cx0 + i, re_cy0 + j, 1, 1, c); }
        if (re_lay[2] && re_cat && (re_m.nf || re_m.nt)) {   /* own figures over the picture (they are live in the game, not in the composed picture): back to front, hidden behind scenery as in the game (z16 > 8 (x + y) - row + 4) */
            for (int q = 0; q < re_m.nt; q++) { const re_trig *T = &re_m.t[q]; const int fi = T->plate ? lkr_figure_of(re_cat, T->plate == 2 ? "switch_square" : "switch_round") : -1; if (fi < 0 || T->x0 >= re_m.W || T->y0 >= re_m.H) continue;   /* floor switches (2026-12-18): the brown (up) picture, before the figures */
                const int hh = re_m.h[T->x0][T->y0], K = 8 * (T->x0 + T->y0 + 1), fx = 16 * (T->x0 - T->y0), fy = 8 * (T->x0 + T->y0) + 8 - 16 * hh; const struct lkc_fig *G = &re_cat->fig[fi]; const int gw = G->pose[0].w, gh = G->pose[0].h;
                for (int v = 0; v < gh; v++) for (int u = 0; u < gw; u++) { const uint16_t c = G->pose[0].px[v * gw + u]; if (c == 0xFFFF) continue; const int ax = fx + G->pose[0].x0 + u, ay = fy + G->pose[0].y0 + v;
                    if ((ax - re_vx) % Z || (ay - re_vy) % Z) continue; const int i = (ax - re_vx) / Z, j = (ay - re_vy) / Z; if (ax < re_vx || ay < re_vy || i >= cw || j >= ch) continue;
                    const int pxi = ax - ox, pyi = ay - oy; if (pxi >= 0 && pyi >= 0 && pxi < re_R->W && pyi < re_R->H) { const int zs = re_R->z16[pyi * re_R->W + pxi]; if (zs != -32768 && zs > K - ay + 4) continue; }
                    ws_rect(re_cx0 + i, re_cy0 + j, 1, 1, (c & 0x1FF) ? re_rgb(c & 0x1FF) : 0xFF000000u); } }
            int ord[RE_MAXF]; for (int i = 0; i < re_m.nf; i++) ord[i] = i;
            for (int a = 0; a < re_m.nf; a++) for (int b = a + 1; b < re_m.nf; b++) if (re_m.f[ord[b]].x + re_m.f[ord[b]].y < re_m.f[ord[a]].x + re_m.f[ord[a]].y) { const int t2 = ord[a]; ord[a] = ord[b]; ord[b] = t2; }
            for (int q = 0; q < re_m.nf; q++) { const re_fig *F = &re_m.f[ord[q]]; const int fi = lkr_figure_of(re_cat, F->fig); if (fi < 0 || F->x >= re_m.W || F->y >= re_m.H) continue; const int pl = re_isplat(F), hh = pl && F->ph >= 0 ? F->ph : re_m.h[F->x][F->y], K = 8 * (F->x + F->y + 1);   /* (a platform: at its start height, 2026-12-19) */
                const int fx = 16 * (F->x - F->y), fy = 8 * (F->x + F->y) + 8 - 16 * hh; const struct lkc_fig *G = &re_cat->fig[fi]; const int r = F->face & 3, gw = G->pose[r].w, gh = G->pose[r].h;
                for (int v = 0; v < gh; v++) for (int u = 0; u < gw; u++) { const uint16_t c = G->pose[r].px[v * gw + u]; if (c == 0xFFFF) continue; const int ax = fx + G->pose[r].x0 + u, ay = fy + G->pose[r].y0 + v;
                    if ((ax - re_vx) % Z || (ay - re_vy) % Z) continue; const int i = (ax - re_vx) / Z, j = (ay - re_vy) / Z; if (ax < re_vx || ay < re_vy || i >= cw || j >= ch) continue;
                    const int pxi = ax - ox, pyi = ay - oy; if (!pl && pxi >= 0 && pyi >= 0 && pxi < re_R->W && pyi < re_R->H) { const int zs = re_R->z16[pyi * re_R->W + pxi]; if (zs != -32768 && zs > K - ay + 4) continue; }   /* (bug test 2026-12-19: not for a platform - it hovers; the test hid its far corner) */
                    ws_rect(re_cx0 + i, re_cy0 + j, 1, 1, (c & 0x1FF) ? re_rgb(c & 0x1FF) : 0xFF000000u); } } } }
    if (re_lay[3] && !re_plan) for (int yy = 0; yy < re_m.H; yy++) for (int xx = 0; xx < re_m.W; xx++) if (re_m.h[xx][yy] && !re_hidden(xx, yy)) re_diamond(xx, yy, 0xFFFFFFFFu, 60, 0, re_cx0, re_cy0, re_cx1, re_cy1);
    for (int i = 0; i < re_m.nt; i++) { const re_trig *T = &re_m.t[i]; const int on = re_cat_sel == 8, sel = on && i == re_selt; if (T->plate && !on && !(re_cat_sel == 6 && (T->acts & 1))) continue;   /* (floor switches: their picture; the cell only in 'Triggers' - and in Enemies when it starts the fight) */   /* trigger areas (2026-12-18): amber in 'Triggers' (the chosen one brighter), a faint outline in the other tabs */
        const int fw = re_cat_sel == 6 && (T->acts & 1); re_tdraw(T->x0, T->y0, T->x1, T->y1, sel ? 0xFFFFD060u : fw ? 0xFFFF5040u : 0xFFF0A020u, on || fw ? (sel ? 255 : 210) : 110, on ? (sel ? 120 : 70) : fw ? 60 : 0, re_cx0, re_cy0, re_cx1, re_cy1); }   /* (2026-12-19: in Enemies the areas that start the fight in red) */
    if (re_rect && re_cat_sel == 8) re_tdraw(re_rx, re_ry, re_cx, re_cy, 0xFFFFD060u, 255, 90, re_cx0, re_cy0, re_cx1, re_cy1);   /* a new trigger area being drawn */
    else if (re_rect && re_cat_sel == 12) ;   /* (rs_marks draws it) */
    else if (re_rect && re_cat_sel == 10) { char sz[32]; re_tdraw(re_rx, re_ry, re_cx, re_cy, 0xFFFFD060u, 255, 90, re_cx0, re_cy0, re_cx1, re_cy1); snprintf(sz, sizeof sz, "%d x %d", abs(re_rx - re_cx) + 1, abs(re_ry - re_cy) + 1); re_pill(re_cx0 + 4, re_cy1 - 20, ws_tw(sz) + 12, 16, RE_PANEL); ws_text(re_cx0 + 10, re_cy1 - 18, sz, WS_GOLD, 0); }   /* a new house being drawn */
    else if (re_rect) { for (int yy = (re_ry < re_cy ? re_ry : re_cy); yy <= (re_ry > re_cy ? re_ry : re_cy); yy++) for (int xx = (re_rx < re_cx ? re_rx : re_cx); xx <= (re_rx > re_cx ? re_rx : re_cx); xx++) re_diamond(xx, yy, WS_GOLD, 140, 40, re_cx0, re_cy0, re_cx1, re_cy1); }
    if (re_cat_sel == 1 && re_tool == 0 && !re_plan && re_items(1, re_item)) { const lkc_elem *e = lkr_elem(re_cat, re_items(1, re_item)); if (e) { int h = re_m.h[re_cx][re_cy], shx = 16 * (re_cx - re_cy), shy = 8 * (re_cx + re_cy) - 16 * h;   /* ghost of the element at the cursor */
            const int Z = 1 << re_z; for (int j = 0; j < e->h; j += Z) for (int i = 0; i < e->w; i += Z) { uint16_t c = e->pix[j * e->w + i]; if (c == 0xFFFF) continue; int X = (int)floor((double)(e->rx + i + shx - re_vx) / Z) + re_cx0, Y = (int)floor((double)(e->ry + j + shy - re_vy) / Z) + re_cy0; if (X >= re_cx0 && Y >= re_cy0 && X < re_cx1 && Y < re_cy1) re_blend(X, Y, re_rgb(c), 150); } } }
    if (re_cat_sel == 3) for (int i = 0; i < re_m.ne; i++) { const re_exit *q = &re_m.e[i]; if (i == re_selx) continue; for (int k = 0; k < q->width; k++) { const int ex = q->x + ((q->dir == 0 || q->dir == 2) ? k : 0), ey = q->y + ((q->dir == 1 || q->dir == 3) ? k : 0); if (ex < re_m.W && ey < re_m.H) re_diamond(ex, ey, q->key ? WS_GOLD : q->lock ? 0xFFFF5040u : 0xFF40D0F0u, 160, (q->lock || q->key) ? 70 : 40, re_cx0, re_cy0, re_cx1, re_cy1); } }   /* all exits in 'Exits' (an exit without a look is invisible otherwise); red = an iron gate in fights (2026-12-19) */
    if (re_cat_sel == 6 || re_cat_sel == 8) for (int i = 0; i < re_m.ne; i++) { const re_exit *q = &re_m.e[i]; if (!q->lock) continue; for (int k = 0; k < q->width; k++) { const int ex = q->x + ((q->dir == 0 || q->dir == 2) ? k : 0), ey = q->y + ((q->dir == 1 || q->dir == 3) ? k : 0); if (ex < re_m.W && ey < re_m.H) re_diamond(ex, ey, 0xFFFF5040u, 200, 70, re_cx0, re_cy0, re_cx1, re_cy1); } }   /* enemies / triggers: the exits a fight shuts, red (2026-12-19, user) */
    if (re_cat_sel == 3 && re_selx >= 0 && re_selx < re_m.ne) { const re_exit *q = &re_m.e[re_selx]; for (int k = 0; k < q->width; k++) { const int ex = q->x + ((q->dir == 0 || q->dir == 2) ? k : 0), ey = q->y + ((q->dir == 1 || q->dir == 3) ? k : 0); if (ex < re_m.W && ey < re_m.H) re_diamond(ex, ey, 0xFF40D0F0u, 255, 110, re_cx0, re_cy0, re_cx1, re_cy1); } }   /* the chosen exit: cyan */
    if (re_cat_sel == 9 || re_ppop || re_padd >= 0) for (int i = 0; i < re_m.nf; i++) { const re_fig *P = &re_m.f[i]; if (!re_isplat(P)) continue;   /* platforms: start cyan, waypoints gold (the chosen platform brighter), 2026-12-19 */
        const int on = i == re_ppi || i == re_padd; re_diamond(P->x, P->y, 0xFF40D0F0u, on ? 255 : 150, on ? 90 : 40, re_cx0, re_cy0, re_cx1, re_cy1);
        for (int k = 0; k < P->np; k++) if (P->pt[k][0] < re_m.W && P->pt[k][1] < re_m.H) re_diamond(P->pt[k][0], P->pt[k][1], WS_GOLD, on ? 255 : 140, on ? 80 : 30, re_cx0, re_cy0, re_cx1, re_cy1); }
    if (re_plan && re_m.has_start && re_m.sx >= 0 && re_m.sy >= 0 && re_m.sx < re_m.W && re_m.sy < re_m.H)
        re_diamond(re_m.sx, re_m.sy, WS_GREEN, 255, 150, re_cx0, re_cy0, re_cx1, re_cy1);
    if (re_cat_sel == 12) rs_marks();
    re_diamond(re_cx, re_cy, WS_GOLD, 255, 60, re_cx0, re_cy0, re_cx1, re_cy1);
    if (re_plan && re_cat_sel == 1 && re_tool == 0 && re_cat && re_items(1, re_item)) {   /* Plan: the chosen object see-through at the cursor before it is set (as the View's ghost; user 2026-12-12) */
        const lkc_elem *e = lkr_elem(re_cat, re_items(1, re_item)); const int Z = 1 << re_z, B = 24 / Z < 14 ? 14 : 24 / Z; int px, py;
        re_cellpt(re_cx, re_cy, 0, &px, &py); px = (px - re_vx) / Z + re_cx0; py = (py + 8 - re_vy) / Z + re_cy0;
        if (e && e->pix && e->w > 0 && e->h > 0) { const double f = (double)(e->w > e->h ? e->w : e->h) / B; const int tw = (int)(e->w / f), th = (int)(e->h / f), x0 = px - tw / 2, y0 = py - th + 3;
            for (int yy = 0; yy < th; yy++) for (int xx = 0; xx < tw; xx++) { const int sx = (int)((xx + .5) * f), sy = (int)((yy + .5) * f);
                if (sx < e->w && sy < e->h && e->pix[sy * e->w + sx] != 0xFFFF && x0 + xx >= re_cx0 && y0 + yy >= re_cy0 && x0 + xx < re_cx1 && y0 + yy < re_cy1) re_blend(x0 + xx, y0 + yy, re_rgb(e->pix[sy * e->w + sx]), 160); } } }
    { const char *t1 = lk_ws_tr("Plan"), *t2 = lk_ws_tr("View"); const int w1 = ws_tw(t1) + 12, w2 = ws_tw(t2) + 12, bx = re_cx1 - w1 - w2 - 8, by = re_cy0 + 4;   /* Plan / View switch (mock-up C) */
      re_pill(bx - 2, by - 2, w1 + w2 + 4, 18, RE_PANEL); re_pill(re_plan ? bx : bx + w1, by, re_plan ? w1 : w2, 14, WS_GOLD);
      ws_text(bx + 6, by + 1, t1, re_plan ? RE_INK : RE_TXT, 0); ws_text(bx + w1 + 6, by + 1, t2, re_plan ? RE_TXT : RE_INK, 0); ws_hit(bx - 2, by - 2, bx + w1 + w2 + 2, by + 16, WSH_RE, REH_LAY * 1000 + 4, NULL); }
    if (re_focus == 0) re_frame(cx0 - 1, cy0 - 1, cx1 - cx0 + 2, cy1 - cy0 + 2, RE_LINE);
    if (re_fightwait() && !(re_tpop || re_fpop || re_xpop || re_tnpop || re_setw || re_focus == 3)) { const char *ft = lk_ws_trk(re_cat_sel == 6 ? "Enemies wait: they come when {hero} steps on a red 'Start fight' area." : "Enemies wait for a 'Start fight' area (see Enemies)."); const int tw = ws_tw(ft), mw = re_cx1 - re_cx0 - 12;   /* (2026-12-19, user: show that a switch / area makes the enemies come) */
        re_pill(re_cx0 + 4, re_cy1 - 20, (tw < mw ? tw : mw) + 12, 16, 0xE0402020u); ws_text(re_cx0 + 10, re_cy1 - 18, ft, 0xFFFFC0A0u, mw); }
    if (re_unsaved || rs_unsaved) re_say("Could not save!", WS_RED);
    if (re_msg[0] && !(re_tpop || re_fpop || re_ppop || re_xpop || re_tnpop || re_setw || re_focus == 3)) { const int mw = re_cx1 - (ws_tw(lk_ws_tr("Plan")) + ws_tw(lk_ws_tr("View")) + 24) - 14 - re_cx0;   /* bug test 2026-12-12: the message stays left of the Plan / View switch (it covered it) */
        const int tw = ws_tw(re_msg), two = tw > mw - 8;   /* a long message wraps (2026-12-09: it was cut off and the user missed the hint) */
        const int nl = two ? (tw / (mw - 24) + 1 > 3 ? 3 : tw / (mw - 24) + 1) : 1;
        re_pill(re_cx0 + 2, re_cy0 + 2, (two ? mw - 8 : tw) + 8, 14 * nl + 1, RE_PANEL); ws_wrap(re_cx0 + 6, re_cy0 + 3, mw - 12, nl, re_msg, re_msgc); }
    if (!re_rooms && re_focus != 2) re_actions = 0;
    /* room list (top bar 'Rooms' or the pad's area 3) */
    if ((re_rooms || re_focus == 2) && !re_setw && re_focus != 3) { const int px = re_cx0 + 4, py = re_cy0 + 4, pw = 240 < cw - 8 ? 240 : cw - 8; int yy = py + 6;
        re_lrows = (ch - 8 - 6 - 16 - 22) / 13;   /* (2026-12-18: the room's settings moved into their own window) */   /* (- 16: the Music row, 2026-12-18) */   /* (- 32: the two Test Nigel lines, 2026-12-18) */ if (re_lrows < 3) re_lrows = 3;
        const int rows = re_lrows, ph = 6 + 16 + rows * 13 + 22;   /* (+32: Test Nigel, two lines, 2026-12-18) */   /* (+16: the folder row) */ re_ox0 = px; re_oy0 = py; re_ox1 = px + pw; re_oy1 = py + ph;
        re_pill(px, py, pw, ph, RE_PANEL); re_frame(px, py, pw, ph, RE_LINE); const int xt = ws_text(px + 8, yy, lk_ws_tr("Rooms"), RE_DIM, 0);
        if (re_startroom == -2) re_start_read();
        { const char *add = lk_ws_tr("New room ...");
          const int ax = xt + 8, aw = ws_tw(add) + 12;
          re_pill(ax, yy - 2, aw, 15, RE_CARD);
          ws_text(ax + 6, yy, add, WS_GREEN, 0);
          ws_hit(ax, yy - 2, ax + aw, yy + 12, WSH_RE, REH_NEW * 1000, NULL);
          if (re_focus == 2 && re_lsel == re_nrow) re_frame(ax, yy - 2, aw, 15, WS_GOLD); }
        if (re_nrow > rows) { snprintf(t, sizeof t, "%d/%d", re_ftop + 1, re_nrow); ws_text(px + pw - 8 - ws_tw(t), yy, t, RE_DIM, 0); } yy += 16; re_ly0 = yy;
        if (re_ftop > re_nrow - rows) re_ftop = re_nrow - rows; if (re_ftop < 0) re_ftop = 0;
        for (int r = re_ftop; r < re_nrow && r < re_ftop + rows; r++) { const int k = re_rowk[r];
            if (k < 0) { const int fk = -k - 1; int cnt = 0; for (int q = 0; q < re_nfiles; q++) cnt += !strcmp(re_ffold[q], re_foldn[fk]);   /* a folder row: + closed, - open */
                snprintf(t, sizeof t, "%s  %s  (%d)", re_fopen[fk] ? "-" : "+", re_foldn[fk], cnt); if (re_focus == 2 && re_lsel == r) re_frame(px + 4, yy - 1, pw - 8, 13, WS_GOLD);
                { const char *rn = lk_ws_tr("Rename"); const int xr = px + pw - 26 - ws_tw(rn), ty = re_typing == 6 && re_renfold == fk;   /* rename / delete (2026-12-13) */
                  if (ty) { re_pill(px + 6, yy - 1, pw - 12, 13, RE_LINE); const int xe = ws_text(px + 10, yy, re_tbuf, WS_GOLD, pw - 20); if ((SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, yy, 1, 11, WS_GOLD); yy += 13; continue; }
                  ws_text(px + 8, yy, t, WS_GOLD, xr - px - 14); ws_hit(px + 4, yy - 1, xr - 6, yy + 11, WSH_RE, REH_FOLD * 1000 + fk, NULL);
                  ws_text(xr, yy, rn, RE_DIM, 0); ws_hit(xr - 3, yy - 1, xr + ws_tw(rn) + 3, yy + 11, WSH_RE, REH_FREN * 1000 + fk, NULL);
                  ws_text(px + pw - 16, yy, "x", 0xFFE08080u, 0); ws_hit(px + pw - 20, yy - 1, px + pw - 4, yy + 11, WSH_RE, REH_FDELF * 1000 + fk, NULL); }
                yy += 13; continue; }
            const int i = k, ind = re_ffold[i][0] ? 14 : 0, on = re_have && re_froom[i] == re_m.room; if (re_froom[i] < 0) snprintf(t, sizeof t, "?  %s", re_fname[i]); else snprintf(t, sizeof t, "%d  %s%s%s", re_froom[i], re_fname[i], re_froom[i] == re_startroom ? "  · " : "", re_froom[i] == re_startroom ? lk_ws_tr("Start") : "");
            if (on) re_pill(px + 4 + ind, yy - 1, pw - 8 - ind, 13, RE_LINE); if (re_focus == 2 && re_lsel == r) re_frame(px + 4 + ind, yy - 1, pw - 8 - ind, 13, WS_GOLD);
            const char *cp = lk_ws_tr("Actions");
            const int xc = px + pw - 14 - ws_tw(cp);
            ws_text(px + 8 + ind, yy, t, on ? WS_GOLD : RE_TXT, (on ? xc - 8 : px + pw - 8) - (px + 8 + ind));
            ws_hit(px + 4, yy - 1, on ? xc - 6 : px + pw - 4, yy + 11, WSH_RE, REH_FILE * 1000 + i, NULL);
            if (on) {
                ws_text(xc, yy, cp, RE_TXT, 0);
                ws_hit(xc - 5, yy - 1, px + pw - 4, yy + 11, WSH_RE, REH_ACTIONS * 1000, NULL);
            }
            yy += 13; }
        re_ly1 = yy; yy = re_ly0 + rows * 13 + 6;
        { int xn = px - 4;
          { const int ty = re_typing == 5, x0 = xn + 12; const char *nf = ty ? re_tbuf : lk_ws_tr("New folder ...");   /* 2026-12-13 (user): folders made by hand, also empty */
            const int xf = ws_text(x0, yy, nf, ty ? WS_GOLD : WS_GREEN, px + pw - 8 - x0); if (ty && (SDL_GetTicks() / 400) % 2) ws_rect(xf + 1, yy, 1, 11, WS_GOLD);
            ws_hit(x0 - 4, yy - 1, xf + 4, yy + 11, WSH_RE, REH_FSET * 1000 + 3, NULL); if (re_focus == 2 && re_lsel == re_nrow + 1) re_frame(x0 - 4, yy - 2, xf - x0 + 8, 14, WS_GOLD); xn = xf; }
          if (lk_or_testing()) { const char *et = lk_ws_tr("End test"); const int xe = px + pw - 8 - ws_tw(et); if (xe > xn + 6) { ws_text(xe, yy, et, WS_GOLD, 0); ws_hit(xe - 4, yy - 1, px + pw - 4, yy + 11, WSH_RE, REH_END * 1000, NULL); if (re_focus == 2 && re_lsel > re_nrow + 1) re_frame(xe - 4, yy - 2, px + pw - xe, 14, WS_GOLD); } } } }
    if (re_actions) {
        const int ax = re_ox0 + 8, ay = re_oy0 + 19, aw = re_ox1 - re_ox0 - 16;
        const int arm = re_rdelarm == re_m.room && SDL_GetTicks() < re_rdelt;
        const char *names[] = { "Copy", re_startroom == re_m.room ? "Unset start room" : "Make start room", arm ? "Confirm deletion" : "Delete room", "Back" };
        const int ids[] = { REH_RCOPY, REH_START, REH_RDEL, REH_ACTIONS };
        re_pill(ax, ay, aw, 108, RE_PANEL); re_frame(ax, ay, aw, 108, RE_DIM);
        ws_text(ax + 9, ay + 6, re_m.name, WS_GOLD, aw - 18);
        for (int i = 0; i < 4; i++) {
            const int ry = ay + 23 + i * 21;
            re_pill(ax + 6, ry, aw - 12, 17, i == 2 ? 0xFF6A2A30u : RE_CARD);
            if (i == re_action_row) re_frame(ax + 5, ry - 1, aw - 10, 19, WS_GOLD);
            ws_text(ax + 12, ry + 2, lk_ws_tr(names[i]), RE_TXT, aw - 24);
            ws_hit(ax + 6, ry, ax + aw - 6, ry + 16, WSH_RE, ids[i] * 1000, NULL);
        }
    }
    if ((re_setw || re_focus == 3) && !re_tnpop) {   /* ROOM SETTINGS (2026-12-18, user: 'one line per setting, value on the right'): label left, < value > right, the help of the chosen line at the bottom */
        static const char *const L[10] = { "Width", "Length", "Folder", "Light", "Light shafts", "Music", "Test %s", "Name", "Room below", "Room above" };
        const int pw = 320 < cw - 16 ? 320 : cw - 16, RH = 19, ph = 30 + 10 * RH + 34 + 22, px = re_cx0 + (cw - pw) / 2, py = re_cy0 + 12; int yy = py + 8; char vb[128], hd[96];
        if (re_szsel < 0 || re_szsel > 9) re_szsel = 2;
        re_ox0 = px; re_oy0 = py; re_ox1 = px + pw; re_oy1 = py + ph; re_pill(px, py, pw, ph, RE_PANEL); re_frame(px, py, pw, ph, RE_LINE);
        snprintf(hd, sizeof hd, "%s", lk_ws_tr("Room settings")); ws_text(px + 10, yy, hd, WS_GOLD, pw - 80);
        snprintf(hd, sizeof hd, "%d  %s", re_m.room, re_m.name); ws_text(px + 10, yy + 11, hd, RE_DIM, pw - 20); yy = py + 30;
        if (!re_tn_read) re_tn_load();
        for (int vi = 0; vi < 10; vi++) { const int r = re_svo[vi]; static const char *const TN[3] = { "Start values", "Own values", "Test save" }; const int sel = re_szsel == r, off = r == 4 && !re_m.indoor;
            const int vx0 = px + pw / 2 - 10, vx1 = px + pw - 8, a0 = 20 + 3 * r;   /* hit args: FSET / SIZE / TN per row below */
            ws_rect(px + 1, yy, pw - 2, 1, RE_LINE); if (sel) { ws_rect(px + 1, yy + 1, pw - 2, RH - 1, RE_CARD); ws_rect(px + 1, yy + 1, 2, RH - 1, WS_GOLD); }
            if (r == 6) ws_text(px + 10, yy + 4, re_fmt1(L[6], re_hero()), off ? RE_LINE : RE_DIM, vx0 - px - 14); else ws_text(px + 10, yy + 4, lk_ws_tr(L[r]), off ? RE_LINE : RE_DIM, vx0 - px - 14);
            switch (r) { case 0: snprintf(vb, sizeof vb, "%d", re_m.W); break; case 1: snprintf(vb, sizeof vb, "%d", re_m.H); break;
              case 2: snprintf(vb, sizeof vb, "%s", re_typing == 4 ? re_tbuf : re_m.folder[0] ? re_m.folder : lk_ws_tr("(no folder)")); break;
              case 3: snprintf(vb, sizeof vb, "%s", lk_ws_tr(re_m.indoor ? "Indoors" : "Outdoors")); break; case 4: snprintf(vb, sizeof vb, "%s", lk_ws_tr(re_m.indoor && re_m.shafts ? "On" : "Off")); break;
              case 5: snprintf(vb, sizeof vb, "%s", re_mus_label(re_mus_cur())); break;
              case 9: if (re_m.above < 0) snprintf(vb, sizeof vb, "%s", lk_ws_tr("None")); else { const char *nm = ""; for (int q = 0; q < re_nfiles; q++) if (re_froom[q] == re_m.above) nm = re_fname[q]; snprintf(vb, sizeof vb, "%d  %s", re_m.above, nm); } break;
              case 8: if (re_m.below < 0) snprintf(vb, sizeof vb, "%s", lk_ws_tr("None")); else { const char *nm = ""; for (int q = 0; q < re_nfiles; q++) if (re_froom[q] == re_m.below) nm = re_fname[q]; snprintf(vb, sizeof vb, "%d  %s", re_m.below, nm); } break; case 7: snprintf(vb, sizeof vb, "%s", re_typing == 1 ? re_tbuf : re_m.name); break; default: snprintf(vb, sizeof vb, "%s", lk_ws_tr(TN[re_tn.mode < 0 || re_tn.mode > 2 ? 0 : re_tn.mode])); }
            { const int tw = ws_tw(vb), mw = vx1 - vx0 - 24, tx = vx0 + 12 + (tw < mw ? (mw - tw) / 2 : 0); const uint32_t ac = sel ? WS_GOLD : RE_DIM;
              if (r != 7) { re_tri(vx0, yy + 6, -1, off ? RE_LINE : ac); re_tri(vx1 - 4, yy + 6, 1, off ? RE_LINE : ac); } ws_text(tx, yy + 4, vb, off ? RE_LINE : RE_TXT, mw); (void)a0;
              int dl, ir, mid = -1; switch (r) { case 0: dl = REH_SIZE * 1000 + 0; ir = REH_SIZE * 1000 + 1; break; case 1: dl = REH_SIZE * 1000 + 2; ir = REH_SIZE * 1000 + 3; break;
                case 2: dl = REH_FSET * 1000 + 0; ir = REH_FSET * 1000 + 1; mid = REH_FSET * 1000 + 2; break; case 3: dl = REH_FSET * 1000 + 4 + !re_m.indoor; ir = dl; break;
                case 4: dl = REH_FSET * 1000 + 6 + !re_m.shafts; ir = dl; break; case 5: dl = REH_FSET * 1000 + 8; ir = REH_FSET * 1000 + 9; mid = REH_FSET * 1000 + 10; break;
                case 7: dl = ir = mid = REH_NAME * 1000; break;
                case 8: dl = REH_FSET * 1000 + 11; ir = REH_FSET * 1000 + 12; break;
                case 9: dl = REH_FSET * 1000 + 13; ir = REH_FSET * 1000 + 14; break;
                default: dl = REH_TN * 1000 + 900 + (re_tn.mode + 2) % 3; ir = REH_TN * 1000 + 900 + (re_tn.mode + 1) % 3; mid = re_tn.mode == 1 ? REH_TN * 1000 + 903 : -1; }
              const int third = (vx1 - vx0) / 3; ws_hit(vx0 - 4, yy + 1, vx0 + third, yy + RH - 1, WSH_RE, dl, NULL); ws_hit(vx1 - third, yy + 1, vx1 + 4, yy + RH - 1, WSH_RE, ir, NULL);
              if (mid >= 0) ws_hit(vx0 + third, yy + 1, vx1 - third, yy + RH - 1, WSH_RE, mid, NULL);
              ws_hit(px + 1, yy + 1, vx0 - 6, yy + RH - 1, WSH_RE, REH_ROOMS * 1000 + 10 + r, NULL); }
            if (r == 5) re_mddy = yy + RH, re_mddx = px + 6, re_mddw = pw - 12;
            yy += RH; }
        ws_rect(px + 1, yy, pw - 2, 1, RE_LINE);
        { static const char *const H[10] = { "Room width in cells.", "Room length in cells.", "The room list groups rooms by folder. A: type a new one.", "Outdoors: sun, day and night, clouds. Indoors: soft light from above.",
            "Beams of light from above (indoor rooms only).", "Starts when {hero} enters the room. None: the music before keeps playing.", "For every test game, all rooms.", "The room's name in the room list. A: type it.", "Where a fall into a pit leads (a hole under a platform's path). None: back on the last firm cell, one heart less.", "Where a ladder or a rising platform leads up to: climbing or riding above the highest floor of this room." };   /* (bug test 2026-12-19: H[7] held 8 texts, the Name help was cut off) */
          const int hr = re_szsel >= 0 && re_szsel < 10 ? re_szsel : 5; ws_wrap(px + 10, yy + 4, pw - 20, 2, lk_ws_tr(H[hr]), RE_DIM); }
        { const char *dn = lk_ws_tr("Done"); const int w = ws_tw(dn) + 14, by = py + ph - 20; re_pill(px + pw - 6 - w, by, w, 15, RE_CARD); ws_text(px + pw - 6 - w + 7, by + 1, dn, RE_TXT, 0); ws_hit(px + pw - 6 - w, by, px + pw - 6, by + 15, WSH_RE, REH_ROOMS * 1000 + 2, NULL); }   /* (2026-12-19: Done at the bottom, as in every window) */
        if (re_mdd) { const int n = re_mus_n(), room = (re_cy1 - re_cy0 - 12) / 13 - 1; int nv = n < 14 ? n : 14; if (nv > room) nv = room; const int h = nv * 13 + 6; if (re_mddy + h > re_cy1 - 4) re_mddy = re_cy1 - 4 - h; if (re_mddy < re_cy0 + 2) re_mddy = re_cy0 + 2;   /* the music list under its line: up / down listen, A take, B close */
          if (re_mdsel < re_mdtop) re_mdtop = re_mdsel; if (re_mdsel >= re_mdtop + nv) re_mdtop = re_mdsel - nv + 1; if (re_mdtop > n - nv) re_mdtop = n - nv; if (re_mdtop < 0) re_mdtop = 0;
          int y = re_mddy; re_pill(re_mddx, y, re_mddw, h, RE_CARD); re_frame(re_mddx, y, re_mddw, h, WS_GOLD); y += 3; const int cur = re_mus_cur();
          for (int k = re_mdtop; k < re_mdtop + nv; k++) { int num; const char *sg; const int t = re_mus_at(k, &num, &sg);
            if (k == re_mdsel) re_pill(re_mddx + 2, y - 1, re_mddw - 4, 13, RE_LINE);
            ws_text(re_mddx + 8, y, re_mus_label(k), k == cur ? WS_GOLD : t == 0 ? RE_DIM : RE_TXT, re_mddw - 70);
            { const char *src = lk_ws_tr(t == 1 ? "Game" : t == 2 ? "Own song" : ""); if (*src) ws_text(re_mddx + re_mddw - 8 - ws_tw(src), y, src, RE_DIM, 0); }
            if (k == re_mdsel && t) ws_text(re_mddx + re_mddw - 22 - ws_tw(lk_ws_tr(t == 1 ? "Game" : "Own song")) - 6, y, ">", WS_GOLD, 0);
            ws_hit(re_mddx, y - 1, re_mddx + re_mddw, y + 12, WSH_RE, REH_FSET * 1000 + 20 + k - re_mdtop, NULL); y += 13; } } }
    if (re_tnpop) {   /* the TEST NIGEL window (2026-12-18; line style 2026-12-19): hearts, sword / armour / boots / ring, gold, 8 items; < value > per line (click left / right third), Done */
        const int nr = 6 + RE_TNI, RH = 16, pw = 320 < cw - 16 ? 320 : cw - 16, px = re_cx0 + (cw - pw) / 2, py = re_cy0 + 8, ph = 30 + nr * RH + 30; int yy = py + 8; char nb[96], vb[96];
        re_ox0 = px; re_oy0 = py; re_ox1 = px + pw; re_oy1 = py + ph; re_pill(px, py, pw, ph, RE_PANEL); re_frame(px, py, pw, ph, RE_LINE);
        ws_text(px + 10, yy, re_fmt1("Test %s", re_hero()), WS_GOLD, pw - 20); ws_text(px + 10, yy + 11, lk_ws_tr("Own values (all rooms)"), RE_DIM, pw - 20); yy = py + 30;
        for (int r = 0; r < nr; r++) { static const char *const L[6] = { "Hearts", "Sword", "Armour", "Boots", "Ring", "Gold" };
            if (r < 6) snprintf(nb, sizeof nb, "%s", lk_ws_tr(L[r])); else re_itemname(re_tn_iid[r - 6], nb, sizeof nb);
            if (r == 0) snprintf(vb, sizeof vb, "%d", re_tn.hearts); else if (r <= 4) { if (re_tn.eq[r - 1]) re_itemname(re_tn.eq[r - 1], vb, sizeof vb); else snprintf(vb, sizeof vb, "%s", lk_ws_tr("None")); }
            else if (r == 5) snprintf(vb, sizeof vb, "%d", re_tn.gold); else snprintf(vb, sizeof vb, "%d", re_tn.it[r - 6]);
            re_srow(px, yy - 2, pw, RH, nb, vb, re_tnrow == r, 0, REH_TN * 1000 + 2 * r, REH_TN * 1000 + 2 * r + 1, -1, -1, RE_TXT); yy += RH; }
        ws_rect(px + 1, yy - 2, pw - 2, 1, RE_LINE);
        { const char *ok = lk_ws_tr("Done"); const int w2 = ws_tw(ok) + 14; yy = py + ph - 20; re_pill(px + pw - 6 - w2, yy, w2, 15, re_tnrow == nr ? RE_LINE : RE_CARD); ws_text(px + pw - 6 - w2 + 7, yy + 1, ok, RE_TXT, 0); if (re_tnrow == nr) re_frame(px + pw - 8 - w2, yy - 2, w2 + 4, 19, WS_GOLD);
          ws_hit(px + pw - 6 - w2, yy, px + pw - 6, yy + 15, WSH_RE, REH_TN * 1000 + 800, NULL); } }
    if (re_xpop && re_selx >= 0 && re_selx < re_m.ne) {   /* the exit window (redone 2026-12-19 in the line style): the targets in a list (pad: up / down, A = take), then Locked / Open only while as lines, help, Delete exit, Done */
        static const char *const D[5] = { "NE", "SE", "SW", "NW", "door" }; re_exit *q = &re_m.e[re_selx]; char nb[96]; const int RH = 19;
        const int pw = 320 < cw - 16 ? 320 : cw - 16, px = re_cx0 + (cw - pw) / 2, py = re_cy0 + 8; int n = 0; while (n < 200 && re_target_name(n, nb, sizeof nb)) n++;
        int rows = (ch - 16 - 30 - 18 - 3 * RH - 42 - 24 - 8) / 13; if (rows < 3) rows = 3; if (rows > n) rows = n; if (rows > 10) rows = 10; if (re_tsel < re_xtop) re_xtop = re_tsel; if (re_tsel >= re_xtop + rows) re_xtop = re_tsel - rows + 1; if (re_xtop > n - rows) re_xtop = n - rows; if (re_xtop < 0) re_xtop = 0;
        const int ph = 34 + 14 + rows * 13 + 8 + (re_m.e[re_selx].hd ? 0 : re_m.e[re_selx].key ? 2 : 3) * RH + 4 + 42 + 24; int yy = py + 8; re_ox0 = px;   /* (2026-12-20: a key door has no 'Open only while' row: the key opens it) */
        re_oy0 = py; re_ox1 = px + pw; re_oy1 = py + ph;
        re_pill(px, py, pw, ph, RE_PANEL); re_frame(px, py, pw, ph, RE_LINE);
        snprintf(nb, sizeof nb, "%s %d · %s", lk_ws_tr("Exit"), re_selx + 1, D[q->dir >= 0 && q->dir < 5 ? q->dir : 4]); ws_text(px + 10, yy, nb, WS_GOLD, pw - 20);
        snprintf(nb, sizeof nb, "%s %d,%d", lk_ws_tr("Cell"), q->x, q->y); ws_text(px + 10, yy + 11, nb, RE_DIM, pw - 20); yy = py + 30;
        yy += 4; if (re_gone(q->to)) { snprintf(nb, sizeof nb, "%s %d", lk_ws_tr("This room does not exist any more:"), q->to); ws_text(px + 10, yy, nb, 0xFFFF7050u, pw - 20); } else ws_text(px + 10, yy, lk_ws_tr("Leads to"), RE_DIM, pw - 20); yy += 14;
        re_pill(px + 6, yy - 2, pw - 12, rows * 13 + 4, 0xFF1C2030u);
        for (int i = re_xtop; i < n && i < re_xtop + rows; i++) { int t2, a2, b2, e2; const int cur = re_target(i, &t2, &a2, &b2, &e2) && t2 == q->to && e2 == q->toe; re_target_name(i, nb, sizeof nb);
            if (i == re_tsel) { re_pill(px + 8, yy - 1, pw - 16, 13, RE_CARD); ws_rect(px + 8, yy, 2, 11, WS_GOLD); } ws_text(px + 14, yy, nb, cur ? WS_GOLD : RE_TXT, pw - 40); if (cur) ws_text(px + pw - 22, yy, "*", WS_GOLD, 0);
            ws_hit(px + 6, yy - 1, px + pw - 6, yy + 11, WSH_RE, REH_XT * 1000 + i, NULL); yy += 13; }
        yy += 8;
        if (!q->hd) {   /* (a house door has no gate / key / switch) */
        re_srow(px, yy, pw, RH, lk_ws_tr("Iron gate in fights"), lk_ws_tr(q->lock ? "Shuts" : "Off"), 0, 0, REH_XLOCK * 1000, REH_XLOCK * 1000, -1, -1, q->lock ? 0xFFFF7050u : RE_DIM);   /* (2026-12-19, user: more visible) */ yy += RH;
        re_srow(px, yy, pw, RH, lk_ws_tr("Key door"), lk_ws_tr(q->key ? "On" : "Off"), 0, 0, REH_XKEY * 1000, REH_XKEY * 1000, -1, -1, q->key ? WS_GOLD : RE_DIM);   /* (2026-12-19, user: key doors) */ yy += RH;
        if (!q->key) { char sb[120]; re_sw_text(sb, sizeof sb, q->swp, &q->swoff); const int tyy = re_typing == 8 && q->swp > 0 && re_tswn == q->swp - 1;
          re_srow(px, yy, pw, RH, lk_ws_tr("Open only while"), tyy ? re_tbuf : sb, 0, 0, REH_XSW * 1000, REH_XSW * 1000 + 1, REH_XSW * 1000 + 2, -1, q->swp > 0 ? WS_GOLD : RE_DIM); yy += RH; }
        }
        ws_rect(px + 1, yy, pw - 2, 1, RE_LINE); yy += 4;
        ws_wrap(px + 10, yy, pw - 20, 3, lk_ws_trk(q->hd ? "Choose where this door leads." : "Choose where it leads. Iron gate: in a fight an iron gate shuts this exit until every enemy of the room is defeated."), RE_DIM);
        yy = py + ph - 20;
        { const char *dt = lk_ws_tr("Delete exit"), *ok = lk_ws_tr("Done"); const int w1 = ws_tw(dt) + 14, w2 = ws_tw(ok) + 14;
          re_pill(px + 6, yy, w1, 15, 0xFF6A2A30u); ws_text(px + 13, yy + 1, dt, RE_TXT, 0); ws_hit(px + 6, yy, px + 6 + w1, yy + 15, WSH_RE, REH_DELX * 1000, NULL);
          re_pill(px + pw - 6 - w2, yy, w2, 15, RE_CARD); ws_text(px + pw - 6 - w2 + 7, yy + 1, ok, RE_TXT, 0); ws_hit(px + pw - 6 - w2, yy, px + pw - 6, yy + 15, WSH_RE, REH_XOK * 1000, NULL); } }
    if (re_tpop && re_selt >= 0 && re_selt < re_m.nt) {   /* the TRIGGER window (2026-12-18, redone the same night, user: 'one setting per line', ONE action per switch): floor switches: Kind (stays on / toggles / while pressed); Action < >; Switch < > (switch on / off); the text pages; the help of the chosen line; Delete, Done */
        const re_trig *T = &re_m.t[re_selt]; char nb[240]; const int pl = T->plate > 0, RH = 19, px = re_cx0 + (cw - (320 < cw - 16 ? 320 : cw - 16)) / 2, py = re_cy0 + 8, pw = 320 < cw - 16 ? 320 : cw - 16;
        int act = -1; for (int k = 0; k < RE_NTACT; k++) if (T->acts >> k & 1) { act = k; break; }
        const int txa = act >= 0 && !strcmp(re_tacts[act].json, "text"), ntx = txa ? T->npage + (T->npage < RE_FPG) : 0, NR = RE_NTACT + 1 + pl + ntx, swa = act >= 0 && !strncmp(re_tacts[act].json, "switch_", 7);
        const char *w1 = (txa && !T->npage) ? lk_ws_tr("Write a page below: without one no text appears.") : act < 0 ? lk_ws_tr(pl ? "This floor switch does nothing: choose an action." : "This area does nothing: choose an action.") : (act >= 0 && !strcmp(re_tacts[act].json, "scene") && T->scene <= 0) ? lk_ws_tr("Choose a scene (make one in the category Scenes).") : (swa && T->swp <= 0) ? lk_ws_tr("Choose a switch: the arrows go through your switches and make a new one at the end.") : (act >= 0 && !strcmp(re_tacts[act].json, "fight")) && re_tidle() ? lk_ws_tr("This area starts nothing yet: place enemies or lock an exit") : NULL;
        const int ph = 30 + (2 + pl) * RH + (ntx ? 6 + 14 * ntx : 0) + 4 + 30 + 24; int yy = py + 8;
        re_ox0 = px; re_oy0 = py; re_ox1 = px + pw; re_oy1 = py + ph; re_pill(px, py, pw, ph, RE_PANEL); re_frame(px, py, pw, ph, RE_LINE);
        ws_text(px + 10, yy, lk_ws_tr(pl ? (T->plate == 2 ? "Floor switch (square)" : "Floor switch (round)") : "Trigger area"), WS_GOLD, pw - 20);
        if (pl) snprintf(nb, sizeof nb, "%s %d,%d", lk_ws_tr("Cell"), T->x0, T->y0); else snprintf(nb, sizeof nb, "%s %d,%d - %d,%d", lk_ws_tr("Cell"), T->x0, T->y0, T->x1, T->y1); ws_text(px + 10, yy + 11, nb, RE_DIM, pw - 20); yy = py + 30;
        if (pl) { static const char *const K[3] = { "Stays on", "Only while pressed", "Toggles" }; const int hk = T->hold < 0 || T->hold > 2 ? 0 : T->hold;
            re_srow(px, yy, pw, RH, lk_ws_tr("Kind"), lk_ws_tr(K[hk]), re_tprow == RE_NTACT + 1, 0, REH_THOLD * 1000 + 0, REH_THOLD * 1000 + 1, -1, REH_THOLD * 1000 + 9, RE_TXT); yy += RH; }
        re_srow(px, yy, pw, RH, lk_ws_tr("Action"), act >= 0 ? lk_ws_tr(re_tacts[act].label) : lk_ws_tr("Nothing"), re_tprow < RE_NTACT, 0, REH_TACT * 1000 + 50, REH_TACT * 1000 + 51, -1, REH_TACT * 1000 + 59, act >= 0 ? RE_TXT : RE_DIM); yy += RH;
        const int fga = act >= 0 && !strcmp(re_tacts[act].json, "fight");   /* (2026-12-19, user: the fight says which exits it shuts) */
        if (fga) { const int nx = re_nshut(); int nl = 0; char vb2[40]; for (int i = 0; i < re_m.ne; i++) nl += re_m.e[i].lock && !re_m.e[i].hd;
          if (!nx) snprintf(vb2, sizeof vb2, "%s", lk_ws_tr("No exits")); else if (nl == nx) snprintf(vb2, sizeof vb2, "%s (%d)", lk_ws_tr("All"), nl); else if (!nl) snprintf(vb2, sizeof vb2, "%s", lk_ws_tr("None")); else snprintf(vb2, sizeof vb2, lk_ws_tr("%d of %d"), nl, nx);
          re_srow(px, yy, pw, RH, lk_ws_tr("Shuts exits"), vb2, re_tprow == RE_NTACT, !nx, nx ? REH_TSW * 1000 + 0 : -1, nx ? REH_TSW * 1000 + 1 : -1, nx ? REH_TSW * 1000 + 2 : -1, -1, nl ? 0xFFFF7050u : RE_DIM); yy += RH; }
        else if (act >= 0 && !strcmp(re_tacts[act].json, "scene")) { re_srow(px, yy, pw, RH, lk_ws_tr("Sequence"), rs_scname(T->scene), re_tprow == RE_NTACT, 0, REH_TSW * 1000 + 0, REH_TSW * 1000 + 1, -1, -1, T->scene > 0 ? WS_GOLD : RE_DIM); yy += RH; }   /* (2026-12-28) */
        else { char sb[120]; re_sw_text(sb, sizeof sb, T->swp, NULL); const int tyy = re_typing == 8 && T->swp > 0 && re_tswn == T->swp - 1;
          re_srow(px, yy, pw, RH, lk_ws_tr("Switch"), tyy ? re_tbuf : sb, re_tprow == RE_NTACT, !swa, swa ? REH_TSW * 1000 + 0 : -1, swa ? REH_TSW * 1000 + 1 : -1, swa ? REH_TSW * 1000 + 2 : -1, -1, T->swp > 0 ? WS_GOLD : RE_DIM); yy += RH; }
        ws_rect(px + 1, yy, pw - 2, 1, RE_LINE);
        if (ntx) { const int r0 = RE_NTACT + 1 + pl; yy += 6;   /* the 'text' pages (as a figure's pages: click = type, x = delete, '+ New page') */
            for (int k = 0; k < T->npage; k++) { const int ty = re_typing == 9 && re_tpage == k; snprintf(nb, sizeof nb, "%d", k + 1); ws_text(px + 10, yy, nb, RE_DIM, 0);
                re_pill(px + 24, yy - 1, pw - 52, 13, ty ? RE_LINE : RE_CARD); const int xe = ws_text(px + 28, yy, ty ? re_tbuf : T->page[k], RE_TXT, pw - 60); if (ty && (SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, yy, 1, 11, WS_GOLD);
                ws_hit(px + 24, yy - 1, px + pw - 28, yy + 12, WSH_RE, REH_TPG * 1000 + k, NULL); ws_text(px + pw - 20, yy, "x", 0xFFE08080u, 0); ws_hit(px + pw - 24, yy - 1, px + pw - 8, yy + 12, WSH_RE, REH_TPDEL * 1000 + k, NULL);
                if (re_tprow == r0 + k) re_frame(px + 4, yy - 2, pw - 8, 15, WS_GOLD); yy += 14; }
            if (T->npage < RE_FPG) { const int ty = re_typing == 9 && re_tpage == T->npage; if (ty) { re_pill(px + 24, yy - 1, pw - 52, 13, RE_LINE); const int xe = ws_text(px + 28, yy, re_tbuf, RE_TXT, pw - 60); if ((SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, yy, 1, 11, WS_GOLD); }
                else { const int xe = ws_text(px + 28, yy, lk_ws_tr("+ New page"), WS_GREEN, 0); ws_hit(px + 24, yy - 1, xe + 4, yy + 12, WSH_RE, REH_TPG * 1000 + T->npage, NULL); }
                if (re_tprow == r0 + T->npage) re_frame(px + 4, yy - 2, pw - 8, 15, WS_GOLD); yy += 14; } }
        yy += 4;
        { static const char *const KH[3] = { "Jump on it once: it stays on.", "On while {hero}, a crate or a vase stands on it.", "Every new jump switches it on or off." };
          const char *h = w1 ? w1 : re_tprow == RE_NTACT + 1 && pl ? lk_ws_tr(KH[T->hold < 0 || T->hold > 2 ? 0 : T->hold]) : re_tprow == RE_NTACT && fga ? lk_ws_tr("When the fight starts, iron gates shut these exits until every enemy is defeated.") : re_tprow == RE_NTACT ? lk_ws_tr("The switch this action turns on or off. Exits and chests in any room can wait for it.") : act >= 0 ? lk_ws_tr(re_tacts[act].help) : "";
          ws_wrap(px + 10, yy, pw - 20, 2, h, w1 ? WS_GOLD : RE_DIM); }
        yy = py + ph - 20;
        { const char *dt = lk_ws_tr(pl ? "Delete floor switch" : "Delete area"), *ok = lk_ws_tr("Done"); const int b1 = ws_tw(dt) + 14, b2 = ws_tw(ok) + 14;
          re_pill(px + 6, yy, b1, 15, 0xFF6A2A30u); ws_text(px + 13, yy + 1, dt, RE_TXT, 0); ws_hit(px + 6, yy, px + 6 + b1, yy + 15, WSH_RE, REH_TDEL * 1000, NULL); if (re_tprow == NR) re_frame(px + 4, yy - 2, b1 + 4, 19, WS_GOLD);
          re_pill(px + pw - 6 - b2, yy, b2, 15, RE_CARD); ws_text(px + pw - 6 - b2 + 7, yy + 1, ok, RE_TXT, 0); ws_hit(px + pw - 6 - b2, yy, px + pw - 6, yy + 15, WSH_RE, REH_TOK * 1000, NULL); if (re_tprow == NR + 1) re_frame(px + pw - 8 - b2, yy - 2, b2 + 4, 19, WS_GOLD); } }

    if (re_ppop && re_ppi >= 0 && re_ppi < re_m.nf && re_isplat(&re_m.f[re_ppi])) {   /* the PLATFORM window (2026-12-19, user: moving platforms with several waypoints): start height, waypoints (add by clicks / remove the last / the last one's height), wait, there and back or round, speed; Delete, Done */
        re_fig *P = &re_m.f[re_ppi]; char vb[96]; const int RH = 19, pw = 320 < cw - 16 ? 320 : cw - 16, px = re_cx0 + (cw - pw) / 2, py = re_cy0 + 8, ph = 30 + 7 * RH + 4 + 30 + 24; int yy = py + 8;
        re_ox0 = px; re_oy0 = py; re_ox1 = px + pw; re_oy1 = py + ph; re_pill(px, py, pw, ph, RE_PANEL); re_frame(px, py, pw, ph, RE_LINE);
        ws_text(px + 10, yy, P->name[0] ? P->name : lk_ws_tr("Platform"), WS_GOLD, pw - 20); snprintf(vb, sizeof vb, "%s %d,%d", lk_ws_tr("Cell"), P->x, P->y); ws_text(px + 10, yy + 11, vb, RE_DIM, pw - 20); yy = py + 30;
        snprintf(vb, sizeof vb, "%d", P->ph - re_m.g); re_srow(px, yy, pw, RH, lk_ws_tr("Start height"), vb, re_pprow == 0, 0, REH_PL * 1000 + 0, REH_PL * 1000 + 1, -1, -1, RE_TXT); yy += RH;
        snprintf(vb, sizeof vb, "%d  (%s)", P->np, lk_ws_tr("click to add")); re_srow(px, yy, pw, RH, lk_ws_tr("Waypoints"), vb, re_pprow == 1, 0, -1, -1, REH_PL * 1000 + 2, -1, P->np ? WS_GOLD : RE_DIM); yy += RH;
        snprintf(vb, sizeof vb, "%d", (P->np ? P->pt[P->np - 1][2] : P->ph) - re_m.g); re_srow(px, yy, pw, RH, lk_ws_tr("End height"), vb, re_pprow == 2, 0, REH_PL * 1000 + 3, REH_PL * 1000 + 4, -1, -1, RE_TXT); yy += RH;
        re_srow(px, yy, pw, RH, lk_ws_tr("Remove last point"), P->np ? "x" : "-", re_pprow == 3, !P->np, -1, -1, P->np ? REH_PL * 1000 + 5 : -1, -1, 0xFFE08080u); yy += RH;
        snprintf(vb, sizeof vb, "%d", P->pwait); re_srow(px, yy, pw, RH, lk_ws_tr("Wait (frames)"), vb, re_pprow == 4, 0, REH_PL * 1000 + 6, REH_PL * 1000 + 7, -1, -1, RE_TXT); yy += RH;
        re_srow(px, yy, pw, RH, lk_ws_tr("Path"), lk_ws_tr(P->ploop ? "Round" : "There and back"), re_pprow == 5, 0, REH_PL * 1000 + 8, REH_PL * 1000 + 8, -1, -1, RE_TXT); yy += RH;
        snprintf(vb, sizeof vb, "%d", P->pspd > 1 ? 2 : 1); re_srow(px, yy, pw, RH, lk_ws_tr("Speed"), vb, re_pprow == 6, 0, REH_PL * 1000 + 9, REH_PL * 1000 + 9, -1, -1, RE_TXT); yy += RH;
        ws_rect(px + 1, yy, pw - 2, 1, RE_LINE); yy += 4;
        { static const char *const H[7] = { "The height it starts at (floor steps).", "Click: the window closes, then click the cells it moves to, one after another; B = done.", "Where it ends: the height of the last waypoint. Without waypoints it just goes up and down on its cell.",
              "Takes the last waypoint away.", "How long it waits at each waypoint (60 = one second).", "There and back: it returns the same way. Round: from the last point straight back to the start.", "1 = as the original platforms, 2 = twice as fast." };
          ws_wrap(px + 10, yy, pw - 20, 2, lk_ws_trk(H[re_pprow >= 0 && re_pprow < 7 ? re_pprow : 0]), RE_DIM); }
        yy = py + ph - 20;
        { const char *dt = lk_ws_tr("Delete platform"), *ok = lk_ws_tr("Done"); const int w1 = ws_tw(dt) + 14, w2 = ws_tw(ok) + 14;
          re_pill(px + 6, yy, w1, 15, 0xFF6A2A30u); ws_text(px + 13, yy + 1, dt, RE_TXT, 0); ws_hit(px + 6, yy, px + 6 + w1, yy + 15, WSH_RE, REH_PL * 1000 + 10, NULL); if (re_pprow == 7) re_frame(px + 4, yy - 2, w1 + 4, 19, WS_GOLD);
          re_pill(px + pw - 6 - w2, yy, w2, 15, RE_CARD); ws_text(px + pw - 6 - w2 + 7, yy + 1, ok, RE_TXT, 0); ws_hit(px + pw - 6 - w2, yy, px + pw - 6, yy + 15, WSH_RE, REH_PL * 1000 + 11, NULL); if (re_pprow == 8) re_frame(px + pw - 8 - w2, yy - 2, w2 + 4, 19, WS_GOLD); } }
    if (re_hpop && re_hoi >= 0 && re_hoi < re_m.nh) {   /* the HOUSE window (2026-12-21) */
        const lkr_hspec *H = &re_m.ho[re_hoi]; char vb[96];
        const int NR = re_hrows(H), RH = 19, pw = RW, px = DX0, py = DY0, ph = DY1 - DY0;
        int yy = py + 8, nw = 0;
        re_ox0 = px; re_oy0 = py; re_ox1 = px + pw; re_oy1 = py + ph; re_pill(px, py, pw, ph, RE_PANEL); re_frame(px, py, pw, ph, RE_LINE);
        ws_text(px + 10, yy, re_cat ? lk_ws_tr(re_cat->hs[H->kit].label) : "", WS_GOLD, pw - 20); snprintf(vb, sizeof vb, "%s %d,%d", lk_ws_tr("Cell"), H->x, H->y); ws_text(px + 10, yy + 11, vb, RE_DIM, pw - 20); yy = py + 30;
        if (NR) { snprintf(vb, sizeof vb, "%d", H->w); re_srow(px, yy, pw, RH, lk_ws_tr("Left wall"), vb, re_hprow == 0, 0, REH_HS * 1000 + 0, REH_HS * 1000 + 1, -1, -1, RE_TXT); yy += RH;
        snprintf(vb, sizeof vb, "%d", H->d); re_srow(px, yy, pw, RH, lk_ws_tr("Right wall"), vb, re_hprow == 1, 0, REH_HS * 1000 + 2, REH_HS * 1000 + 3, -1, -1, RE_TXT); yy += RH;
        snprintf(vb, sizeof vb, "%d", H->up + 1); re_srow(px, yy, pw, RH, lk_ws_tr("House height"), vb, re_hprow == 2, 0, REH_HS * 1000 + 4, REH_HS * 1000 + 5, -1, -1, RE_TXT); yy += RH;
        for (int k = 0; k < 32; k++) nw += re_hwood(H) >> k & 1;
        re_srow(px, yy, pw, RH, lk_ws_tr("House type"), re_cat ? re_cardname(re_items(10, H->kit)) : "", re_hprow == 3, 0, REH_HS * 1000 + 6, REH_HS * 1000 + 7, -1, -1, WS_GOLD); yy += RH; }
        if (NR > 4) { snprintf(vb, sizeof vb, "%d / %d", nw, lkr_h_ridge(H)); re_srow(px, yy, pw, RH, lk_ws_tr("Ridge wood"), vb, re_hprow == 4, 0, REH_HS * 1000 + 8, REH_HS * 1000 + 9, -1, -1, RE_TXT); yy += RH; }
        ws_rect(px + 1, yy, pw - 2, 1, RE_LINE); yy += 4;
        ws_wrap(px + 10, yy, pw - 20, (py + ph - yy - 25) / 14, lk_ws_trk(!NR ? "The church has one size. Take the card 'Door' and click its porch to choose where it leads." : re_hprow == 2 && H->style == 2 ? "From height 4 there is room for a second row of windows, from 7 for a third." : re_hprow == 2 ? "From height 3 there is room for a second row of windows, from 5 for a third." : re_hprow == 4 && NR > 4 ? "How many crossed sticks stand on the ridge. With the card 'Ridge wood' you set each one by a click." : "Doors and windows: take their card and click a wall. A click on a door chooses where it leads."), RE_DIM);
        yy = py + ph - 20;
        { const char *dt = lk_ws_tr("Delete house"), *ok = lk_ws_tr("Done"); const int w2 = ws_tw(ok) + 14, w1 = ws_tw(dt) + 14 < pw - w2 - 20 ? ws_tw(dt) + 14 : pw - w2 - 20;
          re_pill(px + 6, yy, w1, 15, 0xFF6A2A30u); ws_text(px + 13, yy + 1, dt, RE_TXT, w1 - 12); ws_hit(px + 6, yy, px + 6 + w1, yy + 15, WSH_RE, REH_HS * 1000 + 10, NULL); if (re_hprow == NR) re_frame(px + 4, yy - 2, w1 + 4, 19, WS_GOLD);
          re_pill(px + pw - 6 - w2, yy, w2, 15, RE_CARD); ws_text(px + pw - 6 - w2 + 7, yy + 1, ok, RE_TXT, 0); ws_hit(px + pw - 6 - w2, yy, px + pw - 6, yy + 15, WSH_RE, REH_HS * 1000 + 11, NULL); if (re_hprow == NR + 1) re_frame(px + pw - 8 - w2, yy - 2, w2 + 4, 19, WS_GOLD); } }
    if (re_fpop && re_fpi >= 0 && re_fpi < re_m.nf) {   /* the FIGURE window (figures, enemies, chests; redone 2026-12-19, user: one setting per line, label left, < value > right, help at the bottom, centred). Rows (pad re_fprow, handlers unchanged): 0 name, 1 facing, 2 movement / behaviour / content, 3 walk range / comes / gold; then enemies 4 count, chests 4 after-clear + 5 switch, figures the text pages + 'New page'; Delete, Done */
        static const char *const D[4] = { "NE", "SE", "SW", "NW" }; re_fig *F = &re_m.f[re_fpi]; char nb[240], vb[96]; const int foe = re_isfoe(F), fgt = foe && F->fight, chs = re_ischest(F), RH = 19;
        const int pw = 320 < cw - 16 ? 320 : cw - 16, px = re_cx0 + (cw - pw) / 2, py = re_cy0 + 8;
        const int nset = 4 + (fgt ? 1 : chs ? 2 : 1), npg = (!fgt && !chs) ? F->npage + (F->npage < RE_FPG ? 1 : 0) : 0, ph = 30 + nset * RH + (npg ? 6 + 14 * npg : 0) + 4 + 30 + 24; int yy = py + 8, row = 0;
        re_ox0 = px; re_oy0 = py; re_ox1 = px + pw; re_oy1 = py + ph; re_pill(px, py, pw, ph, RE_PANEL); re_frame(px, py, pw, ph, RE_LINE);
        ws_text(px + 10, yy, re_elname(F->fig), WS_GOLD, pw - 20);
        snprintf(nb, sizeof nb, "%s %d,%d", lk_ws_tr("Cell"), F->x, F->y); ws_text(px + 10, yy + 11, nb, RE_DIM, pw - 20); yy = py + 30;
        { const int ty = re_typing == 2; re_srow(px, yy, pw, RH, lk_ws_tr("Name"), ty ? re_tbuf : F->name, re_fprow == row, 0, -1, -1, REH_FNAME * 1000, REH_FNAME * 1000, RE_TXT); yy += RH; row++; }
        re_srow(px, yy, pw, RH, lk_ws_tr("Facing"), D[F->face & 3], re_fprow == row, 0, REH_FFACE * 1000, REH_FFACE * 1000 + 1, -1, -1, RE_TXT); yy += RH; row++;
        { char chb[64]; const char *mv = chs ? re_chname(F, chb, sizeof chb) : lk_ws_tr(foe ? re_foename(F) : re_mvname(F));
          re_srow(px, yy, pw, RH, lk_ws_tr(chs ? "Content" : foe ? "Behaviour" : "Movement"), mv, re_fprow == row, 0, REH_FMOVE * 1000, REH_FMOVE * 1000 + 1, chs ? REH_FMOVE * 1000 + 10 : -1, chs ? REH_FMOVE * 1000 + 10 : -1, RE_TXT);
          if (chs) { re_cddx = px + pw / 2 - 14; re_cddw = pw / 2 + 8; re_cddy = yy + RH; } yy += RH; row++; }
        if (fgt) { if (F->wave > 0) snprintf(vb, sizeof vb, "%s %d", lk_ws_tr("Wave"), F->wave); else snprintf(vb, sizeof vb, "%s", lk_ws_tr(re_fightwait() ? "When the fight starts" : "From the start"));
            re_srow(px, yy, pw, RH, lk_ws_tr("Comes"), vb, re_fprow == row, 0, REH_FAREA * 1000, REH_FAREA * 1000 + 1, -1, -1, RE_TXT); yy += RH; row++;
            snprintf(vb, sizeof vb, "%d", F->count > 0 ? F->count : 1); re_srow(px, yy, pw, RH, lk_ws_tr("Count"), vb, re_fprow == row, 0, REH_FPADD * 1000, REH_FPADD * 1000 + 1, -1, -1, RE_TXT); yy += RH; row++; }
        else if (chs) { const int tg = re_typing == 7; if (tg) snprintf(vb, sizeof vb, "%s", re_tbuf); else if (F->gold > 0) snprintf(vb, sizeof vb, "%d", F->gold); else snprintf(vb, sizeof vb, "-");
            re_srow(px, yy, pw, RH, lk_ws_tr("Gold"), vb, re_fprow == row, F->gold <= 0 && !tg, REH_FAREA * 1000, REH_FAREA * 1000 + 1, F->gold > 0 ? REH_FAREA * 1000 + 2 : -1, -1, RE_TXT); yy += RH; row++;
            re_srow(px, yy, pw, RH, lk_ws_tr("After the fight"), lk_ws_tr(F->after ? "On" : "Off"), re_fprow == row, 0, REH_FPADD * 1000, REH_FPADD * 1000, -1, -1, RE_TXT); yy += RH; row++;
            { char sb[120]; re_sw_text(sb, sizeof sb, F->swp, &F->swoff); const int tyy = re_typing == 8 && F->swp > 0 && re_tswn == F->swp - 1;
              re_srow(px, yy, pw, RH, lk_ws_tr("Appears while"), tyy ? re_tbuf : sb, re_fprow == row, 0, REH_FSW * 1000, REH_FSW * 1000 + 1, REH_FSW * 1000 + 2, -1, F->swp > 0 ? WS_GOLD : RE_DIM); yy += RH; row++; } }
        else { snprintf(vb, sizeof vb, "%d", F->area > 0 ? F->area : 2); re_srow(px, yy, pw, RH, lk_ws_tr("Walk range"), vb, re_fprow == row, !F->move, REH_FAREA * 1000, REH_FAREA * 1000 + 1, -1, -1, RE_TXT); yy += RH; row++;
            { char sb[120]; re_sw_text(sb, sizeof sb, F->swp, &F->swoff); const int tyy = re_typing == 8 && F->swp > 0 && re_tswn == F->swp - 1;   /* (2026-12-28) always / until a scene shows it / while a switch is on or off */
              re_srow(px, yy, pw, RH, lk_ws_tr("Is there"), F->hid ? lk_ws_tr("When a scene shows it") : tyy ? re_tbuf : sb, re_fprow == row, 0, REH_FSW * 1000, REH_FSW * 1000 + 1, REH_FSW * 1000 + 2, -1, F->hid || F->swp > 0 ? WS_GOLD : RE_TXT); yy += RH; row++; } }
        ws_rect(px + 1, yy, pw - 2, 1, RE_LINE);
        if (npg) { yy += 6;   /* the text pages (click = type, x = delete, '+ New page') */
            for (int k = 0; k < F->npage; k++) { const int ty = re_typing == 3 && re_tpage == k; snprintf(nb, sizeof nb, "%d", k + 1); ws_text(px + 10, yy, nb, RE_DIM, 0);
                re_pill(px + 24, yy - 1, pw - 52, 13, ty ? RE_LINE : RE_CARD); const int xe = ws_text(px + 28, yy, ty ? re_tbuf : F->page[k], RE_TXT, pw - 60); if (ty && (SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, yy, 1, 11, WS_GOLD);
                ws_hit(px + 24, yy - 1, px + pw - 28, yy + 12, WSH_RE, REH_FPG * 1000 + k, NULL); ws_text(px + pw - 20, yy, "x", 0xFFE08080u, 0); ws_hit(px + pw - 24, yy - 1, px + pw - 8, yy + 12, WSH_RE, REH_FPDEL * 1000 + k, NULL);
                if (re_fprow == row) re_frame(px + 4, yy - 2, pw - 8, 15, WS_GOLD); yy += 14; row++; }
            if (F->npage < RE_FPG) { const int ty = re_typing == 3 && re_tpage == F->npage; if (ty) { re_pill(px + 24, yy - 1, pw - 52, 13, RE_LINE); const int xe = ws_text(px + 28, yy, re_tbuf, RE_TXT, pw - 60); if ((SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, yy, 1, 11, WS_GOLD); }
                else { const int xe = ws_text(px + 28, yy, lk_ws_tr("+ New page"), WS_GREEN, 0); ws_hit(px + 24, yy - 1, xe + 4, yy + 12, WSH_RE, REH_FPADD * 1000, NULL); }
                if (re_fprow == row) re_frame(px + 4, yy - 2, pw - 8, 15, WS_GOLD); yy += 14; row++; } }
        yy += 4;
        { const char *h = fgt && re_fightwait() && re_fprow <= 3 ? "This room has a 'Start fight' area: every enemy waits until {hero} steps on it." : fgt ? (re_fprow == 3 ? "A wave comes whole when every enemy before it is defeated." : re_fprow == 4 ? "How many of this enemy stand here." : re_fprow == 2 ? "Fights: it attacks. Talks: it speaks like a figure." : "")
                       : chs ? (re_fprow == 2 ? "What is inside: an item, gold, or nothing." : re_fprow >= 4 ? "Hidden until the room is cleared or the switch is on." : "Choose the contents and when the chest appears.")
                       : re_fprow == 2 ? "Stands still or walks around inside its walk range." : re_fprow == 3 ? "How many cells around its place it walks." : re_fprow == 4 ? "Always there, only after a scene lets it appear, or only while a switch is on / off." : re_fprow >= 5 ? "What it says, one text box per page." : "";
          ws_wrap(px + 10, yy, pw - 20, 2, lk_ws_trk(h), RE_DIM); }
        yy = py + ph - 20;
        { const char *dt = lk_ws_tr(fgt || foe ? "Delete enemy" : chs ? "Delete chest" : "Delete figure"), *ok = lk_ws_tr("Done"); const int w1 = ws_tw(dt) + 14, w2 = ws_tw(ok) + 14;
          re_pill(px + 6, yy, w1, 15, 0xFF6A2A30u); ws_text(px + 13, yy + 1, dt, RE_TXT, 0); ws_hit(px + 6, yy, px + 6 + w1, yy + 15, WSH_RE, REH_FDEL * 1000, NULL); if (re_fprow == row) re_frame(px + 4, yy - 2, w1 + 4, 19, WS_GOLD);
          re_pill(px + pw - 6 - w2, yy, w2, 15, RE_CARD); ws_text(px + pw - 6 - w2 + 7, yy + 1, ok, RE_TXT, 0); ws_hit(px + pw - 6 - w2, yy, px + pw - 6, yy + 15, WSH_RE, REH_FOK * 1000, NULL); if (re_fprow == row + 1) re_frame(px + pw - 8 - w2, yy - 2, w2 + 4, 19, WS_GOLD); }
        if (re_cdd && chs) {   /* the content list (2026-12-20) under the Content line: up / down, A / click = take, B / click beside = close */
            const int n = re_chn(), room = (re_cy1 - re_cy0 - 12) / 13 - 1; int nv = n < 16 ? n : 16; if (nv > room) nv = room; const int h = nv * 13 + 6; if (re_cddy + h > re_cy1 - 4) re_cddy = re_cy1 - 4 - h; if (re_cddy < re_cy0 + 2) re_cddy = re_cy0 + 2; re_cddh = h;
            if (re_cdsel < re_cdtop) re_cdtop = re_cdsel; if (re_cdsel >= re_cdtop + nv) re_cdtop = re_cdsel - nv + 1; if (re_cdtop > n - nv) re_cdtop = n - nv; if (re_cdtop < 0) re_cdtop = 0;
            int y = re_cddy; const int cur = re_chpos(F); re_pill(re_cddx, y, re_cddw, h, RE_CARD); re_frame(re_cddx, y, re_cddw, h, WS_GOLD); y += 3;
            for (int k = re_cdtop; k < re_cdtop + nv; k++) { re_fig t2 = *F; t2.item = re_chval(k); t2.gold = re_chval(k) == 0x3A ? 1 : 0; char cb[64]; re_chname(&t2, cb, sizeof cb);
                if (k == re_cdsel) re_pill(re_cddx + 2, y - 1, re_cddw - 4, 13, RE_LINE);
                ws_text(re_cddx + 8, y, cb, k == cur ? WS_GOLD : RE_TXT, re_cddw - 16);
                ws_hit(re_cddx, y - 1, re_cddx + re_cddw, y + 12, WSH_RE, REH_FMOVE * 1000 + 20 + k - re_cdtop, NULL); y += 13; }
            if (re_cdtop > 0) ws_text(re_cddx + re_cddw - 12, re_cddy + 2, "^", RE_DIM, 0); if (re_cdtop + nv < n) ws_text(re_cddx + re_cddw - 12, re_cddy + h - 13, "v", RE_DIM, 0); } }
    else re_cdd = 0;
    re_wheel_draw();
    { static const char *const keys[] = { "A", "Set", "X", "Erase", "Y", "Tool", "L1/R1", "Height", "L2", "Zoom", "R2", "Area", "SELECT", "Show all", NULL };   /* L1 / R1 = height (2026-12-13) */   /* L2 / R2: 2026-12-10; SELECT = 'Show all' (A2) */
      static const char *const fkeys[] = { "A", "Choose", "R2", "Area", "B", "Back", NULL };
      static const char *const okeys[] = { "A", "Choose", "Y", "Group", "R2", "Area", "B", "Back", NULL };   /* (Objects: Y = the filter) */
      static const char *const kkeys[] = { "A", "Set", "X", "Erase", "Y", "Tool", "+/-", "Height", "C", "Show all", NULL };
      static const char *const dkeys[] = { "A", "Open / close", "Y", "Rename", "X", "Delete folder", "B", "Back", NULL };   /* the pad on a folder row (2026-12-13) */
      static const char *const wkeys[] = { "<>", "Change", "A", "Edit", "X", "Delete", "B", "Done", NULL };   /* 2026-12-19 (user: the footer must fit the open window) */
      static const char *const xkeys[] = { "A", "Take", "Y", "Door type", "<>", "Switch", "X", "Delete exit", "B", "Done", NULL };
      static const char *const tnkeys[] = { "<>", "Change", "B", "Done", NULL };
      static const char *const mkeys[] = { "A", "Take", "B", "Close", NULL };
      static const char *const srkeys[] = { "A", "Choose", "X", "Delete", "L1/R1", "Step", "L2", "Zoom", "R2", "Area", NULL };   /* a scene: the pad in the room */
      static const char *const skeys[] = { "<>", "Change", "A", "Choose", "X", "Delete", "B", "Back", NULL };   /* the scene column */
      static const char *const lkeys[] = { "A", "Open", "B", "Back", NULL };
      static const char *sk[9] = { "<>", "Change", "A", "", "B", "Done", NULL, NULL, NULL };   /* the room settings: A's word follows the line */
      sk[3] = re_szsel == 5 ? "Music list" : (re_szsel == 2 || re_szsel == 7) ? "Type name" : re_szsel == 6 && re_tn.mode == 1 ? "Own values" : NULL;
      if (!sk[3]) { sk[2] = "B"; sk[3] = "Done"; sk[4] = NULL; } else { sk[2] = "A"; sk[4] = "B"; sk[5] = "Done"; }   /* (bug test 2026-12-19: no second 'Change' when A does what left / right does) */
      const int win = re_tpop || re_fpop || re_ppop || re_hpop || re_xpop || re_tnpop || re_setw || re_focus == 3;
      const char *const *ks = re_cat_sel == 12 && !win && !re_focus && !re_rooms ? srkeys : lk_input_kb() && !win ? kkeys : re_tnpop ? tnkeys : (re_setw || re_focus == 3) ? (re_mdd ? mkeys : sk) : re_xpop ? xkeys : (re_tpop || re_fpop || re_ppop || re_hpop) ? wkeys
                            : (re_focus == 2 && re_lsel < re_nrow && re_rowk[re_lsel] < 0) ? dkeys : (re_rooms || re_focus == 2) ? lkeys : re_focus == 1 && re_cat_sel == 12 ? skeys : re_focus == 1 && re_cat_sel == 1 ? okeys : re_focus ? fkeys : keys; const char *rt = lk_ws_tr("START  Test room"); static char rk[120];   /* GitHub #35: the keyboard key F5 instead of START for keyboard players */
      if (lk_input_kb() && !strncmp(rt, "START", 5)) { snprintf(rk, sizeof rk, "F5%s", rt + 5); rt = rk; }
      if (re_ddopen && re_ddw > 0) { int y = re_ddy, n = 0; for (int o = 0; o < RE_NCAT; o++) n += 1 + (o == 0 || re_cgrp[o] != re_cgrp[o - 1]);   /* the category list (2026-12-18): group headings + categories, drawn last = on top */
        const int h = 6 + n * 13 + 4; re_pill(re_ddx, y, re_ddw, h, RE_CARD); re_frame(re_ddx, y, re_ddw, h, WS_GOLD); y += 4;
        for (int o = 0; o < RE_NCAT; o++) { const int i = re_cord[o];
          if (o == 0 || re_cgrp[o] != re_cgrp[o - 1]) { ws_text(re_ddx + 8, y, lk_ws_tr(re_cgrpn[re_cgrp[o]]), RE_DIM, re_ddw - 16); y += 13; }
          if (i == re_cat_sel) re_pill(re_ddx + 3, y - 1, re_ddw - 6, 13, WS_GOLD);
          ws_text(re_ddx + 16, y, lk_ws_tr(re_cats[i]), i == re_cat_sel ? RE_INK : RE_TXT, re_ddw - 22); if (re_ddopen) ws_hit(re_ddx, y - 1, re_ddx + re_ddw, y + 12, WSH_RE, REH_CAT * 1000 + i, NULL); y += 13; } }
      static const char *const actionkeys[] = { "A", "Open", "Y", "Actions", "B", "Back", NULL };
      if (re_actions) ks = lkeys;
      else if (re_focus == 2 && re_lsel < re_nrow && re_rowk[re_lsel] >= 0 && re_froom[re_rowk[re_lsel]] == re_m.room) ks = actionkeys;
      if (rs_on()) { static char sk2[120]; snprintf(sk2, sizeof sk2, "%s  %s", lk_input_kb() ? "F5" : "START", lk_ws_tr("Play")); rt = sk2; } if (re_mdd) rt = lk_ws_tr("Plays as you move");
      lk_ws_foot_dark = 1; lk_ws_footer(ks, win && !re_mdd ? NULL : rt); lk_ws_foot_dark = 0; }
}
static void re_hstep(int d) { if (re_hsel == RE_HOLE) re_hsel = 0; else re_hsel += d; if (re_hsel < -14) re_hsel = -14; if (re_hsel > 14) re_hsel = 14; }   /* the floor height one unit up / down */
static void re_zoom(int d) { const int z = re_z + d; if (z < 0 || z > 2) return; re_z = z; re_view = 0; }   /* d > 0 = out; the view centres on the cursor again */
static int re_test(int scene_checked);
static int re_figspd(const re_fig *F) { const int fi = re_cat ? lkr_figure_of(re_cat, F->fig) : -1; return F->speed > 0 ? F->speed : fi >= 0 ? re_cat->fig[fi].speed : 1; }   /* units per frame */
static const char *re_mvname(const re_fig *F) { const int v = re_figspd(F); return !F->move ? "Stands still" : v >= 8 ? "Races" : v >= 4 ? "Runs" : v >= 2 ? "Walks fast" : "Walks around"; }
static int re_ischest(const re_fig *F) { const int fi = re_cat ? lkr_figure_of(re_cat, F->fig) : -1; return fi >= 0 && re_cat->fig[fi].group == 2; }   /* 2026-12-16 */
static const char *re_itemname(int id, char *b, size_t n) {   /* the item's name in the game's language (the workshop's Names rows "item:NN", the player's own names included), else English */
    char key[16]; const char *c = lk_ws_curcode(), *t = NULL; snprintf(key, sizeof key, "item:%02d", id);
    for (int L = 0; L < lk_ws_nlang && !t; L++) { if (strcmp(lk_ws_langs[L].code, c)) continue;
        for (int i = lk_ws_langs[L].r0; i < lk_ws_langs[L].r1; i++) { const lk_ws_row_t *r = &lk_ws_rows[i]; if (strcmp(r->blk, "names") || strcmp(r->key, key)) continue; t = *r->mod ? r->mod : *r->cur ? r->cur : lk_ws_orig(r); break; } }
    if (!t || !*t) for (int i = 0; i < lk_ws_nrows && (!t || !*t); i++) { const lk_ws_row_t *r = &lk_ws_rows[i]; if (!strcmp(r->blk, "names") && !strcmp(r->key, key)) t = lk_ws_orig(r); }
    size_t k = 0; for (const char *q = t ? t : ""; *q && k + 1 < n; q++) { if (*q == '{') { const char *e = strchr(q, '}'); if (!e) break; if (!strncmp(q, "{BreakSpace}", 12) || !strncmp(q, "{BreakPoint}", 12)) { if (k && b[k - 1] != ' ') b[k++] = ' '; } q = e; continue; } b[k++] = *q; }
    b[k] = 0; if (!k) snprintf(b, n, "Item %d", id); return b;
}
static const char *re_chname(const re_fig *F, char *b, size_t n) {   /* the chest's content in words */
    if (F->gold > 0) { snprintf(b, n, "%s", lk_ws_tr("Gold")); return b; } if (F->item == 0x3F) { snprintf(b, n, "%s", lk_ws_tr("Empty")); return b; } return re_itemname(F->item, b, n); }
static const int re_chL[] = { 0x3A, 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16, 18,19,20,21,22,23,24,25,26,27,28,29,30,31,32, 37,38,39,40,41,42,43,44,45,46,47,48,49,50,51, 53,54,55,56,57, 0x3E, 0x3F };   /* without the church books ($11 Awakening, $21 / $22 detox / anti-curse, $23 Record, $24 Spell: the church's services, in no original chest; user 2026-12-16) and the unused $34 (green jewel, 'No52') - ChestContents $09EABE holds none of them */
#define RE_CHN ((int)(sizeof re_chL / sizeof re_chL[0]))
static int re_chn(void) { return RE_CHN; } static int re_chval(int k) { return k >= 0 && k < RE_CHN ? re_chL[k] : 0x3F; }
static int re_chpos(const re_fig *F) { const int cur = F->gold > 0 ? 0x3A : F->item; for (int i = 0; i < RE_CHN; i++) if (re_chL[i] == cur) return i; return 0; }
static void re_chset(re_fig *F, int k) { F->item = re_chL[k]; F->gold = re_chL[k] == 0x3A ? (F->gold > 0 ? F->gold : 100) : 0; re_snap(); }
static void re_chstep(re_fig *F, int d) {   /* content: gold -> items $00..$39 -> life stock $3E -> empty $3F -> gold */
    const int *L = re_chL, N = RE_CHN; int k = 0; const int cur = F->gold > 0 ? 0x3A : F->item; for (int i = 0; i < N; i++) if (L[i] == cur) k = i;
    k = (k + d + N) % N; F->item = L[k]; F->gold = L[k] == 0x3A ? (F->gold > 0 ? F->gold : 100) : 0; re_snap(); }
static void re_goldstep(re_fig *F, int d) { const int g = F->gold, st = g < 100 ? 10 : g < 1000 ? 50 : g < 10000 ? 500 : 1000; if (F->gold <= 0) return; F->gold += d * st; if (F->gold < 1) F->gold = 1; if (F->gold > 30000) F->gold = 30000; re_snap(); }
static int re_isbook(const re_fig *F) { return !strncmp(F->fig, "book_", 5); }   /* a church book (2026-12-18 church bug test): without a church priest in the room it is a plain item Nigel takes */
static int re_nbook(const re_fig *f, int n, int *pr) { int nb = 0; *pr = 0; for (int i = 0; i < n; i++) { nb += re_isbook(&f[i]); *pr |= !strcmp(f[i].fig, "church_priest"); } return nb; }
static int re_isplat(const re_fig *F) { const int fi = re_cat ? lkr_figure_of(re_cat, F->fig) : -1; return fi >= 0 ? re_cat->fig[fi].group == 6 : !strncmp(F->fig, "platform_", 9); }   /* (bug test 2026-12-19: the room is loaded before the catalogue - by the key then) */   /* a moving platform (2026-12-19) */
static int re_islift(const re_fig *F) { const int fi = re_cat ? lkr_figure_of(re_cat, F->fig) : -1; return fi >= 0 && re_cat->fig[fi].group == 4; }   /* a thing Nigel lifts (2026-12-18) */
static int re_isfoe(const re_fig *F) { const int fi = re_cat ? lkr_figure_of(re_cat, F->fig) : -1; return fi >= 0 && re_cat->fig[fi].group == 1; }
static void re_miroset(re_fig *F) { if (!strcmp(F->fig, "miro_1") || !strcmp(F->fig, "miro_2")) snprintf(F->fig, sizeof F->fig, "%s", F->fight ? "miro_2" : "miro_1"); }   /* user 2026-12-16: ONE Miro in the editor (same picture); fighting = miro_2 (type 159, Cave Miro: 220 HP), talking = miro_1 (type 0, Miro as in Mir Tower: 0 HP, appears / vanishes, cannot be defeated); miro_2 is not offered in the palette */
static const char *re_foename(const re_fig *F) { return F->fight ? "Fights" : (F->move ? "Talks, walks around" : "Talks, stands"); }   /* (2026-12-16: waves have their own rows Comes / Count) */
static void re_foestep(re_fig *F, int d) {   /* talks + stands -> talks + walks -> fights (2026-12-16: the wave and the count are rows of their own) */
    int k = F->fight ? 2 : F->move ? 1 : 0; const int fi = re_cat ? lkr_figure_of(re_cat, F->fig) : -1;
    k = (k + d + 3) % 3; if (k == 1 && fi >= 0 && !re_cat->fig[fi].walks) k = (k + d + 3) % 3;   /* (no walk animation: never walks around) */
    F->fight = k == 2; F->move = k == 1; if (F->count < 1) F->count = 1; re_miroset(F);
    re_snap();
}
static void re_mvstep(re_fig *F, int d) {   /* the Movement row (user 2026-12-13): stands still, walks around (1 unit per frame), walks fast (2), runs (4), races (8) = the original's speeds;
       a figure without a real walk animation in the original (roomkit/figures.json 'walks': false, e.g. the girl) only stands */
    static const int sp[5] = { 0, 1, 2, 4, 8 }; const int fi = re_cat ? lkr_figure_of(re_cat, F->fig) : -1; int k = 0;
    if (fi >= 0 && !re_cat->fig[fi].walks) { F->move = 0; re_say("This figure has no walk animation in the original: it stands.", WS_RED); return; }
    if (F->move) { const int v = re_figspd(F); k = v >= 8 ? 4 : v >= 4 ? 3 : v >= 2 ? 2 : 1; }
    k = (k + d + 5) % 5; F->move = k > 0; if (k) F->speed = sp[k]; if (F->area < 1) F->area = 2; re_snap();
}
static int re_hit(int code) {   /* a click on a palette / side bar entry */
    const int kind = code / 1000;
    if (kind == REH_RETRY) { if (re_retry()) re_say("Saved", WS_GREEN); return 1; }
    if (kind == REH_ACTIONS) { re_actions = !re_actions; re_action_row = 0; re_rdelarm = -1; return 1; }
    if (kind != REH_RDEL) { re_actions = 0; re_rdelarm = -1; }
    if ((kind == REH_FILE || kind == REH_NEW || kind == REH_RCOPY || kind == REH_RDEL ||
         kind == REH_START || kind == REH_END || kind == REH_CLOSE || kind == REH_TEST) && !re_retry()) return 1;
    if (code == REH_RCOPY * 1000 && re_have) {   /* copy the open room (2026-12-19): saved first, then the copy with the next free number, its own clear flag and chest marks */
        if (re_nfiles < 0) re_scan();
        const int nr = re_freenum();
        const char *suffix = lk_ws_tr("(copy)");
        size_t end = strlen(re_m.name);
        while (end && end + 1 + strlen(suffix) >= sizeof re_m.name) end = lk_ws_prevcp(re_m.name, (int)end);
        static re_model orig;
        orig = re_m;
        snprintf(re_m.name, sizeof re_m.name, "%.*s %s", (int)end, orig.name, suffix);
        re_m.room = nr; re_m.cflag = -1;
        for (int i = 0; i < re_m.nf; i++) re_m.f[i].mark = -1;
        char p2[900];
        if (!re_save(p2, sizeof p2)) {
            re_m = orig; re_unsaved = 0; re_rooms = re_focus = 0;
            re_say("Could not save!", WS_RED); return 1;
        }
        re_nfiles = -1; re_nundo = re_iundo = 0; re_snap(); re_rooms = re_focus = 0;
        re_say("Copied: the copy is open now.", WS_GREEN); return 1;
    }
    if (code == REH_RDEL * 1000 && re_have) {   /* delete the open room (2026-12-19): x twice within 4 s; the file is renamed to .deleted (not gone), the first other room opens */
        if (!re_links(re_m.room, 0)) { re_actions = re_rooms = re_focus = 0; re_rdelarm = -1; return 1; }
        if (!(re_rdelarm == re_m.room && SDL_GetTicks() < re_rdelt)) { re_rdelarm = re_m.room; re_rdelt = SDL_GetTicks() + 4000; re_say("Press x again to delete this room.", WS_RED); return 1; }
        char d[600], f[800], f2[820]; re_roomsdir(d, sizeof d); snprintf(f, sizeof f, "%s/room_%d.json", d, re_m.room); snprintf(f2, sizeof f2, "%s.deleted", f); remove(f2);
        if (rename(f, f2)) { re_say("The room file could not be renamed.", WS_RED); return 1; }
        re_actions = re_rooms = re_focus = 0;
        if (re_startroom == re_m.room) re_start_set(-1); re_rdelarm = -1; re_nfiles = -1; re_scan();
        if (!(re_nfiles > 0 && re_openany(0))) re_newroom(); re_nundo = 0; re_iundo = 0; re_snap(); re_view = 0; re_say("Room deleted (kept as a .deleted file in the rooms folder).", WS_GOLD); return 1; }
    if (code >= REH_FILE * 1000 && code < REH_FILE * 1000 + 1000) { int i = code - REH_FILE * 1000; re_selx = -1; if (i < re_nfiles && re_open(i)) { re_rooms = 0; re_fsel = i; re_nundo = 0; re_iundo = 0; re_snap(); re_view = 0; re_tsel = 0; if (re_nfiles < 0) re_scan(); re_opensay(); } else { re_rooms = 0; if (re_focus == 2) re_focus = 0; re_say("This room file cannot be read (empty or damaged).", WS_RED); } return 1; }   /* (the list closes: it covers the message) */   /* (a room of the list: up to 999) */
    if (code >= REH_FOLD * 1000 && code < REH_FOLD * 1000 + 1000) { re_toggle(code - REH_FOLD * 1000); return 1; }   /* a folder row: open / close */
    if (code >= REH_TN * 1000 && code < REH_TN * 1000 + 1000) { const int arg = code - REH_TN * 1000; if (!re_tn_read) re_tn_load();   /* TEST NIGEL: * 1000 + 900 + mode (Own values also opens the window), + 2 * row + (0 less, 1 more), + 800 = Done */
        if (arg >= 900 && arg <= 902) { const int m = arg - 900; if (m != re_tn.mode) { re_tn.mode = m; re_tn_save(); }
            if (m == 2) re_sayh("Test games start with %s of the last save in a test game.", WS_GOLD); else re_say(m == 0 ? "Test games start with the values of a new game." : "Test games start with your own values (all rooms).", WS_GOLD);
            return 1; }
        if (arg == 903) { if (re_tn.mode != 1) { re_tn.mode = 1; re_tn_save(); } re_tnpop = 1; re_tnrow = 0; return 1; }   /* (2026-12-19: the own values window opens on A / a click only, not while cycling) */
        if (arg == 800) { re_tnpop = 0; return 1; }
        re_tnrow = arg / 2; re_tn_step(arg / 2, (arg & 1) ? 1 : -1); return 1; }
    const int arg = code % 1000;   /* (bug test 2026-12-22: was 100 per kind; the 101st card of the scenery tab was read as the next kind = a tool that does not exist) */
    switch (kind) {
    case REH_FREN: if (arg < re_nfold) { re_renfold = arg; re_typing = 6; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_foldn[arg]); SDL_StartTextInput(); } return 1;
    case REH_FDELF: if (arg < re_nfold) { char nm[48]; snprintf(nm, sizeof nm, "%s", re_foldn[arg]); if (re_refolder(nm, "")) re_say("Folder removed: its rooms are now without a folder.", WS_GOLD); } return 1;
    case REH_FSET: if (!re_have && arg != 3) return 1;
        if (arg == 6 || arg == 7) { if (!re_m.indoor) { re_say("Light shafts come only in indoor rooms: set Light to Indoors first.", WS_GOLD); return 1; } if (re_m.shafts != arg - 6) { re_m.shafts = arg - 6; re_snap(); re_say(re_m.shafts ? "Light shafts on: beams of light from above, as in the dungeons." : "Light shafts off: no beams from above (houses).", WS_GOLD); } return 1; }   /* (2026-12-18) */
        if (arg == 13 || arg == 14) { int L2[512], n = 0, cur = 0; re_szsel = 9; for (int q = 0; q < re_nfiles; q++) if (re_froom[q] >= 0 && re_froom[q] != re_m.room) L2[n++] = re_froom[q];   /* the room above (2026-12-19) */
            for (int q = 0; q < n; q++) if (L2[q] == re_m.above) cur = q + 1; cur = (cur + (arg == 14 ? 1 : n)) % (n + 1); re_m.above = cur ? L2[cur - 1] : -1; re_snap();
            re_say(re_m.above >= 0 ? "Up there: climbing a ladder or riding a platform above the highest floor of this room leads into this room, at the same cell." : "No room above.", WS_GOLD); return 1; }
        if (arg == 11 || arg == 12) { int L2[512], n = 0, cur = 0; re_szsel = 8; for (int q = 0; q < re_nfiles; q++) if (re_froom[q] >= 0 && re_froom[q] != re_m.room) L2[n++] = re_froom[q];   /* the room below (2026-12-19): none -> each other own room of the list */
            for (int q = 0; q < n; q++) if (L2[q] == re_m.below) cur = q + 1; cur = (cur + (arg == 12 ? 1 : n)) % (n + 1); re_m.below = cur ? L2[cur - 1] : -1; re_snap();
            re_say(re_m.below >= 0 ? "A fall into a pit (a hole under a platform's path) leads into this room, at the same cell." : "No room below: after a fall {hero} is back on his last firm cell, one heart less.", WS_GOLD); return 1; }
        if (arg == 8 || arg == 9) { const int n = re_mus_n(); re_mus_take((re_mus_cur() + (arg == 9 ? 1 : n - 1)) % n); re_snap(); return 1; }   /* the room's music (2026-12-18): < > */
        if (arg == 10) { re_mdd = !re_mdd; re_mdsel = re_mus_cur(); if (re_mdd) re_mus_listen(re_mdsel); else lk_musmod_preview(NULL, 0); return 1; }   /* the music list: open / close */
        if (arg >= 20 && arg < 100) { const int k = re_mdtop + arg - 20; if (k == re_mdsel) { re_mus_take(k); re_snap(); re_mdd = 0; lk_musmod_preview(NULL, 0); } else { re_mdsel = k; re_mus_listen(k); } return 1; }   /* a click in the list: first listen, a second click takes it */
        if (arg == 4 || arg == 5) { if (re_m.indoor != arg - 4) { re_m.indoor = arg - 4; re_snap(); re_say(re_m.indoor ? "Indoors: no sun, no day and night, no clouds; soft light from above." : "Outdoors: sun, day and night and cloud shadows.", WS_GOLD); } return 1; }   /* indoor / outdoor (2026-12-18) */
        if (arg == 3) { re_typing = 5; re_tbuf[0] = 0; SDL_StartTextInput(); return 1; }   /* 'New folder ...' */
        if (arg == 2) { re_typing = 4; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_m.folder); SDL_StartTextInput(); return 1; }
        { int cur = 0; for (int q = 0; q < re_nfold; q++) if (!strcmp(re_foldn[q], re_m.folder)) cur = q + 1; cur = (cur + (arg ? 1 : re_nfold)) % (re_nfold + 1); re_setfolder(cur ? re_foldn[cur - 1] : ""); } return 1;   /* < > : no folder, then the folders in order */
    case REH_SC: return rs_hit(arg);
    case REH_CAT: if (arg == 99) { re_ddopen = !re_ddopen; return 1; }   /* the category line: open / close its list */
                  re_ddopen = 0; re_pin = 1; re_selx = -1; re_selt = -1; re_tpop = 0;   /* a click on a category opens the drawer */
                  re_tocat(arg); return 1;
    case REH_ITEM: re_item = arg; if (re_cat_sel == 0 && arg > 0) re_say("Back walls go on the back edges of the room (top left / top right).", WS_GOLD); if (re_cat_sel == 11) { const char *kn = re_items(11, arg); re_say(kn && atoi(kn + 3) == RE_WPH ? "Click a wall: one step higher; right click / eraser: one step lower." : "Click a wall to set it, click it again to take it away.", WS_GOLD); } if (re_cat_sel == 10 && re_cat && arg < re_cat->nhs) re_hsetkit(arg); if (re_cat_sel == 10 && re_hchurch()) re_say("Click where the middle of the church shall be.", WS_GOLD); else if (re_cat_sel == 10) { static const char *const H[5] = { "Drag a rectangle on the floor (pad: [A] on two corners). Click a house to change it.", "Click a wall to set a door, click the door to choose where it leads.", "Click a wall to set a window, click it again to take it away.", "Click the ridge of a roof to set wood, click it again to take it away.", "Click a wall or the roof to set it, click it again to take it away." }; re_say(lk_ws_trk(H[re_hpart() < 4 ? re_hpart() : 4]), WS_GOLD); } if (re_all && re_cat_sel != 5) { re_all = 0; re_focus = 0; }   /* a card on 'Show all' of a tab: taken, the page closes (2026-12-14) */ if (re_cat_sel == 3 && re_items(3, arg)) re_say(strcmp(re_items(3, arg), "exit") ? "Door: click a back wall; then choose where it leads." : "Click the room edge for a new exit, or an exit to change it.", WS_GOLD); if (re_cat_sel == 0 && re_items(0, arg)) { const char *it0 = re_items(0, arg); if (0) {} else if (!strncmp(it0, "bw:", 3)) re_say("Back walls go on the back edges of the room (top left / top right).", WS_GOLD); } if (re_cat_sel == 5 && re_cat && arg < re_cat->ng) { re_cvar[re_cardof[arg]] = arg - re_cfirst[re_cardof[arg]]; if (re_all) re_all = 0; } if (re_tool == 3 || re_tool == 4) re_tool = 0; return 1;
    case REH_TOOL: re_tool = arg; re_rect = 0; return 1;
    case REH_H: if (arg == 0) re_hsel = RE_HOLE; else re_hstep(arg == 1 ? -1 : 1); if (re_cat_sel != 0) { re_cat_sel = 0; re_item = 0; } return 1;   /* 0 = hole, 1 = lower, 2 = higher */
    case REH_LAY: re_lay[arg] = !re_lay[arg]; if (arg == 1) re_dirty = 1; if (arg == 4) re_view = 0; return 1;   /* (Plan: the view centres on the cursor again) */
    case REH_UNDO: re_undo_go(-1); return 1;
    case REH_REDO: re_undo_go(1); return 1;
    case REH_COLL: re_coll = !re_coll; return 1;
    case REH_TGT: re_tsel = arg; re_exit_retarget(); return 1;
    case REH_SIZE: re_resize(arg / 2 == 0 ? (arg & 1 ? 1 : -1) : 0, arg / 2 == 1 ? (arg & 1 ? 1 : -1) : 0); return 1;
    case REH_FNAME: if (re_fpi >= 0) { re_typing = 2; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_m.f[re_fpi].name); SDL_StartTextInput(); } return 1;
    case REH_FFACE: if (re_fpi >= 0) { re_fig *F = &re_m.f[re_fpi]; if (re_ischest(F)) { const int box = !strcmp(F->fig, "chest_box"); F->face = box ? (F->face == 1 ? 2 : 1) : (F->face == 0 ? 3 : 0); } else F->face = (F->face + (arg ? 1 : 3)) & 3; re_snap(); } return 1;   /* chests: only the two facings of their kind (wood NE / NW, box SE / SW) */
    case REH_FPG: if (re_fpi >= 0 && arg < re_m.f[re_fpi].npage) { re_typing = 3; re_tpage = arg; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_m.f[re_fpi].page[arg]); SDL_StartTextInput(); } return 1;
    case REH_FPADD: if (re_fpi >= 0 && re_isfoe(&re_m.f[re_fpi]) && re_m.f[re_fpi].fight) { re_fig *F = &re_m.f[re_fpi]; F->count += arg ? 1 : -1; if (F->count < 1) F->count = 1; if (F->count > 20) F->count = 20;   /* fighting enemies: Count (2026-12-16) */
        { int tot = 0; for (int i = 0; i < re_m.nf; i++) if (re_m.f[i].fight) tot += re_m.f[i].count > 0 ? re_m.f[i].count : 1; if (tot > 72) re_say("More than 72 enemies in this room: the ones past 72 are left out.", WS_RED); } re_snap(); return 1; }
    if (re_fpi >= 0 && re_ischest(&re_m.f[re_fpi])) { re_fig *F = &re_m.f[re_fpi]; F->after = !F->after; re_say(F->after ? "The chest appears when every enemy of the room (waves too) is defeated." : "The chest stands there from the start.", WS_GOLD); re_snap(); return 1; }   /* chests: appears when cleared (2026-12-16) */
    if (re_fpi >= 0 && re_m.f[re_fpi].npage < RE_FPG) { re_typing = 3; re_tpage = re_m.f[re_fpi].npage; re_tbuf[0] = 0; SDL_StartTextInput(); } return 1;
    case REH_FPDEL: if (re_fpi >= 0 && arg < re_m.f[re_fpi].npage) { re_fig *F = &re_m.f[re_fpi]; for (int k = arg; k + 1 < F->npage; k++) memcpy(F->page[k], F->page[k + 1], sizeof F->page[0]); F->npage--; re_snap(); } return 1;
    case REH_FDEL: if (re_fpi >= 0 && re_fpi < re_m.nf) { memmove(&re_m.f[re_fpi], &re_m.f[re_fpi + 1], (size_t)(re_m.nf - re_fpi - 1) * sizeof re_m.f[0]); re_m.nf--; re_fpi = -1; re_fpop = 0; re_snap(); re_say("Figure taken out.", WS_GREEN); } return 1;
    case REH_FOK: re_fpop = 0; return 1;
    case REH_HS: return re_hhit(arg);
    case REH_PL: if (re_ppi >= 0 && re_ppi < re_m.nf) { re_fig *P = &re_m.f[re_ppi];   /* the platform window (2026-12-19) */
        switch (arg) {
        case 0: case 1: P->ph += arg ? 1 : -1; if (P->ph < 0) P->ph = 0; if (P->ph > 15) P->ph = 15; re_pprow = 0; break;
        case 2: re_ppop = 0; re_padd = re_ppi; re_say("Click the cells it moves to, one after another. B = done.", WS_GOLD); return 1;
        case 3: case 4: if (!P->np) { P->pt[0][0] = P->x; P->pt[0][1] = P->y; P->pt[0][2] = P->ph; P->np = 1; }   /* (no waypoints yet: the end height makes it go up / down on its own cell, user 2026-12-19) */
            { int *h = &P->pt[P->np - 1][2]; *h += arg == 4 ? 1 : -1; if (*h < 0) *h = 0; if (*h > 15) *h = 15; if (P->np == 1 && P->pt[0][0] == P->x && P->pt[0][1] == P->y && *h == P->ph) P->np = 0; } re_pprow = 2; break;
        case 5: if (P->np) P->np--; re_pprow = 3; break;
        case 6: case 7: P->pwait += arg == 7 ? 15 : -15; if (P->pwait < 0) P->pwait = 0; if (P->pwait > 255) P->pwait = 255; re_pprow = 4; break;
        case 8: P->ploop = !P->ploop; re_pprow = 5; break;
        case 9: P->pspd = P->pspd > 1 ? 1 : 2; re_pprow = 6; break;
        case 10: memmove(&re_m.f[re_ppi], &re_m.f[re_ppi + 1], (size_t)(re_m.nf - re_ppi - 1) * sizeof re_m.f[0]); re_m.nf--; re_ppi = -1; re_ppop = 0; re_snap(); re_say("Platform deleted.", WS_GREEN); return 1;
        case 11: re_ppop = 0; return 1; }
        re_snap(); } return 1;

    case REH_FMOVE: if (re_fpi >= 0 && re_ischest(&re_m.f[re_fpi]) && arg >= 10) { re_fig *F = &re_m.f[re_fpi]; re_fprow = 2;   /* the content list (2026-12-20): 10 = open / close, 20.. = a row */
            if (arg == 10) { re_cdd = !re_cdd; re_cdsel = re_chpos(F); return 1; }
            { const int k = re_cdtop + arg - 20; if (k >= 0 && k < RE_CHN) re_chset(F, k); re_cdd = 0; } return 1; }
        if (re_fpi >= 0) { re_fig *F = &re_m.f[re_fpi]; if (re_ischest(F)) re_chstep(F, arg ? 1 : -1); else if (re_isfoe(F)) re_foestep(F, arg ? 1 : -1); else re_mvstep(F, arg ? 1 : -1); } return 1;   /* stands still -> walks (1) -> fast (2) -> runs (4) -> races (8) (2026-12-13) */
    case REH_FAREA: if (re_fpi >= 0 && re_isfoe(&re_m.f[re_fpi]) && re_m.f[re_fpi].fight) { re_fig *F = &re_m.f[re_fpi]; F->wave = (F->wave + (arg ? 1 : 9)) % 10; re_snap(); return 1; }   /* fighting enemies: Comes = from the start / wave 1..9 (2026-12-16) */
    if (re_fpi >= 0 && re_ischest(&re_m.f[re_fpi])) { re_fig *F = &re_m.f[re_fpi]; if (arg == 2) { if (F->gold > 0) { re_typing = 7; snprintf(re_tbuf, sizeof re_tbuf, "%d", F->gold); SDL_StartTextInput(); } } else re_goldstep(F, arg ? 1 : -1); return 1; }   /* chests: gold amount (2026-12-16) */
    if (re_fpi >= 0) { re_fig *F = &re_m.f[re_fpi]; F->area += arg ? 1 : -1; if (F->area < 1) F->area = 1; if (F->area > 6) F->area = 6; re_snap(); } return 1;
    case REH_XT: re_tsel = arg; re_exit_retarget(); re_xpop = 0; return 1;   /* a target row in the exit window: take it, close */
    case REH_XOK: re_xpop = 0; return 1;
    case REH_TACT: if (re_selt >= 0 && re_selt < re_m.nt && arg >= 50 && arg <= 59) { re_trig *T = &re_m.t[re_selt]; re_tprow = 0; if (arg == 59) return 1;   /* ONE action (user 2026-12-18): < > = none, then the actions in order */
            int act = -1; for (int k = 0; k < RE_NTACT; k++) if (T->acts >> k & 1) { act = k; break; } act = (act + 1 + (arg == 51 ? 1 : RE_NTACT)) % (RE_NTACT + 1) - 1; T->acts = act >= 0 ? 1 << act : 0; re_snap(); return 1; }
        if (re_selt >= 0 && re_selt < re_m.nt && arg < RE_NTACT) { re_trig *T = &re_m.t[re_selt]; T->acts = (T->acts >> arg & 1) ? 0 : 1 << arg; re_tprow = 0; re_snap();   /* trigger areas (2026-12-18) */
        re_say("Trigger area changed.", WS_GREEN); } return 1;   /* (the window itself shows when the area does nothing / starts nothing) */
    case REH_TDEL: if (re_selt >= 0 && re_selt < re_m.nt) { re_tdel(re_selt); re_snap(); re_say("Trigger area deleted.", WS_GREEN); } return 1;
    case REH_TOK: re_tpop = 0; return 1;
    case REH_TPG: if (re_selt >= 0 && re_selt < re_m.nt && arg <= re_m.t[re_selt].npage && arg < RE_FPG) { re_trig *T = &re_m.t[re_selt]; re_typing = 9; re_tpage = arg; re_tprow = RE_NTACT + 1 + (T->plate > 0) + arg;   /* a 'text' page (2026-12-18): type it (arg = npage: a new one) */
        if (arg < T->npage) snprintf(re_tbuf, sizeof re_tbuf, "%s", T->page[arg]); else re_tbuf[0] = 0; SDL_StartTextInput(); } return 1;
    case REH_TPDEL: if (re_selt >= 0 && re_selt < re_m.nt && arg < re_m.t[re_selt].npage) { re_trig *T = &re_m.t[re_selt]; for (int k = arg; k + 1 < T->npage; k++) memcpy(T->page[k], T->page[k + 1], sizeof T->page[0]); T->npage--; re_snap(); } return 1;
    case REH_TSW: if (re_selt >= 0 && re_selt < re_m.nt) { re_trig *T = &re_m.t[re_selt]; re_tprow = RE_NTACT;
        if (T->acts & re_tbit("fight")) { const int nx = re_nshut(); int nl = 0; for (int i = 0; i < re_m.ne; i++) nl += re_m.e[i].lock && !re_m.e[i].hd;   /* a fight: the row 'Shuts exits' (2026-12-19, user): right = all exits, left = none, A = flip */
            if (!nx) return 1; const int on = arg == 1 ? 1 : arg == 0 ? 0 : nl < nx; for (int i = 0; i < re_m.ne; i++) re_m.e[i].lock = on && !re_m.e[i].hd;
            re_say(on ? "Iron gates shut every exit in this fight until every enemy is defeated." : "No exit shuts in this fight.", on ? WS_GOLD : WS_GREEN); re_snap(); return 1; }   /* the switch of a trigger area / floor switch (2026-12-18): < > choose, a click on the name = rename */
        if (T->acts & re_tbit("scene")) { rs_scstep(&T->scene, arg == 0 ? -1 : 1); re_snap(); return 1; }
        if (!(T->acts & (re_tbit("switch_on") | re_tbit("switch_off")))) return 1;   /* (bug test 2026-12-22: the greyed row; the pad could still give a text area a switch) */
        if (arg == 2 && T->swp > 0) { re_typing = 8; re_tswn = T->swp - 1; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_sw_name(re_tswn)); SDL_StartTextInput(); return 1; }
        re_sw_step(&T->swp, NULL, arg == 0 ? -1 : 1); re_snap(); } return 1;
    case REH_THOLD: if (re_selt >= 0 && re_selt < re_m.nt) { re_trig *T = &re_m.t[re_selt]; re_tprow = RE_NTACT + 1; if (arg == 9) return 1; T->hold = ((T->hold < 0 || T->hold > 2 ? 0 : T->hold) + (arg == 1 ? 1 : 2)) % 3; re_snap(); } return 1;   /* the floor switch's kind (2026-12-18): 0 stays on, 1 only while pressed, 2 toggles */
    case REH_XSW: if (re_selx >= 0 && re_selx < re_m.ne) { re_exit *q = &re_m.e[re_selx];   /* an exit that is open only while a switch is on / off (2026-12-18) */
        if (q->key) return 1;   /* (2026-12-20) a key door keeps its own switch */
        if (arg == 2 && q->swp > 0) { re_typing = 8; re_tswn = q->swp - 1; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_sw_name(re_tswn)); SDL_StartTextInput(); return 1; }
        re_sw_step(&q->swp, &q->swoff, arg == 0 ? -1 : 1); if (q->swp > 0) re_say("An iron gate stands in this exit while the switch is not as chosen.", WS_GOLD); re_snap(); } return 1;
    case REH_FSW: if (re_fpi >= 0 && re_fpi < re_m.nf) { re_fig *F = &re_m.f[re_fpi]; const int per = !re_ischest(F); re_fprow = per ? 4 : 5; if (per && (re_isfoe(F) && F->fight)) return 1;
        const int ar = per && arg == 2 && F->swp <= 0 ? 1 : arg; if (per && ar < 2 && (F->hid || F->swp <= 0)) { if (F->hid) { F->hid = 0; if (ar == 1) re_sw_step(&F->swp, &F->swoff, 1); } else if (ar == 1) F->hid = 1; else re_sw_step(&F->swp, &F->swoff, -1); re_snap(); return 1; }   /* always -> when a scene shows it -> the switches */   /* a chest shown only while a switch is on / off (2026-12-18) */
        if (arg == 2 && F->swp > 0) { re_typing = 8; re_tswn = F->swp - 1; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_sw_name(re_tswn)); SDL_StartTextInput(); return 1; }
        re_sw_step(&F->swp, &F->swoff, arg == 0 ? -1 : 1); re_snap(); } return 1;
    case REH_XKEY: if (re_selx >= 0 && re_selx < re_m.ne) { re_exit *q = &re_m.e[re_selx];   /* a key door (2026-12-19): its own new switch; the key (ItemUseKey on the floor cell in front) turns it on */
        if (q->hd) return 1;   /* (a house door has no gate / key) */
        if (q->key) { q->key = 0; q->swp = q->swk; q->swoff = q->swkoff;   /* (bug test 2026-12-22: the switch chosen before comes back) */ re_say("Key door removed.", WS_GREEN); }
        else { const char *kd = lk_ws_tr("Key door"); const size_t kl = strlen(kd); int v = -1, nk = 0; if (!re_swl) re_sw_io(0);
            for (int w2 = 0; w2 < 208 && v < 0; w2++) if (re_swn[w2][0] && !strncmp(re_swn[w2], kd, kl) && !re_sw_inuse(w2, re_selx)) v = w2;   /* (2026-12-20) a key door switch nothing uses any more (Key door On -> Off -> On) is taken again */
            if (v < 0) { v = re_sw_new(); if (v < 0) return 1; for (int w2 = 0; w2 < 208; w2++) if (w2 != v && re_swn[w2][0] && !strncmp(re_swn[w2], kd, kl)) nk++;
                snprintf(re_swn[v], sizeof re_swn[v], "%s %d", kd, nk + 1); re_sw_io(1); }
            q = &re_m.e[re_selx]; q->swk = q->swp; q->swkoff = q->swoff; q->key = 1; q->swp = v + 1; q->swoff = 0;
            re_say("Key door: the door stands in this exit until {hero} opens it with a key (a chest can hold one).", WS_GOLD); }
        re_snap(); } return 1;
    case REH_XLOCK: if (re_selx >= 0 && re_selx < re_m.ne && !re_m.e[re_selx].hd) { re_m.e[re_selx].lock = !re_m.e[re_selx].lock;   /* 2026-12-16: shut until the room is cleared */
        if (re_m.e[re_selx].lock) { int nfo = 0; for (int i = 0; i < re_m.nf; i++) nfo += re_m.f[i].fight; re_say(nfo ? "Locked: an iron gate stands in this exit until every enemy of the room (waves too) is defeated. The room remembers it." : "Locked: an iron gate stands in this exit until every enemy is defeated - this room has no fighting enemies yet, so it stays open.", WS_GOLD); }
        re_snap(); } return 1;
    case REH_DELX: re_xpop = 0; if (re_selx >= 0 && re_selx < re_m.ne) { re_door_of_exit(re_selx); memmove(&re_m.e[re_selx], &re_m.e[re_selx + 1], (size_t)(re_m.ne - re_selx - 1) * sizeof re_m.e[0]); re_m.ne--; re_selx = -1; re_snap(); re_say("Exit deleted.", WS_GREEN); } return 1;
    case REH_NAME: re_typing = 1; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_m.name); SDL_StartTextInput(); return 1;
    case REH_END: return lk_or_end_test() ? -1 : 1;   /* -1 = the workshop closes, Nigel goes back */
    case REH_GRP: if (arg == 99) re_gview = -1; else { re_gview = arg; if (!(re_item >= 0 && re_cat && re_item < re_cat->ng && re_cat->gr[re_item].group == arg)) for (int c = 0; c < re_ncards; c++) if (re_cat->gr[re_cfirst[c]].group == arg) { re_item = re_card_shown(c); break; } } if (re_tool == 3 || re_tool == 4) re_tool = 0; return 1;
    case REH_REC: if (arg < re_nrec) { re_item = re_rec[arg]; re_cat_sel = 5; if (re_tool == 3 || re_tool == 4) re_tool = 0; } return 1;
    case REH_VAR: { const int c = arg / 2; if (c >= re_ncards) return 1; const int cur = re_card_shown(c) - re_cfirst[c], nv = (cur + (arg & 1 ? 1 : -1) + re_ccount[c]) % re_ccount[c]; re_cvar[c] = nv; re_item = re_cfirst[c] + nv; re_cat_sel = 5; return 1; }
    case REH_ALL: if (arg >= 19 && arg < 20 + RE_NOG) { re_ogrp = arg - 20; if (!re_cardvis(1, re_item)) for (int q = 0; re_items(1, q); q++) if (re_cardvis(1, q)) { re_item = q; break; } return 1; }   /* the Objects filter (2026-12-19) */
                  re_all = arg == 0; re_alast = -1; return 1;   /* 'Show all' of the tab shown (2026-12-14) */
    case REH_AREA: re_area = arg - 1; return 1;
    case REH_ROOMS: re_hpop = 0; re_hoi = -1; if (arg == 1) { re_setw = !re_setw; re_rooms = 0; re_mdd = 0; re_focus = re_setw ? 3 : 0; lk_musmod_preview(NULL, 0); return 1; }   /* the room settings window (2026-12-18) */
                    if (arg == 2) { re_setw = 0; re_mdd = 0; if (re_focus == 3) re_focus = 0; lk_musmod_preview(NULL, 0); return 1; }
                    if (arg >= 10 && arg < 20) { re_szsel = arg - 10; return 1; }
                    re_rooms = !re_rooms; re_setw = 0; if (re_focus == 2) { re_focus = 0; re_rooms = 0; } return 1;
    case REH_TEST: return re_test(0) ? -1 : 1;
    case REH_CLOSE: return -1;   /* the workshop closes */
    case REH_START: if (re_have) { if (re_startroom == re_m.room) { re_start_set(-1); re_say("No start room: 'Test room' starts in the room you edit.", WS_GOLD); } else { re_start_set(re_m.room); re_say("Start room set: 'Test room' always starts here.", WS_GREEN); } } return 1;
    case REH_PIN: re_pin = !re_pin; return 1;
    case REH_NEW: re_rooms = re_focus = 0; re_newroom(); re_nundo = 0; re_iundo = 0; re_snap(); re_view = 0; re_fsel = -1; re_tsel = 0; return 1;
    }
    return 0;
}
static int re_test(int scene_checked) {   /* START: save, compose in the game; 1 = the workshop closes and Nigel goes there (2026-12-09, user: START showed only 'Saved',
                               one had to close the workshop AND the Start menu by hand; now the workshop closes itself and func_table.c lk_or_autoback closes the menu) */
    char p[900]; extern int lk_or_test(const char *json);
    if (!re_retry() || (!scene_checked && !re_links(0, 0))) return 0;
    if (!re_save(p, sizeof p)) { re_say("Could not save!", WS_RED); return 0; }
    { extern void lk_fo_forget(int f); if (re_m.cflag >= 0) lk_fo_forget(re_m.cflag); for (int i = 0; i < re_m.nf; i++) if (re_ischest(&re_m.f[i]) && re_m.f[i].mark >= 0) lk_fo_forget(re_m.f[i].mark);
      for (int i = 0; i < re_m.nt; i++) if (re_m.t[i].swp > 0) lk_fo_forget(re_m.t[i].swp - 1); for (int i = 0; i < re_m.ne; i++) if (re_m.e[i].swp > 0) lk_fo_forget(re_m.e[i].swp - 1); for (int i = 0; i < re_m.nf; i++) if (re_m.f[i].swp > 0) lk_fo_forget(re_m.f[i].swp - 1); }   /* (2026-12-18: the room's switches start off in a test) */   /* 2026-12-16: a test from the editor starts the room uncleared and its chests full (else a room cleared / a chest opened once in this session stayed so; chests: bug test) */
    { const int rc = lk_or_test(p);
      if (rc == -2) { re_say("Saved. Load a game first to test the room.", WS_GOLD); return 0; }   /* file select: no game running yet */
      if (rc < 0) { re_say("The room could not be built (see the console).", WS_RED); return 0; } }
    return 1;
}
static int lk_re_mouse(const SDL_Event *ev);
static int re_input_core(uint32_t ed, uint32_t cur, int kdown, uint32_t ve) {   /* one pass of the page loop: 1 = draw again */
    if (re_bhold) { const Uint8 *ks = SDL_GetKeyboardState(NULL);
        if ((lk_ws_vprev & 2u) || ks[SDL_SCANCODE_ESCAPE]) { if (SDL_GetTicks() - re_bt >= 900) { re_bhold = 0; return re_retry() ? -1 : 1; } return 0; }   /* held long enough: the workshop closes */
        re_bhold = 0; }
    if (re_wheel_hold) {   /* the Tool button is (was) held */
        if (lk_ws_vprev & 8u) {
            if (!re_wheel && SDL_GetTicks() - re_wheel_t >= 250) { re_wheel = 1; return 1; }
            if (re_wheel) { const int U = cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1, D = cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1, L = cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1, R = cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1;
                const int dx = R - L, dy = D - U; int h = re_wheel_hover;
                if (dx || dy) { const double an = atan2((double)dy, (double)dx) * 180.0 / 3.14159265; double best = 1e9; for (int i = 0; i < 6; i++) { double d = fabs(fmod(an - re_wheel_ang(i) + 540.0, 360.0) - 180.0); if (d < best) { best = d; h = i; } } }
                if (h != re_wheel_hover) { re_wheel_hover = h; return 1; } }
            return 0; }
        re_wheel_hold = 0;   /* released */
        if (re_wheel) { re_wheel = 0; if (re_wheel_hover == 5) re_undo_go(-1); else if (re_wheel_hover >= 0) re_tool = re_wheel_hover; } else re_tool = (re_tool + 1) % 5;   /* wheel item 5 = Undo */
        re_wheel_hover = -1; re_rect = 0; return 1; }
    int rd = 0;
    if (re_tdrag && !(SDL_GetMouseState(NULL, NULL) & SDL_BUTTON_LMASK)) { re_tdrag = 0;   /* a trigger area dragged (2026-12-18): the workshop loop passes no button-up, so the release is seen here (mouse and touch) */
        if (re_rect && re_hdrag() && (re_cx != re_rx || re_cy != re_ry)) { re_hp.on = 0; re_apply(re_cx, re_cy, 0); }
        else if (re_tclick >= 0 && re_tclick < re_m.nt) { re_rect = 0; re_selt = re_tclick; re_tpop = 1; re_tprow = 0; re_msg[0] = 0; }   /* pressed and released on an area = its window */
        re_tclick = -1; return 1; }
    if (re_from_room < 0) { extern uint8_t bus_read8(uint32_t a); re_from_room = bus_read8(0xFF1204) << 8 | bus_read8(0xFF1205); re_from_x = bus_read8(0xFF5400); re_from_y = bus_read8(0xFF5401); if (re_from_room > 815) re_from_room = -1; }
    if (re_typing) { if (ve & 1u) { lk_re_typedone(1); return 1; } if (ve & 2u) { lk_re_typedone(0); return 1; } return re_poll(); }
    {   /* 2026-12-10 (user: the left side could not be used with the pad): R2 = next area (room -> palette -> room list), L2 held + up / down = floor height, + left / right = zoom */
        const uint32_t U = 1u << SDL_CONTROLLER_BUTTON_DPAD_UP, D = 1u << SDL_CONTROLLER_BUTTON_DPAD_DOWN, Lf = 1u << SDL_CONTROLLER_BUTTON_DPAD_LEFT, Rt = 1u << SDL_CONTROLLER_BUTTON_DPAD_RIGHT;
        if (re_actions) {
            if (ed & (U | D)) { re_action_row = (re_action_row + ((ed & D) ? 1 : 3)) % 4; re_rdelarm = -1; return 1; }
            if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) {
                const int ids[] = { REH_RCOPY, REH_START, REH_RDEL, REH_ACTIONS };
                return re_hit(ids[re_action_row] * 1000);
            }
            return re_poll();
        }
        if ((ed & (1u << SDL_CONTROLLER_BUTTON_BACK)) || kdown == SDL_SCANCODE_C) { if (re_all) { re_all = 0; return 1; } re_all = 1; re_alast = -1; re_rooms = 0; if (re_focus == 2) re_focus = 0; if (re_cat_sel == 5 && re_cat && re_item >= re_cat->ng) re_item = 0; return 1; }   /* SELECT = 'Show all' of the tab shown (user 2026-12-14: always the tab I am in, not only the grounds), from every area (bug test 2026-12-11: not from the drawer / room list) */
        if (re_setw && re_focus != 3) re_focus = 3;   /* 2026-12-19 (user: an open window owns the D-pad): the room settings opened by a click get the pad too */
        if (re_ddopen) { if (ed & (U | D)) { re_hit(REH_CAT * 1000 + re_catstep((ed & D) ? 1 : -1)); re_ddopen = 1; return 1; } if ((ve & 3u) || (ed & (Lf | Rt))) { re_ddopen = 0; return 1; } return re_poll(); }   /* the open category list: up / down = category, A / B / left / right = close */
        if (re_fpop && re_fpi >= 0 && re_fpi < re_m.nf) {   /* the figure window has the pad: up / down = row, left / right = facing (on its row), A = edit / add / delete / done, X = delete the page; B closes */
            if (re_cdd && re_ischest(&re_m.f[re_fpi])) {   /* the content list (2026-12-20): up / down (left / right = 10 rows), A = take, B = close (lk_re_back) */
                if (ed & (U | D | Lf | Rt)) { const int st = (ed & (Lf | Rt)) ? 10 : 1; re_cdsel += (ed & (D | Rt)) ? st : -st; if (re_cdsel < 0) re_cdsel = 0; if (re_cdsel >= RE_CHN) re_cdsel = RE_CHN - 1; return 1; }
                if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) { re_chset(&re_m.f[re_fpi], re_cdsel); re_cdd = 0; return 1; }
                return re_poll(); }
            const re_fig *F = &re_m.f[re_fpi]; const int npg = (re_ischest(F) || (re_isfoe(F) && F->fight)) ? 0 : F->npage, per = !re_ischest(F) && !(re_isfoe(F) && F->fight), p0 = 4 + per, nr = p0 + npg + (npg < RE_FPG ? 1 : 0) + (re_ischest(F) ? 1 : 0) + 2, r = re_fprow;
            if (per && r == 4) { if (ed & (Lf | Rt)) return re_hit(REH_FSW * 1000 + ((ed & Rt) ? 1 : 0)); if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) return re_hit(REH_FSW * 1000 + 2); }   /* (chests: row 5 = the switch, 2026-12-18) */   /* (chests / fighting enemies: row 4 = their own row, no text pages) */
            if (ed & U) { if (re_fprow > 0) re_fprow--; return 1; } if (ed & D) { if (re_fprow + 1 < nr) re_fprow++; return 1; }
            if ((ed & (Lf | Rt)) && r == 1) return re_hit(REH_FFACE * 1000 + ((ed & Rt) ? 1 : 0)); if ((ed & (Lf | Rt)) && r == 2) return re_hit(REH_FMOVE * 1000 + ((ed & Rt) ? 1 : 0)); if ((ed & (Lf | Rt)) && r == 3) return re_hit(REH_FAREA * 1000 + ((ed & Rt) ? 1 : 0));
            if ((ed & (Lf | Rt)) && r == 4 && re_isfoe(F) && F->fight) return re_hit(REH_FPADD * 1000 + ((ed & Rt) ? 1 : 0));   /* Count */
            if ((ed & (Lf | Rt)) && r == 5 && re_ischest(F)) return re_hit(REH_FSW * 1000 + ((ed & Rt) ? 1 : 0));   /* the chest's switch */
            if (((ve & 1u) || kdown == SDL_SCANCODE_RETURN) && r == 5 && re_ischest(F)) return re_hit(REH_FSW * 1000 + 2);
            if ((ed & (Lf | Rt)) && r == nr - 2) { re_fprow = nr - 1; return 1; } if ((ed & Lf) && r == nr - 1) { re_fprow = nr - 2; return 1; }
            if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) { if (r == 0) return re_hit(REH_FNAME * 1000); if (r == 3 && re_ischest(F)) return re_hit(REH_FAREA * 1000 + 2); if (r == 3 && re_isfoe(F) && F->fight) return re_hit(REH_FAREA * 1000 + 1); if (r == 1 || r == 3) return 1; if (r == 2) return re_hit(REH_FMOVE * 1000 + (re_ischest(F) ? 10 : 1)); if (r >= p0 && r < p0 + npg) return re_hit(REH_FPG * 1000 + r - p0);
                if (r == 4 && re_isfoe(F) && F->fight) return re_hit(REH_FPADD * 1000 + 1); if (npg < RE_FPG && r == p0 + npg) return re_hit(REH_FPADD * 1000); if (r == nr - 2) return re_hit(REH_FDEL * 1000); return re_hit(REH_FOK * 1000); }
            if ((ve & 4u) && r >= p0 && r < p0 + npg) return re_hit(REH_FPDEL * 1000 + r - p0);
            return re_poll(); }
        if (re_hpop && re_hoi >= 0 && re_hoi < re_m.nh) {   /* the house window has the pad (2026-12-21) */
            const int NR = re_hrows(&re_m.ho[re_hoi]); if (ed & U) { if (re_hprow > 0) re_hprow--; return 1; } if (ed & D) { if (re_hprow < NR + 1) re_hprow++; return 1; }
            if (ed & (Lf | Rt)) { if (re_hprow >= NR) { re_hprow = (ed & Rt) ? NR + 1 : NR; return 1; } return re_hit(REH_HS * 1000 + 2 * re_hprow + ((ed & Rt) ? 1 : 0)); }
            if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) return re_hit(REH_HS * 1000 + (re_hprow == NR ? 10 : re_hprow == NR + 1 ? 11 : 2 * re_hprow + 1));
            if (ve & 4u) return re_hit(REH_HS * 1000 + 10);
            return re_poll(); }
        if (re_ppop && re_ppi >= 0 && re_ppi < re_m.nf) {   /* the platform window has the pad (2026-12-19): up / down = row, left / right = value, A = the row's action / Delete / Done */
            static const int L[7] = { 0, -1, 3, -1, 6, 8, 9 }, Rr[7] = { 1, -1, 4, -1, 7, 8, 9 }, A[9] = { 1, 2, 4, 5, 7, 8, 9, 10, 11 };
            if (ed & U) { if (re_pprow > 0) re_pprow--; return 1; } if (ed & D) { if (re_pprow < 8) re_pprow++; return 1; }
            if ((ed & Lf) && re_pprow == 8) { re_pprow = 7; return 1; } if ((ed & Rt) && re_pprow == 7) { re_pprow = 8; return 1; }
            if ((ed & (Lf | Rt)) && re_pprow < 7) { const int a = (ed & Rt) ? Rr[re_pprow] : L[re_pprow]; return a >= 0 ? re_hit(REH_PL * 1000 + a) : 1; }
            if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) return re_hit(REH_PL * 1000 + A[re_pprow]);
            return re_poll(); }
        if (re_tpop && re_selt >= 0 && re_selt < re_m.nt) {   /* the trigger window has the pad (2026-12-18): up / down = row (actions, Delete area, Done), left / right on the buttons, A = switch / press, X = delete the area; B closes (lk_re_back) */
            const re_trig *TT = &re_m.t[re_selt]; const int pl = TT->plate > 0, r0 = RE_NTACT + 1 + pl, ntx = (TT->acts & re_tbit("text")) ? TT->npage + (TT->npage < RE_FPG) : 0, nr = r0 + ntx + 2;   /* (2026-12-18: + the switch row, floor switches + 'only while standing on it', the 'text' page rows) */
            if (re_tprow >= nr) re_tprow = nr - 1;   /* (the page rows go when 'text' is switched off) */
            if (re_tprow > 0 && re_tprow < RE_NTACT) re_tprow = 0;   /* (2026-12-18: one Action line = row 0; rows 1 .. RE_NTACT - 1 are gone) */
            { int vis[64], nv = 0, cur = 0; if (pl) vis[nv++] = RE_NTACT + 1; vis[nv++] = 0; vis[nv++] = RE_NTACT; for (int r = r0; r < nr && nv < 64; r++) vis[nv++] = r;   /* the lines as shown: Kind, Action, Switch, pages, Delete, Done */
              for (int k = 0; k < nv; k++) if (vis[k] == re_tprow) cur = k;
              if (ed & U) { if (cur > 0) re_tprow = vis[cur - 1]; return 1; } if (ed & D) { if (cur + 1 < nv) re_tprow = vis[cur + 1]; return 1; } }
            if ((ed & Rt) && re_tprow == nr - 2) { re_tprow = nr - 1; return 1; } if ((ed & Lf) && re_tprow == nr - 1) { re_tprow = nr - 2; return 1; }
            if ((ed & (Lf | Rt)) && re_tprow < RE_NTACT) return re_hit(REH_TACT * 1000 + ((ed & Rt) ? 51 : 50));
            if ((ed & (Lf | Rt)) && re_tprow == RE_NTACT) return re_hit(REH_TSW * 1000 + ((ed & Rt) ? 1 : 0));
            if ((ed & (Lf | Rt)) && pl && re_tprow == RE_NTACT + 1) return re_hit(REH_THOLD * 1000 + ((ed & Rt) ? 1 : 0));
            if (ntx && re_tprow >= r0 && re_tprow < r0 + ntx) { if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) return re_hit(REH_TPG * 1000 + re_tprow - r0); if ((ve & 4u) && re_tprow - r0 < TT->npage) return re_hit(REH_TPDEL * 1000 + re_tprow - r0); return re_poll(); }   /* a 'text' page: A = type, X = delete the page */
            if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) return re_hit((re_tprow < RE_NTACT ? REH_TACT * 1000 + 51 : re_tprow == RE_NTACT ? REH_TSW * 1000 + 2 : pl && re_tprow == RE_NTACT + 1 ? REH_THOLD * 1000 + 1 : re_tprow == nr - 2 ? REH_TDEL * 1000 : REH_TOK * 1000));
            if (ve & 4u) return re_hit(REH_TDEL * 1000);
            return re_poll(); }
        if (re_tnpop) {   /* the Test Nigel window has the pad: up / down = row, left / right = value, A / B = done */
            const int nr = 6 + RE_TNI + 1;
            if (ed & U) { re_tnrow = (re_tnrow + nr - 1) % nr; return 1; } if (ed & D) { re_tnrow = (re_tnrow + 1) % nr; return 1; }
            if ((ed & (Lf | Rt)) && re_tnrow < nr - 1) return re_hit(REH_TN * 1000 + 2 * re_tnrow + ((ed & Rt) ? 1 : 0));
            if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) { if (re_tnrow == nr - 1) return re_hit(REH_TN * 1000 + 800); return re_hit(REH_TN * 1000 + 2 * re_tnrow + 1); }
            return re_poll(); }
        if (re_xpop && re_selx >= 0) {   /* the exit window has the pad: up / down = target row, A = take it (window closes), X = delete the exit; B closes (lk_re_back) */
            char nb[96]; int n = 0; while (n < 200 && re_target_name(n, nb, sizeof nb)) n++;
            if (ed & U) { if (re_tsel > 0) re_tsel--; return 1; } if (ed & D) { if (re_tsel + 1 < n) re_tsel++; return 1; }
            if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN) return re_hit(REH_XT * 1000 + re_tsel);
            if (ve & 4u) return re_hit(REH_DELX * 1000);
            if (ve & 8u) { const re_exit *qq = &re_m.e[re_selx]; if (qq->key) return re_hit(REH_XKEY * 1000); if (qq->lock) { re_hit(REH_XLOCK * 1000); return re_hit(REH_XKEY * 1000); } return re_hit(REH_XLOCK * 1000); }   /* Y: off -> iron gate in fights -> key door -> off (2026-12-16; key door 2026-12-19) */
            if (ed & (Lf | Rt)) return re_hit(REH_XSW * 1000 + ((ed & Rt) ? 1 : 0));   /* left / right: the switch it waits for (2026-12-18) */
            return re_poll(); }
        if ((ed & (1u << 30)) && !re_setw) { re_focus = (re_focus + 1) % 4; if (re_focus == 2) {
                re_lsel = 0;
                for (int row = 0; row < re_nrow; row++) if (re_rowk[row] >= 0 && re_froom[re_rowk[row]] == re_m.room) re_lsel = row;
                if (re_lsel < re_ftop || re_lsel >= re_ftop + re_lrows) re_ftop = re_lsel;
            } return 1; }
        if (cur & (1u << 29)) { if (ed & U) re_hstep(1); else if (ed & D) re_hstep(-1); else if (ed & Lf) re_zoom(1); else if (ed & Rt) re_zoom(-1); else return re_poll(); if (re_cat_sel != 0 && (ed & (U | D))) { re_cat_sel = 0; re_item = 0; } return 1; }
        if (re_all && re_cat && re_cat_sel != 5) {   /* 'Show all' of another tab (2026-12-14): the cards in a grid, left / right / up / down = card, A = take it, B / SELECT = close */
            int n = 0; while (re_items(re_cat_sel, n)) n++;
            if (n && (ed & (Lf | Rt))) { re_item = (re_item + ((ed & Rt) ? 1 : -1) + n) % n; return 1; }
            if (n && (ed & (U | D))) { const int k = re_item + ((ed & D) ? re_anc : -re_anc); if (k >= 0 && k < n) re_item = k; else if (ed & D) re_item = n - 1; else re_item = 0; return 1; }
            if ((ve & 1u) || (ed & (1u << SDL_CONTROLLER_BUTTON_BACK)) || kdown == SDL_SCANCODE_C || kdown == SDL_SCANCODE_RETURN) { re_all = 0; re_focus = 0; return 1; }
            return re_poll(); }
        if (re_all && re_cat) {   /* 'Show all': left / right = ground (filtered), up / down = group, Y = next area, A = take it, B / SELECT = close */
            int vis[RE_MAXG], nv = 0, cur = -1; for (int g = 0; g < re_cat->ngrp; g++) for (int i = 0; i < re_cat->ng && i < RE_MAXG; i++) if (re_cat->gr[i].group == g && (re_area < 0 || re_cat->gr[i].area == re_area)) { if (i == re_item) cur = nv; vis[nv++] = i; }
            if (ed & (Lf | Rt)) { if (nv) { cur = cur < 0 ? 0 : (cur + ((ed & Rt) ? 1 : -1) + nv) % nv; re_item = vis[cur]; re_cvar[re_cardof[re_item]] = re_item - re_cfirst[re_cardof[re_item]]; } return 1; }
            if (ed & (U | D)) { if (nv) { const int d = (ed & D) ? 1 : -1; int k = cur < 0 ? 0 : cur; const int g0 = re_cat->gr[vis[k]].group; while (k >= 0 && k < nv && re_cat->gr[vis[k]].group == g0) k += d;
                    if (k < 0) k = nv - 1; if (k >= nv) k = 0; if (d < 0) { const int g1 = re_cat->gr[vis[k]].group; while (k > 0 && re_cat->gr[vis[k - 1]].group == g1) k--; } re_item = vis[k]; } return 1; }
            if (ve & 8u) { re_area = re_area + 1 >= re_cat->nar ? -1 : re_area + 1; return 1; }
            if ((ve & 1u) || (ed & (1u << SDL_CONTROLLER_BUTTON_BACK)) || kdown == SDL_SCANCODE_C || kdown == SDL_SCANCODE_RETURN) { re_all = 0; re_focus = 0; return 1; }
            return re_poll(); }
        if (re_focus == 1 && re_cat_sel == 12) { const int q = rs_input(ed, kdown, ve); if (q != -2) return q; }   /* the scene column (roomscn.c) */
        if (re_focus == 1) {   /* drawer: up / down = tab, left / right = item (grounds: Recent + groups, in a group its grounds; exits: the target), A = choose / back to the room */
            if ((ve & 8u) && re_cat_sel == 1) return re_hit(REH_ALL * 1000 + 20 + (re_ogrp + 1 >= RE_NOG ? -1 : re_ogrp + 1));   /* the Objects filter: the third action steps through the groups (2026-12-19) */
            if (ed & (U | D)) { re_ddshow = SDL_GetTicks() + 700; return re_hit(REH_CAT * 1000 + re_catstep((ed & D) ? 1 : -1)); }   /* (the list shows for a moment: where the step went) */
            if (re_cat_sel == 5 && re_cat && re_gview < 0) { const int ns = 3 + re_cat->ngrp;
                if (ed & (Lf | Rt)) { const int d = (ed & Rt) ? 1 : -1; int k = re_dslot; for (int n = 0; n < ns; n++) { k = (k + d + ns) % ns; if (k < 3 ? k < re_nrec && k < re_nrs : 1) { int any = k < 3; for (int c = 0; c < re_ncards && !any; c++) any = re_cat->gr[re_cfirst[c]].group == k - 3; if (any) break; } } re_dslot = k; return 1; }
                if (ve & 1u) { if (re_dslot < 3) { re_hit(REH_REC * 1000 + re_dslot); re_focus = 0; } else re_hit(REH_GRP * 1000 + re_dslot - 3); return 1; }
                return re_poll(); }
            if (re_cat_sel == 5 && re_cat && re_gview >= 0 && (ed & (Lf | Rt))) { int idx[RE_MAXG], n = 0, cur = 0; for (int i = 0; i < re_cat->ng && i < RE_MAXG; i++) if (re_cat->gr[i].group == re_gview) { if (i == re_item) cur = n; idx[n++] = i; }
                if (n) { cur = (cur + ((ed & Rt) ? 1 : -1) + n) % n; re_item = idx[cur]; re_cvar[re_cardof[re_item]] = re_item - re_cfirst[re_cardof[re_item]]; } return 1; }
            if (ed & (Lf | Rt)) { const int d = (ed & Rt) ? 1 : -1;
                if (re_cat_sel == 3) { char nb[64]; int n = 0; while (n < 200 && re_target_name(n, nb, sizeof nb)) n++; if (n) { re_tsel = (re_tsel + d + n) % n; re_exit_retarget(); } }
                else { int n = 0; while (re_items(re_cat_sel, n)) n++; if (n) { int q = re_item; for (int t = 0; t < n; t++) { q = (q + d + n) % n; if (re_cardvis(re_cat_sel, q)) break; } re_item = q; } } return 1; }   /* (2026-12-19: the Objects filter: only the cards shown) */
            if (ve & 1u) { re_focus = 0; return 1; } return re_poll(); }
        if (re_focus == 3 && re_mdd) {   /* the music list (2026-12-18): up / down = the next piece plays at once, A = take it, B = close */
            const int n = re_mus_n(); if (ed & (U | D)) { re_mdsel = (re_mdsel + ((ed & D) ? 1 : n - 1)) % n; re_mus_listen(re_mdsel); return 1; }
            if (ve & 1u) { re_mus_take(re_mdsel); re_snap(); re_mdd = 0; lk_musmod_preview(NULL, 0); return 1; }
            if (ve & 2u) { re_mdd = 0; lk_musmod_preview(NULL, 0); return 1; } return re_poll(); }
        if (re_focus == 3) {   /* the room settings window (2026-12-18): up / down = line, left / right = value, A = the line's action (folder: type, music: list), B = close */
            if (ve & 2u) { re_focus = 0; re_setw = 0; return 1; }
            if ((ve & 1u) && re_szsel == 5) return re_hit(REH_FSET * 1000 + 10);
            if (ed & (U | D)) { int vi = 0; while (vi < 10 && re_svo[vi] != re_szsel) vi++; re_szsel = re_svo[(vi % 10 + ((ed & D) ? 1 : 9)) % 10]; return 1; }
            if ((ed & (Lf | Rt)) && re_szsel == 9) return re_hit(REH_FSET * 1000 + ((ed & Rt) ? 14 : 13));   /* room above */
            if ((ed & (Lf | Rt)) && re_szsel == 8) return re_hit(REH_FSET * 1000 + ((ed & Rt) ? 12 : 11));   /* room below (2026-12-19) */   /* in the shown order re_svo: folder, name, width, length, light, shafts, music, test hero (2026-12-18) */
            if ((ve & 1u) && re_szsel == 7) return re_hit(REH_NAME * 1000);
            if (re_szsel == 7) return re_poll();
            if ((ed & (Lf | Rt)) && re_szsel == 5) return re_hit(REH_FSET * 1000 + ((ed & Lf) ? 8 : 9));
            if ((ed & (Lf | Rt)) && re_szsel == 6) { if (!re_tn_read) re_tn_load(); return re_hit(REH_TN * 1000 + 900 + (re_tn.mode + ((ed & Rt) ? 1 : 2)) % 3); }
            if ((ve & 1u) && re_szsel == 6) { if (!re_tn_read) re_tn_load(); return re_hit(REH_TN * 1000 + (re_tn.mode == 1 ? 903 : 900 + re_tn.mode)); }
            if (((ed & (Lf | Rt)) || (ve & 1u)) && re_szsel == 3) return re_hit(REH_FSET * 1000 + 4 + !re_m.indoor);
            if (((ed & (Lf | Rt)) || (ve & 1u)) && re_szsel == 4) return re_hit(REH_FSET * 1000 + 6 + !re_m.shafts);
            if ((ed & (Lf | Rt)) && re_szsel == 2) return re_hit(REH_FSET * 1000 + ((ed & Rt) ? 1 : 0));
            if (ed & (Lf | Rt)) { const int d = (ed & Rt) ? 1 : -1; re_resize(re_szsel ? 0 : d, re_szsel ? d : 0); return 1; }
            if ((ve & 1u) && re_szsel == 2) return re_hit(REH_FSET * 1000 + 2);   /* A on the folder: type a new name */
            if (ve & 1u) { re_focus = 0; return 1; } return re_poll(); }
        if (re_focus == 2) {   /* room list: up / down, A = open / new room / end test */
            const int n = re_nrow + 2 + (lk_or_testing() ? 1 : 0);
            /* New room sits above the first row. Keep its existing selection ID. */
            if (ed & (U | D)) {
                int row = re_lsel == re_nrow ? 0 : re_lsel < re_nrow ? re_lsel + 1 : re_lsel;
                if ((ed & U) && row > 0) row--;
                else if ((ed & D) && row + 1 < n) row++;
                re_lsel = !row ? re_nrow : row <= re_nrow ? row - 1 : row;
            }
            if (ed & (U | D)) { if (re_lsel < re_nrow) { if (re_lsel < re_ftop) re_ftop = re_lsel; if (re_lsel > re_ftop + re_lrows - 1) re_ftop = re_lsel - re_lrows + 1; } return 1; }
            if ((ve & 8u) && re_lsel < re_nrow && re_rowk[re_lsel] >= 0 &&
                re_froom[re_rowk[re_lsel]] == re_m.room) return re_hit(REH_ACTIONS * 1000);
            if ((ve & 1u) && re_lsel < re_nrow && re_rowk[re_lsel] < 0) { re_toggle(-re_rowk[re_lsel] - 1); return 1; }   /* A on a folder: open / close (focus stays) */
            if (re_lsel < re_nrow && re_rowk[re_lsel] < 0 && (ve & 4u)) return re_hit(REH_FDELF * 1000 + (-re_rowk[re_lsel] - 1));   /* X on a folder: delete (its rooms stay) */
            if (re_lsel < re_nrow && re_rowk[re_lsel] < 0 && (ve & 8u)) return re_hit(REH_FREN * 1000 + (-re_rowk[re_lsel] - 1));   /* Y on a folder: rename */
            if (ve & 1u) { int r; if (re_lsel < re_nrow) r = re_hit(REH_FILE * 1000 + re_rowk[re_lsel]); else if (re_lsel == re_nrow) r = re_hit(REH_NEW * 1000); else if (re_lsel == re_nrow + 1) return re_hit(REH_FSET * 1000 + 3); else r = re_hit(REH_END * 1000); if (r >= 0) re_focus = 0; return r; }
            return re_poll(); } }
    if ((ed & (1u << SDL_CONTROLLER_BUTTON_START)) || kdown == SDL_SCANCODE_F5) return (rs_on() ? rs_play() : re_test(0)) ? -1 : 1;
    if (kdown == SDL_SCANCODE_E && lk_or_testing() && re_retry()) return lk_or_end_test() ? -1 : 1;   /* E = End test (the pad: Options > End Test) */   /* -1 = the workshop closes */
    if ((ed & (1u << SDL_CONTROLLER_BUTTON_LEFTSTICK)) || kdown == SDL_SCANCODE_F2) { re_typing = 1; snprintf(re_tbuf, sizeof re_tbuf, "%s", re_m.name); SDL_StartTextInput(); return 1; }   /* rename */
    if ((ve & 1u) || kdown == SDL_SCANCODE_RETURN || kdown == SDL_SCANCODE_SPACE) { re_msg[0] = 0; re_apply(re_cx, re_cy, 0); return 1; }
    if ((ve & 4u) || kdown == SDL_SCANCODE_DELETE) { re_msg[0] = 0; re_apply(re_cx, re_cy, 1); return 1; }
    if (kdown == SDL_SCANCODE_T) { re_tool = (re_tool + 1) % 5; re_rect = 0; return 1; }
    if (re_cat_sel == 12) {   /* scenes: L1 / R1 = the step before / after, no tools (2026-12-28) */
        const int d = (ed & (1u << SDL_CONTROLLER_BUTTON_LEFTSHOULDER)) || kdown == SDL_SCANCODE_PAGEUP ? -1 : (ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSHOULDER)) || kdown == SDL_SCANCODE_PAGEDOWN ? 1 : 0; if (d) { rs_stepsel(d); return 1; }
        if (ve & 8u) return 1; }
    if (lk_ws_edmode && ((ed & (1u << SDL_CONTROLLER_BUTTON_LEFTSHOULDER)) || kdown == SDL_SCANCODE_PAGEUP)) { re_hit(REH_H * 1000 + 1); re_say(re_hsel == RE_HOLE ? "Room eraser" : lk_ws_trk("Height chosen: [A] sets it."), WS_GOLD); return 1; }   /* own page: L1 / R1 = the floor height down / up like [-] / [+], the tool goes to Heights (user 2026-12-13; the categories: R2 then up / down) */
    if (lk_ws_edmode && ((ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSHOULDER)) || kdown == SDL_SCANCODE_PAGEDOWN)) { re_hit(REH_H * 1000 + 2); re_say(lk_ws_trk("Height chosen: [A] sets it."), WS_GOLD); return 1; }
    if (kdown == SDL_SCANCODE_P || (ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSTICK))) { re_lay[4] = !re_lay[4]; re_view = 0; return 1; }   /* Plan / View (keyboard P, pad R3) */
    if (ve & 8u) { re_wheel_hold = 1; re_wheel_t = SDL_GetTicks(); re_wheel_hover = -1; return 0; }   /* Tool on the pad: a tap = next tool, held = the wheel (re_wheel_step) */
    if ((ed & (1u << SDL_CONTROLLER_BUTTON_BACK)) || kdown == SDL_SCANCODE_C) { re_all = 1; re_alast = -1; if (re_cat_sel == 5 && re_cat && re_item >= re_cat->ng) re_item = 0; return 1; }   /* SELECT = 'Show all' of the tab shown (look A2; every tab since 2026-12-14) */
    if ((ed & (1u << SDL_CONTROLLER_BUTTON_RIGHTSTICK)) || kdown == SDL_SCANCODE_I) { int n = 0; while (re_items(re_cat_sel, n)) n++; if (n) re_item = (re_item + 1) % n; return 1; }
    { const int ctrl = (SDL_GetModState() & KMOD_CTRL) != 0;   /* 2026-12-10: 0..9 = floor height, - / + one unit, H = hole; Ctrl + - / + = zoom */
      if (kdown == SDL_SCANCODE_0) { re_hsel = 0; return 1; }
      if (kdown >= SDL_SCANCODE_1 && kdown <= SDL_SCANCODE_9) { re_hsel = kdown - SDL_SCANCODE_1 + 1; return 1; }
      if (kdown == SDL_SCANCODE_MINUS || kdown == SDL_SCANCODE_KP_MINUS) { if (ctrl) re_zoom(1); else re_hstep(-1); return 1; }
      if (kdown == SDL_SCANCODE_EQUALS || kdown == SDL_SCANCODE_KP_PLUS || kdown == SDL_SCANCODE_RIGHTBRACKET) { if (ctrl) re_zoom(-1); else re_hstep(1); return 1; }
      if (kdown == SDL_SCANCODE_H) { re_hsel = RE_HOLE; return 1; } }
    if (kdown == SDL_SCANCODE_Z && (SDL_GetModState() & KMOD_CTRL)) { re_undo_go(-1); return 1; }
    if (kdown == SDL_SCANCODE_Y && (SDL_GetModState() & KMOD_CTRL)) { re_undo_go(1); return 1; }
    { static Uint32 trep; static int held; const Uint8 *ks = SDL_GetKeyboardState(NULL);   /* the cursor: like Options > D-Pad Alternate (user 2026-12-12, editor only): up = one cell up-right (-y),
                                                                                         right = down-right (+x), down = down-left (+y), left = up-left (-x); a diagonal press = the game's meaning (up + right = up ...);
                                                                                         LANDSTALKER_RECURSOR=0: the old way (up = straight up on screen = -x -y) */
        int U = (cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP], D = (cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN];
        int L = (cur >> SDL_CONTROLLER_BUTTON_DPAD_LEFT & 1) || ks[SDL_SCANCODE_LEFT], R = (cur >> SDL_CONTROLLER_BUTTON_DPAD_RIGHT & 1) || ks[SDL_SCANCODE_RIGHT];
        static int alt = -1; if (alt < 0) { const char *e = getenv("LANDSTALKER_RECURSOR"); alt = !(e && *e == '0'); }   /* LANDSTALKER_RECURSOR=0: the editor cursor moves the old way (up = straight up on screen) */
        int dx, dy;
        if (alt) { dx = 0; dy = 0;
            if (U && R) dy = -1; else if (D && R) dx = 1; else if (D && L) dy = 1; else if (U && L) dx = -1;   /* diagonals: the game's own meaning (NE / SE / SW / NW) */
            else if (U) dy = -1; else if (R) dx = 1; else if (D) dy = 1; else if (L) dx = -1; }
        else { dx = -U + D - L + R; dy = -U + D + L - R; if (dx > 1) dx = 1; if (dx < -1) dx = -1; if (dy > 1) dy = 1; if (dy < -1) dy = -1; }
        if (!dx && !dy) held = 0;
        else if (!held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 260 : 70)) { held = held ? 2 : 1; trep = SDL_GetTicks();
            int nx = re_cx + dx, ny = re_cy + dy; const int fr = re_inframe(); if (nx >= 0 && ny >= 0 && nx < (fr ? RE_N : re_m.W) && ny < (fr ? RE_N : re_m.H)) { re_cx = nx; re_cy = ny; rd = 1; } } }
    if (re_poll()) rd = 1;
    if (re_dirty) rd = 1;
    if (re_R && re_R->nfl && re_cat && lkr_flames(re_cat, re_R->fl, re_R->nfl, re_R->ffr, (long)(SDL_GetTicks() * 60ull / 1000), re_R->pic, re_R->z16)) rd = 1;   /* flames of placed objects (2026-12-22) */
    if (re_R && re_R->nanim && re_cat && lkr_anim(re_R, re_cat, (long)(SDL_GetTicks() * 60ull / 1000), re_R->pic)) rd = 1;   /* moving grounds (water) also move here: 60 steps a second like the game loop */
    return rd;
}
static int re_cellat(int mx, int my, int *ox, int *oy) {   /* the cell under a logical canvas point: the highest floor whose top the point shows */
    if (mx < re_cx0 || my < re_cy0 || mx >= re_cx1 || my >= re_cy1) return 0;
    double sx = re_vx + (mx - re_cx0) * (1 << re_z) + .5, sy = re_vy + (my - re_cy0) * (1 << re_z) + .5;
    for (int h = 15; h >= 0; h--) { double a = sx / 16.0, b = (sy + 16.0 * h) / 8.0; int x = (int)floor((b + a) / 2), y = (int)floor((b - a) / 2);
        if (x >= 0 && y >= 0 && x < re_m.W && y < re_m.H && (re_plan ? h == 0 : (re_m.h[x][y] == h || (!re_m.h[x][y] && h == re_m.g)))) { *ox = x; *oy = y; return 1; }   /* (bug test 2026-12-19, user: a hole could not be painted again - holes are picked at the ground height where they are drawn) */   /* plan: every cell flat (holes too: they can be painted) */
        if (re_inframe() && x >= 0 && y >= 0 && x < RE_N && y < RE_N && (x >= re_m.W || y >= re_m.H) && h == (re_plan ? 0 : re_m.g)) { *ox = x; *oy = y; return 1; } }   /* the floor pen: outside the room = on the frame (plan flat, picture at the start floor) */
    return 0;
}
static int re_ladfoot(int mx, int my, int *ox, int *oy) {   /* ladder card in the picture view (user 2026-12-13: 'im normalen View kann ich die Leiter vor den hohen Waenden nicht setzen'):
       a tap ON A WALL FACE means the ladder on that face: the view ray goes from the front down through the height map; where it first enters a cell higher than the
       point, through that cell's front face (+y: NE wall, +x: NW wall), the cell in front of the face is the ladder's foot.  0 = no wall face under the point */
    if (re_plan || mx < re_cx0 || my < re_cy0 || mx >= re_cx1 || my >= re_cy1) return 0;
    const double sx = re_vx + (mx - re_cx0) * (1 << re_z) + .5, sy = re_vy + (my - re_cy0) * (1 << re_z) + .5, a = sx / 16.0;
    int px = -9999, py = -9999;
    for (int st = 16 * 32; st >= 0; st--) { const double z = st / 32.0, b = (sy + 16.0 * z) / 8.0; const int x = (int)floor((b + a) / 2), y = (int)floor((b - a) / 2);
        if (x >= 0 && y >= 0 && x < re_m.W && y < re_m.H && re_m.h[x][y] && re_m.h[x][y] > z) {
            if (px == x && py == y + 1 && y + 1 < re_m.H && re_m.h[x][y + 1] && re_m.h[x][y + 1] < re_m.h[x][y]) { *ox = x; *oy = y + 1; return 1; }   /* entered through the +y face: NE ladder */
            if (py == y && px == x + 1 && x + 1 < re_m.W && re_m.h[x + 1][y] && re_m.h[x + 1][y] < re_m.h[x][y]) { *ox = x + 1; *oy = y; return 1; }   /* through the +x face: NW ladder */
            return 0; }   /* the ray met a top (or a face without a lower cell in front): not a wall face */
        px = x; py = y; }
    return 0;
}
static void re_wpick(int mx, int my) {   /* a kit wall under a logical canvas point (picture view) -> re_wp */
    re_wp.on = 0; if (re_plan || !re_cat || !re_cat->nkw || mx < re_cx0 || my < re_cy0 || mx >= re_cx1 || my >= re_cy1) return;
    const int sx = re_vx + (mx - re_cx0) * (1 << re_z), sy = re_vy + (my - re_cy0) * (1 << re_z), sd = sx < 0, c = sd ? -1 - sx : sx, r = c / 2 - 1 - sy - 16 * re_m.g, q = c / 16;
    if (r < 0 || r >= 16 * re_wrows(sd, q) || (re_kwset(sd, q) < 0 && re_cat_sel != 11)) return;   /* (cave walls: only for the tab Wall parts) */
    if (r / 16 < re_m.h[sd ? 0 : q][sd ? q : 0] - re_m.g) return;   /* a raised floor stands in front */
    re_wp.on = 1; re_wp.sd = sd; re_wp.q = q; re_wp.k = r / 16; }
static void re_hpick(int mx, int my) {   /* the house wall / roof under a logical canvas point (tab Houses, picture view) -> re_hp */
    int best = -9999; re_hp.on = 0; if (re_cat_sel != 10 || re_plan || !re_cat || mx < re_cx0 || my < re_cy0 || mx >= re_cx1 || my >= re_cy1) return;
    const int sx = re_vx + (mx - re_cx0) * (1 << re_z), sy = re_vy + (my - re_cy0) * (1 << re_z);
    re_hp.on = 1; re_hp.h = -1; re_hp.kind = 0;
    for (int i = 0; i < re_m.nh; i++) { const lkr_hspec *h = &re_m.ho[i]; const int hh = re_m.h[h->x][h->y], px = sx - 16 * (h->x - h->y) + 16 * h->d, py = sy - (8 * (h->x + h->y) - 16 * hh) + 56 + 16 * h->up; int sd = 0, c = 0, r = 0, w = -1, k = lkr_h_pick(re_cat, h, px, py, &sd, &c, &r, &w);
        if (k && h->x + h->w + h->y + h->d > best) { best = h->x + h->w + h->y + h->d; re_hp.h = i; re_hp.kind = k; re_hp.side = sd; re_hp.cell = c; re_hp.px = (px < 16 * h->w ? px : px - 16 * h->w) % 16; re_hp.row = r; re_hp.wood = w; { const int ru = px - 16 * h->d - 25 + 0, rv = py - 8 - 34, su = ru + 2 * rv, sv = 2 * rv - ru; re_hp.hi = 3 + (int)floor(su / 32.0 + .5); re_hp.hj = 1 + (int)floor(sv / 32.0 + .5); } } } }
static int re_ladcard(void) { const char *it = re_cat ? re_items(re_cat_sel, re_item) : NULL; return re_cat_sel == 2 && it && !strncmp(it, "lad:", 4); }
static void lk_re_typedone(int keep);
static int lk_re_mouse(const SDL_Event *ev) {   /* 1 = draw again, 0 = not ours (the workshop handles tabs / footer) */
    int ww = 0, wh = 0, mx, my, x, y; static int drag, dmx, dmy, dvx, dvy;
    if (re_typing == 11 && ev->type == SDL_MOUSEBUTTONDOWN) { SDL_GetWindowSize(SDL_GetWindowFromID(ev->button.windowID), &ww, &wh); if (ww > 0 && wh > 0 && lk_ws_bw && rs_typeclick(ev->button.x * lk_ws_bw / ww / lk_ws_sc, ev->button.y * lk_ws_bh / wh / lk_ws_sc)) return 1; }
    if (re_typing && ev->type == SDL_MOUSEBUTTONDOWN) lk_re_typedone(1);   /* 2026-12-13 (user: the room name stayed in typing after a click elsewhere): a click ends the typing (kept), then acts as usual */
    if (ev->type == SDL_MOUSEWHEEL) { const float wy = ev->wheel.y ? (float)ev->wheel.y : ev->wheel.preciseY; int d = wy > 0 ? 1 : wy < 0 ? -1 : 0; if (ev->wheel.direction == SDL_MOUSEWHEEL_FLIPPED) d = -d;
        const int lx = lk_ws_mx / lk_ws_sc, ly = lk_ws_my / lk_ws_sc;
        if (re_cdd) { re_cdsel -= d * 3; if (re_cdsel < 0) re_cdsel = 0; if (re_cdsel >= RE_CHN) re_cdsel = RE_CHN - 1; re_cdtop -= d * 3; if (re_cdtop < 0) re_cdtop = 0; return 1; }   /* the chest content list (2026-12-20) */
        if ((re_rooms || re_focus == 2) && lx >= re_ox0 && lx < re_ox1 && ly >= re_oy0 && ly < re_oy1) { re_ftop -= d; if (re_ftop < 0) re_ftop = 0; return 1; }   /* over the room list: scroll it */
        for (int i = 0; i < re_nvr; i++) if (lx >= re_vx0[i] && lx < re_vx1[i] && ly >= re_vy0[i] && ly < re_vy1[i]) return re_hit(REH_VAR * 1000 + 2 * re_vcard[i] + (d < 0));   /* over a variant card: flip it */
        if (re_all && re_cat_sel != 5) { re_atop -= d * re_anc; if (re_atop < 0) re_atop = 0; return 1; }   /* 'Show all' of a tab: scroll its cards (2026-12-14) */
        if (!re_all && RE_SCR(re_cat_sel) && lx >= re_fgx0 && lx < re_fgx1 && ly >= re_fgy0 && ly < re_fgy1) { re_fgtop -= d * re_fgnc; if (re_fgtop < 0) re_fgtop = 0; return 1; }   /* over the figure cards: scroll them (2026-12-14) */
        if (rs_wheel(lx, ly, d)) return 1;
        if (re_all || ly >= re_cy1 + 2) return 1;   /* drawer / 'Show all': the wheel does nothing else there */
        if (SDL_GetModState() & KMOD_CTRL) re_zoom(-d); else re_hstep(d); return 1; }   /* wheel = floor height, Ctrl + wheel = zoom */
    if (ev->type == SDL_MOUSEMOTION) { SDL_GetWindowSize(SDL_GetWindowFromID(ev->motion.windowID), &ww, &wh); if (ww <= 0 || wh <= 0 || !lk_ws_bw) return 0;
        mx = ev->motion.x * lk_ws_bw / ww / lk_ws_sc; my = ev->motion.y * lk_ws_bh / wh / lk_ws_sc;
        if (drag && !(ev->motion.state & SDL_BUTTON_MMASK)) drag = 0;   /* the workshop loop passes no button-up (user 2026-12-18: 'middle-mouse panning never ends'): a move without the middle button ends the pan */
        if (drag) { re_vx = dvx - (mx - dmx) * (1 << re_z); re_vy = dvy - (my - dmy) * (1 << re_z); return 1; }
        if (((re_ladcard() && re_ladfoot(mx, my, &x, &y)) || re_cellat(mx, my, &x, &y)) && (x != re_cx || y != re_cy)) { re_cx = x; re_cy = y; if (ev->motion.state & SDL_BUTTON_LMASK && re_tool == 0 && !RE_FIG(re_cat_sel) && re_cat_sel != 8 && re_cat_sel != 10 && re_cat_sel != 12) re_apply(x, y, 0);   /* (trigger areas: the drag only moves the second corner, the release sets it) */   /* (dragging does not set a figure on every cell: bug test 2026-12-12) */ return 1; }
        return 0; }
    if (ev->type == SDL_MOUSEBUTTONUP) { drag = 0;   /* a trigger area dragged (2026-12-18; only the RESCRIPT step d sends a button-up, the workshop loop does not: re_input_core polls the button): the release cell = the second corner; released on the first cell = a click, the next click / A sets the second corner (as the pad) */
        if (re_tdrag && ev->button.button == SDL_BUTTON_LEFT) { re_tdrag = 0; const int tk = re_tclick; re_tclick = -1; if (re_rect && re_hdrag() && (re_cx != re_rx || re_cy != re_ry)) { re_hp.on = 0; re_apply(re_cx, re_cy, 0); return 1; }
            if (tk >= 0 && tk < re_m.nt) { re_rect = 0; re_selt = tk; re_tpop = 1; re_tprow = 0; re_msg[0] = 0; return 1; } }   /* pressed and released on an area = its window */
        return 0; }
    if (ev->type != SDL_MOUSEBUTTONDOWN) return 0;
    SDL_GetWindowSize(SDL_GetWindowFromID(ev->button.windowID), &ww, &wh); if (ww <= 0 || wh <= 0 || !lk_ws_bw) return 0;
    mx = ev->button.x * lk_ws_bw / ww / lk_ws_sc; my = ev->button.y * lk_ws_bh / wh / lk_ws_sc;
    if (re_actions) {
        for (int i = lk_ws_nhit - 1; i >= 0; i--) {
            const lk_ws_hit_t *h = &lk_ws_hits[i];
            if (h->kind != WSH_RE || mx < h->x0 || mx > h->x1 || my < h->y0 || my > h->y1) continue;
            const int k = h->arg / 1000;
            if (k == REH_RCOPY || k == REH_START || k == REH_RDEL || k == REH_ACTIONS) {
                if (k == REH_RDEL) re_action_row = 2;
                return re_hit(h->arg);
            }
            break;
        }
        re_actions = 0; re_rdelarm = -1; return 1;
    }
    if (re_cdd && !(mx >= re_cddx && mx < re_cddx + re_cddw && my >= re_cddy && my < re_cddy + re_cddh)) { re_cdd = 0; return 1; }   /* a click beside the chest content list closes it (2026-12-20) */
    for (int i = lk_ws_nhit - 1; i >= 0; i--) { const lk_ws_hit_t *h = &lk_ws_hits[i]; if (h->kind != WSH_RE || mx < h->x0 || mx > h->x1 || my < h->y0 || my > h->y1) continue; re_msg[0] = 0; return re_hit(h->arg); }
    if (re_all && my >= 29 && my < lk_ws_LH - 26) return 1;   /* 'Show all' covers the page */
    if ((re_setw || re_focus == 3) && mx >= re_cx0 && my >= re_cy0 && mx < re_cx1 && my < re_cy1) { if (re_mdd) { re_mdd = 0; lk_musmod_preview(NULL, 0); return 1; } if (!(mx >= re_ox0 && mx < re_ox1 && my >= re_oy0 && my < re_oy1)) { re_setw = 0; if (re_focus == 3) re_focus = 0; } return 1; }   /* a click beside the settings window closes it (the open music list first) */
    if (re_rooms && mx >= re_cx0 && my >= re_cy0 && mx < re_cx1 && my < re_cy1) { if (!(mx >= re_ox0 && mx < re_ox1 && my >= re_oy0 && my < re_oy1)) re_rooms = 0; return 1; }   /* a click beside the room list closes it */
    if (mx >= re_cx0 && my >= re_cy0 && mx < re_cx1 && my < re_cy1) {
        if (ev->button.button == SDL_BUTTON_MIDDLE) { drag = 1; dmx = mx; dmy = my; dvx = re_vx; dvy = re_vy; return 0; }
        if (re_cat_sel == 8 && re_item == 0 && ev->button.button == SDL_BUTTON_LEFT && !re_rect && re_tool != 3 && re_tool != 4 && re_cellat(mx, my, &x, &y) && re_tat(x, y) >= 0) {   /* a press on an existing trigger area (user 2026-12-18 late: 'a new area cannot start on an existing one'): a drag draws a new area over it, a click opens the area's window */
            re_cx = x; re_cy = y; re_msg[0] = 0; re_tclick = re_tat(x, y); re_tpop = 0; re_rect = 1; re_rx = x; re_ry = y; re_tdrag = 1; return 1; }
        re_wpick(mx, my); if (re_wp.on && !re_rect && (re_cat_sel == 11 || (re_cat_sel == 3 && re_items(3, re_item) && strcmp(re_items(3, re_item), "exit")) || (re_cat_sel == 0 && re_item > 0 && re_tool != 1))) {   /* a click ON a kit wall: a part there / its door / the wall itself */
            re_msg[0] = 0; re_apply(re_wp.sd ? 0 : re_wp.q, re_wp.sd ? re_wp.q : 0, ev->button.button == SDL_BUTTON_RIGHT); re_wp.on = 0; return 1; } re_wp.on = 0;
        re_hpick(mx, my); if (re_hp.on && re_hp.h >= 0 && !re_rect && ev->button.button != SDL_BUTTON_MIDDLE) { re_msg[0] = 0; re_apply(re_cx, re_cy, ev->button.button == SDL_BUTTON_RIGHT); re_hp.on = 0; return 1; }   /* on a house (also its roof above the room's edge): the cell cursor and so the view stay where they are */
        if ((re_ladcard() && re_ladfoot(mx, my, &x, &y)) || (re_cat_sel == 12 && !re_rect && ev->button.button == SDL_BUTTON_LEFT && rs_pick(mx, my, &x, &y)) || re_cellat(mx, my, &x, &y)) { const int r0 = re_rect; re_cx = x; re_cy = y; re_msg[0] = 0; re_hpick(mx, my); re_apply(x, y, ev->button.button == SDL_BUTTON_RIGHT); re_hp.on = 0; re_tdrag = re_hdrag() && !r0 && re_rect && ev->button.button == SDL_BUTTON_LEFT; }   /* (a trigger area begun: a drag follows) */   /* ladder card: a tap on a wall face = its foot (re_ladfoot) */
        return 1; }
    return 0;
}
static void lk_re_enter(void) { re_from_room = -1; re_nfiles = -1; }   /* every visit: where Nigel stands now (the exits' target), the room list again */
static int lk_re_typing(void) { return lk_ws_tab == 5 && re_typing; }
static void lk_re_typedone(int keep) {   /* typing finished: Enter / confirm keeps, Esc / back cancels (1 room name, 2 figure name, 3 figure page, 4 the room's folder, 5 a new folder, 6 rename a folder) */
    const int kind = re_typing; re_typing = 0; SDL_StopTextInput(); if (rs_typedone(kind, keep)) return;
    if (kind == 2 && keep && re_fpi >= 0 && re_fpi < re_m.nf) { snprintf(re_m.f[re_fpi].name, sizeof re_m.f[0].name, "%s", re_tbuf); re_snap(); return; }
    if (kind == 3 && keep && re_fpi >= 0 && re_fpi < re_m.nf) { re_fig *F = &re_m.f[re_fpi];
        if (re_tpage < F->npage) { if (re_tbuf[0]) snprintf(F->page[re_tpage], sizeof F->page[0], "%s", re_tbuf); else { for (int k = re_tpage; k + 1 < F->npage; k++) memcpy(F->page[k], F->page[k + 1], sizeof F->page[0]); F->npage--; } re_snap(); }   /* an emptied page goes */
        else if (re_tbuf[0] && F->npage < RE_FPG) { snprintf(F->page[F->npage++], sizeof F->page[0], "%s", re_tbuf); re_snap(); }
        return; }
    if (kind == 9 && keep && re_selt >= 0 && re_selt < re_m.nt) { re_trig *T = &re_m.t[re_selt];   /* a 'text' page of a trigger area / floor switch (2026-12-18): an emptied page goes */
        if (re_tpage < T->npage) { if (re_tbuf[0]) snprintf(T->page[re_tpage], sizeof T->page[0], "%s", re_tbuf); else { for (int k = re_tpage; k + 1 < T->npage; k++) memcpy(T->page[k], T->page[k + 1], sizeof T->page[0]); T->npage--; } re_snap(); }
        else if (re_tbuf[0] && T->npage < RE_FPG) { snprintf(T->page[T->npage++], sizeof T->page[0], "%s", re_tbuf); re_snap(); }
        return; }
    if (kind == 9) return;
    if (kind == 8) { if (keep && re_tswn >= 0 && re_tswn < 208) { char *q = re_tbuf; while (*q == ' ') q++; size_t L = strlen(q); while (L && q[L - 1] == ' ') q[--L] = 0;   /* a switch's name (2026-12-18) */
        if (*q) { if (!re_swl) re_sw_io(0); snprintf(re_swn[re_tswn], sizeof re_swn[0], "%s", q); re_sw_io(1); re_say("Switch renamed.", WS_GREEN); } } re_tswn = -1; return; }
    if (kind == 7) { if (keep && re_fpi >= 0 && re_fpi < re_m.nf) { const int v = atoi(re_tbuf); if (v > 0) { re_m.f[re_fpi].gold = v > 30000 ? 30000 : v; re_m.f[re_fpi].item = 0x3A; re_snap(); } } return; }   /* a chest's gold amount (2026-12-16) */
    if (kind == 6) { if (keep && re_renfold >= 0 && re_renfold < re_nfold) { char *q = re_tbuf; while (*q == ' ') q++; size_t L = strlen(q); while (L && q[L - 1] == ' ') q[--L] = 0; char old[48]; snprintf(old, sizeof old, "%s", re_foldn[re_renfold]);
        if (*q && strcmp(q, old)) { if (re_refolder(old, q)) re_say("Folder renamed.", WS_GREEN); } } re_renfold = -1; return; }   /* rename a folder */
    if (kind == 5) { if (keep) { char *q = re_tbuf; while (*q == ' ') q++; size_t L = strlen(q); while (L && q[L - 1] == ' ') q[--L] = 0; if (*q) { re_newfolder(q); re_say("Folder made: new rooms go into it.", WS_GREEN); } } return; }   /* 'New folder' */
    if (kind == 4) { if (keep) { char *q = re_tbuf; while (*q == ' ') q++; size_t L = strlen(q); while (L && q[L - 1] == ' ') q[--L] = 0; re_setfolder(q); re_say(*q ? "Moved into the folder." : "Out of the folder.", WS_GREEN); } return; }   /* the room's folder (typed) */
    if (kind != 1) return;
    if (keep && re_tbuf[0] && strcmp(re_tbuf, re_m.name)) { snprintf(re_m.name, sizeof re_m.name, "%s", re_tbuf); re_snap(); re_nfiles = -1; re_say("Renamed.", WS_GREEN); }
}
static int lk_re_event(const SDL_Event *ev) {   /* keyboard while renaming: 1 = draw again */
    if (ev->type == SDL_TEXTINPUT) { size_t L = strlen(re_tbuf), n = strlen(ev->text.text); const size_t cap = (re_typing == 3 || re_typing == 9 || re_typing == 11) ? sizeof re_tbuf : sizeof re_m.name;   /* bug test 2026-12-12: names hold 47 bytes (a longer one was cut inside a letter = broken UTF-8 in the room file) */
        if (L + n < cap && !strpbrk(ev->text.text, "\"\\")) memcpy(re_tbuf + L, ev->text.text, n + 1); return 1; }
    if (ev->type != SDL_KEYDOWN) return 0;
    const SDL_Keycode k = ev->key.keysym.sym;
    if (k == SDLK_BACKSPACE) { int L = (int)strlen(re_tbuf); if (L) re_tbuf[lk_ws_prevcp(re_tbuf, L)] = 0; return 1; }
    if (k == SDLK_RETURN || k == SDLK_KP_ENTER) { lk_re_typedone(1); return 1; }
    if (k == SDLK_ESCAPE) { lk_re_typedone(0); return 1; }
    return 0;
}
static int lk_re_back(void) {   /* B / Escape: closes 'Show all' / the room list, a group goes back to the groups, the drawer back to the room (not out of the workshop) */
    if (re_ddopen) { re_ddopen = 0; return 1; }
    if (re_cdd) { re_cdd = 0; return 1; }   /* the chest content list (2026-12-20) */
    if (re_mdd) { re_mdd = 0; lk_musmod_preview(NULL, 0); return 1; }   /* the music list of the room settings (bug test 2026-12-19: B did not reach its handler) */
    if (re_setw || re_focus == 3) { re_setw = 0; re_focus = 0; lk_musmod_preview(NULL, 0); return 1; }   /* the room settings window (bug test 2026-12-19: B only cleared the focus, the next input gave it back - the window could not be closed with B) */   /* the open category list (bug test 2026-12-19: B / Escape reach this before the editor's input, the list stayed open under every window) */
    if (rs_back()) return 1;   /* the scene menu / a scene (2026-12-28) */
    if (re_padd >= 0) { const int k = re_padd; re_padd = -1; if (k < re_m.nf) { re_ppi = k; re_ppop = 1; re_pprow = 1; } re_msg[0] = 0; return 1; }   /* waypoints done (2026-12-19): back to the platform window */
    if (re_ppop) { re_ppop = 0; return 1; }   /* the platform window */
    if (re_hpop) { re_hpop = 0; return 1; }   /* the house window */
    if (re_tnpop) { re_tnpop = 0; return 1; }   /* the Test Nigel window (2026-12-18) */
    if (re_xpop) { re_xpop = 0; return 1; }   /* the exit window */
    if (re_fpop) { re_fpop = 0; return 1; }   /* the figure window */
    if (re_tpop) { re_tpop = 0; return 1; }   /* the trigger window (2026-12-18) */
    if (re_rect && re_hdrag()) { re_rect = 0; re_msg[0] = 0; return 1; }   /* a trigger area half drawn: drop it */
    if (re_selt >= 0) { re_selt = -1; re_msg[0] = 0; return 1; }   /* a chosen trigger area: let go of it */
    if (re_selx >= 0) { re_selx = -1; re_msg[0] = 0; return 1; }   /* a chosen exit: let go of it */
    if (re_all) { re_all = 0; return 1; }
    if (re_actions) { re_actions = 0; re_rdelarm = -1; return 1; }
    if (re_rooms) { re_rooms = 0; if (re_focus == 2) re_focus = 0; return 1; }
    if (re_focus == 1 && re_cat_sel == 5 && re_gview >= 0) { re_gview = -1; return 1; }
    if (re_focus) { re_focus = 0; return 1; }   /* B / Escape in the palette or the room list: back to the room (not out of the workshop) */
    re_bhold = 1; re_bt = SDL_GetTicks(); re_say(lk_ws_edmode ? "Hold Back to leave the room editor (or 'Close')." : "Hold Back to leave the room editor (or 'Close' / L1 / R1).", WS_GOLD); return 1; }   /* 2026-12-12: Back alone never leaves the room editor */

/* test aid LANDSTALKER_RESCRIPT (2026-12-11, bug test of look A2): one step per page pass, ';' between steps:
   U D L R A X Y B SEL START R2 R3 L3 = pad buttons (A = confirm, X = erase, Y = next tool, B = back), L2U L2D L2L L2R = L2 held + a direction,
   k<scancode> = key, c<x>,<y> / r<x>,<y> = left / right click at a LOGICAL point, d<x0>,<y0>,<x1>,<y1> = left drag from one logical point to another (press, move, release; 2026-12-18), v<x>,<y>,<d> = wheel there, s<name> = picture re_<name>.png
   names = print the card names that are cut,
   (LANDSTALKER_SHOT_DIR; waits until the room is composed), w<n> = wait n page passes, t<text> = type into the field being typed ('_' = space, A ends it), Q = close the workshop.  Every step is printed ('retest: ...'). */
static int lk_re_input(uint32_t ed, uint32_t cur, int kdown, uint32_t ve) {
    re_held = cur;   /* (2026-12-19: the status line's L3 detail) */
    static const char *sp; static int init; static int shotwait;
    if (!init) { init = 1; sp = getenv("LANDSTALKER_RESCRIPT"); if (sp && !*sp) sp = NULL; }
    if (!sp || !*sp) return re_input_core(ed, cur, kdown, ve);
    { static int rw, rh; if (!rw) { const char *e = getenv("LANDSTALKER_RESIZE"); if (!(e && sscanf(e, "%dx%d", &rw, &rh) == 2 && rw >= 480 && rh >= 300)) rw = -1; }   /* test aid: page size in pixels for LANDSTALKER_RESCRIPT (default: the window) */
      lk_ws_render(rw > 0 ? rw : lk_ws_bw > 0 ? lk_ws_bw : 1280, rw > 0 ? rh : lk_ws_bh > 0 ? lk_ws_bh : 800); }   /* draw the page here: with SDL's dummy video driver the workshop loop's present does not draw it */
    { static FILE *vf; static int vinit;   /* test aid LANDSTALKER_REVIDEO=<file>: raw RGB24 frames of the page (its size: LANDSTALKER_RESIZE), one per step / per wait frame, each only after the composer is idle (videos of the editor, 2026-12-12) */
      if (!vinit) { const char *e = getenv("LANDSTALKER_REVIDEO"); vinit = 1; if (e && *e) vf = fopen(e, "wb"); }
      if (vf) { if (re_busy || re_dirty || re_want) { re_poll(); return 1; }
        if (lk_ws_buf) { static uint8_t *row; static size_t rn; const size_t need = (size_t)lk_ws_bw * 3; if (rn < need) { free(row); row = (uint8_t *)malloc(need); rn = need; }
          for (int y = 0; y < lk_ws_bh && row; y++) { for (int x = 0; x < lk_ws_bw; x++) { const uint32_t c = lk_ws_buf[(size_t)y * lk_ws_bw + x]; row[3 * x] = (uint8_t)(c >> 16); row[3 * x + 1] = (uint8_t)(c >> 8); row[3 * x + 2] = (uint8_t)c; } fwrite(row, 1, need, vf); }
          fflush(vf); static int said; if (!said) { said = 1; printf("revideo: %d x %d frames\n", lk_ws_bw, lk_ws_bh); } } } }
    char tok[64]; int n = 0; while (sp[n] && sp[n] != ';' && n < 63) { tok[n] = sp[n]; n++; } tok[n] = 0;
    if (tok[0] == 'w' && tok[1] >= '0' && tok[1] <= '9') { static int wl = -1; if (wl < 0) wl = atoi(tok + 1); if (--wl > 0) { re_poll(); return 1; } wl = -1; sp += n; if (*sp == ';') sp++; return 1; }   /* w<n> = n frames of nothing (with LANDSTALKER_REVIDEO: a pause in the video) */
    if (tok[0] == 's' && tok[1]) {   /* picture: after the composer is idle and the page was drawn with the last step */
        if (re_busy || re_dirty || re_want || shotwait < 2) { shotwait++; re_poll(); return 1; }
        shotwait = 0; const char *dir = getenv("LANDSTALKER_SHOT_DIR"); char path[700]; uint32_t *img = lk_ws_buf ? (uint32_t *)malloc((size_t)lk_ws_bw * lk_ws_bh * 4) : NULL;
        if (img) { for (size_t i = 0; i < (size_t)lk_ws_bw * lk_ws_bh; i++) img[i] = 0xFF000000u | (lk_ws_buf[i] & 0xFFFFFFu); snprintf(path, sizeof path, "%s/re_%s.png", dir && *dir ? dir : "shots", tok + 1); printf("retest: shot %s %s\n", path, lk_shot_png(path, img, lk_ws_bw, lk_ws_bh, 1) ? "ok" : "FAILED"); free(img); }
        sp += n; if (*sp == ';') sp++; return 1; }
    sp += n; if (*sp == ';') sp++;
    printf("retest: %s (cat %d item %d tool %d focus %d gview %d all %d rooms %d cell %d,%d view %d,%d)\n", tok, re_cat_sel, re_item, re_tool, re_focus, re_gview, re_all, re_rooms, re_cx, re_cy, re_vx, re_vy); fflush(stdout);
    static const struct { const char *t; int b; } P[] = { { "U", SDL_CONTROLLER_BUTTON_DPAD_UP }, { "D", SDL_CONTROLLER_BUTTON_DPAD_DOWN }, { "L", SDL_CONTROLLER_BUTTON_DPAD_LEFT }, { "R", SDL_CONTROLLER_BUTTON_DPAD_RIGHT },
        { "SEL", SDL_CONTROLLER_BUTTON_BACK }, { "START", SDL_CONTROLLER_BUTTON_START }, { "R3", SDL_CONTROLLER_BUTTON_RIGHTSTICK }, { "L3", SDL_CONTROLLER_BUTTON_LEFTSTICK }, { "L1", SDL_CONTROLLER_BUTTON_LEFTSHOULDER }, { "R1", SDL_CONTROLLER_BUTTON_RIGHTSHOULDER } };
    for (size_t i = 0; i < sizeof P / sizeof P[0]; i++) if (!strcmp(tok, P[i].t)) { const uint32_t b = 1u << P[i].b; return re_input_core(b, b, -1, 0); }
    if (!strcmp(tok, "A")) return re_input_core(0, 0, -1, 1u);
    if (!strcmp(tok, "X")) return re_input_core(0, 0, -1, 4u);
    if (!strcmp(tok, "Y")) return re_input_core(0, 0, -1, 8u);
    if (!strcmp(tok, "B")) { if (re_typing) lk_re_typedone(0); else lk_re_back(); return 1; }   /* (as modws.c: B while typing cancels the typing first) */
    if (!strcmp(tok, "R2")) return re_input_core(1u << 30, 0, -1, 0);
    if (tok[0] == 'L' && tok[1] == '2' && tok[2]) { const int b = tok[2] == 'U' ? SDL_CONTROLLER_BUTTON_DPAD_UP : tok[2] == 'D' ? SDL_CONTROLLER_BUTTON_DPAD_DOWN : tok[2] == 'L' ? SDL_CONTROLLER_BUTTON_DPAD_LEFT : SDL_CONTROLLER_BUTTON_DPAD_RIGHT;
        return re_input_core(1u << b, (1u << b) | (1u << 29), -1, 0); }
    if (!strcmp(tok, "Q")) return -1;
    if (!strcmp(tok, "names")) { re_names = 1; return 1; }
    if (tok[0] == 'k') return re_input_core(0, 0, atoi(tok + 1), 0);
    if (tok[0] == 't' && re_typing) { SDL_Event te; memset(&te, 0, sizeof te); te.type = SDL_TEXTINPUT; snprintf(te.text.text, sizeof te.text.text, "%s", tok + 1); for (char *q = te.text.text; *q; q++) if (*q == '_') *q = ' '; return lk_re_event(&te) | 1; }   /* t<text> = typed text while a field is being typed ('_' = space; 2026-12-18, the 'text' pages) */
    { int x = 0, y = 0, d = 0, ww = 0, wh = 0; SDL_Event ev; memset(&ev, 0, sizeof ev); SDL_GetWindowSize(s_window, &ww, &wh); if (ww <= 0 || wh <= 0) { ww = lk_ws_bw; wh = lk_ws_bh; }
      if ((tok[0] == 'c' || tok[0] == 'r') && sscanf(tok + 1, "%d,%d", &x, &y) == 2) { ev.type = SDL_MOUSEBUTTONDOWN; ev.button.windowID = SDL_GetWindowID(s_window); ev.button.button = tok[0] == 'c' ? SDL_BUTTON_LEFT : SDL_BUTTON_RIGHT; ev.button.state = SDL_PRESSED; ev.button.clicks = 1;
          ev.button.x = (x * lk_ws_sc + lk_ws_sc / 2) * ww / lk_ws_bw; ev.button.y = (y * lk_ws_sc + lk_ws_sc / 2) * wh / lk_ws_bh; return lk_re_mouse(&ev); }
      { int x1 = 0, y1 = 0; if (tok[0] == 'd' && sscanf(tok + 1, "%d,%d,%d,%d", &x, &y, &x1, &y1) == 4) {   /* a left drag (trigger areas, 2026-12-18) */
          ev.type = SDL_MOUSEBUTTONDOWN; ev.button.windowID = SDL_GetWindowID(s_window); ev.button.button = SDL_BUTTON_LEFT; ev.button.state = SDL_PRESSED; ev.button.clicks = 1;
          ev.button.x = (x * lk_ws_sc + lk_ws_sc / 2) * ww / lk_ws_bw; ev.button.y = (y * lk_ws_sc + lk_ws_sc / 2) * wh / lk_ws_bh; lk_re_mouse(&ev);
          memset(&ev, 0, sizeof ev); ev.type = SDL_MOUSEMOTION; ev.motion.windowID = SDL_GetWindowID(s_window); ev.motion.state = SDL_BUTTON_LMASK;
          ev.motion.x = (x1 * lk_ws_sc + lk_ws_sc / 2) * ww / lk_ws_bw; ev.motion.y = (y1 * lk_ws_sc + lk_ws_sc / 2) * wh / lk_ws_bh; lk_re_mouse(&ev);
          memset(&ev, 0, sizeof ev); ev.type = SDL_MOUSEBUTTONUP; ev.button.windowID = SDL_GetWindowID(s_window); ev.button.button = SDL_BUTTON_LEFT; ev.button.state = SDL_RELEASED;
          ev.button.x = (x1 * lk_ws_sc + lk_ws_sc / 2) * ww / lk_ws_bw; ev.button.y = (y1 * lk_ws_sc + lk_ws_sc / 2) * wh / lk_ws_bh; lk_re_mouse(&ev); return 1; } }
      if (tok[0] == 'v' && sscanf(tok + 1, "%d,%d,%d", &x, &y, &d) == 3) { lk_ws_mx = x * lk_ws_sc; lk_ws_my = y * lk_ws_sc; ev.type = SDL_MOUSEWHEEL; ev.wheel.windowID = SDL_GetWindowID(s_window); ev.wheel.y = d; ev.wheel.preciseY = (float)d; return lk_re_mouse(&ev); } }
    printf("retest: unknown step '%s'\n", tok); return 1;
}

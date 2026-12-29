/* SCENES in the room editor (2026-12-28, user: cutscenes as in the original - people speak and walk given ways, over several rooms; 'intuitive, so that a user can simply build them himself').
   Category 'Scenes': the right column = the list of scenes or, in a scene, its steps one under the other + the settings of the chosen step; the room stays free at the left: WHO is chosen and WHERE TO is
   set by clicks in the room (a person / a cell).  The room shown is always the one the chosen step plays in.  'Play' starts the scene in the game at once.
   File <rooms>/scenes/scene_<n>.json (format + player: tools/patch_ownscene.py), saved after every change; own undo.
   Every line drawn is noted in rs_r[] with what left / right / A / X do there: the pad walks through exactly the lines on the screen. */
enum { RS_WALK, RS_FACE, RS_SAY, RS_WAIT, RS_ROOM, RS_SHOW, RS_HIDE, RS_SWITCH, RS_MUSIC, RS_FADE, RS_SOUND, RS_JUMP, RS_EMOTE, RS_ASK, RS_NOP };
#define RS_TALKS(op) ((op) == RS_SAY || (op) == RS_ASK)   /* has text pages */
static const struct { const char *json, *label, *help; } rs_op[RS_NOP] = {
    { "walk", "Walk", "Click in the room where to go: each click adds a point, a right click takes the last one away. Walls are walked round." },
    { "face", "Turn", "Click a cell to look there, or a person to look at them." },
    { "say", "Speak", "Click the person who speaks, then write the text." },
    { "wait", "Pause", "Nothing happens for this long." },
    { "room", "Change room", "The scene goes on in this room. Click the cell where {hero} arrives." },
    { "show", "Appear", "Click who appears, then the cell where." },
    { "hide", "Vanish", "Click who vanishes." },
    { "switch", "Switch", "Turns a switch on or off: exits, chests and people can wait for it." },
    { "music", "Music", "Another piece of music plays from here on." },
    { "fade", "Fade", "The picture turns black or white, or comes back. Texts stay readable. At the end of the scene it comes back by itself." },
    { "sound", "Sound", "A sound plays while the scene goes on. Confirm or a click on the sound opens the list." },
    { "jump", "Jump", "Hops on the spot. Click who jumps." },
    { "emote", "Feeling", "A sign over the head shows how somebody feels. Click who." },
    { "ask", "Question", "Asks with Yes / No below the text. Then add what happens with '+ When Yes' and '+ When No'; what comes after them happens either way." } };
/* the feelings: 9 x 9 pixels in a bubble (own drawings); . = the bubble's paper */
static const struct { const char *json, *label; uint32_t c1, c2; const char *px[9]; } rs_em[8] = {
    { "surprise", "Surprised", 0xFFD03020u, 0xFF901810u, { "...##....", "...###...", "...###...", "...###...", "...###...", "....#....", ".........", "...##o...", "...ooo..." } },
    { "question", "Puzzled", 0xFF2860C8u, 0xFF183C88u, { "..####...", ".##oo##..", ".oo..##..", "....##o..", "...##o...", "...##....", "...oo....", "...##....", "...oo...." } },
    { "silence", "Speechless", 0xFF404050u, 0xFF9090A0u, { ".........", ".........", ".........", ".........", "##.##.##.", "##.##.##.", "oo.oo.oo.", ".........", "........." } },
    { "love", "In love", 0xFFE83060u, 0xFFA81840u, { ".........", ".##...##.", "####.####", "#########", "########o", ".#######.", "..####o..", "...##o...", "....o...." } },
    { "anger", "Angry", 0xFFE02818u, 0xFF981008u, { "...#.#...", "...#.#...", "...#.#...", "####.####", ".........", "oooo.oooo", "...o.o...", "...o.o...", "...o.o..." } },
    { "sweat", "Embarrassed", 0xFF48A8F0u, 0xFF2068B0u, { "....#....", "....#....", "...###...", "...###...", "..#####..", "..####o..", "..####o..", "..###oo..", "...ooo..." } },
    { "music", "Cheerful", 0xFF20A050u, 0xFF106830u, { "...######", "...######", "...#....#", "...#....#", "...#....#", ".###..###", "####.####", "###o.###o", ".oo...oo." } },
    { "sleep", "Asleep", 0xFF6050B0u, 0xFFA098D8u, { "#####....", "...##....", "..##.....", ".##......", "#####....", ".....oooo", ".......o.", "......o..", ".....oooo" } } };
static uint32_t rs_empx(int k, int x, int y) {   /* pixel of the bubble 15 x 18 (tip = 7, 17), 0 = nothing */
    if (y >= 15) { const int d = abs(x - 7), w = 17 - y; return d <= w ? (d == w ? 0xFF181428u : 0xFFF8F8F0u) : 0; }
    if (x < 0 || y < 0 || x > 14) return 0; const int ex = x < 2 ? 2 - x : x > 12 ? x - 12 : 0, ey = y < 2 ? 2 - y : y > 12 ? y - 12 : 0; if (ex + ey > 2) return 0;   /* round corners */
    if (y == 14 && x >= 5 && x <= 9) return x == 5 || x == 9 ? 0xFF181428u : 0xFFF8F8F0u;
    if (ex == 2 || ey == 2 || ex + ey == 2) return 0xFF181428u; const char c = x >= 3 && x < 12 && y >= 3 && y < 12 ? rs_em[k & 7].px[y - 3][x - 3] : '.'; return c == '#' ? rs_em[k & 7].c1 : c == 'o' ? rs_em[k & 7].c2 : 0xFFF8F8F0u; }
static const struct { const char *json, *label; } rs_fd[3] = { { "clear", "Picture back" }, { "black", "Black" }, { "white", "White" } };   /* T->on of a fade */
enum { RSW_ENTER, RSW_AREA, RSW_TALK, RSW_CLEAR, RSW_SWITCH, RSW_NONE, RSW_N };
static const struct { const char *json, *label, *help; } rs_when[RSW_N] = {
    { "enter", "Entering the room", "Starts as soon as {hero} is in the room. Drag an area on the floor or click a person to start it there instead." },
    { "area", "Area on the floor", "Starts when {hero} steps on the blue area. Drag a rectangle on the floor to move it." },
    { "talk", "Talking to", "Starts after talking to this person. Click another person to change it." },
    { "cleared", "After the fight", "Starts when every enemy of the room is defeated." },
    { "switch", "By a switch", "Starts when this switch changes while {hero} is in the room." },
    { "none", "By a trigger", "Starts only from a trigger area or a floor switch with the action 'Play scene' (category Triggers)." } };
enum { RF_WHO, RF_POINTS, RF_SPEED, RF_PAR, RF_DIR, RF_SECS, RF_ROOM, RF_PLACE, RF_SW, RF_ON, RF_MUS, RF_WHEN, RF_SWHO, RF_ONCE, RF_SKIP, RF_FADE, RF_SND, RF_TIMES, RF_HIGH, RF_EMO, RF_COND, RF_SSW };
#define RS_MAXS 120
typedef struct { int op, who, npt, spd, dir, at, par, n, on, x, y, npage, cond; int16_t pt[16][2]; char wn[32], an[32]; char page[RE_FPG][200]; } rs_step;   /* who / at: 0 the hero, > 0 a figure's id, at -1 = a direction; wn / an: their names (for steps of rooms not open); n: frames / room (0 = back to the start) / switch + 1 / music / sound */
typedef struct { int num, once, noskip, sw, swoff, mark, room, when, a[4], who, ns; char name[48], wn[32]; rs_step s[RS_MAXS]; } rs_scene;
static rs_scene rs_m, *rs_und; static int rs_nund, rs_iund, rs_open, rs_sel = -1, rs_row = -1, rs_top, rs_menu, rs_msel, rs_n = -1, rs_num[200], rs_froom[200], rs_arm, rs_ltop, rs_lasts = -9; static char rs_fname[200][48];
static int rs_stop, rs_slast = -1;   /* rs_menu: 1 = which step, 2 = the list of sounds (first row shown) */
static struct { int l, r, a, x; } rs_r[260]; static int rs_nr, rs_yl0, rs_yl1;
static int16_t rs_wayc[600][2]; static int rs_nway;
static void rs_path(char *b, size_t n, int num) { char d[600]; re_roomsdir(d, sizeof d); lk_ws_mkdir(d); snprintf(b, n, "%s/scenes", d); lk_ws_mkdir(b); if (num > 0) snprintf(b, n, "%s/scenes/scene_%d.json", d, num); }
static lkj *rs_parse(const char *p, char **txt) { FILE *f = fopen(p, "rb"); long n; *txt = NULL; if (!f) return NULL; fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET); if (n < 0) n = 0; *txt = (char *)calloc(1, (size_t)n + 1);
    if (*txt && fread(*txt, 1, (size_t)n, f) != (size_t)n) { free(*txt); *txt = NULL; } fclose(f); if (!*txt) return NULL; if (!re_mx) re_mx = SDL_CreateMutex();
    SDL_LockMutex(re_mx); lkj_p = *txt; lkj *root = lkj_val(); SDL_UnlockMutex(re_mx);
    return root; }
static int rs_int(const lkj *o, const char *k, int def) { const lkj *q = lkj_get(o, k); return q && q->t == 1 ? (int)q->n : def; }
static int rs_whoj(const lkj *o, const char *k, int def) { const lkj *q = lkj_get(o, k); return !q ? def : q->t == 1 ? (int)q->n : q->s && !strcmp(q->s, "hero") ? 0 : def; }
static void rs_strj(const lkj *o, const char *k, char *b, size_t n) { const lkj *q = lkj_get(o, k); snprintf(b, n, "%s", q && q->s ? q->s : ""); }
static int rs_load(int num, rs_scene *S) {
    char p[900], *txt; rs_path(p, sizeof p, num); lkj *J = rs_parse(p, &txt), *st, *q, *e; if (!J || J->t != 4) { if (J) lkj_free(J); free(txt); return 0; }
    memset(S, 0, sizeof *S); S->num = num; S->mark = rs_int(J, "mark", -1); q = lkj_get(J, "once"); S->once = q && q->t == 5; q = lkj_get(J, "skip"); S->noskip = q && q->t == 6; rs_strj(J, "name", S->name, sizeof S->name);
    st = lkj_get(J, "start"); S->room = rs_int(st, "room", 0); S->who = rs_int(st, "who", 0); rs_strj(st, "who_name", S->wn, sizeof S->wn); for (int k = 0; k < 4; k++) S->a[k] = lkj_i(lkj_get(st, "area"), k, -1); S->when = RSW_NONE; S->sw = rs_int(st, "switch", -1) + 1; q = lkj_get(st, "switch_on"); S->swoff = q && q->t == 6;
    q = lkj_get(st, "when"); for (int k = 0; k < RSW_N; k++) if (q && q->s && !strcmp(q->s, rs_when[k].json)) S->when = k;
    for (e = (q = lkj_get(J, "steps")) && q->t == 3 ? q->v : NULL; e && S->ns < RS_MAXS; e = e->next) { rs_step *T = &S->s[S->ns]; const lkj *d = lkj_get(e, "do"), *a = lkj_get(e, "at"), *pe; memset(T, 0, sizeof *T); T->op = -1;
        for (int k = 0; k < RS_NOP; k++) if (d && d->s && !strcmp(d->s, rs_op[k].json)) T->op = k; if (T->op < 0) continue;
        T->who = rs_whoj(e, "who", 0); rs_strj(e, "who_name", T->wn, sizeof T->wn); rs_strj(e, "at_name", T->an, sizeof T->an); T->dir = rs_int(e, "dir", -1); T->at = a && a->t != 3 ? rs_whoj(e, "at", -1) : -1; T->x = a && a->t == 3 ? lkj_i(a, 0, -1) : -1; T->y = a && a->t == 3 ? lkj_i(a, 1, -1) : -1;
        q = lkj_get(e, "with_next"); T->par = q && q->t == 5; q = lkj_get(e, "on"); T->on = !(q && q->t == 6); T->spd = rs_int(e, "speed", 0);
        T->n = T->op == RS_WAIT ? rs_int(e, "frames", 60) : T->op == RS_ROOM ? rs_int(e, "to", 0) : T->op == RS_SWITCH ? rs_int(e, "switch", -1) + 1 : T->op == RS_MUSIC ? rs_int(e, "music", 0) : T->op == RS_FADE ? rs_int(e, "frames", 30) : T->op == RS_SOUND ? rs_int(e, "sound", 0) : T->op == RS_JUMP ? rs_int(e, "times", 1) : T->op == RS_EMOTE ? rs_int(e, "frames", 60) : T->op == RS_ASK ? rs_int(e, "switch", -1) + 1 : 0;
        q = lkj_get(e, "if"); T->cond = q && q->s ? !strcmp(q->s, "yes") ? 1 : !strcmp(q->s, "no") ? 2 : 0 : 0;
        if (T->op == RS_JUMP) { q = lkj_get(e, "height"); T->on = !(q && q->s && !strcmp(q->s, "small")); }
        if (T->op == RS_EMOTE) { q = lkj_get(e, "kind"); T->on = 0; for (int k = 0; k < 8; k++) if (q && q->s && !strcmp(q->s, rs_em[k].json)) T->on = k; }
        if (T->op == RS_FADE) { q = lkj_get(e, "to"); T->on = 1; for (int k = 0; k < 3; k++) if (q && q->s && !strcmp(q->s, rs_fd[k].json)) T->on = k; }
        for (pe = (q = lkj_get(e, "path")) && q->t == 3 ? q->v : NULL; pe && T->npt < 16; pe = pe->next) { T->pt[T->npt][0] = (int16_t)lkj_i(pe, 0, 0); T->pt[T->npt++][1] = (int16_t)lkj_i(pe, 1, 0); }
        for (pe = (q = lkj_get(e, "text")) && q->t == 3 ? q->v : NULL; pe && T->npage < RE_FPG; pe = pe->next) if (pe->s && pe->s[0]) snprintf(T->page[T->npage++], sizeof T->page[0], "%s", pe->s);
        S->ns++; }
    lkj_free(J); free(txt); return 1; }
static int rs_save(const rs_scene *S) {
    size_t cap = 65536 + (size_t)S->ns * 5200, n = 0; char *b = (char *)malloc(cap), p[900]; if (!b) return 0;
#define SP(...) do { int k_ = snprintf(b + n, cap - n, __VA_ARGS__); if (k_ > 0 && n + (size_t)k_ < cap) n += (size_t)k_; } while (0)
    SP("{\n \"scene\": %d,\n \"name\": \"%s\",\n", S->num, re_esc(S->name)); SP(" \"once\": %s,\n", S->once ? "true" : "false"); if (S->mark >= 0) SP(" \"mark\": %d,\n", S->mark); if (S->noskip) SP(" \"skip\": false,\n");
    SP(" \"start\": {\"room\": %d, \"when\": \"%s\"", S->room, rs_when[S->when].json); if (S->when == RSW_AREA) SP(", \"area\": [%d, %d, %d, %d]", S->a[0], S->a[1], S->a[2], S->a[3]); if (S->when == RSW_TALK) SP(", \"who\": %d, \"who_name\": \"%s\"", S->who, re_esc(S->wn)); if (S->sw > 0) SP(", \"switch\": %d, \"switch_on\": %s", S->sw - 1, S->swoff ? "false" : "true"); SP("},\n \"steps\": [");
    for (int i = 0; i < S->ns; i++) { const rs_step *T = &S->s[i]; SP("%s\n  {\"do\": \"%s\"", i ? "," : "", rs_op[T->op].json);
        if (T->op <= RS_SAY || T->op == RS_SHOW || T->op == RS_HIDE || T->op >= RS_JUMP) { if (T->who) SP(", \"who\": %d, \"who_name\": \"%s\"", T->who, re_esc(T->wn)); else SP(", \"who\": \"hero\""); }
        if (T->op == RS_WALK) { SP(", \"path\": ["); for (int k = 0; k < T->npt; k++) SP("%s[%d, %d]", k ? ", " : "", T->pt[k][0], T->pt[k][1]); SP("]"); if (T->spd && T->who) SP(", \"speed\": %d", T->spd); }
        if (T->op == RS_FACE) { if (T->at > 0) SP(", \"at\": %d, \"at_name\": \"%s\"", T->at, re_esc(T->an)); else if (!T->at) SP(", \"at\": \"hero\""); else SP(", \"dir\": %d", T->dir < 0 ? 2 : T->dir); }
        if (T->op == RS_ASK && T->n > 0) SP(", \"switch\": %d", T->n - 1); if (T->cond) SP(", \"if\": \"%s\"", T->cond == 1 ? "yes" : "no");
        if (RS_TALKS(T->op)) { SP(", \"text\": ["); for (int k = 0; k < T->npage; k++) SP("%s\"%s\"", k ? ", " : "", re_esc(T->page[k])); SP("]"); }
        if (T->op == RS_WAIT) SP(", \"frames\": %d", T->n); if (T->op == RS_ROOM) SP(", \"to\": %d", T->n);
        if ((T->op == RS_ROOM && T->n > 0) || T->op == RS_SHOW) { if (T->x >= 0) SP(", \"at\": [%d, %d]", T->x, T->y); if (T->dir >= 0) SP(", \"dir\": %d", T->dir); }
        if (T->op == RS_SWITCH) SP(", \"switch\": %d, \"on\": %s", T->n - 1, T->on ? "true" : "false"); if (T->op == RS_MUSIC) SP(", \"music\": %d", T->n);
        if (T->op == RS_FADE) SP(", \"to\": \"%s\", \"frames\": %d", rs_fd[T->on].json, T->n); if (T->op == RS_SOUND) SP(", \"sound\": %d", T->n);
        if (T->op == RS_JUMP) SP(", \"times\": %d, \"height\": \"%s\"", T->n, T->on ? "high" : "small"); if (T->op == RS_EMOTE) SP(", \"kind\": \"%s\", \"frames\": %d", rs_em[T->on & 7].json, T->n);
        if (T->par && (T->op == RS_WALK || T->op == RS_FADE || T->op == RS_JUMP || T->op == RS_EMOTE)) SP(", \"with_next\": true"); SP("}"); }
    SP("\n ]\n}\n");
#undef SP
    rs_path(p, sizeof p, S->num); const int ok = re_wfile(p, b); free(b); if (!ok) re_say("Could not save!", WS_RED); return ok; }
static void rs_scan(void) { char p[900]; DIR *d; struct dirent *de; rs_n = 0; rs_path(p, sizeof p, 0); if (!(d = opendir(p))) return;
    while ((de = readdir(d)) != NULL && rs_n < 200) { int num = 0; const char *x = strstr(de->d_name, ".json"); if (!x || x[5] || sscanf(de->d_name, "scene_%d.json", &num) != 1 || num < 1) continue; rs_num[rs_n++] = num; }
    closedir(d); for (int i = 0; i < rs_n; i++) for (int j = i + 1; j < rs_n; j++) if (rs_num[j] < rs_num[i]) { const int t = rs_num[i]; rs_num[i] = rs_num[j]; rs_num[j] = t; }
    for (int i = 0; i < rs_n; i++) { char *txt; char q[900]; rs_path(q, sizeof q, rs_num[i]); lkj *J = rs_parse(q, &txt); rs_strj(J, "name", rs_fname[i], sizeof rs_fname[i]); rs_froom[i] = rs_int(lkj_get(J, "start"), "room", 0); if (J) lkj_free(J); free(txt); } }
static const char *rs_scname(int num) { static char b[64]; if (rs_n < 0) rs_scan(); for (int i = 0; i < rs_n; i++) if (rs_num[i] == num && rs_fname[i][0]) return rs_fname[i]; if (num <= 0) return lk_ws_tr("(no scene)"); snprintf(b, sizeof b, "%s %d", lk_ws_tr("Sequence"), num); return b; }
static void rs_scstep(int *num, int d) { if (rs_n < 0) rs_scan(); int p = 0; for (int i = 0; i < rs_n; i++) if (rs_num[i] == *num) p = i + 1; p = (p + d + rs_n + 1) % (rs_n + 1); *num = p ? rs_num[p - 1] : 0; }   /* the trigger window's scene chooser */
static void rs_snap(void) {   /* after a change: a new undo step + the file */
    if (!rs_und) rs_und = (rs_scene *)calloc(24, sizeof *rs_und); if (rs_m.once && rs_m.mark < 0) { static uint8_t u[208]; memset(u, 0, sizeof u); re_marks_io(u, 0); if (!re_swl) re_sw_io(0); for (int v = 0; v < 208; v++) if (re_swn[v][0]) u[v] = 1;   /* the saved bit 'was played' */
        if (re_m.cflag >= 0 && re_m.cflag < 208) u[re_m.cflag] = 1; for (int k = 0; k < re_m.nf; k++) if (re_m.f[k].mark >= 0 && re_m.f[k].mark < 208) u[re_m.f[k].mark] = 1; int v = 0; while (v < 208 && u[v]) v++; if (v < 208) { rs_m.mark = v; u[v] = 1; re_marks_io(u, 1); } }
    if (rs_und) { if (rs_iund + 1 >= 24) { memmove(rs_und, rs_und + 1, 23 * sizeof *rs_und); rs_iund--; } if (rs_nund) rs_iund++; rs_und[rs_iund] = rs_m; rs_nund = rs_iund + 1; }
    rs_unsaved = !rs_save(&rs_m); }
static int rs_retry(void) {
    if (rs_unsaved) rs_unsaved = !rs_save(&rs_m);
    return !rs_unsaved;
}

/* Validate the test route, including the configured starting room. An unrelated
   unfinished room must not prevent a test. For deletion inspect incoming links. */
static int re_link_error(const char *kind, int src, const char *part, int step, int dest, int deleting) {
    char num[24] = "";
    if (step > 0) snprintf(num, sizeof num, " %d", step);
    snprintf(re_msg, sizeof re_msg, "%s %d / %s%s  >  %s %d  %s",
             lk_ws_tr(kind), src, lk_ws_tr(part), num, lk_ws_tr("Room"), dest,
             lk_ws_tr(deleting ? "In use" : "Missing"));
    re_msgc = WS_RED;
    re_actions = re_rooms = re_focus = 0;
    return 0;
}
static int re_links(int deleting, int scene) {
    static rs_scene sc;
    int queue[512], count = 0, pos = 0;
    uint8_t seen[512] = {0}, checked[200] = {0};
    re_scan(); rs_scan();
    if (re_startroom == -2) re_start_read();
    for (int i = 0; i < re_nfiles; i++) {
        const int room = re_froom[i];
        if (room >= 0 && room != deleting && (deleting || (scene ? room == rs_m.room : room == re_m.room || room == re_startroom))) {
            seen[i] = 1; queue[count++] = i;
        }
    }
    /* A scene can start in a room about to be deleted, or be played explicitly. */
    for (int a = 0; a < rs_n; a++) {
        if (deleting && rs_froom[a] == deleting) return re_link_error("Sequence", rs_num[a], "Start", 0, deleting, 1);
        if (scene && rs_num[a] == scene && re_gone(rs_froom[a])) return re_link_error("Sequence", scene, "Start", 0, rs_froom[a], 0);
    }
    while (pos < count) {
        const int i = queue[pos++], room = re_froom[i];
        const int ne = re_fne[i], nt = re_refs[i].ns;
        const int *triggers = re_refs[i].scenes;
        for (int k = 0; k < ne + 2; k++) {
            const int dest = k < ne ? re_feto[i][k] : k == ne ? re_refs[i].above : re_refs[i].below;
            if (dest < 816) continue;
            if (deleting ? dest == deleting : re_gone(dest)) {
                const char *part = k < ne ? "Exit" : k == ne ? "Room above" : "Room below";
                return re_link_error("Room", room, part, k < ne ? k + 1 : 0, dest, deleting);
            }
            for (int j = 0; j < re_nfiles; j++) if (!seen[j] && re_froom[j] == dest) {
                seen[j] = 1; queue[count++] = j;
            }
        }
        for (int k = 0; !deleting && k < nt; k++) {
            int found = 0;
            for (int a = 0; a < rs_n; a++) if (rs_num[a] == triggers[k]) found = 1;
            if (!found) {
                snprintf(re_msg, sizeof re_msg, "%s %d > %s %d %s", lk_ws_tr("Room"), room, lk_ws_tr("Sequence"), triggers[k], lk_ws_tr("Missing"));
                re_msgc = WS_RED; return 0;
            }
        }
        for (int a = 0; a < rs_n; a++) {
            if (checked[a]) continue;
            int use = deleting || rs_froom[a] == room || scene == rs_num[a];
            for (int k = 0; k < nt; k++) if (rs_num[a] == triggers[k]) use = 1;
            if (!use) continue;
            checked[a] = 1;
            if (!deleting && re_gone(rs_froom[a]))
                return re_link_error("Sequence", rs_num[a], "Start", 0, rs_froom[a], 0);
            if (!rs_load(rs_num[a], &sc)) continue;
            for (int k = 0; k < sc.ns; k++) {
                const int dest = sc.s[k].n;
                if (sc.s[k].op != RS_ROOM || dest <= 0) continue;
                if (deleting ? dest == deleting : re_gone(dest)) return re_link_error("Sequence", sc.num, "Step", k + 1, dest, deleting);
                for (int j = 0; j < re_nfiles; j++) if (!seen[j] && re_froom[j] == dest) {
                    seen[j] = 1; queue[count++] = j;
                }
            }
        }
    }
    return 1;
}
static int rs_on(void) { return re_cat_sel == 12 && rs_open; }
static int rs_canundo(int d) { return d < 0 ? rs_iund > 0 : rs_iund + 1 < rs_nund; }
static void rs_undogo(int d) { if (!rs_und || !rs_canundo(d)) return; rs_iund += d; rs_m = rs_und[rs_iund]; if (rs_sel >= rs_m.ns) rs_sel = rs_m.ns - 1; rs_menu = 0; rs_unsaved = !rs_save(&rs_m); rs_goroom(); }
/* ---------- people, rooms ---------- */
static int rs_person(const re_fig *F) { return !re_ischest(F) && !re_islift(F) && !re_isplat(F) && !(re_isfoe(F) && F->fight); }   /* own figures only: a fighting enemy obeys the game */
static int rs_figi(int id) { if (id > 0) for (int i = 0; i < re_m.nf; i++) if (re_m.f[i].id == id && rs_person(&re_m.f[i])) return i; return -1; }
static const char *rs_figname(const re_fig *F) { return F->name[0] ? F->name : re_elname(F->fig); }
static int rs_askof(int i) { for (int k = i - 1; k >= 0; k--) if (rs_m.s[k].op == RS_ASK) return k; return -1; }   /* the question a step's 'when Yes / No' belongs to */
static int rs_live(int j, int sel) {   /* does step j run on the way to step sel?  (questions sel says nothing about: Yes) */
    const int c = rs_m.s[j].cond, a = rs_askof(j); int want = 1; if (!c || a < 0) return 1; for (int q = sel; q >= 0 && q < rs_m.ns; ) { const int aq = rs_askof(q); if (aq == a && rs_m.s[q].cond) { want = rs_m.s[q].cond; break; } q = aq; } return c == want && rs_live(a, sel); }
static int rs_roomat(int i) { int r = rs_m.room; for (int k = 0; k <= i && k < rs_m.ns; k++) if (rs_m.s[k].op == RS_ROOM && rs_live(k, i)) r = rs_m.s[k].n > 0 ? rs_m.s[k].n : rs_m.room; return r; }   /* the room step i plays in (a 'change room' step: the new one) */
static const char *rs_name(int id, const char *cached, int room) { if (id == 0) return re_hero(); if (room == re_m.room) { const int k = rs_figi(id); if (k >= 0) return rs_figname(&re_m.f[k]); return id < 0 ? lk_ws_tr("(choose)") : lk_ws_tr("(gone)"); } return cached && *cached ? cached : "?"; }
static const char *rs_roomname(int r) { for (int i = 0; i < re_nfiles; i++) if (re_froom[i] == r) return re_froom[i] == re_m.room ? re_m.name : re_fname[i]; return r == re_m.room ? re_m.name : lk_ws_tr("(gone)"); }
static void rs_goroom(void) {   /* the editor shows the room of the chosen step */
    const int r = rs_roomat(rs_sel); if (r == re_m.room) return; if (re_nfiles < 0) re_scan();
    for (int i = 0; i < re_nfiles; i++) if (re_froom[i] == r) { if (re_open(i)) { re_nundo = 0; re_iundo = 0; re_snap(); re_view = 0; re_selt = re_selx = re_fpi = -1; if (re_nfiles < 0) re_scan(); re_opensay(); } return; }
    re_say("The room of this step is not there any more.", WS_RED); }
static void rs_select(int i) { if (i < -1) i = -1; if (i >= rs_m.ns) i = rs_m.ns - 1; rs_sel = i; rs_arm = 0; re_rect = 0; rs_goroom(); }
static void rs_stepsel(int d) { if (rs_open) rs_select(rs_sel + d); }
static void rs_setwho(int *id, char *nm, size_t n, int fi) { if (fi < 0) { *id = 0; nm[0] = 0; } else { *id = re_m.f[fi].id; snprintf(nm, n, "%s", rs_figname(&re_m.f[fi])); } }
static void rs_whostep(int *id, char *nm, size_t n, int d, int hero) {   /* the hero -> the people of the room -> the hero */
    int L[RE_MAXF + 1], c = 0, p = 0; if (hero) L[c++] = -1; for (int i = 0; i < re_m.nf; i++) if (rs_person(&re_m.f[i])) L[c++] = i; if (!c) return;
    for (int i = 0; i < c; i++) if ((L[i] < 0 && *id == 0) || (L[i] >= 0 && *id > 0 && re_m.f[L[i]].id == *id)) p = i; p = (p + d + c) % c; rs_setwho(id, nm, n, L[p]); }
static void rs_showfix(const rs_step *S) {   /* who appears by a step is not there before */
    const int k = S->op == RS_SHOW ? rs_figi(S->who) : -1; if (k < 0 || re_m.f[k].hid) return; for (int i = 0; i < rs_m.ns && &rs_m.s[i] != S; i++) if (rs_m.s[i].op == RS_HIDE && rs_m.s[i].who == S->who) return;
    re_m.f[k].hid = 1; re_snap(); re_say("This person is now hidden until this step (see 'Is there' in their window).", WS_GOLD); }
/* ---------- where everybody is before a step ---------- */
static struct { int x, y, on; } rs_p[RE_MAXF + 1];   /* the people of the room shown, last = the hero */
static void rs_sim(int upto) {
    int cur = rs_m.room, H = RE_MAXF, sx = -1, sy = -1; for (int i = 0; i < re_m.nf; i++) { rs_p[i].x = re_m.f[i].x; rs_p[i].y = re_m.f[i].y; rs_p[i].on = !re_m.f[i].hid; }
    if (rs_m.when == RSW_AREA) { sx = (rs_m.a[0] + rs_m.a[2]) / 2; sy = (rs_m.a[1] + rs_m.a[3]) / 2; } else if (rs_m.when == RSW_TALK && re_m.room == rs_m.room) { const int k = rs_figi(rs_m.who); if (k >= 0) { static const int dx[4] = { 0, 1, 0, -1 }, dy[4] = { -1, 0, 1, 0 }; sx = re_m.f[k].x + dx[re_m.f[k].face & 3]; sy = re_m.f[k].y + dy[re_m.f[k].face & 3]; } }
    rs_p[H].x = sx; rs_p[H].y = sy; rs_p[H].on = 1;
    for (int i = 0; i < upto && i < rs_m.ns; i++) { const rs_step *T = &rs_m.s[i]; if (!rs_live(i, upto)) continue; const int k = T->who ? (cur == re_m.room ? rs_figi(T->who) : -1) : H;
        if (T->op == RS_ROOM) { if (T->n > 0) { cur = T->n; rs_p[H].x = T->x; rs_p[H].y = T->y; } else { cur = rs_m.room; rs_p[H].x = sx; rs_p[H].y = sy; } continue; }
        if (k < 0) continue; if (T->op == RS_WALK && T->npt) { rs_p[k].x = T->pt[T->npt - 1][0]; rs_p[k].y = T->pt[T->npt - 1][1]; }
        if (T->op == RS_SHOW) { rs_p[k].on = 1; if (T->x >= 0) { rs_p[k].x = T->x; rs_p[k].y = T->y; } } if (T->op == RS_HIDE) rs_p[k].on = 0; } }
static int rs_hw(int x, int y) { if (x < -12 || y < -12 || x >= 62 || y >= 62 || !re_R) return 0x4000; int w = re_R->hm[(y + 12) * 74 + x + 12]; for (int i = 0; i < re_m.nf; i++) if (re_m.f[i].x == x && re_m.f[i].y == y && rs_person(&re_m.f[i])) w &= ~0x4000; return w; }
static int rs_way(int x0, int y0, int x1, int y1, int hero, int16_t (*out)[2], int max) {   /* the way the game will take (the same rules as tools/patch_ownscene.py lk_sc_way); 0 = none found */
    static const int dx[4] = { 0, 1, 0, -1 }, dy[4] = { -1, 0, 1, 0 }; static int16_t ds[74 * 74]; static int qu[74 * 74]; int qa = 0, qb = 0, n = 0; x0 += 12; y0 += 12; x1 += 12; y1 += 12; if (!re_R || x0 < 0 || y0 < 0 || x1 < 0 || y1 < 0 || x0 >= 74 || y0 >= 74 || x1 >= 74 || y1 >= 74) return 0;
#define RS_H(x, y) ((rs_hw((x) - 12, (y) - 12) >> 8) & 15)
    for (int i = 0; i < 74 * 74; i++) ds[i] = -1; ds[y1 * 74 + x1] = 0; qu[qb++] = y1 * 74 + x1;
    while (qa < qb && ds[y0 * 74 + x0] < 0) { const int c = qu[qa++], cx = c % 74, cy = c / 74, hc = RS_H(cx, cy); for (int k = 0; k < 4; k++) { const int nx = cx + dx[k], ny = cy + dy[k]; if (nx < 0 || ny < 0 || nx >= 74 || ny >= 74 || ds[ny * 74 + nx] >= 0) continue;
            const int w = rs_hw(nx - 12, ny - 12), up = hc - ((w >> 8) & 15), st = nx == x0 && ny == y0, ty = w & 0x3F; if (!st && ((w & 0x4000) || (ty >= 1 && ty <= 7))) continue; if (hero ? up > 2 : (up > 1 || up < -1)) continue; ds[ny * 74 + nx] = (int16_t)(ds[c] + 1); qu[qb++] = ny * 74 + nx; } }
    if (ds[y0 * 74 + x0] <= 0) return 0;
    for (int cx = x0, cy = y0, dr = -1; (cx != x1 || cy != y1) && n < max; ) { int pick = -1; for (int k = 0; k < 4; k++) { const int nx = cx + dx[k], ny = cy + dy[k]; if (nx < 0 || ny < 0 || nx >= 74 || ny >= 74 || ds[ny * 74 + nx] != ds[cy * 74 + cx] - 1) continue; const int up = RS_H(nx, ny) - RS_H(cx, cy); if (hero ? up > 2 : (up > 1 || up < -1)) continue; if (pick < 0 || k == dr) pick = k; }
        if (pick < 0) break; dr = pick; cx += dx[pick]; cy += dy[pick]; out[n][0] = (int16_t)(cx - 12); out[n++][1] = (int16_t)(cy - 12); }
#undef RS_H
    return n; }
/* ---------- the room: marks over the picture, clicks ---------- */
static int rs_scr(int x, int y, int *px, int *py) { const int Z = 1 << re_z; if (x < 0 || y < 0 || x >= RE_N || y >= RE_N) return 0; re_cellpt(x, y, re_hh(x, y), px, py); *px = (int)floor((double)(*px - re_vx) / Z) + re_cx0; *py = (int)floor((double)(*py + 8 - re_vy) / Z) + re_cy0; return *px > re_cx0 + 4 && *py > re_cy0 + 4 && *px < re_cx1 - 4 && *py < re_cy1 - 4; }
static void rs_tag(int x, int y, const char *t, uint32_t c, int up) { int px, py; if (!rs_scr(x, y, &px, &py)) return; const int w = ws_tw(t) + 8; int X = px - w / 2, Y = py - up; if (X < re_cx0 + 1) X = re_cx0 + 1; if (X + w > re_cx1) X = re_cx1 - w; if (Y < re_cy0 + 1) Y = re_cy0 + 1; re_pill(X, Y, w, 13, c); ws_text(X + 4, Y + 1, t, RE_INK, 0); }
static void rs_group(int i, int *a, int *b);
static void rs_marks(void) {   /* over the room picture */
    if (!rs_on() || rs_roomat(rs_sel) != re_m.room) return; const int Z = 1 << re_z, up = 44 / Z + 12; const rs_step *T = rs_sel >= 0 && rs_sel < rs_m.ns ? &rs_m.s[rs_sel] : NULL; char nb[16];
    if (!T) { if (rs_m.when == RSW_AREA) re_tdraw(rs_m.a[0], rs_m.a[1], rs_m.a[2], rs_m.a[3], 0xFF40D0F0u, 255, 90, re_cx0, re_cy0, re_cx1, re_cy1); if (re_rect) re_tdraw(re_rx, re_ry, re_cx, re_cy, WS_GOLD, 255, 90, re_cx0, re_cy0, re_cx1, re_cy1);
        if (rs_m.when == RSW_TALK) { const int k = rs_figi(rs_m.who); if (k >= 0) { re_diamond(re_m.f[k].x, re_m.f[k].y, 0xFF40D0F0u, 255, 90, re_cx0, re_cy0, re_cx1, re_cy1); rs_tag(re_m.f[k].x, re_m.f[k].y, rs_figname(&re_m.f[k]), 0xFF40D0F0u, up); } } return; }
    rs_sim(rs_sel);
    for (int i = 0; i < re_m.nf; i++) if (rs_person(&re_m.f[i]) && rs_p[i].on && (rs_p[i].x != re_m.f[i].x || rs_p[i].y != re_m.f[i].y)) { int px, py; if (rs_scr(rs_p[i].x, rs_p[i].y, &px, &py)) re_figdraw(lkr_figure_of(re_cat, re_m.f[i].fig), re_m.f[i].face, px, py, 48 / Z, 64 / Z, re_cx0, re_cy0, re_cx1, re_cy1); }   /* where earlier steps have led them */
    const int wk = T->op == RS_WALK || T->op == RS_FACE || T->op == RS_SAY || T->op == RS_SHOW || T->op == RS_HIDE || T->op >= RS_JUMP, k = !wk ? -1 : T->who ? rs_figi(T->who) : RE_MAXF; const int H = RE_MAXF;
    if (rs_p[H].x >= 0 && rs_p[H].on && k != H && T->op != RS_ROOM) rs_tag(rs_p[H].x, rs_p[H].y, re_hero(), 0xFFC0C8E0u, 6);
    if (T->op == RS_EMOTE && k >= 0 && rs_p[k].x >= 0) { int px, py; if (rs_scr(rs_p[k].x, rs_p[k].y, &px, &py)) for (int j = 0; j < 18; j++) for (int q = 0; q < 15; q++) { const uint32_t c = rs_empx(T->on, q, j); const int X = px - 7 + q, Y = py - up - 20 + j; if (c && X > re_cx0 && X < re_cx1 && Y > re_cy0 && Y < re_cy1) ws_rect(X, Y, 1, 1, c); } }   /* the bubble above the name */
    if (T->op == RS_WALK) { int a, b; rs_group(rs_sel, &a, &b);   /* who walks at the same time: their goals in blue with the name */
        for (int i = a; i <= b; i++) { const rs_step *Q = &rs_m.s[i]; if (i == rs_sel || Q->op != RS_WALK || !Q->npt) continue; const int gx = Q->pt[Q->npt - 1][0], gy = Q->pt[Q->npt - 1][1]; re_diamond(gx, gy, 0xFF40D0F0u, 200, 60, re_cx0, re_cy0, re_cx1, re_cy1); rs_tag(gx, gy, rs_name(Q->who, Q->wn, re_m.room), 0xFF40D0F0u, 6); } }
    if (T->op == RS_WALK && k >= 0) { int x = rs_p[k].x, y = rs_p[k].y, bad = 0; rs_nway = 0;
        for (int q = 0; q < T->npt; q++) { if (x >= 0) { int16_t w[300][2]; const int n = rs_way(x, y, T->pt[q][0], T->pt[q][1], !T->who, w, 300); if (!n && (x != T->pt[q][0] || y != T->pt[q][1])) bad = 1; for (int c = 0; c < n; c++) { int px, py; if (rs_scr(w[c][0], w[c][1], &px, &py)) { ws_rect(px - 3, py - 2, 7, 5, 0xFF0C0E14u); ws_rect(px - 2, py - 1, 5, 3, WS_GOLD); } } } x = T->pt[q][0]; y = T->pt[q][1]; }
        for (int q = 0; q < T->npt; q++) { re_diamond(T->pt[q][0], T->pt[q][1], WS_GOLD, 255, 90, re_cx0, re_cy0, re_cx1, re_cy1); snprintf(nb, sizeof nb, "%d", q + 1); rs_tag(T->pt[q][0], T->pt[q][1], nb, WS_GOLD, 6); }
        if (bad) { const char *t = lk_ws_tr("No free way there: it would walk through walls."); re_pill(re_cx0 + 4, re_cy1 - 20, ws_tw(t) + 12, 16, 0xE0402020u); ws_text(re_cx0 + 10, re_cy1 - 18, t, 0xFFFFC0A0u, re_cx1 - re_cx0 - 20); } }
    if ((T->op == RS_SHOW || (T->op == RS_ROOM && T->n > 0)) && T->x >= 0) { re_diamond(T->x, T->y, WS_GOLD, 255, 110, re_cx0, re_cy0, re_cx1, re_cy1); if (T->op == RS_ROOM) rs_tag(T->x, T->y, re_hero(), WS_GOLD, 6); else if (k >= 0 && k < H) { int px, py; if (rs_scr(T->x, T->y, &px, &py)) re_figdraw(lkr_figure_of(re_cat, re_m.f[k].fig), T->dir >= 0 ? T->dir : re_m.f[k].face, px, py, 48 / Z, 64 / Z, re_cx0, re_cy0, re_cx1, re_cy1); } }
    if (k >= 0 && rs_p[k].x >= 0) { re_diamond(rs_p[k].x, rs_p[k].y, 0xFF40D0F0u, 255, 90, re_cx0, re_cy0, re_cx1, re_cy1); rs_tag(rs_p[k].x, rs_p[k].y, k == H ? re_hero() : rs_figname(&re_m.f[k]), 0xFF40D0F0u, k == H ? 6 : up); }
    if (T->op == RS_FACE && T->at > 0) { const int a = rs_figi(T->at); if (a >= 0) re_diamond(rs_p[a].x, rs_p[a].y, WS_GOLD, 255, 90, re_cx0, re_cy0, re_cx1, re_cy1); }
    if (RS_TALKS(T->op)) { const int ty = re_typing == 11, h = 62, w = re_cx1 - re_cx0 - 16 < 420 ? re_cx1 - re_cx0 - 16 : 420, X = (re_cx0 + re_cx1 - w) / 2, Y = re_cy1 - h - 5, pg = ty ? re_tpage : 0; char tx[260];   /* the text box as it will stand there, big enough to read while typing */
        snprintf(tx, sizeof tx, "%s%s", ty ? re_tbuf : T->npage ? T->page[pg] : "", ty && (SDL_GetTicks() / 400) % 2 ? "_" : ""); re_pill(X, Y, w, h, 0xF0101830u); re_frame(X, Y, w, h, ty ? WS_GOLD : RE_LINE);
        { char hd[96]; snprintf(hd, sizeof hd, "%s  %d / %d", rs_name(T->who, T->wn, re_m.room), pg + 1, ty && re_tpage >= T->npage ? re_tpage + 1 : T->npage > 0 ? T->npage : 1); ws_text(X + 8, Y + 3, hd, 0xFF40D0F0u, w - 16); }
        if (tx[0]) ws_wrap(X + 8, Y + 17, w - 16, 3, tx, RE_TXT); else ws_wrap(X + 8, Y + 17, w - 16, 3, lk_ws_tr("No text yet: choose '+ New page' on the right."), RE_DIM); } }
static int rs_personat(int x, int y) {   /* the person on a cell (where they stand in this step), RE_MAXF = the hero, -1 nobody */
    rs_sim(rs_sel < 0 ? 0 : rs_sel); for (int i = re_m.nf - 1; i >= 0; i--) if (rs_person(&re_m.f[i]) && ((rs_p[i].x == x && rs_p[i].y == y) || (re_m.f[i].x == x && re_m.f[i].y == y))) return i; return rs_sel >= 0 && rs_p[RE_MAXF].x == x && rs_p[RE_MAXF].y == y ? RE_MAXF : -1; }
static int rs_pick(int mx, int my, int *x, int *y) {   /* a click on a person's PICTURE means the person (their feet stand on another cell than the head seems to): 1 = their cell */
    if (!rs_on() || !re_cat || re_plan || mx < re_cx0 || my < re_cy0 || mx >= re_cx1 || my >= re_cy1) return 0; const int Z = 1 << re_z; int best = -1; rs_sim(rs_sel < 0 ? 0 : rs_sel);
    for (int i = 0; i < re_m.nf; i++) { if (!rs_person(&re_m.f[i])) continue; const int fi = lkr_figure_of(re_cat, re_m.f[i].fig); if (fi < 0) continue; const int r = re_m.f[i].face & 3; const struct lkc_fig *G = &re_cat->fig[fi];
        for (int q = 0; q < 2; q++) { const int cx = q ? re_m.f[i].x : rs_p[i].x, cy = q ? re_m.f[i].y : rs_p[i].y; int px, py; if (!rs_scr(cx, cy, &px, &py)) continue; const int u = (mx - px) * Z - G->pose[r].x0, v = (my - py) * Z - G->pose[r].y0, w = G->pose[r].w, h = G->pose[r].h; int hit = 0;
            for (int b = -2; b <= 2 && !hit; b++) for (int a = -2; a <= 2 && !hit; a++) if (u + a >= 0 && v + b >= 0 && u + a < w && v + b < h && G->pose[r].px[(v + b) * w + u + a] != 0xFFFF) hit = 1;
            if (hit && cx + cy > best) { best = cx + cy; *x = cx; *y = cy; } } }
    return best >= 0; }
static int rs_typeclick(int mx, int my) {   /* while a text is typed: a click on a person makes them the speaker, the typing goes on */
    int x, y; if (re_typing != 11 || rs_sel < 0 || rs_sel >= rs_m.ns || !rs_pick(mx, my, &x, &y)) return 0; const int p = rs_personat(x, y); if (p < 0 || p >= RE_MAXF) return 0; rs_step *T = &rs_m.s[rs_sel]; rs_setwho(&T->who, T->wn, sizeof T->wn, p); rs_snap(); return 1; }
static int rs_dragok(int x, int y) { return rs_on() && rs_sel < 0 && rs_personat(x, y) < 0; }   /* the start step: a drag on the floor = the start area */
static void rs_apply(int x, int y, int erase) {   /* a click / A on a cell of the room */
    if (!rs_open) { re_say("Choose a scene on the right or make a new one.", WS_GOLD); return; } rs_menu = 0;
    if (rs_roomat(rs_sel) != re_m.room) { rs_goroom(); return; }
    const int p = rs_personat(x, y), pf = p >= 0 && p < RE_MAXF ? p : -1;
    if (rs_sel < 0) { if (erase) { re_rect = 0; return; }
        if (!re_rect && pf >= 0) { rs_m.when = RSW_TALK; rs_setwho(&rs_m.who, rs_m.wn, sizeof rs_m.wn, pf); rs_snap(); re_say("The scene starts after talking to this person.", WS_GREEN); return; }
        if (!re_rect) { re_rect = 1; re_rx = x; re_ry = y; re_say("Now the opposite corner of the start area.", WS_GOLD); return; }
        re_rect = 0; rs_m.when = RSW_AREA; rs_m.a[0] = re_rx < x ? re_rx : x; rs_m.a[2] = re_rx < x ? x : re_rx; rs_m.a[1] = re_ry < y ? re_ry : y; rs_m.a[3] = re_ry < y ? y : re_ry; rs_snap(); re_sayh("The scene starts when %s steps on the blue area.", WS_GREEN); return; }
    rs_step *T = &rs_m.s[rs_sel];
    if (T->op == RS_WALK) { if (erase) { if (T->npt) { T->npt--; rs_snap(); } return; }
        if (p >= 0) { int id; char nm[32]; rs_setwho(&id, nm, sizeof nm, pf); if (id != T->who || !T->npt) { T->who = id; snprintf(T->wn, sizeof T->wn, "%s", nm); rs_snap(); re_say("Now click where to go.", WS_GOLD); return; } }
        if (T->npt >= 16) { re_say("At most 16 points: add another step.", WS_RED); return; }
        if (!re_m.h[x][y]) { re_say("There is no floor.", WS_RED); return; }
        T->pt[T->npt][0] = (int16_t)x; T->pt[T->npt++][1] = (int16_t)y; rs_snap(); return; }
    if (T->op == RS_FACE) { if (p >= 0) { int id; char nm[32]; rs_setwho(&id, nm, sizeof nm, pf); if (id == T->who) return; T->at = id; snprintf(T->an, sizeof T->an, "%s", nm); rs_snap(); return; }
        const int k = T->who ? rs_figi(T->who) : RE_MAXF; if (k >= 0 && rs_p[k].x >= 0) { const int dx = x - rs_p[k].x, dy = y - rs_p[k].y; T->at = -1; T->dir = abs(dx) >= abs(dy) ? (dx > 0 ? 1 : 3) : dy > 0 ? 2 : 0; rs_snap(); } return; }
    if (T->op == RS_SAY || T->op == RS_HIDE || T->op == RS_SHOW || T->op >= RS_JUMP) { if (p >= 0) { rs_setwho(&T->who, T->wn, sizeof T->wn, pf); rs_snap(); rs_showfix(T); return; } if (T->op != RS_SHOW) return; }
    if (T->op == RS_SHOW || (T->op == RS_ROOM && T->n > 0)) { if (!re_m.h[x][y]) { re_say("There is no floor.", WS_RED); return; } if (T->x == x && T->y == y) T->dir = (T->dir + 1) & 3; else { T->x = x; T->y = y; } rs_snap(); re_say("Click the same cell again to turn.", WS_GREEN); } }
/* ---------- the column ---------- */
static const char *const rs_dn[4] = { "NE", "SE", "SW", "NW" };
static const char *rs_musname(int num) { for (int i = 0; i < LK_WS_NP; i++) if (lk_ws_pieces[i].num == num) return lk_ws_tr(lk_ws_pieces[i].name); return "-"; }
static int rs_sndi(int num) { for (int i = 0; i < LK_WS_NE; i++) if (lk_ws_sfx[i].num == num) return i; return -1; }   /* the workshop's list of sound effects (modws.c) */
static const char *rs_sndname(int num) { const int i = rs_sndi(num); return i >= 0 ? lk_ws_trk(lk_ws_sfx[i].name) : "-"; }
static void rs_sndlisten(int num) { const char *f = lk_sfxmod_file(num); if (f) { char d[1100], p[1400]; lk_ws_musicdir(d, sizeof d); snprintf(p, sizeof p, "%s/%s", d, f); lk_sfxmod_listen(num, p); } else lk_musmod_origpv(num); }
static void rs_text(int i, char *b, size_t n) {   /* a step in words */
    const rs_step *T = &rs_m.s[i]; const int r = rs_roomat(i); const char *w = rs_name(T->who, T->wn, r); char k[48];
    switch (T->op) {
    case RS_SAY: snprintf(b, n, "%s: %s", w, T->npage ? T->page[0] : "..."); break;
    case RS_ASK: snprintf(b, n, "? %s: %s", w, T->npage ? T->page[T->npage - 1] : "..."); break;
    case RS_WAIT: snprintf(b, n, "%s %d.%d s", lk_ws_tr(rs_op[T->op].label), T->n / 60, T->n % 60 / 6); break;
    case RS_ROOM: snprintf(b, n, "> %s", T->n > 0 ? rs_roomname(T->n) : rs_roomname(rs_m.room)); break;
    case RS_SWITCH: snprintf(b, n, "%s %s", T->n > 0 ? re_sw_name(T->n - 1) : lk_ws_tr("(no switch)"), lk_ws_tr(T->on ? "On" : "Off")); break;
    case RS_MUSIC: snprintf(b, n, "%s: %s", lk_ws_tr("Music"), rs_musname(T->n)); break;
    case RS_FADE: snprintf(k, sizeof k, "%s", lk_ws_tr("Fade")); snprintf(b, n, "%s: %s", k, lk_ws_tr(rs_fd[T->on].label)); break;
    case RS_SOUND: snprintf(k, sizeof k, "%s", lk_ws_tr("Sound")); snprintf(b, n, "%s: %s", k, rs_sndname(T->n)); break;
    case RS_EMOTE: snprintf(b, n, "%s: %s", w, lk_ws_tr(rs_em[T->on & 7].label)); break;
    default: snprintf(k, sizeof k, "%s", lk_ws_tr(rs_op[T->op].label)); snprintf(b, n, "%s: %s%s", w, k, T->op == RS_WALK && !T->npt ? " ?" : ""); } }
static void rs_reg(int l, int r, int a, int x, int X0, int Y0, int W, int Hh) { if (rs_nr >= 260) return; rs_r[rs_nr].l = l; rs_r[rs_nr].r = r; rs_r[rs_nr].a = a; rs_r[rs_nr].x = x; if (re_focus == 1 && rs_row == rs_nr) re_frame(X0 - 2, Y0 - 1, W + 4, Hh + 2, WS_GOLD); rs_nr++; }
static void rs_line(int X, int *y, int W, const char *label, const char *val, int f, int lr, int a, uint32_t c) {   /* one setting: label small above?  no: label left, < value > right as in the windows, a little lower */
    const int c0 = REH_SC * 1000 + 300 + 3 * f, lw = W * 34 / 100, vx = X + lw, vw = W - lw, on = re_focus == 1 && rs_row == rs_nr; ws_text(X, *y + 1, label, RE_DIM, lw - 3); re_pill(vx, *y, vw, 14, RE_CARD);
    if (lr) { re_tri(vx + 3, *y + 4, -1, on ? WS_GOLD : RE_DIM); re_tri(vx + vw - 7, *y + 4, 1, on ? WS_GOLD : RE_DIM); ws_hit(vx, *y, vx + vw / 3, *y + 13, WSH_RE, c0, NULL); ws_hit(vx + vw * 2 / 3, *y, vx + vw, *y + 13, WSH_RE, c0 + 1, NULL); }
    { const int tw = ws_tw(val), mw = vw - 22; ws_text(vx + 11 + (tw < mw ? (mw - tw) / 2 : 0), *y + 1, val, c, mw); } if (a) ws_hit(vx + (lr ? vw / 3 : 0), *y, vx + (lr ? vw * 2 / 3 : vw), *y + 13, WSH_RE, c0 + 2, NULL);
    rs_reg(lr ? c0 : -1, lr ? c0 + 1 : -1, a ? c0 + 2 : lr ? c0 + 1 : -1, -1, X, *y, W, 13); *y += 16; }
static void rs_col(int LX, int CY, int IW, int DX1, int DY1) {   /* the column of the category 'Scenes' */
    char t[300]; int y = CY; (void)DX1; rs_nr = 0; rs_yl0 = rs_yl1 = 0; if (rs_n < 0) rs_scan();
    if (!rs_open) {   /* the list of scenes */
        const char *h = lk_ws_trk("A scene plays by itself: people speak, walk and turn, also through several rooms."); const int nl = re_nlines(h, IW); ws_wrap(LX, y, IW, nl, h, RE_DIM); y += 14 * nl + 4;
        { const char *nt = lk_ws_tr("+ New scene"); re_pill(LX, y, IW, 16, WS_GOLD); ws_text(LX + (IW - ws_tw(nt)) / 2, y + 2, nt, RE_INK, 0); ws_hit(LX, y, LX + IW, y + 15, WSH_RE, REH_SC * 1000 + 206, NULL); rs_reg(-1, -1, REH_SC * 1000 + 206, -1, LX, y, IW, 15); y += 21; }
        const int rows = (DY1 - y - 2) / 26; const int cur = rs_row - 1; if (re_focus == 1 && cur >= 0) { if (cur < rs_ltop) rs_ltop = cur; if (cur >= rs_ltop + rows) rs_ltop = cur - rows + 1; } if (rs_ltop > rs_n - rows) rs_ltop = rs_n - rows; if (rs_ltop < 0) rs_ltop = 0; rs_yl0 = y; rs_yl1 = DY1;
        for (int i = 0; i < rs_n; i++) { const int in = i >= rs_ltop && i < rs_ltop + rows; if (!in) { if (rs_nr < 260) { rs_r[rs_nr].l = rs_r[rs_nr].r = rs_r[rs_nr].x = -1; rs_r[rs_nr++].a = REH_SC * 1000 + 700 + i; } continue; }
            re_pill(LX, y, IW, 24, RE_CARD); ws_text(LX + 5, y + 1, rs_scname(rs_num[i]), RE_TXT, IW - 10); ws_text(LX + 5, y + 12, rs_roomname(rs_froom[i]), RE_DIM, IW - 10); ws_hit(LX, y, LX + IW, y + 23, WSH_RE, REH_SC * 1000 + 700 + i, NULL); rs_reg(-1, -1, REH_SC * 1000 + 700 + i, -1, LX, y, IW, 23); y += 26; }
        if (rs_row >= rs_nr) rs_row = rs_nr - 1; return; }
    /* a scene: back + play, name */
    { const char *bt = lk_ws_tr("Scenes"), *pt = lk_ws_tr("Play"); const int bw = ws_tw(bt) + 16, pw = ws_tw(pt) + 22; re_pill(LX, y, bw, 15, RE_CARD); re_tri(LX + 4, y + 4, -1, RE_TXT); ws_text(LX + 11, y + 1, bt, RE_TXT, 0); ws_hit(LX, y, LX + bw, y + 14, WSH_RE, REH_SC * 1000 + 201, NULL); rs_reg(-1, -1, REH_SC * 1000 + 201, -1, LX, y, bw, 14);
      const int px = LX + IW - pw; re_pill(px, y, pw, 15, WS_GOLD); re_tri(px + 7, y + 4, 1, RE_INK); ws_text(px + 15, y + 1, pt, RE_INK, 0); ws_hit(px, y, px + pw, y + 14, WSH_RE, REH_SC * 1000 + 203, NULL); rs_reg(-1, -1, REH_SC * 1000 + 203, -1, px, y, pw, 14); y += 19; }
    { const int ty = re_typing == 10; re_pill(LX, y, IW, 14, ty ? RE_LINE : RE_PANEL); const int xe = ws_text(LX + 2, y + 1, ty ? re_tbuf : rs_m.name, WS_GOLD, IW - 6); if (ty && (SDL_GetTicks() / 400) % 2) ws_rect(xe + 1, y + 1, 1, 11, WS_GOLD); ws_hit(LX, y, LX + IW, y + 13, WSH_RE, REH_SC * 1000 + 202, NULL); rs_reg(-1, -1, REH_SC * 1000 + 202, -1, LX, y, IW, 13); y += 17; }
    const rs_step *T = rs_sel >= 0 && rs_sel < rs_m.ns ? &rs_m.s[rs_sel] : NULL; const char *help = lk_ws_trk(T ? rs_op[T->op].help : rs_when[rs_m.when].help); char hb[400]; snprintf(hb, sizeof hb, "%s", help);
    int nset = T ? (T->op == RS_WALK ? (T->who ? 5 : 4) : T->op == RS_FACE ? 2 : T->op == RS_SAY ? 1 : T->op == RS_WAIT ? 1 : T->op == RS_ROOM ? (T->n > 0 ? 2 : 1) : T->op == RS_SHOW ? 2 : T->op == RS_HIDE ? 1 : T->op == RS_SWITCH ? 2 : T->op == RS_FADE ? 3 : T->op == RS_JUMP ? (T->who ? 4 : 3) : T->op == RS_EMOTE ? 4 : T->op == RS_ASK ? 4 : 1) : rs_m.when == RSW_TALK ? 5 : 4; if (T && rs_askof(rs_sel) >= 0) nset++; int hl = re_nlines(hb, IW); if (hl > 6) hl = 6;
    const int pgs = T && RS_TALKS(T->op) ? 14 * (T->npage + (T->npage < RE_FPG)) + 4 : 0; int seth = 20 + 16 * nset + pgs + 14 * hl; int lh = DY1 - y - seth - 22; const int lmin = (rs_m.ns + 1 < 5 ? rs_m.ns + 1 : 5) * 14; if (lh < lmin) { const int cut = (lmin - lh + 13) / 14; hl = hl > cut ? hl - cut : 0; seth = 20 + 16 * nset + pgs + 14 * hl; lh = DY1 - y - seth - 22; } if (lh < 3 * 14) lh = 3 * 14;
    int rows = lh / 14; const int n = rs_m.ns + 1, cur = rs_sel + 1; if (rows > n) rows = n;   /* line 0 = the start */
    if (rs_lasts != rs_sel) { if (cur < rs_top) rs_top = cur; if (cur >= rs_top + rows) rs_top = cur - rows + 1; rs_lasts = rs_sel; } if (cur < rs_top && re_focus == 1) rs_top = cur; if (rs_top > n - rows) rs_top = n - rows; if (rs_top < 0) rs_top = 0;
    rs_yl0 = y; rs_yl1 = y + rows * 14;
    for (int i = 0; i < n; i++) { const int c0 = REH_SC * 1000 + (i ? i - 1 : 200), in = i >= rs_top && i < rs_top + rows, on = i == cur, rm = i && rs_m.s[i - 1].op == RS_ROOM; if (!in) continue;
        if (on) { re_pill(LX - 3, y - 1, IW + 6, 14, RE_LINE); ws_rect(LX - 3, y, 2, 12, WS_GOLD); }
        if (i) { snprintf(t, sizeof t, "%d", i); ws_text(LX + 13 - ws_tw(t), y, t, RE_DIM, 0); rs_text(i - 1, t, sizeof t); if (rs_m.s[i - 1].par && i < rs_m.ns) { ws_rect(LX + 15, y + 6, 1, 14, 0xFF40D0F0u); ws_rect(LX + 15, y + 6, 3, 1, 0xFF40D0F0u); ws_rect(LX + 15, y + 19, 3, 1, 0xFF40D0F0u); } }   /* (a blue bracket: at the same time) */
        else snprintf(t, sizeof t, "%s: %s", lk_ws_tr("Start"), lk_ws_tr(rs_when[rs_m.when].label));
        int xo = i ? 19 : 2; if (i && rs_m.s[i - 1].cond && rs_askof(i - 1) >= 0) { const int yes = rs_m.s[i - 1].cond == 1; const char *yn = lk_ws_tr(yes ? "Yes" : "No"); const int w = ws_tw(yn) + 6; re_pill(LX + xo, y, w, 12, yes ? 0xFF2E6A3Cu : 0xFF7A3030u); ws_text(LX + xo + 3, y, yn, RE_TXT, 0); xo += w + 3; }
        ws_text(LX + xo, y, t, on ? WS_GOLD : !i ? 0xFF40D0F0u : rm ? WS_GREEN : RE_TXT, IW - xo); ws_hit(LX - 3, y - 1, LX + IW, y + 12, WSH_RE, c0, NULL); y += 14; }
    { const int st = REH_SC * 1000; rs_reg(-1, -1, -1, st + 522, LX, rs_yl0 + (cur - rs_top) * 14 - 1, IW, 12); }   /* the list = ONE line for the pad: up / down walk through the steps (rs_input) */
    y = rs_yl1 + 3;
    { const char *nt = lk_ws_tr("+ Add step"); const int w = T ? IW - 54 : IW; re_pill(LX, y, w, 15, rs_menu ? RE_LINE : WS_GOLD); ws_text(LX + (w - ws_tw(nt)) / 2, y + 1, nt, rs_menu ? RE_TXT : RE_INK, w - 2); ws_hit(LX, y, LX + w, y + 14, WSH_RE, REH_SC * 1000 + 204, NULL); rs_reg(-1, -1, REH_SC * 1000 + 204, -1, LX, y, w, 14);
      if (T) { const int x = LX + w + 4; for (int k = 0; k < 3; k++) { const int bx = x + 17 * k; re_pill(bx, y, 15, 15, k == 2 ? 0xFF6A2A30u : RE_CARD); if (k == 2) ws_text(bx + 5, y + 1, "x", RE_TXT, 0); else for (int q = 0; q < 4; q++) ws_rect(bx + 7 - (k ? 3 - q : q), y + 5 + q, 1 + 2 * (k ? 3 - q : q), 1, RE_TXT); ws_hit(bx, y, bx + 14, y + 14, WSH_RE, REH_SC * 1000 + 520 + k, NULL); }   /* earlier, later, delete */
          rs_reg(REH_SC * 1000 + 520, REH_SC * 1000 + 521, -1, REH_SC * 1000 + 522, x, y, 49, 14); } y += 20; }
    if (!T) { rs_line(LX, &y, IW, lk_ws_tr("Starts"), lk_ws_tr(rs_when[rs_m.when].label), RF_WHEN, 1, 0, WS_GOLD); if (rs_m.when == RSW_TALK) rs_line(LX, &y, IW, lk_ws_tr("Who"), rs_name(rs_m.who > 0 ? rs_m.who : -1, rs_m.wn, rs_m.room), RF_SWHO, 1, 0, RE_TXT); rs_line(LX, &y, IW, lk_ws_tr("Plays"), lk_ws_tr(rs_m.once ? "Only once" : "Every time"), RF_ONCE, 1, 0, RE_TXT); rs_line(LX, &y, IW, lk_ws_tr("Skipping"), lk_ws_tr(rs_m.noskip ? "Not allowed" : "Allowed"), RF_SKIP, 1, 0, RE_TXT);
        { char sb[80]; const int trig = rs_m.when == RSW_SWITCH; if (trig && rs_m.sw <= 0) snprintf(sb, sizeof sb, "%s", lk_ws_tr("(choose)")); else re_sw_text(sb, sizeof sb, rs_m.sw, &rs_m.swoff); rs_line(LX, &y, IW, lk_ws_tr(trig ? "Switch" : "Only if"), sb, RF_SSW, 1, 0, trig && rs_m.sw <= 0 ? 0xFFFF7050u : rs_m.sw > 0 ? WS_GOLD : RE_TXT); } }
    else { const char *w = rs_name(T->who, T->wn, rs_roomat(rs_sel));
        if (T->op == RS_WALK || T->op == RS_FACE || T->op == RS_SAY || T->op == RS_SHOW || T->op == RS_HIDE || T->op >= RS_JUMP) rs_line(LX, &y, IW, lk_ws_tr("Who"), w, RF_WHO, 1, 0, 0xFF40D0F0u);
        if (T->op == RS_WALK) { snprintf(t, sizeof t, "%d", T->npt); rs_line(LX, &y, IW, lk_ws_tr("Points"), t, RF_POINTS, 0, 1, T->npt ? WS_GOLD : 0xFFFF7050u); if (T->who) rs_line(LX, &y, IW, lk_ws_tr("Speed"), lk_ws_tr(T->spd >= 4 ? "Runs" : T->spd == 2 ? "Fast" : T->spd == 1 ? "Slow" : "Usual"), RF_SPEED, 1, 0, RE_TXT); rs_line(LX, &y, IW, lk_ws_tr("Next step"), lk_ws_tr(T->par ? "At the same time" : "When there"), RF_PAR, 1, 0, T->par ? 0xFF40D0F0u : RE_TXT); }
        if (T->op == RS_WALK) { ws_text(LX + 4, y, lk_ws_tr("+ Somebody walks too"), WS_GREEN, IW - 8); ws_hit(LX, y, LX + IW, y + 12, WSH_RE, REH_SC * 1000 + 207, NULL); rs_reg(-1, -1, REH_SC * 1000 + 207, -1, LX, y, IW, 12); y += 16; }
        if (T->op == RS_FACE) { if (T->at >= 0) snprintf(t, sizeof t, "> %s", rs_name(T->at, T->an, rs_roomat(rs_sel))); else snprintf(t, sizeof t, "%s", rs_dn[T->dir < 0 ? 2 : T->dir & 3]); rs_line(LX, &y, IW, lk_ws_tr("Looks"), t, RF_DIR, 1, 0, RE_TXT); }
        if (rs_askof(rs_sel) >= 0) rs_line(LX, &y, IW, lk_ws_tr("Only if"), lk_ws_tr(!T->cond ? "(always)" : T->cond == 1 ? "Answer: Yes" : "Answer: No"), RF_COND, 1, 0, !T->cond ? RE_TXT : T->cond == 1 ? WS_GREEN : 0xFFFF9080u);
        if (T->op == RS_ASK) rs_line(LX, &y, IW, lk_ws_tr("Note in"), T->n > 0 ? re_sw_name(T->n - 1) : lk_ws_tr("(no switch)"), RF_SW, 1, 0, T->n > 0 ? WS_GOLD : RE_DIM);
        if (RS_TALKS(T->op)) { for (int k = 0; k < T->npage; k++) { const int ty = re_typing == 11 && re_tpage == k; re_pill(LX, y, IW - 14, 13, ty ? RE_LINE : RE_CARD); ws_text(LX + 4, y, ty ? re_tbuf : T->page[k], RE_TXT, IW - 22); ws_hit(LX, y, LX + IW - 15, y + 12, WSH_RE, REH_SC * 1000 + 500 + k, NULL); ws_text(LX + IW - 9, y, "x", 0xFFE08080u, 0); ws_hit(LX + IW - 13, y, LX + IW, y + 12, WSH_RE, REH_SC * 1000 + 510 + k, NULL); rs_reg(-1, -1, REH_SC * 1000 + 500 + k, REH_SC * 1000 + 510 + k, LX, y, IW, 12); y += 14; }
            if (T->npage < RE_FPG) { ws_text(LX + 4, y, lk_ws_tr("+ New page"), WS_GREEN, 0); ws_hit(LX, y, LX + IW, y + 12, WSH_RE, REH_SC * 1000 + 500 + T->npage, NULL); rs_reg(-1, -1, REH_SC * 1000 + 500 + T->npage, -1, LX, y, IW, 12); y += 14; } y += 4; }
        if (T->op == RS_WAIT) { snprintf(t, sizeof t, "%d.%d s", T->n / 60, T->n % 60 / 6); rs_line(LX, &y, IW, lk_ws_tr("How long"), t, RF_SECS, 1, 0, RE_TXT); }
        if (T->op == RS_ROOM) { rs_line(LX, &y, IW, lk_ws_tr("Room"), T->n > 0 ? rs_roomname(T->n) : lk_ws_tr("Back to the start"), RF_ROOM, 1, 0, WS_GREEN); if (T->n > 0) { if (T->x >= 0) snprintf(t, sizeof t, "%d,%d  %s", T->x, T->y, T->dir >= 0 ? rs_dn[T->dir & 3] : ""); else snprintf(t, sizeof t, "%s", lk_ws_tr("(click)")); rs_line(LX, &y, IW, lk_ws_tr("Arrives"), t, RF_PLACE, 1, 0, T->x >= 0 ? WS_GOLD : 0xFFFF7050u); } }
        if (T->op == RS_SHOW) { if (T->x >= 0) snprintf(t, sizeof t, "%d,%d  %s", T->x, T->y, T->dir >= 0 ? rs_dn[T->dir & 3] : ""); else snprintf(t, sizeof t, "%s", lk_ws_tr("At its place")); rs_line(LX, &y, IW, lk_ws_tr("Where"), t, RF_PLACE, 1, 0, WS_GOLD); }
        if (T->op == RS_SWITCH) { rs_line(LX, &y, IW, lk_ws_tr("Switch"), T->n > 0 ? re_sw_name(T->n - 1) : lk_ws_tr("(no switch)"), RF_SW, 1, 0, T->n > 0 ? WS_GOLD : RE_DIM); rs_line(LX, &y, IW, lk_ws_tr("Goes"), lk_ws_tr(T->on ? "On" : "Off"), RF_ON, 1, 0, RE_TXT); }
        if (T->op == RS_MUSIC) rs_line(LX, &y, IW, lk_ws_tr("Music"), rs_musname(T->n), RF_MUS, 1, 0, WS_GOLD);
        if (T->op == RS_FADE) { rs_line(LX, &y, IW, lk_ws_tr("Picture"), lk_ws_tr(rs_fd[T->on].label), RF_FADE, 1, 0, WS_GOLD); snprintf(t, sizeof t, "%d.%d s", T->n / 60, T->n % 60 / 6); rs_line(LX, &y, IW, lk_ws_tr("How long"), t, RF_SECS, 1, 0, RE_TXT); rs_line(LX, &y, IW, lk_ws_tr("Next step"), lk_ws_tr(T->par ? "At the same time" : "Afterwards"), RF_PAR, 1, 0, RE_TXT); }
        if (T->op == RS_JUMP) { snprintf(t, sizeof t, "%d x", T->n); rs_line(LX, &y, IW, lk_ws_tr("How often"), t, RF_TIMES, 1, 0, WS_GOLD); if (T->who) rs_line(LX, &y, IW, lk_ws_tr("Height"), lk_ws_tr(T->on ? "High" : "Low"), RF_HIGH, 1, 0, RE_TXT); }
        if (T->op == RS_EMOTE) { rs_line(LX, &y, IW, lk_ws_tr("Feeling"), lk_ws_tr(rs_em[T->on & 7].label), RF_EMO, 1, 0, WS_GOLD); snprintf(t, sizeof t, "%d.%d s", T->n / 60, T->n % 60 / 6); rs_line(LX, &y, IW, lk_ws_tr("How long"), t, RF_SECS, 1, 0, RE_TXT); }
        if (T->op == RS_ASK) for (int c = 0; c < 2; c++) { ws_text(LX + 4, y, lk_ws_tr(c ? "+ When No" : "+ When Yes"), c ? 0xFFFF9080u : WS_GREEN, IW - 8); ws_hit(LX, y, LX + IW, y + 12, WSH_RE, REH_SC * 1000 + 208 + c, NULL); rs_reg(-1, -1, REH_SC * 1000 + 208 + c, -1, LX, y, IW, 12); y += 15; }
        if (T->op == RS_JUMP || T->op == RS_EMOTE) rs_line(LX, &y, IW, lk_ws_tr("Next step"), lk_ws_tr(T->par ? "At the same time" : "Afterwards"), RF_PAR, 1, 0, RE_TXT);
        if (T->op == RS_SOUND) rs_line(LX, &y, IW, lk_ws_tr("Sound"), rs_sndname(T->n), RF_SND, 1, 1, WS_GOLD); }
    if (T) { const int nl = re_nlines(hb, IW), fit = (DY1 - y - 2) / 14; hl = nl < fit ? nl : fit; }   /* as much of the help as fits below */
    if (hl > 0) { y += 1; ws_wrap(LX, y, IW, hl, hb, RE_DIM); y += 14 * hl; }
    if (!T && y + 18 < DY1) { const char *dt = lk_ws_tr(rs_arm ? "Really delete?" : "Delete scene"); const int w = ws_tw(dt) + 14; y = DY1 - 18; re_pill(LX, y, w, 14, 0xFF6A2A30u); ws_text(LX + 7, y + 1, dt, RE_TXT, 0); ws_hit(LX, y, LX + w, y + 13, WSH_RE, REH_SC * 1000 + 205, NULL); rs_reg(-1, -1, REH_SC * 1000 + 205, -1, LX, y, w, 13); }
    if (rs_menu == 2) { int nv = (DY1 - CY - 6) / 14; if (nv > LK_WS_NE) nv = LK_WS_NE; if (rs_slast != rs_msel) { rs_slast = rs_msel; if (rs_msel < rs_stop) rs_stop = rs_msel; if (rs_msel >= rs_stop + nv) rs_stop = rs_msel - nv + 1; } if (rs_stop > LK_WS_NE - nv) rs_stop = LK_WS_NE - nv; if (rs_stop < 0) rs_stop = 0;   /* the list of sounds over the whole column */
        int my = CY; re_pill(LX - 2, my, IW + 4, nv * 14 + 6, RE_CARD); re_frame(LX - 2, my, IW + 4, nv * 14 + 6, WS_GOLD); my += 3;
        for (int k = rs_stop; k < rs_stop + nv; k++) { if (k == rs_msel) re_pill(LX + 1, my, IW - 6, 13, WS_GOLD); ws_text(LX + 6, my + 1, lk_ws_trk(lk_ws_sfx[k].name), k == rs_msel ? RE_INK : RE_TXT, IW - 16); ws_hit(LX - 2, my, LX + IW + 2, my + 13, WSH_RE, REH_SC * 1000 + 600 + k, NULL); my += 14; }
        ws_rect(LX + IW - 2, CY + 3 + nv * 14 * rs_stop / LK_WS_NE, 2, nv * 14 * nv / LK_WS_NE, RE_DIM); }
    else if (rs_menu) { const int h = RS_NOP * 15 + 6; int my = rs_yl1 + 20; if (my + h > DY1) my = DY1 - h; re_pill(LX - 2, my, IW + 4, h, RE_CARD); re_frame(LX - 2, my, IW + 4, h, WS_GOLD); my += 3;   /* which step? */
        for (int k = 0; k < RS_NOP; k++) { if (k == rs_msel) re_pill(LX + 1, my, IW - 2, 14, WS_GOLD); ws_text(LX + 8, my + 1, lk_ws_tr(rs_op[k].label), k == rs_msel ? RE_INK : RE_TXT, IW - 14); ws_hit(LX - 2, my, LX + IW + 2, my + 14, WSH_RE, REH_SC * 1000 + 210 + k, NULL); my += 15; } }
    if (rs_row >= rs_nr) rs_row = rs_nr - 1; }
static void rs_new(void) { if (rs_n < 0) rs_scan(); if (rs_n >= 200) return; int num = 1; for (int i = 0; i < rs_n; i++) if (rs_num[i] >= num) num = rs_num[i] + 1; if (num > 999) return;
    memset(&rs_m, 0, sizeof rs_m); rs_m.num = num; rs_m.once = 1; rs_m.mark = -1; rs_m.room = re_m.room; rs_m.when = RSW_ENTER; snprintf(rs_m.name, sizeof rs_m.name, "%s %d", lk_ws_tr("Sequence"), num); rs_nund = rs_iund = 0; rs_open = 1; rs_menu = 0; rs_sel = -1; rs_top = 0; rs_lasts = -9; rs_snap(); rs_scan(); re_say("New scene: choose how it starts, then '+ Add step'.", WS_GREEN); }
static int rs_branch;   /* the step menu was opened by '+ When Yes' (1) / '+ When No' (2) of the chosen question */
static void rs_add(int op) { const int br = rs_branch; rs_branch = 0; rs_menu = 0; if (rs_m.ns >= RS_MAXS) { re_say("At most 120 steps per scene.", WS_RED); return; }
    int cond = rs_sel >= 0 && rs_sel < rs_m.ns ? rs_m.s[rs_sel].cond : 0;   /* a new step goes on in the same branch */
    if (br && rs_sel >= 0 && rs_sel < rs_m.ns && rs_m.s[rs_sel].op == RS_ASK) { int j = rs_sel + 1; while (j < rs_m.ns && rs_m.s[j].cond == 1 && rs_m.s[j].op != RS_ASK) j++; if (br == 2) while (j < rs_m.ns && rs_m.s[j].cond == 2 && rs_m.s[j].op != RS_ASK) j++; rs_sel = j - 1; cond = br; }   /* behind the steps this answer has already */
    else if (rs_sel >= 0 && rs_sel < rs_m.ns && rs_m.s[rs_sel].op == RS_ASK) { cond = 0; while (rs_sel + 1 < rs_m.ns && rs_m.s[rs_sel + 1].cond && rs_m.s[rs_sel + 1].op != RS_ASK) rs_sel++; }   /* '+ Step' at a question: after both answers */
    const int i = rs_sel + 1; rs_step *T; memmove(&rs_m.s[i + 1], &rs_m.s[i], (size_t)(rs_m.ns - i) * sizeof rs_m.s[0]); rs_m.ns++; T = &rs_m.s[i]; memset(T, 0, sizeof *T); T->op = op; T->at = -1; T->dir = -1; T->x = T->y = -1; T->on = 1; T->cond = cond;
    if (op == RS_WAIT) T->n = 60; if (op == RS_SOUND) T->n = 0x55; if (op == RS_JUMP) T->n = 1; if (op == RS_EMOTE) { T->n = 60; T->on = 0; } if (op == RS_FADE) { T->n = 30; for (int k = i - 1; k >= 0; k--) if (rs_m.s[k].op == RS_FADE) { T->on = !rs_m.s[k].on; break; } }   /* after a dark picture: back */
    if (op == RS_FACE) T->dir = 2; if (op == RS_MUSIC) { int num; const char *sg; for (int k = 1; k < re_mus_n(); k++) if (re_mus_at(k, &num, &sg) == 1) { T->n = num; break; } }
    if (op == RS_SAY || op == RS_SHOW || op == RS_HIDE || op >= RS_JUMP) for (int k = 0; k < re_m.nf; k++) if (rs_person(&re_m.f[k])) { rs_setwho(&T->who, T->wn, sizeof T->wn, k); break; }   /* (a person of the room; the one of the step before, if there is one, below) */
    for (int k = i - 1; k >= 0 && op != RS_SHOW; k--) { const rs_step *P = &rs_m.s[k]; if (P->op == RS_ROOM) break; if (RS_TALKS(op) && !P->who) continue; if (P->op <= RS_SAY || P->op == RS_SHOW || P->op >= RS_JUMP) { T->who = P->who; snprintf(T->wn, sizeof T->wn, "%s", P->wn); break; } }
    if (op == RS_ROOM) { if (re_nfiles < 0) re_scan(); T->dir = 2; const int now = rs_roomat(rs_sel); for (int k = 0; k < re_nfiles; k++) if (re_froom[k] >= 816 && re_froom[k] != now) { T->n = re_froom[k]; break; } }
    rs_select(i); rs_snap(); if (op == RS_SHOW) rs_showfix(&rs_m.s[i]); snprintf(re_msg, sizeof re_msg, "%s", lk_ws_trk(rs_op[op].help)); re_msgc = WS_GOLD;
    if (RS_TALKS(op)) { re_typing = 11; re_tpage = 0; re_tbuf[0] = 0; SDL_StartTextInput(); } }
static void rs_group(int i, int *a, int *b) {   /* the steps that run at the same time as step i */
    *a = *b = i; while (*a > 0 && rs_m.s[*a - 1].par) (*a)--; while (*b + 1 < rs_m.ns && rs_m.s[*b].par) (*b)++; }
static void rs_walktoo(void) {   /* '+ Somebody walks too' (user 2026-12-29: several people walking at the same time): this step runs on beside a new Walk step of a person who does not walk yet */
    if (rs_sel < 0 || rs_sel >= rs_m.ns || rs_m.s[rs_sel].op != RS_WALK) return; if (rs_m.ns >= RS_MAXS) { re_say("At most 120 steps per scene.", WS_RED); return; }
    int a, b, who = -1, fi = -1; rs_group(rs_sel, &a, &b); for (int c = -1; c < re_m.nf && who < 0; c++) { const int id = c < 0 ? 0 : rs_person(&re_m.f[c]) ? re_m.f[c].id : -1; if (id < 0) continue; int used = 0; for (int i = a; i <= b; i++) if (rs_m.s[i].op == RS_WALK && rs_m.s[i].who == id) used = 1; if (!used) { who = id; fi = c; } }
    if (who < 0) { re_say("Everybody in this room walks already.", WS_GOLD); return; }
    const int was = rs_m.s[rs_sel].par; rs_m.s[rs_sel].par = 1; rs_add(RS_WALK); rs_step *T = &rs_m.s[rs_sel]; T->par = was; T->cond = rs_m.s[rs_sel - 1].cond; rs_setwho(&T->who, T->wn, sizeof T->wn, fi); if (rs_und) rs_und[rs_iund] = rs_m; rs_unsaved = !rs_save(&rs_m); re_say("Now click where to go.", WS_GOLD); }
static int rs_play(void) {   /* the scene in the game: its start room, the hero where it starts; 1 = the workshop closes */
    extern int lk_sc_force, lk_sc_tx, lk_sc_ty; extern void lk_fo_forget(int f); const int keep = rs_sel; if (!rs_m.ns) { re_say("This scene has no steps yet.", WS_RED); return 0; }
    if (!re_retry() || !re_links(0, rs_m.num)) return 0;
    rs_sel = -1; rs_goroom(); if (re_m.room != rs_m.room) { rs_sel = keep; return 0; } if (rs_m.mark >= 0) lk_fo_forget(rs_m.mark); for (int i = 0; i < rs_m.ns; i++) if ((rs_m.s[i].op == RS_SWITCH || rs_m.s[i].op == RS_ASK) && rs_m.s[i].n > 0) lk_fo_forget(rs_m.s[i].n - 1);
    rs_sim(0); lk_sc_force = rs_m.num; lk_sc_tx = -1; if (rs_p[RE_MAXF].x >= 0 && rs_p[RE_MAXF].x < re_m.W && rs_p[RE_MAXF].y >= 0 && rs_p[RE_MAXF].y < re_m.H && re_m.h[rs_p[RE_MAXF].x][rs_p[RE_MAXF].y]) { lk_sc_tx = rs_p[RE_MAXF].x; lk_sc_ty = rs_p[RE_MAXF].y; }
    if (re_test(1)) { rs_sel = keep < rs_m.ns ? keep : -1; return 1; } lk_sc_force = 0; lk_sc_tx = -1; rs_sel = keep; rs_goroom(); return 0; }
static void rs_field(int f, int d) {   /* a setting: d -1 / 1 = left / right, 0 = A */
    rs_step *T = rs_sel >= 0 && rs_sel < rs_m.ns ? &rs_m.s[rs_sel] : NULL; const int dd = d < 0 ? -1 : 1;
    if (f == RF_WHEN) { rs_m.when = (rs_m.when + dd + RSW_N) % RSW_N; if (rs_m.when == RSW_AREA && rs_m.a[0] == 0 && rs_m.a[2] == 0) { rs_m.a[0] = rs_m.a[2] = re_cx < re_m.W ? re_cx : 0; rs_m.a[1] = rs_m.a[3] = re_cy < re_m.H ? re_cy : 0; } if (rs_m.when == RSW_TALK && rs_figi(rs_m.who) < 0) { rs_m.who = -1; rs_whostep(&rs_m.who, rs_m.wn, sizeof rs_m.wn, 0, 0); } rs_snap(); return; }
    if (f == RF_SWHO) { rs_whostep(&rs_m.who, rs_m.wn, sizeof rs_m.wn, dd, 0); rs_snap(); return; } if (f == RF_ONCE) { rs_m.once = !rs_m.once; rs_snap(); return; } if (f == RF_SKIP) { rs_m.noskip = !rs_m.noskip; rs_snap(); return; } if (f == RF_SSW) { re_sw_step(&rs_m.sw, &rs_m.swoff, dd); rs_snap(); return; } if (!T) return;
    switch (f) {
    case RF_WHO: rs_whostep(&T->who, T->wn, sizeof T->wn, dd, 1); rs_snap(); rs_showfix(T); return;
    case RF_POINTS: if (T->npt) T->npt--; break;
    case RF_SPEED: { static const int V[4] = { 0, 1, 2, 4 }; int k = 0; while (k < 3 && V[k] != T->spd) k++; T->spd = V[(k + dd + 4) % 4]; break; }
    case RF_COND: T->cond = (T->cond + dd + 3) % 3; break;
    case RF_TIMES: T->n = (T->n - 1 + dd + 9) % 9 + 1; break;
    case RF_HIGH: T->on = !T->on; break;
    case RF_EMO: T->on = (T->on + dd + 8) & 7; break;
    case RF_FADE: T->on = (T->on + dd + 3) % 3; break;
    case RF_SND: { int k = rs_sndi(T->n); if (!d) { rs_menu = 2; rs_msel = k < 0 ? 0 : k; rs_slast = -1; return; } k = (k + dd + LK_WS_NE) % LK_WS_NE; T->n = lk_ws_sfx[k].num; rs_sndlisten(T->n); break; }
    case RF_PAR: T->par = !T->par; break;
    case RF_DIR: { int k = T->at >= 0 ? 4 : T->dir < 0 ? 2 : T->dir & 3; k = (k + dd + 4 + (T->who ? 1 : 0)) % (4 + (T->who ? 1 : 0)); if (k < 4) { T->at = -1; T->dir = k; } else { T->at = 0; T->an[0] = 0; } break; }
    case RF_SECS: T->n += 15 * dd; if (T->n < 15) T->n = 15; if (T->n > 1800) T->n = 1800; break;
    case RF_ROOM: { int L[513], c = 0, p = 0; if (re_nfiles < 0) re_scan(); L[c++] = 0; for (int k = 0; k < re_nfiles; k++) if (re_froom[k] >= 816) L[c++] = re_froom[k]; for (int k = 0; k < c; k++) if (L[k] == T->n) p = k; T->n = L[(p + dd + c) % c]; T->x = T->y = -1; rs_goroom(); break; }
    case RF_PLACE: T->dir = ((T->dir < 0 ? 2 : T->dir) + dd + 4) & 3; break;
    case RF_SW: re_sw_step(&T->n, NULL, dd); break;
    case RF_ON: T->on = !T->on; break;
    case RF_MUS: { const int n = re_mus_n(); int num, p = 0; const char *sg; for (int k = 1; k < n; k++) if (re_mus_at(k, &num, &sg) == 1 && num == T->n) p = k; for (int k = 0; k < n; k++) { p = (p + dd + n) % n; if (re_mus_at(p, &num, &sg) == 1) break; } T->n = num; re_mus_listen(p); break; } }
    rs_snap(); }
static int rs_hit(int a) {   /* REH_SC * 1000 + a */
    if ((a == 201 || a == 206 || a == 205 || (a >= 700 && a < 900)) && !re_retry()) return 1;
    if (a < RS_MAXS || a == 200) { rs_menu = 0; rs_select(a == 200 ? -1 : a); re_focus = re_focus ? 1 : 0; return 1; }
    if (a >= 700 && a < 900) { if (a - 700 < rs_n && rs_load(rs_num[a - 700], &rs_m)) { rs_open = 1; rs_menu = 0; rs_nund = rs_iund = 0; rs_top = 0; rs_lasts = -9; rs_row = 3; rs_snap(); rs_select(-1); } return 1; }
    if (a >= 300 && a < 400) { rs_field((a - 300) / 3, (a - 300) % 3 == 0 ? -1 : (a - 300) % 3 == 1 ? 1 : 0); return 1; }
    if (a >= 210 && a < 210 + RS_NOP) { rs_add(a - 210); return 1; }
    rs_step *T = rs_sel >= 0 && rs_sel < rs_m.ns ? &rs_m.s[rs_sel] : NULL;
    if (a >= 500 && a < 510 && T) { re_tpage = a - 500; re_typing = 11; if (re_tpage < T->npage) snprintf(re_tbuf, sizeof re_tbuf, "%s", T->page[re_tpage]); else re_tbuf[0] = 0; SDL_StartTextInput(); return 1; }
    if (a >= 510 && a < 520 && T && a - 510 < T->npage) { for (int k = a - 510; k + 1 < T->npage; k++) memcpy(T->page[k], T->page[k + 1], sizeof T->page[0]); T->npage--; rs_snap(); return 1; }
    if (a >= 600 && a < 600 + LK_WS_NE && T && T->op == RS_SOUND) { rs_menu = 0; if (T->n != lk_ws_sfx[a - 600].num) { T->n = lk_ws_sfx[a - 600].num; rs_snap(); } rs_sndlisten(T->n); return 1; }
    switch (a) {
    case 201: rs_open = 0; rs_menu = 0; rs_row = 0; re_rect = 0; lk_musmod_preview(NULL, 0); rs_scan(); return 1;
    case 202: re_typing = 10; snprintf(re_tbuf, sizeof re_tbuf, "%s", rs_m.name); SDL_StartTextInput(); return 1;
    case 203: return rs_play() ? -1 : 1;
    case 204: rs_menu = !rs_menu; rs_msel = 0; rs_branch = 0; return 1;
    case 205: if (!rs_arm) { rs_arm = 1; return 1; } { char p[900], q[920]; rs_path(p, sizeof p, rs_m.num); snprintf(q, sizeof q, "%s.deleted", p); remove(q); rename(p, q); } rs_arm = 0; rs_open = 0; rs_row = 0; rs_scan(); re_say("Scene deleted (kept as a .deleted file in the scenes folder).", WS_GOLD); return 1;
    case 207: rs_walktoo(); return 1;
    case 208: case 209: rs_branch = a - 207; rs_menu = 1; rs_msel = 0; return 1;
    case 206: rs_new(); rs_row = 3; return 1;
    case 520: case 521: if (T) { const int j = rs_sel + (a == 520 ? -1 : 1); if (j < 0 || j >= rs_m.ns) return 1; static rs_step t; t = rs_m.s[j]; rs_m.s[j] = *T; *T = t; rs_sel = j; rs_snap(); rs_goroom(); } return 1;
    case 522: if (T) { const int i = rs_sel; memmove(&rs_m.s[i], &rs_m.s[i + 1], (size_t)(rs_m.ns - i - 1) * sizeof rs_m.s[0]); rs_m.ns--; rs_snap(); rs_select(i < rs_m.ns ? i : rs_m.ns - 1); re_say("Step deleted.", WS_GREEN); } return 1; }
    return 1; }
static int rs_input(uint32_t ed, int kdown, uint32_t ve) {   /* the pad in the column (area 1); -2 = not used (then the category line has it) */
    const uint32_t U = 1u << SDL_CONTROLLER_BUTTON_DPAD_UP, D = 1u << SDL_CONTROLLER_BUTTON_DPAD_DOWN, L = 1u << SDL_CONTROLLER_BUTTON_DPAD_LEFT, R = 1u << SDL_CONTROLLER_BUTTON_DPAD_RIGHT; const int A = (ve & 1u) || kdown == SDL_SCANCODE_RETURN, list = rs_open ? 3 : -5;   /* line 3 = the list of steps */
    if (rs_menu == 2) { if (ed & (U | D | L | R)) { const int q = rs_msel + ((ed & D) ? 1 : (ed & U) ? -1 : (ed & R) ? 10 : -10); rs_msel = (ed & (L | R)) ? (q < 0 ? 0 : q >= LK_WS_NE ? LK_WS_NE - 1 : q) : (q + LK_WS_NE) % LK_WS_NE; rs_sndlisten(lk_ws_sfx[rs_msel].num); return 1; } if (A) return rs_hit(600 + rs_msel); return re_poll(); }
    if (rs_menu) { if (ed & (U | D)) { rs_msel = (rs_msel + ((ed & D) ? 1 : RS_NOP - 1)) % RS_NOP; return 1; } if (A) { rs_add(rs_msel); return 1; } if (ed & (L | R)) { rs_menu = 0; return 1; } return re_poll(); }
    if (rs_row < 0) { if (ed & D) { rs_row = 0; return 1; } return -2; }
    if (rs_row == list && (ed & U) && rs_sel >= 0) { rs_select(rs_sel - 1); return 1; } if (rs_row == list && (ed & D) && rs_sel + 1 < rs_m.ns) { rs_select(rs_sel + 1); return 1; }
    if (ed & U) { rs_row--; return 1; } if (ed & D) { if (rs_row + 1 < rs_nr) rs_row++; return 1; } if (rs_row >= rs_nr) return re_poll();
    if ((ed & L) && rs_r[rs_row].l >= 0) return re_hit(rs_r[rs_row].l); if ((ed & R) && rs_r[rs_row].r >= 0) return re_hit(rs_r[rs_row].r);
    if ((ve & 4u) && rs_r[rs_row].x >= 0) return re_hit(rs_r[rs_row].x);
    if (A && rs_row == list) { re_focus = 0; return 1; }   /* A on a step: into the room, to click its place */
    if (A && rs_r[rs_row].a >= 0) return re_hit(rs_r[rs_row].a);
    return re_poll(); }
static int rs_back(void) { if (re_cat_sel != 12) return 0; if (rs_menu == 2) lk_musmod_preview(NULL, 0); if (rs_menu) { rs_menu = 0; return 1; } if (re_rect) { re_rect = 0; return 1; } if (rs_open && re_focus == 1) return rs_hit(201); return 0; }
static int rs_wheel(int lx, int ly, int d) { if (re_cat_sel == 12 && rs_menu == 2 && lx >= re_cx1) { rs_stop -= 3 * d; return 1; } if (re_cat_sel != 12 || lx < re_cx1 || !rs_yl1 || ly < rs_yl0 || ly >= rs_yl1) return 0; if (rs_open) rs_top -= d; else rs_ltop -= d; return 1; }
static int rs_typedone(int kind, int keep) {   /* 1 = ours */
    if (kind == 10) { char *q = re_tbuf; while (*q == ' ') q++; if (keep && *q) { snprintf(rs_m.name, sizeof rs_m.name, "%s", q); rs_snap(); rs_scan(); } return 1; }
    if (kind != 11) return 0; if (!keep || rs_sel < 0 || rs_sel >= rs_m.ns) return 1; rs_step *T = &rs_m.s[rs_sel];
    if (re_tpage < T->npage) { if (re_tbuf[0]) snprintf(T->page[re_tpage], sizeof T->page[0], "%s", re_tbuf); else { for (int k = re_tpage; k + 1 < T->npage; k++) memcpy(T->page[k], T->page[k + 1], sizeof T->page[0]); T->npage--; } rs_snap(); }
    else if (re_tbuf[0] && T->npage < RE_FPG) { snprintf(T->page[T->npage++], sizeof T->page[0], "%s", re_tbuf); rs_snap(); } return 1; }

/* ---- LK_ACH v1: OWN ACHIEVEMENTS (docs/ACHIEVEMENTS_IDEAS.md; user 2026-12-10). Included into platform_sdl.c by tools/patch_achieve.py after the
   Mod Workshop code (draws with its helpers ws_box / ws_text / ws_rect).
   - 16 achievements, kept for the whole profile in ~/.landstalker_achievements (U key time = unlocked, P key = message still to show, G runid = a
     game over happened in that run). Options (Comfort page): Achievements On / Off, Achievement Sound On / Off (~/.landstalker_ach); the list = root row Achievements above Quit Game (LK_ACH v3).
   - Events are read from the game's RAM while the game loop runs (story flags $FF1000.., chests $FF1080.., inventory $FF1040.., gold $FF120E,
     Life Stock shop bits $FF102C); the ending = entry of PlayEndCredits $09EBE0, a game over = entry of GameOver $0004DC (both wrapped).
   - Per-run marks for the challenges travel WITH the save: the tail of g_ChestOpenFlags $FF10A0.. (never touched by the chest code, saved with the
     slot, cleared by New Game): $FF10A0 = $A5 run tracked from a New Game / $5A save from before (no challenges), $FF10A1 bit 0 easier difficulty
     used, bit 1 Quick Load used, bit 2 game over, bit 3 cheats used (nothing is unlocked any more; bits 4-7 = the cheat switches, tools/patch_cheats.py),
     $FF10A2..A5 run id.
   - The message (look B: dark strip with a gold edge, own medal) waits until the game loop has run quietly for a second and no text box is open;
     sound D (own FM two-note stab) mixed into the output with the Effects volume. ---- */
typedef struct { const char *key, *name, *desc; int chal; } lk_ach_t;
static int lk_ach_rain, lk_ach_rain_g0;   /* LK_ACH v5: 1 = the ending's gold rain ran (gold no longer counts), gold when it began */
static const lk_ach_t lk_ach[16] = {
  { "bridge", "Bridge Builder", "The bridge to Gumi is repaired", 0 },
  { "banquet", "Guest of Honour", "At the Duke's banquet in Mercator", 0 },
  { "escape", "Breakout", "Escaped from the Mercator dungeon", 0 },
  { "knight", "Golden Knight", "Defeated the Golden Knight in Verla", 0 },
  { "jewel", "Purple Jewel", "Took the Purple Jewel in Mir's tower", 0 },
  { "lake", "Lake Shrine", "Finished the Lake Shrine", 0 },
  { "marley", "Marley", "Defeated Marley", 0 },
  { "ending", "Landstalker", "Finished the game", 0 },
  { "life", "Life Force", "Found all 80 Life Stocks", 0 },
  { "chests", "Treasure Hunter", "Opened all 206 chests", 0 },
  { "gold", "Wealthy", "Held 5000 gold at once", 0 },
  { "gear", "Fully Equipped", "Collected all swords, armours and boots", 0 },
  { "hearts", "Four Hearts", "Finished the game with the 4 starting hearts", 1 },
  { "speed", "Speedstalker", "Finished the game in under 3 hours of play time", 1 },
  { "noload", "No Turning Back", "Finished the game without Quick Load", 1 },
  { "nodeath", "Indestructible", "Finished the game without a Game Over", 1 } };
enum { LKA_ENDING = 7, LKA_HEARTS = 12, LKA_SPEED, LKA_NOLOAD, LKA_NODEATH };
static long lk_ach_when[16]; static int lk_ach_pend[16]; static uint32_t *lk_ach_go; static int lk_ach_ngo; static int lk_ach_loaded;
static int lk_ach_on = -1, lk_ach_snd = 1;
static char lk_ach_path[700];
static void lk_ach_cfg(void) {
  if (lk_ach_on >= 0) return;
  { const char *h = getenv("HOME"), *e = getenv("LANDSTALKER_ACH"); char p[600]; FILE *f; lk_ach_on = 1; lk_ach_snd = 1;   /* LANDSTALKER_ACH=on,sound (e.g. 1,0) wins over ~/.landstalker_ach */
    snprintf(p, sizeof p, "%s/.landstalker_ach", h ? h : "."); if ((f = fopen(p, "r"))) { if (fscanf(f, "%d %d", &lk_ach_on, &lk_ach_snd) < 1) lk_ach_on = 1; fclose(f); }
    if (e && *e) sscanf(e, "%d,%d", &lk_ach_on, &lk_ach_snd); lk_ach_on = lk_ach_on != 0; lk_ach_snd = lk_ach_snd != 0; } }
static void lk_ach_cfgsave(void) { const char *h = getenv("HOME"); char p[600]; FILE *f; snprintf(p, sizeof p, "%s/.landstalker_ach", h ? h : "."); if ((f = fopen(p, "w"))) { fprintf(f, "%d %d\n", lk_ach_on, lk_ach_snd); fclose(f); } }
int lk_ach_get(int w) { lk_ach_cfg(); return w ? lk_ach_snd : lk_ach_on; }
void lk_ach_step(int w) { lk_ach_cfg(); if (w) lk_ach_snd = !lk_ach_snd; else lk_ach_on = !lk_ach_on; lk_ach_cfgsave(); }
static void lk_ach_load(void) {
  char l[200]; FILE *f; const char *e = getenv("LANDSTALKER_ACHFILE"), *h = getenv("HOME");   /* test aid: the profile file (default ~/.landstalker_achievements) */
  if (lk_ach_loaded) return; lk_ach_loaded = 1;
  if (e && *e) snprintf(lk_ach_path, sizeof lk_ach_path, "%s", e); else snprintf(lk_ach_path, sizeof lk_ach_path, "%s/.landstalker_achievements", h ? h : ".");
  if (!(f = fopen(lk_ach_path, "r"))) return;
  while (fgets(l, sizeof l, f)) { char k[64]; long t = 0; unsigned g; int i;
    if (l[0] == 'G' && sscanf(l + 1, "%x", &g) == 1) { uint32_t *n = (uint32_t *)realloc(lk_ach_go, sizeof *n * (size_t)(lk_ach_ngo + 1)); if (n) { lk_ach_go = n; lk_ach_go[lk_ach_ngo++] = g; } continue; }
    if ((l[0] != 'U' && l[0] != 'P') || sscanf(l + 1, "%63s %ld", k, &t) < 1) continue;
    for (i = 0; i < 16; i++) if (!strcmp(k, lk_ach[i].key)) { if (l[0] == 'U') lk_ach_when[i] = t > 0 ? t : 1; else lk_ach_pend[i] = 1; } }
  fclose(f); }
static void lk_ach_save(void) {
  FILE *f; int i; char tmp[720]; snprintf(tmp, sizeof tmp, "%s.tmp", lk_ach_path);
  if (!(f = fopen(tmp, "w"))) { printf("achievements: cannot write %s\n", tmp); return; }
  fprintf(f, "# Project Friday achievements (U key time = unlocked, P key = message not shown yet, G run = a game over in that run)\n");
  for (i = 0; i < 16; i++) { if (lk_ach_when[i]) fprintf(f, "U %s %ld\n", lk_ach[i].key, lk_ach_when[i]); if (lk_ach_pend[i]) fprintf(f, "P %s\n", lk_ach[i].key); }
  for (i = 0; i < lk_ach_ngo; i++) fprintf(f, "G %08X\n", (unsigned)lk_ach_go[i]);
  fclose(f); remove(lk_ach_path); if (rename(tmp, lk_ach_path)) printf("achievements: cannot replace %s\n", lk_ach_path); }
static void lk_ach_unlock(int i, const char *why) {
  lk_ach_cfg(); lk_ach_load();
  if (i < 0 || i >= 16 || lk_ach_when[i]) return;
  lk_ach_when[i] = (long)time(NULL); lk_ach_pend[i] = lk_ach_on; lk_ach_save();   /* switched off: counted quietly, no message later (user 2026-12-10) */
  printf("achievements: frame %ld UNLOCKED %s (%s)\n", platform_frame_number(), lk_ach[i].key, why); fflush(stdout); }
/* ---- the game's RAM ---- */
#define LKA_RB(a) bus_read8((uint32_t)(a))
#define LKA_BIT(a, b) ((LKA_RB(a) >> (b)) & 1)
static int lk_ach_chest(int id) { return LKA_BIT(0xFF1080u + (id >> 3), id & 7); }
static int lk_ach_chest_used(int id) {   /* the 206 chest ids that are real chests in rooms (15 ids unused; id 120 = room $188 church in cave never sets its bit) */
  static const unsigned char un[] = { 14, 23, 26, 27, 30, 32, 39, 40, 51, 61, 62, 63, 64, 65, 195, 120 }; unsigned i;
  if (id < 0 || id > 221) return 0; for (i = 0; i < sizeof un; i++) if (un[i] == id) return 0; return 1; }
static int lk_ach_owns(int item) { const int b = LKA_RB(0xFF1040u + (item >> 1)); return ((item & 1) ? b >> 4 : b & 15) != 0; }
static uint32_t lk_ach_runid(void) { return (uint32_t)LKA_RB(0xFF10A2u) << 24 | (uint32_t)LKA_RB(0xFF10A3u) << 16 | (uint32_t)LKA_RB(0xFF10A4u) << 8 | LKA_RB(0xFF10A5u); }
int lk_ach_warn(int id) {   /* func_table.c help line of Damage Taken (12) / Enemy HP (13): this value below 100 % ends the challenges of the running tracked run */
  extern int lk_diff_get(int which);
  if (LKA_RB(0xFF10A0u) != 0xA5 || (LKA_RB(0xFF10A1u) & 1)) return 0;
  return id == 12 ? lk_diff_get(0) < 3 : id == 13 ? lk_diff_get(1) < 1 : 0; }
static int lk_ach_qlpend; static long lk_ach_qlf;
void lk_ach_quickload(void) { lk_ach_qlpend = 1; lk_ach_qlf = platform_frame_number(); }   /* func_table.c, Start + Quick Load: the mark is set once the loaded game runs */
static int lk_ach_chsay;
void lk_ach_cheated(void) { lk_ach_chsay = 1; }   /* LK_ACH v6: patch_cheats.py, the first cheat of a run: said once the game goes on */
static void lk_ach_marks(void) {   /* while the game loop runs */
  extern int lk_diff_get(int which); int m = LKA_RB(0xFF10A0u);
  if (m != 0xA5 && m != 0x5A) {   /* first loop of a run: a New Game (play time 0) is tracked, an older save is not (no challenges for it) */
    const int fresh = !bus_read16(0xFF0FE2u) && !bus_read16(0xFF0FE0u); uint32_t id = (uint32_t)rand() << 16 ^ (uint32_t)rand() ^ (uint32_t)time(NULL) ^ (uint32_t)SDL_GetPerformanceCounter();
    bus_write8(0xFF10A0u, (uint8_t)(fresh ? 0xA5 : 0x5A)); bus_write8(0xFF10A1u, 0);
    bus_write8(0xFF10A2u, (uint8_t)(id >> 24)); bus_write8(0xFF10A3u, (uint8_t)(id >> 16)); bus_write8(0xFF10A4u, (uint8_t)(id >> 8)); bus_write8(0xFF10A5u, (uint8_t)id);
    printf("achievements: frame %ld %s run %08X\n", platform_frame_number(), fresh ? "new tracked" : "untracked (older save)", (unsigned)id); }
  if (lk_diff_get(0) < 3 || lk_diff_get(1) < 1) { if (!(LKA_RB(0xFF10A1u) & 1)) { extern void lk_osd_say(const char *t); printf("achievements: easier difficulty in this run (no challenges)\n");
      if (LKA_RB(0xFF10A0u) == 0xA5 && lk_ach_on) lk_osd_say("NO MORE CHALLENGES IN THIS RUN"); }   /* user 2026-12-10: the player must see it */
    bus_write8(0xFF10A1u, (uint8_t)(LKA_RB(0xFF10A1u) | 1)); }
  if (lk_ach_chsay) { extern void lk_osd_say(const char *t); lk_ach_chsay = 0; if (LKA_RB(0xFF10A1u) & 8) { printf("achievements: frame %ld cheats in this run (nothing is unlocked any more)\n", platform_frame_number()); if (lk_ach_on) lk_osd_say("NO MORE ACHIEVEMENTS IN THIS RUN"); } }
  if (lk_ach_qlpend && platform_frame_number() - lk_ach_qlf > 30) { lk_ach_qlpend = 0; bus_write8(0xFF10A1u, (uint8_t)(LKA_RB(0xFF10A1u) | 2)); printf("achievements: Quick Load in this run\n"); } }
static void lk_ach_check(void) {   /* the events that can happen any time (every 15 loop frames) */
  int i, n;
  if (LKA_RB(0xFF10A1u) & 8) return;   /* LK_ACH v6: cheats */
  if (LKA_BIT(0xFF1002u, 2)) lk_ach_unlock(0, "flag $02.2");
  if (LKA_BIT(0xFF1012u, 4)) lk_ach_unlock(1, "flag $12.4");
  if (LKA_BIT(0xFF1020u, 5)) lk_ach_unlock(2, "flag $20.5");
  if (LKA_BIT(0xFF1026u, 4)) lk_ach_unlock(3, "flag $26.4");
  if (LKA_BIT(0xFF1017u, 6)) lk_ach_unlock(4, "flag $17.6");
  if (LKA_BIT(0xFF102Au, 5)) lk_ach_unlock(5, "flag $2A.5");
  if (LKA_BIT(0xFF1028u, 0)) lk_ach_unlock(6, "flag $28.0");
  if (!lk_ach_when[8]) {   /* 73 chests with a Life Stock (ROM ChestContents $09EABE = $3E) + the 7 shop sold bits $FF102C 0..5, 7 */
    for (i = 0, n = 0; i <= 221; i++) if (lk_ach_chest_used(i) && bus_read8(0x09EABEu + (uint32_t)i) == 0x3E) { if (!lk_ach_chest(i)) break; n++; }
    if (i > 221 && n == 73 && (LKA_RB(0xFF102Cu) & 0xBF) == 0xBF) lk_ach_unlock(8, "80 life stocks"); }
  if (!lk_ach_when[9]) { for (i = 0; i <= 221; i++) if (lk_ach_chest_used(i) && !lk_ach_chest(i)) break; if (i > 221) lk_ach_unlock(9, "206 chests"); }
  if (lk_ach_rain && bus_read16(0xFF120Eu) <= lk_ach_rain_g0) { lk_ach_rain = 0; printf("achievements: gold back to %u (a save was loaded after the ending), gold counts again\n", (unsigned)bus_read16(0xFF120Eu)); }   /* the rain only adds */
  if (!lk_ach_rain && bus_read16(0xFF120Eu) >= 5000) lk_ach_unlock(10, "gold");   /* not from the ending's gold rain */
  if (!lk_ach_when[11]) { for (i = 1; i <= 12; i++) if (!lk_ach_owns(i)) break; if (i > 12) lk_ach_unlock(11, "items 1..12"); } }
/* ---- the ending and the game over (wrapped ROM routines) ---- */
static gen_func_t lk_ach_o_end, lk_ach_o_go;
static gen_func_t lk_ach_o_rain;   /* LK_ACH v5: the gold rain after the last boss (CSA_0154 -> GoldRain $015914, AddGold 13 per step in the US game) must not count for 'Wealthy' (user 2026-12-10) */
static void lk_ach_h_rain(void) { lk_ach_rain = 1; lk_ach_rain_g0 = bus_read16(0xFF120Eu); printf("achievements: gold rain starts (gold %u), gold no longer counts\n", (unsigned)bus_read16(0xFF120Eu)); lk_ach_o_rain(); printf("achievements: gold rain ended (gold %u)\n", (unsigned)bus_read16(0xFF120Eu)); }
static void lk_ach_h_end(void) {   /* PlayEndCredits $09EBE0: the game does not save after it */
  const int m = LKA_RB(0xFF10A0u), b = LKA_RB(0xFF10A1u); const uint32_t id = lk_ach_runid(); int i, go = 0;
  for (i = 0; i < lk_ach_ngo; i++) if (lk_ach_go[i] == id) go = 1;
  printf("achievements: ending (run %08X mark %02X bits %02X, max health %04X, %d:%02d h, game over %d)\n", (unsigned)id, m, b, bus_read16(0xFF547Eu), bus_read16(0xFF0FE2u), bus_read16(0xFF0FE0u), go);
  if (b & 8) { lk_ach_o_end(); return; }   /* LK_ACH v6: cheats */
  lk_ach_unlock(LKA_ENDING, "PlayEndCredits");
  if (m == 0xA5 && !(b & 1)) {
    if (bus_read16(0xFF547Eu) == 0x03FF) lk_ach_unlock(LKA_HEARTS, "max health $03FF");
    if (bus_read16(0xFF0FE2u) < 3) lk_ach_unlock(LKA_SPEED, "under 3 h");
    if (!(b & 2)) lk_ach_unlock(LKA_NOLOAD, "no quick load");
    if (!(b & 4) && !go) lk_ach_unlock(LKA_NODEATH, "no game over"); }
  lk_ach_o_end(); }
static void lk_ach_h_go(void) {   /* GameOver $0004DC: remembered for the run outside the save (the player reloads an older save next) */
  const uint32_t id = lk_ach_runid(); lk_ach_load();
  if (LKA_RB(0xFF10A0u) == 0xA5) { uint32_t *n = (uint32_t *)realloc(lk_ach_go, sizeof *n * (size_t)(lk_ach_ngo + 1)); if (n) { lk_ach_go = n; lk_ach_go[lk_ach_ngo++] = id; lk_ach_save(); } printf("achievements: game over in run %08X\n", (unsigned)id); }
  lk_ach_o_go(); }
/* ---- sound D: own FM two-note stab (~1 s), mixed into the output ---- */
static int16_t *lk_ach_wav; static int lk_ach_wn, lk_ach_wpos = -1;
static void lk_ach_mksound(void) {
  const int SR = 44100, n = SR; int i; float *b, pk = 1e-9f; if (lk_ach_wav) return;
  b = (float *)calloc((size_t)n, sizeof *b); lk_ach_wav = (int16_t *)malloc((size_t)n * 2); if (!b || !lk_ach_wav) { free(b); free(lk_ach_wav); lk_ach_wav = NULL; return; }
#define LKA_N(m) (440.0f * powf(2.0f, ((m) - 69) / 12.0f))
  { struct { float at, f, len, idx, ratio, d, amp; } nt[3] = { { 0, LKA_N(74), 0.25f, 2.5f, 1, 0.12f, 1 }, { 0.13f, LKA_N(81), 0.8f, 2.5f, 1, 0.35f, 1 }, { 0.13f, LKA_N(86), 0.8f, 2.0f, 2, 0.3f, 0.5f } }; int k;
    for (k = 0; k < 3; k++) { const int o = (int)(nt[k].at * SR), L = (int)(nt[k].len * SR); int j;
      for (j = 0; j < L && o + j < n; j++) { const float t = (float)j / SR, m = nt[k].idx * expf(-t / 0.15f) * sinf(6.2831853f * nt[k].f * nt[k].ratio * t);
        const float e = (t / 0.004f < 1 ? t / 0.004f : 1) * expf(-t / nt[k].d); b[o + j] += nt[k].amp * sinf(6.2831853f * nt[k].f * t + m) * e; } } }
  for (i = 0; i < n; i++) if (fabsf(b[i]) > pk) pk = fabsf(b[i]);
  for (i = 0; i < n; i++) { float v = b[i] / pk * 0.7f; if (i > n - 441) v *= (float)(n - i) / 441.0f; lk_ach_wav[i] = (int16_t)(v * 32767.0f); }
  lk_ach_wn = n; free(b); }
int lk_ach_mix(int16_t *s, int n) {   /* platform_queue_audio: adds the sound to n stereo frames in place; 1 = changed */
  extern void lk_snd_get(int *music, int *sfx, int *talk); int mu, sx, tk, i; float g;
  if (lk_ach_wpos < 0 || !lk_ach_wav) return 0;
  lk_snd_get(&mu, &sx, &tk); g = (float)sx / 100.0f * 0.8f;
  for (i = 0; i < n && lk_ach_wpos < lk_ach_wn; i++, lk_ach_wpos++) { int c; for (c = 0; c < 2; c++) { int v = s[2 * i + c] + (int)(lk_ach_wav[lk_ach_wpos] * g); s[2 * i + c] = (int16_t)(v > 32767 ? 32767 : v < -32768 ? -32768 : v); } }
  if (lk_ach_wpos >= lk_ach_wn) lk_ach_wpos = -1; return 1; }
/* ---- the message (look B) ---- */
static const char *const lk_ach_medal[14] = {
  "....DDDDDD....", "..DDGGGGGGDD..", ".DGGLLLLLLGGD.", ".DGLLLLSLLLLGD", "DGLLLLLSLLLLGD", "DGLLLLSSSLLLGD", "DGLSSSSSSSSSGD",
  "DGLLSSSSSSSLGD", "DGLLLSSSSSLLGD", "DGLLSSLLLSSLGD", ".DGLSLLLLLSLD.", ".DGGLLLLLLGGD.", "..DDGGGGGGDD..", "....DDDDDD...." };
static void lk_ach_drawmedal(int x, int y, int lit) {   /* logical pixels, workshop helpers */
  int r, c; for (r = 0; r < 14; r++) for (c = 0; c < 14; c++) { const char ch = lk_ach_medal[r][c]; uint32_t col;
    if (ch == '.') continue;
    col = lit ? (ch == 'D' ? 0xFFA87018u : ch == 'G' ? 0xFFF0C448u : ch == 'L' ? 0xFFFCE080u : 0xFFA87018u) : (ch == 'D' ? 0xFF4A4658u : ch == 'G' ? 0xFF7A768Au : ch == 'L' ? 0xFF9C98ACu : 0xFF5C586Au);
    ws_rect(x + c, y + r, 1, 1, col); } }
static int lk_ach_show = -1; static Uint32 lk_ach_t0; static long lk_ach_calm; static long lk_ach_lastf;
static uint32_t *lk_ach_tbuf; static int lk_ach_tw, lk_ach_th; static SDL_Texture *lk_ach_tex; static int lk_ach_tdirty;
static const char *lk_ach_tr(const char *en) { return lk_ws_tr(en); }
void lk_ach_frame(void) {   /* platform_present_frame, every frame */
  static int inst; const long f = platform_frame_number(); extern long lk_shb_loopf(void); int run;
  if (!inst) { inst = 1; lk_ach_cfg(); lk_ach_load(); lk_ach_mksound(); lk_ws_load_data();   /* the workshop dictionary (ui.json): the message's words in the game's language */
    lk_ach_o_end = func_table_lookup(0x09EBE0u); lk_ach_o_go = func_table_lookup(0x0004DCu);
    lk_ach_o_rain = func_table_lookup(0x015914u); if (lk_ach_o_rain) func_table_register(0x015914u, lk_ach_h_rain); else printf("achievements: gold rain routine not found\n");
    if (lk_ach_o_end) func_table_register(0x09EBE0u, lk_ach_h_end); if (lk_ach_o_go) func_table_register(0x0004DCu, lk_ach_h_go);
    if (!lk_ach_o_end || !lk_ach_o_go) printf("achievements: ending / game over routine not found\n"); }
  { static long tf = -2; static char tk[64]; if (tf == -2) { const char *e = getenv("LANDSTALKER_ACHUNLOCK"); tf = -1; if (e && sscanf(e, "%ld:%63s", &tf, tk) != 2) tf = -1; }   /* test aid: 'frame:key' unlocks that achievement at that frame */
    if (tf >= 0 && f >= tf) { int i; tf = -1; for (i = 0; i < 16; i++) if (!strcmp(tk, lk_ach[i].key)) lk_ach_unlock(i, "test aid"); } }
  { static int pn = -1; static long pf[8]; static unsigned pa[8], pv[8]; int k;   /* test aid LANDSTALKER_ACHPOKE="frame:FF543E=1;frame:FF10A0=A500": writes those RAM words once at those frames (health 1 + a hit = a real game over) */
    if (pn < 0) { const char *e = getenv("LANDSTALKER_ACHPOKE"); pn = 0; while (e && *e && pn < 8 && sscanf(e, "%ld:%x=%x", &pf[pn], &pa[pn], &pv[pn]) == 3) { pn++; e = strchr(e, ';'); if (e) e++; } }
    for (k = 0; k < pn; k++) if (pf[k] >= 0 && f >= pf[k]) { pf[k] = -1; bus_write16(0xFF0000u | (pa[k] & 0xFFFFu), (uint16_t)pv[k]); printf("achievements: frame %ld test poke $%06X = $%04X\n", f, 0xFF0000u | (pa[k] & 0xFFFFu), pv[k] & 0xFFFFu); } }
  if (f == lk_ach_lastf) return; lk_ach_lastf = f;
  run = f - lk_shb_loopf() <= 2;
  if (run) { lk_ach_marks(); if (!(f % 15)) lk_ach_check(); }
  lk_ach_calm = run && LKA_RB(0xFF0FC5u) != 0xA0 ? lk_ach_calm + 1 : 0;   /* g_HIntLine $A0 = a text box in the map frame */
  if (lk_ach_show < 0 && lk_ach_on && lk_ach_calm >= 60) { int i; for (i = 0; i < 16; i++) if (lk_ach_pend[i]) { lk_ach_show = i; lk_ach_t0 = SDL_GetTicks(); lk_ach_tdirty = 1; if (lk_ach_snd) lk_ach_wpos = 0; break; } }
  if (lk_ach_show >= 0) { const Uint32 el = SDL_GetTicks() - lk_ach_t0;
    if (!lk_ach_calm && el > 300 && el < 4300) { lk_ach_show = -1; return; }   /* a text box / menu came: hidden, shown again later from the start */
    if (el >= 4600) { lk_ach_pend[lk_ach_show] = 0; lk_ach_save(); lk_ach_show = -1; } } }
static void lk_ach_draw(int ow, int oh) {   /* lk_osd_draw (every presentation path) */
  int sc, LW, LH, tw, w1, w2, i; Uint32 el; float k;
  if (lk_ach_show < 0 || !s_renderer) return;
  el = SDL_GetTicks() - lk_ach_t0; k = el < 250 ? el / 250.0f : el > 4350 ? (4600 - (float)el) / 250.0f : 1.0f; if (k < 0) k = 0;
  sc = oh / 200; if (sc < 1) sc = 1; LW = ow / sc; LH = oh / sc;
  lk_ws_loadf(&lk_ws_f[0], "ws_galmuri11.dat"); if (!lk_ws_f[0].d) return;
  w1 = ws_tw(lk_ach_tr("ACHIEVEMENT UNLOCKED")); w2 = ws_tw(lk_ach_tr(lk_ach[lk_ach_show].name)); tw = (w1 > w2 ? w1 : w2) + 36; if (tw < 150) tw = 150; if (tw > LW - 8) tw = LW - 8;
  if (lk_ach_tdirty || lk_ach_tw != tw * sc || lk_ach_th != 32 * sc) {
    uint32_t *sb = lk_ws_buf; int sbw = lk_ws_bw, sbh = lk_ws_bh, ssc = lk_ws_sc, sLW = lk_ws_LW, sLH = lk_ws_LH, scy = lk_ws_cy, snh = lk_ws_nhit;
    lk_ach_tdirty = 0;
    if (lk_ach_tw != tw * sc || lk_ach_th != 32 * sc) { free(lk_ach_tbuf); lk_ach_tbuf = (uint32_t *)malloc((size_t)tw * sc * 32 * sc * 4); lk_ach_tw = tw * sc; lk_ach_th = 32 * sc; if (lk_ach_tex) SDL_DestroyTexture(lk_ach_tex); lk_ach_tex = NULL; }
    if (!lk_ach_tbuf) return;
    lk_ws_buf = lk_ach_tbuf; lk_ws_bw = lk_ach_tw; lk_ws_bh = lk_ach_th; lk_ws_sc = sc; lk_ws_LW = tw; lk_ws_LH = 32; lk_ws_cy = 1 << 30; lk_ws_nhit = 0;
    for (i = 0; i < lk_ach_tw * lk_ach_th; i++) lk_ach_tbuf[i] = 0xD70E0A1Cu;   /* dark, a little transparent */
    ws_rect(0, 0, tw, 1, 0xFFF0C448u); ws_rect(0, 31, tw, 1, 0xFFF0C448u); ws_rect(0, 1, 2, 30, 0xFFF0C448u); ws_rect(tw - 2, 1, 2, 30, 0xFFF0C448u);   /* the whole gold frame (user 2026-12-10: 'der goldene Rahmen ist nicht vollstaendig': no right edge, darker bottom) */
    lk_ach_drawmedal(8, 9, 1);
    ws_text(28, 6, lk_ach_tr("ACHIEVEMENT UNLOCKED"), 0xFFF0C448u, tw - 32); ws_text(28, 19, lk_ach_tr(lk_ach[lk_ach_show].name), 0xFFF0F0F0u, tw - 32);
    lk_ws_buf = sb; lk_ws_bw = sbw; lk_ws_bh = sbh; lk_ws_sc = ssc; lk_ws_LW = sLW; lk_ws_LH = sLH; lk_ws_cy = scy; lk_ws_nhit = snh;
    if (!lk_ach_tex) { lk_ach_tex = SDL_CreateTexture(s_renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, lk_ach_tw, lk_ach_th); if (lk_ach_tex) SDL_SetTextureBlendMode(lk_ach_tex, SDL_BLENDMODE_BLEND); }
    if (lk_ach_tex) SDL_UpdateTexture(lk_ach_tex, NULL, lk_ach_tbuf, lk_ach_tw * 4); }
  if (lk_ach_tex) { SDL_Rect d = { (ow - lk_ach_tw) / 2, oh - (int)((float)(LH - (LH - 46)) * sc * k) , lk_ach_tw, lk_ach_th }; SDL_RenderCopy(s_renderer, lk_ach_tex, NULL, &d); }
  (void)LW; }
/* ---- the list (Options > Achievements, root row above Quit Game): a page over the whole window ---- */
static volatile int lk_ach_req; static int lk_ach_lopen, lk_ach_lscroll;
static int lk_ach_lgame;   /* the list was opened while a game ran (the RAM holds this run) */
static const char *lk_ach_why(int i) {   /* "" = still possible in this run, else the reason it is lost */
  const int m = LKA_RB(0xFF10A0u), b = LKA_RB(0xFF10A1u); const uint32_t id = lk_ach_runid(); int k;
  if (b & 8) return "cheats used";
  if (m != 0xA5) return "older save, not from a New Game";
  if (b & 1) return "easier difficulty";
  if (i == LKA_HEARTS && bus_read16(0xFF547Eu) != 0x03FF) return "a Life Stock was taken";
  if (i == LKA_SPEED && bus_read16(0xFF0FE2u) >= 3) return "over 3 hours";
  if (i == LKA_NOLOAD && (b & 2)) return "Quick Load used";
  if (i == LKA_NODEATH) { if (b & 4) return "Game Over"; for (k = 0; k < lk_ach_ngo; k++) if (lk_ach_go[k] == id) return "Game Over"; }
  return ""; }
void platform_request_achlist(void) { lk_ach_req = 1; }
static int lk_ach_prog(int i, int *have, int *need) {   /* progress of the collection achievements in this run (user 2026-12-10: 'Fortschritt anzeigen ja'); 0 = none */
  int k, n = 0;
  if (i == 8) { for (k = 0; k <= 221; k++) if (lk_ach_chest_used(k) && bus_read8(0x09EABEu + (uint32_t)k) == 0x3E && lk_ach_chest(k)) n++;   /* the 73 Life Stock chests + 7 shop bits */
    for (k = 0; k < 8; k++) if (k != 6 && (LKA_RB(0xFF102Cu) >> k & 1)) n++; *have = n; *need = 80; return 1; }
  if (i == 9) { for (k = 0; k <= 221; k++) if (lk_ach_chest_used(k) && lk_ach_chest(k)) n++; *have = n; *need = 206; return 1; }
  if (i == 10) { n = bus_read16(0xFF120Eu); *have = n > 5000 ? 5000 : n; *need = 5000; return 1; }   /* gold now (the goal is 5000 at once) */
  if (i == 11) { for (k = 1; k <= 12; k++) n += lk_ach_owns(k); *have = n; *need = 12; return 1; }
  return 0; }
static uint32_t *lk_ach_lbuf; static int lk_ach_lw, lk_ach_lh; static SDL_Texture *lk_ach_ltex; static int lk_ach_ldirty;
static void lk_ach_lrender(int ow, int oh) {
  uint32_t *sb = lk_ws_buf; int sbw = lk_ws_bw, sbh = lk_ws_bh, ssc = lk_ws_sc, sLW = lk_ws_LW, sLH = lk_ws_LH, scy = lk_ws_cy, snh = lk_ws_nhit;
  int sc = ow / 480 < oh / 300 ? ow / 480 : oh / 300, LW, LH, i, n = 0, y, rows, rh = 30; char b[120];
  if (sc < 1) sc = 1; LW = ow / sc; LH = oh / sc;
  if (lk_ach_lw != ow || lk_ach_lh != oh) { free(lk_ach_lbuf); lk_ach_lbuf = (uint32_t *)malloc((size_t)ow * oh * 4); lk_ach_lw = ow; lk_ach_lh = oh; if (lk_ach_ltex) SDL_DestroyTexture(lk_ach_ltex); lk_ach_ltex = NULL; }
  if (!lk_ach_lbuf) return;
  lk_ws_loadf(&lk_ws_f[0], "ws_galmuri11.dat"); lk_ws_load_data();
  lk_ws_buf = lk_ach_lbuf; lk_ws_bw = ow; lk_ws_bh = oh; lk_ws_sc = sc; lk_ws_LW = LW; lk_ws_LH = LH; lk_ws_cy = 1 << 30; lk_ws_nhit = 0;
  for (i = 0; i < ow * oh; i++) lk_ach_lbuf[i] = 0xFF101010u;
  for (i = 0; i < 16; i++) n += lk_ach_when[i] != 0;
  ws_box(6, 6, LW - 7, LH - 7, WS_PUR);
  ws_text(16, 14, lk_ach_tr("Achievements"), WS_GOLD, 0); snprintf(b, sizeof b, "%d / 16", n); ws_text(LW - 16 - ws_tw(b), 14, b, WS_GOLD, 0);
  ws_rect(14, 27, LW - 28, 1, WS_GOLD);
  { int top = 34;   /* the running run: are the challenges still possible? */
    if (lk_ach_lgame) { const int ch = LKA_RB(0xFF10A1u) & 8; const char *w = LKA_RB(0xFF10A0u) != 0xA5 ? lk_ach_why(LKA_HEARTS) : (LKA_RB(0xFF10A1u) & 9) ? lk_ach_why(LKA_HEARTS) : "";
      snprintf(b, sizeof b, "%s%s%s", lk_ach_tr(ch ? "This run: no achievements" : *w ? "This run: no challenges" : "This run: challenges still possible"), *w ? " - " : "", *w ? lk_ach_tr(w) : "");
      ws_text(16, top, b, *w ? WS_RED : WS_GREEN, LW - 32); top += 16; }
    rows = (LH - top - 30) / rh;
    if (lk_ach_lscroll > 16 - rows) lk_ach_lscroll = 16 - rows; if (lk_ach_lscroll < 0) lk_ach_lscroll = 0;
    y = top; }
  rows = (LH - (lk_ach_lgame ? 50 : 34) - 30) / rh; if (lk_ach_lscroll > 16 - rows) lk_ach_lscroll = 16 - rows; if (lk_ach_lscroll < 0) lk_ach_lscroll = 0;
  for (i = lk_ach_lscroll; i < 16 && y + rh <= LH - 30; i++, y += rh) {
    const int got = lk_ach_when[i] != 0; char d[160];
    lk_ach_drawmedal(16, y + 6, got);
    ws_text(38, y + 4, lk_ach_tr(lk_ach[i].name), got ? WS_WHITE : WS_DIMG, LW - 160);
    snprintf(d, sizeof d, "%s%s", lk_ach_tr(lk_ach[i].desc), lk_ach[i].chal ? lk_ach_tr(" (challenge: New Game, 100 % difficulty)") : "");
    ws_text(38, y + 16, d, got ? WS_GREY : WS_DIMG, LW - 54);
    if (!got && lk_ach[i].chal && lk_ach_lgame) { const char *w = lk_ach_why(i); char st[120];   /* challenge not yet done: still possible in this run / lost and why */
      snprintf(st, sizeof st, "%s", *w ? lk_ach_tr("lost") : lk_ach_tr("still possible")); ws_text(LW - 16 - ws_tw(st), y + 4, st, *w ? WS_RED : WS_GREEN, 0); }
    { int hv, nd; if (!got && lk_ach_lgame && lk_ach_prog(i, &hv, &nd)) { char st[32]; int x, bw = 48;   /* LK_ACH v4: 'have / need' + a small bar on the title line */
        snprintf(st, sizeof st, "%d / %d", hv, nd); x = LW - 16 - ws_tw(st); ws_text(x, y + 4, st, WS_GOLD, 0);
        { const int bx = LW - 16 - ws_tw("5000 / 5000") - 8 - bw; ws_rect(bx, y + 7, bw, 6, 0xFF2A1F55u); ws_rect(bx, y + 7, hv * bw / nd, 6, WS_GOLD); } } }   /* bars in one column */
    if (got) { time_t t = (time_t)lk_ach_when[i]; struct tm *tm = localtime(&t); char ds[32]; if (tm) { strftime(ds, sizeof ds, "%d.%m.%Y", tm); ws_text(LW - 16 - ws_tw(ds), y + 4, ds, WS_GREEN, 0); } } }
  { int k; for (k = 0; k < 4; k++) { if (lk_ach_lscroll > 0) ws_rect(LW - 20 - k, 30 + k, 1 + 2 * k, 1, WS_GOLD); if (lk_ach_lscroll + rows < 16) ws_rect(LW - 20 - k, LH - 30 - k, 1 + 2 * k, 1, WS_GOLD); } }
  { const int kb = lk_input_kb(), fy = LH - 22; int x = 16; x = ws_key(x, fy, kb ? "Up/Down" : "UP/DOWN") + 3; x = ws_text(x, fy, lk_ach_tr("Scroll"), WS_WHITE, 0) + 10; x = ws_key(x, fy, kb ? "Esc" : lk_ws_cap("B")) + 3; ws_text(x, fy, lk_ach_tr("Close"), WS_WHITE, 0); }
  lk_ws_buf = sb; lk_ws_bw = sbw; lk_ws_bh = sbh; lk_ws_sc = ssc; lk_ws_LW = sLW; lk_ws_LH = sLH; lk_ws_cy = scy; lk_ws_nhit = snh; }
static int lk_ach_lgrab; static uint32_t *lk_ach_lgrabbuf;
static void lk_ach_ldraw(int ow, int oh) {   /* lk_disp_present, over everything while the list is open */
  if (!lk_ach_lopen || !s_renderer) return;
  if (lk_ach_ldirty || lk_ach_lw != ow || lk_ach_lh != oh) { lk_ach_lrender(ow, oh); lk_ach_ldirty = 0;
    if (!lk_ach_ltex) lk_ach_ltex = SDL_CreateTexture(s_renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, ow, oh);
    if (lk_ach_ltex && lk_ach_lbuf) SDL_UpdateTexture(lk_ach_ltex, NULL, lk_ach_lbuf, ow * 4); }
  if (lk_ach_ltex) SDL_RenderCopy(s_renderer, lk_ach_ltex, NULL, NULL);
  if (lk_ach_lgrab) { lk_ach_lgrab = 0; free(lk_ach_lgrabbuf); lk_ach_lgrabbuf = (uint32_t *)malloc((size_t)ow * oh * 4); if (lk_ach_lgrabbuf && SDL_RenderReadPixels(s_renderer, NULL, SDL_PIXELFORMAT_ARGB8888, lk_ach_lgrabbuf, ow * 4)) { free(lk_ach_lgrabbuf); lk_ach_lgrabbuf = NULL; } } }
static int lk_ach_lmodal(void) {   /* 0 = the window was closed */
  extern uint32_t lk_map_pad(void); SDL_Event ev; uint32_t prev, vprev; int closing = 0, held = 0, hdir = 0; Uint32 tclose = 0, trep = 0, t0 = SDL_GetTicks();
  if (!lk_rm_lastfb) return 1;
  { extern long lk_shb_loopf(void); lk_ach_lgame = platform_frame_number() - lk_shb_loopf() < 3600 && lk_shb_loopf() > 0; }   /* (opened from the Start menu of a running game) */
  lk_ach_cfg(); lk_ach_load(); lk_ach_lopen = 1; lk_ach_ldirty = 1; lk_ach_lscroll = 0; lk_disp_present(lk_rm_lastfb);
  prev = lk_map_pad(); vprev = lk_ws_pad3(NULL);
  for (;;) {
    int redraw = 0, kdown = -1;
    while (SDL_PollEvent(&ev)) {
      if (ev.type == SDL_QUIT) { lk_ach_lopen = 0; return 0; }
      if (ev.type == SDL_WINDOWEVENT) redraw = 1;
      if (ev.type == SDL_KEYDOWN && !ev.key.repeat) kdown = ev.key.keysym.scancode;
      if (ev.type == SDL_MOUSEWHEEL) { lk_ach_lscroll -= ev.wheel.y; redraw = 1; }
      if (ev.type == SDL_MOUSEBUTTONDOWN && ev.button.button == SDL_BUTTON_RIGHT && !closing) { closing = 1; tclose = SDL_GetTicks(); } }
    { const uint32_t cur = lk_map_pad(), ed = cur & ~prev, vn = lk_ws_pad3(NULL), ve = vn & ~vprev; const Uint8 *ks = SDL_GetKeyboardState(NULL); prev = cur; vprev = vn;
      if (!closing) {
        if ((ve & 2u) || (ve & 1u) || kdown == SDL_SCANCODE_ESCAPE || kdown == SDL_SCANCODE_BACKSPACE || kdown == SDL_SCANCODE_RETURN || (ed & (1u << SDL_CONTROLLER_BUTTON_START))) { closing = 1; tclose = SDL_GetTicks(); }
        else { const int d = ((cur >> SDL_CONTROLLER_BUTTON_DPAD_UP & 1) || ks[SDL_SCANCODE_UP]) ? -1 : ((cur >> SDL_CONTROLLER_BUTTON_DPAD_DOWN & 1) || ks[SDL_SCANCODE_DOWN]) ? 1 : 0;
          if (!d) held = 0; else if (d != hdir || !held || SDL_GetTicks() - trep > (Uint32)(held == 1 ? 320 : 90)) { held = (d == hdir && held) ? 2 : 1; hdir = d; trep = SDL_GetTicks(); lk_ach_lscroll += d; redraw = 1; } } }
      else { int anyk = 0, i; for (i = 4; i < SDL_NUM_SCANCODES && !anyk; i++) anyk = ks[i]; if ((!cur && !anyk) || SDL_GetTicks() - tclose > 1500) break; } }
    lk_mapmus_pump();
    { static long au = -2; if (au == -2) { const char *e = getenv("LANDSTALKER_ACHLISTSHOT"); au = e && *e ? atol(e) : -1; }   /* test aid: after N ms the open list writes achlist.png (LANDSTALKER_SHOT_DIR) and closes */
      if (au >= 0 && SDL_GetTicks() - t0 >= (Uint32)au) { int w = 0, h = 0; SDL_GetRendererOutputSize(s_renderer, &w, &h); lk_ach_ldirty = 1; lk_ach_lgrab = 1; lk_disp_present(lk_rm_lastfb);
        if (lk_ach_lgrabbuf) { char path[700]; const char *dir = getenv("LANDSTALKER_SHOT_DIR"); size_t i; for (i = 0; i < (size_t)w * h; i++) lk_ach_lgrabbuf[i] |= 0xFF000000u;
          snprintf(path, sizeof path, "%s/achlist.png", dir && *dir ? dir : "shots"); printf("achievements: list shot %s %s\n", lk_shot_png(path, lk_ach_lgrabbuf, w, h, 1) ? "wrote" : "FAILED", path); }
        au = -1; break; } }
    if (redraw) { lk_ach_ldirty = 1; lk_disp_present(lk_rm_lastfb); } else SDL_Delay(10); }
  lk_ach_lopen = 0; s_frame_start = SDL_GetPerformanceCounter(); return 1; }

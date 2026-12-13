# Plan: the Mod Workshop inside the game

Date 2026-12-01, dev bba3763. **Status: PLAN + mock-ups only, nothing is built.** This file is the only place for the workshop's plan (user 2026-12-01: "ein eigener großer Plan ... nicht vermischt").
Related: `MODDING.md` = how mods and the HTML page work today; `../../MOD_WORKSHOP.md` = guide for players; `MUSIC_MOD_IDEAS.md` = how the game would play own songs
(decoders, loops, short pieces); `ACHIEVEMENTS_IDEAS.md` = another topic.

**Contents:** 1 Goal | 2 Decisions | 3 Pages | 4 Display and fonts | 5 Input | 6 Files, import, safety | 7 'Apply' without a restart | 8 Steps with tests | 9 Open questions | 10 Ways not taken

## 1. Goal
**2026-12-09 (user): a ROOM EDITOR page ('Rooms') comes into the workshop: own rooms, linked, painted from the element library; its plan lives in `ROOM_EDITOR_PLAN.md` section 'Room editor in the Mod Workshop'.**

One place in the game for all mods: music, texts, character names, switching mods on and off, import. It replaces the HTML page (`Mod Workshop.html`) once it can do everything.

**Why:** a web page may not look into folders, Firefox cannot save into them, the Deck's Flatpak browsers read only the opened file, and the page (2.6 MB with its data) is only rewritten at a game start. Songs
(file list, listening, assigning) would make this worse. In the game there is no browser, no second program and no extra download; the player's ROM and its fonts are there already.

## 2. Decisions (all by the user, 2026-12-01)
| Topic | Decision |
|---|---|
| Place | In the game, as an own item under Options. **Everything in ONE place** (no split 'music in the game, texts in the HTML page'); a keyboard is fine for texts, the HTML page needs one too |
| Display | Own page over the **whole window in high resolution**, without the bar of the Start menu (Items / Equip / Options), in the **look of the options menu** |
| Letter size | **2x** (3x perhaps as an option later) |
| Fonts | the ones the game already uses; 8x8 is too small for texts; a free replacement for Japanese is needed |
| Songs | copied into the mod folder with any names, then **assigned to a piece in the workshop** |
| Texts | active **without a restart** |
| Mock-ups v1 | "Das sieht gut aus" |
| Font for Japanese (and all languages the ROM lacks) | **Galmuri 11; DotGothic16 dropped** (user 2026-12-02 on the step 2 test page: "Galmuri ist besser"; letter size 2x / 3x readable: "Rest passt") |
| HTML page | stays until the workshop can do everything and the user has tested it |
| Godot / separate program | parked, see 10 |
| No local server, nothing outside the Project-Friday folder | older rules, still valid |
| Game music while the workshop is open | **goes on, as on the world map** (user 2026-12-02; LK_MAPMUSIC v1: bus.c lk_snd_idle_frame + lk_mapmus_pump in the workshop's own loop). Only the song preview pauses the game's sound (3) |

## 3. Pages
Opened by Options > Mods while the game is paused. Own tabs of the workshop on top (L1 / R1), the buttons in the bottom line.

**Mock-ups v1:** `~/Project-Friday-Test/Mockups/mod_menue/` (`entwurf.py`, 6 pictures of 1280 x 800, `alle_entwuerfe.png`). Local only: they use the letters of the user's ROM, **never put them into git**.
Song names, numbers and messages are examples. The German names of the pieces and their kinds (loop / short / scene) are guesses. The size of the on-screen keyboard is not known.

- **Music:** left the pieces (name, kind, 'Original' or the song), right the song, volume, preview with position, loop, number of songs found. Reads `Mods/music/` each time it opens; a missing or broken file is
  shown in red and the original plays. One song may be used for several pieces. A change applies at once. During the preview the game's sound stays paused and only the song plays (the
  world map keeps the game music going since LK_MAPMUSIC v1; the workshop pumps it the same way and stops it only for the preview). The reference disassembly has 40 `SND_Music...` names with their numbers (Town 1, Dungeon 2, Cave 3, ... Boss `$2F`).
- **Texts:** left the list with search and filters (all / my changes / not translated / refused), right original, current text and the own text, below it the letters the game cannot show and
  **the text box as in the game with its real line breaks** (the HTML page does not have this). Size of the job: about 2100 dialogue texts, 140 names and 290 menu texts per language, up to about 210 characters. The other
  blocks of today's page belong to it: menu texts, map areas, items in dialogue, Friday hints.
- **Names:** current and own name per language, shown in a dialogue box (only with Names = Localized, as today).
- **Mods:** On / Off per kind and language, all mods On / Off, import, where the own files are. Later kinds of mods get their own pages.
- All of the workshop's own words must exist in every language (uikeys, language sweeps).

## 4. Display and fonts
- **Feasible:** the world map (patch_worldmap.py / patch_roommap.py) is already drawn at the size of the window over the paused game (`SDL_GetRendererOutputSize`, its own input loop, drawn again only when something changes).
  Build the workshop the same way. Nothing in the game's state may change: without changes made in the workshop the game stays bit exact.
- **Room** on 1280 x 800 (whole screen, without margins and fields): 2x = about 28 lines of 98 letters (2700), 3x = about 19 lines of 65 letters (1200), the options page today 36 x 17 = 612.
  Only whole-number sizes (sharp); a larger window shows more lines; smaller windows need a smallest size and a layout that still fits.
- **From the player's ROM, read while the game runs, never shipped and never in git:** dialogue font (MainFontPtr `$022E84`, cell 16 x 15 = 30 bytes, capitals 11 px high, most letters 6 px wide), menu font 8x8
  (MenuFont `$00DC76`) for headings and short labels, golden frame (MenuCursor2BPP, tiles `$A8..$B7`), colours. Accented Latin letters are built from ROM letters + our own accents
  (langbuild.py make_glyphs). Japanese letters come from the player's Japanese ROM.
- **Everything the ROM lacks: ONE free font, Galmuri 11** (SIL OFL 1.1, github.com/quiple/galmuri), for all languages and file names, **whatever language the game runs in**. Language files are not enough: Korean
  holds only the syllables its texts use, Cyrillic comes only with its language. Galmuri 11 is already our dialogue font for Russian, Ukrainian and Korean and has the game font's letter height.
  - Character table of Galmuri11.ttf checked (5.4 MB, 20965 characters): all letters tested for English, German, French, Spanish, Italian, Russian and Ukrainian, all 11172 Korean syllables, Hiragana, Katakana,
    6355 Kanji (JIS levels 1 + 2), the 130 Japanese characters of our menu texts and ↖ ↗ ↘ ↙. As a plain bitmap table (12 rows x 2 bytes per letter) about 0.5 MB; its licence text goes into the packages (lang/OFL-Galmuri.txt).
    An entry in the table does not prove that the letter is easy to read.
  - Plan B for Japanese only: **DotGothic16** (SIL OFL 1.1, 16 x 16, 2.1 MB): all these Japanese characters, but not the Ukrainian letters, Korean or the 4 arrows. Public Pixel (CC0, 8x8) at most for small labels,
    never for long texts. Letters missing everywhere = `?`, the song can still be assigned.
- Letters the GAME cannot show are marked: the display font of the workshop says nothing about that.

## 5. Input
- Keyboard and mouse do everything; the controller does everything except typing.
- The game has no text input yet (no SDL text input found in the patches). New: SDL text input with umlauts and input methods for Korean / Japanese; cursor, selection, undo, copy / paste.
- **While typing, all game, menu and hot keys are off** (also Esc = quit, fast forward, save states). Recordings and replays must ignore the workshop.
- Drafts are saved at once, so that a crash loses nothing. Layout codes such as `{Item}` are protected and shown in a readable way (the mock-up shows '(Gegenstand)'); they must never get lost when saving.
- **Biggest unknown: the Steam Deck's on-screen keyboard**, in Game Mode AND desktop mode: does it open by itself, do all letters arrive, does it cover the text field? So test it early (step 3). The
  mock-up moves the text field and the preview to the top.

## 6. Files, import, safety
- Places as today (MODDING.md): `Mods` in the Project-Friday folder, `Project-Friday Mods` next to the AppImage, with RecompLauncher `recompdata/Mods`. **Nothing outside them is searched, read or written.**
- **Texts and names:** the same files as today (`Mods/lang/<code>.json`), so existing mods keep working; the HTML page can read them too as long as it exists.
- **Music:** songs in `Mods/music/` with any file names, the choice in `Mods/music/music.json` (piece -> file, volume, loop).
- **Import:** put somebody's file into `Mods/import`; the workshop lists and checks it and asks before it takes it over. Existing changes are never replaced without asking.
- **Sharing:** show the folder of the own files. ROM data (fonts, the English original) never goes into a mod, an export or an error report.
- **Safety:** mod files can be damaged or made on purpose. Only plain file names (no paths, no links that lead out), allowed types only (.json / .ogg / .mp3), limits for size, length and
  number of files; decode defensively (sanitizer run with broken files). Write to a temporary file first, then rename. The game checks every mod itself.
- **Local data for the texts page:** the English original from the player's ROM and the current texts, written at the start or read by the game (decide), as modpage.py does for the HTML page;
  only on the player's computer.

## 7. 'Apply' without a restart
**Songs:** at once. **Texts and names:** button 'Apply' (START in the mock-up); when leaving with changes the workshop asks.

Why it should work (the language switch is used today, the 'Apply' itself is not tested): Options > Language already loads another language file at once (patch_lang.py lk_lang_step / lk_lg_load). `langbuild.py ROM lang OUT --only CODE`
on the Deck, while a GPU test ran: **German 1.0 s, Korean 1.9 s**; `de.bin` and `ko.bin` came out identical to the built ones.
1. Save the mod file (temporary file, then rename).
2. Start our langbuild for this one language in the background; the page shows 'Applying ...', the game stays paused. Never two builds at once, never after every letter; with a time limit.
3. It builds into a temporary folder. **Only if it succeeded** are the files swapped in (`<code>.bin` AND the variant `<code>.jpn.bin`, where they exist).
4. Reload them as the language switch does. If another language than the running one was edited: build it, but do not switch to it.
5. On any error or timeout nothing changes: the old texts stay and the page names the refused texts (from the report).

- **What must be passed on:** the Python program, tools, language sources, ROM path and Python path (pylib). firstrun.py passes only LANDSTALKER_MODS today; add it there for Linux and Windows (no console window
  on Windows). **Ask the user before changing `~/Landstalker.sh`.** Started without these values: only save, then 'active at the next start'. The next start must still rebuild whatever is missing.
- The check rules stay in ONE place (Python, langbuild.py); while typing the page only gives hints.
- **What a reload may not reach (check each):** a text box that is already open (shown only at its next text), names copied into the game's memory, menu pages already drawn, Japanese (built by
  jplang.py, not langbuild.py), switching a mod off.
- **Friday hints need NOT be moved for this** (checked in the code):
  | Language | Default hints | A hint changed by a mod |
  |---|---|---|
  | fr, es, it, ru, uk, ko | in the language file (langbuild.py) | in the language file |
  | ja | in the language file (jplang.py) | check the way through jplang.py first |
  | **German** | compiled into the program (patch_friday.py) | **already goes into `de.bin` (block `friday`, id `$E000` + number) and wins over the compiled one** |
  | English | compiled into the program | not possible today (English is the original) |

  Required test: change a German hint -> Apply -> Select in the game; the same in a second language; mod off -> the default again. **Optional clean-up, not needed for the workshop:** move the German
  defaults into the language file too; only with a comparison of all 94 hints (text, line breaks, name).

## 8. Steps with tests
Each step needs the user's OK. Every step is switched off until it is finished, and with it off the game must stay bit exact.
- [x] **1. Mock-ups** as pictures (2026-12-01; user: "Das sieht gut aus", 2x).
- [ ] **2. Page that only reads:** BUILT 2026-12-02, NOT yet looked at by the user: tools/patch_modws.py (LK_MODWS v1; LANDSTALKER_WSTEST=1 + F8; B / Esc / F8 closes, L1 / R1 = 2x / 3x; music goes on), font tables by tools/wsfont.py (Galmuri11.bdf v2.40.4 -> ws_galmuri11.dat, 20965 letters, 16 rows, 778 KB; DotGothic16.ttf -> ws_dotgothic16.dat, 8230 letters, 305 KB: its dots sit on a 61.8 unit grid, not em / 16; for now in ~/Project-Friday-Test/lktest/ws, LANDSTALKER_WSFONTDIR; not in git / packages yet). Measured headless 1280 x 800: page drawn in 2.1 ms (2x) / 2.6 ms (3x), fonts loaded once; Off: RAM of a 3000 frame replay identical. USER 2026-12-02: Galmuri better than DotGothic16 for Japanese, the rest fits; table now lang/ws_galmuri11.dat (in git + packages). Open: music while the page is open (user tests in the evening), window sizes, Game Mode. Original goal text:  full window, real texts. Galmuri 11 in German, Russian, Korean and Japanese at 2x and 3x beside the game font (Japanese also with DotGothic16), on the Deck. Measure: drawing
      time, memory, size of the packages. Window sizes (also small ones), Widescreen on / off, Full Height, fullscreen, GPU Filters on / off.
- [~] **Workshop frame + Texts page (read only), 2026-12-02 (user: "mach weiter mit dem Aufbau"):** LK_MODWS v2, page code tools/modws/modws.c: tabs Music / Texts / Names / Mods (L1 / R1, Tab), Texts page = every moddable text of a language (dialogue first; Original from the ROM, current, own mod text; X filter All / Changed / Not translated / Refused, Select = language, D-pad, left / right = a page), footer keys, menu colours. Data: tools/modwsdata.py -> build/lang/modws.dat (local, from modpage.build(), rewritten by modlayer sync when an input changed; 8 languages, 22082 texts, 2.4 MB; Japanese not in it yet). Own words: tools/modws/ui.json (German so far). 2 ms per page. v3 (same day): EDITING with the keyboard: A / Enter opens "Your text" (pre-filled with own / current text), SDL text input (umlauts, input methods), Shift+Enter = line break ({SoftNewLine} in dialogue, | in Friday hints), Ctrl+V / C / Z, Esc / B cancels, Enter / A saves at once to <mods>/lang/<code>.json (the old file kept once as <code>.json.before-workshop), Y / Del = own text off. Codes other than layout / {=name} are PROTECTED (cursor steps over them, cannot be deleted, shown gold as (Item)); a dialogue text whose codes differ from the English is not saved (red note) - langbuild refused such a text in the test, a text with the codes kept was accepted (1 text from the mod, 0 refused). Active after the next start (Apply later). v4 (same day): OPTIONS > MODS opens the workshop (tools/patch_modwsmenu.py LK_MODWSMENU v1: root row above Quit Game in the Start menu tab and the file select window; "Mods" in every language file; checked: langsweep shows the row in de / en, A on it logs "modws: requested by Options > Mods"); SEARCH on the Texts page (R3 / F3 / Ctrl+F, case-insensitive over key, current, own and original text, count shown); keyboard: F2 filter, F4 language. F8 with LANDSTALKER_WSTEST=1 stays as a test switch. WINDOW TEST (Claude, hidden real window, input script Start > Options > Mods > A, test aid LANDSTALKER_WSAUTO=ms = shot wsauto.png + close): the workshop OPENS from the menu, and the music goes on (LANDSTALKER_WAV 3.1 s longer than the emulated frames = the 3 s the page was open, RMS ~1800 as before; the sound itself is for the user to judge). v5 MOUSE (user 2026-12-02 "Maussteuerung sollte hier auch funktionieren"): click on tabs, rows, the search field, the own-text box and every footer key; double click on a row = edit; wheel = 3 rows. Checked in the window with the test aid LANDSTALKER_WSCLICKS=x,y,clicks;.. (sent straight to the handler: sdl2-compat on SteamOS drops the y of a PUSHED wheel event): double click on row 3 opened the editor, wheel moved the selection, a click on the tab Names switched the page, a click on B closed the workshop. v6: OWN PIXEL POINTER (user: "gern eine pixelartige Maus"): white arrow with a dark edge at the page scale (v2 the classic shape: v1 with a gold shade looked tilted, user), system pointer off while the page is open, hidden after pad / keyboard input until the mouse moves (checked in the window: drawn at the moved position). v7 APPLY WITHOUT A RESTART (START / F5 / Ctrl+S / click): modws.dat line B (python, tools, ROM, lang sources, built languages) -> the game runs tools/langbuild.py --only CODE into <out>/.workshop-apply in a thread (posix_spawn, LANDSTALKER_MODS set, 2 min limit, the music goes on), moves <code>.bin / .jpn.bin / .modded in only after a good build, then lk_lang_reload() (func_table: lk_lg_apply(lk_lg_sel)); refused texts are marked from its log. WINDOW TEST (own mods folder via LANDSTALKER_WSDATA, test aid LANDSTALKER_WSAUTOMOD="ui_text Display=Bildschirm X"): applied in 1.7 s, the options menu showed "Bildschirm X" instead of "Bild" right after closing, no restart. Windows: not yet (message: next start). Open: a text box already open, names copied into game memory, Japanese (jplang.py). Scale now min(W / 480, H / 300): 2 already at 960 x 672 (was 1, too small); a narrow footer shows the middle keys without their words. NOT yet: text box preview, Music / Names / Mods pages, Apply without restart, Steam keyboard test, (own words: ALL languages since 2026-12-02, see below).
- [ ] **3. Typing test:** keyboard (Linux, later Windows) and the Steam keyboard in both modes; umlauts, Korean / Japanese input, copy / paste, hot keys off. **If this does not work well: stop and think again (10).**
- [ ] **4. Music:** first measure the pieces and build the player (see MUSIC_MOD_IDEAS.md: one looping piece, off by default; without a song the sound is sample identical), then the Music page with preview.
      Tests: broken / missing / huge files, volume, loop, room changes, quick load, focus pause.
- [ ] **5. Texts and names** with 'Apply' (7). Use the test cases of today's page for both (they are partly JavaScript, partly Python: write them down once). Also: no lost changes after a crash, errors while
      applying keep the old texts, Friday hints (7), every language, old mod files.
- [ ] **6. Mods On / Off and import.** Tests: damaged and unknown files, existing changes stay, off = the original again.
- [ ] **7. Release:** all rows in all languages, player guide, licences, `packaging/test_appimage.sh` (HANDOFF 3c) with a mod, a real Windows test, RecompLauncher (`recompdata/Mods`).
      Switch the HTML page off only when the workshop can do everything, the user has tested it and said so.

## 8b. Graphics packs (idea, NOT built; Reddit wish 2026-12-11 'more colours, like an SNES game', user: 'Grafikpakete ja, ich muss ihnen eine Vorlage geben')
- No automatic 'more colours': the art itself uses 4 palettes x 15 colours. The real way = packs with redrawn art (community), loaded by the own renderer. Answer for players now: De-Dither + Lighting + RetroArch shaders.
- **Template from the player's own ROM** (nothing ROM-derived shipped, like firstrun): workshop button 'Export template' writes PNGs into the Project-Friday folder with READABLE names (the own renderer knows what it draws): `Figures/<name>/<anim>_<dir>_<n>.png`, `Tiles/<tileset>.png` (16 x 16 BLOCKS, not 8 x 8 tiles: a block is what an artist recognises in a room) + one overview picture per room, `UI/` (HUD, font, menus, title, island map).
- **Rule: same name = replaced**, missing = original; any number of colours; size 1 x (same size, more colours) or 2 x / 4 x (HD), detected from the picture size; packs in `Mods/graphics/<pack>/`, workshop list On / Off like the music mods.
- **Finding things:** 'What is this?' in the workshop (point at a figure / tile in the running game -> file name) + 'Export only what is on screen now'.
- **Packs can also ADD (import of NEW graphics, user 2026-12-11: 'nicht nur ueberschreiben, sondern auch neue Grafiken importieren ... im gleichen Stil des Spiels')**: new pieces are added to what the room editor offers, beside the original ones:
  - new GROUND blocks: a PNG of 16 x 16 blocks (any number) + a small json (name, kind = floor / wall face / edge, tileable or not) -> new rows in the editor's 'Boden' palette;
  - new OBJECTS: PNG + json (name, category, footprint cells + height = collision, anchor cell) -> new element in 'Objekte'; light: an optional OBJ (near-final model, as for our own elements); without one the piece only receives light and casts no own shadow (no automatic boxes);
  - later new FIGURES (sprite sheet + animation json) for own rooms;
  - style help: the template export also writes the game's palettes and a few sample blocks per tileset; an optional 'snap to the game's colours' (512-colour grid, 15 per piece) for an authentic look;
  - import = drop the pack folder into Mods/graphics/ (or the workshop's Import button); a room file names the pieces it uses (pack + name), a missing pack -> the editor shows a placeholder and says which pack is missing.
- Hard parts: palette effects (lightning, fades, hit flash) must tint the replaced pictures; colour variants of one enemy (auto recolour or one file per palette); a block shared by many rooms changes everywhere (per-room overrides later); light shapes are measured on the original drawing (strongly repainted walls may not match); recolours stay derived Sega art: players share at their own risk, we host no packs, our example pack = own drawings only.
- **Seams between grounds** (room editor 'dual grid' transitions) are part of the template (`Seams/<A>__<B>/` pieces) and replaceable; each seam also keeps a material MASK, so a pack that only replaces the grounds gets its seams composed from its own grounds in the original's shape (user 2026-12-11: else the seams would still show original graphics).
- **Order (user OK 2026-12-11):** (1) shared TILE CATALOGUE (per tileset: blocks, names, palette) = also the room editor's ground palette (ROOM_EDITOR_PLAN 'Tile catalogue'); (2) export + replace ground blocks (works at once in original AND own rooms: the editor must draw through the pack loader, not through pictures baked at first start); (3) figures; (4) UI and font.

## 9. Open questions
1. Steam on-screen keyboard (step 3, the biggest one).
2. ~~Is Galmuri 11 readable for Japanese at 2x, or is DotGothic16 needed?~~ Galmuri 11 (user 2026-12-02).
3. ~~Who provides the English original and the current texts?~~ The start (Python, tools/modwsdata.py -> modws.dat), 2026-12-02.
4. Readable names, places and kinds of all pieces (for the Music page); which language are these names in?
5. Does a reload reach names and menus? Does 'Apply' work on Windows without a console window?
6. Work / time: a large part of C code (list, search, text field). Estimate it again after steps 2 and 3.

## 10. Ways not taken (nothing was tried)
- **Music in the game, texts in the HTML page** (Claude's suggestion): two places, rejected by the user.
- **Music page in the HTML workshop** (first idea): the list of songs could only come into the page at a game start, saving depends on the browser.
- **A program of its own** (AppImage + exe). The user had chosen **Godot** before the in-game idea: one project for both systems, OGG / MP3 and controllers built in, MIT licence. The exe is an export; the AppImage
  is not, we would pack it ourselves. Against it: write everything again, more downloads, export the ROM fonts to files first. **Parked: the way back if typing in the game does not work (step 3).**
  Then also needed: own release steps, package and Windows tests, size measurements, the player chooses the `Mods` folder once, a Windows warning for an unknown exe.
- Tauri (our page in its own window): WebKitGTK would have to be bundled (RecompLauncher, built that way, has a 94 MB AppImage), another toolchain. A separate SDL2 program: as much work as in the game. Python + Tk: no Tk
  in our Windows package, not on every Linux system.

**Own words in every language (2026-12-02, user "übersetzt ist auch bereits alles?" -> "ja"):** tools/modws/ui.json, 104 keys x de fr es it ru uk ko ja (a Sonnet helper translated, the lead
fixed: Overworld = Extérieur / Exterior / Esterno / Мир / Світ (was the same word as Map), fr Song = Chanson, the ru / uk loudness hint, it Undo = Disfa). Picture check of the Music page, the Texts
page and editing in all 9 languages (headless, 1280 x 800): every letter present (Galmuri), all footers fit, nothing overlaps. English (and English JP) use the keys themselves.
Known: the Texts page lists no Japanese (modws.dat has no ja rows: Japanese comes from jplang.py); its language line shows the language files' ASCII names (Francais, Russkiy).

**Japanese texts in the workshop (2026-12-02, user "können wir die japanischen noch ergänzen?"):** tools/jplang.py: base_pieces (the old piece building), tokens_text (readable form: '|' line,
'#' page, {Code}, voiced kana composed), current_texts (for modws.dat: language 'ja' with 2124 dialogue texts), apply_mod (<mods>/lang/ja.json 'strings' replace the pieces; refused: a letter the
Japanese ROM font has not (233 letters: kana, the kanji the original uses, digits, NO Latin letters), {Item} / {Number} counts differ from the English, other blocks), report + ja.modded like
langbuild. modlayer sync rebuilds ja through jplang.py when ja.json changed; the workshop's Apply runs jplang.py for ja; editing: '|' = line (Shift+Enter), only {Item} / {Number} checked.
TESTS: ja.bin without a mod byte identical; window test in Japanese: Options > Mods > own text for 0012 applied (2.6 s, 0 refused), a text with an emoji refused with its reason.

**Mods page + EXPORT (2026-12-02, user "wie kriegen wir die Datei ggf. retour? die Export-Funktion bräuchte es nach wie vor"):** tools/modexport.py MODS [--songs] -> <mods>/export/
Project-Friday-Mods-<date>_<time>[-with-songs].zip with README.txt, lang/<code>.json (own texts only; reports, backups, temporary and damaged files left out), music/music.json and, with --songs,
the song files music.json names (inside <mods>/music only). The workshop's Mods page (tab 4) lists the own texts per language (count, problems) and the replaced music, shows the mods folder,
A = Export, X = Export with songs (a background job like Apply; Windows: not yet). Window test (own mods folder): exported with songs, the zip holds README, ja.json, music.json, the song.
NEXT: Import (<mods>/import, check, ask before replacing own changes), Names page, a listening preview on the Music page.
CHANGED the same day (user: "Songs nicht. Es geht mir nur um die Texte"): the export holds ONLY the own texts (lang/<code>.json + README.txt, file Project-Friday-Texts-<date>.zip); no music.json, no songs, no "with songs" key.

**IMPORT (2026-12-02, user: "prüf vorher den Export im Spiel, dann Import. Ja, vorher fragen beim Überschreiben"):** EXPORT CHECKED IN THE GAME first (window, Options > Mods > export: the zip
held README + de.json + ja.json, no music). tools/modimport.py LANG_SRC MODS list | apply FILE replace|keep [ROM OUT]: files of <mods>/import (.zip from the export or loose <code>.json);
checked: at most 20 files / 4 MB, inside a zip only lang/<code>.json, known codes, valid JSON, only the mod blocks with strings; per file new / differing / equal texts against the own ones;
apply merges into <mods>/lang/<code>.json (keep = own differing texts stay), moves the file to import/imported/, writes modws.dat again. Workshop Mods page (LK_MODWS v9): boxes YOUR MODS /
IMPORT (the list; reasons of refused files translated) / EXPORT; A = import the selected file, X = export; when own texts would change it ASKS: A replace, X keep mine (only new ones), B cancel;
afterwards the data reloads and the language is marked 'not applied yet' (START on Texts). Window tests (own mods folder, test aid LANDSTALKER_WSAUTOIMPORT=ask|keep|replace): ask = question,
nothing changed; keep = own 0013 stayed, 0015 new; replace = the friend's 0013; a broken zip and an unknown language listed in red. Windows: not yet (jobs need posix_spawn).

**WINDOWS (2026-12-02, user "dann bau Windows bitte"; LK_MODWS v10):** the helper programs (Apply = langbuild / jplang, Export, Import) run through core/lk_spawn.c (tools/modws/lk_spawn.c, a file of
its own so windows.h stays out of platform_sdl.c; copied + added to genrecomp's CMakeLists by patch_modws.py, compiled by zigbuild when present): Linux posix_spawn, Windows CreateProcessW with
CREATE_NO_WINDOW (no console window), UTF-8 -> UTF-16 paths, arguments quoted for the Windows command line, output into the log file through an inherited handle, LANDSTALKER_MODS + PYTHONUTF8 /
PYTHONIOENCODING=utf-8 for the child (the bundled Python writes UTF-8), TerminateProcess after the 2 minute limit; the song list (dirent) and folders (_mkdir) work on Windows too.
CHECKED: Linux unchanged (window test: export, import keep, apply); the WHOLE GAME cross-built for Windows with the packages' zig + MinGW SDL2 (tools/zigbuild.py --cc "zig cc -target
x86_64-windows-gnu"): 181 files compiled, landstalker.exe linked, imports CreateProcessW / TerminateProcess / SetEnvironmentVariableW. NOT run on Windows (no Windows / Wine here):
a real Windows test is still needed (step 7). Known limit: the game writes <code>.json from its own rows; a file changed outside while the workshop is open (by hand) can lose that change.

**Files of the HTML page (2026-12-02, user: "wer eine noch via HTML-Seite erzeugte Liste hat, hat die Texte nachher noch oder kann sie importieren?"):** same file and format (<mods>/lang/<code>.json,
{meta, strings / names / item_dialog / map_areas / ui_text / friday / charnames: {id: text}}), so the workshop shows them WITHOUT an import. Test: an HTML-style de.json with entries in seven blocks ->
all seven in modws.dat as own texts; the workshop then saved one more text: every HTML entry kept, the old file kept once as de.json.before-workshop, langbuild read 6 texts. A DOWNLOADED file
(Firefox) that never reached Mods/lang: put it into Mods/import and import it (loose <code>.json works). Drafts only in the browser (never saved) are not in any file: save / download them first.

**NAMES page + text box preview (2026-12-02, user "leg los"; LK_MODWS v11):** Names page = the main characters (charnames, names.json keys, Names = Localized only) and the name table
(names: char:NN / special / menu); own name field, letter count for main characters (x / 12, red above), the name in a dialogue line, the note which setting it needs; names left the Texts page;
the list keeps its own selection per page. TEXT BOX PREVIEW on the Texts page ("How it looks in the game", dialogue strings): the game's rules: {Speaker} = 'Name: ' first and the following
lines indented 16 px, a word that would end past x 268 starts a new line (PrintString_CheckLineWidth / LK_LGWRAP), letter widths of the game font from the ROM (last column + 3, space 8),
3 lines per box; the game SCROLLS further lines up (no new box): the preview shows them in a second box, more as '+ N more lines'. CHECKED against the game: own text for 005A (the priest,
recording rec_20261202_0521 frame 427, LANDSTALKER_LANGDIR) -> the game showed 'Priester: Gib gut acht auf deinem / langen Weg durch die Wälder und / Höhlen, und möge die Göttin dich /
immer segnen, wohin du auch / gehst!' and the preview (test aid LANDSTALKER_WSPREVIEW_SPEAKER=Priester) breaks every line the same. Letter shapes are the workshop font.

**v12 / v13 (2026-12-02, user "mach sonst weiter mit was du weiter machen kannst"):** LISTENING PREVIEW on the Music page (X / Space / click; musicmod.c lk_musmod_preview: the song alone, the
game's sound replaced while it plays, matched loudness x the piece's volume; stops on X, another page, closing the workshop, follows a song / volume change). Window test: the WAV during the
preview correlated 1.000 with the user's song = nothing of the game in it. The field being typed now wraps BY WORDS, keeps the cursor line in view (^ when scrolled), a MOUSE CLICK puts the
cursor there (never inside a code), Up / Down move a line (window test: click at the start of '(Ctl0)Ausrüsten' -> cursor at 0). Picture sweep of Texts / Names / Mods in all 9 languages:
every letter present; fixed: the selection bar hid one pixel of the row above, the Japanese Names page said 'no texts', the Mods page had lost the music line, the export note was cut, an empty
text showed an empty preview heading. Player guide MOD_WORKSHOP.md and docs/MODDING.md rewritten for the in-game workshop (Sonnet helper, checked by the lead; + the preview line).

**v14 (2026-12-02, user "funktionieren auch mehr als 2 Kästen?" - no: while typing only ONE box of 3 lines fitted on the Deck, the rest was a count; user agreed to the change):**
the preview is now ONE list of the game's lines (same breaking rules) showing as many lines as fit, centred on the line with the cursor (gold mark), a thin line after every third line
(where the game pushes the text up), 'Lines a-b / n' when not all fit. Checked: a 20-line text while typing at its end showed lines 16-20; the priest text still breaks exactly as the game.

**JAPANESE, the rest (2026-12-02, user "und danach Japanisch ausbauen"):** besides dialogue the workshop now lists and changes the Japanese MENU WORDS (293, ja_map ui_text; drawn with the
8x8 kana font: kana / ASCII only, voiced kana allowed = base + mark), MAP AREA names (17, ja_map map_areas; the text font's 233 letters, no codes / lines) and FRIDAY HINTS (94, friday_hints.json
'ja' gentle level; text font letters, '|' = line). jplang.py apply_mod(pieces, en, jmap, fri) puts them in before the build; current_blocks() feeds modws.dat. Checks: ja.bin without a mod byte
identical; every original menu word passes the kana check; a kanji menu word, Latin letters in an area name and an unknown hint id are refused with the reason; WINDOW TEST in Japanese:
Options > Mods, own menu word 'がめんテスト' for Display, Apply (2.6 s) -> the options menu showed it at once. Japanese names (from the Japanese ROM) are still not changeable.

**Japanese NAMES (2026-12-02, user "mach die Figurennamen auch noch änderbar"):** jplang.py: the 166 names of the Japanese ROM (special:NN = main characters first in the list, char:NN,
item:NN = dialogue item names, menu:NN = file select words) are listed on the Names page and changed through ja.json 'names' (text font letters, at most 12, no codes); tokens_codes() turns an
own name into the ROM byte form. TESTS: ja.bin without a mod byte identical; Latin letters and an unknown key refused; IN THE GAME (Japanese, recording rec_20261202_0521 frame 470, the
priests char:06 / 12 / 14 / 28 / 38 / 43 / 52 renamed 'テスト'): the dialogue box showed 'テスト: 気をつけてな'.

**CODE REVIEW (2026-12-02, user: 'die komplette Modwerkstatt nochmal durchprüfen auf Bugs'; LK_MODWS v15, LK_MUSICMOD v4):** fixed: loudness race on quick song changes, the music folder rescanned at every opening / Music page visit, 'Not applied yet' kept for texts saved during an Apply, WINDOWS Apply (rename onto existing files -> lk_file_replace) and Export ('modexport-file:' line), bounded code list (paste overflow), volume bar click, no tab change during the import question, redraw after a measurement; layout for Galmuri's 11 px capitals (selection bars centred, song / search / name fields taller; user photo). Window tests passed (HANDOFF 0a592). Windows still not run.

**SECOND REVIEW + WINDOWS TEST (2026-12-02, part 4; LK_MODWS v16, LK_MUSICMOD v5):** the Windows jobs (Apply / Export / Import) and own songs RAN under Proton's wine in a folder 'Spiel Jürgen' with the Windows Python: all work after two Windows fixes (UTF-8 manifest in landstalker.exe; modws.dat without '\r'). Details and the other 8 fixes: HANDOFF 0a593, DEBUGGING 'part 4'. Still open: a real Windows PC (step 7).

**THIRD REVIEW (2026-12-02, part 5; LK_MODWS v17, LK_MUSICMOD v6):** 13 fixes, list in HANDOFF 0a594: refused menu words marked after Apply, Enter checks like langbuild (2000 letters, braces, Friday codes, names 12), no silent cut of long pasted texts, START only on Texts / Names, 'Working ...' for busy keys, export failure message, pending only for imported languages, scrolling import list, robust modimport list, Windows song path form.

**IDEA: FAN TRANSLATION PATCHES (.ips) THROUGH THE WORKSHOP IMPORT (user 2026-12-02: 'Fanpatches ueber die Mod-Werkstatt direkt einspielen'; feasibility checked, NOT built):** the player puts a fan patch (IPS) into <mods>/import; modimport.py applies it IN MEMORY to the player's own ROM, decodes the patched text tables with our decoder (tools/stringdump.py) and imports the texts as own texts of the matching language (the usual keep / replace question, START = Apply; langbuild refuses what does not fit). Nothing of the patch is shipped or committed. Probe with the Russian fan translation 2.0 (Paul; ~/Project-Friday-Test/lktest/fanpatches/ru): the IPS applied to the user's US ROM = the known patched copy (436 records); the patch moves the Huffman tables (hook jsr $1F7E80 at $246CA: offsets $2A960, trees $2AA46), the string bank pointer at $22E80 -> $2C08A, the font and the character table (99 letters, tools ru_cs.py; string begin code $63 instead of $55). Decoded: 2102 of 2175 strings, 1981 with the same control codes as English (would be taken), 108 with other codes (refused), 86 missing / garbled in one bank (decoder detail to fix). Names (char / item tables at $29552) readable with the same table. Generic parts: table pointers from the code ($22E80 + the DecodeChar hook), the string begin code found by trying all (most strings with the English code structure). Per-patch part: the letter table (glyph number -> letter): known patches get a small table of our own (ru 2.0, es v1 (needs the ROM expansion of its expand.exe), it 1.0); unknown ones: glyph pictures compared with the original font + a reference set (later). Not taken: graphics (title, tiles), code hacks; fan line breaks stay (our runtime wrap breaks a too long line). Languages we do not have (e.g. Portuguese) would need 'a new language from a mod' (bigger step).

**SONG DROP-DOWN + MOD SWITCHES (2026-12-02, part 5; LK_MODWS v18, LK_MUSICMOD v7; user wishes after testing the Music page):** the song is picked from a drop-down (Original + every song found; X listens to the highlighted one); the Mods page 'YOUR MODS' has two switches, own music and own texts + names (one switch for all texts, user), stored in <mods>/switches.json; music switches at once, texts rebuild every language with own texts (a few seconds); the files always stay. Details HANDOFF 0a595.
- [x] **Sound effects tab, 2026-12-04 (LK_MODWS v23, HANDOFF 0a616):** originals with measured lengths + listen; NEXT: replaceable effects (first jump / landing: mute exactly the channels of that effect (lk_snd_sfx_mask), mix the own sample at once, several at a time; the short pieces need the fixed length).
- [x] **Own sound effects, 2026-12-04 (LK_MUSICMOD v12 / LK_MODWS v24, HANDOFF 0a617):** replaceable from the Sound effects page (Mods/sounds/sounds.json).

- 2026-12-05 (HANDOFF 0a630): Sound effects page bug check: the drop-down preview of a file is matched to the original effect like in the game; own-effect listening is a real preview that ends by itself (LK_MUSICMOD v15 / LK_MODWS v27).
- 2026-12-10 (user): Mods is the leftmost tab (lk_ws_order { 3, 0, 4, 1, 2, 5 }) and the workshop opens on Mods (was Music, 2026-12-02).
- [x] **Sub-blocks of the language files moddable, 2026-12-10 (user: 'die neuen Texte auch in der Mod-Werkstatt?'):** ending_jp (Options > Ending = Original), items_jp / items_jp_names (Options > Items = Japanese); flat blocks in <mods>/lang/<code>.json (tools/modlayer.py NESTED), originals = our English (lang/en_ending.json / en_items.json), Japanese: ending_jp only.

# Mod layer (since 2026-11-22)

User wish (2026-11-22, GitHub #18): natives correct texts without editing our JSON, on a **mod layer** that later takes more layers
(character names, light shapes, ...). Rule from the user: **no local server on the player's computer** - the editor is a page opened from the disk.

Player guide (English, linked from the README and the release notes): `MOD_WORKSHOP.md` in the repository root (describes the in-game workshop). Keep it in step with this file.
Removing a mod file: langbuild writes `<out>/<code>.modded` when it builds a language WITH a mod; `modlayer.py sync` rebuilds a language whose `.modded` marker has no mod file any more (else the modded texts stayed after the player deleted the file).

## Where mods live (v3 2026-11-22 night; user rule: NOTHING outside the Project-Friday folder, never place or fetch files elsewhere on a player's computer)
- Windows ZIP: `<unzipped folder>\Mods\` - Windows installer: `<install folder>\Mods\` (`%LOCALAPPDATA%\Programs\Project-Friday`; the
  uninstaller's `RMDir "$INSTDIR"` leaves a non-empty folder, so the mods stay) - AppImage: `Project-Friday Mods` NEXT TO the AppImage file
  (its own folder is a read-only mount; user choice) - Deck dev build: `landstalker/Mods/` in the repository (git-ignored).
- firstrun.py sets `LANDSTALKER_MODS` from `modlayer.mods_for_app(HERE)`; without it `modlayer.mods_dir()` = `<tools>/../Mods` (dev).
  The folder is created only when the game starts. Updates and rebuilds never touch the mod files.
- Inside: `Mod Workshop.html` (the editor, ONE file with all its data) and `lang/` (the mod files).
- **Why one file:** the Deck's browsers are Flatpaks; opened with a double click they may read ONLY the opened file (Firefox: document
  portal, Chrome without the folder's permission), so v1's `workshop/data.js` next to the page was 'missing' although it existed. The page
  is rewritten by every start when an input changed (our language files in an update, the page template, the mods): never edited by hand.
- History: v1 (hidden `<data>/mods`) and v2 (`Documents/Project-Friday Mods` + pickup from Downloads) were never released; v2 was removed
  at once (user: no files placed / moved outside the Project-Friday folder unasked).

## Layer 1: language
- `mods/lang/<code>.json` = ONLY the changed texts, in the blocks of `lang/<code>.json`, as plain strings
  (`strings` / `names` / `item_dialog` / `map_areas` / `ui_text`). Format: `tools/modlayer.py`.
- `tools/langbuild.py` mixes them in for every build (also `--only <code>`, ~3 s). A text that breaks the rules (codes other than the
  layout codes changed, unknown `{code}`, missing brace) is REFUSED and the entry keeps its current translation (never English);
  refused texts go to `mods/lang/<code>.report.json`.
- `firstrun.py` (release packages): at every start `tools/modlayer.py sync ROM lang out/lang` = rebuild every language whose mod file is
  newer than its built file + `tools/modpage.py` (rewrites the page only when an input changed: stamp in line 2).
  On the Deck (dev): `build.sh` runs `modpage.py` after langbuild; the dev launcher `~/Landstalker.sh` runs
  `python3 tools/modlayer.py sync ROM lang build/lang` before every start (since 2026-11-22, user OK; backup `~/Landstalker.sh.bak3`).
- The page holds the original English decoded from the user's OWN ROM (reference column): local only, never in git / packages.

## In-game Mod Workshop (2026-12-02, built; plan and history: MOD_WORKSHOP_PLAN.md)
Options > Mods opens a page of the game itself (pages Music / Sound effects / Texts / Names / Mods; controller, keyboard, mouse). It replaces `Mod Workshop.html`, which stays for now; the files are the same (`mods/lang/<code>.json`).
- Data: `build/lang/modws.dat` (`tools/modwsdata.py`), written at every start by `tools/modlayer.py sync`; local only (it holds text of the player's ROM), never in git or packages.
- Page code: `tools/modws/modws.c`, put into the game by `tools/patch_modws.py` (LK_MODWS v11). Its own words (all languages): `tools/modws/ui.json`.
- Helpers the game runs in the background: `tools/langbuild.py` / `tools/jplang.py` (Apply, ~2 s, active at once), `tools/modexport.py` (own texts -> zip in `<mods>/export`), `tools/modimport.py` (`<mods>/import`, asks before own texts are replaced). They start through `core/lk_spawn.c` (Linux posix_spawn, Windows CreateProcessW without a console window).
- Own songs: `Mods/music/music.json` -> `tools/musicmod.py` -> `build/lang/musicmod.dat`; player `tools/musicmod/musicmod.c` put in by `tools/patch_musicmod.py` (LK_MUSICMOD v4): MP3 via minimp3, OGG via Tremor, loudness cache `build/lang/musicmod.loud`. Switch `LANDSTALKER_MUSICMOD=0` (original music); test aids: `docs/ENV_VARS.md`. Details: MUSIC_MOD_IDEAS.md.
- Own sound effects (2026-12-04): `Mods/sounds/sounds.json` -> the same musicmod.dat ('E' lines); workshop page Sound effects (LK_MODWS v24); player guide MOD_WORKSHOP.md 5b.
- Windows: built and linked (zig cross build), not yet run on a real Windows PC.

## The old HTML page (tools/modpage.html, still shipped for now)
Every language lists EVERY moddable entry (2026-11-22, user: English (JP) showed empty filters, it translates only dialogue): names / ui_text =
the keys any language translates, map_areas = langbuild.MAP_AREAS (English column from there), strings = all ROM strings; an entry the language
does not translate shows 'original English' / 'not translated' and takes a mod text like any other (checked: en_tone mod with menu / item /
map area / option -> 3 names + 1 ui text more). Filters without entries for the language are hidden (Items in dialogue: only ru / uk / ko;
Friday hints: not for English / English (JP)).
Left: navigation of the mod layers (Language; Character names = layer 2 since 2026-11-22 evening; user 2026-11-22: nothing else is mentioned yet). Item names warn when longer than the ru / uk item menu allows (2 rows of 9 letters, else empty there). Right: language, filter (all / my changes /
not translated / per block), search, table Id | Original (English) | Current text | New text. Codes are checked while typing
(same rule as langbuild `mod_check`), the build's refused list is shown in red. Unsaved edits stay in the browser (localStorage).
Save: Chrome / Edge write `lang/<code>.json` into the page's folder (File System Access API, the folder chosen once per visit; a warning when
its name is not the mods folder's); Firefox downloads `<code>.json` and the page says where to move it (user: no automatic pickup). Import: a mod file somebody sent (texts become unsaved edits to check).
Sharing back: the modder sends the file (GitHub issue), we merge it into `lang/<code>.json`.

Saving in stages (GitHub #18, 2026-11-23): the page holds the mod file as it was when the game last wrote the page (start), so a second save after reopening the page (no game start in between, or a Firefox download not moved into `lang/` yet) wrote the OLD file + the new texts = earlier texts lost. Now (after two tester agents, 4 page rounds / 2 pipeline rounds): every save is kept in the browser (localStorage `pf_saved_<code>` = {t, mod, base = the file content the page knew, dl = saved as a download}); by CONTENT, not by date (a copied file keeps an old date): file == save -> file; file == base -> the save (page stale / download not moved); otherwise the file wins. A folder save and a page written after it -> the file wins (deleted = gone). A first save by download with no file: asks once per visit (not moved vs deleted look the same). Search also matches the text as the game shows it.
Robustness (tester findings 2026-11-23): a block that is not {id: text}, texts > 2000 characters, Enter newlines, unknown keys / map areas / Friday ids, unknown codes in every block, letters the font lacks in ANY block (langbuild text_trial: the entry keeps its translation, never English) are REFUSED (report + red on the page); a broken / unreadable file is reported as block 'file' (red status line); BOM files are read (utf-8-sig); sync rebuilds when the mod file's sha1 differs from the one in `<code>.modded` (line 2); files in `lang/` that are not `<language>.json` (e.g. Firefox's `ru(1).json`) are listed in red on the page and warned by sync; a deleted mod removes its report. One bad mod file never stops the other languages from building. While typing, the page shows an ORANGE hint for letters the language's font lacks (page data `chars` per language from modpage.font_chars: stringdump MAIN + the language's accent / umlaut set, Cyrillic glyphs for ru / uk / ko, all Hangul for ko; Save stays possible, the build decides). End-to-end tester 2026-11-23: page save (Chrome / Firefox, stages, remove, delete, refused, character name, two languages) -> sync -> the text in a game text box (headless shots, LANDSTALKER_LANGDIR / LANGLOG): all PASS.

Friday hints: block `friday` {hint id: gentle text} (the level the game shows); fr / es / it / ru / uk / ko come from the language file anyway, de (compiled into the program) takes a file hint when the mod has one (patch_friday.py); English is not moddable (the original).

## Layer 2: character names (2026-11-22, user: per language, Names = Localized only)
- Block `charnames` {lang/names.json key: name} in the SAME mod file `mods/lang/<code>.json` (one file per language, so sync / `.modded` / the reverse path work unchanged; own navigation entry on the page, not an own folder).
- `tools/langbuild.py` build_one: for the local variant the modded names replace `names.json[key][base]` before the `{=name}` placeholders are resolved (dialogue, ui_text, Friday hints incl. her name prefix); the `.jpn.bin` variant (Names = Japanese) is untouched.
- Checks: `mod_check` (key known, no `{ } |`, no outer spaces, at most `NAME_MAX` = 12 letters; the page checks the same) + `names_trial`: builds the language without / with the names (stdout muted, ~1 s each) and refuses every name that adds dropped texts (letters the language's font lacks, e.g. 'ä' in Russian) -> the report shows 'has letters the game cannot show in this language'.
- Longer names: the line breaks were made for ~6 letters (langwrap NAMEW); the runtime word wrap LK_LGWRAP v1 breaks a line that gets too long, so a long name may only add a line.
- Tested headless 2026-11-22: de nigel = Siegfried -> de.bin +1056 bytes (4 letters x 2 bytes x 132 uses), de.jpn.bin identical; ru 'Fräulein' / '{x}' / unknown key refused; mod deleted -> `modlayer sync` rebuilt de byte-identical to the plain build; page (Chrome headless, lone copy) shows 23 names, refused ones red.

## Texture mods (2026-12-13; tools/texmodpack.py at every start, game side tools/patch_texmod.py LK_TEXMOD v4)
Everything lives in `<mods>/textures/`; the Mod Workshop's Mods page switches all texture mods on / off at once (row 'Textures').
**Materials (the easy way; user 2026-12-13: no names, scales or JSON to know):** `<mods>/textures/materials/<surface>.png` = ONE seamless
top-down picture per surface, the file name says the surface (English names: `dirt.png`, later `grass.png`, `stone.png` ...). The game writes
into that folder at every start (tools/texmatfolder.py): `README.txt` (game language, the list of surfaces and where they are), `materials.json`
(every known surface, 'picture found', where used; a player may change `contrast` 0..3 and `on`), `_templates/<surface>.png` (the ORIGINAL surface seen from above,
1024 x 1024, seamless: paint over it and save it one folder up under the same name). At the next start every block of the surface is painted at 4x (tools/texmaterial.py):
laid on the ground plane, edges to the neighbouring surface drawn again finely, colours moved to the original's; the game then tints each block
to the palette of the room it shows (Massan browner, the route yellower) and uses material blocks on the GROUND layer only (fences, bridges and
beams drawn with the same colours stay original). Surfaces are measured into tools/texsurfaces.json (lists, colours, grains, min_share,
ground_only, exclude, palette_room, template_room / template_block) plus one surface per room editor fill ground (automatic, 33 with the measured ones); measured by eye: `dirt` (route 424 area g0C, Massan g07p / g07s4), `grass` (route 424 area g0C). Where two materials meet in one block, the stronger one wins per fine pixel; the original's light / dark along the edges (ledge rims) is kept (`shading`).
**Painted pieces (exact control):** `tools/texmod.py ROM OUT` makes block sheets `<key>.png` from the player's ROM; paint over them (1x / 2x / 4x,
transparent = original) and put them into a folder of your own under `textures/pieces/` (only there; later cut as the room editor's pieces). Figures will get their own folder.
They win over materials. Advanced per-folder `material.json` (own lists / colours) still works.

## Animation mods (2026-12-17; tools/animmodpack.py at every start, game side tools/patch_animmod.py LK_ANIMMOD v1)
Everything lives in `<mods>/animations/`: one sheet `<id>.png` per replaceable animation (ids: `ANIMS` of tools/animmodpack.py = `lk_an_cat` of patch_animmod.py, keep both in step). The Mod Workshop's page **Animations** lists them with an On / Off switch each (`switches.json` `"animations": {"<id>": false}`; at once, the pack's flag is the start state). No sheet = the game is bit exact.
- `nigel_sprint` (Nigel - Sprint): 256 x 96, 2 rows x 8 frames of 32 x 48; row 1 front view (the game's walk animation 12), row 2 back view (animation 8); the game mirrors a row for the other two directions exactly like its own frames. Magenta (255, 0, 255) or alpha 0 = transparent. Colours: a palette PNG (1 / 2 / 4 / 8 bit) whose index is Nigel's colour number 1..15 (palette line 2, DefaultPlayerPal; 11 / 12 armour and 13 / 14 sword follow the equipment); RGB sheets are mapped to the nearest of 1..10 and 15 (needs the ROM). Foot point = frame pixel (16, 36). Shown while Sprint really moves Nigel; one frame per 3 game frames; not with HD tile packs.
- More animations (walk, jump ...) = a new entry in both catalogues + a hook where the game draws that pose (the sprint one reuses patch_sprintanim.py's).

## Later layers (ideas)
Only after the user asks (not listed on the page).

## Test without a folder permission (lesson 2026-11-22 night)
v1 was tested with `flatpak run --filesystem=DIR com.google.Chrome ...` on the mods folder itself: that permission hid the missing sibling file.
Test a copy of the page ALONE in a scratch folder (`~/Project-Friday-Test/lktest/<topic>/alone/`, `--filesystem` on that folder only), `--headless=new
--disable-gpu --virtual-time-budget=8000 --dump-dom FILE` with an injected script: stub `showDirectoryPicker` with a fake handle (folder path) and
set it undefined (download path).

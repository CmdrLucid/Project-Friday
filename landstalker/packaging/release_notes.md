**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

We are slowly getting closer to 2.0: this release brings a number of bug fixes, a lot more work on the lighting, and a few small, useful quality-of-life / comfort options, partly based on community feedback.

### Comfort options, a centred camera and a lot more real 3D light
**New since v1.9.13:**
- **Key doors open by themselves (Options > Comfort > Auto Key Doors, on by default):** walk against a locked door with a key and it opens - no more trip to the menu. Off = as in the original.
- **Key counter:** in dungeons, the Modern HUD shows how many keys you carry (a small key icon above your gold).
- **Quick Items in the menu:** the Modern HUD now keeps the two quick-item buttons on screen in the Start menu, and an item you put on a button flies into it (Classic and Modern HUD).
- **Modern HUD gold** shows a small money bag instead of the letter G.
- **Centered View (Options > Display, on by default):** with Full Height, Nigel stays in the middle of the screen. Off = the original camera.
- **xBR smoothing (Options > Display > xBR, off by default; GitHub #31):** rounds off the pixel stairs on edges for a softer picture. Mixes with every filter (Scanlines, CRT, ...). Needs GPU Filters.
- **Jump / Landing Sound (Options > Audio):** switch the jump and landing sounds off if you like.
- **Faster updates:** after an update the game is rebuilt much faster (the build reuses what did not change).
- **Choose the build folder (GitHub #26):** the first start asks where the game is built (or keep the default); a message before the ROM window says what comes next. Windows users: feedback on this is very welcome.
- **Lighting - many more real 3D shapes:** Mercator castle (court, keep and the tower summit), Mir's tower, the lighthouses, the churches of Ryuma and Verla, Mercator houses and their furniture, the boatman's house, rock walls and cliffs in many outdoor rooms, the Kazalt rope railings and bridge. The sword glow now casts shadows from these shapes and lights rock walls softly at night.
- **Lighting fixes:** dark patches and black water on lakes and rivers, hard light edges, thin dark lines on stair corners, a light shaft in the lava cave, no sword light next to pine trees.
- **Water reflections:** rafts are no longer mirrored the wrong way (they looked turned by 90 degrees).
- **Other fixes:** a tear line at the bottom of the picture while sprinting (GPU light), Nigel's flicker when turning and the fire sword burn with No Sprite Limit, a garbage row while the Start menu fades in, a stray piece at the screen edge in widescreen, the Russian island map label (GitHub #18).
- **Texts:** French: Princess Lara says "mon prince" throughout; a few Friday hints reworded in all languages.
- Your settings, save files and mods keep working.

### Mod Workshop - short guide (full guide: [MOD_WORKSHOP.md](https://github.com/cmdrlucid/Project-Friday/blob/main/MOD_WORKSHOP.md))
1. **Start the game once.** It creates its Mods folder: **Steam Deck / Linux:** `Project-Friday Mods` next to the AppImage file. **Windows:** `Mods` in the Project-Friday folder (installer: in the folder you picked, by default `%LOCALAPPDATA%\Programs\Project-Friday\Mods`; zip: inside the extracted folder).
2. **Open `Mod Workshop.html`** in that folder (double click; Chrome, Edge or Firefox; works offline).
3. **Pick your language**, find the text (search, or a filter: dialogue, names / menus, map areas, items, options, Friday hints) and **type the new text in the right column** (*Character names* on the left: new names for the characters). Keep the codes in braces such as `{SoftNewLine}` as in the English text; a text marked red would be refused by the game.
4. **Save.** Chrome / Edge ask once for a folder: choose the Mods folder. Firefox saves `<language>.json` to your Downloads: move it into the `lang` folder inside the Mods folder.
5. **Start the game again:** your texts are in. Updates never change the Mods folder.
6. **Please send us the file** (`lang/<language>.json` in the Mods folder) in a [GitHub issue](https://github.com/cmdrlucid/Project-Friday/issues), so every player gets your correction.

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

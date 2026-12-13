# Project-Friday

Static recompilation of **Landstalker** (Sega Mega Drive) to native code for PC and Steam Deck, built with
[genrecomp](https://github.com/sp00nznet/genrecomp). *Friday* is Nigel's fairy companion.
Bring your own ROM: no ROM, game asset or code generated from the ROM is part of this repository (the game is built on your machine from your own ROM).
Non-commercial, open source, a hobby project. Not affiliated with Sega or Climax Entertainment.

## Video

[![Project-Friday on YouTube](https://img.youtube.com/vi/dbzS2FSwDFk/hqdefault.jpg)](https://www.youtube.com/watch?v=dbzS2FSwDFk)

**Room editor preview** (early work in progress):

[![Project-Friday room editor preview on YouTube](https://img.youtube.com/vi/ihY9kCSIf1M/hqdefault.jpg)](https://www.youtube.com/watch?v=ihY9kCSIf1M)

## Download and start

Get the latest release from the [Releases page](https://github.com/cmdrlucid/Project-Friday/releases):

- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage`. Make it executable, start it and pick your ROM. The first start builds the game from your ROM (this takes a few minutes); later starts go straight into the game. On the Deck, add it in Desktop mode via *Steam > Add a Non-Steam Game*.
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe`. Run it, pick a folder (your user folder by default, no admin rights needed) and start Project-Friday from the Start menu; uninstall in *Settings > Apps*. Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. The same files also come as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`).

You need a supported ROM (US or European version), described under [Compatible ROMs](#compatible-roms).

**Japanese text and Japanese items (optional):** the language *Japanese* (the original Japanese text) and the option *Items: Japanese* (the four items that are different things in the Japanese original) are read from **your own Japanese ROM**. Put it **in the same folder as your US / European ROM** (any file name); the game finds it at every start. Without it the two options are hidden or stay on *Original*. It is only a source of text and pictures: you still start the game with the US or European ROM.

| Version | SHA-1 |
|---|---|
| **Japan** (*Landstalker: Koutei no Zaihou*, raw 2 MB dump) | `cdbc7cd9ceb181cad9e49b641ff717072546f0d9` |

## How is this different from running the ROM in an emulator?

The game logic is no longer interpreted: the 68000 code of the ROM is translated into C and compiled into a native program on your machine. The picture is drawn by the project's own renderer, and the timing, the video chip's data path, the system start-up, both sound chips, the sound mixer and the Z80 sound driver run on the project's own code; Genesis Plus GX is still the frame around it and the base of the FM chip core, and its renderer is only kept as a test picture. Because the game code is now ordinary C that we can hook into, the project can change things an emulator cannot: draw a wider picture with real map content, fix old bugs, or add comfort features inside the game's own menus.

Out of the box most of the comfort and graphics additions are **on** (see the defaults below). Every one of them can be switched off: with all options off, the game plays like the original cartridge. They are set in a new **Options** tab in the game's Start menu (next to *Use* / *Equip*; also on the file select screen).

**Display**
- **Widescreen** Off / 16:10 / 16:9: real map content in the side margins, not stretched. The project draws the picture with its own renderer, and sprites, scrolling and effects are handled for the wider view.
- **Full Height:** shows the map in the band at the bottom of the screen that the original leaves empty while you walk.
- **Filter** (Off, Scanlines, CRT, CRT Pro, CRT Curved), **xBR** (smooths the pixel stairs on edges; mixes with every filter, needs GPU Filters) and **De-Dither** (smooths the checkerboard dither patterns of the original art), **Scaling** (Fit, 4:3, Integer, Fill), borderless **Fullscreen**.
- **RetroArch shaders (Options > Shader):** a bar beside the picture with our filters and any RetroArch slang preset (`.slangp`); the preset's parameters change live and are kept per preset, and a row switches the RetroArch shader on / off. The shaders are **not included** (each has its own licence), get them yourself: download the collection [libretro/slang-shaders](https://github.com/libretro/slang-shaders) (*Code > Download ZIP*) and unpack it into the folder `shaders` of your mods folder (next to the AppImage / the Windows one-file exe: `Project-Friday Mods/shaders`; Windows zip / installer: `Mods/shaders` in the program folder), so that e.g. `shaders/crt` exists. A `.slangp` file is a preset: it chains one or more `.slang` shaders of the collection and may set their parameters. The runtime that runs them, [librashader](https://github.com/SnowflakePowered/librashader) (MPL-2.0), is part of the download.

**Graphics**
- **HUD** Original / Modern: the modern HUD drops the status bar and lays hearts (with the life numbers), the sword charge, gold and the button icons (sword, Quick Items, with the name of the bound button) over the map, so the room fills the whole screen.
- **Shadows** (Off / On / Soft, off by default): a ground shadow under Nigel and airborne objects, which makes jumps easier to judge.
- **Sword Effects** (On by default): while Nigel swings one of the four special swords the arc takes the sword's colour and a few small particles come off it: embers (Magic Sword), frost glitter (Ice Sword), little bolts (Thunder Sword), green light motes (Gaia Sword); also during the swing on the file select screen.
- **Boot Colors** (off by default): Nigel's boots take the colour of the equipped boots (Fireproof, Iron, Healing, Spike), like his sword and armour already do in the original; on the map and on the file select screen.
- **Lighting** (On by default, needs GPU Filters): torches, lava, lit windows and the sword light the rooms, figures and furniture cast shadows that follow their real 3D shape; outdoors a sun casts shadows of houses, trees and Nigel. Runs on the graphics chip; without working GPU filters it stays off. Still tuned room by room: please report odd shadows (a screenshot and the room help a lot).
- **Day / Night** (On by default, with Lighting): the sun moves over the day, shadows get longer in the morning and evening, the light takes the colour of the time of day, windows glow at night.
- **Particles, Enemy Dissolve, Heat Haze, Water Reflections, Cloud Shadows** (On by default, each with its own switch): fireflies, sparks and drops; defeated enemies burst apart; air shimmers above lava; figures are mirrored on water; cloud shadows drift over the land.
- **Map Behind Text** (On by default): dialogue boxes sit over the map instead of a black band.
- **No sprite limit** (always on, no option): every figure of a room is drawn, without the cartridge's limit of 20 sprites per line and its flicker.

**Audio:** separate music and effect volume; speech blips can be switched off.

**Movement**
- **Sprint** (On by default): hold R2 (keyboard Left Shift) and Nigel runs faster on the ground (jumps stay exactly as in the original). Sprint Key: Hold or Toggle.
  While sprinting the room scrolls evenly and stays sharp (the sprint is 1.5 x).
- **D-Pad:** Original or Alternate (the four directions walk along the diagonal axes of the isometric view: Up = up-right, Right = down-right, ...).
- **Native Pace:** busy rooms no longer run in slow motion; the picture waits for the game instead of the game losing frames like on the console.
- **Fast Forward** 2x / 3x / 4x while a button is held, or as a toggle (Fast Forward Key: Hold / Toggle).

**Comfort**
- **Save State / Load State** anywhere, on a button, also in the middle of a scene: the whole game is frozen at that moment. Press the Save State button = save into the current slot; hold Save State or Load State = 4 slots with a small picture each (choose with the D-pad, A = save / load, the game stands still meanwhile). The states are files next to your save file (`landstalker.qs0`, `landstalker.qs0-2` .. per save slot), your four normal save files are not touched.
- **Quick Items:** put consumable items (e.g. EkeEke) on two buttons, shown in the HUD.
- **Quick Equip:** hold a button (R1) and press a direction to open the strip of swords, armour, boots or rings, then pick a piece with left / right, without opening the menu.
- **Achievements:** 16 of your own (story, collections, challenges) with a short message and sound; the list with your progress is in Options > Achievements. Earlier saves count when you load them.
- **Item Info:** a short description of the item under the cursor.
- **Buy Quantity:** buy several of an item in one go in shops.
- **Better Menu:** B in Use / Equip goes back to the menu bar instead of closing the menu.
- **Fix Ride Objects:** Nigel now rides along on an object that stands on a moving platform. In the original he slides off; this is a bug fix.
- **Live Gaia Effect:** the Gaia rocks stay in the world while the screen scrolls.

**Difficulty / Help:** damage taken (25 % to 200 %), enemy HP (50 % to 300 %) and *Friday Hints* (on by default; press Select and Friday flies out of Nigel's bag and tells you where to go next). The hints follow your progress and only mention what Nigel has actually been told: if you listened to an optional character, Friday remembers it (per save file) and gets more precise. In English, German, French, Korean and Japanese.

**World map** (R3 on the controller, M on the keyboard; changeable in Keybindings): an isometric map of every room you have visited, drawn like the game itself. Scroll with the D-pad, zoom with L1 / R1; rooms you have not been to stay grey shapes (no spoilers). The music keeps playing while the map is open.

**Keybindings:** every action can be remapped, for both controller and keyboard, including the keyboard directions; one row switches the keyboard to W A S D.

**Language / Region** (own options page):
- **Language:** English, **Deutsch** (all dialogue, with the names of the original German release), **English (JP)** (every line rewritten in the tone of the Japanese original: its jokes, characters' voices and the scenes the Western release toned down), **Francais**, **Español**, **Italiano**, **Russian**, **Ukrainian** and **Korean** (all translated in the Japanese original's tone), and **Japanese**: the original Japanese text, only with your own Japanese ROM in the same folder as your ROM (see [Download and start](#download-and-start)). The translations are written with Claude (see below) and not all have been read by native speakers yet; corrections are very welcome.
- **Mod Workshop (Options > Mods):** change any text of your language, the character names and the music, right in the game (controller, keyboard or mouse). Your texts apply at once with START; your own songs (`.ogg` / `.mp3` in the Mods folder) replace the game's music, matched to its loudness. Import texts from others, export your own, switch your mods off and on. Please send us your corrections in a GitHub issue so every player gets them. Step by step: [MOD_WORKSHOP.md](MOD_WORKSHOP.md).
- **Names:** localized or the Japanese original names (Ryle instead of Nigel, ...). **Items:** the four items that are different things in the Japanese original (also needs the Japanese ROM).
- **Bath Scene** (on by default): restores the scene in Kayla's room at Mercator castle that the Western releases block with a maid on the door (the Japanese release lets you in; the scene itself is in every version's data).
- **Ending** (Original by default): *Original* is the story of the Japanese and German releases (the treasure sinks into the depths, no gold is added); *Alternate* is the English release ("We're rich!", the gold counter rises).

**Defaults for a new install:** 16:9, Full Height, CRT Pro filter, Lighting with Day / Night and all its effects, Sword Effects, Map Behind Text, Sprint, Native Pace, Quick Items, Quick Equip, Buy Quantity, Better Menu, Fix Ride Objects, Live Gaia Effect, Friday Hints and Bath Scene are **on**. **Off** (the original behaviour) until you switch them on: Modern HUD (HUD: Original), Shadows, Boot Colors, Fast Forward, Quick Save and Item Info. Change anything you like in Options.

## Vision and what comes next

The goal is the **definitive way to play Landstalker on PC and Steam Deck**: the original game at its core, with modern comfort and graphics switched on out of the box, and the original look and feel always one menu away. Planned or being looked at (no promises, this is a hobby project):

- **More comfort features and fixes**, driven by player feedback. Suggestions are welcome in [Discussions](https://github.com/cmdrlucid/Project-Friday/discussions) / Issues.
- **Seamless room transitions** (prototype exists, paused) and **HD texture packs** for the 2D picture (tools exist, paused until there are textures).
- **A 3D remake** ([`remake/`](remake/README.md), early stage): the recompiled game stays the logic core, and a new front end draws the world as hand-made 3D models in a "toy diorama" style, with the sprites kept. Assets are made and approved one at a time.
- **Modding:** the in-game Mod Workshop does texts, names and music today; thousands of functions, variables and tables are named and documented ([`landstalker/docs/`](landstalker/docs/INDEX.md)) as groundwork for more (items, scripts, importing fan translation patches).
- **Windows** is built and tested automatically but is still experimental. Reports from real PCs help a lot.

## Compatible ROMs

Two ROMs are supported, both as a raw 2 MB dump (`.md`, `.bin` or `.gen`, 2,097,152 bytes) of *Landstalker: The Treasures of King Nole* for the Mega Drive / Genesis:

| Version | SHA-1 |
|---|---|
| **US** | `24345e29427b000b90df778965dd8834300a9dde` |
| **Europe** | `9fbadc86319936855831ecd096d82d716b304215` |

The European version is the US game with 50 Hz timing constants; the game still runs at the speed of the US version. European support is new and has had less play testing than the US version.

The launcher checks size and SHA-1 at every start and refuses any other file with a message. Not supported: other dumps or patched / translated ROMs, `.smd` (interleaved) dumps and ROMs inside zip files (convert / unpack them first).

- Project: [`landstalker/`](landstalker/README.md) (build instructions, tools, documentation)
- Entry point for the documentation: [`landstalker/docs/HANDOFF.md`](landstalker/docs/HANDOFF.md), then `LESSONS.md` and `INDEX.md`
- Workflow: work happens on `dev`; `main` is the last state verified on a Steam Deck
- Formerly called *ProjectL* (the repository and the project were renamed to Project-Friday; GitHub redirects the old address)

## Credits and what is used from whom

This project stands on the work of others. Thank you!

| Project / people | What we use it for |
|---|---|
| **Landstalker** (Climax Entertainment / Sega, 1992) | The game itself. We own none of it; you need your own legal ROM. |
| [**genrecomp**](https://github.com/sp00nznet/genrecomp) by sp00nznet (MIT) | The recompiler: turns the 68000 code of the ROM into C on your machine, plus the runtime around it. `build.sh` downloads it and applies our patches (`landstalker/tools/patch_*.py`); the patched copy is not part of this repo. |
| [**Genesis Plus GX**](https://github.com/ekeeke/Genesis-Plus-GX) by Eke-Eke, Charles MacDonald and others (own non-commercial licence; contains the 68000 core Musashi by Karl Stenerud, also free for non-commercial use only, and code of the MAME team) | Emulation of the Mega Drive chips (video, sound, I/O) inside genrecomp. We patch it (widescreen, filters, sound mixing, timing). **Because of its licence, builds of this project must stay non-commercial.** |
| [**lordmir/landstalker_disasm**](https://github.com/lordmir/landstalker_disasm) | Human-made disassembly: its labels give code / data boundaries and thousands of names (`landstalker/docs/symbols.json`, tier `auto-seq`). Used locally, not copied into the repo. |
| [**lordmir/landstalker_editor**](https://github.com/lordmir/landstalker_editor) | Documentation of data formats (maps, entities, text) as a reference when checking the loaded data. |
| [**Dinopony/landstalker-lib**](https://github.com/Dinopony/landstalker-lib) | Room names, entity types, items, story flags and ROM table offsets (`docs/ROOMS.md`, `ENTITIES.md`, `ITEMS.md`, `FLAGS.md`, imported by `tools/import_rooms.py`, `tools/import_lib_constants.py`). |
| [**opojp**](https://github.com/opojp) (MIT, used with his permission) | The world map: the isometric map drawing code and the hand-placed room layout (`landstalker/tools/worldmap/`). |
| [**paul-met**](https://github.com/paul-met) | Help with the Russian translation (texts revised by a native speaker). |
| [**SDL2**](https://www.libsdl.org/) (zlib licence) | Window, graphics output, audio and controller input. |
| [**Galmuri**](https://github.com/quiple/galmuri) by Lee Minseo (SIL Open Font License) | The letters of the Mod Workshop in every language. |
| **Tremor** (BSD) and **minimp3** (CC0), both inside Genesis Plus GX | Playing your own songs (`.ogg` / `.mp3`). |
| [**Zig**](https://ziglang.org/) (MIT) | The C compiler that builds the game on your machine from your ROM (bundled in the release packages; `zig cc`, also cross-builds the Windows package). |
| [**Python**](https://www.python.org/) (PSF licence) | Runs the launcher and the patch tools; the Windows package bundles the embeddable distribution. |
| [**Capstone**](https://www.capstone-engine.org/) (BSD 3-clause) | 68000 disassembly in our analysis tools (`tools/disasm.py` and others). |

Details and licence notes: [`landstalker/README.md`](landstalker/README.md). If you think someone is missing here, please open an issue.

## License

The files of this repository (patches, tools, launcher, documentation) are under the [MIT License](LICENSE).
**A built game is non-commercial only:** it contains Genesis Plus GX and Musashi, which are free for non-commercial use only
(see the table above). Landstalker itself belongs to Sega / Climax Entertainment; this repository contains no ROM, no game data
and no code generated from the ROM. The game code is generated locally on your machine from your own ROM when you build and is never committed.

## How AI is used in this project

This project is built with **Claude** (Claude Code, an AI assistant by Anthropic). To be fully transparent:

- **All code is written by Claude:** the recompilation patches, tools, launcher, packaging scripts, test aids and the documentation (including this README). Many commits carry a `Co-Authored-By: Claude` line.
- **CmdrLucid provides the ideas and does the testing:** what should be built, feature wishes, decisions (for example the release approach and the licence), and playing the game on a real Steam Deck to judge look, sound and feel. Claude can only run the game without a screen, so everything that has to be seen or heard is confirmed by CmdrLucid (the documentation says which checks are still open).
- **Limits:** Claude makes mistakes. Results are checked with automated comparisons (RAM dumps against the reference emulator core, replays) and by playing, but the code has not been audited by a human programmer. Please report bugs as issues.

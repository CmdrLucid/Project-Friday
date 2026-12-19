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

- The ROM's 68000 code is translated to C and compiled into a native program on your machine.
- Own renderer, timing, video data path, start-up, both sound chips, mixer and Z80 sound driver.
- Genesis Plus GX is only the frame and the base of the FM core (its renderer is just a test picture).
- So it can do what an emulator can't: wider picture with real map content, bug fixes, comfort features in the game's own menus.
- Everything is set in the **Options** tab of the Start menu (next to *Use* / *Equip*; also on the file select screen) and can be switched off; all off = plays like the cartridge.

**Display**
- **Widescreen** Off / 16:10 / 16:9 - real map content in the side margins, not stretched (16:9 default)
- **Full Height** - map also fills the empty band at the bottom (on)
- **Filter** Off / Scanlines / CRT / CRT Pro / CRT Curved (CRT Pro default), **xBR** (smooths pixel stairs, needs GPU Filters), **De-Dither**, **Scaling** (Fit, 4:3, Integer, Fill), borderless **Fullscreen**
- **RetroArch shaders** (Options > Shader) - any `.slangp` preset, live parameters
  - Shaders not included: unpack [libretro/slang-shaders](https://github.com/libretro/slang-shaders) into `Project-Friday Mods/shaders` (Windows zip: `Mods/shaders`); runtime [librashader](https://github.com/SnowflakePowered/librashader) (MPL-2.0) is included

**Graphics**
- **HUD** Original / Modern - Modern puts hearts, gold and buttons over the map (Original)
- **Shadows** Off / On / Soft - ground shadow under Nigel and airborne objects (off)
- **Sword Effects** - coloured arcs and particles for the special swords (on)
- **Boot Colors** - boots take the colour of the equipped boots (off)
- **Lighting** - torches, lava, windows, sun; real 3D shadows; needs GPU Filters (on)
- **Day / Night** - moving sun, time-of-day colour, windows glow at night (on, with Lighting)
- **Particles, Enemy Dissolve, Heat Haze, Water Reflections, Cloud Shadows** - one switch each (on)
- **Map Behind Text** - dialogue boxes over the map, no black band (on)
- **No sprite limit** - no 20-sprites-per-line limit or flicker (always on)

**Audio:** separate music / effect volume; speech blips can be switched off.

**Movement**
- **Sprint** - hold R2 (keyboard Left Shift) to run 1.5 x faster; jumps unchanged; Sprint Key Hold / Toggle (on)
- **D-Pad** Original / Alternate - Alternate walks along the isometric diagonals
- **Native Pace** - busy rooms no longer run in slow motion (on)
- **Fast Forward** 2x / 3x / 4x - held or toggled (off)

**Comfort**
- **Save / Load State** - anywhere, 4 slots with picture; normal saves untouched (off)
- **Quick Items** - consumables on two buttons, shown in the HUD (on)
- **Quick Equip** - R1 + direction swaps equipment without the menu (on)
- **Achievements** - 16 of your own, list in Options > Achievements; earlier saves count
- **Item Info** - short description under the cursor (off)
- **Buy Quantity** - several items per purchase (on)
- **Better Menu** - B in Use / Equip returns to the menu bar (on)
- **Fix Ride Objects** - Nigel rides objects on moving platforms (original bug) (on)
- **Live Gaia Effect** - Gaia rocks stay in the world while scrolling (on)

**Difficulty / Help**
- Damage taken 25 % to 200 %, enemy HP 50 % to 300 %
- **Friday Hints** - Select: Friday says where to go next, no spoilers (on)

**World map** (R3 / M) - isometric map of visited rooms, unvisited ones grey.

**Keybindings:** every action remappable (controller + keyboard, incl. directions); one row switches to W A S D.

**Language / Region**
- **Language** - English, **Deutsch** (original German names), **English (JP)** (Japanese-original tone), Francais, Español, Italiano, Russian, Ukrainian, Korean, **Japanese** (needs the Japanese ROM, see [Download and start](#download-and-start)); translations made with Claude, corrections welcome
- **Mod Workshop** (Options > Mods) - own texts, names and music (`.ogg` / `.mp3`) in-game; [MOD_WORKSHOP.md](MOD_WORKSHOP.md)
- **Names** - localized or Japanese originals (Ryle for Nigel, ...)
- **Items** - the four items that differ in the Japanese original (needs the Japanese ROM)
- **Bath Scene** - restores Kayla's room scene at Mercator castle (on)
- **Ending** - *Original* (Japanese / German: treasure sinks) or *Alternate* (English: "We're rich!") (Original)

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

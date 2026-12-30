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

[Releases page](https://github.com/cmdrlucid/Project-Friday/releases):

- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` - make executable, start, pick your ROM; first start builds the game (a few minutes). Deck: *Steam > Add a Non-Steam Game* in Desktop mode.
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (no admin rights; unsigned: *More info > Run anyway*) or `Project-Friday-windows-x64.zip` (extract all, start `Project-Friday.exe`).
- Needs a supported US or European ROM, see [Compatible ROMs](#compatible-roms).
- **Optional Japanese ROM** (same folder as your ROM, any name): unlocks the *Japanese* language and *Items: Japanese*; only a text / picture source, you still play with the US / EU ROM.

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
- **Language** - English, **Deutsch** (original German names), **English (JP)** (Japanese-original tone), Francais, Español, Italiano, Português (Brazilian), Russian, Ukrainian, Korean, **Japanese** (needs the Japanese ROM, see [Download and start](#download-and-start)); translations made with Claude, corrections welcome
- **Mod Workshop** (Options > Mods) - own texts, names and music (`.ogg` / `.mp3`) in-game; [MOD_WORKSHOP.md](MOD_WORKSHOP.md)
- **Names** - localized or Japanese originals (Ryle for Nigel, ...)
- **Items** - the four items that differ in the Japanese original (needs the Japanese ROM)
- **Bath Scene** - restores Kayla's room scene at Mercator castle (on)
- **Ending** - *Original* (Japanese / German: treasure sinks) or *Alternate* (English: "We're rich!") (Original)

## Vision and what comes next

Goal: the definitive way to play Landstalker on PC and Steam Deck - modern by default, the original one menu away. Planned (hobby project, no promises):

- More comfort features and fixes from player feedback ([Discussions](https://github.com/cmdrlucid/Project-Friday/discussions) / Issues)
- Seamless room transitions and HD texture packs (paused)
- A 3D remake in a "toy diorama" style, sprites kept ([`remake/`](remake/README.md), early)
- More modding, built on thousands of documented names ([`landstalker/docs/`](landstalker/docs/INDEX.md))
- Windows: experimental, reports from real PCs welcome

## Compatible ROMs

*Landstalker: The Treasures of King Nole* (Mega Drive / Genesis), raw 2 MB dump (`.md` / `.bin` / `.gen`, 2,097,152 bytes):

| Version | SHA-1 |
|---|---|
| **US** | `24345e29427b000b90df778965dd8834300a9dde` |
| **Europe** | `9fbadc86319936855831ecd096d82d716b304215` |

- Europe = US game with 50 Hz constants, runs at US speed; less play-tested.
- Checked at every start. Not supported: other / patched / translated dumps, `.smd`, zipped ROMs.

## For developers

- Project, build, tools: [`landstalker/`](landstalker/README.md); docs start at [`landstalker/docs/HANDOFF.md`](landstalker/docs/HANDOFF.md)
- Work happens on `dev`; `main` = last state verified on a Steam Deck
- Formerly *ProjectL* (old address redirects)

## Credits

| Who | Used for |
|---|---|
| **Landstalker** (Climax Entertainment / Sega, 1992) | The game; not ours, bring your own ROM |
| [**genrecomp**](https://github.com/sp00nznet/genrecomp) by sp00nznet (MIT) | The recompiler + runtime; downloaded and patched by `build.sh`, not in this repo |
| [**Genesis Plus GX**](https://github.com/ekeeke/Genesis-Plus-GX) by Eke-Eke, Charles MacDonald et al. (non-commercial licence; includes Musashi by Karl Stenerud, non-commercial, and MAME code) | Mega Drive chip emulation inside genrecomp, patched by us. **Builds must stay non-commercial.** |
| [**lordmir/landstalker_disasm**](https://github.com/lordmir/landstalker_disasm) | Labels / names (`symbols.json`, tier `auto-seq`); used locally, not copied |
| [**lordmir/landstalker_editor**](https://github.com/lordmir/landstalker_editor) | Data format reference |
| [**Dinopony/landstalker-lib**](https://github.com/Dinopony/landstalker-lib) | Room, entity, item, flag names + ROM tables (`docs/ROOMS.md` etc.) |
| [**opojp**](https://github.com/opojp) (MIT, with permission) | World map drawing code + room layout (`tools/worldmap/`) |
| [**paul-met**](https://github.com/paul-met) | Russian translation review |
| [**SDL2**](https://www.libsdl.org/) (zlib) | Window, graphics, audio, controllers |
| [**Galmuri**](https://github.com/quiple/galmuri) by Lee Minseo (OFL) | Mod Workshop font |
| **Tremor** (BSD), **minimp3** (CC0), in Genesis Plus GX | Own songs (`.ogg` / `.mp3`) |
| [**Zig**](https://ziglang.org/) (MIT) | C compiler that builds the game on your machine (bundled) |
| [**Python**](https://www.python.org/) (PSF) | Launcher + patch tools (bundled on Windows) |
| [**Capstone**](https://www.capstone-engine.org/) (BSD-3) | 68000 disassembly in our tools |

Licence details: [`landstalker/README.md`](landstalker/README.md). Someone missing? Please open an issue.

## License

- Repository files (patches, tools, launcher, docs): [MIT](LICENSE)
- **A built game is non-commercial only** (contains Genesis Plus GX and Musashi)
- No ROM, game data or ROM-generated code in this repo; the game code is generated on your machine from your ROM
- Landstalker belongs to Sega / Climax Entertainment

## How AI is used

- **All code and docs are written by Claude** (Claude Code by Anthropic); commits carry `Co-Authored-By: Claude`
- **CmdrLucid:** ideas, decisions, and testing on a real Steam Deck (look, sound, feel)
- **Limits:** Claude makes mistakes; checked by automated comparisons (RAM dumps, replays) and playing, not audited by a human programmer. Please report bugs.

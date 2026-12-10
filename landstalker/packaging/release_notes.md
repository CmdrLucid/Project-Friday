**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

### Project-Friday 2.0
Landstalker, translated from the cartridge's 68000 code into a native program that is built on your machine from your own ROM. What 2.0 brings together:
- **Own renderer:** widescreen with real map content, full height, CRT / scanline filters, xBR, de-dither, no sprite limit and no flicker
- **Lighting:** torches, lava, windows and the sword light the rooms; figures, houses and trees cast shadows from their real 3D shape; day and night outdoors; particles, water reflections, heat haze, cloud shadows
- **Comfort:** modern HUD, save states with pictures, quick items, sprint, fast forward, native pace (no slow motion in busy rooms), dialogue over the map
- **Languages:** English, German, French, Spanish, Italian, Russian, Ukrainian, Korean, and Japanese from your own Japanese ROM
- **Mod Workshop:** own music and sound effects, own texts and names, export / import of mods
- **Steam Deck / Linux and Windows;** every addition can be switched off: with all options off the game plays like the original cartridge

### New since v2.0.0
- **Achievements:** 16 of your own (story milestones, collections, challenges), a short message with sound when one unlocks (never over a text box), and a list with your progress (Options > Achievements). Earlier saves count: what you have reached unlocks when you load it. Switch the messages or the sound off in Options > Comfort
- **Two endings:** Options > Language / Region > Ending. *Original* (default) is the story of the Japanese and German versions: the treasure sinks into the depths and no gold is added. *Alternate* is the English release ("We're rich!", the gold counter rises). Translated into every language of the game
- **RetroArch shaders (slang):** the new bar Options > Shader holds our filters and any RetroArch slang preset, with its parameters changed live and kept per preset, plus a quick On / Off. The shaders are not included, get them yourself:
  1. download the slang shader collection: https://github.com/libretro/slang-shaders (*Code > Download ZIP*)
  2. unpack it into a folder named `shaders` inside your mods folder: next to the AppImage or the Windows one-file exe that is `Project-Friday Mods/shaders`, for the Windows zip / installer `Mods/shaders` in the program folder (the folder `crt` must end up as `.../shaders/crt`)
  3. in the game: Options > Shader, pick the folder and the preset
  A `.slangp` file is a preset: it chains one or more `.slang` shaders of the collection and may set their parameters; you pick presets, the collection brings the shaders they use. The runtime that runs them, librashader (MPL-2.0), is part of the download
- **Buttons:** the Mod Workshop and the Shader bar confirm and go back with the same buttons as the game (your own key bindings too); prompts show your real buttons and keys; Escape no longer quits the game from the save state picker; Options > Keybindings says when Quick 2 takes the pad button of Action 2 (Quick Items on)
- **Mod Workshop:** the lines of the Original ending and of the Japanese items can be changed too; Music / Sound effects pages: confirm opens the list, the second button listens, the third goes back to the original; the workshop opens on the Mods page
- Your settings, save files and mods keep working

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11, one file** `Project-Friday-windows-x64.exe`: put it into a folder of its own and start it (rename it if you like). It is everything in one: the first start unpacks the program files once (to `%LOCALAPPDATA%\Project-Friday\app`; made again if you delete them), then builds the game from your ROM like before; later starts go straight into the game. A new version: just start the new exe. Your mods go into the folder `Project-Friday Mods` next to the exe. Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Please tell me if it works for you: if it does, it replaces the installer below.
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows one-file exe `{OSHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

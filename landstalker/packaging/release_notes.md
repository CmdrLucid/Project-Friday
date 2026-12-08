**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

### Project-Friday 2.0
Landstalker, translated from the cartridge's 68000 code into a native program that is built on your machine from your own ROM. What 2.0 brings together:
- **Own renderer:** widescreen with real map content, full height, CRT / scanline filters, xBR, de-dither, no sprite limit and no flicker
- **Lighting:** torches, lava, windows and the sword light the rooms; figures, houses and trees cast shadows from their real 3D shape; day and night outdoors; particles, water reflections, heat haze, cloud shadows
- **Comfort:** modern HUD, save states with pictures, quick items, sprint, fast forward, native pace (no slow motion in busy rooms), dialogue over the map
- **Languages:** English, German, French, Spanish, Italian, Russian, Ukrainian, Korean, and Japanese from your own Japanese ROM
- **Mod Workshop:** own music and sound effects, own texts and names, export / import of mods
- **Steam Deck / Linux and Windows;** every addition can be switched off: with all options off the game plays like the original cartridge

### New since v1.13.1
- Lighting fixes in many rooms (hard light edges at rocks, stairs and cliffs, phantom bushes on paths, a light shaft in a cave)
- Sprint: the endless stairs before Nole loop correctly again (sprinting could skip the loop and end in a black room)
- Mod Workshop: the Music page no longer draws messages over the folder lines; on the Music and Sound effects pages X picks the song / sound and B listens
- Your settings, save files and mods keep working

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11, one file** `Project-Friday-windows-x64.exe`: put it into a folder of its own and start it (rename it if you like). It is everything in one: the first start unpacks the program files once (to `%LOCALAPPDATA%\Project-Friday\app`; made again if you delete them), then builds the game from your ROM like before; later starts go straight into the game. A new version: just start the new exe. Your mods go into the folder `Project-Friday Mods` next to the exe. Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Please tell me if it works for you: if it does, it replaces the installer below.
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows one-file exe `{OSHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

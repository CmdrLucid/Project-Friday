**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

This is a fun one. We have a much better map now, thanks to **opojp**. And I have integrated the modding into the game: the first things you can do are your own texts and your own music. You find it under **Options > Mods**.

Many thanks to **opojp** for the world map, and to **paul-met** for his help with the Russian translation.

### New since v1.10.0
- **Mod Workshop in the game (Options > Mods):** change texts, names and music with controller, keyboard or mouse; START applies your texts at once. Import / export of texts. Guide: [MOD_WORKSHOP.md](https://github.com/cmdrlucid/Project-Friday/blob/main/MOD_WORKSHOP.md)
- **Own music:** `.ogg` / `.mp3` in `Mods/music`, one song per piece, loudness matched automatically
- **Mods on / off:** switch your own music or texts off without losing them (Mods page)
- **World map:** isometric map of the rooms you visited; the music keeps playing
- **Save states:** 4 slots per save file with a picker
- **xBR smoothing** (Options > Display, GitHub #31), mixes with every filter
- **RecompLauncher support** (GitHub #29)
- Russian texts revised (GitHub #18); item texts no longer play the speaker's voice (GitHub #28)
- Less crackle on room changes
- Lighting: more real 3D shapes, lake water levels, fewer light edges
- Windows: laptops with two graphics cards use the fast one
- Your settings, save files and mods keep working

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

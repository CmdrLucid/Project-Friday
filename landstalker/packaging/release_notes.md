**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

A small fix update. Thanks again to **paul-met** for testing the own music (GitHub #30).

### New since v1.12.0
- **Own music:** songs on the title, piano and ending pieces now play once, like the originals (the other pieces loop as before). Give a song a loop point (OGG `LOOPSTART` / `LOOPLENGTH`) if you want it to loop anyway.
- **Own music:** loading a save state switches to the song of the room the state was saved in (or the original music if that room has no song of yours)
- **Signposts:** the four direction signs show each destination on its own line (English (JP), German, French, Spanish, Italian, Ukrainian)
- **Capital letters with accents or umlauts** (Ä Ö Ü, É È À ...) have a small gap above the letter, so the mark is easy to see
- Your settings, save files and mods keep working

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11, NEW: one file** `Project-Friday-windows-x64.exe`: put it into a folder of its own and start it (rename it if you like). It is everything in one: the first start unpacks the program files once (to `%LOCALAPPDATA%\Project-Friday\app`; made again if you delete them), then builds the game from your ROM like before; later starts go straight into the game. A new version: just start the new exe. Your mods go into the folder `Project-Friday Mods` next to the exe. Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Please tell me if it works for you: if it does, it replaces the installer below.
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows one-file exe `{OSHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

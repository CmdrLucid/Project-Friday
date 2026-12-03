**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

A small update for the Mod Workshop. Thanks to **paul-met** for the report and the ideas (GitHub #30).

### New since v1.11.0
- **Listen to the original music in the Mod Workshop:** on a piece set to *Original*, **X** plays the game's own piece, so you can compare it with your song. When it stops, the game's music goes on where it was.
- **Music folder easier to find:** the Music page shows the full path of the music folder and opens it in your file manager (SELECT / F4 / a click on the path). The game creates the `Mods` folders (`lang`, `music`, `import`, `export`) at every start; folders and files you already have stay as they are.
- **Mod Workshop buttons follow your controls:** the pad buttons of the workshop follow the game's button settings, and the footer shows the real buttons
- **Save state picker:** the middle box (SAVE STATE / LOAD STATE) has a background now, easier to read
- **Fix:** after loading certain save states some sound effects (jump, menu cursor) stayed silent; such states now play normally again
- Lighting: the waterfall cave no longer shows a hard edge in the waterfall or dark patches on the water
- Your settings, save files and mods keep working

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

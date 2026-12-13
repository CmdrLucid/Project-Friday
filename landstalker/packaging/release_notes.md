**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

### New since v2.2.0 (small fix release)
- **Room editor:** typing a room or folder name no longer blocks the pad: START (test room), SELECT (show all), the tool wheel and a click / tap anywhere else end the typing and keep the text.
- **Own rooms:** figures at the top edge of the screen keep their whole shadow.
- Room editor and texture mods stay **early work in progress** (see v2.2.0 for what they do).
- Your settings, save files and mods keep working

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11, one file** `Project-Friday-windows-x64.exe`: put it into a folder of its own and start it (rename it if you like). It is everything in one: the first start unpacks the program files once (to `%LOCALAPPDATA%\Project-Friday\app`; made again if you delete them), then builds the game from your ROM like before; later starts go straight into the game. A new version: just start the new exe. Your mods go into the folder `Project-Friday Mods` next to the exe. Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Please tell me if it works for you: if it does, it replaces the installer below.
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows one-file exe `{OSHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

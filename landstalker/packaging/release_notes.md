**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

### New since v2.2.1
**Room editor** (what you can now build)
- **Fights:** enemies that really attack, alone or in waves, with "room cleared" gates and chest rewards.
- **Chests:** any item, gold, life stock or nothing, also appearing once the room is cleared.
- **Triggers and switches:** floor switches and trigger areas that start fights, switch things or show text.
- **Key doors:** locked exits that open with the game's keys.
- **Moving platforms, pits and falling:** platforms with paths, holes you fall through, rooms above and below.
- **Room mood:** music per room, indoor or outdoor, light shafts.
- **Many more objects:** furniture, dungeon and outdoor pieces, crates and vases to lift, a working church.
- **Test your room:** start a test game from the file select, with your own Nigel (hearts, gear, gold, items).
- **Tidier editor:** clearer menus, warnings, and all texts in every language.

**Own rooms in the game**
- Fights run smoothly even with dozens of enemies: no black frames or flickering figures.
- Platforms, shadows and drawing order look right around Nigel and placed figures.
- Safe landing after falls, and Gola no longer freezes the game.
- The round jump shadow no longer shows on pillars or walls standing in front of it.

**Game / options**
- File select has an **Editor** entry; Start menu has "To File Select" above "Quit Game".
- The Modern HUD shows the key count in own rooms.
- Gaia rocks no longer go missing when many enemies are on screen.

- Room editor and texture mods stay **early work in progress**.
- Your settings, save files and mods keep working

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11, one file** `Project-Friday-windows-x64.exe`: put it into a folder of its own and start it (rename it if you like). It is everything in one: the first start unpacks the program files once (to `%LOCALAPPDATA%\Project-Friday\app`; made again if you delete them), then builds the game from your ROM like before; later starts go straight into the game. A new version: just start the new exe. Your mods go into the folder `Project-Friday Mods` next to the exe. Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Please tell me if it works for you: if it does, it replaces the installer below.
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows one-file exe `{OSHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

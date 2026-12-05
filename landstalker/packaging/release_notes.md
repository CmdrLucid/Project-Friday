**Project-Friday {VERSION} - Landstalker (Mega Drive) recompiled for Steam Deck / Linux and Windows.**

Own sound effects, and Windows in ONE file. Thanks to **paul-met** for the ideas and the testing (GitHub #30).

### New since v1.12.1
- **Own sound effects:** Options > Mods > Sound effects lists every effect the game really plays (55, with their original length). Put `.wav`, `.ogg` or `.mp3` files into the `sounds` folder of your mods and pick one per effect; it is matched to the original's loudness. The short jingles that pause the music (chest, level up ...) play once and the music goes on after.
- **Mod Workshop:** the game music is silent while it is open, so you hear previews alone; on a piece or effect set to Original, the listen button plays the game's own sound to compare; moving the selection stops a preview, so one press plays the next one
- **Mod Workshop, sound effects:** listening to a file in the list sounds exactly as loud as it will in the game; a file that cannot be played is shown red
- **Lighting:** the ship and the harbours (Mercator, Verla) have day and night like outside, so a night trip stays night; the ship's figurehead, its bow and the piers have real 3D light shapes; rock walls in several forest rooms light softly instead of as bright boxes at night (sword light); no more round "phantom bush" lights on the grass in one forest room
- **Water reflections:** Nigel is mirrored in the sea when he stands on a pier
- **Quit Game** asks "Sure?" in your language; B takes the question back
- **Windows, new:** the whole program as ONE exe (see Downloads). Your mods and the build folder choice live next to it.
- Your settings, save files and mods keep working

### Downloads
- **Steam Deck / Linux:** `Project-Friday-x86_64.AppImage` (make it executable, start it, pick your ROM). The first start of a new version builds the game once (a few minutes).
- **Windows 10 / 11, NEW: one file** `Project-Friday-windows-x64.exe`: put it into a folder of its own and start it (rename it if you like). It is everything in one: the first start unpacks the program files once (to `%LOCALAPPDATA%\Project-Friday\app`; made again if you delete them), then builds the game from your ROM like before; later starts go straight into the game. A new version: just start the new exe. Your mods go into the folder `Project-Friday Mods` next to the exe. Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Please tell me if it works for you: if it does, it replaces the installer below.
- **Windows 10 / 11 (experimental):** `Project-Friday-Setup.exe` (installer: pick a folder, start Project-Friday from the Start menu; uninstall in Settings > Apps). Windows may warn that the file is unknown (it is not signed): *More info > Run anyway*. Or the same files as `Project-Friday-windows-x64.zip` (extract the whole zip, start `Project-Friday.exe`). If the picture looks wrong, switch Lighting off in Options > Graphics and please let me know.

SHA-256 (to check your download, no extra file needed): AppImage `{SHA256}`, Windows one-file exe `{OSHA256}`, Windows installer `{ISHA256}`, Windows zip `{WSHA256}` (built by GitHub Actions from the tagged source).

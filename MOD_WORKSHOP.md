# Mod Workshop: change texts, names, music, sound effects and animations in the game

Project-Friday is translated with the help of AI, and native speakers can do it better. The **Mod Workshop** is a part of the game. In it you can change any text of your language, the character names and the music, without editing program files. Your changes stay on your computer, updates never overwrite them, and you can send your texts to us so every player gets them.

## 1. Open the Mod Workshop
In the game open **Options > Mods**. You find Options in the tab of the Start menu and in the file select window. The game music is silent while the workshop is open (so you hear the previews alone) and goes on when you close it. Close it with **B** or **Esc**.

You can use a controller, the keyboard or the mouse. The controller buttons are the same as in the game's menus: in this guide **A** means the button that confirms there, **B** the one that goes back and **X** the game's third button. On the Steam Deck with the default buttons that is **B** (confirm), **A** (back) and **X**; the bar at the bottom of the workshop always shows the real buttons. The workshop has its own pointer: click tabs, rows and keys, double click to edit, use the wheel to scroll. **L1 / R1** or **Tab** switch between the pages: **Music, Texts, Names, Mods**.

## 2. Find the Mods folder
Start the game once. It creates its Mods folder:

| You play with | Mods folder |
|---|---|
| Steam Deck / Linux (AppImage) | `Project-Friday Mods`, in the same folder as the AppImage file |
| Windows installer | `Mods` in the folder you installed to (by default `%LOCALAPPDATA%\Programs\Project-Friday\Mods`) |
| Windows zip | `Mods` inside the extracted Project-Friday folder (next to `Project-Friday.exe`, **not** next to `landstalker.exe`, which lies in the build folder) |

Inside are the folders `lang` (your changed texts), `music` (your songs), `sounds` (your sound effects), `import` and `export`. The Mods page of the workshop shows the folder too.

## 3. Texts
The Texts page lists every text of a language: the **Original** (from your own ROM), the current translation and your text.
- **X** = filter (All / Changed / Not translated / Refused). **Select** = change the language. **R3**, **F3** or **Ctrl+F** = search.
- **A**, **Enter** or a double click = edit the text with the keyboard. **Shift+Enter** = new line. **Ctrl+V** = paste, **Ctrl+Z** = undo, **Esc** = cancel. **Enter** saves at once into `Mods/lang/<code>.json`.
- **Y** or **Del** = switch your text off (the current translation is used again).
- Codes in brackets, like `(Item)`, are shown in gold. They must stay as in the original, otherwise the text is not saved.
- A preview shows how your text breaks in the game's text box.
- **START**, **F5** or **Ctrl+S** = **Apply**. The language is rebuilt in about 2 seconds and is active at once. You do not need to restart the game.
- A text the game refuses is marked red with the reason.

**Japanese:** you need your Japanese ROM next to your ROM. You can change the dialogue texts, the map area names and Friday's hints with the letters the Japanese game font has (kana, the kanji of the original, digits; no Latin letters), and the menu words with kana and Latin letters only (no kanji: the menus use a small kana font). On the Names page you can change the Japanese names too (the same letters, at most 12).

## 4. Names
The Names page has the main characters and the other names. The main characters are used only with **Options > Language > Names = Localized**, at most 12 letters. A preview line shows the name in a text. A name with letters your language's font does not have is refused.

## 5. Music
Put your `.ogg`, `.mp3` or `.wav` files into `Mods/music` (the game makes the folder at its start). The Music page shows the full path of that folder; **SELECT** (Back / View button), **F4** or a click on the path opens it in your file manager. On the Music page, for each piece:
- **A** (or a click on the song field) opens the list of your songs and *Original*. Up / down (or the wheel) to choose, **A** or a click to take it, **B** closes the list. **Y** = Original again.
- **X** (or Space) = listen to the song alone, also in the open list; the game is silent meanwhile. X again, another page or closing the workshop stops it.
- On a piece set to *Original* (or on *Original* in the open list), **X** plays the game's own piece, so you can compare. When it stops, the game's music goes on where it was.
- **Left / right** = volume. 100 % is as loud as the original music. Every song is matched to the loudness of the original automatically.
- It applies at once and is saved in `Mods/music/music.json`.

The short pieces (chest, inn, fanfares and so on) are on the Sound effects page. An OGG file can carry the tags `LOOPSTART` and `LOOPLENGTH` to set the loop. Never share music you have no rights to.

## 5b. Sound effects
Put your `.wav`, `.ogg` or `.mp3` files into `Mods/sounds` (mono or stereo; at most 10 seconds are used). The Sound effects page lists every sound of the game with the **length of the original** and whether the music **pauses** or **goes on** while it plays. The controls are the same as on the Music page (**A** choose a file, **Y** Original, **X** listen, **left / right** volume, **SELECT** / **F4** open the folder). A replaced sound shows in green. It applies at once and is saved in `Mods/sounds/sounds.json`.
- **Goes on** (jump, landing, sword, doors, gold ...): your sound plays over the music instead of the original. Make it about as long as the original, so it still fits what happens on screen (the jump, the landing).
- **Pauses** (chest, inn, saved, healed, fanfares, Friday appears): the room music stops for it and comes back when the ORIGINAL piece ends; the game waits exactly as long as before. Make your sound exactly as long as shown: shorter leaves a short silence, longer is cut off when the music comes back.
- Every sound is matched to the loudness of the original automatically; 100 % = as loud as the original.

## 5c. Animations
The Animations page lists the animations you can replace with your own drawing; the first one is **Nigel - Sprint** (shown while Nigel sprints). Put your sheet into `Mods/animations` as `nigel_sprint.png`: **2 rows of 8 frames, each frame 32 x 48 pixels** (256 x 96 in all), row 1 = Nigel seen from the front, row 2 = from the back (the game mirrors them for the other two directions), background **magenta (255, 0, 255)**. Paint with Nigel's colours, best as a palette PNG: colour number 1..15 = the same colour number of Nigel's palette, so armour, sword and boots still change colour in the game. The page shows your sheet and Nigel running with it; **A** switches it on / off at once, **SELECT** / **F4** opens the folder. A new or changed file counts after the next start of the game.

## 6. Mods page: your mods, import, export
- **Your mods** shows two switches: **Music** (also your sound effects) and **Texts and names**. Press **A** (or click) to switch them **on / off**. Off means the original music, or the normal translation, everywhere; your files stay and come back when you switch on again. Music switches at once; texts take a few seconds (every language with own texts is built again). The switches are kept after a restart.
- **Import:** put a `.zip` from someone's export, or a `<language>.json`, into `Mods/import`. Select it and press **A**. If your own texts would change, the game asks first: **A** replace, **X** keep mine (only new texts are taken), **B** cancel. Imported files move to `Mods/import/imported`.
- **Export (X):** puts your own texts (no songs) into one zip in `Mods/export`. You can pass it on. No game data is inside.

## 7. Send us your corrections
Please open a [GitHub issue](https://github.com/cmdrlucid/Project-Friday/issues) and attach the zip from the export (or `lang/<language>.json`). We put your corrections into the game, so every player gets them with the next version.

## 8. The old HTML page
Files made with the old page `Mod Workshop.html` work as they are (same files, same folder `lang`). If a file you downloaded with the page never reached `Mods/lang`, put it into `Mods/import` and import it. Texts that were only drafts in the browser must be saved or downloaded first. The HTML page still exists for now.

To undo a change, switch your text off (Y). To undo all changes of a language, delete its file in `lang`.

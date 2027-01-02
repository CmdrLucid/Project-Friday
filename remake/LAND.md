# The island after a change of an outdoor room (since 2026-12-26)

**Read this before you change an outdoor room, build a new one or wait for a land build.** The island (`<assets>/landscape/insel.*`, made by `tools/landscape.py`) is built from the room files in `remake/rooms/`. It no longer has to be built whole for a test: one command rebuilds only what changed.

## The way, step by step
1. Change the room in `remake/rooms/` (`out<N>.json` = ground, items, exits, people; `room<N>_cells.json` = where he can walk and how high). Never the copy in the asset folder.
2. `python3 remake/tools/rooms.py install` (copies them to where the game reads them; `rooms.py check` = 0 differ).
3. `remake/tools/land.sh auto` : finds the changed rooms by itself, makes the land round them new and sets it into the island. About a minute a room, 3 s if nothing changed. It waits for its turn if another session builds land.
4. Read what it prints (next section), then `remake/tools/room_walk.sh $(python3 remake/tools/room_middle.py N)` : a random walk without a window; all numbers must be 0.
5. Pictures for the user, then commit the ROOM FILES. The island itself goes into git only for a finished area or a release (`tools/pack_rooms.py`).

Helpers and trials work in an asset folder of their own: `land.sh auto FOLDER` (or `LANDSTALKER_REMAKE_ASSETS`). Such a folder = links to everything in the live one, but `rooms` and `landscape` as real copies (`lktest/aussen/neu.sh` does it). Only the lead builds into the live folder.

## Land beyond the map of a room (keys of `out<N>.json`, in cells of that room; only where no room has a cell of its own)
- `"lake": [[x from, x to, y from, y to], ..]` = open water, as deep as the sea or the moat there.
- `"clear": [rooms]` = steps, terraces and rocks keep the edges of their cells, stairs stay stairs. Before: `tools/drawn_tops.py ROM ROOM .. --write` (earth or grass on every top, from the picture of the original).
- `"dense": [rooms]` = woods as thick as drawn, everything else as in an ordinary room.
- **Since 2026-12-31 every room is planted as drawn** (see "Plants as drawn" below); `"planted"` still means the Greenmaze and its extra rules.
- `"planted": [rooms]` = every fir and bush of the room file exactly on its cell, all alike, none of ours added (Greenmaze); two of five firs that stand three cells or more from any way are left out for the frame rate. A missing fir goes into the room file (foot = two steps under the height of its cell); nothing sets bushes of ours there.
- `"dam": [rooms]` in `land_<area>.json` = raised ways of earth get a flat top and a clear edge (461 560 567); make them two cells wide first: `tools/wide_ways.py` (NOT the rooms of the Greenmaze: they are as narrow as drawn since 2026-12-31). `"maze": [rooms]` = every fir of the room stays.
- `"stairs": [rooms]` in `land_<area>.json` = a way that climbs by single cells between a high wall and a drop: its ramp is made from the heights of the way alone. Without it the way tilts and breaks off (468, 465 on the way to Mir's tower: up to 55 units, not passable). After building let the robot walk the cliff way (`way:x,y`); 'no way' = broken.
- **All ways at once:** `tools/way_check.py FOLDER` compares every outdoor room with what the game walks on (robot job `cells` writes `cells_<room>.json`; loop: `lktest/wege/zelle.sh`, 11 min for 123 rooms). SHUT must be 0 (425: five firs, meant so; 567: one cell, the tunnel). Ways mended without a land file of their own area: `rooms/land_ways.json`.
- `"lawn": [[x from, x to, y from, y to, height], ..]` = meadow at that height (in steps of 16 units, as in `ground`). Needed in the gap between two rooms beside water: else the land sinks there and the water puts out a tongue (630, moat of Mercator).

## When which build
| case | command | time (beside other builds) |
|---|---|---|
| room files changed | `land.sh auto` | 40 to 60 s a room |
| something `auto` does NOT see: a model of a house or bridge got another shape, `land_<area>.json` (coast, gated, narrow ..), `landscape.py` itself | `land.sh 468,630` (the rooms it touches) | the same |
| a new room at the edge, the map gets larger (the tool says 'the map has another size now') | `land.sh whole` | 13 to 20 min |
| a rule of `landscape.py` that is meant for the whole land; before every release | `land.sh whole` | 13 to 20 min |
| a new area that is not joined yet | `LAND_TRIAL=N,N landscape.py trial` in a folder of your own (AREAS.md) | 1 to 3 min |

## What it prints
- `made new round the rooms [..]`: are these the rooms you changed? Others beside them = somebody else changed those files; harmless.
- `at the seam old and new differ by ..`: 0.5 at most = nothing to be seen. Much more = the change reaches far (rocks at the edge of a room higher or lower): it is blended over 16 cells; look at a picture of the seam, build whole if a hill looks cut.
- `CHECK cells where he would stand on air`: a cell whose bush is missing and no thing carries him. Must be 0 (since 2026-12-26 night); new ones are yours. Causes so far: a rock face or a cave arch reaches into the cell; a `skip` row (opening in the rock) one cell too wide takes the ground away (482).
- `CHECK .. plants where they block him` must be 0; `in rock`: a few are normal (100 on the whole island).
- the comparison at the end: heights and paint must differ only where you wanted it. Our own loose trees and bushes near the changed room stand a little differently each time (they are drawn by lot); those of the rooms stay.

The land before is kept in `~/.landstalker_remake/land_before` (own folder: `<ASSETS>/land_before`) until the next build: to go back copy it over `<ASSETS>/landscape`.

## How it works (for changes of landscape.py)
- Everything in CELLS (1402 x 972) is reckoned for the whole map, that is cheap. Everything in TEXELS (4 x 4 a cell) only in a window round the changed rooms: `GROW` 40 cells round them are made new, the outer `SEAM` 16 of these run into the old land, `AROUND` 60 more are reckoned only as surroundings, `RIM` 14 cells at the edge of the window have no rooms so that no loop runs out of it.
- `insel.json` remembers `made` (state of every room), `boxes` (where it lay), `needles` (rocks in the sea, drawn by lot over the whole map). Without them (an island from before 2026-12-26 evening, also `room_models/landscape` in git) build whole once.
- Random fields: always `fbm(S, ..)` or `fbm((H, W), ..)` inside `main`: it cuts the window out of the field of the whole map by itself. A field of any other shape would not fit at the seam.
- NEW CODE: a step in cells that looks farther than about 60 cells belongs BEFORE the line 'up to here everything is reckoned in cells'; a new cell map used after it must be added to the list that is cut to the window there. `part` and `left` are other things in `main`; the ones of the part build are `PART_` and `LEFT_`.
- Heavy filters: `FF.gauss`, `FF.sample`, `FF.terraces` (`tools/fastfield.py`) instead of scipy's: all cores, same numbers to the last bit (`python3 tools/fastfield.py` proves it).
- PROOF after a change of `landscape.py` that must not change the land: build whole into a folder of your own, `tools/land_compare.py OLD NEW insel` = 0.000 % and 'the same' everywhere. Quick first look: `LAND_TRIAL=445,458,455,633,436,484` before and after. `PYTHONHASHSEED=0` always (land.sh sets it), else plants differ by themselves.
- Slow again? `tools/line_times.py tools/landscape.py insel` shows which lines take the time. Measure before making anything faster: 23 of the old 42 minutes were one line.

## What was proven (2026-12-26)
Whole build before and after the speed-up: byte for byte the same. Part build without a change (468, 630, 726, 529): heights equal to 0.5 units (one cell = 16). 468 with its rocks 48 units higher: identical to the whole build of the same state in the room and 24 cells round it; further out the far hills keep their old height, the whole build lifts them too. Robot walks on the part-built island: no hole, no script error. NOT measured: times and frame rate on a quiet machine.

## Dirt paths on an existing island (2026-12-31)

After the cells of the rooms and their links have been joined, `path_edges` paints dirt from that continuous shape. Only corners and the very edge soften. This runs after planting and walking decisions. Greenmaze, raised dams, rooms with explicit terrace edges, paved rooms and quays keep their own treatment.

To update just the colour map without rebuilding the terrain, run from the project root. The folder must contain the matching insel.json and insel.png. Rooms with a different build stamp are skipped. The command replaces only insel.png.

```bash
python3 -B remake/tools/slot.py land "$HOME/Project-Friday-Test/hdvenv/bin/python3" -B remake/tools/landscape.py paths "$HOME/.landstalker_remake/assets/landscape"
```

## Visible terrace edges (2026-12-31)

After changing outdoor ground, run `~/Project-Friday-Test/hdvenv/bin/python3 -B remake/tools/terraces.py` from the repository root and check the diff of `remake/godot/rooms/terraces.json`. This small list records room cells beside a change in elevation and the intended top in room units. Greenmaze uses the same visible edge pass with protected openings. Other areas retain the separate treatment of clear terraces and dams. At load time Godot checks the actual centre height and plant positions. Only the image uploaded for drawing the terrain and grass gets the flatter tops. These visual terraces leave movement unchanged.

## Jump steps (2026-12-31)

The same command regenerates `godot/rooms/jump_steps.json`. These are actual one-level steps between open ground cells, including grass stairs in Ryuma. Greenmaze outdoor steps are included outside the protected approaches. Rows with a fourth value mark surrounding cells to restore only where a generated ramp extended into them. On loading insel, landscape.gd restores soft treads and route.gd removes their soft walking rule in world coordinates. Already blocked cells stay blocked. The near mesh narrows the bevel on both kinds of edge. No island rebuild needed for these lists.

Run `python3 -B remake/tools/slot.py headless timeout 30 "$HOME/.local/bin/godot" --headless --path remake/godot --script ../tools/check_steps.gd` with installed assets. Test the four steps at 610 (19,14) north and the rise at (21,40) west. Pure walking stops below, jumps reach the top.

## Keep the path level at a step (2026-12-31, Ryuma)

Look at both ends of a straightened step from the normal camera. A rounded bank must never cut into a flat path or leave an extra square ledge where the two meet. Check the full path width and continue the flat top to the next level stretch. In Ryuma (610, looking west from 21,40) the second row of the lower path used to dip at 22,41, although the player stood at the same height throughout.

In `terraces.json` a fourth value marks the approach on connected dirt at the same height, up to three cells from the step. Only the display changes there. Keep deeper holes, higher walls and plants. The check in `check_steps.gd` covers both rows from column 18 through 23 and requires exactly one step.

## Greenmaze outdoor paths (2026-12-31)

The island builder leaves the maze paint to the load pass. Regenerate all four lists with terraces.py. maze_paths.json marks open dirt and adjoining grass at the same level. The loader updates only the path colour channel and preserves paving and sand. maze_reserve excludes three cells around cave and tunnel openings, shafts, wells and exits leading off the island from all four lists. Keep forest placement and underground rooms independent. Test the steps in 563 from (21,32) north and 571 from (18,5) south. The lane at (17,5) can be occupied.

Greenmaze firs use maze_firs.json runs [row, first column, last column] on blocked pine cells. Only existing trees count. Centre each trunk on its cell after shaping the terrain, with the root 1.5 units below the finished surface. Close these cells after applying soft overrides and before testing adjoining bushes. Run check_firs.gd and check_steps.gd after changing terrain or planting.

## Plants as drawn (2026-12-31, all rooms)

A fir or bush stands inside a room only where the original draws one. The room files hold them, `landscape.py` puts every fir exactly on its cell (two of five that stand three cells or more from any way are left out for the frame rate) and adds nothing of ours on the map of a room. What is ours stands outside the maps only.

1. Pictures of the original, local only: `python3 remake/tools/rom_picture.py ROM ROOM 0 0 2400 1400 ~/Project-Friday-Test/lktest/pflanzen31/orig/oROOM`.
2. `~/Project-Friday-Test/hdvenv/bin/python3 -B remake/tools/plants_as_drawn.py [ROOM ..]` reports what the room file has too much or too little, `--write` corrects it. A second run must change nothing. Light green on top of the cell: .21 to .27 fir, .07 to .10 bush. The foot of a fir lies 37 to 41 points under the top of its cell, so every measured foot belongs to one fir.
3. `rooms.py install`, `land.sh ..`, then `find_unseen.py --bushes` (writes `godot/rooms/bushes.json` and `open_cells.json`) and `terraces.py`.
4. `plant_check.py`: OWN = a plant nobody drew. 14 on the whole island on 2026-12-31, 487 before. LOST also counts the thinned firs deep in the woods.

Shut cells where nothing is drawn: hidden in the picture = bush of ours, in plain sight = no bush. It is opened only if nothing rises there, the room is not gated and no two parts of the room get joined.

## Edges of steps (2026-12-31)

`terraces.py` also writes `godot/rooms/edges.json`: every cell he can stand on with higher or lower ground or water beside it, in all rooms. The loader draws its top flat to the edge where six of sixteen samples already lie at that height; rows with a fourth value (banks of a bridge, floor of a pit) always. `check_edges.gd` compares all rooms: 3316 rises, 2 without a jump (cave of 567), 85 of 5123 edge cells still rounded (mouths of caves, steep walls). The pale worn lip along the edges is gone (user 2027-01-01), the bevel takes the colour of the top.

## Ways at the joins, thin walls (2027-01-01)

- `landscape.py` gives a piece of way between two rooms two cells of lawn on each side (`shoulders`; not where it climbs, not on bridges, piers, swamp, Greenmaze). Where two rooms have another sea, steps are cut from TRUE heights (`seam`).
- Own land outside the rooms stays under the line of sight from walkable ground to the lens (`sight`: 9 a cell on the diagonal, the lens rises 16). Only the rock right behind a waterfall is free of it.
- `tools/flat_rims.py [ROOM ..] [--write] --orig DIR`: rims the original does not draw, and rock of our own filling that is one to three cells wide. Repeat after a new room from `outdoor_room.py`; 0 rims expected, the low banks are listed again and stay. About a minute for all rooms.
- `tools/ways_as_drawn.py [--write]`: earth or grass of each open cell after the drawing. Under leaves it keeps what is there.
- Checks: `check_ways.gd` (NECK = the level ground gets narrow at a join; 0 wide = bridge, cave, drawbridge or a step, no fault), `thin_walls.py [ASSETS]` (compare the list with the drawing, real cliffs are in it too).
- After a change of these: `terraces.py`, `rooms.py install`, `land.sh whole` (8 min).

## Build Mode (2027-01-01): the user changes the land himself, in the game
A click of the left stick, or menu, Options, Build Mode (`godot/build_mode.gd`); the same click saves and leaves. The cursor goes over the whole land, room borders do not matter. Every change is there at once, NOTHING is built.
- L1 / R1 tool, d-pad = one cell, left stick = free, right stick = turn and zoom, B = undo, B held = redo (keyboard Z and Y; gone with the next change), Start = save / leave without saving / as before the last save / this room without my changes. Keyboard: Q E, arrows or W A S D, Enter R F T for X Y A Select, 1 2 for L2 R2, Z undo, Esc.
- Height: Y up, A down a step, X = the picked height on other cells (hold and move), Select picks it. Below the last step comes water, water raised becomes land he can walk on.
- Hills: a round brush (L2 / R2 = size, down to one cell) for the rock and the hills: Y raises, A lowers (hold), X flattens down to the lowest way round it, or to a height picked with Select. Lowering CUTS OFF: nothing stands out over the new height (only sinking the middle of a cell left ribs of rock). The ground of the rooms, ways, houses and the mouths of caves stay; our own meadow and the plants go along; what is level with the way can be walked on.
- Ground: X lays, Y next, Select picks. Things: X lift / put down, Select copies what stands there (size and turn too), Y = window with pictures, A take away, L2 R2 turn. What is meant has a blue frame (red = cannot be moved: houses, bridges, ways in); it is enough that the cursor lies on its picture. Ways: X shut / open (red = shut).
- **In a dungeon** (`godot/inside_edit.gd`): its things: platforms, crates, balls, switches, chests, enemies. X lift / put down (it goes with the cursor in quarters of a cell), L1 / R1 lower / higher by half a step, Select copies with its way, Y a new one that stands still, A take away. A yellow line = straight down to the floor, a blue line = the way its program takes it. Doors, gates, floors and walls stay. Kept in hand.json "inside" by room and number, the programs themselves stay those of the player's ROM (places they name move along). Houses and shops: not yet.
- **R3 = the picture of the original** over the remake (half, whole, off), at the same scale: `tools/orig_room.py ROOM` draws it from the player's ROM (6 s, the first time) into `~/.landstalker_remake/originals/`, LOCAL, never in git. Only from the side of the original, the view turns back to it. With "Classic Heights" off the heights do not fit.
- Start, "Room borders": pink lines and the numbers of the rooms (outdoors).
- **The hand layer `godot/rooms/hand.json` (`godot/hand.gd`)**: everything changed there, by cell of the whole map, in git like the rooms. It is laid over the finished land when it is read (heights, paint, plants) and over the rooms (`route.gd` `_cells_of`, `_items_of`). Nothing in `landscape.py` can round, move or leave out anything of it, and a new build of the land does not touch it. Room files and the land tools do NOT know it: whoever changes a room at such a place looks into hand.json first (and if `world.json` moves the whole map, hand.json must move too).
- Parts: `godot/land_edit.gd` = what can be done, undo, saving (no buttons, no pictures: the base for a later room editor); `godot/rooms/build_things.json` = what can be placed (`solid`) and what belongs to the room (`fixed`).
- The state before every save: `~/.landstalker_remake/build_mode/hand_<time>.json`, the newest 60.
- Bushes and stones he places count as those of the land: shut, top 15.4 / 11.8 over the foot, one jumps on them; with the top as high as the ground beside it he walks straight over (hand.gd `walk_over`, 470).
- All 27 things were placed once and compared with what they shut (2027-01-01): what is solid stands in the middle of its cell; higher than 24 counts as "nobody gets on it" (a fence is 26 high, his jump 28); long ones shut every cell whose middle lies under them.
- Ground "Rock" = sand and stone at once in the paint, bare rock also where a slope has a level place (green strips in the wall before the house of Verla, 711 cells 30 .. 37, 36).
- Cost: a change 1 to 30 ms, sending the picture of the heights / the paint to the graphics chip some 50 ms (whole pictures, 40 / 80 MB), at most six times a second while drawing.
- Test aid: LANDSTALKER_GODOT_BUILD (steps), robot command `build`. TEST RUNS MUST BE CUT OFF: an invisible Godot hears the user's controller (2027-01-01: his presses went into a test run and changed room 633). `bwrap --dev-bind / / --tmpfs /dev/input --bind COPY .../godot/rooms`, `SDL_JOYSTICK_HIDAPI=0`, round the `godot` call only (not round gamescope).
- The first version (same day) wrote room files and built the land (`build_apply.py`, a minute each time). Given up: the rules of landscape.py overruled the user (path became lawn again, his fir left out, cells of the ring ignored).
- For a room editor later (user: free, larger areas, no tie to the classic game): new land out of the sea already works; missing are exits, people, foes, chests and a place on the map for new rooms.

## Water as drawn

`BROOK` in `landscape.py`: rooms whose water inside the map is taken cell by cell. Without it a river that runs into the sea was filled up by the land beside it (Ryuma 610). A narrow way between two waters then needs `"stairs"` in a land file, else it sinks (610, the dam at 17 to 23, 40).

## Own worlds (2027-01-01): the room editor of the remake, for players too

User: a room editor for the remake, free, LARGE areas like the whole island, no tie to the classic game, laid out as the classic room editor, usable by players later; Undo AND Redo. File select, "Editor" (`godot/slots.gd`).
- **One land without rooms** (`godot/worlds/`): every cell has a height, a kind of ground and flags (level / soft, shut / open by hand); sizes 256 x 256, 512 x 512, 960 x 704, 1408 x 960 cells (the island has 1402 x 972). Sea = height 0, first step = 16.
- `world.gd` = data, brushes, filling, undo / redo (only the touched blocks of 32 x 32 cells are kept, 200 steps), the file. `world_land.gd` (extends landscape.gd) = the two pictures of the ground, things in blocks, which cells are shut. `world_play.gd` (extends the outdoor scene) = Nigel in it; his cells are a window of 44 round him that goes along, so there are no borders. `world_editor.gd` = tools, cursor, cards; `world_windows.gd` = menu, worlds, new world, settings, map. `things.json` = the 120 models to place; `deck` = bridges and piers, set at the chosen height and walked on.
- Handling as in the classic editor: A sets, X erases, Y next tool (held = wheel: Pen, Rectangle, Fill, Eraser, Picker), L1 / R1 height, L2 / R2 brush up to 80 cells (houses: turn), Select = cards (L1 / R1 category), Start = test from the cursor (saves first), a click of the left stick leads back; B back, B held again; R3 map of the world, A goes there; L3 menu. Keyboard: Enter, X, Tab, Q E, 1 2, C, F5, Z, Y, M, Esc.
- Firs, bushes, stones, reeds, flowers are sown with a large brush; on water the grounds make new land at the chosen height.
- A world = ONE file `~/.landstalker_remake/worlds/<name>.lkworld` (zip: world.json, ground.bin), the states before the last ten saves in `worlds/before/`. In git only when the user says so.
- Measured (Deck, whole island): a stroke 1 to 23 ms, 60 pictures a second while drawing, saved in 0.12 s, open in 3 to 6 s.
- Checks: `LANDSTALKER_REMAKE_DATA=DIR godot --headless --path remake/godot -s ../tools/check_worlds.gd` (undo / redo of random steps, file); `LANDSTALKER_GODOT_WORLD` + `LANDSTALKER_GODOT_WORLDPLAN` (steps, `pad:n:ms` and `stick:x:y:ms` = real presses). Cut off as every test.
- **Figures and enemies (2027-01-02)**, group "Beings", NAMED AND LAID OUT AS IN THE CLASSIC ROOM EDITOR (user: "naming und struktur sollten dem classic room editor aehneln"; groups Terrain / Things / Beings, cards "Figures" and "Enemies", window as roomed.c 'the FIGURE window'). `things.json` "Figures" (29: villagers, townsfolk, soldier, priest, dwarfs, Pockets, Arthur, Dexter, dog, hen) and "Enemies" (the 29 kinds of the island with the values of rooms/out<N>.json). A sets one (one a cell, not in water, not where nobody stands), L2 / R2 = Facing NE / SE / SW / NW, X erases, Picker takes the card, A on one = its window: Name, Facing, Movement (Stands still / Walks around) + Walk range 1..9 cells (animals run their own way), the text pages 1 .. 8 + "+ New page" (A writes, X deletes a page), Delete figure / enemy, Done; enemies: Name, Facing, Behaviour "Fights". One step back takes back a whole window visit's change.
- Kept in world.json "beings" (`world.gd` beings by block, with undo like the things). In the game (`world_play.gd` `crowd`) only those within 40 cells of Nigel (of the cursor in the editor) are set up, beyond 48 they go: made by the island's own code (`route.gd _one_person`, `_spawn_foe`), so they talk (own_lines, voice of the model) and fight as there; beaten ones stand again after he was far away (as the original). Nigel falling while a world is tested = back to the editor, hearts full (no game over). `massan.gd` stroll reads `range` (default 2 = as before).
- Checked (scripted, pictures, 2027-01-02): placing, the windows, two pages spoken one after the other, a fight against orc / slime / worm, far away and back, undo / redo / file (check_worlds), Destel 726 still has its 4 people. NOT played by the user. Test aid: `type:text` in LANDSTALKER_GODOT_WORLDPLAN (`_` = space).
- **Chests and floor switches (2027-01-02)**, as in the classic room editor: card group "Things / Chests" (Wooden) and "Logic / Triggers" (floor switches Round, Square), kept with the beings (`world.gd`: one a cell, undo, picker, X erases only what belongs to the chosen group). Chest window: Name, Facing, Content (gold, the things and rings of the menu that have a model, Life Stock, Empty), Gold (re_goldstep), Appears while ((always) / Switch n is on / is off / New switch). Floor switch window: Name, Kind (Stays on, Only while pressed, Toggles), Switch (chooser as re_sw_step: going back never makes a new one; A writes its name). A new chest holds EkeEke; a new floor switch takes the newest switch (or makes the first one); both open their window at once.
- world.json: "switches" (names, the number = the place in the list, outside undo as switches.txt of the classic editor), "next_id" (every chest keeps its mark, never given twice). In the game (`world_play.gd` `_thing_of`, `_update_plates`): the chest is chest.gd opened by hands.gd (mark journey.chests "world/<file>/<id>"), the floor switch the thing of the shrines (type 84, anyone standing on it presses it, acts.gd `_on_top`); a chest with a switch is there only while it is on / off (sound "secret" when it comes), in the editor every chest is seen. A test from the editor begins with every switch off, every chest full, everybody anew.
- Checked (scripted, pictures, 2027-01-02): chest set, window, content, gold 150 taken, a chest "is on" and one "is off" change places on the switch, "Only while pressed" hides the chest again when he steps off, switch renamed, check_worlds with chests / floor switches / switch names (0 faults). NOT played by the user.
- **Houses that can be entered (2027-01-02):** 38 house models of Houses / Large buildings have the door of the same model on the island: `godot/worlds/houses.json`, made by `remake/tools/world_houses.py` from `rooms/out<N>.json` (the nearest house model of a door, at most 100 units from its foot, door on the level of the foot; checked in pictures). Not enterable: Destel D (the door found was that of another house), castle front and the storehouse of the docks (door above the foot, the stairs are part of the model and shut), Kalva, storehouse B, huts, tower, shrine, ship, castle court. A house is set so that its door lies in the middle of a cell; the door cell stays open (`world_land.gd` `_shut_of`), the editor shows it orange. A on the door = the window "Door": Inside (the room of the game behind it; the church: Ryuma / Mercator / Verla), Opens while ((always) / Switch n is on / off); kept as a being "door" in that cell, it goes with the house.
- In the game `world_play.gd` `_doors_near` gives route.gd its data.houses (a shut door is left out), route.gd leads him into room.tscn; `_pack` gives the journey "world_door" (file of the world, the door, the switches that are on), room.gd keeps it and leads back out into world_play.tscn, where he comes out of the same door (the editor does not open then, falling still leads back to it). Who stands in the doorway and pushes towards the door goes in too (the cell behind is a wall here, route.gd asks for movement).
- Checked (scripted, pictures): Massan A (room 593) in and out, church with "Opens while Switch 1 is on" shut, then with the floor switch into the church of Mercator (699) and out; doors of Kado, Mercator 3, Destel A, church, castle in pictures; load check of all scripts, check_worlds 0 faults. NOT played by the user.
- **Own rooms (2027-01-02, stage 1)**, user: "wie im classic room maker muss ich die moeglichkeit haben meinen eigenen raum als ziel zu waehlen". Menu of the editor, "Rooms": the own rooms of the world, "New room" = which walls (the 64 rooms of the game with a door outside, by title): shell, walls, windows, light and walk map of that room, its furniture to begin with (each piece keeps "orig"), no people, no story. A = the editor of the room, X deletes it. The door window "Inside" offers the rooms of the game behind that door and then "My room: <name>" (being "door": "own").
- Kept in world.json "rooms" (`world.gd`: id, name, from, pieces, beings, next_chest) and "next_room". The room editor (`worlds/room_editor.gd` extends world_editor.gd, data `room_data.gd` extends world.gd, menu `room_windows.gd`): cards Inside / Furniture, Decoration, Lamps & walls (the 164 pieces of all rooms of the game), Figures, Chests; A sets (furniture in steps of 4 units), X erases, L2 / R2 turn, L1 / R1 the height of the piece (on tables, walls), the Picker (Y) takes a piece up to move it, Start tests the room from the cursor, L3 menu: Name, Back to the world (kept there, the world is saved, the editor of the world opens again at the cursor). The windows of figure and chest are those of the world.
- Played by `worlds/own_room.gd` / `own_room.tscn` (extends castle.gd): spec of the room of the game without its story (DROP: chests, ways, shop ..., `_setup_story` does nothing), our furniture / figures / chests (`rebuild`); the walk map: under a piece of the room of the game that was moved or taken away the floor is free again, under our pieces it is shut (model box, as in a world: over 24 high nobody gets on it); chests with golds, items of the menu, rings, Life Stock; a chest can wait for a switch of the world. journey "own_room" (file, id, data, switches, edit) and "room_back" (what was changed goes back into the world, `world_play.gd` `_start_room`).
- Found on the way: a scene begins black and fades in while it runs, a paused editor kept it black (`clear_veil`); the lens of the editor followed the walk height under the cursor, a tall piece is 1000 there (room_data.gd `level` = the floor).
- Checked (scripted, pictures): new room from House A, villager, chest with 150 golds, bookcase set, moved with the Picker, taken back; back to the world, the door of a Massan house set to "My room", in through the door, the room as made; Test room: the chest gives 150 golds (purse 350); load check (144 files), check_worlds with a room (0 faults). NOT played by the user.
- NOT there yet (stage 2, with his OK per model): rooms of any shape (walls, floor, stairs from a kit), floor switches / enemies / doors into further rooms inside, a room of a house with stairs into a dungeon leads out to the island, chests "after the fight", a room of a house with stairs into a dungeon leads out to the island, chests "after the fight", trigger areas, waves / Count of enemies, talking enemies, a caves kit, lakes and rivers higher than the sea, mouse, starting a world without the editor, sharing from the menu.

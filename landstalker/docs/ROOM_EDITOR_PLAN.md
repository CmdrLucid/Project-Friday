# Own rooms: element library, room files, room editor (plan, started 2026-12-02)

User idea (2026-12-02): make the warp trees useful. A tree no longer warps to its one partner but into a HUB = the home of the
wood nymphs (Friday's home town, room 462, only a cave room with Friday's two sisters and three EkeEke in the original).
From the hub a gate leads to every warp tree the player has already unlocked. Then (user): plan it as a general tool:
**own rooms built from freed ("freigestellte") whole elements** (pine forest, bushes, pillars, the big tree ...), placed by
Claude AND later by modders in a room editor. NOT in any release yet, NOT in the Mod Workshop yet (user: "noch in keinem Release").

## Rules
- Only recipes in git: room numbers, cell lists, offsets, names. The pictures come from the player's ROM at run time (like every other mod layer).
- The own renderer draws from ROM data itself (always On since 2026-10-25), so one room may MIX graphics of several rooms
  (each element keeps its own tileset, blocks and palette). The Mega Drive limit "one tileset per room" does not apply.
- Off = original: a built room only exists behind a switch / option; with it off every warp tree works as in the original.
- Light: new rooms need light shapes like every room (real 3D models, LESSONS top); after the picture is right.
- Every element is checked zoomed, face by face, before the user sees a preview (user 2026-12-02: "das ist alles noch sehr, sehr unsauber, bitte genauer drueber gehen").

## Facts learned (2026-12-02, V = measured on the ROM)
- V: picture vs floor: a height map cell (hx, hy) of `romroom.arrays()['HM']` at floor height h is drawn by BG block (hx + 12 - h, hy + 12 - h)
  (game cell = HM cell + 12; one height unit = one diagonal picture cell = 16 px up). Checked: room 564 pillars = blocked columns height 4 at HM
  (35, 9) / (35, 11) on ground 1 -> pillar foot blocks (46, 20) / (46, 22); room 462 / 461 ladder cells (21, 10) / (28, 33) = connection cells - 12.
- V: tall things therefore lie DIAGONALLY in the FG / BG arrays (a pillar = cells (x - k, y - k)); cutting a room by array rectangles cuts them
  (first previews had pillars without capitals and half pines). Elements must be selected by their own cells, not rectangles.
- V: forest in Greenmaze = blocked boxes of height 2..3 above the ground; the box top is FG pine-top blocks (`$10F` mostly), its front faces
  are 3 cells thick strips (right face columns `$024 $027 $028`, bottom face rows `$014`, `$198` / `$02A`, `$01A` in room 561) plus BG face pieces.
- V: warp trees: 10 trees in 5 pairs (`BigTreeLocations $01A058` = outdoor rooms 561 564 424 501 451 484 488 474 458 454; tree rooms 510..513,
  534..539, pad at (31, 29) of each tree room, pairs in the connection table); a pair opens when `g_AdditionalFlags+4` bit 7 (Tibor done) and both
  bits of `TreeWarpGfxSwapFlags $005102` (room word, flag byte, bit; bits b and b + 1 of flag byte 35 / 37) are set (`CheckTreeWarpFlags $004E46`).
  Tree warp = a warp floor cell in a room whose music is `SND_MusicTreeWarp` ($1D) -> tree warp effect 2 / 3 (`sub_620A` code at `$006330`).
- V: the big tree of the tree rooms (e.g. 512): canopy + upper trunk in FG, roots + dirt island in BG; the island dirt uses palette indices
  2 / 3 / 4 only, the roots 13 / 15 / 5.., so keying 2 / 3 / 4 out puts the roots on grass. The tree stands in a black void drawn by black blocks.
- V: room 462 (Friday's home): tileset 4 (cave), two FRIDAY entities (type 97 = her sisters), three EkeEke, one invisible cube; only entrance
  = ladder from forest room 461 (connection 462 (33, 22) <-> 461 (40, 45)); four arches drawn high in the back wall (not reachable).

## Stages (each needs the user's OK before the next)
1. **Element library** (`landstalker/roomkit/elements.json` + `tools/roomkit.py`): every element once, cleanly freed: source room, its floor
   footprint (height map cells + heights = collision), its picture cells (FG / BG), options (colour keys, void handling). Tools: extract an
   element automatically from a height map component, draw it alone x4 for the check. First set: Greenmaze (pine forest brush with edges,
   single pines, round trees, bushes, flowers, flagstones), the stone pillar (564), the big warp tree (512, on grass).
2. **Room file + preview** (`landstalker/roomkit/rooms/*.json`): size, ground height, ground paint, forest boxes, placed elements, exits /
   warp gates, NPCs. Same file for Claude and the later editor; versioned, names instead of numbers where possible. First room: the nymph hub.
3. **Load a room file in the game** (dev only, test switch): picture via the own renderer, height map from the elements, exits / warps / NPCs.
4. **Warp trees -> hub** (option, Off = original) + gates only for unlocked trees + one sister as guide; Friday's home 462 connected by a path.
5. **Click editor** (browser tool on the Deck like `remake/tools/editor.py`): paint ground / forest, place elements, set exits.
6. Only when the user wants it: Mod Workshop + release.

## Progress (2026-12-03, Deck, Opus 5.5; pictures only, nothing in the game yet)
- `tools/roomkit.py`: `extract` (element from a height map seed), `show` (element x4 with pixel ruler + mask outlines), `room` (room file -> picture
  + height map), masks per element: `keep` / `cut` polygons (points relative to the element's own picture), `edge_black` (black room-edge void
  around the element removed, black outline next to coloured pixels kept), `flood_key` + `flood_specks` + `flood_min` (dirt island removed from
  the void inwards through its colour indices, lone dark dots and crumbs too; roots with other colours stay), `key` (colour indices see-through),
  parts with offsets and `on_top` (a piece drawn over both planes, e.g. the open door over the trunk).
- `roomkit/elements.json` (OK by the user unless noted): `stone_pillar` (564), `pine` (457, the only free-standing pine of the game), `bush` (424, the
  only free-standing round bush; 488's "bush" is FOUR bushes, user), `big_tree` (512 crown + roots, island dirt removed, ring removed with a keep
  ellipse inside the island's top edge), `tree_house` (= big tree + the open door trunk piece without face, which lies at (-12, 13) cells on the trunk:
  88 % of its pixels equal the trunk there); optional groups `pine_two_oaks`, `pines_oaks_group`, `three_oaks`, `bushes_four`.
- LESSONS: free-standing objects only (everything in a group hides parts of its neighbours; four 'identical' bushes differ in detail, no
  reconstruction); objects in the FG layer have a transparent background and come out clean; a FOREST = single pines on a lattice of step 1 cell,
  drawn back to front (x + y), looks like the original forest (user: variant A OK; the original forest tops are a darker drawing).
- Room file `roomkit/rooms/nymph_hub.json` (draft 5: tree in the middle, 10 gates on four sides clear of the crown); `nymph_hub_treehouses.json`
  (test: tree houses at the back forest edges, their crowns merge with the forest). User 2026-12-03: no forest ring needed, orientation = Destel
  (terraces, walls, stairs, canal, flower beds); FIRST the rock / terrace brush, then paths / beds / houses.
- Destel 726 (tileset 7): ground levels 1 / 5 / 9 (walls 4 height units = 4 diagonal picture cells), back cliff blocked 13, stairs 9 -> 8 -> 7 -> 6 -> 5.

## Ground / terrace brush (2026-12-03, Deck, Opus 5.5; pictures only)
- User design (2026-12-03): the room painter has a left bar with OBJECTS (pine, pillar, tree: placed whole) and GROUND / WALL brushes; a brush
  belongs to a fixed, user-approved SET of original pieces (e.g. "Destel terrace"), so nothing is guessed and nothing unknown is used.
  Missing shapes are built once by hand (from original pixels), approved, then belong to the set. Review pictures show each piece alone AND in context.
- `tools/roomterrain.py ROM SPEC.json out.png` + `roomkit/sets/destel_terrace.json` + `roomkit/rooms/terrace_test.json`: floor cells with heights
  -> picture. Every BG block belongs to the cell its centre shows; straight pieces = the blocks a cell owns, copied from an approved source cell
  (key: 3 x 3 height differences + parity along the wall). Corners, wall ends, inner corners are CUT pixel by pixel from the straight walls (each pixel
  from the straight wall its surface belongs to), so seams always match. USER OK: straight light + dark wall (sources 726 (13|14, 30/31) light,
  (24, 18|19) / (25, 18|19) dark; FG dropped: bush trunks / pine feet of the source), corners + ends ("sieht gut aus", hard cuts, no back-edge line).
- Learned: Destel has NO clean outer corner / wall end / dark-wall foot on open grass (houses, stairs, canal, picture edge everywhere); the cliff
  TOPS (blocked 13) are drawn black; Destel's height map has walkable 7 / 8 ledges inside the wall pictures; learning blocks automatically from
  context gave contaminated results (railings, house windows, bridge logs, black void) -> approved sets instead.
- STAIRS (user OK 2026-12-03, `tools/roomstairs.py` + set "stairs" v1 / v2, test `roomkit/rooms/stairs_test.json`): freed elements = steps + railings
  only (no wall behind), placed in front of a light wall anywhere; the terrain brush draws the wall / ground around them and the stair's dark side
  (short faces use the top / foot of a 4 high wall). v1 = Destel bottom left (4 left posts with brace triangles, traced by hand: the wood has the
  cliff's colours; BG only, the bushes in front are FG), v2 = Destel upper right (plain left posts; FG + BG because the step fronts in FG hide
  the post feet; canal colours dropped; a railing piece repeated where Destel's stair stands in the canal). User corrections on the way: left
  posts must look like the original (not copies of the right ones), the 4th post belongs, posts sit at the back edge of the steps.
- VILLAGE PREVIEWS (2026-12-03, `tools/roomvillage.py`, `roomkit/rooms/nymph_village_draft6.json`): terrain + stairs + elements. User on
  draft 3 (one big terrace): "zu wenig unterschiedliches Terrain, zu einheitlich, zu blockig, Baumkrone anschauen" -> big_tree_top got 6 missing
  FG cells (crown was cut straight at the right); draft 6 = stepped levels 1 / 5 / 9 rising to the back with irregular outlines, 5 stairs,
  tree on the middle level, tree houses on the ridge, pine groups. Rule learned: raised areas must rise towards the back (pits and tongues
  show back edges = grass meeting grass, read as floating wall pieces).
- Next: stairs for the dark wall (mirror?), then paths / flower beds; later FG (sprite occlusion behind terraces) when rooms go into the game.

## Room editor in the Mod Workshop (user decision 2026-12-09)
User (2026-12-09, after the 2.0 release): extend the Mod Workshop so players build NEW rooms (any number) and link them, painted like in
RPG Maker; the element library is what they place; the light (shadow map etc.) must be right at once for everything placed; more placeable
elements are needed. This replaces stage 6 above ('only when the user wants it'): the user wants it now. Decisions:
| Topic | Decision |
|---|---|
| Way into own rooms | for now a 'Test room' button in the workshop (Nigel is put into the room, an exit leads back); real entrances (warp trees / a door in an original room) decided later |
| First editor version | ground + walls (heights, terraces, Destel walls, stairs), objects from the library, exits between own rooms, figures + chests |
| Next new elements | village / Destel first (paths, flower beds, fences, houses, canal), one at a time with the user's OK |
| Off = original | own rooms exist only while the mod is on; with it off the game is bit exact |
| Editor look + use | layout and handling like RPG Maker (tool bar, layer choice, object palette on the left, drawing area on the right, paint / fill / rectangle / eraser, test button), but in OUR look (options menu style of the workshop) (user 2026-12-09) |
| Editor details (mock-up 1, 2026-12-09) | layout OK so far (tool bar, palette left with Gelände / Objekte / Treppen / Ausgänge / Figuren, room list below, room canvas with grid + golden cursor + ghost of the element, keys line); NEW: 'Ebene ausblenden' (show / hide objects, figures, grid). 'Bodenhöhe' 1 / 2 / 3 / 4 = the floor height the pen paints (internally 1 / 5 / 9 / 13: terraces in steps of 4 with the Destel walls; user 2026-12-09: '1/5/9 verwirrend'); 'Ebenen' = show / hide Boden, Objekte, Figuren, Raster like Photoshop layers (user). Mock-up 2 (user: top bar too cramped -> TOOL SIDE BAR on the right, with ICONS + labels, collapsible to icons only): Werkzeug (Stift, Rechteck, Füllen, Radierer, Pipette), Bodenhöhe 1..4 buttons, Ebenen (icon each; hidden = red stroke), Rückgängig / Wiederholen; the top line keeps only the tabs + the room name; palette + room list stay left. Mock-up local: ~/Project-Friday-Test/Mockups/raum_editor/ |

### Technical plan (lead's proposal 2026-12-09, each step with the user's OK before the next)
1. **Feasibility probe (dev switch, headless first):** load a room file in the game through a CARRIER room: the game loads a real room
   (its tileset / palette / music), right after `LoadRoomPath $002824` the own room replaces the RAM arrays (`g_HeightMap $FFD192`, FG
   `$FF7C02`, BG `$FFA6CA`; entities cleared) and the own renderer draws the room's own picture instead of the blocks. Goal: Nigel walks
   draft 6, climbs the stairs, hits walls, leaves through an exit. Biggest unknown: picture (mixed tilesets / palettes: the own renderer
   draws RGB, so a pre-composed picture with an FG / priority layer is the simplest), exits (the connection table is in the ROM:
   hook the warp lookup for own rooms).
2. **Element pictures at first start:** `firstrun.py` (Python + the player's ROM, already there) renders every library element and brush
   piece into the player's own folder (nothing ROM-derived in git); the game / editor (C) only places these pictures. So the editor needs no
   port of roomkit.py's ROM decoding.
3. **Light for own rooms:** terrain light geometry straight from the heights; every library element carries its own near-final 3D light
   model (LESSONS top: never boxes), placed with the element -> shadow map built automatically. A new element = picture + light model + footprint.
4. **Editor page 'Rooms' in the workshop:** left bar (ground / height / wall brushes, objects, exits, figures, chests), right the room in the
   game's view; pad (D-pad cursor), touch and mouse; undo; files in `Mods/rooms/*.json` (same format as `roomkit/rooms/`).
5. **Exits between own rooms**, then **figures and chests** (entity list of the carrier room replaced; dialogue from own texts).
6. **More elements** (village / Destel first), in parallel from step 3 on.

### Progress step 1 (2026-12-09, Deck, Opus 5.5; headless only, NOT played by the user)
- `tools/ownroom_export.py ROM ROOM.json OUT.lkroom` (roomvillage.compose split out as a function) -> binary own room: height map in RAM
  order + picture in the own renderer's image coordinates + per pixel surface cell. Draft 6: 1472 x 1172 px, 2116 floor cells, 246 blocked
  (pines, pillars, trees, stair railings), ~80 s, 10 MB (uncompressed; ROM-derived, test folder only).
- `tools/patch_ownroom.py` (LK_OWNROOM v1, build.sh after patch_roommodel; switch LANDSTALKER_OWNROOM=file): pre-hook on
  LoadRoom_SetPlayerZ `$002896` writes the height map + clears the FG / BG arrays; the own renderer's pixel loop shows the file's picture.
- WORKS (hidden window, carrier 726, LANDSTALKER_WARP=726:35.08,53.08 + LANDSTALKER_GOTO): the village shows, Nigel stands at Z $10
  (ground 1), walks, is blocked by the step in front of a stair. Learned: the RAM height map index = game cell = room file cell + 12
  (the first try wrote it 12 cells off: Z 0, Nigel stuck); warp / overlay tiles are DECIMAL, sub-tile hex.
- v2 (same day, user: 'brauchen wir den Traegerraum? ... generell einen neuen aufsetzen'): OWN ROOM NUMBERS 816..1023 (the game masks
  warp / exit room words with $3FF, so below 1024; every room-indexed array of our runtime has 1024 entries). Index tables hooked:
  LoadRoomParams `$002B4E` (d0 -> template room: tileset / blocks / palette / heights / music), SetRoomVisited `$00293C` (skipped),
  InitialiseSprites `$01953A` (run with g_RmNum1 = room 11, the first without figures, then back); SetPlayerZ pre-hook as before; own renderer:
  rooms 816..1023 drawn when loaded, lk_o_room_load reads the template's tileset. Searched lists (exits, transitions, fall / climb, dialogue,
  gfx swaps) simply do not find the number. CHECKED (hidden window): LANDSTALKER_WARP=900:35.08,53.08 -> room 900 loads (template 726), picture
  right, Nigel walks, blocked by the pine group (file 26..28 / 40..42 = game 38..40 / 52..54); Lighting On at 12 h / 22 h: no crash, but the
  room is BLACK (the GPU light composes the scenery from the block layers, empty here) -> step 3.
- STAIRS CHECKED (hidden window, input script: Up+Right held, jump $0010 every 30 frames from the foot 900:30.00,52.08): Z $10 -> $21 -> $31
  -> $41 -> $51, then on the level 5 terrace (Z $50), walks on to the level 9 wall (game Y 20). Steps are jumped as in the original.
- v3 FIGURES BEHIND SCENERY (same day): the export stores per picture pixel z16 = 16 x the height of the 3D point it shows (terrain: the ray
  cast's hit; element: a vertical billboard through its anchor cell centre, z = (8 (x + y) - sy) / 16); every figure pixel keeps
  K = 8 (x + y) of its figure (entity +14 / +16 world words: K = (X + Y) / 2 - 192); on the same screen pixel the figure's z = (K - sy) / 16,
  so a figure pixel is hidden where z16(scenery) > K - sy + 4 (one comparison, no sorting). CHECKED: Nigel behind the bush (30, 38): legs
  hidden; beside the pine group: the front pines cover him. Not yet: the sprint pose canvas (patch_sprintanim) keeps the last K of its pixel.
- v4 / v5 EXITS + FADES (same day): room file "exits": [{"at": [x, y], "dir": "NE|SE|SW|NW|door", "to": ROOM, "to_at": [X, Y] (target game
  cells)}]. An edge exit is built like the original (V: Destel 726 front edge to 482: door cells $0103 (type 3 = door SW, height 1), then
  corridor $2100 (blocked for NPCs only), then the warp cell $2106 (type 6) where the connection sits): HandleFloorDoorSW `$006184`-chunk
  fires only with SubY > 9 and facing SW, plays the walk-out, the walk-out reaches the type 6 cell and ApplyWarpAtPlayerTile `$00A0C2` finds
  it in WarpTbl `$FF1218` (6 bytes per entry: x, y, room word, target x, y; $FF end; max 32). LoadAllWarps `$009EF8` is replaced for own
  rooms (the list = the file's exits). Earlier tries: a door cell with void behind it never fires (SubY > 9 unreachable); a lone type 6 cell
  needs the walk-out playback. CHECKED: room 900 -> exit (26..27, 45) SW -> Destel 726 at (58, 61) (frame 2280). Fades: the own picture is
  darkened with the room line's fade level (lk_o_lvl0, DarkenColour); lk_o_palette had to read the TEMPLATE's room palette (else the level
  search matched an empty palette at level 0): fade in after the warp and fade out at the exit checked on pictures.
- EDGES + EXIT LOOK (same day, user: 'Ausgang ist im Original aber immer angedeutet im Raum ... ausserdem passt der Rand in unserem Raum noch
  nicht'): (1) the terrain was drawn in whole 16 px blocks and the ground went on outside the room (H defaulted to the ground height) ->
  saw-tooth edges; now H = None outside the room, pixel exact cut along the cell edge, the side faces towards the void stay black (V: Destel
  726 front edge = grass block $168 with a transparent lower half, no fringe; an 'edge piece' entry with null cfg is supported by
  roomterrain.py but not used). (2) exits get a LOOK from the set ('exit_looks'): "path_sw" = the 6 cells of Destel's exit to 482 (door row,
  corridor, warp row, stream 46..47 / 47..49) copied 1:1 onto the exit's cells -> a dirt path tongue over the edge as in the original.
  Room file exits now have "width" (one warp entry per column, target cells side by side). USER CHECK OPEN (picture).
- STEP 3 LIGHT, first cut (same day, hidden-window GPU pictures, NOT played): (1) Lighting On showed a black room: GPU-composed lines skip
  lk_own_row's pixel loop -> own room lines stay CPU lines (late part of patch_ownroom.py after patch_gpucomp: '&& !lk_or_room_on(rm)' in the
  GPU line test; the GPU light still runs on them). (2) 12 h == 22 h: 20 reads of the ROM room table by the light / day-night / window code used
  room 900 -> all now read the template's entry (outdoor, tileset 7). (3) element light shapes from the ORIGINAL light data, no new models:
  elements.json "light": pine / bush = plant model instances (data/plants.json models, at game cell * 16 + 15 like their source rooms 457 /
  424), stone pillar = data/proxies/pillar_564_0.obj, big tree / tree house = warp_tree_510.obj, moved with the element (OBJ copies in the test
  folder); plant instances travel in the room file (v6) and are appended to the light's plant rows at room load (lk_lt_plant made swappable);
  meshes + 'plantcells' ops go through 'ownroom_export.py --lightdata BIN' (data/light_proxies.json + the room's ops -> patch_lights.py
  --data-bin, 335 MB, test aid LANDSTALKER_LIGHTDATA). CHECKED (light / unlit ratio picture, 15 h): pillar, pine group, terrace wall and Nigel
  cast shadows; night = blue. Open: the light data file is a test aid (a runtime path for own rooms' meshes is needed before the editor),
  stairs / railings have no light shapes yet (only the height map), the sword glow at night not checked.
- LIGHT SHAPES IN THE ROOM FILE (v7, same day): the exporter runs 'patch_lights.py --data-bin' on this room's ops ALONE (3.9 MB for room 900:
  216 corrections, 11 moved meshes) and puts the blob into the .lkroom; at the light's room build (before the corrections block) the game appends
  its rows (mesh numbers + the built-in mesh count) and meshes to copies of the built-in tables and restores them in any other room
  (lk_or_ltswap; the LANDSTALKER_LIGHTDATA test aid keeps its own tables). CHECKED: picture == the 335 MB light data file version (mean diff 0);
  Destel 726 with the switch set == without (cmp equal).
- COMPOSER IN THE GAME (user 2026-12-09 'A': the game draws own rooms itself, for a live editor): tools/roomkit_cat.py cuts every kit
  piece from the player's ROM once into build/roomkit.cat (3 MB, ~1 min; build.sh runs it when a recipe changed; TODO firstrun.py for players):
  blocks, terrain pieces, exit looks, freed stairs, element pictures at a canonical placement + footprints + light (plant models, plant cells,
  meshes as tools/patch_lights.py builds them). tools/ownroom_compose.c = C port of roomstairs.paint / roomterrain cast, world_of,
  straight_block / roomvillage.compose / ownroom_export (height map words, exits, start, light rows + moved meshes), with a tiny JSON reader;
  included into func_table.c by patch_ownroom.py (v8): LANDSTALKER_OWNROOM=<room .json> (or a folder; "room" / "template" in the json,
  default 900 / 726) composes at start. PROOF: tools/ownroom_compose_check.py (standalone build of the composer vs ownroom_export.py):
  header, height map, picture (game rounding), z16, exits, plant models, light rows, mesh cells EQUAL, mesh corner positions <= 0.0001
  (118 normal components differ: the Python path rebuilds normals from its moved 3 decimal OBJ copy, the composer keeps the original model's);
  game pictures with the json == with the exported .lkroom (cmp, Lighting On and Off, 15 h). Compose time 1.3 s -> 0.5 s (rays start just above the highest floor instead of at 16, the z map reuses the terrain pass' rays; still SAME ROOM).
- STEP 4 EDITOR PAGE (LK_MODWS v30, 2026-12-09, NOT played by the user yet): tools/modws/roomed.c (appended to modws.c by patch_modws.py) =
  workshop tab 5 'Rooms' (bar order last): palette (Gelände / Objekte (Baum = pine, user) / Treppen / Ausgänge / Figuren 'later' + thumbnails
  from the catalogue + room list of <mods>/rooms/*.json + 'New room'), the room drawn from the composer (same code as the game, included
  again: all composer functions static), grid, golden cursor, ghost of the element, tool side bar (icons + labels, collapsible; Stift /
  Rechteck / Füllen / Radierer / Pipette, Bodenhöhe 1..4 = 1 / 5 / 9 / 13, Ebenen Boden / Objekte / Figuren / Raster, Rückgängig /
  Wiederholen = 40 snapshots), recompose after every change (~0.5 s). Keys: D-pad = cursor like Nigel (up = -x -y ...), confirm = set,
  second action = erase, Y role = next tool, SELECT = next category, R3 = next item, 1..4 = floor height, Ctrl+Z / Ctrl+Y, START / F5 =
  'Test room' (saves <mods>/rooms/room_N.json, func_table.c lk_or_test composes it, the game loop hook $001788 warps Nigel to its start
  cell when the workshop closes); mouse / touch: click palette / bar, left = set (drag paints with the pen), right = erase, middle drag =
  pan, wheel = floor height. Stairs go on the cell in front of a wall one floor height up; exits on the room edge lead back to where the
  workshop was opened (2 wide, the dirt path look on SW). LK_OWNROOM v9: the hooks are always in (inert without own rooms), CHECKED:
  rec_20261208_2111 replayed 14 400 frames with quick loads, all 121 checkpoints equal to the recording.
- STEP 4b EDITOR BASICS ('Punkt 2', 2026-12-09, NOT played by the user): (1) EXIT TARGETS: on the Ausgänge palette a 'Ziel' list = back to
  where the workshop was opened, or any own room of the list; the pen on an existing exit changes its target; arrival = the target room's exit
  back to this room (its warp cell), else its front middle; the status line shows '-> target'. (2) RENAME: click on the room name (tab line),
  L3 or F2; typing through the workshop's text input path (lk_ws_typing / lk_ws_event hooks), Enter / confirm keeps, Esc / back cancels.
  (3) ROOM LIST: 3 rows with number + name, wheel over the list scrolls, 'n/total'; up to 512 files; names / numbers cached per scan.
  (4) HOLES: Bodenhöhe 'Loch' (= 0): room file "holes": [[x0, y0, x1, y1], ...] (C composer + roomstairs.py: no floor; elements on a hole are
  skipped in both; stairs / exits refuse holes); proof: room 900 with 2 holes, C == Python (SAME ROOM), picture: black pits like the room edge.
  (5) SPEED: composing runs in a background thread (SDL thread + mutex around the JSON reader; the old picture stays until the new one is
  there; one job at a time, the newest state follows); the first picture of a room is waited for. Every change is SAVED at once
  (<mods>/rooms/room_N.json). Not yet: pad navigation of the room / target lists (touch / mouse work), pairing exits automatically.
- Open in step 1: light (Lighting On = black room), the way back INTO an own room from an original room (test button / door), sprint pose depth.

### Goal: whole dungeons / a sequel, shared between players (user 2026-12-09)
User: with the tool players could build complete own dungeons or even a Landstalker sequel; other players must be able to INSTALL these
mods, makers must EXPORT them, and players with several must MANAGE them. Decisions: the packages are just called 'Mod' in the game (no own
name); how a player enters an installed mod is decided later (options: own game start, an entrance in an original room, the warp trees).
Design (lead's proposal, to build after the editor basics):
- A room mod = a folder / zip: manifest (name, author, version, description, language texts later) + rooms/*.json; NO ROM data (room files
  only name kit pieces; every player's game draws them from his own ROM + catalogue) -> free to share like the text mods.
- Export on the Rooms page (zip into <mods>/export, like the texts' export); import + list on the Mods page (<mods>/import as today); per mod
  On / Off, delete, info.
- Room numbers: each mod numbers its rooms itself (1, 2, 3 ...); the game maps them to free numbers at load and rewrites the exits inside
  the mod -> two mods never collide. LIMIT RAISED (LK_OWNROOM v10, same day, user 'die Grenze gleich erweitern'): own rooms 816..32767
  (~32 000). Checked: the game compares room words in full (CheckForRoomTransition / GetOriginalRoomNum / fall + climb lists / dialogue
  table / WarpTbl), only the ROM's own connection entries are masked with $3FF (never compared with an own room: LoadAllWarps is replaced
  there); every runtime table indexed by room is bounded (roommodel, roommap, worldmap 4096, autokey, lagstat & 1023). Test: room 5000
  composed + lit == room 900 (cmp), exit 5000 -> 726 works. New editor rooms are numbered from 1024 on.
- Later in a mod: own texts, music, figures, chests, story flags of its own (never the original's flags).

## Tile catalogue (shared with the graphics packs; plan 2026-12-11, user OK)
One catalogue per tileset (Massan, forest, cave, Destel, ...): every 16 x 16 block with a name, its palette, and where it is used. Used by (1) the editor's ground palette (more ground graphics than the Destel default floor, user 2026-12-11), (2) the graphics-pack template export, (3) the pack loader. Consequence: own rooms are drawn through the same block path as the original rooms, so a pack's replaced blocks appear in own rooms too (no pictures baked once at first start for ground blocks). Details: MOD_WORKSHOP_PLAN section 8b.

## Ground palette + editor redesign (2026-12-11, user decisions; scratch ~/Project-Friday-Test/lktest/boden; fill grounds + editor A2 IN THE GAME since 2026-12-11 later, grounds with borders / animated water NOT yet)
- Survey of all rooms (flat floor cells with flat 3 x 3 neighbourhood, BG block + the FG block that lies over it = FG (x + 1, y), periodic over 4 x 4 cells): 75 candidate patterns; STRIPE patterns (1 x 4 / 4 x 1) are area EDGES caught in narrow strips (V: room 488 sea shore = black void beyond; throne room 51 carpet + gold border), not paintable fills -> only patterns <= 2 x 2 without holes = 31 FILL GROUNDS, each painted into a test room (Destel terrace): seamless (zoom checked).
- Wall join: pixels of a wall piece whose ray hits a TOP surface take the new ground (clean edge along the cell edge, no saw-tooth of whole 16 px blocks, no left-over grass specks). User: every ground gets ITS OWN fitting edge, also towards walls (later: per material lip pieces).
- Groups (user OK): Gras & Wiese / Erde & Sand / Stein & Platten / Höhle & Mine / Wasser & Eis (12 water variants = ONE card with variants) / Lava / Holz / Teppich (the last two = 'grounds with a border', autotile like RPG Maker: centre, edges, corners chosen from the neighbours; source pieces cut where the material ends in the original, e.g. throne room 51 carpet).
- Animated grounds (water, lava) MUST move in the editor and the game (user).
- Editor look = mock-up A2 (user: 'um einiges besser'): modern UI (smooth font, dark calm panels, gold accent), big canvas, tool rail with icons left, bottom drawer: 'Zuletzt' (last used) + group cards; SELECT = 'Alle anzeigen' (every ground on one page, grouped, filter by area, selectable). Mock-ups: lktest/boden/mock.html (A / B / C) + mock2.html / mock2.png.
- CARPET AUTOTILE (2026-12-11, scratch lktest/boden/teppich/tep.py + test_room.py, picture test only): throne room 51 carpet = cells 16..19 x 12..34 (4 wide: the gold border fills the OUTER HALF of the edge cells; a centre-pixel test misses the right / front rows -> test every quadrant centre); only the connected piece on floor heights 6 / 7, without the step rows (a red object at (20, 32) height 8 is not carpet). Per pixel: cell + position in the cell (ray cast), quadrant (qx, qy) looks at its side neighbours nx / ny (+ the diagonal only when both are carpet) -> inside / edge x / edge y / outer corner from the original at the same in-cell spot (translation by whole cells keeps the dither phase); INNER CORNER (not in the original) = the edge piece whose border distance is larger (Chebyshev join: max(dx, dy)). Checked: rectangle, 1 wide strip, ring with hole, L, plus: continuous border, no holes (zoomed). V: the carpet's BACK border (in front of the wall) is FG block $04A, not BG: sample BG + that FG block only (braziers stay out); source pixels limited to the carpet colours (reds, golds, outline; a grey dot of $04A replaced by its neighbour) -> no dark / floor-coloured bits on the back edges (user 2026-12-11: 'dunkle Ecken gehoeren da nicht rein').
- HOUSE GROUNDS (2026-12-11, scratch lktest/boden/teppich/autotile.py = the carpet method as a class Mat(room, seed cell[, floor cell]); paint_mat.py): fills = house stone floor (room 683 block $028; NOT the wall-foot block $02A next to it) and WOOD planks (room 705 block $215), both 1 x 1 and seamless; rugs with a border = green (683, seed (9, 12)), red (673, (8, 8)), orange with a green double border (685, (11, 11), floor (16, 14)). V / lessons: the material = flood of cells whose quadrant centres show the seed's interior colours; a border in the outer half of OWN neighbour cells is added via a floor colour sample (pick the floor cell far from the rug: (9, 9) of 685 is a border corner); OBJECTS on the rug (685 crystal ball (12, 12), height 2) are holes: filled for the neighbour keys and never used as sources (else interior cells count as edges without border). User OK 2026-12-11 ('Teppiche und Holz sehen gut aus'). The 668 / 704 floor = the SAME rug design as 673 laid over the whole room (user), only the house palette differs (668 border orange-gold (216, 144, 72), 673 olive-gold): no own cut-out; the 673 pieces recoloured by palette INDEX with 668's palette = a colour variant; other rugs can get other houses' colours the same way. EDITOR (user 2026-12-11): no 'Teppich rot, variant 1 / 2' card: ONE group 'Teppiche' that shows every rug and every colour variant as its own card. Formerly listed as open: the large red-brown floor of 668 / 704 (touches the walls on two sides: only two edges in the original), shop floors.
- PATHS (2026-12-11, scratch lktest/boden/weg): Mercator 630 grass lots are NOT a usable source: the original draws the grass-to-road edge as whole blocks (stair steps at the back edges) plus black shadow pieces at the front (lots slightly raised) -> exactly the saw-tooth the user rejects. Good source = Tibor crossroads 451: dirt path (2 wide) with a soft grass fringe, bends with outer AND inner corners in the original (seed (10, 27), floor grass (5, 27)); painted shapes look like the original (zoomed). An outer corner taken 1:1 came out cut at 45 degrees (user: 'kein Eck'); the original bend at (9, 22) is POINTED with a soft fringe (side-by-side check: original / 1:1 / composed) - the 1:1 cut was our extraction (the tip lies in a neighbour cell the flood does not take), not the original. So outer corners are COMPOSED like the inner ones (the edge piece of the nearer side, distance = min(dx, dy); Mat(..., compose_outer=True)) -> pointed corners. Shore candidates: the sand beach at the water in 451, Ryuma / lake rooms.
- SEAMS BETWEEN GROUNDS (user 2026-12-11: 'selten hart Teil an Teil ... im Editor automatisch den weichen Uebergangssaum'): a transition belongs to a PAIR of grounds and straddles the cell border (grass blades reach into the path and back). Method: DUAL GRID = pieces on cell CORNERS, chosen from the grounds of the 4 cells around the corner (16 piece kinds per pair), so every seam piece sits centred on the border; which ground lies on top is part of the pair. Steps: (1) survey which pairs meet in the original rooms (list for the user), (2) corner method tested on path / grass (must look like the current result without the outer-corner special rule), (3) shore (sand / water). Pairs that never meet in the original (e.g. lava / rug): hard edge, a similar seam recoloured, or a generated soft blend - shown to the user when the case comes up.
- Seam survey (scratch lktest/boden/saum/paare.py + paare.png): 102 pairs of flat grounds meeting with a seam of >= 1 cell. Most common: grass / dirt path (many areas, own colourings), dark / light grass, grass / flowers, water / stone quay (Ryuma lighthouse); false hits = roofs / walls at floor height (filter). User 2026-12-11: hits 3 (throne room 51), 11 (lake shrine 316, olive-gold diamond border), 29 (KN cave 163, red pattern) and 40 (swamp shrine boss room 28, PURPLE rug) are RUGS whose border lies ACROSS the cell border (two cells), unlike the house rugs (border inside the edge cell). For the corner method a rug and a seam are the same thing (material / floor pair; the original decides where the border pixels lie), so one method covers both. No sand / water pair at the same height (water lies lower: an edge, not a seam; check with the shore).
- CORNER METHOD first test (scratch teppich/dual.py, paint_dual.py; 451 path): every quadrant of every cell NEAR the material uses the 4-cell pattern around its corner (self, side neighbours, diagonal), sources include the grass cells beside the path (no height step around, away from objects). LESSON: the material cells must be classified by the cell MIDDLE (center=True), not 'any dirt in the cell' - else the material edge wanders between 2 and 3 columns and the pieces do not fit (stepped, ragged edges). With the middle rule: straight edges with the original's thin light fringe line (side-by-side with the original), all 56 corner patterns needed by the test shapes exist in 451. Corner patterns the original never shows (path ENDS in the grass; one odd cell among the 4 = 1 material or 1 floor) are composed from the two straight edge pieces: the piece whose border is nearer (u < v -> border x = Kx, else y = Ky) - removes the hard notch at the plus arms; a 1 wide strip then reads as a narrow trail. User 2026-12-11: 'moeglichst wie im Original' -> corner method stays; the path brush should paint >= 2 cells wide like the original (proposal).
- SHORES (2026-12-11, scratch lktest/boden/ufer: strand.py picture survey of all rooms for sand next to water + ufer_kandidaten.png): in the original water is nearly always OUTSIDE the walkable height map (painted background) and the land meets it with a small STEP: a bank face down to the water (Ryuma 610 sandy earth bank, Destel 726 stone-rimmed channels with bends, Mercator 636 grass bank, docks 641 stone quay), i.e. an edge like the terrace walls, not a flat seam. A flat sand beach with a foam line exists only at Verla 467 (one shore direction) and a tiny one at 451. -> Shore = water as a LOWER ground + bank pieces per set (like the Destel terrace pieces), cut from the original per land type.
- DESTEL CHANNELS (2026-12-11, scratch lktest/boden/bach: bach3.py + teppich/dual.py; NOT finished): V: the channel WATER is drawn in FG on the LAND plane (height 5; cell outlines at 5 lie on water and bridge), HM height 4 is collision only -> visually a flat painted groove, handled with the flat corner method on the land plane. Material cells = connected groups of blocked height-4 cells that show blue somewhere (walls / rock at height 4 show none; the cell middle is NOT usable: a 2 wide channel shows only a narrow water strip, max 93 / 224 blue at any plane); bridges = walkable height-5 cells with channel on both sides -> holes (never sources); the rug rule 'fill enclosed holes' must be OFF (meadows between channels). Result: channels with water + bank face, junctions and corners come out; FIXED the cross stripes on arms along one axis: in a 2 wide channel the 4-cell corner of the inner quadrants is 'all water' for BOTH directions, so it took a piece of the channel running the other way (water strip across). The corner method now looks at the cell's whole 3 x 3 neighbourhood first (112 patterns in 726; dual.py dsrc9, use9=True), the 4-cell corner only as fallback. Checked against the original side by side (junction, ring corners; bach_vergleich2.png): continuous water strips in both directions, junctions and corners like Destel. Clean-up after the user's look (2026-12-11: 'hellgruener Saum ... wo ein Blumenbeet liegt'): sources are ranked by a DENSE check of their 5 x 5 surroundings for thatch (216, 108, 36), dark wood (144, 72, 0) and bed blossoms (252, 180, 0) (bach3.dense_bad, R=2; the bank earth is (180, 108, 36), colour-picking by sparse samples missed roof corners); a land quadrant whose 3 x 3 sources are all such cells uses the clean 4-cell source; and for LAND quadrants only the bank itself is copied - sampled grass / bed colours keep our ground (land_lip_only), because in 726 the land on one side of the x-running channels is ALWAYS bed or rock (no clean example of that bank side exists). Result (bach_vergleich3.png): no roof, blossom or hedge pixels, front and back banks like the original. NOT YET: moving water (still frame), the editor brush (2 wide like the original).
- Seams stay REPLACEABLE (user 2026-12-11): every seam piece is stored as picture AND as a material MASK (per pixel: ground A or B); the graphics-pack template exports seams as their own files (Seams/<A>__<B>/...); a pack that replaces a ground but not its seams gets the seam composed from the NEW grounds through the original mask (never original pixels left in a seam). MOD_WORKSHOP_PLAN 8b.
- Room names: docs/ROOMS.md (landstalker-lib) names 596 of the rooms; the others (e.g. 424, 481, 492, 496, 547, 576, 665, 676) have no name there yet -> own names from observation.
- IN THE GAME (2026-12-11 later, headless pictures only, LK_MODWS v33): (1) FILL GROUNDS: roomkit/grounds.json (33 seamless fills: key, label, card, group, area, origin, source room, pattern [BG, FG]) -> tools/roomkit_cat.py cuts them from the player's ROM into build/roomkit.cat section GRN2; room files get "grounds": [[x0, y0, x1, y1, "key"], ...] (later wins). tools/ownroom_compose.c draws a ground on every pixel whose ray hits that cell's TOP (also the top of a wall piece: clean edge along the cell edge); pattern phase = (X - h, Y - h) of the screen block = by cell, same on every height (checked 1, 2, 3, 5, 9). An exit look wins over a ground. Rooms without grounds compose byte-identical (own_test_900, nymph_village_draft6, terrace_test, stairs_test). The Python composer does not know grounds yet. (2) EDITOR LOOK A2: tools/modws/roomed.c lk_re_page = top bar (room list, name, undo / redo, Height, 'Test room START'), tool rail, canvas, 'Selection' panel, drawer with tabs Grounds, Walls & heights, Objects, Stairs, Exits, Figures; Grounds = 'Recent' + 8 group cards, water / swamp = ONE card with variants (arrows, wheel); SELECT = 'Show all' (2 columns, area filter chips, pad: left / right ground, up / down group, Y next area, A take, B close). Test aid LANDSTALKER_REPAD 'zoom,area,listrow,height[,kind[,group[,all]]]'. (3) SMOOTH FONT in the Rooms tab: tools/wsfont_aa.py -> lang/ws_aa1..4.dat (Noto Sans / Noto Sans CJK, 4-bit alpha, 'WSA1'), missing letters fall back to Galmuri; licence lang/OFL-NotoSans.txt, shipped by the packaging scripts. Missing: animated water / lava, grounds with borders (rugs, path, Destel channels), 'Recent' not saved between sessions.

- MOVING WATER + BUG TEST (2026-12-11 night): MOVING WATER + BUG TEST of the editor look A2 (commits d73e883 + dd2e3ed; headless / dummy-window pictures, NOT played by the user). (1) BUG TEST with a scripted aid in tools/modws/roomed.c: LANDSTALKER_RESCRIPT = editor steps, one per page pass, ';' separated (U D L R A X Y B SEL START R2 R3 L3, L2U/L2D/L2L/L2R, k<scancode>, c<x>,<y> / r<x>,<y> left / right click at a LOGICAL point, v<x>,<y>,<d> wheel, s<name> = picture re_<name>.png into LANDSTALKER_SHOT_DIR once the composer is idle, Q = close; k41 Escape does not reach lk_re_back in the runner, use B); LANDSTALKER_RESIZE=WxH = page size (the dummy window is 1024 x 717 = 512 x 358 logical); LANDSTALKER_WSTAB=n (tools/patch_modws.py) opens the workshop on tab n (5 = rooms). Recipe: SDL_VIDEODRIVER=dummy LANDSTALKER_ROOMEDIT=1 LANDSTALKER_WSOPEN=200 LANDSTALKER_WSTAB=5 LANDSTALKER_RESCRIPT=... (+ run-folder copy with its own mods dir, LESSONS 9 'test method'). Fixed: narrow windows (512 logical) overflowed the drawer (Recent shrinks / disappears, group cards shrink, room name takes what is left, area chips wrap, Show all flattens its cards until all groups fit); SELECT did nothing while drawer / room list had the pad focus; the drawer group did not follow a ground chosen by picker / Show all / Recent; a filtered Show all showed a variant of another area; SELECT from 'Walls & heights' lost the chosen ground (re_tocat keeps it); only 2 Recent cards on the Deck width (now 3, cards shrink to 47); tool / layer icons dark-on-dark (re_icon_ink). (2) MOVING WATER (LK_OWNROOM v15): the 10 water grounds use their source room's animated tiles (AnimatedTilesetData $009E1C via LoadAnimTiles $009D36: 2..3 frames, delay 8 (tileset 17), 20 (tilesets 0, 3, 13), 24 (tileset 14)); tools/roomkit_cat.py renders every frame's blocks into catalogue section GRN3 (= GRN2 + per ground u8 frames, u16 delay, blocks of frames 1..); tools/ownroom_compose.c records the water pixels nothing covers (stairs / elements clear them) and lkr_anim_px redraws them when a ground's frame changes: in the game once per game loop pass (patch_ownroom.py hook on $001788 ProcessControlScript, as GameLoop -> sub_9DBC), in the editor at 60 steps per second (SDL ticks). The original steps the frame every `delay` GameLoop passes (counter 0 .. delay-1; tools/romgfx.py docstring corrected, it said delay + 1); GameLoop runs once per frame (SlowDown = 0 in the US header). CHECKED: own room 1100 (water_1 + flagstones) in the game, shots every 4 frames: water changes every 8 frames; editor canvas moves between two pictures; rooms without moving grounds compose byte-identical. Lava: the Verla lava (room 267) is static in the original too; the only palette-rotated magma is room 524 (CheckAndDoLavaPaletteFx $0025C6: CRAM colours 8 / 9 of line 0, every 16 VBlanks, 8 steps from LavaPaletteRotation $00260E) = a possible later 'Magma' ground. Moving water is walkable floor in own rooms (no water collision yet). Game test recipe: GENRECOMP_INPUTSCRIPT=~/Project-Friday-Test/massan.txt LANDSTALKER_ROOMKIT_CAT=build/roomkit.cat LANDSTALKER_OWNROOM=<room.json with "room": 1100, "start"> LANDSTALKER_WARP=1100:20.08,24.08 LANDSTALKER_WARP_AT=1150 LANDSTALKER_SHOT=1300,1304,... SDL_VIDEODRIVER=dummy.
- BORDER GROUNDS IN THE GAME (2026-12-11 late night, headless / dummy-window pictures only, NOT played by the user; commits 7a59ef8 + words commit): the approved scratch recipes moved into tools/roomkit_border.py (own code, no PIL): Mat (rug method: material = cells whose quadrant centres show the seed's interior colours; quadrant pieces by side / side / diagonal neighbour; inner corners = nearer edge piece), Dual (corner / dual-grid method for the path: the 4 cells around each quadrant's corner, fringe reaches into neighbour cells, path ends = nearer straight edge), Carpet (throne room 51: any red quadrant centre, connected piece on heights 6 / 7, step cells no sources, carpet palette + neighbour-pixel fallback for the grey dots of FG $04A), Channel (Destel 726: blocked height-4 groups with >= 30 % blue cells, bridges = holes, 3 x 3 neighbourhood keys (use9), sources near thatch / dark wood / bed blossoms last (dense 10 x 10 sample), land quadrants copy only the bank: grass and white tuft pixels = our ground; 'use9 + dense_bad + land lip with white tufts' was found by comparing with the approved bach3_test.png, the rest of the difference is only which water texture cell was sampled). roomkit_border.table() evaluates a material ONCE for all 512 3 x 3 neighbourhoods x 4 quadrants (pixel order QPIX: per quadrant the cell-top pixels by screen offset, 64 each; C twin lkr_qpix); identical quadrant pictures are shared (14..66 per material, all materials ~10 s). Catalogue section GRN4 (= GRN3 + kind byte: 0 fill, 1 border -> u16 picture count, [4][512] picture numbers, pictures of 64 pixels). tools/ownroom_compose.c: per top pixel the cell's own border material, else a neighbour's that reaches over (path fringe, channel banks), lkr_bpix. New grounds in roomkit/grounds.json: Dirt path (Tibor 451, group earth) + Tibor grass (451 block 231, the path's own grass), Green / Red / Orange rug (683 / 673 / 685) and Throne carpet (51) in the Carpet group, Channel (Destel 726, group water; on the default ground = Destel grass). Checked: test shapes (rectangle, 1-wide strip, L, ring with hole, plus) equal the approved scratch pictures except the base ground; rooms without border grounds compose byte-identical; editor: group Carpet with 4 cards (thumbnail = 3 x 3 patch drawn like the game), a rug painted with the rectangle tool; in the game an own room with path + red rug (+ channel) shows them (shot). build.sh also rebuilds the catalogue when tools/roomkit_border.py or tools/romgfx.py change. NOT yet: the channel water does not move (tileset 7 has animated tiles; only the fill waters move), rug palette variant (668), seams between two different fill grounds (pairs), water collision.

## Open
- How the gates name their target (signs, a sister who explains, both).
- 10 trees: one gate each, or one gate for the two Greenmaze trees.

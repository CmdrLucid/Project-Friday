# Room map (MODERN_IDEAS (B), started 2026-10-31)

User wishes: own room map (not the island map), location only (no 'where to go next'), Landstalker style, full resolution. Status (2026-10-31 late): v12 / roommap v17 (river passages blue), v11 / roommap v16 (door sides from the door cells' floor type), before that v10 / roommap v15 (route search, scrolling, floors on L1 / R1) built on dev (NOT in release v1.5.0, which has v3 / roommap v4 as experimental, off by default); user check of v4 open.

## How it works
- **Data (build time, from the player's ROM, never in git):** `tools/roommap.py ROM build/roommap` (step of build.sh, also run by firstrun.py; ~2 min on all cores the first time,
  skipped when up to date; thumbnails have their own stamp). Writes `layout.txt` (areas, rooms with floor / grid cell / visited bit / floor bbox, connections, variants) and
  `thumbs.bin` (every room drawn from the ROM by `romrender.py`, shrunk to 112 px wide, RGB565). The game finds it at `<exe dir>/roommap` (`LANDSTALKER_MAPDIR` overrides).
- **Areas:** region = room name prefix from `docs/ROOMS.md` (multi-word prefixes listed in `MULTI`), unnamed rooms take their neighbours' region; area = connected rooms of one region.
- **Why schematic:** placing rooms by their door cells (connection records `$11CEA2`, x1/y1 -> x2/y2) overlaps them badly even with the best +-3 cell shift per door (tested on the
  Swamp Shrine: 8 conflicts, rooms on top of each other). So: 2:1 grid, one cell per room, neighbour in the direction of the exit = the edge of the room's walkable floor
  (height map cells with type nibble != 4) the door cell is on (NE = -y, NW = -x, SE = +x, SW = +y); taken cells: nearest free cell around the wanted one (v2).
- **Floors:** connection extra bits 10 / 20 = staircase, record order = lower room first (Mercator armory 0F -> 1F -> 2F, castle 1F -> 2F hallway, lighthouse 2F -> top).
  Swamp Shrine = 3 floors (13 / 13 / 3 rooms). One floor shown at a time.
- **Visited:** the game's own bits `g_RoomVisitedFlags $FF10C0` (SetRoomVisited `$00293C`, bit number from `RoomVisitedFlagLookup $00C74E`, up to 641; saved with the game).
  Only visited rooms and the current one are drawn.
- **Runtime (`tools/patch_roommap.py`, LK_ROOMMAP v1):** binding 'Map' (Options > Keybindings, pad L4 = PADDLE2, key M). Opens only in a map room (own renderer frames running,
  room known). Modal loop inside platform_poll_events: game + audio paused, D-pad / L / R = floor, B / Start / Esc / M / the binding = close, waits until the closing press is
  released. Drawn into an ARGB buffer at output size (gold-framed dark blue panel, area name, FLOOR n / m, cells with the room pictures 1.5 x the cell, passage bars, stair
  triangles, current room gold, Nigel = blinking red dot from `$FF5400 / $FF5401`), blended over the dimmed game picture before the OSD.
- **Test aids:** `LANDSTALKER_MAPSHOT=frames` (PNG of the map as it would open, also headless; `LANDSTALKER_OSHOT_SIZE`, `LANDSTALKER_MAPSHOT_FLOOR=n`, `LANDSTALKER_MAPSHOT_ALL=1` = all rooms).

## v2 (2026-10-31, after the user's first try)
- **v1 HUNG on the Deck** (user: map opened, could not close, not even leave fullscreen; the process had to be killed): the modal loop waited for SDL controller EVENTS, but
  LK_PADTHREAD switches controller events off (SDL_GameControllerEventState(SDL_IGNORE)) and reads the pads on its worker thread. v2 polls `lk_map_pad()` (input.c: the worker's
  button copy + left stick, kicks the worker every pass; bit 31 = the Map binding's pad code); any new button except up / down / L / R closes; keyboard keys still by events.
- **Dungeons only** (user: 'Mercator wirkt viel zu durcheinander mit den ganzen Innenraeumen, lassen wirs lieber bei Dungeon-Karten'): `DUNGEONS` in roommap.py (Swamp Shrine,
  Mercator dungeon, Knight / Nole areas KN_*, Lake / Waterfall shrines, Thieves' hideout, Destel well, Mir tower, Verla mines, Massan cave, crypt, Greenmaze, Helga's hut, Tibor,
  Ryuma lighthouse): 31 areas, 504 rooms. Elsewhere the button shows 'NO MAP HERE' ('KEINE KARTE HIER') for 1.5 s.
- Headless: mapshot in room 5 (rec_20261024_1818 frame 11645) = Swamp Shrine floor 1 / 3; Mercator = no map. The modal loop itself can only be tried on the Deck.

## v3 / roommap v4 (2026-10-31, user recording rec_20261031_1141, KN_LABYRINTH 355 -> 356)
- User: 'I leave the first room south-east, the map hangs the next one north-east' + 'the picture runs over its box'. Cause 1: the height map cells from romroom.arrays are
  12 cells off the game's cell coordinates (the game puts the height map at (12, 12); connection records and Nigel `$FF5400` use the game's cells), so the exit side was judged
  on a wrong footprint (355: door (30, 25), footprint x 5..18 -> now 17..30 = SE). Fixed in roommap.py footprint() (v4); Nigel's dot uses the same frame now.
  Cause 2: the picture was 1.5 x the cell: now as wide as the cell, its bottom on the cell's bottom corner, clipped to the cell diamond (walls cut at the top, LK_ROOMMAP v3).

## v4 / roommap v5 (2026-10-31, user: 'connections where there are none' in the Swamp Shrine)
- Cause: rooms with several doors on one side (room 5: NW to 10, 7 and 0) cannot be shown with one cell per room; pushed neighbours got long diagonal bars across other
  rooms. Geometric placement per floor re-tested (stairs removed): still 10 loop conflicts / 585 overlapping cells, so it stays schematic.
- Now: each room = box of W x H grid units (8 cells per unit, floor proportions); a neighbour is put against the side of the door, shifted along it so that both door
  points meet; stairs put the upper room over the door on the next floor; taken places: slide along the side, then push outwards. layout.txt R lines + 'W H', E lines + both
  door points (local units x 10). Drawn: framed boxes with the room picture clipped inside, a gold door mark at every door, a connector only between doors that really meet
  (<= 0.8 units apart; dungeon loops do not fit the grid), stair triangles at their doors, Nigel inside the box.

## v5 / roommap v7 (2026-10-31, user: 'a door leads south-west into nothing'; 'the pictures look pixelated, schematic would be better')
- Doors that did not meet: 151 of 512 pairs (loops). Placement v6/v7: floors first (walk over the stairs), then always the unplaced room with the most placed
  neighbours, at the free spot with the smallest total distance to ALL placed neighbours' doors: 143 of 516 left (Greenmaze 34, KN cave 26, Mir tower 18; Swamp Shrine 8).
- Drawing: doors that meet = gold connector; doors that do not meet = the same small NUMBER at both doors (classic dungeon map trick, no line across rooms);
  doors / stairs to rooms not visited yet are not drawn (no door into nothing). Rooms = schematic raised slabs (slate top, light back edges, dark side; current room gold);
  no room pictures any more (roommap.py makes them only with --thumbs; build ~2 min faster). Count tool: /tmp/rm/unmet.py (pairs not meeting per area).

## v7 / roommap v8 (2026-10-31, user: 'schematic, proportions need not be right, the doors must fit'; 'door 4 at the back goes into nothing'; 'the long door at the long room looks odd')
- Boxes sized by DOOR COUNT, not by the floor: at least 2 x 2, as long on a side as it has doors there; each door has its own unit slot on its side (order of the real door
  positions); a neighbour is placed so that both slots face each other exactly. Floors first (one walk over the stairs from the area's first room: some areas' stairs contradict,
  a random start gave the Swamp Shrine 4 floors), then 60 randomised placements per area (most-linked room next, free spot with the fewest missed doors / smallest door distance),
  the best one wins; no free spot = nearest free spot ring by ring (a far fallback once zoomed the whole map to nothing). 18 s for all areas.
- Doors that do not meet: 136 of 520 (Greenmaze 25, KN cave 22, Mir tower 21; Swamp Shrine 3 on floor 1); 300 trials gave only 3 fewer. They get a round numbered badge a little
  inside their own room at both doors (two doors on one spot stay readable) + legend 'SAME NUMBER: CONNECTED DOORS' (font has no '='); doors <= 0.6 apart get a door piece.
- Stairs = white triangle in the middle of the room, shown once the other end was visited. ~/Karte_Entwurf4.png = Swamp Shrine floor 1.

## v8 / roommap v11 (2026-10-31, user: 'why does door 1 connect to door 2?')
- Cause: a room placed against another one but shifted by a slot, so its door lay on a FOREIGN door / wall of the neighbour (150 such 'false contacts' over all areas).
  v9: false contacts are forbidden first (key = false contacts, then missed doors, then distance): 0 left, but missed doors rose 136 -> 187.
- v10: two doors that face each other on one straight line with no box in between count as CONNECTED (a corridor); new boxes must not cut existing corridors.
  v11: corridors must not cross (an X looked like a junction). Result: 533 door pairs, 439 connected (touching or corridor), 94 numbered; Swamp Shrine floor 1: 3 numbered pairs.
  E lines got a last field (1 = connected); the map draws a straight gold corridor for those, numbered badges for the rest. Layout time 52 s (60 trials, all areas).
  Count tools: /tmp/rm/falsecnt.py (false contacts), awk on the E lines (connected / numbered). ~/Karte_Entwurf5.png.

## v9 / roommap v14 (2026-10-31, user: 'longer bridges could line things up better; then the D-pad / stick must scroll, not everything fits')
- Longer search range alone (KMAX 8 / 14 / 20): no gain (94 / 98 / 97 numbered). The gain came from (v13) pulling the finished layout apart by one unit at every box
  edge (start edges map with 'lines <= x', end edges / doors with 'lines < x': touching boxes get one unit between them, order kept, doors stay face to face) and
  (v12) bent corridors L / Z / U for the pairs still apart, through the new lanes, touching no other box and crossing no corridor.
- Bugs found with a checker (corridor through a box / diagonal segment): the expansion of each area overwrote the mapped doors of all earlier areas (v13 fix);
  two rooms joined twice (two doors, or door + stairs) shared their door data (keyed by the room pair) -> v14 keys every connection by its index. Checker: 0 problems.
- Result: 533 pairs, 451 connected (touching, straight or bent corridor), 28 bent, 82 numbered; false contacts 0. Swamp Shrine floor 1: one numbered pair.
- Runtime LK_ROOMMAP v9: a readable minimum scale (panel height / 16 per unit); bigger maps scroll with the D-pad / left stick / arrow keys (start: current room in the
  middle, limits keep content on screen, gold arrows at the frame where more content lies), floors on L1 / R1 (+ PgUp / PgDn), content clipped to the frame, bent
  corridors drawn from the E line's bend points. Test aid LANDSTALKER_MAPSHOT_PAN=x,y. ~/Karte_Entwurf6.png.

## v10 / roommap v15 (2026-10-31, user: 'the two 1-doors could be joined too')
- Route search for every pair still apart after the L / Z / U pass: half-unit grid in the lanes between boxes, cost = length + 6 per bend (fewest bends first), never
  through a box, never on a cell of another corridor (so no crossing), at most 8 bends, shortest pairs first. 484 of 533 pairs connected, 61 bent (33 with > 2 bends),
  49 numbered; checker 0 problems. Runtime LK_ROOMMAP v10 reads / draws up to 8 bend points. Swamp Shrine floor 1: no number left (~/Karte_Entwurf7.png).

## v11 / roommap v16 (2026-10-31, user recording rec_20261031_1743: 'I go through the door top left, the map leads into a room on the left')
- KN cave 165 (variant 166) -> 170: door cell (18, 17), footprint x 17..46 / y 15..35: side() took the nearest footprint edge (NW 1 < NE 2), but the door is in the NE
  wall next to the corner. Door cells carry their exit direction as FLOOR TYPE (low byte of the height map cell & $3F, ProcessFloorType $00603C: 01 NE, 02 SE, 03 SW,
  04 NW); the walk-in end of 663 of 788 door connections has one, and 206 of them had been judged on the wrong side. door_side(): own floor type, else the partner's
  (opposite), else the sum of both ends' edge distances. 483 of 533 door pairs connected (was 484), crosscheck / false contacts 0. Data only (no binary change).

## v12 / roommap v17 + LK_ROOMMAP v11 (2026-10-31, user: 'the room has 2 doors top right, your picture shows 3 exits')
- The third 'door' of KN cave 165 (-> 167) and the second link 163 -> 165 lie on the RIVER (cells with byte 0 bit 4 = raft track, type nibble 5; end cells floor type 0D):
  connection records for the raft ride, not doors. roommap writes 'W k' lines (E line k is a river passage; 3 in the whole game: 163-165, 165-167, 498-169), the runtime
  draws their corridor / badges blue (0xFF58A8F0) instead of gold. Mapshot rec_20261031_1743 frame 2700: 2 gold exits NE + 1 blue.

## LK_ROOMMAP v12 (2026-10-31, user: 'not clear in the UI that the shoulder buttons change the floor')
- Top right in areas with several floors: 'L1  FLOOR n / m  R1'; a button is dark when that way ends (lowest / highest floor). Mapshot Swamp Shrine room 5 (rec_20261024_1818 frame 11645).

## Open / ideas
- User look at it on the Deck (style, size, button). Town interiors are in the town's grid (no 'inside' grouping yet). Mercator outdoors shows as floor 2 / 3 (houses with cellars).
- Area names are the library identifiers (MERCATOR, SWAMP SHRINE); own display names / German later if wanted.
- **Brainstorm 2026-11-14 (user: 'Laufrichtung manchmal nicht passend, Lesbarkeit, Groesse in grossen Dungeons'; nothing built yet, dev 5564c19):** mock-ups in ~/Project-Friday-Test/Mockups/dungeonkarte (mock.py reads build/roommap/layout.txt). (1) A STRICT layout (neighbour only exactly in its door direction) fails: Greenmaze 25 of 63 links impossible, long cross lines - Landstalker rooms do not fit together. (2) The good one: keep today's layout (doors already on the correct box side) but draw it TURNED like the game picture (x' = x - y, y' = (x + y) / 2: NE = up-right, NW = up-left): door directions then match the walking direction on screen. Plus: plain room tiles instead of pictures, current room gold + Nigel dot, stairs triangles, unexplored exits as a stub with '?', two zoom levels (overview of the whole floor, detail around Nigel). Ideas not drawn yet: icons (chests, locked doors, boss, save statue, Friday's goal), floors as a stack, collapsing chains of pass-through rooms in the overview.
- **Brainstorm 2026-11-14, part 2 (user: 'so viele und lange Verbindungen, egal in welcher Ansicht'):** v3 mock-up (only links <= 2.5 units as lines, the rest as letter pairs) does not help: Greenmaze = 20 lines + 43 letter pairs. Whole-floor maps of the maze areas stay crowded whatever the drawing. v4 = LOCAL MAP: the current room in the middle (turned like the game), its direct neighbours as tiles at their doors with '+n' = their further exits; reads at once even in Greenmaze (gruen_v4_nah_a.png). Ideas around it: D-pad steps the preview to a neighbour (walk the map room by room), '?' for unvisited neighbours, room pictures in the tiles, the whole-floor map only as an optional second view (overview dots, no doors).
- **Brainstorm 2026-11-14, part 3 (user: local map loses the overview):** v5 = WHOLE FLOOR always visible (turned like the game) but links GRADED: all links thin and faint, the current room's links bright and thick, its neighbours' links medium, neighbour rooms lighter; a cursor (D-pad) would move the highlight to any room. Mock-ups gruen_v5_gestuft_a/b.png, sumpf_v5_gestuft_a/b.png. Possible add-ons: a better layout pass that shortens links (force / stress layout keeping door sides), unvisited = '?', path to a chosen room highlighted.
- **Refined mock-up v6 (2026-11-14, user: 'besser ja' -> 'verfeinerter Entwurf'):** ~/Project-Friday-Test/Mockups/dungeonkarte/mock2.py. (1) Re-layout by annealing on today's boxes (40000 single-unit moves; cost = Manhattan length between door stubs + 12 per door that would point away from its partner + 400 per box overlap (1 unit gap) + 0.08 * distance to the floor's centre, which keeps stairs-only rooms in place): total link length Greenmaze 546 -> 319, Swamp Shrine floor 1 85 -> 27, 0 overlaps; links drawn as door stub + one bend. (2) Unvisited exits = stub + '?'. (3) Path to a chosen room (BFS over visited rooms) in turquoise, target outlined + 'ZIEL'. Graded links as v5. Pictures gruen_v6_alles / _erkunden, sumpf_v6_alles / _erkunden.
- **Rule (user 2026-11-14: 'nicht ZIEL schreiben, sonst Probleme mit den Sprachen'):** the map shows SYMBOLS, not words: target = a small flag, stairs = triangles, unvisited exit = '?', current room = gold + red dot. Only the area name and the floor number are text: the area NAME comes from the language files (decision user 2026-11-14: 'Sprachen'; one name per dungeon area in every language: de / en / en_tone / fr / ko / ja, ~20 names; fonts as the dialogue), the floor as a number. Mock-up v6 updated (flag).

## LK_ROOMMAP v13 / roommap v18 / LK_RMNAMES v1 (2026-11-14, user: 'passt, baus ein')
- Built as in mock-up v6 (see the brainstorm entries above): re-layout, graded links around the selection, D-pad selection, A = flag + turquoise path, '?' at doors to unvisited rooms, symbols only, dungeon name in the language (own font). Controls: D-pad / stick / arrows = selection, A / Enter / Space = flag on / off, L1 / R1 / PgUp / PgDn = floor, B / Start / the Map binding / Esc / M = close.
- NOTE: the old map was already drawn isometric (LK_RM_PX = (u - v) * S); the 'today' pictures of the mock-ups were drawn axis-aligned and overstated the direction problem.

## Music while the map is open (LK_MAPMUSIC v1, 2026-12-02)
User: 'könnte man die Musik weiterlaufen, wenn unsere Karte offen ist?'. tools/patch_mapmusic.py: the map loops (world map and the old area map) no longer pause / clear the audio device; while the map is open bus.c lk_snd_idle_frame() runs SOUND-ONLY frames (Z80 driver + FM / PSG, no 68K) in the game's frame structure: from the VBlank line where the game waits to the frame end (audio rendered + queued, every sound clock rebased by the frame length like a normal frame end) and back to the same line with the driver's VBlank interrupt; the 68K clock and lk_clk are put back after each. The loop keeps about 6 frames queued. Closing continues without a jump; the music has simply gone on. LANDSTALKER_MAPMUSIC=0 = the old silent map; test aid LANDSTALKER_MAPMUSIC_TEST=F:N (N sound-only frames at frame F, also headless, with LANDSTALKER_WAV). Checked: without the map WAV + checkpoints byte identical to before; 300 sound-only frames in room 556 = 5 s of music at normal level, no step at the seams, the replay's checkpoints afterwards identical (the game logic does not see it).

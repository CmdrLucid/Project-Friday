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

## Open
- How the gates name their target (signs, a sister who explains, both).
- 10 trees: one gate each, or one gate for the two Greenmaze trees.

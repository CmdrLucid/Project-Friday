# Area PALACE (115 .. 138, 170, 173): state, facts, open points
Reader palace.py, stone and gold lib/palacekit.py (measured on the enlarged picture of 170), builder recipes/areas/palace.py (`palace_rooms`), game areas/palace.gd (on top of labyrinth.gd). Facts of the original and the finale: collected by a helper in lktest/aussen/palast/fakten.md (2026-12-27, to be checked).
- Built and started without an error 2026-12-27: all 26 rooms. NOT live. Picture for the user: lktest/aussen/kazalt/AKTUELL_palast.png (his OK for the look is open).
- Blocked cells lower than the drawn wall are floor or blocks he may not walk on (red bosses, plinths, ledges); only the highest blocked ones are wall.
- The scene of 170 begins by itself (seen on a picture: the princess stands before the plinths), not looked at in full.
## Open (first evening; the look is replaced, see below)
- Walls of one room should end at one height (119 has one that sticks out). What surrounds the rooms is black: build it out like the other shrines. Columns under the galleries (125 126 137 138) are drawn, not built.
- No model / fight yet: types 153 (122), 155 (130 134), 170 (121), 171 (119). Doors, puzzles, falls: not tested.
- 111 112 113 (arenas), 114 (hall of pillars): not built. Nole, Gola, scenes, ending: not built.
## What opens the way (read by the lead 2026-12-27; corrects finale.md section 1)
- Flag 56.6 is set by a TABLET: character script $70 (text $013C, "after a great slumber ..."), one of the two speakers of room 134. So the side branch 122 -> 123 -> 126 -> 125 -> 131 -> 137 / 138 -> 136 -> 135 -> 134 IS needed: only then the lifts appear in 115 (program 860), 123 and 125 (861).
- The doors between 115 118 119 120 121 114 are stone doors that open in six to eight pictures (TileSwaps $00512C, the last one frees two cells of the height map): 115 -> 118 (cells 11,19 11,20) at the end of the ride on the lift, every time; 118 -> 119 when he comes near (cell x 9, flag 53.1); 119 -> 120 when Quake is beaten and he stands at x 5 (52.4); 120 -> 121 near (52.7); 121 -> 114 Spinner beaten, x 5 (52.5).
## LOOK (user 2026-12-27: 'mehr Gold, Juwelen und Prunk ... eine Umgebung aehnlich wie in der Gruft, mit so einer kuppelartigen Decke'; then: 'Die Juwelen sehen aus wie bunte Kuegelchen')
- Surroundings = the crypt's (cavern.py LOOKS["palace"], `_halls` / cavern.gd `_vaults`): golden masonry goes on round the room, a midnight blue vault with golden ribs above it. No treasure below these rooms since 2027-01-02 (only at the last fight, finale.gd `HEAPS`).
- Walls (palacekit.dress): golden pillars with foot and capital, base and frieze with stones, skulls and winged emeralds by turns, bowls of fire on every second pillar; steps end in golden rails.
- JEWELS ARE CUT STONES: `stone_at` / `cab` (octagon, step cut, lozenge, drop; facets told apart by five tones of one stone; setting with claws). Never a smooth coloured blob. Triangles: 160 000 to 290 000 a room.
## State (2026-12-27, night): the way to King Nole can be played
- By robot, room by room: 122 <-> 117 / 115 (plates in the floor; he arrives on a board that melts away), 131 gates, 135 (golems walk on to the plates one after the other, the bones before the ladder fall), 134 (boulder: niches to dodge; tablet sets 56.6), 125 -> 123 -> 115 on the falling lifts -> the high door -> 118, Quake in gold (171), Spinner in red (170), all five stone doors, 129 chain of four plates.
- Found on the way: ResetToInit also restores the direction (acts.gd `dir0`, so far only for the balls of the palace); golems (189, 190 here) press plates (labyrinth.gd `_ball_on`).
- Proven by robot later that night: 116 (seven mimics -> plate 17.2), 128 (17.3), 132, 136 -> 137 -> 138 (138: the golem on the ledge stood inside the rock when he woke, repaired in see.gd: the leap out of a niche belongs to 284 / 286 only), chests 122 (Life Stock) 125 (EkeEke) 127 (Dahl).
- 126: beat the lizards -> vase; carry it round the walls to the pillar, THROW it on to the pillar (on the plate, 144 high; 1.1 -> the platforms run), up the LADDER on its east side, take the vase, platforms 4 -> 6 -> 7 -> 9 -> north ledge, vase on the plate (1.0) -> the gate to 125 stays open. Robot jobs `board:i,reach` / `ashore:x,y,reach`.
- 127: one vase as a step, from on top of it the other on to the high plate (40): dungeon.gd `_lay_spot` counts what lies up to 31 over his feet; then the step before the ledge with the chest.
- Not done: one run through the whole palace in one go.

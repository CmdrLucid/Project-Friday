# Area 'thieves': the thieves' hideout, rooms 184..226, and the landing stage 183

## STATE / NEXT STEP (kept current)
- All 43 rooms are read (`thieves.py`); builder `recipes/areas/thieves.py` + kit `lib/thieveskit.py` run for both graphics; script `godot/areas/thieves.gd` runs (ladders between rooms, lift, following balls, raft, scenes: written, NOT yet proven).
- Built: 184 187 190 193 (first look), 188 189 194 195 198 199 201 202; running: 203..222 (green rooms).  Looked at beside the original: 184 187 188 189 190 193.  Robot: nothing yet.
- Outdoor ground 183 and 226 built (`lib/areas/thieves_out.py`), not looked at; `godot/areas/thieves_out.gd` (183) is missing.
- NEXT: look at the green rooms (contact sheet), robot through all their doors, commit; then rock rooms 185 186 191 192 196 197 200 207 208 219 220 223 224 225; then 226, 183, Ryuma.
- Scratch and helper scripts: `~/Project-Friday-Test/lktest/raeume_agenten/thieves/arbeit` (bau.sh ROOM.. builds, shots.sh OUT ROOM.. contact sheet, pic.sh one picture, grid.py original with the cell grid, dump.py programs, maps.py cells, show.py what the reader made).

## Facts from the ROM
- GREEN rooms (tileset 5, palette 17) = the very graphic of the waterfall shrine: built with `cavekit.py`.  Rock rooms (tileset 4, palette 13) = King Nole's cave in other colours: `thieveskit.py` dresses `nolekit.py`.
- Flags: 0.3 the goddess' slab shuts the brook (219, CSA_001E) -> versions 186 193 208 220; 4.0 may go to the hideout (yes to the man of 622, script word $1420); 4.1 lithograph seen (224, CSA_0068) -> 225; 20.7 Kayla has it (225); 4.3 reward of the mayor (622, CSA_0022); 4.6 Kayla on the raft (183); 2.7 the villager of 610 told what he heard (CSA_0014 / 15); 6.1 key door 197, 6.2 key door 217; 11.0 door of 190, 11.1 door of 226, 11.2 floor of 203, 10.1 guard of 226, 13.6 fight of 212.
- Way through: 610 -> 183 raft -> 185 ladder -> 207 -> 210 213 214 -> 192 -> 194 195 215 216 222 219 (slab, water gone) -> 193 -> 196 197 199 201 202 212 (203 falls to 189, keys) 204 205 -> 206 217 218 221 -> vine 223 -> 226 (white knight) -> 224 / 225.  186 -> 187 184 190 191 Pockets' cell (needs 0.3).
- 209 and 211 exist in the ROM but no door leads there.  196: the upper ledge lies 7 cells south of where it is drawn; moved along the line of sight (`UP7`).
- Floor types: $0B ladder / vine, $0F lift, $27 door south west, $2E before the goddess.  Tile swaps ($00512C): 190, 197, 203, 217, 226 doors / floor, 183 / 185 / 186 raft.

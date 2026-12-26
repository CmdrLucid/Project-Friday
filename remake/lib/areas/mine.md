# The mines of Verla (227 .. 269, 471), area `mine`

Built 2026-12-26 (branch `agent/brunnen`).  Reader `lib/areas/mine.py`, builder `recipes/areas/mine.py` (`mine_rooms`), things `recipes/mine_things.py`, game `godot/areas/mine.gd` (on top of see.gd / brunnen.gd), surroundings `tools/cavern.py` looks `mine` and `lava`.

- **Hot and dry** (user 2026-12-26): no water, no falls, no mist, no mushrooms, no vines.  Lava in 236 249 251 252 263 264 267; far down in the dark it glows a little in the others too.  Gates of timber (`Arch_Mine`), lattice frames for the lifts.
- Way: 470 (Verla) -> 238 -> 227 -> 228 (key door 8.2 to 230) / 236 -> 471 -> 472 (Destel); 229 chests; 259 -> 247 -> 246; 237 -> 248 -> 249 -> 250 / 252; 251 -> 253 -> 254 -> 255 Slasher; 230 -> 231 -> 232 / 234 -> 233 -> 235 / 240 -> 241 -> 242 Dex -> 243 -> 245 lift -> 529 (Verla, wood road); 232 -> 257 lift -> 262 -> 263 -> 264 -> 266 -> 267 -> 268 -> 269 Marley.
- Switches open doors elsewhere (RoomGfxSwapFlags $004FEA): 15.0 249 -> 250 N, 15.1 231 -> 240 N, 15.2 258 -> 266 W; 39.5 the prisoner of 242 (once Nigel has the key, TA_72); 40.0 Marley beaten: 243 no longer caved in, the golems of 236 step aside ($019Fxx _Next17), Verla is free.
- Foremen (golden knights, type 31): 38.5 Slasher, 38.7 Dex, 38.6 Marley.  Lines CSA_00D8 .. 00DC, 013E.
- 260 and 261 are only the middle of the two shafts in the original; here the lifts of 245 and 262 / 257 go all the way (mine.py LIFT), 529 falls into 245.
- Lava takes five hearts and throws him back, not with the Fireproof Boots.  Those lie in the cave of Massan (807), not here (user); on the floor of 263 lies the Chrome Breast (192 + item $0A).
- 243 / 244: the row of cells missing in the map is the cave-in; 244 is open from the start (table entry with flag 255).
- Compared room by room with the pictures of the original (2026-12-26): single cells beside 231 242 266 taken out.  Chrome Breast taken by the robot.  Test start for the user: `~/Project-Friday-Test/Neue_Hoehlen.sh` (runs from a copy, `lktest/aussen/brunnen/spielen`, own saves).
- tools/cavern.py: under a floor the ground lies as low as the lowest beside it, else it leaned out before the lower half of every built wall (user). At the merge every cavern (also of the older areas) has to be made anew.

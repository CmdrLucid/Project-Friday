# Area BRUNNEN: the well of Destel, rooms 270 .. 290 (2026-12-26, session 21; branch agent/brunnen on lead/aussen, folder lktest/aussen/brunnen)

Files: `lib/areas/brunnen.py` (reader, through ost.py: same tileset 36), `recipes/areas/brunnen.py` + `recipes/brunnen_rooms.py` (rock of the waterfall shrine in blue, walls mossy green, hewn halls 270 284 286), `recipes/brunnen_things.py`
(Healing_Boots, Mind_Repair), `godot/areas/brunnen.gd`, look "well" in `tools/cavern.py`.  Assets of its own: `brunnen_rooms/`, `brunnen_things/`, `cavern/dun27x ..` (none for the halls).
Build: `lktest/aussen/brunnen/skripte/bau.sh N ..`; pictures by the processor beside the ROM picture: `bild.sh N,N` + `bogen.py`; robot: `scratch/weg.sh NAME ROOM x,y FLAGS JOBS` (puts `god` in front: `GOD=` for fights, enemies do not strike at an unhurtable Nigel).

## Way
726 well (shaft) -> 271 -> 273 (ladders) -> 272 (over the pit 270) -> 274 / 275 -> 276 277 278 -> 279 -> 280 -> 281 282 (Pockets) / 283 (hub) -> 284 285 286 (keys) -> 289 -> 287 -> 288 (Quake) -> 290 (goddess, vine) -> 545.
Falls: 272 -> 270, 275 -> 272, 279 -> 275, 280 -> 278.  Vines: 271 -> 726, 290 -> 545.

## Proven headless (robot, 0 script errors)
Every exit of every room, ladders and both vines both ways, all falls; the four keys by solving their rooms: 274 (three crates and he himself on the four plates), 284 / 286 (ambush out of the niches), 285 (step appears when all are beaten);
283 gates (13.0) and a key door with a key; 289 vase -> switch -> platform -> door; Pockets (41.1); Quake beaten (52.3) and the boots taken; random walks in 272 275 279 280 283 287.
Also: chests of 278 281 287, healing by the goddess and by the boots, a key door after freezing the room files.
NOT tested: the whole well in one run, chests of 275 279 280; no pictures of the running game (light, cave, arches), frame rate.

## Flags
8.4 283, 8.5 289, 8.6 288, 8.7 287: key doors ($0050B8) - 13.0 the five skeletons of 283: gates open for good - 41.1 Pockets has gone - 52.3 Quake beaten.

## Facts
- Jump measured in the original frame by frame (282): up 28 in 12 frames, holding the button changes nothing; steps of 32 cannot be jumped (CheckCollisionX compares z / 16).
- Type 81 = a plate without a body here; acts.gd PEOPLE takes it for an unseen person (no area): brunnen.gd erases it there.
- Chest of 284 / 286: condition 2 counts only hostile sprites, so in 284 the chest falls down at once (bait).
- Quake = EnemyAI_StoneWarrior ($A7: health 80, attack 12, gold 100), read and then WATCHED in the running original (warp to 288, sword, RAM frame by frame, 2026-12-26): stands still until Nigel is 96 before, 32 behind or 48 beside him, then follows for good; 48 .. 128 away 7 of 1000 per pass a blow; within 32 before him half leaps, half blows.
  Blow: 15 passes hammer up at his left shoulder, 8 overhead, strikes at pass 23, box 25 ahead, the picture trembles up and down for 128 frames (9 .. 2 pixels, one less every 16) while EVERYTHING stands still, then Nigel cannot walk for 83 frames if he stood on the ground (not if he was struck or in the air).  Leap: 28 high, 24 passes, 1 unit per pass; nothing harms him in the air, it HURTS Nigel when it touches him, 128 frames of shaking.
  Struck while he walks: thrown back 32 (2 per pass), then he leaps at Nigel AT ONCE, every time (program B; `eori #$80` turns him round again, he does not flee).  Struck during a blow he goes on.  Harm = attack $0C00 x Player_Defence $100 (first clothes) = 12 hearts + chance.  (The user's own game runs with less harm: `~/.landstalker_difficulty`, do not measure hearts with it.)
- Items: pictures of graphic $23 need InvItemPal $007896.

## Ours, not as the original
- 289 (user 2026-12-26, checked in sub_18360): he sets the vase before the ledge as a step; the enemies follow him over it (whatever is at most 16 high they jump on, things too: brunnen.gd `_foe_top`), one of them treads on the switch, the platform to the door stays as long as he stands there. Tested: lizard and knight come up, lizard on the switch, through to 287.
- Quake: also strikes one or two steps up or down; a little less trembling than there (x 0.6).  Stillness, trembling, stun and full harm as in the original since 2026-12-27 (user: 'Hammerschlag laesst auch alles einfrieren, Bildschirm zittern').
- Figure = Codex's quake03, clips `remake/recipes/quake_moves.py` (Stand Walk Attack Leap Hit, both hands on the shaft); old one: lktest/sicherung/quake_alt_2026-12-26.
- Healing Boots: chosen in the menu (page Equip, row Boots, `journey.boots`); only then they heal (one heart every 341 passes of walking; there 256, he walks faster there) and are seen on Nigel (`godot/shoes.gd`: a second mesh of his own boot surfaces in the colours of the item).
- Pockets jumps from his ledge down into the passage and is gone.

## Shared files changed
areas.gd, acts.gd (AREAS), cavern.gd / cavern.py (folder, look "well"), hands.gd (content 21), menu.gd (Mind Repair, picture and name of the boots), training.gd (_boots_heal), areas/thieves_out.gd (_arrive_here: up a vine out of a shaft), rooms/out726.json (shaft of the well).

## Waits for the user
Models Healing_Boots and Mind_Repair: OK of the user 2026-12-26 ("1 ja"); Quake stays as strong as in the ROM (his word);
- Surroundings (user 2026-12-26): plain and gloomy, calm ground water close under the floors, NO water falls (not even between two basins of 287 289: a sill of stone holds each), no shafts of light (from afar they looked like falls); so it differs from the waterfall shrine.

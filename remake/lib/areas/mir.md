# MIR TOWER (area "mir", rooms 750..784): state, facts, open points

## STATE / NEXT STEP
- Reader `lib/areas/mir.py`, kit `lib/mirkit.py`, builder `recipes/areas/mir.py`, small things `recipes/mir_things.py` done; all 35 rooms were built once with them (floor, walls, what hangs on them, litter).
- Next: `godot/areas/mir.gd` (figures, conditions 60..71, scenes 139..155, warp plates, lifts, ladders, garlic, priest's goods, Miro, Mir), then groups of rooms: look at the contact sheet against the original, robot, commit.
- Scratch: `~/Project-Friday-Test/lktest/raeume_agenten/mir/arbeit`: `bau.sh ROOM ..` (read + build), `bild.sh NAME ROOM YAW PITCH DIST [START] [FLAGS]` (invisible picture), `klassik.sh NAME ROOM X.sub,Y.sub,Z [FRAMES] [POKE]` (the original game), `k_<room>.png` (cell map over the drawing), `verhalten.txt` (all programs).

## Facts
- `TriggerCutscene(n)` / `WaitForCondition(n)` are decimal here, CSA_xxxx / TA_xx of the disassembly hexadecimal (139 = CSA_008B, 60 = TA_3C).
- Miro (entity type 0) looks exactly like Nigel (graphics of the player), picture of the running game, room 762.
- 758: Miro strikes Nigel (one heart) and he is thrown back down the stairs into 751; only the garlic (chest 750, used at y <= 5) drives him away.
- Climb destinations (table $00A35A): 755 -> 751, 759 -> 764 (the lifts); fall destinations: 750 -> 756, 751 -> 755, 752 / 753 -> 750, 764 -> 759, 783 -> 781.
- Music of the tower: $02 SND_MusicDungeon (RoomMusicLUT entry 4), recorded as music/2.wav (its round is not exact: equality .82).

"""AREAS: who builds which rooms (2026-12-24, several sessions at once).  Every area has its own files, so that nobody writes into the lines of another one:
  lib/areas/<name>.py       what the READER needs (tools/dungeon_room.py): STYLE, BOX {room: (corner x, y, cells east, south, top)}, PROPS {room: [[model, x, y, z, turn, size]]}, ACTORS {room: [entities]} for the story file,
                            optional read(n, out, R, D) -> changes the finished room data (cells, kinds, runs, exits); R = roomdata.load, D = the module dungeon_room
  recipes/areas/<name>.py   the BUILDER (Blender), build(g): g = everything of recipes/dungeon_rooms.py (ROOM, D, H, KIND, save, doors, cave_floor, drawn ..); has to save Dun<ROOM>_Floor and the walls
  godot/areas/<name>.gd     extends "res://dungeon.gd": forms / fighters added in _init, conditions, scenes; <name>.tscn = the scene with this script (rooms by number: godot/areas.gd)
  rooms/story_<name>.json   tools/story_rooms.py --area <name> (LOCAL), read by acts.gd beside story.json"""
import importlib
ROOMS = {"thieves": list(range(184, 227)),
         "kerker": list(range(34, 51)) + [64, 72, 76, 79, 80, 81, 82, 84, 90, 91, 92, 93, 104, 105, 106, 107, 108, 109, 110, 640] + list(range(646, 660)),
         "mir": list(range(750, 785)),
         "verla": [462, 466, 722],
         "ost": [645] + list(range(574, 592)),
         "destel": [522] + list(range(546, 556)),
         "brunnen": list(range(270, 291)),
         "see": list(range(291, 355)),
         "klein": [532] + list(range(803, 808)),
         "mine": [n for n in range(227, 270) if n not in (260, 261)] + [471]}
ROOMS["tibor"] = [510, 511, 512, 513] + list(range(533, 540)) + list(range(808, 816)) + [479] + list(range(785, 803))      # Tibor, the trees of his sons, Helga's tunnels (tibor.md)
ROOMS["finale"] = [111, 112, 113, 114, 421]      # the way to King Nole: glass hall, endless stairway, platform of gold (finale.md)
ROOMS["labyrinth"] = [n for n in range(355, 424) if n != 421] + [738]      # King Nole's labyrinth (labyrinth.md); 362 is a clearing with pines, built as the grove of Kazalt
ROOMS["palace"] = list(range(115, 139)) + [170, 173]      # King Nole's palace and the halls of the teleporter
ROOMS["kazalt"] = [737, 739]      # the town under the earth and the grove before it (kazalt.md)
def name(n): return next((a for a, r in ROOMS.items() if n in r), None)
def of(n):
    """the module of the area this room belongs to, None = the shrines and King Nole's cave (dungeon_room.py itself)"""
    a = name(n); return importlib.import_module("areas." + a) if a else None

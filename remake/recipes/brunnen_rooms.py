"""THE WELL OF DESTEL (area brunnen: 270 .. 290), into a folder of their own.   ROOM=274 python3 remake/tools/build_asset.py brunnen_rooms   (before: python3 remake/tools/dungeon_room.py 274)
The same builder as every other inside room (dungeon_rooms.py with areas/brunnen.py)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungeon_rooms.py")
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

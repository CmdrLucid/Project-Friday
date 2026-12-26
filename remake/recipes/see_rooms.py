"""THE LAKE SHRINE FROM INSIDE (area see: 291 .. 354), into a folder of their own.   ROOM=315 python3 remake/tools/build_asset.py see_rooms   (before: python3 remake/tools/dungeon_room.py 315)
The same builder as every other inside room (dungeon_rooms.py with areas/see.py)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungeon_rooms.py")
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

"""KING NOLE'S PALACE (area palace: 115 .. 138, 170, 173), into a folder of their own.   ROOM=170 python3 remake/tools/build_asset.py palace_rooms   (before: python3 remake/tools/dungeon_room.py 170)
The same builder as every other inside room (dungeon_rooms.py with areas/palace.py)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungeon_rooms.py")
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

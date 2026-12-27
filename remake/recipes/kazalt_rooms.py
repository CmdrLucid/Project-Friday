"""KAZALT (area kazalt: 737, 739), into a folder of their own.   ROOM=737 python3 remake/tools/build_asset.py kazalt_rooms   (before: python3 remake/tools/dungeon_room.py 737)
The same builder as every other inside room (dungeon_rooms.py with areas/kazalt.py)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungeon_rooms.py")
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

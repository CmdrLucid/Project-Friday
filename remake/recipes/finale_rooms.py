"""THE WAY TO KING NOLE (area finale: 111 112 113 114 421), into a folder of their own.   ROOM=111 python3 remake/tools/build_asset.py finale_rooms   (before: python3 remake/tools/dungeon_room.py 111)
The same builder as every other inside room (dungeon_rooms.py with areas/finale.py)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungeon_rooms.py")
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

"""THE MINES OF VERLA (area mine: 227 .. 269, 471), into a folder of their own.   ROOM=235 python3 remake/tools/build_asset.py mine_rooms   (before: python3 remake/tools/dungeon_room.py 235)
The same builder as every other inside room (dungeon_rooms.py with areas/mine.py)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungeon_rooms.py")
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

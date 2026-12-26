"""THE SMALL GAPS OF THE EARLY GAME (area klein: 532, 663 .. 666, 803 .. 807), into a folder of their own.   ROOM=803 python3 remake/tools/build_asset.py klein_rooms   (before: python3 remake/tools/dungeon_room.py 803)
The same builder as every other inside room (dungeon_rooms.py with areas/klein.py)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungeon_rooms.py")
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

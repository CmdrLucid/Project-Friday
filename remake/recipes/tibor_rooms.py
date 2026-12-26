"""TIBOR, THE TREES OF HIS SONS AND THE TUNNELS OF HELGA (area tibor: 510 .. 513, 533 .. 539, 808 .. 815, 479, 785 .. 802), into a folder of their own.   ROOM=808 python3 remake/tools/build_asset.py tibor_rooms   (before: python3 remake/tools/dungeon_room.py 808)
The same builder as every other inside room (dungeon_rooms.py with areas/tibor.py)."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dungeon_rooms.py")
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

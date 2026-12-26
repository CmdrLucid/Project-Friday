"""THE CAVES OF THE WOODS (area ost: 645, 574 .. 591), into a folder of their own.   ROOM=581 python3 remake/tools/build_asset.py ost_rooms   (before: python3 remake/tools/dungeon_room.py 581)
The same builder as every other inside room (dungeon_rooms.py with areas/ost.py); LOCAL ONLY, made from the map of the user's ROM."""
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "town_rooms.py" if os.environ.get("ROOM") == "480" else "dungeon_rooms.py")      # 480 = Helga's hut, a house
exec(compile(open(F).read(), F, "exec"), dict(globals(), __file__=F))

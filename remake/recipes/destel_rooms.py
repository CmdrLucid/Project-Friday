"""SHELLS OF THE HOUSES OF DESTEL FROM INSIDE (727 .. 735, 491, 516 517, 526 527): the log walls and floors of recipes/massan_rooms.py with the numbers of lib/destel_rooms_data.py.   ROOMS=Room727,.. python3 remake/tools/build_asset.py destel_rooms"""
import os
os.environ["DESTEL_ROOMS"] = "1"
here = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(here, "massan_rooms.py")
exec(compile(open(f).read(), f, "exec"), dict(globals(), __file__=f))

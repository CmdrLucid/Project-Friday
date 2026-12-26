"""Area 'ost' in Blender: build(g) is called by recipes/dungeon_rooms.py (through ost_rooms.py): the caves of the woods (lib/areas/ost.py), built with the walls and floors of the thieves' hideout (areas/thieves.py),
warp plates as in Mir's tower, iron ladders and vines where the map has them.  A vine with a flag lies rolled up first: it is a model of its own (ost_things/Vine.glb, godot/areas/ost.gd)."""
import importlib.util, os
from mathutils import Matrix
Q = importlib.util.spec_from_file_location("area_thieves", os.path.join(os.path.dirname(os.path.abspath(__file__)), "thieves.py")); T = importlib.util.module_from_spec(Q); Q.loader.exec_module(T)
import math, thieveskit as TK
from homeprops import Piece
def build(g):
    D = g["D"]; D["candles"] = D.get("candles", []); real = g["save"]
    def save(P, marks=()):
        if P.name.endswith("_Floor"):
            for x, y in D["pads"]: plate(P, 16 * x + 8, -16 * y - 8, 16 * g["H"][(x, y)])
            for l in D["ladders"]:
                if l.get("flag"): continue
                M = Matrix.Translation((l["x"], -l["y"], 0)) @ Matrix.Rotation(math.pi / 2 if l["dir"][0] else 0, 4, "Z"); (TK.vine if l["vine"] else TK.ladder)(P, M, 0, l["low"], l["top"] + (40 if l["vine"] else 0))
        real(P, marks)
    T.build(dict(g, save=save))
def plate(P, x, y, z):
    import mirkit; mirkit.pad(P, x, y, z)

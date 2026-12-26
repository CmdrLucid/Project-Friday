"""Area 'ost' in Blender: build(g) is called by recipes/dungeon_rooms.py: the caves of the woods (lib/areas/ost.py), built with the walls and floors of the thieves' hideout (recipes/areas/thieves.py)."""
import importlib
T = importlib.import_module("thieves")
def build(g): T.build(g)

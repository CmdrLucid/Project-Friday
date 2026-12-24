"""Area 'thieves' in Blender: build(g) is called by recipes/dungeon_rooms.py, g = its names.  See lib/areas/__init__.py."""
def build(g):
    g["cave_floor"](); [g["cave_wall"](s) for s in "NWSE"]      # until the area has walls and floors of its own

#!/usr/bin/env python3
"""LIGHT SHAPE: the big LEFT rock wall of Destel (room 726), 2026-12-06 (user rec_20261206_1803: 'die Wand hinten links ist noch gar nicht beleuchtet',
frame 7825: Nigel swings on the 144 ledge right in front of it, the wall stays black).

The wall is drawn over VOID: every cell x 12..20 (rows 24..61) is $4000 / blocked, so the light had no surface there at all (no sword glow, no lamp light).
Drawing (measured on the room picture, rock_outlines.json '726' = topmost drawn pixel per column, local helper over landstalker/tools/romrender.py):
  * the top edge is one straight line U 560..1030, V = 436 .. 200 (slope -0.493, max deviation 5.4 px) = the top of a vertical face on the plane x = 21
    (the void / walkable border; the 144 / 192 ledges and the 80 ground lie in front of it) at z ~208..212; the corner with the back wall at U ~1030;
  * the stream leaves through a drawn cave mouth in the wall at rows 48..49 (blocked 64 cells at x 20): the drawn opening stays black, the light shape is closed
    there (MODELING_LESSONS: doors stay closed for the light).
Model (remake/lib/rockwall.py, as the barrier wall rooms): footprint = the void rectangle x 12..20, y 24..61 (only void / barrier cells), top = the drawn
outline extruded along the view ray (seen edge-on, no visible top face), front face exactly on x = 21.
Run: python3 remake/recipes/proxy_rock_726.py [--ops]   -> landstalker/data/proxies/rock_726_a.obj (our own geometry); --ops prints the light op."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "landstalker", "data", "proxies")
sys.path.insert(0, os.path.join(HERE, "..", "lib")); sys.path.insert(0, HERE)
import rockwall as RW
import proxy_rock_rooms as PR
PR.SPECS[726] = dict(pieces=[], u=(560, 1136))

# piece, op cells, screen column range (U), op floor
PIECES = [("a", (12, 24, 20, 61), (560, 1136), 80)]

def build():
    out = []
    for k, r, ur, floor in PIECES:
        R = PR.rock(726, ur)
        V, F = R.piece(r, step=4)
        RW.write_obj(os.path.join(OUT, "rock_726_%s.obj" % k), V, F, "room 726 left rock wall piece %s (cells %d..%d x %d..%d), edge-on top, light proxy (remake/recipes/proxy_rock_726.py), game coordinates" % (k, r[0], r[2], r[1], r[3]))
        zs = [v[2] for v in V]; print("rock_726_%s: %d triangles, z %.0f..%.0f, inward %d" % (k, len(F), min(zs), max(zs), R.orient_bad(V, F, r, None)))
        out.append((k, r, floor))
    return out

def ops(built):
    why = ("room 726 LEFT ROCK WALL piece %s (2026-12-06, user rec_20261206_1803: 'die Wand hinten links ist noch gar nicht beleuchtet'): drawn over void "
           "x 12..20 = no light surface (no sword glow / lamp light on it); vertical face on x = 21, edge-on top from the drawn outline, remake/recipes/proxy_rock_726.py")
    return [{"op": "mesh", "cells": list(r), "file": "proxies/rock_726_%s.obj" % k, "surface": True, "floor": floor, "why": why % k} for k, r, floor in built]

if __name__ == "__main__":
    b = build()
    if "--ops" in sys.argv: print(json.dumps(ops(b)))

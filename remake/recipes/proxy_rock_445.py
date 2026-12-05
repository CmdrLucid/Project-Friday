#!/usr/bin/env python3
"""LIGHT SHAPE: the two rock masses of room 445 (left and right of the exit north), 2026-12-05 (user: 'harte Schwertlichter' in 445 / 449).

The game has no shape for them: the light saw STAIRCASES of blocked cells (left x 15..27 rows 15..19, heights 16 .. 112 rising to the back / right; right
x 32..42 rows 15..19, 32 .. 112) and the void behind (rows 12..14): the sword glow lit their vertical cell faces as bright rectangles with hard vertical
edges where the drawing shows two rock masses with smooth faces. Projection (cell units): U = 16 (x - y) + 1184, V = 8 (x + y) - z; outline =
rock_outlines.json '445' (topmost drawn pixel per column), measured on the room picture with a cell grid (~/Project-Friday-Test/lktest/r445, local):
  * both tops: right of the peaks the drawn top edge is the map's back edge (y 192) at z ~0 = seen edge-on, as in rockwall.py.
  * LEFT rock: left silhouette U 1207 (screen-vertical edge left of the rock, the pines in front of it), right face toward the exit path x 28 (U ~1440);
    its FRONT follows the blocked staircase's outer corners as one straight line (28, 15) -> (21, 20) (the walkable 32 cells (21..25, 19) / (25..27, 16..18)
    in front of it carry the bush row) and row 20 for x <= 20 (the pines on the 32 strip in front); footprint polygon (13, 12) (28, 12) (28, 15) (21, 20)
    (13, 20); op floor 32 (the uncovered bush cells keep their 32).
  * RIGHT rock: footprint polygon (29, 12) (46, 12) (46, 20) (32, 20) (32, 15) (to the map edge; the right end = the drawn silhouette U 1631) (left face x 32 along the exit path, the diagonal behind it; front foot row 20,
    U 1376 at y 320 = the drawn lower left corner); left of U 1452 its top is its own LEFT silhouette, the line (U 1380, V 400) -> (U 1452, V 295)
    (left_edge_b; there the topmost drawn pixel belongs to the left rock / the path).
  * LEFT rock screen columns from U 1150 (its left flank runs down behind the pines).
Run: python3 remake/recipes/proxy_rock_445.py [--ops]   -> landstalker/data/proxies/rock_445_<piece>.obj (our own geometry); --ops prints the light ops."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "..", "landstalker", "data", "proxies")
sys.path.insert(0, os.path.join(HERE, "..", "lib")); sys.path.insert(0, HERE)
import rockwall as RW
import proxy_rock_rooms as PR
PR.SPECS[445] = dict(pieces=[], u=(1200, 1631))

# piece, op cells, footprint polygon (cell units), screen column range (U), op floor
PIECES = [("a", (13, 12, 27, 19), [(13, 12), (28, 12), (28, 15), (21, 20), (13, 20)], (1150, 1442), 32),
          ("b", (29, 12, 45, 19), [(29, 12), (46, 12), (46, 20), (32, 20), (32, 15)], (1376, 1631), 16)]   # to the map edge x 46: the drawn rock runs to its right silhouette U 1631 (a face at x 43 lit as a band with notches, spot (42, 20))

def left_edge_b(U):
    """the right rock's LEFT silhouette (its left face seen edge-on) U 1376..1452: from the drawn lower left corner (U 1380, V 400) up to the top of the face
    (U 1452, V 295), measured on the picture; left of U 1452 the topmost drawn pixel is the LEFT rock / the exit path, not this rock"""
    return 295.0 + (1452.0 - U) * 105.0 / 72.0

def build():
    out = []
    for k, r, poly, ur, floor in PIECES:
        R = PR.rock(445, ur)
        if k == "b":   # its own outline left of U 1452 (left_edge_b), the measured one right of it
            base = R.vsil; R.vsil = lambda U, base=base: left_edge_b(U) if U < 1452 else base(U)
        V, F = R.piece(r, step=4, poly=poly)
        RW.write_obj(os.path.join(OUT, "rock_445_%s.obj" % k), V, F, "room 445 rock piece %s (cells %d..%d x %d..%d, footprint polygon), edge-on top, light proxy (remake/recipes/proxy_rock_445.py), game coordinates" % (k, r[0], r[2], r[1], r[3]))
        zs = [v[2] for v in V]; print("rock_445_%s: %d triangles, z %.0f..%.0f, inward %d" % (k, len(F), min(zs), max(zs), R.orient_bad(V, F, r, poly)))
        out.append((k, r, floor))
    return out

def ops(built):
    why = ("room 445 ROCK piece %s (2026-12-05, user: 'harte Schwertlichter'): the game's staircase of blocked cells / void cells behind it lit as bright "
           "rectangles with hard vertical edges; one rock mass as drawn (edge-on top, smooth front), remake/recipes/proxy_rock_445.py")
    return [{"op": "mesh", "cells": list(r), "file": "proxies/rock_445_%s.obj" % k, "surface": True, "floor": floor, "why": why % k} for k, r, floor in built]

if __name__ == "__main__":
    b = build()
    if "--ops" in sys.argv: print(json.dumps(ops(b)))

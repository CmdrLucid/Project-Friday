"""STEEL BREAST, the iron harness of the shop of Mercator (item 9), worn by Nigel instead of his leather one.   python3 remake/tools/build_asset.py steel_breast
Second version 2026-12-23 (user on the first: 'der passt noch nicht gut', on this one: 'much better'): built on his body (lib/bodyplate.py).  Form after the item icon (graphic $23, item 9):
round polished plate, wide neck, pale rim, brown straps with a brass fitting.  No studs (user: 'zu viele abstehende Nieten').  The other three: nigel_armours.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import gameprop as G
G.start(); G.SMALL = True
from bodyplate import *
P = Piece("Steel_Breast", 3)
plate = plain(P, "plate_steel", (118, 129, 154), .30, .62, .035, 7, size=8); lame = plain(P, "plate_dark", (98, 108, 134), .32, .62, .04, 8, size=8); edge = plain(P, "plate_edge", (178, 186, 202), .22, .7, .03, 9); inside = plain(P, "plate_inside", (62, 66, 76), .6, .2, .05, 10); gold = plain(P, "plate_brass", (214, 164, 62), .3, .45, .05, 11)
front, back = plates(P, plate, edge, inside); waist(P, lame, edge); straps(P, front, back, gold)
r = finish(P, "Steel_Breast"); G.group_sheet([r], "probe", 40.0, (1400, 900), ((20, 14), (200, 14)), samples=24)

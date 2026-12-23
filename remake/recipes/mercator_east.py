"""THE SEVEN HOUSES of the eastern half of Mercator (rooms 633 to 635).   python3 remake/tools/build_asset.py mercator_east
Built with the parts of town_houses.py; footprints = the blocked cells of the map, doors = its door cells, windows after the picture of 635 (hidden walls: ours).  Origin = middle of the footprint on the ground.
House_East_A two storeys (game 288..368 x 416..528), B inn / shop with jug 288..368 x 544..640, C 288..368 x 752..832, D 288..368 x 848..944, E weapon shop 496..576 x 416..544, F 496..576 x 560..640 (door south), G 496..576 x 752..848"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, "town_houses.py"); exec(open(__file__).read().split("\nL = {}")[0])
ONE = (64, 86.5, 25.5); TWO = (112, 134.5, 26)
T = {"A": ([(288, 416, 368, 528)], TWO, [(0, "y", 304, 0, WIN), (0, "y", 304, 1, WIN), (0, "y", 336, 1, WIN), (0, "x", 432, 1, WIN), (0, "x", 464, 1, WIN), (0, "x", 496, 1, WIN), (0, "x", 432, 0, WIN), (0, "x", 464, 0, WIN), (0, "x", 496, 0, DOOR)]),
     "B": ([(288, 544, 368, 640)], ONE, [(0, "y", 304, 0, WIN), (0, "y", 336, 0, WIN), (0, "x", 560, 0, WIN), (0, "x", 592, 0, "jug"), (0, "x", 608, 0, DOOR)]),
     "C": ([(288, 752, 368, 832)], ONE, [(0, "y", 304, 0, WIN), (0, "y", 336, 0, WIN), (0, "x", 768, 0, WIN), (0, "x", 800, 0, DOOR)]),
     "D": ([(288, 848, 368, 944)], ONE, [(0, "x", 864, 0, WIN), (0, "x", 880, 0, WIN), (0, "x", 912, 0, DOOR)]),
     "E": ([(496, 416, 576, 544)], ONE, [(0, "y", 512, 0, WIN), (0, "y", 544, 0, WIN), (0, "x", 432, 0, WIN), (0, "x", 464, 0, "jug"), (0, "x", 480, 0, DOOR), (0, "x", 512, 0, WIN)]),
     "F": ([(496, 560, 576, 640)], ONE, [(0, "y", 512, 0, WIN), (0, "y", 544, 0, DOOR), (0, "x", 576, 0, WIN), (0, "x", 608, 0, WIN)]),
     "G": ([(496, 752, 576, 848)], ONE, [(0, "y", 512, 0, WIN), (0, "y", 544, 0, WIN), (0, "x", 768, 0, WIN), (0, "x", 784, 0, WIN), (0, "x", 816, 0, DOOR)])}
for n, q in T.items():
    if ONLY and n not in ONLY.split(","): continue
    P = common("632", 90 + ord(n) - 65, q[0], q[1], q[2], 16, ()); P.name = "House_East_" + n; o = P.build(35); o.name = P.name; G.export(o, P.name); objs.append(o)
G.group_sheet(objs, "osten", 620, (2000, 1100), ((0, 30),), samples=14, gap=20, rows=2)

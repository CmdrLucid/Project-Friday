#!/usr/bin/env python3
"""Room editor showcase: RESCRIPT steps (one video frame each). Logical points = 1920x1080 picture / 3."""
import sys
S = []; cur = [10, 10]; marks = {}
def st(*t): S.extend(t)
def wait(n): S.append("w%d" % n)
def mark(name): marks[name] = len(S)
def click(x, y, hold=6): st("c%d,%d" % (x, y)); wait(hold)
def move(x, y, paint=False, gap=1):
    while cur != [x, y]:
        if cur[0] < x: k, cur[0] = "R", cur[0] + 1
        elif cur[0] > x: k, cur[0] = "L", cur[0] - 1
        elif cur[1] < y: k, cur[1] = "D", cur[1] + 1
        else: k, cur[1] = "U", cur[1] - 1
        st(k, "k0")
        if gap > 1: wait(gap)
        if paint: st("A")
TAB = {"grounds": 74, "walls": 151, "objects": 226, "stairs": 276, "exits": 319, "figures": 366}
def tab(name, opened=True): click(TAB[name], 233 if opened else 316, 10)
def card(i, hold=8): click(87 + 76 * i if i < 5 else 87 + 76 * i, 280, hold)
def fig(i, hold=8): click(78 + 58 * i, 280, hold)
TOOL = {"pen": 67, "rect": 95, "fill": 123, "erase": 152, "pick": 179}
def tool(n): click(23, TOOL[n], 8)
def rect(x0, y0, x1, y1):
    move(x0, y0, gap=2); st("A"); wait(4); move(x1, y1, gap=2); st("A"); wait(12)

# 0: the empty room
mark("empty"); wait(75)
# 1: paint a path (pen)
mark("path"); tab("grounds", opened=False); click(285, 278, 10); click(263, 286, 10)
move(12, 23, gap=1); st("A"); move(12, 12, paint=True, gap=2); move(4, 12, paint=True, gap=2); wait(20)
# 2: stone plaza + pond (rectangle)
mark("plaza"); click(79, 254, 8); click(335, 278, 10); click(80, 286, 10); tool("rect"); rect(9, 9, 15, 15)
mark("pond"); click(79, 254, 8); click(435, 278, 10); click(141, 286, 10); rect(17, 15, 21, 20)
# 3: a terrace (heights + rectangle) and stairs
mark("terrace"); tab("walls"); card(0); click(393, 40, 4); click(393, 40, 4); click(393, 40, 8); rect(0, 0, 23, 4); tool("pen")
mark("stairs"); tab("stairs"); card(0); move(12, 5, gap=2); st("A"); wait(30)
# 4: back wall + cave door
mark("wall"); tab("walls"); card(1); move(23, 0, gap=1); move(0, 0, paint=True, gap=1); wait(10)
tab("exits"); card(1); move(6, 0, gap=1); st("A"); wait(20)
# 5: objects
mark("trees"); tab("objects"); card(0)
for p in ((2, 7), (3, 10), (2, 14), (4, 18), (2, 21)): move(*p, gap=1); st("A"); wait(6)
card(3); move(20, 8, gap=1); st("A"); wait(10); card(1)
for p in ((8, 16), (16, 9), (8, 8)): move(*p, gap=1); st("A"); wait(6)
card(2); move(16, 16, gap=1); st("A"); wait(12)
# 6: an exit at the end of the path
mark("exit"); tab("exits"); card(0); move(12, 23, gap=1); st("A"); wait(30); st("B"); wait(10)
# 7: figures
mark("figures"); tab("figures")
for i, p in ((0, (11, 11)), (4, (14, 13)), (5, (8, 19)), (6, (6, 13)), (7, (19, 12))): fig(i, 6); move(*p, gap=1); st("A"); wait(10)
move(6, 13, gap=1); st("A"); mark("figwin"); wait(25); st("D", "k0"); wait(8); st("D", "k0"); wait(8); st("R", "k0"); wait(20); st("D", "k0"); wait(6); st("R", "k0"); wait(30); st("B"); wait(10)
# 8: plan view, back to the view
click(410, 67, 60); mark("plan"); click(446, 67, 20)
# 9: the finished room
click(616, 233, 10); mark("done"); wait(30); st("L2R"); wait(40); st("k0"); wait(60)
st("Q")
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "marks": print(marks, len(S))
    else: print(";".join(S))

# Castle study (Mercator castle, 2026-12-22): hall wall with arches, stone wall, wall parts, furniture

Pictures only. `python3 blatt.py OUT.png` (Pillow; uses ../palacestudy) draws the sheet; `prob.py` lists every free piece of the furniture layer (FG) with its absolute point. Positions only, no ROM data.

- HALL wall (skit.py hall()): 16 px grid as the palace. Column kinds: P pillar, l arch's left end, m middle, r arch's right end. On the LEFT wall the pillar tile already carries the arch's right end, and the arch's left corner reaches a few px into the NEXT tile: that tile (r) only stands right after l; every further cell takes its straight right half twice (user 2026-12-22: a notch in every arch wider than 2 cells). Rows from the foot: base (k 0), k 1, body (k 2, repeats for higher walls), arch top (h - 2), frieze (h - 1). An arch may have any width from 2 cells.
- STONE wall (stone()): cap + one brick tile + a few variants (some variants of the rooms carry candle tips: do not use them).
- Doors: hall passage 4 cells (59 right cells 24, 25, 26, 5; 85 left 2..5), opening = the 2 middle cells; wooden double door 2 cells (78).
- Wall parts are free pictures in unfolded wall space, placed at any pixel (put()): painting, jewel lamp, hall window, stone window, candles, flag, small picture, pan. They lie alone in the FG layer: group() at a point.
- Furniture: group() as well. Tables of rooms 85 / 96 carry the RED CARPET of their room under the top: ohneteppich() removes it (the editor's existing 'table_gold' still has it).

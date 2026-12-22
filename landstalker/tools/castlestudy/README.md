# Castle study (Mercator castle, 2026-12-22): hall wall with arches, stone wall, wall parts, furniture

Pictures only. `python3 blatt.py OUT.png` (Pillow; uses ../palacestudy) draws the sheet; `prob.py` lists every free piece of the furniture layer (FG) with its absolute point. Positions only, no ROM data.

- HALL wall (skit.py hall()): 16 px grid as the palace. Column kinds: P pillar, l arch's left end, m middle, r arch's right end. On the LEFT wall the pillar tile already carries the arch's right end, and the arch's left corner reaches a few px into the NEXT tile: that tile (r) only stands right after l; every further cell takes its straight right half twice (user 2026-12-22: a notch in every arch wider than 2 cells). Rows from the foot: base (k 0), k 1, body (k 2, repeats for higher walls), arch top (h - 2), frieze (h - 1). An arch may have any width from 2 cells.
- STONE wall (stone()): cap + one brick tile + a few variants (some variants of the rooms carry candle tips: do not use them).
- Doors: hall passage 4 cells (59 right cells 24, 25, 26, 5; 85 left 2..5), opening = the 2 middle cells; wooden double door 2 cells (78).
- Wall parts are free pictures in unfolded wall space, placed at any pixel (put()): painting, jewel lamp, hall window, stone window, candles, flag, small picture, pan. They lie alone in the FG layer: group() at a point.
- Furniture: group() as well. Tables of rooms 85 / 96 carry the RED CARPET of their room under the top: ohneteppich() removes it (the editor's existing 'table_gold' still has it).

## Furniture, stair, railing (2026-12-22, second sheet)

`python3 moebelblatt.py OUT.png` draws 7 furnished rooms + the list of all 32 new parts. `moebel.py` = the recipes, `ORT` = front corner point + footprint (cells right, cells left) per piece; `cut.py` = the tool. The furniture lies partly in the FG and partly in the BG layer, so pieces are cut out of the FINISHED room picture:
- `box()`: iso box from its front bottom corner + cells + height; the share of black outline points is printed (100 % = exact). Corner rule: U / 16 and (V + 1) / 8 are both even or both odd.
- `poly()` + `free()`: free forms; takes the wall / floor colours away from the rim inwards, never the gold rims (`zone` = light wall: only its two light colours count as background).
- `patch()`: completes what stands in front, from another room; the shift is searched, the agreement around the hole is printed. Bookcase L: frame behind the fire column from room 74 (574 of 578 points equal); big bed: end behind the table from the small bed of room 98 (829 of 829); sofa: end from the chair of room 74 (622 of 640); barracks bed: corner behind the night stand, 67 from 63 (476 of 485).
- Drawn by us (hidden in EVERY room): free side of both fireplaces + clock body, right side of the vanity, right ends of counter / grill / cooker, tops under the pot and the vase, left sides of dresser and night stand, lower part of the spear racks (room floor showed through -> shadow), foot of the stool.
- `treppe(n)`: carpet stair of room 59, repeats every (32, -32) px (98.6 % equal), any height; `treppe_ganz()` = finished upper end. `gelaender(side, n)`: railing of room 94, 8 px period, posts of room 88, free between the balusters.
- Rugs: red (88) and green (67) as nine cells, any size.

## In the editor (2026-12-22, LK_OWNROOM v43)

`python3 kit_castle.py` (Pillow) writes `roomkit/castle.json`: furniture, wall pictures, carpet stair as places in the original rooms. After a change in moebel.py / skit.py run it again, then tools/roomkit_cat.py. Light models: remake/recipes/castle_kit/castle_kit.py. Wall tiles: roomkit/kitwalls.json (sets castle_hall, castle_stone).

## All other places (2026-12-22, LK_OWNROOM v44)

- Look: `raeume.py` (rooms with coordinates, `--zoom`), `abwicklung.py` (walls unfolded into the tile grid), `haeufig.py` (most frequent tiles over all rooms of a tileset), `kachel.py` (single tiles, repeated), `moebelsuche.py` (all furniture of a room cut out).
- Build: `innen.py` / `innenmoebel.py` -> `kit_innen.py` -> roomkit/interior.json; `garten.py` -> `kit_garten.py` -> garden.json; `grotte.py` -> `kit_grotte.py` -> dungeon / labyrinth / shrine.json. They also add missing wall sets to kitwalls.json (an existing set is not touched: delete it there first to make it again). Shared: `kit_export.py`.
- Light shapes: remake/recipes/rooms_kit/rooms_kit.py. After any change: tools/roomkit_cat.py (build.sh does it).

## Pictures for any wall, hedge, corner, garden stairs, gallery (2026-12-22, LK_OWNROOM v45)

- `cut.py ucut()`: wall picture cut along its own measured outline (x from the left, y up on the unfolded wall) with a closed black line; used by innen.py (option `u`), garten.py, grotte.py. `no` in innen.py drops a wall colour, `tight` (JSON) keeps a flame's frames inside the picture.
- garten.py: `hedge()` (one ball, what the next one hides is mirrored from its own right side), `corner()`, `gstep(k)`; grotte.py things(): `gallery_r` / `gallery_l` (room 126, last column; wall and floor under the slab left out).

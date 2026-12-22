# House study (2026-12-21): Massan log houses of ANY size from the original pixels

Picture study for the room editor's coming 'Houses' tab (user: houses must be drawn freely, width x depth x height, not fixed sizes).
IN THE GAME since 2026-12-21 (HANDOFF 0a753): `kit.py` writes roomkit/houses.json from it (run it after any change here, then compare with the C builder). Scratch output goes to `~/Project-Friday-Test/lktest/haus/` (only `AKTUELL_haus_probe.png` at the top,
work pictures in `arbeit/`). Needs Pillow + numpy + scipy (`~/Project-Friday-Test/hdvenv/bin/python`); reads the player's ROM (path at the top of
`stretch.py`), writes no game data into git.

- `roof.py` = THE ROOF since the 2nd study (user: the roof looked odd, the ridge wood must be settable on its own): the drawn roof is a plain
  8x8 TILE pattern with a flat parallelogram outline (all edges exactly 2:1, no bulge; W edge V + U/2 = 832, N edge V - U/2 = -208); per pair
  of tile columns from the top: rim f6 114 / 114h f6h, straw 107h 106h, then f8 f9 / 117h 116h alternating (left of the hip) or ea eb
  (right), last straw f9h f8h, fringe 109h 108h / 108 109, 132 133. One map cell = 2 columns + 1 row, so any size fits the tile grid.
  `crossing` = one crossed pair of sticks (pixels that differ from the plain roof, holes filled), `ridge(ex, ey)` = the places on the ridge
  (every 16 units), `house(..., wood=[places])` sets any of them, `[]` = none, `None` = all. The roof part of stretch.py is no longer used.
- `stretch.py` = PLAIN rebuild: a simple 3D shape of house A (room 592: log planes x 291..365 / y 435..509, roof edge 4 beyond, eave 50,
  bulging hip thatch top 77, `massan_a.roof_z`) is ray cast per target pixel; every hit point maps back to a point of the drawn house A by
  whole-cell / 8-unit translations only (so the copy is pixel exact): walls = an 8-unit plain log band (S x 334, E y 455, foot x 322 / y 470),
  corner zones 5 units kept, height: z < 16 kept, z >= 32 + dz moved up, between periodic 16; roof = per slope (inset t), band 12 before the
  slope middle (E side +8), the top folded into t 13..21 (the drawn apex holds the sticks), roof bigger than 5 x 5 = flat plateau at 77.
  Foot cut at z 1.5 (the drawn bottom log has bumps that repeat as a row of knobs); pine needle pixels behind the roof removed by colour.
- `house2.py` = PARTS: the pixels where the original differs from the plain rebuild, inside a 3D box per part = the part, pixel exact
  (corner post pairs 9 / 16 from each corner, round window, door with skull, sticks + skull by colour + connected pixels); placed by
  translation (posts stretched with the wall height). Default door = the plain door of house D (E wall x 445, ground 32, y 366..382; copied
  WHOLE and opaque incl. both posts and beam heads, whole-cell steps; a cut by difference left wall pixels as dots in the dark opening); skull door only on request (`skull=True`). Small walls (< 5 cells) get no
  post pairs; long walls get one more pair where a gap is wider than 40.
- `cut.py U0 V0 W H TAG` = planes A / B of room 592 as pictures (to look up a drawing).

Open (user 2026-12-21): user's OK on AKTUELL_haus_probe.png; upper storey windows; door
positions limited to free wall stretches; then the editor tab (drag a rectangle + height, click door / windows) and the light model
(`remake/lib/log_house.py`, any rectangle).

Clean-up after the user's 'strange dots' (2026-12-21): black gaps between post pairs, `roof.foot` (clean dark 2:1 foot line), no olive dots in the door opening.

## Town house + church (2026-12-21, picture stage, HANDOFF 0a756)
- `town.py OUT.png` = the Mercator / Ryuma / Verla house in any size, checked against 8 originals (pink = different); `house(w, d, up, doors, windows, small, signs)`.
- `church.py OUT.png` = the church (one size), `sheet.py OUT.png` = the picture for the user. All three need Pillow + the ROM (env ROM).
- `kit_town.py` = both into roomkit/houses.json (IN THE GAME since 2026-12-22; order: kit.py, kit_destel.py, kit_extras.py, kit_town.py).

# Palace study (King Nole's palace, 2026-12-22): walls, floors, wall torches in any size

Pictures only, nothing in the editor yet. `python3 blatt.py OUT.png` (needs Pillow: ~/Project-Friday-Test/hdvenv/bin/python; `LK_ROM` = other ROM path) draws the sheet. Positions only, no ROM data.

- Walls (rooms 115..138), UNFOLDED (column along the wall x row above the 2:1 foot line), are a 16 x 16 px grid: 1 cell wide, 1 height step high. Tiles per side (left / right drawn separately): pillar cap / body / foot, brick cap / body / foot, ornament 1 x 1, skull relief 2 x 2 (room 132), demon picture 5 x 5 with its ornament frame (128), doors: 3 wide (130 left), 4 wide (126 right, its lintel reaches 2 px into the row above).
- Any length and height: cap row on top, foot row at the bottom, body rows between. Check: room 132 rebuilt from tiles = original, 0 wrong pixels.
- Floors as cells (32 x 16 diamonds): grey slabs, green slabs (127), single gold tile (127), red eye (119), gold ornament = nested rings of the 5 x 5 medallion of 126 (18..22, 12..16; the one at 8,12 is partly covered by a platform), so any size works.
- Wall torches: gold (swamp shrine 28, mirrored for the right wall), iron (dungeon 92, own drawing per wall).
- base.py unfold() / room(), floor.py cell(), kit.py wall() / put_torch(), raum.py ringcell(), blatt.py = the sheet.

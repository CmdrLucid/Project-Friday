#!/usr/bin/env python3
"""roomvillage.py -- picture of an own room: terrain + stairs (tools/roomstairs.py) + whole elements (roomkit/elements.json, "place" and
"forest" like roomkit room files), drawn back to front; an element pixel is hidden where a raised terrain cell in front of it shows.
Use:  python3 tools/roomvillage.py ROM ROOMFILE.json out.png   (ROM path below is read from argv only in the CLI)
Design rule (2026-12-03): raised areas must rise towards the back (a region with (x, y) also holds (x - 1, y) and (x, y - 1)); a back edge
over lower ground is grass meeting grass with no line and reads as a broken piece (pits / tongues gave floating wall triangles)."""
import sys, json
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roomstairs as RS, roomkit, romrender, roomterrain as T
def compose(ROM, spec, cellmap=None):
    """-> (W, H, rgb bytes, (x0, y0 - PAD) = BG-relative point of pixel (0, 0), info of roomstairs.paint); cellmap (dict, optional) gets
    {pixel index: z16} = 16 x the height of the 3D point each drawn pixel shows (terrain: ray cast hit; element: a vertical billboard through
    its anchor cell's centre, z = (8 (x + y) - sy) / 16 in room file cells, sy = BG-relative picture row); used for figures behind scenery"""
    info = {}
    PW, PH, trgb = RS.paint(ROM, spec, info); x0, y0 = info['origin']; H = info['H']
    W, Hh = PW, PH + PAD; out = bytearray(b'\x00' * (W * Hh * 3)); out[PAD * W * 3:] = trgb
    if cellmap is not None:
        for j in range(PH):
            for i in range(PW):
                r = T.cast(H, x0 + i + .5, y0 + j + .5)
                if r: cellmap[(j + PAD) * W + i] = int(round(16 * r[1]))
        for (i, j), z in info.get('stairz', {}).items(): cellmap[(j + PAD) * W + i] = int(round(16 * z))   # stair pixels in front of the left railing edge (roomstairs.paint)
    lib = roomkit.lib_load()
    items = []
    for p in spec.get('place', []): items.append((p['el'], tuple(p['at'])))
    for f in spec.get('forest', []):
        X0, Y0, X1, Y1 = f['rect']; items += [(f.get('el', 'pine'), (x, y)) for y in range(Y0, Y1 + 1, f.get('step', 1)) for x in range(X0, X1 + 1, f.get('step', 1))]
    items.sort(key=lambda it: (it[1][0] + it[1][1], it[1][0]))
    for name, (ax, ay) in items:
        el = lib[name]; h = H((ax, ay)); g = roomkit.src_ground(ROM, el); sx, sy = el['seed']
        if h is None: continue                                    # on a hole: nothing stands there
        to = (ax - sx + g - h, ay - sy + g - h)
        parts = [(lib[q], (0, 0), 0) if isinstance(q, str) else (lib[q['el']], tuple(q.get('to', (0, 0))), 2 if q.get('on_top') else 0) for q in el['parts']] if 'parts' in el else [(el, (0, 0), 0)]
        cells = {'FG': {}, 'BG': {}, 'ops': []}
        for part, off, opt in parts: roomkit.element_cells(ROM, part, (to[0] + off[0], to[1] + off[1]), opt=opt, cells=cells)
        ew, eh, ergb, (rx, ry) = roomkit.render(ROM, cells, backdrop=SENT)
        for j in range(eh):
            for i in range(ew):
                o = 3 * (j * ew + i); c = tuple(ergb[o:o + 3])
                if c == SENT: continue
                bx, by = rx + i - 1184, ry + j - 192                 # BG-relative point
                r = T.cast(H, bx + .5, by + .5)
                if r and r[3][0] + r[3][1] > ax + ay and H(r[3]) > h: continue     # a terrace in front hides it
                tx, ty = bx - x0, by - y0 + PAD
                if 0 <= tx < W and 0 <= ty < Hh:
                    oo = 3 * (ty * W + tx); out[oo:oo + 3] = bytes(c)
                    if cellmap is not None: cellmap[ty * W + tx] = int(round(8 * (ax + ay + 1) - (by + .5)))
    return W, Hh, bytes(out), (x0, y0 - PAD), info

PAD = 260                                                       # room above for tall crowns
SENT = (1, 2, 3)
if __name__ == '__main__':
    ROM = open(sys.argv[1], 'rb').read()
    spec = json.load(open(sys.argv[2]))
    W, Hh, out, org, info = compose(ROM, spec)
    romrender.png(sys.argv[3], W, Hh, out); print(sys.argv[3], W, Hh, 'pixels')

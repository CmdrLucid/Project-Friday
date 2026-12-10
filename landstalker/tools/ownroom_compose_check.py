#!/usr/bin/env python3
"""ownroom_compose_check.py A.lkroom B.lkroom -- compares two own room files (version 7) the way the game reads them: header, height map words,
picture after the game's 9 bit rounding, z16, exits, plant models, light rows, mesh cells (exact) and mesh triangles (max difference).
Used to prove that the game's composer (tools/ownroom_compose.c) gives the same room as tools/ownroom_export.py.  Prints the first differences."""
import sys, struct
def rd(p):
    d = open(p, 'rb').read(); o = {}
    o['hdr'] = struct.unpack('>4sHHHHHhhBBBB', d[:22]); W, H = o['hdr'][4], o['hdr'][5]; q = 22
    o['hm'] = struct.unpack('>%dH' % (74 * 74), d[q:q + 2 * 74 * 74]); q += 2 * 74 * 74
    rgb = d[q:q + 3 * W * H]; q += 3 * W * H
    z = struct.unpack('>%dh' % (W * H), d[q:q + 2 * W * H]); q += 2 * W * H
    pic = []
    for i in range(W * H):
        r, g, b = [min(7, (v + 18) // 36) for v in rgb[3 * i:3 * i + 3]]; none = z[i] == -32768 and not (r | g | b)
        pic.append(-1 if none else b << 6 | g << 3 | r)
    o['pic'] = pic; o['z'] = z
    ne = d[q]; q += 1; o['ex'] = d[q:q + 6 * ne]; q += 6 * ne
    npl = struct.unpack('>H', d[q:q + 2])[0]; q += 2; o['pl'] = [struct.unpack('>Bhhh', d[q + 7 * i:q + 7 * i + 7]) for i in range(npl)]; q += 7 * npl
    L = struct.unpack('>I', d[q:q + 4])[0]; q += 4; b = d[q:q + L]; o['blob'] = b
    rows, meshes = [], []
    if L:
        p = 8
        def u32():
            nonlocal p; v = struct.unpack_from('<I', b, p)[0]; p += 4; return v
        def skip(n):
            nonlocal p; p += (n + 3) & ~3
        nr = u32(); rows = [struct.unpack_from('<9h', b, p + 18 * i) for i in range(nr)]; skip(18 * nr)
        for i in range(u32()):
            su, tn, nc = u32(), u32(), u32(); cells = struct.unpack_from('<%dh' % (4 * nc), b, p); skip(8 * nc); nf = u32(); tris = struct.unpack_from('<%df' % nf, b, p); skip(4 * nf)
            meshes.append((su, tn, cells, tris))
        o['tail'] = b[p:]
    o['rows'] = rows; o['meshes'] = meshes
    return o
A, B = rd(sys.argv[1]), rd(sys.argv[2]); bad = 0
def rep(name, ok, extra=''):
    global bad
    print('%-14s %s %s' % (name, 'EQUAL' if ok else 'DIFFERENT', extra)); bad += 0 if ok else 1
rep('header', A['hdr'] == B['hdr'], '' if A['hdr'] == B['hdr'] else '%s / %s' % (A['hdr'], B['hdr']))
d = [i for i in range(74 * 74) if A['hm'][i] != B['hm'][i]]; rep('height map', not d, '%d cells, first %s' % (len(d), [(i % 74, i // 74, '%04X' % A['hm'][i], '%04X' % B['hm'][i]) for i in d[:5]]) if d else '')
if A['hdr'][4:6] == B['hdr'][4:6]:
    W = A['hdr'][4]
    d = [i for i in range(len(A['pic'])) if A['pic'][i] != B['pic'][i]]; rep('picture', not d, '%d px, first %s' % (len(d), [(i % W, i // W, A['pic'][i], B['pic'][i]) for i in d[:6]]) if d else '')
    d = [i for i in range(len(A['z'])) if A['z'][i] != B['z'][i]]; rep('z16', not d, '%d px, first %s' % (len(d), [(i % W, i // W, A['z'][i], B['z'][i]) for i in d[:6]]) if d else '')
rep('exits', A['ex'] == B['ex']); rep('plant models', A['pl'] == B['pl'], '' if A['pl'] == B['pl'] else '%d / %d' % (len(A['pl']), len(B['pl'])))
rep('light rows', A['rows'] == B['rows'], '' if A['rows'] == B['rows'] else str([(x, y) for x, y in zip(A['rows'], B['rows']) if x != y][:4]))
ok = len(A['meshes']) == len(B['meshes']) and all(a[:3] == b[:3] for a, b in zip(A['meshes'], B['meshes']))
md = max((max((abs(a[3][i] - b[3][i]) for i in range(min(len(a[3]), len(b[3]))) if i % 6 < 3), default=0) for a, b in zip(A['meshes'], B['meshes'])), default=0)   # positions
nd = sum(sum(1 for i in range(min(len(a[3]), len(b[3]))) if i % 6 >= 3 and abs(a[3][i] - b[3][i]) > 0.01) for a, b in zip(A['meshes'], B['meshes']))   # normals: the Python path rebuilds them
# from its moved, 3 decimal OBJ copy (smoothing over near-duplicate vertices can change a few); the game's composer keeps the original model's
rep('mesh cells', ok, '' if ok else str([(i, a[:2], b[:2], sum(1 for x, y in zip(a[2], b[2]) if x != y)) for i, (a, b) in enumerate(zip(A['meshes'], B['meshes'])) if a[:3] != b[:3]][:4]))
rep('mesh corners', md <= 0.002, 'max position difference %.4f, %d normal components differ (information)' % (md, nd))
rep('light tail', A.get('tail') == B.get('tail'))
print('RESULT:', 'SAME ROOM' if not bad else '%d part(s) differ' % bad); sys.exit(1 if bad else 0)

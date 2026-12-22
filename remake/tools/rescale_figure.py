#!/usr/bin/env python3
"""rescale_figure.py FACTOR FILE.glb [FILE.glb ...] : makes a finished, rigged figure larger or smaller without touching anything else (the look, eyes, painted shadows, clips stay).
Scales vertex positions (morph targets too), node translations, the translation part of the bind matrices and translation tracks, in place; the object scale stays 1.
Order: study, massan_contrast, game/near (main.gd compares the file times).  Used 2026-12-22: Massan's and Gumi's child from 1/2 to 2/3 of an adult (factor 4/3);
the size of a fresh build is recipes/figure_height.py."""
import json, struct, sys
import numpy as np

def rescale(path, k):
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + n]); rest = bytearray(raw[20 + n:]); blob = memoryview(rest)[8:]; done = set()
    def scale(i, cols):
        if i in done: return
        done.add(i); a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'VEC3': 3, 'MAT4': 16}[a['type']]
        assert a['componentType'] == 5126 and 'sparse' not in a, 'float data only'
        s = v.get('byteStride', 4 * w) // 4; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); d = np.frombuffer(blob, '<f4', count=s * (a['count'] - 1) + w, offset=o)
        for c in cols: d[c::s] *= k
        for key in ('min', 'max'):
            if key in a:
                for c in cols: a[key][c] = float(np.float32(a[key][c] * k))
    for m in doc['meshes']:
        for p in m['primitives']:
            for t in [p['attributes']] + p.get('targets', []):
                if 'POSITION' in t: scale(t['POSITION'], (0, 1, 2))
    for s in doc.get('skins', []): scale(s['inverseBindMatrices'], (12, 13, 14))
    for a in doc.get('animations', []):
        for c in a['channels']:
            if c['target']['path'] == 'translation': scale(a['samplers'][c['sampler']]['output'], (0, 1, 2))
    for x in doc['nodes']:
        assert 'matrix' not in x
        if 'translation' in x: x['translation'] = [t * k for t in x['translation']]
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(raw[:8] + struct.pack('<I', 20 + len(j) + len(rest)) + struct.pack('<I', len(j)) + raw[16:20] + j + bytes(rest))
    hi = max(doc['accessors'][p['attributes']['POSITION']]['max'][1] for m in doc['meshes'] for p in m['primitives']); print('%s: x %.4f, highest point at rest %.3f' % (path, k, hi))

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    a, _, b = sys.argv[1].partition('/')
    for f in sys.argv[2:]: rescale(f, float(a) / float(b or 1))

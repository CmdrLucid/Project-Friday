"""White points on our figures (user 2026-12-24: Friday's hair): their colours come from a picture of 64 x 64 fields named 'Gouache', white where no field
lies.  At the rim of a triangle the edge smoothing (MSAA) reads the picture where the middle of the pixel is, OUTSIDE the triangle; on a hair-thin triangle
that is far away: in the field above, below or beside, or in the white.  Cure: the fields that are used stand side by side in ONE row, every corner lies in
the middle column of its field, and the picture ends there (no repeat): whatever is read beside the triangle has the same colour, only lighter or darker.
A field is painted the same from left to right, so the figure looks as before.  Left alone (printed): figures with a pattern in a field (Zak, chicken, dog) and
those with triangles that join two ROWS of the old picture, their borders would look different.

python3 remake/lib/palette_uv.py FILE.glb ...      changes the files in place; a file that is done already stays untouched.  fix(path) for the recipes (numpy only, runs in Blender)."""
import json, os, struct, sys, zlib
import numpy as np
FIELD, WIDE = 64, 8      # field in the old picture; width of its column in the new one

def png_read(b):
    w, h, depth, kind, _, _, lace = struct.unpack('>IIBBBBB', b[16:29]); n = {0: 1, 2: 3, 6: 4}.get(kind); assert depth == 8 and n and not lace, 'unknown PNG'; i, z = 8, b''
    while i < len(b):
        k = struct.unpack('>I', b[i:i+4])[0]; z += b[i+8:i+8+k] if b[i+4:i+8] == b'IDAT' else b''; i += k+12
    raw = np.frombuffer(zlib.decompress(z), 'u1').reshape(h, w*n+1); out = np.zeros((h, w*n), 'u1'); up = np.zeros(w*n, int)
    for y in range(h):
        f, r = raw[y, 0], raw[y, 1:].astype(int); c = r.copy()
        if f == 2: c = (r+up) & 255
        elif f:
            for x in range(w*n):
                a = c[x-n] if x >= n else 0; u = up[x]; q = up[x-n] if x >= n else 0; e = a+u-q; pa, pb, pc = abs(e-a), abs(e-u), abs(e-q)
                c[x] = (r[x]+(a if f == 1 else (a+u)//2 if f == 3 else a if pa <= pb and pa <= pc else u if pb <= pc else q)) & 255
        out[y] = c; up = c
    return out.reshape(h, w, n)[..., :3] if n > 1 else out.reshape(h, w, 1).repeat(3, 2)

def png_write(a):
    part = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d)); h, w = a.shape[:2]
    return b'\x89PNG\r\n\x1a\n'+part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))+part(b'IDAT', zlib.compress(b''.join(b'\0'+a[y].tobytes() for y in range(h)), 9))+part(b'IEND', b'')

def fix(path):
    """number of colour pictures that were put in order; a file of an unknown kind stays as it is"""
    try: return order(str(path))
    except AssertionError as e: print('palette_uv: left as it is,', os.path.basename(str(path)), 'unknown kind', e, flush=True); return 0

def order(path):
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20+n]); start = 20+n+8; V = d['bufferViews']; part = [bytearray(b[start+v.get('byteOffset', 0):][:v['byteLength']]) for v in V]; use = {}
    for mesh in d.get('meshes', []):
        for p in mesh['primitives']:
            t = d['materials'][p['material']].get('pbrMetallicRoughness', {}).get('baseColorTexture') if 'material' in p else None; k = p['attributes'].get('TEXCOORD_%d' % t.get('texCoord', 0)) if t else None
            if k is not None: use.setdefault(d['textures'][t['index']]['source'], {}).setdefault(k, []).append((p, mesh['name']))
    count = 0
    for pic, coords in use.items():
        im = d['images'][pic]
        if im.get('name', '') != 'Gouache' and not im.get('name', '').startswith('Gouache.') or 'bufferView' not in im: continue
        a = png_read(bytes(part[im['bufferView']])); h, w = a.shape[:2]; assert w % FIELD == 0 and h % FIELD == 0, path
        got = {}                                                         # clip: thinning the triangles can carry a corner a hair over the rim of the picture
        for k in coords:
            c = d['accessors'][k]; v = V[c['bufferView']]; assert c['componentType'] == 5126 and v.get('byteStride', 8) == 8, path; o = c.get('byteOffset', 0); uv = np.frombuffer(bytes(part[c['bufferView']][o:o+c['count']*8]), '<f4').reshape(-1, 2).copy().clip(0, 1-1e-6); got[k] = (c, o, uv, np.floor(uv[:, 1]*h/FIELD).astype(int)*(w//FIELD)+np.floor(uv[:, 0]*w/FIELD).astype(int))
        fields = {int(x) for g in got.values() for x in np.unique(g[3])}; cols = w//FIELD; why = ''
        if max(int(np.ptp(a[f//cols*FIELD:(f//cols+1)*FIELD, f % cols*FIELD+7:f % cols*FIELD+57].astype(int), 1).max()) for f in fields) > 12: why = 'pattern in a field'
        for k, users in coords.items():
            for p, name in users:                                        # a triangle over a border runs through the fields between: they stay side by side
                i = d['accessors'][p['indices']]; v = V[i['bufferView']]; kind = {5121: 'u1', 5123: '<u2', 5125: '<u4'}[i['componentType']]; o = i.get('byteOffset', 0); g = got[k][3][np.frombuffer(bytes(part[i['bufferView']][o:o+i['count']*int(kind[-1])]), kind)].reshape(-1, 3)
                for lo, hi in {(int(x.min()), int(x.max())) for x in g[g.min(1) != g.max(1)]}:
                    if lo//cols != hi//cols: why = 'triangles over two rows'
                    fields |= set(range(lo, hi+1))
        if why: print('palette_uv: left as it is,', os.path.basename(path), why, flush=True); continue
        fields = sorted(fields); place = {f: i for i, f in enumerate(fields)}; new = np.zeros((FIELD, len(fields)*WIDE, 3), 'u1')
        for f, i in place.items(): y, x = f//(w//FIELD)*FIELD, f % (w//FIELD)*FIELD; new[:, i*WIDE:(i+1)*WIDE] = np.round(a[y:y+FIELD, x+4:x+FIELD-4].astype(float).mean(1))[:, None]      # the thin streaks from left to right are averaged
        for c, o, uv, f in got.values():
            out = np.stack([(np.vectorize(place.get)(f)+.5)/len(fields), uv[:, 1]*h/FIELD % 1.], 1).astype('<f4'); part[c['bufferView']][o:o+c['count']*8] = out.tobytes()
            if 'min' in c: c['min'], c['max'] = [float(x) for x in out.min(0)], [float(x) for x in out.max(0)]
        part[im['bufferView']] = bytearray(png_write(new)); im['name'] = 'Palette'+im['name'][7:]; count += 1
        for t in d['textures']:
            if t['source'] == pic: d.setdefault('samplers', []).append({'magFilter': 9729, 'minFilter': 9729, 'wrapS': 33071, 'wrapT': 33071}); t['sampler'] = len(d['samplers'])-1
    if count:
        whole = b''
        for v, q in zip(V, part): whole += b'\0'*(-len(whole) % 4); v['byteOffset'] = len(whole); v['byteLength'] = len(q); whole += bytes(q)
        whole += b'\0'*(-len(whole) % 4); d['buffers'][0]['byteLength'] = len(whole); j = json.dumps(d, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
        with open(path+'.neu', 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(whole))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(whole), b'BIN\0')+whole)
        os.replace(path+'.neu', path)
    return count

if __name__ == '__main__':
    for q in sys.argv[1:]: print(q, fix(q), 'colour pictures put in order', flush=True)

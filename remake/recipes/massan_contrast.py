"""Stronger contrast for Massan's people, to go with Nigel's charm01 (user 2026-12-22: 'die restlichen Dorfbewohner auch an den neuen Kontrast angleichen').
Reads the finished study GLBs and writes painted copies to massan_contrast/ (same sub folders); the originals stay. Shape, rig and clips are not touched.
Painted into one vertex colour (COLOR_0) and the base colour factors: dark folds between tufts and under the clothes, the shadow of the mane on the
forehead, darker legs, a lighter lower half of the iris. Then tools/game_figures.py makes the game files.

    flatpak run --filesystem=home --command=blender org.blender.Blender -b --factory-startup --python-exit-code 1 -P remake/recipes/massan_contrast.py [-- PART_OF_NAME]"""
from math import *
from pathlib import Path
import json, os, random, struct, sys
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
ROOT = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets')); only = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else ''
PEOPLE = ['massan_bear01/Massan.glb', 'massan_villager/Massan.glb', 'massan_villager/ochre/Massan_Ocker.glb', 'massan_villager/gumi/Gumi.glb', 'massan_woman/Gumi.glb', 'massan_woman/ochre/Massan.glb', 'massan_child/Massan_Kind.glb', 'massan_child/gumi/Gumi_Kind.glb']
# material: (multiply, dark folds, darkest value)
# User on the first try: 'definitiv zu viel Schatten, vor allem unter der Schnauze': no paint at all on muzzle and beard, only soft folds elsewhere.
# (Most of it was the light: cold light from below. Fixed in godot/massan.gd, bounce_col.)
FUR, CLOTH = (.32, .78), (.30, .78)
TONE = dict(russet=((1, .97, .95), *FUR), mane=((.86, .80, .77), .45, .68), copper=((1, 1, 1), *FUR), light=((1, 1, 1), .2, .85), paw=((.90, .86, .84), .3, .75), ear=((1, .95, .93), .2, .85),
            brow=((.60, .52, .50), 0, 1), pine=((.90, .94, .93), *CLOTH), fold=((.76, .79, .79), *CLOTH), belt=((.80, .77, .77), .3, .75), sash=((.88, .88, .90), .3, .75), sole=((.8, .76, .76), .2, .8), ash=((.9, .87, .85), .3, .7))
def st(x): x = min(1., max(0., x)); return x*x*(3-2*x)
TYPES = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
DIRS = [V((sqrt(1-z*z)*cos(i*2.39996), z, sqrt(1-z*z)*sin(i*2.39996))) for i in range(48) for z in [(i+.5)/24-1]]
for rel in PEOPLE:
    if only not in rel: continue
    raw = (ROOT/rel).read_bytes(); n = struct.unpack_from('<I', raw, 12)[0]; doc = json.loads(raw[20:20+n]); data = bytearray(raw[28+n:28+n+struct.unpack_from('<I', raw, 20+n)[0]]); random.seed(7)
    def arr(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; t = np.dtype(TYPES[a['componentType']]); w = WIDTH[a['type']]; return np.frombuffer(bytes(data), t, a['count']*w, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, w)
    prims = [(p, doc['materials'][p['material']]['name'].split('.')[0], arr(p['attributes']['POSITION']), arr(p['attributes']['NORMAL']), arr(p['indices']).reshape(-1, 3)) for m in doc['meshes'] for p in m['primitives']]
    P, F, k = [], [], 0
    for _, _, x, _, f in prims: P += [V(map(float, q)) for q in x]; F += [tuple(int(i)+k for i in t) for t in f]; k += len(x)
    solid = BVHTree.FromPolygons(P, F); H = max(p.y for p in P)-min(p.y for p in P); floor = min(p.y for p in P); R = H*.05
    hair = [(V(map(float, q))) for _, name, x, _, _ in prims if name in ('mane', 'copper', 'light') for q in x]; mane = None; mv, mf, k = [], [], 0
    for _, name, x, _, f in prims:
        if name in ('mane', 'copper'): mv += [V(map(float, q)) for q in x]; mf += [tuple(int(i)+k for i in t) for t in f]; k += len(x)
    mane = BVHTree.FromPolygons(mv, mf); eyes = np.concatenate([x for _, name, x, _, _ in prims if name == 'iris']); lo, hi = eyes[:, 1].min(), eyes[:, 1].max(); front = float(np.sign(eyes[:, 2].mean())); ey = (lo+hi)/2
    LIGHT = [V((random.uniform(-.15, .15), 1, front*(.32+random.uniform(-.12, .12)))).normalized() for _ in range(16)]
    for p, name, x, nor, f in prims:
        col = np.ones((len(x), 3), '<f4'); mat = doc['materials'][p['material']]
        if name in TONE:
            mul, fold, dark = TONE[name]; val = np.ones(len(x))
            for i in range(len(x)):
                q = V(map(float, x[i])); u = V(map(float, nor[i])); t = w = 0.
                if fold:
                    for d in DIRS:
                        c = u.dot(d)
                        if c > .1: w += c; h = solid.ray_cast(q+u*R*.05+d*R*.02, d, R)[3]; t += c*(1 if h is None else h/R*.4)
                    val[i] = max(dark, 1-fold*(1-(t/w if w else 1)))
                if name == 'russet' and q.y > ey-R*.3 and front*q.z > 0:   # shadow of the mane on the forehead, never below the eyes
                    s = sum(mane.ray_cast(q+u*R*.05, d, H*.12)[0] is not None for d in LIGHT)/len(LIGHT); val[i] *= 1-.20*s*st((q.y-ey+R*.3)/(R*.8))
                if name in ('russet', 'mane', 'copper', 'paw'): val[i] *= .93+.07*st((q.y-floor)/(H*.28))                                     # legs a little darker
            tri = np.concatenate([f, f[:, ::-1]]); s = val.copy(); cnt = np.ones(len(x))                                                       # one soft pass
            for a, b in ((0, 1), (1, 2), (2, 0)): np.add.at(s, tri[:, a], val[tri[:, b]]); np.add.at(cnt, tri[:, a], 1)
            col[:] = (s/cnt)[:, None]
        elif name == 'iris':
            u = np.clip((x[:, 1]-lo)/(hi-lo), 0, 1)[:, None]; u = u*u*(3-2*u); col[:] = np.array((.80, .30, .06))*(1-u)+np.array((.17, .035, .012))*u; mat['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, 1]
        elif name == 'white': u = np.clip((x[:, 1]-ey)/(hi-ey)/1.3, 0, 1)[:, None]; col[:] = 1-.42*u; mat['pbrMetallicRoughness']['baseColorFactor'] = [1, .94, .84, 1]; mat['emissiveFactor'] = [.12, .11, .09]
        if name in TONE: b = mat['pbrMetallicRoughness']; c = b.get('baseColorFactor', [1, 1, 1, 1]); mat.setdefault('_mul', TONE[name][0]); b['_new'] = [float(a*m) for a, m in zip(c, TONE[name][0])]+[1.]
        data.extend(bytes(-len(data) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=col.nbytes, target=34962)); data.extend(col.astype('<f4').tobytes()); doc['accessors'].append(dict(bufferView=len(doc['bufferViews'])-1, componentType=5126, count=len(col), type='VEC3')); p['attributes']['COLOR_0'] = len(doc['accessors'])-1
    for m in doc['materials']:
        m.pop('_mul', None); b = m['pbrMetallicRoughness']
        if '_new' in b: b['baseColorFactor'] = b.pop('_new')
    data.extend(bytes(-len(data) % 4)); doc['buffers'] = [dict(byteLength=len(data))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4); out = ROOT/'massan_contrast'/rel; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(struct.pack('<4sIII4s', b'glTF', 2, 28+len(js)+len(data), len(js), b'JSON')+js+struct.pack('<I4s', len(data), b'BIN\0')+data); print('DONE', rel, len(P), 'points, height', round(H, 2), 'front', front, flush=True)

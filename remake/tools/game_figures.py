"""Build lighter animated GLBs from local Blender exports, without editing the sources.

Run with the Deck hdvenv Python (NumPy, Pillow) and Blender's libmeshoptimizer.
The known inputs are indexed triangle exports with uncompressed accessor data.
All animation, rest, skin and morph weights stay in their original coordinate space.
"""
from pathlib import Path
import argparse
import ctypes
import io
import json
import os
import struct
import tempfile
import numpy as np

ROOT = Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))
SOURCES = [
    'nigel_study/charm01/Nigel.glb',
    'massan_bear01/Massan.glb', 'massan_villager/Massan.glb',
    'massan_villager/ochre/Massan_Ocker.glb', 'massan_villager/gumi/Gumi.glb',
    'massan_woman/Gumi.glb', 'massan_woman/ochre/Massan.glb',
    'massan_child/Massan_Kind.glb', 'massan_child/gumi/Gumi_Kind.glb',
]
TYPES = {5121:'u1', 5123:'<u2', 5125:'<u4', 5126:'<f4'}
WIDTH = {'SCALAR':1, 'VEC2':2, 'VEC3':3, 'VEC4':4, 'MAT4':16}


class Source:
    def __init__(self, path):
        b = path.read_bytes()
        magic, version, length, size, kind = struct.unpack_from('<4sIII4s', b)
        if (magic, version, length, kind) != (b'glTF', 2, len(b), b'JSON'):
            raise ValueError(path)
        doc = self.doc = json.loads(b[20:20+size])
        self.views = doc.pop('bufferViews')
        self.accessors = doc.pop('accessors')
        self.data = memoryview(b)[28+size:]
        if len(doc['buffers']) != 1 or any('byteStride' in v for v in self.views):
            raise ValueError('Expected a Blender GLB without interleaved buffers')

    def raw(self, i):
        v = self.views[i]
        start = v.get('byteOffset', 0)
        return self.data[start:start+v['byteLength']]

    def array(self, i):
        a = self.accessors[i]
        dtype, shape = TYPES[a['componentType']], (a['count'], WIDTH[a['type']])
        if 'bufferView' in a:
            buf = self.raw(a['bufferView'])
            values = np.frombuffer(buf,dtype,count=shape[0]*shape[1],offset=a.get('byteOffset',0)).reshape(shape)
        else:
            values = np.zeros(shape,dtype)
        if 'sparse' in a:
            sp = a['sparse']
            ix, val = sp['indices'], sp['values']
            rows = np.frombuffer(self.raw(ix['bufferView']),TYPES[ix['componentType']],sp['count'],ix.get('byteOffset',0))
            values = values.copy()
            values[rows] = np.frombuffer(self.raw(val['bufferView']),dtype,len(rows)*shape[1],val.get('byteOffset',0)).reshape(len(rows),-1)
        if a.get('normalized'):
            # Vertex colours: stored as fractions of the integer range, written back as floats.
            values = (values/np.iinfo(np.dtype(dtype)).max).astype('<f4')
        return values


class Output:
    def __init__(self, doc):
        self.doc = doc
        self.data = bytearray()
        self.views = doc['bufferViews'] = []
        self.accessors = doc['accessors'] = []
        self.zero = {}

    def put(self, b, target=None):
        self.data.extend(bytes(-len(self.data)%4))
        v = dict(buffer=0, byteOffset=len(self.data), byteLength=len(b))
        if target:
            v['target'] = target
        self.views.append(v)
        self.data.extend(b)
        return len(self.views)-1

    def add(self, data, kind, target=None, bounds=False, morph=False):
        ct = next(k for k,v in TYPES.items() if np.dtype(v)==data.dtype)
        a = dict(componentType=ct, count=len(data), type=kind)
        if bounds:
            a.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())
        if morph:
            rows = np.flatnonzero(data.any(axis=1))
            if not len(rows):
                # Multiple unchanged expressions on one surface can share the zero accessor.
                key = (len(data),kind,bounds)
                if key in self.zero:
                    return self.zero[key]
                self.zero[key] = len(self.accessors)
                rows = np.array([0])
            code = 5123 if len(data)<65536 else 5125
            if len(rows)*(data.strides[0]+np.dtype(TYPES[code]).itemsize) < data.nbytes:
                a['sparse'] = dict(count=len(rows),
                    indices=dict(bufferView=self.put(rows.astype(TYPES[code]).tobytes()),componentType=code),
                    values=dict(bufferView=self.put(data[rows].tobytes())))
        if 'sparse' not in a:
            a['bufferView'] = self.put(data.tobytes(),target)
        self.accessors.append(a)
        return len(self.accessors)-1

    def save(self, path):
        self.data.extend(bytes(-len(self.data)%4))
        self.doc['buffers'] = [dict(byteLength=len(self.data))]
        js = json.dumps(self.doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
        js += b' '*(-len(js)%4)
        blob = (struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(self.data),len(js),b'JSON') +
                js + struct.pack('<I4s',len(self.data),b'BIN\0') + self.data)
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            tmp = Path(stream.name)
            try:
                stream.write(blob)
                stream.close()
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        return len(blob)

def load_simplifier():
    size, ptr = ctypes.c_size_t, ctypes.c_void_p
    so = Path.home()/'.local/share/flatpak/app/org.blender.Blender/x86_64/stable/active/files/blender/lib/libmeshoptimizer.so'
    lib = ctypes.CDLL(os.environ.get('MESHOPT_LIB', str(so)))
    fn = lib.meshopt_simplifyWithAttributes
    fn.restype = size
    fn.argtypes = [ptr,ptr,size,ptr,size,size,ptr,size,ptr,size,ptr,size,ctypes.c_float,ctypes.c_uint,ptr]
    return fn


BRAID = ('pine','fold','trim','fern','flax','sash')


def budget(material, count, hero, far, part):
    if not hero:
        if material in ('white','iris','eye','glint','brow') and not far:
            # The eye layers lie close together on the skull (recipes/massan_eyes.py). Coarser rims would cut through each other.
            return count
        if material in BRAID:
            # Layered, scalloped hems and overlapping sleeve bands need the full rings up close.
            return max(28,round(count*.18)) if far else count
        if material in ('belt','brass','amber','gilt'):
            return max(28,round(count*(.09 if far else .27)))
        return max(28,round(count*(.063 if far else .157)))
    # Reserve samples for overlapping layers, facial features and weapon edges.
    if material=='Arm skin':
        return count     # charm01.py builds it at the size of the game
    if part in ('Raised collar','Hilt ring','Pack mouth','Pack straps','FridayTail'):
        return count if not far else max(200,count//3)
    if part=='Leather cuirass':
        cost = {'Moulded saddle leather':680,'Underlap':560,'Flex panel':280,
                'cord':360,'brass':112,'oak':312,'lace':220,'Forest green shirt':300}
        goal = cost[material]
    elif part=='Folded pack flap':
        goal = {'Soft leather':900,'Deep suede':600,     # arches over Friday in Idle
                'cord':284,'Waxed thread':100}[material]
    elif part in ('Rolled cuffs.L','Rolled cuffs.R'):
        goal = {'Cloud blue lining':1500}.get(material,320)     # the slanting folds need their points
    elif part in ('Sphere','Sphere.001') and material=='Forest green shirt':
        goal = 400     # the balls of the shoulders (Armhole.L / .R): coarser, their edge on the sleeve is jagged
    elif part!='Sphere.123':
        goal = min(round(count*.14),100)
    elif material in ('Blue steel','Bright edge','Fuller','Silver bevel','Cabochon','Silver seams',
                      'Chestnut chape','Shadow','Soft silver'):
        return count if not far else max(36, count//2)
    else:
        rates = {'skin':.054,'hair':.064,'honey':.063,'wheat':.046,'ochre':.048,
                 'brow':.037,'lash':.062,'lip':.059,'rose':.058,'nail':.018,'oak':.035,
                 'ivory':.14,'black':.105,'iris':.125,'glint':.068,'gun':.032,'leather':.037,
                 'brass':.038,'cord':.14,'sole':.034,'rubber':.015,'lace':.064,
                 'Forest green shirt':.38,'Shadowed linen':.119,'Slate twill':.024,
                 'Oiled calfskin':.069,'Cognac toe':.061,'Bridle leather':.037,
                 'Rubbed edges':.041,'Russet hide':.035,
                 'Hilt gold':.26,'Grip wrap':.17,'Grip leather':.05,'Amethyst':1.}
        goal = round(count*rates.get(material,.048))
    if material in ('Oiled calfskin','Bridle leather','Cognac toe','Forest green shirt',
                    'Cloud blue lining','Lower turn','lace','Shadowed linen','cord','Chestnut chape'):
        return max(40,round(goal*(.75 if far else 1)))
    return max(24 if far else 48,round(goal*(.43 if far else 1)))

def collapse(fn, ids, attrs, shapes, goal, mat):
    xyz = attrs['POSITION']
    if ids.size%3 or ids.max() >= len(xyz) or xyz.dtype != np.float32 or not xyz.flags.c_contiguous:
        raise ValueError('Invalid source indices or positions')
    if ids.size <= goal*3:
        return ids
    # Never move a vertex. The surviving indices select the original UVs, normals,
    # four skin influences and all expression deltas together.
    span = max(.001,float(np.ptp(xyz,axis=0).max()))
    channels = [attrs['NORMAL']]
    thin = mat in ('Cognac toe','Bridle leather','Rubbed edges','oak','cord','Seam','Waxed thread','lace','rubber')
    weights = [.15 if thin else (.044 if mat in ('honey','hair','wheat','ochre') else .012)]*3
    for target in shapes:
        delta = target.get('POSITION')
        if delta is not None and np.any(delta):
            channels.append(delta)
            weights.extend([.22/span]*3)
    painted = attrs.get('COLOR_0')
    if painted is not None and np.ptp(painted[:,:3],axis=0).max()>.08 and len(weights)<=29:
        # Shadows painted per vertex (recipes/nigel/charm01.py) keep their edges.
        channels.append(painted[:,:3])
        weights.extend([.05]*3)
    attr = np.ascontiguousarray(np.column_stack(channels),dtype='f')
    w = np.array(weights,dtype='f')
    if len(w)>32 or len(attr)!=len(xyz):
        raise ValueError('Unexpected attribute layout')
    out = np.empty_like(ids)
    # Regularize + Permissive. Keep triangles well distributed on layered clothes.
    flags = 32 | 16
    # Adjacent materials share the wavy hem. Pin open edges to prevent cracks.
    if mat in BRAID:
        flags |= 1
    size = fn(out.ctypes.data,ids.ctypes.data,ids.size,xyz.ctypes.data,len(xyz),xyz.strides[0],
              attr.ctypes.data,attr.strides[0],w.ctypes.data,len(w),None,goal*3,1.,flags,None)
    if size < 3 or size%3 or size > ids.size or out[:size].max() >= len(xyz):
        return ids
    return out[:size]


def textures(src, dest, far):
    from PIL import Image
    # The source images are small, mostly monochrome repeating fabric and leather swatches.
    # Palette PNG keeps the pattern and needs no texture codec extension in Godot.
    for image in dest.doc.get('images',[]):
        raw = src.raw(image['bufferView'])
        im = Image.open(io.BytesIO(raw))
        if image['mimeType']!='image/png' or im.convert('RGBA').getextrema()[3]!=(255,255):
            raise ValueError('Expected opaque PNG swatches')
        im = im.convert('RGB')
        im.thumbnail((64,64) if far else ((512,256) if len(dest.doc['meshes'])>1 else (128,128)), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.quantize(colors=64 if far else 128).save(buf,format='PNG',optimize=True)
        image['bufferView'] = dest.put(buf.getvalue())


def build(path, output, fn, far):
    if path.resolve()==output.resolve():
        raise ValueError('Refusing to overwrite the source')
    src = Source(path)
    doc = src.doc
    dest = Output(doc)
    hero = path.name=='Nigel.glb'
    count = before = vertices = 0
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            if p.get('mode',4)!=4:
                raise ValueError('Expected triangles')
            attrs = {k:src.array(i) for k,i in p['attributes'].items()}
            shapes = [{k:src.array(i) for k,i in t.items()} for t in p.get('targets',[])]
            mat = doc['materials'][p['material']]['name']
            ids = src.array(p['indices']).astype('<u4').ravel()
            before += ids.size//3
            goal = budget(mat,ids.size//3,hero,far,mesh['name'])
            if hero and mat=='skin' and 'COLOR_0' in attrs:
                goal = round(goal*1.6)
            new = collapse(fn,ids,attrs,shapes,goal,mat)
            keep, inverse = np.unique(new,return_inverse=True)
            count += new.size//3
            vertices += len(keep)
            p['indices'] = dest.add(inverse.astype('<u2' if len(keep)<65535 else '<u4').reshape(-1,1),'SCALAR',34963)
            for k,arr in attrs.items():
                p['attributes'][k] = dest.add(arr[keep], 'VEC%d'%arr.shape[1],34962,k=='POSITION')
            for target,values in zip(p.get('targets',[]),shapes):
                for k,arr in values.items():
                    target[k] = dest.add(arr[keep],'VEC3',34962,k=='POSITION',True)
    # Copy the bind matrices and animation samples exactly, including their time bounds.
    remap, identical = {}, {}
    def passthrough(i):
        if i not in remap:
            a = src.accessors[i]
            data = src.array(i)
            token = (a['type'], 'min' in a, data.dtype, data.tobytes())
            if token not in identical:
                identical[token] = dest.add(data,a['type'],bounds='min' in a)
            remap[i] = identical[token]
        return remap[i]
    for skin in doc['skins']:
        skin['inverseBindMatrices'] = passthrough(skin['inverseBindMatrices'])
    for a in doc['animations']:
        for sampler in a['samplers']:
            for key in ('input','output'):
                sampler[key] = passthrough(sampler[key])
    textures(src,dest,far)
    size = dest.save(output)
    print(output.relative_to(ROOT) if output.is_relative_to(ROOT) else output,
          f'{before:,} -> {count:,} triangles, {vertices:,} vertices, {size/1e6:.3f} MB',flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all',action='store_true',help='Include villagers')
    parser.add_argument('--only',help='One source, e.g. nigel_study/idle01/Nigel.glb (a trial or an older figure)')
    args = parser.parse_args()
    fn = load_simplifier()
    for name in [args.only] if args.only else SOURCES if args.all else SOURCES[:1]:
        build(ROOT/name,ROOT/'game'/'near'/name,fn,False)

"""Add speech and eyebrow motion to the approved figures (source and destination game/near folders).
Run with the Deck hdvenv after modelling, before game_models.py collect. The island indices
refer to the finished meshes at a8b52b47. No vertex or colour changes in the rest pose.
"""
from pathlib import Path
import sys
import numpy as np
from face_shapes import Face, Glb, cavity, finish

# Mouth line, left and right brow islands, height of the mouth as a check, extra lip pieces.
PARTS = {
    "castle_folk/Dwarf": (27, [15,58], 17.76),
    "castle_folk/Gnome": (27, [15,58], 17.76),
    "castle_folk/Dwarf_Woman": (30, [17,60], 17.35, [31]),
    "castle_folk/Lara": (27, [28,42], 25.70, [26,34]),
    "castle_folk/Mir": (115, [79,182], 26.98, [124]),
    "castle_folk/Shopkeeper": (33, [12,74], 22.89, [41]),
    "castle_folk/Soldier": (24, [12,59], 21.90, [30]),
    "duke/Duke": (146, [287,390], 27.12, [289,244]),
    "castle_folk/Moralis": (16, [14,20], 21.66),
    "pockets/Pockets": (27, [35,70], 23.25, [34]),
    "townsfolk/Boy": (30, [11,72], 14.84, [35,37,38]),
    "townsfolk/Girl": (270, [44,625], 14.82, [336]),
    "townsfolk/Cook": (127, [66,372], 22.18, [151]),
    "townsfolk/Man_Red": (47, [16,125], 22.13, [59]),
    "townsfolk/Man_Blue": (50, [16,132], 22.11, [64]),
    "townsfolk/Man_Brown": (50, [16,132], 22.11, [64]),
    "townsfolk/Sailor": (50, [17,132], 22.11, [64]),
    "townsfolk/Old_Man_Yellow": (34, [44,47,60,67], 21.34, [38]),
    "townsfolk/Old_Woman": (37, [34,38,46,65], 20.24),
    "townsfolk/Woman_Blond": (36, [22,77], 22.42, [37]),
    "townsfolk/Woman_Red": (36, [22,77], 22.42, [37]),
    "townsfolk/Woman_Brown": (30, [18,64], 22.42, [31]),
}
for group, config in [
    (['massan_bear01/Massan','massan_villager/Massan','massan_villager/gumi/Gumi',
      'massan_villager/ochre/Massan_Ocker'], (3, [2,4], 19.74)),
    (['massan_child/Massan_Kind','massan_child/gumi/Gumi_Kind'], (1, [3,4], 12.38)),
    (['massan_woman/Gumi','massan_woman/ochre/Massan'], (2, [3,4], 19.88)),
]:
    PARTS.update({'massan_contrast/'+file: config for file in group})


def expression(name, face, mouth, brows, height, lips=()):
    line = face.P[face.isl[mouth]]
    assert abs(line[:,1].mean()-height) < .05
    face.take['mouth'] = face.isl[mouth]
    face.take['brows'] = np.concatenate([face.isl[i] for i in brows])
    brow = face.P[face.take['brows']]
    assert brow[:,1].min() > height + 1 and brow[:,0].min() < 0 < brow[:,0].max()
    width = np.ptp(line[:,0])
    opening = np.clip(width*.26, .33, .62)
    centre = (line[:,0].max()+line[:,0].min())*.5

    def speak(p):
        x,y,z = p.T
        # The curved top of the mouth stays put. Open most at its centre.
        close = abs(x[:,None]-x) < .055*width
        top = np.where(close,y,-np.inf).max(axis=1)
        bottom = np.where(close,y,np.inf).min(axis=1)
        low = (top-y)/np.maximum(.025,top-bottom)
        fall = opening * low * np.maximum(0, 1-((x-centre)/(.48*width))**2)
        return np.stack([x*0,-fall,-.12*fall],1)

    def lift(amount):
        def move(p):
            x = abs(p[:,0])
            outer = (x-x.min())/np.ptp(x)
            up = amount*(1-.65*outer)
            return np.stack([x*0,up, (.16 if name == "duke/Duke" else -.16)*up],1)
        return move

    talk = {'mouth': speak}
    for i in lips:
        name = 'lip'+str(i)
        face.take[name] = face.isl[i]
        lip = face.P[face.isl[i]]
        assert abs(lip[:,0].mean()) < .3 and abs(lip[:,1].mean()-height)<1
        if lip[:,1].mean() < height-.19:
            talk[name] = lambda p: np.zeros_like(p) + (0,-opening*.82,-opening*.18)
        elif lip[:,1].mean() < height:
            talk[name] = speak
    def shift(part, ids, dy):
        face.take[part] = np.concatenate([face.isl[i] for i in ids])
        talk[part] = lambda p: np.zeros_like(p) + (0,dy,0)

    if name in ('castle_folk/Gnome', 'castle_folk/Dwarf'):
        shift('whiskers', [35,36], .16)
        shift('beard', [26,32,37,44,47], -.34)
    if name == 'castle_folk/Moralis':
        del face.take['mouth'], talk['mouth']
        shift('whiskers', [16,18], .23)
        shift('beard', [15,19], -.18)
    if name == 'pockets/Pockets':
        shift('whiskers', [36,37,40,63,67,68,69], .17)
    if name in ('castle_folk/Lara', 'pockets/Pockets'):
        # Make room for a dark opening between the sculpted upper and lower lips.
        lara = name == 'castle_folk/Lara'
        face.take['skin'] = face.isl[30 if lara else 71]
        z = face.skin()
        del face.take['skin']
        top = 25.71 if lara else 23.33
        cavity(face, z, 'Talk', lambda u: top+.035*u*u,
               lambda u: top-.35+.385*u*u, .65 if lara else .57,
               proud=.16 if lara else .195, back=.215, push=.025, colour='421d1c')
        del talk['mouth']
        shift('lip34', [34], -.29)
        if not lara:
            talk['mouth'] = speak
    scale = np.clip(np.ptp(brow[:,0])*.073,.24,.55)
    return {'Talk': talk, 'Brows up': {'brows': lift(scale)}, 'Brows down': {'brows': lift(-scale*.63)}}


def build(name, src, dst):
    g = Glb(src)
    j = g.j
    assert not any(m['name']=='Face' for m in j['meshes']), 'already prepared'
    node = next(n for n in j['nodes'] if n.get('mesh') == 0)
    prims = j['meshes'][0]['primitives']
    prim = next(q for q in prims if j['materials'][q['material']]['name']=='brow') if name.startswith('massan_') else prims[0]
    if name == 'castle_folk/Moralis':
        prim = prims[1]  # the whiskers cover his mouth
    at = {k:g.get(v) for k,v in prim['attributes'].items()}
    p = at['POSITION'].astype(float)
    indices = g.get(prim['indices']).ravel().astype(np.int64)
    face = Face(p, indices)
    moves = expression(name, face, *PARTS[name])
    if name == 'castle_folk/Moralis':
        skin = prims[0]
        head = Face(g.get(skin['attributes']['POSITION']), g.get(skin['indices']).ravel())
        head.take['skin'] = head.isl[65]
        cavity(face, head.skin(), 'Talk', lambda u: 21.64,
               lambda u: 21.64-.37*(1-u*u), .56, proud=.13, back=.17)
    dst.parent.mkdir(parents=True, exist_ok=True)
    finish(g, face, moves, node, prim, at, p, indices, name, src, dst)


if __name__ == '__main__':
    source, dest = map(Path, sys.argv[1:3])
    for name in sys.argv[3:] or PARTS:
        build(name, source/(name+'.glb'), dest/(name+'.glb'))

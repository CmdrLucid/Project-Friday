"""townsfolk_base.py - frame shared by townsfolk.py and castle_folk.py: skin tones and `figure` = one person from the empty scene to the game file (call after -- : NAME ... [--preview], without a name all)."""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians, exp
import bpy
from mathutils import Vector as V, Matrix as M
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'lib')]
import peoplekit as pe
from peoplekit import sculpt, body, line, egg, patch, limb, turned, band, X, Y, Z, sides, people, head, shell, fringe, lock, mane, shirt, neckline, vest, belt, skirt, apron, trousers, boots, arms, trunk_shape, around, face, step
from rigkit import thin
H = pe.NIGEL_HEIGHT
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
pick = [a for a in args if not a.startswith('--')]
BROWN = ('24140c', '6a3c1c', '120c0a')
GREEN = ('17301c', '3f8a4a', '0c120c')
BLUE = ('15245c', '4f86d8', '0b1026')
FAIR = dict(skin='f0b892', warm='e0906c', shade='b06f4a', deep='6a3420')
TAN = dict(skin='dc9a6c', warm='c97c54', shade='96582f', deep='4a2616')


def figure(name, build, height=H, stride=1., stand={}, walk={}, shares={}, folder='townsfolk', skirt_=(12.4, .35), own=None, top=None, metal=None, clips=None, **more):
    """one person from the empty scene to the game file"""
    if pick and name not in pick: return
    print('=====', name, flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpt.start()
    build()
    ob, k = pe.finish(name, height, top)
    have = {g.name for g in ob.vertex_groups}
    S = {'Hair': .55, 'Mane': .5, 'Skirt': .6, 'Shirt': .7, 'Waistcoat': .6, 'Boot1': .55, 'Boot-1': .55, 'Arm1': .75, 'Arm-1': .75}
    S.update(shares)
    thin(ob, {g: q for g, q in S.items() if g in have and q < 1})
    if metal: pe.fk.shiny(ob, metal)
    r = pe.rigged(name, ob, k, own, stride, skirt_=skirt_, **more)
    own_clips = clips(r) if clips else []
    pe.save(r, folder, name, [('Stand', pe.REST, pe.stand_clip(r, **stand)), ('Walk', r.w.CYCLE, pe.walk_clip(r, **walk))]+own_clips)



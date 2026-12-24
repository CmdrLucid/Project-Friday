"""Priest of the churches (entity type 16 ENTITY_NPC_PRIEST, sprite graphic $3F; Massan church 597 and the other churches). Static Blender 5.2 game mesh.
Read on the sprite (rows 0 back / 1 front, frame 0): tall violet mitre with a white band and a white stripe curving up its front, human face with a full
brown beard and brown brows, wide white fur collar over the shoulders, long violet robe to the shoes, a red stole hanging down the front, a brown book
held before the belly, brown shoes peeking out under the hem. Colours from his sprite palette: violet 240048 / 6c6cfc, white d8d8d8, red fc2400 / 902424,
skin d8906c, browns b46c00 / 6c4800 / 482400.
Head, face and shoes are the old man's (recipes/old_man.py), coloured brown; the mitre is its own object (the body alone has Nigel's height, as the old
man's stick). Build with factory startup; add -- --preview for pictures of the exported GLB.
"""
import os
import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians
import bpy
from mathutils import Vector as V, Euler

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'lib'))
from figure_height import target_height, verify_standing_height
from friday import model02 as sculpt
from friday.model02 import body, line, egg, X, Y, Z
from joints import check_arm
import old_man as om

base = Path(os.environ.get("LANDSTALKER_REMAKE_ASSETS", Path.home()/'.landstalker_remake/assets'))
out = base/'priest'
game = base/'game/near/priest'
file = game/'Priest.glb'
sides = (-1, 1)
robe, robe_dark, robe_light = '45288f', '2c175f', '6b5bd6'
fur, fur_shade = 'f2ede2', 'd9d2c2'
red, red_dark = 'd02a1c', '8e221d'
cover, cover_dark, page, gold = '6e3c1a', '4a2612', 'eedfbc', 'd9a640'
beard, beard_light = '5e331a', '8a5228'


def head():
    # the old man's head with brown hair: brows, moustache and the (hidden) cap turn brown
    om.hair, om.white, om.silver, om.grey = beard, beard_light, beard, beard
    om.head()
    # no hair under the mitre (the sprite shows none): drop the old man's cap and locks, they are the last part of head()
    m = sculpt.mesh
    first = m.weights.index('Hair')
    keep = [f for f in m.faces if max(f) < first]
    del m.coords[first:], m.weights[first:], m.colors[first:]
    m.faces[:] = keep
    sculpt.group = 'Beard'
    # full beard along the jaw from ear to ear, a rounded chin under the moustache
    egg(beard, (0, -6.45, 20.75), (3.25, 2.15, 2.05), (radians(-8), 0, 0), 24, 14)
    egg(beard, (0, -7.35, 21.35), (2.2, 1.25, 1.2), (0, 0, 0), 18, 10)
    for s in sides:
        egg(beard, (s*3.25, -5.55, 21.9), (1.55, 1.75, 2.05), (0, s*.25, s*.45), 16, 10)
        egg(beard, (s*4.05, -4.25, 23.0), (.95, 1.25, 1.55), (0, s*.2, s*.3), 14, 9)
    # the lower edge in soft round curls, no pointed strands (user 2026-12-22: the strand tips stuck out like spikes)
    for x, y, z, r in [(0, -7.35, 19.55, 1.3), (1.4, -7.05, 19.75, 1.2), (-1.4, -7.05, 19.75, 1.2), (2.6, -6.3, 20.25, 1.05), (-2.6, -6.3, 20.25, 1.05)]:
        egg(beard, (x, y, z), (r, r*.85, r*.8), (0, 0, 0), 16, 10)


def mitre():
    sculpt.group = 'Mitre'
    # tall rounded cap that sits on the brows, a little wider towards the top, as drawn
    # the base follows the skull: on the brows in front, down over the nape behind (back row of the sprite), the ears stay free
    rings = [(27.4, 0, -3.1, 0, 0), (27.5, 0, -3.1, 5.2, 4.95), (29, 0, -3.0, 5.3, 5.0), (32, 0, -2.85, 5.55, 5.1), (35, 0, -2.7, 5.7, 5.15),
             (36.8, 0, -2.65, 5.35, 4.85), (38.1, 0, -2.65, 4.25, 3.85), (38.95, 0, -2.65, 2.5, 2.25), (39.25, 0, -2.65, 0, 0)]
    def nape(rows, deep=5.4):
        def bend(i, t, p, gain):
            back = (1-cos(t))/2                             # 0 front, 1 behind
            k = 1 if i < rows else max(0, 1-(i-rows+1)*.55)
            drop = deep*max(0, back-.3)/.7*k
            return p-V((0, 0, drop)), gain
        return bend
    body(robe, rings, 32, nape(2))
    body(fur, [(27.25, 0, -3.1, 0, 0), (27.3, 0, -3.1, 5.38, 5.13), (28.0, 0, -3.1, 5.48, 5.22), (28.7, 0, -3.05, 5.42, 5.16), (28.8, 0, -3.05, 0, 0)], 32, nape(5))
    # the white stripe curving up the front and over the crown (front row of the sprite)
    line(fur, [(.2, -8.12, 28.6, 0), (.35, -8.18, 29.8, .62, .2), (.75, -8.12, 32, .64, .2), (.95, -8.06, 34.5, .62, .2), (.45, -7.7, 36.6, .6, .2),
               (-.25, -6.6, 38.2, .55, .2), (-.5, -4.7, 39.05, .5, .2), (-.4, -2.4, 39.2, 0)], Y, 8)
    for s in sides:      # dark seams where front and back halves meet
        line(robe_dark, [(s*5.3, -3.0, 28.9, 0), (s*5.42, -2.95, 31, .13), (s*5.74, -2.75, 35, .13), (s*4.55, -2.65, 37.9, .1), (s*2.2, -2.65, 39.0, 0)], X, 6)


def robe_body():
    sculpt.group = 'Robe'
    # long robe, a bell from the shoulders to the hem; the shoes stand inside it
    rings = [(.75, 0, .55, 0, 0), (.8, 0, .55, 6.35, 5.55), (1.4, 0, .55, 6.4, 5.6), (3.5, 0, .6, 6.1, 5.25), (7, 0, .7, 5.55, 4.65), (11, 0, .85, 5.1, 4.2),
             (14.5, 0, .85, 5.0, 4.1), (17.5, 0, .6, 5.25, 4.25), (19.6, 0, .2, 5.15, 4.1), (21.2, 0, -.2, 4.25, 3.6), (22.6, 0, -.15, 3.0, 2.55), (23.3, 0, 0, 0, 0)]
    def folds(i, t, p, gain):
        # soft vertical folds below the waist, darker in their valleys
        k = max(0, (12-p.z)/12)
        f = sin(9*t+.7)
        q = V((p.x, p.y-.55, 0)).normalized()
        return p+q*(.28*k*f), gain*(1+.09*k*f)
    body(robe, rings, 40, folds)
    body(robe_dark, [(.62, 0, .55, 0, 0), (.66, 0, .55, 6.25, 5.45), (.8, 0, .55, 6.2, 5.4), (.82, 0, .55, 0, 0)], 40)   # hem underside, shadow
    # the stole: one wide red band from the collar down the front, ending in a fringe above the hem (drawn a little to his right)
    pts = []
    for z, y in [(20.4, -3.95), (18.5, -4.5), (16, -4.6), (13, -4.6), (10, -4.75), (7, -5.05), (4.2, -5.55), (2.4, -5.85)]:
        pts.append((-.7, y-.18, z, 1.55, .26))
    line(red, [pts[0][:3]+(0,)]+pts+[(-.7, -5.95, 2.2, 0)], Y, 10)
    line(red_dark, [(-.7, -6.12, 2.75, 0), (-.7, -6.14, 2.7, 1.6, .12), (-.7, -6.1, 2.4, 1.6, .12), (-.7, -6.05, 2.35, 0)], Y, 8)
    for j in range(7):   # fringe
        x = -.7-1.35+.45*j
        line(red_dark, [(x, -6.02, 2.45, 0), (x, -6.05, 2.0, .09), (x, -6.0, 1.55, 0)], Y, 5)


def collar():
    sculpt.group = 'Collar'
    # wide white fur collar lying on the shoulders, lower at the front
    n = 24
    for i in range(n):
        t = tau*i/n
        front = max(0, -cos(t))
        p = (4.75*sin(t), -.85-4.15*cos(t), 21.05-.75*front)
        egg(fur if i % 2 else fur_shade, p, (1.75, 1.55, 1.3), (0, 0, t), 14, 9)
    for i in range(n):
        t = tau*(i+.5)/n
        front = max(0, -cos(t))
        egg(fur, (3.55*sin(t), -.85-3.1*cos(t), 21.85-.6*front), (1.35, 1.2, 1.05), (0, 0, t), 12, 8)


SHOULDER = V((4.55, -.35, 20.2))
ELBOW = V((5.75, .35, 15.75))
WRIST = V((3.85, -4.55, 13.45))
BOOK = V((0, -6.0, 13.6))


def arms():
    for s in sides:
        sh, el, wr = [V((s*p.x, p.y, p.z)) for p in (SHOULDER, ELBOW, WRIST)]
        f = (wr-el).normalized()
        knuck = V((-s*.35, -1, -.42)).normalized()    # wrist straight on the forearm, the fingers bend round the book
        thumb = V((0, 0, 1))
        check_arm('priest %+d' % s, s, sh, el, wr, knuck, thumb, (0, -1, 0))
        sculpt.group = 'Sleeve'+str(s)
        # wide sleeve: the upper part hangs, the forearm part opens to a bell at the cuff
        mid = el+(sh-el)*.5
        line(robe, [(*(sh+V((0, 0, .6))), 0), (*sh, 1.9), (*mid, 1.85), (*el, 1.95), (*(el+f*1.8), 2.05), (*(wr-f*1.2), 2.35), (*(wr-f*.2), 2.5), (*(wr+f*.05), 0)], Y, 16)
        line(robe_light, [(*(wr-f*.55), 0), (*(wr-f*.45), 2.56), (*(wr-f*.05), 2.58), (*(wr+f*.02), 0)], Y, 16)    # cuff edge, lit
        sculpt.group = 'Hand'+str(s)
        palm = wr+f*1.05+V((0, 0, .1))
        om_skin = om.skin
        egg(om_skin, palm, (.85, 1.2, 1.3), (0, 0, s*.35))
        # the fingers lie on the front cover, the thumb on the back cover
        for j in range(4):
            z = BOOK.z-1.05+.68*j
            line(om_skin, [(s*3.15, -6.15, z, 0), (s*3.05, -6.95, z, .36), (s*2.45, -7.12, z+.02, .33), (s*1.85, -7.08, z, .28), (s*1.55, -6.98, z-.02, 0)], Z, 8)
        line(om_skin, [(s*3.2, -5.3, BOOK.z+.2, 0), (s*2.7, -4.98, BOOK.z+.45, .42), (s*2.0, -4.92, BOOK.z+.55, .35), (s*1.6, -4.95, BOOK.z+.5, 0)], Z, 8)


def box(c, centre, size, turn=(0, 0, 0), r=.18):
    """A box with rounded edges for the book, in the sculpt mesh."""
    rot = Euler(turn).to_matrix()
    hx, hy, hz = [q/2 for q in size]
    rows = [[sculpt.vertex(centre+rot@V((0, 0, -hz)), c)]]
    for z, inset in ((-hz, r), (-hz+r*.3, r*.3), (-hz+r, 0), (hz-r, 0), (hz-r*.3, r*.3), (hz, r)):
        ring = []
        for k in range(16):
            a = tau*(k+.5)/16
            u, v = cos(a), sin(a)
            x = (hx-inset)*max(-1, min(1, u*1.9))
            y = (hy-inset)*max(-1, min(1, v*1.9))
            ring.append(sculpt.vertex(centre+rot@V((x, y, z)), c))
        rows.append(ring)
    rows.append([sculpt.vertex(centre+rot@V((0, 0, hz)), c)])
    sculpt.mesh.surface(rows)


def book():
    sculpt.group = 'Book'
    box(page, BOOK+V((0, .05, 0)), (6.0, 1.25, 4.35), r=.08)
    box(cover, BOOK+V((-.12, -.52, 0)), (6.3, .3, 4.7), r=.1)    # front cover
    box(cover, BOOK+V((-.12, .62, 0)), (6.3, .3, 4.7), r=.1)     # back cover
    box(cover_dark, BOOK+V((-3.12, .05, 0)), (.42, 1.5, 4.7), r=.18)  # spine
    egg(gold, BOOK+V((0, -.72, .1)), (.7, .12, .7), n=14, r=8)     # a small gold boss on the cover


def shoes():
    om.sole, om.tan, om.honey, om.brown = '3c1f10', '6a3a18', '8e5424', '3c1f10'
    om.boots()


def preview():
    # the old man's studio, framed for the taller figure with the mitre
    import inspect
    src = inspect.getsource(om.preview)
    src = src.replace("shot('Dorfalter',34,16,39,(0,-2,15.3),737,870)", "shot('Vorne',34,16,46,(0,-2,19),737,870)")
    src = src.replace("shot('Ruecken',139,19,40,(0,-1.7,16),608,706)", "shot('Ruecken',139,19,46,(0,-1.7,19),608,706)")
    src = src.replace("shot('Gesicht',12,9,19.5,(0,-4,25.08),804,638)", "shot('Gesicht',12,9,22,(0,-4,27),804,638)")
    src = src.replace("shot('Seite',-75,13,39,(0,-2,15.8),602,712)", "shot('Seite',-75,13,46,(0,-2,19),602,712)")
    src = src.replace("shot('Editor',45,30,39,(-1,-2,15),584,668)", "shot('Spiel',45,30,46,(-1,-2,18),584,668)")
    g = dict(om.__dict__, file=file, out=out)
    exec(src, g)
    g['preview']()


if __name__ == '__main__':
    out.mkdir(exist_ok=True, parents=True)
    game.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpt.start()
    head()
    robe_body()
    collar()
    shoes()
    arms()
    book()
    crown = 31.37                         # the old man's skull top: the body is as tall as Nigel without the mitre
    scale = target_height()/max(v.z for v in sculpt.mesh.coords if v.z < 33)
    priest = finish = om.finish('Priest', scale)
    bpy.context.view_layer.objects.active = priest
    verify_standing_height(priest)
    mitre()
    hat = om.finish('Mitre', scale)
    for o in bpy.data.objects:
        o.select_set(o in (priest, hat))
    bpy.ops.export_scene.gltf(filepath=str(file), export_format='GLB', use_selection=True,
                              export_animations=False, export_vertex_color='NONE', export_image_format='AUTO')
    import palette_uv; palette_uv.fix(file)                           # no white points at the edges
    print(file, file.stat().st_size, 'bytes', flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Priest.blend'), compress=True)
    if '--preview' in sys.argv:
        preview()

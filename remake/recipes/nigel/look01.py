"""Details from the concept art (user 2026-12-21): golden hilt with a violet stone, brown grip and ring pommel; lighter, yellower hair;
a raised green collar, open at the front, as a separate mesh 'Raised collar' (hide the node to go without).

Open moves01/Nigel.blend in Blender 5.2; writes look01/ (Nigel.blend, Nigel.glb). Body, face, clothes, rig and all clips stay as they are.
Laced boots, cuirass and scabbard keep the user's earlier choices. `-- --no-export` only saves the scene."""
from math import *
from pathlib import Path
from shutil import copyfile
import sys
import bpy
from mathutils import Matrix as M, Vector as V, Euler

sc = bpy.context.scene; source = Path(bpy.data.filepath); assert source.parent.name == 'moves01'
out = source.parent.parent/'look01'; out.mkdir(parents=True, exist_ok=True); bpy.context.preferences.filepaths.save_version = 0
rig = next(o for o in sc.objects if o.type == 'ARMATURE')
hero = max((o for o in sc.objects if o.type == 'MESH' and o.parent == rig), key=lambda o: len(o.data.vertices)); me = hero.data
T = M.Translation
def rx(a): return M.Rotation(radians(a), 4, 'X')
def rz(a): return M.Rotation(radians(a), 4, 'Z')
# rest frame of the sword (as in moves01.py): x = flat side, y = towards the point, z = along the guard
S = M.Diagonal((.985, .985, .985, 1.))
sword = S@T(V((3.75, -1, 13.4))+V((-.377, .08, 1.22)))@Euler((.074, .05, .045)).to_matrix().to_4x4()@T(-V((3.75, -1, 13.4)))
guard = sword@V((3.75, -1.08, 13.42)); axis = (sword.to_3x3()@V((.02, .85, -.54))).normalized(); edge = (sword.to_3x3()@V((0, .54, .85))).normalized()
flat = axis.cross(edge).normalized(); base = M((flat, axis, edge)).transposed().to_4x4(); base = rz(-2)@rx(9.2)@M.Rotation(-.12, 4, axis)@base
case0 = T(guard+V((.32, 2.45, -1.30)))@base


def paint(name, colour, rough, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*colour, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*colour, 1); return m
gold = paint('Hilt gold', (.86, .50, .085), .33, .6); wrap = paint('Grip wrap', (.40, .15, .045), .66); core = paint('Grip leather', (.17, .055, .018), .7)
stone = paint('Amethyst', (.17, .045, .46), .16, .1); lining = paint('Collar lining', (.012, .085, .07), .88)

# ---- hair ---------------------------------------------------------------------------------------------------------------
for name, c in (('hair', (.78, .315, .022)), ('honey', (.94, .44, .035)), ('wheat', (1., .60, .12)), ('ochre', (.60, .21, .018)), ('brow', (.36, .13, .022))):
    m = bpy.data.materials[name]; m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*c, 1); m.diffuse_color = (*c, 1)

# ---- hilt ---------------------------------------------------------------------------------------------------------------
blade = hero.vertex_groups['Blade'].index
mine = {v.index for v in me.vertices if any(g.group == blade and g.weight > .5 for g in v.groups)}
swap = {'Antique gold': gold, 'Indigo': gold, 'Cabochon': stone, 'brass': gold, 'steel': gold, 'violet': wrap, 'gun': core}; slot = {}
for m in {*swap.values()}: me.materials.append(m); slot[m] = len(me.materials)-1
ball = set(); inv = case0.inverted()
for f in me.polygons:
    if f.vertices[0] not in mine: continue
    n = me.materials[f.material_index].name.split('.')[0]
    if n == 'steel' and (inv@f.center).y < -3.6: ball.update(f.vertices)
    if n in swap: f.material_index = slot[swap[n]]
assert len(ball) > 50
def bead(co):                                                           # the round pommel becomes the small foot of the ring
    p = inv@co; return case0@V((p.x*.72, -4.05+(p.y+4.4)*.42, p.z*.72))
new = {i: bead(me.vertices[i].co) for i in ball}
for k in me.shape_keys.key_blocks:
    for i, p in new.items(): k.data[i].co = p
for i, p in new.items(): me.vertices[i].co = p


def part(name, verts, faces, slots, mats, weights, smooth=True, uv=None):
    d = bpy.data.meshes.new(name); d.from_pydata(verts, [], faces); d.update()
    for m in mats: d.materials.append(m)
    for f, s in zip(d.polygons, slots): f.material_index = s; f.use_smooth = smooth
    if uv:
        layer = d.uv_layers.new(name='UVMap')
        for lp in d.loops: layer.data[lp.index].uv = uv[lp.vertex_index]
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.parent = rig
    for g, w in weights.items():
        vg = o.vertex_groups.new(name=g)
        for i, x in enumerate(w):
            if x > 0: vg.add([i], x, 'REPLACE')
    a = o.modifiers.new('Rig', 'ARMATURE'); a.object = rig
    return o
for old in ('Raised collar', 'Hilt ring'):
    if old in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[old])
A, B, R, r = 28, 12, .60, .19
vs = [case0@V((r*sin(tau*j/B)*1.05, -4.92+(R+r*cos(tau*j/B))*sin(tau*i/A), (R+r*cos(tau*j/B))*cos(tau*i/A))) for i in range(A) for j in range(B)]
fs = [(i*B+j, i*B+(j+1) % B, ((i+1) % A)*B+(j+1) % B, ((i+1) % A)*B+j) for i in range(A) for j in range(B)]
part('Hilt ring', vs, fs, [0]*len(fs), [gold], {'Blade': [1.]*len(vs)})

# ---- collar --------------------------------------------------------------------------------------------------------------
# A stand-up collar SEWN to the neckline. User 2026-12-21, two rounds: a first version floated around the neck like a hood and showed the pack
# through the gap; folded leaves in front looked wrong. So: every column starts on the shirt's neck seam, stands up outside the hair at the
# nape and the sides, and gets lower towards the front and ends beside the neck at the collarbones. The front of the neck stays free.
from mathutils.bvhtree import BVHTree
names = {g.index: g.name for g in hero.vertex_groups}
centre = V((0, -.55, 0)); pts, fcs = [], []
for o in sc.objects:                                                   # everything the collar can lie on, in the rest pose
    if o.type != 'MESH' or o.parent != rig or o.name.startswith(('Carried', 'Hit fleck', 'Raised', 'Hilt', 'Mouth', 'Friday')): continue
    g = {x.index: x.name for x in o.vertex_groups}; k = len(pts); pts += [v.co.copy() for v in o.data.vertices]
    dom = [g[max(v.groups, key=lambda q: q.weight).group] if v.groups else '' for v in o.data.vertices]
    for f in o.data.polygons:
        if dom[f.vertices[0]] in ('Head', 'Fringe', 'Nape'): continue
        mat = o.data.materials[f.material_index].name.split('.')[0]
        if mat != 'skin': fcs.append([x+k for x in f.vertices])
tree = BVHTree.FromPolygons(pts, fcs)
def ground(p):
    hit = tree.ray_cast(V((p.x, p.y, 24.5)), V((0, 0, -1)))[0]
    return hit.z if hit else 0.
# The seam is the neck hole itself (user, third round: the collar stood beside the opening of the shirt): just outside the skin of the neck.
skinned = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(f.vertices) for f in me.polygons if me.materials[f.material_index].name == 'skin'
          and names[max(me.vertices[f.vertices[0]].groups, key=lambda q: q.weight).group] == 'Body'])
def throat(a):
    d = V((sin(radians(a)), -cos(radians(a)), 0)); hit = skinned.ray_cast(centre+V((0, 0, 21.35))+d*4, -d)[0]
    return hypot(hit.x-centre.x, hit.y-centre.y) if hit else 1.6
rim = [throat(a) for a in range(0, 360, 5)]
for _ in range(6): rim = [(rim[a-1]+2*rim[a]+rim[(a+1) % 72])/4 for a in range(72)]
print('SEAM neck radius', round(min(rim), 2), round(max(rim), 2), flush=True)
def at(a): a = (a/5) % 72; i = int(a); return rim[i]*(1-a+i)+rim[(i+1) % 72]*(a-i)+.12, 20.98
GAP = 46.; N = 88; H = [0., .10, .22, .36, .52, .68, .84, 1.]
def soft(x): x = min(1., max(0., x)); return x*x*(3-2*x)
def leaf(a, h):
    """point of the collar: a = degrees round the neck, h = 0 seam .. 1 free edge"""
    side = a if a <= 180 else 360-a; b = soft(side/180); tall = soft((side-GAP+2)/62)**.75           # ends at the collarbones (user)
    d = V((sin(radians(a)), -cos(radians(a)), 0)); r0, z0 = at(a)
    r = r0+(3.70+.60*b-r0)*h**1.12*tall+(.10+.22*soft((side-90)/60))*sin(pi*h)*tall; z = z0-.22+(.12+(1.52+.34*b)*tall)*h**.92
    return centre+d*r+V((0, 0, z))
verts, uv, head = [], [], []; per = 2*len(H)+1
grid = [[leaf(GAP+(360-2*GAP)*i/N, h) for h in H] for i in range(N+1)]
K = len(H); near = lambda i, j: [(a, b) for a in (i-1, i, i+1) for b in (j-1, j, j+1) if 0 <= a <= N and 0 <= b < K]
def calm(f, keep=0):                                                   # soft average over the cloth
    return [[f[i][j] if j < keep else sum((f[a][b] for a, b in near(i, j)), f[i][j]*0)/len(near(i, j)) for j in range(K)] for i in range(N+1)]
for _ in range(2): grid = [[a.lerp(b, .5) if i not in (0, N) else a for a, b in zip(x, y)] for i, (x, y) in enumerate(zip(grid, calm(grid, 1)))]
mid = N//2; SIDE = 1 if (grid[mid+1][3]-grid[mid-1][3]).cross(grid[mid][4]-grid[mid][2]).y < 0 else -1       # nape: towards the neck = -y
for i, col in enumerate(grid):
    side = min(i, N-i)*(360-2*GAP)/N; q = soft((side+2)/62); thick = .03+.23*q; back = []
    for j, p in enumerate(col):
        along = grid[min(N, i+1)][j]-grid[max(0, i-1)][j]; rise = col[min(j+1, len(H)-1)]-col[max(0, j-1)]
        n = along.cross(rise).normalized()                              # towards the neck / the upper side of a leaf
        n = n*SIDE                                                      # the neck side of the stand is the upper side of the rolled leaf
        back.append(p+n*thick)
    lip = (col[-1]+back[-1])/2+(col[-1]-col[-2]).normalized()*thick*.45
    verts += col+[lip]+back[::-1]; hs = H+[1.]+H[::-1]; uv += [(i/N*3.2, h*.5) for h in hs]; soft_edge = .35+.60*soft((side+GAP-70)/60); head += [soft_edge*h**1.15*q for h in hs]                       # the hair pushes the cloth back when he leans
rows = H
faces, slots = [], []
for i in range(N):
    for j in range(per):
        a, b = i*per+j, i*per+(j+1) % per; faces.append((a, b, b+per, a+per)); slots.append(1 if len(rows)+1 <= j < per-1 else 0)
faces += [tuple(range(per)), tuple(reversed(range(N*per, N*per+per)))]; slots += [0, 0]
shirt = next(m for m in (s.material for o in sc.objects if o.type == 'MESH' for s in o.material_slots) if m and m.name.startswith('Forest green shirt'))
collar = part('Raised collar', verts, [f[::-1] for f in faces], slots, [shirt, lining], {'Body': [1-w for w in head], 'Nape': [w*1. for w in head]}, uv=uv)
bpy.context.view_layer.update(); collar.data.validate()

ad = rig.animation_data; ad.action = bpy.data.actions['Stand']; ad.action_slot = ad.action.slots[0]
sc.frame_start = 1; sc.frame_end = 217; sc.frame_step = 1; sc.frame_set(1)
if '--no-export' not in sys.argv:
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig
    for o in sc.objects:
        if o == rig or (o.type == 'MESH' and o.parent == rig and o.name != 'Carried barrel' and not o.name.startswith('Hit fleck')): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'), export_format='GLB', use_selection=True, export_animations=True, export_frame_range=False,
                              export_force_sampling=True, export_anim_slide_to_zero=True)
    copyfile(source.parent/'SlashArc.glb', out/'SlashArc.glb')
sc.frame_end = 60; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'), compress=True)
print('DONE', out, len(verts), 'collar points', flush=True)

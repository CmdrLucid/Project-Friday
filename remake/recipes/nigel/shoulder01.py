"""Fit moving shoulders to the shirt on outfit01/Nigel.blend."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/shoulder01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
parts=[o for o in sc.objects if o.type=='MESH' and o.parent==rig and o.name!='Carried barrel' and not o.name.startswith('Hit fleck')]
hero=max(parts,key=lambda o:len(o.data.vertices))
me=hero.data
ad=rig.animation_data
sides=[(1,'.L'),(-1,'.R')]
T=M.Translation
def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)
def joint(n):return rig.data.bones[n].head_local.copy()
def action(name):
    ad.action=bpy.data.actions[name];ad.action_slot=ad.action.slots[0]
    return int(ad.action.frame_range[1])
def pose(i):
    sc.frame_set(i)
    return {p.name:p.matrix@p.bone.matrix_local.inverted() for p in rig.pose.bones}
def snap(name,i,az,el,look,size,w=420,h=372):
    sc.frame_set(i)
    cam=sc.camera
    a,e=map(radians,(az,el))
    aim=V(look)
    cam.location=aim+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*158
    cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.cycles.samples=2
    sc.render.use_persistent_data=True
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def rx(a):return M.Rotation(radians(a),4,'X')
def ry(a):return M.Rotation(radians(a),4,'Y')
def rz(a):return M.Rotation(radians(a),4,'Z')
def frame(x,y,z):return M((x,y,z)).transposed().to_4x4()
S=M.Diagonal((.985,.985,.985,1.))
def tr(pivot,delta,rot,scale):
    return S@T(V(pivot)+V(delta))@Euler(rot).to_matrix().to_4x4()@M.Diagonal((*scale,1.))@T(-V(pivot))
pack=tr((0,0,12),(-.09,-.22,1.14),(.089,0,.043),(.925,.94,1.068))
def label(m):return m.name.split('.')[0]

check='--check' in sys.argv
clipnames=('ClimbUp','ClimbDown','PickUp','PutDown','Throw','Carry','CarryWalk','CarryJump','Stand','Walk','Run','Jump','Slash','Hit','Sleep','Death')
groups={g.index:g.name for g in hero.vertex_groups}
bones=[groups[max(v.groups,key=lambda a:a.weight).group] if v.groups else '' for v in me.vertices]
# Check the fitted folds against each animated ear surface in the overhead poses.
regions={}
for f in me.polygons:
    i=f.vertices[0];b=bones[i]
    if b=='Head' and label(me.materials[f.material_index]) in ('skin','rose'):
        regions.setdefault('ears',[]).append(tuple(f.vertices))
    if label(me.materials[f.material_index])=='Deep spruce':
        regions.setdefault('shirt',[]).append(tuple(f.vertices))
    if label(me.materials[f.material_index])=='Spruce sleeve':
        regions.setdefault('cap'+b[-2:],[]).append(tuple(f.vertices))
    if b.startswith('Upper arm'):
        regions.setdefault(b,[]).append(tuple(f.vertices))
# Separate the ear shell and its inner fold from the cheek and eyelid geometry.
adj={}
for f in regions['ears']:
    for i in f:adj.setdefault(i,set()).update(f)
earids=set()
while adj:
    chain=[next(iter(adj))]
    for i in chain:
        if i in adj:chain.extend(adj.pop(i))
    x=[abs(me.vertices[i].co.x) for i in chain]
    if min(x)>2.24 and max(x)>4.22:earids.update(chain)
regions['ears']=[f for f in regions['ears'] if f[0] in earids]
assert regions['ears']
class Piece:
    def __init__(self,mesh,faces):
        self.ids=sorted(set(i for f in faces for i in f))
        loc={j:k for k,j in enumerate(self.ids)}
        self.faces=[[loc[i] for i in f] for f in faces]
        self.mesh=mesh
        self.refresh()
    def refresh(self):
        self.v=np.array([(*self.mesh.vertices[i].co,1) for i in self.ids],dtype=np.float32).T
    def coords(self,m):return (np.asarray(m,dtype=np.float32)[:3]@self.v).T
    def tree(self,m):return BVHTree.FromPolygons(self.coords(m).tolist(),self.faces)
pieces={n:Piece(me,faces) for n,faces in regions.items()}
for obj in parts:
    if obj.name.startswith('Sleeve folds'):pieces['Cuff'+obj.name[-2:]]=Piece(obj.data,[tuple(f.vertices) for f in obj.data.polygons])
def shaped(n,prop,m):
    region=pieces[n]
    posed=region.v.copy()
    posed[:3]+=offsets[n if n.startswith('cap') else prop]*m[prop]
    tr=np.asarray(m['Head' if n=='ears' else 'Upper arm'+n[-2:]],dtype=np.float32)[:3]
    return BVHTree.FromPolygons((tr@posed).T.tolist(),region.faces)
def contact(m):
    ear=shaped('ears','Ear sweep',m)
    r={}
    for s,side in sides:
        for n in ('Upper arm','Cuff',):
            b=('Upper arm' if n=='Cuff' else n)+side
            r[n+side]=len(ear.overlap(shaped(b,'Sleeve lift'+side,m) if n=='Upper arm' else pieces[n+side].tree(m[b])))
    return r
offsets={}
for n,prop in [('ears','Ear sweep'),('Upper arm.L','Sleeve lift.L'),('Upper arm.R','Sleeve lift.R')]:
    key=me.shape_keys.key_blocks[prop]
    offsets[prop]=np.asarray([key.data[i].co-me.vertices[i].co for i in pieces[n].ids],dtype=np.float32).T

for s,side in sides:
    n='cap'+side
    key=me.shape_keys.key_blocks['Sleeve lift'+side]
    offsets[n]=np.asarray([key.data[i].co-me.vertices[i].co for i in pieces[n].ids],dtype=np.float32).T
def read(i):
    m=pose(i)
    m.update({prop:rig[prop] for prop in offsets if not prop.startswith('cap')})
    return m
sockets={}
caps={};elbows={};axis={}
for s,side in sides:
    basis=tr((4.4*s,0,18),(-.21*s,-.41+.23*s,1.66),(.045 if s==1 else -.09,-.149 if s==1 else .05,.036),(.858,.899,1.076))
    caps[side]=basis@V((s*3.76,0,19.22))
    elbows[side]=basis@V((s*4.74,-.035,15.10))
    axis[side]=(caps[side]-elbows[side]).normalized()
    ob=bpy.data.objects['Armhole'+side]
    sockets[side]=Piece(ob.data,[tuple(f.vertices) for f in ob.data.polygons])
def connection(m,side):
    tree=shaped('cap'+side,'Sleeve lift'+side,m)
    return len(tree.overlap(sockets[side].tree(m['Body']))),len(tree.overlap(pieces['shirt'].tree(m['Body'])))
def detail(name,i,az,prefix):
    action(name)
    m=read(i)
    snap(prefix+name+str(i)+'_'+str(az),i,az,8,m['Body']@V((0,-.8,19.7)),23,406,351)

# Use one and the same packed fabric map everywhere, including the neck binding and both shoulder sockets.
shirt=bpy.data.materials['Spruce sleeve']
shirt.name='Forest green shirt'
for obj in parts:
    for idx,material in enumerate(obj.data.materials):
        if label(material) in ('Woven hem','Deep spruce'):
            obj.data.materials[idx]=shirt

def fit(m,name,i):
    out=m.copy()
    if name.startswith('Climb'):
        # A small head adjustment leaves clearance for the sleeve when looking down.
        offset=(0,.93,.40) if name=='ClimbUp' else (0,1.35,.58)
        out['Head']=m['Body']@T(offset)@m['Body'].inverted()@m['Head']
    for s,side in sides:
        upper='Upper arm'+side
        ph='Sleeve lift'+side
        pivot=m[upper]@elbows[side]
        old=m[upper]@(caps[side]+axis[side]*(5*m[ph]))
        socket=m['Body']@V((s*2.65,-.18,19.63))
        weight=1.
        if name in ('PickUp','PutDown'):
            # Hand off to the existing overhead pose or resting pose at both ends.
            window={'PickUp':(2,17,68,76),'PutDown':(16,26,94,111)}
            a,b,c,d=window[name]
            weight*=smooth((i-a)/(b-a))*smooth((d-i)/(d-c))
        target=old.lerp(socket,.98*weight)
        olddir=old-pivot
        newdir=target-pivot
        if weight>0 and newdir.length>2.65:
            rot=olddir.rotation_difference(newdir).to_matrix().to_4x4()
            out[upper]=T(pivot)@rot@T(-pivot)@m[upper]
            out[ph]=min(1.,max(0.,(newdir.length-(caps[side]-elbows[side]).length)/5.))
    return out
def key(seq):
    # Recompute the forearm's local transform so the wrist, grasp and fingers keep their exact tracks.
    last={}
    for i,m in enumerate(seq,1):
        if ad.action.name.startswith('Climb'):
            pb=rig.pose.bones['Head'];rest=pb.bone.matrix_local
            mat=rest.inverted()@m[pb.parent.name].inverted()@m['Head']@rest
            pb.location=mat.to_translation()
            pb.keyframe_insert(data_path='location',frame=i)
        for s,side in sides:
            ph='Sleeve lift'+side
            rig[ph]=float(m[ph])
            rig.keyframe_insert(data_path='["'+ph+'"]',frame=i)
            for n in ('Upper arm'+side,'Forearm'+side):
                pb=rig.pose.bones[n];rest=pb.bone.matrix_local
                mat=rest.inverted()@m[pb.parent.name].inverted()@m[n]@rest
                q=mat.to_quaternion()
                if i>1:q.make_compatible(last[n])
                last[n]=q.copy()
                pb.rotation_quaternion=q;pb.location=mat.to_translation()
                for path in ('location','rotation_quaternion'):pb.keyframe_insert(data_path=path,frame=i)

for name in clipnames:
    end=action(name)
    changed=name in ('ClimbUp','ClimbDown','PickUp','PutDown')
    if changed:
        old=[read(i) for i in range(1,end+1)]
        fixed=[fit(m,name,i) for i,m in enumerate(old,1)]
        key(fixed)
    flags={};err=0.;small=[9999,9999];direct=[9999,9999]
    for i in range(1,end+1):
        m=read(i)
        if changed:
            for n,val in contact(m).items():
                if val:flags.setdefault(n,[]).append(i)
        for j,(s,side) in enumerate(sides):
            shoulder,shirt_hits=connection(m,side)
            total=shoulder+shirt_hits
            small[j]=min(small[j],total)
            direct[j]=min(direct[j],shirt_hits)
            if not total:flags.setdefault('gap'+side,[]).append(i)
            if changed:
                for bone in ('Forearm','Hand','Curl'):
                    n=bone+side
                    err=max(err,float(np.max(abs(np.asarray(old[i-1][n])-np.asarray(m[n])))))
    print('INFO',name,'min contact',small,'body only',direct,'pose delta',err,flags,flush=True)
    if changed:assert not flags and err<.001

if not check:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'outfit01'/(name+'.json'),out/(name+'.json'))
    action('Stand')
    sc.frame_start=1;sc.frame_end=217;sc.frame_step=1;sc.render.fps=60;sc.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    for o in [rig,*parts]:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
    action('Stand')
    sc.frame_end=60;sc.frame_set(1);sc.render.filepath=str(out/'Preview_')
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
action('Stand')
snap('Hemd',1,22,6,(0,0,16.3),37.6,496,588)
for name,i,az in [('ClimbUp',1,-129),('ClimbUp',1,133),('ClimbDown',9,-115),('PickUp',25,-51),('PutDown',88,135),('PickUp',65,40)]:
    detail(name,i,az,'Final')


"""Blender 5.2 on review01/Nigel.blend. Keep the two-hand attachment and lower-body animation."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/fit01'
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
g={g.index:g.name for g in hero.vertex_groups}
bones=[g[max(v.groups,key=lambda a:a.weight).group] if v.groups else '' for v in me.vertices]
regions={}
for f in me.polygons:
    i=f.vertices[0];b=bones[i]
    mat=me.materials[f.material_index].name.split('.')[0]
    region=None
    if b=='Head' and mat in ('skin','rose'):region='ears'
    elif b=='Thigh.L' or b=='Thigh.R':region=b
    elif b.startswith(('Upper arm','Forearm','Hand','Curl')):region=b
    elif mat=='jade':region='hem'
    elif mat=='pine' and b in ('Body','Hips') and me.vertices[i].co.z<14:region='tunic'
    elif mat=='lip':region='mouth'
    if region:regions.setdefault(region,[]).append(tuple(f.vertices))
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
assert regions['ears'] and regions['hem'] and regions['mouth']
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
B=M.Diagonal((.985,.985,.985,1.))@T((0,0,13.14))@Euler((.089,0,.043)).to_matrix().to_4x4()@M.Diagonal((.907,.918,1.088,1.))@T((0,0,-12))
inv=B.inverted()
def shaped(n,prop,m):
    region=pieces[n]
    posed=region.v.copy()
    posed[:3]+=offsets[prop]*m[prop]
    tr=np.asarray(m['Head' if n=='ears' else n],dtype=np.float32)[:3]
    return BVHTree.FromPolygons((tr@posed).T.tolist(),region.faces)
def check(m):
    ear=shaped('ears','Ear sweep',m)
    r={}
    for s,side in sides:
        for n in ('Upper arm','Cuff','Forearm','Hand'):
            b=('Upper arm' if n=='Cuff' else n)+side
            r[n+side]=len(ear.overlap(shaped(b,'Sleeve lift'+side,m) if n=='Upper arm' else pieces[n+side].tree(m[b])))
    return r
def poses(name):
    return [pose(i+1) for i in range(action(name))]
test='--check' in sys.argv


# The waistband follows the pelvis. Blend to the independent thighs below the hem.
hipgroup=hero.vertex_groups['Hips']
for s,side in sides:
    n='Thigh'+side
    thigh=hero.vertex_groups[n]
    for i in pieces[n].ids:
        v=me.vertices[i]
        p=inv@v.co
        w=smooth((p.z-9.16)/2.17)
        if w<.0001:continue
        pos=p.copy()
        pos.x*=1-.106*w
        pos.y=(p.y+.40*s*w)*(1-.13*w)
        diff=B@pos-v.co
        for key in me.shape_keys.key_blocks:key.data[i].co+=diff
        v.co+=diff
        hipgroup.add([i],w,'REPLACE')
        thigh.add([i],1-w,'REPLACE')
    pieces[n].refresh()
# Cut the skirt a little fuller at the edge, blending into the old belt.
for name in ('hem','tunic'):
    for i in pieces[name].ids:
        v=me.vertices[i];p=inv@v.co
        w=smooth((12.83-p.z)/1.07)
        pos=p.copy()
        pos.x*=1+.052*w;pos.y*=1+.096*w
        diff=B@pos-v.co
        for key in me.shape_keys.key_blocks:key.data[i].co+=diff
        v.co+=diff
    pieces[name].refresh()
me.update()
# Aim the elbows in front of the ears. Preserve the wrist and the shared elbow pivot.
pivots={};caps={};axis={}
shapes={}
def corrective(prop):
    shape=hero.shape_key_add(name=prop,from_mix=False)
    rig[prop]=0.
    drv=shape.driver_add('value').driver
    var=drv.variables.new();var.name='amount';var.type='SINGLE_PROP'
    var.targets[0].id=rig;var.targets[0].data_path='["'+prop+'"]'
    drv.expression='amount'
    shapes[prop]=shape
    return shape
earfold=corrective('Ear sweep')
for i in pieces['ears'].ids:
    v=me.vertices[i].co
    w=smooth((abs(v.x)-2.85)/2.06)
    earfold.data[i].co+=V((-.12*copysign(1,v.x),1.94,-.10))*w

for s,side in sides:
    basis=M.Diagonal((.985,.985,.985,1.))@T((s*4.19,-.41+.23*s,19.66))@Euler((.045 if s==1 else -.09,-.149 if s==1 else .05,.036)).to_matrix().to_4x4()@M.Diagonal((.858,.899,1.076,1.))@T((-4.4*s,0,-18))
    pivots[side]=basis@V((s*4.74,-.035,15.10))
    caps[side]=basis@V((s*3.76,0,19.22))
    axis[side]=(caps[side]-pivots[side]).normalized()
    shape=corrective('Sleeve lift'+side)
    for i in pieces['Upper arm'+side].ids:
        v=me.vertices[i].co
        w=smooth(((basis.inverted()@v).z-16.68)/2.77)
        shape.data[i].co+=axis[side]*(w*5.)
def aim(a,b,p,q):
    return T(p)@(b-a).rotation_difference(q-p).to_matrix().to_4x4()@T(-a)
def adjust(m,w,boost=0.):
    m=m.copy()
    m['Ear sweep']=w
    if not w:return dict(m,**{prop:0. for prop in shapes})
    m['Head']=T((-.22*boost,(1.28+.47*boost)*w,-.08*w))@m['Head']
    for s,side in sides:
        upper,fore,hand=[n+side for n in ('Upper arm','Forearm','Hand')]
        el=pivots[side]
        wr=joint(hand)+V((-.13*s,0,.24))
        b=m[fore]@el;c=m[fore]@wr
        desired=m['Head']@V((s*(8.15+.56*boost),-5.22-.38*boost,24.75))
        # Keep the forearm at its original length.
        e=c+(b.lerp(desired,w)-c).normalized()*(b-c).length
        socket=m['Body']@V(((3.80+.35*boost)*s,-1.13-.4*boost,20.46))
        p=(m[upper]@caps[side]).lerp(socket,w)
        m[upper]=aim(b,m[upper]@caps[side],e,p)@m[upper]
        m['Sleeve lift'+side]=max(0.,min(1.,((p-e).length-(caps[side]-el).length)/5.))
        m[fore]=aim(b,c,e,c)@m[fore]
    return m
def factor(name,t):
    if name=='PickUp':return smooth((t-58)/12)
    if name=='Throw':return 1-smooth((t-25)/9)
    if name=='PutDown':return 1-smooth((t-17)/10)
    return 1.
def write(seq):
    # Only key affected joints. Child hand matrices compensate the forearm motion.
    last={}
    for i,m in enumerate(seq):
        for prop in shapes:
            rig[prop]=float(m[prop])
            rig.keyframe_insert(data_path='["'+prop+'"]',frame=i+1)
        for name in ('Head','Upper arm.L','Forearm.L','Hand.L','Upper arm.R','Forearm.R','Hand.R'):
            pb=rig.pose.bones[name]
            rest=pb.bone.matrix_local
            local=rest.inverted()@m[pb.parent.name].inverted()@m[name]@rest
            q=local.to_quaternion()
            if i:q.make_compatible(last[name])
            last[name]=q.copy()
            pb.rotation_quaternion=q
            pb.location=local.to_translation()
            for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=i+1)
def sidecheck(label,seq,stride):
    d={}
    for t,m in enumerate(seq[::stride]):
        for n,value in check(m).items():
            if value:d.setdefault(n,[]).append(t*stride+1)
    print('TEST',label,d,flush=True)
    return d

offsets={}
for n,prop in [('ears','Ear sweep'),('Upper arm.L','Sleeve lift.L'),('Upper arm.R','Sleeve lift.R')]:
    offsets[prop]=np.asarray([shapes[prop].data[i].co-me.vertices[i].co for i in pieces[n].ids],dtype=np.float32).T
for name in ('Stand','Walk','Run','Slash','Hit','Sleep','Death','Jump','ClimbUp','ClimbDown'):
    end=action(name)
    for prop in shapes:
        rig[prop]=0.
        for f in (1,end):rig.keyframe_insert(data_path='["'+prop+'"]',frame=f)


# Short upward spray. Calculate the moving origin from both lip shapes.
lip=pieces['mouth'].ids
shape=me.shape_keys.key_blocks['Eyes shut']
normal=sum((me.vertices[i].co for i in lip),V())/len(lip)
shut=sum((shape.data[i].co for i in lip),V())/len(lip)
hit=poses('Hit')
def recoil(t):return V((0,6.25*smooth((t-1)/15),0))
drops=sorted([o for o in sc.objects if o.name.startswith('Hit fleck')],key=lambda o:o.name)
for o,(t0,dx,forward,up,radius) in zip(drops,[(3,-.07,.65,.96,.154),(4,.07,.81,1.15,.202),(4,-.18,.54,1.31,.124),(5,.22,.59,.79,.142),(6,.17,.48,1.07,.15),(6,-.23,.57,.87,.115)]):
    sc.frame_set(t0+1)
    m=hit[t0]['Head']
    origin=m@normal.lerp(shut,shape.value)+recoil(t0)
    direction=m.to_3x3()@V((dx,-forward,0))
    direction.z=up*.89+1.12
    for i in range(19):
        u=max(0,i-t0)
        r=radius*smooth((10-u)/4) if i>=t0 else 0
        o.location=origin+direction*(u+.19)+V((0,0,-.072*u*u))-recoil(i)
        o.rotation_euler=(direction+V((0,0,-.144*u))).to_track_quat('Z','Y').to_euler()
        o.scale=(r,r,r*(1.55-.05*min(10,u)))
        for prop in ('scale','rotation_euler','location'):o.keyframe_insert(data_path=prop,frame=i+1)

for name in ('Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown'):
    seq=poses(name)
    fixed=[adjust(m,factor(name,t),smooth((t-23)/9)*(1-smooth((t-37)/10)) if name=='CarryJump' else 0.) for t,m in enumerate(seq)]
    write(fixed)
    actual=[]
    for i in range(len(seq)):
        evaluated=pose(i+1)
        evaluated.update({p:rig[p] for p in shapes})
        actual.append(evaluated)
    err=max(max(abs(np.asarray(a['Hand'+side])-np.asarray(b['Hand'+side])).flat) for _,side in sides for a,b in zip(actual,seq))
    print('TEST',name,'wrist error',err,flush=True)
    collisions=sidecheck(name,actual,1)
    if not test:assert not collisions and err<.001
if test:
    action('CarryJump')
    snap('land',35,65,8,(0,0,23),30)
    for name in ('Walk','CarryWalk'):
        action(name)
        for i in (17,47):snap(name+str(i),i,30,7,(0,0,12.4),18)
else:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'review01'/(name+'.json'),out/(name+'.json'))
    barrel=bpy.data.objects['Carried barrel']
    assert barrel.parent==rig and barrel.parent_bone=='Hand.R'
    for name in ('Stand','Walk','Run','Slash','Hit','Sleep','Death','Jump','ClimbUp','ClimbDown','Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown'):
        action(name)
        sc.frame_set(5)
        assert barrel.hide_render==(name not in ('Carry','CarryWalk','CarryJump')),name
        assert drops[0].hide_render==(name!='Hit'),name
    action('CarryWalk')
    sc.frame_start=1;sc.frame_end=217;sc.frame_step=1;sc.render.fps=60;sc.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    for o in [rig,*parts]:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
    action('CarryWalk')
    sc.frame_end=66;sc.frame_set(1);sc.render.filepath=str(out/'Preview_')
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
    action('Carry')
    snap('Tragen',1,-55,8,(0,0,26),34,560,570)
    action('CarryWalk')
    snap('Fassgang',17,43,20,(0,0,20),49,495,660)
    action('Walk')
    snap('Saum',17,30,7,(0,0,12.4),18,540,385)
    action('Hit')
    for i in (6,9,11):
        rig.location.y=recoil(i-1).y
        snap('Treffer%d'%i,i,45,30,(0,rig.location.y+1.2,27),24,520,490)
    rig.location.y=0

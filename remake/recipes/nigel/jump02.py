"""Alternate the knees in the standing jump. Open strike02/Nigel.blend."""
from pathlib import Path
import bpy,sys
from math import *
from mathutils import Matrix as M,Vector as V,Euler
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/jump02'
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
check='--check' in sys.argv
def fmt(v):return tuple(round(x,2) for x in v)


def rotate(p,r):return T(p)@r@T(-V(p))
def joint(n):return rig.data.bones[n].head_local.copy()
def align(start,end,p,q):
    r=(end-start).rotation_difference(q-p).to_matrix().to_4x4()
    return T(p)@r@T(-start)
def curve(t,keys):
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    slopes=[(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(keys,keys[1:])]
    ds=[0]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(slopes,slopes[1:])]+[0]
    for i,((x,y),(xx,yy)) in enumerate(zip(keys,keys[1:])):
        if t<=xx:
            d=xx-x
            u=(t-x)/d
            return y+(yy-y)*u*u*(3-2*u)+d*u*(1-u)*((1-u)*ds[i]-u*ds[i+1])

action('Jump')
seq=[pose(t+1) for t in range(61)]
original=[m.copy() for m in seq]
sc.frame_set(11)
last={p.name:p.rotation_quaternion.copy() for p in rig.pose.bones}
def key(n,m,t):
    pb=rig.pose.bones[n]
    rest=pb.bone.matrix_local
    relative=m[n] if not pb.parent else m[pb.parent.name].inverted()@m[n]
    local=rest.inverted()@relative@rest
    q=local.to_quaternion()
    if t:q.make_compatible(last[n])
    last[n]=q
    pb.rotation_quaternion=q
    pb.location=local.translation
    for path in ('rotation_quaternion','location'):pb.keyframe_insert(data_path=path,frame=t+1)


def point(m,n):return m[n]@joint(n)
def unit(x,y,z):return V((x,y,z)).normalized()
def aim(m,n,child,start,direction,weight):
    old=(point(m,child)-point(m,n)).normalized()
    d=old.slerp(direction,weight)
    return T(start)@old.rotation_difference(d).to_matrix().to_4x4()@T(-point(m,n))@m[n]
def limb(m,src,side,names,d1,d2,w):
    a,b,c=[n+side for n in names]
    m[a]=aim(src,a,b,point(src,a),d1,w)
    m[b]=aim(src,b,c,m[a]@joint(b),d2,w)
    m[c]=m[b]@src[b].inverted()@src[c]
    return m[b]@joint(c)
# Centre the forearm in the rolled sleeve, using putdown01's fitted seam.
seams={}
for s,side in sides:
    basis=M.Diagonal((.985,.985,.985,1.))@T((s*4.19,-.41+.23*s,19.66))@Euler((.045 if s==1 else -.09,-.149 if s==1 else .05,.036)).to_matrix().to_4x4()@M.Diagonal((.858,.899,1.076,1.))@T((-4.4*s,0,-18))
    seams[side]=basis@V((s*4.74,-.035,15.10))
legs=('Thigh','Shin','Boot')
arms=('Upper arm','Forearm','Hand')
# Frame 13 is takeoff, 25 the apex and 37 contact. Keep the existing height track.
for t in range(10,39):
    m=seq[t]
    src=original[t]
    def k(*pairs):return curve(t,pairs)
    air=smooth((t-12)/5)*smooth((36-t)/3)
    change=k((0,0),(19,0),(22,.18),(24,.53),(26,.87),(28,1),(60,1))
    for s,side in sides:
        # Left knee against the forward right fist, then reverse around the apex.
        high=1-change if s>0 else change
        if s>0:
            flex=k((11,14),(14,46),(18,84),(20,85),(22,76),(24,53),(27,21),(29,15),(32,13),(36,12))
            trail=k((11,15),(16,35),(19,32),(22,36),(25,39),(28,29),(31,16),(36,11))
            toe=k((11,10),(17,26),(21,24),(26,39),(29,32),(34,12),(36,12))
        else:
            flex=k((11,4),(16,9),(19,12),(21,22),(24,58),(27,84),(28,85),(30,77),(32,52),(34,20),(36,7))
            trail=k((11,14),(16,33),(19,29),(22,23),(24,22),(27,28),(29,31),(31,30),(34,19),(36,13))
            toe=k((11,10),(17,34),(20,31),(24,22),(28,15),(31,17),(35,13))
        a,b=map(radians,(flex,trail))
        kneeDir=unit(s*(.19-.085*high),-sin(a),-cos(a))
        shinDir=unit(s*(-.085+.08*high),sin(b),-cos(b))
        ankle=limb(m,src,side,legs,kneeDir,shinDir,air)
        n='Boot'+side
        boot=rz(-s*(4+4*high))@ry(3*s)@rx(toe)
        rot=src[n].to_quaternion().slerp(boot.to_quaternion(),air)
        m[n]=T(ankle)@rot.to_matrix().to_4x4()@T(-joint(n))
        # Open the elbows for balance while the second knee comes through.
        reach=smooth((t-9)/7)*smooth((39-t)/8)
        swing=k((0,0),(18,0),(22,.23),(25,.72),(29,1),(60,1))
        if s<0:
            upper=unit(-.49,-.65,-.56).slerp(unit(-.80,-.55,-.22),swing)
            fore=unit(.30,-.95,.11).slerp(unit(-.07,-.80,-.60),swing)
        else:
            upper=unit(.60,.62,-.52).slerp(unit(.86,-.18,-.34),swing)
            fore=unit(.18,-.34,-.92).slerp(unit(.16,-.87,-.48),swing)
        limb(m,src,side,arms,upper,fore,reach)
        pivot=seams[side]
        offset=(m['Upper arm'+side]@pivot-m['Forearm'+side]@pivot)*reach
        for n in ('Forearm','Hand'):m[n+side]=T(offset)@m[n+side]

# Ease the switch in angular space. Hold the original launch and first contact exactly.
for s,side in sides:
    a,b,c=[n+side for n in legs]
    def directions(first,second):
        v=[(point(m,second)-point(m,first)).normalized() for m in seq]
        for _ in range(3):
            v=v[:13]+[(v[i-1]+v[i]*2+v[i+1]).normalized() for i in range(13,36)]+v[36:]
        return v
    thigh,shin=directions(a,b),directions(b,c)
    for t in range(13,36):
        m=seq[t]
        boot=m[c]
        ankle=limb(m,original[t],side,legs,thigh[t],shin[t],1.)
        m[c]=T(ankle)@boot.to_3x3().to_4x4()@T(-joint(c))
for t in range(10,39):
    for _,side in sides:
        for n in (*legs,arms[0],arms[1]):key(n+side,seq[t],t)
def delta(a,b):return max(abs(c) for r in a-b for c in r)
for t,m in enumerate(seq):
    real=pose(t+1)
    for n in ('Body','Head','Hips','Pack','Sword','Blade'):
        assert delta(real[n],original[t][n])<.001,(t,n)
    for s,side in sides:
        for n in legs+arms:
            assert delta(real[n+side],m[n+side])<.001,(t,n,side)
    if t in (12,15,19,21,24,26,28,30,33,36):
        print('verify',t,*[fmt(point(m,b+side)-point(m,'Hips')) for s,side in sides for b in ('Shin','Boot')],flush=True)
# Measure inter-boot clearance and the motion of the knees independently of vertical travel.
from mathutils.bvhtree import BVHTree
vgroup={g.index:g.name for g in hero.vertex_groups}
regions={}
for f in me.polygons:
    i=f.vertices[0]
    v=me.vertices[i]
    n=vgroup[max(v.groups,key=lambda a:a.weight).group]
    if n.startswith(('Boot','Shin')) and v.co.z<7.53:n='Boot'+n[-2:]
    if n.startswith(('Boot','Forearm','Hand','Curl','Sword','Blade','Upper arm','Thigh')):
        regions.setdefault(n,[]).append(tuple(f.vertices))
class Surface:
    def __init__(self,faces):
        self.ids=sorted(set(i for f in faces for i in f))
        loc={j:k for k,j in enumerate(self.ids)}
        self.faces=[[loc[i] for i in f] for f in faces]
    def tree(self,verts):
        return BVHTree.FromPolygons([verts[i].co for i in self.ids],self.faces)
pieces={n:Surface(f) for n,f in regions.items()}
flags={}
for t in range(11,37):
    sc.frame_set(t+1)
    ob=hero.evaluated_get(bpy.context.evaluated_depsgraph_get())
    cache={}
    def tree(n):
        if n not in cache:cache[n]=pieces[n].tree(ob.data.vertices)
        return cache[n]
    l,r=tree('Boot.L'),tree('Boot.R')
    if l.overlap(r):flags.setdefault('boots',[]).append(t)
    for s,side in sides:
        for p in ('Hand','Curl'):
            if p+side in pieces and tree('Thigh'+side).overlap(tree(p+side)):flags.setdefault('hand on knee'+side,[]).append(t)
    for n in ('Blade','Sword'):
        weapon=tree(n)
        for jointName in ('Forearm.L','Hand.L','Curl.L','Boot.L','Thigh.L'):
            if jointName in pieces and weapon.overlap(tree(jointName)):flags.setdefault(n+' / '+jointName,[]).append(t)
print('verify contacts',flags,flush=True)
for _,side in sides:
    for seg in ('Shin','Boot'):
        v=[point(m,seg+side)-point(m,'Hips') for m in seq]
        print('verify',seg,side,'peak change',max(((v[t+1]+v[t-1]-v[t]*2).length,t) for t in range(13,36)),flush=True)
assert not flags,flags
for t in (12,36):
    for _,side in sides:
        for b in legs:assert delta(seq[t][b+side],original[t][b+side])<.001
gap=[point(m,'Shin.L').z-point(m,'Shin.R').z for m in seq]
assert gap[19]>4 and abs(gap[24])<.4 and gap[28]<-4
assert all(gap[t]>gap[t+1] for t in range(20,28))

if not check:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'strike02'/(name+'.json'),out/(name+'.json'))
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

    action('Jump')
    for t,name in [(19,'Aufstieg'),(24,'Scheitelpunkt'),(28,'Abstieg')]:
        snap(name,t+1,45,23,point(seq[t],'Hips')+V((0,0,3)),39,354,360)

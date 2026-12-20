"""Clear the sleeve during PickUp and PutDown. Open palms03/Nigel.blend."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/hilt01'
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
def frame(x,y,z):return M((x,y,z)).transposed().to_4x4()
S=M.Diagonal((.985,.985,.985,1.))
def tr(pivot,delta,rot,scale):
    return S@T(V(pivot)+V(delta))@Euler(rot).to_matrix().to_4x4()@M.Diagonal((*scale,1.))@T(-V(pivot))
sword=tr((3.75,-1,13.4),(-.377,.08,1.22),(.074,.05,.045),(1,1,1))
guard=sword@V((3.75,-1.08,13.42))
axis=(sword.to_3x3()@V((.02,.85,-.54))).normalized()
edge=(sword.to_3x3()@V((0,.54,.85))).normalized()
flat=axis.cross(edge).normalized()
bladebasis=frame(flat,axis,edge)
# Fit a full-width blade and sheath around the accepted grip.
# +X faces out, +Y runs down to the point, +Z follows the guard.

offset=rz(-2)@rx(9.2)@M.Rotation(-.12,4,axis)
guard+=V((.32,2.45,-1.30))
bladebasis=offset@bladebasis
case0=T(guard)@bladebasis
check='--check' in sys.argv



groups={g.index:g.name for g in hero.vertex_groups}
bones=[groups[max(v.groups,key=lambda a:a.weight).group] if v.groups else '' for v in me.vertices]
pin=V((0,2.46,0))
inv=case0.inverted()
moves=('Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown')
actions=('PickUp','PutDown')
def surface(name,rgb,rough,metal=0.):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1);m.roughness=rough;m.metallic=metal
    m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb,1)
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metal
    return m
def slot(m):
    me.materials.append(m)
    return len(me.materials)-1

def paints():
    shades={'Blued chape':slot(surface('Chestnut chape',(.235,.073,.021),.64,.06)),
            'Blackened edging':slot(surface('Burnished leather rim',(.102,.027,.008),.61,.08))}
    count=[0,0]
    for f in me.polygons:
        if bones[f.vertices[0]]!='Sword':continue
        n=me.materials[f.material_index].name.split('.')[0]
        if n in shades:
            assert (inv@f.center).y>12.49
            f.material_index=shades[n];count[int(n=='Blued chape')]+=1
    assert min(count)>0
    me.update()
paints()
seqs={}
for name in actions:
    seqs[name]=[]
    for i in range(1,action(name)+1):
        m=pose(i)
        for k in ('Sleeve lift.L','Palm support'):m[k]=rig[k]
        seqs[name].append(m)

# Collision checks use the same local grip frame as the broadsword.
from collections import defaultdict
class Region:
    def __init__(self,obj,group,indices):
        self.bone=group
        mesh=obj.data
        ids=sorted({v for f in indices for v in f})
        lut={v:i for i,v in enumerate(ids)}
        self.faces=[[lut[v] for v in f] for f in indices]
        self.base=np.array([mesh.vertices[i].co[:] for i in ids],np.float32)
        self.deltas={}
        if mesh.shape_keys:
            for n in ('Sleeve lift.L','Palm support'):
                if n not in mesh.shape_keys.key_blocks:continue
                k=mesh.shape_keys.key_blocks[n]
                delta=np.array([k.data[i].co[:] for i in ids],np.float32)-self.base
                if np.any(delta):self.deltas[n]=delta
    def coords(self,m,relative):
        v=self.base
        for n,d in self.deltas.items():v=v+m[n]*d
        a=np.array(relative@m[self.bone],np.float32)
        return v@a[:3,:3].T+a[:3,3]
regions=defaultdict(list)
for f in me.polygons:
    n=bones[f.vertices[0]]
    if n=='Blade':
        if (inv@f.center).y>1:continue
        regions['hilt'].append(tuple(f.vertices))
    if n in ('Upper arm.L','Forearm.L','Body','Thigh.L','Shin.L','Boot.L','Pack','Sword','Hand.L','Curl.L','Head'):
        regions[n].append(tuple(f.vertices))
pieces={n:Region(hero,'Blade' if n=='hilt' else n,f) for n,f in regions.items()}
for obj in parts:
    if obj.name in ('Sleeve folds.L','Sleeve lining.L','Armhole.L','Scabbard loop','Nigel • Leather cuirass','Belt keeper'):
        pieces[obj.name]=Region(obj,obj.vertex_groups[0].name,[tuple(f.vertices) for f in obj.data.polygons])
def tree(points,faces):
    return BVHTree.FromPolygons(points.tolist(),faces)
identity={'Sword':inv,'Blade':inv}
steel={n:tree(pieces[n].coords(identity,M.Identity(4)),pieces[n].faces) for n in ('hilt','Sword','Scabbard loop')}
steelpts=np.concatenate([pieces[n].coords(identity,M.Identity(4)) for n in steel])
arm=('Upper arm.L','Sleeve folds.L','Sleeve lining.L','Forearm.L','Hand.L','Curl.L')

# t, hanger XYZ in hip space, downward inclination, yaw, roll. Time starts at zero.
paths={
'PickUp':[(0,4.01,-.43,14.28,54,0,-13),(10,4.13,-.52,14.28,46,-7,-6),
(20,4.18,-.72,14.15,33,-13,-5),(30,4.49,-1.14,14.922,16.45,-16.55,-9),(37,4.49,-1.14,14.922,16.45,-16.55,-9),(44,4.34,-.53,14.26,27,-16.2,-10),(51,4.13,-.41,14.13,44,-18,-11),
(62,4.07,-.48,14.28,53,-15,-10),(74,4.01,-.43,14.28,54,0,-13)],
'PutDown':[(14,4.01,-.43,14.28,54,0,-13),(28,4.07,-.48,14.28,53,-15,-10),(39,4.14,-.38,14.09,45,-17,-11),
(50,4.22,-.66,14.38,29,-17,-10),(68,4.49,-1.14,14.922,16.45,-16.55,-9),(80,4.49,-1.14,14.922,16.45,-16.55,-9),(93,4.18,-.72,14.15,33,-13,-5),(104,4.13,-.52,14.28,46,-7,-6),(114,4.01,-.43,14.28,54,0,-13)]}
def sample(t,keys):
    if t<=keys[0][0]:return keys[0][1:]
    if t>=keys[-1][0]:return keys[-1][1:]
    i=next(i for i,row in enumerate(keys) if row[0]>t)-1
    a,b,c,d=[keys[min(len(keys)-1,max(0,i+j))] for j in [-1,0,1,2]]
    h=c[0]-b[0];u=(t-b[0])/h
    result=[]
    for j in range(1,len(a)):
        m=(c[j]-a[j])/(c[0]-a[0])*h if (b[j]-a[j])*(c[j]-b[j])>0 else 0
        n=(d[j]-b[j])/(d[0]-b[0])*h if (c[j]-b[j])*(d[j]-c[j])>0 else 0
        result.append(b[j]+(c[j]-b[j])*u*u*(3-2*u)+u*(1-u)*((1-u)*m-u*n))
    return result

def place(name,t,m):
    path=paths[name]
    a=path[0][0];b=path[-1][0]
    old=m['Sword']@case0
    if not a<t<b:return old
    x,y,z,p,yaw,roll=sample(t,path)
    goal=m['Hips']@T((x,y,z))@rx(-p)@rz(yaw)@ry(roll)@T(-pin)
    w=smooth((t-a)/6)*smooth((b-t)/6)
    if w>=1:return goal
    return T((old@pin).lerp(goal@pin,w))@old.to_quaternion().slerp(goal.to_quaternion(),w).to_matrix().to_4x4()@T(-pin)

basis={};elbows={};cuffs={};palms={};caps={};axis={}
for s,side in sides:
    b=basis[side]=tr((s*4.4,0,18),(-s*.21,-.41+.23*s,1.66),(.045 if s==1 else -.09,-.149 if s==1 else .05,.036),(.858,.899,1.076))
    elbows[side]=b@V((s*4.74,-.035,15.10))
    caps[side]=b@V((s*3.76,0,19.22))
    axis[side]=(caps[side]-elbows[side]).normalized()
    cuffs[side]=b@V((s*5.27,-1.23,10.48))
    palms[side]=T(b@V((s*5.34,-1.47,9.57)))@b.to_quaternion().to_matrix().to_4x4()@rz(-s*degrees(.28))


def aim(p,q,a,b):
    return T(a)@(q-p).rotation_difference(b-a).to_matrix().to_4x4()@T(-p)
def key(n,m,i):
    pb=rig.pose.bones[n];rest=pb.bone.matrix_local
    rel=m[n] if not pb.parent else m[pb.parent.name].inverted()@m[n]
    loc=rest.inverted()@rel@rest
    q=loc.to_quaternion()
    if n in last:q.make_compatible(last[n])
    last[n]=q.copy()
    pb.rotation_quaternion=q;pb.location=loc.translation
    for prop in ('location','rotation_quaternion'):pb.keyframe_insert(data_path=prop,frame=i)

def anchor(m,side):
    return m['Upper arm'+side]@(caps[side]+axis[side]*(5*m['Sleeve lift'+side]))
def point(m,side):
    return m['Forearm'+side]@elbows[side]

def move_elbow(m,name,t):
    # The left elbow moves out to pass the guard. Keep the glove on its original path.
    if name=='PickUp':
        w=smooth(t/11)*smooth((70-t)/12)
    else:
        w=smooth((t-17)/12)*smooth((114-t)/11)
    deep=smooth((t-15)/9)*smooth((57-t)/12) if name=='PickUp' else smooth((t-41)/13)*smooth((99-t)/11)
    passing=smooth((t-37)/15) if name=='PickUp' else smooth((60-t)/13)
    w*=1-.62*passing
    if w==0:return
    upper='Upper arm.L';fore='Forearm.L';side='.L'
    a=anchor(m,side)
    e=point(m,side)
    wr=m[fore]@cuffs[side]
    pole=e+m['Hips'].to_3x3()@V(((2.36+.08*deep)*w,.07*w,-.2*w))
    b=wr+(pole-wr).normalized()*(e-wr).length
    m[fore]=aim(e,wr,b,wr)@m[fore]
    target=a+m['Hips'].to_3x3()@V((1.37*deep+.42*passing*w,.27*deep,.62*deep))
    m[upper]=aim(e,a,b,target)@m[upper]
    a=target
    m['Sleeve lift.L']=min(1.,max(0.,((b-a).length-(caps[side]-elbows[side]).length)/5))


# Check the actual pommel and grip separately from the quillons.
def section(lo,hi):
    p=pieces['hilt']
    pts=p.coords(identity,M.Identity(4))
    return tree(pts,[f for f in p.faces if lo<pts[f[0],1]<hi])
pom=section(-6,-3.76)
handle=section(-3.76,-.55)
barrel=bpy.data.objects['Carried barrel']
cask=tree(np.array([v.co[:] for v in barrel.data.vertices])*np.asarray(barrel.scale),[tuple(f.vertices) for f in barrel.data.polygons])
def assess(seq,name):
    fail=defaultdict(list)
    for t,m in enumerate(seq):
        move_elbow(m,name,t)
        case=place(name,t,m)
        floor=float((steelpts@np.asarray(case)[2,:3]).min()+case.translation.z)
        if floor<.05:fail['floor'].append(t)
        for n in ('Upper arm.L','Forearm.L','Sleeve folds.L','Hand.L','Sleeve lining.L','Body','Nigel • Leather cuirass','Thigh.L','Head'):
            p=pieces[n]
            v=p.coords(m,case.inverted())
            mask=(abs(v[:,0])<1.6)&(v[:,1]>-6.1)&(v[:,1]<0)&(abs(v[:,2])<1.7)
            if not mask.any():continue
            limb=tree(v,p.faces)
            for tag,bvh in [('pommel',pom),('grip',handle)]:
                if bvh.overlap(limb):fail[tag+' '+n].append(t)
            if n in arm and np.linalg.norm(v-[0,-4.4,0],axis=1).min()<.85:fail['tight '+n].append(t)
        load=m['Load base'].inverted()@case
        cx,cy,cz=load@V((0,-4.4,0))
        if -.9<cz<10.5 and hypot(cx,cy)<6.1:
            p=pieces['hilt']
            pts=p.coords(identity,M.Identity(4))
            hat=tree(pts@np.asarray(load)[:3,:3].T+np.asarray(load)[:3,3],[f for f in p.faces if pts[f[0],1]<-3.76])
            if hat.overlap(cask):fail['cask'].append((t,round(hypot(cx,cy),1),round(cz,1)))
        lp=pieces['Upper arm.L']
        sleeve=tree(lp.coords(m,M.Identity(4)),lp.faces)
        if not any(sleeve.overlap(tree(p.coords(m,M.Identity(4)),p.faces)) for p in (pieces['Armhole.L'],pieces['Body'])):fail['shoulder'].append(t)
        if name=='PickUp' and 31<=t<=62 or name=='PutDown' and 27<=t<=55:
            direction=(m['Hand.L']@palms['.L']).to_3x3()@V((0,0,-1))
            bend=degrees(direction.angle(m['Forearm.L']@cuffs['.L']-point(m,'.L')))
            if bend>40:fail['wrist'].append((t,round(bend)))
    print('checks',name,dict(fail),flush=True)
    return fail
failures=[assess(seq,name) for name,seq in seqs.items()]
if not check:assert not any(failures)


def bake():
    for name,seq in seqs.items():
        action(name)
        global last
        last={}
        for i,m in enumerate(seq):
            case=place(name,i,m)
            m['Sword']=case@inv
            m['Blade']=m['Sword']
            key('Sword',m,i+1)
            if name=='PickUp' and i<=70 or name=='PutDown' and i>=17:
                for n in ('Upper arm.L','Forearm.L','Hand.L'):
                    key(n,m,i+1)
                rig['Sleeve lift.L']=float(m['Sleeve lift.L'])
                rig.keyframe_insert(data_path='["Sleeve lift.L"]',frame=i+1)
bake()

# Child bones are compensated in local space. The grip, fingers and barrel keep their paths.
for name,seq in seqs.items():
    action(name)
    for i,expected in enumerate(seq):
        actual=pose(i+1)
        for bone in ('Sword','Blade','Upper arm.L','Forearm.L','Hand.L','Curl.L','Hand.R','Load base'):
            err=np.max(abs(np.asarray(expected[bone])-np.asarray(actual[bone])))
            assert err<.001,(name,i,bone,err)
        assert abs(rig['Sleeve lift.L']-expected['Sleeve lift.L'])<.001
        assert (point(actual,'.L')-actual['Upper arm.L']@elbows['.L']).length<.001
    print(name,len(seq),'poses checked',flush=True)

if not check:
    from shutil import copyfile
    for name in moves:
        copyfile(out.parent/'palms03'/(name+'.json'),out/(name+'.json'))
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


if check:
    for name,ts in [('PickUp',[34,42,48,54,60]),('PutDown',[34,49,78]),('Stand',[0])]:
        action(name)
        for t in ts:
            snap('d'+name+str(t),t+1,56,10,(0,-1,15),43,455,420)

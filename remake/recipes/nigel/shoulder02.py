"""Stabilise the shoulder seams against the torso. Open hilt01/Nigel.blend."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/shoulder02'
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
seqs={}
for name in actions:
    seqs[name]=[]
    for i in range(1,action(name)+1):
        m=pose(i)
        for k in ('Sleeve lift.L','Sleeve lift.R','Ear sweep','Palm support'):m[k]=rig[k]
        seqs[name].append(m)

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
            for n in ('Sleeve lift.L','Sleeve lift.R','Ear sweep','Palm support'):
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
    if n in ('Upper arm.L','Upper arm.R','Forearm.L','Body','Thigh.L','Shin.L','Boot.L','Pack','Sword','Hand.L','Curl.L','Head'):
        regions[n].append(tuple(f.vertices))
pieces={n:Region(hero,'Blade' if n=='hilt' else n,f) for n,f in regions.items()}
for obj in parts:
    if obj.name in ('Sleeve folds.L','Sleeve lining.L','Armhole.L','Sleeve folds.R','Armhole.R','Scabbard loop','Nigel • Leather cuirass','Belt keeper'):
        pieces[obj.name]=Region(obj,obj.vertex_groups[0].name,[tuple(f.vertices) for f in obj.data.polygons])
def tree(points,faces):
    return BVHTree.FromPolygons(points.tolist(),faces)
identity={'Sword':inv,'Blade':inv}
steel={n:tree(pieces[n].coords(identity,M.Identity(4)),pieces[n].faces) for n in ('hilt','Sword','Scabbard loop')}
steelpts=np.concatenate([pieces[n].coords(identity,M.Identity(4)) for n in steel])
arm=('Upper arm.L','Sleeve folds.L','Sleeve lining.L','Forearm.L','Hand.L','Curl.L')

# t, hanger XYZ in hip space, downward inclination, yaw, roll. Time starts at zero.

# The two transition poses match Carry and Stand. Keep the centre of
# each sleeve cap in the same place relative to the shirt throughout the bend.
def socket(m,side):
    return m['Body'].inverted()@anchor(m,side)
def stabilise(seq,name):
    up,down=(seq[0],seq[-1]) if name=='PutDown' else (seq[-1],seq[0])
    result=[]
    for t,m in enumerate(seq):
        out=m.copy()
        raised=smooth((37-t)/32) if name=='PutDown' else smooth((t-50)/30)
        reach=smooth((t-8)/42)*smooth((114-t)/28) if name=='PutDown' else smooth(t/26)*smooth((77-t)/38)
        for s,side in sides:
            n='Upper arm'+side
            ph='Sleeve lift'+side
            e=point(m,side)
            base=socket(down,side).lerp(socket(up,side),raised)
            delta=V((.28,.13,.04)) if s>0 else V((.03,.04,-.04))
            target=m['Body']@(base+delta*reach)
            original=anchor(m,side)
            # Let the left elbow settle beside the body as the glove leaves the barrel.
            free=smooth((t-89)/10)*smooth((114-t)/10) if name=='PutDown' else smooth(t/9)*smooth((24-t)/10)
            elbow=e
            if s==1 and free:
                fore='Forearm'+side
                wrist=m[fore]@cuffs[side]
                pole=e+m['Body'].to_3x3()@V((-1.55*free,.1*free,0.))
                elbow=wrist+(pole-wrist).normalized()*(e-wrist).length
                out[fore]=aim(e,wrist,elbow,wrist)@m[fore]
            out[n]=aim(e,original,elbow,target)@m[n]
            out[ph]=min(1.,max(0.,((target-elbow).length-(caps[side]-elbows[side]).length)/5.))
        if t==0 or t+1==len(seq):out=m.copy()
        result.append(out)
    return result
fixed={name:stabilise(seq,name) for name,seq in seqs.items()}
def stats(seq):
    for _,side in sides:
        a=np.array([socket(m,side)[:] for m in seq])
        step=np.linalg.norm(np.diff(a,axis=0),axis=1)
        print(side,'range',np.round(np.ptp(a,axis=0),3),'travel',round(float(step.sum()),2),'peak',round(float(step.max()),3),int(np.argmax(step)),flush=True)
for name in fixed:
    print(name,flush=True)
    stats(seqs[name]);stats(fixed[name])

# Check the actual pommel and grip separately from the quillons.
def section(lo,hi):
    p=pieces['hilt']
    pts=p.coords(identity,M.Identity(4))
    return tree(pts,[f for f in p.faces if lo<pts[f[0],1]<hi])
pom=section(-6,-3.76)
handle=section(-3.76,-.55)
barrel=bpy.data.objects['Carried barrel']
cask=tree(np.array([v.co[:] for v in barrel.data.vertices])*np.asarray(barrel.scale),[tuple(f.vertices) for f in barrel.data.polygons])
regions['ears']=[tuple(f.vertices) for f in me.polygons if bones[f.vertices[0]]=='Head' and me.materials[f.material_index].name.split('.')[0] in ('skin','rose')]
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
ear=Region(hero,'Head',regions['ears'])
def assess(seq,name):
    fail=defaultdict(list)
    for t,m in enumerate(seq):
        case=m['Sword']@case0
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
        rp=pieces['Upper arm.R']
        right=tree(rp.coords(m,M.Identity(4)),rp.faces)
        if not any(right.overlap(tree(p.coords(m,M.Identity(4)),p.faces)) for p in (pieces['Armhole.R'],pieces['Body'])):fail['shoulder.R'].append(t)
        if (name=='PickUp' and t>=56) or (name=='PutDown' and t<=33):
            ears=tree(ear.coords(m,M.Identity(4)),ear.faces)
            for _,side in sides:
                if ears.overlap(sleeve if side=='.L' else right):fail['ear'+side].append(t)
                cuff=pieces['Sleeve folds'+side]
                if ears.overlap(tree(cuff.coords(m,M.Identity(4)),cuff.faces)):fail['cuff'+side].append(t)
        if name=='PickUp' and 31<=t<=62 or name=='PutDown' and 27<=t<=55:
            direction=(m['Hand.L']@palms['.L']).to_3x3()@V((0,0,-1))
            bend=degrees(direction.angle(m['Forearm.L']@cuffs['.L']-point(m,'.L')))
            if bend>40:fail['wrist'].append((t,round(bend)))
    print('checks',name,dict(fail),flush=True)
    return fail
failures=[assess(seq,name) for name,seq in fixed.items()]
if not check:assert not any(failures)



for name,seq in fixed.items():
    action(name)
    last={}
    for i,m in enumerate(seq):
        for _,side in sides:
            ph='Sleeve lift'+side
            rig[ph]=float(m[ph])
            rig.keyframe_insert(data_path='["'+ph+'"]',frame=i+1)
            for n in ('Upper arm','Forearm'):key(n+side,m,i+1)
            if side=='.L':key('Hand.L',m,i+1)
    for i,m in enumerate(seq):
        actual=pose(i+1)
        for _,side in sides:
            assert abs(rig['Sleeve lift'+side]-m['Sleeve lift'+side])<.001
            assert (point(actual,side)-actual['Upper arm'+side]@elbows[side]).length<.001
        for n in ('Upper arm.L','Upper arm.R','Forearm.L','Forearm.R','Hand.L','Hand.R','Curl.L','Curl.R','Load base','Sword','Blade'):
            assert np.max(abs(np.asarray(m[n])-np.asarray(actual[n])))<.001,(name,i,n)
    print(name,len(seq),'poses checked',flush=True)
if not check:
    from shutil import copyfile
    for name in moves:
        copyfile(out.parent/'hilt01'/(name+'.json'),out/(name+'.json'))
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
    action('PutDown')
    for t in (89,96,101,106):
        snap('elbow%d'%t,t+1,19,15,fixed['PutDown'][t]['Body']@V((0,0,19)),25,382,322)
    for t in (42,62,90,100):
        snap('side%d'%t,t+1,56,10,fixed['PutDown'][t]['Body']@V((0,0,19)),24,388,328)

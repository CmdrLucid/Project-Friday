"""Refine only the change of grip in PutDown. Open palms01/Nigel.blend."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/palms02'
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

carried=('Carry','CarryWalk','CarryJump')
moves=(*carried,'PickUp','Throw','PutDown')
barrel=bpy.data.objects['Carried barrel']
def fmt(v):return tuple(round(x,2) for x in v)
def world(o):return T(o.matrix_world.translation)@o.matrix_world.to_quaternion().to_matrix().to_4x4()
basis={};elbows={};cuffs={};palms={};caps={};axis={}
for s,side in sides:
    b=basis[side]=tr((s*4.4,0,18),(-s*.21,-.41+.23*s,1.66),(.045 if s==1 else -.09,-.149 if s==1 else .05,.036),(.858,.899,1.076))
    elbows[side]=b@V((s*4.74,-.035,15.10))
    caps[side]=b@V((s*3.76,0,19.22))
    axis[side]=(caps[side]-elbows[side]).normalized()
    cuffs[side]=b@V((s*5.27,-1.23,10.48))
    palms[side]=T(b@V((s*5.34,-1.47,9.57)))@b.to_quaternion().to_matrix().to_4x4()@rz(-s*degrees(.28))


socket='Load base'
def read(name):
    seq=[]
    for i in range(1,action(name)+1):
        m=pose(i)
        for key in ('Sleeve lift.L','Sleeve lift.R','Palm support','Ear sweep'):m[key]=rig[key]
        seq.append(m)
    return seq
lift=read('PickUp')
orig=read('PutDown')
def aim(p,q,a,b):
    return T(a)@(q-p).rotation_difference(b-a).to_matrix().to_4x4()@T(-p)
def turn(m):return m.to_quaternion().to_matrix().to_4x4()
def blend(a,b,w):return a.to_quaternion().slerp(b.to_quaternion(),w).to_matrix().to_4x4()
def key(n,m,i):
    pb=rig.pose.bones[n];rest=pb.bone.matrix_local
    rel=m[n] if not pb.parent else m[pb.parent.name].inverted()@m[n]
    loc=rest.inverted()@rel@rest
    q=loc.to_quaternion()
    if n in last:q.make_compatible(last[n])
    last[n]=q.copy()
    pb.rotation_quaternion=q;pb.location=loc.translation
    for prop in ('location','rotation_quaternion'):pb.keyframe_insert(data_path=prop,frame=i)

# Ease forward to clear the chin, then back as the barrel passes below it.
# Smooth the envelope without ever pulling the rim closer than the original clearance.
def centre(t):
    return min(m[socket].translation.y+.0195*(j-t)**2 for j,m in enumerate(orig))
def base(t):
    pos=orig[t][socket].translation.copy()
    w=smooth((t-30)/6)*smooth((59-t)/6)
    y=sum(centre(t+i)*a for i,a in enumerate((1,4,6,4,1),-2))/16.
    pos.y+=w*(min(pos.y,y-.022)-pos.y)
    return T(pos)@turn(orig[t][socket])
def anchor(m,side):
    return m['Upper arm'+side]@(caps[side]+axis[side]*(5*m['Sleeve lift'+side]))
def point(m,side):
    return m['Forearm'+side]@elbows[side]
def avg(seq,t,f,k=4):
    weights=[comb(k*2,j) for j in range(2*k+1)]
    return sum((f(seq[t-k+j])*a for j,a in enumerate(weights)),V())/(4**k)
def rel(m,n):return m[socket].inverted()@m[n]
def local_tip(m,side):
    d=(cuffs[side]-elbows[side]).normalized()
    return rel(m,'Forearm'+side)@(cuffs[side]+d*(.73*m['Palm support']))
def mix(a,b,x,p):
    return T((a@p).lerp(b@p,x))@blend(a,b,x)@T(-p)


def correct(t):
    old=orig[t]
    if t<=9 or t>=71:return old
    m=old.copy()
    load=m[socket]=base(t)
    # Play the approved finger roll from the lift in reverse, in the barrel's
    # local frame. Allow more time as the forearms approach horizontal.
    u=min(64.,max(47.,64-(t-9)*17/23))
    i=int(u);v=u-i
    a,b=lift[i:i+2]
    strength=smooth((t-9)/3)*smooth((52-t)/10)
    # Both hands share the same blend shape on the character.
    g='Palm support'
    w=m[g]=old[g]+strength*((1-v)*a[g]+v*b[g]-old[g])
    adjust=smooth((t-13)/10)*smooth((59-t)/10)
    for s,side in sides:
        upper,fore,hand,curl=[n+side for n in ('Upper arm','Forearm','Hand','Curl')]
        cuff=cuffs[side]
        grip=mix(rel(a,hand),rel(b,hand),v,cuff)
        grip=mix(rel(old,hand),grip,strength,cuff)
        # Follow the near-vertical hoop while the barrel passes the face.
        slide=smooth((t-18)/14)*smooth((48-t)/16)
        pitch=-30*smooth((t-13)/13)*smooth((40-t)/14)+18*smooth((t-36)/12)*smooth((70-t)/14)
        # Roll around the contact patch. Leave the fingertips on the lower hoop.
        patch=grip@palms[side].translation
        rot=rz(15*s)@rx(pitch)@rz(-15*s)
        dz=-1.42*slide
        # Follow a continuous line up from the base as the wrists pass chest height.
        dz+=(.58+.081*(t-28)-patch.z-dz)*smooth((t-23)/6)*smooth((52-t)/10)
        shift=V((0,0,dz))
        swing=T(patch+shift)@rot@T(-patch)
        grip=swing@grip
        m[hand]=load@grip
        c=blend(a[hand].inverted()@a[curl],b[hand].inverted()@b[curl],v)
        c=blend(old[hand].inverted()@old[curl],c,strength)
        m[curl]=m[hand]@T(joint(curl))@c@T(-joint(curl))
        dest=load@swing@local_tip(old,side).lerp(local_tip(a,side).lerp(local_tip(b,side),v),strength)
        e0=point(old,side)
        pivot=anchor(old,side)
        pivot=pivot.lerp(avg(orig,t,lambda row:anchor(row,side),8),adjust)
        tip=old[fore]@cuff
        length=(tip-e0).length+.73*w
        pole=e0.lerp(avg(orig,t,lambda row:point(row,side),8),adjust)
        support=smooth((t-21)/11)*smooth((54-t)/10)
        pole=pole.lerp(point(orig[25],side).lerp(point(orig[54],side),(t-25)/29),support*.73)
        pole+=V((-.18*s,0.,-.34))*(smooth((t-15)/12)*smooth((45-t)/14))
        elbow=dest+(pole-dest).normalized()*length
        m[upper]=aim(e0,anchor(old,side),elbow,pivot)@old[upper]
        m['Sleeve lift'+side]=min(1.,max(0.,((elbow-pivot).length-(caps[side]-elbows[side]).length)/5))
        arm=aim(e0,tip,elbow,dest)@old[fore]
        # Share the turn with the forearm around its own long axis.
        along=(dest-elbow).normalized()
        q=(m[hand]@arm.inverted()).to_quaternion()
        twist=2*atan2(V((q.x,q.y,q.z)).dot(along),q.w)
        gain=.38*smooth((t-9)/11)*smooth((55-t)/15)
        m[fore]=T(elbow)@M.Rotation(twist*gain,4,along)@T(-elbow)@arm
    return m
fixed=[correct(i) for i in range(len(orig))]

action('PutDown')
last={}
for t,m in enumerate(fixed):
    if t<9 or t>71:continue
    for prop in ('Palm support','Sleeve lift.L','Sleeve lift.R'):
        rig[prop]=float(m[prop])
        rig.keyframe_insert(data_path='["'+prop+'"]',frame=t+1)
    for s,side in sides:
        for n in ('Upper arm','Forearm','Hand','Curl'):key(n+side,m,t+1)
    key(socket,m,t+1)


def deg(q):return degrees(min(q.angle,tau-q.angle))
def calc(seq,side):
    f,h='Forearm'+side,'Hand'+side
    def changes(get):
        tmp=[get(m).to_quaternion() for m in seq[12:61]]
        return [deg(a.rotation_difference(b)) for a,b in zip(tmp,tmp[1:])]
    print('peak forearm, hand, relative',*[round(max(changes(fn)),2) for fn in (lambda m:m[f],lambda m:m[h],lambda m:m[f].inverted()@m[h])],flush=True)
    print('max reverse',max(seq[i+1][socket].translation.y-seq[i][socket].translation.y for i in range(30,60)),flush=True)
for _,side in sides:
    calc(orig,side);calc(fixed,side)

regions={}
for f in me.polygons:
    i=f.vertices[0];b=bones[i]
    if b=='Head' and label(me.materials[f.material_index]) in ('skin','rose'):
        regions.setdefault('ears',[]).append(tuple(f.vertices))
    if label(me.materials[f.material_index])=='Forest green shirt' and b=='Body':
        regions.setdefault('shirt',[]).append(tuple(f.vertices))
    if label(me.materials[f.material_index])=='Forest green shirt' and b.startswith('Upper arm'):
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

sockets={}
for _,side in sides:
    ob=bpy.data.objects['Armhole'+side]
    sockets[side]=Piece(ob.data,[tuple(f.vertices) for f in ob.data.polygons])
def connection(m,side):
    tree=shaped('cap'+side,'Sleeve lift'+side,m)
    return len(tree.overlap(sockets[side].tree(m['Body']))),len(tree.overlap(pieces['shirt'].tree(m['Body'])))

def report(name,seq,stride):
    flags={}
    for i,m in enumerate(seq):
        if i%stride:continue
        for n,val in contact(m).items():
            if val:flags.setdefault('ear/'+n,[]).append(i)
        for s,side in sides:
            if not sum(connection(m,side)):flags.setdefault('shoulder/'+side,[]).append(i)
    print('verify',name,flags,flush=True)
    assert not flags,(name,flags)
report('PutDown',fixed,1)

for i,m in enumerate(read('PutDown')):
    sc.frame_set(i+1)
    assert (world(barrel).translation-fixed[i][socket].translation).length < .001
    for s,side in sides:
        u,f,h=[a+side for a in ('Upper arm','Forearm','Hand')]
        assert (point(m,side)-m[u]@elbows[side]).length < .001
        for n in (u,f,h,'Curl'+side,socket):
            assert np.max(np.abs(np.asarray(m[n])-np.asarray(fixed[i][n])))<.001,(i,n)
        if 27<=i<=55:
            direction=(m[h]@palms[side]).to_3x3()@V((0,0,-1))
            bend=degrees(direction.angle(m[f]@cuffs[side]-point(m,side)))
            if i==27:print('hand axis at reference',side,bend,flush=True)
            assert bend<40,(i,side,bend)

if not check:
    import json
    from shutil import copyfile
    for name in moves:
        if name!='PutDown':
            copyfile(out.parent/'palms01'/(name+'.json'),out/(name+'.json'))
            continue
        frames=[]
        for m in fixed:
            base=m[socket]
            q=base.to_quaternion()
            if frames and sum(a*b for a,b in zip(q,frames[-1]['rotation_wxyz']))<0:q.negate()
            frames.append(dict(position=list(base.translation),rotation_wxyz=list(q)))
        data=dict(fps=60,coordinates='Blender XYZ, Z up. Base centre in character space. Apply actor travel once.',keys=frames)
        (out/(name+'.json')).write_text(json.dumps(data,indent=1)+'\n')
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
    for t in (27,18,24,33,38,43,47):
        snap('q%d'%t,t+1,56,10,(2,-6,fixed[t][socket].translation.z+1),22,380,296)
    snap('match',28,56,10,(0,-3,20.2),49,400,504)

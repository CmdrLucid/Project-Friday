"""Place the load across both palms. Open hit02/Nigel.blend."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/palms01'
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

# Use the approved prop path from putdown01 until the hands take the weight.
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
# Time, pelvis height and setback, trunk, head, shoulder elevation and reach, barrel y and bottom, tilt, hand pitch, elbow opening, scabbard angle adjustment.
hold=( -.50,.32,-4,4,2.77,.12,-.36,31.46,0,169,1.0,12)
pick=[
(0,0,0,-4,0,0,0,-9.92,0,0,0,.4,0),
(9,-.35,.2,1,13,0,0,-9.92,0,0,18,.6,3),
(19,-3.3,1.55,19,29,-.15,1,-9.92,0,0,47,.8,17),
(30,-6.95,1.75,36,32,-.24,1.1,-9.92,0,0,65,.82,35),
(36,-7.12,1.87,36,32,-.35,1.1,-9.92,0,0,66,.85,37),
(42,-5.8,1.68,29,25,.07,1.24,-10.12,1.94,-4,79,.82,31),
(50,-2.36,1.03,9,10,.5,1.23,-10.65,9.35,-7,98,.68,22),
(56,-1,.1,-6,-6,.95,1.36,-10.65,15.9,-6,105,.65,13),
(62,-.48,-.17,-12,-12,1.58,1.22,-9.93,22.75,-2,118,.73,8),
(68,-.25,-.32,-10,-6,2.3,.32,-8.84,28.96,2,141,.86,6),
(74,-.29,-.14,-7,3,2.91,0,-4.75,31.68,2,161,1,7),
(80,-1.06,.38,-3,6,2.7,.17,-.41,30.98,0,170,1,11),
(85,-.89,.44,-3.4,5,2.69,.2,.04,31.12,-1,172,1,13),
(93,*hold)]
# Drive legs first, release over the forehead, let the arms follow the throw.
throw=[
(0,*hold),
(9,-1.47,.86,-9,4,2.74,.05,1.67,30.61,-2,182,1,16),
(16,-2.55,1.11,-14,2,2.78,0,3.8,29.6,-8,194,1,20),
(21,-1.71,.31,-8,1,2.98,.12,1.43,30.8,-2,182,1,17),
(25,-.55,-.85,3,0,2.74,.39,-3.72,31.55,4,158,.74,12),
(28,-.45,-1.52,10,-1,2.29,.87,-8.96,30.57,13,142,.59,10),
(32,-1.61,-2.03,19,1,1.65,1.15,-15.82,27.3,25,119,.49,18),
(38,-2.32,-2.21,28,6,.22,1.13,-17.5,16,42,76,.46,28),
(46,-1.94,-1.57,23,9,-.3,.6,-15,11,45,33,.52,24),
(57,-1.15,-.38,7,9,0,0,-14,9,42,7,.6,9),
(69,-.32,.19,-5,4,.03,0,-14,9,42,-5,.56,4),
(81,0,0,-4,0,0,0,-14,9,42,0,.45,0)]
# Controlled lowering. The barrel stays upright as the legs take the load.
# In this clip the hands stay on the lower hoop until six frames after contact.
lower=[
(0,*hold),
(7,-.83,.49,-5,9,2.52,.04,-1.34,31.28,0,166,1,13),
(16,-.81,.48,-8,2,2.41,.4,-6.47,30.96,1,151,.9,12),
(23,-.76,.18,-11,-4,1.9,1.02,-9.66,26.36,1.5,131,.78,11),
(32,-1.14,.28,-6,2,1.08,1.34,-10.51,18.3,.55,110,.78,14),
(41,-2.62,.89,7,17,.42,1.29,-10.39,10.94,0,98,.73,21),
(51,-4.58,1.42,19,27,.03,1.16,-10.11,5.24,0,87,.74,27),
(60,-5.95,1.67,28,33,-.1,1.13,-9.98,2.1,0,76,.81,32),
(69,-6.83,1.8,34,35,-.28,1.1,-9.92,.36,0,68,.84,36),
(75,-7.03,1.85,36,35,-.33,1.1,-9.92,0,0,66,.85,37),
(79,-7.17,1.93,36,34,-.39,1.02,-9.92,0,0,66,.85,37),
(82,-7.08,1.91,35,33,-.32,1.04,-9.92,0,0,66,.85,36),
(89,-5.7,1.75,29,25,-.11,.84,-9.92,0,0,54,.96,31),
(98,-2.32,1.03,11,14,.08,.51,-9.92,0,0,26,.76,12),
(107,-.23,.12,-4,4,.02,.1,-9.92,0,0,5,.43,2),
(114,0,0,-4,0,0,0,-9.92,0,0,0,.4,0)]

def path(name,t,m):
    if name in carried:return world(barrel)
    by,bz,angle=sample(t,{'PickUp':pick,'PutDown':lower,'Throw':throw}[name])[6:9]
    # The original palms contain the final head clearance correction.
    if (name=='PickUp' and t>=36) or (name=='PutDown' and t<=75) or (name=='Throw' and t<=28):
        z=2.76-3.62*smooth((bz-1)/23)
        center=sum(((m['Hand'+side]@palms[side]).translation for _,side in sides),V())*.5
        pos=center-rx(angle)@V((0,1.34,z))
    else:pos=V((0,by,bz))
    return T(pos)@rx(angle)
def weight(name,t):
    if name=='PickUp':return smooth((t-47)/17)
    if name=='PutDown':return smooth((42-t)/17)
    if name=='Throw':return 1-smooth((t-28)/9)
    return 1.
def read(i):
    m=pose(i)
    for _,side in sides:m['Sleeve lift'+side]=rig['Sleeve lift'+side]
    m['Ear sweep']=rig['Ear sweep']
    return m
source={};loads={}
for name in moves:
    end=action(name)
    source[name]=[];loads[name]=[]
    for t in range(end):
        m=read(t+1)
        source[name].append(m)
        loads[name].append(path(name,t,m))
# A shared anchor for the centre of any flat-bottomed load. Its local +Z is the support normal.
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
socket='Load base'
bone=rig.data.edit_bones.new(socket)
bone.head=(0,0,0);bone.tail=(0,1,0);bone.use_deform=False
bpy.ops.object.mode_set(mode='OBJECT')
barrel.parent_bone=socket
barrel.matrix_parent_inverse=T((0,-1,0))
barrel.location=(0,0,0);barrel.rotation_quaternion=(1,0,0,0)
assert rig.data.bones[socket].matrix_local==M.Identity(4)

# A load-bearing glove. Preserve each fingertip and nail as a unit when curling over the rim.
support=hero.shape_key_add(name='Palm support',from_mix=False)
rig['Palm support']=0.
drv=support.driver_add('value').driver
var=drv.variables.new();var.name='amount';var.type='SINGLE_PROP'
var.targets[0].id=rig;var.targets[0].data_path='["Palm support"]'
drv.expression='amount'
from mathutils.kdtree import KDTree
for s,side in sides:
    basis0=palms[side]
    inv=basis0.inverted()
    def finger(j,q):
        h=[9.55,9.47,9.51,9.64][j]
        y=[-1.10,-.412,.258,.86][j]
        length=[1.83,1.98,1.81,1.49][j]
        curl=[.71,.89,1.02,1.05][j]+(.12 if s<0 else 0)
        x=.22+.16*cos((j-1.2)*1.13)+length*((.21-.075*j)*q-curl*max(0,q)**2.25*.73)
        y+=q*(j-1.35)*.045
        z=h-length*(q-.255*curl*q**3)
        return inv@basis[side]@V((s*(5.34+x*cos(.28)+y*sin(.28)),-1.47-x*sin(.28)+y*cos(.28),z))
    def bent(j,q):
        # Roll a gloved finger from the underside onto the cylindrical side.
        u=q*[1.94,2.13,1.98,1.58][j]+.10
        a=min(1.34,max(0.,u/.62))
        d=max(0.,u-.62*1.34)
        h=-.45+.62*(1-cos(a))+sin(1.34)*d+min(u,0)*.20
        y=[-1.02,-.39,.24,.815][j]*(1+.17*q)
        rad=3.82+.58*sin(a)+cos(1.34)*d+min(u,0.)
        x=s*(-.55-h)
        return V((x,y,3.94-sqrt(rad*rad-y*y)))
    paths=[]
    for j in range(4):
        tree=KDTree(281);path=[]
        for i in range(281):
            q=-.26+.005*i
            a=finger(j,q);b=bent(j,q)
            rot=(finger(j,q+.001)-finger(j,q-.001)).rotation_difference(bent(j,q+.001)-bent(j,q-.001))
            path.append((a,b,rot))
            tree.insert(a,i)
        tree.balance();paths.append((tree,path))
    ids={v.index for v in me.vertices if bones[v.index] in ('Hand'+side,'Curl'+side)}
    adj={i:[] for i in ids}
    for edge0 in me.edges:
        i,j=edge0.vertices
        if i in ids and j in ids:adj[i].append(j);adj[j].append(i)
    while ids:
        comp=[ids.pop()]
        for i in comp:
            for j in adj[i]:
                if j in ids:ids.remove(j);comp.append(j)
        center=inv@(sum((me.vertices[i].co for i in comp),V())/len(comp))
        use=center.z<.24 and not (center.y< -1.27 or (center.y< -1.04 and s*center.x<-.39))
        digit=min(range(4),key=lambda j:paths[j][0].find(center)[2])
        for i in comp:
            p=inv@me.vertices[i].co
            if use:
                tree,path=paths[digit]
                a,b,rot=path[min(218,tree.find(p)[1])]
                p=b+rot@(p-a)
            else:
                if center.y< -1.27:
                    pivot=V((-.47*s,-1.23,.13))
                    p=pivot+rx(-53).to_3x3()@(p-pivot)
                    p.x+=s*.055
                    p.z+=.23*smooth((-.96-p.y)/.72)
                else:p.x=s*max(-.566,s*p.x)
            # Keep the underside flush and the fingers just outside the flared oak and iron.
            height=-s*p.x-.55
            radius=hypot(3.94-p.z,p.y)
            if radius<3.9:
                p.x=s*max(-.561,s*p.x)
            elif height>0:
                hoop=.18*smooth((height-.49)/.1)
                edge=3.905+1.06*sin(pi*height/9.5)-.155*height/9.5+hoop
                if radius<edge-.012:p.z=3.94-sqrt((edge-.012)**2-p.y*p.y)
            support.data[i].co=basis0@p

# Let the leather bracer follow the supporting wrist without pulling the elbow out of the sleeve.
bracer=.73
for s,side in sides:
    n='Forearm'+side
    direction=(cuffs[side]-elbows[side]).normalized()
    for i,b in enumerate(bones):
        if b==n:
            t=direction.dot(me.vertices[i].co-elbows[side])
            support.data[i].co+=direction*(bracer*smooth((t-.22)/3.96))

def aim(p,q,a,b):
    return T(a)@(q-p).rotation_difference(b-a).to_matrix().to_4x4()@T(-p)
def turn(m):return m.to_quaternion().to_matrix().to_4x4()
def blend(a,b,w):return a.to_quaternion().slerp(b.to_quaternion(),w).to_matrix().to_4x4()
def raised(name,t):
    src=loads[name][t]
    if name=='Throw' and t>28:
        # The old throw preview, with the corrected release point.
        base=raised(name,28)
        u=t-28
        k=min(u/34,1);extra=max(0,u-34)
        a=13+257*k+4.4*sin(extra*pi/10)*max(0,1-extra/17)
        centre=base@V((0,0,4.75))
        c=centre+V((0,-32*k-4.84*(1-exp(-extra/5.15)),0))
        c.z=centre.z+3*k-(centre.z+3-5.06)*k*k
        if extra:c.z+=1.46*max(0,sin(extra*pi/10))*(extra<10)+.07*abs(a-270)
        return T(c)@rx(a)@T((0,0,-4.75))
    return src@T((0,0,.62*weight(name,t)))
def fix(name,t,old):
    m=old.copy()
    w=weight(name,t)
    load=m[socket]=raised(name,t)
    m['Palm support']=w
    if not w:return m
    if name=='Throw' and t>28:load=loads[name][t]@T((0,0,.62*w))
    for s,side in sides:
        upper,fore,hand,curl=[n+side for n in ('Upper arm','Forearm','Hand','Curl')]
        # Heel on the underside, fingers pointing outwards and up around the lower rim.
        palm=palms[side]
        glove=load@rz(s*10)@T((s*3.94,0,-.55))@rz(180)@ry(90*s)@palm.inverted()
        wrist=cuffs[side]
        grip=glove@wrist
        wr=old[hand]@wrist
        target=wr.lerp(grip,w)
        e0=old[fore]@elbows[side]
        tip=old[fore]@wrist
        # Use the original elbow as the pole. Move it only enough to keep the forearm connected.
        dest=tip.lerp(grip+load.to_3x3()@V((s*.66,-.12,-.79)),w)
        distance=(e0-tip).length+bracer*w
        bias=w*(.12+max(0.,(dest-e0).length-distance)*.45)
        pole=e0+V((s*.48*bias,-bias,-.14*bias))
        elbow=dest+(pole-dest).normalized()*distance
        anchor=old[upper]@(caps[side]+axis[side]*(5*old['Sleeve lift'+side]))
        m[upper]=aim(e0,anchor,elbow,anchor)@old[upper]
        m['Sleeve lift'+side]=min(1.,max(0.,((elbow-anchor).length-(caps[side]-elbows[side]).length)/5))
        m[fore]=aim(e0,tip,elbow,dest)@old[fore]
        m[hand]=T(target)@blend(old[hand],glove,w)@T(-wrist)
        m[curl]=m[hand]@blend(old[hand].inverted()@old[curl],M.Identity(4),w)
        m[curl]=T(m[hand]@joint(curl)-m[curl]@joint(curl))@m[curl]
    return m

def key(n,m,i):
    pb=rig.pose.bones[n];rest=pb.bone.matrix_local
    rel=m[n] if not pb.parent else m[pb.parent.name].inverted()@m[n]
    loc=rest.inverted()@rel@rest
    q=loc.to_quaternion()
    if i>1:q.make_compatible(last[n])
    last[n]=q.copy()
    pb.rotation_quaternion=q;pb.location=loc.translation
    for prop in ('location','rotation_quaternion'):pb.keyframe_insert(data_path=prop,frame=i)
fixed={}
for name in clipnames:
    end=action(name)
    if name not in moves:
        for i in (1,end):
            rig['Palm support']=0.
            rig.keyframe_insert(data_path='["Palm support"]',frame=i)
        continue
    fixed[name]=[]
    last={}
    for t,old in enumerate(source[name]):
        m=fix(name,t,old)
        fixed[name].append(m)
        for prop in ('Palm support','Sleeve lift.L','Sleeve lift.R','LoadVisible'):
            rig[prop]=1. if prop=='LoadVisible' else float(m[prop])
            rig.keyframe_insert(data_path='["'+prop+'"]',frame=t+1)
        for s,side in sides:
            for n in ('Upper arm','Forearm','Hand','Curl'):key(n+side,m,t+1)
        key(socket,m,t+1)
    sc.frame_set(1)
    print('verify',name,fmt(fixed[name][0][socket].translation),fmt(barrel.matrix_world.translation),flush=True)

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
for name in moves:report(name,fixed[name],1)
# Check both gloves against the same prop transform. Reuse its base coordinate system for other loads.
def diff(a,b):
    return max(abs(c) for r in a-b for c in r)
def accuracy():
    ref=fixed['Carry'][0]
    for s,side in sides:
        palm=ref[socket].inverted()@ref['Hand'+side]
        points=[palm@support.data[i].co for i,b in enumerate(bones) if b in ('Hand'+side,'Curl'+side)]
        near=[p for p in points if hypot(p.x,p.y)<3.86 and abs(p.z)<.024]
        assert len(near)>60 and min(s*p.x for p in near)<3.15 and max(s*p.x for p in near)>3.55
        assert max(p.z for p in points if s*p.x>4)>1.3
        print('verify bearing',side,len(near),flush=True)
    for name in moves:
        end=action(name)
        worst=0.;turn=0.
        for i,m in enumerate(fixed[name]):
            actual=pose(i+1)
            assert not barrel.hide_render
            assert diff(world(barrel),m[socket])<.001,(i,name)
            if name in carried or (m['Palm support']==1. and (name!='Throw' or i<=28)):
                for s,side in sides:
                    for part in ('Hand','Curl'):
                        n=part+side
                        worst=max(worst,diff(m[socket].inverted()@actual[n],ref[socket].inverted()@ref[n]))
            for s,side in sides:
                u,f,h=[a+side for a in ('Upper arm','Forearm','Hand')]
                assert (actual[u]@elbows[side]-actual[f]@elbows[side]).length<.001,(name,i,side)
                if i:
                    d=fixed[name][i-1][h].to_quaternion().rotation_difference(m[h].to_quaternion())
                    turn=max(turn,degrees(min(d.angle,tau-d.angle)))
        print('verify',name,'relative error',worst,'peak turn',round(turn,2),flush=True)
        assert worst<.001 and turn<40
    for name in set(clipnames)-set(moves):
        action(name)
        sc.frame_set(2)
        assert barrel.hide_render and not support.value
accuracy()
if not check:
    import json
    for name in moves:
        frames=[]
        for m in fixed[name]:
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

else:
    action('Carry')
    for key0,az,el,ctr,size in [('Tragen',34,13,(0,0,21),48),('Griff',47,-8,(0,0,31.6),18),('Seite',97,6,(3,0,32),13)]:
        snap(key0,1,az,el,ctr,size,446,536 if key0=='Tragen' else 340)
    for name,i in [('PickUp',61),('PutDown',31),('Throw',30)]:
        action(name)
        snap(name+str(i),i,37,8,fixed[name][i-1][socket].translation,27,370,310)

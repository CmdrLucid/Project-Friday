"""Rebuild the sword arm from the shoulder to the grip. Open strike01/Nigel.blend."""
from pathlib import Path
import bpy,sys
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/strike02'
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
origin=guard-axis*2.08
bladebasis=frame(flat,axis,edge)
# Rest transform from slash05 before animation.
offset=rz(-2)@rx(9.2)@M.Rotation(-.12,4,axis)
guard+=V((.32,2.45,-1.30))
bladebasis=offset@bladebasis
axis=offset@axis;flat=offset@flat;edge=offset@edge
origin=guard-axis*2.08

clipnames=('Stand','Walk','Run','Jump','Slash','Hit','Sleep','Death','ClimbUp','ClimbDown','Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown')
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

action('Slash')
seq=[pose(t+1) for t in range(55)]
L=14.6
last={}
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

up,fore,hand,blade='Upper arm.R','Forearm.R','Hand.R','Blade'
sh,el,w=map(joint,(up,fore,hand))
h0=tr((-4.4,0,18),(.21,-.64,1.66),(-.09,.05,.036),(.858,.899,1.076))
cuff=h0@V((-5.27,-1.23,10.48))
knuckles=h0@V((-5.34,-1.47,9.23))
grasp=seq[0][hand].inverted()@seq[0][blade]
def vec(mat,v):return mat.to_3x3()@v

# Place the pivots at the sleeve seam and the centre of the actual wrist strap.
el=h0@V((-4.78,-.13,14.58))
elLen=(el-sh).length
foreLen=(cuff-el).length
# Ease the glove opening towards the pommel for a diagonal grip.
# The knuckles and fingers retain their exact contact with the handle.
gripKey=me.shape_keys.key_blocks['Sword grip']
handGroups={hero.vertex_groups[n].index for n in ('Hand.R','Curl.R')}
shift=-vec(grasp,axis)*.62
inv=h0.inverted()
for v in me.vertices:
    if not any(g.group in handGroups for g in v.groups):continue
    pt=gripKey.data[v.index]
    local=inv@pt.co
    amount=smooth((local.z-9.38)/1.01)
    pt.co+=shift*amount
centre=cuff+shift
grip=grasp@origin
# Time, upper arm yaw, forearm yaw, forearm elevation, blade yaw, pitch, roll, grip height.
keys=[
 (0, -18,-11,  1, 21,53, 26,15.2),
 (5, -23, 19,  4, 58,35, 54,15.4),
 (10,-24, 58,  6,110, 9, 79,14.9),
 (13,-23, 75,  6,129, 0, 87,14.4),
 (15,-27, 62,  5,117, 0, 89,14.4),
 (17,-38, 21,  2, 73, 0, 90,14.4),
 (19,-62,-41, -4, 13, 0, 90,14.4),
 (21,-98,-96,-10,-52, 0, 90,14.4),
 (23,-127,-133,-8,-99,0,90,14.4),
 (26,-152,-162,-5,-131,0,90,14.4),
 (28,-156,-167,-4,-135,0,90,14.4),
 (31,-148,-161,-1,-129,-4,88,14.0),
 (35,-118,-136, 2,-103,-8,80,13.6),
 (39,-78,-96,  6,-60, 2,66,14.0),
 (43,-40,-47,  5,-17,27,42,14.6),
 (48,-17,-10,  1, 22,54,24,15.3),
 (54,-18,-11,  1, 21,53,26,15.2)]
def direction(yaw,elev):return rz(yaw)@rx(-elev)@V((0,-1,0))
def arm(t,m):
    ua,fa,fe,yaw,pitch,roll,height=[curve(t,[(row[0],row[i]) for row in keys]) for i in range(1,len(keys[0]))]
    shoulder=m['Body']@sh
    weapon=rz(yaw)@rx(-pitch)@ry(roll-10)@rz(180)@bladebasis.inverted()
    palm=weapon@grasp.inverted()
    wristZ=height-vec(palm,grip-centre).z
    foreDir=direction(fa,fe)
    dz=wristZ-foreDir.z*foreLen-shoulder.z
    assert abs(dz)<elLen,(t,dz,elLen)
    u=direction(ua,degrees(asin(dz/elLen)))
    elbow=shoulder+u*elLen
    wrist=elbow+foreDir*foreLen
    m[up]=align(sh,el,shoulder,elbow)
    # Share pronation with the gauntlet. Rotate it about its centre line.
    r=vec(palm,cuff-el).rotation_difference(foreDir).to_matrix().to_4x4()
    m[fore]=T(elbow)@r@palm.to_3x3().to_4x4()@T(-el)
    m[hand]=T(wrist)@palm.to_3x3().to_4x4()@T(-centre)
    m[blade]=m[hand]@grasp
    return degrees(u.angle(foreDir)),degrees(foreDir.angle(vec(palm,knuckles-centre)))
bends=[]
for t,m in enumerate(seq):
    bends.append(arm(t,m))
    if check and (t%2==0 or 14<t<24):
        print('verify',t,'angles',tuple(round(x) for x in bends[-1]),'el',fmt(m[fore]@el),'cuff',fmt(m[hand]@centre),flush=True)
    for n in (up,fore,hand,blade):key(n,m,t)

# Blade is parented to the sheath. Match the grip between samples through the fast turn.
for t in range(54):
    sc.frame_set(t+1,subframe=.5)
    def world(n):
        p=rig.pose.bones[n]
        return p.matrix@p.bone.matrix_local.inverted()
    last[blade]=rig.pose.bones[blade].rotation_quaternion.copy()
    key(blade,{'Sword':world('Sword'),blade:world(hand)@grasp},t+.5)

# Verify the evaluated rig, including positions between the original keys.
def matrix(n):
    p=rig.pose.bones[n]
    return p.matrix@p.bone.matrix_local.inverted()
def deviation(x):return max(abs(c) for row in x for c in row)
worst=[0.]*5
for i in range(109):
    sc.frame_set(1+i//2,subframe=.5*(i%2))
    a,b,c,d=map(matrix,(up,fore,hand,blade))
    errors=[(a@el-b@el).length,(c@centre-b@cuff).length,(c@grip-d@origin).length,
            (c@(grasp@guard)-d@guard).length,degrees(vec(b,cuff-el).angle(vec(c,knuckles-centre)))]
    worst=[max(x,y) for x,y in zip(worst,errors)]
    if not i%2:
        t=i//2
        for n in (up,fore,hand,blade,'Head','Body','Boot.L','Boot.R'):
            assert deviation(matrix(n)-seq[t][n])<.001,(t,n)
        if 13<=t<=28:
            assert all(abs((d@p).z-14.4)<.001 for p in (origin,guard,guard+axis*L))
print('verify worst seam / grip / angle',worst,flush=True)
assert max(worst[:2])<.025 and max(worst[2:4])<.001 and worst[4]<24
assert min(bends[t][0] for t in range(21,27))>3 and max(bends[t][0] for t in range(21,27))<20

# Sample the actual blade between keys, including its rotated grip and wrist.
points=[]
for i in range(129):
    sc.frame_set(14+i//8,subframe=(i%8)*.125)
    pb=rig.pose.bones['Blade']
    points.append(pb.matrix@pb.bone.matrix_local.inverted())
def arc(j,inset,width,span,offset):
    wash=j==4
    cols=9 if wash else 2
    rows=65
    def shape(t):
        begin=max(13.5,t-span)
        end=min(27.5,t-offset)
        if end<begin:begin=end=13.5
        vs=[]
        fade=min(1.,(end-begin)/3.)*max(0.,min(1.,(33.-t)/4.3))
        for n in range(rows):
            u=n/(rows-1)
            moment=begin+(end-begin)*u
            f=(moment-13)*8
            i=int(f)
            tip=L-.065-.21*(1-u)**2
            taper=sin(pi*u)**.52*fade*(.58+.65*u)
            for c in range(cols):
                across=c/(cols-1)
                if wash:
                    depth=12.80*(1-(1-u)**2.1)*fade
                    dist=tip-(1-across)*depth
                else:
                    dist=tip-inset+width*taper*(2*across-1)
                p=guard+axis*dist+flat*(.026 if wash else .079)
                vs.append((points[i]@p).lerp(points[i+1]@p,f-i))
        return vs
    keys=bpy.data.objects['Wide stroke '+str(j)].data.shape_keys.key_blocks
    for t in range(15,34):
        for p,v in zip(keys[str(t)].data,shape(t)):p.co=v
for j,args in enumerate([(0,.36,14.4,.016),(4.20,.214,11.4,.055),(8.22,.169,8.35,.085),
                         (11.74,.116,6.65,.122),(0,0,14.4,.024)]):
    arc(j,*args)


# Surface contacts around the arm.
groups={g.index:g.name for g in hero.vertex_groups}
bones=[groups[max(v.groups,key=lambda a:a.weight).group] if v.groups else '' for v in me.vertices]
regions={}
for f in me.polygons:
    n=bones[f.vertices[0]]
    if n in (hand,'Curl.R',up,fore,'Body','Pack'):
        regions.setdefault(n,[]).append(tuple(f.vertices))
def surface(n,points):
    idx=sorted({i for f in regions[n] for i in f})
    remap={ii:j for j,ii in enumerate(idx)}
    return BVHTree.FromPolygons([points[i] for i in idx],[[remap[i] for i in f] for f in regions[n]])
miss={}
for t,m in enumerate(seq):
    def tree(n):
        co=gripKey.data if n==hand else me.vertices
        idx={i for f in regions[n] for i in f}
        return surface(n,{i:m[n]@co[i].co for i in idx})
    a,b,c=map(tree,(up,fore,hand))
    socket=bpy.data.objects['Armhole.R'].data
    root=BVHTree.FromPolygons([m['Body']@v.co for v in socket.vertices],[tuple(f.vertices) for f in socket.polygons])
    for n,h in [('elbow',a.overlap(b)),('wrist',b.overlap(c)),('shoulder',a.overlap(root) or a.overlap(tree('Body')))]:
        if not h:miss.setdefault(n,[]).append(t)
print('verify missing surface contact',miss,flush=True)
assert not miss

if not check:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'strike01'/(name+'.json'),out/(name+'.json'))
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

if not check:
    action('Slash')
    snap('Von_oben',28,0,73,(-3,-3,14),64,520,520)
    snap('Schwertarm',22,-6,9,seq[21][fore]@el,26,452,358)
    snap('Griff',24,-20,74,seq[23][fore]@el,26,452,358)

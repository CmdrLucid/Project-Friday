"""Blender 5.2 carry study, run on cuirass03/Nigel.blend. Distances in study units."""
import bpy,sys,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as V, Matrix as M, Euler
sc=bpy.context.scene
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/putdown01'
out.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
hero=max((o for o in sc.objects if o.type=='MESH' and o.parent==rig),key=lambda o:len(o.data.vertices))
parts=[o for o in sc.objects if o.parent==rig and o.type=='MESH']
sc.render.fps=60
sc.render.use_persistent_data=True
sc.frame_set(1)
assert rig.animation_data.action.name=='Stand'
bones=rig.pose.bones
idle={p.name:p.matrix@p.bone.matrix_local.inverted() for p in bones}
for a in bpy.data.actions:a.use_fake_user=True
rig.animation_data_clear()
T=M.Translation
def rx(a):return M.Rotation(radians(a),4,'X')
def rz(a):return M.Rotation(radians(a),4,'Z')
def ry(a):return M.Rotation(radians(a),4,'Y')
def rotate(p,r):return T(p)@r@T(-V(p))
def joint(n):return rig.data.bones[n].head_local.copy()
def align(start,end,p,q):
    r=(end-start).rotation_difference(q-p).to_matrix().to_4x4()
    return T(p)@r@T(-start)
def blend(a,b,t):return a.lerp(b,min(1,max(0,t)))
def smooth(a,b,t):
    t=min(1.,max(0.,(t-a)/(b-a)))
    return t*t*(3-2*t)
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
sides=[(1,'.L'),(-1,'.R')]
soles={side:[v.co.copy()-joint('Boot'+side) for v in hero.data.vertices if v.co.z<.93 and v.co.x*s>0] for s,side in sides}
palms={};pivots={}
for s,side in sides:
    basis=M.Diagonal((.985,.985,.985,1.))@T((s*4.19,-.41+.23*s,19.66))@Euler((.045 if s==1 else -.09,-.149 if s==1 else .05,.036)).to_matrix().to_4x4()@M.Diagonal((.858,.899,1.076,1.))@T((-4.4*s,0,-18))
    # Use the measured elbow centre for both bones. The upper forearm tucks inside the sleeve.
    pivots[side]=basis@V((s*4.74,-.035,15.10))
    inv=basis.inverted()
    fore=hero.vertex_groups['Forearm'+side].index
    for v in hero.data.vertices:
        if not any(w.group==fore for w in v.groups):continue
        p=inv@v.co
        if p.z<14.08:continue
        z=smooth(14.08,15.36,p.z)
        p.x=(p.x-4.74*s)*(1-.29*z)+4.74*s
        p.y*=1-.29*z
        p.z+=.48*z
        p.x-=s*.072*z
        pos=basis@p
        delta=pos-v.co
        for key in hero.data.shape_keys.key_blocks:key.data[v.index].co+=delta
        v.co=pos
    # A continuous fabric lining bridges the rolled hem, including the back of a bent elbow.
    rows=[]
    for z,rad,dy in [(14.71,1.22,-.06),(14.81,1.36,-.06),(15.02,1.445,-.06),(15.18,1.478,-.05),(15.47,1.53,-.035),(15.79,1.55,-.03),(16.16,1.49,-.02),(16.44,1.32,-.02)]:
        rows.append([basis@V((s*(4.75-.19*(z-14.9))+rad*cos(a),dy+(rad+.095)*sin(a),z)) for a in np.arange(32)*tau/32])
    fabric=bpy.data.meshes.new('Under sleeve'+side)
    fabric.from_pydata([p for row in rows for p in row],[],[(32*i+j,32*i+(j+1)%32,32*i+(j+1)%32+32,32*i+j+32) for i in range(len(rows)-1) for j in range(32)])
    fabric.materials.append(bpy.data.materials['charcoal'])
    for f in fabric.polygons:f.use_smooth=True
    sleeve=bpy.data.objects.new('Sleeve lining'+side,fabric)
    sc.collection.objects.link(sleeve)
    sleeve.parent=rig
    sleeve.vertex_groups.new(name='Upper arm'+side).add(list(range(len(fabric.vertices))),1.,'REPLACE')
    sleeve.modifiers.new('Travel rig','ARMATURE').object=rig
    parts.append(sleeve)
    # Shoulder socket underneath the folded sleeve. Follows the torso when the arm swings overhead.
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14)
    socket=bpy.context.object
    socket.name='Armhole'+side
    socket.data.transform(T((2.96*s,-.38+.16*s,19.46))@M.Diagonal((1.05,1.19,1.63,1)))
    socket.data.materials.append(bpy.data.materials['pine'])
    for f in socket.data.polygons:f.use_smooth=True
    socket.parent=rig
    socket.vertex_groups.new(name='Body').add(list(range(len(socket.data.vertices))),1.,'REPLACE')
    socket.modifiers.new('Travel rig','ARMATURE').object=rig
    parts.append(socket)
    palm=basis@V((s*5.34,-1.47,9.57))
    ori=basis.to_quaternion().to_matrix().to_4x4()@rz(-s*degrees(.28))
    palms[side]=T(palm)@ori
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
def solve(a,b,c,base,tip,pole):
    diff=tip-base
    dist=diff.length
    v=diff.normalized()
    pole=(pole-v*pole.dot(v)).normalized()
    l1,l2=(a-b).length,(c-b).length
    proj=(l1*l1-l2*l2+dist*dist)/(2*dist)
    mid=base+v*proj+pole*sqrt(max(.045,l1*l1-proj*proj))
    return mid,dist/(l1+l2)
headverts=[]
index={g.index:g.name for g in hero.vertex_groups}
for v in hero.data.vertices:
    if v.co.z>20 and any(index[g.group] in ('Head','Fringe','Nape') for g in v.groups):
        headverts.append(tuple(v.co)+(1,))
headverts=np.array(headverts).T[:,::4]
reach={}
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
def pose(mode,t):
    down=mode=='PutDown'
    pickUp=mode=='PickUp';toss=mode=='Throw';walking=mode=='CarryWalk'
    active=smooth(2,31,t) if pickUp else 1-smooth(29,66,t) if toss else 1
    if down:active=1-smooth(83,113,t)
    if active==0 and (t==0 or t>=81):
        return idle.copy(),V((0,-9.92,0)),0,0
    dz,dy,lean,gaze,lift,reachF,by,bz,tilt,angle,pole,scase=sample(t,lower) if down else sample(t,pick) if pickUp else sample(t,throw) if toss else hold
    phase=t*tau/66 if walking else 0
    w=sin(phase);q=sin(phase*2)
    sway=.58*w
    rise=.25*w*w-.13*q
    dz+=rise
    bz+=rise+.054*sin(phase*2)
    if mode=='Carry':
        breath=.135*sin(t*tau/60)**2
        lift+=breath;bz+=breath
    shift=T((sway,dy,dz))
    pelvis=shift@rotate((0,0,13),rz(4*w))
    chest=shift@rotate((0,0,13.55),rz(-3*w)@ry(-2*w)@rx(lean))
    head=chest@rotate(joint('Head'),rx(gaze-lean)@ry(1.7*w))
    high=smooth(12,27,bz)
    head=T((0,.11,-.72*high))@head
    pack=chest@rotate(joint('Pack'),rx(-lean*.15+1.6*q))
    sword=pelvis@rotate((3.45,1.1,14.4),rx(scase*.82)@rz(-2*w))@idle['Sword']
    m={'Hips':pelvis,'Body':chest,'Head':head,'Pack':pack,'Sword':sword,'Blade':sword,
       'Fringe':head@rotate(joint('Fringe'),rx(1.5*q)),'Nape':head@rotate(joint('Nape'),rx(-2*q))}
    # Check the swept cylinder against the actual head and hair on the way up.
    origin=V((.47*w,by,bz))
    if (pickUp and t>36) or (toss and t<=28) or not (toss or pickUp):
        x,y,z,_=np.asarray(rx(-tilt)@T(-origin)@head)@headverts
        mask=(z>-.26)&(z<9.72)&(abs(x)<5.22)
        if mask.any():
            need=max(np.sqrt(5.22**2-x[mask]**2)-y[mask])
            if need>0:
                if bz>29 and by>-6.7:origin.z+=max(0,max(z[mask])+.31)
                else:origin.y-=need
    if toss and t>28:high=1-smooth(28,42,t)
    for s,side in sides:
        h,k,a=[joint(n+side) for n in ('Thigh','Shin','Boot')]
        foot=idle['Boot'+side]
        target=foot@a
        stride=.0;toe=0;step=0
        if walking:
            u=t/66
            # One stride per foot, with a planted stance in world space.
            stride=12*(smooth(0,.5,u) if s<0 else smooth(.5,1,u))
            swing=sin(tau*u)**2 if (s<0)==(u<.5) else 0
            toe=12*swing*sin(tau*u*2)
            step=1.36*swing
            target.y+=12*u-stride
        if toss:
            step=smooth(5,15,t)*(1-smooth(45,60,t))
            if s<0:
                target.y-=3.65*step
                step=1.01*(sin(pi*(t-5)/10)**2 if 5<t<15 else sin(pi*(t-45)/15)**2 if 45<t<60 else 0)
            else:
                toe=18*smooth(14,32,t)*(1-smooth(38,57,t));step=0
                offset=V((0,-3.6,-2.6));target+=offset-rx(toe)@offset
        rot=rx(toe)@foot.to_quaternion().to_matrix().to_4x4()
        target.z=step-min((rot@v).z for v in soles[side])
        m['Boot'+side]=T(target)@rot@T(-a)
        hip=pelvis@h
        knee,ratio=solve(h,k,a,hip,target,V((s*(.28+max(0,-dz-1)*.067),-1,0)))
        m['Thigh'+side]=align(h,k,hip,knee)
        m['Shin'+side]=align(k,a,knee,target)
        sh,el,wrist0=[joint(n+side) for n in ('Upper arm','Forearm','Hand')]
        # Fit the ball of the shoulder, the sleeve opening and the glove, rather than the guide bones.
        sh+=V((-.24*s,0,1.28))
        el=pivots[side]
        wrist0+=V((-.13*s,0,.24))
        shoulder=chest@sh+V((s*(.05+.22*high),-reachF,lift*.32-.54*(1-high)))
        contact=origin+rx(tilt)@V((s*(5.34-1.01*high),1.34,2.76-3.62*smooth(1,24,bz)))
        approach=1-smooth(15,30,t) if pickUp else smooth(28,38,t) if toss else 0
        if down:approach=smooth(81,93,t)
        contact.x+=s*approach*1.72
        hand=T(contact)@rz(s*15)@rx(-angle)@ry(s*24*high)@palms[side].inverted()
        wrist=hand@wrist0
        # The free hands open outside the hoops before closing around the rim.
        free=V((s*6.38,-2.9,10.5))
        if pickUp and t<30:
            free=V((s*6.48,-6.8,10.75+dz*.48))
            wrist=free.lerp(wrist,smooth(10,30,t))
        if down and t>81:
            # Release to either side before retracting. No forward push.
            wrist=wrist.lerp(V((s*7.7,-5.75,7.88+2.35*smooth(90,105,t))),smooth(84,101,t))
        if toss and t>28:
            alpha=radians(angle)
            follow=shoulder+V((s*(1.9+1.6*approach),-8.5*sin(alpha),-8.5*cos(alpha)))
            wrist=wrist.lerp(follow,smooth(27,32,t))
        delta=wrist-shoulder
        limit=(el-sh).length+(wrist0-el).length
        # The shoulder girdle follows the reach. Keep the sleeve over the elbow and the cuff over the glove.
        extension=max(0,delta.length-limit*.985)
        shoulder+=delta.normalized()*extension
        elbow,ratio=solve(sh,el,wrist0,shoulder,wrist,V((s*pole,.48,-.64)))
        if active>.96:reach[(mode,t)]=max(extension,reach.get((mode,t),0))
        def track(a,b,c,d):
            turn=rx(-angle)
            swing=(turn@(b-a)).rotation_difference(d-c).to_matrix().to_4x4()
            return T(c)@swing@turn@T(-a)
        up=track(sh,el,shoulder,elbow)
        fore=track(el,wrist0,elbow,wrist)
        hand=T(wrist-hand@wrist0)@hand
        for n,b in [('Upper arm',up),('Forearm',fore),('Hand',hand)]:
            m[n+side]=b
        curl=8+8*approach
        m['Curl'+side]=hand@rotate(joint('Curl'+side),ry(s*curl))
    if active<1:
        for n,b in list(m.items()):
            # Interpolate at joints, keeping limbs attached through the transition.
            k=joint(n)
            m[n]=T((idle[n]@k).lerp(b@k,active))@idle[n].to_quaternion().slerp(b.to_quaternion(),active).to_matrix().to_4x4()@T(-k)
        m['Blade']=m['Sword']
        for s,side in sides:
            for n,p,offset in [('Forearm','Upper arm',pivots[side]-joint('Forearm'+side)),('Hand','Forearm',(-.13*s,0,.24)),('Curl','Hand',(0,0,0))]:
                pivot=joint(n+side)+V(offset)
                child=m[n+side]
                m[n+side]=T(m[p+side]@pivot-child@pivot)@child
    return m,origin,tilt,0
def keypose(m,f):
    for pb in bones:
        rest=pb.bone.matrix_local
        rel=m[pb.name]
        if pb.parent:rel=m[pb.parent.name].inverted()@rel
        local=rest.inverted()@rel@rest
        q=local.to_quaternion()
        if f>1:q.make_compatible(pb.rotation_quaternion)
        pb.rotation_quaternion=q
        pb.location=local.to_translation()
        for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=f)
def anim(name,count,fn):
    rig.animation_data_clear()
    for t in range(count+1):keypose(fn(t)[0],t+1)
    rig.animation_data.action.name=name
    rig.animation_data.action.use_fake_user=True
    sc.frame_set(1)
def add_cask():
    with bpy.data.libraries.load(str(out/'../../barrel_c/barrel_c.blend'),link=False) as (src,dst):
        dst.objects=src.objects[:]
    ob=next(o for o in dst.objects if o.type=='MESH')
    sc.collection.objects.link(ob)
    ob.scale=(.5,)*3
    return ob
def setbarrel(ob,p,a,travel=0):
    ob.location=p+V((0,-travel,0))
    ob.rotation_euler=(radians(a),0,0)
cam=sc.camera
def view(az,el,ctr,size,w,h):
    a,e=map(radians,(az,el))
    look=V(ctr)
    cam.location=look+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*110
    cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
def still(name):
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    tracks={}
    for name,count in [('PickUp',93),('Carry',60),('CarryWalk',66),('Throw',81),('PutDown',114)]:
        tracks[name]=[pose(name,t) for t in range(count+1)]
    for name,seq in tracks.items():
        anim(name,len(seq)-1,lambda t:seq[t])
        gap=max((m['Upper arm'+side]@pivots[side]-m['Forearm'+side]@pivots[side]).length for m,_,_,_ in seq for s,side in sides)
        print(name,'maximum elbow seam offset',gap,flush=True)
        assert gap<.0002
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    for o in [rig,*parts]:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
    # Blender preview. The original Cask study remains available in carry01.
    barrel=add_cask()
    seq=tracks['PutDown']
    act=bpy.data.actions['PutDown']
    rig.animation_data.action=act
    rig.animation_data.action_slot=act.slots[0]
    assert len(seq)==115
    for t,(m,p,a,_) in enumerate(seq):
        if t>=75:assert (p-seq[75][1]).length<.00001 and abs(a)<.00001
        if t<75:assert p.z>0
        if t<=81:
            for s,side in sides:
                assert (m['Hand'+side]@palms[side].translation-p).length<7
        setbarrel(barrel,p,a)
        for prop in ['location','rotation_euler']:barrel.keyframe_insert(data_path=prop,frame=t+1)
    for t,name in [(0,'Carry'),(32,'Lower'),(75,'On the floor'),(81,'Release'),(114,'Stand')]:
        sc.timeline_markers.new(name,frame=t+1)
    sc.frame_start=1;sc.frame_end=115;sc.frame_step=3
    view(55,13,(0,-3.65,19.65),55.9,500,442)
    sc.frame_set(1)
    sc.cycles.samples=2
    sc.render.filepath=str(out/'down_')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
    sc.render.use_overwrite=False
    bpy.ops.render.render(animation=True)

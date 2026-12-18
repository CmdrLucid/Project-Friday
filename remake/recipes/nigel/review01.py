"""Run on impact01/Nigel.blend. Keep held props in character space and add the forward fall and resting loop."""
import bpy,sys,json,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as V,Matrix as M,Euler
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/review01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
parts=[o for o in sc.objects if o.type=='MESH' and o.parent==rig]
hero=max(parts,key=lambda o:len(o.data.vertices))
for o in list(sc.objects):
    if o.type=='MESH' and o.parent==None and o.name.startswith('Hit fleck'):
        bpy.data.objects.remove(o,do_unlink=True)
ad=rig.animation_data
assert ad.action.name=='Impact study'
ad.action.use_fake_user=False
ad.action=bpy.data.actions['Stand']
ad.action_slot=ad.action.slots[0]
bpy.data.actions.remove(bpy.data.actions["Impact study"])
sc.frame_set(1)
base={b.name:b.matrix@b.bone.matrix_local.inverted() for b in rig.pose.bones}
ad.action.use_fake_user=True
rig.animation_data_clear()
T=M.Translation
def rx(a):return M.Rotation(radians(a),4,'X')
def ry(a):return M.Rotation(radians(a),4,'Y')
def rz(a):return M.Rotation(radians(a),4,'Z')
def rot(p,r):return T(p)@r@T(-V(p))
def joint(n):return rig.data.bones[n].head_local.copy()
def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)
def solve(a,b,c,p,q,pole):
    axis=(q-p).normalized()
    r=(q-p).length
    l=(b-a).length;h=(c-b).length
    k=(l*l-h*h+r*r)/(2*r)
    return p+axis*k+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,l*l-k*k)),r-l-h
def align(a,b,p,q,turn=M.Identity(4)):
    return T(p)@(turn@(b-a)).rotation_difference(q-p).to_matrix().to_4x4()@turn@T(-a)
def keys(mats,f):
    for pb in rig.pose.bones:
        rest=pb.bone.matrix_local
        rel=mats[pb.name]
        if pb.parent:rel=mats[pb.parent.name].inverted()@rel
        local=rest.inverted()@rel@rest
        q=local.to_quaternion()
        if f>1:q.make_compatible(pb.rotation_quaternion)
        pb.rotation_quaternion=q
        pb.location=local.to_translation()
        for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=f)
sides=[(1,'.L'),(-1,'.R')]
pivots={};palms={};feet={}
for s,side in sides:
    basis=M.Diagonal((.985,.985,.985,1.))@T((s*4.19,-.41+.23*s,19.66))@Euler((.045 if s==1 else -.09,-.149 if s==1 else .05,.036)).to_matrix().to_4x4()@M.Diagonal((.858,.899,1.076,1.))@T((-4.4*s,0,-18))
    pivots[side]=basis@V((s*4.74,-.035,15.10))
def newclip(name,poses):
    rig.animation_data_clear()
    for i,(m,expression) in enumerate(poses):
        keys(m,i+1)
        rig['Flinch']=float(expression)
        rig.keyframe_insert(data_path='["Flinch"]',frame=i+1)
        rig['Rest']=1. if name=='Sleep' else 0.
        rig.keyframe_insert(data_path='["Rest"]',frame=i+1)
    rig.animation_data.action.name=name
    rig.animation_data.action.use_fake_user=True
    sc.frame_set(1)
cam=sc.camera
def view(az,elev,look,size,w,h):
    a,e=map(radians,(az,elev))
    aim=V(look)
    cam.location=aim+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*158
    cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
def still(i,name):
    sc.frame_set(i+1)
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
sc.render.fps=60
sc.render.use_persistent_data=True
sc.cycles.samples=2

sc.frame_start=1;sc.frame_end=121;sc.frame_step=1
sc.timeline_markers.clear()
test='--check' in sys.argv
def curve(t,*keys):
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    slopes=[(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(keys,keys[1:])]
    ds=[0]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(slopes,slopes[1:])]+[0]
    for i,((x,y),(xx,yy)) in enumerate(zip(keys,keys[1:])):
        if t<=xx:
            d=xx-x
            u=(t-x)/d
            return y+(yy-y)*u*u*(3-2*u)+d*u*(1-u)*((1-u)*ds[i]-u*ds[i+1])
me=hero.data
verts={}
groups={g.index:g.name for g in hero.vertex_groups}
for v in me.vertices:
    if v.groups:
        n=groups[max(v.groups,key=lambda g:g.weight).group]
        verts.setdefault(n,[]).append((*v.co,1))
for n in list(verts):verts[n]=np.array(verts[n],dtype=np.float32).T
def low(n,m):
    return float((np.asarray(m[2],dtype=np.float32)@verts[n]).min())
def info(m):
    for n in verts:
        x,y,z,_=np.asarray(m[n])@verts[n]
        print('PROBE',n,'minmax',*np.round([x.min(),x.max(),y.min(),y.max(),z.min(),z.max()],2),'angles',*[round(degrees(f),1) for f in m[n].to_euler()],flush=True)


def read_action(name):
    rig.animation_data_create()
    action=bpy.data.actions[name]
    action.use_fake_user=True
    ad=rig.animation_data
    ad.action=action
    ad.action_slot=action.slots[0]
    seq=[]
    for f in range(1,int(action.frame_range[1])+1):
        sc.frame_set(f)
        seq.append(({b.name:b.matrix@b.bone.matrix_local.inverted() for b in rig.pose.bones},float(rig['Flinch'])))
    rig.animation_data_clear()
    return seq
hold=read_action('Carry')[0][0]
jump=read_action('CarryJump')
old=read_action('CarryWalk')
hit=read_action('Hit')
rest=read_action('Death')[-1][0]
for name in ['CarryWalk','Death']:
    bpy.data.actions.remove(bpy.data.actions[name])
# A single transform shared by the prop and both gloves, including landing.
anchor=V((0,-.36,31.46))
def barrel_matrix(m):
    return m['Hand.R']@hold['Hand.R'].inverted()@T(anchor)
def check_grip(seq):
    err=0.
    for m,_ in seq:
        expected=barrel_matrix(m)
        for side in ['.L','.R']:
            for n in ('Hand','Curl'):
                b=n+side
                diff=expected.inverted()@m[b]@hold[b].inverted()@T(anchor)
                err=max(err,diff.translation.length,diff.to_quaternion().angle if diff.to_quaternion().w>0 else 0.)
    print('TEST grip',len(seq),err,flush=True)
    assert err<.002
def move(m,v):return {n:T(v)@x for n,x in m.items()}
def anchored(p,dst,r):return T(dst)@r@T(-p)
def reach(n,m):return m[n]@joint(n)
def carrywalk(t):
    # Feet on a shared stride centre, staggered by half a cycle. Plant through double support.
    u=t/66
    a=tau*u
    weight=sin(a+.05)
    rise=.33*sin(a-.12)**2
    shift=T((.56*weight,0,-.36+rise))
    hips=shift@rot((0,.32,12.57),rz(-6*cos(a)))
    chest=shift@rot((0,0,13.07),rz(3.1*cos(a))@ry(-2.2*weight)@rx(1.7+.8*sin(2*a)))
    head=chest@rot(reach('Head',hold),rz(-2.2*cos(a))@ry(1.8*weight)@rx(-1.3))
    cask=T((.47*weight,-.06*cos(2*a),-.33+rise-.073*sin(2*a)))@rot(anchor,ry(-1.55*weight)@rx(.58*sin(2*a)))
    m={'Hips':hips@hold['Hips'],'Body':chest@hold['Body'],'Head':head@hold['Head'],
       'Pack':chest@rot(reach('Pack',hold),rx(2*sin(2*a)))@hold['Pack']}
    for n in ['Nape','Fringe']:m[n]=head@rot(reach(n,hold),rx(2.2*sin(2*a)))@hold[n]
    m['Sword']=m['Blade']=hips@rot((3.45,1.1,14.4),rx(4.6*sin(a-.56))@rz(-1.8*weight))@hold['Sword']
    for s,side in sides:
        thigh,shin,boot=[n+side for n in ('Thigh','Shin','Boot')]
        H,K,A=[joint(n) for n in (thigh,shin,boot)]
        h=m['Hips']@H
        v=(u+(.5 if s>0 else 0))%1
        q=min(1.,max(0.,(v-.025)/.45))
        swing=sin(pi*q)**2
        angle=16*swing*sin(tau*q+.54)
        r=rx(angle)@rz(-s*5)
        ankle=V((s*2.50,-.32*s+3+12*(v-smooth(q)),0))
        foot=T(ankle)@r@T(-A)
        ankle.z=1.38*swing-low(boot,foot)
        m[boot]=T(ankle)@r@T(-A)
        knee,ex=solve(H,K,A,h,ankle,V((s*.24,-1,0)))
        assert ex<-.09,(side,t,ex)
        m[thigh]=align(H,K,h,knee)
        m[shin]=align(K,A,knee,ankle)
        upper,fore,hand,curl=[n+side for n in ('Upper arm','Forearm','Hand','Curl')]
        sh=hold[upper]@(joint(upper)+V((-.24*s,0,1.28)))
        el=hold[upper]@pivots[side]
        wr=hold[fore]@(joint(hand)+V((-.13*s,0,.24)))
        p=chest@sh;dest=cask@wr
        pole=chest.to_3x3()@(el-(sh+wr)*.5)
        e,ex=solve(sh,el,wr,p,dest,pole)
        if ex>-.12:
            p+=(dest-p).normalized()*(ex+.12)
            e,_=solve(sh,el,wr,p,dest,pole)
        m[upper]=align(sh,el,p,e)@hold[upper]
        m[fore]=align(el,wr,e,dest)@hold[fore]
        for n in (hand,curl):m[n]=cask@hold[n]
    return m,0.
walk=[carrywalk(t) for t in range(67)]
def audit(seq,label):
    for s,side in sides:
        knee=np.array([reach('Shin'+side,m) for m,f in seq[:-1]])
        accel=np.linalg.norm(np.roll(knee,-1,0)+np.roll(knee,1,0)-2*knee,axis=1)
        ank=np.array([reach('Boot'+side,m) for m,f in seq[:-1]])
        bend=[degrees((reach('Thigh'+side,m)-reach('Shin'+side,m)).angle(reach('Shin'+side,m)-reach('Boot'+side,m))) for m,f in seq]
        print('TEST',label,side,'knee peak acceleration',round(accel.max(),3),'frame',accel.argmax()+1,'min flex',min(bend),'ankle y',ank[:,1].min(),ank[:,1].max(),flush=True)
audit(old,'old');audit(walk,'new')
check_grip(walk);check_grip(jump)


# Soften the closed brow and the downturned mouth in the resting pose only.
keysdata=me.shape_keys.key_blocks
sleepface=hero.shape_key_add(name='Resting face',from_mix=False)
sl=keysdata['Eyes shut']
sleepface.relative_key=sl
for v in me.vertices:sleepface.data[v.index].co=sl.data[v.index].co
faceparts={}
for f in me.polygons:
    mat=me.materials[f.material_index].name
    if mat in ('brow','lip'):
        for i in f.vertices:faceparts[i]=mat
for i,mat in faceparts.items():
    p=sl.data[i].co.copy()
    if mat=='brow':
        p.z+=.38-.24*(abs(p.x)-1.4)
        p.y-=.03
    else:
        p.z+=.20*(abs(p.x)**2)-.08
    sleepface.data[i].co=p
rig['Rest']=0.
driver=sleepface.driver_add('value').driver
var=driver.variables.new();var.name='rest';var.type='SINGLE_PROP'
var.targets[0].id=rig;var.targets[0].data_path='["Rest"]'
driver.expression='rest'
def sleep(t):
    m=rest.copy()
    breath=(1-cos(tau*t/216))*.5
    chest=rot(reach('Hips',rest),rx(1.42*breath))
    m['Body']=chest@rest['Body']
    for s,side in sides:
        b='Upper arm'+side
        m[b]=rot(rest[b]@pivots[side],rx(1.56*breath))@rest[b]
    return m,1.
asleep=[sleep(t) for t in range(217)]
def land(f,lo,hi,z):
    # The caller brackets a descending height function.
    for i in range(12):
        a=(lo+hi)*.5
        if f(a)>z:lo=a
        else:hi=a
    return (lo+hi)*.5
def die(t):
    if not t:return base.copy(),0.
    def k(*pairs):return curve(t,*pairs)
    start=smooth(t/5)
    down=smooth((t-5)/25)
    end=smooth((t-21)/12)
    gasp=k((0,0),(5,1),(14,.22),(21,0))
    lean=k((0,0),(4,-12),(8,-6),(15,30),(19,49),(25,72),(30,88),(34,83),(40,87),(48,87))
    tilt=k((0,0),(5,-7),(12,6),(18,28),(25,63),(31,85),(36,78),(42,82))
    headangle=k((0,0),(5,-29),(9,-14),(16,44),(23,68),(28,77),(32,85),(36,77),(43,81))
    hipz=k((0,13.07),(4,12.36),(8,12.04),(14,9.25),(18,6.57),(21,5.25),(27,3.98),(30,2.84),(34,3.26),(42,2.84))
    y=k((0,0),(5,.82),(10,.17),(17,-2.62),(22,-5.27),(30,-8.77),(36,-9.41),(42,-9.5))
    center=V((0,0,13.07))
    hip=V((.47*gasp,y,hipz))
    twist=k((0,0),(6,11),(13,-7),(20,2),(27,4),(33,-2),(42,0))
    lag=k((0,0),(5,-1),(10,.73),(20,.26),(26,-.53),(31,1),(35,-.34),(43,0))
    hips=anchored(center,hip,rx(tilt)@rz(twist*.4))
    body=anchored(center,hip,rx(lean)@rz(twist)@ry(-4*gasp))
    neck=reach('Head',base)
    turn=k((0,0),(5,11),(14,6),(21,22),(28,48),(31,59),(38,56),(44,57))
    head=anchored(neck,body@neck,rx(headangle)@rz(turn)@ry(-5*down))
    m={'Hips':hips@base['Hips'],'Body':body@base['Body'],'Head':head@base['Head'],
        'Pack':body@T((0,.24*lag,.32*lag))@rot(reach('Pack',base),rx(6*lag))@base['Pack']}
    for n in ('Fringe','Nape'):m[n]=head@rot(reach(n,base),rx(8*lag))@base[n]
    bottom=min(low(n,m[n]) for n in ('Head','Fringe','Nape'))
    dz=max(.045-bottom,smooth((t-27)/5)*(k((32,.04),(35,.48),(41,.04))-bottom))
    for n in ('Head','Fringe','Nape'):m[n]=T((0,0,dz))@m[n]
    hook=V((3.45,1.1,14.4))
    angle=k((0,0),(6,12),(12,21),(18,38),(25,48),(31,35),(35,41),(42,37))
    sword=anchored(hook,hips@hook+V((1.52*down,0,0)),rz(-14*down)@rx(angle))@base['Sword']
    m['Sword']=m['Blade']=T((0,0,max(0,.12-min(low(n,sword) for n in ('Sword','Blade')))))@sword
    for s,side in sides:
        thigh,shin,boot=[n+side for n in ('Thigh','Shin','Boot')]
        H,K,A=[joint(n) for n in (thigh,shin,boot)]
        h=hips@H
        # The knees hit first. Spread the feet behind the pelvis as it goes down.
        u=k((0,0),(5,-25+9*s),(11,-35+8*s),(15,-17+6*s),(18,32),(21,59),(26,74),(32,82),(41,83))
        v=k((0,0),(5,26-4*s),(11,45-7*s),(16,81),(21,116+4*s),(27,122),(35,97),(41,91))
        toe=k((0,0),(6,7),(11,27),(16,62),(21,118),(29,138),(35,124),(42,128))
        def leg(deg):return anchored(H,h,rx(deg)@ry(-s*6*down))
        def lower(m0,deg):
            s1=anchored(K,m0@K,rx(deg)@ry(-s*5*down))
            s2=anchored(A,s1@A,rx(toe)@rz(s*20*down))
            return s1,s2
        if t<19:
            r=rx(toe)@rz(s*3*start)
            shift=k((0,0),(6,.33+s*.25),(11,.9+s*.56),(15,1.6+s*.6))
            foot=T((0,shift,0))@rot(V((A.x,A.y-3.8,0)),r)
            foot=T((0,0,.012-low(boot,foot)))@foot
            knee,ex=solve(H,K,A,h,foot@A,V((s*.39,-1,0)))
            m[thigh]=align(H,K,h,knee)
            m[shin]=align(K,A,knee,foot@A)
            m[boot]=foot
        if t>=13:
            def kneeheight(a):return min(low(thigh,leg(a)),low(shin,lower(leg(a),v)[0]))
            target=k((15,.012),(18,.02),(24,2.12),(29,1.86),(35,.02),(38,.35),(43,.02))
            for _ in range(6):
                if t>=16:
                    contact=land(kneeheight,110,15,.092)
                    u=max(u,contact) if t<21 else contact
                thighM=leg(u)
                v=land(lambda a:low(boot,lower(thighM,a)[1]),155,25,target)
            if t<19:
                mix=smooth((t-13)/5)
                thighM=anchored(H,h,m[thigh].to_quaternion().slerp(thighM.to_quaternion(),mix).to_matrix().to_4x4())
                v=land(lambda a:low(boot,lower(thighM,a)[1]),155,5,target)
            m[thigh]=thighM
            m[shin],m[boot]=lower(thighM,v)
        upper,fore,hand,curl=[n+side for n in ('Upper arm','Forearm','Hand','Curl')]
        sh=base[upper]@(joint(upper)+V((-.24*s,0,1.28)))
        el=base[upper]@pivots[side]
        wr=base[fore]@(joint(hand)+V((-.13*s,0,.24)))
        swing=k((0,0),(5,12+11*s),(12,2+14*s),(19,14+9*s),(25,32+10*s),(30,43),(40,49))
        spread=k((0,0),(7,32-9*s),(15,22),(22,42+7*s),(30,51+8*s),(38,55+7*s))
        front=k((0,0),(6,-13+13*s),(12,-38),(20,-52),(25,-71),(30,-83),(35,-75),(41,-83))
        def arm(a):
            up=anchored(sh,body@sh,rx(a)@ry(-s*spread))
            return up
        def extend(up,b):
            fw=anchored(el,up@el,rx(b)@ry(s*(13+5*s)*end)@rz(-s*44*down))
            palm=anchored(wr,fw@wr,rx(b-8*end)@ry(s*15*end)@rz(-s*85*down))
            return {upper:up@base[upper],fore:fw@base[fore],hand:palm@base[hand],curl:palm@rot(reach(curl,base),ry(s*(8*gasp-8*end)))@base[curl]}
        if t>20:
            def elbowheight(a):return (arm(a)@el).z
            goal=land(elbowheight,135,-14,1.53)
            swing+=smooth((t-21)/9)*(goal-swing)
        up=arm(swing)
        def palmheight(b):
            z=extend(up,b)
            return min(low(n,z[n]) for n in (hand,curl))
        if t>=17:
            goal=land(palmheight,-130,0,.03)
            front=min(front,goal)+(goal-min(front,goal))*smooth((t-17)/8)
        armset=extend(up,front)
        m.update(armset)
    return m,smooth(t/2)
fall=[die(t) for t in range(61)]
# Ease the transfer from toe pivots to the folded legs with local quaternion interpolation.
for s,side in sides:
    n,k,b=['Thigh'+side,'Shin'+side,'Boot'+side]
    H,K,A=[joint(z) for z in (n,k,b)]
    original=[m.copy() for m,e in fall]
    for i in range(10,19):
        m=fall[i][0]
        avg=original[i][n].to_quaternion()
        for r,w in ((1,.54),(2,.31),(3,.13)):
            pair=original[i-r][n].to_quaternion().slerp(original[i+r][n].to_quaternion(),.5)
            avg=avg.slerp(pair,w*smooth((i-10)/3)*smooth((19-i)/2))
        m[n]=anchored(H,m['Hips']@H,avg.to_matrix().to_4x4())
        m[k]=anchored(K,m[n]@K,m[k].to_quaternion().to_matrix().to_4x4())
        m[b]=T(m[k]@A-m[b]@A)@m[b]
        p=m[n]@K
        def bottom(a):return low(b,rot(p,rx(-a))@m[b])
        correction=rot(p,rx(-land(bottom,-45,45,.014)))
        m[k]=correction@m[k];m[b]=correction@m[b]
for i,(m,e) in enumerate(fall[:47]):
    if i%3==0:
        print('TEST',i,'min',min((round(low(n,m[n]),2),n) for n in verts),'z',*[round(low(n,m[n]),1) for n in ('Head','Hips','Body','Thigh.L','Shin.L','Boot.L','Hand.L','Hand.R','Sword')],flush=True)

for n in ('Shin.R','Boot.R','Hand.R','Head','Forearm.L'):
    xyz=np.array([reach(n,m) for m,f in fall])
    speed=np.linalg.norm(np.diff(xyz,axis=0),axis=1)
    print('TEST speed',n,speed.argmax(),speed.max(),np.round(speed[11:22],2),flush=True)


# Droplets originate on the lip itself, then continue independently in front of the mouth.
def droplets():
    lip=[me.vertices[i].co for i,n in faceparts.items() if n=='lip']
    lipshut=[sl.data[i].co for i,n in faceparts.items() if n=='lip']
    lipcenter=sum(lip,V())/len(lip)
    shutcenter=sum(lipshut,V())/len(lipshut)
    water=bpy.data.materials.new('Spit droplets')
    water.use_nodes=True
    bs=water.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.69,.86,.92,1)
    bs.inputs['Roughness'].default_value=.21
    bs.inputs['Emission Color'].default_value=(.72,.84,.96,1)
    bs.inputs['Emission Strength'].default_value=.8
    for j,(birth,side,pace,vz,radius) in enumerate([(1,-.15,.66,.23,.145),(2,.06,.85,.11,.195),(2,-.18,.52,.33,.13),(3,.24,.68,.2,.11),(4,.13,.47,.02,.146),(4,-.23,.67,-.12,.096)]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1)
        o=bpy.context.object;o.name='Hit fleck';o.data.materials.append(water)
        o.visible_shadow=False
        m,blink=hit[birth]
        H=m['Head']
        u=max(0,min(1,(birth-1)/15))
        start=H@lipcenter.lerp(shutcenter,blink)+V((0,6.25*smooth(u),0))
        v=H.to_3x3()@V((side,-pace,vz))
        for t in range(19):
            elapsed=max(0,t-birth)
            a=elapsed/12
            o.location=start+v*(elapsed+.24)+V((0,0,-.041*elapsed**2))
            o.rotation_euler=(v+V((0,0,-.082*elapsed))).to_track_quat('Z','Y').to_euler()
            r=radius*(1-smooth((a-.34)/.66)) if t>=birth else 0
            o.scale=(r,r,r*(1.55-.45*min(a,1)))
            for prop in ['location','scale','rotation_euler']:o.keyframe_insert(data_path=prop,frame=t+1)
def barrelprop():
    with bpy.data.libraries.load(str(out/'../../barrel_c/barrel_c.blend'),link=False) as (src,dst):
        dst.objects=['Barrel']
    o=dst.objects[0];sc.collection.objects.link(o)
    o.name='Carried barrel';o.scale=(.5,)*3
    o.rotation_mode='QUATERNION'
    return o
def barcode(o,seq):
    o.animation_data_clear()
    for i,(m,e) in enumerate(seq):
        p=barrel_matrix(m)
        o.location=p.translation;o.rotation_quaternion=p.to_quaternion()
        for prop in ('location','rotation_quaternion'):o.keyframe_insert(data_path=prop,frame=i+1)

if test:
    newclip('Death',fall)
    view(45,30,(0,-7,14),48,448,406)
    for t in (15,23,31,44):still(t,'v%d'%t)
    view(84,4,(0,-10,6),44,492,224)
    still(46,'side2')
    droplets()
    newclip('Hit preview',[(move(m,(0,6.25*smooth((i-1)/15),0)),e) for i,(m,e) in enumerate(hit)])
    view(45,30,(0,1.2,24),23,424,424)
    for t in (4,8):still(t,'spit%d'%t)
    o=barrelprop()
    newclip('Jump preview',jump)
    barcode(o,jump)
    view(45,30,(0,0,31),35,416,404)
    still(40,'landing')

else:
    for label,seq in [('Sleep',asleep),('Death',fall),('CarryWalk',walk)]:
        newclip(label,seq)
    for label,seq in [('CarryWalk',walk),('CarryJump',jump)]:
        poses=[barrel_matrix(m) for m,e in seq]
        track={'fps':60,'coordinates':'Blender XYZ, Z up. Barrel base centre, character space. Apply the same world travel to the actor and prop.','keys':[{'position':list(p.translation),'rotation_wxyz':list(p.to_quaternion())} for p in poses]}
        (out/(label+'.json')).write_text(json.dumps(track,indent=1))
    # Each action has its own face state so switching out of Sleep resets both drivers.
    ad=rig.animation_data
    for name in ('Carry','CarryJump','ClimbDown','ClimbUp','Hit','Jump','PickUp','PutDown','Run','Slash','Stand','Throw','Walk'):
        ad.action=bpy.data.actions[name];ad.action_slot=ad.action.slots[0]
        for prop in (['Rest'] if name=='Hit' else ['Rest','Flinch']):
            rig[prop]=0.
            for f in tuple(ad.action.frame_range):
                rig.keyframe_insert(data_path='["'+prop+'"]',frame=int(f))
    ad.action=bpy.data.actions['CarryWalk'];ad.action_slot=ad.action.slots[0]
    # Export in the absence of all preview elements.
    sc.frame_start=1;sc.frame_end=217;sc.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    for o in [rig,*parts]:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
    droplets()
    o=barrelprop()
    bone=rig.data.bones['Hand.R']
    o.parent=rig;o.parent_type='BONE';o.parent_bone=bone.name
    o.matrix_parent_inverse=T((0,-bone.length,0))@bone.matrix_local.inverted()@hold['Hand.R'].inverted()@T(anchor)
    o.location=(0,0,0);o.rotation_quaternion=(1,0,0,0)
    # The barrel follows both clips, even if the actor is moved by the game or a camera test.
    for name,seq in [('CarryJump',jump),('CarryWalk',walk)]:
        ad=rig.animation_data
        ad.action=bpy.data.actions[name];ad.action_slot=ad.action.slots[0]
        err=0
        for i,(m,e) in enumerate(seq):
            sc.frame_set(i+1)
            err=max(err,(o.matrix_world.translation-barrel_matrix(m).translation).length)
        print('TEST barrel bone',name,err,flush=True)
        assert err<.0005
    # Blender-only visibility channels. Keep the GLB character independent of props.
    props=[ob for ob in sc.objects if ob.name.startswith('Hit fleck')]
    for ob in props:
        ob.parent=rig
        # The render camera can add recoil to the entire rig, including emitted particles.
        for i in range(19):
            sc.frame_set(i+1)
            ob.location.y-=6.25*smooth((i-1)/15)
            ob.keyframe_insert(data_path='location',index=1,frame=i+1)
    names=('Stand','Walk','Run','Jump','Slash','Carry','PickUp','Throw','PutDown','CarryWalk','CarryJump','ClimbUp','ClimbDown','Death','Hit','Sleep')
    for name in names:
        ad.action=bpy.data.actions[name];ad.action_slot=ad.action.slots[0]
        for prop,visible in [('LoadVisible',name in ('Carry','CarryWalk','CarryJump')),('DropletsVisible',name=='Hit')]:
            rig[prop]=float(visible)
            for f in tuple(ad.action.frame_range):
                rig.keyframe_insert(data_path='["'+prop+'"]',frame=int(f))
    for ob in [o,*props]:
        prop='LoadVisible' if ob==o else 'DropletsVisible'
        for attr in ('hide_render','hide_viewport'):
            drv=ob.driver_add(attr).driver
            var=drv.variables.new();var.name='visible';var.type='SINGLE_PROP'
            var.targets[0].id=rig;var.targets[0].data_path='["'+prop+'"]'
            drv.expression='visible < 0.5'
    for name in (*names,'CarryWalk'):
        ad.action=bpy.data.actions[name];ad.action_slot=ad.action.slots[0]
        sc.frame_set(5)
        assert o.hide_render==(name not in ('Carry','CarryWalk','CarryJump')),name
        assert props[0].hide_render==(name!='Hit'),name
        assert (sl.value>.9)==(name in ('Sleep','Hit','Death')),name
    print('TEST visibility and eyes verified on all actions',flush=True)
    sc.frame_set(1);sc.frame_end=66
    view(45,28,(0,0,20),52,450,552)
    sc.render.filepath=str(out/'Preview_')
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))

"""Hit reaction and fall from the supplied Nigel poses. Run on climb01/Nigel.blend."""
import bpy,sys,json,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as V,Matrix as M,Euler
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/impact01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
parts=[o for o in sc.objects if o.type=='MESH' and o.parent==rig]
hero=max(parts,key=lambda o:len(o.data.vertices))
for o in list(sc.objects):
    if o.type=='MESH' and o.parent==None and o.name.split('.')[0] in ('Oak rail','Strap','Rung','Peg'):
        bpy.data.objects.remove(o,do_unlink=True)
ad=rig.animation_data
assert ad.action.name=='Ladder study'
ad.action.use_fake_user=False
ad.action=bpy.data.actions['Stand']
ad.action_slot=ad.action.slots[0]
bpy.data.actions.remove(bpy.data.actions["Ladder study"])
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
        rig['Flinch']=expression
        rig.keyframe_insert(data_path='["Flinch"]',frame=i+1)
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

# Keep a closed eyelid on the cheek surface, drawing the eyes and slanted smile into a wince.
from mathutils.bvhtree import BVHTree
headSpace=M.Diagonal((.985,.985,.985,1.))@T((0,-.96,22))@Euler((-.039,-.068,-.046)).to_matrix().to_4x4()@M.Diagonal((.774,.789,.812,1.))@T((0,0,-20))
inv=headSpace.inverted()
names=[m.name for m in me.materials]
facets=[]; labels={}
headid=hero.vertex_groups['Head'].index
headids={v.index for v in me.vertices if any(g.group==headid for g in v.groups)}
for f in me.polygons:
    if f.vertices[0] not in headids:continue
    n=names[f.material_index]
    if n=='skin':facets.append(tuple(f.vertices))
    if n in ('rose','ivory','lash','iris','black','glint','brow','lip'):
        for i in f.vertices: labels[i]=n
skin=BVHTree.FromPolygons([inv@v.co for v in me.vertices],facets)
def surface(x,z):
    p=skin.ray_cast(V((x,-15,z)),V((0,1,0)))[0]
    return p.y if p else -4.5
lash={i:[] for i,n in labels.items() if n=='lash'}
for e in me.edges:
    a,b=e.vertices
    if a in lash and b in lash:lash[a].append(b);lash[b].append(a)
lid=set()
while lash:
    group=[next(iter(lash))]
    for i in group:
        if i in lash: group.extend(lash.pop(i))
    xs=[(inv@me.vertices[i].co).x for i in group]
    if max(xs)-min(xs)>1.7:lid.update(group)
close=hero.shape_key_add(name='Eyes shut',from_mix=False)
for i,n in labels.items():
    p=inv@me.vertices[i].co
    x,y,z=p
    if y>-2.4:continue
    if i in lid:
        u=(abs(x)-1.88)/1.23
        z0=23.63+.13*u+(.82 if x>0 else .76)*.91*sqrt(max(0,1-u*u))*(1-.27*abs(u))
        p.z=23.37+.30*u*u+.11*u+.82*(z-z0)
        p.y=surface(x,p.z)-.055+.64*(y-surface(x,z)+.07)
    elif n=='lip':
        u=(x-.08)/1.34
        p.z=21.53-.20*u*u+(z-(21.31+.25*u*u+.10*u))*.75
        p.y=surface(x,p.z)+y-surface(x,z)
    elif n=='brow':
        p.z-=.57-.14*(abs(x)-2)
        p.y=surface(x,p.z)+y-surface(x,z)
    elif n=='rose' and abs(x)>3.6:continue
    else:
        p.y+=.86
        if n!='rose':p.z=23.45+(z-23.6)*.18
    close.data[i].co=headSpace@p
rig['Flinch']=0.0
driver=close.driver_add('value').driver
var=driver.variables.new();var.name='wince';var.type='SINGLE_PROP'
var.targets[0].id=rig;var.targets[0].data_path='["Flinch"]'
driver.expression='wince'
print('PROBE eyelids',len(lid),flush=True)
def move(m,v):return {n:T(v)@x for n,x in m.items()}
def transform(n):return base[n]@joint(n)
def anchored(p,dst,rot):return T(dst)@rot@T(-p)
def pose(t,death):
    if t==0 or (not death and t>=39):return base.copy(),0.
    def k(*pairs):return curve(t,*pairs)
    def q(hit,fall):return curve(t,*(fall if death else hit))
    drop=smooth((t-4)/18) if death else 0
    rest=smooth((t-23)/14) if death else 0
    shock=k((0,0),(3,1),(8,.73),(17,.08),(22,0))
    eye=q([(0,0),(2,1),(16,1),(20,0)],[(0,0),(2,1)])
    lean=q([(0,0),(4,-27),(9,-14),(15,0),(20,21),(24,17),(33,-2),(39,0)],
           [(0,0),(4,-23),(9,-32),(15,-55),(20,-78),(23,-88),(26,-84),(32,-87),(39,-86)])
    pelvis=q([(0,0),(6,-9),(13,-5),(19,7),(30,0)],
             [(0,0),(5,-9),(11,-25),(17,-53),(22,-82),(26,-88),(34,-85)])
    gaze=q([(0,0),(2,-9),(6,-41),(11,-19),(17,22),(22,37),(31,-4),(39,0)],
           [(0,0),(5,-40),(10,-52),(16,-49),(21,-69),(24,-91),(28,-82),(34,-95),(43,-94)])
    z=q([(0,0),(2,-.48),(8,1.85),(14,.1),(19,-3.1),(24,-1.84),(32,-.12),(39,0)],
        [(0,0),(2,-.19),(9,2.65),(14,1.68),(18,-1.84),(23,-8.60),(26,-7.59),(31,-8.46),(38,-8.42)])
    y=q([(0,0),(4,.78),(11,.19),(18,1.08),(24,.47),(36,0)],
        [(0,0),(5,2.01),(13,6.3),(19,9.12),(24,11.1),(31,11.52),(42,11.56)])
    lag=k((0,0),(4,-1),(10,.62),(15,-.26),(21,.88),(24,-.7),(30,.23),(37,0))
    twist=q([(0,0),(5,-15),(12,-7),(19,11),(31,-2),(39,0)],[(0,0),(6,-14),(16,4),(24,-3),(36,-2)])
    pivot=V((0,0,13.07))
    hip=pivot+V((.47*shock,y,z))
    hips=anchored(pivot,hip,rx(pelvis)@rz(twist*.36))
    chest=anchored(pivot,hip,rx(lean)@rz(twist)@ry(-5*shock))
    head=anchored(transform('Head'),chest@transform('Head'),rx(gaze)@ry(-4*shock)@rz(twist*.55+24*rest))
    m={'Hips':hips@base['Hips'],'Body':chest@base['Body'],'Head':head@base['Head'],
       'Pack':chest@T((0,-.30*drop,.18*lag))@rot(transform('Pack'),rx(6*lag))@base['Pack']}
    for n,a in [('Nape',11),('Fringe',8)]:m[n]=head@rot(transform(n),rx(a*lag))@base[n]
    if death:
        # Keep the head clear of the ground, turning onto one cheek after the bounce.
        target=k((0,21.5),(19,5),(23,.84),(25,.016),(28,.57),(34,.012))
        blend=smooth((t-21)/2)
        dz=blend*(target-min(low(n,m[n]) for n in ('Head','Nape')))
        for n in ('Head','Fringe','Nape'):m[n]=T((0,0,dz))@m[n]
        if t>=19:
            m['Pack']=T((0,0,max(0.,.012-low('Pack',m['Pack']))))@m['Pack']
    # The sheath swings at the belt and settles along the left side.
    hook=V((3.45,1.1,14.4))
    swordAngle=q([(0,0),(5,15),(10,4),(18,14),(24,7),(32,0)],
                 [(0,0),(5,3),(10,-24),(15,-72),(21,-123),(26,-136),(35,-130)])
    def sword(a):
        return anchored(hook,hips@hook+V((1.65*drop,0,.1*drop)),rz(-4*shock+5*drop)@ry(-10*sin(pi*drop))@rx(a))@base['Sword']
    item=sword(swordAngle)
    if death:
        gap=min(low('Sword',item),low('Blade',item))
        if t>=19:
            wanted=k((19,gap),(23,.35),(26,.66),(31,.035),(34,.18),(38,.026))
            lo,hi=swordAngle-5,swordAngle+22
            for _ in range(13):
                mid=(lo+hi)/2
                item=sword(mid)
                if min(low(n,item) for n in ('Blade','Sword'))>wanted:lo=mid
                else:hi=mid
        item=T((0,0,max(0,.01-min(low(n,item) for n in ('Sword','Blade')))))@item
    m['Sword']=m['Blade']=item

    for s,side in sides:
        upper,fore,hand,curl=[n+side for n in ('Upper arm','Forearm','Hand','Curl')]
        sh=base[upper]@(joint(upper)+V((-.24*s,0,1.28)))
        el=base[upper]@pivots[side]
        wr=base[fore]@(joint(hand)+V((-.13*s,0,.24)))
        swing=q([(0,0),(5,22+26*s),(11,2+28*s),(18,-29+9*s),(23,-22),(32,5),(39,0)],
                [(0,0),(5,26+15*s),(12,4+12*s),(20,-44),(24,-70),(28,-62),(34,-70)])
        spread=q([(0,0),(5,47-16*s),(13,31-12*s),(21,19+7*s),(34,0)],
                 [(0,0),(5,45-14*s),(14,54-9*s),(24,38+7*s),(36,32+8*s)])
        bend=q([(0,0),(6,54+28*s),(12,30),(19,23-9*s),(28,5),(36,0)],
               [(0,0),(5,45+12*s),(12,28),(20,17),(25,8),(32,3),(39,0)])
        def arms(correction):
            armR=rx(swing-correction)@ry(-s*spread)
            upperM=anchored(sh,chest@sh,armR)
            foreR=rx(swing-bend-correction)@ry(-s*(spread*.58))@rz(s*(27*drop))
            foreM=anchored(el,upperM@el,foreR)
            handM=anchored(wr,foreM@wr,foreR@rx(7*shock-5*lag)@rz(s*13*drop))
            return {upper:upperM@base[upper],fore:foreM@base[fore],hand:handM@base[hand],curl:handM@rot(transform(curl),ry(s*(18*shock-9*drop)))@base[curl]}
        arm=arms(0)
        if death and t>=19:
            # Wrist and fingertips settle a few frames after the back.
            end=25 if s>0 else 27
            blend=smooth((t-19)/(end-19))
            gap=lambda a:min(low(n,a[n]) for n in (fore,hand,curl))
            target=gap(arm)*(1-blend)+blend*k((end,.02),(end+3,.44),(end+7,.018))
            l,r=-40,35
            for _ in range(13):
                mid=(l+r)/2
                arm=arms(mid)
                if gap(arm)>max(.02,target):r=mid
                else:l=mid
        m.update(arm)
        thigh,shin,boot=[n+side for n in ('Thigh','Shin','Boot')]
        H,K,A=[joint(n) for n in (thigh,shin,boot)]
        h=m['Hips']@H
        if death:
            # Feet trail the hips, the knees lead, the heels drop last.
            u=k((0,0),(5,-24-13*s),(10,-52-14*s),(16,-77-10*s),(22,-117+8*s),(26,-108-3*s),(33,-91-4*s),(40,-85-3*s))
            v=k((0,0),(5,19+6*s),(12,10+11*s),(18,-22+12*s),(24,-61+7*s),(28,-64+4*s),(34,-72),(41,-74))
            toe=k((0,0),(6,24),(12,22),(19,-14),(24,-76),(29,-57),(34,-72),(40,-69))
            thighM=anchored(H,h,rx(u)@ry(-s*(7*shock+5*drop)))
            shinM=anchored(K,thighM@K,rx(v))
            bootM=anchored(A,shinM@A,rx(toe)@rz(s*(14+6*s)*drop))
            # Rotate each leg around the hip toward its own heel contact.
            end=32 if s>0 else 29
            blend=smooth((t-22)/(end-22))
            gap=low(boot,bootM)
            target=max(.012,gap*(1-blend)+blend*k((end,.01),(end+3,.24),(end+6,.012)))
            if t<7:
                up=max(0,target-gap)
                bootM=T((0,0,up))@bootM
                ankle=bootM@A
                knee,_=solve(H,K,A,h,ankle,V((s*.44,-1,0)))
                mix=smooth(t/7)
                thighM=align(H,K,h,knee).lerp(thighM,mix)
                shinM=anchored(K,thighM@K,align(K,A,knee,ankle).to_quaternion().slerp(shinM.to_quaternion(),mix).to_matrix().to_4x4())
                bootM=T(shinM@A-ankle)@bootM
                bootM=T((0,0,max(0,.01-low(boot,bootM))))@bootM
            elif t>=22:
                l,r=-32,32
                for _ in range(13):
                    mid=(l+r)/2
                    correct=rot(h,rx(mid))
                    if low(boot,correct@bootM)>target:l=mid
                    else:r=mid
                thighM=correct@thighM;shinM=correct@shinM;bootM=correct@bootM
            m[thigh]=thighM;m[shin]=shinM;m[boot]=bootM
        else:
            toe=k((0,0),(5,13+7*s),(9,20+9*s),(16,0),(25,0),(39,0))
            up=k((0,0),(2,0),(8,4.4+2.42*s),(11,3.39+2.28*s),(16+s,0))
            reach=k((0,0),(5,-.1-s*1.35),(10,-2.14*s),(18,0))
            step=rot(A,rx(toe))
            m[boot]=T((0,reach,up-low(boot,step)))@step
            ankle=m[boot]@A
            knee,ex=solve(H,K,A,h,ankle,V((s*(.22+.21*shock),-1,0)))
            assert ex<.05,(t,side,ex)
            m[thigh]=align(H,K,h,knee)
            m[shin]=align(K,A,knee,ankle)
    return m,eye
hit=[pose(t,False) for t in range(40)]
fall=[pose(t,True) for t in range(61)]

if test:
    for t,(m,f) in enumerate(fall[:43]):
        if t%3==0 or min(low(n,m[n]) for n in verts)<-.02:
            print('PROBE Z',t,*[round(low(n,m[n]),1) for n in ('Head','Pack','Sword','Blade','Boot.L','Boot.R','Hand.L','Hand.R','Curl.L','Curl.R')],flush=True)
    newclip('Test',hit+fall)
    view(43,22,(0,0,16),42,390,430)
    for i in [7,11]:still(i,'hit%d'%i)
    view(53,34,(0,8,13),48,464,432)
    for i in [14,23,29,44]:still(i+40,'fall%d'%i)
    view(86,5,(0,9,6),42,510,232)
    still(84,'side')
    view(130,53,(0,22,6),19,412,412)
    still(84,'end')
else:
    for label,seq in [('Hit',hit),('Death',fall)]:
        print('PROBE',label,'floor min',min((low(n,m[n]),i,n) for i,(m,e) in enumerate(seq) for n in verts),flush=True)
        for i,(m,e) in enumerate(seq):
            for s,side in sides:
                assert (m['Upper arm'+side]@pivots[side]-m['Forearm'+side]@pivots[side]).length<.0002
        newclip(label,seq)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    for o in [rig,*parts]:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
    # Preview the knockback on the floor, then the death animation from its new position.
    def recoil(i):return 6.25*smooth((i-1)/15)
    demo=[(move(m,(0,recoil(i),0)),e) for i,(m,e) in enumerate(hit)]
    demo += [demo[-1]]*20
    demo += [(move(m,(0,6.25,0)),e) for m,e in fall]
    newclip('Impact study',demo)
    for t,title in [(0,'Hit'),(8,'Recoil'),(19,'Absorb'),(39,'Stand'),(60,'Death'),(83,'Pack down'),(85,'Head'),(92,'Heels'),(104,'Still')]:
        sc.timeline_markers.new(title,frame=t+1)
    def view_hit():view(-37,22,(0,3.2,16),42,420,480)
    def view_fall():view(53,34,(0,14.25,13),48,496,462)
    # White flecks beside the face on the source sheet. Preview only.
    spark=bpy.data.materials.new('Flecks')
    spark.use_nodes=True
    bs=spark.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(1,1,.95,1)
    bs.inputs['Emission Color'].default_value=(1,.94,.78,1)
    bs.inputs['Emission Strength'].default_value=2.1
    for j,(x,y,z,sz) in enumerate([(-4,-6,26,.22),(-1,-6,28,.32),(1,-6,25,.15),(-4,-5,28,.18),(-2,-6,25,.12)]):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1)
        o=bpy.context.object;o.name='Hit fleck';o.data.materials.append(spark)
        o.visible_shadow=False
        for t in range(16):
            u=max(0,min(1,(t-j%3)/11))
            o.location=V((x,y,z))+V((-2.5+j,-2.8,5.6-j*.68))*u
            r=sz*sqrt(sin(pi*u)) if 0<u<1 else 0
            o.scale=(r,r,1.31*r)
            for prop in ['location','scale']:o.keyframe_insert(data_path=prop,frame=t+1)
    sc.frame_step=2
    sc.frame_set(1)
    view_fall()
    sc.render.filepath=str(out/'study_')
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
    sc.render.use_overwrite=False
    def render_set():
        for start,end,prefix,viewfn in [(1,41,'hit_',view_hit),(61,107,'death_',view_fall)]:
            viewfn()
            sc.frame_start=start;sc.frame_end=end
            sc.render.filepath=str(out/prefix)
            bpy.ops.render.render(animation=True)
    render_set()

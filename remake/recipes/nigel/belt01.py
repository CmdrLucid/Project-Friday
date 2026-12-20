"""Fit the sword at the hip on fit01/Nigel.blend. Keep the drawn blade in the sword hand."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/belt01'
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
# Fit a full-width blade and sheath around the accepted grip.
# +X faces out, +Y runs down to the point, +Z follows the guard.
import bmesh
before=guard.copy()
oldaxis=axis.copy()
offset=rz(-2)@rx(9.2)@M.Rotation(-.12,4,axis)
guard+=V((.32,2.45,-1.30))
bladebasis=offset@bladebasis
axis=offset@axis;flat=offset@flat;edge=offset@edge
origin=guard-axis*2.08
case0=T(guard)@bladebasis
clipnames=('Stand','Walk','Run','Jump','Slash','Hit','Sleep','Death','ClimbUp','ClimbDown','Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown')
check='--check' in sys.argv
def fmt(v):return tuple(round(x,2) for x in v)

# Replace the thin old suspension with a belt tab on Hips and a pivoting leather sleeve on Sword.
anchor=V((4.01,-.43,14.28))
pin=V((0,2.46,0))
hook=case0@pin
ids=[i for i,n in enumerate(bones) if n=='Sword']
assert len(ids)==1376
frog=ids[-160:]
assert all(-1.1<(case0.inverted()@me.vertices[i].co).x<-.10 for i in frog)
# Reuse the five rings of the old hidden bridge as the axle under the wrap.
for j,i in enumerate(frog):
    a=j%32*2*pi/32
    p=case0@(pin+V((-.24-.20*(j//32),.39*cos(a),.39*sin(a))))
    if j//32>=3:
        # Keep the inside end stitched to the waist even when the sword is resting on the ground.
        p=anchor+V((-.44-.13*(j//32-3),.4*cos(a),.40*sin(a)))
        hero.vertex_groups['Sword'].remove([i])
        hero.vertex_groups['Hips'].add([i],1.,'REPLACE')
        bones[i]='Hips'
    for shape in me.shape_keys.key_blocks:shape.data[i].co=p
    me.vertices[i].co=p
me.update()
mats={m.name.split('.')[0]:m for m in me.materials}
def ringmesh(name,bone,fn):
    global vs,fs,ms
    vs=[];fs=[];ms=[]
    fn()
    data=bpy.data.meshes.new(name)
    data.from_pydata(vs,[],fs)
    matnames=list(dict.fromkeys(ms))
    for k in matnames:data.materials.append(mats[k])
    for f,k in zip(data.polygons,ms):
        f.use_smooth=True
        f.material_index=matnames.index(k)
    buf=bmesh.new();buf.from_mesh(data)
    bmesh.ops.recalc_face_normals(buf,faces=buf.faces[:])
    buf.to_mesh(data);buf.free();data.update()
    o=bpy.data.objects.new(name,data)
    sc.collection.objects.link(o)
    o.vertex_groups.new(name=bone).add(list(range(len(vs))),1.,'REPLACE')
    o.parent=rig
    o.modifiers.new('Follow '+bone,'ARMATURE').object=rig
    parts.append(o)
    return o
def loft(rows,mat,cap=True):
    k=len(vs);N=len(rows[0])
    for row in rows:vs.extend(row)
    for t in range(len(rows)-1):
        for j in range(N):
            a=k+t*N+j;b=k+t*N+(j+1)%N
            fs.append((a,b,b+N,a+N));ms.append(mat(t) if callable(mat) else mat)
    if cap:
        fs.extend([tuple(reversed(range(k,k+N))),tuple(range(len(vs)-N,len(vs)))])
        ms.extend([mat(0) if callable(mat) else mat]*2)
def power(x,q):return copysign(abs(x)**q,x)
angles=[i*pi/24 for i in range(48)]
def pt(x,y,z):return case0@V((x,y,z))
def tab():
    # Short section at the front visibly links the folded loop to the belt next to the buckle.
    path=[(1.59,-2.16),(1.98,-2.04),(2.21,-1.98),(2.47,-1.87),(2.72,-1.77),(2.97,-1.64),(3.25,-1.52),(3.44,-1.44),(3.57,-1.39)]
    def at(j,u,z):
        x,y=path[j]
        return V((x+.52*u,y-.85*u,14.27-.42*smooth((x-2.)/1.53)+z))
    loft([[at(j,.136*power(cos(a),.34),.566*power(sin(a),.34)) for a in angles] for j in range(len(path))],'leather')
    for s in (-1,1):
        loft([[at(j,.124+.03*cos(a),s*.46+.04*sin(a)) for a in angles[::3]] for j in range(len(path))],'oak')
    loft([[at(4,dx,.132*f*sin(a))+V((.112,.064,0))*f*cos(a) for a in angles] for dx,f in [(.11,.87),(.146,1),(.193,.88),(.207,.27)]],'brass')
    # The belt tab stays at the waist. The leather folds under the moving crosspiece.
    loft([[V((3.27+dx*power(cos(a),.48)-.19*(dy*sin(a))**2,-.43+dy*power(sin(a),.48),z+.083*dy*sin(a))) for a in angles]
          for z,dx,dy in [(13.57,.22,1.08),(13.65,.42,1.32),(13.72,.44,1.39),(15.14,.44,1.39),(15.22,.42,1.32),(15.30,.22,1.08)]],
         lambda t:'leather' if t==2 else 'cord')
def crosspiece():
    # The folded strap goes around both edges of the sheath before returning to the keeper.
    path=[(-.83,-1.03),(-.58,-1.29),(-.36,-1.42),(-.12,-1.486),(.14,-1.49),(.35,-1.46),(.48,-1.38),(.54,-1.28),(.566,-1.08),(.575,-.71),(.60,-.32),(.61,0),(.597,.38),(.557,.75),(.507,1.04),(.46,1.24),(.398,1.336),(.31,1.39),(.12,1.406),(-.13,1.409),(-.31,1.37),(-.45,1.28),(-.57,1.10),(-.79,.93)]
    def at(j,u,v):
        x,z=path[j];a,b=path[max(j-1,0)];c,d=path[min(j+1,len(path)-1)]
        h=hypot(d-b,c-a)
        return pt(x+u*(d-b)/h,pin.y+.66*z-v,z-u*(c-a)/h)
    loft([[at(j,.087*power(cos(a),.29),.539*power(sin(a),.29)) for a in angles] for j in range(len(path))],'leather')
    for s in (-1,1):
        loft([[at(j,.084+.026*cos(a),s*.445+.042*sin(a)) for a in angles[::3]] for j in range(len(path))],'oak')
        loft([[at(j,.085+.014*cos(a),s*.39+.016*sin(a)) for a in angles[::3]] for j in range(len(path))],'cord')
    for start,r,mat in [(.674,.223,'cord'),(.729,.166,'brass')]:
        loft([[pt(start+dx,pin.y+r*f*cos(a),r*f*sin(a)) for a in angles] for dx,f in [(0,.9),(.026,1),(.046,.91),(.067,.37)]],mat)
def sleeve():
    crosspiece()
    # Roll the edges of the leather around the actual superelliptical scabbard section.
    def band(y,d,w,a):return pt(d*power(cos(a),.64),y,w*power(sin(a),.64))
    loft([[band(y,d,w,a) for a in angles] for y,d,w in [(1.57,.394,1.235),(1.58,.50,1.34),(1.62,.555,1.394),(1.68,.56,1.40),(2.49,.56,1.40),(2.54,.55,1.388),(2.57,.497,1.33),(2.58,.394,1.23)]],
         lambda t:'oak' if t==3 else 'leather',False)
    for y in (1.69,2.46):
        loft([[band(y+t,d,w,a) for a in angles] for t,d,w in [(-.046,.552,1.39),(-.022,.573,1.415),(.022,.573,1.415),(.046,.552,1.39)]],'cord',False)
    for y in (1.80,2.35):
        for j in range(-5,6):
            z=j*.201
            loft([[pt(.56*(1-abs(q/1.4)**3.125)**.32+r*cos(a),y+r*sin(a),q) for a in angles[::6]] for q,r in [(z-.065,.009),(z-.048,.021),(z+.048,.021),(z+.065,.009)]],'Seam')
tabob=ringmesh('Belt keeper','Hips',tab)
sleeveob=ringmesh('Scabbard loop','Sword',sleeve)

def adjust_arm(m,name,i):
    t=i-1
    w={'Stand':1.,'Walk':.85,'Run':1.,'Jump':1.,'Hit':1.,'Death':1-smooth((t-8)/18),'PickUp':1-smooth((t-17)/12),'Throw':smooth((t-39)/16),'PutDown':smooth((t-86)/12)}.get(name,0.)
    if w<1e-6:return
    upper='Upper arm.L';fore='Forearm.L'
    sh=m[upper]@V((3.92,-.17,20.4))
    elbow=m[fore]@tr((4.4,0,18),(-.21,-.18,1.66),(.045,-.149,.036),(.858,.899,1.076))@V((4.74,-.035,15.10))
    back={'Stand':9,'Hit':8,'Jump':6,'Death':9,'PutDown':9,'PickUp':9,'Throw':9}.get(name,0)
    hips=m['Hips'].to_3x3().to_4x4()
    if name=='Run':w=1.15+.28*cos(t*tau/32-pi)
    spin=hips@rx(w*back)@ry(-w*12)@hips.inverted()
    a=T((.32*w,.22*w,0))@T(sh)@spin@T(-sh)
    b=T(a@elbow)@hips@ry(12*w)@hips.inverted()@spin@T(-elbow)
    m[upper]=a@m[upper]
    for n in ('Forearm.L','Hand.L','Curl.L'):m[n]=b@m[n]

groups=('Hand.L','Forearm.L','Upper arm.L','Thigh.L','Shin.L','Boot.L','Pack','Body','Sword','Blade')
cloud={}
for n in groups:
    cloud[n]=np.array([(*v.co,1.) for v in me.vertices if bones[v.index]==n],dtype=np.float32).T
def measure(case,m,name):
    ground=min((np.array(case@case0.inverted())[2]@cloud[n]).min() for n in ('Sword','Blade'))
    d={}
    for n in groups[:-2]:
        if not cloud[n].size:continue
        x,y,z=np.asarray(case.inverted()@m[n],dtype=np.float32)[:3]@cloud[n]
        r=(((abs(x)/.59)**3+(abs(z)/1.44)**3<1)&(y>1.55)&(y<2.6))|(((abs(x)/.43)**3+(abs(z)/1.25)**3<1)&(y>.49)&(y<13.7))
        if name!='Slash':
            r|=((abs(y-(.07*z*z-.04))<.37)&(abs(z)<2.86)&(abs(x)<.41))|((y<-.15)&(y>-4.4)&(x*x+z*z<.53**2))|((y+4.4)**2+x*x+z*z<.77**2)
        if r.any():d[n]=(int(r.sum()),round(float(y[r].mean()),2))
    return float(ground),d
def place(m,name,i):
    hips=m['Hips']
    item=m['Sword']@case0
    d=(hips.inverted()@item).to_3x3().col[1]
    slope=degrees(atan2(d.z,d.y))
    tilt=0.;roll=-13.;push=0.;back=0.
    t=i-1
    # Keep the accepted swinging cadence. Let the frog turn on the hip as the leg rises.
    if name in ('Stand','Jump','Hit','PickUp','Throw','PutDown','Death'):
        slope+=8*smooth((-slope-30)/14)
    if name in ('PickUp','PutDown','Throw'):
        bend={'PickUp':smooth((t-8)/11)*(1-smooth((t-54)/15)),'PutDown':smooth((t-26)/11)*(1-smooth((t-92)/16)),'Throw':smooth((t-25)/11)*(1-smooth((t-44)/17))}[name]
        deep={'PickUp':smooth((t-20)/11)*(1-smooth((t-42)/12)),'PutDown':smooth((t-42)/16)*(1-smooth((t-80)/13)),'Throw':0.}[name]
        tilt=-10*bend+27*deep
        roll-=17*deep
        push=.73*deep;back=.44*deep
        slope=slope*(1-deep)-17*deep
    if name=='Walk':tilt=-4;roll=-19;slope-=10.
    if name=='Run':
        forward=.5-.5*cos(t*tau/32)
        tilt=-1-14*forward;roll=-12;slope-=10.
    if name=='Jump':
        w=sin(pi*t/60)**2
        roll-=11*w;push=.25*w
    if name in ('ClimbUp','ClimbDown','CarryJump'):
        knee=smooth(((hips.inverted()@m['Shin.L']@joint('Shin.L')).z-8.5)/4)
        roll=-8+8*knee;tilt=-4*knee;back=2.08*knee
        slope=slope*(1-knee)-30*knee
    if name=='Sleep':tilt=-10;roll=-1;push=.60
    if name=='Death':
        f=smooth((i-12)/17)
        tilt=-9*f;roll=-13+13*f;push=.85*f;back=2.1*f
        slope-=6*f
    if name in ('Carry','CarryWalk','Slash'):roll=-6
    def mount(angle):return hips@T(anchor+V((push,back,0)))@rx(angle)@rz(tilt)@ry(roll)@T(-pin)
    case=mount(slope)
    if name in ('Sleep','Death','PickUp','PutDown','Jump'):
        def low(p):return min((np.asarray(p@case0.inverted())[2]@cloud[b]).min() for b in ('Sword','Blade'))
        for _ in range(20):
            if low(case)>.06:break
            slope+=.5 if low(mount(slope+.5))>low(case) else -.5
            case=mount(slope)
        case=T((0,0,max(0.,.065-low(case))))@case
    return case
def key(seq,name):
    action(name)
    last={}
    joints=['Sword']
    if name=='Slash':joints.append('Blade')
    if name in ('Stand','Walk','Run','Jump','Hit','Death','PickUp','Throw','PutDown'):joints.extend(['Upper arm.L','Forearm.L'])
    for i,m in enumerate(seq):
        for n in joints:
            pb=rig.pose.bones[n];rest=pb.bone.matrix_local
            local=rest.inverted()@m[pb.parent.name].inverted()@m[n]@rest
            q=local.to_quaternion()
            if i:q.make_compatible(last[n])
            last[n]=q.copy()
            pb.rotation_quaternion=q;pb.location=local.to_translation()
            for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=i+1)

for name in clipnames:
    end=action(name)
    seq=[];hits={};ground=99
    for i in range(1,end+1):
        m=pose(i)
        case=place(m,name,i)
        adjust_arm(m,name,i)
        if check and i%4==1:
            gap,touch=measure(case,m,name)
            for limb,(count,depth) in touch.items():hits[limb]=max(hits.get(limb,(0,0,0)),(count,i,depth))
            ground=min(ground,gap)
        m['Sword']=case@case0.inverted()
        if name!='Slash':m['Blade']=m['Sword']
        seq.append(m)
    if check:print('INFO',name,round(ground,2),hits,flush=True)
    key(seq,name)
    blade_error=0.
    for i,expected in enumerate(seq,1):
        m=pose(i)
        if name in ('Carry','CarryWalk','CarryJump','Slash'):
            for b in ('Hand.R','Hand.L'):
                assert np.max(np.abs(np.asarray(m[b])-np.asarray(expected[b])))<.001
        blade_error=max(blade_error,float(np.max(np.abs(np.asarray(m['Blade'])-np.asarray(expected['Blade'])))))
    print('INFO',name,'blade error',blade_error,flush=True)
    assert blade_error<.001
if not check:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'fit01'/(name+'.json'),out/(name+'.json'))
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
action('Stand')
snap('Stand',1,41,13,(0,0,16.3),39,538,644)
snap('Guertel',1,48,7,(1,0,14.4),20,565,448)
action('Carry')
snap('Schlaufe',1,59,7,(2,0,14.4),20,565,448)
for name,i,az,el,aim,size in [('Run',14,55,12,(1,0,15),35),('Death',45,70,29,(0,-6,4),40),('ClimbUp',69,65,16,(1,0,15),35)]:
    action(name)
    snap('check'+name,i,az,el,aim,size,400,420)

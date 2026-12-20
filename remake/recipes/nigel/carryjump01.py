"""Run in Blender 5.2 on putdown01/Nigel.blend. Existing actions are preserved."""
from math import *
from mathutils import Vector as V, Matrix as M, Euler
import bpy,sys,json
from pathlib import Path
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/carryjump01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
sc.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
parts=[o for o in sc.objects if o.parent==rig and o.type=='MESH']
hero=max(parts,key=lambda o:len(o.data.vertices))
barrel=next(o for o in sc.objects if o.type=='MESH' and o.parent==None and o.animation_data and o.animation_data.action and abs(o.scale.x-.5)<.001)
start=barrel.location.copy()
barrel.animation_data_clear()
assert abs(start.z-31.46)<.1,start
ad=rig.animation_data
ad.action.use_fake_user=True
ad.action=bpy.data.actions['Carry']
ad.action_slot=ad.action.slots[0]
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
def curve(t,*rows):
    if t<=rows[0][0]:return rows[0][1]
    if t>=rows[-1][0]:return rows[-1][1]
    u=next(i for i,row in enumerate(rows) if row[0]>t)
    a,b,c,d=[rows[min(len(rows)-1,max(0,j))] for j in [u-2,u-1,u,u+1]]
    h=c[0]-b[0];v=(t-b[0])/h
    m=h*(c[1]-a[1])/(c[0]-a[0]) if (c[1]-b[1])*(b[1]-a[1])>0 else 0
    n=h*(d[1]-b[1])/(d[0]-b[0]) if (d[1]-c[1])*(c[1]-b[1])>0 else 0
    return b[1]+(c[1]-b[1])*v*v*(3-2*v)+v*(1-v)*((1-v)*m-v*n)
sides=[(1,'.L'),(-1,'.R')]
pivots={}
for s,side in sides:
    basis=M.Diagonal((.985,.985,.985,1.))@T((s*4.19,-.41+.23*s,19.66))@Euler((.045 if s==1 else -.09,-.149 if s==1 else .05,.036)).to_matrix().to_4x4()@M.Diagonal((.858,.899,1.076,1.))@T((-4.4*s,0,-18))
    pivots[side]=basis@V((s*4.74,-.035,15.10))
soles={side:[base['Boot'+side]@v.co for v in hero.data.vertices if v.co.z<.93 and v.co.x*s>0] for s,side in sides}
def solve(a,b,c,p,q,pole):
    axis=(q-p).normalized()
    r=(q-p).length
    l=(b-a).length;h=(c-b).length
    k=(l*l-h*h+r*r)/(2*r)
    return p+axis*k+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,l*l-k*k)),r-l-h
def align(a,b,p,q):
    return T(p)@(b-a).rotation_difference(q-p).to_matrix().to_4x4()@T(-a)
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
# Linear key poses on ascent, reflected on descent. Frame 12 is the apex.
def flight_height(frame):
    t=min(frame,24-frame)
    for start,z,end,top in [(0,0,2,8),(2,8,5,17),(5,17,9,25),(9,25,12,28)]:
        if t<=end:
            return z+(top-z)*(t-start)/(end-start)
height=[flight_height(i) for i in range(25)]
track=[]
errors=[]
for t in range(61):
    def k(*pairs):return curve(t,*pairs)
    air=height[max(0,min(t-12,24))]
    bend=k((0,0),(4,.28),(8,1),(12,0),(36,0),(40,1.12),(48,.08),(52,0),(55,.048),(60,0))
    apex=k((0,0),(10,0),(16,.64),(23,1),(29,.82),(36,.03),(39,0))
    rise=k((0,0),(9,0),(12,.9),(19,-.26),(24,-.36),(32,.19),(36,.86),(40,0))
    shift=T((.22*apex,.88*bend-.24*apex,air-3.57*bend+rise))
    lean=k((0,0),(8,12),(12,1),(17,3),(24,7),(30,5),(36,1),(41,14),(50,-.9),(60,0))
    lag=k((0,0),(6,.27),(10,-.31),(13,-.34),(22,.12),(32,.26),(36,.28),(41,-.43),(47,.16),(54,-.055),(60,0))
    gaze=k((0,0),(8,5),(14,-6),(23,0),(32,9),(40,11),(50,-1),(60,0))
    hips=shift@rot((0,.32,12.6),rz(-5*apex)@ry(-2*apex))
    chest=shift@rot((0,.32,13.2),rx(lean)@rz(3*apex))
    neck=base['Head']@joint('Head')
    head=chest@rot(neck,rx(gaze-lean)@rz(-3*apex))
    # The barrel follows both palms as a rigid unit. Small delayed settling at impact.
    cask=T((0,.085*lean,lag*.76+.15*bend))@chest@rot(start,rx(-lean*.84+lag*3)@ry(1.7*apex))
    mats={'Hips':hips@base['Hips'],'Body':chest@base['Body'],'Head':head@base['Head'],
        'Fringe':head@rot(base['Fringe']@joint('Fringe'),rx(11*lag))@base['Fringe'],
        'Nape':head@rot(base['Nape']@joint('Nape'),rx(15*lag))@base['Nape'],
        'Pack':T((0,.1*bend,lag))@chest@rot(base['Pack']@joint('Pack'),rx(8*lag))@base['Pack']}
    mats['Blade']=mats['Sword']=hips@rot((3.45,1.1,14.4),rx(18*bend-9*apex+6*lag)@rz(-4*apex))@base['Sword']
    for s,side in sides:
        upper,fore,hand,fing=[n+side for n in ('Upper arm','Forearm','Hand','Curl')]
        sh=base[upper]@(joint(upper)+V((-.24*s,0,1.28)))
        el=base[upper]@pivots[side]
        wr=base[fore]@(joint(hand)+V((-.13*s,0,.24)))
        a=chest@sh;b=cask@wr
        pole=chest.to_3x3()@(el-(sh+wr)*.5)
        elbow,extra=solve(sh,el,wr,a,b,pole)
        if extra>-.06:
            a+=(b-a).normalized()*(extra+.06)
            elbow,_=solve(sh,el,wr,a,b,pole)
        mats[upper]=align(sh,el,a,elbow)@base[upper]
        mats[fore]=align(el,wr,elbow,b)@base[fore]
        mats[hand]=cask@base[hand];mats[fing]=cask@base[fing]
        errors.append((mats[upper]@pivots[side]-mats[fore]@pivots[side]).length)
        thigh,shin,boot=[n+side for n in ('Thigh','Shin','Boot')]
        H,K,A=[joint(n) for n in (thigh,shin,boot)]
        h=mats['Hips']@H
        toe=k((0,0),(9,0),(12,15),(17,29),(24,20),(31,17),(36,14),(38,0))
        up=k((0,0),(12,0),(17,2.4),(23,4.6),(29,2.43),(35,.32),(37,0)) if s>0 else k((0,0),(12,0),(18,.62),(23,.19),(31,.06),(36,0))
        reach=k((0,0),(12,0),(22,-1.7),(27,-1.4),(33,.24),(36,0)) if s>0 else k((0,0),(12,0),(21,1.1),(26,.4),(32,-.85),(36,0))
        heel=base[boot]@A
        pivot=V((heel.x,heel.y-3.55,0))
        step=rot(pivot,rx(toe)@rz(-5*s*apex))
        low=min((step@v).z for v in soles[side])
        step=T((s*.19*apex,reach,air+up-low))@step
        mats[boot]=step@base[boot]
        ankle=mats[boot]@A
        knee,ex=solve(H,K,A,h,ankle,V((s*(.28+.21*bend+.11*apex),-1,0)))
        if ex>.025:print('leg',t,side,ex,flush=True)
        mats[thigh]=align(H,K,h,knee)
        mats[shin]=align(K,A,knee,ankle)
    if t in (0,60):mats=base.copy();cask=M.Identity(4)
    track.append((mats,cask))
    keys(mats,t+1)
# Check fixed grip in object space and full motion bounds.
for m,c in track:
    for s,side in sides:
        for name in ('Hand','Curl'):
            n=name+side
            error=c.inverted()@m[n]@base[n].inverted()
            assert error.translation.length<.0002 and abs(error.to_quaternion().w)>.99999
print('Grip verified for all',len(track),'poses',flush=True)
print('Elbow error',max(errors),flush=True)
assert max(errors)<.00025
jump=rig.animation_data.action
jump.name='CarryJump'
jump.use_fake_user=True
sc.frame_start=1;sc.frame_end=61;sc.frame_step=2
sc.render.fps=60
sc.render.use_persistent_data=True
sc.cycles.samples=2
cam=sc.camera
def view(az,elev,look,size,w,h):
    a,e=map(radians,(az,elev))
    aim=V(look)
    cam.location=aim+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*158
    cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
centre=V((0,-7.5,31))
for lamp in (o for o in sc.objects if o.type=='LIGHT'):
    lamp.location=centre+2.55*(lamp.location-V((0,0,15.62)))
    lamp.rotation_euler=(centre-lamp.location).to_track_quat('-Z','Y').to_euler()
    lamp.data.energy*=2.55**2
    lamp.data.size*=2.55
if '--check' not in sys.argv:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    for o in [rig,*parts]:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
    (out/'CarryJump.json').write_text(json.dumps({'fps':60,'coordinates':'Blender XYZ, Z up. Barrel base centre. No horizontal travel.','keys':[{'position':list(c@start),'rotation_wxyz':list(c.to_quaternion())} for m,c in track]},indent=1))
# Only the preview travels one tile forward.
rig.animation_data_clear()
sc.timeline_markers.clear()
for t,(m,c) in enumerate(track):
    d=V((0,-16*max(0,min(1,(t-12)/24)),0))
    keys({n:T(d)@v for n,v in m.items()},t+1)
    barrel.location=d+c@start
    barrel.rotation_mode='QUATERNION'
    barrel.rotation_quaternion=c.to_quaternion()
    for prop in ('location','rotation_quaternion'):barrel.keyframe_insert(data_path=prop,frame=t+1)
rig.animation_data.action.name='Jump study'
for t,n in [(0,'Carry'),(12,'Take off'),(24,'Apex'),(36,'Touch down'),(40,'Absorb'),(60,'Carry')]:sc.timeline_markers.new(n,frame=t+1)
def mainview():view(49,20,(0,-6,32.7),85,456,604)
def still(t,name):
    sc.frame_set(t+1)
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
mainview()
if '--check' in sys.argv:
    for t in (8,24,40,0):still(t,'test%02d'%t)
    view(14,6,(0,-8,51),42,448,454)
    still(24,'front')
else:
    sc.frame_set(1)
    sc.render.filepath=str(out/'jump_')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
    sc.render.use_overwrite=False
    bpy.ops.render.render(animation=True)
    view(8,7,(0,-8,55),35,468,480)
    still(24,'Griff')

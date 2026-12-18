"""Standing jump for the approved Nigel study. Run this with run02/Nigel_Run.blend.
Z up, facing -Y. The preview carries the vertical displacement on the hips.
The game would supply that displacement itself. No horizontal root movement.
"""
import bpy
import sys
from pathlib import Path
from math import sin,cos,pi,sqrt,radians
from mathutils import Matrix as M,Vector as V
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/jump01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
mesh=next(o for o in sc.objects if o.type=='MESH' and o.parent==rig)
rig.animation_data.action.use_fake_user=True
rig.animation_data_clear()
for pb in rig.pose.bones:pb.matrix_basis=M.Identity(4)
sc.frame_start=1
sc.frame_end=61
sc.render.fps=60
sc.render.use_persistent_data=True
bpy.context.preferences.filepaths.save_version=0
T=M.Translation
def rx(a):return M.Rotation(a,4,'X')
def rz(a):return M.Rotation(a,4,'Z')
def ry(a):return M.Rotation(a,4,'Y')
def rotate(p,r):return T(p)@r@T(-V(p))
def joint(name):return rig.data.bones[name].head_local.copy()
def align(start,end,p,q):
    r=(end-start).rotation_difference(q-p).to_matrix().to_4x4()
    return T(p)@r@T(-start)
# Shape-preserving Hermite interpolation with zero velocity at local extrema.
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
sides=[(1,'.L'),(-1,'.R')]
soles={side:[v.co.copy()-joint('Boot'+side) for v in mesh.data.vertices if v.co.z<.93 and v.co.x*s>0] for s,side in sides}
# Smooth the equal-height jump around the apex. Height in game units.
# Linear key poses on ascent, reflected on descent. Frame 12 is the apex.
def flight_height(frame):
    t=min(frame,24-frame)
    for start,z,end,top in [(0,0,2,8),(2,8,5,17),(5,17,9,25),(9,25,12,28)]:
        if t<=end:
            return z+(top-z)*(t-start)/(end-start)
heights=[flight_height(i) for i in range(25)]
def pose(t):
    def k(*pairs):return curve(t,pairs)
    air=heights[max(0,min(24,t-12))]
    force=k((0,0),(3,.23),(8,1),(12,0),(35,0),(40,1.12),(48,.03),(52,0),(55,.059),(60,0))
    openpose=k((0,0),(8,0),(12,.28),(17,.86),(23,1),(29,.89),(34,.48),(38,.04),(44,0))
    twist=k((0,0),(7,-.067),(14,.135),(22,.15),(30,.08),(38,-.068),(46,.024),(58,0))
    rise=k((0,0),(7,0),(10,.042),(12,.7),(15,.31),(23,-.52),(29,-.47),(34,.38),(36,.75),(40,0),(60,0))
    # Countermovement, extension, tuck and absorption. The pack and hair lag behind.
    shift=T((.28*openpose,1.15*force-.14*openpose,air-3.54*force+rise))
    lean=k((0,0),(8,.41),(13,-.04),(18,.114),(26,.265),(32,.146),(36,.015),(41,.46),(49,-.034),(55,.03),(60,0))
    hips=shift@rotate((0,0,13.07),rz(-twist*.82)@ry(-.056*openpose)@rx(lean*.22))
    chest=shift@rotate((0,0,13.7),rz(twist)@ry(.095*openpose)@rx(lean))
    gaze=k((0,0),(7,.058),(14,-.138),(21,-.019),(30,.184),(37,.092),(42,.175),(50,-.024),(60,0))
    head=chest@rotate(joint('Head'),rz(-.79*twist)@ry(-.08*openpose)@rx(gaze-lean))
    follow=k((0,0),(6,.31),(10,-.23),(14,-.52),(20,.07),(30,.38),(36,.48),(41,-.49),(47,.21),(53,-.075),(60,0))
    hair=k((0,0),(6,.09),(13,-.14),(18,-.045),(27,.078),(35,.17),(40,-.153),(47,.072),(54,-.024),(60,0))
    mats={'Hips':hips,'Body':chest,'Head':head,
          'Fringe':head@rotate(joint('Fringe'),rx(hair*.64)@ry(.018*openpose)),
          'Nape':head@rotate(joint('Nape'),rx(hair*1.16)@ry(-.06*openpose)),
          'Pack':T((0,.14*force,follow))@chest@rotate(joint('Pack'),rx(.19*follow)@rz(-.21*twist)),
          'Sword':hips@rotate(joint('Sword'),rx(-.32*openpose-.11*force+.19*follow)@rz(-.052*openpose))}
    for s,side in sides:
        H,K,A=[joint(name+side) for name in ('Thigh','Shin','Boot')]
        h=hips@H
        # The nearest knee lifts first. The other boot hangs lower on the descent.
        if s>0:
            toe=k((0,0),(9,0),(12,15),(16,31),(23,21),(29,16),(34,21),(37,5),(38,0))
            lift=k((0,0),(11,0),(15,1.15),(21,4.25),(24,4.64),(29,2.03),(35,.61),(37,0))
            reach=k((0,0),(12,.42),(15,-.44),(22,-1.3),(27,-1.12),(32,.66),(36,.16),(38,0))
        else:
            toe=k((0,0),(9,0),(12,14),(17,29),(23,22),(30,16),(36,13),(38,0))
            lift=k((0,0),(12,0),(18,.63),(22,.12),(29,.08),(34,.08),(36,0))
            reach=k((0,0),(12,.32),(18,.6),(23,.19),(31,-1.67),(36,.25),(38,0))
        footrot=rz(-.157*s*openpose)@ry(.074*s*openpose)@rx(radians(toe))
        floor=-min((footrot@p).z for p in soles[side])
        target=V((A.x+.22*s*openpose,A.y+reach,air+floor+lift))
        line=target-h
        distance=line.length
        line.normalize()
        bend=V((s*(.22+.16*force+.092*openpose),-1,0))
        bend=(bend-line*line.dot(bend)).normalized()
        l1,l2=(K-H).length,(A-K).length
        if distance>l1+l2+.02:print("leg limit",t,side,round(distance-l1-l2,3))
        projection=(l1*l1-l2*l2+distance*distance)/(2*distance)
        knee=h+line*projection+bend*sqrt(max(.00001,l1*l1-projection*projection))
        knee=K.lerp(knee,k((0,0),(4,1),(48,1),(60,0)))
        mats['Thigh'+side]=align(H,K,h,knee)
        mats['Shin'+side]=align(K,A,knee,target)
        mats['Boot'+side]=T(target)@footrot@T(-A)
        # One arm sweeps forward, both elbows open to the sides at the top.
        sh,el,w=[joint(name+side) for name in ('Upper arm','Forearm','Hand')]
        spread=k((0,0),(7,.24),(11,.43),(17,1.04),(23,1.15),(29,1.19),(35,.98),(40,.49),(48,.09),(54,.13),(60,0))
        sweep=k((0,0),(8,.51),(13,-.22),(19,-.29),(27,-.11),(36,.18),(41,-.28),(50,.094),(60,0))
        stagger=k((0,0),(6,.09),(14,.52),(24,.31),(31,.21),(39,.087),(48,-.04),(60,0))
        up=chest@rotate(sh,rz((.09 if s>0 else .29)*openpose)@rx(sweep+s*stagger)@ry(-s*(spread+(.08 if s>0 else .03)*openpose)))
        elbow=k((0,0),(7,-.24),(13,-.63),(20,-.61),(29,-.39),(36,-.23),(41,-.54),(48,-.16),(60,0))
        fore=up@rotate(el,ry(s*(.59*spread+.49*openpose))@rx(elbow-(.42 if s>0 else .30)*openpose))
        wrist=k((0,0),(8,-.19),(14,.184),(21,.06),(34,-.16),(42,.22),(49,-.12),(60,0))
        hand=fore@rotate(w,rx(wrist)@rz(.22*s*openpose))
        grip=k((0,0),(8,.39),(14,.65),(23,.58),(33,.24),(40,.13),(49,.21),(60,0))
        mats['Upper arm'+side]=up
        mats['Forearm'+side]=fore
        mats['Hand'+side]=hand
        mats['Curl'+side]=hand@rotate(joint('Curl'+side),ry(s*grip))
    return mats
for t in range(61):
    mats=pose(t)
    for pb in rig.pose.bones:
        rest=pb.bone.matrix_local
        relative=mats[pb.name]
        if pb.parent:relative=mats[pb.parent.name].inverted()@relative
        local=rest.inverted()@relative@rest
        q=local.to_quaternion()
        if t:q.make_compatible(pb.rotation_quaternion)
        pb.rotation_quaternion=q
        pb.location=local.to_translation()
        for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=t+1)
rig.animation_data.action.name='Jump'
rig.name='Nigel'
sc.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);mesh.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(out/'Nigel_Jump.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
look=V((0,0,29.3))
cam=sc.camera
for o in sc.objects:
    if o.type=='LIGHT':
        o.location=look+(o.location-V((0,0,15.62)))*2.65
        o.rotation_euler=(look-o.location).to_track_quat('-Z','Y').to_euler()
        o.data.energy*=2.65**2
        o.data.size*=2.65
def view(offset,scale,prefix):
    cam.location=look+V(offset)
    cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    cam.data.clip_end=1600
    sc.render.filepath=str(out/prefix)
view((60,-60,48.99),63,'jump_')
sc.render.resolution_x=384
sc.render.resolution_y=576
sc.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel_Jump.blend'))
if '--check' in sys.argv:
    sc.render.resolution_percentage=75
    for f in (9,14,19,25,32,37,41,53):
        sc.frame_set(f)
        sc.render.filepath=str(out/('check%02d.png'%f))
        bpy.ops.render.render(write_still=True)
elif '--build-only' not in sys.argv:
    bpy.ops.render.render(animation=True)
    view((82,0,9),67,'profile_')
    sc.frame_step=2
    bpy.ops.render.render(animation=True)

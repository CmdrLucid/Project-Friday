"""Original in-place run. Open walk01/Nigel_Walk.blend as input. Keep the approved walk untouched."""
import bpy
from math import sin,cos,tau,pi,radians,sqrt
from mathutils import Vector as V, Matrix as M
from pathlib import Path
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/run02'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
mesh=next(o for o in sc.objects if o.type=='MESH' and o.parent==rig)
# Keep the original duration when the project clock changes from 30 to 60 fps.
walk=rig.animation_data.action
walk.use_fake_user=True
for layer in walk.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for fc in bag.fcurves:
                for point in fc.keyframe_points:
                    point.co.x=1+2*(point.co.x-1)
                    point.handle_left.x=1+2*(point.handle_left.x-1)
                    point.handle_right.x=1+2*(point.handle_right.x-1)
                fc.update()
print('Walk duration:',tuple(walk.frame_range))
assert round(walk.frame_range[1]-walk.frame_range[0])==48
rig.animation_data_clear()
for pb in rig.pose.bones:pb.matrix_basis=M.Identity(4)
sc.frame_set(1)
sc.frame_start=1
sc.frame_end=32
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
# New joints for loose fists and the tips of the hair. Retain the walk's rest pose.
from mathutils import Euler
def smooth(lo,hi,z):
    t=min(1.,max(0.,(z-lo)/(hi-lo)))
    return t*t*(3-2*t)
sides=[(1,'.L'),(-1,'.R')]
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def extra(name,parent,origin,axis):
    b=rig.data.edit_bones.new(name);b.head=origin;b.tail=origin+axis;b.parent=rig.data.edit_bones[parent]
S=M.Diagonal((.985,.985,.985,1.))
def tr(pivot,delta,rot,scale):
    return S@T(V(pivot)+V(delta))@Euler(rot).to_matrix().to_4x4()@M.Diagonal((*scale,1.))@T(-V(pivot))
palms={}
for s,side in sides:
    basis=tr((s*4.4,0,18),(-.21*s,-.41+.23*s,1.66),(.045 if s==1 else -.09,-.149 if s==1 else .05,.036),(.858,.899,1.076))
    palms[side]=basis
    extra('Curl'+side,'Hand'+side,basis@V((s*5.59,-1.62,9.43)),V((0,0,-1.25)))
skull=tr((0,0,20),(0,-.96,2.0),(-.039,-.068,-.046),(.774,.789,.812))
extra('Fringe','Head',skull@V((0,-3.3,28.2)),V((0,-1,-1.5)))
extra('Nape','Head',skull@V((0,3.8,25.9)),V((0,0,-2)))
bpy.ops.object.mode_set(mode='OBJECT')
# Separate weighting only where the material and position belong to hair.
groups=mesh.vertex_groups
for name in ['Hips','Curl.L','Curl.R','Fringe','Nape']:
    if name not in groups: groups.new(name=name)
hair=set()
for face in mesh.data.polygons:
    if mesh.data.materials[face.material_index].name.split('.')[0] in ('hair','wheat','honey','ochre'):
        hair.update(face.vertices)
si=skull.inverted()
inv={side:palms[side].inverted() for s,side in sides}
table={g.index:g.name for g in groups}
for v in mesh.data.vertices:
    if len(v.groups)!=1:continue
    group=table[v.groups[0].group]
    if group=='Body':
        dst='Hips'
        w=1-smooth(13.45,17.35,v.co.z)
    elif group=='Head' and v.index in hair:
        p=si@v.co
        if p.y>1.3:
            dst='Nape';w=(1-smooth(21.4,26.4,p.z))*smooth(1.3,3.4,p.y)
        else:
            dst='Fringe';w=smooth(2.85,4.76,-p.y)*(1-smooth(24.4,28.1,p.z))
    elif group in ('Hand.L','Hand.R'):
        side=group[-2:];s=1 if side=='.L' else -1
        p=inv[side]@v.co
        # The thumb and nail stay on the side of the palm.
        lateral=(s*p.x-5.34)*cos(.28)-(p.y+1.47)*sin(.28)
        depth=(s*p.x-5.34)*sin(.28)+(p.y+1.47)*cos(.28)
        dst='Curl'+side
        w=(1-smooth(8.42,9.64,p.z))*smooth(-1.59,-1.23,depth+.19*lateral)
    else:continue
    if w>.0001:
        groups[group].add([v.index],1-w,'REPLACE')
        groups[dst].add([v.index],w,'REPLACE')
# Two footfalls in 32 frames. Ground speed is still 1.03 model units per 1/30s.
def spline(values,t):
    from math import floor
    j=floor(t);u=t-j
    a,b,c,d=(values[i%len(values)] for i in range(j-1,j+3))
    return b+.5*u*((c-a)+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))
travel=[-1.97,-.94,.09,1.12,2.15,3.01,3.98,5.51,6.54,6.29,4.92,2.43,-.13,-2.36,-3.58,-3.05]
pitch=[-3,0,0,0,1.5,11,30,51,67,75,72,61,44,21,1,-7]
clearance=[0,0,0,0,0,0,.24,1.19,2.31,3.02,3.16,3.08,3.13,2.95,2.16,1.01]
rise=[-.51,-1.49,-1.93,-1.57,-.85,-.13,.37,.31]
soles={side:[v.co.copy()-joint('Boot'+side) for v in mesh.data.vertices if v.co.z<.93 and v.co.x*s>0] for s,side in sides}
for frame in range(33):
    t=frame*.5
    a=tau*t/16
    lift=spline(rise,t)
    x=.52*sin(a+.79)
    shift=T((x,.122*sin(2*a-.05),lift))
    hip_yaw=-.179*cos(a+.61)
    hips=shift@rotate((0,0,13.07),rz(hip_yaw)@ry(.071*sin(a-.07)))
    # Absorb some of the impact in the waist. The shoulders reverse after the hips.
    yaw=.218*cos(a-.02)
    lean=.267+.06*sin(2*a-.39)
    bank=.076*sin(a+.85)
    chest=shift@rotate((0,0,13.9),rz(yaw)@ry(bank)@rx(lean))
    face=rotate(joint('Head'),rz(-yaw+.055*cos(a-.60))@ry(-bank+.03*sin(a-.62))@rx(-lean+.098+.046*sin(2*a-1.21)))
    head=T((-.19*sin(a+.71),.035*cos(2*a),-.19*lift))@chest@face
    pack=chest@rotate(joint('Pack'),rx(.064*cos(2*a-1.02))@ry(-.055*sin(a+.55))@rz(-.039*sin(a+.31)))
    mats={'Hips':hips,'Body':chest,'Head':head,
          'Fringe':head@rotate(joint('Fringe'),rx(.087*sin(2*a-1.4))@ry(.045*sin(a+.3))),
          'Nape':head@rotate(joint('Nape'),rx(.133*sin(2*a-2.1))@ry(.067*sin(a-.62))),
          'Pack':T((.085*cos(a),.125*cos(2*a+.21),.34*cos(2*a-.48)))@pack,
          'Sword':hips@rotate(joint('Sword'),rx(.245-.127*sin(a-.19)+.052*sin(2*a-.93))@rz(.107*cos(a+.37)))}
    for s,side in sides:
        u=(t+(8 if s<0 else 0))%16
        b=tau*u/16
        H,K,A=[joint(name+side) for name in ('Thigh','Shin','Boot')]
        h=hips@H
        in_air=smooth(5,9,u)*(1-smooth(12,16,u))
        footrot=rz(s*(-.26+.098*in_air))@ry(s*.089*in_air)@rx(radians(spline(pitch,u)))
        floor=-min((footrot@p).z for p in soles[side])
        target=V((s*(1.73+.61*in_air),spline(travel,u),floor+max(0,spline(clearance,u))))
        line=target-h
        distance=line.length
        line.normalize()
        bend=V(((.116+.066*sin(b+.79))*s,-1,0))
        bend=(bend-line*line.dot(bend)).normalized()
        l1,l2=(K-H).length,(A-K).length
        projection=(l1*l1-l2*l2+distance*distance)/(2*distance)
        k=h+line*projection+bend*sqrt(max(.001,l1*l1-projection*projection))
        if distance>l1+l2: print('Overreach',frame,side,round(distance-l1-l2,3))
        mats['Thigh'+side]=align(H,K,h,k)
        mats['Shin'+side]=align(K,A,k,target)
        mats['Boot'+side]=T(target)@footrot@T(-A)
        # Drive from the elbow. Hand passes near the centre line on the forward swing.
        sh,el,w=[joint(name+side) for name in ('Upper arm','Forearm','Hand')]
        swing=cos(b-.03)
        forward=(1-swing)*.5
        drive=.755*swing+.074*sin(2*b-.85)-.057
        up=chest@rotate(sh,rz(-.22*s*forward)@ry(-s*(.071+.065*sin(b-.24)))@rx(drive))
        fore=up@rotate(el,rz(-s*(.112+.169*forward))@rx(-1.016+.237*cos(b-.67)+.097*sin(2*b+.73)))
        hand=fore@rotate(w,rz(s*.125*cos(b-.72))@ry(s*.137*sin(b-.91))@rx(.055+.191*sin(b-.36)))
        mats['Upper arm'+side]=up
        mats['Forearm'+side]=fore
        mats['Hand'+side]=hand
        mats['Curl'+side]=hand@rotate(joint('Curl'+side),ry(s*(.68+.107*sin(b-.45))))
    for pb in rig.pose.bones:
        rest=pb.bone.matrix_local
        relative=mats[pb.name]
        if pb.parent:relative=mats[pb.parent.name].inverted()@relative
        local=rest.inverted()@relative@rest
        q=local.to_quaternion()
        if frame:q.make_compatible(pb.rotation_quaternion)
        pb.rotation_quaternion=q
        pb.location=local.to_translation()
        for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=frame+1)
rig.animation_data.action.name='Run'
rig.name='Nigel Run'
sc.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);mesh.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(out/'Nigel_Run.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
sc.render.filepath=str(out/'run_')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel_Run.blend'))
import sys
if '--export-only' not in sys.argv:
    bpy.ops.render.render(animation=True)
    look=V((0,-1.5,15.4))
    cam=sc.camera
    cam.location=look+V((60,0,6))
    cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(out/'side_')
    bpy.ops.render.render(animation=True)

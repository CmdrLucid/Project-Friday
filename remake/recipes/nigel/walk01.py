"""Nigel. First walk cycle from the eight supplied poses. Run against the approved trek3 blend."""
import bpy, math, sys
from pathlib import Path
from math import sin,cos,pi,tau,sqrt,acos,radians
from mathutils import Vector as V, Matrix as M
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/walk01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=1
sc.frame_end=24
sc.render.resolution_x=352
sc.render.resolution_y=416
sc.render.resolution_percentage=100
sc.camera.data.ortho_scale=39.8
sc.cycles.samples=4
sc.render.use_persistent_data=True
bpy.context.preferences.filepaths.save_version=0
T=M.Translation
def rx(a):return M.Rotation(a,4,'X')
def rz(a):return M.Rotation(a,4,'Z')
def ry(a):return M.Rotation(a,4,'Y')
def rotate(p,r):return T(p)@r@T(-V(p))
def smooth(a,b,z):
    t=max(0,min(1,(z-a)/(b-a)))
    return t*t*(3-2*t)
arm=bpy.data.armatures.new("Traveller")
rig=bpy.data.objects.new("Nigel • Walk",arm)
sc.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    item=arm.edit_bones.new(name);item.head=a;item.tail=b
    if parent:item.parent=arm.edit_bones[parent]
bone('Hips',(0,0,12.95),(0,0,14.4))
bone('Body',(0,0,14.4),(0,-.8,21.6),'Hips')
bone('Head',(0,-.8,21.6),(0,-1,29),'Body')
bone('Pack',(0,2,18),(0,2,15),'Body')
bone('Sword',(3.4,-1,14.4),(3.4,6,9.5),'Hips')
legs={}
arms={}
for s,side in [(1,'.L'),(-1,'.R')]:
    hip,knee,ankle=legs[side]=[V(p) for p in [(1.74*s,-.32*s,13.07),(2.65*s,-.97*s,7.53),(2.70*s,-1.015*s,2.7)]]
    bone('Thigh'+side,hip,knee,'Hips')
    bone('Shin'+side,knee,ankle,'Thigh'+side)
    bone('Boot'+side,ankle,ankle+V((.92*s,-3.6,-1.6)),'Shin'+side)
    sh,el,w=arms[side]=[V(p) for p in [(4.16*s,-.39+.22*s,19.12),(5.16*s,-.56+.31*s,15.10),(5.96*s,-1.70+.67*s,11.44)]]
    bone('Upper arm'+side,sh,el,'Body')
    bone('Forearm'+side,el,w,'Upper arm'+side)
    bone('Hand'+side,w,w+V((0,-.2,-2.62)),'Forearm'+side)
bpy.ops.object.mode_set(mode='OBJECT')
# Apply the approved detail modifiers once. Retain the rigid props and share the soft joints.
dg=bpy.context.evaluated_depsgraph_get()
src=[o for o in sc.objects if o.type=='MESH' and o.parent and o.parent.parent and o.parent.parent.name=='Nigel']
print('Binding',len(src),'pieces',flush=True)
assert len(src)>350
bpy.ops.object.select_all(action='DESELECT')
parts=[]
for o in src:
    group=o.parent.name
    ev=o.evaluated_get(dg)
    me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
    me.transform(o.matrix_world)
    parts.append((me,group))
for o in src:bpy.data.objects.remove(o,do_unlink=True)
for o in list(sc.objects):
    if o.type=='EMPTY':bpy.data.objects.remove(o,do_unlink=True)
for me,name in parts:
    piece=bpy.data.objects.new(name,me);sc.collection.objects.link(piece)
    piece.select_set(True)
    vg=piece.vertex_groups.new(name=name)
    vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    if name.startswith('Boot') or name.startswith('Thigh'):
        shin=piece.vertex_groups.new(name='Shin'+name[-2:])
        for v in me.vertices:
            z=v.co.z
            sw=smooth(2.42,4.27,z) if name.startswith('Boot') else 1-smooth(7.08,8.61,z)
            if sw>0:
                vg.add([v.index],1-sw,'REPLACE')
                shin.add([v.index],sw,'REPLACE')
bpy.context.view_layer.objects.active=piece
bpy.ops.object.join()
mesh=bpy.context.object
mesh.name='Traveller'
mesh.parent=rig
mod=mesh.modifiers.new('Travel rig','ARMATURE')
mod.object=rig
# Stride, boot lift and pitch at the eight reference phases. +Y is behind.
def key(t,v):
    t=t%8
    j=int(t);u=t-j
    a,b,c,d=[v[k%len(v)] for k in (j-1,j,j+1,j+2)]
    return b+.5*u*((c-a)+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))
def align(start,end,p,q):
    R=(end-start).rotation_difference(q-p).to_matrix().to_4x4()
    return T(p)@R@T(-start)
# Measure the actual sole for clearance while rocking onto the toe or heel.
soles={}
for s,side in [(1,'.L'),(-1,'.R')]:
    soles[side]=[v.co.copy()-legs[side][2] for v in mesh.data.vertices if v.co.z<.93 and v.co.x*s>0]
for frame in range(25):
    t=frame/3
    a=pi*t/4
    lift=key(t,[-.72,-.89,-.21,-.31])
    body_offset=V((-.49*sin(a),0,lift))
    pelvis=T(body_offset)@rz(.089*cos(a))
    upper=T(body_offset)@rotate((0,0,13.5),rz(-.115*cos(a))@ry(.03*sin(a))@rx(.055+.019*sin(2*a)))
    mats={'Hips':pelvis,'Body':upper,
          'Head':upper@rotate((0,-.85,21.5),rz(.085*cos(a))@ry(-.02*sin(a))@rx(-.06+.018*cos(2*a))),
          'Pack':upper@T((0,.026*sin(2*a),.104*sin(2*a-.52)))@rotate((0,2,18),rx(.032*sin(2*a))),
          'Sword':pelvis@rotate((3.45,-1,14.55),rx(.051*sin(a-.55))@rz(-.04*sin(a)))}
    for s,side in [(1,'.L'),(-1,'.R')]:
        u=(t+(4 if s<0 else 0))%8
        H,K,A=legs[side]
        h=pelvis@H
        angle=radians(key(u,[22,40,25,0,-12,0,0,3]))
        footrot=rz(-.179*s)@rx(angle)
        minz=min((footrot@p).z for p in soles[side])
        target=V((s*(1.85+.22*sin(pi*u/4)**2),-.36+key(u,[3.86,4.24,1.12,-2.26,-4.18,-2.11,-.04,2.03]),-minz+max(0,key(u,[0,.28,1.29,1.13,0,0,0,0]))))
        line=target-h
        distance=line.length
        line.normalize()
        bend=V((.14*s,-1,0))
        bend=(bend-line*line.dot(bend)).normalized()
        l1,l2=(K-H).length,(A-K).length
        projection=(l1*l1-l2*l2+distance*distance)/(2*distance)
        k=h+line*projection+bend*sqrt(max(.001,l1*l1-projection*projection))
        if distance>l1+l2: print('Overreach',frame,side,round(distance-l1-l2,3))
        mats['Thigh'+side]=align(H,K,h,k)
        mats['Shin'+side]=align(K,A,k,target)
        mats['Boot'+side]=T(target)@footrot@T(-A)
        sh,el,w=arms[side]
        swing=cos(pi*u/4-.26)
        up=upper@rotate(sh,ry(-s*.052)@rx(-.547*swing+.07))
        fore=up@rotate(el,rx(-.21-.15*swing))
        mats['Upper arm'+side]=up
        mats['Forearm'+side]=fore
        mats['Hand'+side]=fore@rotate(w,rx(.052*sin(a)*s))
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
rig.animation_data.action.name='Walk'
sc.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);mesh.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=str(out/'Nigel_Walk.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
sc.render.filepath=str(out/'step_')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel_Walk.blend'))
bpy.ops.render.render(animation=True)

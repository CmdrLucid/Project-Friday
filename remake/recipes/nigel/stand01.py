"""Blender 5.2, input jump01/Nigel_Jump.blend. Keep the existing bind pose and movement clips."""
import bpy
from pathlib import Path
from math import sin,cos,radians
from mathutils import Vector as V, Matrix as M
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/stand01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
mesh=next(o for o in sc.objects if o.type=='MESH' and o.parent==rig)
bones=rig.pose.bones
jump=rig.animation_data.action
assert jump.name=='Jump'
jump.use_fake_user=True
bpy.context.preferences.filepaths.save_version=0
sc.render.use_persistent_data=True
sc.render.resolution_x=456
sc.render.resolution_y=620
sc.render.resolution_percentage=100
sc.cycles.samples=10
cam=sc.camera
look=V((0,0,15.62))
for o in sc.objects:
    if o.type=='LIGHT':
        o.location=look+(o.location-V((0,0,29.3)))/2.65
        o.rotation_euler=(look-o.location).to_track_quat('-Z','Y').to_euler()
        o.data.energy/=2.65**2
        o.data.size/=2.65
def view(az,el):
    a,e=radians(az),radians(el)
    cam.location=look+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*110
    cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=37.6
def pictures(tag):
    sc.frame_set(1)
    for name,az,el in [('seite',90,3),('spiel',45,30),('portrait',28,8)]:
        view(az,el)
        sc.render.filepath=str(out/(name+'_'+tag+'.png'))
        bpy.ops.render.render(write_still=True)
pictures('vorher')
# Correct the chest from the waist. Keep the gaze almost level and arms relaxed.
def turn(p,angle):
    return M.Translation(p)@M.Rotation(radians(angle),4,'X')@M.Translation(-V(p))
def adjust(w):
    mods={'Body':turn((0,0,13.4),-4.8*w)}
    for name in ['Head','Upper arm.L','Upper arm.R']:
        point=bones[name].head.copy()
        if name=='Head':
            mods[name]=M.Translation((0,.21*w,.19*w))@turn(point,3.8*w)
        else:
            mods[name]=M.Translation((0,.19*w,-.19*w))@turn(point,3.2*w)
    for name,delta in mods.items():
        b=bones[name]
        ref=b.bone.matrix_local
        if b.parent: ref=b.parent.matrix@b.parent.bone.matrix_local.inverted()@ref
        basis=ref.inverted()@delta@ref@b.matrix_basis
        q=basis.to_quaternion()
        q.make_compatible(b.rotation_quaternion)
        b.rotation_quaternion=q
        b.location=basis.to_translation()
def key(b,f):
    for prop in ['location','rotation_quaternion']:
        b.keyframe_insert(data_path=prop,frame=f)
# Fade into the existing crouch. Only the return to standing changes after the landing.
for f in list(range(1,9))+list(range(44,62)):
    sc.frame_set(f)
    t=(9-f)/8 if f<9 else (f-43)/18
    adjust(t*t*(3-2*t))
    for name in ['Body','Head','Upper arm.L','Upper arm.R']:
        key(bones[name],f)
sc.frame_set(1)
pose={b.name:b.matrix_basis.copy() for b in bones}
rig.animation_data_clear()
for b in bones:
    b.matrix_basis=pose[b.name]
    for f in (1,61):key(b,f)
rig.animation_data.action.name='Stand'
sc.frame_set(1)
sc.frame_start=1
sc.frame_end=61
view(28,8)
sc.render.filepath=str(out/'stand_')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
pictures('neu')
# Static version shows the pose in viewers without animation support.
dg=bpy.context.evaluated_depsgraph_get()
fixed=bpy.data.meshes.new_from_object(mesh.evaluated_get(dg),depsgraph=dg)
obj=bpy.data.objects.new('Nigel Stand',fixed)
sc.collection.objects.link(obj)
obj.matrix_world=mesh.matrix_world.copy()
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
bpy.ops.export_scene.gltf(filepath=str(out/'Stand.glb'),export_format='GLB',use_selection=True,export_animations=False)

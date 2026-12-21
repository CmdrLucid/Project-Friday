"""Render the actual game exports, including a standing figure for scale."""
from pathlib import Path
from math import radians, tan, sin, cos
import os
import bpy
import sys
from mathutils import Vector as V

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
assets=Path(os.environ.get("LANDSTALKER_REMAKE_ASSETS",Path.home()/'.landstalker_remake/assets'))
variant=next((k for k in 'ABCDEFG' if '--'+k in sys.argv),'A')
long=variant=='B'
tower=variant=='G'
name='Massan_'+variant
out=assets/'massan_homes'
if variant!='A':
    out=out/variant
out.mkdir(parents=True,exist_ok=True)
sc.render.fps=60
level="far" if "--far" in sys.argv else "near"
bpy.ops.import_scene.gltf(filepath=str(assets/'game'/level/'massan_homes'/(name+'.glb')))
house=next(o for o in sc.objects if o.type=='MESH')
sc.render.engine="CYCLES"
sc.cycles.samples=3 if '--quick' in sys.argv else 6
sc.cycles.use_denoising=True
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
sc.world=bpy.data.worlds.new("Sky")
sc.world.color=(.32,.36,.44)
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.013))
mat=bpy.data.materials.new('floor')
mat.diffuse_color=(.51,.465,.355,1)
bpy.context.object.data.materials.append(mat)

def aim(o):
    o.rotation_euler=(look-o.location).to_track_quat('-Z','Y').to_euler()

look=V((0,0,31))
for pos,power,size,col in [((74,-128,174),425000,105,(1,.86,.67)),
                           ((145,67,115),165000,110,(.76,.86,1)),
                           ((-95,66,135),350000,83,(1,.83,.57))]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    o=bpy.context.object
    o.data.energy=power
    o.data.shape='DISK'
    o.data.size=size
    o.data.color=col
    aim(o)
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
cam.data.type='ORTHO'

def render(name,az,el,scale,focus,width,height):
    global look
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    look=V(focus)
    cam.data.ortho_scale=scale
    cam.location=look+V((sin(radians(az)),-cos(radians(az)),tan(radians(el))))*280
    aim(cam)
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def room_check():
    # The existing light models supply occlusion only. This preview does
    # not export them or modify any of the actor or building meshes.
    proxy_dir=Path(__file__).resolve().parents[2]/"landstalker/data/proxies"
    clay=bpy.data.materials.new("Adjacent houses")
    clay.diffuse_color=(.26,.24,.21,1)
    cx,cy,neighbours=(552,288,("f",)) if variant=="E" else (408,320,("d","g"))
    for letter in neighbours:
        verts,faces=[],[]
        for row in (proxy_dir/f"house_592_{letter}.obj").read_text().splitlines():
            if row.startswith('v '):
                x,y,z=map(float,row.split()[1:])
                verts.append((x-cx,cy-y,z-32))
            elif row.startswith('f '):
                faces.append([int(k)-1 for k in row.split()[1:]][::-1])
        part=bpy.data.meshes.new(letter)
        part.from_pydata(verts,[],faces)
        part.materials.append(clay)
        sc.collection.objects.link(bpy.data.objects.new(letter,part))
    # 176 by 152 within 592_room_c/full.png. C starts at (584,240), E at (760,296).
    for title,zs in (('Raumansicht',(2/3)**.5),('Raum_3D',1)):
        for obj in sc.objects:
            if obj.type=='MESH':
                obj.scale.z=zs
        render(title,45,30,176*.5**.5,(0,0,32*zs),704,608)


def settlement(rig):
    # Room 592 game coordinates, centred on reference pixel (640,390).
    # All placements, the neutral terrace and the actor are preview only.
    centres={'A':(328,472,0),'B':(584,520,0),'C':(408,320,32),'D':(408,384,32),
             'E':(552,288,32),'F':(552,360,32),'G':(408,256,32)}
    def local(x,y,z):
        return V((x-460,404-y,z))
    for obj in sc.objects:
        if obj.type=='LIGHT':
            obj.location*=2.6
            obj.data.energy*=6.6
            obj.data.size*=2.1
    # A neutral staging surface separates the two measured floor levels.
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.mesh.primitive_cube_add(size=2,location=local(502,316,16))
    terrace=bpy.context.object
    terrace.scale=(139,104,16)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bevel=terrace.modifiers.new('Soft rim','BEVEL')
    bevel.width=4
    bevel.segments=4
    stone=bpy.data.materials.new('Terrace')
    stone.diffuse_color=(.42,.34,.23,1)
    terrace.data.materials.append(stone)
    group=[terrace,rig]
    for letter,location in centres.items():
        ob=house
        if letter!=variant:
            before=set(sc.objects)
            bpy.ops.import_scene.gltf(filepath=str(assets/'game'/level/'massan_homes'/('Massan_'+letter+'.glb')))
            ob=next(o for o in sc.objects if o not in before and o.type=='MESH')
        ob.location=local(*location)
        group.append(ob)
    rig.location=local(475,398,32)
    rig.rotation_euler.z=radians(55)
    render('Massan',45,30,452.548,(0,0,58),1344,1176)
    zs=(2/3)**.5
    for ob in group:
        ob.scale.z*=zs
        ob.location.z*=zs
    render('Massan_Raum',45,30,640*.5**.5,(0,0,58*zs),1280,1120)

if '--ridge' in sys.argv:
    render('First',53 if long else 38,24,64 if long else 52,(0,0,139 if tower else 75),720,410)
elif '--room' in sys.argv and variant=='B':
    # 592_room_c crop 540,456 through 752,628. The footprint centre is at 648,568.
    zs=(2/3)**.5
    house.scale.z=zs
    render('Raumansicht',45,30,212*.5**.5,(-1,-1,26*zs),848,688)
elif '--room' in sys.argv and variant in ('C','E'):
    room_check()
elif '--clay' in sys.argv:
    clay=bpy.data.materials.new('Clay')
    clay.diffuse_color=(.62,.55,.44,1)
    for i in range(len(house.data.materials)):
        house.data.materials[i]=clay
    for angle in (0,60,120,180):
        if tower:
            render('Ton%d'%angle,45+angle,30,198,(0,0,61),350,450)
        else:
            render('Ton%d'%angle,45+angle,30,163 if long else 136,(0,0,30),420,400)
else:
    bpy.ops.import_scene.gltf(filepath=str(assets/'game/near/nigel_study/shoulder02/Nigel.glb'))
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    for tr in rig.animation_data.nla_tracks:
        tr.mute=True
    act=bpy.data.actions['Stand']
    ad=rig.animation_data
    ad.action=act
    ad.action_slot=act.slots[0]
    for o in sc.objects:
        if o.parent==rig and o.type=='MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
            sk=o.data.shape_keys.animation_data
            for tr in sk.nla_tracks:
                tr.mute=True
            slot=next((x for x in act.slots if x.target_id_type=='KEY' and x.name_display.startswith(o.name.split('.')[0])),None)
            if slot:
                sk.action=act
                sk.action_slot=slot
    rig.rotation_mode='XYZ'
    rig.rotation_euler.z=radians(69)
    rig.location=V((50,-16,0))
    sc.frame_set(1)
    if long:
        rig.location=V((-3,-65,0))
        rig.rotation_euler.z=radians(27)
    if variant in ('C','E'):
        rig.location=V((50,-22,0))
    if '--settlement' in sys.argv:
        settlement(rig)
    elif tower:
        rig.location=V((50,-22,0))
        if level=='far':
            render('Ferne',45,30,200,(4,-3,62),390,485)
        else:
            render('Turm_G',45,26,202,(3,-3,63),820,1040)
            render('Tuch',76,10,86,(38,-6,72),610,795)
            render('Schild',90,0,36,(40,-6,53),610,520)
            render('Rueckseite',225,22,192,(0,0,63),550,690)
    elif variant in ('D','F') and level=='near':
        east_pair=variant=='F'
        rig.location=V((50,-15 if east_pair else -6,0))
        render('Haus_'+variant,45,30,148 if east_pair else 137,(4,-3,31),830,765)
        render('Eingang',80,13,91,(43,0,25),710,515)
        render('Rueckseite',225,22,141,(0,0,33),650,545)
        before=set(sc.objects)
        neighbour_name='Massan_E.glb' if east_pair else 'Massan_C.glb'
        bpy.ops.import_scene.gltf(filepath=str(assets/'game/near/massan_homes'/neighbour_name))
        neighbour=next(o for o in sc.objects if o not in before and o.type=='MESH')
        neighbour.location.y=72 if east_pair else 64
        render('Paar',45,30,204 if east_pair else 192,(3,30,31),1040,825)
        for obj in (house,neighbour,rig):
            obj.scale.z*=(2/3)**.5
        render('Paar_Originalprojektion',45,30,204 if east_pair else 192,(3,30,26),1040,825)
    elif variant in ('C','E') and level=='near':
        render('Haus_'+variant,45,30,137,(4,-3,31),930,865)
        render('Eingang',86,10,89,(43,0,25),710,515)
        render('Spielansicht',45,30,137,(4,-3,31),700,655)
        render('Rueckseite',225,22,141,(0,0,33),650,545)
    elif long and level=='near':
        render('Haus_B',42,25,177,(0,-6,32),960,830)
        render('Eingang',7,11,91,(0,-51,26),710,515)
        render('Spielansicht',45,30,169,(0,-5,31),700,655)
        render('Rueckseite',225,22,166,(0,0,33),650,545)
    elif level=='far':
        render('Ferne',45,30,178 if long else 148,(4,-3,31),450,410)
    else:
        render('Haus_A',49,24,148,(5,-3,32),960,830)
        render('Eingang',82,10,89,(43,0,25),710,515)
        render('Spielansicht',45,30,147,(4,-3,31),700,655)
        render('Rueckseite',225,22,141,(0,0,33),650,545)

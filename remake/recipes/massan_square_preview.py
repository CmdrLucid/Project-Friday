"""Preview exported square props, never the source sculpt. Blender 5.2."""
from math import sin,cos,tan,radians,pi
from mathutils import Vector as V
from pathlib import Path
import bpy
import sys
import os

assets=Path(os.environ.get("LANDSTALKER_REMAKE_ASSETS",Path.home()/'.landstalker_remake/assets'))
out=assets/'massan_square'
far='--far' in sys.argv
level='far' if far else 'near'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine="CYCLES"
sc.cycles.samples=4
sc.cycles.use_denoising=True
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
sc.world=bpy.data.worlds.new("Sky")
sc.world.color=(.32,.36,.44)
bpy.ops.mesh.primitive_plane_add(size=6000 if '--terrain' in sys.argv else 2000,location=(0,0,-.013))
mat=bpy.data.materials.new('floor')
mat.diffuse_color=(.51,.465,.355,1)
bpy.context.object.data.materials.append(mat)
lights=[]
for pos,power,size,col in [((54,-85,107),186000,69,(1,.86,.67)),
                           ((-62,-40,70),69000,62,(.76,.86,1)),
                           ((28,60,78),148000,49,(1,.87,.61))]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    o=bpy.context.object
    o.data.energy=power
    o.data.shape='DISK'
    o.data.size=size
    o.data.color=col
    lights.append(o)
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
cam.data.type='ORTHO'
models={}


def add(kind,at=(0,0,0),yaw=0):
    if kind in models:
        obj=models[kind].copy()
        sc.collection.objects.link(obj)
    else:
        path={'Nigel':'nigel_study/shoulder02/Nigel','Villager':'massan_villager/Massan',
              'B':'massan_homes/Massan_B'}.get(kind,'massan_square/'+kind)
        if kind in ('Dog','Chicken'):
            path='massan_animals/'+kind
        if kind.startswith('Massan_'):
            path='massan_homes/'+kind
        before=set(sc.objects)
        source=assets/'game'/level/(path+'.glb')
        if kind=='Bear' and '--original-height' in sys.argv:
            source=out/'height_48'/level/'Bear.glb'
        bpy.ops.import_scene.gltf(filepath=str(source))
        parts=[o for o in sc.objects if o not in before]
        obj=next(o for o in parts if o.type in ('MESH','ARMATURE') and not o.parent)
        if kind=='Villager':
            # The authoring export reused the colour image as a tangent normal.
            for slot in next(p for p in parts if p.type=='MESH').material_slots:
                tree=slot.material.node_tree
                for node in tree.nodes:
                    if node.type=='BSDF_PRINCIPLED':
                        for link in list(node.inputs['Normal'].links):
                            tree.links.remove(link)
        if obj.type=='ARMATURE':
            for o in parts:
                owner=o if o==obj else o.data.shape_keys if o.type=='MESH' else None
                if owner is None or owner.animation_data is None:
                    continue
                ad=owner.animation_data
                for tr in ad.nla_tracks:
                    tr.mute=True
                act=next(tr.strips[0].action for tr in ad.nla_tracks if tr.name.startswith('Stand')) if any(
                    tr.name.startswith('Stand') for tr in ad.nla_tracks) else bpy.data.actions['Stand']
                ad.action=act
                if o==obj:
                    ad.action_slot=act.slots[0]
                else:
                    slot=next((x for x in act.slots if x.target_id_type=='KEY' and x.name_display.startswith(o.name.split('.')[0])),None)
                    if slot:
                        ad.action_slot=slot
        else:
            models[kind]=obj
    obj.location=V(at)
    obj.rotation_mode='XYZ'
    obj.rotation_euler.z=radians(yaw)
    return obj


def render(name,az,el,width,focus,w,h,frame=1):
    sc.frame_set(frame)
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    cam.data.ortho_scale=width
    cam.location=V(focus)+V((sin(radians(az)),-cos(radians(az)),tan(radians(el))))*(1400 if '--terrain' in sys.argv else 210)
    for o in lights+[cam]:
        o.rotation_euler=(V(focus)-o.location).to_track_quat('-Z','Y').to_euler()
    if '--original-height' in sys.argv:
        name+='_48'
    sc.render.filepath=str(out/(name+('_fern' if far else '')+'.png'))
    bpy.ops.render.render(write_still=True)


sides=('East','South','West','North')
directions=((16,0),(0,-16),(-16,0),(0,16))


def join_shrub(obj,joins):
    # Blender stores shape values on the mesh, unlike Godot's per-instance values.
    obj.data=obj.data.copy()
    keys=obj.data.shape_keys.key_blocks
    keys['Hedge'].value=float(bool(joins))
    for side in sides:
        keys['Join'+side].value=float(side in joins)


def hedge(cells,z=0):
    for (x,y),turns in cells.items():
        joins=[]
        for i,side in enumerate(sides):
            dx,dy=directions[(i-turns)%4]
            if (x+dx,y+dy) in cells:
                joins.append(side)
        join_shrub(add('Shrub',(x,y,z),90*turns),joins)


def approach(slope):
    # Illustration only. Beyond the final two level cells the adjoining room
    # determines the real road. Do not write this extension into SouthBank.glb.
    from random import Random
    rng=Random(32)
    verts=[]
    faces=[]
    uv=[]
    def xyz(t,q):
        # q=0 at the centre, +/-1 at the edge of the tawny track.
        a=sin(pi*t)**2
        x=6*a+q*(14.7+1.6*a)
        y=-32-171*t
        z=64*(1-t*t*(3-2*t))
        e=max(0,abs(q)-1)
        if e:
            wall=min(1,e/1.26)
            x+=(-1 if q<0 else 1)*wall*(.36*z+2.3*sin(13*t)+1.85*cos(q*2+21*t))
            y+=wall*6
            z*=1-wall**1.67
        return (x,y,z)
    profile=(-2.26,-1.89,-1.55,-1.28,-1.1,-.95,-.55,0,.55,.95,1.1,1.28,1.55,1.89,2.26)
    for i in range(49):
        t=i/48
        for j,q in enumerate(profile):
            x,y,z=xyz(t,q)
            verts.append((x,y,z))
            if i and j:
                k=len(verts)-1
                n=len(profile)
                faces.append((k-n-1,k-1,k,k-n))
                for u,v in ((profile[j-1],t-1/48),(profile[j-1],t),(q,t),(q,t-1/48)):
                    # Mirror the adjacent paint around the recess, then keep
                    # the two verges even where the upstream road widens.
                    h=16-abs((v*192)%96-48)
                    w=max(0,h/48)
                    width=14.6+16*w*w*(3-2*w)
                    uv.append((.5+(u*width-1.6*sin(.092*h))/256,(h+36)/136))
    # Small grasses along the shoulders.
    for i in range(105):
        t=rng.uniform(.09,.93)
        q=rng.choice((-1,1))*rng.uniform(1.13,1.68)
        p=V(xyz(t,q))
        for j in range(6):
            a=rng.random()*2*pi
            d=V((cos(a),sin(a),0))
            b=V((-d.y,d.x,0))*.44
            k=len(verts)
            verts.extend([p-b-V((0,0,.45)),p+b-V((0,0,.45)),p+d*rng.uniform(.6,2)+V((0,0,rng.uniform(1.35,3.8)))])
            faces.append((k,k+1,k+2))
            uv.extend([(.75,.23),(.76,.23),(.76,.28)])
    me=bpy.data.meshes.new('Approach study')
    me.from_pydata(verts,[],faces)
    mat=next(m for m in slope.data.materials if m.name.startswith('Meadow')).copy()
    # The GLB material also reads the bank's baked vertex shadows. Here the
    # temporary extension needs just its meadow texture and the scene lights.
    nodes=mat.node_tree.nodes
    tex=next(n for n in nodes if n.type=='TEX_IMAGE')
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    me.materials.append(mat)
    layer=me.uv_layers.new()
    for item,t in zip(layer.data,uv):
        item.uv=t
    for p in me.polygons:
        p.use_smooth=True
    obj=bpy.data.objects.new('Approach study',me)
    sc.collection.objects.link(obj)
    return obj


if '--animals' in sys.argv:
    out=assets/'massan_animals'
    sc.render.fps=30
    sc.cycles.samples=6
    dog=add('Dog',(7,2,0),-35)
    hen=add('Chicken',(-9,-2,0),46)
    if '--clay' in sys.argv:
        clay=bpy.data.materials.new('Sculpt')
        clay.diffuse_color=(.4,.33,.28,1)
        for obj in (dog,hen):
            for part in obj.children:
                if part.type=='MESH':
                    for i in range(len(part.data.materials)):
                        part.data.materials[i]=clay
        for a in (0,90,160,240):
            render('TiereTon%d'%a,a,23,53,(0,0,8),592,414)
    else:
        render('Tiere',0,17,40,(0,-1,8.5),1104,662)
        render('Neugier',0,12,40,(0,-1,8.5),912,536,38)
        render('Ruecken',186,22,44,(0,0,8),874,498)
        for ob in (dog,hen):
            ad=ob.animation_data
            ad.action=next(tr.strips[0].action for tr in ad.nla_tracks if tr.name.startswith('Walk'))
            ad.action_slot=ad.action.slots[0]
        render('Schritt',0,13,41,(0,-1,8),944,540,5)
elif '--terrain' in sys.argv:
    import json
    sc.cycles.samples=3
    cam.data.clip_end=3500
    for o in lights:
        o.location*=7.4
        o.data.energy*=51
        o.data.size*=6
    add('MassanPlateau')
    add('MassanRidge')
    if '--clay' in sys.argv:
        clay=bpy.data.materials.new('Mountain clay')
        clay.diffuse_color=(.29,.245,.21,1)
        for obj in models.values():
            for i in range(len(obj.data.materials)):
                obj.data.materials[i]=clay
        for a in (45,105,165,225):
            render('MassanTon%d'%a,a,28,977,(-41,-6,119),798,585)
    elif '--bare' in sys.argv:
        render('Massan_Gelaende',47,32,965,(-50,-18,118),1152,825)
        render('Massan_Westwand',77,24,756,(-175,-7,131),1280,686)
        render('Massan_Bergseite',-108,19,842,(-25,0,90),953,605)
    else:
        shrubs={}
        for name,x,y,z,yaw in json.loads((out/'MassanTerrain.json').read_text()):
            if name=='Shrub':
                shrubs.setdefault(z,{})[x,-y]=int(yaw//90)
            else:
                add(name,(x,-y,z),yaw)
        for z,plants in shrubs.items():
            hedge(plants,z)
        for i in range(16,20):
            add('FenceB' if i%2 else 'Fence',(i*16+8-256,264,96),180)
        render('Massan_Gesamt',45,30,952,(-44,-16,121),1392,1010)
        render('Massan_Hoehle',81,16,230,(-195,-46,112),945,642)
        render('Massan_Hang',51,23,564,(-131,-91,107),1216,820)
        render('Massan_Kante',116,24,766,(70,0,93),1140,682)
elif '--bank' in sys.argv:
    slope=add('SouthBank')
    for o in lights:
        o.location*=2.6
        o.data.energy*=6.25
        o.data.size*=2
    if '--clay' in sys.argv:
        clay=bpy.data.materials.new('Slope clay')
        clay.diffuse_color=(.25,.214,.19,1)
        for i in range(len(slope.data.materials)):
            slope.data.materials[i]=clay
        for a in (45,105,165,225):
            render('HangTon%d'%a,a,27,340,(0,21,32),640,413)
    else:
        for side in (-1,1):
            for i in range(6):
                piece=('FenceEndR' if side<0 else 'FenceEndL') if i==0 else ('FenceB' if i%2 else 'Fence')
                add(piece,(side*(40+16*i),72,64))
        add('Nigel',(7,14,64),-15)
        render('Suedhang',21,23,338,(0,22,40),1152,616)
        approach(slope)
        render('Suedhang_Weg',16,21,295,(0,8,45),1136,697)
        render('Suedhang_Fels',9,13,117,(79,6,36),920,665)
        render('Suedhang_Nah',-28,18,173,(54,12,43),960,718)
        render('Suedhang_Spiel',39,30,272,(10,18,53),1060,763)
elif '--rock' in sys.argv:
    stone=add('WestRock')
    for o in lights:
        o.location*=1.6
        o.data.energy*=2.38
        o.data.size*=1.28
    render('Westfels',23,20,145,(0,0,36),930,715)
    if '--clay' in sys.argv:
        clay=bpy.data.materials.new('West slope clay')
        clay.diffuse_color=(.54,.48,.41,1)
        stone.data.materials[0]=clay
        for a in (45,105,165,225):
            render('FelsTon%d'%a,a,27,135,(0,0,34),564,462)
    else:
        add('Pine',(-44,-27,0))
        add('Nigel',(31,-34,0),-12)
        render('Westhang',18,18,160,(-4,-6,37),1080,758)
        render('Westhang_Spiel',45,30,166,(-3,-8,35),965,773)
        render('Westhang_Nah',-14,13,85,(7,-14,23),850,646)
elif '--fence' in sys.argv:
    add('Fence')
    render('Zaunstueck',26,15,34,(0,0,13),560,550)
    add('FenceB',(-16,0,0))
    add('FenceEndL',(-32,0,0))
    add('FenceCorner',(16,0,0))
    add('FenceB',(16,16,0),90)
    add('FenceEndR',(16,32,0),90)
    render('Zaunecke',36,24,90,(-5,11,13),980,640)
    render('Zaun_innen',-122,25,90,(-5,11,13),950,620)
    add('FenceEndR',(-112,0,0))
    add('Fence',(-128,0,0))
    add('FenceB',(-144,0,0))
    add('Nigel',(-72,-2,0),-18)
    render('Dorfzugang',21,19,151,(-70,0,13),1100,454)
    render('Zaun_Detail',-29,14,54,(-23,0,12.5),780,540)
elif '--ends' in sys.argv:
    hedge({(-32,0):0,(-6,0):0,(10,0):1,(26,0):2})
    render('Heckenenden',12,22,82,(-3,0,9),990,373)
elif '--edges' in sys.argv:
    hedge({(x,y):(x//16+2*(y>0))%4 for x in (-16,0,16) for y in (-8,8)})
    render('Heckenrand',27,26,72,(0,0,8),900,540)
    add('Nigel',(8,0,16),-12)
    render('Heckenrand_Nigel',32,21,80,(0,0,20),840,675)
elif '--shrub' in sys.argv:
    single=add('Shrub')
    render('Einzelbusch',45,30,24,(0,0,9),490,490)
    render('Astgabel',22,9,25,(0,0,9),420,420)
    render('Rueckansicht',225,28,25,(0,0,9),420,420)
    single.location.x=12
    grouped=single.copy()
    sc.collection.objects.link(grouped)
    grouped.location.x=-11
    join_shrub(grouped,sides)
    render('Buschformen',5,21,52,(0,0,9),890,414)
    if not far:
        grouped.hide_render=True
        clay=bpy.data.materials.new('Shrub clay')
        clay.diffuse_color=(.63,.56,.45,1)
        single.data.materials[0]=clay
        for angle in (45,135,225,315):
            render('StrauchTon%d'%angle,angle,24,25,(12,0,9),330,330)
elif '--bush' in sys.argv:
    add('Bush')
    render('Kuppel',24,8,32,(0,0,8.35),670,470)
    render('Busch',35,26,32,(0,0,8),610,480)
elif '--row' in sys.argv or '--south' in sys.argv:
    # Centre of B (584,520). Plant at cell centres, not the card's front corner.
    add('B')
    cells={(x,y):(x//16+2*(y//16) if x>0 else y//16)%4
           for x in (48,64,-48) for y in range(-48,49,16)}
    if '--row' in sys.argv:
        hedge(cells)
        name='Runde_Hecke'
    else:
        for (x,y),turns in cells.items():
            add('Bush',(x,y,0),90*turns)
        name='Hecke'
    for x in (48,64,80):
        add('Pine',(x,-48,0))
    add('Nigel',(56,8,16),69)
    render(name,80,22,101,(57,4,21),946,603)
    render('Suedhaus_rund' if '--row' in sys.argv else 'Suedhaus',51,30,228,(10,0,26),1110,876)
elif '--bear' in sys.argv:
    bear=add('Bear')
    high='--original-height' in sys.argv
    h=24 if high else 20
    render('Gebet',32,13,2*h+9,(0,0,h),610,745)
    render('Pfoten',0,8,31,(0,-4,h+4),530,530)
    render('Efeu',212,19,2*h+10,(0,0,h),460,590)
    add('Villager',(24,0,0),-4)
    render('Dorfplatz',18,12,65,(11,0,23.5),935,795)
    add('Nigel',(24,0,32),-49)
    render('Absprung',10,10,75,(11,0,31),672,900)
elif '--clay' in sys.argv:
    for name,x in [('Pine',-29),('Shrub',0),('Bear',29)]:
        obj=add(name,(x,0,0))
        clay=bpy.data.materials.new("Clay")
        clay.diffuse_color=(.63,.56,.45,1)
        obj.data.materials[0]=clay
    for a in range(0,360,90):
        for ob in models.values():
            ob.rotation_euler.z=radians(a-30)
        render('Ton%d'%a,0,22,91,(0,0,22),860,510)
else:
    add('Pine',(-24,0,0))
    add('Shrub',(22,0,0))
    add('Nigel',(0,0,0),-22)
    render('Pflanzen',12,17,79,(0,0,15.6),1030,597)
    if not far:
        render('Tanne',24,21,45,(-24,0,18),570,720)
        for obj in sc.objects:
            if obj.type=='MESH' and obj.parent:
                obj.hide_render=True
        render('Strauch',35,26,28,(22,0,9),610,480)

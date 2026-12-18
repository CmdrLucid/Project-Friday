"""Style C barrel, based on the approved room 71 prop. Run with build_asset.py barrel_c."""
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from furniture import BARREL, BARREL_HOOPS

out = Path(os.environ.get("R_OUT", Path.home()/".landstalker_remake/assets/barrel_c"))
out.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = np.random.default_rng(71)


def material(name, rgb, rough, metallic):
    # Store painted colour in a packed PNG so the GLB needs no Blender shaders.
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = np.clip(rgb / 255, 0, 1)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = str(out/(name + ".png"))
    img.file_format = "PNG"
    img.save()
    img.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes.get("Principled BSDF")
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.location = (-450, 200)
    tree.links.new(tex.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    return m


def wood():
    y, x = np.mgrid[0:512, 0:1024] / 512
    x *= 8
    board = x.astype(int)
    t = x % 1
    phase = rng.uniform(0, 6, 16)[board]
    grain = t + .055*np.sin(6*y+phase) + .022*np.cos(13*y+phase)
    knot = np.hypot((t-.53)*2.8, (y-.48-.25*np.sin(phase))*9)
    grain += .14*np.exp(-knot*knot)*np.sin(5*knot)
    value = 1 + .11*np.cos(phase) + .065*np.sin(20*grain+phase)
    value += .045*np.sin(55*grain+np.sin(25*y+phase)) + rng.normal(0,.022,x.shape)
    value -= .45*np.exp(-(np.minimum(t,1-t)/.043)**2)
    value += .09*np.exp(-((t-.072)/.035)**2)
    return material("Oak", value[...,None]*[134,72,34], .69, 0)


def iron():
    y, x = np.mgrid[0:128, 0:1024] / 128
    tone = 1 + .08*np.sin(16*x+np.sin(7*y)) + rng.normal(0,.045,x.shape)
    tone += .37*np.exp(-((y-.94)/.042)**2) - .24*np.exp(-((y-.02)/.055)**2)
    return material("ForgedIron", tone[...,None]*[99,99,102], .45, .68)


materials = [wood(), iron()]
verts, faces, coords, slots = [], [], [], []


def face(points, uv, slot=0):
    faces.append(tuple(range(len(verts), len(verts)+len(points))))
    verts.extend(points)
    coords.extend(uv)
    slots.append(slot)


def turned(profile, slot, count=128):
    for (r,z,v), (s,h,w) in zip(profile,profile[1:]):
        for j in range(count):
            u, t = j/count, (j+1)/count
            def point(radius, height, a):
                return (radius*math.cos(math.tau*a), radius*math.sin(math.tau*a), height)
            face([point(r,z,u),point(r,z,t),point(s,h,t),point(s,h,u)],
                 [(u,v),(t,v),(t,w),(u,w)],slot)


# Smooth the measured profile between hoops. Keep the 19-unit height.
height = BARREL["prof"][-1][0]
def radius(z):
    return 7.5 + 2.12*math.sin(math.pi*z/height) + .31*(1-z/height)


# Individual staves with eased edges and a recessed lid.
for i in range(16):
    rows = []
    for z in np.linspace(0,height-.32,25):
        row = []
        for f, inset in [(.005,.15),(.045,.018),(.12,0),(.5,0),(.88,0),(.955,.018),(.995,.15)]:
            angle = math.tau*(i+f)/16
            r = radius(z)-inset
            row.append(((r*math.cos(angle),r*math.sin(angle),z),((i+f)/16,z/height)))
        rows.append(row)
    for lower,upper in zip(rows,rows[1:]):
        for j in range(len(lower)-1):
            p,uv = zip(lower[j],lower[j+1],upper[j+1],upper[j])
            face(p,uv)

turned([(radius(z)-.17,z,z/height) for z in np.linspace(0,18.65,25)]
       + [(6.52,18.65,.98),(6.52,17.2,.9)],0)
for a,b in BARREL_HOOPS:
    ring = [(radius(a)-.4,a,.02),(radius(a)+.21,a,.03),(radius(a)+.34,a+.13,.09),
            (radius((a+b)/2)+.36,(a+b)/2,.5),(radius(b)+.34,b-.13,.91),
            (radius(b)+.21,b,.97),(radius(b)-.4,b,.98)]
    turned(ring+[ring[0]],1)
turned([(7.2,18.28,.02),(7.81,18.28,.08),(7.83,18.81,.74),
        (7.68,19,.94),(6.71,19,.96),(6.54,18.85,.8),(6.54,18.28,.04),(7.2,18.28,.02)],1)

# Four boards clipped to the inner circle. Local u follows the wood grain.
for i in range(4):
    limit = 6.61
    def lidrow(t, z):
        w = limit*((i+t)/2-1)
        u = math.sqrt(max(0,limit**2-w*w))
        return [(((w+d)/math.sqrt(2),(d-w)/math.sqrt(2),z),((i+t)/16,.5+d/14)) for d in (-u,u)]
    rows = [lidrow(.001,17.24),lidrow(.045,17.47)]
    rows += [lidrow(t,17.5) for t in np.linspace(.075,.925,24)]
    rows += [lidrow(.955,17.47),lidrow(.999,17.24)]
    for a,b in zip(rows,rows[1:]):
        p,uv = zip(a[0],b[0],b[1],a[1])
        face(p,uv)
for z,r,reverse in [(0,7.77,True),(17.21,6.6,False)]:
    points = [(r*math.cos(math.tau*j/128),r*math.sin(math.tau*j/128),z) for j in range(128)]
    if reverse:
        points.reverse()
    face(points,[(.5+x/63,.5+y/18) for x,y,_ in points])

mesh = bpy.data.meshes.new("Cooperage")
mesh.from_pydata(verts,[],faces)
obj = bpy.data.objects.new("Barrel",mesh)
scene.collection.objects.link(obj)
for m in materials:
    mesh.materials.append(m)
layer = mesh.uv_layers.new()
for loop,uv in zip(layer.data,coords):
    loop.uv = uv
for poly,index in zip(mesh.polygons,slots):
    poly.material_index = index
    poly.use_smooth = len(poly.vertices)==4
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=.0001)
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.export_scene.gltf(filepath=str(out/"barrel_c.glb"),use_selection=True,export_format="GLB")
bpy.ops.wm.save_as_mainfile(filepath=str(out/"barrel_c.blend"))

scene.world = bpy.data.worlds.new("Studio")
scene.world.color = (.38,.4,.45)
scene.render.engine = "CYCLES"
scene.cycles.samples = 5
scene.cycles.use_denoising = True
scene.render.resolution_x = scene.render.resolution_y = 480
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.02))
floor = bpy.data.materials.new("Stone")
floor.diffuse_color = (.32,.27,.22,1)
bpy.context.object.data.materials.append(floor)
target = Vector((0,0,9))
def aim(o):
    o.rotation_euler = (target-o.location).to_track_quat("-Z","Y").to_euler()
for pos,power,size,color in [((-16,-24,39),23500,23,(1,.83,.62)),((4,26,32),19500,17,(1,.91,.74)),((31,-9,16),8500,24,(.69,.82,1))]:
    bpy.ops.object.light_add(type="AREA",location=pos)
    lamp = bpy.context.object
    lamp.data.energy, lamp.data.size, lamp.data.color = power,size,color
    aim(lamp)
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 32
for degrees in (0,60,120,180):
    angle = math.radians(degrees-45)
    cam.location = (60*math.cos(angle),60*math.sin(angle),9+60/math.sqrt(3))
    aim(cam)
    scene.render.filepath = str(out/f"view_{degrees}.png")
    bpy.ops.render.render(write_still=True)

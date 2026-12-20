"""Round the lips and send droplets forward on Hit. Open jump02/Nigel.blend."""
from pathlib import Path
import bpy,sys
from math import *
from mathutils import Matrix as M,Vector as V,Euler
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/hit02'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
parts=[o for o in sc.objects if o.type=='MESH' and o.parent==rig and o.name!='Carried barrel' and not o.name.startswith('Hit fleck')]
hero=max(parts,key=lambda o:len(o.data.vertices))
me=hero.data
ad=rig.animation_data
check="--check" in sys.argv
T=M.Translation
def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)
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

clips=('Stand','Walk','Run','Jump','Slash','Hit','Sleep','Death','ClimbUp','ClimbDown','Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown')
action('Hit')
sc.frame_set(1)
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

# Rest and attack have their own expressions. The lips open only during the wince in Hit.
rig['Gasp']=0.
def driven(key):
    d=key.driver_add('value').driver
    v=d.variables.new();v.name='gasp';v.type='SINGLE_PROP'
    v.targets[0].id=rig;v.targets[0].data_path='["Gasp"]'
    d.expression='gasp'
    return key
gasp=driven(hero.shape_key_add(name='Gasp',from_mix=False))
shut=me.shape_keys.key_blocks['Eyes shut']
cx,cz=.035,21.27
def depth(x,z):
    return sqrt(((x-cx)/.57)**2+((z-cz)/.62)**2)
def jaw(p):
    x,y,z=p
    d=depth(x,z)
    move=smooth((22.2-z)/1.62)*smooth((4-abs(x))/2.83)*smooth((-y-1.6)/1.7)
    return V((0,.135*(1-smooth(d/1.26)),-.24*move))
for i in {i for f in facets for i in f}:
    p=inv@me.vertices[i].co
    if 19<p.z<22.2 and p.y< -1.6:
        gasp.data[i].co=headSpace@(p+jaw(p))
for i,n in labels.items():
    if n!='lip':continue
    p=inv@shut.data[i].co
    if p.y> -2.4:continue
    # Draw the corners together as the old line recedes into the mouth.
    q=V((cx+.35*(p.x-cx),p.y+.40,cz+.22*(p.z-21.51)))
    gasp.data[i].co+=headSpace.to_3x3()@(q-p)
# A shallow bowl inside a rolled lip. Fit each ring to the curvature of the animated chin.
def face(x,z,offset):
    p=V((x,surface(x,z)-offset,z))
    return headSpace@(p+jaw(p))
vertices=[];opened=[];faces=[];slots=[]
N=48
def add(x,z,h):
    vertices.append(headSpace@V((x*.92,surface(x*.92,21.50)+.036,21.50+.035*(z-cz))))
    opened.append(face(x,z,h))
def ring(r,h,slot):
    start=len(vertices)
    for i in range(N):
        a=tau*i/N
        x=cx+.575*r*cos(a)*(1+.065*sin(a))
        z=cz+.61*r*sin(a)
        add(x,z,h)
    if start==0:
        faces.append(tuple(range(N)));slots.append(slot)
    else:
        for i in range(N):
            a=start+i;b=start+(i+1)%N
            faces.append((a-N,a,b,b-N));slots.append(slot)
for r,h,slot in [(.13,.135,0),(.46,.129,0),(.68,.119,0),(.80,.125,0),(.85,.143,0),(.90,.158,1),(.98,.135,1),(1.035,.069,2),(1.11,-.05,2)]:
    ring(r,h,slot)
# A muted crescent along the inside of the lower lip.
start=len(vertices)
for i in range(25):
    u=i/12-1
    x=cx+u*.36
    for z in (cz-.425+.146*u*u,cz-.235-.043*u*u):
        add(x,z,.146)
    a=start+2*i
    if i:faces.append((a-2,a,a+1,a-1));slots.append(3)
md=bpy.data.meshes.new('Round mouth')
md.from_pydata(vertices,[],faces);md.update()
mouth=bpy.data.objects.new('Mouth interior',md)
sc.collection.objects.link(mouth);mouth.parent=rig
for name,color in [('Mouth shadow',(.058,.009,.012)),('Lip contour',(.20,.052,.033)),('Lower lip',(.49,.155,.086)),('Tongue',(.33,.061,.061))]:
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=.77
    shader.inputs['Specular IOR Level'].default_value=.1
    md.materials.append(mat)
for p,idx in zip(md.polygons,slots):
    p.material_index=idx;p.use_smooth=True
mouth.vertex_groups.new(name='Head').add(list(range(len(vertices))),1.,'REPLACE')
mouth.modifiers.new('Face rig','ARMATURE').object=rig
mouth.shape_key_add(name='Basis')
aperture=driven(mouth.shape_key_add(name='Gasp',from_mix=False))
for v,p in zip(aperture.data,opened):v.co=p
parts.append(mouth)
for name in clips:
    end=action(name)
    keys=[(1,0.),(3,.58),(5,1.),(10,1.),(13,.75),(16,0.),(end,0.)] if name=='Hit' else [(1,0.),(end,0.)]
    for f,val in keys:
        rig['Gasp']=val
        rig.keyframe_insert(data_path='["Gasp"]',frame=f)

action('Hit')
def recoil(t):return V((0,6.25*smooth((t-1)/15),0))
drops=sorted([o for o in sc.objects if o.name.startswith('Hit fleck')],key=lambda o:o.name)
assert len(drops)==6
# Launch from the centre of the moving lip. Compensate for external recoil after emission.
speeds=[(3,-.08,1.49,1.10,.143),(4,.05,1.66,1.22,.185),(4,-.17,1.34,1.06,.119),
        (5,.23,1.42,.83,.142),(6,.18,1.08,.88,.13),(7,-.19,1.28,.6,.107)]
hit=[pose(i+1)['Head'] for i in range(19)]
def source(t):
    sc.frame_set(t+1)
    centre=vertices[0].lerp(vertices[N//2],.5).lerp(opened[0].lerp(opened[N//2],.5),aperture.value)
    return hit[t]@centre+recoil(t)
for o,(t0,dx,forward,up,radius) in zip(drops,speeds):
    origin=source(t0)
    front=(hit[t0]@headSpace).to_3x3()@V((0,-1,0))
    front.z=0;front.normalize()
    v=front*forward+V((-front.y,front.x,0))*dx+V((0,0,up))
    for t in range(19):
        u=max(t-t0,0)
        r=radius*smooth((9-u)/4) if t>=t0 else 0
        o.location=origin+v*(u+.10)-V((0,0,.053*u*u))-recoil(t)
        o.rotation_euler=(v-V((0,0,.106*u))).to_track_quat('Z','Y').to_euler()
        o.scale=(r,r,r*(1.60-.066*min(9,u)))
        for prop in ('scale','rotation_euler','location'):o.keyframe_insert(data_path=prop,frame=t+1)
for t in range(2,15):
    pos=source(t)
    print('verify lip',t,tuple(round(x,2) for x in pos),'open',round(gasp.value,2),flush=True)

for name in clips:
    action(name)
    sc.frame_set(6)
    assert bool(drops[0].hide_render)==(name!='Hit')
    assert abs(gasp.value-float(name=='Hit'))<.001 and abs(aperture.value-gasp.value)<.001
action('Hit')
for o,(t0,dx,forward,up,radius) in zip(drops,speeds):
    start=source(t0)
    assert (o.location+recoil(t0)-start).length<.22
    assert aperture.value>.8
    for t in range(t0+1,t0+8):
        offset=source(t)-(o.location+recoil(t))
        assert offset.y>0,(o.name,t)
        travel=o.location+recoil(t)-start
        assert -travel.y>abs(travel.z),(o.name,t,tuple(travel))
for t in (0,16,24,39):
    sc.frame_set(t+1)
    assert max(gasp.value,aperture.value)==0 and not any(o.scale.length>.0001 for o in drops)
print('verify opening, launch, travel and clip visibility',flush=True)
if not check:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'jump02'/(name+'.json'),out/(name+'.json'))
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

    action('Hit')
    for t,az,el,name in [(6,58,14,'Treffer'),(8,45,29,'Spielansicht'),(5,32,8,'Mund')]:
        rig.location=recoil(t)
        snap(name,t+1,az,el,source(t)+V((0,-3.0,1.55)),24,516,410)

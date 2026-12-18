"""Blender 5.2, run on the approved slash05/Nigel.blend. Keep the rig and wide arc."""
import bpy,sys,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as V, Matrix as M, Euler
sc=bpy.context.scene
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/cuirass03'
out.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
hero=next(o for o in sc.objects if o.type=='MESH' and o.parent==rig)
assert rig.animation_data.action.name=='Slash'
def clip(name,f=1):
    ad=rig.animation_data
    ad.action=None
    for b in rig.pose.bones:b.matrix_basis=M.Identity(4)
    a=bpy.data.actions[name]
    ad.action=a;ad.action_slot=a.slots[0]
    sc.frame_set(f)
def snap(name,az,el,ctr,size,w,h,s=6):
    cam=sc.camera
    a,e=map(radians,(az,el))
    look=V(ctr)
    cam.location=look+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*110
    cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size
    sc.render.filepath=str(out/(name+'.png'))
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.cycles.samples=s
    bpy.ops.render.render(write_still=True)
def portrait(name):snap(name,23,6,(0,0,15.62),36.4,544,700,8)
clip('Stand')
check='--check' in sys.argv

T=M.Translation
B=M.Diagonal((.985,.985,.985,1.))@T((0,0,13.14))@Euler((.089,0,.043)).to_matrix().to_4x4()@M.Diagonal((.907,.918,1.088,1.))@T((0,0,-12))
inv=B.inverted()
def smooth(x):
    t=min(1.,max(0.,x))
    return t*t*(3-2*t)
# Fit the doublet and the existing rucksack straps in the original tailoring coordinates.
me=hero.data
group=hero.vertex_groups['Body'].index
local={v.index:inv@v.co for v in me.vertices if any(g.group==group for g in v.groups)}
edges={i:[] for i in local}
for e in me.edges:
    a,b=e.vertices
    if a in local and b in local:edges[a].append(b);edges[b].append(a)
mats={p.vertices[0]:me.materials[p.material_index].name.split('.')[0] for p in me.polygons if p.vertices[0] in local}
seen=set()
remove=[]
for k in local:
    if k in seen:continue
    ids=[k];seen.add(k)
    for i in ids:
        for j in edges[i]:
            if j not in seen:seen.add(j);ids.append(j)
    mat=next(mats[i] for i in ids if i in mats)
    x,y,z=np.mean([local[i] for i in ids],axis=0)
    # Take out the whole cross-body sling, hardware, both exposed pack straps and slides.
    # Remove folded cowl and scarf fold only. Keep the matching green tunic hem.
    if (mat in ('leather','oak','brass','cord') and z>14.3) or (mat in ('jade','mint') and z>16):
        remove.extend(ids)
        continue
    for i in ids:
        p=local[i].copy()
        if mat=='pine':
            w=smooth((p.z-13.25)/.87)*smooth((19.2-p.z)/1.4)
            p.x*=1-.049*w;p.y*=1-.087*w
        else:continue
        pos=B@p
        d=pos-me.vertices[i].co
        for key in me.shape_keys.key_blocks:key.data[i].co+=d
        me.vertices[i].co=pos
me.update()
bpy.ops.object.select_all(action='DESELECT')
hero.select_set(True)
bpy.context.view_layer.objects.active=hero
hero.active_shape_key_index=0
before=len(me.vertices)
assert len(remove)==8180+706+866
# Four studs on the green sleeves only. Leave the wrist, backpack and armour fittings intact.
for name in ['Upper arm.L','Upper arm.R']:
    ix=hero.vertex_groups[name].index
    arm={v.index for v in me.vertices if any(g.group==ix for g in v.groups)}
    studs={i for f in me.polygons if f.vertices[0] in arm and me.materials[f.material_index].name.split('.')[0]=='brass' for i in f.vertices}
    assert len(studs)==724,(name,len(studs))
    remove.extend(studs)
    remove.extend({i for f in me.polygons if f.vertices[0] in arm and me.materials[f.material_index].name.split('.')[0] in ('steel','gun') for i in f.vertices})
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_mode(type='VERT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
for i in remove:me.vertices[i].select=True
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.delete(type='VERT')
bpy.ops.object.mode_set(mode='OBJECT')
assert len(me.vertices)==before-len(remove)
for key in me.shape_keys.key_blocks:assert len(key.data)==len(me.vertices)
assert 'Sword grip' in me.shape_keys.key_blocks
print('Removed fittings',len(remove),'retained',list(me.shape_keys.key_blocks.keys()),flush=True)
# Packed textures, including dye variation, pores and scuffs rubbed lighter along the edges.
def hide(name,color,seed,wear):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.625
    bs.inputs['Specular IOR Level'].default_value=.295
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[:256,:1024]/np.array([256,1024])[:,None,None]
    v=1+.042*np.cos(tau*9*x+2*np.sin(tau*y))+.027*np.cos(121*x+32*y)+rng.normal(0,.039,x.shape)
    for j in range(54):
        a,b=rng.uniform(.01,.99,2)
        v+=rng.uniform(.03,.25)*np.exp(-((x-a)/rng.uniform(.002,.012))**2-((y-b+rng.uniform(-3,3)*(x-a))/.004)**2)
    v+=wear*np.exp(-np.minimum(1-y,y)**2/.00095)*np.clip(.95+np.sin(73*x)*.28+rng.normal(0,.32,x.shape),0,1.6)
    col=np.array(color)/255
    m.diffuse_color=(*col**2.2,1)
    bs.inputs['Base Color'].default_value=m.diffuse_color
    pixels=np.ones((256,1024,4),'f');pixels[:,:,:3]=v[:,:,None]*col
    im=bpy.data.images.new(name,1024,256,alpha=False)
    im.pixels.foreach_set(pixels.ravel());im.pack()
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-450,180)
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return m
materials=[hide('Moulded saddle leather',(147,77,39),7,.24),hide('Underlap',(90,43,24),14,.17),hide('Flex panel',(122,59,30),18,.21)]+[bpy.data.materials[n] for n in ('cord','edge','brass','oak','lace')]
pts=[];faces=[];slots=[];uvs=[]
def grid(cols,rows,fn,mat,wrap=False,uvfn=None):
    base=len(pts)
    for j in range(rows+1):
        for i in range(cols+1):pts.append(B@fn(i/cols,j/rows))
    for j in range(rows):
        for i in range(cols):
            k=base+j*(cols+1)+i
            faces.append((k,k+1,k+cols+2,k+cols+1));slots.append(mat)
            coords=[(i/cols,j/rows),((i+1)/cols,j/rows),((i+1)/cols,(j+1)/rows),(i/cols,(j+1)/rows)]
            uvs.extend([uvfn(*p) for p in coords] if uvfn else coords)
# One wide cut of leather from the right ribs to the left clavicle.
A=pi*9/64
C=pi*21/64
def line(a,k):
    side=sin(a)**2
    if k<3:return [13.81,14.55+.41*side,15.28+.61*side][k]
    b=asin(max(-1,min(1,sin(a))))
    if b<A:
        return 16.25+(.28*(1-side)+.19*smooth((-cos(a)-.15)/.55))*(1-smooth((b+.59)/(A+.59)))+2.5*smooth((b+.59)/(A+.59))
    if b>C:return 16.25+2.50*(1-smooth((b-C)/(pi/2-C)))
    return 18.75
def shell(a,z,d=0):
    t=smooth((z-13.85)/3.6)
    chest=exp(-((z-16.94)/1.38)**2)
    return V(((3.49+.54*t+d)*sin(a),-(2.36+.19*t+.172*chest-.17*smooth((z-17.35)/1.22)+d)*cos(a),z))
def panel(k,a,v,d=0):
    low=line(a,k)-[.07,.08,.04][k]
    high=line(a,k+1)+[.23,.23,0][k]
    pt=shell(a,low+(high-low)*v,[.058,.114,.19][k]-.088*v+d)
    if k==2:
        # Draw the armhole back away from the raised upper arm.
        f=smooth((pt.z-17.35)/1.4)*smooth((sin(a)-.05)/.38)
        # Set the upper edge snugly against the doublet on the open side.
        tuck=smooth(v)*smooth((.25-sin(a))/.79)
        pt.x-=.10*f+.18*tuck*sin(a)
        pt.y+=.23*tuck*cos(a)
        pt.y-=.20*f*cos(a)
    return pt
def strand(fn,r,mat,n=80,sides=8):
    def point(u,v):
        p=fn(u)
        tangent=(fn(min(1,u+.0003))-fn(max(0,u-.0003))).normalized()
        normal=V((p.x*.5,p.y,0)).normalized()
        side=normal.cross(tangent).normalized()
        return p+r*(side*cos(tau*v)+side.cross(tangent)*sin(tau*v))
    grid(n,sides,point,mat)
def stud(a,z,d,r):
    p=shell(a,z,d)
    if z>15.37:
        p=panel(2,a,(z-line(a,2)+.04)/(line(a,3)-line(a,2)+.04),.003)
    n=V((p.x*.5,p.y,0)).normalized();h=V((0,0,1));t=h.cross(n)
    def dome(u,v):
        b=pi*(v-.5)
        return p+r*(cos(b)*(cos(tau*u)*t+sin(tau*u)*h)+.64*sin(b)*n)
    grid(12,8,dome,5)
# Match both top edges of the breastplate to the front and back of the shoulder bridge.
def bridge(u,v,d=0):
    a=A+(C-A)*u
    p=panel(2,a,1,d)

    x=pi*v
    return V((p.x+.09*sin(x),p.y*cos(x),p.z+(.75+.135*sin(pi*u)+.18*(1-u)+d)*sin(x)))
def border(a,t=0,d=0):
    v=t/(line(a,3)-line(a,2)+.04)
    return panel(2,a,1-v,d)
for k in range(3):
    grid(128,8 if k<2 else 20,lambda u,v:panel(k,tau*u-pi,v),[1,2,0][k],
         uvfn=(lambda u,v:(u,v*.83)) if k==2 else None)
    grid(128,3,lambda u,v:panel(k,tau*u-pi,0,(v-1)*.19),3)
    strand(lambda u:panel(k,tau*u-pi,0),.052 if k==2 else .036,3,128)
    if k==2:
        strand(lambda u:panel(k,tau*u-pi,.066,.007),.021,6,128)
        for i in range(-23,23):
            strand(lambda u:panel(k,(i+.16+.62*u)*.063,.093,.017),.020,7,3,6)
    if k:
        for side in (-1,1):
            for a in ([.39,1.02] if k==2 else [.87]):
                stud(side*a,panel(k,a,0).z+(.39 if k==2 else .26),.17 if k==2 else .102,.116 if k==2 else .09)
grid(12,48,bridge,0,uvfn=lambda u,v:((A+(C-A)*u)/tau+.5,.83-.64*v))
for u in (0,1):
    strand(lambda v:bridge(u,v),.066,3,64)
    grid(48,3,lambda s,t:bridge(u,s,-.18*(t if u else 1-t)),3)
    strand(lambda v:bridge(u,v,-.125),.076,1,64)
grid(12,48,lambda u,v:bridge(1-u,v,-.18),1)
for a0,a1 in [(C,pi-C),(pi-A,tau+A)]:
    strand(lambda u:border(a0+(a1-a0)*u),.065,3,160)
    grid(128,3,lambda u,v:border(a0+(a1-a0)*u,0,-.17*v),3)
# Curved saddle-stitch just inside the front neckline.
for i in range(32):
    def stitch(u):
        a=-1.24+1.66*(i+.22+.57*u)/32
        return border(a,.155,.018)
    strand(stitch,.021,7,4,6)
# Two small fastenings at the raised shoulder.
for a in [.587,.851]:
    stud(a,17.92,.201,.137)
# Bind the edge of the tunic along its actual intersection with the neck.
from mathutils.bvhtree import BVHTree
cloth=[tuple(f.vertices) for f in me.polygons if me.materials[f.material_index].name.split('.')[0]=='pine']
tunic=BVHTree.FromPolygons([inv@v.co for v in me.vertices],cloth)
heights=[]
for j in range(96):
    t=j*tau/96
    p,_,_,_=tunic.ray_cast(V((1.68*sin(t),-1.68*cos(t),21)),V((0,0,-1)))
    heights.append(p.z)
def neck_edge(u,v):
    t=tau*u
    r=1.644+.153*cos(tau*v)
    j=round(u*96)
    z=sum(heights[(j+k)%96] for k in range(-4,5))/9+.042+.109*sin(tau*v)
    return V((r*sin(t),-r*cos(t),z))
materials.append(bpy.data.materials['pine'])
grid(96,12,neck_edge,len(materials)-1)
armor=bpy.data.meshes.new('Leather cuirass')
armor.from_pydata(pts,[],faces)
for m in materials:armor.materials.append(m)
uv=armor.uv_layers.new(name='Leather grain')
uv.data.foreach_set('uv',np.asarray(uvs,dtype='f').ravel())
for p,i in zip(armor.polygons,slots):
    p.material_index=i;p.use_smooth=True
armor.update()
obj=bpy.data.objects.new('Nigel • Leather cuirass',armor)
sc.collection.objects.link(obj)
obj.parent=rig
mod=obj.modifiers.new('Travel rig','ARMATURE');mod.object=rig
body=obj.vertex_groups.new(name='Body');hips=obj.vertex_groups.new(name='Hips')
for i,p in enumerate(pts):
    w=smooth((p.z-13.45)/3.9)
    if w:body.add([i],w,'REPLACE')
    if w<1:hips.add([i],1-w,'REPLACE')
# Rotate the entire sheathed weapon about the belt attachment in Stand only.
clip('Stand')
bone=rig.pose.bones['Sword']
blade=rig.pose.bones['Blade']
assert blade.parent==bone
def slope():
    d=(blade.tail-blade.head).normalized()
    return degrees(atan2(-d.z,d.y))
old=slope()
target=44
delta=M.Rotation(radians(old-target),4,'X')
pivot=bone.head.copy()+V((0,2.1,0))
turn=T(pivot)@delta@T(-pivot)
desired=turn@bone.matrix.copy()
for f in (1,61):
    sc.frame_set(f)
    bone.matrix=desired
    for prop in ['location','rotation_quaternion']:bone.keyframe_insert(data_path=prop,frame=f)
sc.frame_set(1)
print('Sheathed angle',round(old,2),'to',round(slope(),2),flush=True)
assert abs(slope()-target)<.1
def check_fit():
    dg=bpy.context.evaluated_depsgraph_get()
    posed=hero.evaluated_get(dg)
    data=posed.data
    coords=[v.co.copy() for v in data.vertices]
    def subset(names):
        groups={hero.vertex_groups[name].index for name in names}
        ids={v.index:i for i,v in enumerate(v for v in data.vertices if any(g.group in groups and g.weight>.5 for g in v.groups))}
        polys=[tuple(ids[i] for i in p.vertices) for p in data.polygons if all(i in ids for i in p.vertices)]
        assert polys
        return [coords[i] for i in ids],polys
    vertices,faces=subset(['Sword','Blade'])
    limbs={name:BVHTree.FromPolygons(*subset([name])) for name in ['Thigh.L','Shin.L','Boot.L','Hand.L','Forearm.L','Upper arm.L']}
    # Small belt adjustment only where necessary. Test the actual posed meshes, with a margin.
    def hits(d):
        blade_tree=BVHTree.FromPolygons([p+d for p in vertices],faces,epsilon=.025)
        return {name:len(blade_tree.overlap(limb)) for name,limb in limbs.items()}
    offsets=sorted((V((x*.075,y*.12,z*.105)) for x in range(-3,9) for y in range(-3,6) for z in range(-5,5)),key=lambda d:d.length_squared)
    for d in offsets:
        test=hits(d)
        if not any(test.values()):break
    else:raise ValueError('Check sword fit')
    print('Stand offset',d,'intersections',test,'lowest point',round(min(p.z for p in vertices)+d.z,2),flush=True)
    for f in (1,61):
        sc.frame_set(f)
        bone.matrix=T(d)@desired
        for prop in ['location','rotation_quaternion']:bone.keyframe_insert(data_path=prop,frame=f)
    sc.frame_set(1)
    assert abs(slope()-target)<.1
check_fit()
def sideview():snap('Seite',78,5,(0,3.8,15.2),36.4,610,700,5)
# Soft turned cuffs, with the fabric folding back inwards at the top.
def linen():
    mat=bpy.data.materials.new('Turned linen')
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value=0
    bs.inputs['Roughness'].default_value=.86
    bs.inputs['Specular IOR Level'].default_value=.22
    c=np.array([.793,.788,.74])
    mat.diffuse_color=(*c**2.2,1)
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    y,x=np.mgrid[:128,:1024]
    weave=1+.026*np.sin(x*pi/2)*np.cos(y*pi/2)+.016*np.cos(2*pi*y/3)+np.random.default_rng(16).normal(0,.026,x.shape)
    pixels=np.ones((128,1024,4),'f');pixels[:,:,:3]=weave[:,:,None]*c
    im=bpy.data.images.new('Ecru weave',1024,128,alpha=False)
    im.pixels.foreach_set(pixels.ravel());im.pack()
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-450,180)
    mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return mat
clothmat=linen()
sleeve=bpy.data.materials['enamel'].copy()
sleeve.name='Pine sleeve'
bs=sleeve.node_tree.nodes.get('Principled BSDF')
bs.inputs['Metallic'].default_value=0
bs.inputs['Roughness'].default_value=.81
bs.inputs['Specular IOR Level'].default_value=.22
me.materials.append(sleeve)
cuffs=[]
for s,side in [(1,'.L'),(-1,'.R')]:
    arm=hero.vertex_groups['Upper arm'+side].index
    group={v.index for v in me.vertices if any(g.group==arm for g in v.groups)}
    for poly in me.polygons:
        if poly.vertices[0] in group and me.materials[poly.material_index].name.split('.')[0]=='enamel':poly.material_index=len(me.materials)-1
    basis=M.Diagonal((.985,.985,.985,1.))@T((s*4.19,-.41+.23*s,19.66))@Euler((.045 if s==1 else -.09,-.149 if s==1 else .05,.036)).to_matrix().to_4x4()@M.Diagonal((.858,.899,1.076,1.))@T((-4.4*s,0,-18))
    pts=[];faces=[];slots=[];uvs=[]
    B=basis
    # Radial profile, bottom roll, cloth face, folded lip and lining.
    roll=[(-.29,-.30),(-.13,-.42),(.008,-.46),(.10,-.402),(.144,-.30),(.134,-.18),(.099,-.064),(.105,.058),(.127,.20),(.11,.312),(.07,.38),(-.005,.412),(-.11,.397),(-.206,.34),(-.29,-.30)]
    def fold(u,v,inner):
        t=tau*u
        d,h=roll[round(v*(len(roll)-1))]
        ripple=.085*sin(2*t+.45*s)+.045*sin(4*t+1.1)+.024*cos(7*t+2*h)
        r=.043*cos(4*t-2*h+s)+.022*sin(7*t+h)+d
        if inner:
            return V((s*(4.755-.055*h)+(1.445+.58*r+.12*h)*sin(t),-.075-(1.526+.58*r+.099*h)*cos(t),14.897+.74*h+.43*ripple))
        return V((s*(4.37-.054*h)+(2.126+r)*sin(t),-(2.325+r)*cos(t),16.58+.91*h+.79*ripple))
    for inner in [False,True]:
        grid(80,len(roll)-1,lambda u,v:fold(u,v,inner),int(inner))
    cuff=bpy.data.meshes.new('Rolled cuffs'+side)
    cuff.from_pydata(pts,[],faces)
    cuff.materials.append(clothmat)
    cuff.materials.append(bpy.data.materials['charcoal'])
    uv=cuff.uv_layers.new(name='Weave')
    uv.data.foreach_set('uv',np.asarray(uvs,dtype='f').ravel())
    for p,i in zip(cuff.polygons,slots):p.use_smooth=True;p.material_index=i
    cuff.update()
    part=bpy.data.objects.new('Sleeve folds'+side,cuff)
    sc.collection.objects.link(part)
    part.parent=rig
    part.vertex_groups.new(name='Upper arm'+side).add(list(range(len(pts))),1.,'REPLACE')
    mod=part.modifiers.new('Travel rig','ARMATURE');mod.object=rig
    cuffs.append(part)
def detail():snap('Leder',12,4,(0,-1,18.55),15,752,552,9)
if check:
    detail()
    portrait('Nigel')
else:
    bpy.ops.object.select_all(action='DESELECT')
    for item in (rig,hero,obj,*cuffs):item.select_set(True)
    bpy.context.view_layer.objects.active=rig
    portrait('Nigel')
    sc.frame_start=1;sc.frame_end=61
    sc.render.filepath=str(out/'stand_')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)
    detail()
    sideview()
    snap('Spiel',45,30,(0,0,15.62),36.4,544,700,7)
    snap('Schulter',55,24,(1,-.8,19.5),12,580,420,5)
    clip('Run',6)
    snap('Lauf',-26,9,(0,0,15.62),37.4,544,700,5)
    clip('Slash',21)
    snap('Schlag',45,30,(-3,-5.5,15.2),59.8,780,528,6)

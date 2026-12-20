"""Outfit study based on the user illustration. Run on friday01/Nigel.blend."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/outfit01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
parts=[o for o in sc.objects if o.type=='MESH' and o.parent==rig and o.name!='Carried barrel' and not o.name.startswith('Hit fleck')]
hero=max(parts,key=lambda o:len(o.data.vertices))
me=hero.data
ad=rig.animation_data
sides=[(1,'.L'),(-1,'.R')]
T=M.Translation
def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)
def joint(n):return rig.data.bones[n].head_local.copy()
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

def rx(a):return M.Rotation(radians(a),4,'X')
def ry(a):return M.Rotation(radians(a),4,'Y')
def rz(a):return M.Rotation(radians(a),4,'Z')
def frame(x,y,z):return M((x,y,z)).transposed().to_4x4()
S=M.Diagonal((.985,.985,.985,1.))
def tr(pivot,delta,rot,scale):
    return S@T(V(pivot)+V(delta))@Euler(rot).to_matrix().to_4x4()@M.Diagonal((*scale,1.))@T(-V(pivot))
pack=tr((0,0,12),(-.09,-.22,1.14),(.089,0,.043),(.925,.94,1.068))
def label(m):return m.name.split('.')[0]
def assign(v,p):
    d=p-v.co
    for block in me.shape_keys.key_blocks:block.data[v.index].co+=d
    v.co=p
def index_mesh():
    groups={g.index:g.name for g in hero.vertex_groups}
    bones=[groups[max(v.groups,key=lambda a:a.weight).group] if v.groups else '' for v in me.vertices]
    region={}
    for f in me.polygons:
        n=bones[f.vertices[0]]
        mat=label(me.materials[f.material_index])
        if n.startswith(('Boot','Shin')) and mat!='linen':k='boot'
        elif mat=='linen':k='pants'
        elif n.startswith('Upper arm'):k='sleeve'
        elif n=='Pack':k='pack'
        elif mat in ('pine','jade'):k='tunic'
        else:continue
        region.setdefault((k,mat),[]).append(f.index)
    return region
def points(group):
    return {i for k in group for i in me.polygons[k].vertices}
regions=index_mesh()
check='--check' in sys.argv

# Dye copies of the packed maps. Boot and pack leather share the original dye with the gloves.
def dye(old,name,hue,rough=.76,grain=1.,scuffs=0.):
    m=old.copy()
    m.name=name
    col=np.array(tuple(bytes.fromhex(hue)),dtype=np.float32)/255
    m.diffuse_color=(*col**2.2,1)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Specular IOR Level'].default_value=.26
    tex=next((node for node in m.node_tree.nodes if node.type=='TEX_IMAGE'),None)
    if tex:
        oldimg=tex.image
        W,H=oldimg.size
        pixels=np.zeros((H,W,4),dtype='f')
        oldimg.pixels.foreach_get(pixels.ravel())
        lum=np.mean(pixels[:,:,:3],axis=2)
        value=1.+grain*(lum/max(.01,np.median(lum))-1.)
        y,x=np.mgrid[:H,:W]/np.array([H,W])[:,None,None]
        if scuffs:
            rng=np.random.default_rng(42+len(name))
            for k in range(34):
                u,v=rng.uniform(.04,.96,2)
                value+=scuffs*rng.uniform(.24,1)*np.exp(-((x-u)/rng.uniform(.007,.036))**2-((y-v+(x-u)*rng.uniform(-1.35,1.35))/.0032)**2)
        if name in ('Cloud blue lining','Lower turn'):
            value+=.044*np.cos(9*x*tau+5*y)+.037*np.cos(7*x*tau-6*y)
            value-=.12*np.exp(-((y-.476-.022*np.sin(7*x*tau))/.052)**2)
            value+=.064*np.exp(-((y-.68)/.092)**2)
        pixels[:,:,:3]=np.clip(value[:,:,None]*col,0,1)
        img=bpy.data.images.new(name+' grain',W,H,alpha=False)
        img.pixels.foreach_set(pixels.ravel());img.pack()
        tex.image=img
    return m
dyes={}
for kind,mat,name,col,rough,amount,scuff in [
        ('pants','linen','Slate twill','8899B0',.85,.88,0),
        ('tunic','pine','Deep spruce','215453',.82,.9,0),
        ('tunic','jade','Woven hem','3C8079',.83,.8,0),
        ('sleeve','Pine sleeve','Spruce sleeve','36766D',.84,.93,0),
        ('sleeve','charcoal','Shadowed linen','536583',.87,.88,0),
        ('boot','oak','Oiled calfskin','995935',.68,.78,.11),
        ('boot','leather','Cognac toe','8D4F2C',.66,.77,.21),
        ('boot','cord','Bridle leather','6A3620',.72,.82,.08),
        ('boot','edge','Rubbed edges','BD7649',.69,1.,0),
        ('pack','oak','Russet hide','8D4930',.71,.66,.08),
        ('pack','leather','Pack pocket','773A24',.76,.7,.07),
        ('pack','bag','Soft leather','975132',.70,.69,.1)]:
    group=regions[kind,mat]
    old=me.materials[me.polygons[group[0]].material_index]
    new=dye(old,name,col,rough,amount,scuff)
    dyes[kind,mat]=new
    slot=len(me.materials);me.materials.append(new)
    for k in group:me.polygons[k].material_index=slot
for ob in parts:
    if ob==hero:continue
    for i,mat in enumerate(ob.data.materials):
        if label(mat)=='pine':ob.data.materials[i]=dyes['tunic','pine']
        if ob.name=='Pack flap' and label(mat)=='bag':ob.data.materials[i]=dyes['pack','bag']
# Increase the sampling density of flexible cloth only. Keep the existing binding and morph maps.
sel=points(regions['pants','linen'])
for k in ('oak','leather','bag'):
    sel.update(points(regions['pack',k]))
bpy.ops.object.select_all(action='DESELECT')
hero.select_set(True);bpy.context.view_layer.objects.active=hero
hero.active_shape_key_index=0
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_mode(type='VERT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
for j in sel:me.vertices[j].select=True
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=2,smoothness=0.)
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
me.update()
groups={g.index:g.name for g in hero.vertex_groups}
bones=[groups[max(v.groups,key=lambda a:a.weight).group] if v.groups else '' for v in me.vertices]
regions={}
for f in me.polygons:
    regions.setdefault(label(me.materials[f.material_index]),[]).append(f.index)
print('INFO new topology',len(me.vertices),len(regions['Slate twill']),flush=True)

# Shape short diagonal folds over the boot rim, gathering at the side of each knee.
def gauss(n):return exp(-n*n)
def pleat(t):
    return .95*gauss((t-.182)/.216)-.72*gauss((t+.04)/.141)
offsets={}
for i in points(regions['Slate twill']):
    v=me.vertices[i]
    p=v.co.copy()
    s=1 if p.x>0 else -1
    z=p.z
    if z>11.94 or z<7.36:continue
    x=s*p.x-2.67+.26*(z-7.9)
    y=p.y+.91*s+.04*(z-8.5)
    a=atan2(x,-y)
    side=sin(a);front=cos(a)
    w=smooth((z-7.39)/.44)*smooth((11.93-z)/1.07)
    top=10.09+.13*s-.47*side+.26*front
    arc=8.91+.48*side+.14*front-.1*s
    wrinkle=.149*pleat(z-top)*(.21+.8*gauss((side-.36)/.75))*smooth((front+.32)/.44)
    wrinkle+=.148*pleat(z-arc)*(.26+.82*gauss((side-.56)/.56))*smooth((front+.6)/.61)
    wrinkle+=.145*pleat(z-8.27+.23*side-.12*front+.07*s)*(.92-.18*front)
    wrinkle+=.082*pleat(z-8.01-.18*side)*smooth(.3-front)
    wrinkle+=.117*pleat(z-9.60+.49*side-.07*s)*smooth(-front)
    wrinkle+=.125*gauss((z-8.02)/.28)+.07*gauss((z-10.)/1.09)
    wrinkle+=.048*sin(5*a+.7*z)*gauss((z-9.22)/1.1)
    offsets[i]=w*wrinkle*V((s*side,-front,0))
links={i:set() for i in offsets}
for k in regions['Slate twill']:
    face=me.polygons[k].vertices
    for i in face:
        if i in links:links[i].update(j for j in face if j!=i and j in links)
for step in range(2):
    offsets={i:.62*d+.38*sum((offsets[j] for j in links[i]),V())/max(1,len(links[i])) for i,d in offsets.items()}
for i,d in offsets.items():assign(me.vertices[i],me.vertices[i].co+d)
# A bit of slack in the skirt below the belt. Preserve the boot clearance and hem length.
invbody=tr((0,0,12),(0,0,1.14),(.089,0,.043),(.907,.918,1.088)).inverted()
for k in ('Deep spruce','Woven hem'):
    for i in points(regions[k]):
        v=me.vertices[i]
        p=invbody@v.co
        w=smooth((13.-p.z)/1.2)
        if w<.001:continue
        a=atan2(p.x,-p.y)
        d=.065*sin(6*a+.32)+.032*sin(9*a-.3)
        assign(v,v.co+w*V((d*sin(a),-d*cos(a),.068*sin(3*a+.26)+.039*sin(7*a+.2))))

# Two overlapping turns of blue-grey fabric, compressing on the inside of the elbow.
old=bpy.data.objects['Sleeve folds.L'].data.materials[0]
cuff=dye(old,'Cloud blue lining','A0AEC3',.87,1.08)
lower=dye(old,'Lower turn','8293AF',.86,1.08)
for s,side in sides:
    basis=tr((4.4*s,0,18),(-.21*s,-.41+.23*s,1.66),(.045 if s==1 else -.09,-.149 if s==1 else .05,.036),(.858,.899,1.076))
    inv=basis.inverted()
    arm='Upper arm'+side
    for i in points(regions['Spruce sleeve']):
        if bones[i]!=arm:continue
        v=me.vertices[i];p=inv@v.co
        w=smooth((18.94-p.z)/2.13)
        a=atan2(p.x-4.37*s,-p.y)
        r=.051*sin(5*a+.65*p.z+s)+.055*cos(3*a-.34*p.z)
        p.z-=w*(.36+.116*s*sin(a)+.082*cos(3*a+.26))
        fit=smooth((17.56-p.z)/1.35)
        p.x+=w*(.08*s+r*sin(a))-.129*fit*(p.x-4.37*s)
        p.y-=w*r*cos(a)+.127*fit*p.y
        assign(v,basis@p)
    ob=bpy.data.objects['Sleeve folds'+side]
    ob.data.materials[0]=cuff;ob.data.materials[1]=lower
    lining=bpy.data.objects['Sleeve lining'+side]
    lining.data.materials[0]=dyes['sleeve','charcoal']
    profile=[(-.36,-.35),(-.21,-.51),(-.047,-.56),(.075,-.51),(.127,-.38),(.126,-.23),(.074,-.07),(.084,.06),(.123,.27),(.106,.416),(.06,.49),(-.027,.54),(-.15,.496),(-.26,.42),(-.36,-.35)]
    assert len(ob.data.vertices)==2*15*81
    for i,v in enumerate(ob.data.vertices):
        inner=i>=15*81
        a=tau*(i%81)/80
        dr,h=profile[(i//81)%15]
        sa=sin(a)*s
        ripple=.091*sin(2*a+.42*s)+.047*cos(4*a+s+h)+.038*sin(6*a-.25*s)
        ripple+=.045*sin(a+.45*s)
        r=dr+.052*cos(3*a-.68*h+s)+.025*sin(6*a+.7*h)
        if not inner:
            x=(4.46-.129*h)*s+(2.07+r+.103*h)*sin(a)
            y=-.035-(2.234+r+.08*h)*cos(a)
            z=16.25+1.02*h+ripple-.185*sa
        else:
            x=(4.67-.146*h)*s+(1.757+.85*r+.26*h)*sin(a)
            y=-.047-(1.893+.85*r+.255*h)*cos(a)
            z=15.32+1.068*h+.79*ripple+.058*sa-.066*cos(a)
        v.co=basis@V((x,y,z))
    ob.data.update()
    # Make the inner edge disappear into the lining as the elbow bends.
    for i,v in enumerate(lining.data.vertices):
        p=inv@v.co
        w=smooth((16.04-p.z)/.96)
        p.x+=w*.047*(p.x-s*4.74);p.y+=.047*p.y*w
        v.co=basis@p
    lining.data.update()

# Soften the leather between the attachment points. Keep the high opening and Friday's exit clear.
ip=pack.inverted()
def bag(co,flap=False):
    p=ip@co
    x,y,z=p
    u=x/3.55
    front=smooth((y-3.35)/1.92)
    bottom=smooth((16.51-z)/2.38)
    side=smooth((abs(x)-2.54)/1.13)
    # The bag has weight between the straps. The top has a small crease over each fastening.
    valley=gauss((abs(u)-.569)/.132)
    rise=gauss((z-18.92)/1.41)
    free=.33+.67*(1-valley)
    p.z+=front*(.123*u-.195*(1-u*u)*free+.063*sin(5*u+.44))
    p.z-=.18*gauss((z-13.27)/.84)*(.88-u*u+.13*sin(3*u))
    p.x+=.083*sin(.87*(z-14.14))+.038*cos(1.63*y+.65*z)
    p.x+=copysign(side*.088*sin((z-14.5)*2.02+.83*y+1.64*u),x)
    p.y+=front*(.17*(1.-u*u)*free+.08*sin(4*u-.27)-.095*valley)
    p.y+=front*bottom*free*(.10*sin((z-14.1)*4.3+1.23*u)+.051*cos(8*u-1.6*z))
    p.z+=rise*(.088*sin(5*u-1.1)+.048*sin(8*u+1.2*y)-.15*valley*front)
    if flap:
        wrinkle=.098*gauss((z-17.45+.73*u)/.74)*sin(9*u+.91*z)
        p.y+=front*free*wrinkle
        p.z+=.083*free*sin(6*u+.3)*gauss((z-16.56)/.86)
    return pack@p
for i,b in enumerate(bones):
    if b=='Pack':assign(me.vertices[i],bag(me.vertices[i].co))
lid=bpy.data.objects['Pack flap']
for v in lid.data.vertices:v.co=bag(v.co,True)
lid.data.update()
me.update()
bpy.context.view_layer.update()

# Check the fitted folds against each animated ear surface in the overhead poses.
regions={}
for f in me.polygons:
    i=f.vertices[0];b=bones[i]
    if b=='Head' and label(me.materials[f.material_index]) in ('skin','rose'):
        regions.setdefault('ears',[]).append(tuple(f.vertices))
    if b.startswith('Upper arm'):
        regions.setdefault(b,[]).append(tuple(f.vertices))
# Separate the ear shell and its inner fold from the cheek and eyelid geometry.
adj={}
for f in regions['ears']:
    for i in f:adj.setdefault(i,set()).update(f)
earids=set()
while adj:
    chain=[next(iter(adj))]
    for i in chain:
        if i in adj:chain.extend(adj.pop(i))
    x=[abs(me.vertices[i].co.x) for i in chain]
    if min(x)>2.24 and max(x)>4.22:earids.update(chain)
regions['ears']=[f for f in regions['ears'] if f[0] in earids]
assert regions['ears']
class Piece:
    def __init__(self,mesh,faces):
        self.ids=sorted(set(i for f in faces for i in f))
        loc={j:k for k,j in enumerate(self.ids)}
        self.faces=[[loc[i] for i in f] for f in faces]
        self.mesh=mesh
        self.refresh()
    def refresh(self):
        self.v=np.array([(*self.mesh.vertices[i].co,1) for i in self.ids],dtype=np.float32).T
    def coords(self,m):return (np.asarray(m,dtype=np.float32)[:3]@self.v).T
    def tree(self,m):return BVHTree.FromPolygons(self.coords(m).tolist(),self.faces)
pieces={n:Piece(me,faces) for n,faces in regions.items()}
for obj in parts:
    if obj.name.startswith('Sleeve folds'):pieces['Cuff'+obj.name[-2:]]=Piece(obj.data,[tuple(f.vertices) for f in obj.data.polygons])
def shaped(n,prop,m):
    region=pieces[n]
    posed=region.v.copy()
    posed[:3]+=offsets[prop]*m[prop]
    tr=np.asarray(m['Head' if n=='ears' else n],dtype=np.float32)[:3]
    return BVHTree.FromPolygons((tr@posed).T.tolist(),region.faces)
def contact(m):
    ear=shaped('ears','Ear sweep',m)
    r={}
    for s,side in sides:
        for n in ('Upper arm','Cuff',):
            b=('Upper arm' if n=='Cuff' else n)+side
            r[n+side]=len(ear.overlap(shaped(b,'Sleeve lift'+side,m) if n=='Upper arm' else pieces[n+side].tree(m[b])))
    return r
offsets={}
for n,prop in [('ears','Ear sweep'),('Upper arm.L','Sleeve lift.L'),('Upper arm.R','Sleeve lift.R')]:
    key=me.shape_keys.key_blocks[prop]
    offsets[prop]=np.asarray([key.data[i].co-me.vertices[i].co for i in pieces[n].ids],dtype=np.float32).T
for name in ('Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown'):
    hits={}
    for i in range(1,action(name)+1):
        m=pose(i)
        m.update({prop:rig[prop] for prop in offsets})
        for n,val in contact(m).items():
            if val:hits.setdefault(n,[]).append(i)
    print('INFO',name,'intersections',hits,flush=True)

if not check:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'friday01'/(name+'.json'),out/(name+'.json'))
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
action('Stand')
snap('Nigel',1,22,6,(0,0,16.3),37.6,496,588)
snap('Rucksack',1,-139,11,(0,3,17),21,450,412)
snap('Kleidung',1,-35,7,(-1,-1,18),20,546,454)
snap('Stiefel',1,-24,8,(0,0,8),19,490,456)
action('Walk')
snap('Gehen',17,39,12,(0,0,15),35,420,461)
action('Carry')
snap('Tragen',1,54,10,(0,0,19),34,424,492)
action('Slash')
snap('Schlag',20,39,22,(0,-4,15),43,584,470)


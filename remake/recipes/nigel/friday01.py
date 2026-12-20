"""Friday in the pack and a lower silver scabbard. Open belt01/Nigel.blend."""
from pathlib import Path
import bpy,sys,numpy as np
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/friday01'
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
g={g.index:g.name for g in hero.vertex_groups}
bones=[g[max(v.groups,key=lambda a:a.weight).group] if v.groups else '' for v in me.vertices]
def rx(a):return M.Rotation(radians(a),4,'X')
def ry(a):return M.Rotation(radians(a),4,'Y')
def rz(a):return M.Rotation(radians(a),4,'Z')
def frame(x,y,z):return M((x,y,z)).transposed().to_4x4()
S=M.Diagonal((.985,.985,.985,1.))
def tr(pivot,delta,rot,scale):
    return S@T(V(pivot)+V(delta))@Euler(rot).to_matrix().to_4x4()@M.Diagonal((*scale,1.))@T(-V(pivot))
sword=tr((3.75,-1,13.4),(-.377,.08,1.22),(.074,.05,.045),(1,1,1))
guard=sword@V((3.75,-1.08,13.42))
axis=(sword.to_3x3()@V((.02,.85,-.54))).normalized()
edge=(sword.to_3x3()@V((0,.54,.85))).normalized()
flat=axis.cross(edge).normalized()
origin=guard-axis*2.08
bladebasis=frame(flat,axis,edge)
# Fit a full-width blade and sheath around the accepted grip.
# +X faces out, +Y runs down to the point, +Z follows the guard.
import bmesh
before=guard.copy()
oldaxis=axis.copy()
offset=rz(-2)@rx(9.2)@M.Rotation(-.12,4,axis)
guard+=V((.32,2.45,-1.30))
bladebasis=offset@bladebasis
axis=offset@axis;flat=offset@flat;edge=offset@edge
origin=guard-axis*2.08
case0=T(guard)@bladebasis
clipnames=('Stand','Walk','Run','Jump','Slash','Hit','Sleep','Death','ClimbUp','ClimbDown','Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown')
check='--check' in sys.argv
def fmt(v):return tuple(round(x,2) for x in v)


pack=tr((0,0,12),(-.09,-.22,1.14),(.089,0,.043),(.925,.94,1.068))
def pnt(x,y,z):return pack@V((x,y,z))

def surface(name,rgb,rough,metal=0.):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1);m.roughness=rough;m.metallic=metal
    m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb,1)
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metal
    return m
def slot(m):
    me.materials.append(m)
    return len(me.materials)-1
silver=slot(surface('Soft silver',(.63,.721,.805),.39,.38))
edge=slot(surface('Silver seams',(.33,.391,.50),.45,.43))
iron=slot(surface('Blued chape',(.034,.031,.061),.41,.4))
black=slot(surface('Blackened edging',(.016,.012,.026),.48,.21))
old={i:m.name.split('.')[0] for i,m in enumerate(me.materials)}
local=case0.inverted()
for f in me.polygons:
    i=f.vertices[0]
    if bones[i]!='Sword':continue
    name=old[f.material_index]
    y=(local@f.center).y
    if y>12.50:f.material_index=iron if name=='Silver bevel' else black
    elif name=='Oxblood' and y>1.3:f.material_index=silver
    elif name=='Seam':f.material_index=edge
me.update()

def components():
    adj={}
    for f in me.polygons:
        if bones[f.vertices[0]]=='Pack':
            for i in f.vertices:adj.setdefault(i,set()).update(f.vertices)
    inv=pack.inverted()
    while adj:
        chain=[next(iter(adj))]
        for i in chain:
            if i in adj:chain.extend(adj.pop(i))
        ids=sorted(set(chain))
        pts=np.asarray([inv@me.vertices[j].co for j in ids])
        yield ids,pts.min(axis=0),pts.max(axis=0)

# Give the old solid top a recessed, rounded inner lip. Close the lid with a separate leather shell.
materials={m.name.split('.')[0]:m for m in me.materials}
lining=surface('Deep suede',(.047,.012,.005),.92)
thread=surface('Waxed thread',(.45,.19,.055),.82)
def flap_point(u,v):
    # v runs from the hinge over the top and down to the near edge.
    a=abs(u)
    hood=smooth((-u-.51)/.47)
    w=smooth((v-.26)/.64)
    x=u*(3.52+.18*sin(pi*v)+.095*hood*w-.20*smooth((v-.86)/.14))
    if v<.25:
        q=v/.25
        y=2.1+1.93*q;z=19.44+.63*sin(q*pi/2)
    elif v<.61:
        q=(v-.25)/.36*pi/2
        y=4.03+1.60*sin(q);z=18.40+1.67*cos(q)
    else:
        q=(v-.61)/.39
        y=5.63-.052*q;z=18.40-2.27*q
    y+=(-.31*a**4+.33*hood+.053*cos(4*u))*w
    z+=(-.46*a**3+.14*hood)*(1-w)+w*(.18*a*a+1.03*a**6+.34*hood)
    z-=.075*cos(4*u)*w
    z-=.25*a**4*(1-hood)*sin(pi*v)
    y+=.043*sin(11*u+v)*sin(v*pi)**2
    return V((x,y,z))
def outer(u,v):
    along=flap_point(u+.0001,v)-flap_point(u-.0001,v)
    across=flap_point(u,v+.0001)-flap_point(u,v-.0001)
    return along.cross(across).normalized()
def lid(u,v,depth):
    return pack@(flap_point(u,v)+depth*outer(u,v))
def modify(i,p):
    q=pack@p
    for shape in me.shape_keys.key_blocks:shape.data[i].co=q
    me.vertices[i].co=q
invpack=pack.inverted()
ids_inner=set()
for ids,lo,hi in components():
    main=lo[2]<13.1
    front=13.1<lo[2]<13.4
    oldlid=lo[2]>16 and hi[2]>19
    rim=len(ids)>1100
    strap=14.32<lo[2]<14.5 and hi[2]>18
    if not any((main,front,oldlid,rim,strap)):continue
    for i in ids:
        v=invpack@me.vertices[i].co
        x,y,z=v
        if main or front:
            k=smooth((z-16.05)/2.8)
            v.y-=k*(.66 if front else .46)*smooth((y-1.6)/2.7)
            v.x*=1.-.037*k
            v.z-=.22*k
        elif oldlid:
            # The inset gusset under the flap is lined with dark suede.
            v=V((x*.95,3.78+(y-4.42)*.78,17.97+.755*(z-17.92)))
            ids_inner.add(i)
        elif rim:
            v.x*=.85;v.y-=1.23;v.z-=.04
        elif strap:
            v.y+=.179*smooth((z-16.25)/1.52)
        modify(i,v)
ma=slot(lining)
for f in me.polygons:
    if f.vertices[0] in ids_inner:f.material_index=ma
me.update()
vv=[];ff=[];mm=[]
def grid(rows,mat,wrap=False):
    first=len(vv)
    n=len(rows[0])
    for row in rows:vv.extend(row)
    for k in range(len(rows)-1):
        for j in range(n if wrap else n-1):
            a=first+n*k+j;b=first+n*k+(j+1)%n
            ff.append((a,b,b+n,a+n));mm.append(mat)
    return first
U=64;L=54
outergrid=[[lid(2*i/U-1,j/L,0.) for i in range(U+1)] for j in range(L+1)]
innergrid=[[lid(2*i/U-1,j/L,-.185) for i in range(U+1)] for j in range(L+1)]
grid(outergrid,0)
start=grid(innergrid,1)
for j in range(L*U,L*U*2):ff[j]=tuple(reversed(ff[j]))
border=[*range(U)]+[i*(U+1)+U for i in range(L)]+[L*(U+1)+i for i in range(U,0,-1)]+[i*(U+1) for i in range(L,0,-1)]
for a,b in zip(border,border[1:]+border[:1]):
    ff.append((b,a,a+start,b+start));mm.append(2)
def cord(track,width,mat):
    rows=[]
    for j,c in enumerate(track):
        direction=(track[min(len(track)-1,j+1)]-track[max(0,j-1)]).normalized()
        if not j:normal=direction.orthogonal().normalized()
        normal=(normal-normal.dot(direction)*direction).normalized()
        cross=direction.cross(normal)
        rows.append([c+width*(cos(a*tau/10)*normal+sin(a*tau/10)*cross) for a in range(10)])
    grid(rows,mat,True)
for s in (-1,1):
    cord([lid(s,j/L,-.09) for j in range(L+1)],.099,2)
cord([lid(2*i/U-1,1.,-.092) for i in range(U+1)],.105,2)
for i in range(36):
    cord([lid(-.953+(i+t)/36*1.906,.971,.004) for t in (.11,.43,.75)],.021,3)
for s in (-1,1):
    for j in range(33):
        cord([lid(s*.949,(j+t)*.93/33,.006) for t in (.1,.45,.78)],.020,3)
lidmesh=bpy.data.meshes.new('Folded pack flap')
lidmesh.from_pydata(vv,[],ff)
for mat in (materials['bag'],lining,materials['cord'],thread):lidmesh.materials.append(mat)
for f,mat in zip(lidmesh.polygons,mm):
    f.material_index=mat;f.use_smooth=True
uv=lidmesh.uv_layers.new(name='Leather grain')
for loop in lidmesh.loops:
    i=loop.vertex_index
    if i<2*start:
        row,col=divmod(i%start,U+1)
        st=(.08+.84*col/U,.945-.92*row/L)
    else:
        p=invpack@vv[i]
        st=(.5+p.x*.15,.1*(p.z+p.y))
    uv.data[loop.index].uv=st
lidmesh.update()
flap=bpy.data.objects.new('Pack flap',lidmesh)
sc.collection.objects.link(flap)
flap.parent=rig
flap.vertex_groups.new(name='Pack').add(list(range(len(vv))),1.,'REPLACE')
flap.modifiers.new('Follow pack','ARMATURE').object=rig
parts.append(flap)

# Centreline from under the flap, high on the side opposite the scabbard.
path=[(-2.65,4.05,19.09),(-3.48,4.34,19.19),(-4.02,4.72,19.02),
      (-4.46,5.06,18.68),(-4.86,5.26,18.32),(-5.13,5.39,17.90),
      (-5.25,5.50,17.49),(-5.27,5.59,17.04),(-5.15,5.68,16.58),
      (-4.97,5.77,16.11),(-4.92,5.88,15.53),(-5.10,5.98,14.89)]
centres=[pnt(*v) for v in path]
N=len(centres)-1
def centre(t):
    j=max(0,min(N-1,int(t)))
    u=t-j
    a,b,c,d=[centres[max(0,min(N,k))] for k in (j-1,j,j+1,j+2)]
    return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u*u*u)
def tangent(t):
    return (centre(t+.002)-centre(t-.002)).normalized()
names=['Friday.%02d'%j for j in range(N)]
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
parent=rig.data.edit_bones['Pack']
for j,n in enumerate(names):
    bone=rig.data.edit_bones.new(n)
    bone.head=centres[j];bone.tail=centres[j+1];bone.parent=parent
    if j:bone.use_connect=True
    parent=bone
bpy.ops.object.mode_set(mode='OBJECT')
# Parallel-transport the cross section, keeping the arrowhead broadside to the back.
verts=[];faces=[];slots=[];weights=[]
def section(t,wide,deep,wings=0):
    direction=tangent(t)
    across=direction.cross(V((0,1,0))).normalized()
    normal=direction.cross(across).normalized()
    location=centre(t)
    j=int(t+.5);blend=smooth(t-j+.5)
    def clamp(k):return max(0,min(N-1,k))
    for k in range(20):
        a=tau*k/20
        x=cos(a);y=sin(a)
        pt=location+across*wide*x+normal*deep*y-direction*wings*x*x
        verts.append(pt)
        weights.append((clamp(j-1),clamp(j),blend))
    if len(verts)>20:
        for i in range(20):
            a=len(verts)-40+i;b=len(verts)-40+(i+1)%20
            faces.append((a,b,b+20,a+20))
            slots.append(0 if t<9.5 else (2 if i in (0,9,10,19) else 1))
for t in np.linspace(0,9.52,49):
    r=.165-.05*(t/9.52)+.014*cos(t*.62)
    section(float(t),r,r)
for row in [(9.62,.16,.12,.028),(9.71,.30,.124,.20),(9.78,.44,.113,.39),
            (9.84,.456,.107,.40),(9.91,.427,.126,.31),(10.02,.37,.132,.18),
            (10.3,.277,.118,.09),(10.64,.144,.082,.022),(10.90,.052,.044,0),(11.,.008,.007,0)]:
    section(row[0],row[1]*.92,row[2],row[3]*.87)
faces.extend([tuple(reversed(range(20))),tuple(range(len(verts)-20,len(verts)))])
slots.extend([0,1])
data=bpy.data.meshes.new('FridayTail')
data.from_pydata(verts,[],faces)
for mat in (surface('Midnight violet',(.028,.014,.056),.50),surface('Plum velvet',(.057,.025,.11),.47),surface('Violet edge',(.099,.047,.155),.48)):
    data.materials.append(mat)
for f,ma in zip(data.polygons,slots):
    f.use_smooth=True;f.material_index=ma
data.update()
tail=bpy.data.objects.new('FridayTail',data)
sc.collection.objects.link(tail)
tail.parent=rig
groups=[tail.vertex_groups.new(name=n) for n in names]
for i,(a,b,w) in enumerate(weights):
    groups[a].add([i],1.-w,'REPLACE')
    groups[b].add([i],w,'ADD')
tail.modifiers.new('Follow Friday','ARMATURE').object=rig
parts.append(tail)

def tilt(m,name,i,end):
    old=m['Sword']@case0
    hip=m['Hips']
    pin=old@V((0,2.46,0))
    direction=(hip.inverted()@old).to_3x3().col[1]
    slope=degrees(atan2(-direction.z,direction.y))
    delta=max(0.,min(34.,(58.-slope)*.82))
    if name=='Run':delta=min(delta,27.)
    if name in ('Sleep','Death'):delta=0. if name=='Sleep' else delta*(1-smooth((i-1)/13))
    if name=='Jump':delta=min(34.,delta)
    # Keep clearance at the floor during a deep crouch.
    def turned(deg):
        axis=hip.to_3x3().col[0].normalized()
        return T(pin)@M.Rotation(-radians(deg),4,axis)@T(-pin)@old
    if delta<=.001:return
    def low(c):
        return min((c@V((0,y,z))).z for y,z in [(15.16,0),(14.38,-.69),(12.47,-1.11)])
    if low(turned(delta))<.38:
        a,b=0.,delta
        for _ in range(10):
            mid=(a+b)*.5
            if low(turned(mid))<.38:b=mid
            else:a=mid
        delta=a
    m['Sword']=turned(delta)@local
    if name!='Slash':m['Blade']=m['Sword']
def wag(m,name,i,end):
    parent=m['Pack']
    root=parent@centres[0]
    t=i-1
    loop=name in ('Stand','Walk','Run','Carry','CarryWalk','ClimbUp','ClimbDown','Sleep')
    amp={'Stand':.40,'Carry':.44,'Walk':1.05,'CarryWalk':.92,'Run':1.14,'ClimbUp':.87,'ClimbDown':.87}.get(name,.54)
    for j,n in enumerate(names):
        u=(j+.5)/N
        phase=t/(end-1)*tau-1.72*u
        stroke=phase if loop else (t/55*tau-1.62*u)
        swing=amp*(11*sin(stroke)+4*sin(2*stroke+.5))
        lift=amp*(4+5*sin(2*stroke-.35))
        flick=amp*13*sin(stroke-.84)
        if name in ('Jump','CarryJump'):
            lift+=30*sin(pi*max(0,t-6*u)/60)**2
            swing+=14*sin(2*stroke)*sin(pi*t/60)
        if name in ('PickUp','Throw','PutDown','Hit','Slash','Death'):
            f=smooth((t-4*u)/8)*(1-smooth((t-end+12)/10))
            if name=='Slash':swing+=f*37*sin((t-8*u)*.152)
            if name=='Hit':lift+=f*24*sin((t-5*u)*.18)
            if name=='Death':
                f=smooth((t-20-4*u)/14)
                lift=lift*(1-f)-25*f;swing*=1-f;flick*=1-f
        base=centres[j+1]-centres[j]
        damp=smooth((j+.2)/3.7)
        orient=ry((swing+flick*u*u)*damp)@rx(lift*damp)
        vec=parent.to_3x3()@(orient.to_3x3()@base)
        if name=='Sleep':
            # Curve sideways over the floor while the pack is resting on it.
            vec=V((-cos(.23*j),-sin(.23*j),0))*base.length
            vec.z=.21+.30*smooth((j-7)/2)-root.z
            if j<2:vec.z=max(-.24,.22-root.z)
            vec.normalize();vec*=base.length
        turn=(parent.to_3x3()@base).rotation_difference(vec).to_matrix().to_4x4()
        m[n]=T(root)@turn@parent.to_3x3().to_4x4()@T(-centres[j])
        root+=vec
def edit(name):
    end=action(name)
    seq=[]
    joints=['Sword',*names]
    if name=='Slash':joints.append('Blade')
    for i in range(1,end+1):
        m=pose(i)
        tilt(m,name,i,end)
        wag(m,name,i,end)
        seq.append(m)
    last={}
    for i,m in enumerate(seq):
        for n in joints:
            pb=rig.pose.bones[n];rest=pb.bone.matrix_local
            mat=rest.inverted()@m[pb.parent.name].inverted()@m[n]@rest
            q=mat.to_quaternion()
            if i:q.make_compatible(last[n])
            last[n]=q.copy()
            pb.rotation_quaternion=q
            pb.keyframe_insert(data_path='rotation_quaternion',frame=i+1)
            if n not in names:
                pb.location=mat.to_translation()
                pb.keyframe_insert(data_path='location',frame=i+1)
    m=pose(1)
    d=(m['Sword']@case0).to_3x3().col[1]
    print('INFO',name,'slope',round(degrees(atan2(-d.z,d.y)),2),flush=True)
    err=0.;low=99.
    for i,expected in enumerate(seq,1):
        m=pose(i)
        for b in ('Sword','Blade','Pack','Hand.L','Hand.R',names[-1]):
            err=max(err,float(np.max(np.abs(np.asarray(m[b])-np.asarray(expected[b])))))
        low=min(low,(m['Sword']@case0@V((0,15.15,0))).z)
    print('INFO verified',name,'max error',err,'tip z',round(low,3),flush=True)
    assert err<.001 and low>0.,name

rig['FridayInPack']=True
rig.id_properties_ui('FridayInPack').update(description='Friday ist im Rucksack. Ausschalten, sobald sie herausfliegt.')
for attr in ('hide_render','hide_viewport'):
    driver=tail.driver_add(attr).driver
    v=driver.variables.new();v.name='inside';v.type='SINGLE_PROP'
    v.targets[0].id=rig;v.targets[0].data_path='["FridayInPack"]'
    driver.expression='1 - inside'
def show(state):
    rig['FridayInPack']=state;rig.update_tag()
    sc.frame_set(sc.frame_current)
    assert tail.hide_render==tail.hide_viewport== (not state)
    assert not flap.hide_render

for name in clipnames:
    edit(name)
    for state in (False,True):show(state)
print('INFO All tail switches verified',flush=True)
if not check:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'belt01'/(name+'.json'),out/(name+'.json'))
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
snap('Freitag',1,-145,12,(-1,3,18),17.5,554,460)
snap('Seite',1,-111,8,(-2,3,18),17.5,512,450)
snap('Nigel',1,54,13,(0,0,16.3),39,538,644)
show(False)
snap('Ohne',1,-145,12,(-1,3,18),17.5,554,460)
show(True)
action('Carry')
snap('Scheide',1,74,7,(0,3,14),28,496,422)
action('Sleep')
snap('Ruhe',1,-124,23,(0,15,4),24,418,342)


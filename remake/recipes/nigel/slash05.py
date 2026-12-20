"""Level cut. Use stand01/Nigel.blend as input. Local Blender 5.2 study."""
import bpy,sys
from math import sin,cos,pi,radians,sqrt
from mathutils import Matrix as M,Vector as V,Euler
from pathlib import Path
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/slash05'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
mesh=next(o for o in sc.objects if o.type=='MESH' and o.parent==rig)
assert rig.animation_data.action.name=='Stand'
rig.animation_data.action.use_fake_user=True
rig.animation_data_clear()
bpy.context.preferences.filepaths.save_version=0
for b in rig.pose.bones:b.matrix_basis=M.Identity(4)
T=M.Translation
def rx(a):return M.Rotation(radians(a),4,'X')
def rz(a):return M.Rotation(radians(a),4,'Z')
def ry(a):return M.Rotation(radians(a),4,'Y')
def rotate(p,r):return T(p)@r@T(-V(p))
def joint(n):return rig.data.bones[n].head_local.copy()
def align(start,end,p,q):
    r=(end-start).rotation_difference(q-p).to_matrix().to_4x4()
    return T(p)@r@T(-start)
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
def pt(x,y,z):
    return guard+flat*x+axis*y+edge*z
old=mesh.vertex_groups['Sword']
ids={v.index for v in mesh.data.vertices if any(g.group==old.index for g in v.groups)}
adj={i:[] for i in ids}
for e in mesh.data.edges:
    a,b=e.vertices
    if a in ids:adj[a].append(b);adj[b].append(a)
hilt=[];discard=[]
while ids:
    comp=[ids.pop()]
    for i in comp:
        for j in adj[i]:
            if j in ids:ids.remove(j);comp.append(j)
    depth=sum((mesh.data.vertices[i].co-before).dot(oldaxis) for i in comp)/len(comp)
    (hilt if depth<-.14 else discard).extend(comp)
assert hilt and discard
old.remove(hilt)
mesh.vertex_groups.new(name='Blade').add(hilt,1.,'REPLACE')
for i in hilt:mesh.data.vertices[i].co=guard+offset@(mesh.data.vertices[i].co-before)
bm=bmesh.new()
bm.from_mesh(mesh.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[i] for i in discard],context='VERTS')
bm.to_mesh(mesh.data);bm.free();mesh.data.update()
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
bone=rig.data.edit_bones.new('Blade')
bone.head=origin;bone.tail=guard;bone.parent=rig.data.edit_bones['Sword']
bpy.ops.object.mode_set(mode='OBJECT')
def metal(name,c,rough,amount):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=amount
    return m
mats=[metal('Blue steel',(.49,.645,.77),.31,.45),metal('Bright edge',(.94,.98,1),.23,.32),
      metal('Fuller',(.185,.282,.39),.37,.42),metal('Silver bevel',(.725,.84,.93),.27,.42),
      metal('Antique gold',(.83,.45,.096),.34,.66),metal('Indigo',(.112,.044,.218),.36,.41),
      metal('Cabochon',(.012,.296,.198),.2,.23),metal('Oxblood',(.104,.029,.012),.69,0),
      metal('Seam',(.306,.118,.043),.66,.08),metal('Shadow',(.022,.012,.02),.72,0)]
verts=[];faces=[];slots=[];smoothfaces=[]
def loft(rows,slot,sm=False,cap=True):
    size=len(rows[0]);start=len(verts)
    for row in rows:verts.extend(row)
    for i in range(len(rows)-1):
        for j in range(size):
            a=start+size*i+j;b=start+size*i+(j+1)%size
            faces.append((a,a+size,b+size,b))
            slots.append(slot(i,j) if callable(slot) else slot)
            smoothfaces.append(sm)
    if cap:
        faces.extend([tuple(range(start,start+size)),tuple(reversed(range(len(verts)-size,len(verts))))])
        slots.extend([slot(0,0) if callable(slot) else slot]*2);smoothfaces.extend([False,False])
angles=[2*pi*i/32 for i in range(32)]
def roundish(v,k):return (1 if v>=0 else -1)*abs(v)**k
def oval(rings,slot,k=.64,sm=True,cap=True):
    loft([[pt(d*roundish(cos(a),k),y,w*roundish(sin(a),k)) for a in angles] for y,d,w in rings],slot,sm,cap)
# Wide polished cutting bevels, shallow recessed fuller, short symmetric point.
L=14.6
rows=[]
for y,w,d,f in [(0,1.04,.185,0),(.68,1.1,.19,0),(.79,1.1,.195,.02),(1.2,1.097,.2,1),
                (5,1.065,.194,1),(10.1,.987,.166,.9),(11.49,.95,.152,.04),(11.61,.948,.15,0),
                (12.52,.88,.14,0),(13.38,.652,.122,0),(14.28,.234,.071,0),(L,.009,.009,0)]:
    side=[(.055,-1),(.89,-.715),(1,-.221*f-.019),(1-.39*f,-.14*f-.009),
          (1-.39*f,.14*f+.009),(1,.221*f+.019),(.89,.715),(.055,1)]
    rows.append([pt(x*d,y,z*w) for x,z in side+[(-x,-z) for x,z in side]])
loft(rows,lambda i,j: [1,0,3,2,3,0,1,1][j%8] if 2<=i<=6 else [1,0,0,0,0,0,1,1][j%8])
# Gilded ferrule and swept, softly bevelled quillons.
oval([(-.37,.44,.55),(-.29,.49,.59),(.30,.39,1.11),(.42,.32,1.12),(.48,.28,1.1)],4)
curveguard=[(-2.87,.17,.13,.49),(-2.815,.32,.26,.49),(-2.71,.36,.33,.47),(-2.49,.35,.32,.405),(-2.415,.31,.29,.382),(-2.32,.314,.273,.33),(-1.78,.30,.253,.155),(-1.02,.36,.342,-.011),(-.68,.39,.416,-.045),(0,.42,.49,-.057)]
curveguard+=[(-z,d,w,y) for z,d,w,y in curveguard[-2::-1]]
loft([[pt(d*roundish(cos(a),.58),y-w*roundish(sin(a),.58),z) for a in angles] for z,d,w,y in curveguard],
     lambda i,j: 4 if i<4 or i>=len(curveguard)-5 else 5,True)
def badge(x0,x1,y,size,slot):
    loft([[pt(x,y+size*r*sin(a),size*r*cos(a)) for a in (0,pi/2,pi,3*pi/2)] for x,r in [(x0,.99),(x1-.041,1),(x1,.79)]],slot)
badge(.29,.50,.037,.66,4);badge(.497,.578,.037,.402,6)
# Scabbard with open lined throat, raised seams and a fitted metal chape.
blade_count=len(verts)
oval([(.53,.36,1.248),(.58,.407,1.264),(1.63,.40,1.25),(6,.382,1.21),
      (11.54,.35,1.104),(12.48,.334,1.015),(13.41,.305,.846),(14.46,.24,.498),(14.84,.18,.22)],7,cap=False)
oval([(1.17,.30,1.15),(.55,.306,1.151),(.498,.34,1.189),(.49,.446,1.31),(.537,.477,1.35),
      (.675,.47,1.34),(.727,.438,1.314),(1.36,.433,1.313),(1.42,.461,1.333),(1.54,.461,1.332),(1.59,.396,1.263)],
      lambda i,j: 9 if i==0 else (3 if i in (5,6) else 4),cap=False)
oval([(1.121,.30,1.183),(1.16,.30,1.184)],9)
oval([(2.56,.40,1.251),(2.6,.426,1.268),(2.74,.426,1.268),(2.78,.397,1.237)],4)
oval([(12.51,.334,1.031),(12.58,.385,1.093),(12.72,.382,1.078),(12.79,.357,1.032),
      (13.48,.332,.898),(14.23,.308,.66),(14.3,.322,.665),(14.91,.236,.33),(15.11,.12,.19),(15.15,.048,.095)],
      lambda i,j: 3 if i in (3,4) else 4)
for s in (-1,1):
    loft([[pt(d+.034*cos(a),y,s*z+.042*sin(a)) for a in angles[::4]] for y,d,z in [(1.57,.352,.955),(6,.339,.923),(11.54,.307,.833),(12.6,.283,.77)]],8,True)
# Short leather frog joins the mouth to the back of the belt.
loft([[pt(x+.16*cos(a),y-.44*sin(a),z) for a in angles] for x,y,z in
    [(-.29,1.10,-.44),(-.39,1.1,.2),(-.55,.57,.82),(-.75,-.41,1.31),(-.89,-1.27,1.46)]],7,True)
me=bpy.data.meshes.new("Broadsword")
me.from_pydata(verts,[],faces);me.update()
for m in mats:me.materials.append(m)
for poly,slot,sm in zip(me.polygons,slots,smoothfaces):poly.material_index=slot;poly.use_smooth=sm
ob=bpy.data.objects.new('Broadsword and scabbard',me)
sc.collection.objects.link(ob)
ob.vertex_groups.new(name='Blade').add(list(range(blade_count)),1.,'REPLACE')
ob.vertex_groups.new(name='Sword').add(list(range(blade_count,len(verts))),1.,'REPLACE')
bpy.ops.object.select_all(action='DESELECT')
ob.select_set(True);mesh.select_set(True);bpy.context.view_layer.objects.active=mesh
bpy.ops.object.join()
# Wrist and palm axes of the right glove in the bind pose.
hand0=tr((-4.4,0,18),(.21,-.64,1.66),(-.09,.05,.036),(.858,.899,1.076))
grip=hand0@V((-4.92,-1.55,8.98))
def axis0(v):return (hand0.to_3x3()@V(v)).normalized()
hz=axis0((0,0,1))
hy=axis0((-sin(.28),cos(.28),0))
hx=hy.cross(hz)
palm=frame(hx,hy,hz)
# Parametrize the actual glove mesh in hand coordinates. Refit each distal piece,
# including its nail, around the same cylindrical handle in the closed shape.
from math import atan2,acos
grip=hand0@V((-5.34,-1.47,8.91))+hx*.405-hy*.074
cant=12
basis=palm@rx(cant)
gX,gY,gZ=[basis.to_3x3()@v for v in (V((1,0,0)),V((0,1,0)),V((0,0,1)))]
def hf(x,y,z):
    return hand0@V((-(5.34+x*cos(.28)+y*sin(.28)),-1.47-x*sin(.28)+y*cos(.28),z))
def fp(j,q):
    length=[1.83,1.98,1.81,1.49][j]
    c=[.83,1.01,1.14,1.17][j]
    return hf(.22+.16*cos((j-1.2)*1.13)+length*((.21-.075*j)*q-c*max(0,q)**2.25*.73),
              [-1.10,-.412,.258,.86][j]+q*(j-1.35)*.045,
              [9.55,9.47,9.51,9.64][j]-length*(q-.255*c*q**3))
def smooth(a,b,v):
    u=max(0.,min(1.,(v-a)/(b-a)))
    return u*u*(3-2*u)
def axes(t,normal):
    u=t.normalized()
    w=u.cross(normal).normalized()
    return frame(w.cross(u),w,u).to_3x3()
def target(j,q):
    a=radians([-37,-33,-34,-40][j]+q*[199,209,201,187][j])
    r=[.737,.744,.712,.665][j]-.043*smooth(.65,1,q)
    z=[-.884,-.286,.297,.834][j]+(j-1.5)*.021*q
    return grip+gY*z-gX*(r*cos(a))-gZ*(r*sin(a))
# The thumb crosses over the index finger, opposing the other fingers.
thumbsrc=[hf(*p) for p in [(-.34,-.29,10.47),(-.41,-.81,10.18),(-.45,-1.28,9.89),(-.56,-1.52,9.52),(-.65,-1.63,9.27),(-.69,-1.6,9.1),(-.684,-1.52,8.85),(-.617,-1.39,8.61),(-.562,-1.27,8.53)]]
thumbdst=thumbsrc[:1]+[grip+gX*a+gY*b+gZ*c for a,b,c in [(.21,-.51,1.39),(.43,-.86,1.06),(.62,-1.11,.72),(.87,-1.15,.35),(1.01,-1.08,.15),(1.14,-.94,-.075),(1.19,-.75,-.244),(1.18,-.60,-.33)]]
def spline(points,q):
    f=max(.00001,min(.99999,q))*(len(points)-1)
    i=int(f);u=f-i
    a,b,c,d=[points[min(len(points)-1,max(0,k))] for k in (i-1,i,i+1,i+2)]
    return .5*(2*b+u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a))))
from mathutils.kdtree import KDTree
paths=[]
for j in range(5):
    isthumb=j==4
    src=(lambda q:spline(thumbsrc,q)) if isthumb else (lambda q:fp(j,q))
    dst=(lambda q:spline(thumbdst,q)) if isthumb else (lambda q:target(j,q))
    path=[];tree=KDTree(301)
    for i in range(301):
        q=(i/300 if isthumb else i/250-.14)
        p=src(q);y=dst(q)
        if isthumb:
            # Rotate the nail toward the outside of the closed fist.
            angle=1.98*smooth(.05,.81,q)
            A=axes(src(q+.003)-src(q-.003),-hy)
            B=axes(dst(q+.003)-dst(q-.003),-hy*cos(angle)+hx*sin(angle))
        else:
            A=axes(src(q+.003)-src(q-.003),hy)
            B=axes(dst(q+.003)-dst(q-.003),gY)
        tree.insert(p,i)
        path.append((p,y,B@A.transposed(),q))
    tree.balance();paths.append((tree,path))
mesh.shape_key_add(name='Basis')
close=mesh.shape_key_add(name='Sword grip')
groups={mesh.vertex_groups[n].index for n in ('Hand.R','Curl.R')}
ids={v.index for v in mesh.data.vertices if any(g.group in groups for g in v.groups)}
adj={i:[] for i in ids}
for e in mesh.data.edges:
    a,b=e.vertices
    if a in ids:adj[a].append(b);adj[b].append(a)
nparts=[0]*5
while ids:
    comp=[ids.pop()]
    for i in comp:
        for j in adj[i]:
            if j in ids:ids.remove(j);comp.append(j)
    center=sum((mesh.data.vertices[i].co for i in comp),V())/len(comp)
    p=hand0.inverted()@center
    depth=(-p.x-5.34)*sin(.28)+(p.y+1.47)*cos(.28)
    if p.z>9.6 and depth>-.85:continue
    index=min(range(5),key=lambda j:paths[j][0].find(center)[2])
    if depth< -1.21 and -p.x<5.20:index=4
    tree,path=paths[index];nparts[index]+=1
    for i in comp:
        pos=mesh.data.vertices[i].co
        a,b,rot,q=path[tree.find(pos)[1]]
        mix=smooth(0,.29,q) if index==4 else smooth(-.16,.11,q)
        close.data[i].co=pos.lerp(b+rot@(pos-a),mix)
print('Finger pieces',nparts)
# Blade displacement is zero when stowed. This binds the morph to Slash only.
def blade_driver(owner,prop,expr):
    driver=owner.driver_add(prop).driver
    for label in 'xyz':
        var=driver.variables.new();var.name=label;var.type='TRANSFORMS'
        dst=var.targets[0];dst.id=rig;dst.bone_target='Blade'
        dst.transform_type='LOC_'+label.upper();dst.transform_space='LOCAL_SPACE'
    driver.expression=expr
blade_driver(close,'value','min(1.0, x*x+y*y+z*z)')
# Monotone cubic interpolation through the main poses.
def curve(t,keys):
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    slopes=[(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(keys,keys[1:])]
    ds=[0]+[2*a*b/(a+b) if a*b>0 else 0 for a,b in zip(slopes,slopes[1:])]+[0]
    for i,((x,y),(xx,yy)) in enumerate(zip(keys,keys[1:])):
        if t<=xx:
            d=xx-x
            u=(t-x)/d
            return y+(yy-y)*u*u*(3-2*u)+d*u*(1-u)*((1-u)*ds[i]-u*ds[i+1])
sides=[(1,'.L'),(-1,'.R')]
# Load across the chest, plant the right boot, transfer torque pelvis > shoulders > hand.
# t hip torso lean tilt drop reach upper yaw/lift, fore yaw, roll, sword yaw/pitch
poses=[
 (0, -6,-12, 4, 0,1.05, .01, -18,26,    8, 12,  14, 38),
 (4,  8,  5, 6, 1,1.36,-.17, -39,27,   36, 21,  27, 35),
 (9, 26, 34,10, 4,2.14,-.59, -64,32,   69, 62,  67, 13),
 (12,27, 40,12, 5,2.45,-.58, -72,37,   76, 83,  94,  0),
 (14,20, 43,14, 5,2.61,-.15, -72,39,   78, 85,  96,  0),
 (16, 0, 39,15, 4,2.42, .65, -66,46,   64, 87,  87,  0),
 (18,-16, 22,14, 2,1.98,1.44,  -51,60,   17, 89,  49,  0),
 (19,-20,  8,13, 1,1.82,1.64, -47,68,  -16, 89,  17,  0),
 (20,-23, -6,12, 0,1.78,1.76, -54,69,  -48, 89, -19,  0),
 (21,-25,-16,12,-1,1.87,1.85, -62,69,  -62, 89, -43,  0),
 (23,-26,-29,14,-4,2.28,1.95, -71,69,  -71, 85, -64,  0),
 (26,-24,-36,16,-6,2.68,1.83, -76,68,  -76, 80, -73,  0),
 (29,-21,-35,15,-5,2.50,1.62, -76,65,  -76, 75, -74, -3),
 (33,-17,-31,12,-4,2.14,1.24, -74,56,  -79, 63, -66,-10),
 (39, -7,-21, 6,-2,1.44, .54, -56,40,  -49, 34, -42, -4),
 (46, -3, -7, 3, 1, .95,-.04, -17,26,    6, 11,   9, 30),
 (50, -5,-10, 4, 0,1.09,-.02, -16,25,   10, 11,  16, 39),
 (54, -6,-12, 4, 0,1.05, .01, -18,26,    8, 12,  14, 38)]
soles={side:[v.co.copy()-joint('Boot'+side) for v in mesh.data.vertices if v.co.z<.93 and v.co.x*s>0] for s,side in sides}
def pose(t):
    def k(*pairs):return curve(t,pairs)
    hip,yaw,lean,tilt,drop,reach,ua,ue,fa,roll,az,pitch=[curve(t,[(row[0],row[i]) for row in poses]) for i in range(1,len(poses[0]))]
    load=k((0,0),(6,.44),(10,.92),(13,.72),(16,-.25),(20,-1.04),(24,-1.32),(30,-1.1),(40,-.41),(47,.04),(54,0))
    shift=T((load,-reach,-drop))
    hips=shift@rotate((0,0,13.07),rz(hip)@ry(.22*tilt))
    chest=shift@rotate((0,0,13.68),rz(yaw)@ry(tilt)@rx(lean))
    gaze=k((0,0),(9,2),(15,-3),(20,-5),(25,4),(30,2),(43,-1),(54,0))
    aim=k((0,-1.08),(11,-5),(16,-9),(21,-12),(26,-8),(36,-3),(49,0),(54,-1.08))
    head=chest@rotate(joint('Head'),rx(-lean+gaze)@ry(-tilt*.91)@rz(aim-yaw))
    lag=k((0,0),(6,-6),(12,-4),(15,5),(19,16),(22,9),(26,-11),(31,5),(36,-3),(43,2),(54,0))
    mats={'Hips':hips,'Body':chest,'Head':head,
          'Fringe':head@rotate(joint('Fringe'),rx(lag*.33)@ry(lag*.21)),
          'Nape':head@rotate(joint('Nape'),rx(lag*-.39)@ry(lag*.63)),
          'Pack':chest@rotate(joint('Pack'),rz(lag*.43)@rx(lag*.51)),
          'Sword':hips@rotate(joint('Sword'),rx(-7+lag*.62)@rz(-8+lag*.42))}
    for s,side in sides:
        H,K,A=[joint(name+side) for name in ('Thigh','Shin','Boot')]
        h=hips@H
        # Right foot takes a short step and lands before the cutting edge sweeps through.
        # Left heel rolls with the drive while the toe stays anchored.
        if s<0:
            step=k((0,0),(7,0),(12,.56),(15,1),(34,1),(42,.23),(46,0),(54,0))
            lift=k((0,0),(6,0),(11,1.15),(13,.72),(15,0),(35,0),(40,.71),(46,0),(54,0))
            toe=k((0,0),(6,0),(10,9),(14,-6),(16,0),(34,0),(40,9),(45,0),(54,0))
            rot=rz(-13*step)@rx(toe)
            pos=V((-.43-.59*step, -2.13-2.27*step,0))
        else:
            toe=k((0,0),(12,0),(16,7),(20,17),(25,19),(31,12),(38,0),(54,0))
            rot=rz(3)@rx(toe)
            lift=0
            pivot=V((0,-3.66,-2.62))
            pos=V((.47,2.27,0))+rz(3)@pivot-rot@pivot
        target=A+pos
        target.z=lift-min((rot@v).z for v in soles[side])
        line=target-h
        distance=line.length
        line.normalize()
        bend=V((s*.4+hip*.009,-1,0))
        bend=(bend-line*line.dot(bend)).normalized()
        l1,l2=(K-H).length,(A-K).length
        projection=(l1*l1-l2*l2+distance*distance)/(2*distance)
        knee=h+line*projection+bend*sqrt(max(.001,l1*l1-projection*projection))
        if distance>l1+l2+.025:print('leg',t,s,distance-l1-l2)
        mats['Thigh'+side]=align(H,K,h,knee)
        mats['Shin'+side]=align(K,A,knee,target)
        mats['Boot'+side]=T(target)@rot@T(-A)
        sh,el,w=[joint(name+side) for name in ('Upper arm','Forearm','Hand')]
        if s>0:
            swing=k((0,-15),(8,25),(13,42),(16,36),(21,-1),(26,-36),(30,-32),(41,-8),(49,-19),(54,-15))
            spread=k((0,14),(10,30),(16,34),(20,28),(25,25),(38,19),(54,14))
            flex=k((0,-43),(10,-48),(16,-33),(20,-34),(25,-52),(33,-62),(43,-45),(54,-43))
            up=chest@rotate(sh,rx(swing)@ry(-spread))
            fore=up@rotate(el,rz(-12)@rx(flex))
            hand=fore@rotate(w,rx(8)@ry(7))
            curl=38+lag*.65
        else:
            def direction(a,e):return (rz(a)@rx(-e))@V((0,0,-1))
            shoulder=chest@sh
            # Keep both the centre and the tip of the blade on the cutting plane.
            # Solve forearm elevation for the required wrist height, rather than lifting the blade.
            orient=rz(az)@rx(-pitch)@ry(roll)@rx(-cant)
            offset=(orient@palm.inverted()).to_3x3()@(grip-w)
            height=k((0,15.2),(7,15.54),(12,14.4),(26,14.4),(34,13.50),(42,14.05),(50,15.38),(54,15.2))
            length=(w-el).length
            # The elbow leads away from the ribs. During extension solve both upper
            # and lower arm elevations relative to the shoulder-to-wrist line.
            straight=k((0,0),(16,0),(18,.19),(19,.57),(20,.91),(21,1),(27,1),(30,.85),(34,.29),(40,0))
            base=acos((shoulder.z+offset.z-height)/((el-sh).length+length))*180/pi
            ue=ue+(base-1.6-ue)*straight
            elbow=shoulder+direction(ua,ue)*(el-sh).length
            cosine=(elbow.z+offset.z-height)/length
            assert abs(cosine)<.995,(t,cosine)
            fe=acos(cosine)*180/pi
            wrist=elbow+direction(fa,fe)*length
            up=align(sh,el,shoulder,elbow)
            fore=align(el,w,elbow,wrist)
            hand=T(wrist)@orient@palm.inverted()@T(-w)
            weapon=rz(az)@rx(-pitch)@ry(roll-10)@rz(180)
            mats['Blade']=T(hand@grip)@weapon@bladebasis.inverted()@T(-origin)
            curl=0
        mats['Upper arm'+side]=up
        mats['Forearm'+side]=fore
        mats['Hand'+side]=hand
        mats['Curl'+side]=hand@rotate(joint('Curl'+side),ry(s*curl))
    return mats
for t in range(12,27):
    m=pose(t)['Blade']
    assert all(abs((m@pt).z-14.4)<.0001 for pt in (origin,guard,guard+L*axis))
print("Level sweep verified at hilt and tip")
sc.frame_start=1;sc.frame_end=55;sc.render.fps=60;sc.frame_step=1
for t in range(55):
    mats=pose(t)
    for pb in rig.pose.bones:
        rest=pb.bone.matrix_local
        relative=mats[pb.name]
        if pb.parent:relative=mats[pb.parent.name].inverted()@relative
        local=rest.inverted()@relative@rest
        q=local.to_quaternion()
        if t:q.make_compatible(pb.rotation_quaternion)
        pb.rotation_quaternion=q
        pb.location=local.to_translation()
        for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=t+1)
rig.animation_data.action.name='Slash'
sc.frame_set(1)
sc.render.use_persistent_data=True
sc.render.resolution_x=576;sc.render.resolution_y=456
sc.render.resolution_percentage=100
sc.cycles.samples=4
cam=sc.camera
def view(az,el,ctr,size,prefix):
    a,e=radians(az),radians(el)
    look=V(ctr)
    cam.location=look+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*110
    cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size
    sc.render.filepath=str(out/prefix)
view(45,30,(-1,-3.6,15.2),51.5,'slash_')
def still(t,name):
    sc.frame_set(t+1)
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
# Two fine strokes along the true blade path for the preview. Outside the GLB selection.
def streak(name,col,strength,opacity):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nodes=m.node_tree.nodes;links=m.node_tree.links
    alpha=nodes.new("ShaderNodeBsdfTransparent")
    shine=nodes.new("ShaderNodeEmission")
    shine.inputs[0].default_value=(*col,1)
    shine.inputs[1].default_value=strength
    mix=nodes.new("ShaderNodeMixShader");mix.inputs[0].default_value=opacity
    links.new(alpha.outputs[0],mix.inputs[1]);links.new(shine.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],nodes.get("Material Output").inputs[0])
    return m
def preview_arc(long):
    coll=bpy.data.collections.new('Long arc' if long else 'Short arc')
    sc.collection.children.link(coll)
    effects=[streak("Silver wind",(.79,.94,1),2.6,.78),streak("Echo",(.87,.97,1),1.85,.56),streak("Veil",(.77,.88,1),1.5,.18)]
    points=[pose(13+i*.125)['Blade'] for i in range(153)]
    tracks=[(L-.08,.215,3.98,.025),(L-2.27,.12,3.35,.19),(L-.78,1.33,3.84,.07)]
    if long:
        effects=[streak('Arc edge',(.8,.927,1),2.68,.87),
                 streak('Inner edge',(.93,.975,1),2.1,.68),
                 streak('Faint steel',(.68,.852,1),1.81,.16),
                 streak('Silk',(.89,.97,1),1.92,.52)]
        tracks=[(L-.06,.32,7.9,.016),(L-2.37,.165,6.65,.06),(L-1.09,1.56,7.5,.04),(L-4.33,.102,5.4,.08)]
    for j,(radius,width,span,offset) in enumerate(tracks):
        def shape(t):
            begin=max(14.,t-span);end=min(25.,t-offset)
            if end<begin:begin=end=14
            if long:
                begin=max(14.5,t-span)
                end=min(24.8,t-offset)
                if end<begin:begin=end=14.5
            vs=[]
            for n in range(33):
                u=n/32
                moment=begin+(end-begin)*u
                f=(moment-13)*8
                i=int(f)
                dist=radius-.55*(1-u)**2
                wid=width*(sin(pi*u)**.65)*min(1,(end-begin)/3)
                if long:
                    dist=radius-.21*(1-u)**2
                    wid=width*(sin(pi*u)**.52)*min(1,(end-begin)/3)*(.58+.65*u)
                for side in (-1,1):
                    p=guard+axis*(dist+wid*side)+flat*.05
                    vs.append((points[i]@p).lerp(points[i+1]@p,f-i))
            return vs
        me=bpy.data.meshes.new("Blade path")
        me.from_pydata(shape(0),[],[(n,n+1,n+3,n+2) for n in range(0,64,2)])
        arc=bpy.data.objects.new("Slash preview "+str(j),me)
        coll.objects.link(arc)
        arc.visible_shadow=False
        # The other clips have a seated sword with zero local translation.
        for prop in ['hide_render','hide_viewport']:
            driver=arc.driver_add(prop).driver
            for index,label in enumerate('xyz'):
                var=driver.variables.new()
                var.name=label;var.type='TRANSFORMS'
                dst=var.targets[0];dst.id=rig;dst.bone_target='Blade'
                dst.transform_type='LOC_'+label.upper();dst.transform_space='LOCAL_SPACE'
            driver.expression="x*x+y*y+z*z < 0.1"
        me.materials.append(effects[j])
        arc.shape_key_add(name="Basis")
        for t in range(15,35):
            key=arc.shape_key_add(name=str(t))
            for p,v in zip(key.data,shape(t)):p.co=v
            for dt,val in [(-1,0),(0,1),(1,0)]:
                key.value=val;key.keyframe_insert(data_path='value',frame=t+1+dt)
    return coll
shortarc=preview_arc(False)
longarc=preview_arc(True)
def use_long(long):
    shortarc.hide_render=shortarc.hide_viewport=long
    longarc.hide_render=longarc.hide_viewport=not long
    bpy.context.view_layer.update()
use_long(True)
# A wider band, swept from the original point path towards the guard.
# Its inner edge fades across the blade, and the short lines die away first.
def fan_material():
    m=streak('Silver wash',(.75,.875,1),2.02,.16)
    tree=m.node_tree
    mix=next(n for n in tree.nodes if n.type=='MIX_SHADER')
    uv=tree.nodes.new('ShaderNodeTexCoord')
    split=tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation='EASE'
    for e,n,v in [(ramp.color_ramp.elements[0],0,0),(ramp.color_ramp.elements[1],1,.265),
                  (ramp.color_ramp.elements.new(.42),.42,.054),(ramp.color_ramp.elements.new(.8),.8,.151)]:
        e.position=n;e.color=(v,v,v,1)
    tree.links.new(uv.outputs['UV'],split.inputs[0])
    tree.links.new(split.outputs['Y'],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],mix.inputs[0])
    return m
def wide_arc():
    coll=bpy.data.collections.new('Wide arc')
    sc.collection.children.link(coll)
    effects=[streak('Silver point',(.82,.93,1),2.85,.89),
             streak('Outer cut',(.94,.98,1),2.28,.71),
             streak('Inner cut',(.88,.96,1),2.06,.62),
             streak('Heel flash',(.93,.975,1),1.98,.49),fan_material()]
    points=[pose(13+i*.125)['Blade'] for i in range(153)]
    for j,(inset,width,span,offset) in enumerate([(0,.36,7.9,.016),(4.20,.214,6.45,.055),
             (8.22,.169,5.08,.085),(11.74,.116,3.98,.122),(0,0,7.9,.024)]):
        wash=j==4
        cols=9 if wash else 2
        rows=65
        def shape(t):
            begin=max(14.5,t-span)
            end=min(24.8,t-offset)
            if end<begin:begin=end=14.5
            vs=[]
            fade=min(1.,(end-begin)/3.)*max(0.,min(1.,(32.2-t)/4.3))
            for n in range(rows):
                u=n/(rows-1)
                moment=begin+(end-begin)*u
                f=(moment-13)*8
                i=int(f)
                tip=L-.065-.21*(1-u)**2
                taper=sin(pi*u)**.52*fade*(.58+.65*u)
                for c in range(cols):
                    across=c/(cols-1)
                    if wash:
                        depth=12.80*(1-(1-u)**2.1)*fade
                        dist=tip-(1-across)*depth
                    else:
                        dist=tip-inset+width*taper*(2*across-1)
                    p=guard+axis*dist+flat*(.026 if wash else .079)
                    vs.append((points[i]@p).lerp(points[i+1]@p,f-i))
            return vs
        me=bpy.data.meshes.new("Wide blade path")
        me.from_pydata(shape(0),[],[(n,n+1,n+1+cols,n+cols) for n in range((rows-1)*cols) if n%cols<cols-1])
        if wash:
            uv=me.uv_layers.new(name='Fade')
            for loop in me.loops:
                row,col=divmod(loop.vertex_index,cols)
                uv.data[loop.index].uv=(row/(rows-1),col/(cols-1))
        arc=bpy.data.objects.new("Wide stroke "+str(j),me)
        coll.objects.link(arc)
        arc.visible_shadow=False
        for prop in ['hide_render','hide_viewport']:
            blade_driver(arc,prop,"x*x+y*y+z*z < 0.1")
        me.materials.append(effects[j])
        arc.shape_key_add(name="Basis")
        for t in range(15,34):
            key=arc.shape_key_add(name=str(t))
            for p,v in zip(key.data,shape(t)):p.co=v
            for dt,val in [(-1,0),(0,1),(1,0)]:
                key.value=val;key.keyframe_insert(data_path='value',frame=t+1+dt)
    return coll
longarc.hide_render=longarc.hide_viewport=True
widearc=wide_arc()
def game():
    view(45,30,(-3,-5.5,15.2),59.8,'slash_')
    sc.render.resolution_x=520;sc.render.resolution_y=352
    sc.render.resolution_percentage=100
def detail():
    sc.render.resolution_x=920;sc.render.resolution_y=348
    sc.cycles.samples=10
    view(65,68,pose(20)['Blade']@(guard+axis*4.85),22.8,'sword')
    for o in sc.objects:
        if o.name.startswith('Slash preview'):o.visible_camera=False
    still(20,'Klinge')
    for o in sc.objects:
        if o.name.startswith('Slash preview'):o.visible_camera=True
def setclip(name):
    ad=rig.animation_data
    act=bpy.data.actions[name]
    ad.action=None
    for b in rig.pose.bones:b.matrix_basis=M.Identity(4)
    ad.action=act
    ad.action_slot=act.slots[0]
    sc.frame_set(1)
# Key the blade in the sheath on all non-combat actions, including when switching directly in Blender.
rig.animation_data.action.use_fake_user=True
for name in ['Stand','Walk','Run','Jump']:
    setclip(name)
    rig.animation_data.action.use_fake_user=True
    b=rig.pose.bones['Blade'];b.matrix_basis=M.Identity(4)
    for f in rig.animation_data.action.frame_range:
        for prop in ['location','rotation_quaternion']:b.keyframe_insert(data_path=prop,frame=f)
# Give the larger guard clearance during arm swing. The rested shoulder stays fixed.
for name,spread in [('Run',10),('Walk',4.2)]:
    setclip(name)
    arm=rig.pose.bones['Upper arm.L']
    for f in range(1,int(rig.animation_data.action.frame_range[1])+1):
        sc.frame_set(f)
        oldq=arm.rotation_quaternion.copy()
        arm.matrix=rotate(arm.head,ry(-spread))@arm.matrix
        arm.rotation_quaternion.make_compatible(oldq)
        arm.keyframe_insert(data_path='rotation_quaternion',frame=f)
setclip('Slash')
def clearance():
    import numpy as np
    # Test the sheathed blade and case in the actual animated poses.
    samples={}
    for name in ['Shin.L','Thigh.L','Boot.L','Hand.L','Forearm.L','Upper arm.L']:
        group=mesh.vertex_groups[name].index
        points=[tuple(v.co)+(1,) for v in mesh.data.vertices if any(g.group==group and g.weight>.75 for g in v.groups)]
        samples[name]=np.array(points).T
    for action in ['Stand','Walk','Run','Jump','Slash']:
        setclip(action)
        ground=999;hits={name:0 for name in samples}
        for f in range(1,int(rig.animation_data.action.frame_range[1])+1):
            sc.frame_set(f)
            def delta(n):
                b=rig.pose.bones[n];return b.matrix@b.bone.matrix_local.inverted()
            case=delta('Sword')@T(guard)@bladebasis
            ground=min(ground,(case@V((0,15.1,-.2))).z)
            for name,points in samples.items():
                x,y,z,_=np.array(case.inverted()@delta(name))@points
                region=(y>.5)&(y<14.4)&((abs(x)/.41)**3+(abs(z)/1.22)**3<1)
                if action!='Slash':
                    region|=(abs(y-(.07*z*z-.04))<.32)&(abs(z)<2.8)&(abs(x)<.36)
                    region|=(y<-.34)&(y>-4.7)&(x*x+z*z<.45**2)
                hits[name]=max(hits[name],int(np.sum(region)))
        print('CHECK',action,round(ground,2),hits,flush=True)
    setclip('Slash')
game()
sc.cycles.samples=3
sc.frame_set(1)
if '--check' in sys.argv:
    for t in (18,20,22,24,26,29):still(t,'test%02d'%t)
    view(0,14,(-2,-4,15),65,'front_')
    for t in (20,22,24):still(t,'front%02d'%t)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
    sc.frame_start=15;sc.frame_end=35
    bpy.ops.render.render(animation=True)
    view(0,14,(-2,-4,15),65,'front_')
    sc.frame_step=2
    bpy.ops.render.render(animation=True)

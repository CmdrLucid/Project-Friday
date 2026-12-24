"""Old man, rig and in-place Walk on top of the static model of old_man.py (unchanged).
Reference: graphic 69, front and back rows with four walk poses each: long steps, left hand
resting on the back, the stick lifted and set down once per cycle. Blender 5.2, factory startup.
Add -- --preview for pictures (R_VIEWS=front,side,back  R_STEP=n picks fewer), -- --check for numbers only.
Writes old_man/walk01/OldMan.blend and .glb with the clips Stand (one pose) and Walk (60 fps loop).
"""
import os
import sys
from pathlib import Path
from math import sin, cos, atan2, sqrt, pi, tau, radians, degrees
import bpy
import numpy as np
from mathutils import Vector as V, Matrix as M

sys.path.insert(0,str(Path(__file__).resolve().parent))
import old_man as model
from figure_height import target_height, verify_standing_height
sculpt=model.sculpt

out=model.out/'walk01'
file=out/'OldMan.glb'
CYCLE=72            # frames at 60 fps
REACH=3.3           # half the distance a planted foot travels (model units)
PLANT=.58           # part of the cycle a foot stays on the ground
HEM0,HEM1=.03,1.1    # the skirt starts to give way at this thigh angle, and by how much
STICK=.60           # the same for the stick
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

# ---- the approved shapes, exactly as old_man.py builds them -------------------------------------------------
# Same centre lines, more rings where a joint bends.
plain=model.line
def line(c,points,axis=model.Y,n=8,k=2):
    fine={'Trousers':6,'Arm.R':4,'Sleeve-1':4}.get(sculpt.group)
    plain(c,points,axis,n,fine or k)
model.line=line
sculpt.start()
model.head(); model.clothing(); model.boots(); model.arms()
k=target_height()/max(v.z for v in sculpt.mesh.coords)
man=model.finish('Old man',k)
model.staff()
cane=model.finish('Walking stick',k)

T=M.Translation
def rx(a): return M.Rotation(a,4,'X')
def ry(a): return M.Rotation(a,4,'Y')
def rz(a): return M.Rotation(a,4,'Z')
def pivot(p,r): return T(p)@r@T(-V(p))
def P(*p): return V(p)*k
def step(a,b,x):
    t=min(1,max(0,(x-a)/(b-a)))
    return t*t*(3-2*t)

# ---- joints (read off the recipe's own centre lines, before scaling) ----------------------------------------
sides={'.L':1,'.R':-1}
hipc,waist,neck=P(0,1.2,10.6),P(0,1.2,13.2),P(0,-.35,21.3)
legs={n:(P(2.1*s,1.2,11.4),P(2.2*s,.12+.23*s,7.4),P(2.39*s,.45+.48*s,3.3)) for n,s in sides.items()}
S,E,W=P(-4.55,.25,19.35),P(-6.12,-3.2,15),P(-6.19,-7.42,16.2)
grip=P(-6.06,-8.65,16.6)
tip=P(-6.49,-7.52,0)

data=bpy.data.armatures.new('Old man')
rig=bpy.data.objects.new('OldMan',data)
sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    e=data.edit_bones.new(name)
    e.head,e.tail=a,b
    if parent: e.parent=data.edit_bones[parent]
bone('Hips',hipc,waist)
bone('Chest',waist,neck,'Hips')
bone('Head',neck,neck+P(0,-1,9),'Chest')
hems={n:P(2.1*s,-2.1,12.3) for n,s in sides.items()}
for n,(H,K,A) in legs.items():
    bone('Hem'+n,hems[n],hems[n]+P(0,-.2,-2),'Hips')
    bone('Thigh'+n,H,K,'Hips'); bone('Shin'+n,K,A,'Thigh'+n); bone('Foot'+n,A,A+P(0,-4,-2),'Shin'+n)
bone('Upper.R',S,E,'Chest'); bone('Fore.R',E,W,'Upper.R'); bone('Hand.R',W,grip,'Fore.R')
bone('Stick',grip,grip+P(0,0,5),'Hand.R')
bpy.ops.object.mode_set(mode='OBJECT')

# ---- skin: smooth blends at every joint, rigid head, hands and soles -----------------------------------------
def along(p,a,b):
    d=b-a
    return (p-a).dot(d)/d.length_squared
def skin(group,p):
    z=p.z/k
    if group in ('Face','Hair'): return {'Head':1}
    if group=='Arm.L': return {'Chest':1}       # the hand stays on his back
    if group=='Sleeve1': return {'Chest':1}
    if group=='Hand.R': return {'Hand.R':1}
    if group.startswith('Boot'):
        n='.L' if group=='Boot1' else '.R'
        w=step(2.6,4.6,z)
        return {'Foot'+n:1-w,'Shin'+n:w}
    if group=='Trousers':
        n='.L' if p.x>0 else '.R'
        hip=step(8.7,11.1,z)
        shin=1-step(6.2,8.5,z)
        return {'Hips':hip,'Thigh'+n:(1-hip)*(1-shin),'Shin'+n:(1-hip)*shin}
    if group=='Tunic':
        chest=step(12.2,16,z)
        # The front of the skirt gives way to the knees, the back hangs from the belt.
        hem=(1-step(11.4,11.95,z))*step(-.75,.25,(1.38-p.y/k)/4)
        left=step(-2,2,p.x/k)
        return {'Chest':chest,'Hips':(1-chest)*(1-hem),'Hem.L':(1-chest)*hem*left,'Hem.R':(1-chest)*hem*(1-left)}
    if group=='Sleeve-1':
        w=step(-.12,.38,along(p,S,E))
        return {'Chest':1-w,'Upper.R':w}
    if group=='Arm.R':
        fore=step(-.24,.26,along(p,E,W)) if along(p,S,E)>.62 else 0
        hand=step(.80,1.06,along(p,E,W))
        return {'Upper.R':1-fore,'Fore.R':fore*(1-hand),'Hand.R':fore*hand}
    raise KeyError(group)
old={g.index:g.name for g in man.vertex_groups}
kind=[old[v.groups[0].group] for v in man.data.vertices]
# The top of the trousers is hidden under the skirt: a little slimmer there, so a lifted thigh has room.
for v,g in zip(man.data.vertices,kind):
    if g=='Trousers':
        thin=1-.36*step(9.4,10.9,v.co.z/k)
        x,y=(2.24 if v.co.x>0 else -2.24)*k,1.2*k
        v.co.x,v.co.y=x+(v.co.x-x)*thin,y+(v.co.y-y)*thin
weights=[skin(g,v.co) for g,v in zip(kind,man.data.vertices)]
man.vertex_groups.clear()
made={b.name:man.vertex_groups.new(name=b.name) for b in data.bones if b.name!='Stick'}
for i,w in enumerate(weights):
    total=sum(w.values())
    for name,x in w.items():
        if x>.0005: made[name].add([i],x/total,'REPLACE')
cane.vertex_groups.clear()
cane.vertex_groups.new(name='Stick').add(range(len(cane.data.vertices)),1,'REPLACE')
for o in (man,cane):
    o.parent=rig
    o.modifiers.new('Pose','ARMATURE').object=rig

# ---- motion ---------------------------------------------------------------------------------------------------
soles={n:[v.co-legs[n][2] for v,g in zip(man.data.vertices,kind) if g==('Boot1' if s>0 else 'Boot-1') and v.co.z<1.2*k] for n,s in sides.items()}
ferrule=[v.co-tip for v in cane.data.vertices if v.co.z<.6*k]
half=REACH*k
rate=2*half/PLANT                # ground covered in one cycle

def curve(t,keys):
    """Periodic smooth curve through (time, value) keys (monotone cubic, no overshoot)."""
    keys=[(a-1,b) for a,b in keys[-2:]]+list(keys)+[(a+1,b) for a,b in keys[:2]]
    def slope(i):
        a=(keys[i][1]-keys[i-1][1])/(keys[i][0]-keys[i-1][0]); b=(keys[i+1][1]-keys[i][1])/(keys[i+1][0]-keys[i][0])
        return 0 if a*b<=0 else 2*a*b/(a+b)
    for i in range(1,len(keys)-2):
        (t0,a),(t1,b)=keys[i],keys[i+1]
        if t0<=t<=t1:
            h=t1-t0; x=(t-t0)/h
            return a*(1+2*x)*(1-x)**2+slope(i)*h*x*(1-x)**2+b*x*x*(3-2*x)+slope(i+1)*h*x*x*(x-1)
    raise ValueError(t)
def travel(t,plant):
    """Straight back with the ground, then forward again without a jerk."""
    if t<=plant: return -half+rate*t
    h=1-plant; x=(t-plant)/h
    return half*(1+2*x)*(1-x)**2+rate*h*x*(1-x)**2-half*x*x*(3-2*x)+rate*h*x*x*(x-1)
def swing(t,plant):
    return 0 if t<=plant else sin(pi*(t-plant)/(1-plant))**2
def align(a,b,p,q):
    return T(p)@(b-a).rotation_difference(q-p).to_matrix().to_4x4()@T(-a)
def joint(a,c,l1,l2,pole):
    d=c-a; n=d.length
    assert abs(l1-l2)<n<l1+l2,('out of reach',n/k,l1/k,l2/k)
    d.normalize()
    pole=(pole-d*d.dot(pole)).normalized()
    s=(n*n+l1*l1-l2*l2)/(2*n)
    return a+d*s+pole*sqrt(l1*l1-s*s)
def ankle(n,s,t,g):
    H,K,A=legs[n]
    pitch=radians(curve(t,[(0,-15),(.09,0),(.34,0),(.50,17),(.60,31),(.76,10),(.90,-13)]))*g
    turn=rz(.09*s*g)@rx(pitch)
    # Heel strike turns about the heel, push-off about the ball: that point keeps the ground speed.
    ball=V((0,(-3.1 if pitch>0 else 1.6)*k,-A.z))
    y=(travel(t,PLANT)+.55*k)*g+ball.y-(rx(pitch)@ball).y
    r=turn.to_3x3()
    floor=-min((r@q).z for q in soles[n])
    pos=V((A.x-.25*k*s*g,A.y+y,floor+1.05*k*swing(t,PLANT)*g))
    return pos,turn
def pose(u,g=1):
    a=tau*u
    # Left foot lands at u = 0, right foot at u = 0.5. Lowest just after each landing.
    side=sin(a-.22); beat=cos(2*a-.5)
    root=T(P(.80*side*g,0,(-.56-.22*beat)*g))
    hips=root@pivot(hipc,rz(-.10*cos(a)*g)@ry(-.026*side*g))
    body=hips@pivot(waist,rz(.155*cos(a-.15)*g)@ry(.052*side*g)@rx((.055+.020*cos(2*a-1.0))*g))
    # The head follows a little later and looks ahead.
    head=body@pivot(neck,rz(-.055*cos(a-.3)*g)@ry(-.020*sin(a-.6)*g)@rx((-.045+.030*cos(2*a-1.9))*g))
    mat={'Hips':hips,'Chest':body,'Head':head}
    for n,s in sides.items():
        H,K,A=legs[n]
        pos,turn=ankle(n,s,(u+(0 if s>0 else .5))%1,g)
        hip=hips@H
        knee=joint(hip,pos,(K-H).length,(A-K).length,V((.13*s,-1,0))) if g else K
        mat['Thigh'+n]=align(H,K,hip,knee)
        mat['Shin'+n]=align(K,A,knee,pos)
        d=hips.inverted().to_3x3()@(knee-hip)
        front=max(0,atan2(-d.y,-d.z)-atan2(-(K-H).y,-(K-H).z)-HEM0)
        mat['Hem'+n]=hips@T(P(.35*s,-1.0,0)*front*g)@pivot(hems[n],rx(-HEM1*front*g))
        mat['Foot'+n]=T(pos)@turn@T(-A)
    # The stick goes down together with the opposite (left) foot, a moment earlier.
    t=(u+.035)%1
    ty=travel(t,STICK)*g
    up=swing(t,STICK)*g
    lean=root.translation.x
    # The hand covers less way than the tip, so the stick tilts about it.
    target=grip+V((.42*lean,.40*ty-.25*k*up-.35*k*g,0))
    foot=tip+V((.12*lean,ty,0))
    length=(grip-tip).length
    flat=(target-foot).to_2d().length
    direction=V((target.x-foot.x,target.y-foot.y,sqrt(length*length-flat*flat)))
    tilt=(grip-tip).rotation_difference(direction).to_matrix()
    foot.z=-min((tilt@q).z for q in ferrule)+1.35*k*up
    stick=T(foot)@tilt.to_4x4()@T(-tip)
    mat['Stick']=stick
    mat['Hand.R']=stick          # the closed hand keeps its hold on the shaft
    if g:
        shoulder,wrist=body@S,stick@W
        rest=(E-(S+W)/2)
        elbow=joint(shoulder,wrist,(E-S).length,(W-E).length,body.to_3x3()@rest)
    else: shoulder,elbow,wrist=S,E,W
    mat['Upper.R']=align(S,E,shoulder,elbow)
    mat['Fore.R']=align(E,W,elbow,wrist)
    return mat

sc.render.fps=60; sc.frame_start=1; sc.frame_end=CYCLE
clips={}
for name,count in (('Stand',1),('Walk',CYCLE)):
    if rig.animation_data: rig.animation_data.action=None
    for f in range(count+1):
        m=pose(f/count%1,0 if name=='Stand' else 1)
        for pb in rig.pose.bones:
            rest=pb.bone.matrix_local
            rel=m[pb.name] if not pb.parent else m[pb.parent.name].inverted()@m[pb.name]
            local=rest.inverted()@rel@rest
            q=local.to_quaternion()
            pb.rotation_mode='QUATERNION'
            if f: q.make_compatible(pb.rotation_quaternion)
            pb.rotation_quaternion=q; pb.location=local.to_translation()
            for prop in ('location','rotation_quaternion'): pb.keyframe_insert(data_path=prop,frame=f+1)
    act=rig.animation_data.action
    act.name=name; act.use_fake_user=True
    clips[name]=act
def show(name,f):
    rig.animation_data.action=clips[name]
    sc.frame_set(f)
def skinned(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    a=np.empty(3*len(e.data.vertices)); e.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3)

# ---- measure every frame ------------------------------------------------------------------------------------
show('Stand',1)
verify_standing_height(man)
rest=np.array([v.co for v in man.data.vertices])
print('Stand differs from the static model by',abs(skinned(man)-rest).max())
edges=np.array([e.vertices[:] for e in man.data.edges])
long=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
kinds=np.array(kind)
def bend(a,b): return degrees(a.angle(b))
track=[]
for f in range(1,CYCLE+2):
    show('Walk',f)
    p,c=skinned(man),skinned(cane)
    pb=rig.pose.bones
    arm=lambda b:(pb[b].tail-pb[b].head)
    hand=(pb['Hand.R'].matrix@pb['Hand.R'].bone.matrix_local.inverted()).to_quaternion()
    fore=(pb['Fore.R'].matrix@pb['Fore.R'].bone.matrix_local.inverted()).to_quaternion()
    e=np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)
    stretch=np.where(long>.25*k,e/np.maximum(long,1e-6),1)
    worst=int(stretch.argmax())
    track.append(dict(f=f,L=p[kinds=='Boot1'],R=p[kinds=='Boot-1'],c=c,man=p,elbow=180-bend(arm('Upper.R'),arm('Fore.R')),
        wrist=degrees(hand.rotation_difference(fore).angle),knees=[180-bend(arm('Thigh'+n),arm('Shin'+n)) for n in sides],
        stretch=(round(float(stretch[worst]),2),kind[edges[worst][0]])))
print('floor: boots %.3f..%.3f stick %.3f..%.3f'%(min(min(t['L'][:,2].min(),t['R'][:,2].min()) for t in track),
      max(min(t['L'][:,2].min(),t['R'][:,2].min()) for t in track),min(t['c'][:,2].min() for t in track),max(t['c'][:,2].min() for t in track)))
def slide(key,plant,shift):
    worst=0
    for a,b in zip(track,track[1:]):
        u=((a['f']-1)/CYCLE+shift)%1
        if u+1/CYCLE>plant: continue
        i=np.where(np.maximum(a[key][:,2],b[key][:,2])<.06*k)[0]
        if len(i): worst=max(worst,np.abs(b[key][i,1]-a[key][i,1]-rate/CYCLE).min())
    return worst
print('ground speed %.3f units per frame, %.2f per cycle'%(rate/CYCLE,rate))
print('largest slip per frame: left %.3f right %.3f stick %.3f'%(slide('L',PLANT,0),slide('R',PLANT,.5),slide('c',STICK,.035)))
print('elbow %.0f..%.0f wrist turn 0..%.0f knees %.0f..%.0f'%(min(t['elbow'] for t in track),max(t['elbow'] for t in track),
      max(t['wrist'] for t in track),min(min(t['knees']) for t in track),max(max(t['knees']) for t in track)))
print('largest stretch',max(t['stretch'] for t in track))
print('loop error',float(abs(track[0]['man']-track[-1]['man']).max()))
speed=[float(np.linalg.norm(b['man']-a['man'],axis=1).max()) for a,b in zip(track,track[1:])]
print('fastest point per frame %.2f, largest change of it %.2f'%(max(speed),max(abs(x-y) for x,y in zip(speed,speed[1:]+speed[:1]))))
from mathutils.bvhtree import BVHTree
skirt=[f.vertices[:] for f in man.data.polygons if all(kind[i]=='Tunic' and weights[i].get('Chest',0)<.3 for i in f.vertices)
       and all((V((rest[i][0],rest[i][1]))-V((0,1.38*k))).length>2*k for i in f.vertices)]
legsv=[i for i,g in enumerate(kind) if g=='Trousers']
deep=(0,0)
for t in track[::2]:
    pts=[V(q) for q in t['man']]
    tree=BVHTree.FromPolygons(pts,skirt)
    low=min(pts[i].z for f in skirt for i in f)
    mid=sum((pts[i] for f in skirt for i in f),V())/sum(len(f) for f in skirt)
    for i in legsv:
        q=pts[i]
        if q.z<low+.4*k: continue
        a=V((mid.x,mid.y,q.z)); d=q-a
        if d.length<1: continue
        hit=tree.ray_cast(a,d.normalized())
        if hit[0] and d.length-hit[3]>deep[0]: deep=(round(d.length-hit[3],2),t['f'])
print('trousers through the skirt at most (depth, frame)',deep)
gap=min(float(np.sqrt(((t['c'][:,None,:2]-t['R'][None,::3,:2])**2).sum(2)+(t['c'][:,None,2]-t['R'][None,::3,2])**2).min()) for t in track[::4])
print('stick to right boot, nearest %.2f'%gap,flush=True)

# ---- save ---------------------------------------------------------------------------------------------------
rig['ground_units_per_second']=rate/CYCLE*60
show('Stand',1)
for o in bpy.data.objects: o.select_set(o in (rig,man,cane))
bpy.context.view_layer.objects.active=rig
if '--check' not in sys.argv:
    bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,export_animations=True,
        export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True,
        export_vertex_color='NONE',export_image_format='AUTO',export_extras=True)
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lib')); import palette_uv; palette_uv.fix(file)      # no white points at the edges
    print(file,file.stat().st_size,'bytes',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'OldMan.blend'),compress=True)

if '--preview' in sys.argv:
    dest=Path(os.environ.get('R_OUT',out/'frames')); dest.mkdir(parents=True,exist_ok=True)
    sc.render.engine='CYCLES'
    sc.cycles.samples=int(os.environ.get('R_SAMPLES','4')); sc.cycles.use_denoising=True
    sc.render.use_persistent_data=True
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('Studio'); sc.world.color=(.54,.48,.442)
    # A striped floor that moves with the ground speed shows any sliding foot.
    ground=[]
    for i in range(-14,15):
        bpy.ops.mesh.primitive_plane_add(size=1,location=(0,i*rate/4,-.02)); o=bpy.context.object
        o.scale=(60,rate/8,1)
        m=bpy.data.materials.new('Stripe')
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.46,.40,.33,1)
        o.data.materials.append(m); ground.append(o)
    bpy.ops.mesh.primitive_plane_add(size=1700,location=(0,0,-.05))
    m=bpy.data.materials.new('Limestone')
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.51,.449,.392,1)
    bpy.context.object.data.materials.append(m)
    for p,w,r,c in [((-32,-45,60),39600,37,(1,.82,.67)),((39,-28,36),21300,31,(.68,.83,1)),((14,26,54),49700,24,(1,.88,.67))]:
        bpy.ops.object.light_add(type='AREA',location=p); l=bpy.context.object
        l.data.energy=w; l.data.size=r; l.data.color=c
        l.rotation_euler=(V((0,0,17))-l.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(); cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'; cam.data.ortho_scale=float(os.environ.get('R_SCALE','41'))
    sc.render.resolution_x,sc.render.resolution_y=[int(v) for v in os.environ.get('R_SIZE','400x460').split('x')]
    look=V([float(v) for v in os.environ.get('R_LOOK','0,-2,15.3').split(',')])
    angles={'front':(-38,18),'side':(-90,6),'back':(142,20),'left':(90,8),'face':(0,8),'hand':(172,14),'handside':(118,30)}
    for view in os.environ.get('R_VIEWS','front,side,back').split(','):
        a,e=[radians(v) for v in angles[view]]
        cam.location=look+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*120
        cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
        for f in range(0,CYCLE,int(os.environ.get('R_STEP','2'))):
            show('Walk',f+1)
            for i,o in enumerate(ground): o.location.y=((i-14)+(4*f/CYCLE)%1)*rate/4
            sc.render.filepath=str(dest/('%s_%02d.png'%(view,f)))
            bpy.ops.render.render(write_still=True)
    print('pictures in',dest,flush=True)

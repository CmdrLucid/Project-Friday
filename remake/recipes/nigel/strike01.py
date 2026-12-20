"""Extend the outward slash. Open shoulder01/Nigel.blend."""
from pathlib import Path
import bpy,sys
from math import *
from mathutils import Matrix as M,Vector as V,Euler
from mathutils.bvhtree import BVHTree
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/strike01'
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
sword=tr((3.75,-1,13.4),(-.377,.08,1.22),(.074,.05,.045),(1,1,1))
guard=sword@V((3.75,-1.08,13.42))
axis=(sword.to_3x3()@V((.02,.85,-.54))).normalized()
edge=(sword.to_3x3()@V((0,.54,.85))).normalized()
flat=axis.cross(edge).normalized()
origin=guard-axis*2.08
bladebasis=frame(flat,axis,edge)
# Rest transform from slash05 before animation.
offset=rz(-2)@rx(9.2)@M.Rotation(-.12,4,axis)
guard+=V((.32,2.45,-1.30))
bladebasis=offset@bladebasis
axis=offset@axis;flat=offset@flat;edge=offset@edge
origin=guard-axis*2.08

clipnames=('Stand','Walk','Run','Jump','Slash','Hit','Sleep','Death','ClimbUp','ClimbDown','Carry','CarryWalk','CarryJump','PickUp','Throw','PutDown')
check='--check' in sys.argv
def fmt(v):return tuple(round(x,2) for x in v)


def rotate(p,r):return T(p)@r@T(-V(p))
def joint(n):return rig.data.bones[n].head_local.copy()
def align(start,end,p,q):
    r=(end-start).rotation_difference(q-p).to_matrix().to_4x4()
    return T(p)@r@T(-start)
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
focus=hero.shape_key_add(name='Determined',from_mix=False)
for i,n in labels.items():
    p=inv@me.vertices[i].co
    x,y,z=p
    if y>-2.4:continue
    a=abs(x)
    if n=='lip':
        u=(x-.08)/1.34
        p.z+=.17-.43*u*u-.14*u-.14*smooth((x-1.08)/.42)
    elif n=='brow':
        p.z-=.78-.77*smooth((a-.64)/2.12)+(.19 if x>0 else -.10)*smooth((a-1)/1.7)
        p.x-=copysign(.13*(1-smooth((a-.58)/2.55)),x)
    elif 22.45<z<24.75 and .45<a<3.36:
        p.z=23.54+(z-23.63)*.81+.14*(a-1.88)
    elif n=='rose' and z<21.3 and a<.82:
        p.z+=.13-.14*x
    else:continue
    p.y=surface(p.x,p.z)+y-surface(x,z)
    focus.data[i].co=headSpace@p
rig['Determined']=0.
driver=focus.driver_add('value').driver
var=driver.variables.new();var.name='attack';var.type='SINGLE_PROP'
var.targets[0].id=rig;var.targets[0].data_path='["Determined"]'
driver.expression='attack'
for name in clipnames:
    end=action(name)
    for t,val in ([(0,0.),(5,.41),(11,.96),(15,1.),(31,1.),(39,.72),(48,.04),(52,0.),(54,0.)] if name=='Slash' else [(0,0.),(end-1,0.)]):
        rig['Determined']=val
        rig.keyframe_insert(data_path='["Determined"]',frame=t+1)

action('Slash')
seq=[pose(t+1) for t in range(55)]
L=14.6
soles={side:[v.co.copy()-joint('Boot'+side) for v in me.vertices if v.co.z<.93 and v.co.x*s>0] for s,side in sides}
last={}
def key(n,m,t):
    pb=rig.pose.bones[n]
    rest=pb.bone.matrix_local
    relative=m[n] if not pb.parent else m[pb.parent.name].inverted()@m[n]
    local=rest.inverted()@relative@rest
    q=local.to_quaternion()
    if t:q.make_compatible(last[n])
    last[n]=q
    pb.rotation_quaternion=q
    pb.location=local.translation
    for path in ('rotation_quaternion','location'):pb.keyframe_insert(data_path=path,frame=t+1)
def twist(m,n,r):return rotate(m[n]@joint(n),rz(r))
for t,m in enumerate(seq):
    def k(*pairs):return curve(t,pairs)
    drive=k((0,0),(7,0),(12,.35),(16,.83),(21,1),(29,.94),(35,.66),(45,0),(54,0))
    advance=T((k((0,0),(9,-1.62),(13,-.39),(18,1.98),(24,2.38),(31,2),(40,.71),(48,0),(54,0)),-1.71*drive,0))
    pelvis=advance@rotate(m['Hips']@V((0,0,13.07)),rz(-14*drive+k((0,0),(11,9),(16,0),(54,0))))
    body=k((0,0),(13,15),(17,6),(19,-2),(21,-12),(23,-23),(27,-35),(30,-34),(33,-30),(39,-14),(46,0),(54,0))
    turn=advance@rotate(m['Body']@V((0,0,13.68)),rz(body))
    gaze=k((0,0),(16,0),(21,-6),(28,-17),(34,-13),(43,0),(54,0))
    head=turn@twist(m,'Head',gaze-body)
    extra=k((0,0),(13,4),(19,0),(21,-6),(23,-14),(27,-24),(30,-24),(35,-16),(43,0),(54,0))
    arm=turn@twist(m,'Upper arm.R',extra)
    hand=arm@twist(m,'Hand.R',.48*extra+k((0,0),(13,10),(18,0),(54,0)))
    for transform,nameset in [(pelvis,['Hips','Sword']),(turn,['Body']),(head,['Head']),(arm,['Upper arm.R','Forearm.R']),(hand,['Hand.R','Blade'])]:
        for n in nameset:m[n]=transform@m[n]
    # The left boot leads on the scabbard side. Roll the rear heel about a fixed toe.
    for s,side in sides:
        H,K,A=[joint(b+side) for b in ('Thigh','Shin','Boot')]
        h=m['Hips']@H
        if s>0:
            step=k((0,0),(5,0),(10,.43),(15,1),(34,1),(40,.59),(47,0),(54,0))
            lift=k((0,0),(5,0),(10,1.68),(13,.87),(15,0),(34,0),(40,1.06),(47,0),(54,0))
            toe=k((0,0),(5,0),(8,11),(13,-12),(15,0),(34,0),(39,10),(46,0),(54,0))
            rot=rz(5-10*step)@rx(toe)
            pos=V((.47+.63*step,-.67-5.74*step,0))
        else:
            toe=k((0,0),(10,0),(15,9),(20,21),(26,24),(33,16),(40,0),(54,0))
            rot=rz(-17)@rx(toe)
            lift=0
            pivot=V((0,-3.66,-2.62))
            pos=V((-.51,1.32,0))+rz(-17)@pivot-rot@pivot
        target=A+pos
        target.z=lift-min((rot@v).z for v in soles[side])
        line=target-h
        distance=line.length
        line.normalize()
        bend=V((s*.39-.27*drive,-1,0))
        bend=(bend-line*line.dot(bend)).normalized()
        l1,l2=(K-H).length,(A-K).length
        projection=(l1*l1-l2*l2+distance*distance)/(2*distance)
        knee=h+line*projection+bend*sqrt(max(.001,l1*l1-projection*projection))
        assert distance<l1+l2-.07,(t,s,distance-l1-l2)
        m['Thigh'+side]=align(H,K,h,knee)
        m['Shin'+side]=align(K,A,knee,target)
        m['Boot'+side]=T(target)@rot@T(-A)
    for n in ['Hips','Body','Head','Upper arm.R','Hand.R','Blade','Thigh.R','Thigh.L','Shin.R','Shin.L','Boot.L','Boot.R']:key(n,m,t)
for t,m in enumerate(seq):
    real=pose(t+1)
    for n in ['Blade','Hand.R','Sword','Head','Boot.L','Boot.R','Forearm.R']:
        err=max(abs(x) for r in real[n]-m[n] for x in r)
        assert err<.001,(t,n,err)
    if t in (0,10,14,20,23,26,28,54):
        print('verify',t,'expression',round(focus.value,3),'blade',fmt(real['Blade']@guard),fmt(real['Blade']@(guard+axis*L)),'feet',*[fmt(real[n]@joint(n)) for n in ('Boot.L','Boot.R')],flush=True)
    if 12<=t<=26:
        assert all(abs((real['Blade']@pt).z-14.4)<.001 for pt in (origin,guard,guard+L*axis))
    if 15<=t<=34:
        assert (real['Boot.L']@joint('Boot.L')-seq[15]['Boot.L']@joint('Boot.L')).length<.001
def heading(t):
    direction=seq[t]['Blade'].to_3x3()@axis
    return degrees(atan2(direction.x,-direction.y))
print('verify blade sweep',heading(14)-heading(27),flush=True)

# Sample the actual blade between keys, including its rotated grip and wrist.
points=[]
for i in range(129):
    sc.frame_set(14+i//8,subframe=(i%8)*.125)
    pb=rig.pose.bones['Blade']
    points.append(pb.matrix@pb.bone.matrix_local.inverted())
def arc(j,inset,width,span,offset):
    wash=j==4
    cols=9 if wash else 2
    rows=65
    def shape(t):
        begin=max(13.5,t-span)
        end=min(27.5,t-offset)
        if end<begin:begin=end=13.5
        vs=[]
        fade=min(1.,(end-begin)/3.)*max(0.,min(1.,(33.-t)/4.3))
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
    keys=bpy.data.objects['Wide stroke '+str(j)].data.shape_keys.key_blocks
    for t in range(15,34):
        for p,v in zip(keys[str(t)].data,shape(t)):p.co=v
for j,args in enumerate([(0,.36,14.4,.016),(4.20,.214,11.4,.055),(8.22,.169,8.35,.085),
                         (11.74,.116,6.65,.122),(0,0,14.4,.024)]):
    arc(j,*args)

if not check:
    from shutil import copyfile
    for name in ('CarryWalk','CarryJump'):
        copyfile(out.parent/'shoulder01'/(name+'.json'),out/(name+'.json'))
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
action('Slash')
if not check:
    (out/'frames').mkdir(exist_ok=True)
    for t in range(0,55,2):
        snap('frames/f%02d'%(t//2),t+1,-28,28,(-4,-2,14),59,532,412)
    for t in (0,20):
        snap('Blick%d'%t,t+1,19 if t==0 else 8,5,seq[t]['Head']@headSpace@V((0,-3,24)),16,396,324)
    snap('Von_oben',28,0,73,(-3,-3,12),60,536,536)
    snap('Ausfall',16,36,22,(0,-3,14),44,446,396)

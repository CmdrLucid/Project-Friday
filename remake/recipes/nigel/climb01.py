"""Blender 5.2 on carryjump01/Nigel.blend. Climb two rungs per cycle in either direction."""
import bpy,sys,json,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as V,Matrix as M,Euler
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/climb01'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
rig=next(o for o in sc.objects if o.type=='ARMATURE')
parts=[o for o in sc.objects if o.type=='MESH' and o.parent==rig]
hero=max(parts,key=lambda o:len(o.data.vertices))
for o in list(sc.objects):
    if o.type=='MESH' and o.parent==None and o.animation_data and o.animation_data.action and abs(o.scale.x-.5)<.001:
        bpy.data.objects.remove(o,do_unlink=True)
ad=rig.animation_data
assert ad.action.name=='Jump study'
ad.action.use_fake_user=False
ad.action=bpy.data.actions['Stand']
ad.action_slot=ad.action.slots[0]
bpy.data.actions.remove(bpy.data.actions["Jump study"])
sc.frame_set(1)
base={b.name:b.matrix@b.bone.matrix_local.inverted() for b in rig.pose.bones}
ad.action.use_fake_user=True
rig.animation_data_clear()
T=M.Translation
def rx(a):return M.Rotation(radians(a),4,'X')
def ry(a):return M.Rotation(radians(a),4,'Y')
def rz(a):return M.Rotation(radians(a),4,'Z')
def rot(p,r):return T(p)@r@T(-V(p))
def joint(n):return rig.data.bones[n].head_local.copy()
def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3-2*x)
def solve(a,b,c,p,q,pole):
    axis=(q-p).normalized()
    r=(q-p).length
    l=(b-a).length;h=(c-b).length
    k=(l*l-h*h+r*r)/(2*r)
    return p+axis*k+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,l*l-k*k)),r-l-h
def align(a,b,p,q,turn=M.Identity(4)):
    return T(p)@(turn@(b-a)).rotation_difference(q-p).to_matrix().to_4x4()@turn@T(-a)
def keys(mats,f):
    for pb in rig.pose.bones:
        rest=pb.bone.matrix_local
        rel=mats[pb.name]
        if pb.parent:rel=mats[pb.parent.name].inverted()@rel
        local=rest.inverted()@rel@rest
        q=local.to_quaternion()
        if f>1:q.make_compatible(pb.rotation_quaternion)
        pb.rotation_quaternion=q
        pb.location=local.to_translation()
        for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=f)
sides=[(1,'.L'),(-1,'.R')]
pivots={};palms={};feet={}
for s,side in sides:
    basis=M.Diagonal((.985,.985,.985,1.))@T((s*4.19,-.41+.23*s,19.66))@Euler((.045 if s==1 else -.09,-.149 if s==1 else .05,.036)).to_matrix().to_4x4()@M.Diagonal((.858,.899,1.076,1.))@T((-4.4*s,0,-18))
    pivots[side]=basis@V((s*4.74,-.035,15.10))
    palm=basis@V((s*5.34,-1.47,9.57))
    ori=basis.to_quaternion().to_matrix().to_4x4()@rz(-s*degrees(.28))
    palms[side]=T(palm)@ori
    # Forefoot contact under the tread, corrected for the toe-out of the boot mesh.
    feet[side]=rz(-s*degrees(.32))@T(-joint('Boot'+side))
pitch=5.0
Y=-8.05
radius=.49
duration=72
def motion(phase,side0,hand,down):
    j=floor((phase-side0)/2)
    t=phase-side0-2*j
    start=side0+2*j
    # The moving hand leads on ascent. A descending boot searches for its support first.
    a,b=(.015,.947) if hand else (.15,.995)
    if down:a,b=(.06,.918) if hand else (.19,.99)
    u=max(0,min(1,(t-a)/(b-a)))
    free=sin(pi*u)**2
    rise=smooth((u-.09)/.82)
    z=pitch*(start+2*rise)
    return z,free,u
def displacement(phase):
    return phase*pitch-.41*sin(tau*phase)
def pose(phase,down=False):
    height=displacement(phase)
    wave=sin(pi*phase)
    sway=cos(pi*phase-.91)
    lead=cos(pi*phase+.3)
    pump=cos(tau*phase-.5)
    y=.55+.28*pump
    shift=T((.56*sway,y,height-1.11))
    hips=T((0,0,-.52))@shift@rot((0,0,13.07),rz(6*lead)@ry(-2.2*lead))
    lean=(4.8 if not down else 3.2)-1.5*pump
    chest=shift@rot((0,0,13.5),rz(-7*lead)@ry(3.6*lead)@rx(lean))
    gaze=(13 if down else -11)+1.4*wave
    head=chest@rot(joint('Head'),rx(gaze-lean)@ry(-2.7*lead)@rz(5*lead))
    m={'Hips':hips,'Body':chest,'Head':head,
       'Fringe':head@rot(joint('Fringe'),rx(1.7*pump)),
       'Nape':head@rot(joint('Nape'),rx(2.6*pump)),
       'Pack':T((0,.06*pump,-.16*sin(tau*phase)))@chest@rot(joint('Pack'),rz(3.6*wave)@rx(2.5*pump))}
    m['Blade']=m['Sword']=hips@rot((3.45,1.1,14.4),rx(3+4.2*cos(pi*phase-.22))@rz(-10+2*wave))@base['Sword']
    check=[]
    for s,side in sides:
        thigh,shin,boot=[n+side for n in ('Thigh','Shin','Boot')]
        H,K,A=[joint(n) for n in (thigh,shin,boot)]
        h=hips@H
        fz,u,t=motion(phase,1 if s>0 else 0,False,down)
        # Clear the edge on lift, pass the middle rung, then draw the ball of the foot onto the next.
        back=3.12*smooth(t/.32)*(1-smooth((t-.72)/.28))
        angle=6+14*u
        roll=rx(angle)@rz(s*3)
        contact=V((s*(3.28+.22*u),Y+back,fz+radius+.086+.68*sin(pi*t)**2))
        m[boot]=T(contact)@roll@T((0,3.52,2.61))@feet[side]
        ankle=m[boot]@A
        knee,ex=solve(H,K,A,h,ankle,V((s*1.14,-1.05,.08)))
        m[thigh]=align(H,K,h,knee)
        m[shin]=align(K,A,knee,ankle)
        upper,fore,hand,curl=[n+side for n in ('Upper arm','Forearm','Hand','Curl')]
        sh=joint(upper)+V((-.24*s,0,1.28))
        el=pivots[side]
        wr=joint(hand)+V((-.13*s,0,.24))
        hz,v,r=motion(phase,0 if s>0 else 1,True,down)
        hz+=pitch*4
        opening=smooth(r/.15)*(1-smooth((r-.82)/.18))
        pull=smooth((r-.09)/.22)*(1-smooth((r-.65)/.22))
        lift=smooth(r/.18)*(1-smooth((r-.82)/.18))
        knuckle=V((s*(5.83+.41*v),Y-.02+3.55*pull,hz+1.32+.92*lift-.38*pull))
        orient=rx(-6+4*opening-22*pull)@rz(-s*90)@ry(-s*90)
        m[hand]=T(knuckle)@orient@palms[side].inverted()
        m[curl]=m[hand]@rot(joint(curl),ry(s*((30 if s>0 else 26)-41*opening)))
        wrist=m[hand]@wr+V((0,.76 if s>0 else .30,-.24))
        shoulder=chest@sh+V((.15*s,-.94,.13*(hz-height-22)))
        delta=wrist-shoulder
        extension=max(0.,delta.length-(el-sh).length-(wr-el).length+.13)
        shoulder+=delta.normalized()*extension
        elbow,_=solve(sh,el,wr,shoulder,wrist,V((s*.78,.32,-1)))
        m[upper]=align(sh,el,shoulder,elbow,rx(-54))
        m[fore]=align(el,wr,elbow,wrist,rx(-110)@rz(72*s))
        check.append((ex,extension,(m[upper]@el-m[fore]@el).length))
    return m,check
def newclip(name,poses):
    rig.animation_data_clear()
    for i,m in enumerate(poses):keys(m,i+1)
    rig.animation_data.action.name=name
    rig.animation_data.action.use_fake_user=True
    sc.frame_set(1)
def take(p,down=False):
    return pose(p,down)[0]

cam=sc.camera
def view(az,elev,look,size,w,h):
    a,e=map(radians,(az,elev))
    aim=V(look)
    cam.location=aim+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*158
    cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=size
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
def still(i,name):
    sc.frame_set(i+1)
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
sc.render.fps=60
sc.render.use_persistent_data=True
sc.cycles.samples=2
sc.frame_start=1;sc.frame_end=duration+1;sc.frame_step=1
sc.timeline_markers.clear()
test='--check' in sys.argv
def translated(m,z):return {k:T((0,0,z))@mat for k,mat in m.items()}
for down,name in [(False,'ClimbUp'),(True,'ClimbDown')]:
    frames=[]; checks=[]
    for i in range(duration+1):
        p=2*(1-i/duration if down else i/duration)
        m,ch=pose(p,down)
        checks.extend(ch)
        frames.append(translated(m,-p*pitch))
    print(name,'peak leg, shoulder, elbow',np.max(checks,axis=0),'loop error',max(np.max(np.abs(np.array(frames[0][n])-np.array(frames[-1][n]))) for n in m),flush=True)
    assert np.max(checks,axis=0)[0]<0 and np.max(checks,axis=0)[2]<.0001
    assert max(np.max(np.abs(np.array(frames[0][n])-np.array(frames[-1][n]))) for n in m)<.0001
    if not test:newclip(name,frames)
if not test:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=rig
    for o in [rig,*parts]:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/'Nigel.glb'),export_format='GLB',use_selection=True,export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)

if test:
    groups={g.index:g.name for g in hero.vertex_groups}
    verts={}
    for v in hero.data.vertices:
        if v.groups:
            n=groups[max(v.groups,key=lambda g:g.weight).group]
            verts.setdefault(n,[]).append((*v.co,1))
    for n in list(verts):verts[n]=np.array(verts[n],dtype=np.float32).T
    for down in (False,True):
        low={}
        for i in range(73):
            p=i/36
            m=take(p,down)
            for n in verts:
                if n not in m or not n.startswith(("Boot","Hand","Curl","Forearm")):continue
                x,y,z,_=np.asarray(m[n],dtype=np.float32)@verts[n]
                d=np.hypot(y-Y,z-pitch*np.round(z/pitch))-radius
                a=d.argmin()
                low[n]=min(low.get(n,(100,)),(float(d[a]),p,x[a],y[a]-Y,z[a]))
        for n,r in sorted(low.items()):
            if r[0]<.3:print("contact",down,n,*np.round(r,3),flush=True)

# Separate preview set
def mat(name,c,d=None):
    ma=bpy.data.materials.new(name)
    ma.use_nodes=True
    ma.diffuse_color=(*c,1)
    nt=ma.node_tree
    def connect(a,b):nt.links.new(a,b)
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=.67
    if d:
        uv=nt.nodes.new('ShaderNodeTexCoord')
        v=nt.nodes.new('ShaderNodeVectorMath')
        v.operation='MULTIPLY'
        v.inputs[1].default_value=(5,5,1.3 if name=='Ash' else 3.2)
        connect(uv.outputs['Generated'],v.inputs[0])
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=3.5
        connect(v.outputs[0],noise.inputs[0])
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        for el,pos,color in zip(ramp.color_ramp.elements,[.24,.77],[c,d]):el.position=pos;el.color=(*color,1)
        connect(noise.outputs[0],ramp.inputs[0])
        connect(ramp.outputs[0],bs.inputs['Base Color'])
    else:bs.inputs['Metallic'].default_value=.55
    return ma
oak=mat('Oak',(.072,.029,.012),(.38,.178,.068))
ash=mat('Ash',(.16,.063,.021),(.55,.294,.13))
iron=mat('Iron',(.075,.067,.057))
def beam(name,loc,dimensions,material,bevel=.12,cyl=False):
    if cyl:bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=1,depth=2,location=loc)
    else:bpy.ops.mesh.primitive_cube_add(size=2,location=loc)
    o=bpy.context.object;o.name=name;o.data.materials.append(material)
    o.data.transform(M.Diagonal((*[d/2 for d in dimensions],1)))
    if cyl:o.rotation_euler.y=pi/2
    mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=bevel;mod.segments=3
    o.modifiers.new('Normals','WEIGHTED_NORMAL')
offset=6
for s,_ in sides:
    beam('Oak rail',(s*8.62,Y,37),(1.6,2.1,74),oak,.19)
    for z in (2,offset+pitch*12+2):
        beam('Strap',(s*8.62,Y,z),(1.73,2.22,1.17),iron,.11)
for n in range(14):
    z=offset+pitch*n
    beam('Rung',(0,Y,z),(2*radius,2*radius,19.12),ash,.07,True)
    for s,_ in sides:beam('Peg',(s*9.58,Y,z),(.47,.47,.12),iron,.046,True)
if test:
    poses=[translated(take(p),offset) for p in (0,.43,.85,1.1,1.6)]
    newclip('Test',poses)
    view(62,12,(0,-5,32),22,384,384)
    still(2,'hands4')
    view(129,16,(0,-3,28),58,418,546)
    for i in (0,2):still(i,'pose%d'%i)

else:
    def turn(p,w):
        a,b=take(p),take(p,True)
        return {k:a[k].lerp(b[k],smooth(w)) for k in a}
    demo=[take(i/36) for i in range(109)]
    demo += [turn(3,(i-2)/14) for i in range(1,19)]
    demo += [take(3-i/36,True) for i in range(1,109)]
    demo += [turn(0,1-(i-2)/14) for i in range(1,19)]
    newclip('Ladder study',[translated(m,offset) for m in demo])
    for i,title in [(0,'Up'),(108,'Look down'),(126,'Down'),(234,'Look up')]:
        sc.timeline_markers.new(title,frame=i+1)
    sc.frame_start=1;sc.frame_end=len(demo);sc.frame_step=3
    view(132,17,(0,-3,28),58,432,558)
    sc.render.filepath=str(out/'climb_')
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
    sc.render.use_overwrite=False
    bpy.ops.render.render(animation=True)
    view(39,9,(0,-6,29),25,472,472)
    still(0,'Griff')

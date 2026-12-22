"""Slime (the game's Bubble enemy), clear jelly without a face. Blender 5.2, factory startup.
Reference: graphic 30, entity types 60 61 62 129 130 131 (one drawing, six palettes).
  a0 / a4   crawl: the front reaches out, a lump wanders from tail to head, the tail follows
  a8 .. a20 jump: long upright drop / bean with a hollow side; two flat poses leaning left / right = the shiver
Clips (60 fps): Stand (breath), Walk, Wobble (64 frames, swings every 4 like EnemyAI_Bubble1), Jump (in place),
Hit (blow from the front) and Burst (swells until it pops, the drops are made by godot/slime.gd).
The whole body follows one deformation field. All frames of all clips are reduced to a few morph targets
(singular value decomposition), so there is no skeleton. The jelly look is a Godot shader (godot/slime.gdshader),
the GLB material is only a fallback. Output: slime/Slime.blend, game/near/slime/Slime.glb
"""
import os
from pathlib import Path
from math import sin, cos, pi, tau
import bpy
import numpy as np

base=Path(os.environ.get('LANDSTALKER_REMAKE_ASSETS',Path.home()/'.landstalker_remake/assets'))
out=base/'slime'; game=base/'game/near/slime'
for d in (out,game): d.mkdir(parents=True,exist_ok=True)

# Measured on the standing frame: 29 x 22 px in the game's projection (width = 2 sqrt(2) R,
# height = R/sqrt(2) + sqrt(R*R/2 + H*H)) gives R 10.25 and H 12.8 units.
R,H,FOOT,WAIST=10.25,12.8,8.5,4.3
STRIDE=7.0                       # ground covered by one crawl cycle
FRAMES={'Stand':96,'Walk':44,'Wobble':64,'Jump':68,'Hit':34,'Burst':12}
TAKEOFF,LAND=13,44               # frames of Jump between which the figure is in the air

# ---- shape ---------------------------------------------------------------------------------------------------
verts,faces,mats=[],[],[]
def rings(rows,n,mat):
    """rows of (radius, z); radius 0 = one point."""
    last=None
    for r,z,*c in rows:
        cx,cy=(c+[0,0])[:2]
        ids=[]
        for j in range(n if r else 1):
            a=tau*j/n
            ids.append(len(verts)); verts.append((cx+r*sin(a),cy-r*cos(a),z))
        if last:
            m=max(len(ids),len(last))
            for i in range(m):
                f=[last[i%len(last)],ids[i%len(ids)],ids[(i+1)%len(ids)],last[(i+1)%len(last)]]
                f=list(dict.fromkeys(f)); faces.append(f); mats.append(mat)
        last=ids
dome=[(R*sin(a)**.94,WAIST+(H-WAIST)*cos(a)) for a in (pi/2*i/20 for i in range(1,21))]
under=[(FOOT+(R-FOOT)*cos(a),WAIST*(1-sin(a))) for a in (pi/2*i/8 for i in range(1,9))]
floor=[(FOOT*(1-i/10),0) for i in range(1,10)]
rings([(0,H)]+dome+under+floor+[(0,0)],56,0)
# The line of the contact patch, seen through the body.
shell=len(verts)
# Angle below the waist that every lower row takes on the round underside in the air (90 degrees = lowest point).
below=np.full(shell,-1.)
for i in range(18):
    first=1+(20+i)*56; below[first:first+56]=pi/2*(i+1)/18
below[shell-1]=pi/2
ring=len(verts)
rings([(7.75+.34*cos(a),.62+.34*sin(a)) for a in (tau*i/8 for i in range(9))],48,1)
ring=slice(ring,len(verts))
# (Trapped bubbles were tried: they read as extra glints and turned with the body. User 2026-12-22: out.)
rest=np.array(verts)

# ---- one deformation field for every clip ------------------------------------------------------------------
def smooth(x):
    x=np.clip(x,0,1); return x*x*(3-2*x)
def keys(t,table):
    """Smooth curve through (time, value), flat ends, no overshoot."""
    ts=[a for a,b in table]; vs=[b for a,b in table]
    if t<=ts[0]: return vs[0]
    if t>=ts[-1]: return vs[-1]
    i=max(j for j in range(len(ts)-1) if ts[j]<=t)
    def slope(j):
        if j in (0,len(ts)-1): return 0
        a=(vs[j]-vs[j-1])/(ts[j]-ts[j-1]); b=(vs[j+1]-vs[j])/(ts[j+1]-ts[j])
        return 0 if a*b<=0 else 2*a*b/(a+b)
    h=ts[i+1]-ts[i]; x=(t-ts[i])/h
    return vs[i]*(1+2*x)*(1-x)**2+slope(i)*h*x*(1-x)**2+vs[i+1]*x*x*(3-2*x)+slope(i+1)*h*x*x*(x-1)

def deform(tall=1,air=0,bend=0,lean=(0,0),front=0,back=0,lump=0,at=0,swell=1):
    x,y,z=rest.T.copy()
    s=y/R; up=z/H; rad=np.hypot(x,y)/R
    # Crawl: both ends move on their own, the mass gathers around `at` (-1 head .. 1 tail).
    length=1+(back-front)/(2*R)
    local=(1+lump*(1.25*np.exp(-((s-at)/.50)**2)-.52))/length
    y=y+front*(1-s)/2+back*(1+s)/2
    x=x*(1+.22*(local-1))
    # Stretch and squash keep the amount of jelly about the same.
    wide=tall**(-.75 if tall>1 else -.55)
    x,y,z=x*wide,y*wide,z*tall*local
    # In the air the flat bottom becomes round, the top fuller, and the contact line is gone.
    low=np.nonzero(below>=0)[0]; a=below[low]
    side=np.arctan2(rest[low,0],-rest[low,1]); w=R*wide; deep=6.4
    for v,goal in ((x,w*np.cos(a)*np.sin(side)),(y,-w*np.cos(a)*np.cos(side)),(z,deep*(1-np.sin(a)))):
        v[low]+=air*(goal-v[low])
    # The rows above move up to meet the new waist.
    high=np.arange(20*56+1); lift=np.clip((H-rest[high,2])/(H-WAIST),0,1)**2
    z[high]+=air*(deep-WAIST*tall)*lift
    full=1+air*.20*np.clip(up,0,1)**2*(1.6-up)
    x,y=x*full,y*full
    x[ring]*=1-air; y[ring]*=1-air; z[ring]=z[ring]*(1-air)+2*air
    h=max(H*tall,1)
    hollow=1-(2*np.clip(z/h,0,1)-1)**2
    y=y+bend*(hollow-.45)
    k=np.clip(z/h,0,None)**1.35
    return np.stack([(x+lean[0]*k)*swell,(y+lean[1]*k)*swell,z*swell],1)

def frame(clip,f):
    n=FRAMES[clip]; u=(f%n)/n if clip in ('Stand','Walk','Wobble') else f/n
    if clip=='Stand':
        b=sin(tau*u)
        return deform(tall=1+.028*b,lean=(.22*sin(tau*u),.14*sin(2*tau*u)))
    if clip=='Walk':
        front=-STRIDE*(smooth(u/.46)-u)
        back=-STRIDE*(smooth((u-.48)/.52)-u)
        lump=keys(u,[(0,0),(.27,.66),(.5,.42),(.74,.70),(1,0)])
        at=.62-1.24*smooth((u-.12)/.72)
        return deform(tall=1+.035*sin(tau*u-pi/2)+.035,front=front,back=back,lump=lump,at=at)
    if clip=='Wobble':
        env=float(smooth(u/.12)*smooth((1-u)/.3))
        a=tau*f/8
        return deform(tall=1-.075*env+.03*env*cos(2*a),lean=(1.75*env*sin(a),.25*env*sin(a*.5)))
    if clip=='Jump':
        return deform(
            tall=keys(f,[(0,1),(8,.66),(14,1.42),(19,1.68),(27,1.54),(35,1.66),(42,1.40),(45,1.0),(49,.60),(55,1.16),(61,.94),(68,1)]),
            air=keys(f,[(0,0),(11,0),(17,1),(40,1),(46,0),(68,0)]),
            bend=keys(f,[(0,0),(15,0),(26,4.4),(35,.4),(40,1.8),(46,0),(68,0)]),
            lean=(0,keys(f,[(0,0),(8,1.1),(15,-2.6),(24,-.9),(40,-.6),(49,.9),(56,-.5),(68,0)])))

    if clip=='Hit':
        return deform(tall=keys(f,[(0,1),(4,.74),(11,1.20),(18,.91),(25,1.04),(34,1)]),
            lean=(0,keys(f,[(0,0),(4,5.2),(12,-2.8),(19,1.4),(26,-.5),(34,0)])),
            front=keys(f,[(0,0),(4,2.2),(11,-.8),(18,0),(34,0)]),back=keys(f,[(0,0),(5,1.8),(12,-.5),(20,0),(34,0)]))
    if clip=='Burst':
        return deform(tall=keys(f,[(0,1),(4,.70),(12,1.12)]),lean=(0,keys(f,[(0,0),(4,2.6),(12,0)])),swell=keys(f,[(0,1),(4,1.0),(12,1.30)]))

shapes,index=[],[]
for clip,n in FRAMES.items():
    for f in range(n+1):
        shapes.append(frame(clip,f)); index.append((clip,f))
shapes=np.array(shapes)
for clip in FRAMES:
    a=shapes[index.index((clip,0))]; b=shapes[index.index((clip,FRAMES[clip]))]
    print(clip,'loop error',round(float(abs(a-b).max()),5),'height %.1f..%.1f'%tuple(f(shapes[i][:,2].max() for i in range(len(index)) if index[i][0]==clip) for f in (min,max)),
          'lowest %.3f'%min(shapes[i][:,2].min() for i in range(len(index)) if index[i][0]==clip))

# ---- few morph targets instead of hundreds of frames ---------------------------------------------------------
flat=(shapes-rest).reshape(len(shapes),-1)
U,S,Vt=np.linalg.svd(flat,full_matrices=False)
for count in range(1,40):
    err=abs(U[:,:count]*S[:count]@Vt[:count]-flat).max()
    if err<.06: break
weight=U[:,:count]*S[:count]
size=abs(weight).max(0); weight/=size; target=Vt[:count]*size[:,None]
print(count,'morph targets, largest error %.3f units'%err)

# ---- Blender -------------------------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.fps=60
me=bpy.data.meshes.new('Slime'); me.from_pydata(rest.tolist(),[],faces); me.update()
for p,m in zip(me.polygons,mats): p.material_index=m; p.use_smooth=True
def material(name,c,alpha):
    m=bpy.data.materials.new(name); b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Alpha'].default_value=alpha; b.inputs['Roughness'].default_value=.08
    if alpha<1: m.surface_render_method='BLENDED'
    me.materials.append(m)
material('Jelly',(.62,.66,.70),.5); material('Rim',(.22,.23,.25),1); 
ob=bpy.data.objects.new('Slime',me); sc.collection.objects.link(ob)
import bmesh
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
ob.shape_key_add(name='Basis')
for i in range(count):
    k=ob.shape_key_add(name='Flow%02d'%i); k.slider_min,k.slider_max=-1,1
    k.data.foreach_set('co',(rest+target[i].reshape(-1,3)).ravel()); k.value=0
block=me.shape_keys; ad=block.animation_data_create()
for clip,n in FRAMES.items():
    ad.action=bpy.data.actions.new(clip+'Shape')
    for i in range(count):
        key=block.key_blocks['Flow%02d'%i]
        for f in range(n+1):
            key.value=float(weight[index.index((clip,f)),i]); key.keyframe_insert('value',frame=f)
    act=ad.action; act.use_fake_user=True; ad.action=None
    track=ad.nla_tracks.new(); track.name=clip
    strip=track.strips.new(clip,0,act); strip.name=clip
    track.mute=clip!='Stand'
sc.frame_start,sc.frame_end=0,max(FRAMES.values()); sc.frame_set(0)
ob['stride']=STRIDE; ob['takeoff']=TAKEOFF; ob['land']=LAND
ob.select_set(True); bpy.context.view_layer.objects.active=ob
file=game/'Slime.glb'
bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,export_animations=True,
    export_animation_mode='NLA_TRACKS',export_morph=True,export_morph_normal=True,export_morph_animation=True,
    export_frame_range=False,export_force_sampling=True,export_optimize_animation_size=False,export_try_sparse_sk=False,export_extras=True)

# ---- surface directions ----------------------------------------------------------------------------------------
# A morph target only stores how its own shape at full strength turns the surface. Mixed shapes (the flat foot that
# becomes round in the air) then keep a wrong edge. Fit the stored directions to the real ones of all frames instead.
tri=np.array([(f[0],f[i],f[i+1]) for f in faces for i in range(1,len(f)-1)])
def normals(p):
    n=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]])
    v=np.zeros_like(p)
    for i in range(3): np.add.at(v,tri[:,i],n)
    return v/np.maximum(np.linalg.norm(v,axis=1),1e-9)[:,None]
real=np.array([normals(p) for p in shapes])
base_n=real[index.index(('Stand',0))]
# Each closed part may be wound the other way round: directions point away from the middle of the part.
parts=[(0,shell),(shell,ring.stop)]
for a,b in parts:
    c=rest[a:b].mean(0)
    if b==ring.stop: q=rest[a:b]-rest[a:b]*np.array([1,1,0])/np.hypot(rest[a:b,0],rest[a:b,1])[:,None]*7.75-np.array([0,0,.62])
    else: q=rest[a:b]-c
    if (q*base_n[a:b]).sum()<0: real[:,a:b]*=-1
base_n=real[index.index(('Stand',0))]
fit=np.linalg.lstsq(weight,(real-base_n).reshape(len(real),-1),rcond=None)[0].reshape(count,-1,3)
def check(d):
    n=base_n+np.einsum('fi,ivc->fvc',weight,d); n/=np.maximum(np.linalg.norm(n,axis=2),1e-9)[:,:,None]
    return np.degrees(np.arccos(np.clip((n*real).sum(2),-1,1)))
a=check(fit); print('surface direction error: mean %.1f, 99%% below %.1f degrees'%(a.mean(),np.percentile(a,99)))
import json,struct
blob=bytearray(file.read_bytes()); n=struct.unpack('<I',blob[12:16])[0]; doc=json.loads(blob[20:20+n]); start=20+n+8
def view(i):
    acc=doc['accessors'][i]; bv=doc['bufferViews'][acc['bufferView']]
    assert acc['componentType']==5126 and acc['type']=='VEC3' and 'byteStride' not in bv
    return np.frombuffer(blob,'<f4',acc['count']*3,start+bv.get('byteOffset',0)+acc.get('byteOffset',0)).reshape(-1,3)
turn=lambda v: np.stack([v[...,0],v[...,2],-v[...,1]],-1)      # Blender axes to glTF axes
here=turn(rest)
for prim in doc['meshes'][0]['primitives']:
    pos=view(prim['attributes']['POSITION'])
    own=np.concatenate([((pos[i:i+200,None]-here[None])**2).sum(2).argmin(1) for i in range(0,len(pos),200)])
    assert abs(here[own]-pos).max()<.001
    view(prim['attributes']['NORMAL'])[:]=turn(base_n[own])
    for i,t in enumerate(prim['targets']):
        a=doc['accessors'][t['NORMAL']]; a.pop('min',None); a.pop('max',None)
        view(t['NORMAL'])[:]=turn(fit[i][own])
file.write_bytes(blob)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Slime.blend'),compress=True)
print(len(verts),'vertices',sum(len(f)-2 for f in faces),'triangles',file,file.stat().st_size,'bytes',flush=True)

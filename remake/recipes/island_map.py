"""THE ISLAND MAP (inn map and voyage of the original, DisplayIslandMap $03E654) as a picture made of OUR models (user 2026-12-26: 'das ist dann die karte, die man sehen sollte wenn man sie im gasthaus ansieht').
python3 remake/tools/build_asset.py island_map   ->  assets/island_map/Island.png (1728 x 1080, about 3 minutes; ONLY=probe = small and quick, Probe.png); shown by godot/island.gd.   LOCAL: coast, rings of the sea and the woods are
read from the island picture in the player's own ROM (rom_island); the finished picture is in git since 2026-12-27 (user: ja), the drawing of the ROM is not.  Built on it: Massan_A..G (massan_homes), town_houses, guard towers, castle front, lighthouse, Mir Tower, lake shrine of room 524, pines and shrubs.
Which place is which: Friday's places MapFridayCoords $03EADE + IslandMapLocations $029536 (inns 598 608 623 701 719 729): Massan upper right, Gumi far right, Ryuma lower right, Mercator at the bay, Verla lower left, Destel upper left.
Not in the ROM table, agreed by the user 2026-12-26: the tower left of the bay = Mir Tower, the grey thing by the pond = the lake shrine (no dome).
How: orthographic camera 40 degrees down; a point of the sea lies at screen u = x + 640, v = 400 - y * sin 40, so the coast fits the drawing exactly; trees stand where the drawing is green (hit() = way of the eye to the ground)."""
import bpy, os, math, sys, glob, struct
import numpy as np
from mathutils import Vector, Matrix, noise
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",".."); sys.path.insert(0,os.path.join(ROOT,"landstalker","tools")); import romgfx
OUT=os.environ.get("R_OUT") or os.path.expanduser("~/.landstalker_remake/assets/island_map"); os.makedirs(OUT,exist_ok=True); FINAL=os.environ.get("ONLY")!="probe"
R=os.path.join(ROOT,"remake","models","")
A=os.path.expanduser("~/.landstalker_remake/assets/")
ROM=os.environ.get("LANDSTALKER_ROM") or "/home/deck/Documents/NonSteamGames/landstalker/landstalker.md"      # LANDSTALKER_ROM = the player's ROM for this recipe

def tilemap(rom,a):
    """port of DecompTilemap (titlescreen1.asm): width, height, words"""
    w,h=rom[a],rom[a+1]; a+=2; out=[]
    while True:
        b=rom[a]; a+=1
        if b&4: n=b&3
        else:
            n=((b<<8)|rom[a])&0x3FF; a+=1
            if n==0: break
        out+=[(b&0xF8)<<8]*(n+1)
    i=0
    def fill(v,n):
        nonlocal i
        for _ in range(n): out[i]|=v; i+=1
    b=rom[a]; v=((b<<8)|rom[a+1])&0x7FF; a+=2; fill(v,((b>>3)&7)+1); inc=last=v
    while True:
        b=rom[a]; a+=1
        if b&0x80:
            n=(b&0x3F)+1
            if b&0x40:
                for _ in range(n): inc+=1; fill(inc&0x7FF,1)
            else: fill(last,n)
        else:
            v=((b<<8)|rom[a])&0x7FF; a+=1
            if b&0x40: fill(v,((b>>3)&7)+1); last=v
            else:
                if v==0x7FF: return w,h,out
                fill(v,1)

def rom_island(rom):
    """the island as the original shows it, 320 x 200 (rows 24..223 of the screen): plane A over plane B"""
    img=np.zeros((200,320,3),int)
    for gfx,mp,pal in ((0x41B41,0x43C84,0x43E4E),(0x3ED9A,0x41B01,0x43E2E)):      # IslandMapBg, IslandMapBgMap, IslandMapBgPal; IslandMap (Fg), IslandMapFgMap, IslandMapFgPal
        t=np.frombuffer(romgfx.lz77(rom,gfx)[0],np.uint8); t=np.stack([t>>4,t&15],1).reshape(-1); t=t[:len(t)//64*64].reshape(-1,8,8)
        P=np.array([[(w>>k&14)*255//14 for k in (0,4,8)] for w in struct.unpack(">16H",rom[pal:pal+32])]); w,h,M=tilemap(rom,mp)
        for n,q in enumerate(M[:w*h]):
            x,y=n%w*8,n//w*8; k=(q&0x3FF)-0x100
            if x>=320 or y>=200 or not 0<=k<len(t): continue
            c=t[k]; m=c>0; img[y:y+8,x:x+8][m]=P[c][m]
    return img
def gauss(M,s):
    n=int(3*s+1); k=np.exp(-np.arange(-n,n+1)**2/(2*s*s)); k/=k.sum()
    for ax in (0,1):
        P=np.pad(M.astype(float),[(n,n) if a==ax else (0,0) for a in (0,1)],mode='edge'); M=np.apply_along_axis(lambda q:np.convolve(q,k,'valid'),ax,P)
    return M
def grow(m,free):
    """flood fill of the free cells from m"""
    while True:
        q=m.copy(); q[1:]|=m[:-1]; q[:-1]|=m[1:]; q[:,1:]|=m[:,:-1]; q[:,:-1]|=m[:,1:]; q&=free
        if (q==m).all(): return m
        m=q
def big(M,s,k=4):
    """a picture of 320 x 200 enlarged k times without steps"""
    return gauss(np.repeat(np.repeat(M.astype(float),k,0),k,1),s*k/4)
def read_drawing():
    a=rom_island(open(ROM,'rb').read()); r,g,b=a[...,0],a[...,1],a[...,2]; blue=(b>r+25)&(b>=g+8); pale=(r>120)&(b>120); wet=blue|pale
    m=np.zeros(wet.shape,bool); m[0]=m[-1]=True; m[:,0]=m[:,-1]=True; out=grow(m&wet,wet); dry=~out; m=np.zeros(wet.shape,bool); m[60,150]=True; land=grow(m,dry)
    green=(((g>r+4)&(g>=b))|(a.sum(2)<40))&land; ok=blue&~land&~pale&(r<82)&(b>60); S_=np.zeros((800,1280,3)); W_=0
    for s,w in ((1.25,1),(4,.02),(15,.0005)):
        W_=W_+w*big(gauss(ok*1.,s),3); S_+=w*np.stack([big(gauss(a[...,k]*ok*1.,s),3) for k in range(3)],2)
    return big(land,5.5),big(green,7),big(pale&out,3),np.clip(S_/np.maximum(W_,1e-9)[...,None],0,255)/255
LAND,GREEN,WHITE,SEA=read_drawing()
SEA=np.repeat(np.repeat(SEA,2,0),2,1); SEA=np.stack([gauss(SEA[...,k],1.5) for k in range(3)],2)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
p=math.radians(40); s_,c_=math.sin(p),math.cos(p); RIGHT=Vector((1,0,0)); UP=Vector((0,s_,c_)); FWD=Vector((0,c_,-s_))
at=lambda u,v,t:RIGHT*(u-640)+UP*(400-v)+FWD*t
rng=np.random.default_rng(5); ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def bil(M,u,v):
    u=np.clip(u,0,1278.9);v=np.clip(v,0,798.9);i,j=u.astype(int),v.astype(int);f,g=u-i,v-j
    return (M[j,i]*(1-f)+M[j,i+1]*f)*(1-g)+(M[j+1,i]*(1-f)+M[j+1,i+1]*f)*g
# ---------- land: plan x, y; a point of the sea level lies at screen u = x+640, v = 400 - y*s ----------
ST=3.0; xs=np.arange(-600,601,ST); ys=np.arange(-420,420,ST); X,Y=np.meshgrid(xs,ys); U,V=X+640,400-Y*s_
CU=[80,100,130,200,280,360,430,520,700,780,870,960,1040,1060,1100,1145,1185]; CV=[330,300,278,250,215,190,172,165,165,165,195,235,265,320,375,410,470]
back=np.interp(U,CU,CV)+34; back=np.where((U>1050)|(U<120),back-20,back)
F=np.minimum(bil(LAND,U,V)-.5,np.clip((V-back)/16,-.5,.5))      # > 0 = land
edge=[]
for ax,(du,dv) in ((1,(1,0)),(0,(0,1))):
    a=F[:, :-1] if ax else F[:-1]; b=F[:,1:] if ax else F[1:]; j,i=np.nonzero((a>0)!=(b>0)); t=a[j,i]/(a[j,i]-b[j,i]); edge.append(np.stack([xs[i]+t*ST*du,ys[j]+t*ST*dv],1))
E_=np.concatenate(edge); d=np.full(X.shape,1e9)
for k in range(0,len(E_),64):
    q=E_[k:k+64]; d=np.minimum(d,np.sqrt(((X[...,None]-q[:,0])**2+(Y[...,None]-q[:,1])**2).min(-1)))
d=np.where(F>0,d,-d)
fr=lambda x,y,sc,k,o=4:np.vectorize(lambda a,b:noise.fractal(Vector((a/sc+k,b/sc,k*1.7)),1.0,2.0,o))(x,y)
n1=fr(X,Y,120.,2.); n2=fr(X,Y,26.,7.)
PX,PY=-32.,270.; dx,dy=X-PX,Y-PY; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); wob=a+.10*np.sin(r/38.)+.05*np.sin(r/17.+2)
fur=.6*np.abs(np.sin(8*wob+1.1*np.sin(3*a)))+.3*np.abs(np.sin(17*wob+1))+.16*np.abs(np.sin(37*wob))
q=np.clip(1-r/255.,0,1); cone=196*q**1.28; rim=196*(1-24/255.)**1.28; cone=np.where(r<24,rim-13*(1-(r/24.)**2)-2.5*np.sin(3*a+1)*(r/24),cone)
ridge=52*np.clip(1-np.hypot((X-165)/210.,(Y-255)/120.),0,1)**1.1
G=34*ss(-1,20,d)*(.82+.3*n1)+20*ss(20,150,d)+7*n1*ss(20,80,d)
H=np.where(d>0,np.maximum(.9*np.minimum(d,3),0)+G+n2*3.4*ss(4,16,d)+np.maximum(cone-fur*27*ss(16,80,r)*(1-ss(170,250,r)),ridge*(1-.12*fur)),np.maximum(d*.8,-16))
def pick(x,y):
    i=np.clip((x-xs[0])/ST,0,len(xs)-2);j=np.clip((y-ys[0])/ST,0,len(ys)-2);a,b=int(i),int(j);f,g=i-a,j-b
    return float((H[b,a]*(1-f)+H[b,a+1]*f)*(1-g)+(H[b+1,a]*(1-f)+H[b+1,a+1]*f)*g)
def hit(u,v):
    """first point of the ground under a point of the drawing"""
    x,w=u-640,400-v
    for z in np.arange(262,-1,-1.0):
        y=(w-z*c_)/s_
        if ys[0]<y<ys[-1] and pick(x,y)>=z: return Vector((x,y,z))
    return Vector((x,w/s_,0))
def flat(u,v,rad,z=None,soft=1.6):
    global H
    P=hit(u,v); z=pick(P.x,P.y) if z is None else z; P=Vector((u-640,(400-v-z*c_)/s_,z)); k=np.hypot(X-P.x,(Y-P.y)*.9); m=(1-ss(rad,rad*soft,k))*ss(3,10,d); H=H*(1-m)+z*m; return P
flat(676,436,62,7,1.35); flat(712,430,66,7,1.35); flat(750,436,62,7,1.35); flat(980,592,42,14); flat(1018,585,26,14); flat(1106,446,36); flat(954,288,34); flat(290,265,30); flat(306,482,34); flat(592,552,20)
SHR=flat(428,264,58)
# ---------- materials ----------
def mat(name,col=(1,1,1),rough=.8,build=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; b=n["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=.25
    if build: build(m.node_tree,n,m.node_tree.links,b)
    return m
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def ground(t,n,l,b):
    at_=n.new("ShaderNodeVertexColor"); at_.layer_name="col"; g=n.new("ShaderNodeNewGeometry")
    n3=n.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value=.16; n3.inputs["Detail"].default_value=6; l.new(g.outputs["Position"],n3.inputs["Vector"])
    v=n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=.13; l.new(g.outputs["Position"],v.inputs["Vector"])
    r1=n.new("ShaderNodeMapRange"); r1.inputs["From Min"].default_value=.3; r1.inputs["From Max"].default_value=.7; r1.inputs["To Min"].default_value=.72; r1.inputs["To Max"].default_value=1.22; l.new(n3.outputs["Fac"],r1.inputs["Value"])
    mx=n.new("ShaderNodeVectorMath"); mx.operation='SCALE'; l.new(at_.outputs["Color"],mx.inputs[0]); l.new(r1.outputs[0],mx.inputs["Scale"]); l.new(mx.outputs[0],b.inputs["Base Color"])
    bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.55; bu.inputs["Distance"].default_value=2.2; l.new(n3.outputs["Fac"],bu.inputs["Height"]); bu2=n.new("ShaderNodeBump"); bu2.inputs["Strength"].default_value=.25; bu2.inputs["Distance"].default_value=2; l.new(v.outputs["Distance"],bu2.inputs["Height"]); l.new(bu.outputs[0],bu2.inputs["Normal"]); l.new(bu2.outputs[0],b.inputs["Normal"])
def mesh(name,v,f,m,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in v],[],f); me.materials.append(m); me.shade_smooth() if smooth else None; o=bpy.data.objects.new(name,me); C.objects.link(o); return o
ny,nx=X.shape; vid=lambda j,i:j*nx+i; keep=np.maximum.reduce([d[:-1,:-1],d[1:,:-1],d[:-1,1:],d[1:,1:]])>-14
faces=[(vid(j,i),vid(j,i+1),vid(j+1,i+1),vid(j+1,i)) for j,i in zip(*np.nonzero(keep))]
isl=mesh("Island",np.stack([X,Y,H],-1).reshape(-1,3),faces,mat("earth",rough=.95,build=ground))
gy,gx=np.gradient(H,ST); steep=np.hypot(gx,gy); GU,GV=X+640,400-(Y*s_+H*c_); green=bil(GREEN,GU,GV)
from_poly=[(590,28),(428,168),(515,215),(528,315),(572,338),(655,292),(690,222),(860,205),(850,182),(735,125),(640,36)]
def inside(u,v,P=from_poly):
    r_=False
    for (a,b),(c,e) in zip(P,P[1:]+P[:1]):
        if (b>v)!=(e>v) and u<(c-a)*(v-b)/(e-b)+a: r_=not r_
    return r_
volc=np.vectorize(inside)(GU,GV); green=np.where(volc,0,green)
def lay(c,m,k): m=np.clip(m,0,1)[...,None]; return c*(1-m)+np.array(lin(k))*m
col=np.zeros((*X.shape,3))+np.array(lin("a8743c")); col=lay(col,(fr(X,Y,40.,11.)+.3)*.7,"bd8a4c"); col=lay(col,ss(.55,1.3,steep)*.75,"94602e")
col=lay(col,(r<250)*(.35+.9*fur)*ss(12,40,r)*(1-ss(190,250,r))*.75,"7a4a26"); col=lay(col,(1-ss(0,40,r))*.6,"6d4428"); col=lay(col,ss(.25,.6,green)*(1-ss(1.0,1.8,steep)),"4c7a2c"); col=lay(col,ss(.7,.98,green)*.6,"335c22"); col=lay(col,(1-ss(2,7,d))*.65,"d8bc84")
at_=isl.data.color_attributes.new("col",'FLOAT_COLOR','POINT'); at_.data.foreach_set("color",np.concatenate([col,np.ones((*X.shape,1))],-1).reshape(-1).astype('f4'))
# ---------- sea: colours of the drawing seen through the camera, own surf ----------
w2,h2=2560,1600; u2,v2=np.meshgrid((np.arange(w2)+.5)/2,(np.arange(h2)+.5)/2); xx,yy=u2-640,(400-v2)/s_
dd=np.where(bil(F,np.clip((xx-xs[0])/ST,0,nx-1.01),np.clip((yy-ys[0])/ST,0,ny-1.01))*0==0,0,0).astype(float); i=np.clip((xx-xs[0])/ST,0,nx-1.01); j=np.clip((yy-ys[0])/ST,0,ny-1.01); ia,ja=i.astype(int),j.astype(int); fi,fj=i-ia,j-ja
dd=-((d[ja,ia]*(1-fi)+d[ja,ia+1]*fi)*(1-fj)+(d[ja+1,ia]*(1-fi)+d[ja+1,ia+1]*fi)*fj)
wv=2.2*np.sin(xx/13+yy/19)+1.6*np.sin(xx/6.1-yy/8.3+1)+1.2*np.sin(yy/4.7+xx/21); sea=SEA.copy(); sea=sea*np.array((.90,1.08,1.02)); sea=sea+(1-ss(6,46,dd+wv))[...,None]*np.array((.10,.20,.14))*.8
foam=(1-ss(4.5,7.5,dd+wv*.8))+.55*ss(11,12.5,dd+wv)*(1-ss(13.5,15.5,dd+wv))+.28*ss(21,22.5,dd+1.5*wv)*(1-ss(23.5,25.5,dd+1.5*wv)); sea=sea*(1-np.clip(foam,0,1)[...,None])+.97*np.clip(foam,0,1)[...,None]
sea=np.clip(sea,0,1); im=bpy.data.images.new("sea",w2,h2); im.pixels.foreach_set(np.concatenate([sea[::-1],np.ones((h2,w2,1))],-1).astype('f4').reshape(-1)); im.pack()
def water(t,n,l,b):
    tx=n.new("ShaderNodeTexImage"); tx.image=im; c=n.new("ShaderNodeTexCoord"); l.new(c.outputs["UV"],tx.inputs["Vector"]); l.new(tx.outputs["Color"],b.inputs["Base Color"]); g=n.new("ShaderNodeNewGeometry"); no=n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value=.075; no.inputs["Detail"].default_value=3
    mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.6,1.5,1); l.new(g.outputs["Position"],mp.inputs["Vector"]); l.new(mp.outputs[0],no.inputs["Vector"]); bu=n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value=.35; bu.inputs["Distance"].default_value=2.5; l.new(no.outputs["Fac"],bu.inputs["Height"]); l.new(bu.outputs[0],b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value=.5
def card(name,P,uv,m):
    o=mesh(name,P,[(0,1,2,3)],m,False); l=o.data.uv_layers.new(name="UV")
    for k,q in enumerate(uv): l.data[k].uv=q
    return o
hv=128; yb=(400-hv)/s_; yf=(400-800)/s_; card("Sea",[(-640,yf,0),(640,yf,0),(640,yb,0),(-640,yb,0)],[(0,0),(1,0),(1,1-hv/800),(0,1-hv/800)],mat("water",rough=.22,build=water))
def sky(t,n,l,b):
    c=n.new("ShaderNodeTexCoord"); sp=n.new("ShaderNodeSeparateXYZ"); l.new(c.outputs["UV"],sp.inputs[0]); rp=n.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color=(*lin("8fd0f4"),1); rp.color_ramp.elements[1].color=(*lin("1f62c4"),1); l.new(sp.outputs[1],rp.inputs[0]); e=n.new("ShaderNodeEmission"); l.new(rp.outputs[0],e.inputs[0]); l.new(e.outputs[0],n["Material Output"].inputs[0])
sk=card("Sky",[at(-60,160,1100),at(1340,160,1100),at(1340,-40,1100),at(-60,-40,1100)],[(0,0),(1,0),(1,1),(0,1)],mat("sky",build=sky)); sk.visible_shadow=False; sk.visible_diffuse=False
# ---------- clouds ----------
cm=mat("cloud",(.70,.73,.79),1.0); cb=cm.node_tree.nodes["Principled BSDF"]; cb.inputs["Emission Color"].default_value=(.62,.76,1,1); cb.inputs["Emission Strength"].default_value=.13
ico=bpy.data.meshes.new("ico"); import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.to_mesh(ico); IV=np.array([v.co for v in ico.vertices]); IF=np.array([f.vertices for f in ico.polygons])
def soft(M,n):
    for ax in (0,1):
        c=np.cumsum(np.pad(M,[(n+1,n) if k==ax else (0,0) for k in (0,1)],mode='edge'),ax); M=(np.take(c,range(2*n+1,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-2*n-1),ax))/(2*n+1)
    return M
Q9=soft(soft(WHITE,9),9); Q3=soft(soft(WHITE,3),3)
def clouds(name,cond,t,r0,r1,step,vox,sq=1.,shadow=True,lim=.4):
    V_,F_=[],[]; n=0
    for v in np.arange(-4,812,step):
        for u in np.arange(-10,1292,step):
            uu,vv=u+rng.uniform(-.45,.45)*step,v+rng.uniform(-.45,.45)*step; k=(int(np.clip(vv,0,799)),int(np.clip(uu,0,1279)))
            if not cond(uu,vv) or Q9[k]<lim: continue
            q=Q9[k]; rr=r0+(r1-r0)*np.clip((q-lim)/(.9-lim),0,1)*rng.uniform(.75,1.15); P=at(uu,vv,t(uu,vv)-rr*.7); V_.append(IV*rr*np.array((1.12,1,sq))+np.array(P)); F_.append(IF+n); n+=len(IV)
    if not V_: return
    o=mesh(name,np.concatenate(V_),np.concatenate(F_).tolist(),cm); m=o.modifiers.new("r",'REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True; m=o.modifiers.new("s",'SMOOTH'); m.iterations=10; m.factor=.5; o.visible_shadow=shadow
clouds("Sky clouds",lambda u,v:v<124,lambda u,v:950+(v-60)*.9,9,27,10,2.4,shadow=False,lim=.22)
def on_sea(u,v): z=7.; y=((400-v)-z*c_)/s_; return y*c_-z*s_
clouds("Streaks",lambda u,v:134<v<262 and not inside(u,v,[(60,300),(430,150),(600,20),(860,170),(1060,262),(1060,300)]),on_sea,3.6,9,5,1.3,.6,lim=.27)
clouds("Front clouds",lambda u,v:v>560 and (u<520 or u>1080) and LAND[int(min(v,799)),int(np.clip(u,0,1279))]<.1 and v>560+(max(0,u-60)*.45 if u<520 else (1290-u)*.75),lambda u,v:-520,11,32,12,2.8,lim=.42)
# ---------- models ----------
def load(f):
    b=set(bpy.data.objects)
    if f.endswith("glb"): bpy.ops.import_scene.gltf(filepath=f)
    elif f.endswith("obj"): bpy.ops.wm.obj_import(filepath=f,up_axis='Z',forward_axis='Y')
    else:
        with bpy.data.libraries.load(f) as (sr,ds): ds.objects=sr.objects
        for o in ds.objects:
            if o and o.type=='MESH' and o.name not in C.objects: C.objects.link(o)
    bpy.context.view_layer.update(); O=[o for o in bpy.data.objects if o not in b and o.type=='MESH' and o.name in S.objects]; o=O[0]; me=o.data.copy(); me.transform(o.matrix_world)
    for x in [o for o in bpy.data.objects if o not in b]: bpy.data.objects.remove(x)
    return me
K={}
def model(key):
    if key not in K: K[key]=load(key)
    return K[key]
def put(me,P,sc,rot=0.,name="M"):
    o=bpy.data.objects.new(name,me); C.objects.link(o); o.matrix_world=Matrix.Translation(P)@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Diagonal((*((sc,)*3 if not isinstance(sc,tuple) else sc),1)); return o
taken=[]
def place(me,u,v,sc,rot=0.,sink=.6,rad=15):
    P=hit(u,v); taken.append((P.x,P.y,rad)); return put(me,P-Vector((0,0,sink)),sc,rot)
MA=lambda c:model(A+"massan_homes/Massan_%s.blend"%c); HO=lambda n:model(R+"town_houses/House_%s.glb"%n)
def brown(me):
    me=me.copy()
    for k,m in enumerate(me.materials):
        if not any(w in m.name for w in ("reed","straw")): continue
        m=m.copy(); me.materials[k]=m; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); i_=b.inputs["Base Color"]; mx=m.node_tree.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs["Factor"].default_value=1
        q=[x for x in mx.inputs if x.type=='RGBA']; q[1].default_value=(.92,.46,.50,1)
        if i_.links: m.node_tree.links.new(i_.links[0].from_socket,q[0])
        else: q[0].default_value=i_.default_value
        m.node_tree.links.new([x for x in mx.outputs if x.type=='RGBA'][0],i_)
    return me
SC=.33
# far right and upper right: Massan and Gumi (log houses, golden thatch)
for c,u,v,ro in (("A",1088,440,45),("G",1116,434,45),("B",1112,464,45)): place(MA(c),u,v,SC,ro,rad=21)
for c,u,v,ro in (("F",938,278,45),("D",968,282,45),("A",950,302,45)): place(MA(c),u,v,SC,ro,rad=21)
for c,u,v,ro in (("B",262,270,45),("A",292,256,45),("F",314,272,45)): place(brown(MA(c)),u,v,SC,ro)
for c,u,v,ro in (("Verla_D",280,482,45),("Verla_B",308,466,45),("Verla_E",336,484,45),("Verla_C",306,494,45)): place(HO(c),u,v,SC*.92,ro)
for c,u,v,ro in (("Ryuma_Pb",956,598,45),("Ryuma_Left",974,578,45),("Ryuma_Hill",1003,566,45),("Ryuma_Right",996,594,45),("Ryuma_Pf",1022,586,45)): place(HO(c),u,v,SC*.84,ro)
place(model(R+"big_things/Lighthouse.glb"),930,602,.34,45,rad=12); mt=model(glob.glob(R+"mir_tower/Mir_Tower.glb")[0]).copy(); mt.transform(Matrix.Translation((83,-89,0))); place(mt,592,556,(.10,.13,.17),45,rad=24)
# Mercator
GT=model(R+"gate_wall/Guard_Tower.glb"); W64=model(R+"city_wall/City_Wall_64.glb"); MZ=7.
g_=lambda u,v:Vector((u-640,(400-v-MZ*c_)/s_,MZ-.6))
def wall(P,Q,h):
    v=Q-P; n=max(1,round(v.length/20)); a=math.degrees(math.atan2(v.y,v.x))
    for k in range(n): put(W64,P+v*((k+.5)/n),(v.length/n/64*1.01,.5,h),a)
LX,RX,BV,FV=644,780,398,459; T=[g_(LX,BV),g_(RX,BV),g_(RX,FV),g_(LX,FV)]
for P in T: put(GT,P,(.40,.40,.31),0); taken.append((P.x,P.y,14))
wall(T[0],T[1],.17); wall(T[2],T[1],.15); wall(T[3],T[0],.15); wall(T[3],g_(702,FV),.03); wall(g_(722,FV),T[2],.03)
put(model(R+"castle_front/Castle_Front.glb"),g_(712,414),(.145,.16,.17),0)
for n_,u,v in (("Mercator_1",672,430),("Mercator_8",695,430),("Mercator_4",730,430),("Mercator_6",753,430),("Mercator_9",672,447),("Mercator_7",695,447),("Mercator_2",730,447),("Mercator_1",753,447)):
    me=HO(n_); e=max(max(abs(q.co.x) for q in me.vertices),max(abs(q.co.y) for q in me.vertices)); put(me,g_(u,v),9.8/e,0)
for u in (664,712,760):
    for v in (404,424,444,464): q=g_(u,v); taken.append((q.x,q.y,26))
# lake shrine
def bricks(t,n,l,b):
    c=n.new("ShaderNodeTexCoord"); br=n.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value=1; br.inputs["Brick Width"].default_value=26; br.inputs["Row Height"].default_value=13; br.inputs["Mortar Size"].default_value=1.2; br.inputs["Color1"].default_value=(*lin("b4b4ae"),1); br.inputs["Color2"].default_value=(*lin("9c9d98"),1); br.inputs["Mortar"].default_value=(*lin("5f665e"),1)
    sp=n.new("ShaderNodeSeparateXYZ"); l.new(c.outputs["Object"],sp.inputs[0]); ad=n.new("ShaderNodeMath"); l.new(sp.outputs[0],ad.inputs[0]); l.new(sp.outputs[1],ad.inputs[1]); cb_=n.new("ShaderNodeCombineXYZ"); l.new(ad.outputs[0],cb_.inputs[0]); l.new(sp.outputs[2],cb_.inputs[1]); l.new(cb_.outputs[0],br.inputs["Vector"]); l.new(br.outputs["Color"],b.inputs["Base Color"])
BR=mat("shrine",rough=.85,build=bricks); PL=mat("pale",lin("c4c4bc"),.85); P=hit(446,250); taken.append((P.x,P.y,40)); mv=Matrix.Translation((-544,696,-32))
for f,m in (("body",BR),("porch",PL)):
    me=load(A+"shrine_524/shrine_524_%s_remake.obj"%f); me.materials.clear(); me.materials.append(m)
    z=sum(v.co.y for v in me.vertices)/len(me.vertices); me.transform(Matrix.Translation((-544,-696 if z>0 else 696,-32))); 
    if z>0: me.transform(Matrix.Diagonal((1,-1,1,1))); me.flip_normals()
    put(me,P,.20,-45)
def box(x0,x1,y0,y1,z0,z1): return [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
BF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; vv,ff=[],[]
for b_ in [box(-116,116,-112,-60,-20,48)]+[box(-46,46,-112-16*(k+1),-104,-20,48-11*(k+1)) for k in range(4)]+[box(-120,120,-196,90,-30,3)]: ff+=[tuple(i+len(vv) for i in f) for f in BF]; vv+=b_
o=mesh("steps",vv,ff,PL,False); o.matrix_world=Matrix.Translation(P)@Matrix.Rotation(math.radians(-45),4,'Z')@Matrix.Scale(.20,4)
Q=hit(404,264); ring=[(math.cos(t)*(27+3*math.sin(3*t)),math.sin(t)*(19+2*math.sin(2*t+1))) for t in np.linspace(0,2*math.pi,48,endpoint=False)]
mesh("shore",[Q+Vector((x*1.13,y*1.15,1.0)) for x,y in ring],[tuple(range(48))],mat("sand",lin("e2cf9c"),.9),False); lk=mat("lake",lin("2f86d8"),.12); mesh("lake",[Q+Vector((x,y,1.5)) for x,y in ring],[tuple(range(48))],lk,False); taken.append((Q.x,Q.y,31))
# harbour pier and caves
dk=model(R+"harbour_things/Pier_Straight.glb"); d0=Vector((1034-640,(400-597)/s_,2.6)); dr=Vector((.80,-.60,0))
for k in range(3): put(dk,d0+dr*(k*64*.27),.27,math.degrees(math.atan2(dr.y,dr.x))-90)
blk=mat("hole",(.006,.005,.005),1.); rk=mat("archrock",lin("8a5a2e"),.95)
for u,v,q in ((966,374,9),(1074,560,10)):
    P=hit(u,v); taken.append((P.x,P.y,16)); bmm=bmesh.new(); bmesh.ops.create_uvsphere(bmm,u_segments=24,v_segments=12,radius=1); me=bpy.data.meshes.new("hole"); bmm.to_mesh(me); me.materials.append(blk); put(me,P+Vector((0,-1,q*.25)),(q*.8,q*.35,q*1.0))
    for k in range(9):
        t=math.pi*k/8; bmm=bmesh.new(); bmesh.ops.create_icosphere(bmm,subdivisions=3,radius=1)
        for w_ in bmm.verts: w_.co*=1+.22*noise.noise(w_.co*1.6+Vector((k*3.1,u,0)))
        me=bpy.data.meshes.new("arch"); bmm.to_mesh(me); me.materials.append(rk); me.shade_smooth(); put(me,P+Vector((math.cos(t)*q*1.05,-1.5,math.sin(t)*q*1.25)),(q*.36,q*.42,q*.34),k*40)
# ---------- forest: a tree where the drawing is green ----------
pine,shrub=load(A+"plants_land/Pine.glb"),load(A+"plants_land/Shrub.glb"); cnt=0
def tint(me,k):
    me=me.copy(); m=me.materials[0].copy(); me.materials[0]=m; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); i_=b.inputs["Base Color"]
    if i_.links: h=m.node_tree.nodes.new("ShaderNodeHueSaturation"); h.inputs["Hue"].default_value=k[0]; h.inputs["Saturation"].default_value=k[1]; h.inputs["Value"].default_value=k[2]; m.node_tree.links.new(i_.links[0].from_socket,h.inputs["Color"]); m.node_tree.links.new(h.outputs[0],i_)
    return me
PT=[tint(pine,k) for k in ((.5,1,1.),(.49,1.0,1.25),(.47,.95,1.45))]; ST_=[tint(shrub,k) for k in ((.5,1,.95),(.49,1,1.2),(.47,1,1.35))]
for v in np.arange(176,600,8.0):
    for u in np.arange(90,1180,10.0):
        uu,vv_=u+rng.uniform(-4,4)+(5 if int(v/8)%2 else 0),v+rng.uniform(-3,3); g=GREEN[int(vv_),int(np.clip(uu,0,1279))]
        if g<.5 or inside(uu,vv_) or (uu<128 and vv_<316): continue
        P=hit(uu,min(vv_+9,799))
        if P.z<6 or any(math.hypot(P.x-a,P.y-b)<c+5 for a,b,c in taken): continue
        big=noise.noise(Vector((P.x/70,P.y/70,3))); isP=rng.random()<.50+big*.9; q=rng.uniform(.62,.95) if isP else rng.uniform(.85,1.35); k=int(rng.integers(3)); put((PT if isP else ST_)[k],P-Vector((0,0,1)),(q,q,q*rng.uniform(.95,1.15)),rng.uniform(0,360),"tree"); cnt+=1
print("PROP trees",cnt)
# ---------- light, camera ----------
cd=bpy.data.cameras.new("c"); cd.type='ORTHO'; cd.ortho_scale=1280; cd.clip_end=5000; cam=bpy.data.objects.new("c",cd); C.objects.link(cam); cam.location=-FWD*1500; cam.rotation_euler=(math.pi/2-p,0,0); S.camera=cam
l=bpy.data.lights.new("sun",'SUN'); l.energy=3.6; l.angle=.045; l.color=(1,.93,.80); o=bpy.data.objects.new("sun",l); o.rotation_euler=Vector((-.62,-.42,.95)).to_track_quat('Z','Y').to_euler(); C.objects.link(o)
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.50,.70,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.62
S.render.engine='CYCLES'; S.cycles.samples=56 if FINAL else 14; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform='Standard'; S.view_settings.look='None'
S.render.image_settings.color_mode="RGB"; S.render.resolution_x,S.render.resolution_y=(1728,1080) if FINAL else (1280,800); S.render.filepath=OUT+("/Island.png" if FINAL else "/Probe.png"); S.render.threads_mode='FIXED'; S.render.threads=6
bpy.ops.render.render(write_still=True)

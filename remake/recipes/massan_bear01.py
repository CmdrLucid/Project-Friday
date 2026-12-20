"""Bear villagers. Blender 5.2, run headless with -P and -- --final for full output.
Default is the watchman. For the unarmed mesh use --variant=villager, ochre or gumi.
Use --variant=gumi_female or --variant=massan_female for the two village women.
Use --variant=massan_child or --variant=gumi_child for the two child palettes.
All geometry and texture fields generated here. No sprite or ROM required."""
import bpy, sys, numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as V, Matrix as M, Euler
sys.path.insert(0,str(Path(__file__).resolve().parent))
from figure_height import target_height, verify_standing_height
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
variant=next((x.split('=',1)[1] for x in sys.argv if x.startswith('--variant=')),'watch')
folder,asset={
    'watch':('massan_bear01_rebuild','Massan'),
    'villager':('massan_villager','Massan'),
    'ochre':('massan_villager/ochre','Massan_Ocker'),
    'gumi':('massan_villager/gumi','Gumi'),
    'gumi_female':('massan_woman','Gumi'),
    'massan_female':('massan_woman/ochre','Massan'),
    'massan_child':('massan_child','Massan_Kind'),
    'gumi_child':('massan_child/gumi','Gumi_Kind'),
}[variant]
child=variant in ('massan_child','gumi_child')
if child:
    import massan_child as cub
female=variant in ('gumi_female','massan_female')
if female:
    from massan_woman import sculpt_face, fit_woman
armed=variant=='watch'
out=Path.home()/'.landstalker_remake/assets'/folder
out.mkdir(parents=True,exist_ok=True)
final='--final' in sys.argv
T=M.Translation
def rx(a):return M.Rotation(a,4,'X')
def ry(a):return M.Rotation(a,4,'Y')
def rz(a):return M.Rotation(a,4,'Z')
def pivot(p,r):return T(p)@r@T(-V(p))
def smooth(x):
    k=min(1,max(0,x))
    return k*k*(3-2*k)

# Seamless grained paint, woven threads and fine fur strokes in local UVs.
rng=np.random.default_rng(375)
v,u=np.mgrid[0:256,0:256]/256
def noise(n,m):
    grid=rng.standard_normal((n,m))
    y=v*n;x=u*m
    i,j=y.astype(int),x.astype(int)
    return sum(grid[(i+a)%n,(j+b)%m]*abs(1-a-(y-i))*abs(1-b-(x-j)) for a in range(2) for b in range(2))
cloud=noise(7,11)*.034+noise(38,42)*.021+noise(256,256)*.023
fields={'nap':cloud+noise(13,165)*.083,'cloth':cloud+.032*np.sin(78*tau*u)*np.cos(50*tau*v)+noise(84,84)*.036,
        'wood':cloud+noise(5,65)*.08,'hide':cloud}
# Editor catalogue entries 71 and 49 inspire two extra fabric / fur palettes.
palettes={
    'ochre':dict(pine='c18033',fold='84451d',fern='d49949',trim='f3d396',flax='ffe3ad',
                 sash='1e624e',belt='194939',brass='80afa1',gilt='f1d28c'),
    'gumi':dict(russet='d89024',mane='aa5416',copper='eda438',light='ffc865',
                cream='fff0c8',sand='ffce8b',paw='c57822',brow='703318',ear='ee967b',
                pine='d46779',fold='8e364f',fern='f3acac',trim='fff1cc',flax='ffe8ca',
                sash='45677c',belt='383653',brass='c7c1bc',gilt='ffda82'),
}
palettes['gumi_female']=dict(palettes['gumi'],pine='ec8597',fern='ffe1cc',trim='c95176',flax='ffe9c9')
palettes['massan_female']=dict(palettes['ochre'],pine='cf8436',fern='f4c26c',trim='88472a',flax='ffdda0')
palettes['massan_child']=dict(palettes['ochre'],pine='ca8030',fern='efab48',trim='8f4823',
                             sash='50514a',belt='473128',sole='85381f')
palettes['gumi_child']=dict(palettes['gumi'],pine='e16b87',fern='fda4b2',trim='b14059',
                           sash='635569',belt='442e49',sole='ab552a')
full_preview=variant not in palettes or variant in ('gumi_female','massan_child')
mats={}
def paint(key,h,tex=None,rough=.72,met=0):
    h=palettes.get(variant,{}).get(key,h)
    m=mats[key]=bpy.data.materials.new(key)
    m.use_nodes=True;m.diffuse_color=(*[(int(h[k:k+2],16)/255)**2.2 for k in (0,2,4)],1)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Metallic'].default_value=met;bs.inputs['Roughness'].default_value=rough
    if tex:
        img=bpy.data.images.new(key,256,256,alpha=False)
        pix=np.ones((256,256,4),dtype='f')
        pix[:,:,:3]=np.clip((1+fields[tex][:,:,None])*np.array(m.diffuse_color[:3]),0,1)**(1/2.2)
        img.pixels.foreach_set(pix.ravel());img.pack()
        t=n.new('ShaderNodeTexImage');t.location=(-660,180);t.image=img
        link(t.outputs[0],bs.inputs['Base Color'])
        bump=n.new('ShaderNodeBump');bump.location=(-340,-240)
        bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.075
        link(t.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
for key,c in [('russet','a43c24'),('mane','822b1b'),('copper','be5026'),('light','d66b34'),('cream','ffcb8e'),('sand','e99b5f'),('paw','953823'),('brow','56211b')]:paint(key,c,'nap')
for key,c in [('pine','126047'),('fold','154937'),('fern','328063'),('trim','9bb598'),('flax','e8cb86')]:paint(key,c,'cloth')
for key,c in [('sole','592a22'),('amber','b3682c'),('belt','6d361c'),('ear','cf7051')]:paint(key,c,'hide')
if variant in palettes:paint('sash','b3682c','hide')
if armed:paint('ash','a9652f','wood')
for k,c,r,m in [('brass','e9a443',.39,.6),('gilt','ffce65',.31,.55),('edge','cfe3e1',.27,.68),('iron','799699',.38,.54),('steel','506771',.37,.56),('nose','321c1b',.42,0),('eye','23171a',.19,0),('white','fff0cf',.35,0),('iris','91421b',.31,0),('claw','e3b276',.54,0),('glint','ffffff',.24,0),('ground','bcb5a7',.91,0)]:paint(k,c,None,r,m)
verts=[];faces=[];uv=[];idx=[];groups={};flat=[]
def face(ids,c,coords,hard=False):
    faces.append(ids);idx.append(list(mats).index(c));uv.extend(coords);flat.append(hard)
arms={}
def blend(a,b,t):return {a:1-t,b:t}
def coat(p):
    if p.z<13:
        w=.88*smooth((13-p.z)/4.7)
        left=smooth((p.x+3.4)/6.8)
        return {'Hips':1-w,'Hem.L':w*left,'Hem.R':w*(1-left)}
    return blend('Hips','Chest',smooth((p.z-13.6)/5.5))
def add(p):
    if child:
        p=cub.child_arm(p,group,arms)
    elif female:
        p=fit_woman(p,'Dress' if group is coat else group,arms)
    weights=group(p) if callable(group) else {group:1.}
    for k,w in weights.items():
        if w>0:groups.setdefault(k,{}).setdefault(round(w,3),[]).append(len(verts))
    verts.append(tuple(p))
def ringmesh(rows,c,reps=1,bands=()):
    m=len(rows);n=len(rows[0]);start=len(verts)
    for i,row in enumerate(rows):
        for p in row:add(p)
        if i:
            for j in range(n):
                a=start+(i-1)*n+j;b=start+(i-1)*n+(j+1)%n
                x=j*reps/n;y=(j+1)*reps/n;l=(i-1)/(m-1);h=i/(m-1)
                face((a,b,b+n,a+n),bands[i-1] if i<=len(bands) else c,[(x,l),(y,l),(y,h),(x,h)])
    for i in [0,m-1]:
        ids=[start+i*n+j for j in range(n)]
        face(ids if i else ids[::-1],c,[(.5+.45*cos(j*tau/n),.5+.45*sin(j*tau/n)) for j in range(n)])
def angles(n):return [tau*j/n for j in range(n)]
def ball(c,p,r,rot=(0,0,0),n=20,m=13):
    R=Euler(rot).to_matrix();a,b,h=r
    ringmesh([[V(p)+R@V((a*sin(t)*cos(u),-b*cos(t)*cos(u),h*sin(u))) for t in angles(n)] for u in np.linspace(-1.569,1.569,m+1)],c)
def lathe(c,rows,n=40,warp=None,bands=()):
    def point(z,a,b,y,t):
        p=V((a*sin(t),y-b*cos(t),z))
        return warp(p,t) if warp else p
    ringmesh([[point(*row,t) for t in angles(n)] for row in rows],c,2,bands)
def sweep(c,points,width,depth=1,axis=(0,-1,0),n=12):
    pts=list(map(V,points));rings=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        a=V(axis).cross(d).normalized();b=d.cross(a)
        rings.append([p+width[i]*(a*cos(t)+depth*b*sin(t)) for t in angles(n)])
    ringmesh(rings,c)
def line(c,p,q,w,axis=None,n=10):
    d=(V(q)-V(p)).normalized()
    if not axis:axis=(1,0,0) if abs(d.x)<.9 else (0,1,0)
    sweep(c,[p,q],[w,w],1,axis,n)
def lock(c,p,q,r,w,depth=.55,axis=(0,-1,0)):
    pts=[V(p)*(1-t)**2+V(q)*2*t*(1-t)+V(r)*t*t for t in (0,.12,.3,.49,.68,.85,.96,1)]
    sweep(c,pts,[w*f for f in (.06,.62,.97,1,.75,.39,.12,.025)],depth,axis)
sides=[(1,'.L'),(-1,'.R')]

# Compact face framed by swept locks, with a warm chin ruff.
group='Head'
if child:
    cub.sculpt_cub(ball,lock,lathe,sweep)
else:
    lathe('russet',[(22.8,2,2,-1),(23.6,4.6,4.6,-1.2),(25,6.35,5.75,-1.25),(27,7.15,6.4,-1.28),(29.7,7.18,6.62,-1.22),(32.2,6.92,6.15,-1),(34,6.23,5.25,-.6),(35.5,4.88,4.34,-.5),(36.5,3.33,2.95,-.5),(36.97,.45,.4,-.5)],56)
    ball('mane',(0,2.5,29.3),(7.5,5.93,7.38),n=40,m=22)
    for s,_ in sides:
        # Rounded ear, darker rim and recessed cup.
        ball('mane',(s*6.53,-.42,33.2),(2.59,1.56,2.86),(0,s*.25,s*.44),28,18)
        ball('copper',(s*6.8,-1.18,33.46),(2.36,1.13,2.54),(0,s*.26,s*.44),28,18)
        ball('brow',(s*7.13,-1.87,33.53),(1.72,.59,1.82),(0,s*.22,s*.44))
        ball('ear',(s*7.19,-2.05,33.38),(1.48,.55,1.52),(0,s*.22,s*.44))
        lock('sand',(s*6.22,-2.8,32),(s*7.25,-2.85,32.36),(s*7.98,-2.61,33.5),.63)
        if female:continue
        # Tapered side whiskers.
        for i,(z,x,y) in enumerate([(30.1,8.85,-.8),(28.7,9.18,-.5),(27.1,8.32,-1.32)]):
            lock(['copper','russet','sand'][i],(s*4.55,-4.18,z+.97),(s*7.3,-4.5,z-.8),(s*x,y,z-1.6),1.46,.74,(s*.75,-1,0))
        ball('sand',(s*4,-5.17,26.8),(2.84,1.56,1.92),(.12,-s*.2,s*.6))
        lock('cream',(s*3,-6,26.28),(s*5.7,-6.8,25.36),(s*7.8,-3.3,25.47),1.25)
        lock('sand',(s*2.7,-6,25.9),(s*4.7,-6.1,24.53),(s*6,-3.8,23.28),1.48)
        # Deliberately small inset eyes.
        for c,x,y,z,r in [('brow',3.31,-6.99,30.38,(1.59,.48,1.7)),('white',3.32,-7.12,30.32,(1.43,.56,1.46)),('iris',3.23,-7.56,30.32,(.99,.38,1.23)),('eye',3.19,-7.76,30.35,(.72,.32,1.02))]:
            ball(c,(s*x,y,z),r,(0,0,s*.44),24,16)
        ball('glint',(s*3.11-.19,-8.055,30.79),(.215,.12,.225),n=14,m=8)
        lock('brow',(s*1.41,-7.48,32.24),(s*3.12,-7.92,33.06),(s*5.52,-5.32,32.66),.59,.74)
        for i in range(3):
            lock(['mane','russet','mane'][i],(s*(4.4-i*.44),1.15,35-i*2.63),(s*(8.1-i*.4),4.99,33.2-i*2.92),(s*(7.67-i*.62),5.48,30.55-i*3.56),2.21,.69,(s*.8,.63,0))
        for j in range(2):
            for i in range(3):
                x=(.42 if j==0 else .93)+2.17*i
                lock(['russet','copper','mane'][(i+j)%3],(s*x*.72,4.2,36.7-j*4.6),(s*(x+.1),9.96-i*.61,34.9-j*5),(s*(x+1.24),7.76-i*.29,28.45-j*5.22+i*.68),2.21,.54,(0,1,0))
        lock('copper',(s*1,-3,34.5),(s*4.8,-5.93,38.62),(s*6.4,1.38,36.65),1.96,.68,(0,-.3,1))
    if female:
        sculpt_face(ball,lock,lathe,sweep)
    else:
        ball('sand',(0,-6.26,25.06),(4.5,2.72,2.32),n=36)
        for i in [-2,-1,0,1,2]:
            lock('cream',(1.35*i,-6.42,25.15),(1.63*i,-8.8+.38*i*i,23.9),(1.66*i,-6.5+.34*i*i,21.87+.34*i*i),1.53,.68)
        ball('brow',(0,-8.13,26.06),(3.93,1.8,.87),n=36)
        ball('cream',(0,-8.02,25.61),(3.59,1.76,.86),n=36)
        ball('copper',(0,-7.48,28.67),(2.42,1.45,2.22))
        for s,_ in sides:
            ball('cream',(s*1.78,-8.2,27.54),(2.77,2.16,1.9),(0,-s*.06,s*.16),32,18)
            for i in range(3):
                ball('amber',(s*(2.15+.56*i),-10.3+.14*i,27.55-.38*(i%2)),(.122,.09,.116),n=10,m=6)
        lathe('nose',[(27.58,.22,.21,-10.07),(27.91,1.04,.74,-10.19),(28.93,1.99,1.22,-10),(29.52,2.06,1.19,-9.91),(29.9,1.55,.97,-9.76),(30.04,.68,.5,-9.7)],28)
        for s,_ in sides:ball('eye',(s*1.11,-10.89,28.96),(.42,.21,.23),(.12,s*.48,s*.33))
        # Crown and swept-back crest.
        lock('russet',(-2.2,-4,34),(1.44,-7.15,39.6),(3.97,2.43,39.45),3.12,.64,(0,-1,.4))
        lock('copper',(-3.2,-3.3,34.9),(-.5,-4.64,41.49),(2.72,3.85,40.5),2.75,.71,(0,-1,.6))
        lock('light',(-3.36,-4.54,34.2),(-2.38,-5.51,39.96),(-.62,.35,40.14),1.41,.63,(0,-1,.42))
        lock('copper',(-.5,-5.5,36),(-1.7,-7.5,34.51),(-1.26,-7.57,33.11),1.31)

group='Chest'
ball('mane',(0,-.8,22.64),(5.84,5.55,4.76))
group=coat
def flutes(p,t):
    f=1+(.029+.021*cos(3*t))*cos(10*t+.11*p.z)*min(1,abs(p.z-16)*.17)
    return V((p.x*f*(1+.06*smooth((13-p.z)/3.7)),p.y*f*(1+.157*smooth((13-p.z)/3.7)),p.z))
torso=[(13.8,7.58,6.6,-.13),(14.6,7.34,6.58,-.15),(15.6,7.64,6.89,-.21),(16.38,7.91,7,-.29),(18.66,7.92,6.91,-.32),(20.3,7.58,6.51,-.24),(21.72,7.15,5.92,-.13),(22.91,6.25,5.18,0),(23.73,4.5,4,0),(24,1,1,0)]
if female or child:
    # Single continuous surface so the trim stays flush as the skirt bends.
    skirt=[(8.23,8.36,7.42,0),(8.2,8.67,7.71,0),(8.32,8.74,7.78,0),
           (8.76,8.72,7.74,0),(8.86,8.66,7.69,0),(9.42,8.55,7.56,0),
           (9.49,8.55,7.55,0),(9.71,8.52,7.5,0),(9.8,8.45,7.46,0),
           (10.53,8.33,7.33,0),(11.44,8.16,7.17,0),(12.47,7.95,6.92,-.06)]
    braid=['fold','trim','trim','fern','fern','trim','flax','trim']
    def drape(p,t):
        p=flutes(p,t)
        p.z-=(1.34 if child else .96)*(.5+.5*cos(t*(10 if child else 12)))*smooth((12.6-p.z)/2.8)
        return p
    if child:
        braid=['fold','trim','trim','fern','pine','pine','pine','pine']
        skirt=[(z+.52, x, y, offset) for z,x,y,offset in skirt]
    lathe('pine',skirt+torso,120,drape,bands=braid)
else:
    lathe('pine',[(8.76,8.48,7.41,0),(8.95,8.55,7.61,0),(9.46,8.49,7.53,0),(11,8.36,7.19,0),]+torso,80,flutes)
    # Split, scalloped hem. Cloth edging follows each pleat.
    def hem(p,t):
        p=flutes(p,t);p.z-=1.27*(1-abs(sin(t*6))**4)
        return p
    for c,a,b in [('fold',8.85,9.25),('trim',9.17,9.84),('pine',9.8,10.5),('fern',10.43,10.63)]:
        lathe(c,[(a,8.51,7.51,0),(a+.07,8.68,7.7,0),(b-.07,8.68,7.7,0),(b,8.5,7.5,0)],120,hem)
group='Hips'
if child:
    cub.belt(lathe,ball)
else:
    for c,z,h,x,y in [('belt',14.15,.88,7.83,6.98),('sash' if variant in palettes else 'amber',14.15,.61,7.92,7.05),('brass',14.15,.27,7.96,7.1)]:
        lathe(c,[(z-h,x-.33,y-.33,-.18),(z-h*.85,x,y,-.18),(z+h*.85,x,y,-.18),(z+h,x-.33,y-.33,-.18)],56)
    for i in range(14):
        t=(i+.5)*tau/14
        ball('belt',(7.91*sin(t),-7.15*cos(t)-.18,14.18),(.37,.2,.96),(0,.1,t),12,8)
        ball('gilt',(8.08*sin(t),-7.33*cos(t)-.18,14.23),(.18,.16,.18),n=10,m=6)
def rosette(y,z,r):
    for c,k,d in [('belt',1.2,0),('brass',1,.21),('fold',.74,.32),('gilt',.46,.46)]:
        ball(c,(0,y-d,z),(k*r,.34,k*r),(0,0,0),16,10)
if not child:rosette(-7.23,14.18,1.18)
group='Chest'
def collar(p,t):
    p.z-=(2.55 if female else 1.96)*max(0,cos(t))**8
    return p
for c,h in [('fold',0),('trim',.39),('fern',.8)]:
    lathe(c,[(21.53+h,6.46,6.42,-.8),(21.71+h,6.87,6.71,-.81),(22.16+h,6.81,6.61,-.77),(22.9+h,5.59,5.91,-.64)],64,collar)
if child:
    ball('belt',(0,-7.54,19.55),(.8,.33,.79))
    ball('amber',(0,-7.81,19.55),(.54,.18,.55))
else:rosette(-7.48,19.31 if female else 19.65,.84)
for s,_ in sides:
    lock('flax',(s*.31,-7.39,19.57),(s*.9,-7.86,18.76),(s*.87,-7.61,17.63),.28)

legs={}
for s,side in sides:
    H,K,A=legs[side]=[V((s*x,y,z)) for x,y,z in [(3.88,0,10.48),(4.34,-2.16,6.54),(4.7,0,2.4)]]
    group='Thigh'+side
    ball('mane',H,(3.29,3.45,3.24))
    group=lambda p:blend('Shin'+side,'Thigh'+side,smooth((p.z-5.22)/2.69))
    sweep('russet',[H+V((0,0,1.5)),H,H.lerp(K,.54),K,K.lerp(A,.41),A,A-V((0,0,.7))],[2.6,3.24,2.95,2.69,2.62,2.54,1.23],1,n=24)
    group='Foot'+side
    def foot(x,y,z):return A+V((s*x,y,z-A.z))
    ball('paw',foot(.05,-.86,2.04),(3.34,4.76,2.03),n=32,m=16)
    ball('sole',foot(.02,-1.03,.96),(3.21,4.46,.96),n=28)
    for i in [-1,0,1]:
        ball('russet',foot(i*1.93,-4.24+.52*abs(i),1.73),(1.54,2.15,1.64),(0,0,.11*s*i),20)
        lock('claw',foot(i*2,-5.24+.56*abs(i),2.02),foot(i*2.18,-6.5+.52*abs(i),2.12),foot(i*2.15,-6.86+.5*abs(i),1.39),.446,.92,(0,0,1))
        ball('amber',foot(i*1.88,-4.35+.48*abs(i),.55),(.96,1.34,.53),n=16,m=9)
    sockets=[(6.41,-.15,20.64),(8.84,-.88,15.78),(10.18,-3.02,11.38)] if female else [(7.47,-.15,20.78),(10.02,-.88,15.78),(10.86,-3.02,11.38)]
    if child:sockets=[(6.96,-.24,20.72),(9.63,-.82,16.42),(10.68,-2.91,12.71)]
    S,E,P=arms[side]=[V((s*x,y,z)) for x,y,z in sockets]
    group='Upper'+side
    ball('russet',E,(2.57,2.57,2.66))
    d=(E-S).normalized()
    def sleeve(c,t,w):
        sweep(c,[S+d*u for u in t],w,1,n=28)
    sleeve('fern' if female else 'pine',[-2.98,-2.6,-1.68,-.5,.9,2.68,3.53],[.58,1.72,2.7,3.33,3.35,3.18,2.99])
    sleeve('pine' if female else 'fern',[2.18,2.29,3.57,3.65],[3.16,3.35,3.34,3.03])
    sleeve('trim',[2.79,2.85,3.41,3.55],[3.26,3.43,3.42,3.24])
    sleeve('flax',[1.77,1.86,1.98,2.05],[3.13,3.26,3.26,3.12])
    group='Fore'+side
    sweep('russet',[E,E.lerp(P,.27),E.lerp(P,.6),E.lerp(P,.82),P],[2.27,2.49,2.68,2.5,2.1],1,n=24)
    for j in (() if child else (-1,1)):
        lock('copper',E+V((s*1.3,1,.62)),E+V((s*(2.34+.31*j),.51+.72*j,-1.36)),E+V((s*(2.73+.27*j),1.37+.65*j,-3.38)),1.18,.58,(s*.75,1,0))
    group='Paw'+side
    if s==1 or not armed:
        ball('paw',P,(2.48,2.82,2.56))
        for i in [-1,0,1]:
            ball('russet',P+V((s*.28,i*1.47,-1.36+.23*i*i)),(1.95,1.16,1.3))
            lock('claw',P+V((s*.1,i*1.51,-1.67)),P+V((-s*.08,i*1.56,-2.95)),P+V((-s*.71,i*1.54,-2.99)),.39,.94,(s,0,0))
        ball('copper',P+V((-s*1.35,-1.96,.14)),(1.27,1.11,1.72),(.32,-s*.32,0))
    else:
        ball('paw',P+V((-.79,.31,0)),(2.15,2.12,2.6))
        for i in [-1,0,1]:
            ball('russet',P+V((-.22,-1.11,i*1.37)),(1.67,1.14,.91),(0,0,.14))
            ball('claw',P+V((1.12,-1.41,i*1.37)),(.47,.35,.32),n=12,m=7)
        ball('copper',P+V((1.21,.19,.59)),(1.16,1.23,1.63),(.44,.07,0))
if armed:
    # One solid shaft through the grip. Local long axis +Z.
    P=arms['.R'][2]
    group='Spear'
    def shaft(c,z1,z2,w):
        line(c,P+V((0,0,z1)),P+V((0,0,z2)),w,n=18)
    shaft('ash',-13.35,11.25,.42)
    shaft('belt',-3.18,3.37,.53)
    for z in (-13.56,-3.4,3.18,8.52,10.62):shaft('brass',z,z+.46,.59)
    shaft('iron',-14.08,-13.51,.53)
    shaft('fold',8.9,10.65,.61)
    for i in range(5):shaft('fern' if i%2==0 else 'flax',9+i*.33,9.21+i*.33,.66)
    for i in [-1,1]:
        lock('fern' if i==1 else 'pine',P+V((0,0,9.88)),P+V((i*1.17,2,8.91)),P+V((i*1.98,3.43,6.3+i)),.74,.19,(1,-1,0))
    # Four bevels on a leaf-shaped spearhead.
    rows=[(10.98,.56,.45),(11.64,1.93,.61),(12.47,2.29,.63),(14.29,1.67,.48),(17.96,.02,.02)]
    start=len(verts)
    for z,w,h in rows:
        for pt in [(0,-h,z),(w,0,z),(0,h,z),(-w,0,z)]:add(P+rz(.72).to_3x3()@V(pt))
    for i in range(len(rows)-1):
        for j in range(4):
            a=start+i*4+j;b=start+i*4+(j+1)%4
            face((a,b,b+4,a+4),['edge','iron','edge','steel'][j],[(0,0),(1,0),(1,1),(0,1)],True)

role='Watchman' if armed else ('Cub' if child else 'Villager')
arm=bpy.data.armatures.new(role)
rig=bpy.data.objects.new(asset,arm);sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name,a,b,parent=None):
    item=arm.edit_bones.new(name);item.head=a;item.tail=b
    if parent:item.parent=arm.edit_bones[parent]
bone('Hips',(0,0,10),(0,0,14))
bone('Chest',(0,0,14),(0,0,22),'Hips')
bone('Head',(0,0,22),(0,-1,35),'Chest')
for s,side in sides:
    H,K,A=legs[side];S,E,P=arms[side]
    bone('Hem'+side,(s*4,-4,13),(s*4,-5,9),'Hips')
    bone('Thigh'+side,H,K,'Hips');bone('Shin'+side,K,A,'Thigh'+side)
    bone('Foot'+side,A,A+V((0,-5,-1)),'Shin'+side)
    bone('Upper'+side,S,E,'Chest');bone('Fore'+side,E,P,'Upper'+side)
    bone('Paw'+side,P,P+V((0,-1,-2)),'Fore'+side)
    if armed and s<0:bone('Spear',P,P+V((0,0,12)),'Paw'+side)
bpy.ops.object.mode_set(mode='OBJECT')
me=bpy.data.meshes.new(role);me.from_pydata(verts,[],faces)
for mat in mats.values():me.materials.append(mat)
uvl=me.uv_layers.new()
uvl.data.foreach_set('uv',np.asarray(uv,dtype='f').ravel())
me.polygons.foreach_set('material_index',np.array(idx,dtype='i'))
me.polygons.foreach_set('use_smooth',np.logical_not(flat))
me.update()
mesh=bpy.data.objects.new('Hill watch' if armed else role,me);sc.collection.objects.link(mesh);mesh.parent=rig
for name,bins in groups.items():
    g=mesh.vertex_groups.new(name=name)
    for w,ids in bins.items():g.add(ids,w,'REPLACE')
mesh.modifiers.new('Pose','ARMATURE').object=rig
def align(a,b,p,q):
    return T(p)@(b-a).rotation_difference(q-p).to_matrix().to_4x4()@T(-a)
def curve(u,values):
    t=(u%1)*len(values);k=int(t);x=t-k
    a,b,c,d=[values[(k+i)%len(values)] for i in [-1,0,1,2]]
    return b+.5*x*(c-a+x*(2*a-5*b+4*c-d+x*(3*(b-c)+d-a)))
soles={side:[V(verts[i])-legs[side][2] for i in groups['Foot'+side][1.]] for s,side in sides}
def pose(u,idle=False):
    a=tau*u;g=0 if idle else 1
    swing=cos(a-.12)*g;sway=sin(a-.06)*g
    root=T(((.87 if female else 1.02)*sway,0,(-.84-.38*cos(2*a-.52))*g))
    if child:
        root=T((1.11*sway,0,(-.87-.61*cos(2*a-.69))*g))
    hips=root@rz(-.152*cos(a)*g)
    body=root@pivot((0,0,14),rz(.145*swing)@ry(.046*sway)@rx(.036+g*.022*sin(2*a)))
    head=body@pivot((0,-1,22.9),rz(-.105*swing)@ry(-.032*sway)@rx(-.06+.032*g*sin(2*a-.76)))
    if child:
        head=body@pivot((0,-1,22.9),rz(-.095*swing)@ry(-.019*sway)@rx(-.073+.045*g*sin(2*a-.95)))
    mat={'Hips':hips,'Chest':body,'Head':head}
    for s,side in sides:
        H,K,A=legs[side];S,E,P=arms[side]
        t=(u+(.5 if s<0 else 0))%1
        pitch=g*radians(curve(t,[-12,0,0,3,22,32,5,-18]))
        if child:pitch=g*radians(curve(t,[-16,0,0,3,22,32,1,-22]))
        turn=rz(.14*s)@rx(pitch)
        # Solve the ground plane on the actual foot, then solve the two-bone knee.
        z=-min((turn.to_3x3()@p).z for p in soles[side])
        lift=g*2.35*sin(pi*max(0,(t-.52)/.48))**2
        y=g*curve(t,[-4.32,-2.16,0,2.16,4.32,4.16,.65,-3.22])
        if child:
            lift*=1.24
            y*=.96
        ankle=V((s*(4.7+.19*lift),y,z+lift))
        hip=hips@H;axis=ankle-hip;length=axis.length;axis.normalize()
        pole=V((s*.24,-1,0));pole=(pole-axis*axis.dot(pole)).normalized()
        l1=(K-H).length;l2=(A-K).length
        along=(length**2+l1*l1-l2*l2)/(2*length)
        assert length<l1+l2,(u,length)
        knee=hip+axis*along+pole*sqrt(max(0,l1*l1-along*along))
        mat['Thigh'+side]=align(H,K,hip,knee)
        travel=(hips.inverted()@knee-K).y
        mat['Hem'+side]=hips@T((0,.71*travel-.23*lift,0))@pivot(H,rx(.088*travel-.041*lift))
        mat['Shin'+side]=align(K,A,knee,ankle)
        mat['Foot'+side]=T(ankle)@turn@T(-A)
        grip=armed and s<0
        arc=.39 if grip else (.56 if armed else .44)
        if child:arc=.57
        upper=body@pivot(S,ry(-s*(.179 if child else .089))@rx(arc*s*swing))
        fore=upper@pivot(E,rx((-.78 if grip else -.07)+.13*s*g*cos(a-.61)))
        if child:fore=upper@pivot(E,rx(-.2+.156*s*g*cos(a-.66)))
        mat['Upper'+side]=upper;mat['Fore'+side]=fore
        if not grip:
            mat['Paw'+side]=fore@pivot(P,rx(-.095*s*g*sin(a)))
        else:
            mat['Paw'+side]=T(fore@P)@rx(.12-.34*swing)@T(-P)
            tilt=radians(32-30*g*cos(a-.28))
            mat['Spear']=T(fore@P)@rz(.04*sway)@ry(-.039)@rx(tilt)@T(-P)
    return mat
# Bake the scale into the skin, rest bones and all translations. Object scale remains one.
neutral=pose(0,True)
def extent(name):
    matrix=neutral[name]
    return [(matrix@V(verts[i])).z for i in groups[name][1.]]
height=max(extent('Head'))-min(extent('Foot.L')+extent('Foot.R'))
unit=target_height(child=child)/height
scale_matrix=M.Scale(unit,4)
arm.transform(scale_matrix)
me.transform(scale_matrix)
bpy.context.view_layer.update()
cycle=48 if child else 60
sc.render.fps=60;sc.frame_start=1;sc.frame_end=cycle
for name,count in [('Stand',1),('Walk',cycle)]:
    if rig.animation_data:rig.animation_data.action=None
    for frame in range(count+1):
        mats_pose=pose(frame/count,name=='Stand')
        if armed:
            low=min((mats_pose['Spear']@V(verts[i])).z for i in groups['Spear'][1.])
            assert low>0,(frame,low)
        if frame==0:startpose=mats_pose
        if frame==count:
            assert all((startpose[key]@V((1,2,3))-m@V((1,2,3))).length<.0001 for key,m in mats_pose.items())
        for pb in rig.pose.bones:
            rest=pb.bone.matrix_local.copy();rest.translation/=unit
            relative=mats_pose[pb.name]
            if pb.parent:relative=mats_pose[pb.parent.name].inverted()@relative
            local=rest.inverted()@relative@rest
            q=local.to_quaternion()
            if frame:q.make_compatible(pb.rotation_quaternion)
            pb.rotation_quaternion=q;pb.location=local.to_translation()*unit
            for prop in ['location','rotation_quaternion']:pb.keyframe_insert(data_path=prop,frame=frame+1)
    act=rig.animation_data.action;act.name=name;act.use_fake_user=True
    if name=='Stand':stand=act
    else:walk=act
def show(action,frame):
    rig.animation_data.action=action;sc.frame_set(frame)
show(stand,1)
verify_standing_height(mesh,child=child)
print("Authoring height",height,"scale",unit,flush=True)
show(walk,1)
if final:
    mesh.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(out/(asset+'.glb')),export_format='GLB',use_selection=True,
        export_animations=True,export_frame_range=False,export_force_sampling=True,export_anim_slide_to_zero=True)

sc.render.engine="CYCLES";sc.cycles.samples=4;sc.cycles.use_denoising=True
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
sc.world=bpy.data.worlds.new("Sky");sc.world.color=(.26,.29,.34)
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.013))
bpy.context.object.data.materials.append(mats['ground'])
look=V((0,-1,21.8 if child else 20))*unit
def aim(o):o.rotation_euler=(look-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-30,-45,65),43800,38,(1,.85,.68)),((38,-24,36),14300,30,(.76,.86,1)),((6,34,57),47000,28,(1,.84,.59))]:
    bpy.ops.object.light_add(type='AREA',location=V(pos)*unit)
    o=bpy.context.object
    o.data.energy=power*unit**2;o.data.shape='DISK';o.data.size=size*unit;o.data.color=col
    aim(o)
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object;cam.data.type='ORTHO'
def camera(az,el,w=500,h=560,scale=49):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    cam.data.ortho_scale=scale*unit*(1.105 if child and scale<60 else 1)
    cam.location=look+V((sin(radians(az)),-cos(radians(az)),tan(radians(el))))*80
    aim(cam)
def render(name):
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
if final:
    camera(40,22);show(walk,1)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(asset+'.blend')))
# The optional pair is only a studio render. Never put the reference in the exported asset.
reference=out.parent/'nigel_study/shoulder02/Nigel.blend'
if full_preview and reference.exists() and (final or not (female or child)):
    show(stand,1)
    with bpy.data.libraries.load(str(reference),link=False) as (src,dst):
        dst.objects=src.objects
    hero=next(o for o in dst.objects if o.type=='ARMATURE')
    visible=[o for o in dst.objects if o.type=='MESH' and o.parent==hero and o.name!='Carried barrel' and not o.name.startswith('Hit fleck')]
    for o in [hero,*visible]:sc.collection.objects.link(o)
    hero.location.x-=12;rig.location.x+=12
    sc.frame_set(1)
    verify_standing_height(max(visible,key=lambda o:len(o.data.vertices)))
    verify_standing_height(mesh,child=child)
    look=V((1,0,target_height()/2))
    camera(0,0,900,570,60/unit)
    sc.cycles.samples=5
    # Light the pair at adult scale, then restore the close-up studio.
    lamps=[o for o in sc.objects if o.type=='LIGHT'] if child else []
    for lamp in lamps:
        lamp.location*=2
        lamp.data.energy*=4
        lamp.data.size*=2
    render('Groesse')
    for lamp in lamps:
        lamp.location*=.5
        lamp.data.energy*=.25
        lamp.data.size*=.5
    hero.location.x+=12;rig.location.x-=12
    for o in [hero,*visible]:sc.collection.objects.unlink(o)
    look=V((0,-1,21.8 if child else 20))*unit
show(stand,1)
camera(32,12);render('Stand')
if full_preview:
    camera(45,30);render('Spiel')
    camera(-24,10);show(walk,1+cycle//2);render('Pfote');show(stand,1)
    camera(-133,21);render('Hinten')
    for f in ([52,58,1,16,31,46] if armed else [1,1+cycle//2]):
        camera(45 if armed else -45,23,460,480,51);show(walk,f);render('pose%d'%f)
    if final:
        show(stand,1)
        paint('clay','cfb69a')
        saved=list(me.materials)
        for i in range(len(saved)):me.materials[i]=mats['clay']
        sc.cycles.samples=2
        for az in (45,105,165,225):
            camera(az,30,320,360,51);render('clay%d'%az)
        for i,m in enumerate(saved):me.materials[i]=m
        (out/'walk').mkdir(exist_ok=True)
        camera(42 if armed or child else -42,19,440,460,50);sc.cycles.samples=3
        for i in range(cycle//3):
            show(walk,1+3*i);render('walk/f%02d'%i)

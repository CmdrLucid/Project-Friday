"""THE WOODEN MAGIC STAFF with which Nigel changes into his three forms (user 2027-01-02), after the cover of the Mega Drive Cartridge Book 'Heart of Diamond', where he carries it over his shoulder.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/magic_staff.py      -> magic_staff/Magic_Staff.glb      (no Blender)
Measured on the drawing against his head: 34 units long (he himself is 31.7), shaft 1.6 to 1.7 thick, head 5.4 wide and 5.4 long.  Foot = (0,0,0), staff upright along Y of the GLB, the head rolls over to +X, flat sides +Z / -Z.
Drawn: thick, a little bent, furrows along the whole shaft, blunt foot; the shaft widens and rolls over like a snail, a round eye with its coil in the middle, a round bulge below it, a lobe that hangs down at the outer end.
Shape = a field of distances (round parts that melt into each other, furrows pressed in), meshed with surface nets; colours per vertex: light wood, dark in the furrows."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tools'))
from face_shapes import Glb,A as ASSETS
from game_figures import load_simplifier
A=lambda *x:np.array(x,float)
H=.085;rng=np.random.default_rng(4)
xs=np.arange(-3.,5.4,H);ys=np.arange(-2.6,2.6,H);zs=np.arange(-.5,34.9,H)
X,Y,Z=np.meshgrid(xs,ys,zs,indexing='ij')
def melt(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def ball(c,r):return (np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*min(r)
def rope(pts):                                                # bent cone through points (x, y, z, r)
    d=np.full(X.shape,1e9)
    for a,b in zip(pts,pts[1:]):
        a,b=np.array(a,float),np.array(b,float);v=b[:3]-a[:3];u=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1]+(Z-a[2])*v[2])/(v@v),0,1);d=np.minimum(d,np.sqrt((X-a[0]-u*v[0])**2+(Y-a[1]-u*v[1])**2+(Z-a[2]-u*v[2])**2)-(a[3]+u*(b[3]-a[3])))
    return d
def waves(n,fx,fy,fz):                                      # soft irregularity: a few sines in chance directions
    s=0
    for _ in range(n):k=rng.normal(0,1,3)*A(fx,fy,fz);s=s+np.sin(X*k[0]+Y*k[1]+Z*k[2]+rng.uniform(0,6.3))
    return s/np.sqrt(n)
bend=lambda z:(.42*np.sin(z*.17+.5)-.20+.10*np.sin(z*.55),.20*np.sin(z*.13+2)+.06*np.sin(z*.6))
thick=np.interp(Z,[0,1.2,5,11,17,21,23.8,25.5,27,28.2,29.2,30.2,31],[.70,.86,.84,.78,.82,.80,.86,.98,1.16,1.24,1.10,.70,.10])*(1+.035*np.sin(Z*1.1+1)+.03*np.sin(Z*2.3))
bx,by=bend(Z);rad=np.sqrt((X-bx)**2+((Y-by)*1.04)**2);phi=np.arctan2(Y-by,X-bx)
shaft=np.maximum(rad-thick,np.maximum(-Z+.0,Z-31.));foot=ball((bend(0)[0],bend(0)[1],.55),(.80,.80,.62));shaft=melt(shaft,foot,.35)
head=ball((1.05,0,31.55),(2.35,1.45,2.50));head=melt(head,ball((.10,0,29.3),(1.40,1.18,2.6)),1.2)            # the roll, and the neck that runs up into its back
head=melt(head,ball((1.95,.10,29.95),(1.42,1.30,1.20)),.45)                                                                # the bulge below the eye
body=melt(shaft,head,1.3)
lobe=rope([(1.9,0,33.35,.85),(2.95,.02,32.7,.95),(3.35,.05,31.5,.86),(3.55,.10,30.6,.66),(3.80,.12,29.95,.44)]);lobe=melt(lobe,ball((3.75,.12,31.9),(.55,.62,.62)),.4)
body=melt(body,lobe,.16)                                       # hardly melted: a fold stays between them
# the eye: a coil pressed into both flat sides, its middle swells out
ex,ez=1.20,31.75;r=np.hypot(X-ex,Z-ez);th=np.arctan2(Z-ez,X-ex);side=np.clip((np.abs(Y)-.45)/.35,0,1);press=np.zeros_like(X)
for turn in range(-1,3):                                       # radius falls from 1.12 to .30 within one and three quarters of a turn
    a=th+2*np.pi*turn-1.2;ok=(a>0)&(a<11.);rs=1.14-.076*a;press=np.maximum(press,np.where(ok,np.exp(-((r-rs)/.115)**2)*np.clip(a/.8,0,1)*np.clip((11.-a)/1.5,0,1),0))
swell=np.exp(-(r/.85)**4)*side
# furrows: along the shaft, and with the roll over the head
wind=phi+.10*np.sin(Z*.35)+.05*np.sin(Z*.9+1);fur=np.zeros_like(X)
for i in range(9):
    c=-np.pi+2*np.pi*(i+rng.uniform(-.25,.25))/9;w=np.angle(np.exp(1j*(wind-c-.16*np.sin(Z*rng.uniform(.15,.4)+rng.uniform(0,6)))));z0,z1=sorted(rng.uniform(-4,33,2)) if i%3 else (-4,34)
    if z1-z0<11:z1=z0+13
    fur=np.maximum(fur,rng.uniform(.6,1.)*np.exp(-(w*np.maximum(rad,.4)/.105)**2)*np.clip((Z-z0)/3,0,1)*np.clip((z1-Z)/3,0,1))
fur*=np.clip((29.8-Z)/2.5,0,1)
ring=np.hypot(X-ex,(Z-ez));roll=np.zeros_like(X)                # lines that follow the roll round the eye
for q,a0,a1 in ((1.62,-1.0,2.7),(2.10,-.2,3.0),(1.95,-2.7,-1.3)):roll=np.maximum(roll,.75*np.exp(-((ring-q-.10*np.sin(th*3+q))/.10)**2)*np.clip((th-a0)/.5,0,1)*np.clip((a1-th)/.5,0,1)*side)
fine=waves(9,5.5,5.5,.55);lump=waves(7,1.3,1.3,.5)
d=body+.15*fur+.24*press*side-.20*swell+.10*roll+.016*fine-.045*lump
# ---- surface nets
def nets(d):
    s=d<0;n=d.shape;c=np.zeros(tuple(k-1 for k in n)+(3,));cnt=np.zeros(tuple(k-1 for k in n));corner=[(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]
    g=lambda a,o:a[o[0]:n[0]-1+o[0],o[1]:n[1]-1+o[1],o[2]:n[2]-1+o[2]]
    for a in corner:
        for ax in range(3):
            if a[ax]:continue
            b=list(a);b[ax]=1;da,db=g(d,a),g(d,b);x=(da<0)!=(db<0);u=np.where(x,da/np.where(x,da-db,1),0);cnt+=x
            for m in range(3):c[...,m]+=x*(a[m]+(u if m==ax else 0))
    on=cnt>0;ids=np.full(on.shape,-1);ids[on]=np.arange(on.sum());I=np.argwhere(on);P=A(xs[0],ys[0],zs[0])+(I+c[on]/cnt[on][:,None])*H;F=[]
    for ax in range(3):
        o=[1,1,1];o[ax]=0;e=[n[0]-1,n[1]-1,n[2]-1];sl=tuple(slice(o[m],e[m]) for m in range(3));sh=list(sl);sh[ax]=slice(1,n[ax]);a=s[sl];b=s[tuple(sh)];w=np.argwhere(a!=b)+np.array(o);u,v=(ax+1)%3,(ax+2)%3
        def at(du,dv):q=w.copy();q[:,u]-=du;q[:,v]-=dv;return ids[q[:,0],q[:,1],q[:,2]]
        q=np.stack([at(0,0),at(1,0),at(1,1),at(0,1)],1);ins=s[w[:,0],w[:,1],w[:,2]];q[~ins]=q[~ins][:,::-1];F.append(q)
    q=np.concatenate(F);return P,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
P,T=nets(d);assert (T>=0).all()
n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);N=np.zeros_like(P)
for k in range(3):np.add.at(N,T[:,k],n)
N/=np.linalg.norm(N,axis=1,keepdims=True)
if (P*N).sum()<0:T=T[:,::-1];N=-N
ix=tuple(np.clip(np.round((P-A(xs[0],ys[0],zs[0]))/H).astype(int),0,np.array(d.shape)-1).T)
pick=lambda a:a[ix]
# ---- colours: measured on the drawing (light 236 200 150, middle 205 160 110, furrow 128 86 54, foot and outermost lobe greyer)
mix=lambda a,b,u:a*(1-u[:,None])+b*u[:,None]
grain=np.clip(.5+.25*pick(fine)+.20*pick(lump),0,1);col=mix(A(184,132,82),A(236,198,146),grain)
deep=np.clip(pick(fur)*.85+pick(press*side)*1.0+pick(roll)*.7+np.clip((.25-np.abs(pick(lobe)-pick(melt(shaft,head,.9))))*2.4,0,1)*(P[:,2]>29),0,1);col=mix(col,A(98,58,34),deep*.88)
col=mix(col,A(250,222,178),np.clip(pick(swell)*.55-deep,0,1));col=mix(col,A(150,112,80),np.clip((1.6-P[:,2])/1.6,0,1)*.65);col=mix(col,A(158,122,92),np.clip((P[:,2]-32.9)/1.2,0,1)*.45+np.clip((P[:,0]-3.1)/1.0,0,1)*.35)
fn=load_simplifier();p32=np.ascontiguousarray(P,'f');att=np.ascontiguousarray(np.hstack([N*.5,col/255*.9]),'f');w=np.ones(6,'f')*.35;keep=np.zeros(len(P),'B');tri=np.ascontiguousarray(T.ravel().astype('I'));out=np.empty_like(tri)
size=fn(out.ctypes.data,tri.ctypes.data,tri.size,p32.ctypes.data,len(P),12,att.ctypes.data,24,w.ctypes.data,6,keep.ctypes.data,3*15000,.004,1,None);T2=out[:size].reshape(-1,3);ii,f=np.unique(T2,return_inverse=True)
Q=P[ii];M=N[ii];c=(col[ii]/255);c=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4);low=Q[:,2].min();Q=Q-A(0,0,low);gl=lambda v:v[:,[0,2,1]]*A(1,1,-1)
g=Glb.__new__(Glb);g.views=[];g.j={'asset':{'version':'2.0','generator':'Project Friday / magic_staff.py'},'bufferViews':[],'accessors':[],'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'Magic_Staff','mesh':0}],'materials':[{'name':'Staff wood','pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.78}}],
 'meshes':[{'name':'Magic_Staff','primitives':[{'material':0,'attributes':{},'indices':0}]}]};q=g.j['meshes'][0]['primitives'][0]
q['attributes']={'POSITION':g.add(gl(Q).astype('f'),'VEC3',34962,True),'NORMAL':g.add(gl(M).astype('f'),'VEC3',34962),'COLOR_0':g.add(np.hstack([c,np.ones((len(c),1))]).astype('f'),'VEC4',34962)};q['indices']=g.add(f.reshape(-1,1).astype('I'),'SCALAR',34963)
o=Path(ASSETS)/'magic_staff';o.mkdir(parents=True,exist_ok=True);g.save(str(o/'Magic_Staff.glb'));print('Magic_Staff',len(Q),'vertices',len(T2),'triangles of',len(T),'size',np.ptp(Q,0).round(2))

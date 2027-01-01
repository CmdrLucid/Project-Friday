"""THE WOODEN MAGIC STAFF with which Nigel changes into his three forms (user 2027-01-02), after the cover of the Mega Drive Cartridge Book 'Heart of Diamond', where he carries it over his shoulder.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/magic_staff.py      -> magic_staff/Magic_Staff.glb      (no Blender)
Measured on the drawing against his head: 34 units long (he himself is 31.7), shaft 1.6 to 1.7 thick, head 5.4 wide and 5.4 long.  Foot = (0,0,0), staff upright along Y of the GLB, the head rolls over to +X, flat sides +Z / -Z.
Drawn: thick, a little bent, furrows along the whole shaft, blunt foot; the shaft grows thicker and ROLLS INTO ITSELF like a young fern: the eye is the end of the wood, the lines of the snail are the gaps between its turns (user
2027-01-02: 'wie sich das Gehoelz eindreht', a spiral pressed into a lump looked painted on).  A round bulge where it comes back below, a lobe that hangs down at the outer end.
Shape = ONE limb from the foot to the rolled up tip (field of distances along its middle line, turns only touch), furrows run along the limb and so go round with it; meshed with surface nets, colours per vertex."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tools'))
from face_shapes import Glb,A as ASSETS
from game_figures import load_simplifier
A=lambda *x:np.array(x,float)
H=.085;rng=np.random.default_rng(4)
xs=np.arange(-2.6,5.7,H);ys=np.arange(-2.6,2.6,H);zs=np.arange(-.5,34.9,H)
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
# ---- the middle line: place, half thickness across (in the plane of the roll), half depth, side that looks outwards
top=28.9;cx,cy=bend(top);mid=[];zz=np.linspace(.55,top,64)
for z in zz:
    x,y=bend(z);r=np.interp(z,[.55,1.5,5,11,17,21,23.5,25.5,27.2,28.9],[.74,.86,.84,.78,.82,.80,.87,1.02,1.20,1.30])*(1+.030*np.sin(z*1.1+1)+.025*np.sin(z*2.3));mid.append((x,y,z,r,r*np.interp(z,[0,24,28.9],[.97,1.,1.02]),-1.,0.))
R0=1.95;ex,ez=cx+R0,31.15;rise=np.linspace(0,1,9)[1:-1]
for k in rise:mid.append((cx,cy*(1-k),top+(ez-top)*k,1.30-.04*k,1.33+.03*k,-1.,0.))
U=np.linspace(0,1.62,92)                                      # turns: 0 = left, up over the top, down outside, back below, in again
for u in U:
    a=np.pi-2*np.pi*u;R=np.interp(u,[0,.12,.25,.5,.66,.78,.90,1.,1.12,1.25,1.42,1.62],[1.95,1.84,1.72,1.66,1.64,1.50,1.16,.90,.66,.46,.24,.05]);r=np.interp(u,[0,.12,.25,.5,.66,.78,.90,1.,1.12,1.25,1.42,1.62],[1.28,1.23,1.16,1.10,1.13,1.03,.76,.60,.53,.52,.52,.46])
    dep=np.interp(u,[0,.25,.5,.7,.9,1.1,1.35,1.62],[1.36,1.28,1.24,1.36,1.26,1.34,1.50,1.62])
    wob=1+.045*np.sin(u*17+1)*(u<1);mid.append((ex+R*np.cos(a),0.,ez+R*np.sin(a),r*wob,dep,np.cos(a),np.sin(a)))
mid=np.array(mid);step=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid[:,:3],axis=0),axis=1))]
near=np.full(X.shape,1e9);along=np.zeros_like(X);psi=np.zeros_like(X);which=np.zeros(X.shape,int)
def part(k,m):                                                 # distance to the piece of limb between two points of the middle line, only in the box m
    a,b=mid[k],mid[k+1];v=b[:3]-a[:3];x,y,z=X[m],Y[m],Z[m];h=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1]+(z-a[2])*v[2])/(v@v),0,1);q=a+(b-a)*h[...,None];n=q[...,5:7];n=n/np.linalg.norm(n,axis=-1,keepdims=True)
    dx,dy,dz=x-q[...,0],y-q[...,1],z-q[...,2];o=dx*n[...,0]+dz*n[...,1];rest=dx*-n[...,1]+dz*n[...,0];r,w=q[...,3],q[...,4];e=np.sqrt((o*o+rest*rest)/r**2+(dy/w)**2);return (e-1)*np.minimum(r,w)*np.where(e<1,1,1),step[k]+(step[k+1]-step[k])*h,np.arctan2(dy/w,o/r)
def box(k,pad=1.5):
    lo=np.minimum(mid[k][:3],mid[k+1][:3])-pad-max(mid[k][3:5]);hi=np.maximum(mid[k][:3],mid[k+1][:3])+pad+max(mid[k][3:5]);f=lambda g,a,b:slice(*np.clip(np.searchsorted(g,(a,b)),0,len(g)));return f(xs,lo[0],hi[0]),f(ys,lo[1],hi[1]),f(zs,lo[2],hi[2])
for k in range(len(mid)-1):
    m=box(k);d_,s_,p_=part(k,m);w=d_<near[m]
    for a,b in ((near,d_),(along,s_),(psi,p_)):a[m]=np.where(w,b,a[m])
    which[m]=np.where(w,k,which[m])
other=np.full(X.shape,1e9)                                       # how near the next turn is: the gaps get dark
for k in range(68,len(mid)-1):
    m=box(k);d_,_,_=part(k,m);far=np.abs(step[k]-along[m])>2.6;other[m]=np.where(far,np.minimum(other[m],d_),other[m])
body=near
lobe=rope([(2.55,0,33.15,.70),(3.55,.0,32.65,.80),(4.15,.05,31.75,.80),(4.36,.10,30.85,.66),(4.30,.16,30.15,.50),(4.46,.18,29.55,.30)]);lobe=melt(lobe,ball((4.62,.05,31.35),(.42,.74,.55)),.35)
hang=(lobe<body)&(Z<32.3);fold=np.exp(-np.abs(lobe-body)/.10)*np.clip((32.4-Z)/1.,0,1);body=melt(body,lobe,np.interp(Z,[30.6,32.2,33.2],[.05,.35,1.1]))      # grows out of the wood above, hangs free below
# furrows: each keeps its place on the limb and goes round with it
fur=np.zeros_like(X);size=np.interp(along,step,mid[:,3]);END=step[-1]
for i in range(11):
    c=-np.pi+2*np.pi*(i+rng.uniform(-.25,.25))/11;w=np.angle(np.exp(1j*(psi-c-.15*np.sin(along*rng.uniform(.15,.4)+rng.uniform(0,6)))));s0,s1=(-4,END+4) if i%3==0 else sorted(rng.uniform(-4,END,2))
    if s1-s0<14:s1=s0+16
    fur=np.maximum(fur,rng.uniform(.6,1.)*np.exp(-(w*np.maximum(size,.35)/.135)**2)*np.clip((along-s0)/3,0,1)*np.clip((s1-along)/3,0,1))
fur*=np.clip((END-.7-along)/1.5,0,1)*np.where(hang,.55,1)
fine=waves(9,5.5,5.5,.55);fine=np.where(Z>28,.8*np.sin(psi*9+.6*np.sin(along*1.3))+.4*np.sin(psi*17+along*.7),fine);lump=waves(7,1.3,1.3,.5)
d=body+.14*fur*np.clip(size/.8,.45,1)+.014*fine-np.interp(Z,[26,30],[.045,.085])*lump
gap=np.exp(-np.clip(other,0,9)/.16)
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
from scipy.sparse import coo_matrix
e_=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);W=coo_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),shape=(len(P),)*2).tocsr();W.data[:]=1;few=np.asarray(W.sum(1));calm=lambda v,n,k=.5:v if n==0 else calm(v*(1-k)+k*(W@v)/few,n-1,k)
P0=P.copy();P=calm(calm(P,1,.55),1,-.45)                         # takes the steps of the grid out, keeps the size
n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);N=np.zeros_like(P)
for k in range(3):np.add.at(N,T[:,k],n)
N/=np.linalg.norm(N,axis=1,keepdims=True)
if (P*N).sum()<0:T=T[:,::-1];N=-N
ix=tuple(np.clip(np.round((P0-A(xs[0],ys[0],zs[0]))/H).astype(int),0,np.array(d.shape)-1).T)
pick=lambda a:a[ix]
# ---- colours: measured on the drawing (light 236 200 150, middle 205 160 110, furrow 128 86 54, foot and outermost lobe greyer)
mix=lambda a,b,u:a*(1-u[:,None])+b*u[:,None]
grain=np.clip(.5+.25*pick(fine)+.20*pick(lump),0,1);col=mix(A(184,132,82),A(236,198,146),grain)
deep=np.clip(pick(fur)*.80+pick(gap)*1.15+pick(fold)*.9*(P[:,2]>29),0,1);col=mix(col,A(92,54,32),deep*.90)
tip=np.exp(-((P[:,0]-ex)**2+(P[:,2]-ez)**2)/.20);col=mix(col,A(250,222,178),np.clip(tip*.25-deep,0,1));col=mix(col,A(150,112,80),np.clip((1.6-P[:,2])/1.6,0,1)*.65);col=mix(col,A(158,122,92),np.clip((P[:,2]-32.9)/1.2,0,1)*.35+pick(hang).astype(float)*.40)
col=calm(col,4);fn=load_simplifier();p32=np.ascontiguousarray(P,'f');att=np.ascontiguousarray(np.hstack([N*.5,col/255*.9]),'f');w=np.ones(6,'f')*.35;keep=np.zeros(len(P),'B');tri=np.ascontiguousarray(T.ravel().astype('I'));out=np.empty_like(tri)
size=fn(out.ctypes.data,tri.ctypes.data,tri.size,p32.ctypes.data,len(P),12,att.ctypes.data,24,w.ctypes.data,6,keep.ctypes.data,3*18000,.004,1,None);T2=out[:size].reshape(-1,3);ii,f=np.unique(T2,return_inverse=True)
Q=P[ii];M=N[ii];c=(col[ii]/255);c=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4);low=Q[:,2].min();Q=Q-A(0,0,low);gl=lambda v:v[:,[0,2,1]]*A(1,1,-1)
g=Glb.__new__(Glb);g.views=[];g.j={'asset':{'version':'2.0','generator':'Project Friday / magic_staff.py'},'bufferViews':[],'accessors':[],'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'Magic_Staff','mesh':0}],'materials':[{'name':'Staff wood','pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.78}}],
 'meshes':[{'name':'Magic_Staff','primitives':[{'material':0,'attributes':{},'indices':0}]}]};q=g.j['meshes'][0]['primitives'][0]
uv=np.column_stack([pick(along)[ii]/END,np.clip(pick(gap)[ii]*1.1+pick(fur)[ii]*.55+pick(fold)[ii]*.5*(P[ii,2]>29),0,1)])      # how far along the limb, how deep in a gap: the light runs along these (godot/staff.gd)
q['attributes']={'TEXCOORD_0':g.add(np.ascontiguousarray(uv,'f'),'VEC2',34962),'POSITION':g.add(gl(Q).astype('f'),'VEC3',34962,True),'NORMAL':g.add(gl(M).astype('f'),'VEC3',34962),'COLOR_0':g.add(np.hstack([c,np.ones((len(c),1))]).astype('f'),'VEC4',34962)};q['indices']=g.add(f.reshape(-1,1).astype('I'),'SCALAR',34963)
o=Path(ASSETS)/'magic_staff';o.mkdir(parents=True,exist_ok=True);g.save(str(o/'Magic_Staff.glb'));print('Magic_Staff',len(Q),'vertices',len(T2),'triangles of',len(T),'size',np.ptp(Q,0).round(2))

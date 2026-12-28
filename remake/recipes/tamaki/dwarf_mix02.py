"""Rebuild Dwarf from the castle_folk/Dwarf.glb of dev 102c3a05.
Usage: dwarf_mix02.py INPUT.glb OUTPUT.glb
Requires NumPy and SciPy. Island indices refer to this precise source mesh.
"""
from hashlib import sha256
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from face_shapes import Glb, islands, smooth


if len(sys.argv) != 3:
    raise SystemExit(__doc__)
orig, output = map(Path, sys.argv[1:])
if orig.resolve() == output.resolve():
    raise SystemExit("Choose a separate output file.")
if sha256(orig.read_bytes()).hexdigest() != "b4a7c43f02d73d03a174c4557600e906b152d324f70fb40e77406e8155d984ae":
    raise SystemExit("Expected Dwarf.glb from dev 102c3a05.")

def add(x,k='VEC3',target=34962,limit=False):
 return g.add(np.array(x,'f'),k,target,limit)
def unit(v):
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)

g=Glb(orig);j=g.j
m=j['meshes'][0];p=m['primitives'][0];b=p['attributes']
P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float)
F=g.get(p['indices']).reshape(-1,3)
gr=list(islands(P,F))
uv=g.get(b['TEXCOORD_0']).astype(float)
J=g.get(b['JOINTS_0']);W=g.get(b['WEIGHTS_0'])
names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
tag=np.zeros(len(P),int)
for i,a in enumerate(gr):tag[a]=i

assert len(gr)==84 and len(gr[66])==1850 and len(m['primitives'])==2
hat=m['primitives'][1]['attributes']
H=g.get(hat['POSITION']).astype(float)
drop=[0,1,3,4,80,81,82,83,5,9,10,11,12,13,15,17,38,43,45,48,54,55,58,64,71,79,16,33,34,57,70,29,56,37,44,39,42,36]
T=F[~np.isin(tag[F[:,0]],drop)].astype(int)
def sel(*a):return np.isin(tag,a)
skin=sel(66)
face=sel(14,18,20,21,22,23,24,26,27,28,30,31,32,35,49,50,51,52,53,59,61,63,65,66,67,68,72,73,74,75,76,77,6,7)
ears=sel(6,7,75,77)
eye=sel(18,20,21,22,23,24,26,27,30,31,32,35,49,50,51,52,59,61,63,65,67,68,72,73)
beard=sel(76)
brow=sel(14,74)
shirt=sel(47)
mouth=sel(28)
def headmap(q):
 x,y,z=q.T
 return np.c_[x*.874,19.69+(y-19.47)*.917+.458*smooth(22,27.59,y),.16+(z-.38)*.896]
def shape(q,cap=False):
 if cap:return headmap(q)
 x,y,z=q.T;u=abs(x);s=np.sign(x)
 X=x.copy();Y=y.copy();Z=z.copy()
 def ga(x0,y0,dx,dy):
  return np.exp(-((u-x0)/dx)**2-((y-y0)/dy)**2)
 front=smooth(2.,3.2,z)
 # Soften the jaw, mark the cheekbone and brow without altering the moving lid's travel.
 Z+=skin*(.126*ga(2.42,18.64,1,.62)+.099*ga(1.43,20.44,1.44,.55))*front
 X+=skin*x*front*(.015*ga(2.31,18.53,1.1,.71)-.033*ga(2.95,17.29,1.45,.85))
 nose=skin*smooth(3.66,4.78,z)
 X-=.119*x*nose
 Z-=.206*nose
 Y-=.115*nose
 tilt=(.074*(u-1.42)-.097*(y-19.45))
 Y+=tilt*(eye+skin*front*smooth(.28,.65,u)*smooth(2.86,2.1,u)*smooth(1.,.51,abs(y-19.48)))
 Y+=brow*(-.237-.247*(y-20.8)+.127*(u-1.51)-.062*x)
 Z-=brow*.065
 Y+=mouth*.024
 Z+=mouth*.552
 # Lay the tips of the ears a little closer to the wool.
 d=np.maximum(u-3.35,0)
 X-=ears*s*d*.29
 Z-=ears*d*.231
 Y-=ears*d*.21
 Y+=ears*.095
 # Carry the cheek into a broad, short chin.
 jaw=smooth(18.14,13.3,y)
 Y+=beard*(1.71*jaw-.315*smooth(2.3,.57,u)*smooth(16.42,17.24,y))
 Z-=beard*(.085+.91*smooth(3.,5.53,z)+1.08*ga(0,17.32,1.56,.63))
 X*=1.-beard*(.058+.099*jaw)
 # Shoulders, arms and boots.
 X+=shirt*x*(.041+.076*smooth(11.9,14.7,y)*smooth(1.7,3.55,u)) * smooth(10.,14.,y)
 X+=shirt*x*(.007*smooth(10.3,14.4,y)-.036*smooth(8.61,6.1,y))
 Z+=shirt*z*.036*smooth(10.2,13.7,y)
 arm=sel(2,78)*smooth(8.9,11.4,y)
 X+=arm*(x-s*4.44)*.056
 Y+=arm*.201
 Z+=arm*.079*z
 shoulder=sel(2,78)*smooth(10.49,14.08,y)
 X-=s*shoulder*(.242+.567*smooth(4.45,3.,u))
 Y+=shoulder*(.472*smooth(4.85,3.1,u)-.059)
 Z+=shoulder*(z+.29)*.102
 X+=sel(41)*x*.070
 Z+=sel(41)*(z+.35)*.09
 Y+=sel(41)*.32*smooth(14.7,17.2,y)
 return np.where(face[:,None],headmap(np.c_[X,Y,Z]),np.c_[X,Y,Z])
def deform(q,n,cap=False):
 jac=np.stack([(shape(q+e,cap)-shape(q-e,cap))/.002 for e in np.eye(3)*.001],1)
 return shape(q,cap),unit(np.linalg.solve(jac,n[:,:,None])[:,:,0])
H,HN=deform(H,g.get(hat['NORMAL']),True)
R,nn=deform(P,N)
def normals(V,T):
 a,b_,c=V[T].transpose(1,0,2)
 tn=unit(np.cross(b_-a,c-a))
 out=np.zeros_like(V)
 for i in range(3):
  v1=unit(V[T[:,(i+1)%3]]-V[T[:,i]])
  v2=unit(V[T[:,(i+2)%3]]-V[T[:,i]])
  np.add.at(out,T[:,i],tn*np.arccos(np.clip((v1*v2).sum(1),-1,1))[:,None])
 return unit(out)


# Smooth the dents under the old painted creases.
def avg(v):
 out=np.zeros_like(v)
 count=np.zeros(len(v))
 for k in range(3):
  np.add.at(out,T[:,k],v[T[:,k-1]]+v[T[:,(k+1)%3]])
  np.add.at(count,T[:,k],2)
 return out/np.maximum(count[:,None],1)
x,y,z=P.T
u=abs(x)
front=smooth(1.6,3.2,z)
cheeks=skin*front*smooth(.63,1.46,u)*smooth(19.15,18.81,y)
snout=skin*smooth(3.58,4.3,z)
for _ in range(4):
 R+=(avg(R)-R)*(.44*cheeks+.25*snout+.26*beard)[:,None]
n=normals(R,T)
for _ in range(3):n=unit(n+avg(n)*.85)
mix=skin*front*(.37+.53*smooth(19.3,18.9,y))+.65*beard
nn=unit(nn+(n-nn)*mix[:,None])
f=skin*front
shade=.221+.145*np.exp(-((u-1.42)/.88)**2-((y-19.93)/.64)**2)+.32*smooth(20.8,22,y)+.11*smooth(18.24,17.64,y)
shade+=.205*np.exp(-((u-.35)/.158)**2-((y-18.25)/.122)**2)
uv[:,1]+=(shade-uv[:,1])*f
uv[beard,1]=.42*uv[beard,1]+.31
uv[brow,1]=np.clip(uv[brow,1],.2,.72)
uv[shirt&(y>13.4),1]=.66*uv[shirt&(y>13.4),1]+.086

# Lift each brow onto the revised forehead. Distribute the cross-section on both sides of the skin.
from scipy.interpolate import CloughTocher2DInterpolator
q=skin&(R[:,2]>1.39)
surf=CloughTocher2DInterpolator(R[q,:2],R[q,2])
for k in (14,74):
 ids=gr[k]
 a=R[ids]
 x1=abs(a[:,0])
 y1=a[:,1]
 z1=surf(a[:,:2])
 depth=a[:,2]-z1
 grid1=np.linspace(.415,2.426,13)
 centers=[]
 for u1 in grid1:
  vals=depth[abs(x1-u1)<.122]
  centers.append(.5*(np.max(vals)+np.min(vals)))
 offset=np.interp(x1,grid1,centers)
 a[:,2]=z1+.053*smooth(2.46,2.1,x1)+1.07*(depth-offset)
 R[ids]=a
nn[brow]=unit((.25*nn+.75*normals(R,T))[brow])
# Skin and tunic share the slope down from the neck.
ar=sel(2,78)
armweight=np.clip(smooth(13.45,14.8,P[:,1])*smooth(4.68,3.14,u),0.,1.)
for i in np.where(ar&(armweight>.0))[0]:
 amt=armweight[i]*.79+(1-armweight[i])*np.sum(W[i,J[i]==1])
 J[i]=[1,4 if P[i,0]>0 else 7,0,0]
 W[i]=[amt,1-amt,0,0]
n=normals(R,T)
nn[ar]=unit((.56*n+.44*nn)[ar])
uv[ar,1]=.196+.28*np.maximum(0,-nn[ar,1])**2+.13*smooth(3.88,2.74,u[ar])
uv[shirt&(y>13.3),1]=.245+.09*np.maximum(0,-nn[shirt&(y>13.3),1])

# One smoothing pass only for exposed arms and red cloth. Interpolate the skin weights at the same time.
def refine(R,nn,uv,J,W,T):
 local=(ar|shirt)[T[:,0]]
 A=T[local]
 edges,ids=np.unique(np.sort(A[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1),axis=0,return_inverse=True)
 i,h,l=ids.reshape(-1,3).T+len(R)
 a,h1,c=A.T
 T=np.r_[T[~local],np.c_[a,i,l],np.c_[i,h1,h],np.c_[h,c,l],np.c_[i,h,l]]
 e,f=edges.T
 delta=R[f]-R[e]
 curv=(np.sum(nn[f]*delta,axis=1)[:,None]*nn[f]-np.sum(nn[e]*delta,axis=1)[:,None]*nn[e])*.107
 scale=smooth(7.5,9.,R[e,1])*smooth(7.5,9.,R[f,1])
 Q=np.r_[R,.5*(R[e]+R[f])+curv*scale[:,None]]
 N=np.r_[nn,unit(nn[e]+nn[f])]
 UV=np.r_[uv,.5*(uv[e]+uv[f])]
 weights=np.zeros((len(R),len(names)))
 for k in range(4):np.add.at(weights,(np.arange(len(R)),J[:,k]),W[:,k])
 weights=(weights[e]+weights[f])*.5
 order=np.argsort(-weights,axis=1)[:,:4]
 val=np.take_along_axis(weights,order,axis=1)
 val/=val.sum(1)[:,None]
 w=np.r_[W,val]
 jo=np.r_[J,order]
 strength=np.r_[ar,ar[e]]*smooth(8.35,10.43,Q[:,1])
 for _ in range(3):
  S=np.zeros_like(Q)
  count=np.zeros(len(Q))
  for k in range(3):
   np.add.at(S,T[:,k],Q[T[:,k-1]]+Q[T[:,(k+1)%3]])
   np.add.at(count,T[:,k],2)
  v1=S/np.maximum(count[:,None],1)-Q
  Q+=.468*(v1-N*(N*v1).sum(1)[:,None]*.61)*strength[:,None]
 N=unit(N+(normals(Q,T)-N)*strength[:,None]*.69)
 return Q,N,UV,jo,w,T
R,nn,uv,J,W,T=refine(R,nn,uv,J,W,T)
from scipy.interpolate import CubicSpline
from math import tau
parts=[]
def rings(path,sh,ink=10,joint=2,ends=True):
 n,m1=path.shape[:2];v=path.reshape(-1,3)
 f=np.arange((n-1)*m1);e=f+1-(f%m1==m1-1)*m1
 tr=np.r_[np.c_[f,e,f+m1],np.c_[e,e+m1,f+m1]]
 paint=np.broadcast_to(sh,(n,m1)).ravel()
 if ends:
  a=np.arange(m1);c=(a+1)%m1
  tr=np.r_[tr,np.c_[c,a,np.full(m1,len(v))],np.c_[a+len(v)-m1,c+len(v)-m1,np.full(m1,len(v)+1)]]
  v=np.r_[v,path[[0,-1]].mean(1)]
  paint=np.r_[paint,.52,.33]
 norm=normals(v,tr)
 assert (np.linalg.norm(norm,axis=1)>.9).all()
 vn=np.c_[np.full(len(v),(ink+.5)/23),paint.clip(.085,.91)]
 parts.append((v,norm,vn,tr,joint))
def lock(keys,s=1,aim=(0,0,1),shade=.0,m1=10,n=10,ink=10,joint=2):
 t=np.linspace(0,1,n)
 curve=CubicSpline(np.linspace(0,1,len(keys)),keys,bc_type="natural")
 pts=curve(t)
 pts[:,0]*=s
 d=curve(t,1)[:,:3];d[:,0]*=s
 d=unit(d);l=unit(np.cross(aim,d));out=np.cross(d,l)
 a=np.arange(m1)*tau/m1
 w=np.maximum(.008,pts[:,3,None])*np.cos(a)
 h=np.maximum(.008,pts[:,4,None])*np.sin(a)
 v=pts[:,None,:3]+w[:,:,None]*l[:,None]+h[:,:,None]*out[:,None]
 tint=.425-.214*np.sin(a)+.11*np.cos(2.2*t[:,None]*np.pi+.4)+shade-.09*np.sin(a*3+1.23*t[:,None])**4
 rings(v,tint if ink==10 else .268-.105*np.sin(a)+.082*np.cos(2*t[:,None]*np.pi),ink,joint)
# Centre and sides of the beard. Overlap the cheek at both temples.
lock([(-.10,17.33,3.54,.27,.11),(-.035,16.98,3.89,.57,.265),(.085,16.28,3.98,.61,.306),(.069,15.65,3.83,.394,.217),(-.15,15.05,3.47,.012,.014)],shade=.008)
for s in [-1,1]:
 lock([(.45,17.60,3.52,.27,.224),(.75,17.08,3.79,.537,.387),(.95,16.55,3.76,.575,.34),(.92,15.94,3.55,.411,.27),(.63,15.4+.117*s,3.39,.018,.014)],s,shade=.047)
 lock([(1.12,17.88,3.33,.16,.13),(1.54,17.49,3.57,.54,.32),(1.85,16.97,3.44,.598,.391),(1.73,16.33,3.32,.428,.30),(1.36,15.85+.069*s,3.21,.016,.018)],s,(s*.42,0,1))
 lock([(2.83,18.79,1.94,.17,.15),(2.81,18.18,2.52,.436,.267),(2.63,17.63,2.99,.54,.348),(2.48,17.04,3.09,.425,.292),(2.11,16.41,3.06,.018,.013)],s,(s*.69,0,1),.048)
 lock([(2.97,20.36,1.147,.074,.11),(3.10,19.14,1.33,.352,.247),(3.18,18.28,1.61,.393,.287),(3.072,17.57,2.09,.30,.243),(2.80,17.12,2.21,.012,.013)],s,(s,0,.5),.03)
 # Long sweep of the moustache ending in a flick towards the ear
 lock([(.006,18.18,3.409,.163,.128),(.404,18.073,3.794,.357,.351),(1.046,17.938,3.865,.421,.38),(1.681,17.899,3.77,.385,.31),(2.093,18.035,3.54,.244,.193),(2.378,18.30+.088*s,3.252,.013,.012)],s,(s*.28,0,1),-.052,12,15)
 # Plain blue-grey wristbands in the colour of the belt
 d=unit(np.array([-.058*s,1,-.545]))
 l=unit(np.cross([0,0,1],d));front=np.cross(d,l)
 c=np.array([4.82*s,9.23,.67])
 ar=np.arange(16)*tau/16
 pr=np.array([[-.38,.661,.76],[-.377,.893,.38],[-.315,.936,.13],[-.242,.94,.18],[-.206,.925,.48],[-.162,.947,.205],[.197,1.004,.243],[.225,.987,.42],[.273,1.009,.12],[.352,1.009,.165],[.397,.962,.29],[.4,.75,.70]])
 v=c+pr[:,None,0,None]*d+pr[:,None,1,None]*(np.cos(ar)[:,None]*l+np.sin(ar)[:,None]*front)
 rings(v,pr[:,2,None],1,5 if s>0 else 8)
 # Short curled fingers with separate knuckles and a thumb lying against them.
 for i in range(4):
  radius=[.214,.243,.252,.248][i]
  z=.82+i*.407
  y0=7.24+i*.184
  x0=4.964-.118*i
  path=[(x0-.12,y0+.342,z,.144,.139),(x0,y0,z,radius*1.11,radius*1.07),
        (x0-.225,y0-.50,z+.092,radius*1.04,radius),(x0-.689,y0-.677,z+.112,radius*.98,radius*.9),
        (x0-1.024,y0-.504,z+.019,radius*.806,radius*.78),(x0-1.098,y0-.306,z-.048,.065,.076)]
  lock(path,s,(0,0,1),.01,8,10,15,6 if s>0 else 9)
 lock([(4.33,8.36,1.868,.18,.142),(4.18,8.08,2.095,.346,.285),(3.923,7.833,2.243,.293,.276),(3.89,7.542,2.293,.205,.226),(3.953,7.439,2.272,.07,.092)],s,(0,0,1),0,8,9,15,6 if s>0 else 9)
 # One continuous vamp over the boot, a broad sole and a shallow crease at the instep.
 a=np.arange(20)*tau/20
 rz=.49 if s>0 else 1.16
 def boot(rows,ink):
  foot=[]
  for y1,width,length,off,tint in rows:
   cr=np.sign(np.cos(a))*np.abs(np.cos(a))**.81
   fr=-np.sign(np.sin(a))*np.abs(np.sin(a))**.81
   z=rz+off+length*fr
   x=1.899+.056*(z-rz+.98)+cr*width*(.96+.047*fr)
   y=y1+.26*np.maximum(0,fr)**4*smooth(2.46,1.82,y1)
   foot.append(np.c_[s*x,y,z][::s])
  rings(np.array(foot),np.array(rows)[:,4,None],ink,12 if s>0 else 15)
 boot([(0,1.777,3.019,.303,.63),(.092,1.898,3.166,.344,.362),(.347,1.909,3.207,.363,.156),(.47,1.865,3.183,.36,.25),(.514,1.807,3.135,.35,.36)],4)
 boot([(.387,1.798,3.129,.35,.581),(.507,1.851,3.164,.357,.45),(.72,1.958,3.233,.36,.27),(1.2,1.992,3.192,.36,.175),(1.59,1.946,3.048,.312,.149),(1.88,1.829,2.773,.216,.12),(2.085,1.683,2.245,-.12,.169),(2.16,1.576,1.95,-.364,.363),(2.286,1.549,1.762,-.608,.216),(2.565,1.547,1.573,-.915,.26),(2.948,1.584,1.568,-.978,.48),(3.48,1.56,1.521,-1.017,.65),(3.805,1.346,1.387,-1.017,.62)],3)
hat['POSITION']=add(H,limit=True);hat['NORMAL']=add(HN)
used,inv=np.unique(T.ravel(),return_inverse=True)
new=[R[used]];tn=[nn[used]];tc=[uv[used]];tt=[inv.reshape(-1,3)]
jj=[J[used]];ww=[W[used]]
for v,n,tex,tri,joint in parts:
 tt.append(tri+sum(map(len,new)))
 new.append(v);tn.append(n);tc.append(tex)
 jj.append(np.tile([joint,0,0,0],(len(v),1)))
 ww.append(np.tile([1,0,0,0],(len(v),1)))
Q=np.concatenate(new);NN=np.concatenate(tn);UV=np.concatenate(tc);F2=np.concatenate(tt)
a_,b_,c_=Q.astype('f')[F2].transpose(1,0,2)
F2=F2[np.linalg.norm(np.cross(b_-a_,c_-a_),axis=1)>1.e-10]
print('points',len(Q),'tri',len(F2)+len(g.get(m['primitives'][1]['indices']))//3,'height',Q.max(0),H[:,1].max())
assert len(Q)<65536 and F2.max()<len(Q)
p['indices']=g.add(F2.reshape(-1,1).astype('uint16'),'SCALAR',34963)
for k,v in zip(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'],[Q,NN,UV,np.concatenate(jj),np.concatenate(ww)]):
 acc=b[k]
 assert np.isfinite(v).all()
 b[k]=g.add(v.astype(g.get(acc).dtype),j['accessors'][acc]['type'],34962,k=='POSITION')
g.save(output)

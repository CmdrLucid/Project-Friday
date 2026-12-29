"""Rebuild Dwarf_Woman from the castle_folk/Dwarf_Woman.glb of dev 102c3a05.
Usage: dwarf_woman_mix03.py INPUT.glb OUTPUT.glb
Requires NumPy and SciPy. Island indices refer to this precise source mesh.
"""
from hashlib import sha256
import sys
from math import pi, tau
from scipy.interpolate import CubicSpline, CloughTocher2DInterpolator
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from face_shapes import Glb, islands, smooth


if len(sys.argv) != 3:
    raise SystemExit(__doc__)
orig, output = map(Path, sys.argv[1:])
if orig.resolve() == output.resolve():
    raise SystemExit("Choose a separate output file.")
if sha256(orig.read_bytes()).hexdigest() != "1de9ab4e413df4dea9373d72dea7522dd91eebc42a5fb06fd4078db5deb4019e":
    raise SystemExit("Expected Dwarf_Woman.glb from dev 102c3a05.")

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
hat=m['primitives'][1]['attributes']
H=g.get(hat['POSITION']).astype(float)
def sel(*a):return np.isin(tag,a)

assert len(gr)==82 and len(gr[71])==3102
drop=[9,10,11,14,27,34,52,53,54,66,72,73,37,42,58,26,29,36,44,56,60,35,43]
rim=gr[15][(P[gr[15],1]>15.4)&(P[gr[15],1]<15.45)]
T=F[~np.isin(tag[F[:,0]],drop)&~np.any(F==gr[15][-1],axis=1)].astype(int)
skin=sel(71)
brows=sel(12,70)
lips=sel(28,51)
eyes=sel(16,17,18,19,20,22,23,24,25,30,31,32,33,47,48,49,50,55,57,59,62,63,64,65,67,68)
ears=sel(6,8,75,76)
hair=sel(45)
head=skin|eyes|ears|brows|lips|hair
body=sel(15)
belt=sel(38,40,41)
sleeve=sel(13,69)
def headmap(q):
 x,y,z=q.T
 return np.c_[x*.834,19.29+(y-19.07)*.914+.451*smooth(21.3,26.89,y),.806*z-.036]
def shape(q,cap=False):
 if cap:return headmap(q)
 x,y,z=q.T;u=abs(x);s=np.sign(x)
 X=x.copy();Y=y.copy();Z=z.copy()
 front=smooth(1.3,3.04,z)
 def G(x0,y0,dx,dy):
  return np.exp(-((u-x0)/dx)**2-((y-y0)/dy)**2)
 jaw=smooth(18.86,15.92,y)
 X*=1.-skin*(.091*jaw+.045*G(2.46,16.9,1.34,.66))
 Y+=skin*(.223*G(0,15.37,.99,.47)-.147*G(1.86,16.23,1.19,.67))*front
 Z+=skin*front*(.074*G(2.07,18.22,1.1,.62)-.123*G(.21,15.87,.77,.52)+.088*G(1.27,16.12,.8,1))
 Z+=skin*front*(.423*G(0,18.99,.366,.878)+.354*G(.016,18.04,.483,.553)+.11*G(.397,18.03,.236,.239))
 Y-=skin*front*.096*G(.1,18.29,.43,.58)
 # Keep lashes and the sliding eyelids attached to the reshaped eye.
 qeye=eyes+skin*front*smooth(.28,.65,u)*smooth(2.73,2.1,u)*smooth(1.,.51,abs(y-19.07))
 Y+=qeye*(-.134*(y-19.07)+.076*(u-1.42))
 X+=qeye*.052*(u-1.39)*s
 Z+=eyes*.035
 X+=lips*x*.163
 Y+=lips*(.089-.155*(y-16.88)-.121*u*u+.035*x)
 Z+=lips*(.059-.096*u**2)
 Y+=brows*(-.195+.033*u-.035*x)
 # Hair at the nape falls in clumps past the ears.
 X+=hair*.044*x*smooth(19.2,15.92,y)
 Y-=hair*(.63+.301*np.sin(3.21*x+.39*z)+.27*np.cos(z*2.7))*smooth(19.5,15.91,y)
 Z-=hair*(.18+.31*smooth(19.3,15.85,y))*smooth(0,-2.5,z)
 # Tuck the crown and hair under the back of the cap.
 tuck=(hair|skin)*smooth(18.65,20.45,y)*smooth(.3,-2.,z)
 Z-=.13*z*tuck
 X-=.085*x*tuck
 d=np.maximum(u-3.35,0)
 X-=ears*s*d*.199
 Z-=ears*d*.237
 Y-=ears*d*.184
 Y+=ears*.031
 X*=1.-body*(.046*G(0,10.43,8,3.)+.067*smooth(7.7,6.,y))
 X-=s*sleeve*.19*smooth(12.05,14.7,y)
 Y+=sleeve*.075
 X*=1-.031*belt
 Z*=1-.031*belt
 # Open the neckline, let the cloth meet the skin on the same edge.

 # Leave clearance below the tunic for the raised leg.
 inset=sel(21,61)*smooth(4.79,6.98,y)
 X-=.167*x*inset
 Z-=.235*(z+.43)*inset
 X*=1.-.157*sel(39)
 Z-=.17*(z+.43)*sel(39)
 angle=np.arctan2(x,z+.26)
 dip=np.maximum(0,np.cos(angle))**4
 Y-=body*.91*dip*smooth(12.5,15.42,y)
 Z+=body*.22*smooth(0,2,z)*smooth(8.35,6.35,y)
 Z+=body*dip*.344*smooth(13.45,15.42,y)
 X-=body*.13*x*smooth(14.86,15.42,y)
 return np.where(head[:,None],headmap(np.c_[X,Y,Z]),np.c_[X,Y,Z])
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



x,y,z=P.T
u=abs(x)
def avg(v):
 out=np.zeros_like(v)
 count=np.zeros(len(v))
 for k in range(3):
  np.add.at(out,T[:,k],v[T[:,k-1]]+v[T[:,(k+1)%3]])
  np.add.at(count,T[:,k],2)
 return out/np.maximum(count[:,None],1)
front=smooth(1.4,3.01,z)
nose=smooth(1.08,.46,u)*smooth(17.39,17.92,y)*smooth(20.,19.46,y)
strength=skin*front*(.64*smooth(18.53,16.3,y)+.235*nose+.176*smooth(1.,2.,u))
for _ in range(6):R+=(avg(R)-R)*strength[:,None]
n=normals(R,T)
for _ in range(3):n=unit(n+.76*avg(n))
q=skin*front*(.47+.48*smooth(18.55,17.42,y))+.37*body
nn=unit(nn+(n-nn)*q[:,None])
f=front*skin
shade=.182+.13*np.exp(-((u-1.5)/.83)**2-((y-19.52)/.56)**2)+.18*smooth(20.3,21.5,y)+.12*smooth(16.43,15.5,y)
shade+=.15*np.exp(-((u-.247)/.116)**2-((y-17.87)/.103)**2)
uv[:,1]+=(shade-uv[:,1])*f
uv[lips,1]=np.clip(uv[lips,1],.21,.768)
uv[body,1]=uv[body,1]*(1-smooth(12.22,13.54,y[body]))+.215*smooth(12.22,13.54,y[body])
uv[sel(38,41),0]=5.5/27
uv[brows,1]=.78
uv[hair,1]=.175+uv[hair,1]*.642
# Fit brows to forehead.
q=skin&(R[:,2]>1.31)
surf=CloughTocher2DInterpolator(R[q,:2],R[q,2])
for k in (12,70):
 ids=gr[k]
 a=R[ids]
 x1=abs(a[:,0])
 y1=a[:,1]
 z1=surf(a[:,:2])
 depth=a[:,2]-z1
 grid1=np.linspace(x1.min(),x1.max(),13)
 centers=[]
 for u1 in grid1:
  vals=depth[abs(x1-u1)<.135]
  centers.append(.5*(np.max(vals)+np.min(vals)))
 offset=np.interp(x1,grid1,centers)
 a[:,2]=z1+.043*smooth(2.29,1.98,x1)+1.04*(depth-offset)
 R[ids]=a
nn[brows]=unit((.25*nn+.75*normals(R,T))[brows])
print('bounds',H.max(0),R[skin].min(0),R[skin].max(0),len(T))

# Let the hem follow the hips as well as the stride, without changing either clip.
ids=np.where(body&(y<8.51))[0]
influence=.41+.213*smooth(1.0,3.8,u[ids])
weights=np.zeros((len(ids),len(names)))
for k in range(4):np.add.at(weights,(np.arange(len(ids)),J[ids,k]),W[ids,k]*influence)
weights[:,0]+=1-influence
order=np.argsort(-weights,axis=1)[:,:4]
val=np.take_along_axis(weights,order,axis=1)
J[ids]=order
W[ids]=val/val.sum(1)[:,None]
parts=[]
def rings(path,sh,ink=13,joint=2,ends=True):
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
 vn=np.c_[np.full(len(v),(ink+.5)/27),paint.clip(.085,.91)]
 parts.append((v,norm,vn,tr,joint))
def lock(keys,s=1,aim=(0,0,1),shade=.0,m1=9,n=10,ink=13,joint=2):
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
 tint=.47-.211*np.sin(a)+.078*np.cos(a*2.7+1.97*t[:,None])+shade
 tint-=.224*np.exp(-((t[:,None]-.41-.088*np.cos(a*3))/.132)**2)
 rings(v,tint,ink,joint)

# A curved fringe under the red hem. Draw it away from both eyes.
lock([(-.73,22.54,2.57,.35,.19),(-.49,21.88,3.027,.69,.309),(-.23,21.31,3.215,.678,.338),(.274,20.72,3.251,.474,.268),(.68,20.084,3.066,.014,.017)])
lock([(-.48,22.38,2.55,.406,.23),(-.774,21.69,2.98,.60,.347),(-1.22,21.06,3.022,.506,.267),(-1.753,20.604,2.832,.281,.194),(-2.163,20.136,2.705,.016,.018)],aim=(-.31,0,1),shade=.038)
lock([(-1.22,22.16,2.30,.3,.242),(-1.819,21.5,2.51,.578,.379),(-2.26,20.945,2.424,.456,.265),(-2.37,20.076,2.313,.237,.18),(-2.265,19.65,2.299,.022,.021)],aim=(-.56,0,1))
lock([(.013,22.4,2.62,.407,.195),(.598,21.89,2.936,.611,.312),(1.255,21.28,3.011,.623,.356),(1.56,20.674,2.983,.364,.24),(1.882,20.309,2.898,.01,.013)],aim=(.29,0,1),shade=.014)
lock([(.92,22.15,2.59,.32,.187),(1.691,21.51,2.726,.595,.309),(2.05,20.99,2.674,.49,.296),(2.466,20.309,2.275,.396,.247),(2.58,19.484,2.304,.019,.02)],aim=(.61,0,1),shade=-.031)
for s in [-1,1]:
 lock([(2.63,21.847,1.185,.48,.2),(2.775,20.714,1.907,.521,.31),(2.963,19.19,1.723,.555,.33),(2.745,17.815,1.826,.318,.221),(2.803,16.908+.24*s,1.745,.022,.02)],s,(s*.891,0,.667),-.012,10,12)
 lock([(2.875,20.419,.48,.322,.182),(3.34,18.899,.511,.547,.28),(3.48,17.215,.778,.517,.273),(3.27,16.03,.718,.441,.285),(2.982,15.131-.12*s,.92,.012,.02)],s,(s,0,.28),.018,10,12)
 # Blue grey wristbands, leather belt and soft green boots.
 d=unit(np.array([-.058*s,1,-.545]))
 l=unit(np.cross([0,0,1],d));front=np.cross(d,l)
 c=np.array([4.82*s,9.23,.67])
 ar=np.arange(16)*tau/16
 pr=np.array([[-.38,.661,.76],[-.377,.893,.38],[-.315,.936,.13],[-.242,.94,.18],[-.206,.925,.48],[-.162,.947,.205],[.197,1.004,.243],[.225,.987,.42],[.273,1.009,.12],[.352,1.009,.165],[.397,.962,.29],[.4,.75,.70]])
 v=c+pr[:,None,0,None]*d+pr[:,None,1,None]*.914*(np.cos(ar)[:,None]*l+np.sin(ar)[:,None]*front)
 rings(v*[.976,.975,.98],pr[:,2,None],6,5 if s>0 else 8)
 # One continuous vamp over the boot, a broad sole and a shallow crease at the instep.
 a=np.arange(16)*tau/16
 rz=.49 if s>0 else 1.16
 def boot(rows,ink):
  foot=[]
  for y1,width,length,off,tint in rows:
   cr=np.sign(np.cos(a))*np.abs(np.cos(a))**.81
   fr=-np.sign(np.sin(a))*np.abs(np.sin(a))**.81
   z=rz+off+length*fr
   x=1.899+.056*(z-rz+.98)+cr*width*(.96+.047*fr)
   y=y1+.26*np.maximum(0,fr)**4*smooth(2.46,1.82,y1)
   foot.append(np.c_[s*x*.97,y*.976,z*.976][::s])
  rings(np.array(foot),np.array(rows)[:,4,None],ink,12 if s>0 else 15)
 boot([(0,1.777,3.019,.303,.63),(.092,1.898,3.166,.344,.362),(.347,1.909,3.207,.363,.156),(.47,1.865,3.183,.36,.25),(.514,1.807,3.135,.35,.36)],0)
 boot([(.387,1.798,3.129,.35,.581),(.507,1.851,3.164,.357,.45),(.72,1.958,3.233,.36,.27),(1.2,1.992,3.192,.36,.175),(1.59,1.946,3.048,.312,.149),(1.88,1.829,2.773,.216,.12),(2.085,1.683,2.245,-.12,.169),(2.16,1.576,1.95,-.364,.363),(2.286,1.549,1.762,-.608,.216),(2.565,1.547,1.573,-.915,.26),(2.948,1.584,1.568,-.978,.48),(3.48,1.56,1.521,-1.017,.65),(3.805,1.346,1.387,-1.017,.62)],8)

# A single swept layer at the nape, the ends fall together under the wool.
t,a=np.meshgrid(np.linspace(0,1,11),np.linspace(-1.43,1.43,51),indexing='ij')
phase=7.6*a+1.6*t+.48*np.cos(5*a+2*t)+.21*np.sin(3*t-.6)
A=a+.078*t*np.sin(3*a)-.078*t**2
groove=(.5+.5*np.cos(phase))**.45
r=2.74+.618*smooth(0,.357,t)+.243*np.sin(t*np.pi)+.237*groove-.33*smooth(.774,1,t)
r-=.47*smooth(1.08,1.43,abs(a))
r-=.32*smooth(0,.24,1-t)
r-=.218*(1-smooth(0,.16,t))
X=r*np.sin(A)
Y=20.37-(5.06+.57*groove+.46*np.cos(2.1*a)+.17*np.sin(4*a))*t
Z=-r*np.cos(A)-.118
outer=np.stack([X,Y,Z],2)
# Roll the tips inward, close the shell and shade the grooves.
inner=outer[::-1]*[.825,1,.825]
inner[:,:,1]+=.205
v=np.concatenate([outer,inner],0).reshape(-1,3)
nsteps,cols=outer.shape[:2]
ids=np.arange(len(v)).reshape(nsteps*2,cols)
tr=[]
for i in range(len(ids)):
 u1,u2=ids[i-1,:-1],ids[i,:-1]
 tr.extend([np.c_[u1,u1+1,u2],np.c_[u1+1,u2+1,u2]])
tr=np.concatenate(tr)
n=normals(v,tr)
if n[5*cols+25,2]>0:tr=tr[:,::-1];n=-n
shade=.62-.342*groove-.194*np.exp(-((t-.38-.056*np.sin(3*a))/.105)**2)
parts.append((v,n,np.c_[np.full(len(v),13.5/27),np.r_[shade.ravel(),np.full(t.size,.62)]],tr,2))
# Grow the skin from the shared outline inside the tunic to the jaw.
neck=R[rim]
a=np.arctan2(neck[:,0]/1.72,(neck[:,2]+.26)/1.84)
ringset=[]
for t,r,h in [(0,1.,0),(.143,.97,.18),(.44,.94,.33),(.76,.985,.41),(1,1.04,.48)]:
 c=np.c_[1.32*r*np.sin(a),np.full(len(a),16.914),1.238*r*np.cos(a)-.036]
 q=neck*(1-t)**2+c*(1-(1-t)**2)
 q[:,1]=(1-t)*neck[:,1]+t*c[:,1]
 ringset.append(q)
rings(np.array(ringset),np.array([.406,.268,.227,.28,.412])[:,None],19,1,False)
# A narrow bound edge in a deeper shade of the same cloth.
v=neck.copy()
v[:,1]+=.011
v[:,0]*=1.006
v[:,2]+=.014*np.cos(a)
border=v[:,None]+.064*(np.array([0,1,0])[None,None,:]*np.cos(np.arange(6)[None,:,None]*tau/6)+np.c_[np.sin(a),np.zeros(len(a)),np.cos(a)][:,None]*np.sin(np.arange(6)[None,:,None]*tau/6))
rings(np.r_[border,border[:1]],.43,4,1,False)
hat['POSITION']=add(H,limit=True);hat['NORMAL']=add(HN)
used,inv=np.unique(T.ravel(),return_inverse=True)
new=[R[used]];tn=[nn[used]];tc=[uv[used]];tt=[inv.reshape(-1,3)]
jj=[J[used]];ww=[W[used]]
for index,(v,n,tex,tri,joint) in enumerate(parts):
 tt.append(tri+sum(map(len,new)))
 new.append(v);tn.append(n);tc.append(tex)
 jj.append(np.tile([joint,0,0,0],(len(v),1)))
 ww.append(np.tile([1,0,0,0],(len(v),1)))
 if index==len(parts)-2:
  w=np.repeat([0,.034,.195,.45,.82],len(rim))
  jj[-1]=np.tile([1,2,0,0],(len(w),1))
  ww[-1]=np.c_[1-w,w,np.zeros((len(w),2))]
Q=np.concatenate(new);NN=np.concatenate(tn);UV=np.concatenate(tc);F2=np.concatenate(tt)
a_,b_,c_=Q.astype('f')[F2].transpose(1,0,2)
F2=F2[np.linalg.norm(np.cross(b_-a_,c_-a_),axis=1)>1.e-10]
# Collapse short low-curvature edges only inside uniform palette and rig regions.
def reduce_mesh(v,n,tex,joints,wt,faces):
 faces=faces.copy()
 skinning=np.zeros((len(v),len(names)))
 for k in range(4):np.add.at(skinning,(np.arange(len(v)),joints[:,k]),wt[:,k])
 for run in range(8):
  pending=(len(faces)-25200)//2
  if pending<1: break
  e,c=np.unique(np.sort(faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1),axis=0,return_counts=True)
  boundary=np.unique(e[c!=2])
  i,h=e[~np.isin(e,boundary).any(1)].T
  gap=v[i]-v[h];h2=np.sum(gap**2,1)
  skinerr=np.linalg.norm(skinning[i]-skinning[h],axis=1)
  dn=(1.-(n[i]*n[h]).sum(1)).clip(0,2)
  score=h2*(.035+dn)+.095*(tex[i,1]-tex[h,1])**2+.2*skinerr**2
  delicate=(v[i,1]>16.64)&(v[i,1]<20.62)&(v[i,2]>1.91)&(abs(v[i,0])<2.1)
  valid=(~delicate)&(score<.0089)&(dn<.28)&(abs(tex[i,0]-tex[h,0])<.0001)&(skinerr<.112)
  order=np.where(valid)[0]
  order=order[np.argsort(score[order])]
  nbr=[set() for _ in range(len(v))]
  around=[[] for _ in range(len(v))]
  for a,b0 in e:
   nbr[a].add(b0);nbr[b0].add(a)
  for t1,f in enumerate(faces):
   for j1 in f:around[j1].append(t1)
  replace=np.arange(len(v))
  locked=np.zeros(len(v),bool)
  count=0
  for k in order:
   a,b0=i[k],h[k]
   if locked[a] or locked[b0] or len(nbr[a]&nbr[b0])!=2:continue
   if len(nbr[a])<4 or len(nbr[b0])<4:continue
   aroundpair=list(set(around[a])^set(around[b0]))
   if len(aroundpair)<4:continue
   tri=faces[aroundpair]
   old=v[tri]
   new=old.copy()
   new[(tri==a)|(tri==b0)]=(v[a]+v[b0])*.5
   def cross(t):return np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
   o=cross(old);q=cross(new)
   if np.any((o*q).sum(1)<.27*(o*o).sum(1)):continue
   locked[list(nbr[a]|nbr[b0])]=True
   replace[b0]=a;count+=1
   v[a]=(v[a]+v[b0])*.5;n[a]=unit(n[a]+n[b0])
   tex[a]=.5*(tex[a]+tex[b0])
   skinning[a]=.5*(skinning[a]+skinning[b0])
   if count>=pending:break
  if not count:break
  faces=replace[faces]
  faces=faces[(np.diff(np.sort(faces,axis=1),axis=1)>0).all(1)]
 keep,inv=np.unique(faces.ravel(),return_inverse=True)
 weight=skinning[keep]
 ordj=np.argsort(-weight,axis=1)[:,:4]
 val=np.take_along_axis(weight,ordj,axis=1)
 return v[keep],n[keep],tex[keep],ordj,val/val.sum(1)[:,None],inv.reshape(-1,3)
Q,NN,UV,j2,w2,F2=reduce_mesh(Q,NN,UV,np.concatenate(jj),np.concatenate(ww),F2)
jj=[j2];ww=[w2]
print('points',len(Q),'tri',len(F2)+len(g.get(m['primitives'][1]['indices']))//3,'height',Q.max(0),H[:,1].max())
assert len(Q)<65536 and F2.max()<len(Q)
p['indices']=g.add(F2.reshape(-1,1).astype('uint16'),'SCALAR',34963)
for k,v in zip(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'],[Q,NN,UV,np.concatenate(jj),np.concatenate(ww)]):
 acc=b[k]
 assert np.isfinite(v).all()
 b[k]=g.add(v.astype(g.get(acc).dtype),j['accessors'][acc]['type'],34962,k=='POSITION')
g.save(output)

"""Rebuild Priest from the priest/Priest.glb of dev 102c3a05.
Usage: priest_mix03.py INPUT.glb OUTPUT.glb
Requires NumPy and SciPy. Island indices refer to this precise source mesh.
"""
from hashlib import sha256
from math import sin, cos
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
if sha256(orig.read_bytes()).hexdigest() != "3c1dff7937fba24962ec43b8bd96288e5ca29bbc463644f3793d5f6dd95c399f":
    raise SystemExit("Expected Priest.glb from dev 102c3a05.")

def add(x,k='VEC3',target=34962,limit=False):
 return g.add(np.array(x,'f'),k,target,limit)
def unit(v):
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)

g=Glb(orig);j=g.j
m=j['meshes'][1];p=m['primitives'][0];b=p['attributes']
P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float)
F=g.get(p['indices']).reshape(-1,3)
gr=list(islands(P,F))
uv=g.get(b['TEXCOORD_0']).astype(float)
assert len(gr)==141 and len(gr[77])==470
skin=77;tip=23.9
fur=[i for i,q in enumerate(gr) if uv[q,0].mean().round(3) in (.371,.403)]
assert len(fur)==48
drop=fur+[16,21,22,23,24,25,117,118,119,120,121,126,27,28,39,40,44,45,55,56,57,58,62,80,82,88,90,93,94,95,101,104,115,116,43,46,53,59,60,61,65,85,89]
tag=np.zeros(len(P),int)
for i,a in enumerate(gr):tag[a]=i
T=F[~np.isin(tag[F[:,0]],drop)].astype(int)
# Split all incident triangles on a marked edge, including the boundary of the refined region.
attrs=[b]+p.get('targets',[])
data={(i,k):g.get(v).astype(float) for i,a in enumerate(attrs) for k,v in a.items()}
for level in range(7):
 xyz=data[0,'POSITION']
 tri=T[tag[T[:,0]]==skin]
 edges=np.unique(np.sort(np.concatenate([tri[:,[i,i-1]] for i in range(3)]),axis=1),axis=0)
 a,c=xyz[edges].transpose(1,0,2)
 x,y,z=((a+c)*.5).T
 dist=np.linalg.norm(a-c,axis=1)
 r=((x/.77)**2+((y-tip)/1.36)**2)**.5
 pairs=edges[(dist>np.minimum(.154+.09*r**2,np.where((abs(x)<3.6)&(abs(y-25.3)<2.6),.42,1.3)))&(z>5.5)]
 if not len(pairs):break
 a,c=pairs.T
 lookup={tuple(e):k+len(tag) for k,e in enumerate(pairs)}

 tag=np.r_[tag,tag[a]]
 for k,v in data.items():data[k]=np.concatenate([v,.5*(v[a]+v[c])])
 nxt=[]
 for t in T:
  if tag[t[0]]!=skin:nxt.append(t);continue
  def mid(i,j):return lookup.get((min(i,j),max(i,j)))
  u,v,w=t
  i,jj,k=mid(u,v),mid(v,w),mid(w,u)
  if i and jj and k:nxt.extend([(u,i,k),(v,jj,i),(w,k,jj),(i,jj,k)])
  elif i or jj or k:
   while not i or k:
    u,v,w=v,w,u
    i,jj,k=jj,k,i
   nxt.append((u,i,w))
   if jj:nxt.extend([(i,v,jj),(i,jj,w)])
   else:nxt.append((i,v,w))
  else:nxt.append(t)
 T=np.asarray(nxt)
P=data[0,'POSITION']
N=unit(data[0,'NORMAL'])

uv=data[0,'TEXCOORD_0']
def sel(*ids):return np.isin(tag,ids)
beard=sel(13,31,35,48,66,74,75,79,81,84,100,108,112,129)
head=sel(0,1,3,7,47,54,67,77,83,133,137,139,140)|beard
brows=sel(67,83)
ears=sel(0,1,3,7,133,137,139,140)
body=sel(70,71)
hat=j['meshes'][0]['primitives'][0]['attributes']
H=g.get(hat['POSITION']).astype(float)
def fit(q,cap=False):
 x,y,z=q.T
 X=x*.715
 Y=32.+(y-31.72951)*.768
 Z=.90+(z-3.42)*.738
 if cap:
  Y+=.136*np.maximum(0,y-29.)
  X*=1+.068*smooth(29,35,y)
  Z-=.30*smooth(29,38,y)
  return np.c_[X,Y,Z]
 a=abs(x)
 front=smooth(2.4,6.6,z)
 def G(mx,my,h,v):return np.exp(-((a-mx)/h)**2-((y-my)/v)**2)
 cheek=G(2.84,24.5,1.42,.97)
 Z+=front*(.153*cheek-.143*G(2.,25.66,1.09,.49)+.084*G(1.7,26.86,1.6,.6))
 X+=x*front*.033*cheek
 X-=.06*ears*x
 Y-=brows*(.23+.40*(y-27.12)+.048*x)
 Z-=brows*.255
 Y-=beard*(.18+.75*smooth(23.7,18.75,y))
 X*=1-beard*.067*smooth(23,19,y)
 Z-=beard*.18*smooth(22.7,19.,y)
 X1=x*(.918-.086*smooth(1.2,12.,y))
 Y1=y+1.50*smooth(3.,16.,y)
 Z1=z*(.908-.047*smooth(0.,15.,y))
 # Keep the hands on the book and pull the elbows in.
 Z1+=.22*smooth(3.1,5.25,z)*smooth(8.,12.,y)
 X1+=body*x*.026*np.sin(9*np.arctan2(x,z+.6)+.7)*smooth(17,2,y)
 shoes=sel(32,33,34,109,110,111,11,12,91,92)
 Z1+=shoes*(.92+.40*(x>0))*smooth(6.5,2.1,y)
 Y1+=body*(.52+1.23*smooth(-.9,3.8,z)+.10*np.sin(1.6*x))*smooth(6.4,1.48,y)
 Y1-=sel(6,134)*.88*smooth(16.,21.,y)
 Z1+=body*(.16+.05*np.cos(1.7*x))*smooth(2.,4.,z)*smooth(8.,3.,y)
 Z1+=body*.21*smooth(16,21,y)
 X1*=1-.14*body*smooth(19,22.7,y)
 Y1-=body*.28*smooth(20.3,23,y)
 Z+=sel(48,74,100,35,108)*.395
 Y+=sel(48,74,100,35,108)*.238
 Z+=sel(47)*.65
 Y-=sel(47)*.252
 Z+=sel(54)*.7
 Y-=sel(54)*.252
 return np.where(head[:,None],np.c_[X,Y,Z],np.c_[X1,Y1,Z1])
def deform(q,n,cap=False):
 jac=np.stack([(fit(q+e,cap)-fit(q-e,cap))/.002 for e in np.eye(3)*.001],1)
 return fit(q,cap),unit(np.linalg.solve(jac,n[:,:,None])[:,:,0])
H,HN=deform(H,g.get(hat['NORMAL']),True)
hat['POSITION']=add(H,limit=True);hat['NORMAL']=add(HN)
R,nn=deform(P,N)
x,y,z=P.T
fm=(tag==skin)&(z>5.5)
u=x;v=y-23.9
# A firm bridge under the brow and a softly rounded tip above the moustache.
bridge=1.16*smooth(-1.04,.19,v)*smooth(3.59,-.34,v)*np.exp(-(u/(.64+.12*smooth(1.4,0.,v)))**2)
nose=bridge+.46*np.exp(-(u/.75)**2-((v+.04)/.64)**2)+.32*np.exp(-((abs(u)-.76)/.36)**2-((v+.16)/.32)**2)
R[fm,2]+=nose[fm]*.738
uv[fm,1]=.175+.18*np.exp(-((abs(x[fm])-1.9)/1.07)**2-((y[fm]-25.9)/.71)**2)
uv[fm,1]+=.22*np.exp(-((abs(u[fm])-.52)/.13)**2-((v[fm]+.36)/.109)**2)
uv[brows,1]=np.clip(uv[brows,1],.25,.78)
def normals(V,T):
 a,b_,c=V[T].transpose(1,0,2)
 tn=unit(np.cross(b_-a,c-a))
 out=np.zeros_like(V)
 for i in range(3):
  v1=unit(V[T[:,(i+1)%3]]-V[T[:,i]])
  v2=unit(V[T[:,(i+2)%3]]-V[T[:,i]])
  np.add.at(out,T[:,i],tn*np.arccos(np.clip((v1*v2).sum(1),-1,1))[:,None])
 return unit(out)

a=normals(R,T[tag[T[:,0]]==skin])
q=(1-.31*np.exp(-((y-23.6)/.58)**2-(x/1.26)**2))*fm*smooth(4.2,2.9,abs(u))*smooth(22.2,23.14,y)*smooth(28.6,27.1,y)
nn=unit(nn+(a-nn)*q[:,None])
print('base',len(T),'body',R[head].min(0),R[head].max(0),'hat',H.max(0))
from scipy.interpolate import CloughTocher2DInterpolator
# Surface patches in the original palette
parts=[]
def grid(V,ink,light=.38,front=None,flip=False,wrap=False):
 n,m=V.shape[:2];v=V.reshape(-1,3)
 f=np.arange(n*m).reshape(n,m)[:-1,:-1].ravel()
 tri=np.r_[np.c_[f,f+m,f+m+1],np.c_[f,f+m+1,f+1]]
 if flip:tri=tri[:,::-1]
 N=normals(v,tri)
 if wrap:
  N=N.reshape(n,m,3)
  N[0]=N[-1]=unit(N[0]+N[-1]);N=N.reshape(-1,3)
 if front is not None and (N@np.array(front)).mean()<0:tri=tri[:,::-1];N=-N
 tex=np.c_[np.full(len(v),(ink+.5)/31),np.broadcast_to(light,(n,m)).ravel().clip(.089,.91)]
 assert np.isfinite(v).all() and np.min(np.linalg.norm(N,axis=1))>.5
 parts.append((v,N,tex,tri))
surface=CloughTocher2DInterpolator(R[fm,:2],R[fm,2])
for sgn in [-1,1]:
 def edge(t):
  curve=np.maximum(0,1-t*t)
  line=26.994+.052*t-.049*t*t+.029*sgn
  return line-.307*curve**.91,line+.471*curve**.755
 def eye(t,w,depth=.0):
  lo,hi=edge(t)
  X=sgn*(1.434+.895*t)
  Y=lo+(hi-lo)*w
  Z=surface(X,Y)+.047+.137*(1-t*t)*4*w*(1-w)+depth
  return np.stack([X,Y,Z],2)
 t,w=np.meshgrid(np.linspace(-.998,.998,25),np.linspace(0,1,7),indexing='ij')
 grid(eye(t,w),28,.19+.45*w**4,(0,0,1))
 def ellipse(cx,cy,rx,ry,ink,off,tint):
  a,r=np.meshgrid(np.linspace(0,2*np.pi,27),np.linspace(.002,1,6),indexing='ij')
  t=cx+rx*r*np.cos(a)
  lo,hi=edge(t)
  w=(27.05+sgn*.029+cy+ry*r*np.sin(a)-lo)/(hi-lo)
  w=np.clip(w,.019,.981)
  grid(eye(t,w,off),ink,tint(a,r) if callable(tint) else tint,(0,0,1),wrap=True)
 ellipse(-.11,0.,.384,.406,29,.019,.39)
 ellipse(-.11,.006,.341,.364,30,.028,lambda a,r:.48+.346*r*np.sin(a))
 ellipse(-.11,.044,.175,.273,15,.041,.65)
 ellipse(-.11-.12*sgn,.206,.067,.067,16,.061,.092)
 for upper in [True,False]:
  t,w=np.meshgrid(np.linspace(-.993,1.02 if upper else .994,26),np.linspace(0,1,4),indexing='ij')
  t=t.clip(-.994,.998)
  lo,hi=edge(t)
  c=eye(t,t*0+int(upper),.048)
  radius=np.maximum(.012,1-t*t)**.52
  c[:,:,1]+=(1 if upper else -1)*(w-.25)*radius*(.161 if upper else .061)
  c[:,:,2]+=.027*np.sin(np.pi*w)
  grid(c,29 if upper else 19,.45,(0,0,1))
# Plush collar, rolling over the shoulders and dipping in front
t,d=np.meshgrid(np.linspace(0,2*np.pi,129),np.linspace(0,2*np.pi,15),indexing='ij')
scallop=.55*np.cos(19*t+.48*np.sin(5*t)+.21*np.sin(d))+.29*np.cos(32*t+.8*np.sin(3*t))+.16*np.sin(13*t)
drop=np.maximum(0,np.cos(t))
r=1.525+.118*scallop
X=(4.108+r*np.cos(d))*np.sin(t)
Z=.44+(3.533+r*np.cos(d))*np.cos(t)
Y=22.794-1.755*drop**3-.40*np.sin(t)**2+(.985+.105*scallop)*np.sin(d)-.375*np.cos(d)
grid(np.stack([X,Y,Z],2),12,.423-.202*np.sin(d)-.123*scallop,wrap=True)
# Stole with a velvet border, laid flat down the robe
def ribbon_path(y):
 return np.interp(y,[1.95,2.56,3.2,4.54,7.8,12.4,16.3,19.2,21.5],[5.06,5.08,5.08,4.71,3.70,3.07,2.97,3.43,3.77])
def ribbon(x,w,y0,y1,shade,depth,thick,loops,steps):
 t,y=np.meshgrid(np.linspace(0,2*np.pi,loops),np.linspace(y0,y1,steps),indexing='ij')
 X=x-.47*smooth(11.9,1.4,y)+w*np.sin(t)
 Z=ribbon_path(y)+depth+thick*np.cos(t)-.069*X*X+.023*np.cos(X*3+.4*y)
 grid(np.stack([X,y,Z],2),shade,.32-.17*np.cos(t),wrap=True)
ribbon(0,1.15,2.96,21.62,9,.01,.129,21,24)
ribbon(0,1.162,2.88,3.15,10,.041,.157,21,3)
for xx in np.linspace(-.97,.97,9):ribbon(xx,.089,2.07+.079*np.cos(xx*8),2.96,10,.014,.078,8,4)
for s in [-1,1]:ribbon(s*1.04,.048,3.08,21.5,10,.115,.037,7,23)
# A single continuous surface from each cuff to four curled fingers.
for side in [-1,1]:
 edgeX=2.785 if side<0 else 2.533
 cy=14.88-.216*side
 face=6.063-.018*side
 verts=[];faces=[];shade=[]
 def point(x,y,z,tint=.24):
  verts.append((side*(edgeX+x),cy+y,z))
  shade.append(tint)
  return len(verts)-1
 def tube(a,b):
  for i,h in enumerate(a):
   f=a[i-1]
   if len(b)==1:faces.append((f,h,b[0]))
   else:
    if len(a)==1:raise ValueError()
    faces.extend([(f,h,b[i]),(f,b[i],b[i-1])])
 def end(a,v,reverse=False):
  tube(a[::-1] if reverse else a,[v])
 def perimeter(k):return [k[1,i] for i in range(13)]+[k[0,12]]+[k[-1,i] for i in range(12,-1,-1)]+[k[0,0]]
 def fingerbase(k,i):return [k[1,i+j] for j in range(4)]+[k[0,i+3]]+[k[-1,i+j] for j in range(3,-1,-1)]+[k[0,i]]
 prev=None
 cut=np.array([-1.094,-.59,-.017,.587,1.15])
 for zc,xc,yc,rx,ry,rounding in [
 (3.53,3.47-edgeX,.18+.14*side,.59,.65,.82),
 (4.15,3.34-edgeX,.13+.13*side,.636,.76,.76),
 (4.64,.52,.082,.55,.872,.73),
 (5.14,.42,.021,.452,.951,.60),
 (5.52,.38,0, .426,.99,.47),
 (5.812,.349,0,.395,1,.27)]:
  k={}
  for i in range(13):
   h=np.interp(i,np.arange(5)*3,cut)
   v=(2*i/12-1)
   for w in (-1,0,1):
    if not w and i not in (0,12) and not (zc>5.8 and i%3==0):continue
    indent=(.046 if i%3==0 and 0<i<12 else 0)*smooth(5.,5.8,zc)
    x=xc+w*(rx*(1-rounding*(.68*v**4+.13*v**2))-indent)-.069*v*v
    y=yc+ry*h*(1-.094*rounding*abs(w)*v*v)
    z=zc-.128*v*v+.065*w*(1-smooth(4.5,5.75,zc))+.028*v
    k[w,i]=point(x,y,z,.253-.102*w-.026*v+.16*(not w)+indent*2)
  loop=perimeter(k)
  if prev is None:end(loop,point(xc,yc,zc-.18),True)
  else:tube(prev,loop)
  prev=loop
 for digit in range(4):
  prev=fingerbase(k,digit*3)
  l=[.89,1.34,1.55,1.365][digit]+.05*side
  lift=[-.107,.028,.147,.31][digit]+side*.093
  rad=[.248,.286,.301,.277][digit]
  mid=(cut[digit+1]+cut[digit])*.5
  dz=[-.094,-.018,.0,-.061][digit]
  # Profiles describe knuckle, first fold, middle joint and finger pad.
  for x0,z0,ang,w,h,f in [
   (.321,5.995+dz,.163,.348,rad*.946,.036),
   (.254,6.213+dz*.54,.539,.316,rad*.969,.112),
   (.125,6.327+dz*.22,1.13,.291,rad*.989,.197),
   (-.083,6.363,1.53,.276,rad*.952,.286),
   (-.342*l,6.383,1.647,.255,rad*.906,.49),
   (-.449*l,6.361,1.684,.275,rad*.946,.58),
   (-.663*l,6.303,1.710,.232,rad*.829,.767),
   (-.752*l,6.277,1.666,.222,rad*.825,.85),
   (-l+.142,6.218,1.72,.195,rad*.747,.927),
   (-l+.061,6.196,1.76,.150,rad*.546,.983)]:
   ring=[]
   for r in range(10):
    phi=2*np.pi*(r-1.5)/10
    a1=cos(phi);a2=sin(phi)
    q=w*np.sign(a1)*abs(a1)**.79
    x=x0+q*cos(ang)
    z=z0+q*sin(ang)+face-6.06
    y=mid+f*lift+np.sign(a2)*abs(a2)**.86*h+.032*sin(f*np.pi)
    ring.append(point(x,y,z,.255-.095*a1+.132*a2*a2+.060*(f<.23)))
   tube(prev,ring);prev=ring
  end(prev,point(-l,mid+lift,6.173+face-6.06,.285))
 # The thumb is tucked behind the cover, its base inside the palm
 prev=None
 for x,y,z,rx,ry in [(.57,.30,4.62,.24,.31),(.28,.413,4.572,.379,.45),(-.08,.56,4.434,.372,.393),(-.53,.715,4.443,.325,.31),(-.93,.84,4.469,.28,.272),(-1.16,.85,4.515,.187,.178)]:
  ring=[point(x,y+ry*sin(t),z+rx*cos(t),.32) for t in np.arange(10)*np.pi/5]
  if prev is None:end(ring,point(.68,.3,4.62),True)
  else:tube(prev,ring)
  prev=ring
 end(prev,point(-1.235,.843,4.516))
 V=np.array(verts);tr=np.array(faces)[:,::side]
 n=normals(V,tr)
 la,lb,lc=V[tr].transpose(1,0,2)
 edges_,counts=np.unique(np.sort(np.concatenate([tr[:,[r,r-1]] for r in range(3)]),axis=1),axis=0,return_counts=True)
 assert counts.min()==counts.max()==2
 print('hand',side,len(tr),'volume',np.sum(la*np.cross(lb,lc))/6, 'min area',np.min(np.linalg.norm(np.cross(lb-la,lc-la),axis=1)))
 parts.append((V,n,np.c_[np.full(len(V),23.5/31),shade],tr))
used,inv=np.unique(T.ravel(),return_inverse=True)
new=[R[used]];tn=[nn[used]];tc=[uv[used]];tt=[inv.reshape(-1,3)]
for v,n,tex,tri in parts:
 tt.append(tri+sum(map(len,new)))
 new.append(v);tn.append(n);tc.append(tex)
Q=np.concatenate(new);NN=np.concatenate(tn);UV=np.concatenate(tc);F2=np.concatenate(tt)
a_,b_,c_=Q.astype('f')[F2].transpose(1,0,2)
F2=F2[np.linalg.norm(np.cross(b_-a_,c_-a_),axis=1)>1.e-10]
print('points',len(Q),'tri',len(F2)+len(g.get(j['meshes'][0]['primitives'][0]['indices']))//3,'height',Q.max(0),H[:,1].max())
assert len(Q)<65536 and F2.max()<len(Q)
p['indices']=g.add(F2.reshape(-1,1).astype('uint16'),'SCALAR',34963)
b['POSITION']=add(Q,limit=True);b['NORMAL']=add(NN);b['TEXCOORD_0']=add(UV,'VEC2')
g.save(output)

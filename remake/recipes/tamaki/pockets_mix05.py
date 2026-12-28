"""Rebuild Pockets from the pockets/Pockets.glb of dev 102c3a05.
Usage: pockets_mix05.py INPUT.glb OUTPUT.glb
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
if sha256(orig.read_bytes()).hexdigest() != "62a051a89eb2ffa9dbfd8ae1e692a13eb3941841addec39116f64f398f6fb08e":
    raise SystemExit("Expected Pockets.glb from dev 102c3a05.")

def add(x,k='VEC3',target=34962,limit=False):
 return g.add(np.array(x,'f'),k,target,limit)
def unit(v):
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)

g=Glb(orig);j=g.j
m=j['meshes'][0];p=m['primitives'][0];b=p['attributes']
P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float)
F=g.get(p['indices']).reshape(-1,3)
gr=list(islands(P,F));J=g.get(b['JOINTS_0']);W=g.get(b['WEIGHTS_0'])
names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
assert len(gr)==107 and len(gr[56])==6975
skin=55;tip=23.18
tag=np.zeros(len(P),int)
for i,a in enumerate(gr):tag[a]=i
T=F[~np.isin(tag[F[:,0]],[56,57,60,32,71,39,70,23,28,83,29,80])].astype(int)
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
 pairs=edges[(dist>.145+.141*r**2)&(z>3.7)]
 if not len(pairs):break
 a,c=pairs.T
 lookup={tuple(e):k+len(tag) for k,e in enumerate(pairs)}
 assert np.all(data[0,'JOINTS_0'][a]==data[0,'JOINTS_0'][c])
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
head=np.isin(data[0,'JOINTS_0'][:,0],[2,3])&~sel(54,58,59)
neck=sel(54)
mane=sel(58,59)
stache=sel(41,42,43,45,62,66,67,68)
eyeline=sel(13,14,93,94)
brow=sel(40,69)
chest=sel(47)
def shape(X):
 x,y,z=X.T
 a=abs(x)
 def G(mx,my,h,v):return np.exp(-((a-mx)/h)**2-((y-my)/v)**2)
 front=smooth(.3,3,z)
 chin=G(0,20.56,2.4,.94)
 cheek=G(2.42,23.46,1.55,1.05)
 # The face is long, with a square chin and a high cheek line.
 xx=x*(1+front*(.051*cheek-.028*G(2.95,21.82,1.,.75)+.055*chin))
 yy=y-.347*front*chin
 zz=z+front*(.28*cheek+.29*chin+.13*G(1.9,22.7,1.4,.94)-.085*G(2,25.15,1.25,.78))
 yy+=brow*(-.035-.24*(y-26.19))
 zz-=brow*.164
 yy+=stache*(.14-.21*(y-21.87)+.13*(a/2.5)**3)
 zz-=stache*.267
 xx+=stache*x*.055
 yy+=sel(30,38)*(.115-.5*(y-21.15))
 zz-=sel(30,38)*.071
 xx*=.738
 yy=31.61+(yy-31.73)*.784
 zz=(zz-.28)*.744+.22
 # Slightly slimmer sleeves, arms and waist, keeping the old sole and joint positions.
 falloff=smooth(4.,12.,y)
 X1=x*(1-falloff*(.052+.051*np.exp(-((y-12.)/4.2)**2)))
 Y1=y+1.68*smooth(4.,15.5,y)-.55*smooth(1.7,6.6,a)*smooth(15,19,y)
 Z1=z*(1-.055*falloff)
 Y1+=neck*(1.35*smooth(18.9,21.65,y))
 X1*=1-neck*.14*smooth(19.,21.65,y)
 Z1+=neck*(.56*smooth(17.,19.75,y)-.51*smooth(19.75,21.45,y))*smooth(-1.,1.,z)
 Z1+=chest*(.076*smooth(18.65,19.5,y)-(.36+.19*smooth(.25,1.12,a))*smooth(19.6,20.1,y))
 Y1+=chest*.105*smooth(19.3,20.1,y)
 # Keep his head and height. Taper the jacket toward the belt, narrow
 # the sleeves and soften the horizontal shoulder line into the neck.
 waist=np.exp(-((Y1-13.25)/3.45)**2)
 arm=sel(0,1,2,3,4,5,16,91,101,102,103,104,105,106)
 lower=sel(9,10,17,18,19,20,21,78,79,86,87,88,89,90)
 fit=.108+.028*waist+.017*smooth(3.1,6.65,a)
 fit-=.031*smooth(20.3,22.9,Y1)
 fit-=.025*arm*smooth(15.,10.,Y1)
 X1*=1-fit
 Z1*=1-(.073+.025*waist)
 # Reduce the overhang of the boots around each ankle, keeping both soles level.
 foot=smooth(9.5,4.,Y1)*lower
 X1+=foot*x*.048
 Z1+=foot*z*.023
 Y1+=.54*np.exp(-((Y1-11.65)/4.2)**2)*smooth(.6,5.8,Y1)
 Y1-=.35*smooth(2.,6.4,a)*smooth(15.7,20.8,Y1)
 Y1+=.065*smooth(17.,21.65,Y1)*smooth(3.1,1.15,a)
 # Turn the two collar tips into the neckline.
 turn=sel(46,61)*smooth(19.34,20.06,y)
 Z1-=.117*turn
 Y1-=.105*turn
 Z1+=.093*chest*smooth(19.12,19.84,y)
 # Project the tail back from its tie at the nape, preserve Tail1 and Tail2 weights.
 X1=np.where(mane,.85*x,X1)
 Y1=np.where(mane,24.63+.78*(y-22.8),Y1)
 Z1=np.where(mane,-2.87+.99*(z+4.4)-1.2*smooth(22.7,17.,y),Z1)
 return np.where(head[:,None],np.c_[xx,yy,zz],np.c_[X1,Y1,Z1])
jac=np.stack([(shape(P+e)-shape(P-e))/.002 for e in np.eye(3)*.001],1)
R=shape(P)
nn=unit(np.linalg.solve(jac,N[:,:,None])[:,:,0])
x,y,z=P.T
# Bridge flowing into a long angular tip, rounded wings over the moustache
u=x;v=y-23.19
fm=(tag==skin)&(z>3.32)
bridge=1.40*smooth(-.75,.06,v)*smooth(3.26,-.16,v)*np.exp(-(u/(.60+.132*smooth(1.55,0,v)))**2)
nose=bridge+.43*np.exp(-(u/.69)**2-((v+.046)/.56)**2)+.405*np.exp(-((abs(u)-.69)/.307)**2-((v+.16)/.325)**2)
nose-=.079*np.exp(-((abs(u)-.53)/.151)**2-((v+.35)/.109)**2)
R[fm,2]+=nose[fm]*.744
uv[fm,1]=uv[fm,1]*(1-.93*np.exp(-(u[fm]/1.21)**4-(v[fm]/2.34)**4))+.219*np.exp(-(u[fm]/1.21)**4-(v[fm]/2.34)**4)
uv[fm,1]-=.124*np.exp(-((abs(u[fm])-.53)/.16)**2-((v[fm]+.35)/.1)**2)
uv[sel(22,13,14,93,94),1]=.29
# Recalculate the local normals, including the base of both wings.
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
q=fm*smooth(1.62,1.,abs(u))*smooth(-1.1,-.66,v)*smooth(3.4,2.63,v)
nn=unit(nn+(a-nn)*q[:,None])
data[0,'POSITION']=R
data[0,'NORMAL']=nn

# The old under-eye bags, folds, and detached tip left their shadows in the atlas.
a=abs(x)
relief=(tag==skin)*smooth(2.,3.,z)*smooth(22.25,23.05,y)*smooth(24.48,24.01,y)*smooth(3.68,3.0,a)
uv[:,1]+=(.11-uv[:,1])*relief
uv[sel(30),1]=.37
uv[sel(38),1]=.50
uv[sel(54),1]=.31
uv[chest,1]=.31+.095*smooth(21.3,18.,R[chest,1])
# Match the shirt opening to the tangent of the neck.
upper=chest*smooth(20.3,21.64,R[:,1])
nn=unit(nn+upper[:,None]*(unit(np.c_[R[:,0]*.43,R[:,1]*0,np.ones(len(R))])-nn))
# Keep a little volume under the hair band.
tie=sel(59)
R[tie,0]*=1.09
R[tie,2]+=.08
# Softer folds along the old boot cuffs.
boot=sel(9,10,78,79)
uv[boot,0]=uv[gr[18][1],0]
uv[boot,1]=.42
from scipy.ndimage import gaussian_filter1d,map_coordinates
H=R[gr[56]].reshape(225,31,3)
H=gaussian_filter1d(H,1.98,axis=0,mode='nearest')
# Swept, separated sections, pulled back into the existing ponytail.
knots=[0,19,30,42,52,61,72,81,91,105,117,127,137,145,155,167,179,191,204,224]
i=np.linspace(0,len(knots)-1,5*(len(knots)-1)+1)
line=np.interp(i,np.arange(len(knots)),knots)
j0=np.array([0,1,2.4,4,5.8,7.6,10,12,14,16,18,19.5,21,22.5,24,25.5,27,28.5,30])
s,t=np.meshgrid(line,j0,indexing='ij')
h=np.broadcast_to((np.sin(np.pi*i)**2)**.465,(len(t[0]),len(i))).T
top=np.exp(-((s-107.)/30.)**4)
side=np.exp(-((abs(s-112)-36.)/23)**4)
bend=(-8.0*top+1.4*np.sin(.09*s))*np.sin(t*np.pi/30)
axis=s+bend*np.sin(np.pi*s/224)
V=np.stack([map_coordinates(H[:,:,k],[axis,t],order=1) for k in range(3)],2)
dir=unit((V-[0,26.87,.135])*[1,1.15,1])
gather=smooth(30,21,t)
spread=.6+.48*h
bump=(.064+.202*h+.048*np.cos(s*.26))*(.49+.51*top)*smooth(0,4,t)*gather
V+=dir*bump[:,:,None]
V[:,:,0]-=top*.63*np.exp(-((t-5)/5.5)**2)
V[:,:,1]+=top*((.195+.27*h)*np.exp(-((t-7)/6)**2)-.48*np.exp(-((s-105)/5.2)**2-(t/2.5)**2))
V[:,:,2]+=(.14+.27*h)*np.exp(-(t/4.)**2)*top
V[:,:,1]-=.242*(1-h)*side*np.exp(-(t/3.3)**2)
# Sink the edge into the scalp but sweep the leading lock sideways.
V[:,:,2]-=smooth(3.35,0,t)*smooth(2.,3.2,V[:,:,2])*.231
V[:,:,0]*=1-.028*smooth(2.6,0,t)
V[:,:,1]-=.14*smooth(2.0,0,t)*top
V[:,:2]=gaussian_filter1d(V[:,:2],1.08,axis=0,mode="nearest")
V[:,:,1]+=smooth(28,31.4,V[:,:,1])*(32.-V[:,:,1].max())
V[:,:,2]-=.34*smooth(22.,30.,t)
# Cool ribbon of highlights along the curve of each lock.
hairlight=(.14+.38*h+.37*np.exp(-((t-8.5-.85*np.sin(s*.42))/1.32)**2)*(.54+.46*h))*gather+.15
def join_grid(V,tex):
 n,k=V.shape[:2];v=V.reshape(-1,3)
 cells=np.arange(n*k).reshape(n,k)[:-1,:-1].ravel()
 tri=np.r_[np.c_[cells,cells+k,cells+k+1],np.c_[cells,cells+k+1,cells+1]]
 normal=normals(v,tri)
 if (normal*(v-[0,27,0])).sum()<0:tri=tri[:,::-1];normal=-normal
 normal=normal.reshape(n,k,3)
 normal[0]=normal[-1]=unit(normal[0]+normal[-1])
 normal[:,-1]=unit(normal[:,-2])
 normal=normal.reshape(-1,3)
 return tri,v,normal,tex.reshape(-1,2)
tri,hp,hn,ht=join_grid(V,np.stack([np.full_like(s,.51923),np.clip(hairlight,.09,.91)],2))
# Round the few coincident points in the tie into a single fan.
tri[tri%len(j0)==len(j0)-1]=len(j0)-1
tri=tri[(np.diff(np.sort(tri,axis=1),axis=1)!=0).all(1)]
T=np.r_[T,tri+len(R)]
for k,v in {'POSITION':hp,'NORMAL':hn,'TEXCOORD_0':ht,'JOINTS_0':np.tile([2,0,0,0],(len(hp),1)),'WEIGHTS_0':np.tile([1,0,0,0],(len(hp),1))}.items():
 data[0,k]=np.r_[data[0,k],v]
used,inv=np.unique(T.ravel(),return_inverse=True)
p['indices']=g.add(inv.reshape(-1,1).astype('uint16'),'SCALAR',34963)
for (i,k),v in data.items():
 acc=b[k]
 assert np.isfinite(v).all()
 b[k]=g.add(v[used].astype(g.get(acc).dtype),j['accessors'][acc]['type'],34962,k=='POSITION')
# Hand-painted blue black with one broken ribbon of reflected light.
f=np.clip(hairlight,0.,1.)
shade=np.stack([.080+.124*f**2,.063+.121*f**2,.085+.151*f**2],2)
spark=np.exp(-((t-8.15-.95*np.sin(.29*s))/1.66)**2)*(.3+.70*h**3)*(.64+.36*np.cos(.236*s)**2)
shade+=spark[:,:,None]*[.48,.46,.54]
col=np.r_[np.ones((len(R),3)),shade.reshape(-1,3)]
b['COLOR_0']=add(col[used],'VEC3')
tex=data[0,'TEXCOORD_0']
tex[len(R):]=[.67307692,.19]
b['TEXCOORD_0']=add(tex[used],'VEC2')
print(len(T),len(used),hp.min(0),hp.max(0))

# Reindex the fitted hair before replacing the ponytail.
g.save(output)
g=Glb(output);j=g.j
m=j['meshes'][0];p=m['primitives'][0];b=p['attributes']
P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float)
F=g.get(p['indices']).reshape(-1,3)
gr=list(islands(P,F));J=g.get(b['JOINTS_0']);W=g.get(b['WEIGHTS_0'])
names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
from scipy.interpolate import CubicSpline as CS
assert len(gr[51])==1766 and len(gr[52])==164 and names[4:6]==['Tail1','Tail2']
removed=np.r_[gr[51],gr[52]]
keep=~np.isin(F,removed)
assert (keep.all(1)==keep.any(1)).all()
used,inv=np.unique(F[keep.all(1)].ravel(),return_inverse=True)
faces=[inv.reshape(-1,3)]
buf={k:[g.get(v)[used]] for k,v in b.items()}
def tube(q,w,h,color,tex,n=10,swing=None,orient=None,pleat=0):
 t=np.linspace(0,1,len(q))
 D=unit(np.gradient(q,axis=0))
 if orient is None:orient=np.array([1.,0.,0.])
 B=unit(np.cross(D,orient))
 A=unit(np.cross(B,D))
 a=np.arange(n)*np.pi*2/n
 d=1+pleat*np.cos(5*a[None,:]+t[:,None]*2.1)
 delta=(A[:,None,:]*w[:,None,None]*np.cos(a)[None,:,None]+B[:,None,:]*h[:,None,None]*np.sin(a)[None,:,None])*d[:,:,None]
 v=q[:,None,:]+delta
 ca=np.roll(v,-1,axis=1)-np.roll(v,1,axis=1)
 N=unit(np.cross(ca,np.gradient(v,axis=0)))
 if (N*delta).sum()<0:N*=-1
 M=np.arange(len(t)*n).reshape(-1,n)
 i=M[:-1].ravel();j=np.roll(M,-1,axis=1)[:-1].ravel()
 tri=np.r_[np.c_[i,j,j+n],np.c_[i,j+n,i+n]]
 # Each end closes into one point. Use a single fan, with no zero-area faces.
 v[0]=q[0];v[-1]=q[-1];N[0]=-D[0];N[-1]=D[-1]
 tri[tri<n]=0;tri[tri>=(len(t)-1)*n]=(len(t)-1)*n
 tri=tri[(np.diff(np.sort(tri,axis=1),axis=1)>0).all(1)]
 ids,flat=np.unique(tri.ravel(),return_inverse=True)
 faces.append(flat.reshape(-1,3)+sum(map(len,buf['POSITION'])))
 joint=np.tile([2,4,5,0],(len(t),1))
 wt=np.zeros((len(t),4));wt[:,0]=1
 if swing is not None:
  f=smooth(.15,.55,swing);r=smooth(.44,.94,swing)*.92
  wt[:,:3]=np.c_[1-f,f*(1-r),f*r]
 shade=np.broadcast_to(color,(len(t),3))[:,None,:]*(1+.072*np.sin(3*a[None,:,None]+t[:,None,None]*2))
 for k,val in [('POSITION',v.reshape(-1,3)),('NORMAL',N.reshape(-1,3)),('COLOR_0',shade.reshape(-1,3).clip(0,1)),('TEXCOORD_0',np.tile(tex,(len(t)*n,1))),('JOINTS_0',np.repeat(joint,n,0)),('WEIGHTS_0',np.repeat(wt,n,0))]:
  buf[k].append(val[ids])
def spline(q,t):
 return CS(np.linspace(0,1,len(q)),q,bc_type='natural')(t)
def flow(t):
 return spline([[0,24.76,-2.36],[0,24.62,-3.62],[.025,24.20,-4.75],[.043,23.32,-5.56],[.066,22.26,-5.90],[.12,21.13,-5.98],[.21,20.13,-6.12],[.36,19.24,-6.46]],t)
def basewidth(t):
 return spline([.63,.69,.965,1.14,1.22,1.16,.85,.58],t)
dark=np.array([.094,.082,.11])
uv=[.67307692,.19]
# Underlayer leaves room for the separate tips.
t=np.linspace(0,.945,22)
r=basewidth(t)*(1-.83*smooth(.785,.965,t))
tube(flow(t),r,r*.75,dark,uv,16,t,pleat=.04)
# Overlapping locks spiral gently from under the ribbon.
for i,(phi,end,gain,bend) in enumerate([(0,.96,1.02,.16),(.78,1.03,1.17,.08),(1.54,1.,1.16,-.16),(2.28,.906,1.,-.16),(3.1,.974,1.11,-.07),(3.97,.896,.83,.03),(4.86,.94,.87,-.08),(5.63,.90,.92,.16)]):
 t=np.linspace(.075,end,19)
 a=phi+.46*t+.16*np.sin(t*5+phi)
 D=unit(np.gradient(flow(t),axis=0));A=np.array([1.,0.,0.]);B=unit(np.cross(D,A))
 d=np.cos(a)[:,None]*A+.8*np.sin(a)[:,None]*B
 offset=basewidth(t)*(.68+.12*np.sin(t*3.2))*smooth(.055,.32,t)
 q=flow(t)+offset[:,None]*d
 q[:,0]+=bend*smooth(.63,.98,t)
 q[:,2]-=smooth(.72,.99,t)*(.12+.23*np.cos(phi))
 r=(.225+.382*smooth(.11,.45,t))*(1-.67*smooth(end-.238,end,t))
 light=np.exp(-((t-.358-.023*np.cos(phi))/.109)**2)
 hair=gain*(np.array([.127,.106,.145])+light[:,None]*[.073,.076,.098])
 tube(q,r,r*.62,hair,uv,9,t,orient=np.cross(D,d))
# Cream cloth tied close to the nape, wider fold and narrow overlapping fold.
for lo,hi,radius in [(.062,.202,.873),(.125,.184,.917)]:
 t=np.linspace(lo,hi,9)
 q=flow(t)
 q[:,0]+=.058*np.linspace(-1,1,len(t))
 r=radius*(.89+.108*np.sin(np.linspace(0,np.pi,len(t)))**.6)
 tube(q,r,.97*r,[.99,.981,.956],[.557692,.53],18)
for k,chunks in buf.items():
 prev=g.get(b[k])
 v=np.concatenate(chunks).astype(prev.dtype)
 assert np.isfinite(v).all() and np.array_equal(v[:len(used)],prev[used])
 b[k]=g.add(v,j['accessors'][b[k]]['type'],34962,k=='POSITION')
T=np.concatenate(faces)
assert T.max()<len(v)<65536
p['indices']=g.add(T.reshape(-1,1).astype('uint16'),'SCALAR',34963)
assert np.allclose(g.get(b['WEIGHTS_0']).sum(1),1)
print(len(F),'to',len(T),'tris',len(used),'unchanged vertices',len(v)-len(used),'new')
print('tail',g.get(b['POSITION'])[len(used):].min(0),g.get(b['POSITION'])[len(used):].max(0))
g.save(output)

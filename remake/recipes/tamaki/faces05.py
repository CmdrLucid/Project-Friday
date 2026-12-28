"""Rebuild the approved faces from dev 002a3c0d. Requires NumPy.
Usage: faces05.py INPUT_NEAR OUTPUT_DIRECTORY
The input is a copy of remake/models/game/near from that revision.
The output contains the two finished GLBs and must be separate.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from face_shapes import Glb, islands, smooth

if len(sys.argv) != 3:
    raise SystemExit(__doc__)
base, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
paths={'Lara':base/'castle_folk/Lara.glb','Nigel':base/'nigel_study/charm01/Nigel.glb'}

def add(x,k='VEC3',target=34962,limit=False):
 return g.add(np.array(x,'f'),k,target,limit)
def unit(v):
 return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)
def local(P):
 x,y,z=P.T
 u=x+.34+.055*(y-24.7)+.062*(z-4.55)
 return u,y-.077*u,z-.055*u
def place(u,y,z):
 Y=y+.077*u
 Z=z+.055*u
 X=u-.34-.055*(Y-24.7)-.062*(Z-4.55)
 return np.column_stack([X,Y,Z])
def coords(P):
 if lara:return P
 return np.stack(local((P-[0,21.71,.785])/[.895,.856,.882]+[0,21.6,.8]),1)
for name,d in paths.items():
 lara=name=='Lara'
 g=Glb(d);j=g.j
 m=j['meshes'][0 if lara else 16];p=m['primitives'][0 if lara else 4];b=p['attributes']
 P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float)
 F=g.get(p['indices']).reshape(-1,3)
 gr=list(islands(P,F))
 skin=37 if lara else 7
 face=gr[skin]
 tip=26.53 if lara else 23.79
 assert len(face)==(639 if lara else 1515)
 tag=np.zeros(len(P),int)
 for i,a in enumerate(gr):tag[a]=i
 T=F[~np.isin(tag[F[:,0]],[34,38,40] if lara else [9])].astype(int)
 # Split all incident triangles on a marked edge, including the boundary of the refined region.
 attrs=[b]+p.get('targets',[])
 data={(i,k):g.get(v).astype(float) for i,a in enumerate(attrs) for k,v in a.items()}
 for level in range(7):
  xyz=coords(data[0,'POSITION'])
  tri=T[tag[T[:,0]]==skin]
  edges=np.unique(np.sort(np.concatenate([tri[:,[i,i-1]] for i in range(3)]),axis=1),axis=0)
  a,c=xyz[edges].transpose(1,0,2)
  x,y,z=((a+c)*.5).T
  dist=np.linalg.norm(a-c,axis=1)
  r=((x/.47)**2+((y-tip-.06)/.7)**2)**.5
  scale=np.where(lara & (abs(x)<1.9)&(abs(y-tip+.10)<1.65),.34,1.3)
  goal=np.minimum(scale,.078+.102*r**2)
  pairs=edges[(dist>goal)&(z>(1.86 if lara else 3.8))]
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
 C=data[0,'COLOR_0']
 print(name,'triangle change',len(T)-len(F))
 def world(q):
  if lara:return q
  return (place(*q.T)-[0,21.6,.8])*[.895,.856,.882]+[0,21.71,.785]
 def select(*ids):return np.isin(tag,ids)
 x,y,z=coords(P).T
 eye=select(16,17,18,19,20,22,24,28,30,31,32,42,43,44,45,49,50,52,53,54,55,56)
 lips=select(26,27,33)
 brow=select(29,46)
 onskin=tag==skin
 def lara_form(q):
  x,y,z=q.T;a=abs(x)
  def G(mx,my,h,v):return np.exp(-((a-mx)/h)**2-((y-my)/v)**2)
  mask=(onskin|eye|lips|brow)*smooth(.75,1.9,z)
  cheek=G(1.38,26.58,.85,.64)
  eyearea=G(1.18,27.56,.94,.46)
  lower=G(1.32,25.72,.74,.57)
  chin=G(0,24.95,.86,.51)
  X=x+mask*x*(.042*cheek-.036*lower+.03*chin)
  Y=y+mask*(.064*chin+.033*cheek)
  Z=z+mask*(.144*cheek-.104*eyearea+.068*G(1.1,28.19,.85,.33)+.102*chin+.055*G(.7,25.95,.7,.42))
  # Relax the outer corners. Move both lid layers with the eyes.
  X-=eye*np.sign(x)*(.039+.04*(a-1.1))
  Y+=eye*(-.175*(a-1.12)-.065*(y-27.5)-.02)
  Z+=eye*(-.009+.012*a)
  Z+=select(19,52)*.008+select(22,49)*.046+select(24,50)*.053
  Z+=select(28,45)*.059
  Y+=brow*(-.249-.067*(a-1.2))
  Z-=brow*(.143+.095*smooth(.6,1.9,a))
  Y+=lips*(.038-.32*(y-25.66)-.067*(a/.85)**2)
  X-=lips*x*.045
  Z+=lips*(-.047+.079*(a/.85)**2)
  return np.stack([X,Y,Z],1)
 if lara:
  jac=np.stack([(lara_form(P+e)-lara_form(P-e))/.002 for e in .001*np.eye(3)],1)
  P=lara_form(P)
  N=unit(np.linalg.solve(jac,N[:,:,None])[:,:,0])
  # A deeper blue under the lid and a small glint.
  iris=select(18,19,52,53)
  C[iris]*=(1-.50*smooth(27.29,27.83,y[iris]))[:,None]*[.74,.94,1.]
  C[brow]*=[.59,.66,.72]
  C[select(27)]*=[.82,.73,.68]
  C[onskin]*=1-np.exp(-((abs(x[onskin])-1.36)/.72)**2-((y[onskin]-26.52)/.46)**2)[:,None]*[0,.076,.084]
 # A single surface for forehead, root, dorsum, tip, wings and the plane over the lip.
 def patch(x,y):
  s=.988 if lara else 1.
  u=x/s;v=(y-tip)/s
  a=abs(u)
  central=1-smooth(.22,.625,a)
  fade=smooth(-.52,-.22,v)*smooth(1.61,.91,v)
  w=central*fade
  if lara:base=2.949+.033*v-.034*v*v-.39*x*x
  else:base=4.743-.092*v-.014*v*v-.456*x*x+.026*x
  section=np.exp(-(u/(.237+.085*smooth(.0,1.35,v)))**2)
  dorsum=(.389-.222*v)*smooth(-.41,.056,v)*smooth(1.55,.79,v)
  tipshape=.138*np.exp(-(u/.236)**2-((v+.044)/.228)**2)
  wing=.104*np.exp(-((a-.238)/.134)**2-((v+.094)/.146)**2)
  flank=.043*np.exp(-(u/.407)**2-((v-.13)/.59)**2)
  nostril=np.exp(-((a-.17)/.081)**2-((v+.187)/.054)**2)
  return w,base+s*(dorsum*section+tipshape+wing+flank-.012*nostril),nostril
 q=coords(P)
 x,y,z=q.T
 w,H,shadow=patch(x,y)
 w*=onskin*(z>(1.9 if lara else 3.75))
 h=.001
 A=world(np.stack([x+h,y,patch(x+h,y)[1]],1))-world(np.stack([x-h,y,patch(x-h,y)[1]],1))
 B=world(np.stack([x,y+h,patch(x,y+h)[1]],1))-world(np.stack([x,y-h,patch(x,y-h)[1]],1))
 target=unit(np.cross(A,B))
 q[:,2]+=w*(H-z)
 U=w>0
 C[U]*=1-(shadow[U]*w[U])[:,None]*[.24,.34,.36]
 P[U]=world(q)[U]
 N[U]=unit(N[U]+w[U,None]*(target[U]-N[U]))
 data[0,'POSITION']=P
 data[0,'NORMAL']=N
 # Remove the old nose parts entirely. Keep every other vertex attribute and the morph deltas.
 used,inv=np.unique(T.ravel(),return_inverse=True)
 p['indices']=g.add(inv.reshape(-1,1).astype('uint16'),'SCALAR',34963)
 for (i,k),v in data.items():
  acc=attrs[i][k]
  dtype=g.get(acc).dtype
  assert np.isfinite(v).all()
  attrs[i][k]=g.add(v[used].astype(dtype),j['accessors'][acc]['type'],34962,k=='POSITION')
 if lara:
  # Undo the width and depth stretch applied to Nigel's ear and tuck the roots into the hair.
  for part in m['primitives'][3:7]:
   aa=part['attributes']
   R=g.get(aa['POSITION']).astype(float)
   nn=g.get(aa['NORMAL']).astype(float)
   side=np.sign(R[:,0].mean())
   mat=np.array([1.18,1.,1.08])
   R=(R-[side*3.11,27.,.93])/mat*.875+[side*2.66,27.07,.69]
   aa['POSITION']=add(R,limit=True)
   aa['NORMAL']=add(unit(nn*mat))
  # The atlas has the occlusion of the old separate nose painted down the midline.
  uv=data[0,'TEXCOORD_0']
  area=onskin*(q[:,2]>2.5)*smooth(.53,.32,abs(q[:,0]))*smooth(25.50,25.89,q[:,1])*smooth(27.5,27.05,q[:,1])
  ambient=.783+.012*np.exp(-((q[:,1]-26.28)/.18)**2)
  uv[:,1]-=area*np.maximum(0,uv[:,1]-ambient)
  b['TEXCOORD_0']=add(uv[used],'VEC2')
  assert np.max(g.get(b['TEXCOORD_0'])[area[used]>.999,1])<.797
  # Keep the front strands on top of the ear root, tuck the long layers and hoop behind the helix.
  for ik in [1,2]:
   aa=m['primitives'][ik]['attributes']
   R=g.get(aa['POSITION']).astype(float)
   nn=g.get(aa['NORMAL']).astype(float)
   if ik==1:
    groups=islands(R,g.get(m['primitives'][ik]['indices']))
    assert len(groups[27])==160
    front=np.isin(np.arange(len(R)),np.r_[groups[3],groups[24]])
    fringe=np.isin(np.arange(len(R)),np.r_[groups[0],groups[27]])
   else:front=fringe=np.zeros(len(R),bool)
   def drape(v):
    x,y,z=v.T
    a=abs(x)
    w=smooth(25.2,26.75,y)*smooth(30.25,28.55,y)
    tuck=np.logaddexp(0.,(a+.49*z-2.99)*8)/8
    fold=w*(~(front|fringe))*smooth(1.95,2.95,a)*tuck
    X=x-np.sign(x)*(.65*fold+.16*w*front)
    Z=z-.39*fold+.35*w*fringe+.08*w*front
    return np.stack([X,y,Z],1)
   jac=np.stack([(drape(R+e)-drape(R-e))/.002 for e in .001*np.eye(3)],1)
   aa['POSITION']=add(drape(R),limit=True)
   aa['NORMAL']=add(unit(np.linalg.solve(jac,nn[:,:,None])[:,:,0]))
 dst=out/(name+'.glb')
 g.save(dst)
 a,b2=Glb(d),Glb(dst)
 assert a.j['nodes']==b2.j['nodes']
 assert len(a.j['animations'])==len(b2.j['animations'])
 for c,c2 in zip(a.j['animations'],b2.j['animations'],strict=True):
  assert c['channels']==c2['channels']
  for s,t in zip(c['samplers'],c2['samplers'],strict=True):
   for k in ('input','output'):assert np.array_equal(a.get(s[k]),b2.get(t[k]))
 for m1,m2 in zip(a.j['meshes'],b2.j['meshes'],strict=True):
  assert m1.get('extras')==m2.get('extras')
  for part in m2['primitives']:
   att=part['attributes']
   n=len(b2.get(att['POSITION']))
   assert b2.get(part['indices']).max()<n
   assert np.allclose(b2.get(att['WEIGHTS_0']).sum(1),1,atol=.002)
   for keys in [att]+part.get('targets',[]):
    for k in keys:
     v=b2.get(keys[k]);assert len(v)==n and np.isfinite(v).all()
 print('Verified', dst)

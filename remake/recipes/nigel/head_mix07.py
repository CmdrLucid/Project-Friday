# Nigel mix07 (user 2026-12-28): softer cheeks, a little stronger chin, narrower top of the head, ears a fifth shorter, locks on the back of the head.  From nigel_mix06/Nigel.glb.
from pathlib import Path
import sys
src=Path('../nigel_zeichnung03/art.py').read_text()
exec(src.split('g=Glb(source)')[0]); exec(src[src.index('def add('):src.index('def head(')])
source=Path('../nigel_mix06/Nigel.glb'); g=Glb(source); m=g.j['meshes'][16]
CH=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
to=lambda P:np.array(local((P-[0,21.71,.785])/[.895,.856,.882]+[0,21.6,.8]))
back=lambda x,y,z:(place(x,y,z)-[0,21.6,.8])*[.895,.856,.882]+[0,21.71,.785]
EAR=[(4,6),(4,10),(11,0),(11,3)]
def shape(P):
 A=P.copy()
 for role,ids in groups:
  if role=='skip':continue
  x,y,z=to(P[ids]);X,Y,Z=x.copy(),y.copy(),z.copy();a=abs(x);s=np.sign(x)
  if role=='face':
   side=smooth(.7,2.3,a)*smooth(4.75,3.3,z)*smooth(-1.6,.6,z)
   X+=s*CH*.27*side*np.exp(-((y-23.25)/.86)**2)          # the hollow below the cheekbone is filled
   Z+=CH*.12*smooth(.6,1.8,a)*np.exp(-((y-23.2)/.72)**2)*smooth(1.3,3.0,z)
   X+=.075*x*smooth(23.4,22.0,y)*smooth(1.0,2.6,z)        # chin and jaw
  if role=='ear':
   R=np.array([3.24*1.0,25.15,1.6]);X=s*(R[0]+(a-R[0])*np.where(a>R[0],.80,1));k=smooth(3.1,3.9,a)
   Y=y+k*((R[1]+(y-R[1])*.88)-y);Z=z+k*((R[2]+(z-R[2])*.82)-z)
  else:X=X*(1-.070*smooth(25.7,28.3,y))
  A[ids]=back(X,Y,Z)
 return A
def trans(P,N):
 Q=shape(P);J=np.stack([(shape(P+v)-shape(P-v))/.002 for v in np.eye(3)*.001],1)
 assert np.min(np.linalg.det(J))>0
 B=unit(np.linalg.solve(J,N[:,:,None])[:,:,0]);same=np.max(abs(Q-P),axis=1)<1e-7;B[same]=N[same]
 return Q,B
for k in (4,11,19,20,21,22):
 p=m['primitives'][k];b=p['attributes'];P,N=[g.get(b[q]).astype(float) for q in ('POSITION','NORMAL')];groups=[]
 for n,ids in enumerate(islands(P,g.get(p['indices']))):groups.append(('ear' if (k,n) in EAR else 'face' if (k,n)==(4,7) else 'hair' if k>=19 else 'skip',ids))
 Q,B=trans(P,N);b['POSITION']=add(Q,limit=True);b['NORMAL']=add(B)
 for t in p.get('targets',[]):
  D=g.get(t['POSITION']) if 'POSITION' in t else np.zeros_like(P);H=g.get(t['NORMAL']) if 'NORMAL' in t else np.zeros_like(N)
  if not np.any(abs(D)+abs(H)):continue
  Q1,B1=trans(P+D,N+H)
  if 'POSITION' in t and np.any(D):t['POSITION']=add(Q1-Q,limit=True)
  if 'NORMAL' in t and np.any(H):t['NORMAL']=add(B1-B)
# ---- locks over the crown and the back of the head, laid on the cap
amber=np.array([.713,.231,.018]);sun=np.array([1.,.524,.044]);glow=np.array([1.,.966,.79]);dark=np.array([.187,.038,.007])
def color(t,light=0):
 v=np.clip(t,0,1)[:,None];c=(1-v)**2*dark+2*v*(1-v)*amber+v**2*sun;e=np.broadcast_to(light,t.shape)[:,None];return c*(1-e)+glow*e
cap=to(g.get(m['primitives'][19]['attributes']['POSITION']).astype(float)).T
rear=to(g.get(m['primitives'][20]['attributes']['POSITION']).astype(float)).T
C=np.array([0,25.9,.55]);skin=np.concatenate([cap,rear]);D=skin-C;R=np.linalg.norm(D,axis=1);U=D/R[:,None]
def ground(u):      # how far out the hair lies in this direction
 c=U@u;w=np.exp((c-1)/.006);q=(w*R).sum()/w.sum();near=R[c>.985];return max(q,np.percentile(near,80)) if len(near) else q
VP,VN,VC,VF=[],[],[],[]
def lock(az,p0,p1,wide,thick,swirl,tone,lift,shine,L=15,W=10):
 t=np.linspace(0,1,L);o=sum(len(q) for q in VP);path=[]
 for h in t:
  ph=p0+(p1-p0)*h;aa=az+swirl*np.sin(h*np.pi*.9)*(.35+.65*h);u=np.array([np.sin(ph)*np.sin(aa),np.cos(ph),np.sin(ph)*np.cos(aa)]);path.append(C+u*(ground(u)+.03+lift*h**3))
 path=np.array(path)
 for _ in range(3):path[1:-1]=(path[:-2]+2*path[1:-1]+path[2:])/4
 way=unit(np.gradient(path,axis=0));out=unit(path-C);right=unit(np.cross(way,out));out=unit(np.cross(right,way))
 w=wide*PchipInterpolator([0,.18,.5,.82,1],[.008,.66,1,.62,.012])(t);d=thick*PchipInterpolator([0,.18,.5,.82,1],[.015,.75,1,.7,.03])(t);r=np.arange(W)*2*np.pi/W;P=[];K=[]
 for i,h in enumerate(t):
  sa,ca=np.sin(r),np.cos(r);P.append(path[i]+np.outer(sa*w[i],right[i])+np.outer(ca*d[i],out[i]))
  streak=.80*np.exp(-((h-shine+.07*sa-.03*np.sin(5*sa))/.055)**6)*np.maximum(0,ca)**.8
  K.append(color(.44+.45*ca+tone+.13*np.sin(4*r+az*3)-.17*h+.10*np.sin(h*np.pi),streak))
 P=np.concatenate(P);P=back(*P.T);F=[]
 for i in range(L-1):
  for q in range(W):a=o+i*W+q;b=o+i*W+(q+1)%W;F+=[(a,b,b+W),(a,b+W,a+W)]
 VP.append(P);VC.append(np.concatenate(K));VF.extend(F)
rng=np.random.default_rng(7)
for i,az in enumerate(np.linspace(1.62,4.66,8)):lock(az+rng.uniform(-.05,.05),.80+.08*(i%2),1.98+.13*((i*3)%4)/3,1.02,.36,.20*np.sign(np.pi-az),-.06,.16,.20)      # lower row
for i,az in enumerate(np.linspace(1.45,4.83,8)):lock(az+rng.uniform(-.04,.04),.13,1.36+.16*((i*5)%3)/2,.98,.40,.26*np.sign(np.pi-az),.03+.03*(i%2),.20,.40)     # upper row, from the crown
P=np.concatenate(VP);F=np.array(VF);col=np.concatenate(VC);x,y,z=P[F].transpose(1,0,2);nn=unit(np.cross(y-x,z-x));mid=P[F].mean(1)-back(*C[:,None]);cent=P.reshape(-1,150,3).mean(1)[F[:,0]//150]
if ((P[F].mean(1)-cent)*nn).sum()<0:F=F[:,::-1];nn=-nn
N=np.zeros_like(P)
for c in F.T:np.add.at(N,c,nn)
N=unit(N);n=len(P);p=m['primitives'][21];b=p['attributes'];o=len(g.get(b['POSITION']));cat=lambda q,v:np.concatenate([g.get(b[q]),v])
J=np.zeros((n,4),np.uint8);J[:,0]=2
new={'POSITION':add(cat('POSITION',P),limit=True),'NORMAL':add(cat('NORMAL',N)),'TEXCOORD_0':add(cat('TEXCOORD_0',np.zeros((n,2))),'VEC2'),'COLOR_0':add(cat('COLOR_0',np.clip(col,0,1))),'JOINTS_0':g.add(cat('JOINTS_0',J).astype(np.uint8),'VEC4',34962),'WEIGHTS_0':add(cat('WEIGHTS_0',np.tile([1.,0,0,0],(n,1))),'VEC4')}
assert set(new)==set(b);T=[]
for t in p.get('targets',[]):T.append({q:add(np.concatenate([g.get(v),np.zeros((n,3))]),limit=q=='POSITION') for q,v in t.items()})
p['indices']=g.add(np.concatenate([g.get(p['indices']).reshape(-1),(F+o).reshape(-1)]).astype('uint16').reshape(-1,1),'SCALAR',34963);p['attributes']=new
if T:p['targets']=T
g.save('Nigel.glb');A,B=Glb(source),Glb('Nigel.glb')
assert A.j['nodes']==B.j['nodes'] and A.j['materials']==B.j['materials'] and [a['name'] for a in A.j['animations']]==[a['name'] for a in B.j['animations']]
tri=sum(B.get(p['indices']).size//3 for q in B.j['meshes'] for p in q['primitives'])
pose(B,'Nigel','Nigel_stand.glb');q=Glb('Nigel_stand.glb');y=np.concatenate([q.get(p['attributes']['POSITION'])[:,1] for u in q.j['meshes'] for p in u['primitives']]);print('height',float(y.max()-y.min()),'triangles',tri,'new',len(F))

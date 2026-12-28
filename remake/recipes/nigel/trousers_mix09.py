"""STUDY after a user's paintover (2026-12-28): Nigel's trousers of ONE piece, round toe caps, stand-up collar closer to the neck.  Face, hair, clips stay.   trousers_mix09.py  -> Nigel.glb"""
from pathlib import Path
exec(Path('../duke_mix03/duke.py').read_text().split('orig=root')[0])
from scipy.interpolate import PchipInterpolator as PC
g=Glb(Path('alt.glb'));j=g.j;names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']];mat=lambda p:j['materials'][p['material']]['name']
body=next(m for m in j['meshes'] if len(m['primitives'])>40);TR=next(p for p in body['primitives'] if mat(p)=='Slate twill')
b=TR['attributes'];OP=g.get(b['POSITION']).astype(float);OJ=g.get(b['JOINTS_0']);OW=g.get(b['WEIGHTS_0']);OT=g.get(b['TEXCOORD_0']).astype(float);OF=g.get(TR['indices']).reshape(-1,3);OC=g.get(b['COLOR_0']).astype(float)
legs=sorted(islands(OP,OF),key=lambda q:OP[q,0].mean());print('beine',[len(q) for q in legs],'uv',OT.min(0).round(2),OT.max(0).round(2),'farbe',np.median(OC,0).round(2),{names[i] for q in legs for i in np.unique(OJ[q][OW[q]>.05])})
e=np.concatenate([OF[:,[0,1]],OF[:,[1,2]]]);d3=np.linalg.norm(OP[e[:,0]]-OP[e[:,1]],axis=1);du=np.linalg.norm(OT[e[:,0]]-OT[e[:,1]],axis=1);den=float(np.median(du/np.maximum(d3,1e-6)));print('bild je einheit',round(den,4))
def slices(q):      # middle and half widths of an old leg at each height
 y0=np.linspace(6.9,11.0,8);r=[]
 for y in y0:s=q[abs(OP[q,1]-y)<.55];a,c=OP[s].min(0),OP[s].max(0);r.append(((a[0]+c[0])/2,(a[2]+c[2])/2,(c[0]-a[0])/2,(c[2]-a[2])/2))
 return y0,np.array(r)
n=40;TOP=13.25;CR=10.15;ys=np.r_[np.linspace(TOP,CR,15),np.linspace(CR,6.1,19)[1:]];P=[];T=[];W=[];uv=[];o=0
belt=dict(rx=3.72,rz=2.62,z=.02)
for side,q in ((-1,legs[0]),(1,legs[1])):
 y0,r=slices(q);cx,cz,rx,rz=[PC(y0,r[:,c]) for c in range(4)];first=len(P)
 for k,y in enumerate(ys):
  a=np.arange(n)*2*np.pi/n;c,s=np.cos(a),np.sin(a);yy=np.clip(y,6.9,11.0);X=float(cx(yy));Z=float(cz(yy));o_=np.interp(y,[6.8,12.6],[4.30,3.78]);i_=np.interp(y,[6.8,10.1],[1.06,.05]);z0=0. if side<0 else 2.0;puff=.17*np.exp(-((y-7.68)/.42)**2);tuck=1-.17*smooth(7.35,6.95,y)      # straight from the hip into the boot; what is tucked in there bulges a little all round above the edge (user 2026-12-28)
  X=side*(o_+i_)/2;Z=np.interp(y,[6.8,12.2],[-1.0+z0,.02]);A=((o_-i_)/2+puff)*tuck;B=(np.interp(y,[6.8,10.6],[1.70,2.50])+puff)*tuck
  leg=np.c_[X+A*s,Z+B*c]      # the leg alone
  h=smooth(9.2,13.0,y);wa=1-.13*smooth(11.6,12.5,y);px=belt['rx']*(1+.055*np.sin(np.pi*smooth(TOP,9.4,y)))*wa;pz=belt['rz']*(1+.10*np.sin(np.pi*smooth(TOP,9.6,y)))*wa;zc=belt['z']      # the hips: one oval, its inner half lies on the seam x = 0
  hip=np.c_[px*s,zc+pz*c];inner=s*side<0;hip[inner,0]=0;hip[inner,1]=zc+pz*c[inner]
  R=leg*(1-h)+hip*h
  # the fork: the seam comes down highest in front and behind, lowest between the legs
  low=CR+.9*np.clip(abs(c),0,1)**2;m=inner&(y>low);t=smooth(low-1.5,low+.05,np.full(n,y));R[inner,0]*=(1-t[inner]);cross=R[:,0]*side<0.0;R[cross,0]=0
  fold=.055*np.sin(3*a+1.3*side+y*1.1)*smooth(12.6,10.8,y)*smooth(6.8,8.,y)+.045*np.sin(5*a+side)*np.exp(-((y-7.55)/.45)**2)      # soft folds under the hips, pushed together above the boots
  out=np.c_[s,c];R[~cross]+=out[~cross]*fold[~cross,None]
  P+=[(x_,y,z_) for x_,z_ in R];uv+=[(a_*3.1*den*side,(TOP-y)*den) for a_ in a]
  near=q[np.argsort(abs(OP[q,1]-y))[:24]]
  ring=np.zeros(len(names));kw=np.exp(-((OP[q,1]-min(y,9.))/.45)**2)      # one mean of the old bones for the whole ring: the edge above the boot does not fray
  for c_ in range(OJ.shape[1]):np.add.at(ring,OJ[q,c_],OW[q,c_]*kw)
  ring/=ring.sum();kn=smooth(6.0,9.0,y);ring=np.zeros(len(names));ring[names.index('Shin.R' if side<0 else 'Shin.L')]=1-kn;ring[names.index('Thigh.R' if side<0 else 'Thigh.L')]=kn;      # the same bend as the rim of the boot (boots_mix09.py): nothing can come through it
  hipw=smooth(10.3,12.9,y);share=smooth(-1.7,1.7,R[:,0])      # at the seam both thighs pull alike
  for i in range(n):
   w=ring*(1-smooth(8.2,9.6,y))
   up=smooth(8.2,9.6,y);w[names.index('Hips')]+=up*hipw;mix=share[i] if y>CR-1.2 else (1. if side>0 else 0.);mm=smooth(CR-1.6,CR+.6,y);mix=mix*mm+(1. if side>0 else 0.)*(1-mm)
   w[names.index('Thigh.L')]+=up*(1-hipw)*mix;w[names.index('Thigh.R')]+=up*(1-hipw)*(1-mix);W.append(w/w.sum())
 for k in range(len(ys)-1):
  for i in range(n):a_=first+k*n+i;b_=first+k*n+(i+1)%n;T+=[(a_,b_,b_+n),(a_,b_+n,a_+n)]
P=np.array(P);T=np.array(T);W=np.array(W);uv=np.array(uv);u,v,w=P[T].transpose(1,0,2);A_=np.linalg.norm(np.cross(v-u,w-u),axis=1);wall=(abs(P[T][:,:,0]).max(1)<1e-6);T=T[(A_>1e-7)&~wall]      # the wall inside on the seam goes
u,v,w=P[T].transpose(1,0,2);f=np.cross(v-u,w-u);mid=np.where(P[T].mean(1)[:,0]>0,3.,-3.)
if (f*(P[T].mean(1)-np.c_[mid,P[T].mean(1)[:,1],np.zeros(len(T))])).sum()<0:T=T[:,::-1];f=-f
_,key=np.unique(P.round(3),axis=0,return_inverse=True);key=key.ravel();N=np.zeros((key.max()+1,3))
for c in T.T:np.add.at(N,key[c],f)
N=unit(N)[key];ord_=np.argsort(-W,1)[:,:4];wt=np.take_along_axis(W,ord_,1);wt/=wt.sum(1,keepdims=True)
col=np.ones((len(P),OC.shape[1]));shade=1-.20*np.exp(-((P[:,1]-CR)/1.0)**2)*np.exp(-(P[:,0]/.75)**2)-.10*smooth(7.8,7.0,P[:,1]);col[:,:3]=np.median(OC[:,:3],0)*shade[:,None]
TR['attributes']=dict(POSITION=add(P,limit=True),NORMAL=add(N),COLOR_0=add(col,'VEC%d'%OC.shape[1]),JOINTS_0=g.add(ord_.astype('uint8'),'VEC4',34962),WEIGHTS_0=add(wt,'VEC4'),TEXCOORD_0=add(uv,'VEC2'));TR['indices']=g.add(T.astype('uint16').reshape(-1,1),'SCALAR',34963);
if 'targets' in TR:
 assert max(float(abs(g.get(v)).max()) for t in TR['targets'] for v in t.values())<1e-3,'the trousers have shapes of their own'
 zero=add(np.zeros_like(P));TR['targets']=[{k:zero for k in t} for t in TR['targets']]
print('hose',len(P),'punkte',len(T),'flaechen')
def collar(q):
 x,y,z=q.T;k=smooth(19.7,21.4,y);R=1-.17*k;return np.column_stack([-.1+(x+.1)*R,y,.55+(z-.55)*R])
def bend(p,f,pick):
 a=p['attributes'];q=g.get(a['POSITION']).astype(float);N=g.get(a['NORMAL']).astype(float);m=pick(q,a)
 if not m.any():return 0
 Q=np.where(m[:,None],f(q),q);J=np.stack([(f(q+e)-f(q-e))/.002 for e in .001*np.eye(3)],1);M=unit(np.linalg.solve(J+1e-9*np.eye(3),N[:,:,None])[:,:,0]);a['POSITION']=add(Q,limit=True);a['NORMAL']=add(np.where(m[:,None],M,N));return int(m.sum())
moved=0
for m in j['meshes']:
 for p in m['primitives']:
  if 'JOINTS_0' not in p['attributes'] or p is TR:continue
  if m.get('name')=='Raised collar':print('kragen',bend(p,collar,lambda q,a:q[:,1]>19.6))
# his shirt stays as it was, smooth with its sewn hem (user 2026-12-28, after two untidy ones: 'so ist das Hemd besser' on the old one); the trousers run up inside it
exec(Path('boots_mix09.py').read_text())
g.save('Nigel.glb');a,c=Glb(Path('alt.glb')),Glb(Path('Nigel.glb'));assert [q['name'] for q in a.j['animations']]==[q['name'] for q in c.j['animations']]

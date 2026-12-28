# Nigel mix08 (user 2026-12-28: 'Die Straehne finde ich gut .. aber sie wirkt von hinten noch so lose, allein, verloren .. separiert vom Rest'): the swept lock stays as it is, three shorter ones behind it swing the same way,
# and the backs of the front locks are blond, not dark brown.  From nigel_mix07/Nigel.glb.
S7=open('../nigel_mix07/art.py').read()
exec(S7[:S7.index('EAR=')].replace('../nigel_mix06/Nigel.glb','../nigel_mix07/Nigel.glb'))
i=S7.index('amber=np.array'); exec(S7[i:S7.index('cap=to(')])
pos=lambda k:to(g.get(m['primitives'][k]['attributes']['POSITION']).astype(float)).T
p=m['primitives'][21]; b=p['attributes']; Q=pos(21); parts=list(islands(g.get(b['POSITION']).astype(float),g.get(p['indices']))); wisp=next(q for q in parts if len(q)==294)
behind=np.concatenate([q for q in parts if len(q)==150 and Q[q][:,2].min()<1.0])
C=np.array([0,25.9,.55]);D=np.concatenate([pos(19),pos(20),Q[behind]])-C;R=np.linalg.norm(D,axis=1);U=D/R[:,None]
def ground(u):
 c=U@u;w=np.exp((c-1)/.004);near=R[c>.99];q=(w*R).sum()/w.sum();return max(q,np.percentile(near,85)) if len(near) else q
VP,VC,VF=[],[],[]
def swept(pts,seed,tone,shine,L=20,W=12,on=.62):      # x y z width thickness; the first part (on) lies on the hair, then it swings free
 pts=np.array(pts,float);t=np.linspace(0,1,L);s=np.linspace(0,1,len(pts));c=CubicSpline(s,pts[:,:3],bc_type='natural')(t);wd=PchipInterpolator(s,pts[:,3:])(t)
 for i,h in enumerate(t):
  v=c[i]-C;r=np.linalg.norm(v);u=v/r;k=smooth(on+.18,on-.12,h);c[i]=C+u*(r+k*max(0,ground(u)+.16-r) if r<ground(u)+.16 else r-k*.7*(r-ground(u)-.16))
 for _ in range(3):c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
 way=unit(np.gradient(c,axis=0));out=unit(c-C);right=unit(np.cross(way,out));out=unit(np.cross(right,way));r=np.arange(W)*2*np.pi/W;o=sum(len(q) for q in VP);P=[];K=[]
 for i,h in enumerate(t):
  sa,ca=np.sin(r),np.cos(r);P.append(c[i]+np.outer(sa*wd[i,0],right[i])+np.outer(ca*wd[i,1],out[i]))
  streak=.85*np.exp(-((h-shine+.07*sa-.03*np.sin(5*sa))/.055)**6)*np.maximum(0,ca)**.8
  K.append(color(np.maximum(.40,.50+.38*ca+tone+.12*np.sin(4*r+seed)-.12*h+.10*np.sin(h*np.pi)),streak))
 VP.append(back(*np.concatenate(P).T));VC.append(np.concatenate(K))
 for i in range(L-1):
  for q in range(W):a=o+i*W+q;d=o+i*W+(q+1)%W;VF.extend([(a,d,d+W),(a,d+W,a+W)])
swept([(.95,29.9,1.25,.02,.02),(-.75,30.15,1.75,.92,.42),(-2.45,29.35,1.95,1.05,.52),(-3.85,28.1,1.85,.80,.46),(-4.85,27.45,1.75,.42,.28),(-5.65,27.75,1.7,.01,.01)],.4,.02,.36)
swept([(.60,30.1,.45,.02,.02),(-1.10,30.0,.75,.90,.40),(-2.75,28.85,.85,.98,.48),(-3.85,27.65,.70,.70,.42),(-4.55,27.12,.55,.34,.24),(-5.15,27.38,.5,.01,.01)],1.9,-.03,.33)
swept([(.30,30.1,-.35,.02,.02),(-1.40,29.55,-.35,.86,.38),(-2.85,28.25,-.40,.90,.44),(-3.68,27.20,-.55,.60,.36),(-4.15,26.85,-.65,.28,.2),(-4.6,27.08,-.7,.01,.01)],3.3,.03,.30)
P=np.concatenate(VP);F=np.array(VF);col=np.concatenate(VC);x,y,z=P[F].transpose(1,0,2);nn=unit(np.cross(y-x,z-x));cent=P.reshape(-1,240,3).mean(1)[F[:,0]//240]
if ((P[F].mean(1)-cent)*nn).sum()<0:F=F[:,::-1];nn=-nn
N=np.zeros_like(P)
for c in F.T:np.add.at(N,c,nn)
N=unit(N);n=len(P)
# the backs of the front locks: blond in the shade
old=g.get(b['COLOR_0']).astype(float).copy();shade=color(np.array([.55]))[0]*.93
for q in parts:
 if len(q)==150 and q[0] in behind:continue
 e=old[q];k=np.clip((.60-e[:,:1])/.34,0,1)*(1. if len(q)==294 else .75)*smooth(.35,-.25,g.get(b['NORMAL'])[q][:,2])[:,None];old[q]=e*(1-k)+shade*k
o=len(old);cat=lambda k,v:np.concatenate([g.get(b[k]),v]);J=np.zeros((n,4),np.uint8);J[:,0]=2
new={'POSITION':add(cat('POSITION',P),limit=True),'NORMAL':add(cat('NORMAL',N)),'TEXCOORD_0':add(cat('TEXCOORD_0',np.zeros((n,2))),'VEC2'),'COLOR_0':add(np.concatenate([old,np.clip(col,0,1)])),'JOINTS_0':g.add(cat('JOINTS_0',J).astype(np.uint8),'VEC4',34962),'WEIGHTS_0':add(cat('WEIGHTS_0',np.tile([1.,0,0,0],(n,1))),'VEC4')}
assert set(new)==set(b)
p['targets']=[{k:add(np.concatenate([g.get(v),np.zeros((n,3))]),limit=k=='POSITION') for k,v in t.items()} for t in p['targets']]
p['indices']=g.add(np.concatenate([g.get(p['indices']).reshape(-1),(F+o).reshape(-1)]).astype('uint16').reshape(-1,1),'SCALAR',34963);p['attributes']=new
g.save('Nigel.glb');A,B=Glb(source),Glb('Nigel.glb')
assert A.j['nodes']==B.j['nodes'] and A.j['materials']==B.j['materials'] and [a['name'] for a in A.j['animations']]==[a['name'] for a in B.j['animations']]
tri=sum(B.get(p['indices']).size//3 for q in B.j['meshes'] for p in q['primitives']);pose(B,'Nigel','Nigel_stand.glb');q=Glb('Nigel_stand.glb');y=np.concatenate([q.get(p['attributes']['POSITION'])[:,1] for u in q.j['meshes'] for p in u['primitives']])
print('height',float(y.max()-y.min()),'triangles',tri,'new',len(F))

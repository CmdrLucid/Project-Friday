# Second pass over the figures in the new look (user 2026-12-28: hollow cheeks catch the shadow and look starved; the heads of the men and of the duke sit too far in front, without a neck that grows out of the shoulders).
# nach.py NAME IN.glb OUT.glb .. : fills the cheeks, sets the head back on the shoulders, lofts a new neck.  A warp of space, so wrinkles, beauty marks and hair before the cheek go along.  Bones and clips stay.
from pathlib import Path
exec(Path('../duke_mix03/duke.py').read_text().split('orig=root')[0])
#            cheeks: height, spread, from, to (beside the middle), out, forward | head: up, back | face part (points) and old neck (points)
SPEC={'Man':dict(face=(2053,2060),eye=24.45,mouth=22.15,deep=1,y=22.75,s=1.05,a=(.8,2.3),out=.30,fwd=.20,up=-.10,back=.55,neck=57,
        rings=[(18.5,2.30,1.75,1.75,-.55,0),(19.4,2.16,2.10,1.72,-.52,0),(20.1,2.02,2.12,1.66,-.46,.12),(20.75,1.90,1.92,1.62,-.38,.42),(21.4,1.84,1.72,1.60,-.30,.78),(22.2,1.82,1.60,1.60,-.24,1),(23.2,1.7,1.5,1.5,-.2,1)]),
 'Woman':dict(face=(1918,),eye=24.95,mouth=22.35,deep=1,y=22.95,s=1.0,a=(.8,2.2),out=.28,fwd=.17,up=0,back=0),
 'Duke':dict(face=(739,),eye=29.75,mouth=27.35,deep=.35,y=26.75,s=1.0,a=(.8,2.2),out=.20,fwd=.12,up=.75,back=.75,neck=0,skin=739,collar=[(24.45,2.2,2.85,1.8,-.42,0),(24.95,2.12,2.52,1.76,-.42,0),(25.45,2.05,2.26,1.72,-.42,.05),(25.95,2.02,2.12,1.7,-.42,.15),(26.1,1.97,2.06,1.65,-.42,.15),(26.06,1.88,1.97,1.56,-.42,.15),(25.5,1.82,1.9,1.5,-.42,.05)],
        rings=[(22.6,2.05,1.55,1.6,-.55,0),(23.6,1.95,1.70,1.6,-.52,0),(24.4,1.84,1.78,1.58,-.48,.1),(25.1,1.76,1.66,1.55,-.44,.45),(25.8,1.72,1.55,1.52,-.40,.85),(26.6,1.66,1.45,1.5,-.36,1),(27.4,1.55,1.35,1.4,-.32,1)]),
 'Kayla':dict(face=(715,),eye=29.45,mouth=27.1,deep=.6,y=27.75,s=.92,a=(.7,1.9),out=.20,fwd=.12,up=0,back=0)}
def skin(P,N,F,ids,S):      # The face was full of small dents, each caught a shadow of its own: cheeks, jaw and forehead are smoothed (form a little, light a lot), eyes, nose and mouth stay sharp
 # points that lie on one place count as one
 key=np.round(P[ids]*500).astype(int);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();n=inv.max()+1;num=np.bincount(inv,minlength=n)[:,None].astype(float)
 mean=lambda A:np.column_stack([np.bincount(inv,A[:,k],n) for k in range(3)])/num
 where=np.full(len(P),-1);where[ids]=inv;T=where[F[np.isin(F[:,0],ids)]];E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.unique(np.sort(E,1),axis=0);E=E[E[:,0]!=E[:,1]]
 cnt=np.bincount(E.ravel(),minlength=n)[:,None].clip(1);avg=lambda A:np.column_stack([np.bincount(E[:,0],A[E[:,1],k],n)+np.bincount(E[:,1],A[E[:,0],k],n) for k in range(3)])/cnt
 p=mean(P[ids]);x,y,z=p.T;a=abs(x);up=S['up'];z=z+S['back']
 eye=np.exp(-((a-1.4)/1.25)**4-((y-S['eye']-up)/.95)**4);nose=np.exp(-(a/.95)**4)*smooth(S['mouth']+up-.1,S['mouth']+up+.4,y)*smooth(S['eye']+up+1.3,S['eye']+up+.5,y);mouth=np.exp(-(a/1.25)**4-((y-S['mouth']-up)/.55)**4);chin=np.exp(-(a/.8)**4-((y-S['mouth']-up+.8)/.6)**4)*.6
 edge=np.bincount(np.concatenate([T[:,0],T[:,1],T[:,2]]),minlength=n);m=(np.clip(1-eye-nose-mouth-chin,0,1)*smooth(-.6,.6,z))[:,None]
 q=p.copy()
 for _ in range(14):q+=.5*S['deep']*m*(avg(q)-q)
 d=q-p;u,v,w=q[T].transpose(1,0,2);f=np.cross(v-u,w-u);M=np.zeros_like(q)
 for c in T.T:np.add.at(M,c,f)
 M=unit(M);old=unit(mean(N[ids]));M=np.where((M*old).sum(1)[:,None]<0,-M,M);k=np.clip(m*1.3,0,1);b=unit(old*(1-k)+M*k)
 for _ in range(26):b=unit(b+.6*m*(avg(b)-b))
 return d[inv],b[inv]
def work(kind,who,src,dst,rescale):
 global g
 S=SPEC[kind];g=Glb(src);j=g.j;names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']];hid=[names.index(n) for n in names if n in('Head','Lids','Mane') or n.startswith(('Lid','Hair'))]
 def warp(P,w):
  x,y,z=P.T;a=abs(x);k=smooth(*S['a'],a)*np.exp(-((y-S['y'])/S['s'])**2)*smooth(-.9,.9,z)*w
  Q=P.copy();Q[:,0]+=np.sign(x)*S['out']*k;Q[:,2]+=S['fwd']*k*smooth(.2,1.6,z)-S['back']*w;Q[:,1]+=S['up']*w;return Q
 for mesh in j['meshes']:
  for p in mesh['primitives']:
   b=p['attributes']
   if 'JOINTS_0' not in b:continue
   P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float);w=np.where(np.isin(g.get(b['JOINTS_0']),hid),g.get(b['WEIGHTS_0']),0).sum(1)
   if w.max()<.01:continue
   Q=warp(P,w);jac=np.stack([(warp(P+e,w)-warp(P-e,w))/.002 for e in .001*np.eye(3)],1);assert np.linalg.det(jac).min()>.2
   M=unit(np.linalg.solve(jac,N[:,:,None])[:,:,0]);F=g.get(p['indices']).reshape(-1,3)
   for ids in islands(P,F):
    if len(ids) in S['face'] and w[ids].min()>.9:d,l=skin(Q,M,F,ids,S);Q[ids]+=d;M[ids]=l;print('  haut',len(ids),'groesste Bewegung %.2f'%np.linalg.norm(d,axis=1).max())
   b['POSITION']=add(Q,limit=True);b['NORMAL']=add(M)
 if 'rings' in S:
  p=j['meshes'][0]['primitives'][0];b=p['attributes'];D={k:g.get(v) for k,v in b.items()};F=g.get(p['indices']).reshape(-1,3);I=list(islands(D['POSITION'].astype(float),F))
  if 'collar' in S:      # the two bands that lay round the old place of the neck go, a stand-up collar comes
   gone=np.concatenate([q for q in I if len(q)==261 and D['POSITION'][q][:,1].min()>25 and D['POSITION'][q][:,1].max()<26.7]);F=F[~np.isin(F[:,0],gone)];cloth=next(q for q in I if len(q)==240 and D['POSITION'][q][:,2].min()>1);cuv=np.median(D['TEXCOORD_0'][cloth],0)
  if S['neck']:
   old=[q for q in I if len(q)==S['neck'] and D['POSITION'][q][:,1].max()>21.5 and abs(D['POSITION'][q][:,0].mean())<.2 and D['POSITION'][q][:,2].min()<0];assert len(old)==1,len(old);old=old[0];uv=np.median(D['TEXCOORD_0'][old],0)
   F=F[~np.isin(F[:,0],old)]
  else:
   sk=next(q for q in I if len(q)==S['skin']);low=sk[np.argsort(D['POSITION'][sk][:,1])[:60]];uv=np.median(D['TEXCOORD_0'][low],0)
  n=24;ang=np.arange(n)*2*np.pi/n;sa,ca=np.sin(ang),np.cos(ang)
  for rings,tex,cloth_ in [(S['rings'],uv,0)]+([(S['collar'],cuv,1)] if 'collar' in S else []):
   V=[];K=[]
   for y0,wd,df,db,zc,hw in rings:V.append(np.c_[wd*sa,np.full(n,y0)-.12*np.maximum(0,ca)**2*(hw>.1),zc+np.where(ca>0,df,db)*ca]);K.append(np.full(n,hw))
   V=np.concatenate(V);K=np.concatenate(K);o=len(D['POSITION']);T=[]
   for i in range(len(rings)-1):
    for q in range(n):a=o+i*n+q;c=o+i*n+(q+1)%n;T+=[(a,c,c+n),(a,c+n,a+n)]
   T=np.array(T);M=np.zeros_like(V);u,v,w=V[T-o].transpose(1,0,2);f=unit(np.cross(v-u,w-u))
   if (f[:2*n]*(V[T[:2*n]-o].mean(1)-[0,20,-.4])*[1,0,1]).sum()<0:T=T[:,::-1];f=-f
   for c in (T-o).T:np.add.at(M,c,f)
   L=len(V);J=np.zeros((L,4),D['JOINTS_0'].dtype);J[:,0]=names.index('Chest');J[:,1]=names.index('Head');W=np.zeros((L,4),'f');W[:,0]=1-K;W[:,1]=K
   col=np.ones((L,D['COLOR_0'].shape[1]))
   if not cloth_:shade=1-.16*smooth(20.3,21.6,V[:,1]) if kind=='Man' else 1-.16*smooth(24.6,25.8,V[:,1]);col[:,:3]=shade[:,None]*[1,.97,.95]
   new=dict(POSITION=V,NORMAL=unit(M),TEXCOORD_0=np.tile(tex,(L,1)),COLOR_0=col,JOINTS_0=J,WEIGHTS_0=W);assert set(new)==set(b),set(b)
   D={k:np.concatenate([D[k],new[k]]) for k in b};F=np.concatenate([F,T])
  typ=dict(TEXCOORD_0='VEC2',WEIGHTS_0='VEC4',COLOR_0='VEC%d'%D['COLOR_0'].shape[1])
  for k in b:b[k]=g.add(D[k].astype('uint8'),'VEC4',34962) if k=='JOINTS_0' else add(D[k],typ.get(k,'VEC3'),limit=k=='POSITION')
  p['indices']=g.add(F.astype('uint16').reshape(-1,1),'SCALAR',34963)
 if rescale:
  def measure(obj):
   tmp=copy.deepcopy(obj);tmp.save=lambda path:None;pose(tmp,who,'');y=np.concatenate([tmp.get(t['attributes']['POSITION'])[:,1] for m in tmp.j['meshes'] for t in m['primitives']]);return float(y.max()-y.min())
  r=j['scenes'][0]['nodes'][0];s=j['nodes'][r].get('scale',[1,1,1]);h=measure(g);j['nodes'][r]['scale']=[v*32/h for v in s];print('  hoehe',round(h,2),'->',round(measure(g),3))
 g.save(dst);a,c=Glb(src),Glb(dst)
 assert [q['name'] for q in a.j['animations']]==[q['name'] for q in c.j['animations']] and a.j['skins'][0]['joints']==c.j['skins'][0]['joints']
 for m in c.j['meshes']:
  for q in m['primitives']:
   n=len(c.get(q['attributes']['POSITION']));assert c.get(q['indices']).max()<n and all(np.isfinite(c.get(v)).all() and len(c.get(v))==n for v in q['attributes'].values())
 print('ok',who)
if __name__=='__main__':
 import sys
 L=Path.home()/'Project-Friday-Test/lktest';O=Path('neu');O.mkdir(exist_ok=True)
 T={'Man_Brown':('Man',Path('Man_Brown.glb'),1),'Man_Red':('Man',Path('vor/Man_Red.glb'),1),'Woman_Red':('Woman',L/'dorf_mix04/Woman_Red.glb',0),'Duke':('Duke',Path('vor/Duke.glb'),1),'Kayla':('Kayla',L/'kayla_mix02/Kayla.glb',0),'Kayla_Bath':('Kayla',L/'kayla_bad_mix01/Kayla_Bath.glb',0)}
 for n in sys.argv[1:] or T:k,s,r=T[n];work(k,n,s,O/(n+'.glb'),r)

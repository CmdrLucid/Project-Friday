# Second pass over the figures in the new look (user 2026-12-28: hollow cheeks catch the shadow and look starved; the heads of the men and of the duke sit too far in front, without a neck that grows out of the shoulders).
# nach.py NAME IN.glb OUT.glb .. : fills the cheeks, sets the head back on the shoulders, lofts a new neck.  A warp of space, so wrinkles, beauty marks and hair before the cheek go along.  Bones and clips stay.
from pathlib import Path
exec(Path('../duke_mix03/duke.py').read_text().split('orig=root')[0])
#            cheeks: height, spread, from, to (beside the middle), out, forward | head: up, back | face part (points) and old neck (points)
SPEC={'Man':dict(face=(2053,2060,2064),eye=24.45,mouth=22.15,deep=1,y=22.75,s=1.05,a=(.8,2.3),out=.30,fwd=.20,up=-.10,back=.55,neck=57,
        rings=[(18.5,2.30,1.75,1.75,-.55,0),(19.4,2.16,2.10,1.72,-.52,0),(20.1,2.02,2.12,1.66,-.46,.12),(20.75,1.90,1.92,1.62,-.38,.42),(21.4,1.84,1.72,1.60,-.30,.78),(22.2,1.82,1.60,1.60,-.24,1),(23.2,1.7,1.5,1.5,-.2,1)]),
 'Woman':dict(face=(1918,1925),eye=24.95,mouth=22.35,deep=1,y=22.95,s=1.0,a=(.8,2.2),out=.28,fwd=.17,up=0,back=0),
 'Child':dict(face=(3102,),eye=16.6,mouth=14.9,deep=.5,y=15.4,s=.9,a=(.8,2.),out=0,fwd=0,up=0,back=0,tall=64/3,round=1),      # round cheeks stay; only the bands of light on cheek and neck go
 'Lara':dict(face=(639,),eye=27.5,mouth=25.7,deep=.8,y=26.5,s=.6,a=(.5,1.4),out=0,fwd=0,up=0,back=0,k=.61),
 'Soldier':dict(face=(3102,),eye=24.38,mouth=21.9,deep=.5,y=23.2,s=.9,a=(.8,2.2),out=0,fwd=0,up=0,back=0,round=1,k=.8),
 'Keeper':dict(face=(3102,),k=.8,eye=25.33,mouth=23.0,deep=.4,y=24.1,s=1.,a=(.8,2.2),out=0,fwd=0,up=0,back=0,round=1),
 'Duke':dict(face=(739,),eye=29.75,mouth=27.35,deep=.35,y=26.75,s=1.0,a=(.8,2.2),out=.20,fwd=.12,up=.75,back=.75,neck=0,skin=739,collar=[(24.45,2.2,2.85,1.8,-.42,0),(24.95,2.12,2.52,1.76,-.42,0),(25.45,2.05,2.26,1.72,-.42,.05),(25.95,2.02,2.12,1.7,-.42,.15),(26.1,1.97,2.06,1.65,-.42,.15),(26.06,1.88,1.97,1.56,-.42,.15),(25.5,1.82,1.9,1.5,-.42,.05)],
        rings=[(22.6,2.05,1.55,1.6,-.55,0),(23.6,1.95,1.70,1.6,-.52,0),(24.4,1.84,1.78,1.58,-.48,.1),(25.1,1.76,1.66,1.55,-.44,.45),(25.8,1.72,1.55,1.52,-.40,.85),(26.6,1.66,1.45,1.5,-.36,1),(27.4,1.55,1.35,1.4,-.32,1)]),
 'Kayla':dict(face=(715,),eye=29.45,mouth=27.1,deep=.6,y=27.75,s=.92,a=(.7,1.9),out=.20,fwd=.12,up=0,back=0)}
def skin(P,N,F,ids,S):      # The face was full of small dents, each caught a shadow of its own: cheeks, jaw and forehead are smoothed (form a little, light a lot), eyes, nose and mouth stay sharp
 # points that lie on one place count as one
 key=np.round(P[ids]*500).astype(int);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();n=inv.max()+1;num=np.bincount(inv,minlength=n)[:,None].astype(float)
 mean=lambda A:np.column_stack([np.bincount(inv,A[:,k],n) for k in range(3)])/num
 where=np.full(len(P),-1);where[ids]=inv;T=where[F[np.isin(F[:,0],ids)]];E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.unique(np.sort(E,1),axis=0);E=E[E[:,0]!=E[:,1]]
 cnt=np.bincount(E.ravel(),minlength=n)[:,None].clip(1);avg=lambda A:np.column_stack([np.bincount(E[:,0],A[E[:,1],k],n)+np.bincount(E[:,1],A[E[:,0],k],n) for k in range(3)])/cnt
 p=mean(P[ids]);kk=S.get('k',1.);x,y,z=p.T;x=x/kk;y=S['eye']+(y-S['eye'])/kk;z=z/kk;a=abs(x);up=S['up'];z=z+S['back']
 S=dict(S,mouth=S['eye']+(S['mouth']-S['eye'])/kk)      # small heads (Lara) are measured in the units of a full one
 eye=np.exp(-((a-1.4)/1.25)**4-((y-S['eye']-up)/.95)**4);nose=np.exp(-(a/.95)**4)*smooth(S['mouth']+up-.1,S['mouth']+up+.4,y)*smooth(S['eye']+up+1.3,S['eye']+up+.5,y);mouth=np.exp(-(a/1.25)**4-((y-S['mouth']-up)/.55)**4);chin=np.exp(-(a/.8)**4-((y-S['mouth']-up+.8)/.6)**4)*.6
 edge=np.bincount(np.concatenate([T[:,0],T[:,1],T[:,2]]),minlength=n);m=(np.clip(1-eye-nose-mouth-chin,0,1)*(1 if S.get('round') else smooth(-.6,.6,z)))[:,None]
 q=p.copy()
 for _ in range(14):q+=.5*S['deep']*m*(avg(q)-q)
 d=q-p;u,v,w=q[T].transpose(1,0,2);f=np.cross(v-u,w-u);M=np.zeros_like(q)
 for c in T.T:np.add.at(M,c,f)
 M=unit(M);old=unit(mean(N[ids]));M=np.where((M*old).sum(1)[:,None]<0,-M,M);k=np.clip(m*1.3,0,1);b=unit(old*(1-k)+M*k)
 for _ in range(26):b=unit(b+.6*m*(avg(b)-b))
 return d[inv],b[inv]
def clean(g,b,P,ids,S):      # the shadow of the OLD fringe is painted on the forehead: grey smears under the new hair (user look 2026-12-28); the shade of the cheeks takes its place
 if 'TEXCOORD_0' not in b:return
 T=g.get(b['TEXCOORD_0']).astype(float).copy();x,y,z=P[ids].T;kk=S.get('k',1.);c=(abs(y-S['y'])<1.2*kk)&(z>1)&(abs(x)>.8*kk);good=np.median(T[ids][c],0);k=smooth(S['eye']+1.2*kk,S['eye']+1.9*kk,y)*smooth(-.6,.4,z)
 print('  stirn: u streut %.3f, v %.2f .. %.2f, wange %.2f'%(np.std(T[ids][:,0]),T[ids][:,1].min(),T[ids][:,1].max(),good[1]))
 T[ids]=T[ids]*(1-k[:,None])+good*k[:,None];b['TEXCOORD_0']=add(T,'VEC2')
 col=g.get(b['COLOR_0']).astype(float).copy();gc=np.median(col[ids][c],0);col[ids]=col[ids]*(1-k[:,None])+np.maximum(col[ids],gc)*k[:,None];b['COLOR_0']=add(col,'VEC%d'%col.shape[1])
def roll(path,ry,rx,B=10):      # a tube along a path of points; ry = half height, rx = half depth at each point; the ends run shut
 C=np.array(path,float);n=len(C);t=unit(np.gradient(C,axis=0));V=[]
 for k in range(n):
  o=C[k]-[0,C[k][1],-.4];o=unit((o-t[k]*(o@t[k]))[None])[0];u=np.cross(t[k],o);a=np.arange(B)*2*np.pi/B;V.append(C[k]+rx[k]*np.cos(a)[:,None]*o+ry[k]*np.sin(a)[:,None]*u)
 T=[]
 for k in range(n-1):
  for q in range(B):a=k*B+q;c=k*B+(q+1)%B;T+=[(a,c,c+B),(a,c+B,a+B)]
 return np.concatenate(V),np.array(T),np.repeat(C,B,0)
def throat(D,F,who):      # The shirt is shut above like a lid and its rim ran as a thin line across the throat (user 2026-12-28): skin goes over it from the chest into the neck, the hem of the V runs on round the neck as a collar.  The cook's kerchief lay on the shoulders like a hoop: now it is rolled round the neck and tied
 I=list(islands(D['POSITION'].astype(float),F));P=D['POSITION'];front=lambda q:abs(P[q][:,0]).max()<1.3 and P[q][:,1].min()>18.4 and P[q][:,1].max()<20.5 and P[q][:,2].min()>1.7
 inset=next(q for q in I if len(q)==57 and front(q));lace=next(q for q in I if len(q) in(53,54) and front(q));skinuv,laceuv=[np.median(D['TEXCOORD_0'][q],0) for q in(inset,lace)];parts=[]
 top=P[inset][P[inset][:,1]>20.0];zt=np.median(top[:,2]);U=np.linspace(-1,1,13);V=[]
 for y,z,w,sag in ((20.02,zt+.10,.86,.10),(20.26,zt+.06,.95,.13),(20.46,zt-.10,1.02,.16),(20.50,1.62,.96,.55),(20.49,1.25,.9,.6),(20.47,.8,.8,.6)):V.append(np.c_[w*U,np.full(13,y),z-sag*U*U])
 T=[]
 for k in range(5):
  for q in range(12):a=k*13+q;T+=[(a,a+1,a+14),(a,a+14,a+13)]
 V=np.concatenate(V);parts.append((V,np.array(T),V-[0,1,1],skinuv,1-.10*smooth(20.3,20.7,V[:,1])))
 h=np.linspace(0,1,41);an=.47+h*(2*np.pi-.94);s,c=np.sin(an),np.cos(an);e=np.clip(np.minimum(h,1-h)/.07,0,1);e=e*e*(3-2*e)
 C=np.c_[2.16*s,20.52+.10*(1-c)/2,-.45+np.where(c>0,2.17,1.74)*c];C=C*e[:,None]+np.c_[np.sign(.5-h)*1.0,np.full(41,20.14),np.full(41,zt-.02)]*(1-e[:,None]);thick=np.full(41,.17);parts.append((*roll(C,thick*1.15,thick,8),laceuv,None))
 if who=='Cook':
  hoop=next(q for q in I if len(q)==195);knot=next(q for q in I if len(q)==86 and P[q][:,2].min()>2.8);uv=np.median(D['TEXCOORD_0'][hoop],0);F=F[~np.isin(F[:,0],np.concatenate([hoop,knot]))]
  an=np.linspace(0,2*np.pi,49);s,c=np.sin(an),np.cos(an);dip=np.clip(c,0,1)**1.6
  for up,out,ry,rx,low in ((.20,-.05,.30,.30,0),(-.16,.14,.31,.30,.10),(-.40,.36,.30,.30,.16)):      # two folds of one cloth
   C=np.c_[(2.50+out)*s,20.62-.72*dip+up*(1-(.25 if low<.15 else .55)*dip)-low*np.clip(-c,0,1)+.05*np.sin(3*an),-.42+np.where(c>0,2.62+.45*dip+out,2.02+out)*c];pull=1-.35*np.clip(c,0,1)**12;V,T,M=roll(C,ry*pull,rx*pull,10);parts.append((V,T,M,uv,.93+.07*np.clip((V-M)[:,1]/.3,-1,1)))
  zz=2.98;parts.append((*roll([(0,20.22,zz-.1),(0,20.12,zz+.02),(0,19.86,zz+.14),(0,19.58,zz+.14),(0,19.36,zz+.04),(0,19.28,zz-.08)],np.array([.02,.36,.46,.46,.34,.02]),np.array([.02,.26,.34,.34,.26,.02]),12),uv,None))
  for s in(-1,1):
   C=np.array([(s*.08,19.5,zz),(s*.26,19.2,zz+.12),(s*.50,18.75,zz+.24),(s*.74,18.25,zz+.30),(s*.90,17.86,zz+.28)]);V,T,M=roll(C,np.array([.14,.30,.42,.40,.03]),np.array([.10,.13,.12,.10,.02]),10);parts.append((V,T,M,uv,None))
 for V,T,M,uv,sh in parts:
  u,v,w=V[T].transpose(1,0,2);f=np.cross(v-u,w-u);flip=(f*(V[T].mean(1)-M[T].mean(1))).sum()<0
  if flip:T=T[:,::-1];f=-f
  N=np.zeros_like(V)
  for c in T.T:np.add.at(N,c,f)
  L=len(V);o=len(D['POSITION']);J=np.zeros((L,4),D['JOINTS_0'].dtype);J[:,0]=CHEST;W=np.zeros((L,4),'f');W[:,0]=1;col=np.ones((L,D['COLOR_0'].shape[1]))
  if sh is not None:col[:,:3]=np.asarray(sh)[:,None]
  new=dict(POSITION=V,NORMAL=unit(N+1e-9),TEXCOORD_0=np.tile(uv,(L,1)),COLOR_0=col,JOINTS_0=J,WEIGHTS_0=W);D={k:np.concatenate([D[k],new[k]]) for k in D};F=np.concatenate([F,T+o])
 return D,F
def work(kind,who,src,dst,rescale):
 global g
 S=SPEC[kind];g=Glb(src);j=g.j;names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']];hid=[names.index(n) for n in names if n in('Head','Lids','Mane') or n.startswith(('Lid','Hair'))]
 def warp(P,w):
  x,y,z=P.T;a=abs(x);k=smooth(*S['a'],a)*np.exp(-((y-S['y'])/S['s'])**2)*smooth(-.9,.9,z)*w
  Q=P.copy();Q[:,0]+=np.sign(x)*S['out']*k;Q[:,2]+=S['fwd']*k*smooth(.2,1.6,z)-S['back']*w;Q[:,1]+=S['up']*w;return Q
 if kind=='Woman' and who!='Woman_Brown':      # the shadow of the OLD long hair was painted on the backs of the sleeves: they take the shade of their fronts
  p=j['meshes'][0]['primitives'][0];b=p['attributes'];P=g.get(b['POSITION']).astype(float);T=g.get(b['TEXCOORD_0']).astype(float).copy();J0=g.get(b['JOINTS_0'])[:,0];up=[names.index(n) for n in('Upper.L','Upper.R')];done=0
  for q in islands(P,g.get(p['indices']).reshape(-1,3)):
   if not 90<=len(q)<=115 or np.isin(J0[q],up).mean()<.6 or P[q][:,1].max()<18.5:continue
   mz=P[q,2].mean();fr=q[P[q,2]>mz+.2]
   for i in q:
    if P[i,2]<mz+.5:near=fr[np.argsort(abs(P[fr,1]-P[i,1]))[:7]];T[i,1]=min(T[i,1],np.median(T[near,1]))
   done+=1
  assert done==2,done;b['TEXCOORD_0']=add(T,'VEC2')
 for mesh in j['meshes']:
  for p in mesh['primitives']:
   b=p['attributes']
   if 'JOINTS_0' not in b:continue
   P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float);w=np.where(np.isin(g.get(b['JOINTS_0']),hid),g.get(b['WEIGHTS_0']),0).sum(1)
   if w.max()<.01:continue
   Q=warp(P,w);jac=np.stack([(warp(P+e,w)-warp(P-e,w))/.002 for e in .001*np.eye(3)],1);assert np.linalg.det(jac).min()>.2
   M=unit(np.linalg.solve(jac,N[:,:,None])[:,:,0]);F=g.get(p['indices']).reshape(-1,3)
   for ids in islands(P,F):
    if len(ids) in S['face'] and w[ids].min()>.9:d,l=skin(Q,M,F,ids,S);clean(g,b,P,ids,S);Q[ids]+=d;M[ids]=l;print('  haut',len(ids),'groesste Bewegung %.2f'%np.linalg.norm(d,axis=1).max())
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
  if who in('Man_Brown','Man_Blue','Sailor','Cook'):
   global CHEST
   CHEST=names.index('Chest');D,F=throat(D,F,who)
  typ=dict(TEXCOORD_0='VEC2',WEIGHTS_0='VEC4',COLOR_0='VEC%d'%D['COLOR_0'].shape[1])
  for k in b:b[k]=g.add(D[k].astype('uint8'),'VEC4',34962) if k=='JOINTS_0' else add(D[k],typ.get(k,'VEC3'),limit=k=='POSITION')
  p['indices']=g.add(F.astype('uint16').reshape(-1,1),'SCALAR',34963)
 if rescale:
  def measure(obj):
   tmp=copy.deepcopy(obj);tmp.save=lambda path:None;pose(tmp,who,'');y=np.concatenate([tmp.get(t['attributes']['POSITION'])[:,1] for m in tmp.j['meshes'] for t in m['primitives']]);return float(y.max()-y.min())
  r=j['scenes'][0]['nodes'][0];s=j['nodes'][r].get('scale',[1,1,1]);h=measure(g);j['nodes'][r]['scale']=[v*S.get('tall',32)/h for v in s];print('  hoehe',round(h,2),'->',round(measure(g),3))
 g.save(dst);a,c=Glb(src),Glb(dst)
 assert [q['name'] for q in a.j['animations']]==[q['name'] for q in c.j['animations']] and a.j['skins'][0]['joints']==c.j['skins'][0]['joints']
 for m in c.j['meshes']:
  for q in m['primitives']:
   n=len(c.get(q['attributes']['POSITION']));assert c.get(q['indices']).max()<n and all(np.isfinite(c.get(v)).all() and len(c.get(v))==n for v in q['attributes'].values())
 print('ok',who)
if __name__=='__main__':
 import sys
 L=Path.home()/'Project-Friday-Test/lktest';O=Path('neu');O.mkdir(exist_ok=True)
 T={**{q:('Man',Path(q+'.glb'),1) for q in('Man_Brown','Man_Blue','Sailor','Cook')},'Man_Red':('Man',Path('vor/Man_Red.glb'),1),'Woman_Red':('Woman',L/'dorf_mix04/Woman_Red.glb',0),'Lara':('Lara',Path('Lara.glb'),0),'Soldier':('Soldier',Path('Soldier.glb'),0),'Moralis':('Soldier',Path('Moralis.glb'),0),'Shopkeeper':('Keeper',Path('Shopkeeper.glb'),0),'Boy':('Child',Path('Boy.glb'),1),'Girl':('Child',Path('Girl.glb'),1),'Woman_Blond':('Woman',Path('Woman_Blond.glb'),1),'Woman_Brown':('Woman',Path('Woman_Brown.glb'),1),'Duke':('Duke',Path('vor/Duke.glb'),1),'Kayla':('Kayla',L/'kayla_mix02/Kayla.glb',0),'Kayla_Bath':('Kayla',L/'kayla_bad_mix01/Kayla_Bath.glb',0)}
 for n in sys.argv[1:] or T:k,s,r=T[n];work(k,n,s,O/(n+'.glb'),r)

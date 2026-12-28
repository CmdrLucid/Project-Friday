# Nigel's boots built anew (user 2026-12-28: 'schauen nicht ganz sauber aus'; the old ones were thinned until every edge was torn).  Both boots are ONE form, mirrored.  Local measures: x across, y up, z to the toe, the shaft stands over z = -1.
FOOT=[names.index(n_) for n_ in('Shin.L','Shin.R','Boot.L','Boot.R')]
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def ell(q,c,r):k=np.linalg.norm((q-c)/r,axis=-1);return (k-1)*min(r)
def form(q):      # the solid boot: shaft, instep and heel, big round toe, melted into each other
 x,y,z=q[...,0],q[...,1],q[...,2];a=1.50+.10*smooth(4.,7.5,y);b=1.62+.12*smooth(4.,7.5,y);sh=(np.sqrt((x/a)**2+((z+1.0)/b)**2)-1)*1.5;sh=np.maximum(sh,1.6-y)
 return smin(smin(sh,ell(q,np.array([0,1.35,-.55]),(1.72,1.95,2.30)),.8),ell(q,np.array([0,1.25,1.85]),(2.08,1.80,1.95)),1.0)
FLOOR=.62
def cast(c,d,far=5.5):      # from inside along d to the skin of the form, never below the floor
 c=np.broadcast_to(c,d.shape);t=np.linspace(0,far,140);v=form(c[...,None,:]+d[...,None,:]*t[:,None]);i=np.argmax(v>0,-1);i=np.where((v>0).any(-1),i,139);t1=t[i];t0=t[np.maximum(i-1,0)]
 for _ in range(14):m_=(t0+t1)/2;o=form(c+d*m_[...,None])>0;t1=np.where(o,m_,t1);t0=np.where(o,t0,m_)
 r=t1;down=d[...,1]<-1e-6;lim=np.where(down,(FLOOR-c[...,1])/np.where(down,d[...,1],-1),9e9);return np.minimum(r,np.maximum(lim,.01))
nr=40;an=np.arange(nr)*2*np.pi/nr;RING=[]      # rings: level round the shaft, then turning about the bend of the foot, then upright towards the toe
for y in np.linspace(6.95,3.7,15):RING.append((np.array([0,y,-1.0]),np.array([0,0,1.])))
piv=np.array([0,3.75,1.05])
for f in np.linspace(0,1,13)[1:]:
 a=f*np.pi/2;v_=np.array([0,-np.sin(a),-np.cos(a)]);RING.append((piv+v_*(2.05-.15*f),-v_))
for z in np.r_[np.linspace(1.35,3.1,9),3.35,3.55,3.68,3.76]:RING.append((np.array([0,1.55-.29*smooth(1.8,3.3,z),z]),np.array([0,1.,0])))
TIP=np.array([0,1.26,0.])+np.array([0,0,1.])*cast(np.array([[0,1.26,1.85]]),np.array([[0,0,1.]]))[0]+[0,0,1.85]
def ring(k,off=0.,ks=None):
 c,up=RING[k];d=np.outer(np.cos(an),up)+np.outer(np.sin(an),[1.,0,0]);r=cast(c,d);p=c+d*r[:,None];return p,d
SK=[ring(k)[0] for k in range(len(RING))]
def close(p):p=np.round(p,5);return p
def normals(V,T):
 u,v,w=V[T].transpose(1,0,2);f=np.cross(v-u,w-u);_,k=np.unique(np.round(V,4),axis=0,return_inverse=True);k=k.ravel();N=np.zeros((k.max()+1,3))
 for c in T.T:np.add.at(N,k[c],f)
 return unit(N)[k]
def loft(rows,cap0=False,cap1=False,tip=None):      # closed rings -> surface
 n_=len(rows[0]);V=np.concatenate(rows);T=[]
 for a in range(len(rows)-1):
  for q in range(n_):i=a*n_+q;j_=a*n_+(q+1)%n_;T+=[(i,j_,j_+n_),(i,j_+n_,i+n_)]
 for on,a in((cap0,0),(cap1,len(rows)-1)):
  if on:o=len(V);V=np.vstack([V,tip if on and a and tip is not None else rows[a].mean(0)]);T+=[(a*n_+(q+1)%n_,a*n_+q,o) if a==0 else (a*n_+q,a*n_+(q+1)%n_,o) for q in range(n_)]
 return V,np.array(T)
def tidy(V,T,mid):      # faces look away from the middle
 u,v,w=V[T].transpose(1,0,2);f=np.cross(v-u,w-u)
 if (f*(V[T].mean(1)-mid)).sum()<0:T=T[:,::-1]
 return V,T,normals(V,T)
def grow(p,d):return p+GRAD(p)*d
def GRAD(p):e=1e-3;return unit(np.stack([(form(p+np.eye(3)[c]*e)-form(p-np.eye(3)[c]*e)) for c in range(3)],-1))
def wire(path,r,closed=False,B=8):
 q=np.array(path,float);n_=len(q);t=unit(np.roll(q,-1,0)-np.roll(q,1,0)) if closed else unit(np.gradient(q,axis=0));o=np.cross(t,[.13,1.,.21]);o=unit(o)
 for k in range(1,n_):o[k]=o[k-1]-t[k]*(o[k-1]@t[k]);o[k]/=np.linalg.norm(o[k])
 c=np.cross(t,o);a=np.arange(B)*2*np.pi/B;r=np.broadcast_to(r,(n_,));rows=[q[k]+r[k]*(np.cos(a)[:,None]*o[k]+np.sin(a)[:,None]*c[k]) for k in range(n_)]
 if closed:
  V=np.concatenate(rows);T=[]
  for k in range(n_):
   for b_ in range(B):i=k*B+b_;j_=k*B+(b_+1)%B;m_=((k+1)%n_)*B;T+=[(i,j_,m_+(b_+1)%B),(i,m_+(b_+1)%B,m_+b_)]
  T=np.array(T)
 else:V,T=loft(rows,True,True)
 N=normals(V,T);ce=np.repeat(q,B,0);ce=np.vstack([ce,q[[0,-1]]]) if not closed else ce
 if (N*(V-ce)).sum()<0:T=T[:,::-1];N=-N
 return V,T,N
PART=[]      # (material, V, T, N, uv)
def put(m_,V,T,N,uv_=None):
 if uv_ is None:uv_=np.c_[np.arctan2(V[:,0],V[:,2]+1.)*1.7*den2,V[:,1]*den2]
 PART.append((m_,V,T,N,uv_))
den2=.16
# upper
V,T=loft(SK,False,True,TIP);V,T,N=tidy(V,T,np.array([0,2.5,0]));ln=np.r_[0,np.cumsum([np.linalg.norm(SK[k+1].mean(0)-SK[k].mean(0)) for k in range(len(SK)-1)])];put('Oiled calfskin',V,T,N,np.r_[np.array([(an[q]*1.7*den2,ln[k]*den2) for k in range(len(SK)) for q in range(nr)]),[(0,ln[-1]*den2)]])
# round toe cap: a second skin over the front with a rolled edge
capk=[k for k,(c,u_) in enumerate(RING) if c[2]>=1.8 and k>27];CP=[grow(SK[k],.085*(1 if i else .6)) for i,k in enumerate(capk)]
for p in CP:p[:,1]=np.maximum(p[:,1],FLOOR+.02)
V,T=loft(CP,False,True,TIP+[0,0,.085]);V,T,N=tidy(V,T,np.array([0,1.2,1.5]));put('Cognac toe',V,T,N)
edge=grow(SK[capk[0]],.07);top=edge[:,1]>FLOOR+.12;i0=np.where(~top)[0];o_=np.argsort((an+np.pi)%(2*np.pi));e_=edge[o_][top[o_]];put('Cognac toe',*wire(e_,.085))
# cuff: folded over, round lip above and below
CU=[]
for y,d_ in((6.75,.02),(7.04,.10),(7.16,.24),(7.12,.38),(6.90,.44),(6.5,.42),(6.10,.42),(5.88,.40),(5.76,.30),(5.80,.14),(5.93,.02)):
 c=np.array([0,min(y,6.95),-1.]);d=np.outer(np.cos(an),[0,0,1.])+np.outer(np.sin(an),[1.,0,0]);p=c+d*(cast(c,d)+d_)[:,None];p[:,1]=y+.05*np.cos(2*an);CU.append(p)
V,T=loft(CU);V,T,N=tidy(V,T,V.mean(0));put('Cognac toe',V,T,N)
# sole with a welt
m0=np.array([0,.80,.35]);aa=np.arange(56)*2*np.pi/56;dd=np.c_[np.sin(aa),np.zeros(56),np.cos(aa)]
foot=m0+dd*cast(m0,dd)[:,None]
def line(off,y):t=np.roll(foot,-1,0)-np.roll(foot,1,0);nn=unit(np.c_[t[:,2],np.zeros(56),-t[:,0]]);nn*=np.sign((nn*(foot-m0)).sum(1))[:,None];p=foot+nn*off;p[:,1]=y;return p
lift=lambda p:p+np.c_[np.zeros(56),.10*smooth(1.8,3.9,p[:,2])*smooth(.5,.0,p[:,1]),np.zeros(56)]      # the tip of the sole rises a little
V,T=loft([lift(line(-.10,.0)),lift(line(.06,.03)),lift(line(.13,.12)),line(.15,.46),line(.06,.60)],True,True);V,T,N=tidy(V,T,np.array([0,.25,.3]));put('sole',V,T,N)
put('Rubbed edges',*wire(line(.075,.68),.135,True))
# tongue and laces
def front(x,y,off):
 x=np.asarray(x,float);y=np.asarray(y,float);c=np.stack([np.zeros_like(x),y,np.full_like(x,-1.)],-1);bend_=smooth(4.3,3.3,y);d=unit(np.stack([x/1.75,.55*bend_,np.ones_like(x)],-1));return c+d*(cast(c,d)+off)[...,None]
uu,vv=np.meshgrid(np.linspace(-.50,.50,7),np.linspace(5.75,3.35,16));G=front(uu.ravel(),vv.ravel(),(.045-.10*(abs(uu)>.49)).ravel());T=[]
for a in range(15):
 for q in range(6):i=a*7+q;T+=[(i,i+7,i+8),(i,i+8,i+1)]
V,T,N=tidy(G,np.array(T),np.array([0,4.8,-1.]));put('Bridle leather',V,T,N)
rows=np.linspace(5.42,3.78,4)
for s in(-1,1):
 xs=np.full(18,s*.60);ys=np.linspace(5.75,3.42,18);put('Cognac toe',*wire(front(xs,ys,np.full(18,.02)),.085))      # the edges of the opening
 for y in rows:
  e_=front(np.array([s*.74]),np.array([y]),np.array([.05]))[0];nn=GRAD(e_);t1=unit(np.cross([nn],[0,1.,0]))[0];t2=np.cross(nn,t1);a=np.arange(10)*np.pi/5;put('brass',*wire(e_+.10*(np.cos(a)[:,None]*t1+np.sin(a)[:,None]*t2),.055,True,6))
for k in range(len(rows)-1):
 for s in(-1,1):t=np.linspace(0,1,11);put('lace',*wire(front(s*.74*(1-2*t),rows[k]+(rows[k+1]-rows[k])*t,.10+.10*np.sin(np.pi*t)*(1 if s>0 else .15)),.068,False,6))
t=np.linspace(0,1,9);put('lace',*wire(front(.74*(1-2*t),np.full(9,rows[0]),.10+.05*np.sin(np.pi*t)),.068,False,6))
# strap over the instep with a steel buckle
kS=15+7;base=[SK[kS-1],SK[kS],SK[kS+1]];mid=np.array(base[1]);use=np.where(mid[:,1]>FLOOR+.25)[0];use=use[np.argsort((an[use]+np.pi)%(2*np.pi))];pm=grow(mid[use],.0);along=unit(np.gradient(pm,axis=0));gn=GRAD(pm);side=unit(np.cross(gn,along));side*=np.sign(side[:,1:2]*0+(side@np.array([0,.5,-1.]))[:,None]);ROW=[]
for w_,o__ in((-.40,.0),(-.40,.10),(-.32,.15),(.32,.15),(.40,.10),(.40,.0)):
 p=pm+side*w_;p=p-GRAD(p)*form(p)[:,None]+GRAD(p)*o__;ROW.append(p)
V=np.concatenate(ROW);n_=len(use);T=[]
for a in range(5):
 for q in range(n_-1):i=a*n_+q;T+=[(i,i+1,i+n_+1),(i,i+n_+1,i+n_)]
V,T,N=tidy(V,np.array(T),np.array([0,1.8,.2]));put('Bridle leather',V,T,N)
c=len(use)//2;c0,nn,al,sd=pm[c]+gn[c]*.22,gn[c],along[c],side[c];co=[]
for a in np.arange(28)*2*np.pi/28:co.append(c0+al*.62*np.sign(np.cos(a))*abs(np.cos(a))**.45+sd*.56*np.sign(np.sin(a))*abs(np.sin(a))**.45)
co=np.array(co);dp=form(co)-.20;co-=GRAD(co)*np.clip(dp,-.3,.12)[:,None];put('steel',*wire(co,.095,True));put('steel',*wire([c0-al*.60+nn*.02,c0+nn*.07,c0+al*.62+nn*.05],.06))
# into the model
QO=[];JO=[];WO=[]
for p in body['primitives']:
 if p is TR:continue
 a=p['attributes'];Jx=g.get(a['JOINTS_0']);m_=np.isin(Jx[:,0],FOOT);F_=g.get(p['indices']).reshape(-1,3)
 if not m_.any():continue
 QO.append(g.get(a['POSITION'])[m_]);JO.append(Jx[m_]);WO.append(g.get(a['WEIGHTS_0'])[m_]);p['_keep']=F_[~m_[F_].any(1)]
QO,JO,WO=[np.concatenate(x) for x in(QO,JO,WO)];full=np.zeros((len(QO),len(names)))
for c in range(4):np.add.at(full,(np.arange(len(QO)),JO[:,c]),WO[:,c])
sample={}
for p in list(body['primitives']):
 if '_keep' not in p:continue
 sample[mat(p)]=p;k_=p.pop('_keep')
 if len(k_)==0:body['primitives'].remove(p)
 else:p['indices']=g.add(k_.astype('uint16').reshape(-1,1),'SCALAR',34963)
for m_ in dict.fromkeys(x[0] for x in PART):
 V=[];N=[];T=[];U=[];Bw=[];o=0
 for s in(-1,1):
  for mm_,v,t,n__,u_ in PART:
   if mm_!=m_:continue
   th_=.17;co_,si_=np.cos(th_),np.sin(th_);turn=lambda w_:np.c_[w_[:,0]*co_+w_[:,2]*si_,w_[:,1],w_[:,2]*co_-w_[:,0]*si_]      # the shaft stands under the knee, the foot points a little outwards, as before
   q=(turn(v+[0,0,1.])+[2.68,.08,-1.])*[s,1,1]+[0,0,0. if s<0 else 2.0];V.append(q);N.append(turn(n__)*[s,1,1]);T.append((t if s>0 else t[:,::-1])+o);U.append(u_);o+=len(v)
   near=QO[:,0]*s>0;w=np.stack([(full[near]*np.exp(-((QO[near]-x)**2*[.25,1,.6]).sum(1)/.35)[:,None]).sum(0) for x in q]);w+=1e-12*full[near].mean(0);w[:,[c for c in range(len(names)) if c not in FOOT]]=0;w/=w.sum(1,keepdims=True);kn=smooth(6.0,9.0,q[:,1]);w*=(1-kn)[:,None];w[:,names.index('Thigh.L' if s>0 else 'Thigh.R')]+=kn;Bw.append(w)      # the rim gives way at the knee exactly as the trousers in it (trousers_mix09.py)
 V,N,T,U,Bw=[np.concatenate(x) for x in(V,N,T,U,Bw)];od=np.argsort(-Bw,1)[:,:4];wt=np.take_along_axis(Bw,od,1);wt/=wt.sum(1,keepdims=True)
 ref=sample.get(m_) or next(p for p in body['primitives'] if mat(p)==m_);a=ref['attributes'];cl=g.get(a['COLOR_0']).astype(float);col=np.tile(np.median(cl,0),(len(V),1));new=dict(POSITION=add(V,limit=True),NORMAL=add(N),COLOR_0=add(col,'VEC%d'%cl.shape[1]),JOINTS_0=g.add(od.astype('uint8'),'VEC4',34962),WEIGHTS_0=add(wt,'VEC4'))
 if 'TEXCOORD_0' in a:new['TEXCOORD_0']=add(U,'VEC2')
 pr=dict(attributes=new,material=ref['material'],indices=g.add(T.astype('uint16').reshape(-1,1),'SCALAR',34963));assert len(V)<65536
 if 'targets' in ref:z_=add(np.zeros_like(V));pr['targets']=[{k:z_ for k in t} for t in ref['targets']]
 body['primitives'].append(pr);print('stiefel',m_,len(V),'punkte',len(T),'flaechen')

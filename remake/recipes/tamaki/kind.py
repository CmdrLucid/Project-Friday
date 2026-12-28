"""Boy (3) and Girl (13) with hair in locks instead of a helmet; body, face, bones and clips stay.   kind.py Boy Girl -> WHO.glb, then nach.py
The cuts are drawn in the measures of an adult head (as in mann.py) and shrunk on to the child's."""
import sys
from pathlib import Path
exec(Path('../duke_mix03/duke.py').read_text().split('orig=root')[0])
from scipy.interpolate import CubicSpline as CS,PchipInterpolator as PC
DUKE=Path('../duke_mix03/duke.py').read_text();SRC=Path('../sicherung/dorf_alt');M_=Path('mann.py').read_text();exec(M_[M_.index('def rear('):M_.index('for who in sys.argv')])
small=lambda p:np.asarray(p,float)*[.735,.74,.74]+[0,16.6-25.3*.74,.1]
big=lambda p:(np.asarray(p,float)-[0,16.6-25.3*.74,.1])/[.735,.74,.74]
def woven(V,N,C,J,W,uv,F,cloth,bands,u):      # stripes IN the cloth (user 2026-12-28: they lay on the shirt like cords): the cloth is cut along the edges of the stripes and the faces between take the other colour, light and folds stay
 V,N,C,J,W,uv=[list(a) for a in(V,N,C,J,W,uv)];T=[tuple(t) for t in F];nb=max(int(np.max(J))+1,1)
 def mid(a,b,h):
  V.append(V[a]+(V[b]-V[a])*h);N.append(unit((N[a]+(N[b]-N[a])*h)[None])[0]);C.append(C[a]+(C[b]-C[a])*h);uv.append(uv[a]+(uv[b]-uv[a])*h);w=np.zeros(nb)
  for q,k in((a,1-h),(b,h)):
   for i,x in zip(J[q],W[q]):w[i]+=k*x
  o=np.argsort(-w)[:4];J.append(o.astype(J[a].dtype));W.append((w[o]/w[o].sum()).astype(W[a].dtype));return len(V)-1
 for y in sorted(sum(map(list,bands),[])):
  out=[];seen={}
  for t in T:
   d=[V[i][1]-y for i in t]
   if t[0] not in cloth or min(d)>-1e-4 or max(d)<1e-4:out.append(t);continue
   poly=[]
   for k in range(3):
    a,b=t[k],t[(k+1)%3];da,db=d[k],d[(k+1)%3];poly.append((a,da))
    if da*db<0 and min(abs(da),abs(db))>1e-4:
     e=(min(a,b),max(a,b))
     if e not in seen:seen[e]=mid(e[0],e[1],(y-V[e[0]][1])/(V[e[1]][1]-V[e[0]][1]));cloth.add(seen[e])
     poly.append((seen[e],0.))
   for side in(1,-1):
    q=[i for i,x in poly if x*side>=-1e-4]
    for k in range(1,len(q)-1):out.append((q[0],q[k],q[k+1]))
  T=out
 twin={}
 for n_,t in enumerate(T):
  if t[0] in cloth and any(a<np.mean([V[i][1] for i in t])<b for a,b in bands):
   r=[]
   for i in t:
    if i not in twin:
     for A in(V,N,C,J,W):A.append(A[i])
     uv.append(np.array([u,uv[i][1]],dtype=np.asarray(uv[i]).dtype));twin[i]=len(V)-1
    r.append(twin[i])
   T[n_]=tuple(r)
 return [np.array(a) for a in(V,N,C,J,W,uv)]+[np.array(T)]
def cut_boy(lock,cap):      # a mop: whorl at the back, everything falls forward and to his left, uneven; one tuft at the whorl will not lie down
 w=(-.6,32.0,-1.6)
 for (x,y,z),k,t in (((-4.3,26.7,2.9),1.0,-.04),((-3.0,27.3,4.7),1.08,.03),((-1.2,27.0,5.35),1.12,.0),((.9,27.5,5.3),1.12,.06),((2.7,27.1,4.8),1.05,.02),((4.2,26.5,3.2),1.0,-.03)):
  m=np.array([x*.62-.35,32.0-.10*x*x*.6,2.7]);n_=np.array([x*.92-.25,30.0-.05*x*x,4.75-.12*x*x*.6]);e=np.array([x+.55,y-.75,z+.05])
  lock([(*w,.35,.3),(*(np.array(w)*.45+m*.55+[0,.35,0]),.95*k,.6),(*m,1.18*k,.66),(*n_,1.12*k,.62),(x+.05,y+.35,z+.12,.62*k,.42),(*e,.014,.012)],(x*.12,.45,.9),B=10,L=18,tone=t,shine=.40)
 for x,y,z,d in ((-2.1,28.2,5.0,-.3),(.1,28.4,5.4,.5),(2.0,28.3,5.1,.6)):lock([(x*.8-.3,30.9,4.2,.15,.12),(x*.95-.1,29.8,4.95,.62,.42),(x+.1,y,z+.1,.42,.3),(x+d,y-1.0,z,.012,.01)],(0,.3,1),B=8,L=11,tone=.07,shine=.48)
 for s in (-1,1):
  lock([(s*2.2,31.6,-.4,.4,.3),(s*3.9,30.4,.6,1.15,.62),(s*4.75,28.5,1.2,1.15,.6),(s*4.8,26.8,1.5,.72,.44),(s*4.55,25.5,1.9,.014,.012)],(s,.25,.3),B=9,L=14,tone=-.05,shine=.32)
  lock([(s*2.4,31.4,-1.4,.4,.3),(s*4.3,29.9,-1.0,1.1,.6),(s*5.0,27.9,-.9,1.05,.55),(s*4.95,26.2,-1.2,.6,.4),(s*5.0,25.0,-1.7,.014,.012)],(s,.2,-.1),B=9,L=14,tone=-.08,shine=.28)
 rear(lock,cap,np.random.default_rng(3))
 lock([(-.6,31.5,-1.3,.6,.4),(-.9,32.25,-2.1,.85,.46),(-.7,32.55,-3.1,.62,.36),(-.1,32.5,-4.1,.013,.012)],(-.1,1,-.35),B=9,L=11,tone=.05,shine=.45);lock([(.1,31.6,-1.4,.5,.36),(.7,32.2,-2.2,.66,.40),(1.4,32.2,-2.9,.42,.28),(2.1,31.9,-3.5,.012,.01)],(.25,1,-.3),B=9,L=10,tone=.02,shine=.42)
def cut_girl(lock,cap):      # drawn up to the bow at the back of the crown, from there a tail that swings out; a parted fringe, a strand before each ear
 C=np.array([0,26.4,.2]);D=cap-C;R=np.linalg.norm(D,axis=1);U=D/R[:,None]
 def at(u,up):u=u/np.linalg.norm(u);near=R[U@u>.97];return C+u*((np.percentile(near,85) if len(near) else 5.)+up)
 tie=big([0,20.75,-2.35]);bun=(tie-C)/np.linalg.norm(tie-C)
 def back(az,ph,w,th,tone,shine,lift=0):
  a=np.array([np.sin(ph)*np.sin(az),np.cos(ph),np.sin(ph)*np.cos(az)]);om=np.arccos(a@bun);path=[]
  for h,k in ((0,.3),(.16,.9),(.42,1),(.74,.8),(1,.34)):u=(np.sin((1-h)*om)*a+np.sin(h*om)*bun)/np.sin(om);path.append((*at(u,.22+.14*np.sin(h*3)+lift),w*k,th*k))
  lock(path,tuple(a+bun),B=10,L=16,tone=tone,shine=shine)
 for i,az in enumerate(np.linspace(-.75,.75,5)):back(az,.80,1.05,.5,.02*(i%2),.44,.06*(i%2))
 for s in (-1,1):
  for i,(az,ph) in enumerate(((1.12,1.0),(1.32,1.32),(1.6,1.6),(1.95,1.85),(2.35,2.0),(2.8,2.08))):back(s*az,ph,1.15,.5,-.03-.025*(i%2)-.01*i,.38-.03*i,.05*(i%2))
 back(np.pi,2.1,1.1,.45,-.10,.25)
 for (x,y,z),k,t in (((-3.9,26.6,3.7),.95,.0),((-2.5,27.2,4.95),1.05,.05),((-.8,27.6,5.4),1.0,.02),((1.0,27.4,5.35),1.0,.07),((2.7,27.0,4.85),1.02,.03),((4.0,26.4,3.6),.95,.0)):
  lock([(.35+x*.12,31.1,3.0,.18,.15),(x*.5+.2,30.9,4.2,.85*k,.55),(x*.88,29.3,4.95-.07*x*x,1.0*k,.56),(x,y+.3,z+.1,.58*k,.40),(x*1.10,y-.8,z-.05,.013,.011)],(x*.12,.35,1),B=10,L=15,tone=t,shine=.46)
 for s in (-1,1):lock([(s*3.6,29.2,2.9,.3,.22),(s*4.6,27.6,2.6,.72,.42),(s*4.6,25.6,2.45,.60,.36),(s*4.3,23.8,2.7,.36,.24),(s*4.55,22.6,2.9,.013,.012)],(s,.05,.45),B=9,L=14,tone=-.02,shine=.4)
def tail(lock):
 t=big([0,20.75,-2.6])
 for x,a,l,w,tone in ((0,0,1.,1.25,.03),(-1,-.9,.94,1.1,-.05),(1,.9,.96,1.1,.0),(-.5,-1.7,.80,.9,-.09),(.55,1.75,.84,.92,-.04),(0,.35,.70,.95,.07)):
  p=np.array([(0,0,0),(x*.55,.85,-1.5),(x*1.0+a*.15,.35,-3.2),(x*1.25+a*.45,-2.6*l,-4.5),(x*1.15+a*.8,-6.2*l,-4.9),(x*.9+a*1.15,-8.8*l,-5.6),(x*.7+a*1.5,-10.6*l,-6.9)]);W=((.45,.42),(w*.95,.72),(w*1.15,.8),(w*1.2,.78),(w*.95,.62),(w*.5,.36),(.014,.012))
  if tone>.05:p[1:,2]-=.35
  lock([(*(t+q),*v) for q,v in zip(p,W)],(x*.35,.25,-1),B=10,L=22,tone=tone,shine=.42)
K_={'Boy':dict(remove=(31,37,38,56,58,64,72,45,46),legs=(23,68,47,.17),cap=51,points=15248,dye=(.86,.80,.76),c=([.022,.007,.002],[.105,.036,.010],[.215,.085,.026],[.60,.30,.12]),glint=.45,cut=cut_boy),
    'Girl':dict(remove=(30,38,46,48,59,67,26,32,37,40),legs=(22,65,43,.30),cap=49,points=16305,dye=(.97,.92,.86),c=([.280,.115,.006],[.680,.330,.024],[.900,.580,.100],[1.,.88,.48]),glint=.62,cut=cut_girl)}
for who in sys.argv[1:]:
 orig=SRC/(who+'.glb');g=Glb(orig);j=g.j;m=j['meshes'][0];p=m['primitives'][0];b=p['attributes'];K=K_[who]
 P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float);F=g.get(p['indices']).reshape(-1,3);J=g.get(b['JOINTS_0']);W=g.get(b['WEIGHTS_0']);uv=g.get(b['TEXCOORD_0']);gr=list(islands(P,F));names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
 assert len(P)==K['points'];which=np.zeros(len(P),int)
 for k,q in enumerate(gr):which[q]=k
 remove=np.isin(which,K['remove']);capm=which==K['cap'];keep=~remove;hid=np.isin(which,(22,65))&(P[:,1]>3.75) if who=='Girl' else np.zeros(len(P),bool);faces=(keep.cumsum()-1)[F[keep[F].all(1)&~hid[F].all(1)]];C=np.ones_like(P);C[capm]=K['dye'];Q=P.copy();Q[capm]=(P[capm]-[0,18.5,0])*[.965,.985,.965]+[0,18.5,0]
 for i in K['legs'][:2]:      # legs and seat a little thinner under the cloth: walking, a knee came through her skirt and his trousers through the tunic (so in the old models too)
  q=which==i;ax=np.median(P[q][:,[0,2]],0);f=1-K['legs'][3]*smooth(3.9,5.2,P[q,1]);Q[q,0]=ax[0]+(P[q,0]-ax[0])*f;Q[q,2]=ax[1]+(P[q,2]-ax[1])*f
 q=which==K['legs'][2];Q[q,0]*=.86;Q[q,2]=-.4+(P[q,2]+.4)*.80
 if who=='Girl':      # her boot tops touched the hem of the skirt from inside
  for q in gr:
   if len(q) in(90,110) and 3.9<P[q][:,1].max()<4.3 and P[q][:,1].min()>.2:ax=np.median(P[q][:,[0,2]][P[q][:,1]>2.6],0);f=1-.20*smooth(2.3,3.5,P[q,1]);Q[q,0]=ax[0]+(P[q,0]-ax[0])*f;Q[q,2]=ax[1]+(P[q,2]-ax[1])*f
 if who=='Girl':bow=np.isin(which,(31,55,56));Q[bow]=(P[bow]-[0,20.8,-2.2])*1.12+[0,21.45,-2.35]      # it sits ON the drawn-up hair
 exec(DUKE[DUKE.index('def packed('):DUKE.index('body=packed(')]);A_=[Q[keep],N[keep],C[keep],J[keep],W[keep],uv[keep]]
 if who=='Boy':
  shirt=np.where((which==29)[keep])[0];Y=A_[0][shirt,1];az=np.arctan2(A_[0][shirt,0],A_[0][shirt,2]+.3);old=A_[5][shirt,1].copy();new=old.copy()      # the shadow of the old cords was painted into the cloth
  for i in np.where((Y>9.3)&(Y<12.4))[0]:
   v=[np.average(old[r],weights=np.exp(-(((az[r]-az[i]+np.pi)%(2*np.pi)-np.pi)/.22)**2)+1e-9) for r in((Y>8.4)&(Y<=9.3),(Y>=12.4)&(Y<12.9))];h=(Y[i]-9.3)/3.1;new[i]=v[0]*(1-h)+min(v[1],.45)*h
  A_[5]=A_[5].copy();A_[5][shirt,1]=new;*A_,faces=woven(*A_,faces,set(shirt.tolist()),((9.92,10.44),(11.12,11.64)),.304)
 V_,N_,C2,J_,W_,U_=A_;body=packed(V_,N_,C2,J_,W_,faces,0,U_)
 k=DUKE.index('pts=[];cols=[];tri=[]');code=DUKE[k:DUKE.index('for s in [-1,1]:',k)];c=[str(v) for v in K['c']]
 exec(code.replace('[.025,.036,.074]',c[0]).replace('[.128,.162,.235]',c[1]).replace('[.413,.51,.63]',c[2]).replace('[.88,.925,1]',c[3]).replace('glint=.89','glint=%g'%K['glint']))
 K['cut'](lock,big(P[capm]));nt=len(pts)
 if who=='Girl':tail(lock)
 P2=small(np.array(pts));F2=np.array(tri);u,v,w=P2[F2].transpose(1,0,2);nf=unit(np.cross(v-u,w-u));N2=np.zeros_like(P2)
 for i in F2.T:np.add.at(N2,i,nf)
 N2=unit(N2);bone=np.zeros((len(P2),4),np.uint8);bone[:,0]=names.index('Head');weight=np.zeros((len(P2),4),'f');weight[:,0]=1.
 if who=='Girl':      # the tail swings as the old one did: each new point takes the bones of the nearest old one
  old=np.where(np.isin(which,(26,32,37,40)))[0]
  for i in range(nt,len(P2)):q=old[np.argmin(((P[old]-P2[i])**2).sum(1))];bone[i]=J[q];weight[i]=W[q]
 j['materials'].append({'name':'Chestnut','doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.59}})
 m['primitives']=[body,packed(P2,N2,cols,bone,weight,F2,1)];g.save(who+'.glb');print(who,sum(g.get(t['indices']).size//3 for t in m['primitives']),'triangles')

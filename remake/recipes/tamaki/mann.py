# The men of the villages in the new look (rules: remake/MODELING_LESSONS.md 'Adult village and town residents', after dorf_mix04 of Codex).  mann.py WHO ..   Body of Man_Brown (9458 points, 90 parts): Man_Brown, Man_Blue, Sailor; the Cook has a scarf and more cloth (9802 points, 92 parts).
from pathlib import Path
import sys
DUKE=Path('../duke_mix03/duke.py').read_text()
exec(DUKE.split('orig=root')[0])
from scipy.interpolate import CubicSpline as CS,PchipInterpolator as PC
OLD=Path.home()/'.landstalker_remake/assets/game/near/townsfolk'
SRC=Path('../sicherung/dorf_alt')
BODY=dict(points=9458,cap=(49,710),skin=(78,2060),brow=(15,80),lip=(33,41),fringe=(29,31,35,45,54,60),neck=(48,),lace=(16,19,70,75),inset=(42,50,63))
COOK=dict(points=9802,cap=(49,712),skin=(79,2064),brow=(16,81),lip=(32,41),fringe=(29,31,34,45,55,61),neck=(48,),lace=(17,19,72,76),inset=(42,50,64))
HAIR={}      # dark, middle, light, glint (linear) and the cut
HAIR['Man_Brown']=dict(c=([.022,.007,.003],[.090,.029,.009],[.168,.060,.020],[.46,.23,.10]),glint=.42)
def fringe_brown(lock):      # parted on his right, full and a little uneven over the brow, no sweep: a quiet working man
 lock([(-2.0,30.7,3.0,.14,.12),(-.2,31.6,3.6,1.18,.76),(2.3,30.5,4.2,1.25,.78),(3.5,28.8,3.75,.98,.68),(4.05,27.3,3.1,.52,.42),(4.0,26.3,2.9,.015,.015)],(.25,.35,1),B=10,L=16,shine=.40)
 lock([(-1.85,30.5,3.5,.14,.12),(-.15,30.6,4.6,1.04,.62),(1.5,29.2,5.02,.98,.60),(2.25,27.9,4.75,.56,.42),(2.45,27.05,4.5,.012,.01)],(.1,.2,1),B=10,L=14,shine=.46,tone=.06)
 lock([(-1.8,30.35,3.8,.14,.12),(-1.25,29.9,4.8,.80,.50),(-.75,28.6,5.12,.76,.46),(-.45,27.5,5.02,.36,.28),(-.6,26.95,4.92,.012,.01)],(0,.12,1),B=9,L=12,shine=.47,tone=.09)
 lock([(-2.0,30.4,3.5,.12,.10),(-2.45,29.9,4.3,.70,.48),(-2.75,28.7,4.5,.74,.48),(-2.6,27.7,4.4,.40,.30),(-2.25,27.0,4.4,.012,.01)],(-.12,.16,1),B=10,L=13,shine=.45,tone=.05)
 lock([(-2.1,30.6,2.9,.12,.10),(-3.2,30.0,3.5,.86,.52),(-3.95,28.6,3.4,.92,.58),(-4.2,27.2,3.0,.56,.42),(-4.0,26.1,2.9,.015,.015)],(-.35,.28,1),B=10,L=14,shine=.42)
 for s in (-1,1):
  lock([(-1.9,31.2,1.4,.12,.1),((1.2 if s>0 else -2.6),(32.2 if s>0 else 31.35),1.9,1.2 if s>0 else .8,.64 if s>0 else .42),(s*3.5,30.9,2.1,1.25,.70),(s*4.65,29.0,1.75,.98,.60),(s*5.05,27.4,1.55,.42,.32),(s*5.0,26.7,1.55,.015,.013)],(s*.6,.5,.7),B=10,L=15,tone=-.03,shine=.38)
  lock([(s*4.0,29.2,2.4,.3,.22),(s*4.55,27.9,2.45,.80,.46),(s*4.5,26.4,2.3,.62,.40),(s*4.38,25.0,2.1,.015,.013)],(s,.05,.4),B=9,L=11,tone=-.07,shine=.3)
HAIR['Man_Brown']['cut']=fringe_brown
def crown(lock,part,tone=-.03,shine=.38,low=0):      # from the parting over both sides to the ears
 for s in (-1,1):
  far=1.2 if s*part<0 else .75
  lock([(part,31.4,1.4,.12,.1),(part*.35+s*1.9,32.1 if far>1 else 31.4,1.9,1.15*far**.5,.60*far**.5),(s*3.5,30.8-low,2.0,1.22,.66),(s*4.65,29.0-low,1.6,.98,.58),(s*5.05,27.4,1.4,.42,.32),(s*5.0,26.7,1.4,.015,.013)],(s*.6,.5,.7),B=10,L=15,tone=tone,shine=shine)
def cut_blue(lock):      # young, combed up and over to his left, one lock has come loose
 lock([(-3.2,28.7,3.9,.16,.12),(-2.2,30.6,4.6,.95,.60),(-.2,31.85,4.4,1.15,.72),(2.2,31.6,3.5,1.1,.70),(4.0,30.5,2.7,.6,.45),(5.05,30.5,2.2,.015,.013)],(-.1,.75,.6),B=10,L=17,shine=.42)
 lock([(-1.7,28.6,4.7,.14,.12),(-.4,30.1,5.2,.92,.55),(1.5,30.5,4.75,1.02,.60),(3.2,29.6,3.95,.82,.52),(4.35,28.5,3.3,.35,.30),(4.95,28.3,2.9,.015,.013)],(0,.6,.8),B=10,L=16,shine=.45,tone=.06)
 lock([(.3,28.5,4.9,.12,.10),(1.5,29.2,5.05,.74,.45),(2.95,28.85,4.45,.78,.48),(3.95,27.6,3.75,.46,.36),(4.15,26.6,3.2,.012,.01)],(.1,.45,.9),B=9,L=13,shine=.48,tone=.03)
 lock([(-1.35,29.1,4.8,.12,.10),(-1.65,29.2,5.2,.46,.30),(-1.35,28.0,5.3,.38,.28),(-.75,27.3,5.12,.012,.01)],(0,.1,1),B=8,L=10,shine=.5,tone=.09)
 lock([(-2.8,29.7,3.5,.18,.14),(-4.0,29.2,3.0,.88,.55),(-4.45,27.7,2.7,.82,.50),(-4.4,26.3,2.4,.36,.28),(-4.25,25.5,2.3,.012,.01)],(-.8,.2,.55),B=9,L=13,tone=-.05,shine=.38)
 crown(lock,-1.9)
 lock([(4.0,29.2,2.6,.25,.2),(4.55,27.9,2.6,.72,.44),(4.45,26.5,2.4,.5,.36),(4.3,25.5,2.2,.013,.012)],(1,.05,.4),B=9,L=10,tone=-.07,shine=.3)
def cut_sailor(lock):      # weathered: parted near the middle, two thick waves fall to the temples and turn up in the wind, whiskers before the ears (laid back as a tuft it read as a toothed pompadour, user 2026-12-28)
 for s,k in ((-1,1.),(1,.93)):
  lock([(.35,30.8,3.2,.14,.12),(.35+s*1.15,31.25,4.15,1.05,.56),(s*2.75,30.45,4.0,1.10*k,.60),(s*4.1,28.9,3.05,.92*k,.54),(s*4.7,27.4,2.3,.50,.36),(s*5.25,26.75,1.9,.015,.013)],(s*.35,.6,.7),B=10,L=17,shine=.42)
  lock([(.35,30.3,3.9,.12,.10),(.35+s*.85,30.15,4.85,.78*k,.44),(s*2.1,29.45,4.8,.84*k,.46),(s*3.25,28.25,4.15,.58,.38),(s*4.0,27.35,3.7,.013,.012)],(s*.2,.4,.9),B=9,L=14,shine=.46,tone=.05)
  lock([(s*4.1,28.2,2.4,.30,.2),(s*4.40,26.8,2.35,.68,.36),(s*4.30,25.3,2.25,.56,.30),(s*4.10,24.2,2.3,.36,.20),(s*3.95,23.5,2.45,.013,.012)],(s,.03,.35),B=9,L=12,tone=-.09,shine=.2)
 crown(lock,.35)
def cut_cook(lock):      # neat, parted high on his left, combed over; nothing falls into the soup
 lock([(2.2,30.7,3.3,.14,.12),(.8,31.1,4.3,1.05,.54),(-1.2,30.3,4.7,1.1,.54),(-3.0,29.0,4.05,.88,.50),(-4.15,27.7,3.25,.42,.32),(-4.45,26.9,2.8,.015,.013)],(-.1,.5,.85),B=10,L=16,shine=.40)
 lock([(2.1,30.2,3.8,.12,.10),(.9,29.9,4.9,.78,.44),(-.7,29.1,5.1,.78,.42),(-2.2,28.3,4.75,.52,.35),(-3.15,27.7,4.25,.012,.01)],(0,.4,.9),B=9,L=13,shine=.45,tone=.05)
 lock([(2.35,30.5,3.3,.12,.10),(3.4,30.0,3.4,.80,.48),(4.2,28.6,2.95,.82,.50),(4.42,27.2,2.6,.38,.30),(4.35,26.4,2.5,.012,.01)],(.6,.3,.7),B=9,L=12,shine=.4)
 crown(lock,2.0,low=.25)
 for s in (-1,1):lock([(s*4.05,28.9,2.3,.25,.2),(s*4.6,27.7,2.2,.70,.40),(s*4.5,26.4,2.05,.5,.34),(s*4.38,25.4,1.95,.013,.012)],(s,.05,.4),B=9,L=10,tone=-.07,shine=.3)
HAIR['Man_Blue']=dict(c=([.045,.019,.006],[.170,.078,.022],[.330,.165,.048],[.78,.52,.24]),glint=.50,cut=cut_blue)
HAIR['Sailor']=dict(c=([.050,.012,.003],[.180,.043,.008],[.320,.090,.017],[.74,.32,.10]),glint=.45,cut=cut_sailor)
HAIR['Cook']=dict(c=([.018,.003,.003],[.070,.012,.009],[.150,.034,.026],[.38,.14,.11]),glint=.40,cut=cut_cook)
#            jaw kept wider, slope of the brows, how much slimmer the body gets
LOOK={'Man_Brown':(.046,-.10,1.),'Man_Blue':(.062,-.03,1.08),'Sailor':(.040,-.15,.86),'Cook':(.010,.04,.55)}
def rear(lock,cap,rng,top=True):      # layers over the back of the head from the crown down to the nape, laid on the cap
 C=np.array([0,26.4,.2]);D=cap-C;R=np.linalg.norm(D,axis=1);U=D/R[:,None]
 def at(az,ph,up):
  u=np.array([np.sin(ph)*np.sin(az),np.cos(ph),np.sin(ph)*np.cos(az)]);near=R[U@u>.975];return C+u*((np.percentile(near,80) if len(near) else 5.)+up)
 def layer(azs,p0,p1,wide,thick,sw,tone,shine):
  for i,az in enumerate(azs):
   az+=rng.uniform(-.05,.05);e=p1+rng.uniform(-.06,.10);turn=sw*np.sign(np.pi-az+1e-6);path=[]
   for h,w,d in ((0,.08,.10),(.22,.72,.8),(.52,1,1),(.8,.62,.7),(1,.012,.02)):path.append((*at(az+turn*np.sin(h*2.6)*h,p0+(e-p0)*h,.04+.20*h**3),wide*w,thick*d))
   o=np.array([np.sin(az),.25,np.cos(az)]);lock(path,tuple(o),B=9,L=12,tone=tone+.04*(i%2),shine=shine)
 layer(np.linspace(1.75,4.53,7),1.25,2.12,1.18,.50,.12,-.13,.2)
 layer(np.linspace(1.62,4.66,7),.70,1.72,1.25,.50,.16,-.06,.25)
 if top:layer(np.linspace(1.50,4.78,7),.10,1.18,1.25,.48,.20,.0,.45)
for who in sys.argv[1:]:
 SRC.mkdir(parents=True,exist_ok=True)
 if not (SRC/(who+'.glb')).exists():(SRC/(who+'.glb')).write_bytes((OLD/(who+'.glb')).read_bytes())
 orig=SRC/(who+'.glb');g=Glb(orig);j=g.j;m=j['meshes'][0];p=m['primitives'][0];b=p['attributes']
 P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float);F=g.get(p['indices']).reshape(-1,3);J=g.get(b['JOINTS_0']);W=g.get(b['WEIGHTS_0'])
 gr=list(islands(P,F));B0=COOK if who=='Cook' else BODY;jaw,slope,slim=LOOK[who];assert len(P)==B0['points'] and all(len(gr[B0[q][0]])==B0[q][1] for q in('cap','skin')),(who,len(P),len(gr))
 which=np.zeros(len(P),int)
 for k,q in enumerate(gr):which[q]=k
 def sel(*ids):return np.isin(which,ids)
 head=np.isin(J[:,0],[2,3]);cap,skin,brow,lip,remove=sel(B0['cap'][0]),sel(B0['skin'][0]),sel(*B0['brow']),sel(*B0['lip']),sel(*B0['fringe'])
 lid=(J[:,0]==3)[:,None]*np.array([.0,.785,-.608]);fit=np.array([.754,.788,.738])
 def size(p):return (p-[0,20.2,.3])*fit+[0,20.60,.43]
 def model(p):
  x,y,z=(p-lid).T;a=abs(x);X,Y,Z=x.copy(),y.copy(),z.copy();f=smooth(1.05,3.37,z)*(head&~(cap|remove))
  def G(u,v,w,h):return np.exp(-((a-u)/w)**2-((y-v)/h)**2)
  X-=x*f*(jaw*smooth(24.68,21.7,y)+.006*G(2.89,23.41,1.14,.95))                     # jaw a little broader than the red-haired one's
  Z+=f*(.085*G(2.23,24.27,1.19,.73)-.040*G(2.4,23.15,1.14,.91)-.081*G(1.67,25.62,1.24,.62)+.12*G(1.39,26.36,1.41,.49))
  Y+=skin*(.39*smooth(22.8,20.3,y)*smooth(3.47,1.47,z))
  X-=x*.075*G(2.33,21.21,1.65,.91)*f;X+=x*.086*G(.87,20.65,1.04,.78)*f;Y-=.18*G(.68,20.72,1.23,.65)*f;Z-=.117*G(.14,20.61,1.4,.74)*f
  bridge=G(.02,24.07,.82,1.25)*smooth(4.2,5.1,z)*f;X-=x*.13*bridge;Z-=bridge*.25;Y+=bridge*.129
  e=f*smooth(.28,.72,a)*smooth(3.67,2.77,a)*np.exp(-((y-25.3)/1.21)**4);Y+=e*(.126*(y-25.28)+.057*(a-1.7))
  Y[brow]+=.05+slope*(a[brow]-1.52);Y[lip]-=.010*x[lip]+.036*(x[lip]**2);X[lip]*=1.09;Z[brow]+=.068
  X[cap]*=.95-.07*smooth(30,26.2,y[cap]);Y[cap]+=.69*smooth(1.48,4.27,z[cap])*smooth(30.04,27.28,y[cap]);Z[cap]-=.295*smooth(1.1,4.7,z[cap])
  U=np.column_stack([X,Y,Z]);V=size(U)+lid;U[head]=V[head];q=~head
  U[q,0]*=.946-.08*smooth(18.9,21.8,y[q]);U[q,2]*=.92;U[q,1]+=.22*smooth(18.2,21.9,y[q])
  narrow=.054+.033*smooth(7.,16.8,y)-.023*smooth(18.9,20.36,y);depth=.044+.017*smooth(9,17,y)
  U[q,0]*=1-slim*narrow[q];U[q,2]*=1-slim*depth[q];U[q,1]-=.32*smooth(2.,5.6,a[q])*smooth(12,18,y[q])
  q=sel(*B0['lace']);U[q,2]-=.16
  q=sel(*B0['neck']);U[q,0]=.729*x[q];U[q,2]=.754*z[q]+.28+.18*smooth(18.9,20.8,y[q])
  q=sel(*B0['inset']);U[q,2]+=.038
  return U
 Q=model(P);jac=np.stack([(model(P+e)-model(P-e))/.002 for e in .001*np.eye(3)],1);normals=unit(np.linalg.solve(jac,N[:,:,None])[:,:,0])
 x,y,z=P.T;C=np.ones_like(P)
 tone=smooth(2.15,3.68,z)*(.21*np.exp(-((abs(x)-1.9)/1.27)**2-((y-25.89)/.58)**2)+.040*np.exp(-((abs(x)-2.89)/.81)**2-((y-23.19)/1.15)**2)+.074*np.exp(-((y-22.01)/.36)**2))
 C[skin]-=tone[skin,None]*[.62,1.18,1.19];C[cap]=[.80,.78,.76];C[brow]=[.72,.69,.66]
 keep=~remove;assert np.all(remove[F]==remove[F[:,0:1]]);faces=(keep.cumsum()-1)[F[keep[F].all(1)]]
 exec(DUKE[DUKE.index('def packed('):DUKE.index('body=packed(')])
 body=packed(Q[keep],normals[keep],C[keep],J[keep],W[keep],faces,0,g.get(b['TEXCOORD_0'])[keep])
 k=DUKE.index('pts=[];cols=[];tri=[]');code=DUKE[k:DUKE.index('for s in [-1,1]:',k)];h=HAIR[who];c=[str(v) for v in h['c']]
 exec(code.replace('[.025,.036,.074]',c[0]).replace('[.128,.162,.235]',c[1]).replace('[.413,.51,.63]',c[2]).replace('[.88,.925,1]',c[3]).replace('glint=.89','glint=%g'%h['glint']))
 h['cut'](lock);rear(lock,P[cap]*[.93,1,1],np.random.default_rng(5+len(who)))
 P2=size(np.array(pts));F2=np.array(tri);u,v,w=P2[F2].transpose(1,0,2);nf=unit(np.cross(v-u,w-u));N2=np.zeros_like(P2)
 for i in F2.T:np.add.at(N2,i,nf)
 N2=unit(N2);bone=np.zeros((len(P2),4),np.uint8);bone[:,0]=2;weight=np.zeros((len(P2),4),'f');weight[:,0]=1.
 j['materials'].append({'name':'Chestnut','doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.59}})
 m['primitives']=[body,packed(P2,N2,cols,bone,weight,F2,1)]
 def measure(obj):
  tmp=copy.deepcopy(obj);tmp.save=lambda path:None;pose(tmp,who,'');y=np.concatenate([tmp.get(t['attributes']['POSITION'])[:,1] for t in tmp.j['meshes'][0]['primitives']]);return float(y.max()-y.min())
 r=j['scenes'][0]['nodes'][0];assert not any(c['target']['node']==r for a in j['animations'] for c in a['channels'])
 j['nodes'][r]['scale']=[32./measure(g)]*3;assert abs(measure(g)-32)<.0001
 dst=who+'.glb';g.save(dst);a,b2=Glb(orig),Glb(dst)
 for c,c2 in zip(a.j['animations'],b2.j['animations'],strict=True):
  assert c['name']==c2['name'] and c['channels']==c2['channels']
  for s,t in zip(c['samplers'],c2['samplers'],strict=True):
   for key in ['input','output']:assert np.array_equal(a.get(s[key]),b2.get(t[key]))
 for part in b2.j['meshes'][0]['primitives']:
  A=part['attributes'];n=len(b2.get(A['POSITION']));assert b2.get(part['indices']).max()<n
  for k in A:d=b2.get(A[k]);assert len(d)==n and np.isfinite(d).all()
 print(who,'32 high,',sum(b2.get(t['indices']).size//3 for t in b2.j['meshes'][0]['primitives']),'triangles')

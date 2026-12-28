"""Woman_Blond (107) and Woman_Brown (79) in the new look: body, neck and bodice as Codex built Woman_Red (../dorf_mix04/art.py), the cuts of the hair are ours.   frau.py Woman_Blond Woman_Brown  -> WHO.glb, then nach.py"""
import sys
from pathlib import Path
ART=Path('../dorf_mix04/art.py').read_text();SRCDIR=Path('../sicherung/dorf_alt').resolve()
exec(ART[:ART.index("for who in ('Man_Red'")])
# parts of Woman_Red -> parts of Woman_Brown (same body, other hair; matched by place and size)
BROWN={0:0,20:17,21:18,28:23,37:31,39:33,41:35,50:44,51:45,65:57,67:81,70:74,77:67,81:71,84:77,85:75,86:76,55:48}
C_={'Woman_Blond':dict(map=None,remove=(23,36,38,60,64,66),mane=(7,14,16,19,25,32,47,48,69,71,87,92),cap=(.97,.92,.86),
      c=([.250,.098,.006],[.640,.290,.022],[.880,.540,.090],[1.,.86,.46]),glint=.62),
    'Woman_Brown':dict(map=BROWN,remove=(30,32,41,58,60,63,10,40,56),mane=(),cap=(.95,.80,.66),
      c=([.160,.022,.008],[.400,.092,.013],[.600,.200,.050],[.95,.56,.28]),glint=.55)}
def cut_blond(lock):      # parted a little to her left, two long soft curtains that fall over the shoulders in front
 t=.7
 lock([(t,31.1,2.9,.18,.16),(-.5,31.75,3.6,1.15,.85),(-2.25,30.75,4.35,1.25,.80),(-3.6,28.7,3.9,1.0,.72),(-4.2,26.4,3.1,.84,.60),(-4.05,24.1,2.8,.58,.44),(-3.45,22.5,3.2,.30,.25),(-3.2,21.6,3.6,.014,.01)],(-.25,.33,1),L=22,B=12,tone=.05,shine=.36)
 lock([(t,31.1,2.9,.18,.16),(1.75,31.45,3.6,1.02,.80),(3.0,30.2,4.1,1.08,.76),(3.95,28.2,3.5,.98,.70),(4.35,25.8,2.8,.92,.62),(4.3,23.0,2.65,.84,.56),(4.15,20.3,3.0,.68,.48),(4.7,18.2,3.35,.38,.30),(5.5,17.2,3.2,.014,.01)],(.3,.33,1),L=26,B=12,tone=.03,shine=.38)
 lock([(t-.05,30.55,3.9,.18,.15),(-.4,30.15,4.95,.86,.58),(-1.75,29.0,4.95,.80,.54),(-2.8,27.6,4.5,.50,.38),(-3.35,26.5,4.05,.012,.01)],(-.1,.3,1),L=15,B=10,tone=.07,shine=.48)
 lock([(t+.05,30.55,3.9,.18,.15),(1.5,30.0,4.85,.76,.54),(2.5,28.8,4.6,.66,.47),(3.15,27.5,4.2,.40,.32),(3.55,26.6,3.8,.012,.01)],(.15,.3,1),L=14,B=10,tone=.06,shine=.48)
 lock([(t-.2,30.2,4.2,.13,.12),(.2,29.4,5.08,.42,.30),(-.35,28.3,5.18,.32,.25),(-.8,27.25,4.95,.012,.01)],(0,.1,1),L=11,B=9,shine=.5,tone=.09)
 for s in (-1,1):
  lock([(t,31.2,1.5,.33,.28),(s*2.1+.2,31.55,2.2,1.30,.78),(s*4.1,29.8,1.7,1.36,.94),(s*4.75,27.3,1.35,1.22,.78),(s*4.7,24.6,1.2,1.08,.70),(s*4.85,21.8,1.2,.80,.58),(s*5.0,19.3,1.0,.014,.01)],(s*.69,.28,.93),L=20,B=10,shine=.34,tone=-.03)
  lock([(s*4.32,28.93,.35,.27,.25),(s*4.95,26.53,-.01,1.12,.72),(s*5.1,23.8,-.4,.98,.66),(s*5.35,21.0,-.4,.71,.52),(s*5.2,18.9,-.1,.012,.01)],(s,.1,.36),B=9,L=13,tone=-.10)
def cut_brown(lock):      # after the original (user 2026-12-28: no hair band there): parted, two big rolls beside the face, all of it gathered low in the nape to a wound knot
 C=np.array([0,26.4,.2]);D=P[cap]*[.95,1,1]-C;R=np.linalg.norm(D,axis=1);U=D/R[:,None]
 def at(u,up):u=u/np.linalg.norm(u);near=R[U@u>.97];return C+u*((np.percentile(near,85) if len(near) else 5.)+up)
 bun=np.array([0,-.52,-1.]);bun/=np.linalg.norm(bun)
 def back(az,ph,w,th,tone,shine,lift=0):
  a=np.array([np.sin(ph)*np.sin(az),np.cos(ph),np.sin(ph)*np.cos(az)]);om=np.arccos(a@bun);path=[]
  for h,k in ((0,.35),(.16,.9),(.42,1),(.72,.85),(1,.35)):u=(np.sin((1-h)*om)*a+np.sin(h*om)*bun)/np.sin(om);path.append((*at(u,.30+.16*np.sin(h*3)+lift),w*k,th*k))
  o=(np.sin(.5*om)*(a+bun))/np.sin(om);lock(path,tuple(o),B=10,L=18,tone=tone,shine=shine)
 for i,az in enumerate(np.linspace(-1.5,1.5,9)):back(az,.62+.10*abs(az),1.30,.56,-.03+.06*(i%2),.38,.10*(i%2))
 for s in (-1,1):
  back(s*.92,1.22,1.2,.50,-.05,.28,-.06);back(s*1.22,.98,1.25,.54,-.02,.36,.08);back(s*1.30,1.30,1.25,.54,-.05,.34);back(s*1.55,1.62,1.15,.50,-.08,.30,.05);back(s*1.9,1.95,1.0,.44,-.10,.25);back(s*2.25,2.2,.85,.38,-.13,.2)
 t=-1.1
 lock([(t,30.95,3.0,.18,.15),(-2.1,30.75,4.05,1.05,.70),(-3.4,29.4,4.0,1.18,.74),(-4.3,27.4,3.0,1.02,.64),(-4.65,25.5,1.9,.80,.52),(-4.4,24.2,.6,.45,.34),(-4.0,23.5,-.6,.014,.012)],(-.35,.35,1),B=12,L=22,shine=.42,tone=.03)
 lock([(t+.05,30.95,3.0,.18,.15),(.4,31.35,4.2,1.15,.76),(2.35,30.4,4.5,1.28,.78),(3.85,28.6,3.75,1.15,.70),(4.6,26.5,2.6,.92,.58),(4.65,24.8,1.2,.56,.42),(4.1,23.7,-.3,.014,.012)],(.3,.4,1),B=12,L=24,shine=.42,tone=.05)
 lock([(t+.1,30.5,3.9,.14,.12),(.1,30.0,5.0,.80,.50),(1.7,28.9,4.95,.74,.46),(2.9,27.6,4.4,.44,.32),(3.5,26.7,3.9,.012,.01)],(.12,.25,1),B=10,L=14,shine=.5,tone=.08)
 lock([(t-.1,30.5,3.9,.14,.12),(-1.95,29.8,4.75,.62,.42),(-2.8,28.6,4.55,.52,.36),(-3.35,27.3,4.05,.012,.01)],(-.2,.2,1),B=9,L=12,shine=.5,tone=.07)
 q=at(bun,.35)+[0,0,-.1]      # the knot: a rope of hair wound twice, its end hangs out
 wind=[(q[0]+(1.35-1.15*h)*np.sin(-1.2+h*11.4),q[1]+(1.2-1.02*h)*np.cos(-1.2+h*11.4),q[2]-.3-1.05*h,(.35 if h==0 else .84-.2*h),(.3 if h==0 else .74-.16*h)) for h in np.linspace(0,1,15)]
 lock(wind,(0,0,-1),B=10,L=56,shine=.42,tone=.02);lock([(q[0]+1.5*np.sin(a),q[1]+1.35*np.cos(a),q[2]+.2,.58,.48) for a in np.linspace(.4,6.5,12)],(0,0,-1),B=9,L=36,shine=.3,tone=-.08)
 lock([(q[0]+.7,q[1]-.7,q[2]-.4,.3,.25),(q[0]+1.35,q[1]-1.5,q[2]-.5,.42,.32),(q[0]+1.75,q[1]-2.2,q[2]-.35,.3,.22),(q[0]+2.25,q[1]-2.5,q[2]-.2,.012,.01)],(.3,0,-1),B=8,L=10,shine=.4)
CUT={'Woman_Blond':cut_blond,'Woman_Brown':cut_brown}
a=ART.index("  code=src[src.index('pts=[]") if "  code=src[src.index('pts=[]" in ART else ART.index(" code=src[src.index('pts=[]");body_code=ART[ART.index(" female=who.startswith"):a]
def rep(x,y):
 global body_code
 assert body_code.count(x)>=1,x
 body_code=body_code.replace(x,y)
rep("orig=root/('remake/models/game/near/townsfolk/'+who+'.glb')","orig=SRCDIR/(who+'.glb');K=C_[who]")
rep("def sel(*ids):return np.isin(which,ids)","def part(k):return k if K['map'] is None else K['map'][k]\n def sel(*ids):return np.isin(which,[part(k) for k in ids])\n def raw(*ids):return np.isin(which,ids)")
rep("np.isin(J[:,0],[2,3,4] if female else [2,3])","np.isin(J[:,0],[names.index(n) for n in('Head','Lids','Mane') if n in names])")
rep("mane=sel(7,14,16,19,25,32,47,48,69,71,87,92) if female else np.zeros(len(P),bool)","mane=raw(*K['mane'])")
rep("remove=sel(23,36,38,60,64,66)","remove=raw(*K['remove'])")
rep("C[cap|mane]=[.99,.84,.9]","C[cap|mane]=K['cap']")
rep("C[sel(20,85)]=[1,.9,.79]","pass");rep("C[sel(0,67,81)]=[.89,.965,1.]","pass")
rep("assert len(boundary)==31 and abs(phi[0])<.01","assert 24<len(boundary)<40 and abs(phi[0])<.2,(len(boundary),phi[0])")
rep("uv[gr[slot][0],0]","uv[gr[part(slot)][0],0]")
lines=[l[1:] if l.startswith(' ') else l for l in body_code.split('\n')];body_code='\n'.join(lines)
for who in sys.argv[1:]:
 G_=globals();exec(body_code,G_)
 k=src.index('pts=[];cols=[];tri=[]');code=src[k:src.index('for s in [-1,1]:',k)];c=[str(v) for v in K['c']]
 exec(code.replace('[.025,.036,.074]',c[0]).replace('[.128,.162,.235]',c[1]).replace('[.413,.51,.63]',c[2]).replace('[.88,.925,1]',c[3]).replace('glint=.89','glint=%g'%K['glint']),G_)
 CUT[who](lock)
 H=np.array(pts);P2=size(H);F2=np.array(tri)
 def normal(P2,F2):
  u,v,w=P2[F2].transpose(1,0,2);nf=unit(np.cross(v-u,w-u));N2=np.zeros_like(P2)
  for i in F2.T:np.add.at(N2,i,nf)
  return unit(N2)
 def onhead(n):
  bone=np.zeros((n,4),np.uint8);bone[:,0]=2;weight=np.zeros((n,4),'f');weight[:,0]=1.;return bone,weight
 j['materials'].append({'name':'Chestnut','doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.59}})
 prims=[body,packed(P2,normal(P2,F2),cols,*onhead(len(P2)),F2,1)]
 m['primitives']=prims
 def measure(obj):
  tmp=copy.deepcopy(obj);tmp.save=lambda path:None;pose(tmp,who,'');y=np.concatenate([tmp.get(t['attributes']['POSITION'])[:,1] for t in tmp.j['meshes'][0]['primitives']]);return float(y.max()-y.min())
 r_=j['scenes'][0]['nodes'][0];j['nodes'][r_]['scale']=[32./measure(g)]*3;assert abs(measure(g)-32)<1e-3
 g.save(who+'.glb');print(who,'32 high,',sum(g.get(t['indices']).size//3 for t in m['primitives']),'triangles')

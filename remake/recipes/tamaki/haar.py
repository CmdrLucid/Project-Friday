"""New hair for figures whose body and face stay: Old_Woman (63), Shopkeeper (51), Lara (118).   haar.py NAME ..  -> NAME.glb, then nach.py (not the old woman)
The cuts are drawn in the measures of an adult head as in mann.py; `head` = where eye line, size and depth of the figure's own head are.  After the sprites (graphics $47, $57, $64) and, Lara, the drawing of the manual."""
import sys
from pathlib import Path
exec(Path('../duke_mix03/duke.py').read_text().split('orig=root')[0])
from scipy.interpolate import CubicSpline as CS,PchipInterpolator as PC
DUKE=Path('../duke_mix03/duke.py').read_text();SRC=Path('../sicherung/dorf_alt');M_=Path('mann.py').read_text();exec(M_[M_.index('def rear('):M_.index('for who in sys.argv')])
def tube(path,r,closed=False,B=8):      # an even wire along points
 q=np.array(path,float);n=len(q);t=unit(np.roll(q,-1,0)-np.roll(q,1,0)) if closed else unit(np.gradient(q,axis=0));o=np.cross(t,[0,1.,0]);bad=np.linalg.norm(o,axis=1)<.3;o[bad]=np.cross(t[bad],[1.,0,0]);o=unit(o)
 for k in range(1,n):o[k]=o[k-1]-t[k]*(o[k-1]@t[k]);o[k]/=np.linalg.norm(o[k])
 c=np.cross(t,o);a=np.arange(B)*2*np.pi/B;N_=(o[:,None]*np.cos(a)[None,:,None]+c[:,None]*np.sin(a)[None,:,None]);V=q[:,None]+N_*r;T=[]
 for k in range(n if closed else n-1):
  for b in range(B):i=k*B+b;j=k*B+(b+1)%B;m_=((k+1)%n)*B;T+=[(i,j,m_+(b+1)%B),(i,m_+(b+1)%B,m_+b)]
 V=V.reshape(-1,3);N_=N_.reshape(-1,3);T=np.array(T);u,v,w=V[T].transpose(1,0,2)
 if (np.cross(v-u,w-u)*N_[T].mean(1)).sum()<0:T=T[:,::-1]
 return V,N_,T
class Head:      # the round of the head, for locks that lie on it
 def __init__(s,cap):s.C=np.array([0,26.4,.2]);D=cap-s.C;s.R=np.linalg.norm(D,axis=1);s.U=D/s.R[:,None]
 def at(s,u,up):u=np.asarray(u,float);u=u/np.linalg.norm(u);near=s.R[s.U@u>.97];return s.C+u*((np.percentile(near,85) if len(near) else 5.)+up)
 def way(s,a,b,up,lift=.14):return lambda h:s.at((np.sin((1-h)*np.arccos(np.clip(a@b,-1,1)))*a+np.sin(h*np.arccos(np.clip(a@b,-1,1)))*b),up+lift*np.sin(h*3))
def ray(az,ph):return np.array([np.sin(ph)*np.sin(az),np.cos(ph),np.sin(ph)*np.cos(az)])
def comb(lock,H,a,b,w,th,up=.2,tone=0.,shine=.36,prof=((0,.3),(.16,.9),(.42,1),(.74,.8),(1,.34)),lift=.14):
 b=b/np.linalg.norm(b);f=H.way(a,b,up,lift);lock([(*f(h),w*k,th*k) for h,k in prof],tuple(a+b),B=10,L=16,tone=tone,shine=shine)
def coil(lock,q,n,r,turns,w,rise,tone=0.,shine=.4,start=0.):      # a rope of hair wound about the direction n
 n=np.asarray(n,float)/np.linalg.norm(n);e=np.cross(n,[0,0,1.] if abs(n[2])<.8 else [0,1.,0]);e/=np.linalg.norm(e);f=np.cross(n,e);P_=[]
 for h in np.linspace(0,1,int(9*turns)):
  a=start+h*turns*2*np.pi;R_=r*(1-.86*h);P_.append((*(np.asarray(q)+e*R_*np.cos(a)+f*R_*np.sin(a)+n*rise*h),(.3 if h==0 else w*(1-.25*h)),(.28 if h==0 else w*.86*(1-.2*h))))
 lock(P_,tuple(n),B=10,L=int(26*turns),tone=tone,shine=shine)
def cut_old(lock,cap):      # parted, drawn over the temples into a coil on each ear, the rest up to a bun on the crown
 H=Head(cap);top=np.array([0,1.,-.30])
 for s in (-1,1):
  lock([(0,31.0,2.6,.2,.16),(s*1.1,31.1,3.6,.95,.52),(s*2.7,30.1,3.9,1.05,.58),(s*3.95,28.5,3.1,.98,.56),(s*4.55,26.9,1.9,.70,.44),(s*4.6,25.9,.9,.03,.03)],(s*.3,.5,.9),B=10,L=18,tone=.05,shine=.42)
  lock([(0,30.4,3.5,.15,.13),(s*1.0,30.1,4.5,.70,.42),(s*2.3,29.3,4.45,.76,.44),(s*3.5,28.0,3.7,.62,.38),(s*4.3,26.7,2.7,.36,.26),(s*4.6,26.0,1.8,.02,.02)],(s*.2,.4,1),B=9,L=14,tone=.02,shine=.44)
  for az,ph,t in ((.25,.80,-.02),(.62,.92,.0),(.98,1.06,-.03),(1.24,1.30,.0),(1.5,1.52,.02),(1.85,1.72,-.04),(2.2,2.02,.0),(2.62,2.22,-.05)):comb(lock,H,ray(s*az,ph),top,1.15,.5,.22+.05*(t>=0),t,.36)
  coil(lock,(s*4.6,25.7,.0),(s,.05,.10),1.75,1.9,.80,.75,.02,.42,start=.8)
 comb(lock,H,ray(np.pi,2.30),top,1.1,.5,.24,-.03)
 q=H.at(top,.15);lock([(q[0]+1.55*np.sin(a),q[1]+.05,q[2]+1.45*np.cos(a),.62,.5) for a in np.linspace(0,6.4,13)],(0,1,0),B=9,L=36,tone=-.07,shine=.3);coil(lock,q+[0,.35,0],(0,1,-.12),1.75,2.0,1.0,.85,.04,.46)
def even(P_,n,wide,thick):      # points at equal distances along a way (unequal ones make the spline swing back: steps in the hair); wide, thick = functions of the way 0 .. 1
 q=np.array(P_,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.linspace(0,1,n);return [(*[np.interp(h*d[-1],d,q[:,c]) for c in range(3)],wide(h),thick(h)) for h in t]
def outward(path,L):      # facing direction of a lock that runs round more than half the head: away from the head at every point (one fixed direction turns the lock over somewhere)
 q=np.array(path)[:,:3];p=CS(np.linspace(0,1,len(q)),q,bc_type='natural')(np.linspace(0,1,L));a=p-[0,26.4,.2];a[:,1]*=smooth(25.2,28.6,p[:,1]);return unit(a)
def cut_keeper(lock,cap):      # every lock grows out of the skin at the hairline, rises, goes back over the crown and falls in ONE piece into the neck (on the old cap with its scalloped edge the new hair sat like a hat, user 2026-12-28)
 H=Head(cap)
 for k,q in enumerate(np.linspace(-1,1,9)):      # the top: roots side by side along the brow
  az=q*1.02;ph=.93+.10*abs(q)**2;a=ray(az,ph);b=ray(np.pi-q*.62,1.05);om=np.arccos(np.clip(a@b,-1,1));path=[];v=(.0,.25,-.12,.2,.0,.3,-.1,.18,.05)[k]
  for h,up,w,t in ((0,-.12,.86,.36),(.09,.42,1.06,.54),(.24,1.35+v,1.20,.72),(.46,1.75+v,1.26,.74),(.70,1.30+v*.5,1.22,.68),(.92,.72,1.12,.62)):u=(np.sin((1-h)*om)*a+np.sin(h*om)*b)/np.sin(om);path.append((*H.at(u,up*(1-.52*q*q) if up>0 else up),w*(1-.10*abs(q)),t))
  x=q*3.0;s_=np.sign(q) if q else .6;l=1.05-.22*abs(q)+.06*(k%2)
  path+=[(x*1.02,27.3,-5.35+.10*x*x,1.12,.62),(x*.92,24.4,-5.45+.10*x*x,1.05,.58),(x*.98+s_*.15,24.0-2.6*l,-5.5+.09*x*x,.82,.48),(x*1.08-s_*.1,24.0-4.6*l,-5.6+.08*x*x,.42,.30),(x*1.2+s_*.3,24.0-6.0*l,-6.1+.08*x*x,.014,.012)]
  lock(path,outward(path,44),B=11,L=44,tone=-.07+.05*(k%2),shine=.20+.03*(k%3))
 for s in (-1,1):      # the sides lie flat and close, combed back and down past the ear into the long hair
  for k,(az,ph,e,l) in enumerate(((1.08,1.08,(2.50,1.42),1.),(1.18,1.24,(2.36,1.62),.92),(1.30,1.40,(2.22,1.80),.84),(1.72,1.30,(2.10,2.00),.78),(2.10,1.35,(2.45,2.05),.80))):
   a=ray(s*az,ph);b=ray(s*e[0],e[1]);om=np.arccos(np.clip(a@b,-1,1));path=[]
   for h,up,w,t in ((0,-.10,.60,.20),(.18,.14,1.02,.28),(.55,.24,1.16,.32),(1,.30,.98,.34)):u=(np.sin((1-h)*om)*a+np.sin(h*om)*b)/np.sin(om);path.append((*H.at(u,up),w,t))
   q=np.array(path[-1][:3]);path+=[(q[0]*.92,q[1]-1.8*l,q[2]-.35,.74,.32),(q[0]*.95,q[1]-3.4*l,q[2]-.5,.38,.24),(q[0]*1.05,q[1]-4.6*l,q[2]-.8,.014,.012)]
   lock(path,outward(path,24),B=9,L=24,tone=-.12+.03*(k%2),shine=.30)
def cut_moralis(lock,cap):      # bald on top; a thick wreath grows out of the skin from ear to ear and falls to the shoulders; bushy brows, a moustache that hangs down past the mouth, no beard on the chin
 H=Head(cap)
 wd=PC([0,.10,.30,.62,.86,1],[.10,.72,1.10,1.12,.62,.012]);tk=PC([0,.10,.30,.62,.86,1],[.08,.30,.48,.50,.36,.012])
 for row,(n,lift,l0) in enumerate(((12,.0,19.3),(13,.22,20.1))):      # the second row stands in the gaps of the first, both from the same edge
  for k,q in enumerate(np.linspace(-1,1,n)):
   az=np.pi+q*(1.50-.04*row);y0=29.6-2.35*abs(q)**2.2;ph=np.arccos(np.clip((y0-26.4)/5.35,-1,1));r=np.array([np.sin(az),0,np.cos(az)]);side=np.array([np.cos(az),0,-np.sin(az)]);v=np.sin(k*2.3+row*1.7);way=[]
   for h in np.linspace(0,1,7):way.append(H.at(ray(az,ph+(1.66-ph)*h),-.18+(.62+lift)*smooth(0,.55,h)))
   R=np.hypot(way[-1][0],way[-1][2]);y1=way[-1][1];l=l0+.45*v+.5*abs(q)
   for h in np.linspace(.12,1,9):way.append(r*(R-.18*np.sin(h*np.pi)+1.0*smooth(.62,1,h))+[0,y1+(l-y1)*h,0]+side*(.22*np.sin(h*5+k*1.9)+.35*v*smooth(.7,1,h)))
   path=even(way,9,lambda h:float(wd(h)),lambda h:float(tk(h)));lock(path,outward(path,26),B=9,L=26,tone=-.05+.08*(k%2)+.02*row,shine=.34+.05*np.sin(k*1.7))
 for s in (-1,1):
  for ph,b in ((1.28,1.42),(1.42,1.66)):
   way=[H.at(ray(s*a,ph+(b-ph)*h),u) for h,a,u in ((0,1.00,-.34),(.2,1.18,.04),(.45,1.42,.16),(.7,1.72,.26),(1,2.1,.20))];path=even(way,7,lambda h:.06+.62*np.sin(np.pi*min(h*.9+.05,1))**.8,lambda h:.05+.26*np.sin(np.pi*min(h*.9+.05,1)));lock(path,outward(path,14),B=8,L=14,tone=-.02,shine=.4)      # flat over the ear into the wreath
  lock([(s*.50,26.45,4.70,.13,.10),(s*1.25,26.85,4.78,.42,.30),(s*2.35,27.15,4.42,.46,.30),(s*3.35,27.05,3.65,.30,.22),(s*4.15,27.55,3.05,.012,.011)],(s*.25,.15,1),B=8,L=13,tone=-.02,shine=.4)
  lock([(s*.02,23.05,4.62,.30,.24),(s*.72,23.12,4.92,.60,.44),(s*1.62,22.62,4.55,.70,.46),(s*2.34,21.5,3.85,.58,.40),(s*2.44,20.4,3.50,.36,.28),(s*2.25,19.5,3.55,.013,.012)],(s*.35,.15,1),B=10,L=18,tone=.04,shine=.34)
  lock([(s*.04,22.8,4.62,.26,.2),(s*.62,22.55,4.76,.50,.36),(s*1.28,21.95,4.42,.40,.30),(s*1.62,21.2,4.08,.013,.012)],(s*.2,0,1),B=9,L=12,tone=-.03,shine=.4)
def cut_soldier(lock,cap):      # what shows of his hair below the helmet: short ends in the nape and before the ears
 H=Head(cap)
 for k,az in enumerate(np.linspace(1.72,4.56,10)):
  a=ray(az,1.2);r=np.array([np.sin(az),0,np.cos(az)]);side=np.array([np.cos(az),0,-np.sin(az)])*np.sign(np.pi-az+1e-6);p1=H.at(ray(az,1.42),-.42);p2=H.at(ray(az,1.74),.12);low=23.1+.5*(k%2)+.6*abs(np.sin(az))**3;path=[(*H.at(a,-.8),.6,.25),(*p1,1.0,.34),(*p2,1.02,.42),(*(p2*[1,0,1]*.97+[0,(p2[1]+low)/2,0]+side*.12),.70,.36),(*(p2*[1,0,1]*1.0+[0,low,0]+side*.5),.013,.012)];lock(path,outward(path,16),B=9,L=16,tone=-.04+.06*(k%2),shine=.45)
 for s in (-1,1):
  for z,l,w in ((2.5,24.1,.66),(1.2,25.3,.8)):path=[(s*3.5,28.6,z-.1,.5,.2),(s*3.92,27.4,z,w,.28),(s*4.16,26.2,z+.05,w*.95,.32),(s*4.16,(26.2+l)/2,z+.05,w*.6,.26),(s*4.08,l-.4,z+.2,.012,.011)];lock(path,(s,.05,.25),B=8,L=13,tone=-.02,shine=.42)
def plates(P,cloth,J,W):      # four plates of steel over the thighs, front and behind, as the sprite has them; they lie on the skirt of the tunic and take its bones
 r_=np.hypot(P[cloth,0],P[cloth,2]+.4);A_=np.arctan2(P[cloth,0],P[cloth,2]+.4);out=[]
 def rad(f,y):w=np.exp(-((A_-f+np.pi)%(2*np.pi)-np.pi)**2/.045-((P[cloth,1]-y)/.8)**2)+1e-9;return (r_*w).sum()/w.sum()
 for f0 in(.47,-.47,np.pi-.47,np.pi+.47):
  nu,nv=11,9;G=np.zeros((nv,nu,3));ed=[]
  def pt(u,v,up):
   f=f0+u*.40*(1.0+.12*v);y=11.35-(3.9-1.25*abs(u)**2.4)*v;R=rad(f,y)+.36+up;return np.array([R*np.sin(f),y,-.4+R*np.cos(f)])
  for a,v in enumerate(np.linspace(0,1,nv)):
   for b_,u in enumerate(np.linspace(-1,1,nu)):G[a,b_]=pt(u,v,.20*(1-u*u)*np.sin(np.pi*(.15+.8*v)))
  T=[];V=G.reshape(-1,3)
  for a in range(nv-1):
   for b_ in range(nu-1):q=a*nu+b_;T+=[(q,q+nu,q+nu+1),(q,q+nu+1,q+1)]
  out.append((V,np.array(T),0))
  ring=[pt(-1,v,.03) for v in np.linspace(0,1,9)]+[pt(u,1,.03) for u in np.linspace(-1,1,11)[1:]]+[pt(1,v,.03) for v in np.linspace(1,0,9)[1:]]+[pt(u,0,.03) for u in np.linspace(1,-1,9)[1:-1]];ring=np.array(ring);n=len(ring);t=unit(np.roll(ring,-1,0)-np.roll(ring,1,0));o=unit(ring*[1,0,1]+[0,0,.4]);o=unit(o-t*(o*t).sum(1)[:,None]);c=np.cross(t,o);B=7;V=[]
  for k in range(B):V.append(ring+.17*np.cos(2*np.pi*k/B)*o+.17*np.sin(2*np.pi*k/B)*c)
  V=np.concatenate(V);T=[]
  for k in range(B):
   for q in range(n):a=k*n+q;b_=k*n+(q+1)%n;c_=((k+1)%B)*n+q;d=((k+1)%B)*n+(q+1)%n;T+=[(a,b_,d),(a,d,c_)]
  out.append((V,np.array(T),1))
 res=[]
 for V,T,m_ in out:
  u,v,w=V[T].transpose(1,0,2);nf=np.cross(v-u,w-u)
  mid=V.mean(0)*[1,1,1] if m_ else np.array([0,9.,-.4]);
  if m_==0 and (nf*(V[T].mean(1)-mid)*[1,0,1]).sum()<0:T=T[:,::-1];nf=-nf
  N_=np.zeros_like(V)
  for i in T.T:np.add.at(N_,i,nf)
  N_=unit(N_)
  if m_:      # a closed ring: normals away from its own middle line
   c0=V.reshape(7,-1,3).mean(0);away=V-np.tile(c0,(7,1))
   if (N_*away).sum()<0:N_=-N_;T=T[:,::-1]
  full=np.zeros((len(cloth),int(J.max())+1));[np.add.at(full,(np.arange(len(cloth)),J[cloth,c]),W[cloth,c]) for c in range(4)]      # steel does not crease: every point takes the smooth mean of the bones of the cloth round it, across the plate the same
  ang=np.arctan2(V[:,0],V[:,2]+.4);m0=np.arctan2(np.sin(ang).mean(),np.cos(ang).mean());JJ=[];WW=[]
  for x in V:
   mid_=np.array([3.9*np.sin(m0),x[1],-.4+3.9*np.cos(m0)]);k=np.exp(-((P[cloth]-mid_)**2*[1,1.4,1]).sum(1)/1.6);v=(full*k[:,None]).sum(0)/k.sum();o=np.argsort(-v)[:4];JJ.append(o);WW.append(v[o]/v[o].sum())
  res.append((V,N_,T,np.array(JJ).astype(J.dtype),np.array(WW,'f'),m_))
 return res
def cut_lara(lock,cap):      # before the hoop one big sweep from her left over the brow to her right, its end flicks out; behind the hoop LONG hair over the shoulders down to the middle of the back (user 2026-12-28: 'Lara hat lange Haare')
 H=Head(cap);t=(1.9,31.6,1.7)
 for k,a in enumerate(np.linspace(-.80,.80,6)):      # what lies between the hoop and the fringe, drawn forward from under it; without it a hollow showed there
  r=np.array([np.sin(a),np.cos(a),0]);R=6.45-.25*abs(a);lock([(*(r*(R-.75)+[0,26.4,-1.7]),.8,.35),(*(r*(R-.25)+[0,26.4,-.3]),1.42,.55),(*(r*(R-.40)+[0,26.4,1.3]),1.48,.60),(*(r*(R-1.15)+[0,26.4,2.9]),1.20,.55),(*(r*(R-2.3)+[0,26.4,4.0]),.5,.3)],tuple(r+[0,0,.35]),B=10,L=14,tone=-.02+.05*(k%2),shine=.40)
 for s in (-1,1):lock([(s*4.9,30.2,-1.3,.8,.35),(s*5.35,30.0,-.1,1.25,.52),(s*5.25,29.2,1.3,1.25,.55),(s*4.95,27.6,1.9,1.0,.48),(s*4.75,25.6,1.7,.6,.36),(s*4.7,24.0,1.5,.02,.02)],(s,.35,.2),B=10,L=16,tone=.0,shine=.36)
 lock([(*t,.2,.16),(.4,32.0,3.0,1.15,.66),(-1.9,31.3,4.2,1.35,.76),(-3.9,29.9,4.1,1.15,.68),(-5.5,29.5,3.2,.62,.44),(-7.1,30.3,2.2,.014,.012)],(-.25,.5,.9),B=12,L=20,tone=.05,shine=.42)
 lock([(*t,.2,.16),(.6,31.0,4.1,.95,.56),(-1.3,29.7,5.2,1.0,.58),(-2.9,28.2,4.9,.72,.46),(-4.0,27.0,4.2,.013,.012)],(-.1,.4,1),B=10,L=16,tone=.07,shine=.50)
 lock([(1.8,31.0,3.0,.18,.15),(1.3,30.2,4.8,.80,.48),(.3,28.8,5.45,.72,.44),(-.5,27.4,5.2,.013,.012)],(.05,.3,1),B=9,L=13,tone=.04,shine=.52)
 lock([(2.0,31.3,2.6,.18,.15),(2.7,30.6,4.0,.88,.54),(3.3,29.0,4.4,.82,.50),(3.5,27.4,4.0,.42,.32),(3.3,26.2,3.9,.013,.012)],(.3,.35,1),B=10,L=14,tone=.03,shine=.46)
 for s,l in ((-1,1.),(1,.9)):
  lock([(s*2.6,31.2,1.6,.3,.25),(s*4.25,30.0,2.5,1.0,.60),(s*4.62,27.9,3.05,.86,.50),(s*4.65,27.8-3.4*l,2.95,.80,.48),(s*4.75,27.8-7.4*l,2.6,.70,.44),(s*4.9,27.8-10.6*l,3.5,.42,.30),(s*4.55,27.8-13.0*l,4.1,.013,.012)],(s,.1,.5),B=10,L=24,tone=-.01,shine=.38)
 L_=[(az,.45) for az in np.linspace(1.98,4.30,8)]
 for k,(az,p0) in enumerate(L_):      # the bob: long smooth locks from under the hoop, turned in at the nape
  a=ray(az,p0);r=np.array([np.sin(az),0,np.cos(az)]);p1=H.at(ray(az,.95),.55);p2=H.at(ray(az,1.5),.75);side=np.array([np.cos(az),0,-np.sin(az)])*np.sign(np.pi-az+1e-6);b_=1-abs(np.sin(az));low=13.2-2.6*b_+1.1*(k%2)      # adult measures: 11 = the middle of her back
  lock([(*H.at(a,.35),.4,.3),(*p1,1.25,.60),(*p2,1.45,.68),(*(r*5.75+[0,24.2,.1]),1.50,.70),(*(r*[5.3,1,5.0]+[0,20.4,-.5]),1.42,.68),(*(r*[4.7,1,4.6]+[0,17.0,-1.3]-side*.2),1.25,.60),(*(r*[4.3,1,4.4]+[0,low+1.6,-1.6]+side*.15),.78,.44),(*(r*[4.3,1,4.9]+[0,low-.9,-1.9]+side*.8),.014,.012)],tuple(r+[0,.10,0]),B=10,L=30,tone=-.05+.05*(k%2),shine=.26)
 for az in np.linspace(1.9,4.38,6):comb(lock,H,ray(az,.12),ray(az,1.25),1.25,.5,.62,.02,.30,((0,.4),(.2,.95),(.55,1),(.85,.6),(1,.02)))
OLDSIZE=('Shopkeeper','Soldier','Moralis')      # figures of the castle folk whose heads were still large
K_={'Old_Woman':dict(points=6536,remove=(20,37,41,46,71,73,75,77,78,60),skull=59,line=lambda az:25.7-4.1*smooth(.45,1.5,abs(az)),head=(22.6,.85,.90,.86,.45),c=([.105,.130,.130],[.330,.400,.395],[.600,.680,.670],[.95,.98,.97]),glint=.5,cut=cut_old),
    'Shopkeeper':dict(points=23300,remove='mop',skull=137,line=lambda az:30.55-1.3*smooth(.55,1.05,abs(az))-2.9*smooth(1.05,1.45,abs(az))-2.2*smooth(1.6,2.0,abs(az)),head=(26.1,1.07,1.08,1.05,.0),c=([.026,.010,.003],[.098,.041,.012],[.205,.095,.030],[.52,.29,.14]),glint=.55,cut=cut_keeper),
    'Soldier':dict(points=14638,remove=(38,),skull=60,line=lambda az:29.0-1.2*smooth(.6,1.0,abs(az))-3.6*smooth(1.15,1.5,abs(az))-.6*smooth(1.7,2.2,abs(az)),head=(25.15,1.07,1.02,1.05,.0),c=([.026,.010,.003],[.105,.043,.013],[.210,.096,.032],[.50,.28,.13]),glint=.45,cut=cut_soldier,tall=1.05),
    'Moralis':dict(points=21182,remove=(7,8,10,15,16,17,19,20,24,36,39,40,46,49,56,57,61,72,78,82,85,87,89,91,92,96,97),glasses=19,iris=(28,80),skull=90,line=lambda az:23.6+60*(abs(az)<1.55),upto=lambda az:28.95-1.7*smooth(2.3,1.6,abs(az)),head=(25.05,1.07,1.02,1.05,.0),c=([.058,.008,.005],[.215,.030,.018],[.390,.075,.042],[.82,.34,.20]),glint=.5,cut=cut_moralis,tall=1.09,belt=50,mouth=90),
    'Lara':dict(points=12454,remove=(7,8,12,16,17,20,21,26,29,33,38,40,47,48,49,51,53,57,60,62,63,68,69,75,78,79,81,83,87,88,91,92,93,94,95,96,98,101),cap=55,dye=(.70,.74,.80),hoop=(108,109,112),ears=(9,18,103,114),lips=(42,43,50),pupils=(36,74),head=(27.5,.605,.61,.58,.0),c=([.012,.060,.220],[.050,.235,.660],[.180,.480,.900],[.72,.90,1.]),glint=.6,cut=cut_lara)}
def best(u):      # where in its column of the palette a colour is fullest
 import io;from PIL import Image
 im=np.asarray(Image.open(io.BytesIO(bytes(g.views[g.j['images'][0]['bufferView']]))).convert('RGB')).astype(int);c=im[:,int(u*im.shape[1])];return (np.argsort(c.sum(1))[int(len(c)*.80)]+.5)/len(c)
for who in sys.argv[1:]:
 orig=SRC/(who+'.glb');g=Glb(orig);j=g.j;m=j['meshes'][0];p=m['primitives'][0];b=p['attributes'];K=K_[who];ey,sx,sy,sz,oz=K['head']
 small=lambda q:(np.asarray(q,float)-[0,25.3,0])*[sx,sy,sz]+[0,ey,oz]
 big=lambda q:(np.asarray(q,float)-[0,ey,oz])/[sx,sy,sz]+[0,25.3,0]
 P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float);F=g.get(p['indices']).reshape(-1,3);J=g.get(b['JOINTS_0']);W=g.get(b['WEIGHTS_0']);uv=g.get(b['TEXCOORD_0']);gr=list(islands(P,F));names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
 assert len(P)==K['points'];which=np.zeros(len(P),int)
 for k,q in enumerate(gr):which[q]=k
 rem=K['remove']
 if 'hoop' in K:rem=(*rem,*K['hoop'],*K['ears'])
 if rem=='mop':rem=[k for k,q in enumerate(gr) if 70<=len(q)<=100 and P[q][:,1].max()>28.9 and names[np.bincount(J[q,0]).argmax()] in('Head','Mane') and round(float(np.median(uv[q,0])),2) in(.36,.74,.77,.39,.41,.42)]+[83]      # with the old cap
 dy=ey-26.1      # the proportions of the new look (mann.py): smaller head on the same shoulders, narrower jaw, the nose drawn in, the body a little slimmer
 def fit(q):return (q-[0,21.0+dy,.3])*[.80,.82,.79]+[0,21.15+dy,.30]
 def shape(q):
  x,y,z=q.T;x=x.copy();y=y-dy;z=z.copy();a=abs(x);nose=np.exp(-(a/1.15)**4)*np.exp(-((y-25.0)/1.35)**4)*smooth(4.5,5.0,z);z-=nose*.42*np.maximum(0,z-4.75);x*=1-.16*nose;x*=1-.115*smooth(25.6,21.8,y)*smooth(-2.5,1.5,z);return np.column_stack([x,y+dy,z])
 def slim(q):x,y,z=q.T;w=.045+.03*smooth(8,17,y);return np.column_stack([x*(1-w),y,z*(1-w)])
 def resize(Q,N,J):
  hd=np.isin(J[:,0],[names.index(n) for n in('Head','Lids','Mane') if n in names])[:,None];f=lambda q:np.where(hd,fit(shape(q)),slim(q));jac=np.stack([(f(Q+e)-f(Q-e))/.002 for e in .001*np.eye(3)],1);return f(Q),unit(np.linalg.solve(jac+1e-9*np.eye(3),N[:,:,None])[:,:,0])
 more=list(m['primitives'][1:]);remove=np.isin(which,rem);keep=~remove;faces=(keep.cumsum()-1)[F[keep[F].all(1)]];C=np.ones_like(P);Q=P.copy()
 exec(DUKE[DUKE.index('def packed('):DUKE.index('body=packed(')])
 if 'cap' in K:capm=which==K['cap'];C[capm]=K['dye'];capp=P[capm]
 else:capp=P[(which==K['skull'])&(P[:,1]>ey-2.2)]*[1.05,1.02,1.05]
 if who=='Lara':      # her white cloth is two layers thick, the inner one lay so close that it came through as grey spots: it goes further in
  for q in gr:
   if len(q) in(1251,242,329):inn=q[abs(uv[q,1]-.467)<.004];Q[inn]-=N[inn]*.20
 if who=='Moralis':      # walking, the hem of his vest flapped and the legs came through the robe: the hem stays with the hips, legs and boot tops are thinner under the cloth
  J=J.copy();W=W.copy();q=gr[33];lo=q[P[q,1]<11.9];J[lo]=0;J[lo,0]=names.index('Hips');W[lo]=0;W[lo,0]=1;f=1-.10*smooth(11.9,10.8,P[lo,1]);Q[lo,0]*=f;Q[lo,2]=-.3+(P[lo,2]+.3)*f
  for q in gr:
   n_=len(q);y_=P[q,1]
   if n_==442 or (n_ in(88,90,110) and 5.8<y_.max()<6.3):ax=np.median(P[q][:,[0,2]][y_>min(4.5,y_.max()-.5)],0);f=1-(.30 if n_==442 else .17)*smooth(3.4,5.4,y_);Q[q,0]=ax[0]*(1-(.16 if n_==442 else 0)*smooth(4.5,8,y_))+(P[q,0]-ax[0])*f;Q[q,2]=ax[1]+(P[q,2]-ax[1])*f
  q=gr[93];k=smooth(-.5,1.5,P[q,2])*smooth(1.5,7.,P[q,1])*smooth(13.5,10.,P[q,1]);Q[q,2]+=.75*k;Q[q,0]+=np.sign(P[q,0])*.25*k      # and the front of the robe stands off a little
 if who=='Moralis':      # the shadow of the old, longer hair was painted on the back of his robe
  q=gr[93];uv=uv.copy();b_=q[P[q,2]<.5];low_=b_[(P[b_,1]>11)&(P[b_,1]<13.8)];k=smooth(13.6,14.8,P[b_,1])*smooth(.4,-1.2,P[b_,2]);az=np.arctan2(P[b_,0],-P[b_,2]);al=np.arctan2(P[low_,0],-P[low_,2]);ref=np.array([np.average(uv[low_,1],weights=np.exp(-((al-x)/.12)**2)+1e-9) for x in az]);uv[b_,1]=uv[b_,1]*(1-k)+np.minimum(uv[b_,1],ref)*k
 if who in('Moralis','Shopkeeper'):      # shadow of the old beard painted on cheeks and chin
  q=gr[K['skull']];uv=uv.copy();y_=P[q,1]-ey;c_=(abs(y_+1.1)<.5)&(P[q,2]>1.5)&(abs(P[q,0])>1.6);k=smooth(-1.0,-1.8,y_)*smooth(-1.5,.5,P[q,2]);uv[q,1]=uv[q,1]*(1-k)+np.minimum(uv[q,1],np.median(uv[q,1][c_])+.05)*k
 if 'belt' in K:q=gr[K['belt']];uv=uv.copy();uv[q]=np.median(uv[gr[K['skull']]],0)*[1,0]+[0,.12];C[q]=[.13,.075,.30]      # the dark violet of the sprite
 if 'pupils' in K:      # the soft almond pupil of her people, as Nigel has it (recipes/nigel/eyes01.py)
  for i in K['pupils']:
   q=gr[i];lo_,hi_=Q[q].min(0),Q[q].max(0);cx=(lo_[0]+hi_[0])/2;cy=(lo_[1]+hi_[1])/2;hw,hh=(hi_[0]-lo_[0])/2,(hi_[1]-lo_[1])/2;u_,v_=(Q[q,0]-cx)/hw,(Q[q,1]-cy)/hh;r_=np.maximum(np.hypot(u_,v_),1e-6);c_=u_/r_;Q[q,0]=cx+hw*.72*r_*np.sign(c_)*abs(c_)**1.35
 if 'lips' in K:      # her mouth wider and a little fuller (user 2026-12-28), laid on the round of the face again
  from scipy.interpolate import LinearNDInterpolator as LN
  sk=gr[56];sk=sk[(P[sk,2]>1.2)&(P[sk,1]<27)&(N[sk,2]>0)];_,o_=np.unique(P[sk][:,:2].round(3),axis=0,return_index=True);sf=LN(P[sk[o_]][:,:2],P[sk[o_],2]);l=np.isin(which,K['lips']);q=P[l];m_=np.median(q[:,1]);nx=q[:,0]*1.46;ny=m_+(q[:,1]-m_)*1.30+.075*(nx/.85)**2;dz=q[:,2]-sf(q[:,0],q[:,1]);nz=sf(nx,ny)+dz+.012;assert np.isfinite(nz).all();Q[l]=np.c_[nx,ny,nz]
 if who=='Shopkeeper':      # the shadow in the collar of his shirt was painted in steps
  s=gr[11];uv=uv.copy();loc=np.full(len(P),-1);key=np.unique(np.round(P[s]*500).astype(int),axis=0,return_inverse=True)[1].ravel();loc[s]=key;T_=loc[F[np.isin(F[:,0],s)]];E_=np.concatenate([T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]);n_=key.max()+1;v=np.bincount(key,uv[s,1],n_)/np.bincount(key,minlength=n_);d_=np.bincount(E_.ravel(),minlength=n_).clip(1)
  for _ in range(40):v=.4*v+.6*(np.bincount(E_[:,0],v[E_[:,1]],n_)+np.bincount(E_[:,1],v[E_[:,0]],n_))/d_
  uv[s,1]=v[key];lo,hi=np.unique(uv[s,0].round(3))[:2];q=s[abs(uv[s,0]-hi)<.002];uv[q,0]=lo      # its light hem was coloured point by point and ran in steps
  goat=which==105;gy=P[goat,1];low=smooth(22.3,21.4,gy);Q[goat,0]*=1-.50*low;Q[goat,1]-=.75*low*np.exp(-(P[goat,0]/1.1)**2);Q[goat,0]*=.90
 if who in OLDSIZE:Q,N=resize(Q,N,J)
 body=packed(Q[keep],N[keep],C[keep],J[keep],W[keep],faces,0,uv[keep])
 k=DUKE.index('pts=[];cols=[];tri=[]');code=DUKE[k:DUKE.index('for s in [-1,1]:',k)];c=[str(v) for v in K['c']]
 exec(code.replace('[.025,.036,.074]',c[0]).replace('[.128,.162,.235]',c[1]).replace('[.413,.51,.63]',c[2]).replace('[.88,.925,1]',c[3]).replace('glint=.89','glint=%g'%K['glint']))
 K['cut'](lock,big(capp))
 if 'hoop' in K:      # the hoop lies ON the hair and presses it in a little, narrow ends vanish behind the ears (as a free arch it floated, user 2026-12-28)
  c0=np.array([0,26.4,0]);X=np.array(pts)-c0;zp=lambda th:-.55+.75*np.cos(th);th=np.linspace(-1.62,1.62,61);A_=np.arctan2(X[:,0],X[:,1]);R0=np.hypot(X[:,0],X[:,1]);env=[]
  for t in th:q=(abs(A_-t)<.10)&(abs(X[:,2]-zp(t))<.9);env.append(np.percentile(R0[q],92) if q.sum()>3 else np.nan)
  env=np.array(env);ok=np.isfinite(env);env=np.interp(th,th[ok],env[ok]);env=.5*(env+env[::-1])
  for _ in range(40):env[1:-1]=.5*env[1:-1]+.25*(env[2:]+env[:-2])
  env-=.16;lim=np.interp(A_,th,env)-.04;k=np.exp(-((X[:,2]-zp(A_))/1.0)**4)*(abs(A_)<1.62);new=np.where(R0>lim,R0+(lim-R0)*k,R0);f=new/np.maximum(R0,1e-6);X[:,:2]*=f[:,None];pts[:]=list(X+c0)
 P2=small(np.array(pts));F2=np.array(tri);col2=np.array(cols)
 if 'skull' in K:      # a cap under the locks, taken from the skin itself, so that no scalp shows between them
  s=which==K['skull'];az=np.arctan2(P[:,0],P[:,2]-.4);ok=s&(P[:,1]>K['line'](az));ok&=P[:,1]<(K['upto'](az) if 'upto' in K else 99);f=F[ok[F].all(1)];ids=np.unique(f);o=len(P2);nn=np.zeros(len(P),int);nn[ids]=np.arange(len(ids))+o;P2=np.vstack([P2,P[ids]+N[ids]*.30]);F2=np.vstack([F2,nn[f]]);col2=np.vstack([col2,np.tile(np.array(K['c'][1])*.9,(len(ids),1))])
 if who in OLDSIZE:P0=P2.copy();P2=fit(P2)
 else:P0=P2
 u,v,w=P2[F2].transpose(1,0,2);nf=unit(np.cross(v-u,w-u));N2=np.zeros_like(P2)
 for i in F2.T:np.add.at(N2,i,nf)
 N2=unit(N2);bone=np.zeros((len(P2),4),np.uint8);bone[:,0]=names.index('Head');weight=np.zeros((len(P2),4),'f');weight[:,0]=1.
 if 'Mane' in names:      # what hangs behind swings as the old hair did
  old=np.where(remove)[0]
  for i in np.where((P2[:,2]<0)&(P2[:,1]<ey+1.))[0]:q=old[np.argmin(((P[old]-P0[i])**2).sum(1))];bone[i]=J[q];weight[i]=W[q]
 j['materials'].append({'name':'Chestnut','doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.59}})
 prims=[body,packed(P2,N2,col2,bone,weight,F2,1)]
 if 'hoop' in K:
  n_=len(th);w_=(.30+.52*np.cos(th*.92).clip(0,1)**.7);sink=-.55*smooth(1.32,1.60,abs(th));prof=((-1.,-.30),(-1.,.02),(-.80,.15),(-.34,.21),(-.34,.211),(-.30,.27),(.30,.27),(.34,.211),(.34,.21),(.80,.15),(1.,.02),(1.,-.30));V=[]
  for dz,dr in prof:V.append(np.c_[(env+dr+sink)*np.sin(th),(env+dr+sink)*np.cos(th),zp(th)+dz*w_]+c0)
  V=small(np.concatenate(V));T=[]
  for a in range(len(prof)-1):
   for q in range(n_-1):s_=a*n_+q;T+=[(s_,s_+1,s_+n_+1),(s_,s_+n_+1,s_+n_)]
  T=np.array(T);u,v,w=V[T].transpose(1,0,2);nf=np.cross(v-u,w-u)
  if (nf*(V[T].mean(1)-small(c0))).sum()<0:T=T[:,::-1];nf=-nf
  Nh=np.zeros_like(V)
  for i in T.T:np.add.at(Nh,i,nf)
  U_=np.zeros((len(V),2));base,light=[np.median(uv[gr[q]],0) for q in(108,112)];U_[:]=(base[0],best(base[0]));U_[4*n_:8*n_]=(light[0],best(light[0]));bo=np.zeros((len(V),4),np.uint8);bo[:,0]=names.index('Head');we=np.zeros((len(V),4),'f');we[:,0]=1;prims.append(packed(V,unit(Nh),np.ones_like(V),bo,we,T,0,U_))
 if 'ears' in K:      # Nigel's ears, she is of his people (user 2026-12-28): his left one on both sides, a little finer
  gn=Glb(Path.home()/'ProjectL/remake/models/game/near/nigel_study/charm01/Nigel.glb');me=next(q for q in gn.j['meshes'] if len(q['primitives'])>40);euv=np.median(uv[gr[K['ears'][1]]],0)
  for mat,cnt,tint in (('skin',277,(1,1,1)),('rose',78,(1.,.74,.68))):
   q=next(t for t in me['primitives'] if gn.j['materials'][t['material']]['name']==mat);A=gn.get(q['attributes']['POSITION']).astype(float);B_=gn.get(q['attributes']['NORMAL']).astype(float);I_=gn.get(q['indices']).reshape(-1,3);ids=next(t for t in islands(A,I_) if len(t)==cnt and A[t][:,0].min()>2);nn=np.full(len(A),-1);nn[ids]=np.arange(cnt);T=nn[I_[np.isin(I_[:,0],ids)]]
   base=np.array([2.75,24.45,1.55]);R_=(A[ids]-base)*[1.18,1.0,1.08]+base+[.36,2.55,-.62];Rn=unit(B_[ids]/[1.18,1.0,1.08])
   for sx_ in(1,-1):
    V=R_*[sx_,1,1];Nn=Rn*[sx_,1,1];TT=T if sx_>0 else T[:,::-1];bo=np.zeros((cnt,4),np.uint8);bo[:,0]=names.index('Head');we=np.zeros((cnt,4),'f');we[:,0]=1;prims.append(packed(V,Nn,np.tile(tint,(cnt,1)),bo,we,TT,0,np.tile(euv,(cnt,1))))
 if 'mouth' in K:      # a lower lip under the moustache
  from scipy.interpolate import LinearNDInterpolator as LN
  sk=gr[K['mouth']];sk=sk[(P[sk,2]>1.2)&(P[sk,1]<ey)&(N[sk,2]>0)];_,o_=np.unique(P[sk][:,:2].round(3),axis=0,return_index=True);sf=LN(P[sk[o_]][:,:2],P[sk[o_],2]);xx=np.linspace(-.62,.62,11);yy=ey-3.62+.16*(xx/.62)**2;cc=np.c_[xx,yy,sf(xx,yy)+.03];assert np.isfinite(cc).all();rr=.19*np.sqrt(np.clip(1-(xx/.64)**2,.01,1));an=np.arange(8)*np.pi/4;V=np.concatenate([np.c_[np.full(8,c_[0]),c_[1]+r*np.cos(an),c_[2]+r*.8*np.sin(an)] for c_,r in zip(cc,rr)]);T=[]
  for a in range(10):
   for q in range(8):b_=a*8+q;d=a*8+(q+1)%8;T+=[(b_,d,d+8),(b_,d+8,b_+8)]
  T=np.array(T);Nl=unit(V-np.repeat(cc,8,0));u,v,w=V[T].transpose(1,0,2)
  if (np.cross(v-u,w-u)*Nl[T].mean(1)).sum()<0:T=T[:,::-1]
  bo=np.zeros((88,4),np.uint8);bo[:,0]=names.index('Head');we=np.zeros((88,4),'f');we[:,0]=1;Q4,N4=resize(V,Nl,bo);prims.append(packed(Q4,N4,np.tile([.80,.46,.42],(88,1)),bo,we,T,0,np.tile(np.median(uv[sk],0),(88,1))))
 if 'glasses' in K:      # round the eyes themselves, the bridge ON the nose, the arms over the ears and down behind them (they were bent when the nose was drawn in, user 2026-12-28)
  from scipy.interpolate import LinearNDInterpolator as LN
  sk=gr[K['skull']];S_=shape(P[sk]);f_=(S_[:,2]>1.)&(N[sk,2]>0);_,o_=np.unique(S_[f_][:,:2].round(3),axis=0,return_index=True);sf=LN(S_[f_][o_][:,:2],S_[f_][o_,2]);guv=np.median(uv[gr[K['glasses']]],0);w3=[]
  for i in K['iris']:
   e=shape(P[gr[i]]);m_=(e.min(0)+e.max(0))/2;s_=np.sign(m_[0]);n_=unit(np.array([[s_*.26,-.06,1.]]))[0];x_=unit(np.cross([[0,1.,0]],n_))[0];y_=np.cross(n_,x_);c_=np.array([m_[0]+s_*.04,m_[1]-.03,e[:,2].max()+.34]);a=np.arange(36)*np.pi/18;ring=c_+1.14*(x_[None]*np.cos(a)[:,None]+y_[None]*.98*np.sin(a)[:,None])
   lack=np.nanmax(sf(ring[:,0],ring[:,1])+.10-ring[:,2]);ring[:,2]+=max(0,lack);w3.append(tube(ring,.105,True));out_=ring[np.argmax(ring[:,0]*s_)];inn=ring[np.argmin(ring[:,0]*s_)]
   w3.append(tube(CS([0,.35,.72,.9,1],[out_,[s_*4.15,out_[1]+.30,2.9],[s_*4.72,out_[1]+.52,.75],[s_*4.72,out_[1]+.20,-.15],[s_*4.62,out_[1]-.65,-.55]])(np.linspace(0,1,22)),.09))
   if s_>0:left=inn
   else:right=inn
  yb=(left[1]+right[1])/2+.34;zb=float(sf(0,yb))+.09;w3.append(tube(CS([0,.25,.5,.75,1],[left,[left[0]*.62,yb-.06,max(zb,left[2]-.02)-.05],[0,yb,zb],[right[0]*.62,yb-.06,max(zb,right[2]-.02)-.05],right])(np.linspace(0,1,15)),.105))
  for V,Nn,T in w3:bo=np.zeros((len(V),4),np.uint8);bo[:,0]=names.index('Head');we=np.zeros((len(V),4),'f');we[:,0]=1;prims.append(packed(fit(V),unit(Nn/[.80,.82,.79]),np.ones_like(V),bo,we,T,0,np.tile(guv,(len(V),1))))
 for q in more:      # his steel, brought to size with him
  t=q['attributes'];Q3,N3=resize(g.get(t['POSITION']).astype(float),g.get(t['NORMAL']).astype(float),g.get(t['JOINTS_0']));prims.append(packed(Q3,N3,np.ones_like(Q3),g.get(t['JOINTS_0']),g.get(t['WEIGHTS_0']),g.get(q['indices']).reshape(-1,3),q['material'],g.get(t['TEXCOORD_0'])))
  if who=='Soldier':
   for V,Nn,T,Jn,Wn,rim in plates(P,gr[33],J,W):Q4,N4=resize(V,Nn,Jn);prims.append(packed(Q4,N4,np.ones_like(V),Jn,Wn,T,q['material'],np.tile([.73,.20] if rim else [.34,.41],(len(V),1))))
 if 'tall' in K:r_=j['scenes'][0]['nodes'][0];j['nodes'][r_]['scale']=[K['tall']]*3
 m['primitives']=prims;print(who,sum(g.get(t['indices']).size//3 for t in m['primitives']),'triangles, height',round(float(max(P2[:,1].max(),Q[keep][:,1].max())),2),'before',round(float(P[:,1].max()),2),'gone',len(rem));g.save(who+'.glb')

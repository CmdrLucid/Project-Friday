"""NIGEL'S TRANSFORMATIONS: how they move.  Reads forms04/<Name>.glb of nigel_forms.py and writes the clips into Heart of Diamond/<Name>.glb.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/nigel_forms_moves.py [bird dragon beast]
Clips (60 a second).  Loops: Stand, Walk, Run, bird also Fly and Glide: on the spot, SPEED below says how far a picture carries him.  Once: Leap (the jump attack), Attack, Ability (beast = rams with the horns, dragon = breathes fire, bird = gust of
both wings), Hit, Appear (grows out of a curled up ball; played backwards he is gone again).  Leap and the ram of the beast really travel, the way lies in the bone Root (TRAVEL, RAM; units of the game).
No sprites to follow (user 2027-01-01: as natural as possible): beast = lion, dragon = heavy lizard on two legs with the wings of a bat, bird = bird of prey (beats up, stoops, throws the feet forward).
Method: body by keys, feet by targets on the ground or carried by the body (two bones and a pole), everything loose (tail, hair, pack, vanes) hangs on springs and lags behind by itself.  Axes as in the sculpt: he looks along -Y, Z up,
his left is +X; rx(+) bows forward."""
import sys
from pathlib import Path
import numpy as np
from math import sin,cos,pi,radians
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Ro
here=Path(__file__).resolve().parent;sys.path[:0]=[str(here.parent/'tools')]
from face_shapes import Glb,N,A as ASSETS
SRC=Path(N)/'nigel_study/forms04';OUT=Path(ASSETS)/'Heart of Diamond'
FPS=60;A=lambda *x:np.array(x,float)
C=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])      # sculpt -> GLB
TRAVEL={'NorthwindBird':58.,'FireDragon':50.,'ThunderBeast':72.}
RAM=36.
SPEED={}
def rx(a):return Ro.from_euler('x',a).as_matrix()
def ry(a):return Ro.from_euler('y',a).as_matrix()
def rz(a):return Ro.from_euler('z',a).as_matrix()
def unit(v):return v/max(1e-9,np.linalg.norm(v))
def M(R=np.eye(3),p=(0,0,0)):
    m=np.eye(4);m[:3,:3]=R;m[:3,3]=p;return m
def about(p,R,s=1.):return M(R*s,A(*p)-R@A(*p)*s)          # turn (and size) about a point
def at(m,p):return m[:3,:3]@p+m[:3,3]
def turn(a,b,w=1.):                                            # the shortest turn from a to b
    a,b=unit(a),unit(b);c=np.cross(a,b);n=np.linalg.norm(c);ang=np.arctan2(n,a@b)
    if n<1e-7:return np.eye(3)
    return Ro.from_rotvec(c/n*ang*w).as_matrix()
def S(a,b,t):
    x=np.clip((t-a)/(b-a),0,1);return x*x*(3-2*x)
def K(*keys):                                                 # a value over time; stands still at its turning points
    f=[k[0] for k in keys];v=np.array([np.atleast_1d(np.array(k[1],float)) for k in keys]);p=PchipInterpolator(f,v,axis=0)
    def g(t):
        r=p(np.clip(t,f[0],f[-1]));return r if len(r)>1 else float(r[0])
    return g

class Fig:
    def __init__(s,name):
        s.name=name;s.g=Glb(SRC/(name+'.glb'));j=s.g.j;ids=j['skins'][0]['joints'];s.ids=ids;n=j['nodes'];s.names=[n[i]['name'] for i in ids];s.par={}
        for i in ids:
            for c in n[i].get('children',[]):s.par[n[c]['name']]=n[i]['name']
        s.rest={}
        for i in ids:
            q=n[i];m=M(Ro.from_quat(q['rotation']).as_matrix(),q['translation']);s.rest[q['name']]=s.rest[s.par[q['name']]]@m if q['name'] in s.par else m
        s.p={k:np.linalg.inv(C)[:3,:3]@m[:3,3] for k,m in s.rest.items()};s.D={};s.clips=[]
        q=s.g.j['meshes'][0]['primitives'][0]['attributes'];P=s.g.get(q['POSITION'])@np.linalg.inv(C)[:3,:3].T;J=s.g.get(q['JOINTS_0']);W=s.g.get(q['WEIGHTS_0']);own=J[np.arange(len(J)),W.argmax(1)]
        s.sole={b:P[own==i]-s.p[b] for i,b in enumerate(s.names) if 'Foot' in b or 'Paw' in b}
    def ground(s,b,pos,R):                                     # no foot goes through the ground, however it is turned
        pos=pos.copy();pos[2]+=max(0,-(s.sole[b]@R.T)[:,2].min()-pos[2]);return pos
    def unroll(s,bones,dirs,w,to,lean):                        # tail: w 0 = lies as in the model, 1 = along to(i) = (sideways, up); by angles, so it never flips to the other side
        f=lambda a,e:rz(-a)@rx(e);last=0.
        for i,(b,d) in enumerate(zip(bones,dirs)):
            a=np.arctan2(d[0],d[1]);a=a+2*pi*round((last-a)/(2*pi));last=a;e=np.arcsin(d[2]);a1,e1=to(i);s.free(b,lean@f(a+(a1-a)*w,e+(e1-e)*w)@f(a,e).T)
    def up(s,b):return s.D[s.par[b]] if b in s.par else np.eye(4)
    def rot(s,b,R,size=1.):s.D[b]=s.up(b)@about(s.p[b],R,size)
    def free(s,b,R,size=1.):s.D[b]=M(R*size,at(s.up(b),s.p[b])-R@s.p[b]*size)          # turn given in the world, place from the parent
    def limb(s,a,b,rest_end,goal,pole):                                        # two bones to a point, the middle joint towards the pole (world)
        p0,p1=s.p[a],s.p[b];p2=rest_end;h=at(s.up(a),p0);l1,l2=np.linalg.norm(p1-p0),np.linalg.norm(p2-p1);d=goal-h;L=np.clip(np.linalg.norm(d),abs(l1-l2)+.05,(l1+l2)*.9995);d=unit(d);goal=h+d*L
        x=(l1*l1-l2*l2+L*L)/(2*L);y=np.sqrt(max(0,l1*l1-x*x));q=unit(pole-d*(pole@d));m=h+d*x+q*y
        def fr(u,n):u=unit(u);n=unit(n-u*(n@u));return np.column_stack([u,n,np.cross(u,n)])
        n0=np.cross(p2-p0,p1-p0);n1=np.cross(goal-h,m-h)
        R1=fr(m-h,n1)@fr(p1-p0,n0).T;R2=fr(goal-m,n1)@fr(p2-p1,n0).T
        s.D[a]=M(R1,h-R1@p0);s.D[b]=M(R2,m-R2@p1);return goal
    def put(s,b,R,pos):s.D[b]=M(R,pos-R@s.p[b])
    def leg(s,suf,foot,R,lean,pole,names=('Thigh','Shin','Ankle','Foot')):      # hip, knee, hock, foot: the lean of the metatarsus is given, the rest is found
        t,k,h,f=[n+suf for n in names];foot=s.ground(f,foot,R);Rl=R@rx(lean);hock=foot+Rl@(s.p[h]-s.p[f]);got=s.limb(t,k,s.p[h],hock,pole);d=got-hock
        if np.linalg.norm(d)>.02:                                               # too far: the hock follows the leg, the foot is lifted only as far as it must be
            q=foot-got;q=unit(q)*np.linalg.norm(s.p[h]-s.p[f]);Rl=turn(Rl@(s.p[f]-s.p[h]),q)@Rl;foot=got+q
        s.put(h,Rl,got);s.D[f]=M(R,at(s.D[h],s.p[f])-R@s.p[f])
    def grow(s,size):                                            # the whole figure, from the point between his feet
        for b in s.D:s.D[b]=M(np.eye(3)*size)@s.D[b]
    def clip(s,name,count,pose,loop=False,springs=(),warm=0,high=0.):
        """springs: (bones, tip of the last one, stiffness, damping, drag, lowest height (one, or one per bone), how far a joint may give way in radians).  Every bone is a mass on a spring at its end."""
        frames=[];state={}
        for f in range(-warm,count+(0 if loop else 1)):
            s.D={};pose(f%count if loop else max(f,0));D=s.D
            for bones,tip,k,c,drag,low,most in springs:
                for i,b in enumerate(bones):
                    end=s.p[bones[i+1]] if i+1<len(bones) else A(*tip);base=D[b]
                    if i:                                                       # its own pose sits on the parent, which the spring has moved
                        pb=bones[i-1];base=D[pb]@np.linalg.inv(raw[pb])@D[b]
                    if i==0:raw={}
                    raw[b]=D[b];want=at(base,end);o=at(base,s.p[b])
                    if b not in state:state[b]=[want.copy(),np.zeros(3),want.copy()]
                    x,v,old=state[b];vt=(want-old)*FPS;kk=k*(1-.1*i/len(bones))
                    for _ in range(6):
                        h=1/(FPS*6);v=v+h*(kk*(want-x)+c*(vt-v)-drag*v);x=x+h*v
                    lo=(low[i] if isinstance(low,(list,tuple)) else low)*min(1,np.cbrt(np.linalg.det(D[b][:3,:3])))
                    if x[2]<lo:x[2]=lo;v[2]=max(v[2],0);v*=.9
                    L=np.linalg.norm(want-o);x=o+unit(x-o)*L;R=turn(want-o,x-o);ang=np.linalg.norm(Ro.from_matrix(R).as_rotvec())
                    if ang>most:x=o+turn(want-o,x-o,most/ang)@(want-o);v=v*.6+vt*.4
                    if x[2]<lo and o[2]>lo-L:                                  # lies on the ground: as long as before, but flat
                        h=A(x[0]-o[0],x[1]-o[1],0);x=o+unit(h)*np.sqrt(max(0,L*L-(lo-o[2])**2))+A(0,0,lo-o[2])
                    state[b]=[x,v,want.copy()];R=turn(want-o,x-o);D[b]=M(R,o-R@o)@base
                    for q in s.names:                                           # what hangs on it and has no spring goes along
                        if q in s.par and s.par[q]==b and q not in bones and q in D:D[q]=D[b]@np.linalg.inv(raw[b])@D[q]
            if f>=0:frames.append({b:M(p=(0,0,-high))@D[b] for b in s.names})      # high: reckoned up in the air, kept as if he were on the ground
        if loop:frames.append(frames[0])
        s.clips.append((name,frames));return frames
    def save(s):
        g=s.g;g.j['animations']=[];Ci=np.linalg.inv(C);node={g.j['nodes'][i]['name']:i for i in s.ids};tracks=[];need={'rotation':set(s.names),'translation':{'Root'},'scale':set()}
        for name,frames in s.clips:
            G=[{b:C@D[b]@Ci@s.rest[b] for b in s.names} for D in frames];tr={}
            for b in s.names:
                L=np.array([np.linalg.inv(q[s.par[b]])@q[b] if b in s.par else q[b] for q in G]);size=np.cbrt(np.abs(np.linalg.det(L[:,:3,:3])));q=Ro.from_matrix(L[:,:3,:3]/size[:,None,None]).as_quat()
                for i in range(1,len(q)):
                    if q[i]@q[i-1]<0:q[i]=-q[i]
                tr[b]={'rotation':q,'translation':L[:,:3,3],'scale':np.repeat(size[:,None],3,1)}
                if np.abs(L[:,:3,3]-A(*g.j['nodes'][node[b]]['translation'])).max()>.004:need['translation'].add(b)
                if np.abs(size-1).max()>1e-3:need['scale'].add(b)
            tracks.append((name,len(frames),tr))
        for name,n,tr in tracks:                                     # what one clip moves, all of them write: else a wing that was folded away stays away in the next clip
            t=g.add(np.arange(n,dtype='f')[:,None]/FPS,'SCALAR',None,True);ch=[];sa=[]
            for b in s.names:
                for path,ty in (('rotation','VEC4'),('translation','VEC3'),('scale','VEC3')):
                    if b not in need[path]:continue
                    v=tr[b][path];home=A(*g.j['nodes'][node[b]].get(path,(1,1,1)))
                    if np.abs(v-home).max()<2e-3:                       # Godot drops a track that stays at rest, and the bone keeps what the last clip did to it: a hair beside the rest, not to be seen
                        v=(Ro.from_quat(home)*Ro.from_euler('x',.006)).as_quat()[None]*np.ones((n,1)) if path=='rotation' else np.ones((n,1))*home+.003
                        if path=='rotation':v=v*(1 if v[0]@home>0 else -1)
                    sa.append({'input':t,'output':g.add(v.astype('f'),ty),'interpolation':'LINEAR'});ch.append({'sampler':len(sa)-1,'target':{'node':node[b],'path':path}})
            g.j['animations'].append({'name':name,'channels':ch,'samplers':sa})
        OUT.mkdir(parents=True,exist_ok=True);g.save(OUT/(s.name+'.glb'));print(s.name,[(n,len(f)-1) for n,f in s.clips],OUT/(s.name+'.glb'),flush=True)

def turn3(a,b,w):return Ro.from_rotvec(Ro.from_matrix(b@a.T).as_rotvec()*w).as_matrix()@a
def flight(t,t0,t1,top,z0=0.,z1=0.):      # height between leaving the ground and touching it again: free fall
    u=np.clip((t-t0)/(t1-t0),0,1);return z0+(z1-z0)*u+4*top*u*(1-u)
def goals(keys):
    """path of a foot: keys (frame, 'w' | 'b', place, pitch, yaw).  w = on the ground (away from where it stands in the model), b = carried by a bone"""
    keys=[(k[0],k[1],tuple(float(x) for x in k[2]))+tuple(k[3:]) for k in keys]
    def g(t,rest,body):
        i=max(0,min(len(keys)-2,sum(k[0]<=t for k in keys)-1));a,b=keys[i],keys[i+1];u=S(a[0],b[0],t)
        spot=lambda k:rest+A(*k[2]) if k[1]=='w' else at(body,rest+A(*k[2]))
        ang=lambda k:A(k[3],k[4] if len(k)>4 else 0)
        def face(k):
            q=ang(k);R=rz(q[1])@rx(q[0]);return R if k[1]=='w' else body[:3,:3]@R
        p=spot(a)*(1-u)+spot(b)*u;Ra,Rb=face(a),face(b)
        if a[1]==b[1]=='w' and a[2]!=b[2]:p[2]+=sin(pi*u)*min(2.6,.22*np.linalg.norm(A(*b[2])-A(*a[2])))      # a step is lifted
        return p,turn3(Ra,Rb,u)
    return g

def gait(p,duty,way,lift,toe,push=.5):
    """one foot of a walk on the spot: p 0..1, on the ground first (from ahead to behind at an even speed), then through the air; -> offset along the ground, height, pitch"""
    p%=1.
    if p<duty:
        q=p/duty;a=push*S(.72,1,q);return -way/2+way*q,sin(a)*toe,a
    u=(p-duty)/(1-duty);m=way/duty*(1-duty);h=(2*u**3-3*u*u+1)*way/2+(u**3-2*u*u+u)*m-(3*u*u-2*u**3)*way/2+(u**3-u*u)*m;a=push*(1-S(0,.55,u))-.22*sin(pi*S(.45,1,u))
    return h,lift*sin(pi*u)**.9+max(0,sin(a))*toe*(1-S(0,.6,u)),a
# ---- THUNDER BEAST ------------------------------------------------------------------------------------------------------
def beast():
    s=Fig('ThunderBeast');T=-TRAVEL['ThunderBeast'];tail=['Tail%d'%i for i in range(6)];X=A(1,0,0)
    FR,FL=A(1.0,-11.2,-.1),A(.9,-3.4,6.2)                       # the stance of the drawing: right paw far ahead, left one lifted
    def body(root,rp,loin,chest,neck,head,jaw,roll=0.,yaw=0.,look=0.,tl=(0,0)):
        R=rz(yaw)@rx(rp)@ry(roll);s.D['Root']=M(R,A(*root)+s.p['Root']-R@s.p['Root'])
        s.rot('Loin',rx(loin));s.rot('Chest',rx(chest));s.rot('Neck',rz(look*.45)@rx(neck));s.rot('Head',rz(look*.55)@rx(head));s.rot('Jaw',rx(jaw));s.rot('Fringe',np.eye(3));s.rot('Nape',np.eye(3));s.rot('Pack',np.eye(3))
        for i,b in enumerate(tail):s.rot(b,rx(tl[0]*(.5+.25*i))@rz(tl[1]*(.5+.25*i)))
    def front(suf,pos,R):
        pos=s.ground('Paw'+suf,pos,R);k=1 if suf=='.L' else -1;s.limb('Upper'+suf,'Fore'+suf,s.p['Paw'+suf],pos,A(k*.35,1,.15));p=at(s.D['Fore'+suf],s.p['Paw'+suf]);s.put('Paw'+suf,R,p)
    def hind(suf,pos,R,lean):
        k=1 if suf=='.L' else -1;s.leg(suf,pos,R,lean,A(k*.45,-1,.1),('Thigh','Shin','Ankle','HindPaw'))
    spr=[(tail,at(np.eye(4),s.p['Tail5']+A(.5,.3,-9)),340,42,.7,[2.2,2.2,2.2,2.2,2.6,4.2],.42),(['Fringe'],s.p['Fringe']+A(0,-3,-3),1100,42,0,-9,.10),(['Nape'],s.p['Nape']+A(0,1,-5),1100,42,0,-9,.10),(['Pack'],s.p['Pack']+A(0,0,7),1600,52,0,-9,.08)]
    def stand(t):
        a=2*pi*t/240;b=sin(2*a)
        body((.25*sin(a),.3*sin(a+.6),-.5+.22*b),.01*b,.0,.02-.015*b,.03+.02*sin(2*a+.5),-.02+.025*sin(2*a+.9),.05+.03*b,.012*sin(a),0,.25+.10*sin(a+.4),(.05*sin(a),.17*sin(a+1)))
        front('.R',s.p['Paw.R']+FR*A(-1,1,1),np.eye(3));front('.L',s.p['Paw.L']+FL+A(0,.5*sin(a+.8),.5*sin(2*a+.4)),rx(.55+.06*sin(2*a)))
        for suf,y in (('.L',-2.2),('.R',1.6)):hind(suf,s.p['HindPaw'+suf]+A(0,y,0),np.eye(3),0)
    OFF,ON,HIND=43,79,88
    way=K((0,0),(12,1.2),(34,4.2),(OFF,-9.5),(ON,T+9),(HIND,T+1.5),(104,T-1.2),(126,T+.4),(150,T))
    lift=K((0,-.5),(14,-1.6),(33,-3.9),(OFF,2.2));down=K((ON,1.0),(HIND,-1.7),(95,-3.0),(112,-2.2),(132,-.7),(150,-.5))
    hips=K((0,0),(16,.02),(33,.06),(38,-.14),(OFF,-.50),(56,-.24),(68,.12),(ON,.30),(HIND,.08),(95,-.04),(120,0),(150,0))
    loin=K((0,0),(33,.16),(38,-.10),(OFF,-.16),(56,-.20),(68,.04),(ON,.10),(HIND+2,.20),(104,.08),(130,0),(150,0));chest=K((0,.02),(33,.05),(OFF,-.14),(58,-.18),(70,.0),(ON,.05),(HIND,.12),(104,-.04),(130,.02),(150,.02))
    neck=K((0,.03),(16,.10),(33,.0),(OFF,.14),(56,.16),(70,-.16),(ON,-.46),(HIND,-.46),(98,-.40),(118,-.18),(150,.03));head=K((0,-.02),(33,-.34),(OFF,.22),(58,.16),(70,-.16),(ON,-.30),(HIND,-.34),(98,-.34),(120,-.08),(150,-.02))
    jaw=K((0,.05),(30,.0),(OFF,.12),(58,.52),(74,.62),(ON+2,.18),(HIND+2,.22),(100,.70),(114,.62),(130,.10),(150,.05));look=K((0,.25),(20,.0),(110,.0),(140,.25),(150,.25))
    lash=K((0,0),(18,-.10),(33,.10),(OFF,.05),(62,-.08),(ON,-.10),(98,.10),(124,0),(150,0));wag=K((0,.14),(14,-.20),(24,.22),(33,-.14),(OFF,0),(90,-.16),(104,.22),(122,-.1),(150,.14))
    fr=goals([(0,'w',-FR*A(1,-1,-1),0),(12,'w',-FR*A(1,-1,-1),0),(24,'w',(-.4,-4.5,0),0),(36,'w',(-.4,-4.5,0),0),(47,'b',(1,-3,3.0),1.0),(66,'b',(.6,-12.5,1.6),-.35),(ON,'w',(-.2,T-3.2,0),0),(114,'w',(-.2,T-3.2,0),0),(130,'w',(-1.0,T-11.2,-.1),0),(150,'w',(-1.0,T-11.2,-.1),0)])
    fl=goals([(0,'w',FL,.55),(14,'w',(.3,-7.5,0),0),(37,'w',(.3,-7.5,0),0),(49,'b',(-1,-3.5,3.4),1.0),(68,'b',(-.6,-13.5,2.2),-.35),(ON+2,'w',(.2,T-5.6,0),0),(122,'w',(.2,T-5.6,0),0),(140,'w',(FL[0],T+FL[1],FL[2]),.55),(150,'w',(FL[0],T+FL[1],FL[2]),.55)])
    hl=goals([(0,'w',(0,-2.2,0),0),(8,'w',(0,-2.2,0),0),(20,'w',(.4,-4.6,0),0),(38,'w',(.4,-4.6,0),0),(OFF+1,'w',(.4,-5.2,3.3),.62),(56,'b',(-.8,7.5,2.6),1.25),(70,'b',(-.4,-2,3.4),.5),(HIND,'w',(.6,T-4.6,0),0),(118,'w',(.6,T-4.6,0),0),(132,'w',(0,T-2.2,0),0),(150,'w',(0,T-2.2,0),0)])
    hr=goals([(0,'w',(0,1.6,0),0),(14,'w',(0,1.6,0),0),(26,'w',(-.4,-2.8,0),0),(38,'w',(-.4,-2.8,0),0),(OFF+1,'w',(-.4,-3.4,3.3),.62),(57,'b',(.8,8.5,2.0),1.25),(71,'b',(.4,-1,2.8),.5),(HIND+2,'w',(-.6,T-1.8,0),0),(124,'w',(-.6,T-1.8,0),0),(138,'w',(0,T+1.6,0),0),(150,'w',(0,T+1.6,0),0)])
    lean=K((0,0),(33,.30),(OFF,-.30),(58,.5),(70,.35),(HIND,.05),(96,.28),(124,0),(150,0))
    def leap(t):
        z=lift(t) if t<OFF else flight(t,OFF,ON,17,2.2,1.0) if t<ON else down(t)
        body((0,way(t),z),hips(t),loin(t),chest(t),neck(t),head(t),jaw(t)+.05*sin(t*1.7)*S(92,98,t)*(1-S(110,118,t)),0,.0,look(t),(lash(t),wag(t)))
        ch,ro=s.D['Chest'],s.D['Root'];l=lean(t)
        p,R=fr(t,s.p['Paw.R'],ch);front('.R',p,R);p,R=fl(t,s.p['Paw.L'],ch);front('.L',p,R)
        p,R=hl(t,s.p['HindPaw.L'],ro);hind('.L',p,R,l);p,R=hr(t,s.p['HindPaw.R'],ro);hind('.R',p,R,l)
    s.clip('Stand',240,stand,True,spr,240);s.clip('Leap',150,leap,False,spr,120)
    def paws(p,plan,body_):                                       # plan: bone suffix -> (front?, phase, duty, way, lift, middle)
        for (kind,suf),(off,duty,way_,up_,mid) in plan.items():
            y,z,a=gait(p-off,duty,way_,up_,5.2,.62);b=('Paw' if kind=='f' else 'HindPaw')+suf;pos=s.p[b]+A(0,mid+y,z);(front(suf,pos,rx(a)) if kind=='f' else hind(suf,pos,rx(a),.18*sin(2*pi*(p-off))))
    def walk(t):
        p=t/56;a=2*pi*p
        body((.55*sin(a-.4),0,-.9+.3*cos(2*a-.7)),.015*cos(2*a),.02*sin(2*a),.03-.02*cos(2*a),.05+.045*cos(2*a+.4),-.05-.03*cos(2*a+.4),.04,.035*sin(a-.4),.05*sin(a+.5),-.09*sin(a+.5),(.04*sin(2*a),.09*sin(a+1.2)))
        paws(p,{('h','.L'):(0,.64,15,3.0,-1),('f','.L'):(.24,.64,15,3.4,-1.5),('h','.R'):(.5,.64,15,3.0,-1),('f','.R'):(.74,.64,15,3.4,-1.5)},0)
    def run(t):
        p=t/30;w=lambda o:cos(2*pi*(p-o))
        body((0,0,1.1+2.0*cos(4*pi*(p-.41))),-.03-.15*w(.33),.05-.19*w(.42),.01-.11*w(.45),-.14+.17*w(.36),-.14+.14*w(.40),.10+.06*w(.4),.02*w(.1),.0,0,(-.10+.16*w(.15),.06*w(.3)))
        paws(p,{('h','.L'):(0,.27,23,5.5,-5),('h','.R'):(.08,.27,23,5.5,-3.5),('f','.L'):(.46,.27,23,6.2,-4),('f','.R'):(.55,.27,23,6.2,-5.5)},0)
    SPEED[s.name]={'Walk':15/(.64*56),'Run':23/(.27*30)}
    s.clip('Walk',56,walk,True,spr,224);s.clip('Run',30,run,True,spr,240)
    st=dict(fr=-FR*A(1,-1,-1),fl=FL)
    def set_(t,F,T_=0.):                                         # the four paws by their keys
        ch,ro=s.D['Chest'],s.D['Root']
        for suf,k,b in (('.R','fr','Paw.R'),('.L','fl','Paw.L')):q,R=F[k](t,s.p[b],ch);front(suf,q,R)
        for suf,k in (('.L','hl'),('.R','hr')):q,R=F[k](t,s.p['HindPaw'+suf],ro);hind(suf,q,R,.12*F['lean'](t) if 'lean' in F else 0)
    # one sweep of the right paw, from the outside across
    yaw=K((0,0),(15,-.20),(22,.24),(30,.20),(58,0));A_={'fr':goals([(0,'w',st['fr'],0),(14,'b',(-6.5,-6.5,10.5),-.7),(18,'b',(-3.5,-14.5,8),-.2),(23,'b',(10.5,-13.5,1.5),.3),(31,'w',(7,-10,0),0),(40,'w',(7,-10,0),0),(56,'w',st['fr'],0),(58,'w',st['fr'],0)]),
        'fl':goals([(0,'w',FL,.55),(9,'w',(.6,-5,0),0),(40,'w',(.6,-5,0),0),(56,'w',FL,.55),(58,'w',FL,.55)]),'hl':goals([(0,'w',(0,-2.2,0),0),(58,'w',(0,-2.2,0),0)]),'hr':goals([(0,'w',(0,1.6,0),0),(58,'w',(0,1.6,0),0)])}
    az=K((0,-.5),(14,.6),(23,-1.9),(32,-1.5),(58,-.5));ay=K((0,0),(13,1.6),(23,-3.0),(33,-2.4),(58,0));an=K((0,.03),(14,-.16),(23,.06),(34,0),(58,.03));aj=K((0,.05),(13,.25),(20,.60),(32,.35),(50,.05),(58,.05));al=K((0,.25),(14,-.15),(23,.30),(58,.25));ar=K((0,0),(14,.10),(23,-.09),(58,0))
    def attack(t):body((-.9*ar(t)*8,ay(t),az(t)),K((0,0),(14,-.07),(23,.05),(58,0))(t),0,.02,an(t),K((0,-.02),(14,-.10),(23,-.06),(58,-.02))(t),aj(t),ar(t),yaw(t),al(t),(.04,.14-yaw(t)));set_(t,A_)
    s.clip('Attack',58,attack,False,spr,120)
    # scrapes the ground, one bound with the horns low, tears them up
    R_=-RAM;B_={'fr':goals([(0,'w',st['fr'],0),(8,'w',(0,-9.5,0),0),(15,'w',(0,-2.5,0),0),(21,'w',(0,-9.5,0),0),(28,'w',(0,-3.0,0),0),(38,'w',(0,-3.5,0),0),(44,'b',(1,-7,3),.5),(52,'w',(0,R_-6,0),0),(84,'w',(0,R_-6,0),0),(98,'w',(-1,R_-11.2,-.1),0),(106,'w',(-1,R_-11.2,-.1),0)]),
        'fl':goals([(0,'w',FL,.55),(7,'w',(.4,-5,0),0),(37,'w',(.4,-5,0),0),(43,'b',(-1,-6,3),.5),(50,'w',(.2,R_-3,0),0),(90,'w',(.2,R_-3,0),0),(104,'w',(FL[0],R_+FL[1],FL[2]),.55),(106,'w',(FL[0],R_+FL[1],FL[2]),.55)]),
        'hl':goals([(0,'w',(0,-2.2,0),0),(39,'w',(0,-2.2,0),0),(42,'w',(0,-3,3.3),.62),(48,'b',(0,3,2.5),.9),(56,'w',(.5,R_-4,0),0),(88,'w',(.5,R_-4,0),0),(100,'w',(0,R_-2.2,0),0),(106,'w',(0,R_-2.2,0),0)]),
        'hr':goals([(0,'w',(0,1.6,0),0),(40,'w',(0,1.6,0),0),(43,'w',(0,.8,3.3),.62),(49,'b',(0,4,2),.9),(58,'w',(-.5,R_+1,0),0),(92,'w',(-.5,R_+1,0),0),(104,'w',(0,R_+1.6,0),0),(106,'w',(0,R_+1.6,0),0)])}
    by=K((0,0),(28,3),(34,3.2),(42,-10),(51,R_+1),(58,R_-2),(80,R_-.5),(106,R_));bz=K((0,-.5),(28,-2.4),(34,-2.6),(44,2.2),(52,.3),(60,.2),(80,-1),(106,-.5))
    bp=K((0,0),(28,.02),(41,-.10),(52,.07),(60,-.14),(80,0),(106,0));bn=K((0,.03),(10,.20),(28,.26),(46,.24),(52,.26),(59,-.48),(70,-.30),(106,.03));bh=K((0,-.02),(10,.25),(28,.34),(46,.36),(52,.38),(59,-.36),(70,-.24),(106,-.02));bj=K((0,.05),(40,.05),(56,.35),(64,.60),(80,.45),(96,.05),(106,.05))
    def ability(t):body((0,by(t),bz(t)),bp(t),K((0,0),(30,.10),(42,-.12),(53,.14),(62,-.06),(106,0))(t),.02,bn(t),bh(t),bj(t),0,0,K((0,.25),(10,0),(90,0),(106,.25))(t),(K((0,0),(28,.10),(46,-.10),(60,.10),(106,0))(t),.14+.12*sin(t*.22)*(1-S(70,100,t))));set_(t,B_)
    s.clip('Ability',106,ability,False,spr,120)
    H_={'fr':goals([(0,'w',st['fr'],0),(8,'w',(-1,-5.5,0),0),(18,'w',(-1,-5.5,0),0),(34,'w',st['fr'],0),(38,'w',st['fr'],0)]),'fl':goals([(0,'w',FL,.55),(7,'w',(1,-1.5,0),0),(24,'w',(1,-1.5,0),0),(37,'w',FL,.55),(38,'w',FL,.55)]),'hl':A_['hl'],'hr':A_['hr']}
    def hit(t):q=K((0,0),(5,1),(11,.85),(38,0))(t);body((1.0*q,4.2*q,-.5-1.6*q),-.10*q,.10*q,.02+.06*q,.03-.30*q,-.02+.10*q,.05+.45*q,.12*q,-.14*q,.25-.75*q,(.10*q,.14-.3*q));set_(t,H_)
    s.clip('Hit',38,hit,False,spr,120)
    def appear(t):
        q=1-K((0,0),(12,0),(26,1),(62,1))(t);o=K((0,0),(18,0),(30,1),(42,.9),(62,0))(t);body((0,-1.5*q,-.5-2.0*q+.8*o),-.08*q-.10*o,.28*q-.05*o,.18*q-.06*o+.02,-.05*q-.40*o+.03,.20*q-.34*o-.02,.05+.62*o,0,0,.25*(1-o)*(1-q),(-.5*q+.10*o,.14+.9*q))
        for suf,k,e in (('.R',-1,FR*A(-1,1,1)),('.L',1,FL)):
            pl=A(0,-4.5,0);front(suf,s.p['Paw'+suf]+e*(1-max(q,o))+pl*max(q,o)+A(-k*2.2,6,0)*q,rx(.55*(1-max(q,o)) if suf=='.L' else 0))
        for suf,y in (('.L',-2.2),('.R',1.6)):hind(suf,s.p['HindPaw'+suf]+A(0,y-5*q,0),np.eye(3),0)
        s.grow(K((0,.22),(10,.30),(25,1.12),(34,.97),(44,1),(62,1))(t))
    s.clip('Appear',62,appear,False,spr,30);s.save()

# ---- FIRE DRAGON --------------------------------------------------------------------------------------------------------
def dragon():
    s=Fig('FireDragon');T=-TRAVEL['FireDragon'];tail=['Tail%d'%i for i in range(8)]
    tp=[s.p[b] for b in tail]+[A(-.34,-10.65,1.42)];tdir=[unit(b-a) for a,b in zip(tp,tp[1:])]
    FAN={'rest':None,                                            # his left wing: where the four fingers point, in the frame of the chest
         'high':[(.42,.50,.76),(.52,.64,.56),(.50,.78,.36),(.40,.90,.14)],'open':[(.90,.02,.44),(.98,.20,.02),(.86,.40,-.32),(.62,.60,-.52)],
         'low':[(.84,-.34,-.30),(.84,-.02,-.54),(.68,.30,-.68),(.46,.55,-.70)],'fore':[(.66,-.62,.44),(.92,-.38,.04),(.90,.02,-.42),(.66,.40,-.64)]}
    tip0={'0':(9.44,6.26,36.03),'1':(10.11,7.23,27.56),'2':(9.75,8.03,21.62),'3':(8.28,8.76,16.53)}
    def wing(mixes,size):
        for suf,k in (('.L',1),('.R',-1)):
            s.rot('Wing'+suf,np.eye(3),size)
            for i in range(4):
                b='Finger%d%s'%(i,suf);d0=unit(A(*tip0[str(i)])*A(k,1,1)-A(k*2.28,1.71,19.74));d=sum(w*(d0 if FAN[n] is None else unit(A(*FAN[n][i]))*A(k,1,1)) for n,w in mixes);s.rot(b,turn(d0,d))
    def fans(keys):                                              # which fan at which frame
        def g(t):
            i=max(0,min(len(keys)-2,sum(k[0]<=t for k in keys)-1));u=S(keys[i][0],keys[i+1][0],t);return [(keys[i][1],1-u),(keys[i+1][1],u)]
        return g
    def body(root,hip,chest,neck,head,jaw,look=0.,roll=0.,turn_=0.):
        R=rx(hip)@ry(roll);s.D['Root']=M(R,A(*root)+s.p['Root']-R@s.p['Root']);s.rot('Chest',rz(turn_)@rx(chest));s.rot('Neck',rz(look*.35)@rx(neck));s.rot('Head',rz(look*.65)@rx(head));s.rot('Jaw',rx(jaw))
        for b in ('Fringe','Nape','Pack'):s.rot(b,np.eye(3))
    def tails(w,lift,side=0.):                                  # w 0 = curled round his feet as in the drawing, 1 = streched out behind
        R=s.D['Root'][:3,:3];s.unroll(tail,tdir,w,lambda i:(side*(.3+.12*i),lift*(1-.16*i)),Ro.from_rotvec(Ro.from_matrix(R).as_rotvec()*.6*w).as_matrix())
    def arm(suf,g,t):
        """g(t) -> swing (0 hangs down, + forward, pi/2 level, more = over the head), out (away from the body, - across the chest), in (how far the elbow bends inwards instead of forward), bend of the elbow, bend of the hand
        (- = claws hang back).  Forearm and hand follow a little later than the shoulder (user 2027-01-01: 'die Arme bewegen sich seltsam' = they had been drawn to points, the elbow went anywhere)."""
        k=1 if suf=='.L' else -1;sw,ou,_,_,_=g(t);_,_,inn,fx,_=g(t-2);ha=g(t-4)[4];c=s.D['Chest'][:3,:3];fx=max(.16,fx)
        u=A(k*sin(ou),-cos(ou)*sin(sw),-cos(ou)*cos(sw));b=A(0,-cos(sw),sin(sw));side=np.cross(u,b);side=side*(-1 if side[0]*k>0 else 1);b=cos(inn)*b+sin(inn)*side;b=unit(b-u*(b@u));f=cos(fx)*u+sin(fx)*b
        a_,e_,w_=s.p['UpperArm'+suf],s.p['Forearm'+suf],s.p['Hand'+suf];goal=at(s.D['Chest'],a_)+c@(u*np.linalg.norm(e_-a_)+f*np.linalg.norm(w_-e_));s.limb('UpperArm'+suf,'Forearm'+suf,w_,goal,c@-b)
        s.put('Hand'+suf,Ro.from_rotvec(unit(c@np.cross(u,f))*ha).as_matrix()@s.D['Forearm'+suf][:3,:3],at(s.D['Forearm'+suf],w_))
    low=[2.9,2.5,2.2,1.8,1.5,1.2,.9,.35];spr=[(tail,tuple(tp[-1]),480,56,.5,low,.22),(['Fringe'],s.p['Fringe']+A(0,-2.5,-3),1100,42,0,-9,.10),(['Nape'],s.p['Nape']+A(0,1,-5),1100,42,0,-9,.10),(['Pack'],s.p['Pack']+A(0,0,5),1600,52,0,-9,.08)]
    AR,AL=(.22,.46,.10,.62,-.05),(.02,.50,.30,1.42,-.50)           # the arms of the drawing: the right one lower, the left one bent
    mixed=lambda a,b,q:A(*a)*(1-q)+A(*b)*q
    def stand(t):
        a=2*pi*t/240;b=sin(2*a)
        body((.35*sin(a),.1*sin(a+1),-.35+.18*b),.01*b,-.015-.02*b,.01*b,.02*sin(2*a+.8),.04+.05*max(0,sin(2*a-.6)),.66+.09*sin(a+.5),.012*sin(a));tails(0.0,0)
        for i,b_ in enumerate(tail[4:]):s.D[b_]=s.up(b_)@about(s.p[b_],rz(.06*sin(a+.5*i))@rx(0))
        arm('.R',lambda t:A(*AR)+A(.03*sin(4*pi*t/240),.015*sin(4*pi*t/240),0,.05*sin(4*pi*t/240),.07*sin(4*pi*t/240)),t);arm('.L',lambda t:A(*AL)+A(.03*sin(4*pi*t/240+.3),.015*sin(4*pi*t/240),0,.06*sin(4*pi*t/240),.10*sin(4*pi*t/240)),t);wing([('rest',1-.06-.05*sin(2*a+.4)),('high',.06+.05*sin(2*a+.4))],1.)
        for suf,y in (('.L',-.7),('.R',.7)):s.leg(suf,s.p['Foot'+suf]+A(0,y,0),np.eye(3),0,A(.45 if suf=='.L' else -.45,-1,.1))
    OFF,ON=37,82
    way=K((0,0),(26,2.2),(OFF,-5.5),(ON,T+5),(90,T+.8),(106,T-.4),(135,T+.2),(155,T))
    lift=K((0,-.35),(12,-1.4),(27,-5.6),(31,-4.6),(OFF,2.0));down=K((ON,1.2),(89,-6.2),(93,-6.0),(106,-4.9),(120,-2.6),(142,-.5),(155,-.35))
    hip=K((0,0),(27,.42),(OFF,.04),(54,-.16),(68,-.06),(ON,.22),(89,.40),(106,.30),(135,.02),(155,0));chest=K((0,-.015),(27,.34),(OFF,-.10),(58,-.34),(70,-.30),(ON,.22),(89,.42),(106,.20),(118,.02),(155,-.015))
    neck=K((0,0),(27,-.24),(OFF,-.06),(58,-.08),(70,.16),(ON,-.14),(89,-.34),(106,-.36),(135,0),(155,0));head=K((0,0),(27,-.34),(OFF,.06),(58,-.12),(70,.28),(ON,-.06),(89,-.36),(106,-.20),(135,0),(155,0))
    jaw=K((0,.04),(24,.0),(OFF,.1),(52,.55),(72,.62),(ON,.3),(88,.16),(97,.66),(114,.60),(130,.08),(155,.04));look=K((0,.70),(18,0),(120,0),(146,.70),(155,.70))
    fan=fans([(0,'rest'),(26,'high'),(30,'high'),(41,'low'),(53,'high'),(56,'high'),(67,'open'),(74,'open'),(85,'fore'),(100,'fore'),(118,'open'),(145,'rest'),(155,'rest')]);size=K((0,1),(28,1.15),(41,1.6),(104,1.6),(142,1),(155,1))
    armR=K((0,AR),(7,(-.10,.78,0,1.45,-.25)),(15,(-.60,.85,0,1.30,-.3)),(28,(-1.10,.60,0,.70,-.45)),(OFF,(.50,.70,.1,.95,-.3)),(54,(2.25,.55,.1,.95,-.55)),(73,(2.60,.50,.1,1.05,-.70)),(ON,(1.15,.20,.3,.40,.10)),(89,(.35,.10,.4,.50,.30)),(104,(.25,.45,.3,.85,-.10)),(136,AR),(155,AR))
    armL=K((0,AL),(7,(-.20,.80,0,1.55,-.4)),(15,(-.60,.85,0,1.35,-.3)),(28,(-1.10,.60,0,.70,-.45)),(OFF+1,(.45,.70,.1,.95,-.3)),(56,(2.20,.58,.1,.95,-.55)),(75,(2.55,.52,.1,1.05,-.70)),(ON+3,(1.15,.20,.3,.40,.10)),(92,(.35,.10,.4,.50,.30)),(107,(.20,.45,.3,1.0,-.20)),(139,AL),(155,AL))
    out=K((0,0),(8,.06),(34,.72),(52,1),(ON,1),(92,1),(112,.75),(150,0),(155,0));rise=K((0,-.25),(27,-.10),(OFF,-.45),(58,-.35),(74,.05),(ON,.22),(91,-.30),(112,-.35),(155,-.25));side=K((0,.2),(56,0),(84,-.25),(100,.35),(130,.2),(155,.2))
    fl=goals([(0,'w',(0,-.7,0),0),(OFF-4,'w',(0,-.7,0),0),(OFF+1,'w',(0,-1.3,2.9),.6),(57,'b',(-.8,-1.6,4.6),.55),(70,'b',(0,-3.6,3.4),-.1),(ON,'w',(1.6,T-1.6,0),0),(126,'w',(1.6,T-1.6,0),0),(142,'w',(0,T-.7,0),0),(155,'w',(0,T-.7,0),0)])
    fr=goals([(0,'w',(0,.7,0),0),(OFF-4,'w',(0,.7,0),0),(OFF+1,'w',(0,.1,2.9),.6),(58,'b',(.8,-.4,3.8),.65),(71,'b',(0,-2.6,3.0),-.1),(ON+1,'w',(-1.6,T+.8,0),0),(116,'w',(-1.6,T+.8,0),0),(132,'w',(0,T+.7,0),0),(155,'w',(0,T+.7,0),0)])
    lean=K((0,0),(27,.34),(OFF,-.35),(57,.35),(ON,-.05),(90,.36),(120,.15),(145,0),(155,0))
    def leap(t):
        if t<OFF:z=lift(t)
        elif t<ON:u=(t-OFF)/(ON-OFF);z=2.0-.8*u+22*(1-abs(2*(u+.06*sin(2*pi*u))-1)**2.5)           # the second beat holds him up at the top, then he drops
        else:z=down(t)
        shake=.5*sin(t*2.1)*np.exp(-(t-ON)/5) if t>ON else 0
        body((0,way(t),z+shake*.5),hip(t),chest(t),neck(t),head(t),jaw(t)+.05*sin(t*1.9)*S(92,97,t)*(1-S(112,120,t)),look(t));tails(out(t),rise(t),side(t))
        arm('.R',armR,t);arm('.L',armL,t);wing(fan(t),size(t));ro=s.D['Root'];l=lean(t)
        for suf,g,k in (('.L',fl,1),('.R',fr,-1)):p,R=g(t,s.p['Foot'+suf],ro);s.leg(suf,p,R,l,A(k*.45,-1,.1))
    s.clip('Stand',240,stand,True,spr,240);s.clip('Leap',155,leap,False,spr,120)
    def feet_(p,duty,way_,up_,mid,bend,wide=0.):
        for suf,k,off in (('.L',1,0),('.R',-1,.5)):y,z,a=gait(p-off,duty,way_,up_,4.8,.55);s.leg(suf,s.p['Foot'+suf]+A(-k*wide,mid+y,z),rx(a),bend+.15*sin(2*pi*(p-off)),A(k*.45,-1,.1))
    def walk(t):
        p=t/54;a=2*pi*p;w=lambda o,n=1:cos(2*pi*n*(p-o))
        body((1.0*w(.31),0,-1.3+.45*w(.31,2)),.08+.015*w(.1,2),.04+.02*w(.2,2),-.05-.02*w(.15,2),-.05-.02*w(.2,2),.04,-.05*w(.0),.045*w(.31),-.10*w(.0));tails(.85,-.22,.34*w(.12))
        g=lambda h:lambda t:A(.16+.30*cos(2*pi*(t/54-h)),.50-.06*cos(2*pi*(t/54-h)),.22,1.42+.05*cos(2*pi*(t/54-h)),-.45+.16*cos(2*pi*(t/54-h))+.10*cos(4*pi*(t/54-.1)));arm('.R',g(.02),t);arm('.L',g(.52),t);wing([('rest',.55+.05*w(.3,2)),('high',.45-.05*w(.3,2))],1.);feet_(p,.63,13,2.6,-.4,.10,.9)
    def run(t):
        p=t/32;w=lambda o,n=1:cos(2*pi*n*(p-o))
        body((.5*w(.19),0,-.9+1.1*w(.45,2)),.30+.03*w(.2,2),.16+.03*w(.3,2),-.24-.03*w(.25,2),-.20-.03*w(.3,2),.22,-.04*w(0),.03*w(.19),-.14*w(0));tails(1,.02,.20*w(.1))
        g=lambda h:lambda t:A(.16+.46*cos(2*pi*(t/32-h)),.66-.14*cos(2*pi*(t/32-h)),.20,1.68+.06*cos(2*pi*(t/32-h)),-.50+.22*cos(2*pi*(t/32-h)));arm('.R',g(.02),t);arm('.L',g(.52),t);wing([('high',.68+.10*w(.4,2)),('open',.32-.10*w(.4,2))],1.15);feet_(p,.40,20,5.0,-2.5,.25,1.6)
    SPEED[s.name]={'Walk':13/(.63*54),'Run':20/(.40*32)}
    low_=[2.9,2.5,2.2,1.8,1.5,1.2,.9,.35]
    s.clip('Walk',54,walk,True,spr,216);s.clip('Run',32,run,True,spr,224)
    def plant(dy=(-.7,.7),bend=0.,out_=0.):
        for suf,k,y in (('.L',1,dy[0]),('.R',-1,dy[1])):s.leg(suf,s.p['Foot'+suf]+A(k*out_,y,0),np.eye(3),bend,A(k*.45,-1,.1))
    lk=lambda q:.66*(1-q)                                          # he looks to his left when he stands; q = 1 straight ahead
    # right claw, then the left one
    aR=K((0,AR),(7,(.40,.95,0,1.30,-.3)),(13,(1.35,1.15,-.1,1.45,-.60)),(20,(1.05,.05,.5,.35,.0)),(26,(.40,-.28,.6,.50,.30)),(38,(-.10,.40,.3,1.25,-.3)),(50,(-.05,.48,.2,1.1,-.2)),(66,AR))
    aL=K((0,AL),(12,(-.15,.50,.3,1.50,-.4)),(22,(.45,.95,0,1.35,-.3)),(29,(1.35,1.15,-.1,1.45,-.60)),(36,(1.05,.05,.5,.35,.0)),(42,(.40,-.28,.6,.50,.30)),(54,(.10,.35,.4,1.20,-.3)),(66,AL))
    at_=K((0,0),(13,-.42),(21,.45),(28,.48),(37,-.42),(45,-.36),(66,0));ah=K((0,0),(12,.02),(21,.20),(28,.08),(37,.24),(46,.16),(66,0))
    def attack(t):
        q=S(0,10,t)*(1-S(50,66,t));body((0,K((0,0),(12,1.2),(21,-2.2),(28,-1.4),(37,-3),(48,-2.2),(66,0))(t),-.35-1.3*q),ah(t),.10*q,-.10*q,-.12*q,K((0,.04),(12,.15),(20,.5),(28,.25),(36,.62),(50,.2),(66,.04))(t),lk(q),0,at_(t));tails(.55*q,-.25,-.9*at_(t))
        arm('.R',aR,t);arm('.L',aL,t);wing([('rest',1-q),('high',.55*q),('open',.45*q)],1+.2*q);plant((-.7-1.2*q,.7+1.2*q),.1*q,.8*q)
    s.clip('Attack',66,attack,False,spr,120)
    # draws breath, bends forward and sweeps the fire from his right to his left: pictures 46 to 104
    dc=K((0,-.015),(34,-.26),(40,-.28),(50,.24),(100,.22),(132,-.015));dn=K((0,0),(34,-.16),(40,-.18),(50,.10),(100,.08),(132,0));dh=K((0,0),(34,-.24),(40,-.22),(50,-.16),(100,-.14),(132,0));dj=K((0,.04),(20,.14),(38,.10),(47,.80),(100,.78),(110,.15),(132,.04))
    def ability(t):
        q=S(0,26,t)*(1-S(108,132,t));o=S(42,50,t)*(1-S(100,112,t));tr=.05*sin(t*2.3)*o;sw=K((0,0),(46,-.42),(54,-.42),(97,.42),(104,.40),(132,0))(t)
        body((0,K((0,0),(36,1.8),(50,-2.0),(100,-1.6),(132,0))(t),-.35-K((0,0),(34,.2),(50,2.6),(100,2.4),(132,0))(t)),K((0,0),(36,-.05),(50,.14),(100,.12),(132,0))(t)+tr*.15,dc(t)+tr*.3,dn(t),dh(t)+tr*.4,dj(t),lk(q)+sw,0,sw*.35);tails(.75*q,-.25,-.5*sw)
        h=lambda e:K((0,e),(30,(-.40,.72,0,1.45,-.35)),(42,(-.48,.78,0,1.50,-.40)),(52,(-.85,.80,0,.75,-.65)),(100,(-.78,.76,0,.80,-.60)),(132,e));arm('.R',h(AR),t);arm('.L',h(AL),t);wing([('rest',1-q),('high',q*(1-o)),('open',q*o)],1+.35*q);plant((-.7-1.4*q,.7+1.4*q),.12*o,1.0*q)
    s.clip('Ability',132,ability,False,spr,120)
    def hit(t):
        q=K((0,0),(5,1),(11,.85),(38,0))(t);body((-.8*q,3.6*q,-.35-1.0*q),-.14*q,-.20*q,.10*q,.16*q,.04+.4*q,.66-.95*q,-.08*q,-.22*q);tails(.35*q,-.2,.3*q)
        h=lambda e,d:K((-6,e),(d,e),(6+d,(.85,.80,.2,1.35,-.65)),(13+d,(.60,.65,.3,1.55,-.45)),(36,e));arm('.R',h(AR,0),t);arm('.L',h(AL,2),t);wing([('rest',1-q),('open',q)],1.);f=K((0,0),(8,1),(22,1),(36,0),(38,0))(t);plant((-.7,.7+3.2*f),0)
    s.clip('Hit',38,hit,False,spr,120)
    def appear(t):
        q=1-K((0,0),(12,0),(26,1),(66,1))(t);o=K((0,0),(18,0),(30,1),(44,.9),(66,0))(t)
        body((0,1.5*q,-.35-5.6*q+.4*o),.50*q-.06*o,.55*q-.24*o,.30*q-.06*o,.45*q-.10*o,.04+.60*o,lk(max(q,o)));tails(.5*o,-.3,.2*o)
        h=lambda e:K((-6,(.75,.12,.55,2.05,.1)),(13,(.75,.12,.55,2.05,.1)),(27,(1.10,.95,-.15,1.45,-.35)),(34,(1.05,1.0,-.15,1.35,-.55)),(43,(.90,.92,-.1,1.45,-.45)),(66,e));arm('.R',h(AR),t);arm('.L',h(AL),t)
        m_=q+o;wing([('rest',max(0,1-m_)),('high',q/max(1,m_)),('open',o/max(1,m_))],1+.4*o);plant((-.7,.7),.3*q,.8*o);s.grow(K((0,.22),(10,.30),(25,1.12),(34,.97),(44,1),(66,1))(t))
    s.clip('Appear',66,appear,False,spr,30);s.save()

# ---- NORTHWIND BIRD -----------------------------------------------------------------------------------------------------
def bird():
    s=Fig('NorthwindBird');T=-TRAVEL['NorthwindBird'];tail=['Tail%d'%i for i in range(5)];tp=[s.p[b] for b in tail]+[A(-23.91,-1.84,3.22)];tdir=[unit(b-a) for a,b in zip(tp,tp[1:])]
    def body(root,pitch,chest,gaze,beak,look=0.,roll=0.,nod=0.,reach=0.):  # gaze = pitch of the head in the world
        R=rx(pitch)@ry(roll);s.D['Root']=M(R,A(*root)+s.p['Root']-R@s.p['Root']);s.rot('Chest',rx(chest));s.free('Head',ry(nod)@rz(look)@rx(gaze));s.D['Head']=M(p=(0,-reach,-.12*reach))@s.D['Head'];s.rot('Beak',rx(beak))
        for b in ('Fringe','Nape','Pack'):s.rot(b,np.eye(3))
    def closed(show,ease=0.):
        for suf,k in (('.L',1),('.R',-1)):s.rot('Wing'+suf,ry(-k*ease)@rz(k*ease*.3),max(show,.001));s.rot('Pinions'+suf,ry(-k*ease*.2))
    def wings(size,pitch,flap,sweep,fold,bend):                # world: pitch of the plane, flap up +, sweep back +; fold 1 = arm shut like a Z; bend = tips up
        for suf,k in (('.L',1),('.R',-1)):
            R=rx(pitch)@ry(-k*flap)@rz(k*sweep);s.free('Arm'+suf,R,max(size,.001))
            s.rot('Fore'+suf,ry(-k*.25*flap*(flap<0))@rz(-k*fold*1.15));s.rot('Hand'+suf,ry(-k*bend*.5)@rz(k*fold*1.75));ax=unit(A(k*.55,-1,0))
            s.rot('Quills'+suf,Ro.from_rotvec(A(0,-k*bend*.9,0)).as_matrix());s.rot('Vanes'+suf,rx(bend*.55))
    def tails(w,lift,spread=0.):
        R=s.D['Root'][:3,:3]
        s.unroll(tail,tdir,w,lambda i:(0,np.arctan(lift*(1-.10*i))),Ro.from_rotvec(Ro.from_matrix(R).as_rotvec()*.35*(1-w)).as_matrix())
    def legs(l,r,pole=A(0,1,.1)):
        for suf,(p,R),k in (('.L',l,1),('.R',r,-1)):
            p=s.ground('Foot'+suf,p,R)
            s.limb('Thigh'+suf,'Shin'+suf,s.p['Foot'+suf],p,s.D['Root'][:3,:3]@A(k*.1,1,.1))      # the joint one sees on a bird is its heel: it bends backwards
            q=at(s.D['Shin'+suf],s.p['Foot'+suf]);s.put('Foot'+suf,R,q)
    vane=[(['Quills'+k],s.p['Quills'+k]+A((1 if k=='.L' else -1)*7,8,0),420,24,5,-9,.45) for k in ('.L','.R')]+[(['Vanes'+k],s.p['Vanes'+k]+A(0,8,0),420,24,5,-9,.45) for k in ('.L','.R')]
    spr=[(tail,tuple(tp[-1]),230,29,.6,[3.4,3.6,4,4,3.2],.34),(['Fringe'],s.p['Fringe']+A(0,-2.5,-3),1100,42,0,-9,.10),(['Nape'],s.p['Nape']+A(0,1,-5),1100,42,0,-9,.10),(['Pack'],s.p['Pack']+A(0,0,5),1600,52,0,-9,.08)]
    def stand(t):
        a=2*pi*t/240;b=sin(2*a);peek=K((0,0),(60,0),(67,.42),(112,.42),(119,-.25),(170,-.25),(178,0),(240,0))      # a bird turns its head in jerks
        body((.3*sin(a),0,-.25+.15*b),.015*b,-.01*b,.02*b,0,peek(t),.015*sin(a),.06*S(60,67,t)*(1-S(112,119,t)));closed(1,.02+.02*b);wings(0,0,0,0,1,0);tails(0,0)
        legs((s.p['Foot.L'],np.eye(3)),(s.p['Foot.R'],np.eye(3)))
    OFF,TOP,DIVE,HIT=30,66,76,99;END=152
    way=K((0,0),(20,1.2),(OFF,-3.5),(TOP,-27),(DIVE,-32),(HIT,T+4.5),(108,T+.4),(125,T),(END,T))
    high=K((0,-.25),(10,-1.0),(21,-4.2),(25,-3.4),(OFF,1.6),(38,11),(46,18),(54,26),(TOP,33),(DIVE-2,33.4),(86,22),(93,9.5),(HIT,1.2),(106,-3.6),(118,-2.2),(136,-.4),(END,-.25))
    pitch=K((0,0),(21,.55),(OFF,.35),(42,.95),(TOP,1.15),(DIVE,1.55),(85,1.95),(93,.55),(HIT-1,-.34),(107,.30),(122,.10),(140,0),(END,0));chest=K((0,0),(21,.12),(OFF,-.05),(TOP,.05),(86,.12),(HIT,-.10),(107,.12),(136,0),(END,0))
    gaze=K((0,0),(21,-.10),(OFF,-.20),(46,.05),(TOP,.50),(DIVE,.90),(85,1.15),(HIT-3,.40),(107,.20),(122,-.10),(140,0),(END,0));beak=K((0,.0),(74,.0),(84,.20),(HIT,.24),(110,.18),(122,0),(END,0))
    shut=K((0,1),(15,1),(19,0),(133,0),(137,1),(END,1));ease=K((0,.02),(10,.12),(18,.75),(20,.8),(132,.75),(146,.05),(END,.02));size=K((0,0),(13,.0),(21,1),(131,1),(139,0),(END,0))
    #          frame  plane  flap  sweep fold  tips
    W=K((0,(.9,-1.1,.5,1,0)),(13,(.9,-.9,.4,.95,0)),(21,(.35,.15,.25,.55,0)),(27,(.10,1.05,.10,.10,-.25)),(37,(.30,-.72,-.12,.0,.50)),(42,(.05,-.05,.25,.55,-.25)),(47,(.05,.95,.10,.15,-.30)),(56,(.28,-.62,-.10,.0,.45)),(TOP,(.10,.28,.0,.03,.18)),
        (DIVE-1,(.30,.26,.06,.10,.15)),(83,(1.05,-.30,.95,.85,.05)),(88,(1.0,-.20,.80,.70,.0)),(94,(-.45,.42,-.18,.05,.35)),(HIT,(-.62,.30,-.34,.0,.42)),(106,(-.10,-.35,-.1,.05,.35)),(113,(.0,.45,.05,.15,-.1)),(122,(.1,.35,.2,.45,0)),(134,(.7,-.85,.4,.95,0)),(140,(.9,-1.1,.5,1,0)),(END,(.9,-1.1,.5,1,0)))
    back=K((0,0),(6,.04),(28,.68),(44,1),(HIT,1),(112,.8),(145,0),(END,0));tl=K((0,-.3),(21,-.1),(OFF,-.35),(44,-.25),(TOP,-.1),(DIVE,.55),(86,1.35),(94,.5),(104,.05),(116,-.05),(140,-.3),(END,-.3))
    fl=goals([(0,'w',(0,0,0),0),(OFF-4,'w',(0,0,0),0),(OFF+2,'w',(0,-.4,1.6),.7),(44,'b',(-.4,2.2,3.6),.9),(83,'b',(-.4,1.6,4.0),.9),(95,'b',(1.0,-7.2,4.2),-.85),(HIT,'w',(1.2,T-1.0,0),0),(130,'w',(1.2,T-1.0,0),0),(142,'w',(0,T,0),0),(END,'w',(0,T,0),0)])
    fr=goals([(0,'w',(0,0,0),0),(OFF-4,'w',(0,0,0),0),(OFF+2,'w',(0,-.4,1.6),.7),(45,'b',(.4,2.6,3.2),.9),(84,'b',(.4,2.0,3.6),.9),(95,'b',(-1.0,-6.4,3.8),-.85),(HIT,'w',(-1.2,T+.8,0),0),(120,'w',(-1.2,T+.8,0),0),(132,'w',(0,T,0),0),(END,'w',(0,T,0),0)])
    def leap(t):
        body((0,way(t),high(t)),pitch(t),chest(t),gaze(t),beak(t));closed(shut(t),ease(t));wings(size(t),*W(t));tails(back(t),tl(t));ro=s.D['Root']
        a=fl(t,s.p['Foot.L'],ro);b=fr(t,s.p['Foot.R'],ro);legs(a,b)
    s.clip('Stand',240,stand,True,spr+vane,240);s.clip('Leap',END,leap,False,spr+vane,120);al=spr+vane
    def feet_(p,duty,way_,up_,mid):
        r=[]
        for suf,off in (('.L',0),('.R',.5)):y,z,a=gait(p-off,duty,way_,up_,4.2,.6);r.append((s.p['Foot'+suf]+A(0,mid+y,z),rx(a)))
        legs(*r)
    def bob(p):                                                    # the head stands still in the world for most of a step, then shoots forward
        u=(2*p)%1;return 1.25-2.5*u/.68 if u<.68 else -1.25+2.5*S(.68,1,u)
    def walk(t):
        p=t/46;w=lambda o,n=1:cos(2*pi*n*(p-o));body((.55*w(.31),0,-.9+.30*w(.31,2)),.10+.02*w(.1,2),.03*w(.3,2),.02,0,0,.035*w(.31),0,bob(p));closed(1,.04+.015*w(.3,2));wings(0,0,0,0,1,0);tails(.12,-.2);feet_(p,.63,10,2.6,-.6)
    def run(t):
        p=t/24;w=lambda o,n=1:cos(2*pi*n*(p-o));body((.3*w(.2),0,-1.1+.75*w(.45,2)),.48+.03*w(.2,2),.05,.06,.05,0,.03*w(.2),0,.9+.5*w(.1,2));closed(1,.62+.07*w(.4,2));wings(0,0,0,0,1,0);tails(.75,.05);feet_(p,.42,14.5,4.2,-1.6)
    SPEED[s.name]={'Walk':10/(.63*46),'Run':14.5/(.42*24)}
    s.clip('Walk',46,walk,True,al,230);s.clip('Run',24,run,True,al,240)
    UP=45.
    def hang(a=0.):                                                # legs drawn up under the tail
        ro=s.D['Root'];legs(*[(at(ro,s.p['Foot'+suf]+A(-k*.4,2.0,3.9+.2*a)),ro[:3,:3]@rx(.9)) for suf,k in (('.L',1),('.R',-1))])
    def fly(t):
        p=t/34;w=lambda o,n=1:cos(2*pi*n*(p-o))                    # wings at the top at 0, down in little more than half the time, up again half folded
        u=(p%1);q=u/.56 if u<.56 else 1+(u-.56)/.44;f=(1-S(0,1,q)) if q<1 else S(1,2,q);up=sin(pi*(q-1)) if q>1 else 0
        body((0,0,UP+1.5*w(.72)),1.15+.05*w(.15),.04*w(.2),.12,0);closed(0,.8);wings(1,.12+(.18*sin(pi*q) if q<1 else -.10*up),-.62+1.62*f,-.06+.24*up,.02+.45*up,(.45*sin(pi*q) if q<1 else -.32*up));tails(1,-.05+.08*w(.5));hang(w(.3))
    def glide(t):
        a=2*pi*t/150;r=.05*sin(a);body((0,0,UP+.8*sin(a+.5)),1.22+.02*sin(2*a),0,.18,0,.05*sin(a+.8),r);closed(0,.8);wings(1,.10+.015*sin(2*a),.20+.03*sin(a+1),.02,.03,.20+.05*sin(3*a));tails(1,.0+.05*sin(a+1.5));hang(.5*sin(a))
    s.clip('Fly',34,fly,True,al,238,UP);s.clip('Glide',150,glide,True,al,150,UP)
    SPEED[s.name].update(Fly=1.1,Glide=1.1)
    foot=lambda l,r,lz=0.,rz_=0.:legs((s.p['Foot.L']+A(0,l,lz),rx(.35*min(1,lz))),(s.p['Foot.R']+A(0,r,rz_),rx(.35*min(1,rz_))))
    # draws back, one hard stroke with the beak
    def attack(t):
        d=K((0,0),(14,1),(21,0),(46,0))(t);h=K((0,0),(14,0),(20,1),(27,.9),(46,0))(t)
        body((0,1.6*d-4.2*h,-.25-1.0*d-1.6*h),-.10*d+.62*h,-.12*d+.20*h,-.16*d+.55*h,K((0,0),(13,.22),(18,.26),(21,0),(46,0))(t),0,0,0,-1.3*d+2.6*h);closed(1,.02+.18*d+.55*h);wings(0,0,0,0,1,0);tails(.12*h,-.2);st_=S(12,19,t)*(1-S(32,42,t));foot(-3.4*st_,.4*st_,1.6*sin(pi*S(12,19,t))+1.2*sin(pi*S(32,42,t)))
    s.clip('Attack',46,attack,False,al,120)
    # stands up tall, opens the wings and throws two gusts forward: pictures 30 and 56
    sh=K((0,1),(10,1),(13,0),(83,0),(87,1),(96,1));si=K((0,0),(8,0),(16,1),(80,1),(88,0),(96,0))
    G_=K((0,(.9,-1.1,.5,1,0)),(8,(.9,-.9,.4,.95,0)),(16,(.1,.3,.35,.5,0)),(23,(-.55,.75,.62,.12,-.25)),(31,(-1.05,.05,-.72,.0,.5)),(37,(-.75,-.05,-.55,.15,.15)),(48,(-.50,.80,.66,.14,-.25)),(57,(-1.10,.05,-.80,.0,.55)),(64,(-.7,.0,-.5,.1,.15)),(74,(.1,.15,.25,.5,0)),(84,(.85,-.9,.42,.95,0)),(90,(.9,-1.1,.5,1,0)),(96,(.9,-1.1,.5,1,0)))
    gp=K((0,0),(10,.16),(23,-.24),(31,.12),(37,.06),(48,-.26),(57,.16),(66,.08),(96,0))
    def ability(t):
        q=S(14,24,t)*(1-S(64,80,t));body((0,K((0,0),(10,.4),(23,1.4),(31,-.8),(48,1.6),(57,-1.2),(96,0))(t),-.25-K((0,0),(10,2.2),(23,-.3),(31,1.5),(48,-.3),(57,1.9),(74,.8),(96,0))(t)),gp(t),.06*q,K((0,0),(23,-.10),(31,.10),(48,-.10),(57,.14),(96,0))(t),.22*q);closed(sh(t),K((0,.02),(12,.75),(80,.75),(92,.05),(96,.02))(t));wings(si(t),*G_(t));tails(.45*q,-.15);foot(0,0)
    s.clip('Ability',96,ability,False,al,120)
    def hit(t):
        q=K((0,0),(5,1),(11,.85),(38,0))(t);h=sin(pi*S(2,12,t));body((.6*q,3.0*q,-.25-.9*q),-.20*q,-.10*q,-.05*q,.26*q,.30*q,.07*q,.16*q);closed(1,.02+.65*q);wings(0,0,0,0,1,0);tails(.25*q,0);f=S(2,12,t)*(1-S(24,35,t));foot(0,2.6*f,0,1.4*h+1.2*sin(pi*S(24,35,t)))
    s.clip('Hit',38,hit,False,al,120)
    E_=K((0,(1.0,-1.0,.5,1,0)),(14,(.9,-.9,.4,.95,0)),(27,(-.15,.85,.05,.0,-.1)),(36,(-.05,.62,.0,.0,.2)),(46,(.05,.45,.15,.25,.05)),(58,(.8,-.85,.42,.95,0)),(64,(.9,-1.1,.5,1,0)),(70,(.9,-1.1,.5,1,0)))
    def appear(t):
        q=1-K((0,0),(12,0),(26,1),(70,1))(t);o=K((0,0),(18,0),(30,1),(42,.9),(62,0),(70,0))(t);body((0,.6*q,-.25-4.4*q),.50*q-.16*o,.20*q,.95*q-.30*o,.26*o);closed(K((0,1),(14,1),(18,0),(57,0),(61,1),(70,1))(t),K((0,.05),(14,.7),(56,.75),(66,.05),(70,.02))(t));wings(K((0,0),(12,0),(20,1),(55,1),(62,0),(70,0))(t),*E_(t));tails(.4*o,-.1);foot(0,0);s.grow(K((0,.22),(10,.30),(25,1.12),(34,.97),(44,1),(70,1))(t))
    s.clip('Appear',70,appear,False,al,30);s.save()

if __name__=='__main__':
    for who in sys.argv[1:] or ['bird','dragon','beast']:globals()[who]()
    print('SPEED (units a picture, the way he really goes while the feet stand still):',{k:{c:round(x,2) for c,x in v.items()} for k,v in SPEED.items()})

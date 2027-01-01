"""NIGEL'S TRANSFORMATIONS: how they move.  Reads forms04/<Name>.glb of nigel_forms.py and writes the clips into game/near/nigel_study/forms04/moves/<Name>.glb.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/nigel_forms_moves.py [bird dragon beast]
Clips (60 a second): Stand (loop, 240) and Leap (once; the jump attack; it really travels, the way lies in the bone Root: TRAVEL below, in units of the game).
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
from face_shapes import Glb,N
SRC=Path(N)/'nigel_study/forms04';OUT=SRC/'moves'
FPS=60;A=lambda *x:np.array(x,float)
C=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])      # sculpt -> GLB
TRAVEL={'NorthwindBird':58.,'FireDragon':50.,'ThunderBeast':72.}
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
        t,k,h,f=[n+suf for n in names];Rl=R@rx(lean);hock=foot+Rl@(s.p[h]-s.p[f]);got=s.limb(t,k,s.p[h],hock,pole);d=got-hock
        if np.linalg.norm(d)>.02:                                               # too far: the hock follows the leg, the foot is lifted only as far as it must be
            q=foot-got;q=unit(q)*np.linalg.norm(s.p[h]-s.p[f]);Rl=turn(Rl@(s.p[f]-s.p[h]),q)@Rl;foot=got+q
        s.put(h,Rl,got);s.D[f]=M(R,at(s.D[h],s.p[f])-R@s.p[f])
    def clip(s,name,count,pose,loop=False,springs=(),warm=0):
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
                    lo=low[i] if isinstance(low,(list,tuple)) else low
                    if x[2]<lo:x[2]=lo;v[2]=max(v[2],0);v*=.9
                    L=np.linalg.norm(want-o);x=o+unit(x-o)*L;R=turn(want-o,x-o);ang=np.linalg.norm(Ro.from_matrix(R).as_rotvec())
                    if ang>most:x=o+turn(want-o,x-o,most/ang)@(want-o);v=v*.6+vt*.4
                    if x[2]<lo and o[2]>lo-L:                                  # lies on the ground: as long as before, but flat
                        h=A(x[0]-o[0],x[1]-o[1],0);x=o+unit(h)*np.sqrt(max(0,L*L-(lo-o[2])**2))+A(0,0,lo-o[2])
                    state[b]=[x,v,want.copy()];R=turn(want-o,x-o);D[b]=M(R,o-R@o)@base
                    for q in s.names:                                           # what hangs on it and has no spring goes along
                        if q in s.par and s.par[q]==b and q not in bones and q in D:D[q]=D[b]@np.linalg.inv(raw[b])@D[q]
            if f>=0:frames.append({b:D[b].copy() for b in s.names})
        if loop:frames.append(frames[0])
        s.clips.append((name,frames));return frames
    def save(s):
        g=s.g;g.j['animations']=[];Ci=np.linalg.inv(C);node={g.j['nodes'][i]['name']:i for i in s.ids}
        for name,frames in s.clips:
            t=g.add(np.arange(len(frames),dtype='f')[:,None]/FPS,'SCALAR',None,True);ch=[];sa=[]
            G=[{b:C@D[b]@Ci@s.rest[b] for b in s.names} for D in frames]
            for b in s.names:
                L=np.array([np.linalg.inv(q[s.par[b]])@q[b] if b in s.par else q[b] for q in G]);size=np.cbrt(np.abs(np.linalg.det(L[:,:3,:3])));q=Ro.from_matrix(L[:,:3,:3]/size[:,None,None]).as_quat()
                for i in range(1,len(q)):
                    if q[i]@q[i-1]<0:q[i]=-q[i]
                out=[('rotation',q,'VEC4')];rest=A(*g.j['nodes'][node[b]]['translation'])
                out.append(('translation',L[:,:3,3],'VEC3')) if np.abs(L[:,:3,3]-rest).max()>.004 else None
                if any(np.abs(z[b][0:3,0:3]-Ro.from_matrix(z[b][:3,:3]/np.cbrt(np.linalg.det(z[b][:3,:3]))).as_matrix()).max()>1e-3 for z in frames) or np.ptp(size)>1e-3 or abs(size[0]-1)>1e-3:out.append(('scale',np.repeat(size[:,None],3,1),'VEC3'))
                for path,v,ty in out:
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

# ---- THUNDER BEAST ------------------------------------------------------------------------------------------------------
def beast():
    s=Fig('ThunderBeast');T=-TRAVEL['ThunderBeast'];tail=['Tail%d'%i for i in range(6)];X=A(1,0,0)
    FR,FL=A(1.0,-11.2,-.1),A(.9,-3.4,6.2)                       # the stance of the drawing: right paw far ahead, left one lifted
    def body(root,rp,loin,chest,neck,head,jaw,roll=0.,yaw=0.,look=0.,tl=(0,0)):
        R=rz(yaw)@rx(rp)@ry(roll);s.D['Root']=M(R,A(*root)+s.p['Root']-R@s.p['Root'])
        s.rot('Loin',rx(loin));s.rot('Chest',rx(chest));s.rot('Neck',rz(look*.45)@rx(neck));s.rot('Head',rz(look*.55)@rx(head));s.rot('Jaw',rx(jaw));s.rot('Fringe',np.eye(3));s.rot('Nape',np.eye(3));s.rot('Pack',np.eye(3))
        for i,b in enumerate(tail):s.rot(b,rx(tl[0]*(.5+.25*i))@rz(tl[1]*(.5+.25*i)))
    def front(suf,pos,R):
        k=1 if suf=='.L' else -1;s.limb('Upper'+suf,'Fore'+suf,s.p['Paw'+suf],pos,A(k*.35,1,.15));p=at(s.D['Fore'+suf],s.p['Paw'+suf]);s.put('Paw'+suf,R,p)
    def hind(suf,pos,R,lean):
        k=1 if suf=='.L' else -1;s.leg(suf,pos,R,lean,A(k*.45,-1,.1),('Thigh','Shin','Ankle','HindPaw'))
    spr=[(tail,at(np.eye(4),s.p['Tail5']+A(.5,.3,-9)),230,19,1.0,2.2,.42),(['Fringe'],s.p['Fringe']+A(0,-3,-3),1100,42,0,-9,.10),(['Nape'],s.p['Nape']+A(0,1,-5),1100,42,0,-9,.10),(['Pack'],s.p['Pack']+A(0,0,7),1600,52,0,-9,.08)]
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
    s.clip('Stand',240,stand,True,spr,240);s.clip('Leap',150,leap,False,spr,120);s.save()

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
        for i,b in enumerate(tail):
            e=A(side*(.3+.12*i),1,lift*(1-.16*i));R=s.D['Root'][:3,:3] if w>0 else np.eye(3);a=turn(tdir[i],e,w);yaw=np.eye(3);s.free(b,Ro.from_rotvec(Ro.from_matrix(R).as_rotvec()*.6*w).as_matrix()@a)
    def arm(suf,goal,frame_,hand):                            # goal = place of the wrist in the frame of the chest
        k=1 if suf=='.L' else -1;c=s.D['Chest'] if frame_ else np.eye(4);p=at(c,A(*goal)*A(k,1,1));s.limb('UpperArm'+suf,'Forearm'+suf,s.p['Hand'+suf],p,c[:3,:3]@A(k*.9,.75,-.25));q=at(s.D['Forearm'+suf],s.p['Hand'+suf]);f=s.D['Forearm'+suf][:3,:3];s.put('Hand'+suf,f@rx(hand),q)
    low=[2.9,2.5,2.2,1.8,1.5,1.2,.9,.35];spr=[(tail,tuple(tp[-1]),210,20,.8,low,.30),(['Fringe'],s.p['Fringe']+A(0,-2.5,-3),1100,42,0,-9,.10),(['Nape'],s.p['Nape']+A(0,1,-5),1100,42,0,-9,.10),(['Pack'],s.p['Pack']+A(0,0,5),1600,52,0,-9,.08)]
    AR,AL=(7.5,-5.6,14.2),(6.3,-5.6,17.2)                         # the arms of the drawing
    def stand(t):
        a=2*pi*t/240;b=sin(2*a)
        body((.35*sin(a),.1*sin(a+1),-.35+.18*b),.01*b,-.015-.02*b,.01*b,.02*sin(2*a+.8),.04+.05*max(0,sin(2*a-.6)),.66+.09*sin(a+.5),.012*sin(a));tails(0.0,0)
        for i,b_ in enumerate(tail[4:]):s.D[b_]=s.up(b_)@about(s.p[b_],rz(.06*sin(a+.5*i))@rx(0))
        arm('.R',A(*AR)+A(0,.25*b,.3*sin(2*a+.5)),1,.10+.05*b);arm('.L',A(*AL)+A(0,.25*b,.3*sin(2*a+.9)),1,.35+.05*b);wing([('rest',1-.06-.05*sin(2*a+.4)),('high',.06+.05*sin(2*a+.4))],1.)
        for suf,y in (('.L',-.7),('.R',.7)):s.leg(suf,s.p['Foot'+suf]+A(0,y,0),np.eye(3),0,A(.45 if suf=='.L' else -.45,-1,.1))
    OFF,ON=37,82
    way=K((0,0),(26,2.2),(OFF,-5.5),(ON,T+5),(90,T+.8),(106,T-.4),(135,T+.2),(155,T))
    lift=K((0,-.35),(12,-1.4),(27,-5.6),(31,-4.6),(OFF,2.0));down=K((ON,1.2),(89,-6.2),(93,-6.0),(106,-4.9),(120,-2.6),(142,-.5),(155,-.35))
    hip=K((0,0),(27,.42),(OFF,.04),(54,-.16),(68,-.06),(ON,.22),(89,.40),(106,.30),(135,.02),(155,0));chest=K((0,-.015),(27,.34),(OFF,-.10),(58,-.34),(70,-.30),(ON,.22),(89,.42),(106,.20),(118,.02),(155,-.015))
    neck=K((0,0),(27,-.24),(OFF,-.06),(58,-.08),(70,.16),(ON,-.14),(89,-.34),(106,-.36),(135,0),(155,0));head=K((0,0),(27,-.34),(OFF,.06),(58,-.12),(70,.28),(ON,-.06),(89,-.36),(106,-.20),(135,0),(155,0))
    jaw=K((0,.04),(24,.0),(OFF,.1),(52,.55),(72,.62),(ON,.3),(88,.16),(97,.66),(114,.60),(130,.08),(155,.04));look=K((0,.70),(18,0),(120,0),(146,.70),(155,.70))
    fan=fans([(0,'rest'),(26,'high'),(30,'high'),(41,'low'),(53,'high'),(56,'high'),(67,'open'),(74,'open'),(85,'fore'),(100,'fore'),(118,'open'),(145,'rest'),(155,'rest')]);size=K((0,1),(28,1.15),(41,1.6),(104,1.6),(142,1),(155,1))
    armR=K((0,AR),(27,(7.6,3.6,17.0)),(OFF,(9.4,-1.0,21.5)),(56,(8.2,-3.4,31.4)),(72,(7.4,-4.6,32.2)),(ON,(5.0,-9.2,23.0)),(88,(3.4,-7.6,17.6)),(104,(5.4,-7.4,15.6)),(135,AR),(155,AR))
    armL=K((0,AL),(27,(7.6,3.9,17.4)),(OFF+1,(9.4,-.6,21.8)),(58,(8.4,-3.0,31.0)),(74,(7.6,-4.2,32.0)),(ON+2,(5.2,-9.0,23.0)),(90,(3.6,-7.6,17.9)),(105,(5.4,-7.4,16.2)),(138,AL),(155,AL))
    hand=K((0,.22),(27,.1),(56,-.7),(72,-.8),(ON+1,.1),(89,.45),(106,-.2),(140,.22),(155,.22))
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
        arm('.R',armR(t),1,hand(t));arm('.L',armL(t),1,hand(t));wing(fan(t),size(t));ro=s.D['Root'];l=lean(t)
        for suf,g,k in (('.L',fl,1),('.R',fr,-1)):p,R=g(t,s.p['Foot'+suf],ro);s.leg(suf,p,R,l,A(k*.45,-1,.1))
    s.clip('Stand',240,stand,True,spr,240);s.clip('Leap',155,leap,False,spr,120);s.save()

# ---- NORTHWIND BIRD -----------------------------------------------------------------------------------------------------
def bird():
    s=Fig('NorthwindBird');T=-TRAVEL['NorthwindBird'];tail=['Tail%d'%i for i in range(5)];tp=[s.p[b] for b in tail]+[A(-23.91,-1.84,3.22)];tdir=[unit(b-a) for a,b in zip(tp,tp[1:])]
    def body(root,pitch,chest,gaze,beak,look=0.,roll=0.,nod=0.):  # gaze = pitch of the head in the world
        R=rx(pitch)@ry(roll);s.D['Root']=M(R,A(*root)+s.p['Root']-R@s.p['Root']);s.rot('Chest',rx(chest));s.free('Head',ry(nod)@rz(look)@rx(gaze));s.rot('Beak',rx(beak))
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
        for i,b in enumerate(tail):e=A(-.05*(1-w),1,lift*(1-.10*i));s.free(b,Ro.from_rotvec(Ro.from_matrix(R).as_rotvec()*.35*(1-w)).as_matrix()@turn(tdir[i],e,w))
    def legs(l,r,pole=A(0,1,.1)):
        for suf,(p,R),k in (('.L',l,1),('.R',r,-1)):
            s.limb('Thigh'+suf,'Shin'+suf,s.p['Foot'+suf],p,s.D['Root'][:3,:3]@A(k*.1,-1,.1));q=at(s.D['Shin'+suf],s.p['Foot'+suf]);s.put('Foot'+suf,R,q)
    vane=[(['Quills'+k],s.p['Quills'+k]+A((1 if k=='.L' else -1)*7,8,0),420,24,5,-9,.45) for k in ('.L','.R')]+[(['Vanes'+k],s.p['Vanes'+k]+A(0,8,0),420,24,5,-9,.45) for k in ('.L','.R')]
    spr=[(tail,tuple(tp[-1]),170,17,.8,[3.2,3.2,3.2,3.2,3.1],.34),(['Fringe'],s.p['Fringe']+A(0,-2.5,-3),1100,42,0,-9,.10),(['Nape'],s.p['Nape']+A(0,1,-5),1100,42,0,-9,.10),(['Pack'],s.p['Pack']+A(0,0,5),1600,52,0,-9,.08)]
    def stand(t):
        a=2*pi*t/240;b=sin(2*a);peek=K((0,0),(60,0),(67,.42),(112,.42),(119,-.25),(170,-.25),(178,0),(240,0))      # a bird turns its head in jerks
        body((.3*sin(a),0,-.25+.15*b),.015*b,-.01*b,.02*b,0,peek(t),.015*sin(a),.06*S(60,67,t)*(1-S(112,119,t)));closed(1,.02+.02*b);wings(0,0,0,0,1,0);tails(0,0)
        legs((s.p['Foot.L'],np.eye(3)),(s.p['Foot.R'],np.eye(3)))
    OFF,TOP,DIVE,HIT=30,66,76,99;END=170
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
        ruffle=S(143,147,t)*(1-S(158,164,t))*sin((t-143)*1.05)
        body((0,way(t),high(t)),pitch(t),chest(t),gaze(t),beak(t),0,.05*ruffle,.20*ruffle);closed(shut(t),ease(t)+.05*abs(ruffle));wings(size(t),*W(t));tails(back(t),tl(t));ro=s.D['Root']
        a=fl(t,s.p['Foot.L'],ro);b=fr(t,s.p['Foot.R'],ro);legs(a,b)
    s.clip('Stand',240,stand,True,spr+vane,240);s.clip('Leap',END,leap,False,spr+vane,120);s.save()

if __name__=='__main__':
    for who in sys.argv[1:] or ['bird','dragon','beast']:globals()[who]()

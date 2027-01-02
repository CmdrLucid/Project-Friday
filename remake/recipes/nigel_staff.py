"""NIGEL AND THE MAGIC STAFF (recipes/magic_staff.py): clips of his own skeleton, kept in a small file beside him, his big GLB stays as it is.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/nigel_staff.py [fit]     -> Heart of Diamond/Staff_Moves.glb (skeleton and clips only, one bone more: Staff)
StaffStand / StaffWalk / StaffRun (loops) = his own Stand / Walk / Run with the staff over the right shoulder, as on the cover the user sent; StaffRaise (once) = off the shoulder, round before him, up over his head.
StaffGrow (once, 64 pictures; user 2027-01-02) = his right hand takes the rolled up snail from his belt (right side, recipes/pack_straps.py), the staff grows in it (magic_staff_roll.py) until its foot stands on the ground = StaffRaise at picture 40.  StaffShoulder (40) = from there onto his shoulder: with the staff out he RESTS as on the cover, StaffStand / StaffWalk / StaffRun (user 2027-01-02).  StaffAway (94) = off the shoulder, it rolls up, back on the belt.
   Their extras, a number for every picture: grown 0..1, hand 0 (on the belt) .. 1 (in his hand), fist 0..1.
Working room: his bind pose (sculpt axes, he looks along -Y, left +X); the node Proportions stretches him UPWARDS only, 1.0757 times (SIZE); the staff is not stretched, so it is set up after that, in the room of the game.
The fist comes from his sword stroke: how the hilt lies in his hand (GRIP) and how far the fingers are shut are read from the clip Slash."""
import sys
from pathlib import Path
import numpy as np
from math import sin,cos,pi
from scipy.spatial.transform import Rotation as Ro,Slerp
here=Path(__file__).resolve().parent;sys.path[:0]=[str(here),str(here.parent/'tools')]
from face_shapes import Glb,N,A as ASSETS
import nigel_forms_moves as F
from nigel_forms_moves import A,M,C,rx,ry,rz,S,K,unit,turn,at
Ci=np.linalg.inv(C)
class Nigel(F.Fig):
    def __init__(s):
        g=s.g=Glb(N+'nigel_study/charm01/Nigel.glb');j=g.j;sk=j['skins'][0];s.n=j['nodes'];s.ids=sk['joints'];s.names=[s.n[i]['name'] for i in s.ids];s.up_={c:i for i,x in enumerate(s.n) for c in x.get('children',[])};s.par={}
        for i in s.ids:
            k=s.up_.get(i)
            while k is not None and k not in s.ids:k=s.up_.get(k)
            if k is not None:s.par[s.n[i]['name']]=s.n[k]['name']
        ib=g.get(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float);s.ib=dict(zip(s.names,ib));s.p={b:Ci[:3,:3]@np.linalg.inv(m)[:3,3] for b,m in s.ib.items()};s.D={};s.clips=[]
        s.SIZE=s.glob({})[s.ids[s.names.index('Hips')]][1,3]/np.linalg.inv(s.ib['Hips'])[1,3];s.kept={a['name']:a for a in j['animations']}
    def local(s,i,pose):
        x=s.n[i];q=pose.get(i,{});m=np.eye(4);m[:3,:3]=Ro.from_quat(q.get('rotation',x.get('rotation',[0,0,0,1]))).as_matrix()*np.array(q.get('scale',x.get('scale',[1,1,1])));m[:3,3]=q.get('translation',x.get('translation',[0,0,0]));return m
    def glob(s,pose):
        out={}
        def go(i):
            if i not in out:out[i]=(go(s.up_[i]) if i in s.up_ else np.eye(4))@s.local(i,pose)
            return out[i]
        for i in range(len(s.n)):go(i)
        return out
    def sample(s,name,t):                                       # skin matrices of one of his own clips, t in seconds, in the working room
        a=s.kept[name];pose={}
        for c in a['channels']:
            q=a['samplers'][c['sampler']];x=s.g.get(q['input'])[:,0];v=s.g.get(q['output']).astype(float);i=int(np.clip(np.searchsorted(x,t,'right')-1,0,max(0,len(x)-2)));p=c['target']['path']
            if len(x)==1 or q.get('interpolation')=='STEP':y=v[min(i+(t>=x[-1]),len(v)-1)]
            else:
                u=np.clip((t-x[i])/(x[i+1]-x[i]),0,1);b=v[i+1]*(-1 if p=='rotation' and v[i]@v[i+1]<0 else 1);y=v[i]*(1-u)+b*u;y=y/np.linalg.norm(y) if p=='rotation' else y
            pose.setdefault(c['target']['node'],{})[p]=y
        G=s.glob(pose);return {b:np.diag([1,1,1/s.SIZE,1])@Ci@G[i]@s.ib[b]@C for b,i in zip(s.names,s.ids)}
    def long(s,name):a=s.kept[name];return float(s.g.get(a['samplers'][0]['input']).max())
    def flesh(s,skip=()):                                       # points of his body with the bone they hang on, for touching
        P=[];B=[]
        for m in s.g.j['meshes']:
            for q in m['primitives']:
                a=q['attributes'];J=s.g.get(a['JOINTS_0']);W=s.g.get(a['WEIGHTS_0']);P.append(s.g.get(a['POSITION'])@Ci[:3,:3].T);B.append(J[np.arange(len(J)),W.argmax(1)])
        P=np.concatenate(P).astype(float);B=np.concatenate(B);ok=~np.isin(B,[s.names.index(b) for b in skip if b in s.names]);return P[ok],B[ok]

def hilt(s):                                                  # middle, way and thickness of the hilt in the rest room of his right hand, while he strikes
    D=s.sample('Slash',.3);inv=np.linalg.inv(D['Hand.R']);Q=[]
    for m in s.g.j['meshes']:
        for q in m['primitives']:
            if 'Grip wrap' not in s.g.j['materials'][q['material']]['name']:continue
            a=q['attributes'];P=s.g.get(a['POSITION'])@Ci[:3,:3].T;J=s.g.get(a['JOINTS_0']);W=s.g.get(a['WEIGHTS_0']);b=[s.names[k] for k in J[np.arange(len(J)),W.argmax(1)]];Q+=[at(inv@D[k],x) for k,x in zip(b,P)]
    Q=np.array(Q);c=Q.mean(0);w=np.linalg.svd(Q-c,full_matrices=False)[2][0];ref=inv[:3,:3]@D['Blade'][:3,:3]@unit(s.p['Blade']-s.p['Sword']);w=w if w@ref>0 else -w;o=Q-c;return c,w,np.ptp(o@w),np.linalg.norm(o-np.outer(o@w,w),axis=1).max()
# ---- what a right arm can do.  Angles in degrees, measured as in moves01.py on the finished pose; the ranges are what he really uses in his approved sword clips (`angles` prints them)
HILT_WAY=A(.069,-.997,-.042)
def angles(D,p,sh,el,wr,H,way=HILT_WAY):
    """bend of the elbow; twist of the forearm (0 thumb up, - palm down); flex and side of the wrist; upper arm: raised from hanging, swung back, across the chest, all against the chest"""
    R=D['Body'][:3,:3];u=unit(el-sh);f=unit(wr-el);k=H[:3,:3]@unit(p['Curl.R']-p['Hand.R']);th=H[:3,:3]@unit(way);g=lambda x:np.degrees(np.arcsin(np.clip(x,-1,1)));up=-u+f*(u@f);t=th-f*(th@f);bend=np.degrees(np.arccos(np.clip(u@f,-1,1)))
    fp=f-th*(th@f);flat=k-th*(k@th);loc=R.T@u;return dict(bend=bend,twist=np.degrees(np.arctan2(f@np.cross(up,t),up@t)),flex=np.degrees(np.arctan2(th@np.cross(fp,flat),fp@flat)),side=g(f@th),raised=np.degrees(np.arccos(np.clip(-loc[2],-1,1))),back=g(loc[1]),across=g(loc[0]))
RANGE=dict(bend=(12,118),twist=(-50,55),flex=(2,58),side=(-4,66),raised=(0,118),back=(-80,18),across=(-84,0));MIDDLE=dict(flex=(30,45),side=(32,55),twist=(0,70))
def strain(a):return sum((max(lo-a[q],a[q]-hi,0)/7.)**2 for q,(lo,hi) in RANGE.items())+sum(((a[q]-m)/w)**2 for q,(m,w) in MIDDLE.items())
# the staff: length, foot = 0; thickness along it (the head lies to one side, see magic_staff.py)
LONG=34.3
bend=lambda z:A(.42*np.sin(z*.17+.5)-.20+.10*np.sin(z*.55),.20*np.sin(z*.13+2)+.06*np.sin(z*.6),0.)      # the wood is a little crooked (the same line as in magic_staff.py): where it is held its middle must be in the fist
def thick(u):return np.interp(u,[0,1,5,11,17,21,24,26,28,29],[.5,.86,.84,.78,.82,.80,.88,1.05,1.28,1.3])
# The staff is half as thick again as his hilt: with the fist of the sword the fingers were inside the wood.  Searched (fist fully shut by its key, fingers turned open again at the knuckles until they lie ROUND the wood, tips outside):
HOLD_AT,HOLD_WAY,OPEN=A(-4.742,-2.856,9.757),A(.069,-.997,-.042),-.77
def about_(p,R):return M(R,p-R@p)
class Arm:
    """his right arm round the staff.  One rule above all (user 2027-01-02: 'sehr unnatuerlich von Arm- und Handgelenk her'): only angles he also uses with the sword, and the forearm turns WITH the hand, the wrist never twists"""
    def __init__(s,n):
        s.n=n;p=n.p;s.S,s.E,s.H=p['Upper arm.R'],p['Forearm.R'],p['Hand.R'];s.l1,s.l2=np.linalg.norm(s.E-s.S),np.linalg.norm(s.H-s.E);s.u0,s.f0=unit(s.E-s.S),unit(s.H-s.E);s.open=about_(p['Curl.R'],Ro.from_rotvec(hilt(n)[1]*OPEN).as_matrix())
    def solve(s,Body,fist,d,roll,psi):                       # hand on the staff; elbow on its circle round the line shoulder - wrist, 0 = hangs down
        T=Ro.from_rotvec(d*roll).as_matrix()@turn(unit(HOLD_WAY),d);wr=fist+T@(s.H-HOLD_AT);sh=at(Body,s.S);v=wr-sh;r=np.linalg.norm(v);far=max(0,r-(s.l1+s.l2-.06))+max(0,1.6-r);r=np.clip(r,1.6,s.l1+s.l2-.06);w=v/np.linalg.norm(v);wr=sh+w*r
        e1=A(0,0,-1)-w*(-w[2]);e1=unit(e1) if np.linalg.norm(e1)>.05 else A(0,1,0);e2=np.cross(w,e1);a=(s.l1**2-s.l2**2+r*r)/(2*r);el=sh+w*a+(e1*cos(psi)+e2*sin(psi))*np.sqrt(max(1e-4,s.l1**2-a*a));return sh,el,wr,T,far
    def angles(s,Body,q):sh,el,wr,T,_=q;return angles({'Body':Body},s.n.p,sh,el,wr,T)
    def turns(s,Body,q):                                       # the three turns, each against the part before it
        sh,el,wr,T,_=q;B=Body[:3,:3];U=turn(B@s.u0,unit(el-sh))@B;F_=turn(T@s.f0,unit(wr-el))@T;return B.T@U,U.T@F_,F_.T@T
    def put(s,D,turns):
        B=D['Body'];U=B[:3,:3]@turns[0];D['Upper arm.R']=M(U,at(B,s.S)-U@s.S);F_=U@turns[1];D['Forearm.R']=M(F_,at(D['Upper arm.R'],s.E)-F_@s.E);T=F_@turns[2];D['Hand.R']=M(T,at(D['Forearm.R'],s.H)-T@s.H);D['Curl.R']=D['Hand.R']@s.open
        return at(D['Hand.R'],HOLD_AT),T@unit(HOLD_WAY)
SKIP=('Upper arm.R','Forearm.R','Hand.R','Curl.R','Sword','Blade','Thigh.L','Thigh.R','Shin.L','Shin.R','Boot.L','Boot.R')
class Flesh:
    def __init__(s,n,many=2600,ears=True):P,B=n.flesh(SKIP);k=np.random.default_rng(1).permutation(len(P))[:many];i=np.where((np.abs(P[:,0])>3.6)&(P[:,2]>23.5)&(P[:,1]>-1.5))[0];k=np.unique(np.r_[k,i[::3]]);s.P,s.B,s.n=P[k],B[k],n      # the ears always
    def at(s,D):
        Q=np.zeros_like(s.P)
        for k in np.unique(s.B):m=D[s.n.names[k]];i=s.B==k;Q[i]=s.P[i]@m[:3,:3].T+m[:3,3]
        return Q
    def hits(s,Q,fist,d,hold,q=None):                          # how deep the staff, the forearm and the lower half of the upper arm are in him
        v=Q-fist;u=v@d;al=u+hold;gap=np.linalg.norm(v-np.outer(u,d),axis=1)-thick(np.clip(al,0,29))-np.where(al>28.5,.9,0);pen=np.where((al>-.3)&(al<34),np.maximum(0,.03-gap),0);o=[float(pen.max())]
        if q is not None:
            sh,el,wr=q[:3];b=0
            for a_,b_,rr in ((sh+(el-sh)*.5,el,1.0),(el,wr,.95)):w=b_-a_;k=np.clip(((Q-a_)@w)/(w@w),0,1);b=max(b,float(np.maximum(0,rr-np.linalg.norm(Q-a_-np.outer(k,w),axis=1)).max()))
            o.append(b);o.append(max(0,max(1.50-np.linalg.norm(np.cross(x-fist,d)) for x in [el+(wr-el)*k for k in (0,.25,.5,.72)]+[sh+(el-sh)*k for k in (.5,.75)])))      # and the staff must not go through the arm itself
        return o,gap
def search(s,arm,fl,D,hold,aim,box,seed=1,rounds=220):
    """one pose: fist, way of the staff, turn of the hand, place of the elbow; aim(fist, d) = what is wanted of it"""
    from scipy.optimize import differential_evolution
    Q=fl.at(D);B=D['Body']
    def parts(x):d=A(cos(x[3])*cos(x[4]),sin(x[3])*cos(x[4]),sin(x[4]));return x[:3],d,arm.solve(B,x[:3],d,x[5],x[6])
    def cost(x):
        f,d,q=parts(x);a=arm.angles(B,q);c=3*strain(a)+40*q[4]**2+8*q[4]+aim(f,d)
        if c>60:return c
        o,_=fl.hits(Q,f,d,hold,q);return c+40*o[0]+12*o[1]+10*o[2]
    r=differential_evolution(cost,list(box)+[(-pi,pi),(-pi,pi)],maxiter=rounds,popsize=16,seed=seed,tol=1e-7,polish=True);f,d,q=parts(r.x);o,_=fl.hits(Q,f,d,hold,q);return r.fun,f,d,q,arm.angles(B,q),[round(v,2) for v in o],r.x
# ---- found by the searches (fit() below repeats them, some minutes).  fist, way of the staff, turn of the hand about it, place of the elbow
CARRY=dict(az=.949,ax=.322,on=A(-3.914,1.65,22.915),g=5.739,roll=-2.636,psi=.361,bow=.042,tilt=.008);HOLD0,HOLD1=12.,17.      # so far from the foot he holds it: on the shoulder, and after it has slid down through his hand
KEYS={10:(A(-7.831,-3.620,20.653),A(.3064,.6405,.7042),-1.687,.406,12.2),20:(A(-6.580,-5.373,18.580),A(.1300,.0527,.9901),-.715,-.080,13.),40:(A(-9.291,-3.642,15.801),A(-.0162,-.0114,.9998),-1.169,-.008,17.),52:(A(-9.291,-3.642,15.801),A(-.0137,-.0099,.9999),-1.228,-.011,17.),65:(A(-6.021,-7.238,25.501),A(.0496,.2044,.9776),-.452,.042,17.)}
GRAB_=(A(0.005,-0.003,0.007),A(0.7762,-0.5629,0.2840),-0.128,-1.509)      # hand on the hanging snail: place beside its held point, way, turn, elbow (`grab` searches it)
class Moves:
    def __init__(s,n):
        s.n=n;s.arm=Arm(n);s.fl=Flesh(n);s.base=n.sample('Stand',0);s.clips=[];c=CARRY;s.cd=A(cos(c['az'])*cos(c['ax']),sin(c['az'])*cos(c['ax']),sin(c['ax']));s.cf=c['on']-s.cd*c['g'];B=s.base['Body'];q=s.arm.solve(B,s.cf,s.cd,c['roll'],c['psi']);s.cturn=s.arm.turns(B,q);print('carry',{k:int(v) for k,v in s.arm.angles(B,q).items()})
    def lay(s,fist,d,xside,hold):                            # the staff itself, in the room of the game (he is stretched upwards, it is not)
        up=np.diag([1,1,s.n.SIZE]);d=unit(up@d);x=xside-d*(xside@d);x=unit(x);R=np.column_stack([x,np.cross(d,x),d]);return M(R,up@fist-d*hold-R@bend(hold))
    def calm(s,base):                                          # the head against the chest: a third of what the clip has, round how it is when he stands
        a=np.linalg.inv(s.base['Body'])@s.base['Head'];b=np.linalg.inv(base['Body'])@base['Head'];R=F.turn3(a[:3,:3],b[:3,:3],.33);p=s.n.p['Head'];return M(R,at(b,p)-R@p)
    def carry(s,clip,count):
        n=s.n;T=n.long(clip);fr=[];worst=0
        for f in range(count):
            base=n.sample(clip,T*f/count);rel=s.calm(base);D={b:base[b].copy() for b in n.names};B=D['Body'];D['Head']=B@rel;hp=at(D['Head'],n.p['Head']);R=B[:3,:3]@ry(CARRY['tilt'])@rx(CARRY['bow'])@B[:3,:3].T;D['Head']=about_(hp,R)@D['Head']
            for b in('Fringe','Nape'):D[b]=D['Head']@np.linalg.inv(base['Head'])@base[b]
            fist,d=s.arm.put(D,s.cturn);worst=max(worst,s.fl.hits(s.fl.at(D),fist,d,HOLD0)[0][0]);fr.append((D,s.lay(fist,d,A(0,0,-1),HOLD0)))
        fr.append(fr[0]);s.clips.append(('Staff'+clip,fr));print('Staff'+clip,count,'staff in him at most',round(worst,2))
    # ---- off the shoulder, its foot on the ground, he gathers himself, up with it: 40 it stands, 64 it is up, 68 to 104 the light runs, 104 he changes
    def body(s,f,c=None):
        n=s.n;b0=s.base
        dip=K((0,0),(8,-.45),(20,.10),(36,-.3),(41,-1.0),(50,-1.9),(54,-2.1),(63,.25),(68,0),(110,0));lean=K((0,0),(8,.03),(20,-.04),(41,.12),(52,.24),(64,-.14),(70,-.10),(110,-.11));twist=K((0,0),(20,-.12),(40,-.10),(52,-.16),(64,.08),(110,.06))
        bow=K((0,CARRY['bow']),(18,.0),(40,.10),(52,.36),(64,-.26),(72,-.34),(110,-.36));aside=K((0,CARRY['tilt']),(6,.24),(13,.24),(22,0),(110,0));look=K((0,0),(7,.14),(13,.10),(24,-.20),(40,-.25),(52,-.12),(66,-.22),(110,-.22));tr=.05*sin(f*2.1)*S(84,104,f);wind=S(70,90,f);back=S(42,50,f);D={}
        sw=K((0,0),(20,-.25),(40,-.15),(52,.50),(64,-.55),(72,-.45),(110,-.50));ou=K((0,0),(20,.18),(52,.10),(64,.70),(72,.62),(110,.66));fx=K((0,0),(20,.15),(52,1.0),(64,.35),(110,.45))      # the free arm answers
        if c=='at 40':return dict(dip=dip(40),lean=lean(40),twist=twist(40),bow=bow(40),aside=aside(40),look=look(40),sw=sw(40),ou=ou(40),fx=fx(40))
        if c:dip,lean,twist,bow,aside,look,sw,ou,fx=(c[k] for k in('dip','lean','twist','bow','aside','look','sw','ou','fx'));tr=wind=back=0
        H=rz(twist(f)*.35)@rx(lean(f)*.25);p0=at(b0['Hips'],n.p['Hips']);D['Hips']=M(H,p0+A(0,0,dip(f))-H@p0)@b0['Hips']
        def part(b,R):q=D[n.par[b]]@np.linalg.inv(b0[n.par[b]])@b0[b];return about_(at(q,n.p[b]),R)@q
        D['Body']=part('Body',rz(twist(f)*.65)@rx(lean(f)*.75+tr*.25));D['Head']=part('Head',rz(look(f))@ry(aside(f))@rx(bow(f)+tr*.3));D['Fringe']=part('Fringe',rx(-.10*wind*(1+.5*sin(f*.9))));D['Nape']=part('Nape',rx(.16*wind*(1+.5*sin(f*.8+1))));n.D=D
        for k,sg in (('.L',1),('.R',-1)):                      # the feet stay, the right one steps back for the thrust
            bt=b0['Boot'+k];u=back*(k=='.R');ank=at(bt,n.p['Boot'+k])+A(-.9,2.9,0)*u+A(0,0,1.2*sin(pi*u));got=n.limb('Thigh'+k,'Shin'+k,n.p['Boot'+k],ank,A(sg*.25,-1,0));R=rz(-.18*u)@bt[:3,:3];D['Boot'+k]=M(R,got-R@n.p['Boot'+k])
        a0=D['Body']@np.linalg.inv(b0['Body'])@b0['Upper arm.L'];R=D['Body'][:3,:3]@rx(-sw(f))@ry(-ou(f))@D['Body'][:3,:3].T;D['Upper arm.L']=about_(at(a0,n.p['Upper arm.L']),R)@a0;q=D['Upper arm.L']@np.linalg.inv(b0['Upper arm.L'])@b0['Forearm.L'];D['Forearm.L']=about_(at(q,n.p['Forearm.L']),Ro.from_rotvec(-(D['Upper arm.L'][:3,:3]@A(1,0,0))*fx(f)).as_matrix())@q
        return D
    def rest(s,D):
        for b in s.n.names:
            if b not in D:D[b]=D[s.n.par[b]]@np.linalg.inv(s.base[s.n.par[b]])@s.base[b] if s.n.par.get(b) in D else s.base[b].copy()
        return D
    def lift(s):
        """the arm swings in its joints from pose to pose (a smooth way through all of them), the staff goes with the hand; between 24 and 40 it slides down through the fist until it stands on the ground"""
        from scipy.spatial.transform import RotationSpline
        n=s.n;rows=[(0,s.cturn),(4,s.cturn)];B0=s.base['Body']
        for f in sorted(KEYS):fist,d,ro,ps,_=KEYS[f];D=s.rest(s.body(f));rows.append((f,s.arm.turns(D['Body'],s.arm.solve(D['Body'],fist,d,ro,ps))))
        rows+=[(70,rows[-1][1]),(110,rows[-1][1])];ts=[r[0] for r in rows];way=[RotationSpline(ts,Ro.from_matrix([r[1][k] for r in rows])) for k in range(3)]
        xs=K((0,(0,0,-1)),(10,(.35,-.2,-.7)),(22,(1,-.15,-.1)),(40,(1,0,0)),(110,(1,0,0)));hold=K((0,HOLD0),(14,12.4),(24,13),(39,HOLD1),(110,HOLD1));fr=[];hits=0;who=None;q=[]
        for f in range(111):
            D=s.body(f);u=[w(f).as_matrix() for w in way]
            if 40<=f<=52:k,l=KEYS[40],KEYS[52];v=(f-40)/12;u=s.arm.turns(D['Body'],s.arm.solve(D['Body'],k[0],unit(k[1]),k[2]+(l[2]-k[2])*v,k[3]+(l[3]-k[3])*v))      # it stands: the arm gives way round it
            fist,d=s.arm.put(D,u);h=hold(f)
            s.rest(D);o,_=s.fl.hits(s.fl.at(D),fist,d,h);
            if 'deep' in sys.argv and o[0]>.05:print(f,round(o[0],2),end='  ')
            if o[0]>hits:hits,who=o[0],f
            sh,el,wr=[at(D[b],n.p[b]) for b in('Upper arm.R','Forearm.R','Hand.R')];a=angles(D,n.p,sh,el,wr,D['Hand.R']);q.append(a);fr.append((D,s.lay(fist,d,xs(f),h)))
        low=min(float(m[2,3]) for _,m in fr);s.clips.append(('StaffRaise',fr));print('StaffRaise 110: staff in him at most %.2f (picture %s), foot of the staff never below %.2f'%(hits,who,low));print('   angles over the whole clip',{k:(int(min(a[k] for a in q)),int(max(a[k] for a in q))) for k in q[0]})
    # ---- the small snail on his belt, taken, grown, put back
    LONG_,GRAB,DONE=64,19,57                                      # pictures; the hand is there; the foot stands on the ground
    def hook(s):                                               # held point, way and side of the snail as it hangs, in his bind pose (working room)
        g=Glb(str(Path(ASSETS)/'Heart of Diamond/Staff_Loop.glb'));r=Glb(str(Path(ASSETS)/'Heart of Diamond/Magic_Staff_Roll.glb')).j['scenes'][0]['extras'];q={x['name']:x for x in g.j['nodes']};Q=Ro.from_quat(q['Hook']['rotation']).as_matrix();h=A(*q['Pivot']['translation'])+A(*q['Hook']['translation'])+Q@(A(*r['held'])-A(*r['eye']));B=Ci[:3,:3];return B@h,B@Q@A(0,1,0),B@Q@A(1,0,0)
    def gbody(s,f):
        e=s.body(40,'at 40');k=lambda n,*p:K((0,0),*p,(54,e[n]*1.0),(s.LONG_,e[n]))
        c=dict(dip=K((0,0),(10,-.25),(24,.1),(40,.15),(50,-.1),(57,-1.25),(64,e['dip'])),lean=K((0,0),(14,.07),(30,-.05),(46,-.08),(57,.15),(64,e['lean'])),twist=k('twist',(16,.10),(34,-.16)),bow=K((0,0),(13,.40),(20,.36),(34,.02),(46,-.08),(57,.16),(64,e['bow'])),aside=k('aside',(14,-.06),(32,.05)),look=K((0,0),(12,-.30),(21,-.34),(36,-.46),(50,-.34),(64,e['look'])),sw=k('sw',(18,-.10),(38,-.25)),ou=k('ou',(18,.06),(38,.24)),fx=k('fx',(20,.20),(38,.30)))
        return s.rest(s.body(f,c))
    def grab(s):
        """the pose in which his fist is round the rim of the hanging snail (searched, kept in GRAB_)"""
        h,d0,_=s.hook();D=s.gbody(s.GRAB);B=D['Body'];F0=at(D['Hips'],h);d0=D['Hips'][:3,:3]@d0;from scipy.optimize import differential_evolution;Q=s.fl.at(D)
        def parts(x):d=A(cos(x[3])*cos(x[4]),sin(x[3])*cos(x[4]),sin(x[4]));return F0+x[:3],d,s.arm.solve(B,F0+x[:3],d,x[5],x[6])
        def cost(x):
            f,d,q=parts(x);c=3*strain(s.arm.angles(B,q))+40*q[4]**2+8*q[4]+14*(x[:3]@x[:3])+1.5*(1-d@d0)
            if c>60:return c
            o,_=s.fl.hits(Q,f,d,0,q);return c+14*o[1]+10*max(0,.9-np.linalg.norm(Q-f,axis=1).min())
        r=differential_evolution(cost,[(-.6,.3),(-.9,.1),(-.5,.7),(0,2*pi),(-.3,1.57),(-pi,pi),(-pi,pi)],maxiter=260,popsize=18,seed=3,tol=1e-7,polish=True);f,d,q=parts(r.x);print('GRAB_=(A(%s),A(%s),%.3f,%.3f)'%(','.join('%.3f'%v for v in r.x[:3]),','.join('%.4f'%v for v in d),r.x[5],r.x[6]),'cost',round(r.fun,2),{k:int(v) for k,v in s.arm.angles(B,q).items()},'miss',round(float(q[4]),2),'lean against the hanging snail',int(np.degrees(np.arccos(np.clip(d@d0,-1,1)))));return r.x[:3],d,r.x[5],r.x[6]
    def grow(s):
        from scipy.spatial.transform import RotationSpline
        n=s.n;h,_,_=s.hook();of,d,ro,ps=GRAB_ or s.grab();D0=s.gbody(0);B=D0['Body'][:3,:3];U,F_,T=(D0[b][:3,:3] for b in('Upper arm.R','Forearm.R','Hand.R'));first=(B.T@U,U.T@F_,F_.T@T);g_=s.GRAB;D=s.gbody(g_);took=s.arm.turns(D['Body'],s.arm.solve(D['Body'],at(D['Hips'],h)+of,d,ro,ps));k=KEYS[40];D=s.rest(s.body(40));last=s.arm.turns(D['Body'],s.arm.solve(D['Body'],k[0],unit(k[1]),k[2],k[3]))
        rows=[(0,first),(2,first),(g_,took),(g_+4,took),(54,last),(s.LONG_,last)];way=[RotationSpline([r[0] for r in rows],Ro.from_matrix([r[1][q] for r in rows])) for q in range(3)];relaxed=np.linalg.inv(D0['Hand.R'])@D0['Curl.R'];fr=[];q=[];low=9
        grown=[float(np.clip((f-28)/(s.DONE-28),0,1)) for f in range(s.LONG_+1)];grown=[v*v*(3-2*v)*.55+v*.45 for v in grown];hand=[float(S(g_,g_+5,f)) for f in range(s.LONG_+1)];fist=[float(S(g_-7,g_+2,f)) for f in range(s.LONG_+1)]
        for f in range(s.LONG_+1):
            D=s.gbody(f);u=[w(f).as_matrix() for w in way]
            if f>=54:D2=D['Body'];u=s.arm.turns(D2,s.arm.solve(D2,k[0],unit(k[1]),k[2],k[3]))      # it stands: the arm gives way round it
            elif f>44:
                D2=D['Body'];v=s.arm.turns(D2,s.arm.solve(D2,k[0],unit(k[1]),k[2],k[3]));w_=S(44,54,f);u=[Slerp([0,1],Ro.from_matrix([a,b]))(w_).as_matrix() for a,b in zip(u,v)]
            fi,dd=s.arm.put(D,u);w_=fist[f];c=F.turn3(relaxed[:3,:3],s.arm.open[:3,:3],w_);p=n.p['Curl.R'];D['Curl.R']=D['Hand.R']@M(c,at(relaxed,p)*(1-w_)+at(s.arm.open,p)*w_-c@p);s.rest(D)
            sh,el,wr=[at(D[b],n.p[b]) for b in('Upper arm.R','Forearm.R','Hand.R')];q.append(angles(D,n.p,sh,el,wr,D['Hand.R']));o=s.fl.hits(s.fl.at(D),fi,dd,0,(sh,el,wr))[0];low=min(low,9-o[1]);fr.append((D,s.lay(fi,dd,A(1,0,0),HOLD1)))
        m=fr[-1][1];print('StaffGrow: arm in him at most %.2f, foot of the staff at the end %.2f high'%(9-low,m[2,3]));print('   angles',{a:(int(min(x[a] for x in q)),int(max(x[a] for x in q))) for a in q[0]})
        s.extra={'StaffGrow':dict(grown=grown,hand=hand,fist=fist)};s.clips.append(('StaffGrow',fr));t=[s.LONG_*(1-f/54) for f in range(55)];near=[int(round(v)) for v in t];lift=next(x for a,x in s.clips if a=='StaffRaise');s.clips.append(('StaffShoulder',lift[40::-1]));s.clips.append(('StaffAway',lift[:40]+[fr[v] for v in near]));s.extra['StaffAway']={a:[1.]*40+[float(np.interp(v,range(s.LONG_+1),b)) for v in t] for a,b in s.extra['StaffGrow'].items()}
    def fit(s):
        """the poses between which the arm swings; prints what belongs into KEYS"""
        up=A(0,0,1);arm,fl=s.arm,s.fl;out={};deg=lambda a:{k:int(v) for k,v in a.items()}
        def one(f,hold,aim,box,seed=1):D=s.rest(s.body(f));r=search(s,arm,fl,D,hold,aim,box,seed);out[f]=(r[1],r[2],r[6][5],r[6][6],hold);print(f,'cost',round(r[0],2),'fist',r[1].round(2),'way',r[2].round(2),deg(r[4]),'hits',r[5],'miss',round(float(r[3][4]),2),flush=True);return r
        one(20,13.,lambda f,d:5*(1-d@unit(A(.15,.10,1)))+.25*np.linalg.norm(f-A(-6.6,-5.4,18.5))**2,((-9,-5),(-8,-3),(15,22),(0,2*pi),(.9,1.57)))
        mid=unit(s.cd*.62+KEYS[20][1]*.38);one(10,12.2,lambda f,d:14*(1-d@mid)+.35*np.linalg.norm(f-(s.cf*.62+KEYS[20][0]*.38+A(-.9,-.5,.3)))**2,((-10,-5),(-6,-1),(17.5,22.5),(0,1.6),(.2,1.2)))
        if 'ten' in sys.argv:f=10;a,b,c,e,h=out[10];print('KEYS 10:(A(%s),A(%s),%.3f,%.3f,%.1f)'%(','.join('%.3f'%v for v in a),','.join('%.4f'%v for v in b),c,e,h));return
        z=HOLD1/s.n.SIZE;r=one(40,HOLD1,lambda f,d:120*(1-d[2])+40*abs(f[2]-z*d[2]),((-9.5,-4.6),(-8.5,-2.5),(z-.4,z+.05),(0,2*pi),(1.40,1.57)));g,w=r[1],r[2]
        one(52,HOLD1,lambda f,d:30*np.linalg.norm(f-g)+200*(1-d@w),((g[0]-.1,g[0]+.1),(g[1]-.1,g[1]+.1),(g[2]-.1,g[2]+.1),(0,2*pi),(1.38,1.57)))
        one(65,HOLD1,lambda f,d:.9*max(0,25.5-f[2])+14*max(0,.94-d[2])+2*(1-d[2])+.25*max(0,f[1]+3.0),((-9,-2),(-9,-1),(20,27.5),(0,2*pi),(.9,1.57)),2)
        for f,(a,b,c,e,h) in out.items():print('KEYS[%d]=(A(%s),A(%s),%.3f,%.3f,%.1f)'%(f,','.join('%.3f'%v for v in a),','.join('%.4f'%v for v in b),c,e,h))
        return out
    def save(s):
        n=s.n;src=n.g.j;up=C@np.diag([1,1,n.SIZE,1])@Ci;g=Glb.__new__(Glb);g.views=[];nodes=[{k:v for k,v in x.items() if k in('name','translation','rotation','scale','children')} for x in src['nodes']];keep=set()
        for i in n.ids:
            while i is not None and i not in keep:keep.add(i);i=n.up_.get(i)
        order=sorted(keep);new={o:k for k,o in enumerate(order)};out=[]
        for o in order:
            x=dict(nodes[o]);x['children']=[new[c] for c in x.get('children',[]) if c in new]
            if not x['children']:del x['children']
            out.append(x)
        root=[new[i] for i in order if i not in n.up_][0];st=len(out);out.append({'name':'Staff'});out[root].setdefault('children',[]).append(st);dm=len(out);out.append({'name':'Nothing','mesh':0,'skin':0});out[root]['children'].append(dm)
        g.j={'asset':{'version':'2.0','generator':'Project Friday / nigel_staff.py'},'bufferViews':[],'accessors':[],'scene':0,'scenes':[{'nodes':[root]}],'nodes':out,'animations':[],'meshes':[{'name':'Nothing','primitives':[{'attributes':{},'indices':0}]}]}
        ib=np.concatenate([np.array([n.ib[b].T.ravel() for b in n.names]),np.eye(4).ravel()[None]]);g.j['skins']=[{'joints':[new[i] for i in n.ids]+[st],'inverseBindMatrices':g.add(ib.astype('f'),'MAT4')}];J=np.zeros((3,4),'B');W=np.zeros((3,4),'f');W[:,0]=1
        g.j['meshes'][0]['primitives'][0]={'attributes':{'POSITION':g.add(np.array([[0,0,0],[.001,0,0],[0,.001,0]],'f'),'VEC3',34962,True),'JOINTS_0':g.add(J,'VEC4',34962),'WEIGHTS_0':g.add(W,'VEC4',34962)},'indices':g.add(np.array([[0],[1],[2]],'H'),'SCALAR',34963)}
        rest=n.glob({});n.up_root=[i for i in order if i not in n.up_][0];ind={b:i for b,i in zip(n.names,n.ids)}
        for name,fr in s.clips:
            t=g.add(np.arange(len(fr),dtype='f')[:,None]/60,'SCALAR',None,True);ch=[];sa=[];G=[{b:up@C@D[b]@Ci@np.linalg.inv(n.ib[b]) for b in n.names} for D,_ in fr]
            def put(node,q,p):
                q=q.copy()
                for i in range(1,len(q)):
                    if q[i]@q[i-1]<0:q[i]=-q[i]
                for path,v,ty in (('rotation',q,'VEC4'),('translation',p,'VEC3')):sa.append({'input':t,'output':g.add(v.astype('f'),ty),'interpolation':'LINEAR'});ch.append({'sampler':len(sa)-1,'target':{'node':node,'path':path}})
            for b in n.names:
                pa=n.up_.get(ind[b]);pn=n.par.get(b);between=np.linalg.inv(rest[n.ids[n.names.index(pn)]])@rest[pa] if pn else rest[pa];L=np.array([np.linalg.inv((x[pn] if pn else np.eye(4))@between)@x[b] for x in G]);put(new[ind[b]],Ro.from_matrix(L[:,:3,:3]).as_quat(),L[:,:3,3])
            big=np.linalg.inv(rest[n.up_root]);Z=np.array([big@C@m@Ci for _,m in fr]);Z[:,:3,:3]/=np.cbrt(np.linalg.det(Z[:,:3,:3]))[:,None,None];      # his root makes everything below it 1.0757 times as large, also the place of the staff: taken out here, its size in staff.gd
            put(st,Ro.from_matrix(Z[:,:3,:3]).as_quat(),Z[:,:3,3]);g.j['animations'].append({'name':name,'channels':ch,'samplers':sa,**({'extras':{a:[round(v,4) for v in b] for a,b in s.extra[name].items()}} if name in s.extra else {})})
        o=Path(ASSETS)/'Heart of Diamond';o.mkdir(parents=True,exist_ok=True);g.save(str(o/'Staff_Moves.glb'));print('saved',o/'Staff_Moves.glb')
if __name__=='__main__':
    s=Nigel();m=Moves(s);m.extra={}
    if 'grab' in sys.argv:m.grab();sys.exit()
    if 'fit' in sys.argv:m.fit();sys.exit()
    m.carry('Stand',60);m.carry('Walk',48);m.carry('Run',40);m.lift();m.grow();m.save()

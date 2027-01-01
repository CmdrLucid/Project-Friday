"""NIGEL AND THE MAGIC STAFF (recipes/magic_staff.py): clips of his own skeleton, kept in a small file beside him, his big GLB stays as it is.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/nigel_staff.py [fit]     -> game/near/nigel_study/staff01/Staff_Moves.glb (skeleton and clips only, one bone more: Staff)
StaffStand / StaffWalk / StaffRun (loops) = his own Stand / Walk / Run with the staff over the right shoulder, as on the cover the user sent; StaffRaise (once) = off the shoulder, round before him, both hands, up over his head.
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
# the staff: length, foot = 0; thickness along it (the head lies to one side, see magic_staff.py)
LONG=34.3
def thick(u):return np.interp(u,[0,1,5,11,17,21,24,26,28,29],[.5,.86,.84,.78,.82,.80,.88,1.05,1.28,1.3])
def fit(s):
    """finds how the staff lies on him: line, place of the fist, turn of the hand, elbow, bow of the head; nothing may go through anything"""
    from scipy.optimize import differential_evolution
    D=s.sample('Stand',0);P,B=s.flesh(('Upper arm.R','Forearm.R','Hand.R','Curl.R','Sword','Blade','Thigh.L','Thigh.R','Shin.L','Shin.R','Boot.L','Boot.R','Friday.00'));pick=np.random.default_rng(1).permutation(len(P))[:6000];P,B=P[pick],B[pick];head=[s.names.index(b) for b in ('Head','Fringe','Nape')];isH=np.isin(B,head);isB=B==s.names.index('Body')
    Q=np.zeros_like(P)
    for k in np.unique(B):m=D[s.names[k]];Q[B==k]=P[B==k]@m[:3,:3].T+m[:3,3]
    neck=at(D['Head'],s.p['Head']);sh=at(D['Body'],s.p['Upper arm.R']);l1=np.linalg.norm(s.p['Forearm.R']-s.p['Upper arm.R']);l2=np.linalg.norm(s.p['Hand.R']-s.p['Forearm.R']);c,w,_,_=hilt(s);want=unit(A(.74,.42,.52));e0=unit(s.p['Hand.R']-s.p['Forearm.R'])
    def build(x,full=False):
        ax,az,sx,sy,sz,g,roll,pole,bow,tilt=x;d=A(cos(az)*cos(ax),sin(az)*cos(ax),sin(ax));on=A(sx,sy,sz)                # on = where it crosses the shoulder; g = how far from there to the fist, towards the foot
        R=ry(tilt)@rx(bow);q=Q.copy();q[isH]=(Q[isH]-neck)@R.T+neck;v=q-on;u=v@d;far=np.linalg.norm(v-np.outer(u,d),axis=1);foot=12.5+g;along=u+foot;gap=far-thick(np.clip(along,0,29))-np.where(along>28.5,.9,0);ok=(along>-.3)&(along<34)
        pg=on-d*g;T=turn(w,d);T=Ro.from_rotvec(d*roll).as_matrix()@T;wrist=pg+T@(s.p['Hand.R']-c);r=np.linalg.norm(wrist-sh);ws=unit(wrist-sh);side=unit(np.cross(ws,A(0,0,1)));pv=side*cos(pole)+np.cross(side,ws)*sin(pole);a=np.clip((l1*l1-l2*l2+r*r)/(2*max(r,.1)),-l1,l1);el=sh+ws*a+pv*np.sqrt(max(0,l1*l1-a*a));fore=unit(wrist-el);bend=np.arccos(np.clip(fore@(T@e0),-1,1))
        pen=np.where(ok,np.maximum(0,.02-gap),0);touch=np.abs(np.min(np.where(ok&isB,gap,9)))
        limb=0
        for a_,b_,rr in ((sh+(el-sh)*.45,el,1.05),(el,wrist,.95)):
            vv=b_-a_;uu=np.clip(((q-a_)@vv)/(vv@vv),0,1);limb+=np.maximum(0,rr-np.linalg.norm(q-a_-np.outer(uu,vv),axis=1)).max()
        vv=wrist-el;uu=np.linspace(.15,.75,7);arm=max(0,max(1.55-np.linalg.norm(np.cross(el+vv*k-on,d)) for k in uu));vv=el-sh;arm+=max(0,max(1.55-np.linalg.norm(np.cross(sh+vv*k-on,d)) for k in np.linspace(.45,1,6)))
        cost=40*(pen**2).sum()/20+60*pen.max()+3*touch+14*(1-d@want)+6*max(0,r-(l1+l2)*.985)**2*10+6*max(0,2.6-r)+4*max(0,bend-.55)**2*4+.5*bend+8*limb+6*arm+3*abs(bow)+3*abs(tilt)+2*max(0,pg[1]+1.2)+.6*max(0,el[2]-sh[2]-.6)
        return (cost,dict(pen=round(float(pen.max()),2),touch=round(float(touch),2),d=d.round(3),on=on.round(2),fist=pg.round(2),elbow=el.round(2),wrist=wrist.round(2),bend=round(float(bend),2),limb=round(float(limb),2),arm=round(float(arm),2),foot=(pg-d*12.5).round(1),reach=round(float(r),2))) if full else cost
    box=[(.25,.75),(.25,1.0),(-4.6,-2.2),(-1.2,2.6),(22.2,25.2),(2.5,7.5),(-pi,pi),(-pi,pi),(-.05,.30),(-.10,.30)];r=differential_evolution(build,box,maxiter=400,popsize=18,seed=3,tol=1e-6,polish=True);return r.x,build(r.x,True)
LIES=dict(d=A(.702,.604,.378),on=A(-2.21,2.45,22.2),g=6.054,roll=-2.748,pole=-1.87,bow=.162)      # found by fit() on 2027-01-02 (four minutes): staff on the right shoulder, behind head and pack
# The staff is half as thick again as his hilt: with the fist of the sword the fingers were inside the wood.  Searched (fist fully shut by its key, fingers turned open again at the knuckles until they lie ROUND the wood, tips outside):
HOLD_AT,HOLD_WAY,OPEN=A(-4.742,-2.856,9.757),A(.069,-.997,-.042),-.77
FIST=12.5                                                      # so far from the foot he holds it
def about_(p,R):return M(R,p-R@p)
class Moves:
    def __init__(s,n):
        s.n=n;s.c,s.w=HOLD_AT,unit(HOLD_WAY);s.open=about_(n.p['Curl.R'],Ro.from_rotvec(hilt(n)[1]*OPEN).as_matrix());s.staff={};b=n.sample('Stand',0);s.base=b;s.l=[np.linalg.norm(n.p[y]-n.p[x]) for x,y in (('Upper arm.R','Forearm.R'),('Forearm.R','Hand.R'))];i=np.linalg.inv(b['Body']);s.rel_on=at(i,LIES['on']);s.rel_d=i[:3,:3]@LIES['d'];s.clips=[]
        h=s.hand(LIES['on']-LIES['d']*LIES['g'],LIES['d'],LIES['roll']);s.low=None
    def hand(s,fist,d,roll):return M(R:=Ro.from_rotvec(d*roll).as_matrix()@turn(s.w,d),fist-R@s.c)
    def follow(s,D,base,done):                                # what has no turn of its own goes with its parent as in the clip
        for b in s.n.names:
            if b not in done:D[b]=D[s.n.par[b]]@np.linalg.inv(base[s.n.par[b]])@base[b] if s.n.par.get(b) in D else base[b].copy()
    def right(s,D,fist,d,roll,pole):                          # fist on the staff, elbow swung by the angle pole round the line shoulder - wrist
        n=s.n;H=s.hand(fist,d,roll);wrist=at(H,n.p['Hand.R']);n.D=D;sh=at(D['Body'],n.p['Upper arm.R']);ws=unit(wrist-sh);side=unit(np.cross(ws,A(0,0,1)));pv=side*cos(pole)+np.cross(side,ws)*sin(pole)
        got=n.limb('Upper arm.R','Forearm.R',n.p['Hand.R'],wrist,pv);D['Hand.R']=M(H[:3,:3],got-H[:3,:3]@n.p['Hand.R']);D['Curl.R']=D['Hand.R']@s.open;return float(np.linalg.norm(got-wrist))
    def lay(s,fist,d,xside):                                  # the staff itself, in the room of the game (he is stretched upwards, it is not)
        up=np.diag([1,1,s.n.SIZE]);d=unit(up@d);x=xside-d*(xside@d);x=unit(x);R=np.column_stack([x,np.cross(d,x),d]);return M(R,up@fist-d*FIST)
    def carry(s,clip,count,shake=0.):
        n=s.n;T=n.long(clip);fr=[];x=v=0.;zs=[n.sample(clip,T*(f%count)/count)['Body'][2,3] for f in range(count)];worst=0
        for f in range(-3*count,count+1):
            i=f%count;base=n.sample(clip,T*i/count);z=zs[i];az=(zs[(i+1)%count]-2*z+zs[i-1])*3600;v+=(-240*x-22*v-az*shake)/60;x+=v/60      # it lies loose: knocks a little on the shoulder
            if f<0:continue
            D={b:base[b].copy() for b in n.names};B=D['Body'];D['Head']=B@np.linalg.inv(base['Body'])@base['Head'];hp=at(D['Head'],n.p['Head']);D['Head']=M(B[:3,:3]@rx(LIES['bow'])@B[:3,:3].T,hp-B[:3,:3]@rx(LIES['bow'])@B[:3,:3].T@hp)@D['Head']
            done={b for b in n.names if b not in('Fringe','Nape','Upper arm.R','Forearm.R','Hand.R','Curl.R')}
            for b in('Fringe','Nape'):D[b]=D['Head']@np.linalg.inv(base['Head'])@base[b]
            d=unit(B[:3,:3]@s.rel_d+A(0,0,x*.02));on=at(B,s.rel_on)+A(0,0,max(0,x*.10));fist=on-d*LIES['g'];worst=max(worst,s.right(D,fist,d,LIES['roll'],LIES['pole']));fr.append((D,s.lay(fist,d,A(0,0,-1))))
        fr[-1]=fr[0];s.clips.append(('Staff'+clip,fr));print('Staff'+clip,count,'hand misses the staff by at most',round(worst,3))
    def lift(s):
        """off the shoulder, foot of the staff on the ground before him, he gathers himself, thrusts it up; pictures: 40 it stands, 64 it is up, 68 to 104 light runs through the roll, 104 he changes (110 pictures)"""
        n=s.n;b0=s.base;B0=b0['Body'];f0=LIES['on']-LIES['d']*LIES['g'];fr=[];worst=0
        fist=K((0,f0),(8,f0+A(-.1,-.3,-.5)),(20,(-7.0,-4.4,21.4)),(30,(-6.9,-5.9,18.2)),(39,(-6.6,-6.0,12.2)),(42,(-6.6,-6.0,12.35)),(52,(-6.5,-5.9,12.2)),(57,(-6.3,-5.6,15.5)),(64,(-4.9,-3.6,26.6)),(67,(-4.8,-3.4,26.1)),(110,(-4.8,-3.4,26.3)))
        way=K((0,LIES['d']),(8,LIES['d']+A(0,0,.05)),(20,(.22,.22,.92)),(30,(.06,-.02,1)),(40,(.0,-.02,1)),(52,(.03,-.06,1)),(58,(.02,.10,1)),(66,(.13,-.12,1)),(110,(.12,-.14,1)))
        roll=K((0,LIES['roll']),(20,-2.2),(40,-1.75),(52,-1.75),(66,-2.3),(110,-2.3));pole=K((0,LIES['pole']),(20,-1.2),(40,-1.15),(52,-1.1),(66,-.55),(110,-.55))
        xs=K((0,(0,0,-1)),(14,(.35,-.2,-.7)),(26,(1,-.15,-.1)),(40,(1,0,0)),(110,(1,.0,0)))
        dip=K((0,0),(8,-.45),(20,.15),(36,-.3),(41,-1.3),(50,-2.3),(54,-2.5),(63,.25),(68,0),(110,0));lean=K((0,0),(8,.03),(20,-.05),(41,.16),(52,.30),(64,-.16),(70,-.11),(110,-.12));twist=K((0,0),(20,-.12),(40,-.10),(52,-.20),(64,.10),(110,.08))
        bow=K((0,LIES['bow']),(18,.0),(40,.10),(52,.42),(64,-.30),(72,-.40),(110,-.42));look=K((0,0),(18,-.20),(40,-.25),(52,-.10),(66,-.22),(110,-.22))
        foot={'.L':K((0,0),(10,0),(110,0)),'.R':K((0,0),(42,0),(50,1),(110,1))}
        sw=K((0,0),(20,-.25),(40,-.15),(52,.55),(64,-.55),(72,-.45),(110,-.50));ou=K((0,0),(20,.18),(52,.10),(64,.75),(72,.66),(110,.70));fx=K((0,0),(20,.15),(52,1.0),(64,.35),(110,.45))
        for f in range(111):
            tr=(.05*sin(f*2.1)*S(84,104,f));D={};hp=n.p['Hips'];H=M(rz(twist(f)*.35)@rx(lean(f)*.25),(0,0,0));p0=at(b0['Hips'],hp);D['Hips']=M(H[:3,:3],p0+A(0,0,dip(f))-H[:3,:3]@p0)@b0['Hips']
            def turnpart(b,R):
                q=D[n.par[b]]@np.linalg.inv(b0[n.par[b]])@b0[b];p=at(q,n.p[b]);return M(R,p-R@p)@q
            D['Body']=turnpart('Body',rz(twist(f)*.65)@rx(lean(f)*.75+tr*.25));D['Head']=turnpart('Head',rz(look(f))@rx(bow(f)+tr*.3));wind=S(70,90,f)
            D['Fringe']=turnpart('Fringe',rx(-.10*wind*(1+.5*sin(f*.9))));D['Nape']=turnpart('Nape',rx(.16*wind*(1+.5*sin(f*.8+1))))
            n.D=D
            for k,sg in (('.L',1),('.R',-1)):                  # feet stay, the right one steps back for the thrust
                bt=b0['Boot'+k];u=foot[k](f);ank=at(bt,n.p['Boot'+k])+(A(-.9,2.9,0)*u+A(0,0,1.2*sin(pi*u)) if k=='.R' else A(0,0,0));got=n.limb('Thigh'+k,'Shin'+k,n.p['Boot'+k],ank,A(sg*.25,-1,0));R=rz(-.18*u*(k=='.R'))@bt[:3,:3];D['Boot'+k]=M(R,got-R@n.p['Boot'+k])
            g=fist(f)+(at(D['Body'],s.rel_on)-at(B0,s.rel_on))*(1-S(6,24,f))+A(tr,0,tr*.6);w=unit(way(f))
            miss=s.right(D,g,w,roll(f),pole(f));worst=max(worst,miss)
            a0=D['Body']@np.linalg.inv(b0['Body'])@b0['Upper arm.L'];sh=at(a0,n.p['Upper arm.L']);R=D['Body'][:3,:3]@rx(-sw(f))@ry(-ou(f))@D['Body'][:3,:3].T;D['Upper arm.L']=M(R,sh-R@sh)@a0;q=D['Upper arm.L']@np.linalg.inv(b0['Upper arm.L'])@b0['Forearm.L'];e=at(q,n.p['Forearm.L']);hinge=D['Upper arm.L'][:3,:3]@A(1,0,0);R=Ro.from_rotvec(-hinge*fx(f)).as_matrix();D['Forearm.L']=M(R,e-R@e)@q
            s.follow(D,b0,set(D));fr.append((D,s.lay(g,w,xs(f))))
        s.clips.append(('StaffRaise',fr));print('StaffRaise',110,'hand misses the staff by at most',round(float(worst),3))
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
        rest=n.glob({});ind={b:i for b,i in zip(n.names,n.ids)}
        for name,fr in s.clips:
            t=g.add(np.arange(len(fr),dtype='f')[:,None]/60,'SCALAR',None,True);ch=[];sa=[];G=[{b:up@C@D[b]@Ci@np.linalg.inv(n.ib[b]) for b in n.names} for D,_ in fr]
            def put(node,q,p):
                q=q.copy()
                for i in range(1,len(q)):
                    if q[i]@q[i-1]<0:q[i]=-q[i]
                for path,v,ty in (('rotation',q,'VEC4'),('translation',p,'VEC3')):sa.append({'input':t,'output':g.add(v.astype('f'),ty),'interpolation':'LINEAR'});ch.append({'sampler':len(sa)-1,'target':{'node':node,'path':path}})
            for b in n.names:
                pa=n.up_.get(ind[b]);pn=n.par.get(b);between=np.linalg.inv(rest[n.ids[n.names.index(pn)]])@rest[pa] if pn else rest[pa];L=np.array([np.linalg.inv((x[pn] if pn else np.eye(4))@between)@x[b] for x in G]);put(new[ind[b]],Ro.from_matrix(L[:,:3,:3]).as_quat(),L[:,:3,3])
            Z=np.array([C@m@Ci for _,m in fr]);put(st,Ro.from_matrix(Z[:,:3,:3]).as_quat(),Z[:,:3,3]);g.j['animations'].append({'name':name,'channels':ch,'samplers':sa})
        o=Path(N)/'nigel_study/staff01';o.mkdir(parents=True,exist_ok=True);g.save(str(o/'Staff_Moves.glb'));print('saved',o/'Staff_Moves.glb')
if __name__=='__main__':
    s=Nigel()
    if 'fit' in sys.argv:x,(c,i)=fit(s);print(round(c,2),[round(float(v),3) for v in x]);print(i);sys.exit()
    m=Moves(s);m.carry('Stand',60);m.carry('Walk',48,.25);m.carry('Run',40,.25);m.lift();m.save()

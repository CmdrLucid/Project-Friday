"""THE SHOULDER STRAPS OF NIGEL'S PACK, and the loop on his belt in which the rolled up magic staff hangs.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/pack_straps.py [IN.glb OUT.glb]
        -> Nigel.glb with one mesh more, 'Shoulder straps' (always there; user 2027-01-02: 'die Rucksackgurt-Aenderung eigentlich auch schon fuer den momentanen Nigel, die muesste man ja generell sehen'); nothing else in his file changes; run again = the old straps come out first
        -> Heart of Diamond/Staff_Loop.glb: ring, cord and the place of the small wooden snail, only when he has found the staff (godot/staff.gd)
Until then his pack had straps at the back only and hung on nothing.  Laid over his real surface (rays from outside, then pulled tight as a strap is), twice: over shirt and leather harness, and over whichever of the four armours lies there = face key 'Over plate' (place.gd _wear, wardrobe.gd).
Both ends vanish in the pack and go with it.  Room = his bind pose."""
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
here=Path(__file__).resolve().parent;sys.path[:0]=[str(here),str(here.parent/'tools')]
from face_shapes import Glb,N,A as ASSETS
A=lambda *x:np.array(x,float);unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
back=lambda P:P[:,[0,2,1]]*A(1,-1,1);gl=lambda P:np.asarray(P)[...,[0,2,1]]*A(1,1,-1)      # GLB <-> working room: he looks along -Y, his left = +X
ARMOURS=['steel_breast/Steel_Breast.glb','nigel_armours/Chrome_Breast.glb','nigel_armours/Shell_Breast.glb','nigel_armours/Hyper_Breast.glb'];SHOP,BASE=2.7,A(0,14.55,.35)      # as in place.gd
def body():
    g=Glb(N+'nigel_study/charm01/Nigel.glb');names=[g.j['nodes'][i]['name'] for i in g.j['skins'][0]['joints']];T=[]
    for m in g.j['meshes']:
        if m['name']=='Shoulder straps':continue            # not over themselves
        for q in m['primitives']:
            a=q['attributes'];P=back(g.get(a['POSITION']).astype(float));J=g.get(a['JOINTS_0']);W=g.get(a['WEIGHTS_0']);ok=np.isin(np.array(names)[J[np.arange(len(J)),W.argmax(1)]],['Body','Hips']);F=g.get(q['indices']).reshape(-1,3).astype(int);F=F[ok[F].all(1)]
            if 'brass' not in g.j['materials'][q['material']]['name']:T.append(P[F])
    return np.concatenate(T)
def plates():
    T=[]
    for f in ARMOURS:
        g=Glb(ASSETS+'/'+f if isinstance(ASSETS,str) else str(Path(ASSETS)/f))
        for m in g.j['meshes']:
            for q in m['primitives']:P=back(g.get(q['attributes']['POSITION']).astype(float)/SHOP+BASE);T.append(P[g.get(q['indices']).reshape(-1,3).astype(int)])
    return np.concatenate(T)
def cast(T,o,d):                                              # from o along d: first hit, inf = none
    a,e1,e2=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0];h=np.cross(d,e2);k=(e1*h).sum(1);ok=np.abs(k)>1e-9;k=np.where(ok,k,1);s=o-a;u=(s*h).sum(1)/k;q=np.cross(s,e1);v=(q@d)/k;t=(e2*q).sum(1)/k;t=t[ok&(u>=0)&(v>=0)&(u+v<=1)&(t>0)];return t.min() if len(t) else np.inf
# the way: a point near the surface and the side it is seen from
WAY=[((-1.75,2.9,19.3),(0,.9,.5)),((-1.95,1.5,20.9),(0,.35,1)),((-2.15,.2,21.2),(0,.1,1)),((-2.25,-1.2,20.9),(0,-.45,.9)),((-2.30,-2.3,19.9),(0,-.95,.35)),((-2.35,-3.0,18.6),(0,-1,.05)),((-2.55,-2.9,17.3),(-.18,-1,0)),((-3.0,-2.1,16.35),(-.65,-.75,0)),((-3.45,-.6,15.75),(-1,-.15,0)),((-3.5,.9,15.4),(-1,.1,0)),((-3.2,2.2,15.2),(-1,.25,0))]
NUM,HALF,THICK=110,.46,.15
def lay(T,sg=1):                                            # sg -1 = his left shoulder
    p=A(*[w[0] for w in WAY])*A(sg,1,1);n=A(*[w[1] for w in WAY])*A(sg,1,1);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=np.linspace(0,s[-1],NUM);P=PchipInterpolator(s,p)(t);Nn=unit(PchipInterpolator(s,n)(t));tan=unit(np.gradient(P,t,axis=0));side=unit(np.cross(tan,Nn));Nn=np.cross(side,tan)
    Nn*=np.sign((Nn*PchipInterpolator(s,n)(t)).sum(1))[:,None];H=np.full(NUM,-9.)
    for j in np.linspace(-1,1,5):
        for i in range(NUM):
            o=P[i]+side[i]*HALF*j+Nn[i]*2.2;h=cast(T,o,-Nn[i]);H[i]=max(H[i],2.2-h if h<3.6 else -9)
    bad=H<-8;H[bad]=np.interp(t[bad],t[~bad],H[~bad]);H=np.maximum(H,-1.2)
    Q=P+Nn*H[:,None]
    for _ in range(60):                                         # pulled tight: it bridges dips, never sinks in
        M=Q.copy();M[1:-1]=(Q[:-2]+Q[2:])/2;up=((M-Q)*Nn).sum(1);Q=Q+Nn*np.maximum(up,0)[:,None]*.9
    k=np.hanning(9);k/=k.sum();h=((Q-P)*Nn).sum(1);h2=np.convolve(np.pad(h,4,mode='edge'),k,'valid');h=np.maximum(h,h2);return P+Nn*(h+.03)[:,None],Nn,side,t
def section(C,Nn,sec,half,thick,lo,hi):
    tan=unit(np.gradient(C,axis=0));side=unit(np.cross(tan,Nn));Nn=np.cross(side,tan);return np.array([[C[i]+side[i]*half*x+Nn[i]*thick*y for x,y in sec] for i in range(lo,hi)])
def strip(V):
    n,m=V.shape[:2];F=[]
    for i in range(n-1):
        for j in range(m-1):a=i*m+j;F+=[[a,a+1,a+m+1],[a,a+m+1,a+m]]
    return V.reshape(-1,3),np.array(F)
SEC=[(-1,0),(-1.02,.50),(-.95,.88),(-.80,1.0),(-.40,1.10),(0,1.13),(.40,1.10),(.80,1.0),(.95,.88),(1.02,.50),(1,0)]
def frame(C,Nn):tan=unit(np.gradient(C,axis=0));side=unit(np.cross(tan,Nn));return tan,side,np.cross(side,tan)
def tube(C,r,nv=10,colour=(120,70,42),shut=False,flat=None):                 # round cord through points; flat = second half axis as a share, along `flat[1]`
    C=np.asarray(C,float);n=len(C);d=np.gradient(C,axis=0) if not shut else np.roll(C,-1,0)-np.roll(C,1,0);d=unit(d);u=unit(np.cross(d,A(.13,.2,.97)+0*d));w=np.cross(d,u);V=[]
    for i in range(n):
        for k in range(nv):a=2*np.pi*k/nv;V.append(C[i]+(u[i]*np.cos(a)+w[i]*np.sin(a))*(r if np.isscalar(r) else r[i]))
    F=[]
    for i in range(n if shut else n-1):
        for k in range(nv):a,b=i*nv+k,i*nv+(k+1)%nv;c,d_=((i+1)%n)*nv+k,((i+1)%n)*nv+(k+1)%nv;F+=[[a,b,d_],[a,d_,c]]
    return np.array(V),np.array(F),np.tile(A(*colour),(len(V),1))
def outward(V,F):                                            # all triangles look out of their own piece
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);return n
def normals(V,F):
    n=outward(V,F);N_=np.zeros_like(V)
    for k in range(3):np.add.at(N_,F[:,k],n)
    return N_/np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-9)
def fix(V,F,inside):                                          # inside = point in the piece for every triangle
    n=outward(V,F);m=V[F].mean(1)-inside;F=F.copy();w=(n*m).sum(1)<0;F[w]=F[w][:,::-1];return F
def straps(T):
    """both straps over the surface T: [material, points, triangles, share of the pack (not the breast) that moves them]"""
    out=[]
    for sg in (1,-1):
        C,Nn,_,t=lay(T,sg);tan,side,Nn=frame(C,Nn);u=t/t[-1];pack=np.clip(np.maximum((.16-u)/.10,(u-.86)/.10),0,1)
        V=section(C,Nn,SEC,HALF,THICK,0,NUM);m=len(SEC);V,F=strip(V);out.append(('leather',V,fix(V,F,np.repeat(C+Nn*.03,m,0)[F[:,0]]),np.repeat(pack,m)))
        # stitches: short threads along both edges
        for e in (-.70,.70):
            for i in range(3,NUM-4,3):
                P=np.array([C[k]+side[k]*HALF*e+Nn[k]*(THICK*1.03+z) for k,z in ((i,-.01),(i+1,.022),(i+2,-.01))]);V,F,_=tube(P,.028,5);out.append(('thread',V,fix(V,F,np.repeat(P,5,0)[F[:,0]]),np.full(len(V),pack[i])))
        # the buckle with which the strap is set, and the leather keeper under it
        k=int(np.argmin(np.abs(C[:,2]-BUCKLE)+9*(C[:,1]>-1)));c,n,s,d=C[k],Nn[k],side[k],tan[k];a=np.linspace(0,2*np.pi,28,endpoint=False);sq=lambda v:np.sign(v)*np.abs(v)**.28
        P=np.array([c+s*sq(np.cos(x))*(HALF+.10)+d*sq(np.sin(x))*.36+n*(THICK+.06) for x in a]);V,F,_=tube(P,.075,8,shut=True);out.append(('brass',V,fix(V,F,np.repeat(P,8,0)[F[:,0]]),np.zeros(len(V))))
        P=np.array([c+n*(THICK+.09)+d*(.34-.68*x) for x in np.linspace(0,1,4)]);V,F,_=tube(P,.05,6);out.append(('brass',V,fix(V,F,np.repeat(P,6,0)[F[:,0]]),np.zeros(len(V))))
        c=c-d*.62;P=np.array([c+s*sq(np.cos(x))*(HALF+.05)+n*(THICK*.55+sq(np.sin(x))*(THICK*.62+.03)) for x in a]);V,F,_=tube(P,.10,6,shut=True);out.append(('edge',V,fix(V,F,np.repeat(P,6,0)[F[:,0]]),np.zeros(len(V))))
    return out
BUCKLE=18.95
MAT={'leather':'Soft leather','thread':'Waxed thread','brass':'brass','edge':'Deep suede'}      # of his pack
def into(src,dst,B,O):
    g=Glb(src);j=g.j
    if j['nodes'][-1].get('name')=='Shoulder straps':
        k=len(j['nodes'])-1;j['nodes'].pop();j['meshes'].pop()
        for n in j['nodes']:
            if k in n.get('children',[]):n['children'].remove(k)
    sk=j['skins'][0]['joints'];names=[j['nodes'][i]['name'] for i in sk];body_,pack_=names.index('Body'),names.index('Pack');a,b=straps(B),straps(O);prim=[]
    for mat in MAT:
        x=[q for q in a if q[0]==mat];y=[q for q in b if q[0]==mat];V=np.concatenate([q[1] for q in x]);V2=np.concatenate([q[1] for q in y]);w=np.concatenate([q[3] for q in x]);F=[];k=0
        for q in x:F.append(q[2]+k);k+=len(q[1])
        F=np.concatenate(F);n1,n2=normals(V,F),normals(V2,F);J=np.zeros((len(V),4),'B');J[:,0]=body_;J[:,1]=pack_;W=np.zeros((len(V),4),'f');W[:,0]=1-w;W[:,1]=w
        at={'POSITION':g.add(gl(V).astype('f'),'VEC3',34962,True),'NORMAL':g.add(gl(n1).astype('f'),'VEC3',34962),'JOINTS_0':g.add(J,'VEC4',34962),'WEIGHTS_0':g.add(W,'VEC4',34962)}
        if mat=='leather':m=len(SEC);r=np.arange(len(V));at['TEXCOORD_0']=g.add(np.column_stack([.30+.035*(r%m),.25+.0045*((r//m)%NUM)]).astype('f'),'VEC2',34962)
        idx=next(i for i,m_ in enumerate(j['materials']) if m_['name']==MAT[mat]);prim.append({'material':idx,'attributes':at,'indices':g.add(F.reshape(-1,1).astype('H'),'SCALAR',34963),'targets':[{'POSITION':g.add(gl(V2-V).astype('f'),'VEC3',34962,True),'NORMAL':g.add(gl(n2-n1).astype('f'),'VEC3',34962)}]})
        print('  ',mat,len(F),'triangles, moved for a plate by at most',np.linalg.norm(V2-V,axis=1).max().round(2))
    j['meshes'].append({'name':'Shoulder straps','primitives':prim,'weights':[0.0],'extras':{'targetNames':['Over plate']}});flap=next(i for i,n in enumerate(j['nodes']) if n.get('name')=='Pack flap');j['nodes'].append({'name':'Shoulder straps','mesh':len(j['meshes'])-1,'skin':0});next(n for n in j['nodes'] if flap in n.get('children',[]))['children'].append(len(j['nodes'])-1);g.save(dst);print(dst,Path(dst).stat().st_size//1000,'kB')
def build(T):
    """band and ring on his belt, on the right side where the sword is not (user 2027-01-02)"""
    parts=[];n=unit(A(-.40,-.92,0));s=A(-n[1],n[0],0)*-1;tan=A(0,0,-1);o=A(-2.25,0,14.2)+n*8;c=o-n*cast(T,o,-n)
    def add(pts,r,colour,nv=10,shut=False):V,F,K=tube(pts,r,nv,colour,shut);mid=np.repeat(np.asarray(pts,float),nv,0);parts.append((V,fix(V,F,mid[F[:,0]]),K))
    # a band sewn round the strap, a brass ring in it, from the ring a cord loop in which the snail lies
    sq=lambda v,e:np.sign(v)*np.abs(v)**e;a=np.linspace(0,2*np.pi,28,endpoint=False)
    for h in (-.16,0,.16):add([c+s*h+n*(.02+sq(np.cos(x),.5)*.20)+A(0,0,1)*sq(np.sin(x),.35)*.96 for x in a],.095,(92,50,30),8,True)      # a thong wound three times round the belt
    rc=c+n*.42+tan*1.20;add([rc+s*np.cos(x)*.27+tan*np.sin(x)*.27 for x in a[::1]],.062,(226,176,78),8,True)
    return parts,c,n,tan,s,rc
def write(B):
    """Staff_Loop.glb (bone Hips): Ring = thong and brass ring on the belt; Pivot = where the cord hangs in the ring; Out = direction away from him; Cord = the cord, its origin is the pivot; Hook = middle (eye) of the snail seen from the pivot, +Z of it looks forwards"""
    from scipy.spatial.transform import Rotation as Ro
    g=Glb.__new__(Glb);g.views=[];g.j={'asset':{'version':'2.0','generator':'Project Friday / pack_straps.py'},'bufferViews':[],'accessors':[],'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'Staff_Loop','children':[]}],'materials':[{'name':'Loop leather','pbrMetallicRoughness':{'baseColorFactor':[.085,.030,.012,1],'metallicFactor':0,'roughnessFactor':.7}},{'name':'Loop brass','pbrMetallicRoughness':{'baseColorFactor':[.78,.37,.05,1],'metallicFactor':.66,'roughnessFactor':.34}}],'meshes':[]};j=g.j
    def node(**k):j['nodes'][0]['children'].append(len(j['nodes']));j['nodes'].append(k)
    def mesh(name,parts):
        pr=[]
        for mat,V,F in parts:pr.append({'material':mat,'attributes':{'POSITION':g.add(gl(V).astype('f'),'VEC3',34962,True),'NORMAL':g.add(gl(normals(V,F)).astype('f'),'VEC3',34962)},'indices':g.add(F.reshape(-1,1).astype('I'),'SCALAR',34963)})
        j['meshes'].append({'name':name,'primitives':pr});node(name=name,mesh=len(j['meshes'])-1)
    parts,c,n,tan,s,rc=build(B);l=[(p[0],p[1]) for p in parts[:3]];V=np.concatenate([p[0] for p in l]);k=np.cumsum([0]+[len(p[0]) for p in l]);F=np.concatenate([p[1]+q for p,q in zip(l,k)]);mesh('Ring',[(0,V,F),(1,parts[3][0],parts[3][1])]);node(name='Pivot',translation=gl(rc).tolist());node(name='Out',translation=gl(n).tolist());print('belt',c.round(2),'ring',rc.round(2))
    f=unit(n+A(0,0,.12));z=A(0,0,1);x=unit(np.cross(z,-f))*-1;x=x if x[0]>0 else -x;mid=n*.80-z*1.40;o=mid+z*.70-x*.08;loop=np.array([o+f*np.cos(a)*.80+z*(np.sin(a)*(.50+(.16 if np.sin(a)>0 else 0))) for a in np.linspace(0,2*np.pi,28,endpoint=False)]);V,F,_=tube(loop,.085,8,shut=True);F=fix(V,F,np.repeat(loop,8,0)[F[:,0]]);top=min(loop,key=lambda p:np.linalg.norm(p));P=np.array([-z*.22,top*.5-z*.14,top]);V2,F2,_=tube(P,.085,8);F2=fix(V2,F2,np.repeat(P,8,0)[F2[:,0]]);mesh('Cord',[(0,np.concatenate([V,V2]),np.concatenate([F,F2+len(V)]))])
    zz=gl(f);yy=A(0,1,0);xx=unit(np.cross(yy,zz));yy=np.cross(zz,xx);node(name='Hook',translation=gl(mid).tolist(),rotation=Ro.from_matrix(np.column_stack([xx,yy,zz])).as_quat().tolist())
    o=Path(ASSETS)/'Heart of Diamond/Staff_Loop.glb';g.save(str(o));print(o,o.stat().st_size//1000,'kB')
if __name__=='__main__':
    B=body();O=np.concatenate([B,plates()]);F_=sys.argv[1:3] or [N+'nigel_study/charm01/Nigel.glb']*2;into(F_[0],F_[1],B,O);write(B)

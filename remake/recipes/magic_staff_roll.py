"""THE WOODEN STAFF ROLLS ITSELF UP: the same wood as magic_staff.py (not one point of it changed at full size), on a skeleton of small joints along its middle line, with one clip 'Roll'.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/magic_staff_roll.py     -> Heart of Diamond/Magic_Staff_Roll.glb      (no Blender; magic_staff.py first)
User 2027-01-02, how he carries it day by day: 'Ohne Gebrauch rollt es sich ganz zu einer kleinen Holzschnecke zusammen ... Braucht er ihn, waechst der Stab in seiner Hand.' (it hangs on his belt)
Clip Roll, 0 to 1 second = how far it has grown (not a speed): 0 = the snail, WIDE across, 1 = the staff as it was approved.  First it straightens while it is still small (the foot end first, as a fern), then it shoots up and down; so its foot does not swing across him.
The point HELD units above the foot never moves and always points up: that is where his fist is, so nothing slides in his hand.  Origin = foot of the full staff, as in Magic_Staff.glb."""
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Ro
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent.parent/'tools')]
from face_shapes import Glb,A as ASSETS
from staff_line import mid,step
WIDE,TURNS,NEXT=2.75,2.55,.46                    # across; how often round; the next turn is so much smaller
HELD=17.                                      # nigel_staff.py HOLD1
STEPS=48;BONES=52
END=step[-1];g=Glb(str(Path(ASSETS)/'Heart of Diamond/Magic_Staff.glb'));q=g.j['meshes'][0]['primitives'][0];P=g.get(q['attributes']['POSITION']).astype(float);P=P[:,[0,2,1]]*[1,-1,1];s_=g.get(q['attributes']['TEXCOORD_0'])[:,0]*END      # back into the room of the recipe
w=(s_>6)&(s_<24);low=np.median(P[w,2]-np.interp(s_[w],step,mid[:,2]));line=mid.copy();line[:,2]+=low
# ---- full size: place, direction (angle in the plane of the roll, unwound), thickness
S=np.linspace(0,END,900);own=lambda a:PchipInterpolator(step,a)(S);X1=np.column_stack([own(line[:,0]),own(line[:,2])]);Y1=own(line[:,1]);r1=own(line[:,3]);d1=own(line[:,4]);t=np.gradient(X1,S,axis=0)
soft=lambda a,n:np.convolve(np.pad(a,n,mode='edge'),np.hanning(2*n+1)/np.hanning(2*n+1).sum(),'valid');th1=soft(np.unwrap(np.arctan2(t[:,1],t[:,0])),9);la1=np.linalg.norm(t,axis=1)
# ---- the snail: a winding whose turns touch each other, the foot end outside, the eye inside
b=-np.log(NEXT)/(2*np.pi);c=(1-NEXT)/(1+NEXT);start=WIDE/2/(1+c)/(1+NEXT**.5)*2;head=step[63]      # the shaft ends there
phi=PchipInterpolator([0,head*.5,head,END],np.array([0,.50,1.12,TURNS])*2*np.pi)(S);R=start*np.exp(-b*phi);r0=c*R*np.interp(phi,[0,.5,1.3],[.72,.9,1.])
e_=phi/(2*np.pi)-(TURNS-.62);fill=np.clip(e_/.62,0,1);fill=fill*fill*(3-2*fill);eye_r=.98*(1-c)*start*np.exp(-b*2*np.pi*(TURNS-.80));R*=1-fill*.97;r0=r0*(1-fill)+eye_r*fill      # the eye: the end of the wood fills the middle
curve=np.column_stack([-R*np.cos(phi),R*np.sin(phi)]);v_=np.gradient(curve,S,axis=0);th0=np.unwrap(np.arctan2(v_[:,1],v_[:,0]));la0=np.linalg.norm(v_,axis=1)
d0=np.interp(phi/(2*np.pi),[0,.3,1.,1.8,TURNS],[.50,.58,.62,.60,.50])*WIDE/2.75                  # it bulges in the middle as a snail does
th0+=np.round((th1[0]-th0[0])/(2*np.pi))*2*np.pi
ease=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1));hold=int(np.searchsorted(S,HELD))
def state(g_):
    """line, direction, stretch along, thickness, depth of the wood when it has grown so far"""
    if g_>=1:return X1,Y1,th1,np.ones_like(S),np.ones_like(S),np.ones_like(S)
    far=S/END;w=ease((g_*2.6-far)/.55)*(far<.62)+ease((g_*2.0-far)/.9)*(far>=.62);w=soft(w,40);w=w*(1-ease((g_-.9)/.1))+ease((g_-.9)/.1);v=ease((g_-.16-.16*far)/.66);th=th0*(1-w)+th1*w;la=np.exp(np.log(la0)*(1-v)+np.log(la1)*v);ro=np.exp(np.log(r0/r1)*(1-v));de=np.exp(np.log(d0/d1)*(1-v))
    f=la[:,None]*np.column_stack([np.cos(th),np.sin(th)]);X=np.vstack([[0,0],np.cumsum((f[1:]+f[:-1])/2*np.diff(S)[:,None],axis=0)])
    full=ease(g_);goal=th1[hold];a=goal-th[hold];M=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);X=(X-X[hold])@M.T+X1[hold];return X,Y1[hold]+(Y1-Y1[hold])*v,th+a,la/la1,ro,de
# ---- joints: no parents (each has a stretch of its own), four to a point
at=np.linspace(0,END,BONES);kk=np.clip(np.searchsorted(S,at),0,len(S)-1);gl=lambda v:np.asarray(v)[...,[0,2,1]]*[1,1,-1]
def joints(g_):
    X,Y,th,la,ro,de=state(g_);p=gl(np.column_stack([X[kk,0],Y[kk],X[kk,1]]));a=th[kk];t=np.column_stack([np.cos(a),np.sin(a),0*a]);n=np.column_stack([-np.sin(a),np.cos(a),0*a]);z=np.tile([0.,0,1],(BONES,1));return p,np.stack([t,n,z],2),np.column_stack([la[kk],ro[kk],de[kk]])
u=s_/(END/(BONES-1));i0=np.clip(np.floor(u).astype(int),0,BONES-2);f=np.clip(u-i0,0,1);J=np.clip(np.column_stack([i0-1,i0,i0+1,i0+2]),0,BONES-1);W=np.column_stack([(1-f)**3,3*f**3-6*f**2+4,-3*f**3+3*f**2+3*f+1,f**3])/6
W=W.astype('f');W/=W.sum(1,keepdims=True)
p1,R1,_=joints(1.);ib=np.tile(np.eye(4),(BONES,1,1));ib[:,:3,:3]=R1;ib[:,:3,3]=p1;ib=np.linalg.inv(ib)
q['attributes']['JOINTS_0']=g.add(J.astype('B'),'VEC4',34962);q['attributes']['WEIGHTS_0']=g.add(W,'VEC4',34962)
quat=lambda R:Ro.from_matrix(R).as_quat();r_=quat(R1)
g.j['nodes']=[{'name':'Magic_Staff_Roll','children':[1,2]},{'name':'Magic_Staff','mesh':0,'skin':0},{'name':'Foot','children':list(range(3,3+BONES))}]+[{'name':'Wood.%02d'%k,'translation':p1[k].tolist(),'rotation':r_[k].tolist()} for k in range(BONES)];g.j['scenes']=[{'nodes':[0]}]
g.j['skins']=[{'joints':[2]+list(range(3,3+BONES)),'inverseBindMatrices':g.add(np.concatenate([np.eye(4).ravel()[None],ib.transpose(0,2,1).reshape(-1,16)]).astype('f'),'MAT4')}]
q['attributes']['JOINTS_0']=g.add((J+1).astype('B'),'VEC4',34962)
# the round end of the wood in the eye of the snail: a bead of its own on a joint of its own; in the full staff the mesh is closed there, the bead is gone
def bead(nu=22,nv=12):
    a=np.linspace(0,2*np.pi,nu,endpoint=False);h=np.linspace(-1,1,nv+2)[1:-1];h=np.sin(h*np.pi/2);V=[[0,-1,0]]+[[np.sqrt(1-k*k)*np.cos(x),k,np.sqrt(1-k*k)*np.sin(x)] for k in h for x in a]+[[0,1,0]];n=len(V)-1;F=[[0,1+(i+1)%nu,1+i] for i in range(nu)]+[[n,n-nu+i,n-nu+(i+1)%nu] for i in range(nu)]
    for j in range(len(h)-1):
        for i in range(nu):o=1+j*nu;k=(i+1)%nu;F+=[[o+i,o+k,o+nu+i],[o+k,o+nu+k,o+nu+i]]
    V=np.array(V,float);F=np.array(F);m=V[F].mean(1);N_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F=F[:,::-1] if (m*N_).sum()<0 else F;return V,F
BV,BF=bead();around=np.hypot(BV[:,0],BV[:,2]);turn_=np.arctan2(BV[:,2],BV[:,0]);ring=np.clip(.5+.5*np.cos(around*9-turn_),0,1)**3*(around>.12)*(around<.85)+np.clip((around-.72)/.28,0,1);lin=lambda c_:((np.asarray(c_)/255+.055)/1.055)**2.4
BC=np.hstack([lin([232,194,142])*(1-.62*np.clip(ring,0,1)[:,None])+lin([96,58,35])*.62*np.clip(ring,0,1)[:,None],np.ones((len(BV),1))])
def eye_at(g_):X,Y=state(g_)[:2];k=max(1e-3,1-g_/.34);return gl([X[-1,0]+.05*k,Y[-1],X[-1,1]-.14*k]),np.array([EYE[0]*k,EYE[1]*k,EYE[0]*k])
EYE=(.60*WIDE/2.75,.74*WIDE/2.75);at1=q['attributes'];n0=len(P);many=lambda k,add,kind:g.add(np.concatenate([g.get(at1[k]),np.asarray(add)]).astype(g.get(at1[k]).dtype),kind,34962,k=='POSITION')
I=np.concatenate([g.get(q['indices']).ravel(),(BF+n0).ravel()]).astype('I');q['indices']=g.add(I.reshape(-1,1),'SCALAR',34963);on=np.zeros((len(BV),4));on[:,0]=BONES+1;wt=np.zeros((len(BV),4));wt[:,0]=1
for k,add,kind in (('POSITION',BV,'VEC3'),('NORMAL',BV,'VEC3'),('COLOR_0',BC,'VEC4'),('TEXCOORD_0',np.tile([1.,.9],(len(BV),1)),'VEC2'),('JOINTS_0',on,'VEC4'),('WEIGHTS_0',wt,'VEC4')):at1[k]=many(k,add,kind)
sk=g.j['skins'][0];en=3+BONES;sk['joints'].append(en);g.j['nodes'][2]['children'].append(en);g.j['nodes'].append({'name':'Eye','translation':eye_at(1)[0].tolist(),'scale':[.001]*3});sk['inverseBindMatrices']=g.add(np.concatenate([g.get(sk['inverseBindMatrices']),np.eye(4).ravel()[None]]).astype('f'),'MAT4')
key=[joints(k/STEPS) for k in range(STEPS+1)];tt=g.add(np.arange(STEPS+1,dtype='f')[:,None]/STEPS,'SCALAR',None,True);ch=[];sa=[]
for k in range(BONES):
    Q=np.array([quat(x[1][k]) for x in key])
    for i in range(1,len(Q)):Q[i]*=np.sign(Q[i]@Q[i-1]) or 1
    for path,v,ty in (('translation',np.array([x[0][k] for x in key]),'VEC3'),('rotation',Q,'VEC4'),('scale',np.array([x[2][k] for x in key]),'VEC3')):sa.append({'input':tt,'output':g.add(v.astype('f'),ty),'interpolation':'LINEAR'});ch.append({'sampler':len(sa)-1,'target':{'node':3+k,'path':path}})
for path,v in (('translation',[eye_at(k/STEPS)[0] for k in range(STEPS+1)]),('scale',[eye_at(k/STEPS)[1] for k in range(STEPS+1)])):sa.append({'input':tt,'output':g.add(np.array(v).astype('f'),'VEC3'),'interpolation':'LINEAR'});ch.append({'sampler':len(sa)-1,'target':{'node':en,'path':path}})
g.j['animations']=[{'name':'Roll','channels':ch,'samplers':sa}];g.j['asset']['generator']='Project Friday / magic_staff_roll.py'
# ---- measure
def skin(x):
    p,Rm,sc=x;M=np.tile(np.eye(4),(BONES,1,1));M[:,:3,:3]=Rm*sc[:,None,:];M[:,:3,3]=p;M=M@ib;V=np.column_stack([gl(P),np.ones(len(P))]);return sum(W[:,k,None]*np.einsum('nij,nj->ni',M[J[:,k]],V) for k in range(4))[:,:3]
for k in (0,12,24,36,48):V=skin(key[k]);print('grown %.2f: %s wide, %s high, %s deep'%((k/STEPS,)+tuple(np.ptp(V,0).round(2))),'foot',V[:,1].min().round(2))
V=skin(key[0]);print('full size: largest difference to the approved staff',np.abs(skin(key[-1])-gl(P)).max().round(5));X0=state(0)[0];eye=X0[-1];print('SNAIL held point',gl([X1[hold,0],Y1[hold],X1[hold,1]]).round(3).tolist(),'eye',gl([eye[0],Y1[hold],eye[1]]).round(3).tolist(),'box',V.min(0).round(2).tolist(),V.max(0).round(2).tolist())
g.j['scenes'][0]['extras']={'held':gl([X1[hold,0],Y1[hold],X1[hold,1]]).round(4).tolist(),'eye':gl([eye[0],Y1[hold],eye[1]]).round(4).tolist()}
o=Path(ASSETS)/'Heart of Diamond/Magic_Staff_Roll.glb';g.save(str(o));print(o,o.stat().st_size//1000,'kB')
# ---- the thing in the menu and in a chest: the same wood, leaning; its colours as a strip of browns, for most places show no colours that lie on the points
def item():
    import zlib,struct
    h=Glb(str(Path(ASSETS)/'Heart of Diamond/Magic_Staff.glb'));p=h.j['meshes'][0]['primitives'][0];c_=h.get(p['attributes']['COLOR_0'])[:,:3].astype(float);srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,0,1)**(1/2.4)-.055);c_=srgb(c_);y=c_@[.3,.59,.11];lo,hi=np.percentile(y,[.5,99.5]);u=np.clip((y-lo)/(hi-lo),0,1);n=128;strip=np.array([[np.interp(k/(n-1),(np.arange(16)+.5)/16,[c_[np.clip((u*16).astype(int),0,15)==b,m].mean() if (np.clip((u*16).astype(int),0,15)==b).any() else 0 for b in range(16)]) for m in range(3)] for k in range(n)])
    px=(strip*255).round().astype('B');raw=b''.join(b'\0'+px.tobytes() for _ in range(4));ck=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d));png=b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',n,4,8,2,0,0,0))+ck(b'IDAT',zlib.compress(raw))+ck(b'IEND',b'')
    h.views.append(png);h.j['bufferViews'].append({'buffer':0,'byteLength':len(png)});h.j['images']=[{'bufferView':len(h.views)-1,'mimeType':'image/png'}];h.j['samplers']=[{'wrapS':33071,'wrapT':33071}];h.j['textures']=[{'source':0,'sampler':0}];h.j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    del p['attributes']['COLOR_0'];p['attributes']['TEXCOORD_0']=h.add(np.column_stack([u*(1-1/n)+.5/n,np.full(len(u),.5)]).astype('f'),'VEC2',34962)
    h.j['nodes']=[{'name':'Magic_Staff_Item','children':[1]},{'name':'Magic_Staff','mesh':0,'rotation':[0,0,-np.sin(.33),np.cos(.33)]}];o=Path(ASSETS)/'Heart of Diamond/Magic_Staff_Item.glb';h.save(str(o));print(o,o.stat().st_size//1000,'kB')
item()

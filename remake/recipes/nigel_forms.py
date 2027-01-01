"""NIGEL'S TRANSFORMATIONS, version 04: Northwind Bird, Fire Dragon, Thunder Beast (after the user's concept drawings; shapes of versions 02 / 03 by Codex, approved 2026-12-26).
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/nigel_forms.py [bird dragon beast]      -> game/near/nigel_study/forms04/<Name>.glb (rigged, no clips: those are made by nigel_forms_moves.py)
No Blender: the meshes are reckoned here and written straight into the GLB.  Lengths in units of the game, Z up in the sculpt (he looks along -Y, his left is +X), Y up in the GLB.
New against 02 / 03 (user 2027-01-01): hair, iris and narrow pupil are those of the PRESENT Nigel, taken from his model and fitted to each skull; the bird has open wings besides the folded ones (bones Arm / Fore / Hand, the folded ones
Wing / Pinions: one of the two sets is always scaled away); legs and arms alike on both sides and in a plain stance (they were foreshortened for the drawing), fingers of the dragon's wings on bones of their own, tail of the bird in five bones."""
from pathlib import Path
import math,sys,io,copy
from math import sin,cos,pi,sqrt
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline,PchipInterpolator
sys.path[:0]=[str(Path(__file__).resolve().parent.parent/'tools')]
from face_shapes import Glb,N
from game_figures import load_simplifier
out=Path(N)/'nigel_study/forms04'; out.mkdir(parents=True,exist_ok=True)
nigel=Glb(N+'nigel_study/charm01/Nigel.glb')
colors="""211826 49201a 754021 c47535 e4a242 fbe4b7 f7efde fffff7 222138
e08426 f6ab3f ffd67c b7571b 703417 9f5227 c5783a 502617 e7aa49
24527d 326fa3 58a6be 87ccdb c5e6e9 f2efe4 102e55 274066
872323 c43e28 e95e2b ff8841 ffaf51 f4cc84 fff1bc 641531 8c2321 381621 e64a19
1e2339 343956 434e6d 596689 897886 ced7dc eab766 f8ce55 ffe894 7e4c29
77411d dcb67e fbeac1 16202c 406064 7eddf4 3b2022 b65646 043b38 166653 29aa77
f1f0e2 f4deb1 f6c778 f5b455 eaa044
cd4624 e96029 f48932 f8af40 ffd167
485575 646683 968071 cb914d e9ab45 ffd468
495573 7786a0 abbbca e4e6df
808080 808080 ffffff
""".split()
HAIR,IRIS,GLINT=range(len(colors)-3,len(colors))      # the first two are runs from light to dark taken from his model
A=lambda x:np.asarray(x,float)
X,Y,Z=np.eye(3)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
def gl(v):return np.array(v)[...,[0,2,1]]*[1,1,-1]
def vec(v):return np.array(v)[...,[0,2,1]]*[1,-1,1]
def mix(a,b,x):return (1-x)*A(a)+x*A(b)
joints={}; anchors={}; parents={}
def bone(k,start,end,parent=None):
 assert k not in joints
 joints[k]=len(joints)
 anchors[k]=A(start),A(end)
 parents[k]=parent
 return k
def chain(names,points,parent):
 for k,u,v in zip(names,points,points[1:]):
  parent=bone(k,u,v,parent)
def weights(key):
 if isinstance(key,str):return [joints[key],0,0,0],[1.,0,0,0]
 a,b,f=key
 return [joints[a],joints[b],0,0],[1-f,f,0,0]
def along(keys,t):
 i=min(len(keys)-2,max(0,int(t)))
 return (keys[i],keys[i+1],min(1,max(0,t-i)))
def rig():
 mats={};nodes=[]
 for k,(a,c) in anchors.items():
  y=unit(gl(c-a)); x=unit(np.cross(y,[0,1,0] if abs(y[1])<.98 else [0,0,1]))
  T=np.eye(4);T[:3,:3]=np.column_stack([x,y,np.cross(x,y)]);T[:3,3]=gl(a)
  mats[k]=T
  local=np.linalg.inv(mats[parents[k]])@T if parents[k] else T
  n={'name':k,'translation':local[:3,3].tolist(),'rotation':Rotation.from_matrix(local[:3,:3]).as_quat().tolist()}
  children=[joints[v] for v,r in parents.items() if r==k]
  if children:n['children']=children
  nodes.append(n)
 cnt=len(nodes)
 nodes.extend([{'name':name,'mesh':0,'skin':0},{'name':name+'Rig','children':[cnt,0]}])
 g.j['scenes']=[{'nodes':[cnt+1]}];g.j['scene']=0;g.j['nodes']=nodes
 inv=np.array([np.linalg.inv(T).T.ravel() for T in mats.values()],'f')
 g.j['skins']=[{'joints':list(range(cnt)),'inverseBindMatrices':g.add(inv,'MAT4')}]

def start(who):
 global g,name,vtx,skin,faces,normals,uvs
 name=who
 joints.clear();parents.clear();anchors.clear()
 vtx=[];skin=[];faces=[];normals=[];uvs=[]
 g=Glb.__new__(Glb);g.views=[]
 g.j={'asset':{'version':'2.0','generator':'Project Friday / Forms'},'bufferViews':[],'accessors':[],'meshes':[{'name':name,'primitives':[]}],
 'materials':[{'name':'Satin gouache','doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.64}}],
 'images':[{'name':'Palette','mimeType':'image/png','bufferView':0}],'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9729,'wrapS':33071,'wrapT':33071}]}
 pal=np.array([list(bytes.fromhex(c)) for c in colors])
 pix=np.clip(pal[None,:,:]*np.linspace(1.225,.57,64)[:,None,None],0,255).astype('B')
 pix[:,HAIR]=run('hair');pix[:,IRIS]=run('iris')
 buf=io.BytesIO();Image.fromarray(pix).save(buf,'PNG')
 g.views.append(buf.getvalue());g.j['bufferViews'].append({'buffer':0,'byteLength':len(g.views[0])})
fn=load_simplifier()
def simplify(P,tri,norm,ratio,eps=.006):
 P=np.ascontiguousarray(P,'f');tri=tri.ravel().astype('I')
 attr=np.ascontiguousarray(norm,'f');protect=np.zeros(len(P),'B')
 w=np.array([.055]*3,'f');result=np.empty_like(tri)
 size=fn(result.ctypes.data,tri.ctypes.data,tri.size,P.ctypes.data,len(P),P.strides[0],attr.ctypes.data,attr.strides[0],w.ctypes.data,3,protect.ctypes.data,int(len(tri)*ratio),eps,17,None)
 return result[:size].reshape(-1,3)

def mesh(v,f,c,shade,key,normal=None):
 start=len(vtx)
 v=A(v);f=np.array(f,dtype=int)
 if normal is None:
  normal=np.zeros_like(v)
  i,j,k=v[f].transpose(1,0,2)
  n=np.cross(j-i,k-i)
  for col in f.T:np.add.at(normal,col,n)
  normal=unit(normal)
 assert np.min(np.linalg.norm(normal,axis=1))>.96,(start,c)
 vtx.extend(v); normals.extend(normal);faces.extend(f+start)
 if not isinstance(key,list):key=[key]*len(v)
 skin.extend(weights(k) for k in key)
 uvs.extend(np.column_stack([(np.zeros(len(v))+A(c)+.5)/len(colors),np.clip(.76-.65*A(shade),.04,.96)+np.zeros(len(v))]))
def path(rows,sub):
 arr=A(rows);ix=np.arange(len(arr))
 u=np.linspace(0,len(ix)-1,(len(ix)-1)*sub+1)
 return np.column_stack((CubicSpline(ix,arr[:,:3],bc_type='natural')(u),PchipInterpolator(ix,arr[:,3:])(u)))
def rails(ctrl,axis):
 mid=ctrl[:,:3]
 ds=unit(np.gradient(mid,axis=0))
 ra=[];rb=[];a=A(axis)
 for d in ds:
  if abs(a@d)>.996:a=np.eye(3)[np.argmin(abs(d))]
  a=unit(a-(a@d)*d);ra.append(a);rb.append(np.cross(a,d))
 return mid,ds,np.array(ra),np.array(rb)
def tube(rows,c,k,n=10,sub=2,axis=X,shade=.55,full=False):
 ctrl=path(rows,sub)
 m,d,a,h=rails(ctrl,axis)
 v=[];f=[];sh=[];ks=[]
 for i,(_,_,_,rx,*rest) in enumerate(ctrl):
  ry=rest[0] if rest else rx
  for j in range(n):
   u=2*pi*j/n
   dd=a[i]*cos(u)*rx+h[i]*sin(u)*ry
   v.append(m[i]+dd)
   sh.append((shade(i/(len(m)-1)) if callable(shade) else shade)+.13*sin(u))
   ks.append(k(i/sub) if callable(k) else k)
   if i:
    l=i*n+j;r=i*n+(j+1)%n
    f.extend([(l-n,l,r),(r,r-n,l-n)])
 for i in range(1,n-1):
  l=(len(m)-1)*n
  f.extend([(0,i,i+1),(l,l+i+1,l+i)])
 mesh(v,f,[c(i//n/(len(m)-1),2*pi*(i%n)/n) for i in range(len(v))] if callable(c) else c,sh,ks)
 if full:return m,d,a,h,ctrl[:,3:]

def oval(o,r,c,k,n=12,h=8,basis=None):
 B=np.eye(3) if basis is None else basis
 v=[-Z];f=[]
 for j in range(1,h):
  t=pi*j/h
  for i in range(n):
   u=i*2*pi/n
   v.append(A((sin(t)*cos(u),sin(t)*sin(u),-cos(t))))
   a=1+(j-1)*n+i;b=1+(j-1)*n+(i+1)%n
   if j>1:f.extend([(a-n,b-n,b),(a-n,b,a)])
   else:f.append((0,b,a))
   if j==h-1:f.append((a,b,1+n*(h-1)))
 v.append(Z);v=A(v);ns=unit(v/r)@B.T
 mesh(A(o)+(v*r)@B.T,f,c,.51+.23*ns[:,2],k,ns)
def lock(q,r,c,k,axis=X,flat=.64,n=7):
 q=A(q)
 if len(q)==3:q=np.vstack([q[0],mix(q[0],q[1],.54),q[1],mix(q[1],q[2],.54),q[2]])
 sizes={4:[.29,1,.71,.023],5:[.34,1,.92,.57,.018],6:[.28,.86,1,.83,.49,.023]}[len(q)]
 tube([(*p,r*w,r*w*flat) for p,w in zip(q,sizes)],c,k,n,1,axis,lambda t:.38+.36*t)
def talon(a,b,c,r,col,k,n=7):
 tube([(*A(a),r*.76),(*mix(a,b,.55),r),(*A(b),r*.74),(*mix(b,c,.55),r*.41),(*A(c),r*.025)],col,k,n,1,X,lambda t:.27+.65*t)
def leg(rows,keys,c,n=11,sub=2):
 tube(rows,c,lambda t:along(keys,t*(len(keys)-1)/(len(rows)-1)),n,sub)
def save():
 rig()
 P=gl(vtx).astype('f'); ns=gl(normals).astype('f')
 js,ws=zip(*skin)
 I=np.asarray(faces,'I')
 tri=P[I]
 size=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
 I=I[size>1e-8]
 _,sel=np.unique(np.sort(I,axis=1),axis=0,return_index=True)
 I=I[np.sort(sel)]
 ix,rem=np.unique(I,return_inverse=True)
 floor=P[ix,1].min()
 assert floor>-.25 and floor<.24,(name,floor)
 P[:,1]-=floor
 for node in g.j['nodes']:
  if node['name']=='Root':node['translation'][1]-=float(floor)
 s=g.j['skins'][0]; inv=g.get(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 inv[:,:,3]+=inv[:,:,1]*floor
 s['inverseBindMatrices']=g.add(inv.transpose(0,2,1).reshape(-1,16).copy(),'MAT4')
 b={}
 for key,a,ty in [('POSITION',P,'VEC3'),('NORMAL',ns,'VEC3'),('TEXCOORD_0',np.array(uvs,'f'),'VEC2'),('WEIGHTS_0',np.array(ws,'f'),'VEC4'),('JOINTS_0',np.array(js,'B'),'VEC4')]:
  assert np.isfinite(a).all() and len(a)==len(P)
  b[key]=g.add(a[ix],ty,34962,key=='POSITION')
 assert len(ix)<65536
 g.j['meshes'][0]['primitives']=[{'material':0,'attributes':b,'indices':g.add(rem.astype('H').reshape(-1,1),'SCALAR',34963)}]
 print(name,len(ix),'vertices',len(I),'triangles',len(joints),'joints, bounds',P[ix].min(0),P[ix].max(0),flush=True)
 g.save(out/(name+'.glb'))
def original(origin,scale,rot=0):
 # Bring over the player's backpack including straps and brass tabs.
 B=Rotation.from_euler('x',rot).as_matrix()
 center=A((-.3,2.88,17.92))
 for m in nigel.j['meshes']:
  for p in m['primitives']:
   ma=nigel.j['materials'][p['material']]['name']
   b=p['attributes']
   if ma not in ('Deep suede','Soft leather','Russet hide','Pack pocket','cord','brass','Waxed thread','Friday tail','Friday spade'):continue
   K=nigel.get(b['JOINTS_0'])[:,0]
   I=nigel.get(p['indices']).reshape(-1,3)
   mask=np.isin(K,range(5,17))
   I=I[mask[I].all(1)]
   if len(I)==0:continue
   ids,T=np.unique(I,return_inverse=True)
   P=vec(nigel.get(b['POSITION'])[ids])
   normal=vec(nigel.get(b['NORMAL'])[ids])
   P=(P-center)*scale
   col={'Deep suede':16,'Soft leather':15,'Russet hide':14,'Pack pocket':14,'cord':13,'brass':17,'Waxed thread':17,'Friday tail':8,'Friday spade':0}[ma]
   T=simplify(P,T,normal,.35,.018)
   ii,t=np.unique(T,return_inverse=True)
   if len(ii)==0:continue
   n=unit(normal[ii]/scale)@B.T
   mesh(origin+P[ii]@B.T,t.reshape(-1,3),col,.48+.14*n[:,2],'Pack',n)
HAIR_COLS=(60,61,65,66,71,72)                # crests in these colours were the hair of the old Nigel
def crest(points,width,c,axis=X,flat=.52,steps=2):
 if c in HAIR_COLS:return
 # Continuous blade, thick at the root and sharp at the tip.
 w={3:[.6,1,.012],4:[.61,1,.69,.012],5:[.62,1,.93,.57,.012],6:[.64,1,.98,.79,.44,.012]}[len(points)]
 tube([(*p,width*u,width*u*flat) for p,u in zip(points,w)],c,'Head',8,steps,axis,lambda t:.43+.25*t)
def bends(t,*at,w=.62):
 # Which bone a ring belongs to: each joint turns within a short stretch round its own ring, the bones between stay stiff.
 return sum(min(1,max(0,(t-c)/(2*w)+.5)) for c in at)

# ---- hair, iris and pupil of the present Nigel --------------------------------------------------------------------------
SKULL_C,SKULL_R=A((-.15,-.9,24.75)),A((3.3,3.3,4.15))      # his own skull in his model (sculpt axes)
TONES={'hair':('hair','ochre','honey','wheat'),'iris':('iris',)}
def srgb(c):
 c=np.clip(c,0,1);return np.where(c<.0031308,12.92*c,1.055*c**(1/2.4)-.055)
def parts(names):
 for m in nigel.j['meshes']:
  for p in m['primitives']:
   if 'material' not in p:continue
   ma=nigel.j['materials'][p['material']];n=ma['name'].split('.')[0]
   if n not in names:continue
   a=p['attributes'];fac=A(ma.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1]))[:3]
   col=srgb(nigel.get(a['COLOR_0'])[:,:3].astype(float)*fac)
   yield n,vec(nigel.get(a['POSITION'])),vec(nigel.get(a['NORMAL'])),col,nigel.get(p['indices']).reshape(-1,3),nigel.get(a['JOINTS_0']),nigel.get(a['WEIGHTS_0'])
light=lambda c:c@[.3,.59,.11]
RANGE={};RUNS={}
def run(what):
 # 64 steps from his lightest to his darkest tone of this material
 if what not in RUNS:
  c=np.concatenate([q[3] for q in parts(TONES[what])]);l=light(c);lo,hi=np.quantile(l,[.003,.997]);RANGE[what]=lo,hi
  at=np.linspace(hi,lo,64);w=(hi-lo)/40
  RUNS[what]=np.array([(c*np.exp(-((l-k)/w)**2)[:,None]).sum(0)/np.exp(-((l-k)/w)**2).sum() for k in at])
 return np.clip(RUNS[what]*255,0,255).astype('B')
def tone(what,c):
 run(what);lo,hi=RANGE[what];v=np.clip((hi-light(c))/(hi-lo),.02,.98);return (.76-v)/.65      # mesh() turns the shade back into v
def hair(o,r,grow,shift,lean=0,keep=.5):
 o=A(o);r=A(r);k=r/SKULL_R*A(grow);B=Rotation.from_euler('x',lean).as_matrix()
 names=[nigel.j['nodes'][b]['name'] for b in nigel.j['skins'][0]['joints']]
 bone('Fringe',o+A((0,-.35*r[1],.95*r[2])),o+A((0,-1.05*r[1],.35*r[2])),'Head')
 bone('Nape',o+A((0,.85*r[1],.45*r[2])),o+A((0,1.0*r[1],-.7*r[2])),'Head')
 for n,P,ns,col,I,J,W in parts(TONES['hair']):
  T=simplify(P,I,ns,keep,.02);ii,t=np.unique(T,return_inverse=True)
  q=o+A(shift)+((P[ii]-SKULL_C)*k)@B.T;nn=unit(ns[ii]/k)@B.T
  first=len(vtx);mesh(q,t.reshape(-1,3),HAIR,tone('hair',col[ii]),'Head',nn)
  for i,a in enumerate(ii):
   w={}
   for b,x in zip(J[a],W[a]):
    b=names[b];b=b if b in ('Fringe','Nape') else 'Head';w[b]=w.get(b,0)+float(x)
   ks=list(w)[:4];tot=sum(w[x] for x in ks);skin[first+i]=([joints[x] for x in ks]+[0]*(4-len(ks)),[w[x]/tot for x in ks]+[0.]*(4-len(ks)))
def eyes(o,r,angle,spread,slope,depth,lid,focus):
 # The eye of the concept drawing (shape, brow) with the iris and the narrow pupil of the present Nigel (user 2027-01-01: 'Iris und Pupille mein ich'; his brown brows and lid line looked odd here).  t runs along the eye from the nose outwards.
 o=A(o);a,b,h=r;arc=spread*(a+b)/2
 from face_shapes import islands
 def skin_at(s,t,u,d):
  ang=angle+spread*t;z=.016+slope*t+u;R=sqrt(1-z*z)
  return o+A((s*(a*R+d)*sin(ang),-(b*R+d)*cos(ang),h*z))
 wide=lambda t,ht:ht*(.025+.975*sin(pi*min(1,max(0,t)))**.81)*.5
 for s in (-1,1):
  def inset(left,right,ht,d,col,mid=0):
   v=[];f=[]
   for i,t in enumerate(np.linspace(left,right,17)):
    w=wide(i/16,ht)
    for j in range(5):
     v.append(skin_at(s,t,mid+w*(j-2),d*a));m=len(v)-1
     if i and j:f.extend([(m-6,m-1,m),(m,m-5,m-6)])
   mesh(v,f if s>0 else np.array(f)[:,::-1],col,.76,'Head')
  inset(-1.07,1.14,depth,.016,0);inset(-.85,.88,depth*.74,.028,7,-.014)
  brow=[]
  for t,m in [(-1.21,.04),(-.98,.49),(-.62,.76),(-.14,1),(.54,.91),(.98,.59),(1.2,.018)]:brow.append((*skin_at(s,t,depth*1.52*m+.019,.022*a),.112*m*h,.142*m*a))
  tube(brow,lid,'Head',8,2,Z)
 for n,P,ns,col,I,J,W in parts(('iris','black','glint')):
  for q in islands(P,I.ravel()):
   lo,hi=P[q].min(0),P[q].max(0)
   if lo[0]<0 or lo[2]<23.5 or hi[2]>26 or hi[1]>-3 or len(q)<30:continue
   no=np.full(len(P),-1);no[q]=np.arange(len(q));f=no[I];f=f[(f>=0).all(1)]
   x=(P[q][:,0]-1.03)/.8;z=(P[q][:,2]-24.33)/.8*arc/h*(1. if n=='iris' else .92);x=x*(1.18 if n=='iris' else 1.0);d={'iris':.040,'black':.052,'glint':.064}[n]*a
   for s in (-1,1):
    v=[]
    for X_,z_ in zip(x,z):
     t=focus+X_;most=wide((t+.85)/1.73,depth*.74)*2*(.97 if n=='iris' else .93);v.append(skin_at(s,t,-.014+np.clip(z_,-most,most),d))
    v=A(v);nn=unit((v-o)/A(r)**2);g=f
    i,j,k=v[g].transpose(1,0,2);flip=(np.cross(j-i,k-i)*nn[g[:,0]]).sum()<0
    shade=tone('iris',col[q]) if n=='iris' else .6
    mesh(v,g[:,::-1] if flip else g,{'iris':IRIS,'black':0,'glint':GLINT}[n],shade,'Head',nn)
# angle of the eye from the middle of the face, half its width (both radians), how steep it stands, height, colour of the brow, where he looks;  size of the hair against the skull, where to shift it, lean
BIRD_EYES,BIRD_HAIR=(.90,.408,.128,.155,58,-.20),((1.08,1.10,1.02),(0,.05,.55),-.03)
DRAGON_EYES,DRAGON_HAIR=(.697,.433,.148,.165,64,-.16),((1.1,1.1,.97),(0,.1,.4),-.04)
BEAST_EYES,BEAST_HAIR=(.701,.385,.121,.14,69,-.18),((1.02,1.05,.96),(0,.1,.45),-.04)

# ---- the open wing of the bird ------------------------------------------------------------------------------------------
TAIL5=['Tail%d'%i for i in range(5)]
PLUME=[(0,3.4,13.65),(0,5.84,8.78),(-2.87,6.11,6.42),(-9.72,5.57,6.51),(-18.16,4.41,7.46),(-23.91,-1.84,3.22)]
WING=[A((4.1,-1.6,23.6)),A((11.4,.9,24.5)),A((19.2,-2.2,25.2)),A((25.4,-.4,25.1))]      # shoulder, elbow, wrist, end of the hand
def open_wing(s,suf):
 pts=[p*A((s,1,1)) for p in WING];ks=['Arm'+suf,'Fore'+suf,'Hand'+suf]
 chain(ks,pts,'Chest')
 bone('Vanes'+suf,mix(pts[1],pts[2],.5)+Y*3,mix(pts[1],pts[2],.5)+Y*11,ks[1])
 bone('Quills'+suf,mix(pts[2],pts[3],.5)+A((s*1.5,3,0)),mix(pts[2],pts[3],.5)+A((s*8,10,0)),ks[2])
 spot=lambda u:mix(pts[min(2,int(u))],pts[min(2,int(u))+1],u-min(2,int(u)))      # 0 shoulder .. 3 end of the hand
 arm=lambda u:bends(u,1,2,w=.3)
 tube([(*(spot(0)-X*s*1.6-Z*.5),1.3,1.5),(*(spot(.35)+Y*.7),2.35,1.45),(*(spot(.95)+Y*.5),1.95,1.1),(*(spot(1.5)+Y*.3),1.6,.9),(*(spot(2)+Y*.2),1.35,.8),(*(spot(2.5)+Y*.2),.95,.55),(*spot(3.03),.3,.2)],lambda t,u:np.interp(t,[0,.4,1],[22,21.6,20.6]),lambda t:along(ks,arm(np.interp(t,range(7),[0,.35,.95,1.5,2,2.5,3]))),12,3,Y,.6)
 def feather(u,deg,length,width,lift,tones,flex,order,side=1):
  root=spot(u);a=math.radians(deg);d=A((s*sin(a),cos(a),0));across=A((s*cos(a),-sin(a),0))
  tilt=.14*side;ax=unit(across+Z*tilt)
  rows=[]
  for r,w in ((0,.42),(.18,.82),(.42,1),(.66,.98),(.84,.78),(.95,.45),(1,.04)):
   sweep=-across*(.05*length*r*r)                                  # the vanes bow a little towards the body
   z=lift*(1-.55*r)-.035*length*r+.05*length*r**3+.012*order
   rows.append((*(root+d*(length*r)+sweep+Z*z),width*w,(.20 if r<.9 else .09)*(.6+.4*(1-r))))
  lead={'Q':('Quills'+suf),'V':('Vanes'+suf)}.get(flex)
  def key(t):
   r=min(1,t/6);r=np.interp(t,range(7),[0,.18,.42,.66,.84,.95,1])
   k=arm(u);i=min(1,int(k))
   if not lead:return (ks[i],ks[i+1],k-i)
   own=ks[2] if flex=='Q' else ks[1]
   x=np.clip((r-.25)/.7,0,1);x=.85*x*x*(3-2*x)
   if flex=='V' and u<1:return (ks[i],ks[i+1],k-i)
   return (own,lead,x)
  tube(rows,lambda t,v:np.interp(t,[0,.45,.8,1],tones),key,8,1,ax,lambda t:.62-.16*t)
 for i in range(5):feather(.22+.19*i,-5+2.2*i,8.6+.55*i,1.35,-.1,(21.3,20.6,19.8,19.2),'',i)
 for i in range(8):feather(1.04+.122*i,5+2*i,10.9+.18*i,1.42,-.05,(21,20,19,18.3),'V',i)
 for i in range(9):feather(2.02+.122*i,24+6.6*i,[12.2,12.8,13.4,13.9,14.2,14.1,13.5,12.4,10.8][i],[1.45,1.45,1.42,1.38,1.32,1.24,1.16,1.06,.95][i],-.05,(20.6,19.5,18.5,18),'Q',i)
 for up in (1,-1):
  for i in range(7):feather(.3+.34*i,-3+3.4*i+(4 if i>5 else 0),[5.4,6.4,7,7.1,6.9,6.6,6.2][i],1.9,up*.62,(22,21.6,21,20.6) if up>0 else (23,22.6,22,21.6),'',i,up)
  for i in range(8):feather(.18+.33*i,-2+3*i,[3.3,3.7,3.9,3.9,3.8,3.6,3.3,2.9][i],1.75,up*1.0,(22.2,22,21.9,21.6) if up>0 else (23,23,22.6,22.2),'',i,up)
def skull(o,r,ramp,angle,spread,slope,depth,lid,focus,tilt,seam=False):
 # The crest grows out of the same rings as the face. The nape blends into the neck.
 o=A(o);a,b,h=r
 start=len(vtx)
 oval(o,r,ramp[0],'Head',32,20)
 for i in range(start,len(vtx)):
  x,y,z=(vtx[i]-o)/r
  t=np.clip((z-tilt+.24*(y+1)+.09*abs(x))/.38,0,1)
  if seam and z<0:
   fade=np.clip(-z*5.4,0,1)
   level=vtx[i][2]
   mid=np.interp(level,[24.41,25.58,26.53,27.68],[-2.61,-3.26,-3.73,-4.21])
   dx,dy=unit(A([a*x,b*y+o[1]-mid]))
   slope=np.interp(level,[24.41,25.58,26.53,27.68],[-.22,-.1,.16,.29])
   normals[i]=unit(mix(normals[i],unit(A((dx,dy,.426+(.426-slope)*dy))),fade))
   uvs[i][1]=mix(uvs[i][1],.416+.059*dy,fade)
  uvs[i][0]=(ramp[0]+round(t*(ramp[1]-ramp[0]))+.5)/len(colors)
 eyes(o,r,angle,spread,slope,depth,lid,focus)
def pack(at,sc,angle,parent):
 bone('Pack',at,A(at)+Z*3,parent)
 original(A(at),sc,angle)

def bird():
 start('NorthwindBird')
 bone('Root',(0,1,11),(0,0,18))
 bone('Chest',(0,0,18),(0,-2.5,24),'Root')
 bone('Head',(0,-3.3,25.9),(0,-7.2,28),'Chest')
 bone('Beak',(0,-6,26),(0,-10,25),'Head')
 chain(TAIL5,PLUME,'Root')
 # The throat, ruff and breast share a continuous contour. Short, uneven points at the undercut.
 contour=[
  # height, y, radius x, radius y, edge influence
  (7.36,3,1.3,1.1,0),(8.64,2.52,3.38,3.13,0),(10,2.1,4.27,4.26,0),
  (13.4,1.55,5.55,5.32,0),(16,.78,6.21,6.09,0),(17.4,.51,6.4,6.37,0),
  (18.71,.19,6.47,6.55,.19),(19.39,.039,6.52,6.59,.74),
  (19.57,-.15,6.56,6.67,1),(20.12,-.33,6.58,6.71,.62),
  (20.87,-.57,6.43,6.67,.08),(22.19,-1.13,5.96,6.16,0),
  (23.34,-1.92,5.32,5.39,0),(24.41,-2.61,4.72,4.95,0),
  (25.58,-3.26,4.21,4.55,0),(26.53,-3.73,3.71,4.04,0),
  (27.68,-4.21,3.33,3.24,0),(28.79,-4.38,2.61,2.91,0)]
 v=[];f=[];c=[];ks=[];sh=[]
 n=48
 for i,(z,y,rx,ry,fringe) in enumerate(contour):
  for j in range(n):
   u=2*pi*j/n
   ff=max(0,cos(u));tip=(.16+.71*(j%2)*(.82+.21*sin(j*2.41))+.105*sin(j*1.1))*ff**.63
   a=u+fringe*(.038+.067*tip)*sin(2*u)
   bow=1.36*ff**4*max(0,1-abs(z-19.57)/3.76)
   v.append(((rx+.082*fringe*tip)*sin(a),y-(ry+.13*fringe*tip)*cos(a),z+bow-fringe*(1.34*tip+.24*ff)))
   sh.append(.53+.09*ff-.048*fringe+.08*tip*fringe)
   c.append(23 if cos(a)>.05 else 22 if cos(a)>-.55 else 21)
   ks.append(along(['Root','Chest','Head'],np.interp(z,[13.4,21.7,27.7],[0,1,2])))
   if i:
    l=i*n+j;r=i*n+(j+1)%n
    f.extend([(l-n,r,l),(r,l-n,r-n)])
 for j in range(1,n-1):
  l=(len(contour)-1)*n
  f.extend([(0,j+1,j),(l,l+j,l+j+1)])
 mesh(v,f,c,sh,ks)
 skull((0,-4.59,27.56),(3.48,4.14,4.03),(58,61),*BIRD_EYES,.62,True)
 hair((0,-4.59,27.56),(3.48,4.14,4.03),*BIRD_HAIR)
 # Forehead curls, recessed into the crest.
 crest([(-1.1,-6.59,30.43),(-1.39,-8.01,30.02),(-1.42,-9.31,29.12),(-1.19,-9.52,28.02),(-.43,-9.33,26.98)],1.16,61,X,.64)
 crest([(.24,-7.35,30.14),(.19,-8.51,29.79),(.47,-9.1,29.08),(.82,-9.13,28.27),(1.61,-8.89,27.48)],1.1,61,X,.68)
 crest([(-.61,-6.31,31.38),(-.69,-4.17,31.56),(-.53,-2.54,31.83),(-.61,-1.38,32.91)],1.55,61,X,.325)
 crest([(.16,-5.48,31.27),(.51,-3.32,31.52),(.93,-1.53,31.7),(1.02,.15,32.08),(1.06,1.61,32.27)],1.63,61,X,.361)
 # Overlapping nape vanes follow the curve of the skull.
 for x,dx,ey,ez in [(-.39,-.66,2.45,25.63),(.69,1.34,2.39,25.44),(-1.59,-2.45,2.1,25.52)]:
  crest([(x,-3.39,31.12),(x,-1.37,30.57),(.54*(x+dx),.42,29.62),(.93*dx,1.72,28.17),(dx,ey,ez)],1.38,61,X,.53)
 # Sharply hooked bill with a clean cutting edge.
 tube([(0,-7.03,26.75,1.52,1.08),(0,-8.62,26.53,1.42,.95),(0,-10.33,26.12,.97,.72),(0,-11.73,25.39,.68,.56),(0,-12.63,24.27,.28,.36),(0,-12.82,23.43,.017,.021)],4,'Head',14,3)
 tube([(0,-6.72,25.39,1.27,.63),(0,-8.44,25.49,1.39,.42),(0,-10.08,25.24,.91,.35),(0,-12.01,24.83,.045,.04)],3,'Beak',10,2)
 for s,suf in [(-1,'.R'),(1,'.L')]:
  def q(x,y,z):return A((s*x,y,z))
  tube([(*q(1.34,-7.11,26.23),.019),(*q(1.36,-8.48,25.94),.082),(*q(.89,-10.12,25.56),.067),(*q(.42,-11.66,24.98),.016)],1,'Head',6,2)
  oval(q(1.26,-9.21,26.72),(.112,.37,.11),1,'Head',8,5,Rotation.from_euler('x',.31).as_matrix())
  # Fine sickle-shaped cheek locks, with the outer quills swept back toward the nape.
  crest([q(1.47,-5.89,30.47),q(2.86,-5.71,29.92),q(3.52,-5.39,28.58),q(3.91,-5.06,26.83),q(4.36,-4.35,25.21),q(4.95,-3.19,23.04)],.933,60,Y,.412,3)
  crest([q(1.53,-5.67,30.65),q(2.92,-4.52,30.29),q(3.49,-3.39,29.11),q(3.64,-1.67,27.69),q(4.24,-.91,25.81)],1.24,61,Z,.394)
  crest([q(1.39,-4.78,30.91),q(2.68,-3.21,30.54),q(3.25,-1.32,29.34),q(3.43,.23,28.04),q(3.57,1.64,26.24)],1.24,61,Z,.57)
  crest([q(.71,-4.69,30.91),q(1.49,-2.61,30.83),q(1.93,-1.11,30.58),q(2.51,.56,30.13),q(3.13,1.77,30.26)],.95,61,Z,.73)
  tube([(s*2.4,5.41,24.53,.34,.15),(s*3.45,2.53,24.93,.41,.19),(s*3.78,-1.43,24.08,.46,.21),(s*4.59,-4.23,21.03,.403,.19),(s*5.32,-3.04,18.75,.28,.14)],14,'Chest',8,3,X)
  # Closed wing. Cross sections follow the folded arm from the mantle to the outermost primary.
  a=q(4.53,-3.08,24.52);el=q(7.08,.22,19.05);wr=q(6.1,9.28,9.67)
  keys=['Wing'+suf,'Pinions'+suf]
  chain(keys,[a,el,wr],'Chest')
  sections=A([
   # length, centre x,y,z, half breadth along y,z, thickness
   [0,4.59,-4.04,25.21,.21,.18,.18],
   [.046,5.57,-3.54,24.39,1.97,1.41,1.39],
   [.13,6.43,-2.46,22.64,3.54,2.51,2.11],
   [.26,6.95,-.63,20.23,4.47,3.39,2.57],
   [.38,7.23,1.39,17.41,4.57,3.62,2.42],
   [.48,7.23,3.68,15.25,4.32,3.34,2.16],
   [.62,7.14,6.63,12.41,3.73,2.87,1.62],
   [.76,6.77,9.78,9.83,2.96,2.14,1.17],
   [.91,6.22,12.71,7.16,1.8,1.16,.52],
   [1,5.87,15.53,5.57,.93,.65,.16]])
  section=PchipInterpolator(sections[:,0],sections[:,1:])
  def shape(t,u,side,offset=0):
   x,y,z,dy,dz,h=section(t)
   return q(x+side*sqrt(max(0,1-u*u))*(h+offset),y+dy*u,z+dz*u)
  def surface(n,rows,fn):
   v=[];f=[];c=[];ks=[];sh=[]
   for i,t in enumerate(rows):
    for j in range(n):
     p,tone,light,w=fn(j,t)
     v.append(p);c.append(tone);sh.append(light);ks.append(along(keys,w))
     if i:
      l=i*n+j;r=i*n+(j+1)%n
      f.extend([(l-n,l,r),(r,r-n,l-n)])
   for j in range(1,n-1):
    l=(len(rows)-1)*n
    f.extend([(0,j,j+1),(l,l+j+1,l+j)])
   mesh(v,f if s>0 else np.array(f)[:,::-1],c,sh,ks)
  # Smooth mantle and the flatter inner fan.
  def mantle(j,t):
   a=2*pi*j/24;u=sin(a)
   taper=np.interp(t,[.53,.65,.76,.83,.905],[1,.97,.883,.66,.05])
   p=shape(t,u*taper,1 if cos(a)>0 else -1)
   p[0]=s*section(t)[0]+s*section(t)[5]*cos(a)*taper
   tone=np.interp(t,[0,.15,.37,.53,.73],[22,21.64,20.94,20,18.75])
   return p,tone,.62-.25*t+.11*u,np.clip((t-.35)*3.2,0,1)
  surface(24,[0,.021,.046,.078,.115,.15,.19,.24,.29,.34,.39,.43,.48,.54,.6,.66,.72,.76,.8,.83,.87,.905],mantle)
  # Asymmetric vanes, with thin edges, a shallow arc across each shaft and staggered tips.
  for row in (0,1):
   widths=([-1,-.69,-.38,-.068,.217,.493,.736,1] if not row else [-.98,-.53,-.11,.29,.68,.984])
   tips=([.784,.86,.929,.975,1,.947,.84] if not row else [.574,.643,.697,.664,.59])
   for i,end in enumerate(tips):
    lo,hi=widths[i:i+2]
    base=(.388 if not row else .206)+.032*sin(i*1.83)
    def vane(j,r):
     a=2*pi*j/8
     w=sin(a);arc=cos(a)
     t=base+(end-base)*r
     width=np.interp(r,[0,.27,.55,.73,.87,.954,1],[.6,1.28,1.31,1.116,.874,.514,.035])
     if row:width*=np.interp(r,[.54,.87,.954,1],[1,.81,.72,.69])
     center=(hi+lo)/2+.042*sin(r*pi)+(.062 if not row else .173)*(1-.67*max(0,hi+lo-.82))*r**3
     u=center+w*(hi-lo)*.5*width
     if abs(u)>.91:u=np.sign(u)*(.91+.089*np.tanh((abs(u)-.91)/.089))
     off=np.interp(r,[0,.24,.46,.74,.92,1],[-.36,-.073,-.03,-.014,-.017,0] if not row else [-.34,-.213,-.11,.171,.374,.378])
     depth=(.206 if not row else .178)*width
     p=shape(t,u,0)
     h=section(t)[5]*sqrt(1-u*u)
     if row:p[0]+=s*(h+off+arc*depth)
     else:
      p[0]+=s*((h+off)*min(1,(1-r)*3.3)*(.787+.213*arc)+depth*arc+.086*w*width)
     col=np.interp(t,[.17,.35,.53,.66,.79,.92,1],[21.5,21,20.46,19.72,19.34,18.6,18])
     mixin=np.clip((r-.45)*3.2,0,1)
     col=mix(np.interp(t,[0,.15,.37,.53,.73],[22,21.64,20.94,20,18.75]),col+(.4 if row else 0),mixin)
     value=.57+.084*arc-.088*w+.063*sin(2*i)-.146*r if not row else .57+.074*arc-.066*w
     return p,col,mix(.62-.25*t+.11*u,value,mixin),np.clip((t-.35)*3.2,0,1)
    first=len(vtx)
    spans=[0,.23,.41,.55,.68,.78,.87,.938,1]
    surface(8,spans,vane)
    # Match the surface normals where individual vanes emerge.
    for j in range(first,len(vtx)):
     r=spans[(j-first)//8]
     a=2*pi*(j-first)/8
     if r>.68 or cos(a)<-.01:continue
     t=base+(end-base)*r
     u=(vtx[j][1]-section(t)[1])/section(t)[3]
     u=max(-.99,min(.99,u))
     du=shape(t,u+.001,1)-shape(t,u-.001,1)
     dt=shape(t+.001,u,1)-shape(t-.001,u,1)
     ns=s*unit(np.cross(dt,du))
     normals[j]=unit(mix(ns,normals[j],np.clip((r-.43)*3.35,0,1)))
  for j in range(4):
   x=1.55+j*.77
   lock([(s*x,1.68-j*.43,13.1),(s*x,1.81-j*.32,9.79+j*.45),(s*(x+.48),2.79-j*.36,7.47+j*.33)],1.36,22 if j>1 else 23,'Root')
  foot=A((s*3.57,-1.37+.69*s,1.34));a=A((s*2.86,1.47,11.44));h=A((s*3.38,.67,6.55))
  keys=['Thigh'+suf,'Shin'+suf,'Foot'+suf]
  chain(keys,[a,h,foot,foot-Y*4],'Root')
  oval((s*3.03,1.08,9.55),(2.07,2.69,2.61),22,keys[0])
  for j in range(4):
   u=j*.93
   lock([q(3.19+1.21*sin(u),1-1.8*cos(u),11.94),q(3.21+1.8*sin(u),1.2-2.67*cos(u),9.38),q(3.62+1.34*sin(u),1.88-1.93*cos(u),6.31+.46*cos(4*u))],1.22,22,keys[0],Y if j in (1,2) else X)
  tube([(*h,.69),(*mix(h,foot,.5),.64),(*foot,.82)],4,keys[1],10,2)
  for i in range(4):
   u=.18+.147*i
   tube([(*mix(h,foot,u),.719),(*mix(h,foot,u+.042),.742),(*mix(h,foot,u+.065),.726)],3,keys[1],9,1)
  for j in [-1,0,1,2]:
   reach=A((j*2.14,-4.74+.74*abs(j),-.67) if j!=2 else (-s*.9,2.44,-.64))
   p=foot+reach;direction=unit(reach*[1,1,0])
   tube([(*foot,.714),(*mix(foot,p,.46),.486),(*(mix(foot,p,.8)+Z*.14),.492),(*p,.365)],4,keys[2],8,2)
   talon(p-.23*direction,p+direction*.52+Z*.059,p+direction*1.35-Z*p[2]+Z*.046,.373,50,keys[2])
 for i in range(5):
  k=i-2
  q=[(k*1.14,3.4,13.65),(k*.93,5.84,8.78),(-2.87+k*.44,6.11+k*.69,6.42),(-9.72+k*.23,5.57+k*1.1,6.51+k*.28),(-18.16+k*.13,4.41+k*1.6,7.46+k*.59),(-23.91+abs(k)*1.29,-1.84+k*1.62,3.22+k*1.08)]
  tube([(*p,r,r*.29) for p,r in zip(q,(.54,1.38,1.27,1.24,1.01,.035))],[18,20,22,20,18][i],lambda t:along(TAIL5,t-.5),8,3,X)
 for s,suf in [(-1,'.R'),(1,'.L')]:open_wing(s,suf)
 pack((0,5.69,22.85),[1.13,1.15,1.12],.21,'Chest')
 save()


def dragon():
 start('FireDragon')
 bone('Root',(0,1.3,11),(0,1.2,17.4))
 bone('Chest',(0,1.2,17.4),(0,-.8,24.3),'Root')
 bone('Neck',(0,-.8,24.3),(0,-2.62,28.7),'Chest')
 bone('Head',(0,-2.62,28.7),(0,-6,30),'Neck')
 bone('Jaw',(0,-4,28),(0,-7.77,27.17),'Head')
 def flank(t,u):
  return 31 if sin(u)>.66 else 30 if sin(u)>.51 else 28 if sin(u)>-.4 else 27
 body=[(0,2.4,8.48,1.09,1.4),(0,2.17,10.36,3.92,3.39),(0,1.52,13.4,4.51,3.93),(0,.44,16.75,4.19,3.73),(0,-.05,19.7,3.22,2.87),(0,-.66,22.53,3.51,2.71),(0,-1.28,24.72,2.61,2.01),(0,-1.75,27.67,1.65,1.82),(0,-2.67,29.9,1.82,1.78),(0,-2.73,31,1.15,1.55)]
 keys=['Root','Chest','Neck','Head']
 tube(body,flank,lambda t:along(keys,np.interp(t,[2,4.8,6.7,8.5],[0,1,2,3])),24,3)
 skull((0,-3.39,30.88),(2.68,2.73,3.78),(63,66),*DRAGON_EYES,.5)
 hair((0,-3.39,30.88),(2.68,2.73,3.78),*DRAGON_HAIR)
 # Tapered downward muzzle and small chin.
 tube([(0,-4.58,29.94,1.98,1.34),(0,-5.71,29.68,1.63,1.19),(0,-6.69,29.4,1.31,1.05),(0,-7.12,28.96,1.21,.81),(0,-7.25,28.48,.91,.26)],29,'Head',14,2)
 tube([(0,-4.4,28.71,1.76,.58),(0,-5.94,28.62,1.53,.29),(0,-6.78,28.31,1.28,.21),(0,-7.36,28.19,.74,.08)],35,'Jaw',12,2)
 tube([(0,-4.01,28.19,1.69,.99),(0,-5.61,27.97,1.46,.86),(0,-6.78,27.88,1.04,.73),(0,-7.24,28.12,.72,.24)],31,'Jaw',12,2)
 # Short swept crown with a split low fringe.
 crest([(-1.48,-4.65,32.86),(-.74,-5.53,32.66),(-.32,-6.05,31.85),(.23,-6.31,30.26)],.842,66,X,.52)
 crest([(.79,-4.19,33.3),(1.24,-5.29,32.69),(1.16,-5.91,31.98),(.61,-6.24,30.56)],.74,66,X,.53)
 for s in (-1,1):
  def q(x,y,z):return A((s*x,y,z))
  oval(q(.62,-7.47,29.62),(.154,.173,.216),35,'Head',9,6,Rotation.from_euler('y',-.51*s).as_matrix())
  talon(q(.97,-6.95,28.01),q(1.11,-7.19,28.41),q(1.05,-7.32,28.92),.204,49,'Jaw',8)
  crest([q(1.25,-5.43,28.68),q(2.12,-4.96,29.15),q(3.43,-4.29,30.35)],.392,31,Z,.79)
  crest([q(1.69,-4.54,29.71),q(2.84,-3.28,29.1),q(4.37,-1.84,28.21)],.637,27,Z)
  tube([(*q(1.81,-3.41,31.68),.85),(*q(2.73,-3.36,32.45),.77),(*q(3.44,-3.21,33.71),.52),(*q(3.87,-2.93,35.42),.289),(*q(4.18,-2.71,37.25),.025)],49,'Head',10,3,Y,lambda t:.11+.81*t)
  crest([q(.31,-2.61,33.89),q(.86,-4.11,34.06),q(1.81,-4.77,33.35),q(2.42,-4.62,32.14),q(2.87,-4.41,30.23)],.826,66,X,.66)
  crest([q(1.05,-3.67,33.81),q(1.91,-4.81,32.85),q(2.15,-5.36,31.99),q(1.95,-5.83,31.14)],.84,66,Y,.81)
  crest([q(1.83,-4.23,32),q(2.48,-4.63,30.9),q(2.77,-4.71,29.33),q(2.95,-4.92,27.34),q(3.44,-5.39,25.32)],.669,65,Y,.62)
  for j in range(3):
   crest([q(.63,-4.44,33.33),q(1.49+.36*j,-3.36,32.96-.63*j),q(2.27+.32*j,-1.78,32.61-.83*j),q(3.84+.27*j,-.79+j*.43,33.01-j*1.47)],.97,66 if j==0 else 65,Z,.74)
 for s,suf in [(-1,'.R'),(1,'.L')]:
  def q(x,y,z):return A((s*x,y,z))
  tube([(*q(1.91,2.01,26.01),.31,.16),(*q(2.56,.52,25.31),.37,.19),(*q(2.76,-1.39,24.51),.351,.194),(*q(2.6,-2.72,22.97),.357,.17),(*q(3.13,-1.29,19.55),.26,.14)],14,'Chest',8,3,X)
  # Wing fingers converge at the shoulder. The trailing edge curves inward between them.
  hub=q(2.28,1.71,19.74)
  wing=bone('Wing'+suf,hub,q(7.37,5.12,29.16),'Chest')
  tips=[q(9.44,6.26,36.03),q(10.11,7.23,27.56),q(9.75,8.03,21.62),q(8.28,8.76,16.53)]
  fing=['Finger%d%s'%(i,suf) for i in range(4)]
  for k,tip in zip(fing,tips):bone(k,hub,tip,wing)
  def line(i,t):
   return mix(hub,tips[i],t)+q((.03,.82,1.1,1.31)[i],-.72,(.09,.55,.44,.47)[i])*sin(t*pi)
  for i in range(4):
   tube([(*line(i,t),.024+(1-t)**.82*(.72 if not i else .46)) for t in np.linspace(0,1,9)],26 if i else 27,fing[i],8,1,Y)
   if i==3:continue
   for sign in (-1,1):
    v=[];f=[];sh=[];ks=[]
    for t in np.linspace(.035,1,8):
     for j in range(7):
      u=j/6; sag=sin(pi*u)
      r=t*(1-(.24 if i==0 else .19)*sag*t*t)
      pos=mix(line(i,r),line(i+1,r),u)
      v.append(pos+Y*(sag*sin(r*pi)*.91+sign*.055*sin(t*pi)*sag))
      sh.append(.28+.62*sag*t);ks.append((fing[i],fing[i+1],u))
      a=len(v)-1
      if a>=7 and j:f.extend([(a-8,a-1,a),(a,a-7,a-8)])
    mesh(v,f if sign*s>0 else np.array(f)[:,::-1],29 if sign<0 else 27,sh,ks)
  shoulder=q(2.84,-.63,23.49);el=q(5.6,-.6,18.6);w=q(6.6,-3.6,14.9)
  arm=['UpperArm'+suf,'Forearm'+suf,'Hand'+suf]
  chain(arm,[shoulder,el,w,w-Z*2.7],'Chest')
  tube([(*shoulder,1.26),(*q(4.23,-.81,22.72),1.44),(*q(5.12,-1.06,20.56),.93),(*el,.83),(*mix(el,w,.4),1.01),(*w,.68),(*(w-Z),.89)],28,lambda t:along(arm,bends(t,3,5)),12,3)
  talon(q(4.29,-1.92,23.28),q(5.12,-2.36,21.92),q(5.61,-2.69,18.59),.59,48,arm[0])
  talon(el,el+q(.62,.85,.35),el+q(1.03,1.78,1.4),.52,26,arm[1])
  oval(w-Z*.86,(1.18,.96,1.35),28,arm[2])
  for j in [-1,0,1]:
   a=w+q(j*.81,-.44,-1.46);tip=a+q(j*.59,-1.46,-1.66+.29*abs(j))
   tube([(*a,.445),(*(a+q(j*.42,-1,-.28)),.417),(*tip,.341)],28,arm[2],8,2)
   talon(tip+Z*.19,tip-Y*.22-Z*.47,tip+q(-j*.36,.198,-1.28),.342,35,arm[2])
  talon(w+q(-.82,-.04,-.73),w+q(-1.68,-.89,-1.57),w+q(-1.43,-1.51,-2.83),.451,34,arm[2])
  hip=q(2.67,1.66,12.41);knee=q(5.1,-1.85,8.43);heel=q(5.44,1.14,4.58);ft=q(5.89,-1.46,1.34)
  lower=['Thigh'+suf,'Shin'+suf,'Ankle'+suf,'Foot'+suf]
  chain(lower,[hip,knee,heel,ft,ft-Y*4],'Root')
  tube([(*hip,2.29),(*mix(hip,knee,.46),2.68),(*knee,2.27),(*mix(knee,heel,.61),1.46),(*heel,1.27),(*ft,1.35)],28,lambda t:along(lower,bends(t,2,4,4.85)),15,4)

  talon(heel,heel+Y*1.52,heel+q(.21,3.03,-.56),.66,49,lower[2])
  feet(ft,lower[3],28,49,.97)
 tail=[(0,3.44,12.19,2.98),(1,7.42,10.1,2.77),(5.14,9.24,6.5,2.34),(9.63,7.47,4.09,2.01),(12.47,2.23,2.53,1.68),(12.07,-4.13,2.76,1.38),(9.42,-8.02,3.68,1.04),(4.36,-9.41,4.14,.67),(-.34,-10.65,1.42,.036)]
 keys=['Tail%d'%i for i in range(8)]
 chain(keys,[v[:3] for v in tail],'Root')
 tube(tail,lambda t,u:30 if sin(u)<-.71 else 28,lambda t:along(keys,t-.5),15,5,Z)
 pack((0,2.76,23.62),[.78,.85,.88],.15,'Chest')
 save()
def feet(ft,k,color,claw,sc):
 oval(ft-Y*1.26*sc,(2.43*sc,2.53*sc,1.21*sc),color,k,12,7)
 for j in (-1,0,1):
  a=ft+A((j*1.48*sc,-2.82*sc+.61*abs(j),-.38))
  a[2]=.953*sc
  oval(a,(.981*sc,1.66*sc,.96*sc),color,k,10,6)
  p=a+A((.23*j,-1.06,.08))*sc
  talon(p,p+A((.19*j,-.58,-.16))*sc,p+A((.31*j,-1.63,-.965))*sc,.56*sc,claw,k,8)

def beast():
 start('ThunderBeast')
 chain(['Root','Loin','Chest','Neck','Head'],[(0,10,16),(0,4.6,15.5),(0,-1.7,14.6),(0,-7.3,14),(0,-11.97,13.4),(0,-17.4,11.87)],None)
 body=[(0,15.4,16.3,2.1,2.31),(0,11.9,16.85,5.61,5.36),(0,8.48,16.72,5.91,5.55),(0,3.8,15.52,5.14,4.9),(0,-1.68,14.52,6,6.11),(0,-6,14.24,6.74,6.68),(0,-9,14.2,5.57,5.61),(0,-12.63,13.26,4.66,4.61)]
 tube(body,lambda t,u:42 if sin(u)>.77 else 39 if sin(u)>.27 else 38,lambda t:along(['Root','Loin','Chest','Neck','Head'],np.interp(t,[2,3.2,4.6,6,7],[0,1,2,3,4])),18,3)
 skull((0,-13.57,13.43),(4.59,4.35,4.64),(68,72),*BEAST_EYES,.55)
 hair((0,-13.57,13.43),(4.59,4.35,4.64),*BEAST_HAIR)
 bone('Jaw',(0,-14,11.48),(0,-19.35,10.05),'Head')
 # Broad feline bridge; the whisker pads sweep back into a pointed ruff.
 tube([(0,-15,12.76,2.83,2.21),(0,-16.93,12.24,2.42,1.66),(0,-18.54,11.72,1.76,1.34),(0,-19.67,11.56,1.25,1.07)],74,'Head',14,2)
 oval((0,-17.85,10.15),(2.49,2.02,1.12),0,'Head')
 oval((0,-17.14,9.42),(2.37,2.23,1.31),76,'Jaw')
 for j in [-1,0,1]:
  lock([(j*.97,-18.09,10.19),(j*1.04,-18.39,9.03),(j*1.18,-17.42,7.53+.47*abs(j))],.97,77,'Jaw')
 # Swept central wedge and broken fringe nestled below both horns.
 crest([(-.09,-13.34,17.29),(.02,-15.81,17.15),(-.13,-17.19,16.01),(-.37,-18.04,14.18),(.19,-18.05,12.84)],1.46,72,X,.64)
 crest([(-.43,-14.87,17.26),(-1.11,-16.17,16.42),(-1.42,-17.41,15.46),(-1.41,-18.24,13.29)],1.21,72,X,.56)
 crest([(.3,-14.89,17.15),(1.54,-16.08,16.81),(1.71,-17.11,15.71),(1.12,-17.81,14.38),(.89,-17.99,13.64)],1.28,72,X,.59)
 for s in (-1,1):
  def q(x,y,z):return A((s*x,y,z))
  crest([q(.71,-13.19,17.05),q(1.08,-13.28,17.72),q(1.12,-12.98,18.09),q(.69,-12.58,19.29)],1.59,72,X,.48)
  crest([q(.73,-14.06,17.13),q(2.33,-15.41,16.53),q(3.28,-16.04,15.47),q(4.62,-16.56,14.82),q(5.6,-16.99,15.02)],1.33,72,Z,.63)
  crest([q(2.53,-14.37,16.35),q(3.91,-15.37,14.81),q(4.52,-15.43,12.69),q(4.69,-15.86,10.88),q(4.45,-16.31,8.35)],1.28,71,Y,.51)
  oval(q(1.11,-18.12,11.13),(1.74,2.04,1.29),77,'Head',13,8)
  tube([(*q(1.69,-18.91,11),.67),(*q(1.94,-19.41,10.37),.676),(*q(2.06,-19.43,9.18),.498),(*q(2.19,-18.88,7.56),.281),(*q(2.39,-17.94,6.14),.025)],49,'Head',10,3)
  for j in range(2):
   lock([q(1.61,-17.65,12.65-j*.31),q(2.68,-17.22,12.21-j*.39),q(3.76,-16.32,12.26-j*.51)],.156,37,'Head',Z)
  for j in range(4):
   crest([q(2.22,-16.24,12.61-j*.83),q(3.64,-15.39,12.43-j*.93),q(4.82-.14*j,-13.56,12.69-j*1.14),q(5.89-j*.57,-11.65,12.38-j*1.21)],1.05,76 if j<2 else 77,Z,.75,1)
  tube([(*q(3.18,-12.97,15.47),1.25),(*q(4.25,-13.67,16.69),1.24),(*q(5.26,-14.46,18.91),.94),(*q(5.94,-15.27,20.73),.59),(*q(6.51,-16.09,22.26),.34),(*q(7.5,-17.48,24.02),.033)],lambda t,u:48 if t<.36 else 49,'Head',10,3,Y)
 # Short triangular nose.
 tube([(0,-19.11,12.18,1.31,.59),(0,-19.94,12.01,1.06,.695),(0,-20.56,11.88,.75,.49),(0,-20.72,11.58,.22,.11)],50,'Head',10,2)
 oval((-.49,-20.43,12.21),(.216,.084,.103),6,'Head',8,5)
 for s,suf in [(-1,'.R'),(1,'.L')]:
  def q(x,y,z):return A((s*x,y,z))
  for j in range(4):
   x=.43+1.09*j
   lock([q(x+.5,-12.16,16.7),q(x,-9.37,18.39-.09*j),q(x,-7.43,19.74-.14*j),q(x,-4.12,21.36-.21*j)],1.46,39,'Neck',X,.76)
  for j in range(3):
   lock([q(1.81,-12.58,17.1-j*.45),q(3.12+j*.62,-10.65,17.84-j*.71),q(3.61+j*.68,-8.13,18.48-j*.94)],1.26,74,'Neck',X)
  for j in range(5):
   lock([q(2.6,-11.62,16.26-j*1.64),q(4.79,-10.07,15.81-j*1.59),q(6.6-abs(2-j)*.37,-7.65,15.92-j*1.66),q(8.42-abs(2-j)*1.02,-4.41,16.59-1.94*j)],1.84,75 if j<2 else 76,'Neck',Z,.78)
  # High haunch and reversed ankle.
  hip=q(4.41,10.64,16.47);knee=q(7.84,6.96,10.97);hock=q(9.27,15.91,7.14);ft=q(8.84,14.37,2.14)
  legkeys=['Thigh'+suf,'Shin'+suf,'Ankle'+suf,'HindPaw'+suf]
  chain(legkeys,[hip,knee,hock,ft,ft-4*Y],'Root')
  tube([(*q(2.69,11.92,16.8),3.29),(*hip,4.93),(*q(6.88,8.76,14.31),4.15),(*knee,2.84),(*mix(knee,hock,.49),2.59),(*hock,2.32),(*mix(hock,ft,.61),1.89),(*ft,2.02)],39,lambda t:along(legkeys,bends(t,3,5,6.7)),15,4)
  oval(hock,(2.27,2.37,2.31),39,legkeys[2])
  oval(q(5.77,10.94,16.02),(5.24,6.48,6.13),39,legkeys[0],14,9)
  for i in range(3):
   lock([q(8.94,8.48+i*.81,15.89-i*1.36),q(10.26,11+i*.84,15.88-i*1.62),q(9.62,14.61+i*.51,16.87-i*1.77)],1.06,39,legkeys[0],Z)
  feet(ft,legkeys[3],38,49,1.45)
  shoulder=q(5.33,-5.24,15.37)
  el=q(8.6,1.2,9.6);w=q(8.6,-5,2.5);paw=q(8.6,-7.58,1.88)
  front=['Upper'+suf,'Fore'+suf,'Paw'+suf]
  chain(front,[shoulder,el,w,paw-Y],'Chest')
  tube([(*q(4.18,-4.37,16.72),2.94),(*shoulder,4.47),(*mix(shoulder,el,.53),4.13),(*el,3.38),(*mix(el,w,.4),2.96),(*w,2.15),(*paw,1.39)],39,lambda t:along(front,bends(t,3,5)),12,2)
  oval(q(5.81,-4.31,15.42),(4.77,5.51,5.47),39,front[0],13,8)
  for i in range(3):
   lock([q(7.51,-7,16.32-i*1.32),q(10.24,-5.46,15.76-i*1.39),q(10.65,-2.14,17.92-i*1.41)],1.09,39,front[0],Z)
  feet(paw,front[2],38,49,1.52)
  oval(q(5.35,-5.71,15.46),(4.17,5.1,5.54),39,front[0],13,8)
  strap=[q(3.21,-3.31,21.4),q(4.53,-5.78,20.93),q(5.96,-7.11,19.98),q(6.23,-8.77,18.93),q(5.47,-9.41,17.15),q(4.26,-9.24,11.48)]
  if s<0:strap[2:5]=[q(4.99,-7.11,20.49),q(5.63,-8.77,19.39),q(5.12,-9.41,17.15)]
  tube([(*a,.554,.245) for a in strap],14,'Chest',9,4,X)
  for i in range(3):
   lock([q(4.64,-11.54,14.27-i*1.64),q(5.46,-10.17,13.44-i*1.64),q(6.27,-8.66,12.59-i*1.57),q(7.25,-8.11,11.37-i*1.28)],1.26,76 if i!=1 else 77,'Neck',Z,.74)
  for j in range(3):
   v=mix(el,w,.18+j*.18)
   lock([v,v+q(1.54,.75,1.23),v+q(2.84,2.74,2.32)],.96,40,front[1],Z)
  for j in range(3):
   if s>0:lock([q(9.26,13.81-j*.62,8.11+j),q(11.13,14.59-j*.61,8.11+j),q(11.57,16.49-j*.51,8.26+j)],.98,39,legkeys[1],Z)
 for j in range(-2,3):
  lock([(j*2,-10,11.9),(j*2.14,-10.8,9.82),(j*1.77,-9.63,7.6),(j*1.71,-8.17,5.51+abs(j)*.82)],1.66,77 if j%2==0 else 76,'Neck')
 tail=[(0,12.44,18.13,1.93),(0,16.41,20.57,1.39),(.5,21.21,23.12,1.12),(2.05,25.32,24.51,.97),(3.8,28.31,23.61,.91),(5.14,29.03,20.58,.91),(5.62,28.96,17.26,1.11)]
 keys=['Tail%d'%i for i in range(6)]
 chain(keys,[v[:3] for v in tail],'Root')
 tube(tail,38,lambda t:along(keys,t-.5),12,4,X)
 # A lightning-shaped brush with swept tufts.
 k=keys[-1]
 tube([(5.19,29.04,20.62,.92),(5.63,28.9,18.32,2.26),(6.13,29.01,15.61,2.05),(7.13,29.83,12.03,1.25),(6.8,29.4,8.62,.04)],lambda t,u:43 if t<.51 else 44,k,10,2)
 for j in [-1,1]:
  def edge(u,dz):return A((5.56+j*u*.68,28.83+j*u*.9,17.94+dz))
  lock([edge(.16,1.81),edge(1.82,.33),edge(3.14,-.06),edge(4.67,-1.31)],1.26,44,k,Z,.91,9)
  lock([edge(0,.84),edge(1.44,-.64),edge(2.61,-2.36),edge(3.66,-3.96)],1.26,44,k,X,.87,9)
  lock([edge(0,-1.11),edge(1.26,-2.04),edge(2.34,-3.91),edge(2.68,-6.35)],1.38,44,k,X,.82,9)
 oval((0,-5.55,17.49),(5.09,4.96,3.98),38,'Chest',16,9)
 pack((0,-1.69,21.91),[1.48,1.66,1.48],1.44,'Chest')
 scale=A([1.03,.944,1.146])
 for i in range(len(vtx)):
  vtx[i]*=scale
  normals[i]=unit(normals[i]/scale)
 for k in anchors:anchors[k]=tuple(p*scale for p in anchors[k])
 save()


if __name__=='__main__':
 for who in sys.argv[1:] or ['bird','dragon','beast']:globals()[who]()

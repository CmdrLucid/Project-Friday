"""Bake stone into the three rigged Taurus models. Requires NumPy, SciPy and Pillow.
python3 remake/recipes/taurus_stone.py PALETTE_MONSTERS_DIR OUTPUT_DIR
Use the original Golem_{Green,White,Gold}.glb from remake/models/game/near/monsters
at 16f01580. Rebuild golem_shards after installing the green model.
"""
from pathlib import Path
import numpy as np,sys,io
from PIL import Image
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'remake/tools'))
from face_shapes import Glb,islands,smooth
if len(sys.argv)!=3: sys.exit(__doc__)
base, dest = [Path(arg).resolve() for arg in sys.argv[1:]]
if base == dest: sys.exit('Use a separate output directory.')
dest.mkdir(parents=True,exist_ok=True)
def model(c):return Glb(base/('Golem_'+c+'.glb'))
g=model('Green')
if 'normalTexture' in g.j['materials'][1]: sys.exit('Expected the original palette models.')
m=g.j['meshes'][0];p=m['primitives'][1];b=p['attributes']
V=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float)
F=g.get(p['indices']).reshape(-1,3)
uv=g.get(b['TEXCOORD_0'])
inks=(uv[:,0]*7).astype(int)
gr=list(islands(V,F));tag=np.zeros(len(V),int)
for i,a in enumerate(gr):tag[a]=i
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-8)
def triNorm(v,f):
 a,b,c=v[f].transpose(1,0,2);return np.cross(b-a,c-a)
fn=triNorm(V,F)

from scipy.ndimage import map_coordinates, distance_transform_edt
from scipy.spatial import cKDTree
size=1024
pad=4
# Each rigid boulder gets its own six projections. Pack the connected charts.
axis=abs(fn).argmax(1)
directions=axis*2+(fn[np.arange(len(fn)),axis]<0)
parents=np.arange(len(F))
def find(t):
 while parents[t]!=t:
  parents[t]=parents[parents[t]];t=parents[t]
 return t
edges={}
for i,f in enumerate(F):
 for u,v in zip(f,(f[1],f[2],f[0])):
  key=(min(u,v),max(u,v),directions[i])
  if key in edges:parents[find(i)]=find(edges[key])
  else:edges[key]=i
chart=np.array([find(i) for i in range(len(F))])
uvout=np.zeros((len(F),3,2))
pieces=[]
for k in np.unique(chart):
 ix=np.where(chart==k)[0]
 xy=V[F[ix]][:,:,[i for i in range(3) if i!=axis[k]]]
 xy-=xy.min((0,1))
 width,height=xy.max((0,1))
 if width>height:xy=xy[:,:,::-1];height,width=width,height
 pieces.append((height,width,k,xy,ix))
pieces.sort(key=lambda t:(-t[0],-t[1]))
for scale in np.arange(10.,3.,-.125):
 x=y=bottom=0
 for h,w,k,xy,ix in pieces:
  ww=int(np.ceil(w*scale))+pad*2+1;hh=int(np.ceil(h*scale))+pad*2+1
  if x+ww>size:y=bottom;x=0
  if y+hh>size:break
  uvout[ix]=xy*scale+[x+pad+.5,y+pad+.5]
  bottom=max(y+hh,bottom);x+=ww
 else:break
assert y+hh<=size
print('charts',len(pieces),'scale',scale)
keys,remap=np.unique(np.c_[F.ravel(),np.repeat(chart,3)],axis=0,return_inverse=True)
remap=remap.reshape(F.shape)
ids=keys[:,0]
tc=np.zeros((len(ids),2))
tc[remap]=uvout/size
assert np.max(abs(tc[remap]*size-uvout))<1e-4
# Broken planes catch the light while the silhouette and all weights stay untouched.
fac=np.zeros_like(V)
for i in range(3):np.add.at(fac,F[:,i],unit(fn))
fac=unit(fac)
n=unit(.77*N+.23*fac)
local=np.zeros((len(ids),3))
for i in range(3):np.add.at(local,remap[:,i],unit(fn))
norm=unit(.82*n[ids]+.18*unit(local))
# Rasterize immutable rest coordinates to sample one continuous 3D rock field.
pix=np.full((size,size),-1,int)
bc=np.zeros((size,size,3),'f')
for i,points in enumerate(uvout):
 a,b1,c=points
 lo=np.floor(points.min(0)).astype(int)
 hi=np.ceil(points.max(0)).astype(int)
 y1,x1=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
 u1=b1-a;v1=c-a;den=u1[0]*v1[1]-u1[1]*v1[0]
 x2=x1+.5-a[0];y2=y1+.5-a[1]
 a1=(x2*v1[1]-y2*v1[0])/den
 a2=(u1[0]*y2-u1[1]*x2)/den
 ok=(a1>=-1.e-6)&(a2>=-1.e-6)&(a1+a2<=1.000001)
 xp=x1[ok];yp=y1[ok]
 bc[yp,xp]=np.stack([1-a1[ok]-a2[ok],a1[ok],a2[ok]],axis=1)
 pix[yp,xp]=i
valid=pix>=0
tr=pix[valid];w=bc[valid];vf=F[tr]
def interp(a):return np.einsum('ij,ijk->ik',w,a[vf])
points=interp(V)
normal=unit(interp(n))
shading=interp(uv)[:,1]
ink=inks[vf[:,0]]
island=tag[vf[:,0]]
rng=np.random.default_rng(71266)
# Darker contact at adjoining blocks and in the creases.
tree=cKDTree(V)
distance,ii=tree.query(points+normal*.42,k=8)
gap=np.min(np.where(tag[ii]!=island[:,None],distance,8.),axis=1)
occl=np.clip((1.28-gap)*.82,0,1)
corners=np.linalg.norm(N-fac,axis=1)
wear=np.clip(interp(corners[:,None])[:,0]*3.,0,1)
del distance,ii
# Sparse fracture lines, warped with mineral strata and tiny pits.
vol=rng.standard_normal((67,67,67)).astype('f')
def noise(x,sz):
 return map_coordinates(vol,(x/sz+rng.uniform(-50,50,3)).T,order=1,mode='grid-wrap')
pt=points+rng.uniform(-14,14,(len(gr),3))[island]
large=noise(pt,3.8)
mid=noise(pt,1.12)
grit=noise(pt,.37)
fine=noise(pt,.15)
grain=noise(pt,.072)
warped=pt+np.stack([noise(pt,.91)*.19+noise(pt,.28)*.068 for _ in range(3)],axis=1)
def cracks(d):
 cloud=rng.uniform(-55,55,(int((110/d)**3),3))
 dd,_=cKDTree(cloud).query(warped,k=2)
 return dd[:,1]-dd[:,0]
dist=cracks(4.6)
gate=smooth(-.23,.58,mid*.45+large*.51+noise(pt,1.91))
crack=np.exp(-(dist/.118)**2)*gate
rim=np.exp(-((dist-.19)/.115)**2)*gate
vein=np.exp(-((large+.42*mid+.095*grit-.26)/.099)**2)*smooth(.0,.82,noise(pt,2.1))
pit=smooth(.82,1.59,-fine*.78-.42*grain-.27*grit)
fleck=smooth(.82,1.47,.66*fine+.59*grain+.2*grit)
stri=noise(pt*[.42,1.8,.54]+mid[:,None]*.16,.65)
shade=1+.088*large+.083*mid+.082*grit+.077*fine+.081*grain+.054*stri+.105*wear
shade*=1-.19*occl-.27*shading-.53*crack+.115*rim-.31*pit+.27*fleck
shade=shade.clip(.22,1.5)
print('atlas',len(ink),'vertices',len(ids),'fracture',np.mean(crack>.37))
# Dilate island borders for bilinear filtering. Derive a tangent normal map.
distance,near=distance_transform_edt(~valid,return_indices=True)
def spread(values):
 arr=np.zeros((size,size)+values.shape[1:],dtype=values.dtype)
 arr[valid]=values
 return arr[tuple(near)]
height=spread(.56*mid+.31*grit+.136*fine+.094*grain-.54*crack+.085*rim-.186*pit+.09*stri)
dy,dx=np.gradient(height)
bump=unit(np.stack([-dx,dy,np.ones_like(dx)*.81],axis=-1))
bump=spread(bump[valid])
bump[distance>pad+1]=[0,0,1]
bump=np.clip(np.round(bump*127+128),0,255).astype('uint8')
def png(g,array,name):
 f=io.BytesIO()
 Image.fromarray(array).save(f,format='PNG')
 raw=f.getvalue();g.views.append(raw)
 j=g.j
 j['bufferViews'].append({'buffer':0,'byteLength':len(raw)})
 j['images'].append({'name':name,'mimeType':'image/png','bufferView':len(g.views)-1})
 j['textures'].append({'sampler':2,'source':len(j['images'])-1})
 return len(j['textures'])-1
colors={
 'Green':('233436','397864','559782','284e44','141e20'),
 'White':('494748','afa9a4','d8d1c6','797570','312d2f'),
 'Gold':('55391b','be893d','e2af59','886031','392411')}
def rgb(h):return [int(h[i:i+2],16) for i in [0,2,4]]
def make(c):
 out=model(c);j=out.j
 rock=j['meshes'][0]['primitives'][1]
 att=rock['attributes']
 assert np.array_equal(V,out.get(att['POSITION'])) and np.array_equal(F,out.get(rock['indices']).reshape(-1,3))
 assert np.array_equal(uv,out.get(att['TEXCOORD_0']))
 palette=np.array([rgb(h) for h in colors[c]],float)
 tint=palette[ink]*shade[:,None]
 tint+=np.array([.78,.52,.21])*(4.8*mid+7.5*large)[:,None]
 tint+=(vein*19+fleck*11+wear*4)[:,None]*[1,.98,.89]
 diffuse=spread(tint.round().clip(3,255).astype('uint8'))
 diffuse[distance>pad+1]=palette[1]
 mat=j['materials'][1]
 mat['name']='Taurus '+c+' stone'
 mat['pbrMetallicRoughness']={'metallicFactor':0,'roughnessFactor':.932,'baseColorTexture':{'index':png(out,diffuse,'Weathered stone')}}
 mat['normalTexture']={'index':png(out,bump,'Mineral relief'),'scale':.93}
 for key in ('POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'):
  old=att[key]
  val=tc if key=='TEXCOORD_0' else norm if key=='NORMAL' else out.get(old)[ids]
  assert np.isfinite(val).all()
  att[key]=out.add(val.astype(out.get(old).dtype),j['accessors'][old]['type'],34962,key=='POSITION')
 rock['indices']=out.add(remap.reshape(-1,1).astype('uint16'),'SCALAR',34963)
 return out

for color in colors:
    make(color).save(dest/('Golem_'+color+'.glb'))

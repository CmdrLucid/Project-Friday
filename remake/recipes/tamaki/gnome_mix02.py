"""Gnome shares the new Dwarf mesh. Keep the existing Gnome palette and rig names."""
from pathlib import Path
import sys
import numpy as np
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from face_shapes import Glb, islands, smooth

if len(sys.argv)!=4:
    raise SystemExit("Usage: gnome_mix02.py OLD_GNOME.glb DWARF_MIX02.glb OUTPUT.glb")
orig, dwarf, output = map(Path, sys.argv[1:])
if output.resolve() in (orig.resolve(),dwarf.resolve()):
    raise SystemExit("Choose a separate output file.")
if sha256(orig.read_bytes()).hexdigest()!='0f0a7744184422319f717d9ea4775921463f0e2abfbb540404bb97b45835406f':
    raise SystemExit("Expected the old Gnome.glb from dev b6e4a846.")
if sha256(dwarf.read_bytes()).hexdigest()!='0b36438e829b63b4d77e236a15df2d3cee1a82186bb7ff4a0220ab4ba9693155':
    raise SystemExit("Expected Dwarf.glb from the dwarf_mix02 pass.")
g=Glb(dwarf)
old=Glb(orig)
j=g.j
for n,ref in zip(j['nodes'],old.j['nodes'],strict=True):
 n['name']=ref['name']
 assert n==ref
j['meshes'][0]['name']=old.j['meshes'][0]['name']
sk=j['skins'][0]
prev=old.j['skins'][0]
assert sk['joints']==prev['joints']
assert np.array_equal(g.get(sk['inverseBindMatrices']),old.get(prev['inverseBindMatrices']))
sk['name']=prev['name']
# Original type 132 and 48 use the same sprite. Route the Dwarf UVs to the
# 24 swatches of the previous Gnome, skipping the unused dark collar colour.
def palette(model):
 return model.j['images'][0]['bufferView']
g.views[palette(g)]=old.views[palette(old)]
mesh,cap=j['meshes'][0]['primitives']
attrs=mesh['attributes']
uv=g.get(attrs['TEXCOORD_0'])
swatch=np.rint(uv[:,0]*23-.5).astype(int)
assert np.allclose((swatch+.5)/23,uv[:,0])
idx=swatch+(swatch>0)
# The sprite uses amber leather for the cuffs and belt, deeper brown for soles.
idx[swatch==1]=6
idx[swatch==4]=7
uv[swatch==1,1]=.23+.72*uv[swatch==1,1]
uv[:,0]=(idx+.5)/24

P=g.get(attrs['POSITION']);J=g.get(attrs['JOINTS_0']);W=g.get(attrs['WEIGHTS_0'])
F=g.get(mesh['indices']).reshape(-1,3)
gr=list(islands(P,F))
tag=np.zeros(len(P),int)
for i,a in enumerate(gr):tag[a]=i
def sel(*a):return np.isin(tag,a)
x,y,z=P.T

# Keep the tunic below the buckle when the thigh swings forwards.
assert len(gr)==73 and len(gr[9])==1074 and len(gr[21])==88
ids=np.where(sel(9)&(y<8.76))[0]
influence=.34+.196*smooth(.85,3.8,abs(x[ids]))
weights=np.zeros((len(ids),len(sk['joints'])))
for k in range(4):np.add.at(weights,(np.arange(len(ids)),J[ids,k]),W[ids,k]*influence)
weights[:,0]+=1-influence
order=np.argsort(-weights,axis=1)[:,:4]
val=np.take_along_axis(weights,order,axis=1)
J[ids]=order
W[ids]=val/val.sum(1)[:,None]
inset=sel(10,53)*smooth(4.8,7.15,y)
x-=.159*x*inset
z-=.224*(z+.43)*inset
x*=1.-.145*sel(46)
z-=.158*(z+.43)*sel(46)
# Give the buckle a dark inset, against the lighter leather.
uv[sel(33),0]=7.5/24
uv[sel(21,0,66),1]=.215+.77*uv[sel(21,0,66),1]
for key,v,kind in [('POSITION',P,'VEC3'),('JOINTS_0',J,'VEC4'),('WEIGHTS_0',W,'VEC4'),('TEXCOORD_0',uv,'VEC2')]:
 attrs[key]=g.add(v,kind,34962,key=='POSITION')

wool=j['materials'][cap['material']]
wool['pbrMetallicRoughness']['baseColorFactor']=[.99,.224,.40,1.0]
j['images'][1]['name']='Wool weave'
for p in (mesh,cap):
 a=p['attributes']
 assert np.isfinite(g.get(a['POSITION'])).all()
 assert np.allclose(g.get(a['WEIGHTS_0']).sum(1),1)
print('triangles',sum(len(g.get(p['indices']))//3 for p in (mesh,cap)))
g.save(output)

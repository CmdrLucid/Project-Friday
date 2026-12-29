"""Fit the Dwarf tunic for long strides, as in gnome_mix02. Keep Dwarf colours."""
from pathlib import Path
import sys
import numpy as np
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from face_shapes import Glb, islands, smooth

if len(sys.argv)!=3:
    raise SystemExit("Usage: dwarf_mix03.py DWARF_MIX02.glb OUTPUT.glb")
dwarf,output=map(Path,sys.argv[1:])
if dwarf.resolve()==output.resolve():
    raise SystemExit("Choose a separate output file.")
if sha256(dwarf.read_bytes()).hexdigest()!='0b36438e829b63b4d77e236a15df2d3cee1a82186bb7ff4a0220ab4ba9693155':
    raise SystemExit("Expected Dwarf.glb from the dwarf_mix02 pass.")
g=Glb(dwarf)
j=g.j
sk=j['skins'][0]
mesh=j['meshes'][0]['primitives'][0]
attrs=mesh['attributes']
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
for key,v,kind in [('POSITION',P,'VEC3'),('JOINTS_0',J,'VEC4'),('WEIGHTS_0',W,'VEC4')]:
    attrs[key]=g.add(v,kind,34962,key=='POSITION')
g.save(output)

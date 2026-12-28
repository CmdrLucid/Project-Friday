"""Children of the villages = 2/3 of two crates (21.33 units, soles to hair, first frame of Stand); user 2026-12-28.   kinder.py OUTDIR FILE.glb .."""
import sys
from pathlib import Path
exec(Path('../duke_mix03/duke.py').read_text().split('orig=root')[0])
W=64/3
def measure(obj,who):
 tmp=copy.deepcopy(obj);tmp.save=lambda path:None;pose(tmp,who,'');y=np.concatenate([tmp.get(t['attributes']['POSITION'])[:,1] for m in tmp.j['meshes'] for t in m['primitives']]);return float(y.max()-y.min())
O=Path(sys.argv[1]);O.mkdir(exist_ok=True)
for f in sys.argv[2:]:
 f=Path(f);g=Glb(f);j=g.j;r=j['scenes'][0]['nodes'][0];assert not any(c['target']['node']==r for a in j['animations'] for c in a['channels'])
 h=measure(g,f.stem);s=j['nodes'][r].get('scale',[1,1,1]);j['nodes'][r]['scale']=[v*W/h for v in s];print(f.stem,round(h,2),'->',round(measure(g,f.stem),2),j['nodes'][r].get('name'));g.save(O/f.name)

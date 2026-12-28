# locks on the back of the head for Man_Red and the duke (both were smooth there), and Nigel's collar drawn in to his smaller head.  -> vor/
from pathlib import Path
DUKE=Path('../duke_mix03/duke.py').read_text();exec(DUKE.split('orig=root')[0])
from scipy.interpolate import CubicSpline as CS,PchipInterpolator as PC
M=Path('mann.py').read_text();exec(M[M.index('def rear('):M.index('for who in sys.argv')])
k=DUKE.index('pts=[];cols=[];tri=[]');LOCK=DUKE[k:DUKE.index('for s in [-1,1]:',k)]
def append(g,p,P2,cols,tri):
 global add
 F2=np.array(tri);u,v,w=P2[F2].transpose(1,0,2);nf=unit(np.cross(v-u,w-u));N2=np.zeros_like(P2)
 for i in F2.T:np.add.at(N2,i,nf)
 b=p['attributes'];o=len(g.get(b['POSITION']));n=len(P2);J=np.zeros((n,4),np.uint8);J[:,0]=2;W=np.zeros((n,4),'f');W[:,0]=1
 new=dict(POSITION=P2,NORMAL=unit(N2),COLOR_0=np.clip(np.array(cols),0,1),JOINTS_0=J,WEIGHTS_0=W);assert set(new)==set(b),set(b)
 for q in b:
  v=np.concatenate([g.get(b[q]),new[q]]);b[q]=g.add(v.astype('uint8'),'VEC4',34962) if q=='JOINTS_0' else add(v,{'WEIGHTS_0':'VEC4'}.get(q,'VEC3'),limit=q=='POSITION')
 p['indices']=g.add(np.concatenate([g.get(p['indices']).reshape(-1),(F2+o).reshape(-1)]).astype('uint16').reshape(-1,1),'SCALAR',34963)
# the red-haired man
g=Glb('../dorf_mix04/Man_Red.glb');m=g.j['meshes'][0]['primitives'];P=g.get(m[0]['attributes']['POSITION']).astype(float);cap=next(q for q in islands(P,g.get(m[0]['indices'])) if len(q)==738)
fit=np.array([.754,.788,.738]);size=lambda p:(p-[0,20.2,.3])*fit+[0,20.60,.43];pre=(P[cap]-[0,20.60,.43])/fit+[0,20.2,.3]
exec(LOCK.replace('[.025,.036,.074]','[.066,.006,.008]').replace('[.128,.162,.235]','[.272,.028,.018]').replace('[.413,.51,.63]','[.41,.062,.033]').replace('[.88,.925,1]','[.94,.39,.188]').replace('glint=.89','glint=.60'))
rear(lock,pre,np.random.default_rng(11));append(g,m[1],size(np.array(pts)),cols,tri);g.save('vor/Man_Red.glb');print('Man_Red +',len(tri))
# the duke: silver curtains behind too, where a dull grey cap showed
g=Glb('../duke_nigel_32/Duke.glb');m=g.j['meshes'][0]['primitives'];exec(LOCK)
for x,t in ((-1.05,-.06),(1.05,-.09),(0,-.02)):lock([(x*.4,33.7,-1.5,.12,.12),(x*1.15,32.9,-3.0,.98,.50),(x*1.35,30.7,-3.62,1.08,.52),(x*1.25,28.0,-3.62,.86,.46),(x*1.1,25.9,-3.5,.50,.34),(x*1.25,24.9+abs(x)*.5,-3.42,.013,.012)],(x*.35,.15,-1),B=10,L=16,tone=t,shine=.27)
append(g,m[1],(np.array(pts)-[0,25.4,0])*.959+[0,25.49,.02],cols,tri);g.save('vor/Duke.glb');print('Duke +',len(tri))
# Nigel's collar
g=Glb('../nigel_mix08/Nigel.glb');p=g.j['meshes'][10]['primitives'][0];b=p['attributes'];P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float)
def w(P):
 x,y,z=P.T;t=smooth(20.9,22.35,y);return np.c_[x*(1-.185*t),y-.16*t,1.0+(z-1.0)*(1-.15*t)]
J=np.stack([(w(P+e)-w(P-e))/.002 for e in .001*np.eye(3)],1);assert np.linalg.det(J).min()>.2
assert not p.get('targets');Q=w(P);b['POSITION']=add(Q,limit=True);b['NORMAL']=add(unit(np.linalg.solve(J,N[:,:,None])[:,:,0]));g.save('neu/Nigel.glb');print('Kragen',Q[Q[:,1]>21.8].min(0).round(2),Q[Q[:,1]>21.8].max(0).round(2))

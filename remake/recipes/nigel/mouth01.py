"""Nigel's astonished mouth as a round O (user 2026-12-28 on the old one: 'zu wenig O-Form, zu oval'): the mesh 'Round mouth' with its key Gasp built anew; at rest it lies flat behind the skin.   mouth01.py  Nigel_augen_mandel.glb -> Nigel_mund.glb   (after eyes01.py)"""
from pathlib import Path
exec(Path('../duke_mix03/duke.py').read_text().split('orig=root')[0])
from scipy.interpolate import LinearNDInterpolator as LN
g=Glb(Path('Nigel_augen_mandel.glb'));j=g.j;names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']];mat=lambda p:j['materials'][p['material']]['name']
body=next(m for m in j['meshes'] if len(m['primitives'])>40);TN=body['extras']['targetNames'];rm=next(m for m in j['meshes'] if m.get('name')=='Round mouth');sk=next(p for p in body['primitives'] if mat(p)=='skin')
P=g.get(sk['attributes']['POSITION']).astype(float);N=g.get(sk['attributes']['NORMAL']).astype(float);F=g.get(sk['indices']).reshape(-1,3);face=next(q for q in islands(P,F) if len(q)==1515);G=P+g.get(sk['targets'][TN.index('Gasp')]['POSITION'])
def ground(A):q=face[(A[face,2]>1.5)&(N[face,2]>-.05)];_,o=np.unique(A[q][:,:2].round(3),axis=0,return_index=True);return LN(A[q[o]][:,:2],A[q[o],2])
z0,z1=ground(P),ground(G);old=np.concatenate([g.get(p['attributes']['POSITION'])+g.get(p['targets'][0]['POSITION']) for p in rm['primitives']]);lo,hi=old.min(0),old.max(0);print('alt offen',lo.round(2),hi.round(2))
cx=(lo[0]+hi[0])/2;cy=(lo[1]+hi[1])/2+.05;RX,RY=.345,.375;B=44;a=np.linspace(0,2*np.pi,B,endpoint=False)
def rim(f):return cx+RX*f*np.cos(a),cy+RY*f*(np.sin(a)+.05*np.cos(2*a))      # round, a breath fuller below
def on(x,y,off):e=.04;n=unit(np.stack([-(z1(x+e,y)-z1(x-e,y))/(2*e),-(z1(x,y+e)-z1(x,y-e))/(2*e),np.ones_like(x)],-1));return np.stack([x,y,z1(x,y)],-1)+n*np.asarray(off)[...,None] if np.ndim(off) else np.stack([x,y,z1(x,y)],-1)+n*off,n
part={}
R=[on(*rim(f),.050)[0] for f in(.001,.35,.7,1.)];ring=lambda n:[t for i in range(n-1) for b in range(B) for t in((i*B+b,i*B+(b+1)%B,(i+1)*B+(b+1)%B),(i*B+b,(i+1)*B+(b+1)%B,(i+1)*B+b))]
NN=np.concatenate([on(*rim(f),.0)[1] for f in(.001,.35,.7,1.)]);part['Mouth shadow']=(np.concatenate(R),NN,np.array(ring(4)),1.)
def torus(f,r,out,K=9):      # a soft round lip along the rim
 c,n=on(*rim(f),out);t=unit(np.roll(c,-1,0)-np.roll(c,1,0));s=np.cross(n,t);V=[];M=[]
 for k in range(K):q=2*np.pi*k/K;rr=r[:,None];V.append(c+rr*(np.cos(q)*s+.7*np.sin(q)*n));M.append(unit(np.cos(q)*.7*s+np.sin(q)*n))
 T=[t_ for k in range(K) for b in range(B) for t_ in((k*B+b,k*B+(b+1)%B,((k+1)%K)*B+(b+1)%B),(k*B+b,((k+1)%K)*B+(b+1)%B,((k+1)%K)*B+b))];return np.concatenate(V),np.concatenate(M),np.array(T)
low=.5-.5*np.sin(a);part['Lower lip']=(*torus(1.10,.052+.022*low,.045),1.);part['Lip contour']=(*torus(1.005,np.full(B,.026),.066),1.)
h=np.linspace(0,1,6);u=np.linspace(-1,1,17);U,H=np.meshgrid(u,h);x=cx+RX*.62*U;y=cy-RY*.90*np.sqrt(np.clip(1-(.62*U)**2,0,1))+H*RY*.62*np.sqrt(np.clip(1-U**2,0,1));v,n=on(x.ravel(),y.ravel(),(.056+.035*np.sin(np.pi*np.clip(H,0,1))*np.sqrt(np.clip(1-U**2,0,1))).ravel());T=np.array([t for i in range(5) for k in range(16) for t in((i*17+k,i*17+k+1,(i+1)*17+k+1),(i*17+k,(i+1)*17+k+1,(i+1)*17+k))]);part['Tongue']=(v,n,T,.62)      # the tongue
rose=next(p['material'] for p in body['primitives'] if mat(p)=='rose')
for p in rm['primitives']:
 V,M,T,shade=part[mat(p)];assert np.isfinite(V).all();a_=p['attributes'];f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
 if (f*M[T].mean(1)).sum()<0:T=T[:,::-1]
 rx=cx+(V[:,0]-cx)*.55;ry=22.89+(V[:,1]-cy)*.02;rest=np.c_[rx,ry,z0(rx,ry)-.034+(V[:,2]-V[:,2].mean())*.02];assert np.isfinite(rest).all();n=len(V);J=np.zeros((n,4),'uint8');J[:,0]=names.index('Head');W=np.zeros((n,4),'f');W[:,0]=1;c=g.get(a_['COLOR_0']).shape[1];co=np.ones((n,c));co[:,:3]*=shade
 nw=dict(POSITION=add(rest,limit=True),NORMAL=add(M),COLOR_0=add(co,'VEC%d'%c),JOINTS_0=g.add(J,'VEC4',34962),WEIGHTS_0=add(W,'VEC4'))
 if 'TEXCOORD_0' in a_ or mat(p)=='Tongue':nw['TEXCOORD_0']=add(V[:,:2]*.1,'VEC2')
 if mat(p)=='Tongue':p['material']=rose
 z=add(np.zeros_like(V));p['attributes']=nw;p['indices']=g.add(T.astype('uint16').reshape(-1,1),'SCALAR',34963);p['targets']=[{k:(add(V-rest) if k=='POSITION' else z) for k in t} for t in p['targets']]
g.save('Nigel_mund.glb');print('fertig')

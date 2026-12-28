"""Nigel's eyes after the paintover of a user (2026-12-28: 'nur die Augenform am jetzigen Modell', then the soft almond pupil: 'ja ... ins Spiel'); nose, mouth, brows as they are.   eyes01.py rund|oval|mandel|schlitz -> Nigel_augen_rund.glb / Nigel_augen_schlitz.glb   (from the game file before it, alt.glb).  Every part carries the keys Eyes shut / Resting face (the lid really comes down), Determined (lid lower, most at the nose) and Gasp (wider open)."""
import sys
from pathlib import Path
exec(Path('../duke_mix03/duke.py').read_text().split('orig=root')[0])
from scipy.interpolate import CubicSpline as CS,PchipInterpolator as PC,LinearNDInterpolator as LN
V_=sys.argv[1];g=Glb(Path('alt.glb'));j=g.j;names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']];mat=lambda p:j['materials'][p['material']]['name']
body=next(m for m in j['meshes'] if len(m['primitives'])>40);prim={mat(p):p for p in body['primitives']};get=lambda p,k:g.get(p['attributes'][k]).astype(float)
sk=prim['skin'];P=get(sk,'POSITION');N=get(sk,'NORMAL');F=g.get(sk['indices']).reshape(-1,3);face=next(q for q in islands(P,F) if len(q)==1515);fr=face[(P[face,2]>1.5)&(N[face,2]>-.05)];_,o=np.unique(P[fr][:,:2].round(3),axis=0,return_index=True);sf=LN(P[fr[o]][:,:2],P[fr[o],2])
IV=get(prim['ivory'],'POSITION')
for n in('iris','ivory'):c=get(prim[n],'COLOR_0');print(n,'farben',c.min(0).round(2),c.max(0).round(2))
# outline of each eye: upper lid (from the inner to the outer corner) and lower lid, read off the sketch and laid over his own eye
EYES={1:dict(up=[(.14,24.24),(.34,24.45),(.70,24.68),(1.08,24.78),(1.45,24.75),(1.72,24.62)],lo=[(.14,24.24),(.17,24.02),(.33,23.88),(.80,23.92),(1.28,24.02),(1.57,24.17),(1.69,24.40),(1.72,24.62)],c=(1.02,24.31),r=(.335,.395)),
     -1:dict(up=[(-.79,24.17),(-1.02,24.33),(-1.38,24.50),(-1.74,24.60),(-2.05,24.58),(-2.32,24.45)],lo=[(-.79,24.17),(-.82,24.00),(-.98,23.86),(-1.38,23.79),(-1.80,23.82),(-2.12,23.94),(-2.28,24.18),(-2.32,24.45)],c=(-1.42,24.17),r=(.32,.37))}
def curve(p,n):p=np.array(p,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CS(d/d[-1],p)(np.linspace(0,1,n))
NEW=[]
def put(m,V,T,Nn,col,keys=None):
 T=np.array(T);u,v,w=V[T].transpose(1,0,2)
 if (np.cross(v-u,w-u)*Nn[T].mean(1)).sum()<0:T=T[:,::-1]
 NEW.append((m,V,Nn,T,np.asarray(col,float),keys or {}))
grid=lambda a,b:[t for i in range(a-1) for k in range(b-1) for t in((i*b+k,i*b+k+1,(i+1)*b+k+1),(i*b+k,(i+1)*b+k+1,(i+1)*b+k))]
for s,E in EYES.items():
 q=IV[(np.sign(IV[:,0])==s)&(IV[:,1]>23.5)&(IV[:,2]>3)];A=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y],-1);cf=np.linalg.lstsq(A(q[:,0],q[:,1]),q[:,2],rcond=None)[0]
 def z(x,y):a=A(x,y)@cf;b=sf(x,y)+.03;b=np.where(np.isfinite(b),b,a);return .5*(a+b+np.sqrt((a-b)**2+.0016))      # his own eyeball, but never behind the skin
 def on(x,y,off):e=.03;n=unit(np.stack([-(z(x+e,y)-z(x-e,y))/(2*e),-(z(x,y+e)-z(x,y-e))/(2*e),np.ones_like(x)],-1));return np.stack([x,y,z(x,y)],-1)+n*off,n
 nu,nv=41,13;U=curve(E['up'],nu);L=curve(E['lo'],nu);Ux=CS(np.sort(U[:,0]),U[np.argsort(U[:,0]),1]);k=np.linspace(0,1,nv)[:,None,None];XY=(U[None]*(1-k)+L[None]*k).reshape(-1,2);v,n=on(XY[:,0],XY[:,1],0.);sh=np.repeat(1-.30*np.exp(-np.linspace(0,1,nv)/.16),nu);IVO=(XY,v,grid(nv,nu),n,np.c_[sh*.97,sh*.95,sh*.94])
 lowx=L[:,0]*s;lox,ix=np.unique(lowx.round(4),return_index=True);inner=(ix>2)&(ix<nu-3);Lx=lambda x:np.interp(x*s,np.sort(lox[inner]),L[ix[inner],1][np.argsort(lox[inner])])
 x0,x1=sorted((E['up'][0][0],E['up'][-1][0]));inn=lambda x:np.clip((x-E['up'][0][0])/(E['up'][-1][0]-E['up'][0][0]),0,1)      # 0 at the nose, 1 outside
 yi,yo=E['up'][0][1]-.03,E['up'][-1][1]-.17;xm=(x0+x1)/2;ym=.76*float(Lx(np.array([xm]))[0])+.24*float(Ux(xm))
 def shut(x):t=inn(x);return yi*(1-t)+yo*t+(ym-(yi+yo)/2)*4*t*(1-t)      # the line of the closed eye: one soft bow downwards from corner to corner
 LID={'Eyes shut':shut,'Determined':lambda x:Ux(np.clip(x,x0,x1))-(.165-.10*inn(x)),'Gasp':lambda x:Ux(np.clip(x,x0,x1))+.075*np.sin(np.pi*np.clip(inn(x),.03,.97))}
 def skinz(x,y):q_=sf(x,y);return np.where(np.isfinite(q_),q_,z(x,y))
 def keyed(x,y,yfull,v,off):      # where the points of the eye go: never above the lid of the key
  K={}
  for n_,f in LID.items():
   yy=np.minimum(yfull,f(x)) if n_!='Eyes shut' else shut(x);b=np.stack([x,yy,(z(x,yy) if n_!='Eyes shut' else skinz(x,yy)-.05)],-1)
   if n_!='Eyes shut':b[:,2]+=v[:,2]-z(x,y)
   K[n_]=b-v
  K['Resting face']=K['Eyes shut'];return K
 def disc(c,r,off,cols,m,clip=True,B=40,spitz=1.):      # rings from the middle outwards, colours per ring; cut by the lids
  a=np.linspace(0,2*np.pi,B,endpoint=False);V=[];C=[];FULL=[]
  for f,cc in cols:
   x=c[0]+r[0]*f*np.sign(np.cos(a))*abs(np.cos(a))**spitz;y=c[1]+r[1]*f*np.sin(a);FULL.append(np.maximum(y,Lx(x)+.01))
   if clip:y=np.minimum(y,Ux(x)-.0);y=np.maximum(y,Lx(x)+.01)
   V.append(np.c_[x,y]);t=.5+.5*np.sin(a);C.append(np.outer(1-t,cc[0])+np.outer(t,cc[1]))
  XY=np.concatenate(V);v,n=on(XY[:,0],XY[:,1],off);KE=keyed(XY[:,0],XY[:,1],np.concatenate(FULL),v,off);T=[t for i in range(len(cols)-1) for b in range(B) for t in((i*B+b,i*B+(b+1)%B,(i+1)*B+(b+1)%B),(i*B+b,(i+1)*B+(b+1)%B,(i+1)*B+b))];put(m,v,T,n,np.concatenate(C),KE)
 kk=np.repeat(np.linspace(0,1,nv),nu);XY,v,gr_,n,co_=IVO;KI=keyed(XY[:,0],XY[:,1],XY[:,1],v,0.)
 for n_ in('Determined','Gasp'):
  f=LID[n_];yl=np.tile(L[:,1],nv);xx=XY[:,0];top=np.tile(f(U[:,0]),nv);yy=top*(1-kk)+yl*kk;KI[n_]=np.stack([xx,yy,z(xx,yy)],-1)-v      # the white stretches with the lid
 put('ivory',v,gr_,n,co_,KI)
 dark=(.028,.010,.012);lo_=(.92,.50,.085);hi=(.36,.135,.022)      # below, above
 disc(E['c'],E['r'],.018,[(.001,(lo_,hi)),(.45,(lo_,hi)),(.80,(lo_,hi)),(.86,(dark,dark)),(1.,(dark,dark))],'iris')
 pr={'rund':(.175,.235),'oval':(.128,.240),'mandel':(.098,.250),'schlitz':(.050,.255)}[V_];disc((E['c'][0],E['c'][1]+.02),pr,.030,[(.001,(dark,dark)),(.6,(dark,dark)),(1.,(dark,dark))],'black',spitz={'mandel':1.35,'oval':1.12}.get(V_,1.))
 disc((E['c'][0]-.13,E['c'][1]+.15),{'rund':(.085,.09),'oval':(.078,.083),'mandel':(.070,.075),'schlitz':(.055,.06)}[V_],.042,[(.001,((1,1,1),)*2),(1.,((1,1,1),)*2)],'glint',False,20)
 def stroke(m,pts,wide,thick,off,up=0.,Lh=40,B=8,col=1.,lid=False):
  c=curve(pts,Lh);b,n=on(c[:,0],c[:,1]+up,off);tn=unit(np.gradient(b,axis=0));sd=np.cross(n,tn);w=PC(np.linspace(0,1,len(wide)),wide)(np.linspace(0,1,Lh));a=np.linspace(0,2*np.pi,B,endpoint=False);v=(b[:,None]+sd[:,None]*(w[:,None]*np.cos(a))[...,None]+n[:,None]*((w/w.max()*thick)[:,None]*np.sin(a))[...,None]).reshape(-1,3);nn=unit(sd[:,None]*(np.cos(a)*thick)[None,:,None]+n[:,None]*(np.sin(a)*w.max())[None,:,None]).reshape(-1,3)
  KS={};bx=np.repeat(b[:,0],B)
  for n_,f in LID.items():
   if lid:
    yc=f(c[:,0]) if n_!='Eyes shut' else shut(c[:,0]);base=Ux(np.clip(c[:,0],x0,x1));dy=yc-base;fade=np.where((c[:,0]*s>max(x0*s,x1*s)-.0),1.,1.);yn=c[:,1]+dy*fade if n_!='Eyes shut' else yc+(c[:,1]-Ux(np.clip(c[:,0],x0,x1)))*.2;zn=(skinz(c[:,0],yn)+.045 if n_=='Eyes shut' else z(c[:,0],yn)+off*n[:,2]);KS[n_]=np.repeat(np.stack([np.zeros(Lh),yn-c[:,1],zn-b[:,2]],-1),B,0)
   elif n_=='Eyes shut':KS[n_]=np.tile([0,0.,-.30],(len(v),1))
  if 'Eyes shut' in KS:KS['Resting face']=KS['Eyes shut']
  put(m,v,[t for i in range(Lh-1) for q in range(B) for t in((i*B+q,i*B+(q+1)%B,(i+1)*B+(q+1)%B),(i*B+q,(i+1)*B+(q+1)%B,(i+1)*B+q))],nn,np.ones((len(v),3))*col,KS)
 tip=np.array(E['up'][-1])+[s*.07,-.035];stroke('lash',list(E['up'])+[tip],[.018,.050,.078,.088,.084,.066,.012],.05,.03,.035,lid=True)      # the heavy upper lid line
 stroke('rose',E['lo'][1:-1],[.006,.022,.026,.022,.006],.014,.016,-.012,col=.9)      # the soft edge of the lower lid
# the old eyes go
for n in('ivory','iris','black','glint','lash','rose'):
 p=prim[n];A_=get(p,'POSITION');f=g.get(p['indices']).reshape(-1,3);gone=np.zeros(len(A_),bool)
 for q in islands(A_,f):
  if A_[q][:,1].min()>23.5 and A_[q][:,2].min()>3 and abs(A_[q][:,0]).max()<2.6:gone[q]=True
 k=f[~gone[f].any(1)];print(n,'alt weg',int(gone.sum()),'bleibt',len(k));p['_n']=len(k)
 if len(k):p['indices']=g.add(k.astype('uint16').reshape(-1,1),'SCALAR',34963)
ref=prim['lash'];zero=ref['targets']
TN=body['extras']['targetNames']
for m,V,Nn,T,col,keys in NEW:
 src=prim[m];n=len(V);J=np.zeros((n,4),'uint8');J[:,0]=names.index('Head');W=np.zeros((n,4),'f');W[:,0]=1;sh=g.get(ref['attributes']['COLOR_0']).shape[1];co=np.ones((n,sh));co[:,:3]=np.clip(col,0,1);zz=add(np.zeros_like(V))
 a=dict(POSITION=add(V,limit=True),NORMAL=add(Nn),COLOR_0=add(co,'VEC%d'%sh),JOINTS_0=g.add(J,'VEC4',34962),WEIGHTS_0=add(W,'VEC4'),TEXCOORD_0=add(V[:,:2]*.1,'VEC2'))
 body['primitives'].append(dict(attributes=a,material=src['material'],indices=g.add(T.astype('uint16').reshape(-1,1),'SCALAR',34963),targets=[{k:(add(keys[TN[i]]) if k=='POSITION' and TN[i] in keys else zz) for k in t} for i,t in enumerate(zero)]))
for p in list(body['primitives']):
 if p.pop('_n',1)==0:body['primitives'].remove(p)
# asleep both 'Eyes shut' and 'Resting face' stood at 1: the lids went down twice and the lashes tore across the cheeks (in the old model too).  The resting face alone is the sleeping one.
for a in j['animations']:
 if a['name']!='Sleep':continue
 for c in a['channels']:
  if c['target']['path']=='weights' and j['nodes'][c['target']['node']].get('name')=='Traveller':
   q=a['samplers'][c['sampler']];n=len(g.get(q['input']));w=g.get(q['output']).reshape(n,-1).copy();w[:,TN.index('Eyes shut')]=0;q['output']=g.add(w.astype('f').reshape(-1,1),'SCALAR');print('Sleep: lid once')
g.save('Nigel_augen_%s.glb'%V_);print(V_,'fertig')

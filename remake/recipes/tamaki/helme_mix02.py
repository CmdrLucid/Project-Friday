"""Rebuild Arthur or Dexter from the matching castle_folk file at dev c77095c6.
Usage: helme_mix02.py INPUT.glb OUTPUT.glb
The input mesh determines the palette, rig and original animation tracks.
"""
from pathlib import Path
from hashlib import sha256
from math import tau, sin, cos
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from face_shapes import Glb, islands, smooth

SOURCES = {
    '790d4b62b05e8bff1fce6ceb103fa78bb761decbc7a199c000ac4aa8470bab34': 'Arthur',
    '34fab4d263a7bfd0b576a2e3ebeedd00f6c1dee34b22c8adde5e2dca8b34ae92': 'Dexter',
}

def unit(n):return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-10)
def build(name,src):
    g=Glb(src);j=g.j
    m=j['meshes'][0];p=m['primitives'][1];b=p['attributes']
    P=g.get(b['POSITION']).astype(float);N=g.get(b['NORMAL']).astype(float)
    F=g.get(p['indices']).reshape(-1,3)
    gr=list(islands(P,F))
    uv=g.get(b['TEXCOORD_0']).astype(float)
    J=g.get(b['JOINTS_0']);W=g.get(b['WEIGHTS_0'])
    tag=np.zeros(len(P),int)
    for i,a in enumerate(gr):tag[a]=i
    assert len(gr)==46 and len(gr[33])==251
    # Drop old helm, vents and round shoulder caps.
    remove=[1,4,5,8,15,16,17,18,19,23,24,25,26,27,31,33,34,0,6,7,10,35,36,37,38]
    kept=F[~np.isin(tag[F[:,0]],remove)]
    used,inv=np.unique(kept.ravel(),return_inverse=True)
    parts=[(P[used],N[used],uv[used],J[used],W[used],inv.reshape(-1,3))]
    def emit(v,faces,ink,shade,bone=2,norm=None):
        v=np.asarray(v,float).reshape(-1,3);faces=np.asarray(faces,int).reshape(-1,3)
        if norm is None:
            a,b1,c=v[faces].transpose(1,0,2)
            fn=unit(np.cross(b1-a,c-a));norm=np.zeros_like(v)
            for k in range(3):np.add.at(norm,faces[:,k],fn)
            norm=unit(norm)
        else:norm=norm.reshape(-1,3)
        jj,ww=([2,0,0,0],[1,0,0,0]) if bone==2 else ([bone,1,0,0],[.55,.45,0,0])
        sh=np.broadcast_to(np.array(shade).ravel(),len(v))
        ink=np.broadcast_to(np.array(ink).ravel(),len(faces))
        for col in np.unique(ink):
            ids,back=np.unique(faces[ink==col].ravel(),return_inverse=True)
            tex=np.c_[np.full(len(ids),(col+.5)/12),sh[ids]]
            parts.append((v[ids],norm[ids],tex,np.tile(jj,(len(ids),1)),np.tile(ww,(len(ids),1)),back.reshape(-1,3)))
    def loft(rows,col=5,shade=.21,bone=2,ends=True):
        rows=np.array(rows)
        h,n,_=rows.shape
        grid=np.arange(h*n).reshape(h,n)
        a=grid[:-1];b_=np.roll(a,-1,1)
        triangles=np.stack([a,b_,a+n,b_,b_+n,a+n],-1).reshape(-1,3)
        colors=np.repeat(np.broadcast_to(col,(h-1,n)).ravel(),2)
        sh=np.broadcast_to(shade,(h,n)).ravel()
        if ends:
            for q in (grid[0,::-1],grid[-1]):
                triangles=np.vstack([triangles,np.c_[np.full(n-2,q[0]),q[1:-1],q[2:]]])
                colors=np.r_[colors,np.full(n-2,colors[0 if q[0]<n else -1])]
        emit(rows,triangles,colors,sh,bone)
    # Helmet profile. Nose projection, black recessed eye slit and pitched peak.
    a=np.arange(36)*tau/36
    s=np.sin(a);c=np.cos(a);front=c.clip(0)
    def circ(y,rx,rz,zc,tip=0,dip=0,power=5):
        return np.stack((rx*s,y+dip*front**3,zc+rz*c+tip*front**power),1)
    def stack(profile,color=5):
        rows=[circ(*r[:-1]) for r in profile]
        loft(rows,color,np.array([r[-1] for r in profile])[:,None])
    # A single curved shell, with a tucked nape.
    stack([(19.94,2.38,2.67,.04,.05,.22,.68),(20.12,2.82,3.04,-.01,.12,.19,.49),
                                (20.55,3.14,3.36,-.03,.22,.07,.38),(21.72,3.57,3.94,-.07,.23,0,.29),
                                (23.5,4.14,4.35,-.09,.21,0,.19),(25.2,4.37,4.43,-.14,.20,0,.24),
                                (26.86,4.43,4.39,-.18,.24,0,.18),(28.26,4.31,4.23,-.22,.39,0,.15),
                                (29.53,3.92,3.92,-.21,.36,0,.14),(30.61,3.30,3.39,-.19,.24,0,.18),
                                (31.46,2.46,2.58,-.16,.11,0,.16),(32.04,1.31,1.45,-.18,0,0,.16),
                                (32.27,.32,.43,-.18,0,0,.2)])
    # Swept lower faceplate with raised central keel and a pair of pierced cheeks.
    ang=np.linspace(-1.51,1.51,41)
    side=np.sin(ang);f=np.cos(ang)
    def plate(y,r,depth,tip,lift):
        return np.c_[r*side,y+lift*f**2,.38+depth*f+tip*f**8+.22*np.exp(-(ang/.10)**2)]
    rows=[];sh=[]
    for y,r,d,t,l,k in [
    (21.9,3.12,2.95,.29,-1.34,.73),(21.94,3.47,3.11,.69,-1.31,.51),
    (22.12,3.65,3.35,.88,-1.26,.28),(22.78,3.9,3.8,1.03,-1.26,.21),
    (23.26,4.04,4.05,1.08,-1.22,.18),(24.14,4.23,4.30,1.27,-.99,.18),
    (24.82,4.41,4.45,1.47,-.64,.17),(25.16,4.49,4.53,1.56,-.39,.2),
    (25.42,4.54,4.59,1.58,-.29,.16),(25.56,4.51,4.53,1.53,-.30,.17),
    (25.57,4.39,4.15,.85,-.37,.35),(25.56,4.24,3.56,.67,-.39,.66)]:
        rows.append(plate(y,r,d,t,l));sh.append(k)
    rows=np.stack(rows);h,n,_=rows.shape
    # Return side edges into the shell at the hinge.
    rows[:,:,0]*=1-.092*smooth(1.34,1.51,abs(ang))
    faces=[];ink=[]
    # Recessed slots cut into the plate, with a bevel and a dark inner wall.
    vv=list(rows.reshape(-1,3));shade=list(np.repeat(sh,n))
    for r in range(h-1):
        for col in range(n-1):
            if r in (4,5) and (12<=col<18 or 22<=col<28):continue
            q=r*n+col
            faces.extend([[q,q+1,q+n],[q+1,q+n+1,q+n]])
            color=9 if r in (7,8,9) else 5
            ink.extend([color]*2)
    for sign in [-1,1]:
        for num in range(3):
            k=20+sign*(3+num*2)
            start=5*n+k
            loop=np.array([-n-1,-n,-n+1,1,n+1,n,n-1,-1])+start
            dx=unit(rows[5,k+1]-rows[5,k-1])
            dy=unit(rows[6,k]-rows[4,k])
            dz=unit(np.cross(dx,dy))
            p0,p1,p2=rows[4:7,k]
            for width,rad,depth,col,tone in [(.161,.89,0,5,.22),(.125,.853,.048,5,.51),(.104,.832,.18,6,.83)]:
                nxt=np.arange(len(vv),len(vv)+8)
                for u,v in [(-.74,-.88),(0,-1),(.74,-.88),(1,0),(.74,.88),(0,1),(-.74,.88),(-1,0)]:
                    a=v*rad*(1-.056*num)+.048*num
                    mid=p1+(p2-p1)*a if a>0 else p1+(p1-p0)*a
                    vv.append(mid+dx*(u*width)-dz*depth)
                    shade.append(tone)
                for i in range(8):
                    l=(i+1)%8
                    faces.extend([[loop[i],loop[l],nxt[i]],[loop[l],nxt[l],nxt[i]]])
                    ink.extend([col,col])
                loop=nxt
            center=len(vv)
            vv.append(p1-.205*dz);shade.append(.85)
            for i in range(8):
                faces.append([loop[i],loop[(i+1)%8],center]);ink.append(6)
    emit(vv,faces,ink,shade)
    # Dark eyeslit wrapping from temple to temple, under a narrow brim.
    def arc(y,rx,rz,tip,dip):
        return np.c_[rx*side,y+dip*f**2,.23+rz*f+tip*f**6]
    def openarc(values,col):
        rows=np.stack([arc(*row[:-1]) for row in values])
        rows[:,:,0]*=1-.055*smooth(1.21,1.51,abs(ang))
        ids=np.arange(len(rows)*n).reshape(-1,n)
        q=ids[:-1,:-1].ravel()
        emit(rows,np.stack([q,q+1,q+n,q+1,q+n+1,q+n],-1),col,np.repeat([v[-1] for v in values],n))
    openarc([(24.92,4.22,4.03,.74,-.31,.66),(25.20,4.48,4.33,.93,-.33,.72),(26.87,4.48,4.4,.95,-.53,.76),(27.45,4.12,4,.65,-.42,.64)],6)
    openarc([(26.8,4.18,3.84,.61,-.58,.85),(26.95,4.75,4.71,1.52,-.55,.63),
                                        (27.12,4.86,4.86,1.67,-.51,.21),(27.36,4.79,4.76,1.68,-.44,.14),
                                        (28.05,4.49,4.53,1.05,-.27,.19),(28.7,4.19,4.22,.70,-.16,.14),
                                        (29.2,3.95,3.93,.32,-.03,.18),(29.45,3.82,3.56,.15,0,.25)],5)
    # Raised rivets, circular visor pivots and a fine crest.
    def oval(center,radii,ink=9,bone=2,n=12):
        q=np.arange(n)*tau/n
        rows=[]
        for t in np.linspace(-1.48,1.48,7):
            rows.append(center+np.c_[np.sin(q)*cos(t),np.full(n,sin(t)),np.cos(q)*cos(t)]*radii)
        loft(rows,ink,.19,bone)
    for sign in (-1,1):
        oval([sign*4.31,26.06,.33],[.38,1.14,1.04],5)
        oval([sign*4.60,26.06,.36],[.29,.69,.69],9)
        oval([sign*4.83,26.06,.36],[.18,.38,.38],4)
        oval([sign*4.955,26.06,.36],[.115,.20,.20],9,n=10)
    # Low crest follows the dome and supports the plume at its base.
    profile=np.array([[28.22,5.12,.12],[28.84,4.52,.29],[29.77,3.98,.33],
                                                                            [30.74,3.27,.41],[31.56,2.4,.51],[32.21,1.28,.6],[32.54,.12,.61],
                                                                            [32.44,-1.23,.49],[31.89,-2.62,.39],[31.04,-3.61,.3],[30.1,-4.04,.13]])
    q=np.arange(10)*tau/10
    path=unit(np.gradient(profile[:,:2],axis=0))
    ridge=[]
    for (y,z,r),(dy,dz) in zip(profile,path):
        ridge.append(np.c_[r*np.sin(q)*.7,y-r*dz*np.cos(q)*.7,z+r*dy*np.cos(q)*.7])
    loft(ridge,5,.13)
    # A domed pauldron above two flared lames. Each plate moves as one part.
    for sg,bone in [(-1,7),(1,4)]:
        q=np.arange(22)*tau/22
        def shoulder(prof):
            rr=[]
            for height,rx,rz,xc,slant,ink,shade in prof:
                rr.append(np.c_[sg*xc+rx*np.sin(q),height-sg*slant*np.sin(q)-.18*min(1.,rx/2)**2*np.cos(q)**2,-.18+rz*np.cos(q)])
            loft(rr,np.array([a[-2] for a in prof[:-1]])[:,None],np.array([a[-1] for a in prof])[:,None],bone)
        for i in [1,0]:
            y0=16.48-i*1.04;xc=5.54+i*.25
            shoulder([(y0-.18,1.74,2.17,xc,.92,4,.79),(y0-.065,2.14,2.61,xc,.93,5,.59),
                                                    (y0+.13,2.21,2.67,xc,.93,5,.24),(y0+.82,2.1,2.57,xc-.16,.92,5,.19),
                                                    (y0+1.67,1.87,2.32,xc-.29,.86,5,.45),(y0+1.83,1.62,2.01,xc-.33,.74,5,.79)])
        shoulder([(17.33,2.01,2.43,5.44,1.19,4,.75),(17.51,2.62,2.92,5.44,1.21,9,.42),
                                            (17.64,2.72,3.03,5.43,1.2,9,.18),(17.79,2.68,3.01,5.42,1.19,5,.25),
                                            (18.27,2.59,2.96,5.31,1.09,5,.21),(19.32,2.35,2.74,5.23,.88,5,.17),
                                            (20.36,1.91,2.28,5.05,.57,5,.13),(21.03,1.35,1.60,4.93,.36,5,.16),
                                            (21.37,.79,.96,4.92,.17,5,.15),(21.52,.11,.14,4.86,.017,5,.14)])
        oval([sg*5.87,18.16,2.76],[.155,.14,.155],9,bone,10)
    # Join without touching the old rig, animations, cloth or shield.
    def saveprim(p0,parts0):
        at=p0['attributes']
        ids=[];count=0
        for elem in parts0:
            ids.append(count+elem[5]);count+=len(elem[0])
        assert count<65535
        tris=np.vstack(ids)
        V=np.concatenate([q_[0] for q_ in parts0]).astype('f')
        t=V[tris];area=np.linalg.norm(np.cross(t[:,0]-t[:,1],t[:,0]-t[:,2]),axis=1)
        tris=tris[area>1e-8]
        p0['indices']=g.add(tris.ravel()[:,None].astype('uint16'),'SCALAR',34963)
        for k,key in enumerate(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']):
            val=np.concatenate([q_[k] for q_ in parts0])
            assert np.isfinite(val).all()
            if k==4:assert np.allclose(val.sum(1),1)
            if k==1:assert np.all(np.linalg.norm(val,axis=1)>.9)
            at[key]=g.add(val.astype(g.get(at[key]).dtype),j['accessors'][at[key]]['type'],34962,k==0)
    saveprim(p,parts)
    j['materials'][1]['pbrMetallicRoughness'].update(roughnessFactor=.417,metallicFactor=.48)
    # Give the plume a narrower tip and more of a trailing curve.
    cloth=m['primitives'][0];cp=cloth['attributes']
    U=g.get(cp['POSITION'])
    mask=U[:,1]>25.
    x,y,z=U[mask].T
    sy=smooth(34.5,26.29,y)*smooth(-5.,-7.5,z)
    x=x*(1-.18*sy);z=z+.51*sy
    U[mask]=np.c_[x,y+.37*sy,z]
    # Let the tassets follow the hip. The belt remains clear on high steps.
    L=g.get(cp['JOINTS_0']);D=g.get(cp['WEIGHTS_0'])
    face=g.get(cloth['indices']).reshape(-1,3)
    clothgroups=list(islands(U,face))
    tagcloth=np.zeros(len(U),int)
    for k,ix in enumerate(clothgroups):tagcloth[ix]=k
    assert len(clothgroups)==43
    x,y,z=U.T
    tassets=np.isin(tagcloth,[6,7,14,15,30,31,35,36])
    coat=tagcloth==19
    ids=np.where((coat|tassets)&(y<11.85))[0]
    influence=.36+.14*smooth(1.7,4.,abs(x[ids]))
    weights=np.zeros((len(ids),16))
    for k in range(4):np.add.at(weights,(np.arange(len(ids)),L[ids,k]),D[ids,k]*influence)
    weights[:,0]+=1-influence
    order=np.argsort(-weights,axis=1)[:,:4]
    val=np.take_along_axis(weights,order,axis=1)
    L[ids]=order
    D[ids]=val/val.sum(1)[:,None]
    inset=np.isin(tagcloth,[13,32])*smooth(6.6,9.5,y)
    x-=.125*x*inset
    z-=.19*(z+.54)*inset
    # Tuck the upper front of the thighs inside the surcoat.
    hold=np.isin(tagcloth,[13,32])*smooth(6.7,8.9,y)*smooth(-.8,.85,z)*.46
    for k in np.flatnonzero(hold>0):
        D[k]*=1-hold[k]
        D[k,np.argmin(L[k])]+=hold[k]
    expand=tassets*smooth(11.9,9.4,y)
    x+=.023*x*expand
    z+=.051*(z+.54)*expand
    cp['WEIGHTS_0']=g.add(D,'VEC4',34962)
    cp['JOINTS_0']=g.add(L,'VEC4',34962)
    cp['POSITION']=g.add(U,'VEC3',34962,True)
    print(name,'tri',sum(len(g.get(q['indices']))//3 for q in m['primitives']))
    return g

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    source, output = map(Path, sys.argv[1:])
    if source.resolve() == output.resolve():
        raise SystemExit("Choose a separate output file.")
    name = SOURCES.get(sha256(source.read_bytes()).hexdigest())
    if not name:
        raise SystemExit("Expected Arthur.glb or Dexter.glb from dev c77095c6.")
    build(name, source).save(output)

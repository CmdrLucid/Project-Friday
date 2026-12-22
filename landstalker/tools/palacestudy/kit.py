"""palace kit study: walls as a 16 px grid (cells from the corner q, rows above the foot k), floors as cells"""
from base import *
import random
from floor import cell,MASK
def wcell(r,c,side,q,k):   # one 16 x 16 wall tile, unfolded; c = (x, y, z) first floor cell in the corner
    x,y,z=c; key=(r,c,side,q,k)
    if key not in _w:
        a=(x+q,y) if side=='R' else (x,y+q); im=unfold(r,a[0],a[1],side,16,16*(k+1),z); _w[key]=im.crop((0,0,16,16))
    return _w[key]
_w={}
C131=(6,6,2);C132=(17,17,2);C128=(17,17,2);C129=(3,3,0);C137=(6,6,5);C126=(6,8,7);C130=(25,11,0);C136=(6,6,2);C117=(4,3,0);C124=(4,9,4)
S={ 'R':dict(pcap=[(131,C131,0,4)],pil=[(131,C131,0,3),(131,C131,0,2),(131,C131,0,1),(131,C131,5,2),(131,C131,3,3)],pfoot=[(131,C131,0,0),(131,C131,5,0)],
  bcap=[(131,C131,1,4),(131,C131,2,4),(136,C136,3,4),(136,C136,4,4)],br=[(131,C131,1,3),(131,C131,1,2),(131,C131,2,2),(131,C131,4,3),(131,C131,6,3),(131,C131,6,2),(131,C131,7,2),(136,C136,3,2),(136,C136,4,2),(136,C136,7,2)],bfoot=[(131,C131,1,0),(131,C131,2,0),(129,C129,2,0),(129,C129,1,0)],
  orn=[(131,C131,1,1)],skull=(132,C132,1,2),demon=(128,C128,1,0),door=(126,C126,None,0)),
 'L':dict(pcap=[(131,C131,0,4)],pil=[(131,C131,0,3),(131,C131,0,2),(131,C131,0,1),(131,C131,4,2),(131,C131,7,3)],pfoot=[(131,C131,0,0),(131,C131,4,0),(131,C131,7,0)],
  bcap=[(131,C131,1,4),(131,C131,2,4),(131,C131,3,4),(131,C131,5,4)],br=[(131,C131,1,3),(131,C131,2,3),(131,C131,3,3),(131,C131,1,2),(131,C131,2,2),(131,C131,8,2),(131,C131,9,3),(131,C131,9,2),(131,C131,10,2),(136,C136,2,3),(136,C136,2,2)],bfoot=[(131,C131,1,0),(131,C131,2,0),(131,C131,3,0),(131,C131,9,0)],
  orn=[(131,C131,1,1)],skull=(132,C132,1,2),demon=(128,C128,1,0),door=(137,C137,None,0))}
def wall(side,n,h,parts,seed=1):
    """parts: {q: 'p'} pillars, ('skull',q), ('demon',q), ('orn',q0,q1,k), ('door',q); -> {(q,k): tile}"""
    R=random.Random(seed); K=S[side]; g={}
    g0=lambda t: wcell(t[0],t[1],side,t[2],t[3])
    pil={p[1] for p in parts if p[0]=='p'}
    for q in range(n):
        last=None
        for k in range(h):
            if q in pil: g[q,k]=g0(K['pfoot'][q%len(K['pfoot'])] if k==0 else K['pcap'][0] if k==h-1 else K['pil'][(k+q)%3])
            else:
                L=K['bfoot'] if k==0 else K['bcap'] if k==h-1 else K['br']; i=R.randrange(len(L)); 
                if i==last and len(L)>1: i=(i+1)%len(L)
                last=i; g[q,k]=g0(L[i])
    for p in parts:
        if p[0]=='skull':
            r,c,q0,k0=K['skull']; b=p[2] if len(p)>2 else h-3
            for a in range(2):
                for k in range(2): g[p[1]+a,b+k]=wcell(r,c,side,q0+a,k0+k)
        elif p[0]=='demon':
            r,c,q0,k0=K['demon']; b=p[2] if len(p)>2 else h-5
            for a in range(5):
                for k in range(5): g[p[1]+a,b+k]=wcell(r,c,side,q0+a,k)
        elif p[0]=='orn':
            for q in range(p[1],p[2]+1): g[q,p[3]]=g0(K['orn'][0])
        elif p[0]=='door':
            r,c,q0,k0,w,rows,top=DOOR[side]
            for a in range(w):
                for k in range(rows): g[p[1]+a,k]=wcell(r,c,side,q0+a,k0+k)
                if top and (p[1]+a,rows) in g:   # the lintel's upper edge reaches a few px into the next row
                    t=g[p[1]+a,rows].copy(); o=wcell(r,c,side,q0+a,k0+rows); t.paste(o.crop((0,16-top,16,16)),(0,16-top)); g[p[1]+a,rows]=t
    return g
DOOR={'R':(126,C126,1,0,4,3,2),'L':(130,C130,2,2,3,4,0)}
class Pic:
    def __init__(s,W,H,ox,oy,bg=(0,0,0)): s.im=Image.new('RGB',(W,H),bg); s.ox,s.oy=ox,oy; s.p=s.im.load(); s.W,s.H=W,H
    def put(s,u,v,c):
        u-=s.ox; v-=s.oy
        if 0<=u<s.W and 0<=v<s.H: s.p[u,v]=c
    def wall(s,x,y,z,side,g):
        for (q,k),t in g.items():
            for a in range(16):
                c=q*16+(a if side=='R' else 15-a)
                for b in range(16):
                    u=16*(x-y)+(c if side=='R' else -1-c); v=8*(x+y)-16*z+c//2-1-(k*16+15-b); s.put(u,v,t.getpixel((a,b)))
    def cell(s,x,y,z,c):
        for (u,v),p in zip(MASK,c): s.put(16*(x-y)-16+u,8*(x+y)-16*z+v,p)

TORCH={}
def torch(kind):
    if kind=='iron_R':
        c,_=crop(92,'FG',24,19); sp={27:(5,7),28:(4,8),29:(4,8),30:(3,9),31:(3,9),32:(3,9),33:(3,11),34:(2,11),35:(2,11),36:(3,11),37:(4,11),38:(5,10)}; o=(12,0)
    elif kind=='iron_L':
        c,_=crop(92,'FG',20,24); sp={18:(9,9),19:(8,10),20:(7,11),21:(7,11),22:(6,12),23:(6,12),24:(5,12),25:(4,13),26:(4,13),27:(4,13),28:(4,12),29:(4,12),30:(5,11)}; o=(12,0)
    if kind[:4]=='iron': px={(x+o[0],y):c.getpixel((x+o[0],y)) for y,(a,b) in sp.items() for x in range(a,b+1)}
    else:
        c,_=crop(28,'FG',12,13); T={(216,36,0),(216,180,36),(216,216,216),(144,72,0),(180,144,0)}
        m={(x,y) for y in range(24,43) for x in range(16,28) if c.getpixel((x,y)) in T}; big=set(); st=[(20,29)]
        while st:
            q=st.pop()
            if q in big or q not in m: continue
            big.add(q); st+=[(q[0]+i,q[1]+j) for i in (-1,0,1) for j in (-1,0,1)]
        for y in range(24,43):   # black between and around the gold
            for x in range(16,28):
                if (x,y) not in big and c.getpixel((x,y))==(0,0,0) and y>31 and sum((x+i,y+j) in big for i,j in ((1,0),(-1,0),(0,1),(0,-1)))>=1: big.add((x,y))
        px={q:c.getpixel(q) for q in big}
    x0=min(q[0] for q in px); x1=max(q[0] for q in px); y1=max(q[1] for q in px); mx=(x0+x1+1)//2
    px={(x-mx,y-y1):v for (x,y),v in px.items()}
    return {(-x-1,y):v for (x,y),v in px.items()} if kind=='gold_R' else px
def put_torch(P,x,y,z,side,q,k,kind):   # middle of wall cell q (from the corner), its foot at k rows
    c=q*16+8; u=16*(x-y)+(c if side=='R' else -c); v=8*(x+y)-16*z+c//2-16*k
    for (a,b),p in torch(kind+'_'+side).items(): P.put(u+a,v+b,p)
def fc(r,x,y): return cell(r,x,y,hm(r)[(x,y)]>>8&15)
def ring(x0,y0,x1,y1):   # gold ornament in any size: nested rings of 126 (17..21, 12..16)
    ex={};X=[18,19,22]
    A=lambda i,n:0 if i==0 else 4 if i==n else 2
    F={}
    n,m=x1-x0,y1-y0
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            i,j=x-x0,y-y0; d=min(i,j,n-i,m-j)
            ii=0 if i==d else 4 if i==n-d else 2; jj=0 if j==d else 4 if j==m-d else 2
            if d and False: pass
            F[x,y]=(ii,jj,d,n-2*d,m-2*d)
    return F

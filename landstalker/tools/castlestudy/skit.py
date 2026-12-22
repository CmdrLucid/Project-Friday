"""Mercator castle study: hall wall (arches) and stone wall in any size. Everything in UNFOLDED wall space (column along the wall, row above the foot line)."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','palacestudy'))
from u1 import *
import random
from floor import cell,MASK
from kit import Pic
_t={}
def tile(r,c,side,q,k):
    key=(r,c,side,q,k)
    if key not in _t:
        x,y,z=c; a=(x+q,y) if side=='R' else (x,y+q); im=unfold(r,a[0],a[1],side,16,16*(k+1),z); _t[key]=im.crop((0,0,16,16))
    return _t[key]
def rect(r,c,side,q0,px0,w,row0,h):
    """free rectangle of a wall: w columns from pixel px0 (counted left to right in the unfolded picture whose first cell is q0 .. ), rows row0 .. row0+h-1 above the foot"""
    x,y,z=c; n=(px0+w)//16+2; H=row0+h
    if side=='R': im=unfold(r,x+q0,y,side,n*16,H,z)
    else: im=unfold(r,x,y+q0-n+1,side,n*16,H,z)
    return im.crop((px0,0,px0+w,h))
C59=(6,8,6);C88=(4,3,1);C94=(3,3,2);C86=(1,17,0);C85=(1,1,0);C97=(2,2,0);C94R=(4,3,2)
# hall: column kinds P pillar, l arch left end, m middle, r arch right end; rows k 0..3 from the foot, frieze
HALL={'R':{'P':[(88,C88,3,k+1) for k in range(4)],'l':[(59,C59,12,k+1) for k in range(4)],'m':[(59,C59,13,k+1) for k in range(4)],'r':[(59,C59,17,k+1) for k in range(4)],'f':[(59,C59,13,5)]},
      'L':{'P':[(94,C94,6,k) for k in range(4)],'l':[(94,C94,8,k) for k in range(4)],'m':[(94,C94,7,k) for k in range(4)],'r':[(94,C94,7,k) for k in range(4)],'f':[(94,C94,7,4)]}}
def hall(side,n,h,pil):
    """pil: set of pillar cells; between them one arch each"""
    K=HALL[side]; g={}; g0=lambda t:tile(t[0],t[1],side,t[2],t[3])
    for q in range(n):
        if q in pil: kd='P'
        else:
            a=(q==0 or q-1 in pil); b=(q==n-1 or q+1 in pil)   # nearer / farther end; left in the picture = nearer the corner on the right wall
            if side=='L': a,b=b,a
            kd='l' if a and not b else 'r' if b and not a else 'm'
            if side=='L' and kd!='l': kd='r' if q+2 in pil or q+2==n else 'm'   # left wall: the arch's left corner reaches a few px into the next tile = 'r'; every further one is the straight middle
        for k in range(h):
            if k==h-1: g[q,k]=g0(K['f'][0])
            else: g[q,k]=g0(K[kd][0 if k==0 else 3 if k==h-2 else 1 if k==1 else 2])
            if side=='L' and kd=='m' and k==h-2:   # no original tile without the corner: its straight right half twice
                t=g[q,k].copy(); t.paste(t.crop((8,0,16,16)),(0,0)); g[q,k]=t
    return g

def diff(side,win,plain,rows,h0=0):
    """a part = the pixels of tiles `win` that differ from the plain tiles behind (both lists column by column [(room, corner, q, k) ...] rows from below) -> {(px, row above foot): colour}; columns left to right"""
    out={}
    for a,(cw,cp) in enumerate(zip(win,plain)):
        for b in range(rows):
            A=tile(cw[0],cw[1],side,cw[2],cw[3]+b); B=tile(cp[0],cp[1],side,cp[2],cp[3]+b)
            for y in range(16):
                for x in range(16):
                    if A.getpixel((x,y))!=B.getpixel((x,y)): out[a*16+x,b*16+15-y]=A.getpixel((x,y))
    return out
def boxed(im,row0): return {(x,row0+im.size[1]-1-y):im.getpixel((x,y)) for x in range(im.size[0]) for y in range(im.size[1])}
def shift(px):   # -> left edge 0, lowest row 0
    x0=min(p[0] for p in px); y0=min(p[1] for p in px); return {(x-x0,y-y0):c for (x,y),c in px.items()}
def big(px):   # the biggest connected group
    left=set(px); best=set()
    while left:
        st=[left.pop()]; g=set(st)
        while st:
            x,y=st.pop()
            for i in (-1,0,1):
                for j in (-1,0,1):
                    q=(x+i,y+j)
                    if q in left: left.discard(q); g.add(q); st.append(q)
        if len(g)>len(best): best=g
    return {p:px[p] for p in best}
def put(P,x,y,z,side,q0,row0,px,w=None):
    """part on the wall: its left picture edge at pixel column c0 = 16*q0 (right wall) / its right edge there (left wall: columns count from the corner)"""
    W=max(p[0] for p in px)+1
    for (a,b),c in px.items():
        col=q0+a if side=='R' else q0+W-1-a
        u=16*(x-y)+(col if side=='R' else -1-col); v=8*(x+y)-16*z+col//2-1-(row0+b); P.put(u,v,c)
KEY=(60,0,60); _f={}
def fgimg(r):
    if r not in _f:
        s=roomkit.Src.get(rom,r); W,H,rgb,(ox,oy)=roomkit.render(rom,{'BG':{},'FG':{k:[(r,v,False)] for k,v in s.arr['FG'].items()}},backdrop=KEY); _f[r]=(Image.frombytes('RGB',(W,H),rgb),ox,oy)
    return _f[r]
def group(r,U,V):
    """connected group of the furniture layer at an absolute point -> {(U, V): colour}"""
    im,ox,oy=fgimg(r); g={}; st=[(U-ox,V-oy)]
    while st:
        x,y=st.pop()
        if (x+ox,y+oy) in g or not(0<=x<im.size[0] and 0<=y<im.size[1]) or im.getpixel((x,y))==KEY: continue
        g[x+ox,y+oy]=im.getpixel((x,y)); st+=[(x+i,y+j) for i in(-1,0,1) for j in(-1,0,1)]
    return g
def onwall(px,side,x,y,z):
    """group -> unfolded wall space of the wall whose corner cell is x, y, z: {(column from the picture's left, row above the foot)}"""
    o={}
    for (U,V),c in px.items():
        a=U-1184-16*(x-y); col=a if side=='R' else -1-a; row=8*(x+y)-16*z+192+col//2-1-V; o[a,row]=c
    return shift(o)
BR={'R':{'cap':(67,(3,1,0),2,4),'br':[(67,(3,1,0),0,3)]*7+[(67,(3,1,0),0,1),(67,(3,1,0),3,0),(67,(3,1,0),4,2)],'top':(67,(3,1,0),2,5)},'L':{'cap':(67,(3,1,0),6,4),'br':[(67,(3,1,0),0,3)]*6+[(67,(3,1,0),4,3)],'top':(67,(3,1,0),6,5)}}
def stone(side,n,h,seed=1):
    K=BR[side]; R=random.Random(seed); g={}
    for q in range(n):
        for k in range(h): t=K['cap'] if k==h-1 else R.choice(K['br']); g[q,k]=tile(t[0],t[1],side,t[2],t[3])
    return g
# doors as tiles
def hdoor(g,side,q):
    L=[(59,C59,a,1) for a in (24,25,26,5)] if side=='R' else [(85,C85,a,0) for a in (2,3,4,5)]
    for a,t in enumerate(L):
        for k in range(4): g[q+a,k]=tile(t[0],t[1],side,t[2],t[3]+k)
def wdoor(g,side,q):
    for a in range(2):
        for k in range(4): g[q+a,k]=tile(78,(5,5,0),side,(6 if side=='R' else 7)+a,k)

def ohneteppich(px):   # the red carpet of the source room seen under a table goes (each column from below up to the first other colour)
    o=dict(px); rot=lambda c:c[0]>90 and c[1]<90 and c[2]<90 and c[0]>c[1]*2
    for U in {p[0] for p in px}:
        for V in sorted((p[1] for p in px if p[0]==U),reverse=True):
            if rot(o[U,V]): del o[U,V]
            else: break
        L=[p for p in o if p[0]==U]
        if L:
            lo=max(p[1] for p in L)
            for p in L:
                if p[1]>lo-12 and rot(o[p]) and o[p][0]>140: del o[p]
    return o
def haeufig(r,z,n=1):   # the plain floor cell of a room = the most frequent one
    from collections import Counter
    return [c for c,_ in Counter(cell(r,x,y,z) for (x,y),v in hm(r).items() if v!=0x4000 and v&0xf000==0 and v>>8&15==z and sum(map(sum,cell(r,x,y,z)))>4000).most_common(n)]

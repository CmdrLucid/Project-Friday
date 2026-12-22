"""Cut one piece of furniture out of the finished room picture and complete what stands in front of it.
Pieces are {(U, V): colour} in absolute points (as skit.group). Iso boxes: front bottom corner F, a cells to the right (up), b cells to the left (up), height h px."""
from skit import *
def black(c): return max(c)<24
class C(tuple):   # a colour that knows where it comes from (room, U, V): kit_castle.py exports the places, never the colours
    src=None
def at(r,U,V):
    im,ox,oy=room(r); x,y=U-ox,V-oy
    if not (0<=x<im.size[0] and 0<=y<im.size[1]): return (0,0,0)
    c=C(im.getpixel((x,y))); c.src=(r,U,V); return c
def wallpx(r,c,side,q,k,col,row):   # pixel (col, row from the top) of the wall tile q, k of a room (skit.tile), with its place
    x,y,z=c; X,Y=(x+q,y) if side=='R' else (x,y+q); n=col if side=='R' else 15-col
    return at(r,16*(X-Y)+1184+(n if side=='R' else -1-n),8*(X+Y)-16*z+192+n//2-1-(16*k+15-row))
def span(F,a,b,h):
    """column -> (top row, bottom row) of the box outline"""
    U,V=F; o={}; UL=U-16*b; UB=UL+16*a; vl=V-8*b
    for u in range(UL,U+16*a):
        bot=V-(U-1-u)//2 if u<U else V-(u-U)//2
        top=vl-h-(u-UL)//2 if u<UB else vl-h-(UB-1-UL)//2+(u-UB)//2
        o[u]=(top,bot)
    return o
def box(r,F,a,b,h,fit=3):
    """pixels of the box; the corner and the height are fitted by the share of black outline points (printed)"""
    best=None
    for du in range(-fit,fit+1):
        for dv in range(-fit,fit+1):
            for dh in range(-fit,fit+1):
                s=span((F[0]+du,F[1]+dv),a,b,h+dh); n=sum(black(at(r,u,t))+black(at(r,u,v)) for u,(t,v) in s.items()); k=(n,-abs(du)-abs(dv)-abs(dh))
                if best is None or k>best[0]: best=(k,s,(F[0]+du,F[1]+dv),h+dh)
    k,s,f_,h_=best; print('  box room',r,'corner',f_,'h',h_,'black outline %d%%'%(100*k[0]/(2*len(s))))
    return {(u,v):at(r,u,v) for u,(t,w) in s.items() for v in range(t,w+1)}
def inside(P,x,y):
    c=False; j=len(P)-1
    for i in range(len(P)):
        (a,b),(d,e)=P[i],P[j]
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
        j=i
    return c
def poly(r,P): return {(u,v):at(r,u,v) for u in range(min(p[0] for p in P),max(p[0] for p in P)+1) for v in range(min(p[1] for p in P),max(p[1] for p in P)+1) if inside(P,u+.01,v+.01)}
HALL_BG={(108,0,0),(108,108,72),(144,144,108),(72,72,36),(36,36,0),(180,36,36),(252,72,72),(144,180,252),(108,144,216)}   # hall wall, floor, carpet, window glass
STONE_BG={(36,36,36),(72,72,36),(108,108,72),(144,144,108),(36,36,0)}
LIGHT={(108,108,72),(144,144,108),(180,36,36),(252,72,72),(108,0,0)}   # zone of a gold rim: its dark points are the wall's shadow colours too
def free(px,bg=HALL_BG,zone=None):
    """take the background colours away from the rim inwards (stops at the black outline and at every other colour), then the loose black lines of the wall behind"""
    o=dict(px); N4=((1,0),(-1,0),(0,1),(0,-1)); st=[p for p in px if any((p[0]+i,p[1]+j) not in px for i,j in N4)]
    while st:
        p=st.pop()
        if p not in o or o[p] not in (LIGHT if zone and inside(zone,p[0]+.01,p[1]+.01) else bg): continue
        del o[p]; st+=[(p[0]+i,p[1]+j) for i,j in N4]
    st=list(o)
    loose=[p for p in o if black(o[p]) and not any(not black(o.get((p[0]+i,p[1]+j),(0,0,0))) for i in(-1,0,1) for j in(-1,0,1))]
    L=set(loose); st=[p for p in L if any((p[0]+i,p[1]+j) not in o for i,j in N4)]
    while st:
        p=st.pop()
        if p not in o or p not in L: continue
        del o[p]; st+=[(p[0]+i,p[1]+j) for i,j in N4]
    return big(o)
def edge(px,a,b,cut=1,draw=True):
    """straight outer edge from a to b (left to right): takes everything outside away (cut 1: above, -1: below) and draws the black outline on it"""
    o=dict(px)
    for u in range(a[0],b[0]+1):
        v0=a[1]+(b[1]-a[1])*(u-a[0])/max(1,b[0]-a[0]); v0=int(v0+.5)
        for q in [q for q in o if q[0]==u and (q[1]-v0)*cut<0]: del o[q]
        if draw: o[u,v0]=(0,0,0)
    return o
def without(px,P): return {p:c for p,c in px.items() if not inside(P,p[0]+.01,p[1]+.01)}
def ring(px,P,w=6):
    lo=[int(min(p[i] for p in P))-w for i in(0,1)]; hi=[int(max(p[i] for p in P))+w for i in(0,1)]
    return [p for p in px if lo[0]<=p[0]<=hi[0] and lo[1]<=p[1]<=hi[1] and not inside(P,p[0]+.01,p[1]+.01)]
def patch(px,P,src,d,name='',s=4,only=True):
    """fill the hole polygon P from src (a room number or another piece) shifted by d; the exact shift is searched within s px: best agreement of the points around the hole (printed)"""
    get=(lambda u,v:at(src,u,v)) if isinstance(src,int) else (lambda u,v:src.get((u,v)))
    R=ring(px,P); best=max((sum(px[p]==get(p[0]+d[0]+i,p[1]+d[1]+j) for p in R),-abs(i)-abs(j),i,j) for i in range(-s,s+1) for j in range(-s,s+1))
    dx,dy=d[0]+best[2],d[1]+best[3]; print('  patch',name,'shift',(dx,dy),'agrees %d of %d'%(best[0],len(R))); o=dict(px)
    for u in range(int(min(p[0] for p in P)),int(max(p[0] for p in P))+1):
        for v in range(int(min(p[1] for p in P)),int(max(p[1] for p in P))+1):
            if inside(P,u+.01,v+.01) and (not only or (u,v) in px):
                c=get(u+dx,v+dy)
                if c is not None: o[u,v]=c
    return o
def ucut(r,c,sd,q0,n,k0,m,keep,main=True,solid=True,line=True):
    """wall picture cut along its own outline, fit for ANY wall (2026-12-22): cells q0 .. q0 + n - 1, rows k0 .. k0 + m - 1 of the unfolded wall; keep(x, y, colour) = belongs to it (x from the left, y up).
    main: only the biggest connected group; solid: every row / column filled from its first to its last point; line: a closed black outline round it (ours). -> {(x, y): colour} from (0, 0)"""
    A={(a*16+col,b*16+15-row):wallpx(r,c,sd,q0+a if sd=='R' else q0+n-1-a,k0+b,col,row) for a in range(n) for b in range(m) for row in range(16) for col in range(16)}
    K={p for p,v in A.items() if keep(*p,tuple(v))}
    if main:
        left=set(K); best=set()
        while left:
            st=[left.pop()]; g=set(st)
            while st:
                x,y=st.pop()
                for i in(-1,0,1):
                    for j in(-1,0,1):
                        if (x+i,y+j) in left: left.discard((x+i,y+j)); g.add((x+i,y+j)); st.append((x+i,y+j))
            if len(g)>len(best): best=g
        K=best
    if solid:
        for i in(1,0):
            for l in {p[i] for p in K}:
                q=[p[1-i] for p in K if p[i]==l]; K|={(t,l) if i else (l,t) for t in range(min(q),max(q)+1)}
    o={p:A[p] for p in K}
    if line: o.update({(x+i,y+j):(0,0,0) for x,y in K for i,j in((1,0),(-1,0),(0,1),(0,-1)) if (x+i,y+j) not in K})
    x0=min(p[0] for p in o); x0-=x0%2; y0=min(p[1] for p in o); return {(x-x0,y-y0):v for (x,y),v in o.items()}
def rows(P): return lambda x,y,v=None: inside(P,x+.5,y+.5)   # keep = inside a polygon of the unfolded wall
def norm(px):
    x0=min(p[0] for p in px); y0=min(p[1] for p in px); return {(x-x0,y-y0):c for (x,y),c in px.items()}
def show(items,out,z=4,W=1560,ruler=True):
    """sheet of pieces on violet with absolute rulers"""
    L=[]
    for n,px in items:
        x0=min(p[0] for p in px)-2; y0=min(p[1] for p in px)-2; w=max(p[0] for p in px)-x0+3; h=max(p[1] for p in px)-y0+3
        im=Image.new('RGB',(w,h),(120,40,140)); [im.putpixel((u-x0,v-y0),c) for (u,v),c in px.items()]
        o=Image.new('RGB',(w*z+30,h*z+28),(30,30,30)); o.paste(im.resize((w*z,h*z),0),(30,28)); d=ImageDraw.Draw(o); d.text((0,0),n,fill=(255,255,255))
        for u in range((x0+7)//8*8,x0+w,8):
            d.line([((u-x0)*z+30,22),((u-x0)*z+30,28)],fill=(255,255,0))
            if u%16==0: d.text(((u-x0)*z+31,12),str(u),fill=(255,255,0))
        for v in range((y0+7)//8*8,y0+h,8): d.line([(24,(v-y0)*z+28),(30,(v-y0)*z+28)],fill=(0,255,255)); d.text((0,(v-y0)*z+23),str(v),fill=(0,255,255))
        L.append(o)
    X=Y=H=0; P=[]
    for i in L:
        if X and X+i.size[0]>W: X=0; Y+=H+6; H=0
        P.append((X,Y)); X+=i.size[0]+6; H=max(H,i.size[1])
    S=Image.new('RGB',(W,Y+H),(60,60,60)); [S.paste(i,p) for i,p in zip(L,P)]; S.save(out); print(out,S.size)

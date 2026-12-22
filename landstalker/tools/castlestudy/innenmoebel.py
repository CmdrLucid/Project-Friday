"""Furniture of the houses / log houses / shop / church as finished pieces (see README). piece(): iso box + what stands on it, freed from the wall behind by comparing with the plain wall tiles."""
from innen import *
from moebel import rim,fill
def boxpx(r,x,y,b,a,h,fl=0):
    X,Y=x+b,y+a; F=(16*(X-Y)+1184,8*(X+Y)+192-16*fl-1); return {(u,v):at(r,u,v) for u,(t,w) in span(F,a,b,h).items() for v in range(t,w+1)},F
def on_top(r,sn,corner_,F,a,b,h,extra,mn=8,cols=None,also=()):
    """things that stand higher than the box: points above its outline that the plain wall (set sn, corner x, y, z) or a colour of `also` does not show"""
    cx,cy,cz=corner_; U0=16*(cx-cy)+1184; V0=8*(cx+cy)+192-16*cz; o={}; W=set()
    for u,(t,_) in span(F,a,b,h).items():
        if cols and not cols[0]<=u<=cols[1]: continue
        sd='R' if u>=U0 else 'L'; c=u-U0 if sd=='R' else U0-1-u; q=c//16
        for v in range(t-extra,t):
            row=V0+c//2-1-v; k=row//16; p=at(r,u,v); o[u,v]=p
            if k<0 or tuple(p) in also or tuple(p) in wallbg(sn,r,sd,q,min(k,4),c%16 if sd=='R' else 15-c%16,15-row%16): W.add((u,v))
    for g in comps(W):
        if len(g)>=mn or any(q[1]==min(t for t in [span(F,a,b,h)[q[0]][0]-extra]) for q in g):
            for q in g: del o[q]
    keep={}; edge={(u,t) for u,(t,_) in span(F,a,b,h).items()}
    for g in comps(o,True):
        if len(g)>=mn and any((u+i,v+1) in edge for u,v in g for i in(-1,0,1)): keep.update({q:o[q] for q in g})
    return keep
def side_from(px,other,dx,dy,P):   # points in polygon P from another piece (shifted)
    o=dict(px)
    for q in px:
        if inside(P,q[0]+.01,q[1]+.01) and (q[0]+dx,q[1]+dy) in other: o[q]=other[q[0]+dx,q[1]+dy]
    return o
def step(kind,k):
    """one step (2 cells wide) k * 16 px high of the wood (house 646), plank (castle 78) or log (Helga 479) stair: the top part of a tall original step, its lower part repeated every 16 px"""
    r,x,y,h0,fl=dict(wood=(646,5,6,64,0),plank=(78,5,6,64,0),log=(479,8,11,64,3))[kind]; B_,F=boxpx(r,x,y,2,1,h0,fl); s0=span(F,1,2,h0); h=16*k; o={}
    clean=lambda p:p not in B_ or (kind=='log' and tuple(B_[p])[0]>60 and tuple(B_[p])[2]*3<=tuple(B_[p])[0]) or (kind=='plank' and p[0]>=F[0]-20 and p[1]>=s0[p[0]][1]-30)
    for u,(t,b) in span((F[0],F[1]),1,2,h).items():
        for v in range(t,b+1):
            p=(u,v-t+s0[u][0])
            for _ in range(20):
                if p[1]<=s0[u][1]-1 and not clean(p): break
                p=(p[0],p[1]-16)
            o[u,v]=B_[p] if p in B_ else (0,0,0)
    return rim(o,F,1,2,h),F
def flatpoly(r,P,bg): return free(poly(r,P),bg)
def flat(r,x,y,b,a,z):   # b x a floor cells as one picture (a rug, a fire pit)
    X,Y=x+b,y+a; F=(16*(X-Y)+1184,8*(X+Y)+192-16*z-1); return {(u,v):at(r,u,v) for u,(t,w) in span(F,a,b,0).items() for v in range(t,w+1)},F
def lathe_mask(ax,ay,z0,prof,F0):
    """picture points of a body of revolution (axis ax, ay in units, prof [(z, r)]) in room units"""
    import math; m=set()
    for i in range(len(prof)-1):
        (z1,r1),(z2,r2)=prof[i],prof[i+1]; n=max(2,int((z2-z1)*3))
        for k in range(n+1):
            z=z1+(z2-z1)*k/n; r=r1+(r2-r1)*k/n; cu=(ax-ay)+1184; cv=(ax+ay)/2-z0-z+192; ru=r*2**.5; rv=ru/2
            for u in range(int(cu-ru),int(cu+ru)+2):
                d=1-((u+.5-cu)/ru)**2 if ru else -1
                if d>=0:
                    for v in range(int(math.floor(cv-rv*d**.5)),int(math.floor(cv+rv*d**.5))+1): m.add((u,v))
    return m
def pieces():
    M={}
    def add(n,label,r,x,y,b,a,h,fl=0,sn=None,corner_=None,extra=0,**k):
        px,F=boxpx(r,x,y,b,a,h,fl)
        if extra:
            for c,e in (k.pop('spots') if 'spots' in k else [(None,extra)]): px.update(on_top(r,sn,corner_,F,a,b,h,e,cols=c,**k))
        M[n]=[px,F,b,a,h,label,r,x,y,fl]; return M[n]
    H=dict(sn='house_brick'); G=dict(sn='log')
    q=add('hearth','Hearth',698,2,3,1,3,32,corner_=(2,2,0),extra=12,spots=[((1120,1150),12),((1151,1166),12)],**H)
    p=add('oven','Oven with pot',691,1,0,1,3,32,corner_=(1,0,0),extra=14,**H); F=p[1]; p[0]=side_from(p[0],q[0],q[1][0]-F[0],q[1][1]-F[1],[(F[0]-17,F[1]-36),(F[0],F[1]-28),(F[0]+13,F[1]-34),(F[0]+13,F[1]+1),(F[0]-17,F[1]+1)])
    p=add('books_tall_l','Tall bookcase',685,8,9,1,2,64,corner_=(8,8,0),extra=18,spots=[((1150,1176),18)],**H)
    add('books_long_r','Long bookcase',705,21,15,4,1,48,1)
    p=add('drawers_long','Drawers with books',620,5,3,4,1,48,corner_=(2,3,0),extra=20,spots=[((1256,1270),22)],**H); p[0]={(u,v):c for (u,v),c in p[0].items() if u>=1246 or v>=228+abs(u-1206)//2 or (1215<=u<=1227 and v>=226) or (1235<=u and v>=233)}; add('glass_l','Glass cabinet left',722,6,8,1,2,48)
    p=add('counter_wood','Wooden counter',672,9,3,1,9,32); X=boxpx(672,9,8,1,4,32)[0]; B_=p[0]; F=p[1]; o={}   # 4 cells: the front 2, then the back 2 five cells nearer
    for (u,v) in X:
        i=(u-F[0]) if u>=F[0] else 0; o[u,v]=B_[u,v] if u<F[0]+30 and (u,v) in B_ else B_.get((u+80,v-40),X[u,v])
    p[0]=o; p[3]=4; p[8]=8
    add('shelf_log','Log house shelf',593,7,2,2,1,32,corner_=(2,2,0),extra=16,**G); p=add('shelf_log_big','Big log shelf',499,5,3,3,1,48,corner_=(3,3,0),extra=14,**G); p[0]=fill(p[0],[(1249,266),(1263,259),(1263,290),(1249,290)],(0,-8))
    add('shelf_log_l','Log shelf left',604,13,18,1,2,32,corner_=(13,13,0),extra=16,**G)
    p=add('bed_straw','Straw bed',600,17,12,2,3,16,1); p[0]=fill(p[0],[(1277,412),(1297,402),(1297,440),(1277,448)],(-16,8)); add('bed_stone','Stone bed',740,3,3,2,3,16)
    p=add('bunk_log','Bunk bed',604,13,13,3,2,48); p[0]=fill(p[0],[(1220,398),(1236,390),(1236,430),(1220,432)],(-8,4))
    p=add('bench_log','Log bench',526,3,7,1,3,16); p[0]={c:((0,0,0) if tuple(v)[0]>90 and tuple(v)[2]<40 and tuple(v)[1]*2<tuple(v)[0]+20 and c[1]>270 else v) for c,v in p[0].items()}
    p=add('bench_planks','Plank bench',598,20,11,3,1,16); F=p[1]; B_=p[0]; p[0]=rim({(u,v):(B_.get((2*F[0]-1-u,v),c) if u>=F[0] and v>span(F,1,3,16)[2*F[0]-1-u][1]-16 else c) for (u,v),c in B_.items()},F,1,3,16)
    add('table_runner','Table with runner',729,13,18,1,2,16); add('chest_books','Book bench',597,12,19,1,4,16)
    for n,l,*v in(('counter_shop_r','Shop counter 1',695,15,11,6,1),('counter_shop_l','Shop counter 2',678,15,14,1,6),('counter_shop','Shop table',695,14,15,2,6)):
        p=add(n,l,*v,16); us=[c[0] for c in p[0]]; e={min(us),min(us)+1,min(us)+2,max(us),max(us)-1,max(us)-2}; p[0]={c:((0,0,0) if c[0] in e and tuple(w)[2]>tuple(w)[0] else w) for c,w in p[0].items()}
    add('pew','Church pew',613,17,12,7,1,16)
    JAR=[(0,5.0),(2,6.6),(6,8.2),(10,8.6),(14,7.6),(17.5,5.4),(19,5.0),(21,6.0),(23,6.0)]
    p=add('jar_painted','Painted jar',597,18,13,1,1,16); m=lathe_mask(18*16+11,13*16+11,0,JAR,None); p[0]={c:at(597,*c) for c in m}
    add('books_mir_r','Library shelf 1',784,15,2,5,1,80,1); add('books_mir_l','Library shelf 2',784,1,8,1,6,80,1)
    px,F=flat(744,7,8,4,4,0); px={(u,v):(px.get((u,688-v),c) if v>366 or (v>355 and u<1150) or v<344-10 and u>1176 or (u>1215) else c) for (u,v),c in px.items()}; px={(u,v):(px.get((u,688-v),c) if v<334 and u>1176 else c) for (u,v),c in px.items()}; M['fire_pit']=[px,F,4,4,0,'Fire pit',744,7,8,0]
    px,F=flat(784,6,5,10,10,1); M['rug_mir']=[px,F,10,10,0,'Great rug',784,6,5,1]
    return M
if __name__=='__main__':
    M=pieces(); L=list(M.items()); 
    for i in range(0,len(L),13): show([(n,v[0]) for n,v in L[i:i+13]],sys.argv[1]+'%d.png'%(i//13),3,1560)
    show([('%s %d'%(k,n),step(k,n)[0]) for k in('wood','plank','log') for n in(1,3,6)],sys.argv[1]+'s.png',2,1560)

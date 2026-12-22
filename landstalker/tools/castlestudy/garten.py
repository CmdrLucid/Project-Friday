"""Mercator castle garden (rooms 31, 32): facade + rampart as walls (style 5: rows counted from the top and from the foot, the middle repeats), windows / doors / banner as wall pictures, tower, stone blocks, trees. garten.py OUT = preview pictures OUT0.png .."""
from innenmoebel import *
A=(10,17,0);D=(33,17,0);RL=(20,28,0);RR=(20,19,0);PO=(24,20,1);SD=(28,15,0)
def both(L): return [t+[2] for t in L]   # the original has this wall on the right side only: mirrored for the left one
_t=lambda c,q,*ks:[T(31,c,q,k) for k in ks]
FT=[T(31,D,2,12),T(31,D,2,11),T(31,D,0,10),T(31,D,0,9),T(31,D,0,8),T(31,D,0,7)]; FF=[T(31,D,15,0),T(31,D,15,1),T(31,D,15,2),T(31,D,15,3)]; FM=[T(31,D,0,6)]
WALLS={'castle_facade':dict(label='Castle facade',origin='Mercator castle garden',style=5,R=dict(top=FT,foot=FF,body=FM),L=dict(top=both(FT),foot=both(FF),body=both(FM))),
 'rampart':dict(label='Rampart',origin='Mercator castle garden',style=5,R=dict(top=[T(32,RR,1,2),T(32,RR,1,1)],foot=[T(32,RR,1,0)],body=[T(32,RR,1,4),T(32,RR,3,5)]),L=dict(top=[T(32,RL,5,12),T(32,RL,5,11),T(32,RL,5,10)],foot=[T(32,RL,14,5)],body=[T(32,RL,5,8)]))}
def grid5(sn,sd,n,h):
    S=WALLS[sn][sd]; g={}
    for q in range(n):
        for k in range(h):
            j=h-1-k; t=S['top'][j] if j<len(S['top']) else S['foot'][k] if k<len(S['foot']) else S['body'][(q*3+k)%len(S['body'])]
            g[q,k]=Image.frombytes('RGB',(16,16),bytes(v for row in range(16) for col in range(16) for v in tpx(t,sd,col,row)))
    return g
def rectpic(r,c,q0,x0,w,k0,y0,h,cut=None):   # a wall picture as a plain rectangle of the unfolded right wall: from px x0 of cell q0, row y0 above row k0; cut(x, y) = leave out
    o={}
    for x in range(w):
        for y in range(h):
            if cut and cut(x,y): continue
            a=x0+x; b=y0+y; o[x,y]=wallpx(r,c,'R',q0+a//16,k0+b//16,a%16,15-b%16)
    return o
def pictures():
    P={}
    W=rectpic(31,D,2,10,30,6,2,56); P['window_castle']=('Castle window','Window 3',freepic(W),None,6,'castle_facade')
    P['gate_castle']=('Castle gate','Gate',freepic(rectpic(31,PO,6,0,32,3,0,64)),None,1,'castle_facade')
    P['door_castle']=('Garden door','Door',freepic(rectpic(32,SD,3,0,30,0,14,48)),None,0,'castle_facade')
    P['emblem']=('Emblem','Emblem',freepic(rectpic(31,PO,6,6,20,8,0,24)),None,8,'castle_facade')
    P['banner_red']=('Red banner','Banner 2',None,{(15-x,y):c for (x,y),c in {(x,y):wallpx(32,RL,'L',10,1+y//16,15-x,15-y%16) for x in range(16) for y in range(16)}.items()},2,'rampart')
    P['breach']=('Broken stone','Hole',freepic(rectpic(32,RR,2,0,16,6,0,16)),None,3,'rampart'); return P
PLASTER={(72,72,72),(108,108,108),(36,36,36),(72,72,36),(0,72,36),(36,72,0),(108,144,72),(36,36,0),(72,108,0),(108,108,72),(180,180,180)}
def freepic(px,solid=True):
    """gold, glass and red things on the plaster: the biggest group of colours that the plaster does not have, closed row by row and column by column, plus its black outline"""
    S={p for p,c in px.items() if tuple(c) not in PLASTER and not black(c)}; g=set()
    seed=max(comps({(x+i,y+j) for x,y in S for i in(-1,0,1) for j in(-1,0,1)},True),key=len); g={p for p in S if p in seed}
    if solid:
        for i in (1,0):
            for l in {p[i] for p in g}:
                r_=[p[1-i] for p in g if p[i]==l]
                for t in range(min(r_),max(r_)+1): g.add((t,l) if i else (l,t))
    g|={(x+i,y+j) for x,y in g for i,j in((1,0),(-1,0),(0,1),(0,-1)) if (x+i,y+j) in px and black(px[x+i,y+j])}; g={p for p in g if p in px}
    x0=min(p[0] for p in g); x0-=x0%2; y0=min(p[1] for p in g); return {(x-x0,y-y0):px[x,y] for x,y in g}
def tree(r,x,y,prof,dz=0,dv=0):   # a tree as a body of revolution mask over the cell's middle
    m={(u,v+dv) for u,v in lathe_mask(16*x+8,16*y+8,dz,prof,None)}; return {c:at(r,*c) for c in m},(16*(x-y)+1184,8*(x+y+2)+191+dv)
FIR=[(-1,2.2),(5,2.4),(5.5,10.2),(11,10.6),(17,8.8),(27,5.2),(36,2.4),(41,0.8)]; BUSH=[(0,2.6),(6,2.8),(6.5,8.2),(11,10.6),(17,10.6),(22,8.6),(26,4.0)]
def pieces5():
    M={}
    def add(n,lab,r,x,y,b,a,h,fl=0): px,F=boxpx(r,x,y,b,a,h,fl); M[n]=[px,F,b,a,h,lab]; return M[n]
    add('block','Stone block',32,33,44,1,1,32); p=add('block_low','Stone step',31,25,21,2,1,16); q=boxpx(31,31,21,1,1,16)
    p=add('tower','Rampart tower',32,18,27,3,4,240); B_=p[0]; F=p[1]; o={}   # left face: the lower wall next to it + plants in front of the foot
    for (u,v),c in B_.items():
        q=v
        if u<1006:
            t=386+(u-976)//2
            while q>t: q-=16
        elif v>560+0*(u-1006):
            lim=(576+(u-1006)//2) if u<1024 else (584-(u-1024)//2)
            while q>lim: q-=8
        if 1050<=u<=1067 and v>563-(u-1050)//2: q=527-(u-1050)//2   # plain stone below the banner
        o[u,v]=B_.get((u,q),c)
    p[0]=rim(o,F,4,3,240,[(F[0]-60,F[1]-34),(F[0]+70,F[1]-40),(F[0]+70,F[1]+2),(F[0]-60,F[1]+2)]); return M
if __name__=='__main__':
    o=sys.argv[1]; L=[]
    for sn,h in(('castle_facade',13),('castle_facade',10),('rampart',9)):
        n=m=8; P=Pic(16*(n+m)+8,8*(n+m)+16*h+8,-16*m-4,-16*h-4,(40,40,48)); P.wall(0,0,0,'R',grid5(sn,'R',n,h)); P.wall(0,0,0,'L',grid5(sn,'L',m,h)); L.append(P.im.resize((P.W*2,P.H*2),0))
    sheet(L,o+'0.png',1640)
    L=[(n,{(x,-y):c for (x,y),c in (v[2] or v[3]).items()}) for n,v in pictures().items()]; show(L,o+'1.png',3,1500)
    M=pieces5(); show([(n,v[0]) for n,v in M.items()]+[('fir',tree(32,29,24,FIR)[0]),('bush',tree(32,21,19,BUSH,0,18)[0])],o+'2.png',3,1500)

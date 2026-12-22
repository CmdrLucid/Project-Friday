"""Interior walls (houses, log houses, shop, church, castle hall in other colours), their wall pictures and furniture. innen.py OUT.png = preview; kit_innen.py exports."""
from haeufig import *
T=lambda r,c,q,k,*x: [r,*c,q,k,*x]
C616=(5,6,0);C618=(4,6,0);C620=(2,3,0);C622=(4,7,0);C623=(11,11,0);C491=(3,2,0);C499=(3,3,0);C593=(2,2,0);C594=(2,2,0);C595=(2,2,0);C597=(12,13,0);C598=(15,11,0);C600=(12,12,1);C615=(3,7,0);C678=(15,14,0);C695=(11,11,0);C613=(12,12,0);C613L=(12,12,1);C677=(5,5,0);C691=(1,0,0);C729=(12,12,0);C747=(2,2,0)
def rep(L,n): return [t for t,m in zip(L,n) for _ in range(m)]
# style 2 = bricks (cap, body, foot); style 4 = logs: pil = post at the corner end, pfoot = post at the far end, pcap = cap, cap at the far end; orn = garland tile
SETS={
 'house_brick':dict(pal=683,label='House wall',origin='Mercator houses',style=2,R=dict(cap=[T(616,C616,2,4)],body=rep([T(618,C618,1,3),T(620,C620,1,3),T(618,C618,1,1)],(16,1,1)),foot=[T(618,C618,1,0),T(618,C618,2,0)],door=(3,1,4,0,[T(677,C677,q,k) for k in range(4) for q in(1,2,3)])),
   L=dict(cap=[T(618,C618,2,4)],body=rep([T(618,C618,4,3),T(620,C620,4,3),T(618,C618,1,3)],(16,1,1)),foot=[T(620,C620,3,0),T(620,C620,6,0)],door=(3,1,4,0,[T(691,C691,q,k) for k in range(4) for q in(5,6,7)]))),
 'log':dict(label='Log wall',origin='Massan',style=4,pal=597,R=dict(cap=[T(491,C491,0,4),T(491,C491,5,4)],near=T(593,C593,0,1),far=T(491,C491,5,1),body=[T(491,C491,2,3)],foot=[T(595,C595,2,0)],orn=[T(491,C491,0,3)],
     door=(3,1,3,0,[t for k in range(3) for t in (T(491,C491,5,1),T(729,C729,4,k),T(593,C593,0,1))])),
   L=dict(cap=[T(499,C499,1,4),T(499,C499,6,4)],near=T(499,C499,0,1),far=T(499,C499,6,1),body=[T(594,C594,2,3)],foot=[T(499,C499,3,0)],orn=[T(499,C499,1,3)],door=(3,1,3,0,[t for k in range(3) for t in (T(499,C499,6,1),T(747,C747,5,k),T(499,C499,0,1))]))),
 'shop_stone':dict(label='Shop wall',origin='Mercator special shop',style=2,R=dict(cap=[T(615,C615,0,4)],body=[T(615,C615,0,3),T(615,C615,5,1)],foot=[T(615,C615,3,0)],door=(2,2,3,0,[T(695,C695,q,k,2) for k in range(3) for q in(1,2)])),
   L=dict(cap=[T(615,C615,2,4)],body=[T(695,C695,1,3),T(615,C615,2,3)],foot=[T(695,C695,6,0)],door=(2,2,3,0,[T(695,C695,q,k) for k in range(3) for q in(1,2)]))),
 'church':dict(label='Church wall',origin='Ryuma church',style=2,R=dict(cap=[T(613,C613,1,4)],body=rep([T(613,C613,1,4,8),T(613,C613,2,4,8)],(14,1)),foot=[T(613,C613,2,1,8)],door=None),L=dict(cap=[T(613,C613L,3,4,1)],body=[T(613,C613L,3,4,9)],foot=[T(613,C613L,0,0,4)],door=None)),
}
SW={}
def src(r,p): return r if not p else SW.setdefault((r,p),roomkit.pal_swap(r,p))
def tpx(t,sd,col,row,p=None):
    r,x,y,z,q,k=t[:6]; f=t[6] if len(t)>6 else 0
    if f&1: col=8+col%8       # flags: 1 = right half twice, 4 = left half twice, 8 = the two top rows (upper edge of the original wall) from further down, 2 = taken from the other wall, mirrored
    if f&4: col=col%8
    if f&8 and row<3: row+=4
    if f&2: sd='L' if sd=='R' else 'R'; col=15-col
    return wallpx(src(r,p),(x,y,z),sd,q,k,col,row)
def variants(sn,sd,k,top=4):   # every tile the set may show in row k of an original room (5 rows)
    S=SETS[sn][sd]; L=list(S['foot']) if k==0 else list(S['cap']) if k==top else list(S['body'])
    if SETS[sn]['style']==4: L+=[S['near'],S['far']] if k<top else []; L+=S['orn'] if k==top-1 else []
    return L
def wallgrid(sn,sd,n,h,p=None,door=None):
    S=SETS[sn][sd]; R=random.Random(3); g={}; st=SETS[sn]['style']
    for q in range(n):
        for k in range(h):
            if k==h-1: t=S['cap'][1] if st==4 and q==n-1 else S['cap'][0]
            elif st==4 and q in(0,n-1): t=S['near'] if q==0 else S['far']
            else: t=R.choice(S['foot'] if k==0 else S['body'])
            g[q,k]=t
    if door is not None and S['door']:
        w,ex,rows,top,L=S['door']
        for k in range(rows):
            for a in range(w): g[door+a,k]=L[k*w+a]
    return {qk:Image.frombytes('RGB',(16,16),bytes(v for row in range(16) for col in range(16) for v in tpx(t,sd,col,row,p))) for qk,t in g.items()}
def comps(S,n8=False):
    left=set(S); out=[]; N=[(1,0),(-1,0),(0,1),(0,-1)]+([(1,1),(1,-1),(-1,1),(-1,-1)] if n8 else [])
    while left:
        st=[left.pop()]; g=set(st)
        while st:
            x,y=st.pop()
            for i,j in N:
                q=(x+i,y+j)
                if q in left: left.discard(q); g.add(q); st.append(q)
        out.append(g)
    return out
def wallbg(sn,r,sd,q,k,col,row,top=4):   # the colours the plain wall may show at this point (every variant, as drawn in the palette of room r)
    p=r if SETS[sn].get('pal') else None; return {tuple(tpx(t,sd,col,row,p)) for t in variants(sn,sd,k,top)}
def pic(sn,r,c,sd,q0,n,k0,m,top=4,mn=6,drop=None,bg=(),solid=False,u=None,shut=True,no=None):
    """wall picture = cells q0 .. q0 + n - 1, rows k0 .. k0 + m - 1 without the wall: patches of >= mn connected points that a plain wall tile (or colour bg) shows there go, single equal points stay -> {(px from the left, row above k0): colour}"""
    if u: return ucut(r,c,sd,q0,n,k0,m,lambda x,y,v:u(sd,x,y,v),solid=shut)   # cut along measured edges (for any wall)
    A={}; W=set(); Z={}
    for a in range(n):
        q=q0+a if sd=='R' else q0+n-1-a
        for b in range(m):
            for row in range(16):
                for col in range(16):
                    v=wallpx(r,c,sd,q,k0+b,col,row); p=(a*16+col,b*16+15-row); A[p]=Z[p]=v
                    if tuple(v) in bg or tuple(v) in wallbg(sn,r,sd,q,k0+b,col,row,top): W.add(p)
    for g in comps(W):
        if len(g)>=mn or any(p[0] in(0,16*n-1) or p[1] in(0,16*m-1) for p in g):
            for p in g: del A[p]
    if drop: A={p:v for p,v in A.items() if not drop(*p)}
    o=max(comps(A,True),key=len)
    if solid:   # one closed thing: every row filled from its first to its last point, then every column
        for i in (1,0):
            for l in {p[i] for p in o}:
                r_=[p[1-i] for p in o if p[i]==l]
                for t in range(min(r_),max(r_)+1): o.add((t,l) if i else (l,t))
        A.update({p:Z[p] for p in o})
    if no: o={p for p in o if not no(tuple(A[p]))}
    x0=min(p[0] for p in o); x0-=x0%2; y0=min(p[1] for p in o); return {(x-x0,y-y0):A[x,y] for x,y in o}
PICS=[   # name, label, set, [right wall: room, corner, q0, cells, k0, rows], [left wall], usual row, light
 ('window_house','House window','house_brick',(616,C616,-1,4,0,5),(667,(1,3,0),1,4,0,5),dict(u=lambda sd,x,y,v:17<=x<=46 and (16<=y<=46 if sd=='R' else 32<=y<=62))),('landscape','Landscape','house_brick',(683,(6,8,0),0,2,2,2),(618,C618,2,2,2,2),dict(solid=True)),
 ('window_shop','Shop window','shop_stone',(615,C615,3,2,2,2),(615,C615,3,2,2,2),dict(solid=True)),('lantern','Lantern','shop_stone',(695,C695,6,1,2,2),(615,C615,1,1,2,2),dict(solid=True)),('axes','Axes','shop_stone',(615,C615,6,3,1,3),(695,C695,7,3,1,3),dict(drop=lambda x,y:x>=30 and y<18)),('spears_wall','Spears','shop_stone',None,(695,C695,3,3,0,4),dict(no=lambda v:min(v[1],v[2])>v[0])),
 ('window_church','Stained window','church',(613,C613,3,1,1,4),None,dict(drop=lambda x,y:y<4,solid=True)),('candelabra','Candelabra','church',(613,C613,4,2,2,2),None),('cross','Gold cross','church',None,(613,C613L,0,2,1,3),dict(bg={(180,180,144),(108,108,72),(144,144,108)})),
 ('fern','Fern','log',(595,C595,3,1,1,2),(594,C594,4,1,1,2),dict(shut=False,u=lambda sd,x,y,v:v[1]>v[0]+30 or abs((x if sd=='R' else 15-x)-y+4)<=1 and 9<=y<=13 and v[0]>v[1]>=0)),('cloth','Cloth','log',(594,C594,0,2,2,2),(593,C593,1,2,2,2),dict(solid=True)),('shield','Shield','log',(594,C594,5,1,1,2),(593,C593,5,1,1,2),dict(solid=True)),('mask','Mask','log',(593,C593,3,1,2,2),(595,C595,5,1,1,3),dict(solid=True)),
 ('banner','Banner','log',(593,C593,1,1,2,2),(594,C594,3,1,2,2),dict(solid=True)),('shield_metal','Metal shield','log',(729,C729,1,1,1,2),(733,(12,12,0),4,1,1,2),dict(solid=True)),('striped','Striped cloth','log',(744,(3,3,0),4,1,2,1),(744,(3,3,0),3,1,2,1),dict(solid=True)),
 ('chain_skulls','Skull chain','log',None,(479,(8,11,3),9,1,0,4)),('weave','Wall weave','log',(480,(5,5,3),4,2,1,3),None,dict(solid=True)),('garland','Garland','log',(491,C491,0,1,3,1),(499,C499,1,1,3,1),dict(top=6,mn=9)),('shelf_house','Plate shelf','house_brick',(616,C616,2,3,2,2),None),
]
if __name__=='__main__':
    L=[]
    def raum(sn,p,n=9,m=8,h=5):
        P=Pic(16*(n+m)+8,8*(n+m)+16*h+8,-16*m-4,-16*h-4,(40,40,48)); P.wall(0,0,0,'R',wallgrid(sn,'R',n,h,p,4)); P.wall(0,0,0,'L',wallgrid(sn,'L',m,h,p,3)); return P.im.resize((P.W*2,P.H*2),0)
    if len(sys.argv)<3:
     for sn,p in(('house_brick',None),('log',597),('log',729),('log',744),('log',480),('shop_stone',None),('church',None)): L.append(raum(sn,p))
    if len(sys.argv)>2:   # the wall pictures on violet
        L=[]
        for n,lab,sn,R_,L_,*kw in PICS:
            for sd,v in(('R',R_),('L',L_)):
                if not v: continue
                try: px=pic(sn,v[0],v[1],sd,*v[2:],**(kw[0] if kw else {}))
                except Exception as e: print(n,sd,'FEHLER',e); continue
                w=max(p[0] for p in px)+1; h=max(p[1] for p in px)+1; im=Image.new('RGB',(max(3*w,110)+4,3*h+18),(120,40,140)); ImageDraw.Draw(im).text((1,1),'%s %s %dx%d'%(n,sd,w,h),fill=(255,255,0))
                for (x,y),c in px.items(): im.paste(tuple(c),(3*x+2,15+3*(h-1-y),3*x+5,18+3*(h-1-y)))
                L.append(im)
        sheet(L,sys.argv[2],1500)
    if len(sys.argv)<3: sheet(L,sys.argv[1],1700)

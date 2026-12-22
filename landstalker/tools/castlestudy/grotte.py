"""Dungeon (91), labyrinth (377 blue, 399 red), swamp shrine (28), waterfall shrine (177), crystal steps (170), light pillars (114), palace pillar + podium (126, 117).
Wall styles 6 / 7: whole COLUMNS of the original (body list = number of columns V; cap = T rows x V from the top, foot = rows x V from the foot, the body row repeats); 6 = column by a hash, 7 = columns in order."""
from garten import *
K91=(5,9,0);L377=(5,5,0);S28=(6,7,0);W177=(1,1,1)
def col(r,c,qs,top,mid,foot,*x): return dict(top=[T(r,c,q,k,*x) for k in top for q in qs],body=[T(r,c,q,mid,*x) for q in qs],foot=[T(r,c,q,k,*x) for k in foot for q in qs],V=len(qs))
gateL=(5,3,4,0,[T(91,K91,q,k) for k in range(4) for q in(4,5,6,7,8)]); gateR=(5,3,4,0,[T(91,K91,q,k,2) for k in range(4) for q in(4,5,6,7,8)])
mouthL=(3,1,4,0,[T(377,L377,q,k) for k in range(4) for q in(4,5,6)]); mouthR=(3,1,4,0,[T(377,L377,q,k,2) for k in range(4) for q in(4,5,6)])
SETS2={
 'dungeon':dict(label='Dungeon wall',origin='Mercator dungeon',style=2,R=dict(cap=[T(91,K91,2,4)],body=rep([T(91,K91,0,2),T(91,K91,2,1),T(91,K91,5,3)],(8,1,1)),foot=[T(91,K91,1,0),T(91,K91,2,0)],door=gateR),
   L=dict(cap=[T(91,K91,3,4)] if 0 else [T(91,K91,4,4)],body=rep([T(91,K91,2,3),T(91,K91,1,1),T(91,K91,3,1)],(8,2,1)),foot=[T(91,K91,2,0),T(91,K91,3,0)],door=gateL)),
 'labyrinth':dict(label='Labyrinth rock 1',origin="King Nole's labyrinth",style=6,R={**col(377,L377,(0,1,3,4,2),(5,4,3),2,(0,1)),'door':mouthR},L={**col(377,L377,(12,11,9,8,1),(6,5,4,3),2,(0,1)),'door':mouthL}),
 'swamp_shrine':dict(label='Swamp shrine wall',origin='Swamp shrine',style=7,R=col(28,S28,(26,25,24,23,27,21,20,26,18,17,16,27),(4,),2,range(9),2),L=col(28,S28,(26,25,24,23,27,21,20,26,18,17,16,27),(4,),2,range(9))),
 'falls_shrine':dict(label='Waterfall shrine wall',origin='Waterfall shrine',style=7,R=col(177,W177,(25,26,27,0),(4,3),2,(0,1)),L=col(177,W177,(25,26,27,0),(4,3),2,(0,1),2)),
}
def grid6(sn,sd,n,h,p=None,door=None):
    S=SETS2[sn]; q_=S[sd]; g={}; st=S['style']; R=random.Random(1)
    for q in range(n):
        v=(q if st==7 else (q*7+q*q*3)>>1)%q_['V'] if st>=6 else 0
        for k in range(h):
            if st==2: t=R.choice(q_['cap'] if k==h-1 else q_['foot'] if k==0 else q_['body'])
            else: V=q_['V']; j=h-1-k; t=q_['top'][j*V+v] if j<len(q_['top'])//V else q_['foot'][k*V+v] if k<len(q_['foot'])//V else q_['body'][v]
            g[q,k]=t
    if door is not None and q_.get('door'):
        w,ex,rows,_,L=q_['door']
        for k in range(rows):
            for a in range(w): g[door+a,k]=L[k*w+a]
    return {qk:Image.frombytes('RGB',(16,16),bytes(v for row in range(16) for c in range(16) for v in tpx(t,sd,c,row,p))) for qk,t in g.items()}
def rectL(r,c,q0,n,k0,m): return {(a*16+x,b*16+15-y):wallpx(r,c,'L',q0+n-1-a,k0+b,x,y) for a in range(n) for b in range(m) for y in range(16) for x in range(16)}
def bright(px,f,grow=2):
    S={p for p,c in px.items() if f(tuple(c))}
    for _ in range(grow): S|={(x+i,y+j) for x,y in S for i,j in((1,0),(-1,0),(0,1),(0,-1)) if (x+i,y+j) in px}
    g=max(comps(S,True),key=len); x0=min(p[0] for p in g); x0-=x0%2; y0=min(p[1] for p in g); return {(x-x0,y-y0):px[x,y] for x,y in g}
def pics():
    P={}
    P['window_dungeon']=('Barred window','Bars',ucut(91,K91,'R',3,2,0,5,rows([(1,15),(29,15),(29,58),(27,60),(27,65),(25,68),(12,69),(10,67),(9,62),(3,61),(2,58),(2,54),(1,53)])),None,1,'dungeon')
    P['slit_stone']=('Stone slit','Slit',rectpic(91,K91,0,0,16,4,0,16),rectL(91,K91,0,1,4,1),4,'dungeon')
    P['drain']=('Drain','Drain',None,rectL(91,K91,12,1,0,1),0,'dungeon')
    P['candle_falls']=('Shrine candle','Candle',ucut(177,W177,'R',2,2,3,2,lambda x,y,v:max(v)>=108 and 9<=x<=22 and 5<=y<=13 or 15<=x<=18 and 12<=y<=21 and v[0]>170),None,3,'falls_shrine',dict(light='fire',tight=True))
    P['fire_demon']=('Fire demon','Demon 2',{(x,y):c for (x,y),c in rectpic(28,S28,9,14,66,3,15,92).items()},None,1,'swamp_shrine',dict(light='fire'))
    P['shrine_slit']=('Shrine slit','Slit 2',None,ucut(28,S28,'L',23,3,1,3,rows([(18,8),(31,8),(31,23),(30,24),(30,25),(28,26),(21,26),(19,25),(18,23)])),1,'swamp_shrine'); P['gem_violet']=('Violet gem','Gem',rectpic(28,S28,8,0,16,7,0,16),None,3,'swamp_shrine')
    P['lava_fall']=('Lava fall','Lava',fall(404,'R',1184,372,32,150),None,0,'labyrinth_red',dict(water=True)); P['water_fall']=('Waterfall','Water',None,fall(411,'L',912,425,48,176),0,'labyrinth',dict(water=True))
    return P
def fall(r,sd,U0,V0,w,h):   # a falling sheet of water / lava: straight cut along the 2:1 foot line of a right (R) or left (L) wall, foot line through (U0, V0) at its left edge
    return {(x,y):at(r,U0+x,(V0+x//2 if sd=='R' else V0-(x+1)//2)-y) for x in range(w) for y in range(h)}
def cutblack(px): return {p:c for p,c in px.items() if not black(c)}
def mask(px,f): return {p:c for p,c in px.items() if f(*p)}
def things():
    M={}
    def add(n,lab,card,g,r,x,y,b,a,h,fl=0): px,F=boxpx(r,x,y,b,a,h,fl); M[n]=[px,F,b,a,h,lab,card,g]; return M[n]
    for i,(x,h) in enumerate(((13,16),(12,32),(11,48)),1):   # crystal blocks with an orb: the lower part of the right face stands behind the next block
        p=add('crystal_%d'%i,'Crystal block %d'%i,'Crystal %d'%i,'labyrinth',170,x,10,1,1,h,1); F=p[1]; B_=p[0]; o={}
        for (u,v),c in B_.items():
            q=v; lim=F[1]-(16 if h>16 else 11)-(abs(u-F[0])//2)
            while q>lim: q-=8 if h>16 else 2
            o[u,v]=B_.get((u,q),c)
        p[0]=rim(o,F,1,1,h)
        if i>1:
            for u in range(F[0]-9,F[0]+9):
                for v in range(F[1]-h-20,F[1]-h):
                    if ((u+.5-F[0])/7.4)**2+((v+.5-(F[1]-h-8.5))/6.6)**2<=1: p[0][u,v]=at(170,u,v)
    add('podium','Palace podium','Podium','labyrinth',117,5,3,3,3,16,0)
    M['pillar_palace']=[{(u,v):at(126,u,v) for u in range(1161,1177) for v in range(255,315)},(1168,327),1,1,64,'Palace column','Column','labyrinth']
    F=(1424,455); o={}; B_,_=boxpx(126,21,8,4,2,96,1); T_=span(F,2,4,96)   # GALLERY ON COLUMNS: 4 x 2 cells, 6 steps high, one column under its front corner (126 repeats every 4 cells); wall and floor under it are left out: the own room shows there
    for (u,v),c in B_.items():
        s_=F[1]-96-(F[0]-1-u)//2 if u<F[0] else F[1]-96-(u-F[0])//2; d=abs(u+.5-F[0])
        if v<=s_+17 or d<8 and v<=F[1]-11 or (d/10.5)**2+((v+.5-F[1]+7.5)/5.5)**2<=1: o[u,v]=c if v!=s_+17 and not (d>7 and s_+17<v<=F[1]-13) else (0,0,0)
    for u,(t,_) in T_.items():
        o[u,t]=(0,0,0)
    for u in (F[0]-64,F[0]+31):
        for v in range(T_[u][0],T_[u][0]+18): o[u,v]=(0,0,0)
    M['gallery_r']=[o,F,4,2,96,'Gallery right','Gal. 2','labyrinth']; M['gallery_l']=[{(2*F[0]-1-u,v):c for (u,v),c in o.items()},F,2,4,96,'Gallery left','Gal. 1','labyrinth']
    L={}
    for v in range(688,968):
        if 752<=v<880: continue   # 128 px of the shaft are left out
        a,b=(1074,1102) if v<704 else (1080,1096)
        for u in range(1072,1104):
            if (a<=u<b if v<944 else abs(u+.5-1088)/2+abs(v+.5-952)<=16): L[u,v+(128 if v<752 else 0)]=at(114,u,v)
    L={p:c for p,c in L.items() if not (p[1]<832 and black(c))}; M['pillar_light']=[L,(1088,959),1,1,136,'Pillar of light','Light','labyrinth']
    W=lambda r,u0,v0,w,h:{(u,v):at(r,u,v) for u in range(u0,u0+w) for v in range(v0,v0+h)}
    B_=W(91,942,384,20,22); S={p for p,c in B_.items() if min(c)>=100}; S=max(comps({(x+i,y+j) for x,y in S for i in(-1,0,1) for j in(-1,0,1)}&set(B_),True),key=len); M['skull']=[{p:B_[p] for p in S},(944,407),1,1,0,'Skull','Skull','dungeon']
    B_=W(91,956,382,26,24); S={p for p,c in B_.items() if min(c)>=140}; S={(x+i,y+j) for x,y in S for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))}&set(B_); M['bones']=[{p:B_[p] for p in S},(976,407),1,1,0,'Bones','Bones','dungeon']
    return M
if __name__=='__main__':
    o=sys.argv[1]; L=[]
    for sn,p,h in(('dungeon',None,5),('labyrinth',None,7),('labyrinth',399,7),('swamp_shrine',None,9),('falls_shrine',None,5)):
        n=m=14; P=Pic(16*(n+m)+8,8*(n+m)+16*h+8,-16*m-4,-16*h-4,(40,40,48)); P.wall(0,0,0,'R',grid6(sn,'R',n,h,p,5)); P.wall(0,0,0,'L',grid6(sn,'L',m,h,p,4)); L.append(P.im)
    sheet(L,o+'0.png',1400)
    show([(n+' '+sd,{(x,-y):c for (x,y),c in v[i].items()}) for n,v in pics().items() for sd,i in(('R',2),('L',3)) if v[i]],o+'1.png',3,1500)
    show([(n,v[0]) for n,v in things().items()],o+'2.png',3,1500)

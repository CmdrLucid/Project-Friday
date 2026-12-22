"""haeufig.py OUT.png REFROOM [rows [min]] : the most frequent wall tiles per side and row over ALL rooms with the same tileset + palette as REFROOM (corner = smallest x / y of the floor); label = count, room, q  -> clean wall tiles without furniture"""
from abwicklung import *
from collections import Counter
def info(r):
    s=roomkit.Src.get(rom,r); return s
def key(r):
    s=info(r); return s.g['tileset'],s.g['palette'],s.g['primary']
def floorbox(r):
    H=hm(r); F=[(k,v) for k,v in H.items() if v>>12==0 and v!=0 or (v==0 and any(H.get((k[0]+a,k[1]+b),0x4000) not in(0,0x4000) for a in(-1,0,1) for b in(-1,0,1)))]
    F=[(k,v) for k,v in H.items() if v>>12==0 and H.get((k[0]-1,k[1]),0x4000)!=0x4000 or 0]
    return F
def corner2(r):   # smallest x, y of a big connected floor
    H=hm(r); X1=max((k[0] for k,v in H.items() if v not in(0,0x4000)),default=0); Y1=max((k[1] for k,v in H.items() if v not in(0,0x4000)),default=0)
    C=[k for k,v in H.items() if v>>12==0 and k[0]<=X1 and k[1]<=Y1 and sum(map(sum,cell(r,k[0],k[1],v>>8&15)))>2500]
    if len(C)<12: return None
    cx=Counter(k[0] for k in C); cy=Counter(k[1] for k in C); x=min(k for k,n in cx.items() if n>=3); y=min(k for k,n in cy.items() if n>=3)
    z=min(H[k]>>8&15 for k in C); return x,y,z,max(k[0] for k in C)-x+1,max(k[1] for k in C)-y+1
if __name__=='__main__':
    ref=int(sys.argv[2]); rows=int(sys.argv[3]) if len(sys.argv)>3 else 5; mn=int(sys.argv[4]) if len(sys.argv)>4 else 3; ex=[int(a) for a in sys.argv[5:]]
    K=key(ref); R=ex or [r for r in range(816) if key(r)==K]; print('rooms like',ref,':',R)
    cnt={}; pos={}
    for r in R:
        try: c=corner2(r)
        except Exception as e: continue
        if not c: continue
        x,y,z,nx,ny=c
        for sd,n in(('R',min(nx,20)),('L',min(ny,20))):
            for q in range(n):
                for k in range(rows):
                    t=bytes(v for row in range(16) for col in range(16) for v in at0(r,(x,y,z),sd,q,k,col,row))
                    if t.count(0)>600: continue
                    cnt.setdefault((sd,k),Counter())[t]+=1; pos.setdefault((sd,k,t),(r,x,y,z,sd,q,k))
    L=[]
    for sd in 'RL':
        for k in reversed(range(rows)):
            M=[(t,n) for t,n in cnt.get((sd,k),Counter()).most_common(14) if n>=mn]; im=Image.new('RGB',(14*54+24,48),(30,30,30)); d=ImageDraw.Draw(im); d.text((2,14),sd+str(k),fill=(0,255,255))
            for i,(t,n) in enumerate(M): im.paste(Image.frombytes('RGB',(16,16),t).resize((32,32),0),(24+i*54,14)); p=pos[sd,k,t]; d.text((24+i*54,1),'%d:%d,%d'%(n,p[0],p[5]),fill=(255,255,0)); 
            L.append(im); print(sd,k,[(n,pos[sd,k,t]) for t,n in M][:8])
    sheet(L,sys.argv[1])

"""moebelsuche.py OUT.png ROOM ... : every group of raised cells of a room (height map above the floor) cut out of the room picture as an iso box, 2 x, with room, corner cell, cells and height -> candidates for castlestudy pieces"""
from haeufig import *
def groups(r):
    H=hm(r); c=corner2(r)
    if not c: return []
    x0,y0,z,nx,ny=c; C={k:v for k,v in H.items() if x0-1<=k[0]<=x0+nx+3 and y0-1<=k[1]<=y0+ny+3}; fl=Counter(v>>8&15 for v in C.values() if v>>12==0).most_common(1)[0][0]
    up={k for k,v in C.items() if v!=0x4000 and v>>12 in(0,4) and (v>>8&15)>fl and k[0]>=x0 and k[1]>=y0 and (v>>8&15)-fl<=4}; out=[]
    while up:
        st=[min(up)]; h0=C[st[0]]; g=set(st); up-=g
        while st:
            a,b=st.pop()
            for q in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if q in up and C[q]==h0: g.add(q); up.discard(q); st.append(q)
        xs=[k[0] for k in g]; ys=[k[1] for k in g]; out.append((min(xs),min(ys),max(xs)-min(xs)+1,max(ys)-min(ys)+1,h0,fl,len(g)))
    return out
def cut_(r,x,y,b,a,h,fl,extra=0):   # cells x.., y.., b along x, a along y, h px high -> pixels, front corner point
    X,Y=x+b,y+a; F=(16*(X-Y)+1184,8*(X+Y)+192-16*fl-1); print(end=''); s=span(F,a,b,h+extra); return {(u,v):at(r,u,v) for u,(t,w) in s.items() for v in range(t,w+1)},F
if __name__=='__main__':
    L=[]
    for r in map(int,sys.argv[2:]):
        for x,y,b,a,w,fl,n in groups(r):
            h=((w>>8&15)-fl)*16; px,F=cut_(r,x,y,b,a,h,fl,16); x0=min(p[0] for p in px); y0=min(p[1] for p in px); W=max(p[0] for p in px)-x0+1; H=max(p[1] for p in px)-y0+1
            im=Image.new('RGB',(max(W*2,120),H*2+13),(120,40,140)); 
            for (u,v),c in px.items(): im.paste(tuple(c),((u-x0)*2,(v-y0)*2+13,(u-x0)*2+2,(v-y0)*2+15))
            ImageDraw.Draw(im).text((1,0),'%d %d,%d %dx%d h%d'%(r,x,y,b,a,h),fill=(255,255,0)); L.append(im)
    sheet(L,sys.argv[1])

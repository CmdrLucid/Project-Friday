from kit import *
M0=None
H=hm(126)
# medallion of room 126: find its 5 x 5 cells by the plain slab around it (gold share)
def gold(c): return sum(1 for p in c if p[0]>150 and p[1]>110 and p[2]<90)
pts=[(x,y) for y in range(11,18) for x in range(8,25) if H.get((x,y),0x4000)==0x100 and gold(fc(126,x,y))>40]; mx=min(p[0] for p in pts); my=min(p[1] for p in pts); print('medallion',mx,my,len(pts))
mx,my=18,12
med=[[fc(126,mx+i,my+j) for i in range(5)] for j in range(5)]
plain=[fc(126,x,y) for x,y in ((14,13),(15,13),(16,13),(14,12),(15,14))]
eye=cell(119,24,5,0); gold1=cell(127,7,3,0)
green=cell(127,8,8,0)

def ringcell(i,j,n,m):   # ornament n x m, both odd or any: nested frames, the middle = the middle cell
    d=min(i,j,n-1-i,m-1-j)
    if n-2*d==1 and m-2*d==1: return med[2][2]
    e=0 if d%2==0 or True else 0
    a=0 if i==d else 2 if i==n-1-d else 1; b=0 if j==d else 2 if j==m-1-d else 1
    if d%2==0: return med[(0,2,4)[b] if b!=1 else 2][(0,2,4)[a] if a!=1 else 2] if (a!=1 or b!=1) else med[2][2]
    return med[(1,2,3)[b]][(1,2,3)[a]]
def floor(P,n,m,z,f):
    R=random.Random(5)
    for y in range(m):
        for x in range(n): P.cell(x,y,z,f(x,y,R))
def bild(n,m,h,pr,pl,tr,f,front=True,scale=3):
    W=16*(n+m)+8; Hh=8*(n+m)+16*h+8; P=Pic(W,Hh,-16*m-4,-16*h-4); floor(P,n,m,0,f)
    P.wall(0,0,0,'R',wall('R',n,h,pr,3)); P.wall(0,0,0,'L',wall('L',m,h,pl,4))
    for s,q,k,kind in tr: put_torch(P,0,0,0,s,q,k,kind)
    return P.im.resize((W*scale,Hh*scale),0)
def fl(n,m):
    def g(x,y,R):
        i,j=x-(n-7)//2,y-(m-5)//2
        if 0<=i<7 and 0<=j<5: return ringcell(i,j,7,5)
        if x in(n-1,) or y==m-1: return eye
        return plain[0] if R.random()<.8 else R.choice(plain)
    return g
if __name__=='__main__':
    n,m=17,14
    pr=[('p',q) for q in (0,4,10,16)]+[('skull',2-1),('door',5),('orn',11,15,1),('skull',13-1),]
    pl=[('p',q) for q in (0,6,10,13)]+[('demon',1),('door',7),('orn',11,12,2)]
    a=bild(n,m,6,pr,pl,[('R',4,2,'gold'),('R',10,2,'gold'),('L',6,2,'gold'),('L',10,2,'gold')],fl(n,m)); a.save('raum1.png'); print(a.size)

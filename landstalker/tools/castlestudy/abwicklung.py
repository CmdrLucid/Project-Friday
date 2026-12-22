"""abwicklung.py OUT.png ROOM,x,y,z,SIDE,cells,rows ... : walls UNFOLDED (corner cell x, y at floor height z; column along the wall, rows from the foot up) at 2 x with the tile grid; tiles that occur more than once carry the same letter"""
from cut import *
from raeume import sheet
import string
AB=string.ascii_letters+string.digits
def strip(r,x,y,z,sd,n,h):
    T={}; cnt={}
    for q in range(n):
        for k in range(h): t=bytes(v for row in range(16) for col in range(16) for v in at0(r,(x,y,z),sd,q,k,col,row)); T[q,k]=t; cnt[t]=cnt.get(t,0)+1
    ids={t:AB[i%62] for i,t in enumerate(sorted((t for t in cnt if cnt[t]>1),key=lambda t:-cnt[t]))}
    im=Image.new('RGB',(n*34+20,h*34+26),(30,30,30)); d=ImageDraw.Draw(im); d.text((2,0),'%d (%d,%d,%d) %s'%(r,x,y,z,sd),fill=(255,90,90))
    for (q,k),t in T.items():
        c=Image.frombytes('RGB',(16,16),t).resize((32,32),0); X=20+(q if sd=='R' else n-1-q)*34; Y=14+(h-1-k)*34; im.paste(c,(X,Y))
        if t in ids: d.text((X+1,Y),ids[t],fill=(255,255,0))
    for q in range(n): d.text((22+(q if sd=='R' else n-1-q)*34,14+h*34),str(q),fill=(0,255,255))
    for k in range(h): d.text((2,18+(h-1-k)*34),str(k),fill=(0,255,255))
    return im
def at0(r,c,sd,q,k,col,row): return tuple(wallpx(r,c,sd,q,k,col,row))
if __name__=='__main__':
    L=[]
    for a in sys.argv[2:]: r,x,y,z,sd,n,h=a.split(','); L.append(strip(int(r),int(x),int(y),int(z),sd,int(n),int(h)))
    sheet(L,sys.argv[1])

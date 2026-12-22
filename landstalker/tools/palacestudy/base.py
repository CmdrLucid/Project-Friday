import sys,os
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,T)
import roomkit
from PIL import Image,ImageDraw
rom=open(os.environ.get('LK_ROM','/home/deck/Documents/NonSteamGames/landstalker/landstalker.md'),'rb').read()
_c={}
def room(r):
    """(image, ox, oy): picture of the room, pixel (x,y) = absolute (x+ox, y+oy)"""
    if r not in _c:
        s=roomkit.Src.get(rom,r); c={L:{k:[(r,v,False)] for k,v in s.arr[L].items()} for L in('FG','BG')}
        W,H,rgb,(ox,oy)=roomkit.render(rom,c); _c[r]=(Image.frombytes('RGB',(W,H),rgb),ox,oy)
    return _c[r]
def crop(r,L,x,y,w=40,h=48,dx=-12,dy=-16):   # picture around one FG / BG cell of a room
    U=(2*(x-y)+(146 if L=='FG' else 148))*8+dx; V=(x+y)*8+dy; im,ox,oy=room(r); return im.crop((U-ox,V-oy,U-ox+w,V-oy+h)),(U,V)
def hm(r):
    s=roomkit.Src.get(rom,r); return s.arr['HM']
def unfold(r,X,Y,side,n,h,z=0):
    """wall whose foot runs along grid: start corner world cell (X,Y) at height z cells; side 'R': runs along +x (right-down), 'L': runs along +y (left-down); n px columns, h rows above the foot"""
    im,ox,oy=room(r); U0=16*(X-Y)+1184; V0=8*(X+Y)-16*z+192
    out=Image.new('RGB',(n,h),(60,0,60))
    for c in range(n):
        for k in range(h):
            u=U0+c if side=='R' else U0-1-c; v=V0+(c//2)-1-k
            x,y=u-ox,v-oy
            if 0<=x<im.size[0] and 0<=y<im.size[1]: out.putpixel((c if side=='R' else n-1-c,h-1-k),im.getpixel((x,y)))
    return out
if __name__=='__main__':
    for r in (126,128,129,131,132,117):
        H=hm(r); print('room',r,room(r)[1:],room(r)[0].size)
        ks=[k for k,v in H.items() if v not in(0,0x4000)]; x1=max(k[0] for k in ks); y1=max(k[1] for k in ks)
        for y in range(0,min(y1+1,22)): print('%2d'%y,' '.join('%04X'%H.get((x,y),0x4000) for x in range(0,min(x1+1,22))))

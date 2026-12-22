"""kachel.py OUT.png name=ROOM,x,y,z,SIDE,q,k ... : single wall tiles at 5 x with names; each also 2 x 2 repeated (does it tile?)"""
from abwicklung import *
def tim(t): r,x,y,z,sd,q,k=t; return Image.frombytes('RGB',(16,16),bytes(v for row in range(16) for col in range(16) for v in at0(r,(x,y,z),sd,q,k,col,row)))
if __name__=='__main__':
    L=[]
    for a in sys.argv[2:]:
        n,b=a.split('='); v=b.split(','); t=tim((*map(int,v[:4]),v[4],int(v[5]),int(v[6]))); o=Image.new('RGB',(150,84),(30,30,30)); ImageDraw.Draw(o).text((1,0),n+' '+v[0]+':'+v[5]+','+v[6],fill=(255,255,0)); o.paste(t.resize((64,64),0),(2,14)); r=Image.new('RGB',(32,32)); [r.paste(t,(i*16,j*16)) for i in(0,1) for j in(0,1)]; o.paste(r.resize((64,64),0),(74,14)); L.append(o)
    sheet(L,sys.argv[1])

from skit import *
from PIL import ImageFont
import glob
ft=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Sans-Bold' in p][0]; f=lambda n:ImageFont.truetype(ft,n)
import json
RB=None
CN={59:C59,94:C94,78:(5,5,0),63:(8,8,2),67:(3,1,0),68:(1,1,0)}
def wp(r,U,V,side): return onwall(group(r,U,V),side,*CN[r])
PT={('bild','L'):wp(94,1166,168,'L'),('bild','R'):wp(59,1168,312,'R'),('lampe','L'):wp(59,1079,178,'L'),('lampe','R'):wp(59,1284,194,'R'),('kfenster','R'):wp(68,1200,152,'R'),('kfenster','L'):wp(67,1191,176,'L'),
 ('kerze','R'):wp(63,1251,256,'R'),('kerze','L'):wp(63,1068,280,'L'),('fahne','R'):wp(78,1232,232,'R'),('fahne','L'):wp(78,1102,248,'L'),('kbild','R'):wp(67,1264,200,'R'),('pfanne','R'):wp(68,1173,168,'R')}
PT['fenster','R']=shift(big(diff('R',[(94,C94R,2,1)],[(94,C94R,3,1)],4))); PT['fenster','L']=shift(big(diff('L',[(97,C97,6,1)],[(97,C97,5,1)],4)))
# holes in a window (pixels equal to the wall behind) belong to it: fill the outline row by row
def fill(px,side,win):
    o=dict(px)
    for y in {p[1] for p in px}:
        xs=[p[0] for p in px if p[1]==y]
        for x in range(min(xs),max(xs)+1): o.setdefault((x,y),None)
    return o
def wfix(side,src):
    d=big(diff(side,[src],[(src[0],src[1],src[2]+(1 if side=='R' else -1),src[3])],4)); x0=min(p[0] for p in d); y0=min(p[1] for p in d); o={}
    for y in {p[1] for p in d}:
        xs=[p[0] for p in d if p[1]==y]
        for x in range(min(xs),max(xs)+1): t=tile(src[0],src[1],side,src[2],src[3]+y//16); o[x-x0,y-y0]=t.getpixel((x,15-y%16))
    return o
PT['fenster','R']=wfix('R',(94,C94R,2,1)); PT['fenster','L']=wfix('L',(97,C97,6,1))
FC=haeufig(94,2); ST=haeufig(78,0,3)
def rug():   # the red carpet of room 96 with its gold border: cells by their place
    from collections import Counter
    c={}
    for (x,y),v in hm(96).items():
        if v!=0x4000 and v&0xf000==0 and 3<=x<=14 and 3<=y<=16: c[x,y]=cell(96,x,y,v>>8&15)
    return c
def stelle(P,px,x,y,dz=0):   # furniture: middle of its lowest rows onto the front corner of cell x, y
    V1=max(p[1] for p in px); us=[p[0] for p in px]; m=(min(us)+max(us)+1)//2
    for (U,V),c in px.items(): P.put(U-m+16*(x-y),V-V1+8*(x+y)+14-16*dz,c)
def bau(n,m,h,wr,wl,parts,floor,moeb,scale=3):
    P=Pic(16*(n+m)+8,8*(n+m)+16*h+8,-16*m-4,-16*h-4); R=random.Random(4)
    for y in range(m):
        for x in range(n): P.cell(x,y,0,floor(x,y,R))
    P.wall(0,0,0,'R',wr); P.wall(0,0,0,'L',wl)
    for nme,s,q,row in parts: put(P,0,0,0,s,q,row,PT[nme,s])
    for px,x,y in moeb: stelle(P,px,x,y)
    return P.im.resize((P.W*scale,P.H*scale),0)
if __name__=='__main__':
    n,m=19,15; wr=hall('R',n,5,{0,5,9,13,18}); hdoor(wr,'R',9); wl=hall('L',m,5,{0,5,9,14}); hdoor(wl,'L',5)
    g=lambda r,U,V:group(r,U,V); t=lambda *a:ohneteppich(group(*a))
    parts=[('bild','R',26,18),('fenster','R',6*16,28),('fenster','R',8*16-4,28),('lampe','R',5*16+1,46),('lampe','R',13*16+1,46),('bild','R',14*16+10,18),('fenster','L',2*16,28),('fenster','L',3*16+8,28),('bild','L',10*16+8,18),('lampe','L',9*16,46)]
    moeb=[(g(85,952,264),17,1),(g(85,952,264),2,14),(g(85,1024,267),2,4),(t(85,1182,304),10,8),(g(94,870,332),1,11),(t(96,1166,312),16,5)]
    A=bau(n,m,5,wr,wl,parts,lambda x,y,R:FC[0],moeb)
    n2,m2=11,9; w2=stone('R',n2,5,2); wdoor(w2,'R',5); w3=stone('L',m2,5,3); wdoor(w3,'L',5)
    parts=[('fahne','R',1*16,34),('kerze','R',3*16,34),('kerze','R',7*16+4,34),('kfenster','R',8*16+8,30),('kbild','R',10*16-8,30),('kfenster','L',1*16,30),('kfenster','L',3*16,30),('kerze','L',7*16+4,34),('fahne','L',8*16-4,34)]
    moeb=[(g(78,1325,313),1,1),(g(78,1214,400),4,7),(g(68,1149,385),9,3),(g(63,1166,424),8,6)]
    B=bau(n2,m2,5,w2,w3,parts,lambda x,y,R:R.choice(ST),moeb)
    C=bau(8,8,9,hall('R',8,9,{0,7}),hall('L',8,9,{0,3,7}),[('fenster','R',2*16+8,80),('fenster','R',5*16,80),('bild','R',2*16+12,24),('lampe','L',3*16,110),('bild','L',4*16+4,50)],lambda x,y,R:FC[0],[],2)
    W=A.size[0]+40; F=[('Klavier',85,1024,267),('Festtafel, gedeckt',85,1182,304),('Prunktafel, leer',85,1662,448),('Sessel',94,870,332),('Prunktisch',96,1166,312),('Beistelltisch',88,1102,280),('Lattenkiste',78,1214,400),('Geschirrschrank',68,1118,192)]
    S=Image.new('RGB',(W,A.size[1]+B.size[1]+480),(38,40,48)); d=ImageDraw.Draw(S); d.text((20,14),'Schloss Mercator: Baukasten für den Raumeditor (Probe-Bild)',font=f(30),fill=(255,255,255))
    d.text((20,62),'Festsaal 19 x 15: Bogenwand in jeder Länge, Durchgang, Fenster, Gemälde, Edelstein-Lampen',font=f(18),fill=(255,220,120)); S.paste(A,(20,92)); y=A.size[1]+110
    d.text((20,y),'Küche / Waffenkammer: Steinwand, Holztüren, Fenster, Kerzen, Fahnen',font=f(18),fill=(255,220,120)); S.paste(B,(20,y+28)); x=B.size[0]+50
    d.text((x,y),'Bogenwand mit Höhe 9',font=f(18),fill=(255,220,120)); S.paste(C,(x,y+28)); y+=B.size[1]+50
    d.text((20,y),'Neue Möbel für die Kulisse',font=f(18),fill=(255,220,120)); x=20; y+=28
    for nme,r,U,V in F:
        px=t(r,U,V) if nme.startswith(('Fest','Prunk')) else g(r,U,V); x0=min(p[0] for p in px); y0=min(p[1] for p in px); w=max(p[0] for p in px)-x0+1; h=max(p[1] for p in px)-y0+1; z=2 if w<130 else 1; w2_=max(w*z,130)
        if x+w2_>W: x=20; y+=200
        im=Image.new('RGB',(w,h),(38,40,48)); [im.putpixel((p[0]-x0,p[1]-y0),c) for p,c in px.items()]; S.paste(im.resize((w*z,h*z),0),(x,y+22)); d.text((x,y),nme,font=f(14),fill=(255,255,255)); x+=w2_+16
    S.save(sys.argv[1]); print(S.size)

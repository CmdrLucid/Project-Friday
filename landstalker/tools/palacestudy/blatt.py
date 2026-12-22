from raum import *
from PIL import ImageFont
import glob
ft=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Sans-Bold' in p][0]; f=lambda n:ImageFont.truetype(ft,n)
n,m=17,14
pr=[('p',q) for q in (0,4,10,16)]+[('skull',1),('door',5),('orn',11,15,1),('skull',12)]
pl=[('p',q) for q in (0,6,10,13)]+[('demon',1),('door',7),('orn',11,12,2)]
A=bild(n,m,6,pr,pl,[('R',4,2,'gold'),('R',10,2,'gold'),('L',6,2,'gold'),('L',10,2,'gold')],fl(n,m))
def f2(x,y,R): return gold1 if (x*3+y*5)%11==0 else green
B=bild(7,7,4,[('p',0),('p',3),('p',6),('orn',4,5,1)],[('p',0),('p',3),('p',6),('orn',1,2,1)],[('R',3,1,'iron'),('L',3,1,'iron')],f2,scale=3)
def f3(x,y,R): return eye if (x in(0,8) or y in(0,8)) else ringcell(x-1,y-1,7,7)
C=bild(9,9,9,[('p',0),('p',4),('p',8),('skull',5,3),('skull',1,6),('orn',1,3,1),('orn',5,7,7)],[('p',0),('p',6),('p',8),('demon',1,3),('orn',1,5,1)],[('L',6,4,'gold'),('R',4,4,'gold')],f3,scale=3)
W=max(A.size[0],B.size[0]+C.size[0]+40)+40
S=Image.new('RGB',(W,A.size[1]+max(B.size[1],C.size[1])+230),(38,40,48)); d=ImageDraw.Draw(S)
d.text((20,14),'König Noles Palast: Baukasten für den Raumeditor (Probe-Bild)',font=f(30),fill=(255,255,255))
d.text((20,62),'Großer Raum 17 x 14, Wandhöhe 6: Säulen, Totenkopf, Dämonenbild, Ornament, schmale + breite Tür, goldene Wandfackeln',font=f(18),fill=(255,220,120))
S.paste(A,(20,92)); y=A.size[1]+120
d.text((20,y),'Niedrig (Höhe 4), grüner Boden, Eisenfackeln',font=f(18),fill=(255,220,120)); S.paste(B,(20,y+30))
x=B.size[0]+60; d.text((x,y),'Hoch (Höhe 9), Ornament + rote Augen',font=f(18),fill=(255,220,120)); S.paste(C,(x,y+30))
S.save(sys.argv[1]); print(S.size)

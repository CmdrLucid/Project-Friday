"""sprite_gross.py OUT.png TYPE GFX [TYPE GFX ..]: originals large, back and front (local only)"""
import sys
sys.path.insert(0,'/home/deck/ProjectL/landstalker/tools');import romsprite as R
from PIL import Image,ImageDraw
rom=open('/home/deck/Documents/NonSteamGames/landstalker/landstalker.md','rb').read()
def pic(gfx,anim,frm,typ,ts=0x2000):
 f=R.frame(rom,gfx,anim,frm);p2=R.sprite_palettes(rom,[(typ,ts)],0,0)[16:32]
 x0=min(q[0] for q in f['pieces']);y0=min(q[1] for q in f['pieces']);im=Image.new('RGBA',(max(q[0]+q[2]*8 for q in f['pieces'])-x0,max(q[1]+q[3]*8 for q in f['pieces'])-y0));t=0;px=im.load()
 for x,y,w,h in f['pieces']:
  for cx in range(w):
   for cy in range(h):
    d=f['tiles'][t*32:t*32+32];t+=1
    for r in range(8):
     for c in range(8):
      if r*4+c//2>=len(d):continue
      v=d[r*4+c//2];v=v>>4 if c%2==0 else v&15
      if v and px[x-x0+cx*8+c,y-y0+cy*8+r][3]==0:k=p2[v];px[x-x0+cx*8+c,y-y0+cy*8+r]=(((k>>1)&7)*36,((k>>5)&7)*36,((k>>9)&7)*36,255)
 return im
a=sys.argv[2:];o=Image.new('RGB',(1500,480*(len(a)//2)),(90,103,115));d=ImageDraw.Draw(o)
for r in range(len(a)//2):
 t,g=int(a[2*r]),int(a[2*r+1],0);c=0
 for an in(0,4):
  for f in(0,4,8)[:2]:
   try:i=pic(g,an,f,t)
   except Exception:continue
   i=i.resize((i.width*9,i.height*9),0);o.paste(i,(10+c*370,20+r*480),i);d.text((10+c*370,4+r*480),'%d %s %d %d'%(t,hex(g),an,f));c+=1
o.save(sys.argv[1])

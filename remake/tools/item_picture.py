#!/usr/bin/env python3
"""item_picture.py OUT.png ITEM [ITEM ..]  -- the item pictures of the menu out of the own ROM, enlarged (graphic $23, frame = item number, palette InvItemPal $007896). LOCAL only. Look at them BEFORE an item is modelled."""
import sys,os
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","landstalker","tools")]
import romsprite
from PIL import Image, ImageDraw
r=open(os.path.expanduser("~/Documents/NonSteamGames/landstalker/landstalker.md"),"rb").read();w=lambda a:r[a]<<8|r[a+1]
pal=[(((c>>1)&7)*36,((c>>5)&7)*36,((c>>9)&7)*36) for c in (w(0x7896+2*i) for i in range(16))]
L=[int(a,0) for a in sys.argv[2:]]; S=Image.new("RGB",(len(L)*240,260),(70,70,70)); d=ImageDraw.Draw(S)
for k,i in enumerate(L):
    f=romsprite.frame(r,0x23,0,i*4); im=Image.new("RGBA",(32,32)); px=im.load(); t0=0; x0=min(p[0] for p in f["pieces"]); y0=min(p[1] for p in f["pieces"])
    for x,y,ww,h in f["pieces"]:
        for X in range(ww*8):
            for Y in range(h*8):
                t=t0+(X//8)*h+Y//8; q=t*32+(Y%8)*4+(X%8)//2; b=f["tiles"][q] if q<len(f["tiles"]) else 0; c=(b>>4) if X%2==0 else b&15
                if c and 0<=x-x0+X<32 and 0<=y-y0+Y<32: px[x-x0+X,y-y0+Y]=pal[c]+(255,)
        t0+=ww*h
    S.paste(im.resize((224,224),0),(k*240+8,24),im.resize((224,224),0)); d.text((k*240+8,4),hex(i),fill=(255,255,255))
S.save(sys.argv[1])

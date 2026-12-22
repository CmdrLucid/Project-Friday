from skit import *
S=Image.new('RGB',(1700,1500),(30,30,30)); d=ImageDraw.Draw(S)
def draw(px,X,Y,z,n):
    x0=min(p[0] for p in px); y0=min(p[1] for p in px); w=max(p[0] for p in px)-x0+1; h=max(p[1] for p in px)-y0+1; im=Image.new('RGB',(w,h),KEY)
    for (x,y),c in px.items(): im.putpixel((x-x0,y-y0),c)
    S.paste(im.resize((w*z,h*z),0),(X,Y+14)); d.text((X,Y),'%s %dx%d %d'%(n,w,h,len(px)),fill=(255,255,0)); return w*z,h*z
import collections
X=Y=H=0
for r in (85,88,96,68,59,100,67,78,63,94,97):
    im,ox,oy=fgimg(r); seen=set(); n=0
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            if (x+ox,y+oy) in seen or im.getpixel((x,y))==KEY: continue
            g=group(r,x+ox,y+oy); seen|=set(g)
            if len(g)<90: continue
            w=max(p[0] for p in g)-min(p[0] for p in g)+1; h=max(p[1] for p in g)-min(p[1] for p in g)+1
            if w>210 or X+w+130>1700: 
                if w>210: print('gross',r,w,h,len(g)); continue
                X=0; Y+=H+18; H=0
            a,b=draw(g,X,Y,1,'%d:%d,%d'%(r,x+ox,y+oy)); X+=max(a,118)+4; H=max(H,b)
S=S.crop((0,0,1700,min(1500,Y+H+20))); S.save('grp.png'); print(S.size)

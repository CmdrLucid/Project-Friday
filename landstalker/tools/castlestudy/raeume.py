"""raeume.py OUT.png ROOM [ROOM ...] : original rooms 1:1 with absolute picture points (yellow U, cyan V) and the corner cell of their back walls; --zoom R:U,V,W,H[:fg] ... = crops x 3 with a ruler"""
import sys
from cut import *
def ruler(im,ox,oy,z,step):
    o=Image.new('RGB',(im.size[0]*z+30,im.size[1]*z+14),(30,30,30)); o.paste(im.resize((im.size[0]*z,im.size[1]*z),0),(30,14)); d=ImageDraw.Draw(o)
    for u in range((ox+step-1)//step*step,ox+im.size[0],step):
        d.line([((u-ox)*z+30,8),((u-ox)*z+30,14)],fill=(255,255,0))
        if u%(2*step)==0: d.text(((u-ox)*z+31,0),str(u),fill=(255,255,0))
    for v in range((oy+step-1)//step*step,oy+im.size[1],step): d.line([(24,(v-oy)*z+14),(30,(v-oy)*z+14)],fill=(0,255,255)); d.text((0,(v-oy)*z+9),str(v),fill=(0,255,255))
    return o
def sheet(L,out,W=1560):
    X=Y=H=0; P=[]
    for i in L:
        if X and X+i.size[0]>W: X=0; Y+=H+6; H=0
        P.append((X,Y)); X+=i.size[0]+6; H=max(H,i.size[1])
    S=Image.new('RGB',(W,Y+H),(60,60,60)); [S.paste(i,p) for i,p in zip(L,P)]; S.save(out); print(out,S.size)
if __name__=='__main__':
    a=sys.argv[1:]; L=[]
    if '--zoom' in a:
        a.remove('--zoom')
        for q in a[1:]:
            r,b,*fg=q.split(':'); U,V,w,h=map(int,b.split(',')); im,ox,oy=(fgimg if fg else room)(int(r)); L.append(ruler(im.crop((U-ox,V-oy,U-ox+w,V-oy+h)),U,V,3,16))
    else:
        for r in map(int,a[1:]):
            im,ox,oy=room(r); o=ruler(im,ox,oy,1,32); ImageDraw.Draw(o).text((34,16),'ROOM %d corner %s'%(r,corner(r)),fill=(255,90,90)); L.append(o)
    sheet(L,a[0])

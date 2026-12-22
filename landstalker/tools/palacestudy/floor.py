from base import *
from collections import Counter
MASK=[(u,v) for v in range(16) for u in range(32) if abs(u+.5-16)/2+abs(v+.5-8)<=8]
def cell(r,x,y,z):
    im,ox,oy=room(r); U=16*(x-y)+1184-16; V=8*(x+y)+192-16*z; out=[]
    for u,v in MASK:
        a,b=U+u-ox,V+v-oy
        out.append(im.getpixel((a,b)) if 0<=a<im.size[0] and 0<=b<im.size[1] else (0,0,0))
    return tuple(out)
def pic(c,bg=(60,0,60)):
    im=Image.new('RGB',(32,16),bg)
    for (u,v),p in zip(MASK,c): im.putpixel((u,v),p)
    return im
if __name__=='__main__':
    ids={}; cnt=Counter(); ex={}
    for r in (126,129,127,128,119,117,124,116,138,123,122,170,137):
        H=hm(r); print('== room',r); hs=Counter(v>>8&15 for v in H.values() if v!=0x4000 and v&0xf000==0); 
        cs=[k for k,v in H.items() if v!=0x4000 and v&0xf000==0]
        if not cs: continue
        X0,X1=min(c[0] for c in cs),max(c[0] for c in cs); Y0,Y1=min(c[1] for c in cs),max(c[1] for c in cs)
        for y in range(Y0,Y1+1):
            row=[]
            for x in range(X0,X1+1):
                v=H.get((x,y),0x4000)
                if v==0x4000 or v&0xf000: row.append('  .'); continue
                k=cell(r,x,y,v>>8&15); 
                if sum(map(sum,k))<3000: row.append('  -'); continue
                ids.setdefault(k,len(ids)); cnt[ids[k]]+=1; ex.setdefault(ids[k],(r,x,y,v>>8&15)); row.append('%3d'%ids[k])
            if r in(126,129,127,128,119): print('%2d '%y,' '.join(row)[:150])
    top=cnt.most_common(70); print(len(ids),[(a,b,ex[a]) for a,b in top[:40]])
    S=Image.new('RGB',(10*100,7*64),(60,0,60)); d=ImageDraw.Draw(S); inv={v:k for k,v in ids.items()}
    for n,(a,b) in enumerate(top): S.paste(pic(inv[a]).resize((96,48),0),((n%10)*100,(n//10)*64+12)); d.text(((n%10)*100,(n//10)*64),'%d x%d'%(a,b),fill=(255,255,0))
    S.save('floor.png')

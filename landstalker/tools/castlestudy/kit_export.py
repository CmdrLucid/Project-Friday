"""Shared exporter: finished pieces / wall pictures / stair steps -> roomkit/<name>.json as PLACES in the original rooms (format: kit_castle.py). kit_innen.py, kit_garten.py ... use it."""
from kit_castle import pack,words
from cut import *
import json,os
DIR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
def entry(label,card,group,px,F,b,a,body,r=None,word=None,foot=None,**kw):
    """one placeable piece; footprint from the original room's height map (r), or one word for all cells, or a list"""
    if foot is None:
        if word is not None: foot=[[i,j,word] for j in range(a) for i in range(b)]
        else:
            at_,w=words(r,F,a,b); assert at_,('no floor found around',label); z=at_[2]; foot=[[i,j,(v&0xF000)|(max(0,(v>>8&15)-z)<<8)|(v&0xFF if v&0x3F==0x0E else 0)] for i,j,v in w if v!=0x4000 or b*a==1]
    print(label,[hex(v) for _,_,v in foot][:8]); return {'name':label,'card':card,'group':group,'cells':[b,a],'body':body,'footprint':foot,**kw,**pack(px,(F[0],F[1]+1))}
def wallpic(px,sd,dy=0):   # {(px from the left, row above the picture's lowest cell row)} -> screen offsets from the foot point of the middle cell, the 2:1 steps in phase
    W=max(p[0] for p in px)+1; o={}
    for (c,row),v in px.items():
        n=(W+15)//16; n+=n%2==0; q=c+(16*n-W)//4*2-16*(n//2) if sd=='R' else 0
        if sd=='R': u=q
        else: q=(W-1-c)+(16*n-W)//4*2-16*(n//2); u=-1-q
        o[u-(8 if sd=='R' else -8),(q//2-1-(row+dy))-4]=v
    return o
def mirror(p): return {(-u-1,v):c for (u,v),c in p.items()}
def picture(label,card,R_,L_,k0,dy=0,**kw):
    px=R_ or L_; w=(max(p[0] for p in px)+16)//16; w+=w%2==0; h=(max(p[1] for p in px)+dy+16)//16
    a=wallpic(R_,'R',dy) if R_ else mirror(wallpic(L_,'L',dy)); b=wallpic(L_,'L',dy) if L_ else mirror(wallpic(R_,'R',dy)); print(label,'cells',w,h,'row',k0); return {'label':label,'card':card,'k0':k0,'w':w,'h':h,**kw,'R':pack(a),'L':pack(b)}
def mesh(name,b,a,**kw): return {'mesh':{'file':'proxies/%s.obj'%name,'cells':[20,20,19+b,19+a],'src_cell':[20,20],'src_z':0,'air':True,'floor':0,**kw}}
def save(name,about,pieces={},pictures={},stairs={}):
    J={'about':about,'pieces':pieces,'pictures':pictures,'stairs':stairs}; f=os.path.join(DIR,'roomkit',name+'.json')
    open(f,'w').write('{\n'+',\n'.join(json.dumps(k)+': '+(json.dumps(v) if k=='about' else '{\n'+',\n'.join('  '+json.dumps(a)+': '+json.dumps(b) for a,b in v.items())+'\n}') for k,v in J.items())+'\n}\n'); print(f,os.path.getsize(f)//1024,'KB')
def haeufig_cells(r,z,n):   # the n most frequent floor cells of a room at height z: [(count, x, y)]
    from collections import Counter
    P={}; C=Counter()
    for (x,y),v in hm(r).items():
        if v!=0x4000 and v>>12==0 and v>>8&15==z:
            c=cell(r,x,y,z)
            if sum(map(sum,c))>3000: C[c]+=1; P.setdefault(c,(x,y))
    return [(k,*P[c]) for c,k in C.most_common(n)]

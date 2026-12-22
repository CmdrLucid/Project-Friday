"""Exports the castle study into roomkit/castle.json: furniture, wall pictures and the stair as PLACES in the original rooms (room, U, V per pixel; -1 = one of our own colours,
-2 = see-through), as roomkit/houses.json does. No colours of the game are stored; tools/roomkit_cat.py reads them from the player's ROM.
python3 kit_castle.py   (Pillow)"""
from moebel import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,zlib,base64,struct,blatt
from skit import *
from cut import *
def rgb9(c): return sum(min(7,(v+18)//36)<<(3*i) for i,v in enumerate(c))
def srcgroup(r,U,V,rug=False):
    g=group(r,U,V); g=ohneteppich(g) if rug else g; o={}
    for p,c in g.items():
        a=at(r,*p); o[p]=a if a==c else c
    n=sum(getattr(c,'src',None) is None for c in o.values()); print('  group',r,len(o),'pixels,',n,'covered in the room picture'); assert n<40; return o
def pack(px,F=None):
    """pixels -> {x0, y0 (from the front corner point F), w, h, rooms, data}"""
    F=F or (0,0); x0=min(p[0] for p in px); y0=min(p[1] for p in px); w=max(p[0] for p in px)-x0+1; h=max(p[1] for p in px)-y0+1; rooms=[]; A=[];B=[];R=[]; own=0
    for y in range(h):
        lu=lv=0
        for x in range(w):
            c=px.get((x0+x,y0+y)); s=getattr(c,'src',None)
            if c is None: r,u,v=-2,0,0
            elif s is None: r,u,v=-1,rgb9(c),0; own+=1
            else:
                if s[0] not in rooms: rooms.append(s[0])
                r,u,v=rooms.index(s[0]),s[1]-x,s[2]-y   # (differences: long equal runs, small file)
            R.append(r); A.append(u); B.append(v)
    raw=struct.pack('<%db'%len(R),*R)+struct.pack('<%dh'%len(A),*A)+struct.pack('<%dh'%len(B),*B)
    print('  %d x %d, %d pixels, %d in our own colours'%(w,h,len(px),own))
    return {'x0':x0-F[0],'y0':y0-F[1],'w':w,'h':h,'rooms':rooms,'data':base64.b64encode(zlib.compress(raw,9)).decode()}
def words(r,F,a,b):
    """the footprint in the source room's height map: [[dx, dy, word]] from the back corner cell, heights from the room's floor there"""
    H=hm(r)
    for z in range(0,8):
        d=(F[0]-1184)//16; s=(F[1]+1-208)//8+2*z
        if (d+s)%2: continue
        x,y=(s+d)//2,(s-d)//2; fl=[H.get((x+i,y+j),0x4000) for i in range(-b,2) for j in range(-a,2) if i==1 or j==1]
        g=[v for v in fl if v>>12==0 and v>>8&15==z]
        if g: return (x,y,z),[[i,j,H.get((x-b+1+i,y-a+1+j),0x4000)] for j in range(a) for i in range(b)]
    return None,None
# name: (piece, source of the footprint, own words where the original's do not fit, label)
E={}
def piece(key,label,px,F,a,b,body,word=None,r=None,**kw):
    """body = height of its box in px (depth of the picture), word = height map word of its cells (None = from the source room)"""
    print(key); at_,w=words(r,F,a,b) if r else (None,None)
    if word is not None: w=[[i,j,word] for j in range(a) for i in range(b)]; z=0
    else: z=at_[2]; w=[[i,j,(v&0xF000)|(max(0,(v>>8&15)-z)<<8)|(v&0xFF if v&0x3F==0x0E else 0)] for i,j,v in w]
    print('   footprint',at_,[hex(v) for _,_,v in w])
    E[key]={'name':label,'cells':[b,a],'body':body,'footprint':w,**kw,**pack(px,(F[0],F[1]+1))}
if __name__=='__main__':
    M=alle()
    for k,lab,key,r,body,word in (('buch_R','Bookcase right (room 73)','castle_books_r',73,80,None),('buch_L','Bookcase left (room 88)','castle_books_l',88,80,None),('schrank_L','Castle wardrobe left (room 98)','castle_ward_l',98,64,None),('schrank_R','Castle wardrobe right (room 96)','castle_ward_r',96,64,None),
      ('schrank2_R','Big castle wardrobe (room 88)','castle_ward_big',88,80,None),('anrichte_L','Low sideboard (room 96)','castle_low_l',96,16,None),('anrichte_R','Sideboard (room 100)','castle_low_r',100,32,None),('teller_R','Plate cupboard (room 68)','castle_plates_r',68,64,None),
      ('kommode_L','Chest of drawers (room 65)','castle_drawers',65,32,None),('regal_L','Dresser (room 67)','castle_dresser',67,32,None),('bad','Pool (room 101)','castle_pool',101,16,None),('speer_R','Spear rack right (room 63)','castle_spears_r',63,48,None),('speer_L','Spear rack left (room 63)','castle_spears_l',63,48,None),
      ('bett_klein_R','Castle bed (room 98)','castle_bed',98,16,None),('bett_gross_R','Big castle bed (room 88)','castle_bed_big',88,20,None),('sessel_R','Armchair right (room 74)','castle_chair_r',74,16,None),('sofa_R','Castle sofa (room 85)','castle_sofa',85,16,None),('hocker','Castle stool (room 73)','castle_stool',73,16,None),
      ('spiegel_R','Dressing table (room 100)','castle_vanity',100,16,None),('kamin_L','Fireplace left (room 88)','castle_fire_l',88,32,None),('kamin_R','Fireplace right (room 85)','castle_fire_r',85,32,None),('bett_L','Barracks bed (room 67)','castle_bed_l',67,16,None),('nacht_L','Night stand (room 63)','castle_night',63,16,None),
      ('herd','Hot plate (room 68)','castle_plate',68,16,None),('theke_R','Kitchen counter (room 68)','castle_counter',68,16,None),('grill_R','Grill (room 68)','castle_grill',68,16,None),('kochstelle_R','Cooking stove (room 68)','castle_stove',68,16,None)):
        F,a,b=ORT[k]; piece(key,lab,M[k],F,a,b,body,word,r)
    E['castle_drawers']['footprint']=[[i,j,0x4200] for i,j,_ in E['castle_drawers']['footprint']]   # (the original's first cell carries a pot)
    for key,lab,r,U,V,F,a,b,rug in (('castle_piano','Grand piano (room 85)',85,1024,267,(1056,335),3,3,0),('castle_feast','Laid banquet table (room 85)',85,1182,304,(1264,407),3,8,1),('castle_banquet','Banquet table (room 85)',85,1662,448,(1744,551),3,8,1),
      ('castle_chair_l','Armchair left (room 94)',94,870,332,(864,383),2,1,0),('castle_side_table','Side table (room 88)',88,1102,280,(1120,335),2,3,1),('castle_crate','Plank crate (room 78)',78,1214,400,(1200,455),3,2,0),('table_gold','Gold table (room 96)',96,1166,312,(1168,375),3,3,1)):
        piece(key,lab,srcgroup(r,U,V,rug),F,a,b,32 if key=='castle_piano' else 16,None if r!=85 or V!=448 else 0x4100,r)
    E['castle_stove']['flame']=[24,16,24]   # light point from the back corner cell (x, y, z units): the fires on the plate
    # railing: 1 cell runs without posts + the two posts, set by the composer at the free ends (front edge of the cell)
    G=gelaender('R',3); L=gelaender('L',3); run=lambda g,sl:{(u-16,v-sl*8):c for (u,v),c in g.items() if 16<=u<32}
    post={(u-1200,v-424):c for (u,v),c in free(poly(88,[(1199,400),(1208,400),(1208,425),(1199,425)]),STONE_BG|HALL_BG).items()}
    # R: along the cell's front left edge (y + 1), from (-16, -8) to (0, 0) before the front corner; L: along its front right edge (x + 1), from (0, 0) up to (16, -8)
    RAIL={'castle_rail_r':({(u-16,v-8):c for (u,v),c in run(G,1).items()},'Railing right (room 94)'),'castle_rail_l':(run(L,-1),'Railing left (room 94)')}
    for k,(p,lab) in RAIL.items(): print(k); E[k]={'name':lab,'cells':[1,1],'body':20,'edge':'y' if k[-1]=='r' else 'x','footprint':[[0,0,0x4100]],**pack(p)}
    E['castle_rail_post']={'name':'post','part':True,'cells':[1,1],'body':24,'footprint':[],**pack({(u-3,v+2):c for (u,v),c in post.items()})}
    # light shapes: near-final 3D models of remake/recipes/castle_kit (back corner cell 20, 20, floor 0); three pieces have the confirmed model of their original room
    LK=dict(castle_books_r='books_r',castle_books_l='books_l',castle_ward_l='ward_l',castle_ward_r='ward_r',castle_ward_big='ward_big',castle_low_l='low_l',castle_low_r='low_r',castle_plates_r='plates_r',castle_drawers='drawers',castle_dresser='dresser',castle_pool='pool',
      castle_spears_r='spears_r',castle_spears_l='spears_l',castle_bed='bed',castle_bed_big='bed_big',castle_chair_r='chair_r',castle_chair_l='chair_l',castle_sofa='sofa',castle_stool='stool',castle_vanity='vanity',castle_fire_l='fire_l',castle_fire_r='fire_r',castle_night='night',
      castle_plate='plate',castle_counter='counter',castle_grill='grill',castle_stove='stove',castle_feast='feast',castle_banquet='banquet',castle_crate='crate',castle_rail_r='rail_r',castle_rail_l='rail_l')
    for k,m in LK.items():
        b,a=E[k]['cells']; E[k]['light']={'mesh':{'file':'proxies/castle_kit_%s.obj'%m,'cells':[20,20,20+b-(k!='castle_rail_l'),20+a-(k!='castle_rail_r')],'src_cell':[20,20],'src_z':0,'air':True,'floor':0}}
    for k,f,c,sc,z in (('castle_bed_l','castle_bed_67',[15,13,17,14],[15,13],0),('castle_side_table','table_88',[17,22,19,23],[17,22],16)): E[k]['light']={'mesh':{'file':'proxies/%s.obj'%f,'cells':c,'src_cell':sc,'src_z':z,'air':True,'floor':z}}
    piano=[open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data','proxies',f)).read() for f in ('piano_85_case.obj','piano_85_lid.obj')]; n=piano[0].count('\nv ')
    lid='\n'.join(('f '+' '.join(str(int(q.split('/')[0])+n) for q in l.split()[1:])) if l.startswith('f ') else l for l in piano[1].split('\n') if l.startswith(('v ','f ')))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data','proxies','castle_kit_piano.obj'),'w').write(piano[0].rstrip('\n')+'\n'+lid+'\n'); E['castle_piano']['light']={'mesh':{'file':'proxies/castle_kit_piano.obj','cells':[13,21,16,25],'src_cell':[14,22],'src_z':0,'air':True,'floor':0}}
    # wall pictures: from the foot line of the middle of a cell; k = their usual row, dy = px above that row
    def wall(px,side):   # {(column, row above the foot)} -> screen offsets, the 2:1 steps kept in phase
        W=max(p[0] for p in px)+1; o={}
        for (c,row),v in px.items():
            q=(c-W//2+8) if side=='R' else (W-1-c-W//2+8); s_=v.src; u=q if side=='R' else -1-q; o[u-(8 if side=='R' else -8),(q//2-1-row)-4]=v
        return o
    def og(r,U,V,side): 
        g=srcgroup(r,U,V); x,y,z=blatt.CN[r]; o={}
        for (a,b),c in g.items():
            n=a-1184-16*(x-y); col=n if side=='R' else -1-n; o[n,8*(x+y)-16*z+192+col//2-1-b]=c
        x0=min(p[0] for p in o); x0-=x0%2; y0=min(p[1] for p in o); return {(p[0]-x0,p[1]-y0):c for p,c in o.items()}
    def win(side,src):
        d=big(diff(side,[src],[(src[0],src[1],src[2]+(1 if side=='R' else -1),src[3])],4)); x0=min(p[0] for p in d); x0-=x0%2; y0=min(p[1] for p in d); o={}
        for y in {p[1] for p in d}:
            xs=[p[0] for p in d if p[1]==y]
            for x in range(min(xs),max(xs)+1): o[x-x0,y-y0]=wallpx(src[0],src[1],side,src[2],src[3]+y//16,x,15-y%16)
        return o
    T={'painting':('Painting',1,2,og(59,1168,312,'R'),og(94,1166,168,'L'),None),'lamp_jewel':('Jewel lamp',2,14,og(59,1284,194,'R'),og(59,1079,178,'L'),'lamp'),'window_hall':('Arched window',1,12,win('R',(94,C94R,2,1)),win('L',(97,C97,6,1)),None),
       'window_stone':('Small window',2,0,og(68,1200,152,'R'),og(67,1191,176,'L'),None),'candles':('Candles',2,2,og(63,1251,256,'R'),og(63,1068,280,'L'),'fire'),'flag':('Flag',2,2,og(78,1232,232,'R'),og(78,1102,248,'L'),None),
       'picture_small':('Small picture',2,0,og(67,1264,200,'R'),None,None),'pans':('Pan',2,0,og(68,1173,168,'R'),None,None)}
    P={}
    for k,(lab,k0,dy,R_,L_,li) in T.items():
        print(k); w=(max(p[0] for p in R_)+16)//16; h=(max(p[1] for p in R_)+dy+16)//16; w+=w%2==0; o={'label':lab,'card':{'painting':'Image 1','lamp_jewel':'Lamp','window_hall':'Window','window_stone':'Slit','candles':'Candles','flag':'Flag','picture_small':'Image 2','pans':'Pan'}[k],'on':'castle_hall' if k in('painting','lamp_jewel','window_hall') else 'castle_stone','k0':k0,'w':w,'h':h,**({'light':li} if li else {})}
        for sd,px in (('R',R_),('L',L_)):
            if px is None:   # drawn on one wall only: mirrored
                px=R_; o[sd]={**pack({(-u-1,v-dy):c for (u,v),c in wall(px,'R').items()})}; continue
            o[sd]=pack({(u,v-dy):c for (u,v),c in wall(px,sd).items()})
        print('   cells',w,h); P[k]=o
    # stair: start columns, the repeating step (32 px), the last tread with its gold edge, the block's end, the post. Origin = front corner of the first carpet cell (960, 416)
    F=(960,416); t=treppe(4); st={'start':pack({p:c for p,c in t.items() if p[0]<1008 or (p[0]<1040 and p[1]>(410-(p[0]+32-1024)//2 if p[0]<1024 else 378-(p[0]+32-1056)//2))},F),'step':pack({p:c for p,c in t.items() if 1040<=p[0]<1072 and not (p[1]>=346-(p[0]-1056)//2+1 if p[0]>=1056 else p[1]>=378-(p[0]-1024)//2+1)},F),
        'under':pack({(u,v):wallpx(94,C94,'L',7,k,(u-992)%8+8,15-b) for u in range(1040,1048) for k in range(3) for b in range(16) for v in [415-(u-992)//2-(16*k+b)]},F)}
    o={(u-336,v-54):c for (u,v),c in poly(88,[(1343,368),(1376,351),(1417,371),(1384,388)]).items()}; st['top']=pack(o,F); st['post']=pack(free(poly(59,[(1040,303),(1048,303),(1048,331),(1040,331)]),HALL_BG),F)
    J={'about':'Mercator castle for the room editor (2026-12-22, tools/castlestudy/kit_castle.py makes this file; README there). Pieces as places in the original rooms: rooms = list, data = zlib(int8 room index per pixel (-1 one of our own 9 bit colours, -2 see-through), int16 U - column, int16 V - row), x0 / y0 = top left from the front corner of the front cell. cells = [along x, along y], body = height of the box in px (depth of the picture), footprint = [dx, dy, height map word] from the back corner cell (the original rooms own words). No colours of the game in here.','pieces':E,'pictures':P,'stair':st}
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','roomkit','castle.json'); open(f,'w').write('{\n'+',\n'.join(json.dumps(k)+': '+(json.dumps(v) if k=='about' else '{\n'+',\n'.join('  '+json.dumps(a)+': '+json.dumps(b) for a,b in v.items())+'\n}') for k,v in J.items())+'\n}\n'); print(os.path.getsize(f)//1024,'KB')

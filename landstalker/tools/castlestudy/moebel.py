"""The castle furniture as finished pieces: moebel()[name] = {(U, V): colour}. What stood in front is completed (see the comments)."""
from cut import *
def rim(px,F,a,b,h,where=None):   # black outline of the box (in the polygon only)
    for u,(t,v) in span(F,a,b,h).items():
        for p in ((u,t),(u,v)):
            if where is None or inside(where,p[0]+.01,p[1]+.01): px[p]=(0,0,0)
    for u in (F[0]-16*b,F[0]+16*a-1):
        t,v=span(F,a,b,h)[u]
        for w in range(t,v+1):
            if where is None or inside(where,u+.01,w+.01): px[u,w]=(0,0,0)
    return px
def fill(px,P,d,times=12):   # hole filled from the piece itself: repeat the pattern along d
    o=dict(px); H=[p for p in px if inside(P,p[0]+.01,p[1]+.01)]
    for p in H:
        for k in range(1,times):
            q=(p[0]+d[0]*k,p[1]+d[1]*k)
            if q in px and not inside(P,q[0]+.01,q[1]+.01): o[p]=px[q]; break
        else: print('  no source for',p)
    return o
def flat(px,P,c):
    return {p:(c if inside(P,p[0]+.01,p[1]+.01) else v) for p,v in px.items()}
def boxes():
    M={}
    M['buch_R']=box(73,(1072,439),1,4,80,0)
    F=(1136,247); p=box(88,F,4,1,80,0)   # in front: fire column (right frame), fireplace (side)
    H=[(1187,130),(1202,130),(1202,235),(1187,235)]; p=patch(p,H,74,(-16,96),'book L frame',12)
    H=[(1119,200),(1136,208),(1136,250),(1119,250)]; p=fill(p,H,(0,-8)); M['buch_L']=rim(p,F,4,1,80,[(1119,200),(1136,208),(1136,250),(1119,250)])
    M['schrank_L']=box(98,(1104,263),2,1,64,0)
    M['schrank2_R']=box(88,(1456,359),1,5,80,0)
    F=(1248,255); p=box(96,F,1,2,64,0); L=M['schrank_L']   # in front: bed. Front from the left wardrobe (mirrored), side repeated
    s=span(F,1,2,64); n=0
    for (u,v) in list(p):
        if u>=1248 and v>=238-(u-1248)//2-3: p[u,v]=p[u,v-16] if v-16>=0 and (u,v-16) in p else p[u,v]
        elif u<1248 and v>=237: p[u,v]=L.get((1104+1247-u,v+8),(0,0,0))
    M['schrank_R']=rim(p,F,1,2,64,[(1210,225),(1266,225),(1266,260),(1210,260)])
    M['anrichte_L']=box(96,(1120,255),2,1,16,0)
    F=(1200,247); p=box(100,F,1,2,32,0); H=[(1200,221),(1217,212),(1217,250),(1200,250)]; p=fill(p,H,(0,-4)); M['anrichte_R']=rim(p,F,1,2,32,[(1200,205),(1217,205),(1217,250),(1200,250)])
    M['teller_L']=box(68,(1056,287),5,1,48,0)
    M['teller_R']=box(68,(1392,327),1,2,64,0)
    F=(1056,319); p=box(65,F,3,1,32,0)   # on it: a pot. Top repeated along the wall, front edge and drawers from the next column
    p=fill(p,[(1072,250),(1101,250),(1101,266.5),(1072,281)],(-8,4)); M['kommode_L']=rim(p,F,3,1,32,[(1060,240),(1104,240),(1104,262),(1060,284)])
    F=(1136,279); p=box(67,F,3,1,32,0); K=box(65,(1056,319),3,1,32,0)   # in front: wardrobe (left side), cup + vase on top
    p=fill(p,[(1130,232),(1134,219),(1162,215),(1162,232),(1136,245),(1130,245)],(8,-4)); H=[(1119,225),(1136,233),(1136,282),(1119,282)]; o={q:K.get((q[0]-80,q[1]+40)) for q in p if inside(H,q[0]+.01,q[1]+.01)}
    p.update({q:c for q,c in o.items() if c}); M['regal_L']=rim(p,F,3,1,32,[(1118,215),(1170,205),(1170,226),(1136,282),(1118,282)])
    F=(1216,287); p=box(101,F,4,4,16,0); p=fill(p,[(1151,240),(1169,249),(1169,268),(1151,268)],(16,8)); M['bad']=rim(p,F,4,4,16)
    E=box(63,(1216,303),1,2,48,0)   # end of the short rack: its side is free
    def boden(p):   # the room's floor between the spears = shadow
        lo={}
        for u,v in p: lo[u]=max(lo.get(u,0),v)
        return {q:((0,0,0) if q[1]>lo[q[0]]-16 and max(c)-min(c)<14 and max(c)<130 else c) for q,c in p.items()}
    F=(1232,391); p=box(63,F,1,3,48,0); p={q:(E[q[0]-16,q[1]-88] if q[0]>=1232 else c) for q,c in p.items()}; M['speer_R']=rim(boden(p),F,1,3,48)
    F=(1104,327); p=box(63,F,5,1,48,0); p={q:(E[1216+1103-q[0],q[1]-24] if q[0]<1104 and q[1]>q[0]//2-552+281 else c) for q,c in p.items()}; M['speer_L']=rim(boden(p),F,5,1,48)
    return M
def betten():
    M={}
    b=poly(98,[(1260,279),(1260,298),(1293,315),(1327,298),(1337,291),(1343,286),(1344,252),(1336,244),(1322,242),(1311,246),(1308,255),(1292,263)]); Z=[(1312,230),(1360,230),(1360,285),(1312,285)]; b=without(free(b,zone=Z),[(1300,240),(1311.5,240),(1311.5,250),(1308,257),(1300,260)]); b=edge(b,(1258,282),(1306,258),1,False); b=edge(edge(b,(1258,297),(1292,314),-1,False),(1293,314),(1349,286),-1,False); M['bett_klein_R']={q:c for q,c in b.items() if not (q[0]>1312 and q[1]>294 and c[0]>c[2]+60)}
    P=[(1229,279),(1229,299),(1274,322),(1281,322),(1327,299),(1337,291),(1343,286),(1344,258),(1336,246),(1318,238),(1302,234),(1292,240),(1290,247),(1276,254)]
    g=patch(poly(88,P),[(1307,288),(1312,285),(1341,270),(1348,270),(1348,326),(1307,326)],98,(0,0),'big bed: end behind the table',4); Z=[(1300,225),(1360,225),(1360,285),(1300,285)]; g=without(free(g,zone=Z),[(1318,236),(1328,236),(1328,248),(1318,243.5)]); g=edge(edge(g,(1228,281),(1290,250),1,False),(1280,319),(1348,285),-1,False); M['bett_gross_R']=g
    S=[(1249,319),(1265,311),(1265,306),(1270,301),(1277,301),(1286,305),(1293,312),(1294,317),(1296,317),(1296,349),(1284,349),(1283,353),(1275,353),(1275,344),(1262,336),(1254,330),(1254,336),(1249,336)]
    M['sessel_R']=free(poly(74,S),zone=[(1262,290),(1300,290),(1300,331),(1286,331),(1262,315)])
    s=poly(85,[(1389,313),(1407,304),(1408,297),(1413,293),(1420,292),(1462,313),(1469,320),(1470,325),(1472,325),(1472,358),(1457,358),(1456,362),(1449,362),(1449,350),(1398,325),(1398,330),(1389,330)])
    s=patch(s,[(1453,290),(1486,290),(1486,370),(1459,370),(1459,346),(1463,338),(1463,322),(1453,318)],74,(-172,-8),'sofa: end behind the fire column',10); M['sofa_R']=free(s,zone=[(1405,285),(1480,285),(1480,339),(1462,339),(1405,310)])
    p=free(poly(73,[(1165,407),(1183,400),(1186,400),(1201,407),(1201,424.5),(1188,431),(1187,432),(1182,432),(1182,431),(1165,431)]))
    for u in range(1183,1187): p[u,432]=(72,72,36) if u in(1184,1185) else (0,0,0); p[u,433]=(0,0,0)   # foot behind the carpet
    p.update({(2369-u,v):c for (u,v),c in list(p.items()) if u<=1175 and v>=417})   # right leg = left leg mirrored
    M['hocker']={q:c for q,c in p.items() if not (1188<=q[0]<=1193 and 420<=q[1]<=431)}
    M['pritsche_R']=poly(67,[(1280,256),(1298,247),(1344,270),(1344,292),(1336,292),(1335,284),(1331,286),(1331,296),(1323,296),(1322,284),(1287,266),(1287,273),(1279,273)])
    G=(72,72,72)
    # vanity with mirror: the room picture ends at its right side (side face completed)
    p=box(100,(1232,263),1,2,16,0); sp=free(poly(100,[(1214,228),(1215,212),(1217,204),(1223,199),(1232,199),(1239,205),(1244,216),(1246,232),(1246,240),(1240,240)]),zone=[(1200,190),(1260,190),(1260,250),(1200,250)])
    p.update({q:c for q,c in sp.items() if q not in p})
    for u in range(1233,1248):
        k=(u-1232)//2
        for v in range(249-k,263-k): p[u,v]=G
        if u>1242:
            for v in range(span((1232,263),1,2,16)[u][0]+1,249-k): p[u,v]=(108,108,108) if (u,v) not in sp else p[u,v]
    M['spiegel_R']=rim(p,(1232,263),1,2,16,[(1232,241),(1249,238),(1249,266),(1232,266)])
    # fireplaces: built in between wall pillars, so the free end and that end of the mantle are completed
    def kamin(r,F,a,b,uhr,side):
        p=box(r,F,a,b,32,0); s=span(F,a,b,32); free_=(lambda u:u<F[0]) if side<0 else (lambda u:u>=F[0])
        rot=[q for q in p if p[q] in((108,0,0),(36,36,0)) and not free_(q[0]) and q[1]<s[q[0]][0]+9]
        from collections import Counter
        par={k:Counter(p[q] for q in rot if (q[0]%2,q[1]%2)==k).most_common(1)[0][0] for k in((0,0),(0,1),(1,0),(1,1))}
        for (u,v) in list(p):
            if not free_(u): continue
            k=(F[0]-1-u)//2 if side<0 else (u-F[0])//2; front=F[1]-32-k   # front edge of the mantle on the free end
            p[u,v]=par[u%2,v%2] if v<front else (180,180,180) if v==front else (108,108,108) if v<front+3 else (0,0,0) if v==front+3 else G
        for v in range(F[1]-31,F[1]): p[(F[0] if side<0 else F[0]-1),v]=(180,180,180) if v<F[1]-1 else (0,0,0)
        rim(p,F,a,b,32,[(F[0]-16*b-1,F[1]-80),(F[0]+16*a+1,F[1]-80),(F[0]+16*a+1,F[1]+2),(F[0]-16*b-1,F[1]+2)])
        c=free(poly(r,uhr)); B={(u+side*2*k,v-k) for u,v in c for k in range(4)}   # clock with its body behind (cut by the pillar in the room)
        for u,v in B:
            if (u,v) not in c: p[u,v]=(0,0,0) if any((u+i,v+j) not in B for i,j in((1,0),(-1,0),(0,1),(0,-1))) else (36,36,0)
        p.update(c); return p
    M['kamin_L']=kamin(88,(1104,263),2,1,[(1105,200),(1119,200),(1120,221),(1105,227)],-1)
    M['kamin_R']=kamin(85,(1328,295),1,2,[(1313,231),(1328,231),(1328,258),(1313,250)],1)
    return M
def treppe(n):
    """carpet stair with railing up along a left wall, n steps (each 2 cells long, 16 px high); absolute points of room 59, foot of the side wall through (992, 415)"""
    o={}
    for u in range(928,976+32*n):
        i=max(0,(u-1040)//32) if u>=1008 else 0; s=u-32*i; d=32*i   # source column (1008..1071 repeat)
        if u>=1072: i=(u-1040)//32; s=u-32*i; d=32*i
        else: s=u; d=0
        k=(s-945)//32; top=376-32*k-(s-945-32*k)//2 if s>=944 else 399-(s-930)//2
        if s in(944,976,1008,1040): top=377-32*((s-944)//32)
        if s<976: bot=400+(s-930)//2 if s<960 else 415-(s-960)//2
        elif s<992: bot=408+(s-976)//2
        elif s<1040: bot=415-(s-992)//2
        elif s<1056: bot=378-(s-1024)//2
        else: bot=346-(s-1056)//2
        for v in range(top,bot+1): o[u,v-d]=at(59,s,v)
        if u>=1040:   # side wall under the hanging steps: hall wall, seen from the foot line up
            foot=415-(u-992)//2
            for t in range(foot-(bot-d)):
                T=tile(94,C94,'L',7,min(2,t//16)); o[u,foot-t]=T.getpixel(((u-992)%8+8,15-t%16)) if t else (0,0,0)
    return o
def gelaender(side,n):
    """railing of any length: n cells, a post at both ends; free between the balusters. Origin: foot line starts at (0, 0), left end"""
    U0,V0=(984,316) if side=='R' else (1072,343); o={}; sl=1 if side=='R' else -1; w=16*n
    olive={(108,108,72),(144,144,108),(72,72,36),(36,36,0)}
    for c in range(w):
        s=c%8; base=V0+sl*(s//2)
        for v in range(base-20,base+1):
            p=at(94,U0+s,v); t=v-base
            if p in olive and t<-1: continue
            if t<-18 and not black(p) and max(p)-min(p)>8: continue
            o[c,t+sl*(c//2)]=p
    for c0 in (-3,w-3):   # posts of room 88
        P=free(poly(88,[(1199,400),(1208,400),(1208,425),(1199,425)]),STONE_BG|HALL_BG)
        for (u,v),p in P.items(): o[c0+u-1200,v-424+sl*((c0+3)//2)+2]=p
    return o
def stube():   # guards' rooms and kitchen (stone rooms)
    M={}
    # in front of the bed: night stand
    p=poly(67,[(1184,214),(1213,199),(1217,201),(1217,209),(1229,215),(1264,232),(1264,249),(1236,264),(1229,264),(1184,241)])
    p=patch(p,[(1180,216),(1187,221),(1199,227),(1200,262),(1180,262)],63,(48,152),'barracks bed: corner behind the night stand',3); p=edge(p,(1217,209),(1263,232)); p=edge(edge(p,(1184,240),(1229,262),-1),(1236,262),(1263,249),-1); M['bett_L']=p
    F=(1280,383); p=box(63,F,2,1,16,0)   # in front: bed. Left drawer = right drawer, side plain
    for (u,v) in list(p):
        if 1280<=u<1296 and v>F[1]-14-(u-1280)//2: p[u,v]=p.get((u+16,v-8),p[u,v])
        elif u<1280 and v>F[1]-15-(1279-u)//2: p[u,v]=(72,36,0)
    p={q:((72,36,0) if q[0]<1282 and max(c)-min(c)<9 and max(c)>30 else c) for q,c in p.items()}; M['nacht_L']=rim(p,F,2,1,16)
    # kitchen row: every piece ends free (right end behind the next piece completed)
    F=(1184,239); p=box(68,F,2,2,16,0)
    for (u,v) in list(p):
        if u>=1198 and v>=F[1]-20-(u-1184)//2: p[u,v]=p[1183-(u-1184),v]
    H=rim(p,F,2,2,16); M['herd']=H
    end=lambda F,u,v:H.get((1184+u-F[0],v-F[1]+239),(0,0,0))
    F=(1264,263); p=box(68,F,1,4,16,0)
    for (u,v) in list(p):
        f=F[1]-16-(u-1264)//2
        if u>=1264: p[u,v]=end(F,u,v) if v>f-1 else p.get((u-32,v-16),p[u,v])
    p=rim(p,F,1,4,16); T=[(1228,200),(1237,200),(1242,205),(1243,209),(1243,221),(1239,223),(1236,225),(1227,225),(1224,223),(1221,221),(1221,208),(1223,204)]
    t=free(poly(68,T),STONE_BG)
    for k in (0,1): p.update({(u+32*k,v+16*k):c for (u,v),c in t.items()})
    M['theke_R']=p
    F=(1312,287); p=box(68,F,1,3,16,0); dk={(144,144,108):(108,108,72),(108,108,72):(72,72,36)}
    for (u,v) in list(p):
        if u<1312 and v>F[1]-13-(1311-u)//2 and u>1284:
            q=(u-8,v-4)
            while q[0]>1284: q=(q[0]-8,q[1]-4)
            p[u,v]=p.get(q,p[u,v])
    for (u,v) in list(p):
        if u>=1312 and v>F[1]-13-(u-1312)//2: c=p.get((1311-(u-1312),v),(0,0,0)); p[u,v]=dk.get(c,c)
    for v in range(240,290):
        for u in (1264,1265,1266):
            if (u,v) in p and v>F[1]-40+3+(u-1264)//2: p[u,v]=p.get((u+8,v+4),p[u,v])
    M['grill_R']=rim(p,F,1,3,16)
    F=(1344,319); p=box(68,F,2,3,16,0); p={q:(end(F,*q) if q[0]>=1357 else c) for q,c in p.items()}; rim(p,F,2,3,16)
    M['kochstelle_R']=p
    return M
# front corner point (absolute, room of the piece), cells right (depth of a right wall piece), cells left
ORT={'buch_R':((1072,439),1,4),'buch_L':((1136,247),4,1),'schrank_L':((1104,263),2,1),'schrank2_R':((1456,359),1,5),'schrank_R':((1248,255),1,2),'anrichte_L':((1120,255),2,1),'anrichte_R':((1200,247),1,2),
 'teller_L':((1056,287),5,1),'teller_R':((1392,327),1,2),'kommode_L':((1056,319),3,1),'regal_L':((1136,279),3,1),'bad':((1216,287),4,4),'speer_R':((1232,391),1,3),'speer_L':((1104,327),5,1),
 'bett_klein_R':((1296,311),3,2),'bett_gross_R':((1280,319),4,3),'sessel_R':((1280,351),1,2),'sofa_R':((1456,359),1,4),'hocker':((1184,431),1,1),'pritsche_R':((1328,295),1,3),'spiegel_R':((1232,263),1,2),
 'kamin_L':((1104,263),2,1),'kamin_R':((1328,295),1,2),'bett_L':((1232,263),2,3),'nacht_L':((1280,383),2,1),'herd':((1184,239),2,2),'theke_R':((1264,263),1,4),'grill_R':((1312,287),1,3),'kochstelle_R':((1344,319),2,3)}
def alle():
    M=boxes(); M.update(betten()); M.update(stube()); return M
def setz(P,M,n,x,y,z=0):
    """piece n, front cell x, y"""
    F=ORT[n][0]
    for (u,v),c in M[n].items(): P.put(u-F[0]+16*(x-y),v-F[1]+8*(x+y)+15-16*z,c)
if __name__=='__main__':
    M=boxes(); L=[(k,v[0] if isinstance(v,tuple) else v) for k,v in M.items()]
    show(L[:8],sys.argv[1]+'1.png'); show(L[8:],sys.argv[1]+'2.png'); show(list(betten().items()),sys.argv[1]+'3.png'); show(list(stube().items()),sys.argv[1]+'4.png'); show([('treppe 2',treppe(2)),('treppe 4',treppe(4)),('gel R3',gelaender('R',3)),('gel L4',gelaender('L',4))],sys.argv[1]+'5.png')

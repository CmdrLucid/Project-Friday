"""Second castle sheet: every new piece of furniture, the stair and the railing in five furnished rooms + a list. python3 moebelblatt.py OUT.png"""
from moebel import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))   # palacestudy has a blatt.py too
from blatt import PT,f,FC,ST
def nine(r,x0,y0,x1,y1,mid=None):
    z=lambda x,y:cell(r,x,y,hm(r)[x,y]>>8&15); xm,ym=(x0+1,y0+3); return dict(a=(x0,x1),T={(i,j):z({0:x0,1:xm,2:x1}[i],{0:y0,1:ym,2:y1}[j]) for i in range(3) for j in range(3) if (i,j)!=(1,1)},M=mid or z(xm,ym))
def rugs():
    R=nine(88,4,2,14,12); z=lambda x,y:cell(88,x,y,hm(88)[x,y]>>8&15); R['T'][2,1]=z(14,7); R['T'][1,2]=z(6,12); bl={p:c for p,c in zip(MASK,R['T'][0,2])}; R['T'][2,0]=tuple(bl[31-u,v] for u,v in MASK)   # right tip: a wardrobe stands on it, = left tip mirrored
    G=nine(67,5,3,9,7); z=lambda x,y:cell(67,x,y,hm(67)[x,y]>>8&15); G['T'][0,1]=z(5,4); G['T'][2,1]=z(9,5); G['T'][1,0]=z(6,3); G['T'][1,2]=z(7,7)
    G['M']=tuple(((72,36,0),(0,108,36))[((u+1)//2+v)%2] for u,v in MASK)   # middle = the weave of the edge cells (a table stands on the original's middle)
    w=dict(zip(MASK,G['M']))   # edge cells: the outline of the table on the inner side goes
    for k,t in {(0,1):lambda u,v:u>=16 and v>=7,(1,0):lambda u,v:u<=15 and v>=7}.items(): G['T'][k]=tuple(w[p] if black(c) and t(*p) else c for p,c in zip(MASK,G['T'][k]))
    return R,G
RUG=rugs()
def rug(P,k,x0,y0,x1,y1,z=0):
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            i=0 if x==x0 else 2 if x==x1 else 1; j=0 if y==y0 else 2 if y==y1 else 1
            P.cell(x,y,z,RUG[k]['M'] if (i,j)==(1,1) else RUG[k]['T'][i,j])
def raum(n,m,h,wr,wl,floor):
    P=Pic(16*(n+m)+8,8*(n+m)+16*h+8,-16*m-4,-16*h-4); R=random.Random(4)
    for y in range(m):
        for x in range(n): P.cell(x,y,0,floor(R))
    P.wall(0,0,0,'R',wr); P.wall(0,0,0,'L',wl); return P
HF=lambda R:FC[0]; SF=lambda R:R.choice(ST)
def teile(P,L):
    for n,s,q,row in L: put(P,0,0,0,s,q,row,PT[n,s])
def moebeln(P,M,L):   # from the back to the front
    for t in sorted(L,key=lambda t:(t[1]+t[2])): 
        if callable(t[0]): t[0]()
        else: setz(P,M,*t)
def schlafzimmer(M):
    n,m=20,14; P=raum(n,m,6,hall('R',n,6,{0,6,11,19}),hall('L',m,6,{0,5,13}),HF); rug(P,0,3,3,15,11)
    teile(P,[('fenster','R',12*16+8,30),('fenster','R',16*16,30),('lampe','R',11*16+1,62)])
    moebeln(P,M,[('schrank2_R',5,0),('spiegel_R',8,0),('hocker',8,2),('bett_gross_R',13,3),('sofa_R',18,0),('kamin_L',0,2),('buch_L',0,8),('anrichte_L',0,11),('sessel_R',6,10)]); return P
def bibliothek(M):
    n,m=12,12; P=raum(n,m,6,hall('R',n,6,{0,11}),hall('L',m,6,{0,11}),HF); teile(P,[('fenster','R',10*16-8,30)])
    moebeln(P,M,[('buch_R',4,0),('buch_R',8,0),('buch_L',0,4),('buch_L',0,8),('schrank_R',11,0),('buch_R',6,6),('hocker',9,6),('schrank_L',0,11),('kamin_R',9,9)][:8]); return P
def bad(M):
    n,m=12,10; P=raum(n,m,6,hall('R',n,6,{0,5,11}),hall('L',m,6,{0,9}),HF); teile(P,[('fenster','R',6*16+8,30),('fenster','R',8*16+8,30),('lampe','R',5*16+1,62),('fenster','L',5*16,30),('fenster','L',7*16,30)])
    moebeln(P,M,[('anrichte_R',2,0),('spiegel_R',4,0),('bad',8,6),('hocker',3,3),('anrichte_L',0,6)]); return P
def kueche(M):
    n,m=16,12; w=stone('R',n,6,2); v=stone('L',m,6,3); P=raum(n,m,6,w,v,SF); rug(P,1,5,5,10,9)
    teile(P,[('kfenster','R',3*16,46),('kfenster','R',6*16,46),('kfenster','R',9*16,46),('pfanne','R',11*16,40),('kfenster','L',5*16,62),('kerze','L',10*16,50)])
    moebeln(P,M,[('herd',1,1),('theke_R',5,0),('grill_R',8,0),('kochstelle_R',11,1),('teller_R',13,0),('teller_L',0,6),('regal_L',0,10)]); return P
def wache(M):
    n,m=14,12; P=raum(n,m,6,stone('R',n,6,5),stone('L',m,6,6),SF)
    teile(P,[('fahne','R',5*16,46),('kerze','R',9*16,46),('kbild','R',12*16,46),('kerze','L',7*16+8,56)])
    moebeln(P,M,[('speer_R',3,0),('speer_L',0,4),('nacht_L',0,6),('bett_L',2,8),('kommode_L',0,11),('pritsche_R',8,0),('teller_R',12,0)]); return P
def treppe_ganz():
    """3 steps with a finished upper end: last tread with its gold edge (room 88), end of the lower block, post"""
    o={(u,v):c for (u,v),c in treppe(3).items() if u<1040 or (u<1056 and v>=340+(u-1040)//2)}
    post=free(poly(59,[(1040,303),(1048,303),(1048,331),(1040,331)]),HALL_BG); q=dict(o)
    for (u,v),c in poly(88,[(1343,368),(1376,351),(1417,371),(1384,388)]).items():
        if (u-336,v-54) not in o: q[u-336,v-54]=c
    q.update(post)
    for (u,v) in o:
        if u==1055: q[u,v]=(0,0,0)
    return q
def gast(M):
    n,m=12,9; P=raum(n,m,6,hall('R',n,6,{0,11}),hall('L',m,6,{0,8}),HF); teile(P,[('fenster','R',10*16-6,30),('bild','L',4*16,30)])
    moebeln(P,M,[('kamin_R',2,0),('bett_klein_R',5,2),('spiegel_R',7,0),('bett_klein_R',9,2),('sessel_R',4,7)]); return P
def halle(M):
    """stair along the left wall up to a gallery (3 steps)"""
    n,m,z,yp=15,13,3,5; P=raum(n,m,8,hall('R',n,8,{0,5,10,14}),hall('L',m,8,{0,4,8,12}),HF); teile(P,[('bild','R',7*16-8,66),('fenster','R',11*16+8,72),('fenster','R',13*16-8,72),('lampe','R',5*16+1,96)])
    for y in range(yp+1):   # nothing below the gallery (open side of the picture)
        for x in range(n): P.cell(x,y,0,[(0,0,0)]*len(MASK))
    for y in range(yp+1):
        for x in range(n): P.cell(x,y,z,FC[0])
    g=hall('R',n-2,z,{4,9}); P.wall(2,yp+1,0,'R',g)
    dx,dy=16*(1-yp-5)-960,8*(1+yp+5)+15-415   # stair: front corner of its first carpet cell = cell (1, yp + 5)
    for (u,v),c in treppe_ganz().items(): P.put(u+dx,v+dy,c)
    G=gelaender('R',n-2)
    for (a,b),c in sorted(G.items()): P.put(16*(2-yp-1)+a,8*(2+yp+1)-16*z+b-2,c)
    moebeln(P,M,[('sessel_R',5,0,z),('buch_R',13,0,z),('sofa_R',9,yp+1),('hocker',12,8)]); return P
if __name__=='__main__':
    M=alle(); z=2; R=[('Schlafzimmer: großes Bett, Kleiderschrank, Schminktisch, Sofa, Kamin, Bücherwand',schlafzimmer(M)),('Halle: Treppe mit Geländer hinauf zur Galerie',halle(M)),('Küche: Herd, Theke, Grill, Kochstelle, Geschirrschränke',kueche(M)),('Wachstube: Speerregale, Bett, Nachttisch, Kommode, Pritsche',wache(M)),('Bibliothek',bibliothek(M)),('Badezimmer: Wasserbecken, Schminktisch, Anrichten',bad(M)),('Gästezimmer: Einzelbetten, Spiegel, Kamin',gast(M))]
    W=2290; S=Image.new('RGB',(W,4000),(38,40,48)); d=ImageDraw.Draw(S); d.text((20,14),'Schloss Mercator: die fehlenden Möbel, eingerichtet in Probe-Räumen',font=f(30),fill=(255,255,255)); y=70
    for a_,b_ in((0,2),(2,4),(4,7)):
        x=20; hh=0
        for t,P in R[a_:b_]: d.text((x,y),t,font=f(18),fill=(255,220,120)); im=P.im.resize((P.W*z,P.H*z),0); S.paste(im,(x,y+28)); x+=im.size[0]+24; hh=max(hh,im.size[1])
        y+=hh+50
    NM={'buch_R':'Bücherregal rechts','buch_L':'Bücherregal links','schrank_L':'Schrank links','schrank_R':'Schrank rechts','schrank2_R':'Kleiderschrank','anrichte_L':'Anrichte links','anrichte_R':'Anrichte hoch','teller_L':'Geschirrschrank lang','teller_R':'Geschirrschrank hoch','kommode_L':'Kommode','regal_L':'Küchenregal','bad':'Wasserbecken','speer_R':'Speerregal rechts','speer_L':'Speerregal links','bett_klein_R':'Einzelbett','bett_gross_R':'Großes Bett','sessel_R':'Sessel rechts','sofa_R':'Sofa','hocker':'Hocker','pritsche_R':'Pritsche','spiegel_R':'Schminktisch','kamin_L':'Kamin links','kamin_R':'Kamin rechts','bett_L':'Bett Wachstube','nacht_L':'Nachttisch','herd':'Herdplatte','theke_R':'Theke mit Töpfen','grill_R':'Grill','kochstelle_R':'Kochstelle'}
    d.text((20,y),'Alle neuen Teile einzeln',font=f(22),fill=(255,220,120)); y+=36; x=20; hh=0
    L=[(NM[k],M[k]) for k in NM]+[('Teppichtreppe (jede Höhe)',treppe_ganz()),('Geländer rechts (jede Länge)',gelaender('R',4)),('Geländer links (jede Länge)',gelaender('L',4))]
    for t,px in L:
        q=norm(px); w=max(p[0] for p in q)+1; h=max(p[1] for p in q)+1; ww=max(w*z,int(d.textlength(t,font=f(14))))
        if x+ww>W-10: x=20; y+=hh+40; hh=0
        im=Image.new('RGB',(w,h),(38,40,48)); [im.putpixel(p,c) for p,c in q.items()]; S.paste(im.resize((w*z,h*z),0),(x,y+22)); d.text((x,y),t,font=f(14),fill=(255,255,255)); x+=ww+18; hh=max(hh,h*z)
    S=S.crop((0,0,W,y+hh+50)); S.save(sys.argv[1]); print(S.size)

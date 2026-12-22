"""Interiors -> roomkit/interior.json (furniture, wall pictures, stairs); the wall sets go into roomkit/kitwalls.json (walls())."""
from kit_export import *
from innenmoebel import *
CARD={'hearth':'Hearth','oven':'Oven','books_tall_l':'Books 1','books_long_r':'Books 2','drawers_long':'Chest 1','glass_l':'Glass','counter_wood':'Bar','shelf_log':'Rack 1','shelf_log_big':'Rack 3','shelf_log_l':'Rack 2','bed_straw':'Straw','bed_stone':'Stone','bunk_log':'Bunk','bench_log':'Logs','bench_planks':'Bench 1','table_runner':'Runner','chest_books':'Bench 2',
 'counter_shop_r':'Shop 1','counter_shop_l':'Shop 2','counter_shop':'Shop 3','pew':'Pew','jar_painted':'Jar','books_mir_r':'Shelf 1','books_mir_l':'Shelf 2','fire_pit':'Fire pit','rug_mir':'Rug'}
LIGHT={'hearth':('merc_hearth_698',[14,15,14,17],[14,15]),'oven':('house_hearth_691',None,None)}
def furniture():
    E={}
    for n,(px,F,b,a,h,lab,r,x,y,fl) in pieces().items():
        kw={}
        if n in('hearth','oven'): kw['flame']=[18,24,12]
        if h==0: kw['foot']=[[1+i,1+j,0x4000] for j in(0,1) for i in(0,1)] if n=='fire_pit' else []
        elif n in('bench_log','bench_planks','chest_books','bed_straw','bed_stone','pew','table_runner','counter_shop','counter_shop_l','counter_shop_r'): kw['word']=0x0100
        else: kw['word']=0x4000|min(15,h//16)<<8
        e=entry(lab,CARD[n],'rug' if h==0 else 'rooms',px,F,b,a,h,**kw)
        if h: e['light']=mesh('kit_'+n,b,a)
        E['in_'+n]=e
    return E
def pictures():
    P={}; K0={'spears_wall':0,'chain_skulls':0,'garland':3,'candelabra':2,'lantern':2,'landscape':2,'cloth':2,'mask':2,'banner':2,'striped':2,'shelf_house':2}
    C={'window_house':'Window 1','landscape':'View','window_shop':'Window 2','lantern':'Lantern','axes':'Axes','spears_wall':'Spears','window_church':'Glass','candelabra':'Candles','cross':'Cross','fern':'Fern','cloth':'Cloth','shield':'Shield 1','mask':'Mask','banner':'Banner','shield_metal':'Shield 2','striped':'Stripes','chain_skulls':'Skulls','weave':'Weave','garland':'Garland','shelf_house':'Plates'}
    for n,lab,sn,R_,L_,*kw in PICS:
        g=lambda v,sd: pic(sn,v[0],v[1],sd,*v[2:],**(kw[0] if kw else {})) if v else None
        P[n]=picture(lab,C[n],g(R_,'R'),g(L_,'L'),K0.get(n,1),on={'log':'log_wall','shop_stone':'shop_stone','church':'church','house_brick':'house_brick'}[sn] if n not in('chain_skulls','weave') else 'log_wall_helga',**({'light':'fire'} if n=='candelabra' else {'light':'lamp'} if n=='lantern' else {}))
    cur=lambda: {(a*16+col,b*16+15-row):wallpx(784,(2,3,1),'R',6+a,1+b,col,row) for a in(0,1) for b in range(5) for row in range(16) for col in range(16)}
    P['curtain']=picture('Red curtain','Curtain',cur(),None,0,on='castle_hall_grey'); return P
def stairs():
    E={}
    for kind,lab,card,pals in(('wood','Wooden stairs','Wood',[('',None)]),('plank','Plank stairs','Planks',[('',None)]),('log','Log stairs','Logs 1',[('',480),('_massan',597),('_destel',729),('_kazalt',744)])):
        S=[]
        for k in range(1,10):
            px,F=step(kind,k); S.append(pack(px,(F[0],F[1]+1)))
        for i,(suf,p) in enumerate(pals): E['st_'+kind+suf]={'name':lab+(' %d'%(i+1) if len(pals)>1 else ''),'card':card if i==0 else 'Logs %d'%(i+1),'palette_room':p,**({'like':'st_'+kind} if i else {'steps':S})}
    return E
def walls():
    p=os.path.join(DIR,'roomkit','kitwalls.json'); s=open(p).read(); J=json.loads(s); have={k['key'] for k in J['sets']}; new=[]
    def side(S):
        L=lambda k:S.get(k) or []
        if 'near' in S: d={'pcap':S['cap'],'pil':[S['near'],S['far']],'pfoot':[S['near'],S['far']],'bcap':S['cap'],'br':S['body'],'bfoot':S['foot'],'orn':[]}
        else: d={'pcap':S['cap'],'pil':S['body'],'pfoot':S['foot'],'bcap':S['cap'],'br':S['body'],'bfoot':S['foot'],'orn':[]}
        w,ex,rows,top,t=S['door'] or (0,0,0,0,[]); d['door']={'w':w,'rows':rows,'top':top,'exit_w':ex,'tiles':t}; return d
    for k,S in SETS.items():
        P=[('log_wall','Log wall 1','Massan houses',597),('log_wall_destel','Log wall 2','Destel houses',729),('log_wall_kazalt','Log wall 3','Kazalt houses',744),('log_wall_helga','Log wall 4',"Helga's hut",480)] if k=='log' else [(k,S['label'],S['origin'],None)]
        for key,lab,org,pal in P: new.append({'key':key,'label':lab,'origin':org,'style':S['style'],**({'palette_room':pal} if pal else {}),'sides':{sd:side(S[sd]) for sd in 'RL'}})
    hall=next(q for q in J['sets'] if q['key']=='castle_hall')
    for key,lab,org,pal in(('castle_hall_rose','Arched wall 2','Madame Yard',680),('castle_hall_grey','Arched wall 3','Mercator bath 664',664)): new.append({'key':key,'label':lab,'origin':org,'style':1,'palette_room':pal,'like':'castle_hall'})
    return [q for q in new if q['key'] not in have]
def add_sets(new):
    def dump(o,ind): return '{\n'+',\n'.join(' '*(ind+1)+json.dumps(k)+': '+dump(v,ind+1) for k,v in o.items())+'\n'+' '*ind+'}' if isinstance(o,dict) else json.dumps(o)
    p=os.path.join(DIR,'roomkit','kitwalls.json'); s=open(p).read(); i=s.index('"torches"'); j=s.rindex(']',0,i); s=s[:j].rstrip()+''.join(',\n  '+dump(q,2) for q in new)+'\n '+s[j:]; json.loads(s); open(p,'w').write(s); print(len(new),'wall sets')
if __name__=='__main__':
    save('interior','Interiors for the room editor (tools/castlestudy/kit_innen.py makes this file; format: castle.json): furniture of the houses, log houses, shop and church, wall pictures, stairs (steps 1..9 high; "like" = the same steps in the palette of palette_room).',furniture(),pictures(),stairs()); add_sets(walls())
    for r,z in((597,0),(729,0),(744,0),(480,2),(613,1),(613,0),(784,1),(664,1),(695,0)): print(r,z,haeufig_cells(r,z,6))

"""Dungeon, labyrinth, shrines, palace rest -> roomkit/dungeon.json, labyrinth.json, shrine.json + wall sets."""
from kit_export import *
from grotte import *
from kit_innen import add_sets
def sets6():
    J=json.load(open(os.path.join(DIR,'roomkit','kitwalls.json'))); have={k['key'] for k in J['sets']}; new=[]
    for k,S in SETS2.items():
        def side(q):
            d=q.get('door') or (0,0,0,0,[]); D={'w':d[0],'rows':d[2],'top':0,'exit_w':d[1],'tiles':d[4]}
            if S['style']==2: return {'pcap':q['cap'],'pil':q['body'],'pfoot':q['foot'],'bcap':q['cap'],'br':q['body'],'bfoot':q['foot'],'orn':[],'door':D}
            return {'pcap':q['top'],'pil':q['body'],'pfoot':q['foot'],'bcap':q['top'][:1],'br':q['body'],'bfoot':q['foot'][:1],'orn':[],'door':D}
        new.append({'key':k,'label':S['label'],'origin':S['origin'],'style':S['style'],'sides':{sd:side(S[sd]) for sd in 'RL'}})
        if k=='labyrinth': new.append({'key':'labyrinth_red','label':'Labyrinth rock 2','origin':"King Nole's labyrinth",'style':6,'palette_room':399,'like':'labyrinth'})
    return [q for q in new if q['key'] not in have]
if __name__=='__main__':
    P=pics(); M=things(); FL={'dungeon':('window_dungeon','slit_stone','drain'),'labyrinth':('lava_fall','water_fall'),'shrine':('candle_falls','fire_demon','shrine_slit','gem_violet')}
    for f,names in FL.items():
        E={}
        for n,(px,F,b,a,h,lab,card,g) in M.items():
            if (f=='dungeon')!=(g=='dungeon') or f=='shrine': continue
            kw=dict(foot=[]) if h==0 else dict(word=0x0100 if n=='podium' else 0x0600 if n[:7]=='gallery' else 0x4000|min(15,h//16)<<8,light=mesh('kit_'+n,b,a)); E['dg_'+n]=entry(lab,card,g,px,F,b,a,h,**kw)
        Q={}
        for n in names: lab,card,R_,L_,k0,on,*kw=P[n]; Q[n]=picture(lab,card,R_,L_,k0,on=on,**(kw[0] if kw else {}))
        save(f,'Room editor kit (tools/castlestudy/kit_grotte.py makes this file; format: castle.json).',E,Q)
    add_sets(sets6())
    g=os.path.join(DIR,'roomkit','grounds.json'); s=open(g).read()
    N=[('garden_paving','Garden paving','stone','Castles','Mercator castle garden 31',[[31,19,20]],0),('garden_slab','Garden slab','stone','Castles','Mercator castle garden 31',[[31,10,23]],0),('garden_flowers','Garden flowers','grass','Castles','Mercator castle garden 31',[[31,11,17],[31,17,17],[32,22,29],[32,22,32]],0),('garden_lawn','Garden lawn','grass','Castles','Mercator castle garden 32',[[32,23,28],[32,30,23],[32,27,19]],0),
     ('dungeon_cobble','Dungeon cobbles','stone','Castles','Mercator dungeon 91',[[91,11,10],[91,15,11],[91,10,12],[91,7,12]],0),('dungeon_moss','Dungeon moss','stone','Castles','Mercator dungeon 91',[[91,8,10],[91,9,10]],0),
     ('labyrinth_spikes','Spikes','cave','Labyrinth',"King Nole's labyrinth 369",[[369,12,9],[369,15,9],[369,12,8],[369,11,9]],1),('labyrinth_moss','Labyrinth moss','cave','Labyrinth',"King Nole's labyrinth 377",[[377,7,6]],0),('labyrinth_ember','Ember ground','cave','Labyrinth',"King Nole's labyrinth 403",[[403,16,10]],0),
     ('labyrinth_red','Red plate','cave','Labyrinth',"King Nole's labyrinth 404",[[404,18,17]],0),('labyrinth_blue','Blue plate','cave','Labyrinth',"King Nole's labyrinth 410",[[410,30,22]],0),('labyrinth_brown','Brown plate','cave','Labyrinth',"King Nole's labyrinth 410",[[410,31,22]],0),
     ('swamp_slabs','Swamp slabs','stone','Other','Swamp shrine 28',[[28,28,17],[28,28,15],[28,28,16]],0),('falls_scales','Shrine scales','stone','Other','Waterfall shrine 177',[[177,2,2],[177,2,1]],0),('board_walk','Boardwalk','wood','Other','Boardwalk 812',[[812,12,8]],0)]
    if 'garden_paving' not in s:
        i=s.index('"key": "castle_slate"'); e=s.index('\n',i)+1; ind=s[s.rindex('\n',0,i)+1:s.rindex('{',0,i)]
        s=s[:e]+''.join(ind+json.dumps({"key":k,"label":l,"card":"","group":gr,"area":a,"origin":o,**({"blocked":True} if bl else {}),"cells":{"mode":"vary","src":c}})+',\n' for k,l,gr,a,o,c,bl in N)+s[e:]; json.loads(s); open(g,'w').write(s)

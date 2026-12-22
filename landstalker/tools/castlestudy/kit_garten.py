"""Castle garden -> roomkit/garden.json + wall sets."""
from kit_export import *
from garten import *
from kit_innen import add_sets
def sets5(W):
    J=json.load(open(os.path.join(DIR,'roomkit','kitwalls.json'))); have={k['key'] for k in J['sets']}; new=[]
    for k,S in W.items():
        if k in have: continue
        side=lambda q:{'pcap':q['top'],'pil':q['body'],'pfoot':q['foot'],'bcap':q['top'][:1],'br':q['body'],'bfoot':q['foot'][:1],'orn':[],'door':(lambda d:{'w':d[0],'rows':d[2],'top':0,'exit_w':d[1],'tiles':d[4]})(q.get('door') or (0,0,0,0,[]))}
        new.append({'key':k,'label':S['label'],'origin':S['origin'],'style':5,**({'palette_room':S['pal']} if S.get('pal') else {}),'sides':{sd:side(S[sd]) for sd in 'RL'}})
    return new
if __name__=='__main__':
    E={}; C={'block':'Block','block_low':'Step','tower':'Tower'}
    for n,(px,F,b,a,h,lab) in pieces5().items(): E['ga_'+n]=entry(lab,C[n],'garden',px,F,b,a,h,word=(0x0100 if h==16 else 0x4000|min(15,h//16)<<8),light=mesh('kit_'+n,b,a))
    for n,lab,card,px,F in (('fir','Garden fir','Fir',*tree(32,29,24,FIR)),('bush','Round bush','Bush',*tree(32,21,19,BUSH,0,18))): E['ga_'+n]=entry(lab,card,'garden',px,F,1,1,40,word=0x4200,light=mesh('kit_'+n,1,1))
    P={k:picture(lab,card,R_,L_,k0,on=on) for k,(lab,card,R_,L_,k0,on) in pictures().items()}
    save('garden','Castle garden for the room editor (tools/castlestudy/kit_garten.py makes this file; format: castle.json).',E,P); add_sets(sets5(WALLS))

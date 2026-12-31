#!/usr/bin/env python3
"""scene_orig.py NAME ROOM X,Y[,Z] FLAGS FRAMES [EVERY]: a scene in the RUNNING ORIGINAL, to lay the remake beside it (user 2026-12-27: people stood in the wrong places).  Warps Nigel into ROOM (game cells "22.08,27.06"; leave Z out),
sets the story flags (3.7,18.1 ..), presses the talk button all the time and writes place (units of the remake), height, direction (0 N 1 E 2 S 3 W), sprite and speed of all sixteen every EVERY frames as NAME.orig.json into R_OUT (default: ~/Project-Friday-Test/lktest/szenen).
env WALK=frame:mask:frames,.. walks (9 = N, A = E, 6 = S, 5 = W): a room is best entered from the room before it, on the cell of a door he is sent back at once;  NO=from-to answers questions with No between these frames;  PRESS=0 no button;  SHOW=0 only the summary;  LATE=frame:byte:hexvalue,.. writes a flag byte later (564: 700:38:3 = the whistle blown when he stands there).  Items are flags too: 64.1 64.2 = six EkeEke.
Then: the remake with LANDSTALKER_GODOT_SCENETRACE=4 and the robot (robot.gd), and scene_compare.py NAME.orig.json REMAKE.log ROOM."""
import sys,os,json,glob,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import player_game as pg
name,room,at,flags,frames=sys.argv[1:6]; every=int(sys.argv[6]) if len(sys.argv)>6 else 4
D=os.environ.get('R_OUT') or os.path.expanduser('~/Project-Friday-Test/lktest/szenen'); os.makedirs(D,exist_ok=True)
sav=D+'/blank.srm'
os.environ['HOME']=D+'/home'; os.makedirs(D+'/home',exist_ok=True)
if not os.path.exists(sav): pg.blank_save(sav)
run=D+'/tmp_%s.srm'%name; shutil.copy(sav,run)
keys=D+'/tmp_%s.keys'%name
k=pg.LOAD_KEYS
for w in os.environ.get('WALK','').split(','):      # frame:mask:frames  (1 N 2 S 4 W 8 E, screen: up/right.. of the pad)
    if w: a,m,b=w.split(':'); k+='%d %04X\n%d 0000\n'%(int(a),int(m,16),int(a)+int(b))
if os.environ.get('PRESS','1')=='1':
    no=os.environ.get('NO')
    for f in range(700,int(frames),30): k+=('%d 0002\n%d 0000\n'%(f-14,f-8) if no and int(no.split('-')[0])<=f<=int(no.split('-')[1]) else '')+'%d 0040\n%d 0000\n'%(f,f+6)
open(keys,'w').write(k)
by={}
for f in flags.split(','):
    if f:
        a,b=f.split('.'); by[int(a)]=by.get(int(a),0)|1<<int(b)
poke=','.join('450:%X:%X'%(0xFF1000+a,v) for a,v in by.items())+',450:FF543E:14,450:FF547E:14'
poke+=''.join(',%s:%X:%X'%(q.split(':')[0],0xFF1000+int(q.split(':')[1]),int(q.split(':')[2],16)) for q in os.environ.get('LATE','').split(',') if q)
dump=D+'/dump_%s'%name; shutil.rmtree(dump,ignore_errors=True); os.makedirs(dump)
out=pg.run(int(frames),pg.env(run,keys,LANDSTALKER_WARP='%s:%s'%(room,at),LANDSTALKER_WARP_AT=460,LANDSTALKER_POKE=poke.strip(',')),args=('--ram-dump','%s:%d'%(dump,every)))
rows=[]
for fn in sorted(glob.glob(dump+'/*')):
    b=open(fn,'rb').read(65536)
    if len(b)<65536: continue
    r=lambda a:b[(a&0xFFFF)^1]
    w=lambda a:r(a)<<8|r(a+1)
    s=lambda v:v-65536 if v>32767 else v
    ents=[]
    for i in range(16):
        a=0xFF5400+i*128
        if r(a)==0xFF: break
        if r(a)==0x7F: ents.append(None); continue
        ents.append([s(w(a+0x14))-192,s(w(a+0x16))-192,s(w(a+0x12)),r(a+4)>>6,r(a+0xB),r(a+9)&15])
    rows.append([os.path.basename(fn),w(0xFF1204),ents])
json.dump(rows,open(D+'/%s.orig.json'%name,'w')); shutil.rmtree(dump); os.remove(run); os.remove(keys)
print(name,len(rows),'rows; rooms',sorted({r[1] for r in rows}))
last=None
for r in rows:
    if r[1]!=int(room): continue
    key=json.dumps(r[2])
    if key!=last and int(os.environ.get('SHOW','1')): print(r[0],r[2])
    last=key

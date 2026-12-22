import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','palacestudy'))
from base import *
def corner(r,skip=0):
    H=hm(r)
    for s in range(0,130):
        for x in range(1,70):
            y=s-x
            if y<1: continue
            v=H.get((x,y),0x4000); a=H.get((x-1,y),0x4000); b=H.get((x,y-1),0x4000); hf=v>>8&15
            if v!=0x4000 and v&0xf000==0 and a>>12==4 and b>>12==4 and (a>>8&15)>=hf+3 and (b>>8&15)>=hf+3: return x,y,hf,(b>>8&15)-hf,(a>>8&15)-hf
if __name__=='__main__':
    for r in (31,36,51,55,59,85,86,88,94,96,97,98,100,101,63,65,67,68,70,71,72,76,78,83,90,91,92): print(r,corner(r))

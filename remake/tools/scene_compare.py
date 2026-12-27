#!/usr/bin/env python3
"""scene_compare.py ORIG.json REMAKE.log ROOM : the way of everybody as its corners (time left out), original and remake side by side"""
import sys,json
o=json.load(open(sys.argv[1])); room=int(sys.argv[3]); D='NOSW'
def corners(seq):
    out=[]
    for x,y,z,d in seq:
        if out and out[-1][3]==d and abs(out[-1][0]-x)<1 and abs(out[-1][1]-y)<1: out[-1][2]=z; continue
        if len(out)>1 and out[-1][3]==d and out[-2][3]==d:
            a,b=out[-2],out[-1]
            if (abs(a[0]-b[0])<1 and abs(b[0]-x)<1 and (b[1]-a[1])*(y-b[1])>0) or (abs(a[1]-b[1])<1 and abs(b[1]-y)<1 and (b[0]-a[0])*(x-b[0])>0): out[-1]=[x,y,z,d]; continue
        out.append([x,y,z,d])
    return out
A={}
for f,r,e in o:
    if r!=room: continue
    for i,v in enumerate(e):
        if v: A.setdefault(i-1,[]).append((v[0],v[1],v[2],v[3]))
B={}
for l in open(sys.argv[2]):
    if not l.startswith('TRACE'): continue
    n,r,h,held,talk,who=json.loads(l[6:])
    if r!=room: continue
    B.setdefault(-1,[]).append((h[0],h[1],h[2],round((180-h[3])/90)%4))
    for i,v in who.items():
        if v[7]: B.setdefault(int(i),[]).append((v[1],v[2],v[3],round((180-v[5])/90)%4))
for i in sorted(set(A)|set(B)):
    f=lambda c:' '.join('%d,%d,%d%s'%(x,y,z,D[d]) for x,y,z,d in c[:26])
    a,b=corners(A.get(i,[])),corners(B.get(i,[]))
    print('%s\n   O %s\n   R %s'%('Nigel' if i<0 else i,f(a),f(b)))

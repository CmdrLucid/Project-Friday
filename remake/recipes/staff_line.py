"""The middle line of the wooden magic staff: place (x, y, z), half thickness across, half depth, side that looks outwards, from the foot to the rolled up tip; used by magic_staff.py (the wood) and magic_staff_roll.py (how it rolls up)."""
import numpy as np
bend=lambda z:(.42*np.sin(z*.17+.5)-.20+.10*np.sin(z*.55),.20*np.sin(z*.13+2)+.06*np.sin(z*.6))
# ---- the middle line: place, half thickness across (in the plane of the roll), half depth, side that looks outwards
top=28.9;cx,cy=bend(top);mid=[];zz=np.linspace(.55,top,64)
for z in zz:
    x,y=bend(z);r=np.interp(z,[.55,1.5,5,11,17,21,23.5,25.5,27.2,28.9],[.74,.86,.84,.78,.82,.80,.87,1.02,1.20,1.30])*(1+.030*np.sin(z*1.1+1)+.025*np.sin(z*2.3));mid.append((x,y,z,r,r*np.interp(z,[0,24,28.9],[.97,1.,1.02]),-1.,0.))
R0=1.95;ex,ez=cx+R0,31.15;rise=np.linspace(0,1,9)[1:-1]
for k in rise:mid.append((cx,cy*(1-k),top+(ez-top)*k,1.30-.04*k,1.33+.03*k,-1.,0.))
U=np.linspace(0,1.62,92)                                      # turns: 0 = left, up over the top, down outside, back below, in again
for u in U:
    a=np.pi-2*np.pi*u;R=np.interp(u,[0,.12,.25,.5,.66,.78,.90,1.,1.12,1.25,1.42,1.62],[1.95,1.84,1.72,1.66,1.64,1.50,1.16,.90,.66,.46,.24,.05]);r=np.interp(u,[0,.12,.25,.5,.66,.78,.90,1.,1.12,1.25,1.42,1.62],[1.28,1.23,1.16,1.10,1.13,1.03,.76,.60,.53,.52,.52,.46])
    dep=np.interp(u,[0,.25,.5,.7,.9,1.1,1.35,1.62],[1.36,1.28,1.24,1.36,1.26,1.34,1.50,1.62])
    wob=1+.045*np.sin(u*17+1)*(u<1);mid.append((ex+R*np.cos(a),0.,ez+R*np.sin(a),r*wob,dep,np.cos(a),np.sin(a)))
mid=np.array(mid);step=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid[:,:3],axis=0),axis=1))]

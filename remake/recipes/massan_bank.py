"""Massan south bank. A 16-cell-wide section centred on the exit, in room units.
Plateau z=64, edge y=0, ground at the toe z=0. The fence line is y=72.
"""
from pathlib import Path
import sys
from random import Random
from math import sin,cos,tau,pi,radians,tan
import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0,str(Path(__file__).resolve().parent))
import massan_rock as rock
import massan_homes as home

TOP=64
RUN=TOP/tan(radians(70))
HALF=128
BACK=96
NAME='SouthBank'


def meadow():
    # Paint the road into the turf so the surface remains level across it.
    size=256 if rock.far else 512
    v,u=np.mgrid[:size//2,:size]/size
    x,y=(u-.5)*256,v*272-36
    rng=np.random.default_rng(591)
    def noise(n,m):
        grid=rng.normal(size=(n,m))
        i,j=(v*n).astype(int),(u*m).astype(int)
        a,b=v*n-i,u*m-j
        a,b=a*a*(3-2*a),b*b*(3-2*b)
        return sum(grid[(i+di)%n,(j+dj)%m]*abs(1-di-a)*abs(1-dj-b)
                   for di in (0,1) for dj in (0,1))
    w=np.clip(y/48,0,1)
    width=14.6+16*w*w*(3-2*w)
    dist=abs(x+1.6*np.sin(y*.092))-width+.87*noise(22,16)+.64*noise(112,164)
    road=np.clip(.5-dist/3.5,0,1)
    rough=noise(65,49)*.045+noise(240,260)*.05+noise(size,size)*.066
    grass=np.array([.35,.533,.192])*(1+rough+noise(14,13)*.082+noise(116,224)*.076)[:,:,None]
    earth=np.array([.777,.539,.283])*(1+rough+noise(9,24)*.049+noise(97,52)*.039)[:,:,None]
    colour=np.ones((size//2,size,4),dtype='f')
    colour[:,:,:3]=grass*(1-road[:,:,None])+earth*road[:,:,None]
    mat=home.pigment('Meadow and path','ffffff',rough=.94)
    im=bpy.data.images.new('South road',size,size//2,alpha=False)
    im.pixels.foreach_set(colour.clip(0,1).ravel())
    im.pack()
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.location=(-530,150)
    tree.links.new(tex.outputs['Color'],tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def extension(x):
    # The playable way continues two cells south, tapering into the grass lip.
    f=min(1,max(0,(abs(x)-16)/22))
    return 32*(1-f*f*(3-2*f))


def bank():
    mesh=rock.mesh
    xs=list(range(-HALF,HALF+1,8 if rock.far else 4))
    # Top and toe follow the same contour. The outside edge rolls under the turf.
    def strip(a,b,layer=None):
        for i in range(len(xs)-1):
            ids=(a[i],a[i+1],b[i+1],b[i])
            if layer=='path':
                mesh.face(ids,1,[(.5+mesh.v[j].x/256,(mesh.v[j].y+36)/136) for j in ids])
            elif layer:
                lo,hi=layer
                u,v=xs[i]/43,xs[i+1]/43
                rock.foliage.add(len(mesh.f))
                mesh.face(ids,0,[(u,lo),(v,lo),(v,hi),(u,hi)])
            else:
                mesh.face(ids,0)
    def edge(x,depth,reach,k):
        wave=sin(x*.175)+.54*cos(x*.357)+.3*sin(x*.72)
        off=wave*k
        path=max(0,min(1,(abs(x)-16)/13))
        # Do not let the turf narrow the two open road cells.
        return V((x,-extension(x)-reach-(1.26+.73*wave)*path,
                  TOP-depth+off*path))
    rows=[]
    for depth,reach,k,val,layer in [
         (0,0,0,1,None),(1.05,1.77,.31,1,(.905,.859)),
         (3.3,1.95,.72,.81,(.859,.806)),(4.6,.68,.77,.56,(.806,.766)),
         (7,.2,.91,.7,(.567,.59)),(13,2.4,1.49,.89,(.59,.639)),
         (19,3.8,2.55,.65,(.639,.681)),(23,5.9,2.8,.73,None),
         (43,13.4,3.5,.74,None),(64,RUN,0,.54,None)]:
        row=rock.loop([edge(x,depth,reach,k) for x in xs],val)
        if rows:
            strip(rows[-1],row,layer)
        rows.append(row)
    rear=rock.loop([V((x,BACK,TOP)) for x in xs],1)
    bottom=rock.loop([V((x,BACK,0)) for x in xs],.53)
    strip(rows[0],rear,'path')
    strip(rear,bottom)
    strip(bottom,rows[-1])
    for end in (0,-1):
        mesh.face([r[end] for r in rows]+[bottom[end],rear[end]],0)


def spurs():
    # Broad exposed beds below the soil. The cut ends are left clear.
    for x,y,z,w,d,seed in [
            (-109,-2,49,17,9,83),(-89,-6,39,14,9,55),(-65,-3,52,19,10,37),
            (-43,-5,42,12,10,54),(41,-8,40,13,9,16),(62,-3,50,17,10,42),
            (88,-6,36,23,11,52),(113,-3,49,12,8,7),
            (-99,-18,20,16,8,77),(-61,-15,28,12,8,44),
            (54,-17,24,16,8,73),(96,-20,16,16,7,23)]:
        rock.ledge(x,y,0,z,w,d,(1,z*.325),(-.17,.145),seed,.87,
                   (1.45,.92) if seed in (55,77,73,23,52) else None)
    for i,x in enumerate((-113,-87,-82,-70,-42,39,45,68,76,108,116)):
        r=(5,3.5,2.8,6)[i%4]
        if rock.far and r<4:
            continue
        rock.ledge(x,-25-extension(x),0,1.35*r,r,r*.75,(0,1),(.12,.05),24+i,.85)


def growth():
    rng=Random(601)
    start=len(rock.mesh.f)
    for i in range(79):
        x=rng.choice((-1,1))*rng.uniform(25,126)
        y=rng.uniform(0,14) if i<49 else rng.uniform(0,89)
        if abs(x)<32 and y>24:
            continue
        p=V((x,y,TOP-.19))
        for j in range(5):
            a=tau*j/5+rng.random()
            h=rng.uniform(.9,2.96)
            if not rock.far or (j%2 and i%2):
                rock.blade(p,V((cos(a),sin(a),0)),h,.24*h)
    rock.foliage.update(range(start,len(rock.mesh.f)))
    rock.trailers([(-104,TOP-2,9,1),(-101,TOP-2,6,2),(-74,TOP-2,11,3.5),
                   (-70,TOP-2,6,1),(57,TOP-2,8,1.8),(91,TOP-2,12,2),
                   (94,TOP-2,7,.5),(98,TOP-2,5,0)])


def build(far):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rock.far=far
    home.materials=[rock.paint(soil=True),meadow()]
    rock.mesh=home.Surface()
    rock.shades=[]
    rock.foliage=set()
    rock.caps=set()
    bank()
    spurs()
    growth()
    rock.export(rock.finish(NAME,bank=True),NAME)


if __name__=='__main__':
    build(False)
    build(True)

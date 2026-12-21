"""One-cell timbers for the Massan palisade. Blender 5.2, +Y faces the village."""
from math import sin, cos, tau, pi
from pathlib import Path
from random import Random
import sys
import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0,str(Path(__file__).resolve().parent))
import massan_homes as home

out=home.ASSETS/'massan_square'
Z=V((0,0,1))
E=V((1,0,0))
N=V((0,1,0))


def paint():
    """Vertical cedar grain, dark axe cuts, cord, pebbles and end grain."""
    size=128 if far else 256
    v,u=np.mgrid[:size,:size]/size
    rng=np.random.default_rng(592)

    def noise(h,w,x=u):
        data=rng.normal(size=(h,w))
        i,j=np.floor(v*h).astype(int),np.floor(x*w).astype(int)
        a,b=v*h-i,x*w-j
        a,b=a*a*(3-2*a),b*b*(3-2*b)
        return sum(data[(i+di)%h,(j+dj)%w]*abs(1-di-a)*abs(1-dj-b)
                   for di in (0,1) for dj in (0,1))

    cloud=noise(15,13)*.045+noise(size,size)*.026
    w=u+.016*noise(4,6)+.004*noise(9,17)
    burl=0
    for x,y in ((.19,.18),(.66,.36),(.86,.12),(.45,.478)):
        d=np.hypot((u-x)*21,(v-y)*23)
        w+=(u-x)*np.exp(-d*d*.65)
        burl+=np.exp(-d*d*1.6)*(.25*np.sin(d*17)-.28)
    grain=.085*noise(5,20,w)+.046*noise(12,61,w)+.05*noise(3,8,w)
    grain-=.16*np.maximum(0,(np.cos(tau*(w*16+.19*noise(6,5)))-.84)/.16)
    shade=1+cloud+grain+burl-.47*np.exp(-np.maximum(v-.025,0)*12)+.108*np.cos(tau*u)
    rgba=np.ones((size,size,4),dtype='f')
    def colour(mask,hexcode,factor):
        rgb=np.array(list(bytes.fromhex(hexcode)))/255
        rgba[mask,:3]=rgb*factor[mask,None]
    colour(v<.6,'a86a38',shade)
    colour((v>=.6)&(v<.73),'47291b',1+cloud+grain+(.665-v)*4)
    colour((v>=.73)&(v<.85),'d2a362',.97+cloud+.12*np.sin(tau*(u*27-v*22)))
    colour(v>=.85,'827f78',1+cloud+.1*noise(21,27)+(v-.92)*4.5)
    radius=np.hypot(u-.76,v-.865)+.003*noise(30,26)
    colour((u>.63)&(u<.89)&(v>.735),'9b663e',
           1+cloud+.1*np.cos(radius*335)-.22*(np.sin(radius*335)>.85))
    mat=home.pigment('Weathered cedar','ffffff',rough=.88)
    im=bpy.data.images.new('Palisade',size,size,alpha=False)
    im.pixels.foreach_set(rgba.clip(0,1).ravel())
    im.pack()
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.location=(-530,130)
    tree.links.new(tex.outputs['Color'],tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def lid(row,v,cut=False):
    uv=[(.76+.091*cos(tau*i/len(row)),.865+.091*sin(tau*i/len(row)))
        for i in range(len(row))] if cut else [(.32,v)]*len(row)
    mesh.face(row,0,uv,False)


def upright(origin,h,r,lean,post=False):
    n=(8 if far else 14) if post else (6 if far else 10)
    phase=rng.random()
    # Offset a cut to one side and vary the length of the split.
    skew=V((.28*cos(phase*tau),.22*sin(phase*tau),0))
    point=3.12+.55*sin(phase*41)
    # Slightly different cross-sections and irregular axe cuts on each pole.
    def ring(z,k,rough=0):
        points=[]
        for i in range(n):
            a=tau*i/n
            height=z+rough*(.51*cos(3*a+phase*6)+.48*sin(a+phase*13))
            radius=k*r*(1+.045*cos(3*a+phase*6)+.023*sin(5*a))
            drift=V((0,0,0)) if post else skew*(max(z-h,0)/point+.49*sin(pi*z/h))
            points.append(origin+Z*height+lean*(height/h)+drift+V((cos(a),sin(a),0))*radius)
        return mesh.row(points)
    row=ring(0,1.016)
    lid(row,.026)
    v=.026
    profile=[] if far else [(.68,1.055,.046),(h*.52,.965,.286)]
    for z,k,y in profile+[(h,.925,.556)]:
        nxt=ring(z,k,0 if post or z<h else 1)
        mesh.band(row,nxt,0,v,y,1,phase)
        row,v=nxt,y
    if post:
        profile=[(.24,.96,.624),(.91,.935,.669),(1.17,.82,.696)]
    elif far:
        profile=[(point,.135,.702)]
    else:
        profile=[(.34,.875,.635),(.78*point,.38,.681),(point,.137,.701)]
    v=.62
    for t,k,y in profile:
        nxt=ring(h+t,k,.92 if t<.4 and not post else 0)
        mesh.band(row,nxt,0,v,y,1,phase,smooth=post or t<.4)
        row,v=nxt,y
    lid(row,v,post)


def pole(a,b,r,phase):
    axis=(b-a).normalized()
    x=axis.cross(Z).normalized()
    y=axis.cross(x)
    # Neighbours can switch detail at different distances. Keep sockets identical.
    n=8
    rows=[mesh.row([p+r*(x*cos(tau*j/n)+y*sin(tau*j/n)) for j in range(n)]) for p in (a,b)]
    mesh.band(*rows,0,.19,.54,.42,phase)
    # A shallow inset closes loose ends without coplanar faces at a join.
    for p,row,inward in ((a,rows[0],axis),(b,rows[1],-axis)):
        if max(abs(p.x),abs(p.y))>=7.999:
            lip=mesh.row([p+.96*(mesh.v[i]-p)+.04*inward for i in row])
            mesh.band(row,lip,0,.54,.55,.42,phase,False)
            row=lip
        lid(row,.44)


def binding(p,along,inward,r,angle):
    # Closed cords loop over the crossbar and cross on the street side.
    steps=10 if far else 16
    count=4 if far else 5
    rows=[]
    for i in range(steps):
        a=tau*i/steps
        radial=along*cos(a)+inward*sin(a)
        centre=p+along*(r*cos(a))+inward*(.373+(r+.36)*sin(a))+Z*(angle*cos(a))
        rows.append(mesh.row([centre+.166*(radial*cos(tau*j/count)+Z*sin(tau*j/count))
                              for j in range(count)]))
    for i,row in enumerate(rows):
        mesh.band(row,rows[(i+1)%steps],0,.751+.066*i/steps,.751+.066*(i+1)/steps,.42)


def stone(x,y,w,h):
    n=6 if far else 9
    last=None
    for z,k,v in [(0,.87,.88),(.53,1,.915),(.91,.72,.949),(1,.35,.968)]:
        row=mesh.row([V((x+w*k*cos(tau*i/n),y+.84*w*k*sin(tau*i/n),
                         z*h*rng.uniform(.9,1.06))) for i in range(n)])
        if last is None:
            lid(row,v)
        else:
            mesh.band(last,row,0,prev,v,.46,.05)
        last,prev=row,v
    lid(last,prev)


def build(kind,distant):
    global mesh,far,rng
    far=distant
    rng=Random({'FenceB':81,'FenceEndR':97,'FenceCorner':95}.get(kind,592))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    home.materials=[paint()]
    mesh=home.Surface()
    corner=kind=='FenceCorner'
    end=kind in ('FenceEndL','FenceEndR')
    sign=-1 if kind=='FenceEndL' else 1
    # Sockets at -8 and +8. The first and last stakes are half a pitch in.
    if corner:
        points=[E*-6.4,E*-3.2,V((0,0,0)),N*3.2,N*6.4]
    elif end:
        points=[E*(x*sign) for x in (-6.4,-3.47,-.54,2.38)]
    else:
        points=[E*(3.2*i) for i in range(-2,3)]
    for i,p in enumerate(points):
        edge=max(abs(p.x),abs(p.y))>6
        lean=.139 if edge or end else .35
        upright(p,rng.uniform(21.1,23.7),rng.uniform(1.31,1.42) if not end else 1.315,
                V((rng.uniform(-lean,lean),rng.uniform(-.24,.24),0)))
    if end:
        upright(E*(5.83*sign),24.98,2.025,V((0,0,0)),True)
        a,b=V((-4.0*sign,-1.46,.36)),V((5.64*sign,-1.46,19.65))
        pole(a,b,.61,.18)
        for t in (.067,.948):
            centre=a.lerp(b,t)
            rows=[mesh.row([centre-N*d+r*(E*cos(tau*j/7)+Z*sin(tau*j/7))
                            for j in range(7)]) for d,r in ((.42,.269),(.69,.235))]
            mesh.band(*rows,0,.636,.669,.4)
            lid(rows[0],.65)
            lid(rows[1],.687)
        for x,y,w,h in [(6.48,-2.62,1.5,1.83),(4.13,-2.41,1.16,1.19),(5.09,-3.67,.82,1.04)]:
            stone(x*sign,y,w,h)
    for z in (6.2,15.4):
        offset=N*1.56+Z*z
        if corner:
            joint=offset-E*1.56
            pole(offset-E*8,joint+E*.42,.58,.04)
            pole(joint-N*.42,joint+N*6.44,.58,.28)
        else:
            pole(offset-E*(8*sign),offset+E*((5.86 if end else 8)*sign),.58,.04)
        if corner:
            along,inward,p=(E,N,points[1]) if z<10 else (N,-E,points[3])
        else:
            along,inward=E,N
            p=points[1 if (z<10) != (kind=='FenceB') else -2]
        for angle in ((.47,) if far else (-.47,.47)):
            binding(p+Z*z,along,inward,1.49,angle)
    obj=mesh.finish(kind)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    level='far' if far else 'near'
    path=home.ASSETS/'game'/level/'massan_square'/(kind+'.glb')
    path.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
                              export_image_format='JPEG',export_jpeg_quality=88)
    print(kind,level,len(obj.data.loop_triangles),'triangles',path.stat().st_size,'bytes',flush=True)
    if not far:
        out.mkdir(exist_ok=True,parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(kind+'.blend')),compress=True)


if __name__=='__main__':
    for name in ('Fence','FenceB','FenceCorner','FenceEndL','FenceEndR'):
        for distant in (False,True):
            build(name,distant)

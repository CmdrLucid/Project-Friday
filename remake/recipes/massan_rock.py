"""Massan west slope, one freestanding outcrop. Blender 5.2. Units match the room grid."""
from pathlib import Path
from math import cos,sin,pi,tau,sqrt
from random import Random
import sys
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
import massan_homes as home

OUT=home.ASSETS/'massan_square'
Z=V((0,0,1))
NAME='WestRock'


def paint(soil=False,stone_only=False):
    """One matte atlas for stone, moss and the tips of the sedges."""
    size=256 if far else 512
    if stone_only:
        size//=2
    v,u=np.mgrid[:size,:size]/size
    rand=np.random.default_rng(413)
    def noise(h,w,x=u,y=v):
        grid=rand.normal(size=(h,w))
        i,j=np.floor(y*h).astype(int),np.floor(x*w).astype(int)
        a,b=y*h-i,x*w-j
        a,b=a*a*(3-2*a),b*b*(3-2*b)
        return sum(grid[(i+di)%h,(j+dj)%w]*abs(1-di-a)*abs(1-dj-b)
                   for di in (0,1) for dj in (0,1))
    grain=noise(size,size)*.036
    wash=noise(9,8)*.04+noise(24,18)*.025+noise(58,45)*.014
    # Mineral seams trace the same gently tilted beds across neighbouring faces.
    t=v+.013*noise(4,4)+.003*noise(14,13)+.001*noise(38,33)
    lines=noise(76,6,u,t)*.046+noise(18,4,u,t)*.063+noise(5,20)*.036
    scar=np.maximum(0,(np.cos(tau*(t*9+.14*noise(4,8)))-.965)/.035)
    lines+=.046*noise(49,31)+.032*noise(107,73)
    lines-=scar*.045*np.clip(noise(7,7)+.3,0,1)
    warm=np.clip(noise(5,6,u,t)*.48+.5,0,1)
    base=np.array([.41,.396,.397])+np.array([.148,.095,.037])*warm[:,:,None]
    rgba=np.ones((size,size,4),dtype='f')
    rgba[:,:,:3]=base*(1+wash+grain+lines)[:,:,None]
    plant=np.clip((v-.745)*5.4,0,1)
    green=np.array([.15,.282,.115])+np.array([.282,.267,.083])*plant[:,:,None]
    tint=1+grain*1.6+wash+noise(69,91)*.062+noise(35,42)*.045
    if not stone_only:
        rgba[v>.725,:3]=(green*tint[:,:,None])[v>.725]
    if soil:
        mask=(v>.53)&(v<.725)
        clay=np.array([.50,.298,.155])*(1+grain*1.6+wash+lines+(v-.63)*1.6)[:,:,None]
        rgba[mask,:3]=clay[mask]
    mat=home.pigment('Weathered sandstone' if stone_only else 'Sandstone and cushion moss','ffffff',rough=.93)
    im=bpy.data.images.new('Bedrock' if stone_only else 'West slope paint',size,size,alpha=False)
    im.pixels.foreach_set(rgba.clip(0,1).ravel())
    im.pack()
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.location=(-800,280)
    shade=tree.nodes.new('ShaderNodeVertexColor')
    shade.layer_name='Shade'
    shade.location=(-790,-80)
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    mix.location=(-420,210)
    tree.links.new(tex.outputs['Color'],mix.inputs[1])
    tree.links.new(shade.outputs['Color'],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def loop(points,tint):
    row=mesh.row(points)
    shades.extend([tint]*len(row))
    return row


def join(a,b):
    for i in range(len(a)):
        j=(i+1)%len(a)
        mesh.face((a[i],a[j],b[j],b[i]),0)


def rounded(points,d):
    # Cut the corners of each hand-drawn contour with short quadratic arcs.
    result=[]
    for i,p in enumerate(points):
        left,right=points[i-1]-p,points[(i+1)%len(points)]-p
        a=p+left*min(.32,d/left.length)
        b=p+right*min(.32,d/right.length)
        result.append(a)
        if not far:
            result.append(.25*a+.5*p+.25*b)
        result.append(b)
    return result


def ledge(x,y,z0,z,w,d,lean,tilt,seed,colour=1,moss=None):
    """Footprint radii w,d. The upper plane tilts along the local fracture."""
    rng=Random(seed)
    angle=rng.uniform(-.24,.24)
    cs,sn=cos(angle),sin(angle)
    # Different shoulders leave vertical cracks between interlocking slabs.
    outline=[(-.95,-.35),(-.59,-.91),(.28,-1),(.89,-.61),(1,.19),
             (.62,.93),(-.22,.97),(-.85,.64)]
    points=[]
    for a,b in outline:
        u=(a+rng.uniform(-.115,.115))*w
        v=(b+rng.uniform(-.105,.105))*d
        points.append(V((u*cs-v*sn,u*sn+v*cs,0)))
    def top(p):
        return z+tilt[0]*p.x+tilt[1]*p.y
    h=z-z0
    bevel=min(2.1,h*.14,w*.18,d*.23)
    shoulder=[p*rng.uniform(.88,1.08) for p in points]
    foot=[p*rng.uniform(1.02,1.23) for p in points]
    rim=[p*rng.uniform(.59,.91) for p in shoulder]
    root=V((x,y,0))
    shift=V((*lean,0))
    # A chipped shoulder and a soft rolled lip catch the light separately.
    rows=[(0,foot,0,.54)]
    # Offset the broken beds. Let the fissure pinch out at one end.
    if h>14:
        t=.47+.12*sin(seed*73)
        if seed==21:
            t=.69
        split=[p.lerp(q,t)*rng.uniform(.87,1.10) for p,q in zip(foot,shoulder)]
        wedge=[rng.uniform(.012,.205) for p in points]
        if h>22:
            rows.append((t,split,-1.34,.83))
            if not far:
                rows.append((t,[p*(1-e) for p,e in zip(split,wedge)],0,.45))
            rows.append((t,[p*(1.015-e*.18) for p,e in zip(split,wedge)],.92,.81))
        else:
            rows.append((t,split,0,.83))
    rows.append((1,shoulder,-2.24*bevel,.91))
    if not far:
        rows.append((1,[p.lerp(q,.69) for p,q in zip(shoulder,rim)],-.49*bevel,1))
    rows.append((1,rim,0,1))
    last=None
    for t,shape,off,mul in rows:
        corners=[]
        for i,p in enumerate(shape):
            fold=sin(pi*t)*(.16*p.x+.17*p.y+.061*h*cos(i*2.35+seed))
            corners.append(root-shift*(1-t)+p+Z*(z0+(top(p)-z0)*t+off+fold))
        contour=rounded(corners,bevel*.87)
        row=loop(contour,colour*mul)
        if last is None:
            mesh.face(row[::-1],0)
        else:
            join(last,row)
        last=row
    mesh.face(row,0)
    if moss:
        grow(root+Z*z,contour,seed,moss,bevel)


def blade(p,rv,h,width):
    tangent=Z.cross(rv)*width
    a=loop([p-tangent,p+tangent],.71)
    b=loop([p+rv*(.36*h)+Z*(.62*h)+tangent*.57,
            p+rv*(.36*h)+Z*(.62*h)-tangent*.57],.88)
    tip=loop([p+rv*h*.88+Z*h],1)
    mesh.face((*a,*b),0,[(.1,.76),(.16,.76),(.16,.886),(.1,.886)])
    mesh.face((b[1],b[0],tip[0]),0,[(.1,.886),(.16,.886),(.13,.974)])


def grow(c,contour,seed,params,b):
    # Moss follows the sloping lip. Pull the margin back to bare stone in bays.
    rng=Random(311+seed)
    start=len(mesh.f)
    phase,extent=params
    n=len(contour)
    rays=[]
    for i,p in enumerate(contour):
        a=tau*i/n
        f=min(1.08,extent+.17*cos(a+phase)+.084*cos(4*a+seed)+.06*sin(7*a))
        rays.append((p-c)*f)
    cap=min(1.26,b*.73)
    last=None
    for k,h,t,shade in [(.99,-.92,.755,.48),(1.01,.22,.805,.74),
                         (.87,.89,.866,.97),(.51,1.16,.897,1)]:
        if far and k==.51:
            continue
        row=loop([c+p*k+Z*(cap*(h+.13*sin(i*tau*4/n+phase))) for i,p in enumerate(rays)],shade)
        if last is None:
            mesh.face(row[::-1],0,[(.2,.755)]*n)
        else:
            for i in range(n):
                j=(i+1)%n
                u,v=i/n,(i+1)/n
                mesh.face((last[i],last[j],row[j],row[i]),0,[(u,prev),(v,prev),(v,t),(u,t)])
        last,prev=row,t
    centre=loop([c+Z*(cap*1.25)],1)
    for i in range(n):
        mesh.face((last[i],last[(i+1)%n],centre[0]),0,[(i/n,.897),((i+1)/n,.897),((i+.5)/n,.921)])
    caps.update(range(start,len(mesh.f)))
    for k in range(2 if far else 4):
        p=c+rays[(seed+k*7)%n]*.71+Z*(cap*.79)
        for j in range(3 if far else 7):
            a=tau*j/7+rng.random()
            blade(p,V((cos(a),sin(a),0)),rng.uniform(1.82,3.98),rng.uniform(.31,.63))
    foliage.update(range(start,len(mesh.f)))


def trailers(runners=None):
    # Project each little runner onto the exported slope. The folded leaves
    # alternate across a thin stem, following the rock over the lip.
    tree=BVHTree.FromPolygons(mesh.v,mesh.f)
    start=len(mesh.f)
    front=V((0,-1,0))
    def attach(x,z,gap):
        pt=tree.ray_cast(V((x,-62,z)),-front,120)[0]
        return pt+front*gap

    def leaf(p,s,r):
        # A folded, heart-shaped leaf. Project its rim as well as its root.
        def point(a,b,depth):
            return attach(p.x+s*r*(a*.59+b*.81),p.z+r*(b*.59-a*.81),depth)
        edge=[(0,0),(.04,.31),(.28,.44),(.6,.32),(1,0),
              (.6,-.32),(.28,-.44),(.04,-.31)]
        if far:
            edge=[edge[j] for j in (0,2,4,6)]
        ring=loop([point(a,b,.66+.24*a) for a,b in edge],.92)
        middle=loop([point(.4,0,1.19)],1)
        for i,k in enumerate(ring):
            j=(i+1)%len(ring)
            uvs=[(.42,.861)]+[(.42+.18*edge[m][1],.793+.126*edge[m][0]) for m in (i,j)]
            mesh.face((middle[0],k,ring[j]),0,uvs)

    for x,z,count,phase in runners or [(-18.9,70.8,11,.5),(-15.3,69,7,2.4),(-22.8,70.5,5,0),
                            (10.4,30.5,7,1.9),(13.8,30.3,5,1),(-25,45,6,.2)]:
        last=None
        for i in range(count*2-1):
            t=i*.5
            p=attach(x+.82*sin(t*.88+phase),z-1.42*t,.49 if i else -.2)
            row=loop([p+V((dx,0,0)) for dx in (-.143,.143)],.68)
            if last:
                mesh.face((last[0],last[1],row[1],row[0]),0,[(.3,.784)]*4)
            last=row
            if i%2:
                continue
            leaf(p,(-1)**(i//2),(2.93-1.36*t/count)*(1+.12*sin(2*t+phase)))
    foliage.update(range(start,len(mesh.f)))


def sculpt():
    # High back ridge and the deep cleft on its right.
    ledge(-12,10,0,71,22,17,(6,10),(-.17,.23),21,.95,(1.38,.96))
    ledge(12,13,0,59,16,16,(5,9),(-.28,.17),83,.81)
    ledge(-32,9,0,52,13,15,(3,6),(.27,.16),55,.81)
    ledge(30,11,0,41,13,13,(2,6),(-.26,.24),44,.94,(2,.81))
    # Broad sunlit planes break out of the continuous back wall.
    ledge(-22,-10,0,44,16,10,(2,6),(-.28,.19),17,.83,(1.6,1.04))
    ledge(-1,-4,0,51,12,11,(7,7),(.27,.19),37,.92)
    ledge(16,-8,0,30,18,14,(3,6),(-.15,.095),77,.95,(.9,.97))
    ledge(-34,-7,0,32,12,10,(4,6),(.18,.22),54,.94)
    # Low shelf, talus and toe stones.
    ledge(-9,-21,0,17,18,9,(1,1),(.12,.06),73,.96,(3,.84))
    ledge(-26,-21,0,24,7,6,(2,3),(-.32,.19),92,.86)
    ledge(33,-5,0,18,11,11,(2,4),(-.15,.17),3,.77)
    ledge(-42,-9,0,14,8,7,(1,3),(.12,.17),41,.84,(3,.82))
    ledge(17,-22,0,10,10,6,(1,1),(-.22,.11),52,.84)
    for i,(x,y,r,h) in enumerate([(-34,-23,5,6),(-28,-28,3,3.8),(-21,-31,2,2.1),
                                (1,-29,5.2,6.8),(7,-32,2.7,2.8),(10,-30,1.3,1.48),
                                (43,-6,5.6,6.2),(40,-14,3.2,3.8),(25,-18,3.7,4.7)]):
        if not far or r>4:
            ledge(x,y,0,h,r,r*.79,(0,0),(.09,.1),118+i,.88)


def finish(name=NAME,bank=False):
    # Continuous bedding across individual planes and pieces. Reserve the top
    # quarter of the atlas for moss. V changes slightly over flat tops too.
    idx=0
    for i,face in enumerate(mesh.f):
        if mesh.m[i]!=0:
            pass
        elif i in caps:
            for j,k in enumerate(face):
                x,y,z=mesh.v[k]
                mesh.uv[idx+j]=((x+.27*y)/37,.858+.064*sin(y*.25+x*.043))
        elif i not in foliage:
            for j,k in enumerate(face):
                x,y,z=mesh.v[k]
                mesh.uv[idx+j]=((x+.61*y)/57,.06+(z+.04*x+.07*y)/150 if bank else .072+(z+.16*x+.094*y)/142)
        idx+=len(face)
    obj=mesh.finish(name)
    me=obj.data
    me.update()
    tree=BVHTree.FromPolygons(mesh.v,mesh.f)
    # Bake short-range contact shadows at the vertices, keeping one shared paint.
    directions=[V((sqrt(1-t*t)*cos(i*2.4),sqrt(1-t*t)*sin(i*2.4),t))
                for i in range(32) for t in [(i+.5)/16-1]]
    col=me.color_attributes.new(name='Shade',type='BYTE_COLOR',domain='POINT')
    for v in me.vertices:
        p=v.co
        n=v.normal
        exposure=0
        for d in directions:
            weight=n.dot(d)
            if weight<.05:
                continue
            hit=tree.ray_cast(p+n*.09,d,10)[3]
            if hit is not None:
                exposure+=weight*(1-hit/10)
        value=shades[v.index]*max(.38,1-exposure*.087)
        col.data[v.index].color=(value,value,value,1)
    # Broad faces stay planar with softly rounded shoulders.
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    # Round only the chamfers on long rock faces. Keep the shading shared
    # between nearly parallel polygons so repeated edges stay cheap in GLB.
    weighted=[V((0,0,0)) for _ in me.vertices]
    for face in me.polygons:
        for i in face.vertices:
            weighted[i]+=face.normal*sqrt(face.area)
    normals=[]
    for face in me.polygons:
        for k in face.vertices:
            n=weighted[k].normalized()
            if face.index in foliage:
                n=me.vertices[k].normal
            elif face.normal.dot(n)<.94:
                n=n.lerp(face.normal,.8).normalized()
            normals.append(n)
    me.normals_split_custom_set(normals)
    return obj


def build(distant):
    global mesh,far,shades,foliage,caps
    far=distant
    bpy.ops.wm.read_factory_settings(use_empty=True)
    home.materials=[paint()]
    mesh=home.Surface()
    shades=[]
    foliage=set()
    caps=set()
    sculpt()
    trailers()
    export(finish(),NAME)


def export(obj,name):
    level='far' if far else 'near'
    path=home.ASSETS/'game'/level/'massan_square'/(name+'.glb')
    path.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
                              export_vertex_color='ACTIVE',export_image_format='JPEG',export_jpeg_quality=90)
    print(name,level,len(obj.data.loop_triangles),'triangles',path.stat().st_size,'bytes',obj.dimensions[:],flush=True)
    if not far:
        OUT.mkdir(exist_ok=True,parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')),compress=True)


if __name__=='__main__':
    build(False)

"""Local Nigel standing study, based on the supplied sheet. Z up, faces -Y."""
from math import *
from pathlib import Path
import bpy, os, numpy as np
from mathutils import Vector as V, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
out=Path.home()/'.landstalker_remake/assets/nigel_rebuild/trek3'
out.mkdir(parents=True,exist_ok=True)
sc.render.engine="CYCLES"
sc.cycles.samples=5
sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.render.resolution_x=560
sc.render.resolution_y=680
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
M={}
def paint(name,hexcol,rough=.52,metal=0,grain=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    c=np.array([int(hexcol[i:i+2],16)/255 for i in [0,2,4]])
    m.diffuse_color=(*c**2.2,1)
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    if name in ('enamel','jade','pine','mint','linen','charcoal','leather','bag','oak','cord','sole','violet','hair','honey','wheat','ochre'):
        rough={'enamel':.59,'leather':.68,'bag':.72,'oak':.69,'hair':.6,'honey':.6,'wheat':.59,'ochre':.64}.get(name,.8)
        bs.inputs['Specular IOR Level'].default_value=.31
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if grain:
        t=m.node_tree
        rng=np.random.default_rng(len(name))
        y,x=np.mgrid[:256,:256]*tau/256
        v=1+grain*(.33*np.cos(4*x+np.sin(5*y))+.25*np.sin(9*y+np.cos(8*x))+rng.normal(0,.45,x.shape))
        if name in ('oak','leather','bag','cord'):
            v+=.08*np.cos(x+np.sin(2*y))+.09*np.exp(-np.sin(y*.5)**2/.02)
            for _ in range(100):
                a,b=rng.uniform(0,tau,2)
                v+=rng.uniform(.09,.39)*np.exp(-((x-a)/.19)**2-((y-b+.37*(x-a))/.018)**2)
        rgba=np.ones((256,256,4),dtype='f')
        rgba[:,:,:3]=np.clip(v[...,None]*c,0,1)
        img=bpy.data.images.new(name,256,256,alpha=False)
        img.pixels.foreach_set(rgba.ravel());img.pack()
        node=t.nodes.new("ShaderNodeTexImage");node.image=img;node.location=(-420,160)
        t.links.new(node.outputs[0],bs.inputs['Base Color'])
    M[name]=m
paint('nail','eeb78a',.57)
paint('skin','efaa6e',.54)
paint('rose','c96e50')
paint('lip','793e30')
paint('hair','cb7623',.42)
paint('wheat','fcb854',.42)
paint('honey','eb992e',.42)
paint('ochre','bb6023')
paint('brow','864420')
paint('lash','2b1615')
paint('ivory','ffeed7',.38)
paint('iris','844525',.3)
paint('black','21141b',.26)
paint('glint','ffffff',.16)
paint('pine','074434',.7,0,.08)
paint('jade','00865f',.57,0,.08)
paint('mint','11ad80',.48)
paint('enamel','096d53',.32,.24,.055)
paint('charcoal','30313c',.68,0,.12)
paint('linen','9f9b8e',.75,0,.1)
paint('fold','7d766d')
paint('leather','663820',.51,0,.14)
paint('oak','804423',.49,0,.14)
paint('bag','935125',.51,0,.12)
paint('cord','512919',.52,0,.11)
paint('rubber','2c211d',.79)
paint('edge','a86838',.68)
paint('lace','c19258',.71)
paint('sole','331d1b',.7)
paint('stitch','dfab67')
paint('steel','bfcbd2',.36,.74,.05)
paint('gun','525364',.4,.65)
paint('brass','e4a241',.34,.66)
paint('violet','50347c',.44,0,.08)
paint('floor','bcb5a7',.88)
groups={}
def group(name):
    global parent
    parent=bpy.data.objects.new(name,None)
    sc.collection.objects.link(parent)
    groups[name]=parent
def finish(o,n,m):
    o.name=n
    o.parent=parent
    o.data.materials.append(M[m])
    for f in o.data.polygons:f.use_smooth=True
    return o
def ball(n,m,p,r,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=p)
    o=finish(bpy.context.object,n,m);o.scale=r;o.rotation_euler=rot
    return o
def box(n,m,p,d,b,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    o=finish(bpy.context.object,n,m)
    for v in o.data.vertices:
        v.co=V([v.co[i]*d[i] for i in range(3)])
    o.rotation_euler=rot
    bev=o.modifiers.new('Rolled corners','BEVEL');bev.width=b;bev.segments=4
    o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return o
def surface(n,m,rows,sub=1,reverse=False):
    a=len(rows);b=len(rows[0]);f=[]
    for i in range(a-1):
        for j in range(b):
            k=i*b+j;l=i*b+(j+1)%b
            f.append([k,l,l+b,k+b])
    f += [list(reversed(range(b))),list(range((a-1)*b,a*b))]
    me=bpy.data.meshes.new(n)
    me.from_pydata([v for row in rows for v in row],[],[q[::-1] if reverse else q for q in f])
    uv=me.uv_layers.new()
    for poly in me.polygons:
        for index in poly.loop_indices:
            j=me.loops[index].vertex_index
            u=j%b/b
            if poly.index%b==b-1 and u==0:u=1
            uv.data[index].uv=(u,j//b/(a-1))
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
    if sub:
        mod=o.modifiers.new('Silk','SUBSURF');mod.levels=mod.render_levels=sub
    return finish(o,n,m)
def loft(n,m,keys,p=(0,0,0),yaw=0,power=1,sub=1):
    rows=[]
    def sp(x):return copysign(abs(x)**power,x)
    for z,rx,ry,*delta in keys:
        dx,dy=(delta+[0,0])[:2]
        row=[]
        for j in range(32):
            a=tau*j/32
            x=rx*sp(cos(a))+dx;y=ry*sp(sin(a))+dy
            row.append((p[0]+x*cos(yaw)-y*sin(yaw),p[1]+x*sin(yaw)+y*cos(yaw),p[2]+z))
        rows.append(row)
    return surface(n,m,rows,sub)
def tube(n,m,pts,r,ref=(0,1,0),squash=1,sub=1,sides=12):
    pts=list(map(V,pts));rows=[]
    if isinstance(r,(float,int)):r=[r]*len(pts)
    for i,c in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if not i:
            u=tangent.cross(V(ref))
            if u.length<.05:u=tangent.orthogonal()
        else:u=u-tangent*u.dot(tangent)
        u.normalize();v=tangent.cross(u)
        rows.append([c+r[i]*(cos(tau*j/sides)*u+squash*sin(tau*j/sides)*v) for j in range(sides)])
    return surface(n,m,rows,sub)
def band(n,m,a,b,r,end=None):
    if end is None:end=r
    a,b=V(a),V(b)
    tube(n,m,[a.lerp(b,k) for k in (0,.05,.17,.83,.95,1)],[r*.89,r,r,end,end,end*.89],sides=20)
def hoop(n,m,z,rx,ry,h,y=0):
    loft(n,m,[(z-h/2,rx-.12,ry-.12),(z-h/2,rx,ry),(z-h*.35,rx,ry),(z+h*.35,rx,ry),(z+h/2,rx,ry),(z+h/2,rx-.12,ry-.12)],(0,y,0))
group('Body')
loft('Doublet','pine',[(11.4,4.09,2.76),(11.55,4.38,2.89),(12.3,4.12,2.75),(13.6,3.2,2.24),(14.6,3.53,2.39),(16.4,3.85,2.65),(18,4.35,2.45),(18.87,3.72,2.1),(19.55,1.92,1.7)])
hoop('Hem','jade',11.58,4.44,2.95,.47)
hoop('Belt','cord',13.37,3.8,2.62,1.28)
for z in [12.87,13.87]:hoop('Belt edge','leather',z,3.84,2.67,.14)
box('Buckle','brass',(0,-2.62,13.38),(1.88,.45,1.46),.23)
box('Inlay','cord',(0,-2.87,13.38),(1.29,.12,.87),.11)
box('Tongue','brass',(.25,-2.98,13.38),(1.07,.15,.18),.06)
for s in [-1,1]:
    box('Loop','oak',(s*1.72,-2.4,13.4),(.45,.36,1.45),.12,(0,0,s*.41))
    tube('Harness','leather',[(s*3,2.45,16),(s*3,1.7,19),(s*2.85,0,19.65),(s*2.85,-1.7,18.86),(s*2.5,-2.14,16.9),(s*2.6,-1.83,15),(s*3.3,0,14.2),(s*3,2.38,14.5)],.49,(0,0,1),.43,2)
    box('Slide','brass',(s*2.57,-2.22,16.25),(.84,.24,.37),.09,(0,0,s*.39))
band('Neck','skin',(0,0,18.6),(0,0,21.5),1.69)
loft('Folded cowl','jade',[(17.1,.38,.35,0,-2.3),(17.65,1.6,.79,0,-2.11),(18.5,2.94,2.14,0,-.66),(19.2,3.04,2.53),(19.85,2.45,2.26),(20,2.23,2)])
tube('Scarf fold','mint',[(-2.66,-.83,19),(-2.2,-2.3,18.65),(-.38,-3.04,18.23),(1.65,-2.63,18.92),(2.67,-.76,19.3)],[.05,.25,.3,.28,.05],sub=2)
group('Pack')
box('Rucksack','oak',(0,3.18,16.35),(7.35,3.66,6.65),1.5)
box('Bellows','bag',(0,4.48,15.55),(6.37,1.74,4.63),.83)
box('Flap','bag',(0,4.42,17.92),(7.21,2.31,3.69),1.09)
tube('Piping','cord',[(-3.49,4.95,18.1),(-3.15,5.51,16.55),(-2,5.61,16.12),(0,5.62,15.99),(2,5.61,16.12),(3.15,5.51,16.55),(3.49,4.95,18.1)],.108,sub=2)
for s in [-1,1]:
    x=s*2.05
    box('Pack strap','cord',(x,5.51,16.38),(.66,.32,3.95),.15)
    box('Pack buckle','brass',(x,5.75,16.22),(.94,.24,.83),.09)
    box('Keeper','oak',(x,5.89,16.26),(.53,.15,.46),.07)
    ball('Rivet','brass',(x,5.7,15),(.135,.09,.135))
    box('Pocket','leather',(s*3.51,3.34,15.86),(1.38,2.5,3.22),.55)
    box('Pocket flap','oak',(s*3.63,3.39,16.73),(1.38,2.56,1.39),.45)
    ball('Stud','brass',(s*4.32,3.3,16.48),(.09,.2,.2))
for s in [-1,1]:
    side='.L' if s==1 else '.R'
    x=2.4*s;y=-.32*s
    group('Thigh'+side)
    loft('Breeches','linen',[(6.85,1.3,1.34),(7.7,1.71,1.7),(7.92,1.99,1.89),(8.38,1.94,1.94),(8.57,1.8,1.8),(9.23,1.99,2.1,-s*.2),(10.73,2,1.92,-s*.6),(11.5,1.77,1.65,-s*.76),(12.48,1.48,1.27,-s*.87)],(x,y,0))
    group('Boot'+side)
    # Curved last. Narrow heel and waist, broad ball, toe spring.
    yaw=s*.21
    def foot(u,v,z):
        return V((x+u*cos(yaw)-v*sin(yaw),y+u*sin(yaw)+v*cos(yaw),z))
    def power(v,n):return copysign(abs(v)**n,v)
    def last(name,m,keys):
        rows=[]
        for z,rx,front,heel,fl in keys:
            row=[]
            for j in range(48):
                a=tau*j/48
                v=power(sin(a),.84)*(front+heel)/2+(heel-front)/2
                waist=1-.122*exp(-((v+.48)/1.07)**2)-.075*max(v/2.5,0)
                u=power(cos(a),.821)*rx*(1+(waist-1)*fl)
                spring=fl*(.27*max(0,(-v-3.63)/1.68)**2+.13*exp(-((v+.25)/.8)**2))
                crease=(1-fl)*.094*sin(3*a+z)*exp(-((z-4.1)/1.24)**2)
                row.append(foot(u,v,z+spring+crease))
            rows.append(row)
        return surface(name,m,rows,1)
    last('Tread base','sole',[(.115,2.01,5.04,2.25,1),(.14,2.2,5.22,2.33,1),
          (.32,2.23,5.26,2.35,1),(.454,2.21,5.22,2.31,1),(.5,2.18,5.15,2.28,1)])
    for k in range(10):
        v=-4.61+k*.704
        width=[1.29,1.81,2,2.13,2.14,2.03,1.79,1.62,1.52,1.18][k]
        for j in [-1,1]:
            box('Lug','rubber',foot(j*width*.51,v,.114+.142*exp(-((v+.25)/.85)**2)+.133*(k==0)),(width,.51,.227),.062,(0,0,yaw+j*.14))
    last('Stitched welt','edge',[(.405,2.14,5.18,2.26,1),(.43,2.23,5.22,2.32,1),
          (.56,2.21,5.2,2.3,1),(.59,2.12,5.13,2.28,1)])
    vamp=last('Trail boot','oak',[(.5,2.16,5.16,2.25,1),(.82,2.17,5.17,2.24,1),
          (1.33,2.13,5.05,2.16,.83),(1.72,2.02,4.65,2.03,.62),
          (1.97,1.92,3.8,1.94,.37),(2.28,1.81,3.07,1.83,.24),
          (2.91,1.73,2.51,1.76,.12),(3.39,1.66,2.08,1.8,.06),
          (3.68,1.78,1.99,1.88,0),(3.89,1.59,1.83,1.7,0),
          (4.11,1.76,1.95,1.89,0),(4.36,1.64,1.84,1.81,0),
          (4.7,1.78,1.91,1.88,0),(5.85,1.83,1.99,1.93,0),(6.74,1.97,2.1,2.02,0),(7.13,1.84,1.96,2,0)])
    # Leather overlays and trim trace the actual surface.
    bpy.context.view_layer.update()
    shape=vamp.evaluated_get(bpy.context.evaluated_depsgraph_get())
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromObject(vamp,bpy.context.evaluated_depsgraph_get())
    def front(u,z,depth=.03):
        hit,n,_,_=tree.ray_cast(foot(u,-8,z),foot(0,1,0)-foot(0,0,0))
        if hit is None: raise ValueError((u,z))
        return hit+n*depth
    def skinpatch(n,m,fn,nu=16,nv=10):
        v=[fn(i/nu,k/nv) for k in range(nv+1) for i in range(nu+1)]
        f=[]
        for k in range(nv):
            for i in range(nu):
                a=k*(nu+1)+i
                f.append([a,a+1,a+nu+2,a+nu+1])
        mesh=bpy.data.meshes.new(n)
        mesh.from_pydata(v,[],f)
        uv=mesh.uv_layers.new()
        for loop in mesh.loops:
            idx=loop.vertex_index
            uv.data[loop.index].uv=(idx%(nu+1)/nu,idx//(nu+1)/nv)
        ob=bpy.data.objects.new(n,mesh);sc.collection.objects.link(ob)
        solid=ob.modifiers.new('Leather thickness','SOLIDIFY');solid.thickness=.066
        bevel=ob.modifiers.new('Edge','BEVEL');bevel.width=.028;bevel.segments=2
        return finish(ob,n,m)
    def around(a,z,depth):
        radial=foot(sin(a),-cos(a),0)-foot(0,0,0)
        hit,normal,_,_=tree.ray_cast(foot(0,0,max(.97,z))+radial*8,-radial)
        if hit is None:raise ValueError((a,z))
        hit.z=z
        return hit+normal*depth
    def cap(i,k):
        a=(i-.5)*1.48
        low=.565+.224*exp(-(a/.28)**2)
        return around(a,low+(1.87-.94*(abs(a)/.74)**1.68-low)*k,.054)
    skinpatch('Burnished toe','leather',cap,32,14)
    tube('Toe seam','cord',[cap(t,1) for t in np.linspace(0,1,45)],.043)
    for k in range(20):
        tube('Waxed thread','edge',[cap(t,.928) for t in np.linspace(.035+k*.047,.06+k*.047,4)],.018,sub=0,sides=6)
    for k in range(14):
        left=.32+.3*sin(7*k);z=.23+.47*(1+sin(11*k))/2
        tube('Scuff','edge' if k%4 else 'cord',[cap(left+a,z+.04*sin(k)*j)+V((0,-.008,0)) for j,a in enumerate((0,.019,.027+.009*sin(k)))],[.003,.024,.002],sides=6)
    # Padded tongue, stitched facings and crossed laces.
    def tongue(i,k):return front((i-.5)*(1.77-.51*k),2.02+4.14*k,.058)
    skinpatch('Tongue','cord',tongue,14,32)
    for j in [-1,1]:
        def quarter(i,k):
            a=j*(.44+.055*k)+(i-.5)*.49
            return around(a,2.39+3.99*k+.14*cos((i-.5)*pi),.092)
        skinpatch('Eyestay','leather',quarter,12,32)
        tube('Quarter seam','edge',[quarter(.5+j*.408,t) for t in np.linspace(.05,.96,27)],.024,sides=8)
        def panel(i,k):
            a=(i-.5)*1.84+pi+j*.36
            return around(a,.6+(1.81+.47*cos(a))*k,.055)
        if j==1:
            skinpatch('Heel counter','leather',panel,24,12)
            tube('Counter seam','edge',[panel(t,.95) for t in np.linspace(0,1,30)],.034)
    def hole(j,k,depth=.16):
        return front(j*(.78+.07*cos(k*pi/4)),2.77+k*.72,depth)
    for k in range(5):
        for j in [-1,1]:
            h=hole(j,k)
            ball('Eyelet','brass',h,(.186,.104,.188),(.335 if k==0 else .03,0,yaw+j*.43))
            ball('Eyelet centre','sole',hole(j,k,.245),(.11,.055,.116),(0,0,yaw+j*.43))
            if k<4:
                pts=[]
                for t in np.linspace(0,1,13):
                    u=j*(1-2*t)*(.78+.07*cos((k+t)*pi/4))
                    pts.append(front(u,2.77+(k+t)*.72,.23+(.14 if j>0 else -.035)*sin(t*pi)))
                tube('Lacing','lace',pts,.092,sub=1,sides=8)
    # Front-only chestnut leather keeper and curved brushed metal clasp.
    def belt(i,k):
        return around((i-.5)*1.74,2.035+.522*k-.73*(abs(i-.5)*2)**1.55,.123)
    skinpatch('Instep strap','cord',belt,32,12)
    for edge in (.11,.9): tube('Strap piping','oak',[belt(t,edge) for t in np.linspace(0,1,43)],.032,sides=8)
    def clasp(i,k):
        return around((i-.5)*.585,2.034+.509*k-.086*(abs(i-.5)*2)**1.55,.204+.039*sin(i*pi))
    skinpatch('Brushed clasp','steel',clasp,24,8)
    for j in [-1,1]:
        tube('Keeper','oak',[belt(.5+j*.207,t) for t in np.linspace(-.08,1.08,8)],.095)
        ball('Rivet','gun',clasp(.5+j*.368,.53),(.063,.071,.061))
    last('Padded collar','leather',[(5.89,1.78,1.95,1.93,0),(5.98,2.05,2.15,2.16,0),
         (6.2,2.14,2.19,2.21,0),(6.77,2.08,2.22,2.21,0),(7.04,2.14,2.24,2.27,0),
         (7.31,2.08,2.18,2.21,0),(7.44,1.94,1.97,2.03,0),(7.37,1.64,1.69,1.75,0)])
    last('Soft trim','cord',[(6.85,2.065,2.2,2.19,0),(6.96,2.145,2.28,2.3,0),(7.045,2.14,2.28,2.3,0),(7.11,2.07,2.21,2.22,0)])
    group('Upper arm'+side)
    x=4.37*s
    ball('Sleeve','charcoal',(x,0,16.56),(1.66,1.89,2.55),(0,-s*.23,0))
    loft('Pauldron','enamel',[(16.52,2.04,2.27),(16.65,2.17,2.34),(17.36,2.05,2.26,-s*.08),(18.94,1.75,1.91,-s*.46),(19.64,.95,1.11,-s*.75),(19.77,.44,.55,-s*.81)],(x,0,0))
    loft('Silver edge','steel',[(16.27,1.93,2.18),(16.34,2.24,2.41),(16.76,2.21,2.38),(16.89,2.09,2.27)],(x,0,0))
    for j in [-1,1]:
        ball('Rivet','brass',(x+s*1.41,j*1.66,17.26),(.185,.185,.185))
    band('Sleeve band','gun',(4.76*s,-.14,14.58),(4.72*s,-.1,15.51),1.63,1.68)
    band('Sleeve trim','steel',(4.8*s,-.16,14.57),(4.77*s,-.12,15.1),1.65)
    group('Forearm'+side)
    tube('Elbow','skin',[(4.72*s,0,15.36),(4.98*s,-.22,14.09),(5.16*s,-.6,12.76),(5.24*s,-.88,11.44)],[1.27,1.34,1.13,1.12],sides=20)
    band('Gauntlet','leather',(s*5.26,-1.23,10.48),(s*5.09,-.59,13.21),1.18,1.47)
    band('Turnback','oak',(s*5.1,-.74,12.57),(s*5.06,-.57,13.34),1.52,1.62)
    band('Wrist strap','cord',(s*5.27,-1.24,10.6),(s*5.22,-1.09,11.18),1.34)
    ball('Brass pin','brass',(s*6.57,-1.2,10.93),(.12,.2,.2))
    group('Hand'+side)
    # Anatomical local coordinates. Outward is the back of the hand.
    # Rotate slightly towards the observer, index finger on the front edge.
    def hand(x,y,z):
        a=-.28
        return V((s*(5.34+x*cos(a)-y*sin(a)),-1.47+x*sin(a)+y*cos(a),z))
    palm=[(9.23,.42,1.04,.12,-.14),(9.33,.61,1.32,.11,-.13),
          (9.63,.69,1.39,.08,-.09),(10.1,.77,1.32,0,-.04),
          (10.56,.74,1.09,-.02,.08),(10.99,.76,.98,-.05,.17)]
    def hand_profile(n,m,profile):
        rings=[]
        for z,rx,ry,cx,cy in profile:
            ring=[]
            for j in range(24):
                a=tau*j/24
                def shape(t):return copysign(abs(t)**.76,t)
                ring.append(hand(cx+rx*shape(cos(a)),cy+ry*shape(sin(a)),z))
            rings.append(ring)
        surface(n,m,rings,2,reverse=s<0)
    hand_profile('Fingerless glove','leather',palm)
    hand_profile('Cuff binding','oak',[(10.33,.8,1.14,0,.07),(10.38,.95,1.22,0,.07),
        (10.55,1.08,1.27,0,.12),(10.67,1.04,1.23,0,.12)])
    # Raised leather panel on the back of the glove.
    for j in [-1,0,1]:
        tube('Back seam','oak',[hand(.73,.56*j,10.43),hand(.805,.59*j-.03,10.12),
            hand(.81,.66*j-.08,9.81),hand(.739,.69*j-.13,9.47)],[.016,.052,.054,.014])
    def fitted_nail(name,target,c,axis,along,width,length):
        bpy.context.view_layer.update()
        geom=target.evaluated_get(bpy.context.evaluated_depsgraph_get())
        axis.normalize()
        lateral=along.cross(axis).normalized()
        along=axis.cross(lateral)
        rows=[]
        for r,lift in [(1,-.034),(1,.003),(.92,.011),(.72,.015),(.4,.018),(.09,.018)]:
            row=[]
            for k in range(24):
                a=tau*k/24
                pt=c+r*(lateral*width*cos(a)*(.97+.08*sin(a))+along*length*sin(a))
                ok,p,n,_=geom.ray_cast(pt+axis*1.1,-axis)
                if not ok:raise ValueError((name,pt))
                row.append(p+lift*n)
            rows.append(row)
        surface(name,'nail',rows,1)
    for j in range(4):
        # Resting fingers, progressively more flexion towards the little finger.
        h=[9.55,9.47,9.51,9.64][j]
        y=[-1.10,-.412,.258,.86][j]
        r=[.338,.35,.32,.275][j]
        length=[1.83,1.98,1.81,1.49][j]
        curl=[.71,.89,1.02,1.05][j]+(.12 if s<0 else 0)
        def finger(q):
            a=.21-.075*j
            return hand(.22+.16*cos((j-1.2)*1.13)+length*(a*q-curl*max(0,q)**2.25*.73),
                        y+q*(j-1.35)*.045,h-length*(q-.255*curl*q**3))
        tube('Glove finger','leather',[finger(q) for q in (-.175,-.06,.08,.19,.28,.325)],
            [r*.75,r*1.14,r*1.13,r*1.07,r*1.03,r*.99],(0,1,0),.96,2)
        band('Cut edge','oak',finger(.25),finger(.333),r*1.095,r*1.07)
        digit=tube(['Index','Middle','Ring','Little'][j],'skin',[finger(q) for q in (.235,.31,.39,.455,.54,.67,.728,.78,.88,.95,.992,1.032,1.058)],
            [r*k for k in (.85,.956,.93,.991,.926,.867,.894,.86,.814,.78,.67,.42,.09)],(0,1,0),.93,2)
        along=finger(.97)-finger(.8)
        axis=along.cross(V((s*sin(.28),cos(.28),0)))*s
        fitted_nail('Nail',digit,finger(.881),axis,along,r*.46,r*.58)
    tube('Thumb saddle','leather',[hand(-.34,-.29,10.47),hand(-.41,-.81,10.18),
        hand(-.45,-1.28,9.89),hand(-.56,-1.52,9.52)],[.59,.66,.505,.415],(1,0,0),1,2)
    band('Thumb binding','oak',hand(-.514,-1.424,9.72),hand(-.596,-1.53,9.49),.482,.452)
    thumb=tube('Thumb','skin',[hand(-.47,-1.37,9.88),hand(-.59,-1.53,9.55),hand(-.65,-1.63,9.27),
        hand(-.69,-1.6,9.1),hand(-.684,-1.52,8.85),hand(-.617,-1.39,8.61),hand(-.562,-1.27,8.53)],
        [.363,.391,.399,.362,.355,.27,.055],(1,0,0),1,2)
    c=hand(-.666,-1.551,8.901)
    axis=(hand(.013,-2.215,8.697)-c).normalized()
    along=hand(-.62,-1.39,8.61)-hand(-.69,-1.625,9.23)
    # Shift towards the tip in the nail plane, then project back onto the thumb.
    forward=(along-axis*along.dot(axis)).normalized()
    fitted_nail('Thumbnail',thumb,c+.178*forward,axis,along,.178,.217)
group('Sword')
guard=V((3.75,-1.08,13.42))
axis=V((.02,.85,-.54)).normalized()
cross=V((0,.54,.85)).normalized()
def sword(k):return guard+k*axis
band('Scabbard','cord',sword(.18),sword(10.35),.88,.5)
band('Silver throat','steel',sword(.15),sword(1.75),.99,.91)
band('Chape','brass',sword(9.43),sword(10.68),.64,.3)
band('Scabbard collar','brass',sword(2.2),sword(2.52),.92)
band('Guard','violet',guard-2*cross,guard+2*cross,.41)
for s in [-1,1]:ball('Finial','brass',guard+s*cross*1.93,(.37,.37,.38))
band('Grip','violet',sword(-4.22),sword(-.18),.45)
for j in range(6):
    k=-.65-j*.57
    band('Wrap','gun',sword(k),sword(k-.11),.47)
ball('Pommel','steel',sword(-4.47),(.73,.65,.68))
band('Pommel ring','brass',sword(-4.1),sword(-3.85),.56)

group('Head')
loft('Face','skin',[(19.65,.93,1.41,0,-1.94),(19.97,1.93,2.56,0,-1.46),(20.91,3.42,3.65,0,-1.01),(22.13,4.29,4.19,0,-.72),(23.46,4.54,4.38,0,-.65),(25.48,4.72,4.46,0,-.55),(28.2,3.94,3.92,0,-.34),(29.36,2.31,2.63,0,-.2),(29.52,1,.95)],power=.925,sub=2)
for s in [-1,1]:
    # Pointed ear with rolled helix and recessed warm concha.
    outline=[(4.0,22.09),(5.05,22.21),(6.4,23.13),(7.82,24.76),(8.82,26.58),(8.91,26.98),(8.69,26.98),(7.4,26.37),(5.51,25.94),(4.16,25.13),(3.85,23.53)]
    ears=[]
    for scale,depth in [(.48,.65),(.93,.46),(1.05,.08),(1,-.41),(.84,-.63),(.7,-.43),(.55,.02),(.22,.08)]:
        row=[]
        for x,z in outline:
            x=5.21+(x-5.21)*scale
            z=23.88+(z-23.88)*scale
            row.append((s*x,(x-4)*.64-1+depth,z))
        ears.append(row)
    ear=surface('Ear','skin',ears,2,reverse=s<0)
    ear.data.materials.append(M['rose'])
    for f in ear.data.polygons:
        if f.index>=5*len(outline):f.material_index=1
    tube('Inner ear','skin',[(s*4.26,-1.2,22.8),(s*4.95,-.99,23.56),(s*6.44,.22,24.48)],[.25,.25,.02],sub=2)
# Surface-following details keep the jaw and almond eyes readable at an angle.
bpy.context.view_layer.update()
head=bpy.data.objects['Face'].evaluated_get(bpy.context.evaluated_depsgraph_get())
def at(x,z,offset=.02):
    hit,p,_,_=head.ray_cast(V((x,-12,z)),V((0,1,0)))
    if not hit: raise ValueError((x,z))
    return V((x,p.y-offset,z))
for s in [-1,1]:
    def eye(u,v,d=0):
        x=s*(1.88+1.23*u)
        z=23.63+.13*u+(.82 if s>0 else .76)*v
        return at(x,z,.025+.235*max(0,1-u*u-v*v)+d)
    def eye_patch(name,m,fn):
        rings=[]
        for t in (1,.94,.8,.67,.5,.34,.2,.08,.002):
            rings.append([fn(t*cos(j*tau/40),t*sin(j*tau/40)) for j in range(40)])
        # Only the front surface.
        verts=[p for r in rings for p in r]; faces=[]
        for i in range(len(rings)-1):
            for j in range(40):
                k=i*40+j;l=i*40+(j+1)%40
                faces.append([k,l,l+40,k+40][::s])
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces)
        o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o)
        finish(o,name,m)
    def almond(u,v):
        return eye(u,v*(1-.27*abs(u))*(.91 if v>0 else 1))
    eye_patch('Eye','ivory',almond)
    def disc(name,m,r,depth):
        def place(a,b):
            u=-.074+s*.166+r*a*.483
            v=.02+r*b*.982
            return eye(u,v*(1-.27*abs(u))*(.91 if v>0 else 1),depth)
        eye_patch(name,m,place)
    disc('Iris rim','lash',1,.027)
    disc('Amber','iris',.85,.049)
    disc('Pupil','black',.6,.07)
    ball('Catchlight','glint',eye(-.074+.015*s,.274,.11),(.111,.084,.111))
    for sign in (1,-1):
        pts=[almond(cos(t),sin(t)*sign)+V((0,-.045,0)) for t in np.linspace(.015,pi-.015,17)]
        tube('Eyelid','lash' if sign==1 else 'rose',pts,[.045+(.103 if sign==1 else .018)*sin(j*pi/16) for j in range(17)])
    tube('Brow','brow',[at(s*x,z,.064) for x,z in [(.54,24.71),(.8,24.74),(1.34,24.94),(2.19,25.29 if s>0 else 25.04),(2.76,25.42 if s>0 else 25.06),(3.22,25.24 if s>0 else 24.91),(3.54,25.05 if s>0 else 24.74)]],[.025,.15,.197,.224,.165,.079,.012],squash=.69,sub=2)
loft('Nose','skin',[(22.06,.22,.24,0,-4.83),(22.24,.49,.5,0,-4.98),(22.47,.47,.59,0,-5.06),(22.69,.34,.51,0,-4.99),(23.56,.23,.31,0,-4.87),(24.05,.2,.17,0,-4.8)],sub=2)
tube('Mouth','lip',[at(x,z,.024) for x,z in [(-1.16,21.46),(-.89,21.36),(-.33,21.31),(.26,21.32),(.83,21.43),(1.31,21.65),(1.5,21.89)]],[.018,.081,.099,.098,.08,.09,.014],sub=2)
tube('Lip','rose',[at(x,z,.002) for x,z in [(-.54,21.11),(.16,21.01),(.69,21.2)]],[.008,.068,.008])

# Hair shell rising at the front, falling to the nape.
rows=[]
for k in range(14):
    f=k/13
    row=[]
    for j in range(48):
        a=tau*j/48
        t=(1.74+.59*sin(a))*(1-f)+.03
        row.append((5.19*cos(a)*sin(t),-.15+5.25*sin(a)*sin(t),25.24+5.42*cos(t)))
    rows.append(row)
surface('Crown','hair',rows,1)
def lock(m,path,width,normal=(0,-1,0),flat=.54):
    tube('Lock',m,path,width,normal,flat,2,12)
for s in [-1,1]:
    lock('ochre',[(3.6*s,-1.62,27.7),(4.1*s,-2.14,25.89),(4.24*s,-2.38,23.7),(4.03*s,-2.34,22.37)],[.48,1.18,.68,.02],(s,-.45,0))
    lock('honey',[(2.46*s,-1.83,29.3),(4.24*s,-2.6,27.68),(4.78*s,-1.76,25.5),(4.25*s,-1.94,23.49)],[.66,1.57,1.04,.02],(s,-.42,0))
    lock('wheat',[(1.34*s,-1.15,30.08),(3.48*s,-2.35,29.05),(4.99*s,-2.12,26.61),(5.96*s,.03,26.56)],[.45,1.22,1.17,.01],(s,-.6,.37))
    lock('honey',[(.62*s,-.22,30.47),(3.5*s,-.36,29.96),(5.03*s,.5,27.76),(5.96*s,1.94,27.56)],[.5,1.53,1.08,.015],(s,0,1))
    lock('hair',[(3.63*s,.12,27.14),(4.47*s,.87,25.53),(4.34*s,1.62,23.28),(4.23*s,1.95,21.39)],[.84,1.41,1.27,.005],(s,.3,0))
    lock('honey',[(1.74*s,.62,29.9),(4.28*s,1.77,28.69),(4.56*s,2.52,26.24),(5.19*s,3.54,25.29)],[.53,1.62,1.3,.02],(s,.6,.4))
for j in range(-3,4):
    a=j*.415
    x,y=sin(a),cos(a)
    lock(['hair','honey','hair','honey'][abs(j)],[(x*2.7,y*2.7,29.65),(x*5.25,y*5.21,27.31),(x*5.46,y*5.37,24.54),(x*4.74,y*4.7,22.52),(x*4.54+.35,y*4.51,20.36+.56*(j%2))],[.47,1.6,1.58,1.24,.015],(x,y,.18))
for j in range(-2,3):
    a=j*.54+.22
    x,y=sin(a),cos(a)
    lock('wheat' if j%2 else 'honey',[(x*.4,y*.4,30.45),(x*3,y*3,30.19),(x*4.9,y*4.96,28.18),(x*5.72-.37,y*5.8,27.12+j%2)],[.6,1.73,1.06,.02],(x,y,.84))
lock('honey',[(-.5,-1.9,29.36),(-2.87,-3.02,28.68),(-4.84,-2.95,27.33),(-5.96,-2.5,28.43)],[.8,1.72,1.13,.02])
lock('hair',[(.91,-2,29.27),(-1.51,-3.66,28.92),(-3.33,-4.45,26.74),(-4.49,-4.11,24.7)],[1.3,1.94,1.16,.01])
lock('honey',[(1.39,-1.12,30.27),(.51,-3.64,29.44),(-1.93,-5.22,27.43),(-2.92,-5.5,25.74),(-3.34,-5.68,24.15)],[.82,1.96,1.51,.91,.01],(0,-1,.45),.64)
lock('wheat',[(1.32,-1.47,30.42),(1.54,-3.55,29.35),(.21,-5.16,27.16),(-1.65,-5.51,26.34),(-2.56,-5.76,25.22)],[.39,1.19,1.23,.57,.015],(0,-1,.33))
lock('honey',[(1.35,-1.1,29.95),(2.06,-3.41,28.8),(3.16,-3.8,27),(4.6,-3.15,26.1),(5.13,-2.57,26.3)],[.57,1.68,1.13,.68,.02],(.54,-1,.32))
lock('wheat',[(-.37,-2,28.87),(-2.21,-1.71,30.01),(-3.99,-1.7,30.18),(-5.43,-1.51,31.03)],[1.2,1.44,.78,.01])
lock('honey',[(-.12,-4.01,28.5),(1.41,-3.38,29.61),(3.91,-2.44,30.27),(4.76,-1.87,32.02)],[1.2,1.61,.91,.01])
lock('wheat',[(-.78,.44,29.95),(-.21,.69,30.72),(.68,1.7,31.03),(1.7,3.01,31.47)],[.69,1.14,.6,.01],(0,0,1))

# Cross-body sling with keeper and hammered ring.
parent=groups['Body']
path=[(-3.33,-.74,18.99),(-3.01,-1.89,18.48),(-2.51,-2.36,17.92),(-1.64,-2.69,17.15),(-.32,-2.74,16.33),(1.4,-2.46,15.46),(2.56,-1.95,14.61),(3.25,-1.11,14.01)]
tube('Sling','leather',path,.528,squash=.34,sub=2)
for i in [-1,1]:
    tube('Sling seam','oak',[(x+.168*i,y-.125,z+.307*i) for x,y,z in path],.036,sub=2)
box('Sling keeper','brass',(-1.08,-2.89,16.74),(.89,.29,1.21),.09,(0,.57,0))
box('Webbing','cord',(-1.08,-3.05,16.74),(.56,.14,.88),.035,(0,.57,0))
ball('Sling stud','brass',(.09,-2.92,16.13),(.16,.09,.16))
from mathutils import Matrix
def pose(name,pivot,offset,rot,scale):
    obj=groups[name]
    obj.matrix_world=Matrix.Translation(V(pivot)+V(offset)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale,1)) @ Matrix.Translation(-V(pivot))
pose('Head',(0,0,20),(0,-.96,2.0),(-.039,-.068,-.046),(.774,.789,.812))
pose('Body',(0,0,12),(0,0,1.14),(.089,0,.043),(.907,.918,1.088))
pose('Pack',(0,0,12),(-.09,-.22,1.14),(.089,0,.043),(.925,.94,1.068))
pose('Sword',(3.75,-1,13.4),(-.377,.08,1.22),(.074,.05,.045),(1,1,1))
for s,side in [(1,'.L'),(-1,'.R')]:
    pose('Boot'+side,(2.4*s,-.32*s,0),(.34*s,-.71*s,0),(0,0,.11*s),(.839,.857,1.07))
    pose('Thigh'+side,(2.4*s,-.32*s,7.44),(.33*s,-.62*s,.022),(-.085*s,-.146*s,0),(.893,.946,1.25))
    for member in ['Upper arm','Forearm','Hand']:
        pose(member+side,(s*4.4,0,18),(-.21*s,-.41+.23*s,1.66),(.045 if s==1 else -.09,-.149 if s==1 else .05,.036),(.858,.899,1.076))
# Normalize the standing study to the intended figure height.
root=bpy.data.objects.new('Nigel',None)
sc.collection.objects.link(root)
for obj in groups.values():obj.parent=root
root.scale=(.985,)*3

# Studio, excluded from export
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(out/"Nigel.glb"),export_format='GLB',use_selection=True,export_apply=True)
sc.world=bpy.data.worlds.new("Sky")
sc.world.color=(.26,.29,.34)
bpy.ops.mesh.primitive_plane_add(size=1800,location=(0,0,-.013))
bpy.context.object.data.materials.append(M['floor'])
look=V((0,0,15.62))
def aim(o):o.rotation_euler=(look-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-23,-34,52),29500,32,(1,.83,.65)),((31,-16,28),7500,25,(.76,.86,1)),((6,26,44),29500,20,(1,.84,.59))]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    o=bpy.context.object
    o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=col
    aim(o)
bpy.ops.object.camera_add()
cam=sc.camera=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=38.6
for name,az,el in [('hand',34,-3),('other',-44,2),('boots',33,16),('portrait',28,8),('blick',18,3),('spiel',45,30),('rev',-45,30),('back',-135,30),('pack',135,30)]:
    look=V((0,-.55,25.59)) if name=="blick" else V((0,0,15.62))
    cam.data.ortho_scale=18.5 if name=="blick" else 38.6
    if name=='other':
        look=V((-5.37,-2.41,10.28))
        cam.data.ortho_scale=8.1
    if name=='hand':
        look=V((6.22,-1.23,10.36))
        cam.data.ortho_scale=7.6
    if name=='boots':
        look=V((0,-1.32,3.56))
        cam.data.ortho_scale=15.3
    cam.location=look+V((sin(radians(az)),-cos(radians(az)),tan(radians(el))))*60
    aim(cam)
    sc.render.filepath=str(out/(name+'.png'))
    if name=='spiel':
        sc.render.use_file_extension=True
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'Nigel.blend'))
    bpy.ops.render.render(write_still=True)

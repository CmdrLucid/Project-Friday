"""Game meshes for the Massan square, room 592. Blender 5.2, see MODELS.md.
One repeating cell per plant. All measurements are in game units.
"""
from pathlib import Path
from math import sin, cos, tau, pi
from random import Random
import os
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Vector as V

sys.path.insert(0,str(Path(__file__).resolve().parent))
import massan_homes as home

assets=home.ASSETS
folder='massan_square'
out=assets/folder
out.mkdir(exist_ok=True,parents=True)
plinth=16 if '--original-height' in sys.argv else 8
land=False        # the one form for every distance out in the landscape (build(.., land_view)): all sprays and leaves of the near model, each with fewer faces
shade=False       # with land: the body that throws the shadow, a tenth of the faces
Z=V((0,0,1))
O=V((0,0,0))


def ray(a):
    return V((cos(a),sin(a),0))


def swatch(name):
    """Eight horizontal paint strips with padding, one draw surface per prop."""
    size=128 if far else 256
    v,u=np.mgrid[:size,:size]/size
    rng=np.random.default_rng(592)
    def noise(h,w):
        data=rng.normal(size=(h,w))
        i,j=(v*h).astype(int),(u*w).astype(int)
        a,b=v*h-i,u*w-j
        a,b=a*a*(3-2*a),b*b*(3-2*b)
        return sum(data[(i+di)%h,(j+dj)%w]*abs(1-di-a)*abs(1-dj-b)
                   for di in (0,1) for dj in (0,1))
    # Bark, deep crown, middle, sunlit, individual leaves, new growth, stone and trim.
    colors=['88532e','124737','255f37','367e38','53953b','78aa40','76888c','57696c']
    if name=='Pine':
        colors[1:6]=['17533f','22704a','35894c','4a9b50','74ad4d']
    if name=='Shrub':
        colors[:6]=['8f5826','0c432f','11532e','206938','418e32','78ac35']
    if name=='Bear':
        colors[2:6]=['3c653f','547c41','699137','90af49']
    pigment=np.array([list(bytes.fromhex(c)) for c in colors])/255
    strip=(v*8).astype(int)
    t=((v*8-strip)-.13)/.74
    tint=noise(12,9)*.053+noise(37,25)*.033+noise(size,size)*.022
    wood=noise(5,27)*.11+noise(7,11)*.082
    rock=noise(24,24)*.047+noise(62,62)*.031+noise(size,size)*.036
    if name=='Pine':
        # Fine strokes follow the direction of the branch tips.
        w=u*76+.65*t+.3*noise(17,21)
        speck=.049*np.sin(tau*w)+noise(22,72)*.04
    else:
        w=u*8
        edge=np.abs((w+.5)%1-.5)
        speck=.17*np.exp(-950*edge**2)+.035*np.cos(tau*(3*t-2*edge))+.045*(edge<.25)
    col=tint+np.where(strip==0,wood,np.where(strip>=6,rock+.78*(t.clip(0,1)-.5),speck))
    col+=np.where((strip>0)&(strip<6),.19*(t.clip(0,1)-.5),0)
    rgba=np.ones((size,size,4),dtype='f')
    rgba[:,:,:3]=(pigment[strip]*(1+col[:,:,None])).clip(0,1)
    mat=home.pigment(name+' paint','ffffff',rough=.86)
    im=bpy.data.images.new(name+' palette',size,size,alpha=False)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.location=(-580,180)
    tree.links.new(tex.outputs['Color'],tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def skin(rows,band,width=1,shift=0):
    """Rows are closed rings, each with a relative paint height."""
    last=None
    for pts,t in rows:
        row=mesh.row(pts)
        y=(band+.13+.74*t)/8
        if last is None:
            lid(row,y)
        else:
            mesh.band(last,row,0,prev,y,width,shift)
        last,prev=row,y
    lid(row,y)


def lid(row,y):
    mesh.face(row,0,[(.25,y)]*len(row),False)


def twig(points,radii,band=0,n=7):
    points=list(map(V,points))
    w=(points[-1]-points[0]).orthogonal().normalized()
    rows=[]
    for i,(p,r) in enumerate(zip(points,radii)):
        axis=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        v=axis.cross(w).normalized()
        u=v.cross(axis)
        rows.append(([p+r*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)],i/(len(points)-1)))
    skin(rows,band,.5)


def trunk(pine):
    n=6 if shade else 12 if far or land else 24
    rings=[]
    profile=[(0,3.98),(1,3.5),(2.8,2.4),(6,2.12),(11,1.81)] if pine else [
        (0,2.24),(.64,1.94),(2.4,1.48),(4.5,1.32),(7,1.1)]
    for z,r in profile:
        ps=[]
        for i in range(n):
            a=tau*i/n
            root=(.5+.5*cos(a*6+.14*z))**2
            ps.append(ray(a)*(r+root*(1.55 if pine else .78)*max(0,1-z/3.6))+Z*z)
        rings.append((ps,z/profile[-1][0]))
    skin(rings,0)
    if not pine:
        for i in range(3):
            d=ray(tau*i/3+.21)
            twig([Z*2,d*1.95+Z*3.86,d*4.85+Z*7.9],[1.04,.91,.65],0,6 if far else 9)


PINE=[(6.5,11.9,10.5,11),(11.3,11.1,10.7,10),(16.2,9.52,10.6,9),(20.8,7.56,9.9,8),(25.1,5.63,8.7,7),(29.2,3.7,6.8,6)]


def pine(tiers=PINE):
    trunk(True)
    # Drooping, overlapping boughs. Each tier pinches in between the sprays.
    for k,(z,r,h,count) in enumerate(tiers):
        steps=2 if far or shade else 3 if land else 5
        turn=.76*k+.19
        variations=[(rng.uniform(.945,1.065),rng.uniform(-.55,.55)) for i in range(count)]
        rows=[]
        for f,radius,flute,drop,t in [
                (-.012,.35,.08,.23,.03),(.05,.76,.19,.91,.33),
                (.15,1,.24,1,.82),(.36,.88,.18,.56,1),
                (.69,.49,.09,.16,.66),(1,.08,0,0,.24)]:
            if far and f in (-.012,.36) or land and f==-.012 or shade and f in (.05,.36):
                continue
            pts=[]
            for j in range(steps*count):
                a=tau*j/(steps*count)+turn+.15*f
                amp,dz=variations[((j+steps//2)//steps)%count]
                dent=(1-cos(tau*j/steps))*.5
                dr=r*radius*(1-dent*flute)*(1+(amp-1)*drop)
                zz=z+h*f+drop*((dent-.8)*2.65+dz)
                pts.append(ray(a)*dr+Z*zz)
            rows.append((pts,t if k!=5 else f*.65+.32))
        skin(rows,[1,2,2,3,3,4][k],1,.13*k)
        if far or shade or k==5:
            continue
        # A second, smaller lobe emerges from each folded spray.
        for j in range(count):
            a=turn+tau*j/count+.06
            d=ray(a)
            side=Z.cross(d)
            amp,dz=variations[j]
            tip=d*(r*amp*1.038)+Z*(z+dz-.78)
            rows=[]
            sides=3 if land else 6
            for f,w,lift in [(0,.06,0),(.40,1.02,.76),(1,.30,0)] if land else [(0,.06,0),(.22,.62,.63),(.54,1,.78),(.88,.65,.49),(1,.21,0)]:
                mid=tip-d*(r*(.39*f+.32*f**3))+Z*(h*.69*f+lift)+side*(.4*sin(f*pi))
                cross=(d+Z*.67).normalized()
                pts=[mid+w*(side*(r*1.78/count*cos(tau*i/sides))+cross*(r*.095*sin(tau*i/sides))) for i in range(sides)]
                rows.append((pts,1-f))
            skin(rows,[1,2,2,3,3,4][k],.125,j/8)


def leaf(base,direction,normal,length,width,band,ivy=False):
    axis=direction.normalized()
    side=axis.cross(normal).normalized()
    normal=side.cross(axis).normalized()
    # A folded blade with a short central rib. Widen the shoulders on ivy.
    rings=[]
    parts=[(0,.085),(.36,1),(.72,.74),(1,.032)] if not ivy else [(0,.2),(.18,1),(.46,.79),(.62,.88),(1,.045)]
    for t,b in parts:
        p=base+axis*length*t+normal*(sin(t*pi)*width*.36)
        rings.append(([p+side*width*b,p+normal*width*b*.31,p-side*width*b,p-normal*width*b*.15],t))
    skin(rings,band,.125,-.03125)


def bush():
    trunk(False)
    # The belly is circular. Four soft shoulders fill the diagonals just
    # below the leaves, including (8,8), where four rotated crowns meet.
    n=24 if far else 40
    rows=[]
    for z,r,power,ruff,t in [(4.76,2.1,2,0,.02),(5.36,5.66,2,.34,.11),
            (7.15,9.54,2,.39,.21),(9.96,11.02,2.09,.29,.34),
            (12.15,10.97,2.48,.21,.48),(13.67,10.53,2.82,.16,.62),
            (14.99,9.98,3.47,.05,.74),(15.34,6.52,2.5,.04,.89),
            (15.63,2.43,2,0,1)]:
        pts=[]
        for j in range(n):
            a=tau*j/n
            d=ray(a)
            rad=r/(abs(d.x)**power+abs(d.y)**power)**(1/power)
            bump=.63*cos(8*a+.22*z)+.27*sin(5*a-.18*z)
            pts.append(d*(rad+ruff*bump)+Z*(z+ruff*.7*sin(8*a+.06*z)))
        rows.append((pts,t))
    skin(rows,2,2)
    # Follow the dome with successively steeper, overlapping leaf sprays.
    # Roll the outer tips back under the crown to expose the forked stem.
    sprays=[(.3,15.58,7,4.54,.04,2),(2.35,15.56,12,5.82,.18,2),
            (5.34,15.35,16,5.73,.19,3.19),(8.95,14.9,19,4.97,.78,3.38),
            (10.88,12.76,20,4.85,1.37,2.42),(10.68,9.87,16,4.36,2.01,2.09)]
    for k,(radius,height,num,sz,lean,power) in enumerate(sprays):
        if far and k in (1,4,5):
            continue
        for i in range(num):
            a=tau*(i+.48*rng.random())/num+k*1.7
            d=ray(a)
            across=Z.cross(d)
            r=radius/(abs(d.x)**power+abs(d.y)**power)**(1/power)
            base=d*(r+rng.uniform(-.29,.21))+Z*(height+rng.uniform(-.14,.13)*min(1,lean*2.1))
            v=d*cos(lean)-Z*sin(lean)+across*rng.uniform(-.42,.42)
            col=rng.choice([[4,4,4,5],[3,4,4,5],[3,4,3,2],[2,3,2,3],[2,1,2,3],[1,1,2]][k])
            start=len(mesh.v)
            leaf(base,v,Z*cos(lean)+d*sin(lean),sz*rng.uniform(.9,1.1),rng.uniform(1.59,2.52),col)
            for p in mesh.v[start:]:
                if k<=2:
                    p.z=height+(p.z-height)*(.37 if k==0 else .44)
                    p.z-=.19*max(0,p.xy.length-10.24)**1.56
                elif k>=4:
                    tuck=.102*max(0,10.05-p.z)**2
                    p-=d*tuck
    for p in mesh.v:
        if p.z>15.92:
            p.z=15.92+.08*(1-1/(1+(p.z-15.92)*12))
    high=max(p.z for p in mesh.v)
    for p in mesh.v:
        p.z*=16/high
    # Bend the core and its leaves together. The central tuft can brush
    # a boot while the outer joins keep their height on the 16-unit grid.
    for p in mesh.v:
        if p.z>10:
            radius=min(1,p.xy.length/10.5)
            rise=.60*(1+cos(pi*radius))
            p.z+=rise*min(1,(p.z-10)/5)


def shrub(joined=False):
    """Round shrub by house A, with a matching shape for walkable rows."""
    # The fork opens across the original 45 degree camera.
    right=ray(pi/4)
    front=ray(-pi/4)
    n=4 if shade else 8 if land else 16 if far else 24
    rings=[]
    for z,r in [(0,1.95),(.46,1.72),(1.53,1.46),(2.62,1.49),(3.19,.92)]:
        pts=[]
        for i in range(n):
            a=tau*i/n
            flare=max(0,1-z/2)*.28*cos(5*a+.1)
            pts.append(ray(a)*(r+flare)+Z*z+right*(.12*sin(1.6*z)))
        rings.append((pts,z/4.1))
    skin(rings,0,.7)
    for s in (-1,1):
        twig([right*(s*x)+Z*z+front*y for x,y,z in
              [(.25,0,1.95),(1.19,.18,3.54),(2.43,s*.22,5.37),(4.08,s*.62,8.65)]],
              [1.13,.97,.85,.67],0,3 if shade else 6 if land else n)
    if land:
        n=9 if shade else 14

    # A scalloped canopy. Use the same curved surface for the crown and each
    # individual spray so that the little blades wrap around the shoulders.
    def canopy(a,b,lift=0):
        c=cos(b)
        s=sin(b)
        d=ray(a)
        lobe=.37*cos(5*a+.57+1.9*b)+.24*sin(3*a-2*b)+.16*cos(8*a+3*b)
        if joined:
            # Stretch only the crown toward the cell corners. The shoulders
            # overlap near z=15 while a higher centre keeps each dome visible.
            # Eight intervals from the bottom to the tip.
            profile=[(0,5.55,2),(4.32,6.08,2),(7.87,7.42,2.04),(9.48,9.98,2.36),
                     (10.43,12.39,3.05),(9.8,15.02,3.92),(6.53,15.68,2.52),
                     (3.21,16.52,2),(0,16.96,2)]
            u=max(0,min(8,4+b*8/pi))
            i=min(7,int(u))
            f=u-i
            rad,h,power=[x+(y-x)*f for x,y in zip(profile[i],profile[i+1])]
            margin=abs(s-.38)
            r=rad/(abs(d.x)**power+abs(d.y)**power)**(1/power)
            r+=lobe*c*min(.86,.06+margin*.84)
            h+=.2*sin(5*a+2*b)*c*c*min(1,margin*2)
            return d*r+Z*h+(d*cos(b+.33*c)+Z*sin(b+.33*c))*(.86*lift)
        r=(7.84-.5*s+lobe*c)*c
        z=12.36+5.63*s+c*c*(.35*sin(5*a+2*b)+.13*cos(9*a))
        return d*r+Z*z+(d*c+Z*s)*lift+right*(.32*s)

    rows=[]
    last_ring=5 if shade else 7 if land else 8 if far else 16
    for j in range(last_ring+1):
        f=j/last_ring
        b=(f-.5)*(pi-.06)
        rows.append(([canopy(tau*i/n,b) for i in range(n)],f))
    skin(rows,1)
    if shade:
        for p in mesh.v:                # the tips of the leaves stand a little out of the crown
            if p.z>6:
                p.xy*=1.07
        return
    # Lighter new leaves over deep, shaded older growth.
    steps=[(0,.06),(.38,1),(.71,.81),(1,.045)] if far or land else [
        (0,.05),(.26,.88),(.53,1),(.78,.72),(1,.025)]
    for k,(b,count) in enumerate([(1.49,6),(1.18,11),(.81,15),(.46,18),(.11,20),
                                  (-.22,19),(-.56,16),(-.87,12)]):
        for i in range(count):
            a=tau*(i+rng.uniform(-.17,.17))/count+1.42*k
            start=b+rng.uniform(-.085,.085)
            tilt=rng.uniform(-.26,.26)+.17*(-1)**i
            length=rng.uniform(.51,.65)*(1.37 if far else 1)
            width=rng.uniform(1.51,1.94)*(1.06 if far else 1)
            band=rng.choice(((3,3,4),(3,3,4,4),(2,3,4,4,5),(2,3,3,4),
                             (1,2,2,3),(1,1,2,3),(1,1,2),(1,1,2))[k])
            # Keep the same colours and starting points on retained sprays.
            if far and k in (1,3,5,7):
                continue
            last=None
            if land and k>2:            # the leaves of the sides: two pieces, those on top three
                steps=[(0,.06),(.46,1.04),(1,.045)]
            for t,w in steps:
                lat=start-length*t
                mid=a+tilt*t
                pts=[]
                uvs=[]
                for x in (-1,0,1) if far or land else (-1,-.38,0,.38,1):
                    az=mid+x*w*width/(7.8*max(.29,cos(lat)))
                    # The tip lifts over the base of the next row.
                    lift=-.22+1.14*t+.17*sin(pi*t)+w*(.24-.31*abs(x))
                    pts.append(canopy(az,lat,lift))
                    uvs.append((.375+.058*x,(band+.19+.69*t)/8))
                row=mesh.row(pts)
                if last is not None:
                    for m in range(1,len(row)):
                        mesh.face([last[m-1],row[m-1],row[m],last[m]],0,
                                  [prev[m-1],uvs[m-1],uvs[m],prev[m]])
                last,prev=row,uvs


def carving():
    """Unify the villager's standing pose in solid stone, without a skeleton."""
    with bpy.data.libraries.load(str(assets/'massan_villager/Massan.blend'),link=False) as (src,dst):
        dst.objects=src.objects
        dst.actions=['Stand']
    villager=next(o for o in dst.objects if o.type=='MESH' and o.parent and o.parent.type=='ARMATURE')
    rig=villager.parent
    sc=bpy.context.scene
    for ob in (rig,villager):
        sc.collection.objects.link(ob)
    rig.animation_data.action=dst.actions[0]
    sc.frame_set(1)
    # Bend the shoulders, elbows and wrists independently before carving.
    # Work in armature space so no changes reach the animated source.
    from mathutils import Matrix as M
    T=M.Translation
    rig.animation_data_clear()
    def apply(name,transform):
        bone=rig.pose.bones[name]
        bone.matrix=transform@bone.bone.matrix_local
        bpy.context.view_layer.update()
    def pose_arm(side,sign):
        def ends(name):
            bone=rig.data.bones[name+side]
            return bone.head_local.copy(),bone.tail_local.copy()
        def align(name,u,v):
            a,b=ends(name)
            rot=(b-a).rotation_difference(v-u).to_matrix().to_4x4()
            scale=M.Scale((v-u).length/(b-a).length,4,(b-a).normalized())
            apply(name+side,T(u)@rot@scale@T(-a))
        shoulder=rig.pose.bones['Upper'+side].head.copy()
        elbow=V((sign*5.53,-4.36,13.05))
        wrist=V((sign*1.34,-8.13,15.25))
        align('Upper',shoulder,elbow)
        align('Fore',elbow,wrist)
        pivot=ends('Paw')[0]
        rot=M.Rotation(-sign*.215,4,'Y')@M.Rotation(pi+.08,4,'X')
        apply('Paw'+side,T(wrist)@rot@M.Diagonal((.76,.87,1.36,1.))@T(-pivot))
    pose_arm('.L',1)
    pose_arm('.R',-1)
    deps=bpy.context.evaluated_depsgraph_get()
    stone=bpy.data.meshes.new_from_object(villager.evaluated_get(deps))
    for ob in (villager,rig):
        bpy.data.objects.remove(ob,do_unlink=True)
    obj=bpy.data.objects.new('Carving',stone)
    sc.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    stone.materials.clear()
    stone.remesh_voxel_size=.16
    bpy.ops.object.voxel_remesh()
    for type_,values in [('SMOOTH',dict(factor=.67,iterations=5)),
                         ('DECIMATE',dict(ratio=min(1,(2350 if far else 9600)/(2*len(obj.data.polygons)))))]:
        mod=obj.modifiers.new(type_,type_)
        for key,value in values.items():
            setattr(mod,key,value)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bpy.data.objects.remove(obj,do_unlink=True)
    # Keep only the outer carved body, discarding hidden cavities.
    unseen=set(bm.verts)
    keep=set()
    while unseen:
        todo=[unseen.pop()]
        part=set(todo)
        while todo:
            p=todo.pop()
            for e in p.link_edges:
                v=e.other_vert(p)
                if v in unseen:
                    unseen.remove(v)
                    todo.append(v)
                    part.add(v)
        if len(part)>len(keep):
            keep=part
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in keep],context='VERTS')
    bm.verts.index_update()
    bm.normal_update()
    lo=min(v.co.z for v in bm.verts)
    hi=max(v.co.z for v in bm.verts)
    uvs=[]
    for v in bm.verts:
        x,y,z=v.co
        depth=sum((e.other_vert(v).co-v.co).normalized().dot(v.normal) for e in v.link_edges)/len(v.link_edges)
        # Dark pigment in worn recesses, lighter stone on raised tool marks.
        tone=.53-1.07*depth+.055*v.normal.z+.029*sin(.9*x+z)
        # Recessed eyes and the stone nose retain a darker patina.
        h=15.65+(z-lo)*32.35/(hi-lo)
        if y < -4.55:
            eye=((abs(x)-2.51)/1.14)**2+((h-39.4)/1.18)**2
            nose=(x/1.82)**2+((h-38.27)/.92)**2
            tone-=.67*max(0,1-eye*.74)+.68*max(0,1-nose*.63)*max(0,min(1,-y-6.65))
        tone=max(.02,min(.97,tone))
        uvs.append((.5+.026*x+.019*y+.008*z,(6.13+.74*tone)/8))
        v.co.z=h-16+plinth
    ids=mesh.row([v.co.copy() for v in bm.verts])
    for f in bm.faces:
        x,y,z=f.calc_center_median()
        # Two shallow carved arcs for closed eyes and a dark nose.
        h=z-plinth
        uv=[uvs[v.index] for v in f.verts]
        eye=abs(abs(x)-2.46)<.91 and abs(h-23.19-.24*(abs(x)-2.46)**2)<.18 and y<-5.44
        nose=(x/1.49)**2+((h-22.31)/.78)**2<1 and y<-7.68
        if eye or nose:
            uv=[(u,.9) for u,v in uv]
        mesh.face([ids[v.index] for v in f.verts],0,uv)
    bm.free()


def bear():
    from mathutils.bvhtree import BVHTree
    carving()
    # Chamfered courses and a recessed band carved into a one-cell plinth.
    for band,profile in [
            (7,[(0,8.48),(.33,8.93),(1.72,8.91),(2.34,8.32)]),
            (6,[(2.32,8.31),(3.04,7.57),(11.41,7.29),(12.51,7.84)]),
            (7,[(12.47,7.85),(12.85,8.18),(13.49,8.17)]),
            (6,[(13.44,8.16),(14.26,9.05),(15.59,9.04),(16.01,8.6)])]:
        rows=[]
        for z,r in profile:
            pts=[]
            for j in range(24):
                a=tau*j/24
                d=ray(a)
                pts.append(d*(r/(abs(d.x)**6+abs(d.y)**6)**(1/6)+.072*sin(5*a+z))+Z*z)
            for p in pts:
                p.z*=plinth/16
            rows.append((pts,(z-profile[0][0])/(profile[-1][0]-profile[0][0])))
        skin(rows,band,2)
    hull=BVHTree.FromPolygons(mesh.v,mesh.f)
    # Trace the actual silhouette so ivy drapes over the lip and climbs the figure.
    def surface(a,z):
        d=ray(a)
        origin=Z*z+d*24
        hit=hull.ray_cast(origin,-d,24)[0]
        return (hit if hit is not None else Z*z+d*5)+d*.29
    for j,(start,top,slope) in enumerate([(-2.51,23,.3),(-1.62,16,-.54),(-1.13,15,-.34),(-.57,26.8,.52),
                                         (.35,18,.5),(.86,15,.31),(1.69,21,-.5),(2.15,14,.4),(3,18,-.44)]):
        top-=min(16,top)*(1-plinth/16)
        def angle(z):
            return start+slope*z/top+.095*sin(.54*z+j)
        heights=np.linspace(.56,top,int(top/(1.3 if far else .77))).tolist()
        if top>plinth:
            heights=sorted(set([z for z in heights if z<plinth-1 or z>plinth+1]+[plinth-.5,plinth-.05,plinth+.3,plinth+.75]))
        path=[surface(angle(z),z) for z in heights]
        for i,z in enumerate(heights):
            if z>=plinth+.3 and heights[i-1]<plinth+.3:
                path[i]=(path[i-1]+path[i])*.5
                path[i].z=plinth+.35
        twig(path,[.31-.16*z/top for z in heights],2,4 if far else 6)
        for i in range(1,len(path),2):
            z=heights[i]
            if z<2.6:
                continue
            a=angle(z)
            d=ray(a)
            side=Z.cross(d)
            b=(-1)**(i//2)
            base=path[i]
            axis=side*b*rng.uniform(.39,1.05)-Z+d*.42
            if z>=plinth and abs(base.xy.length-path[i-1].xy.length)>2.0:
                continue
            leaf(base,axis,d,min(z*.92,rng.uniform(2.68,3.84)),rng.uniform(1.09,1.66),rng.choice((2,3,3,4)),ivy=True)
            if not far and z<plinth+2:
                leaf(base,-side*b-Z*.5+d*.45,d,2.38,1.13,rng.choice((2,3,4)),ivy=True)

def pack_shrub(path):
    """Drop rounding noise in unchanged normals so each join stays sparse."""
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
    from game_figures import Source,Output
    src=Source(path)
    dest=Output(src.doc)
    model,=src.doc['meshes']
    part,=model['primitives']
    normals={t['NORMAL'] for t in part['targets']}
    positions={t['POSITION'] for t in part['targets']}
    for i,accessor in enumerate(src.accessors):
        data=src.array(i)
        if i in normals:
            data=np.where(np.abs(data)<.0001,0,data)
        target=34963 if i==part['indices'] else 34962
        index=dest.add(data,accessor['type'],target,bounds='min' in accessor,
                       morph=i in normals or i in positions)
        assert i==index
    for image in src.doc['images']:
        image['bufferView']=dest.put(src.raw(image['bufferView']))
    dest.save(path)


def build(name,far_view,land_view=False,shade_view=False):
    global far,land,shade,mesh,rng
    shade=shade_view
    far=far_view
    land=land_view
    rng=Random(592)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    home.materials=[swatch(name)]
    mesh=home.Surface()
    if name=='Pine':
        pine()
    elif name=='Bush':
        bush()
    elif name=='Shrub':
        shrub()
    elif name=='Bear':
        bear()
    else:
        raise ValueError(name)
    obj=mesh.finish(name)
    if name=='Shrub' and not land:
        # One model, one material. The same seed preserves every individual leaf.
        basis=mesh
        rng=Random(592)
        mesh=home.Surface()
        shrub(joined=True)
        assert mesh.f==basis.f and mesh.uv==basis.uv
        assert all((v.co-p).length<1e-5 for v,p in zip(obj.data.vertices,basis.v))
        obj.shape_key_add(name='Basis')
        single=np.array(basis.v,dtype='f')
        closed=np.array(mesh.v,dtype='f')

        def shape(label,delta):
            key=obj.shape_key_add(name=label,from_mix=False)
            key.data.foreach_set('co',(single+delta).ravel())
            key.value=0.0

        def smooth(t):
            t=np.clip(t,0,1)
            return t*t*(3-2*t)

        # Keep the low central dome wherever Nigel can stand. The rim returns
        # to the round single shrub unless a neighbour touches that side.
        x,y=closed[:,0],closed[:,1]
        radius=np.hypot(x,y)
        rim=single.copy()
        rim[:,2]-=1.22*np.clip((single[:,2]-10)/8.5,0,1)
        rounded=closed+(rim-closed)*smooth((radius-1.6)/4.3)[:,None]
        shape('Hedge',rounded-single)

        # Split the difference between adjacent sides along each diagonal.
        # With both joins on, their weights add to one even at the corner.
        wx=smooth(.5+1.15*(np.abs(x)-np.abs(y))/np.maximum(radius,1))
        for side,axis,weight in [('East',x,wx),('South',-y,1-wx),
                                 ('West',-x,wx),('North',y,1-wx)]:
            shape('Join'+side,(closed-rounded)*(weight*(axis>0))[:,None])
        obj.data.update()
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    detail='far' if far else 'near'
    path=assets/'game'/detail/folder/(name+'.glb')
    if name=='Bear' and plinth==16:
        path=out/'height_48'/detail/path.name
    if land:
        path=assets/'plants_land'/(name+('_Shade' if shade else '')+'.glb')
        detail='land'
    path.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
                              export_image_format='JPEG',export_jpeg_quality=90,export_try_sparse_sk=True)
    if name=='Shrub' and not land:
        pack_shrub(path)
    print(name,detail,len(obj.data.loop_triangles),'triangles',path.stat().st_size,'bytes',obj.dimensions[:],flush=True)
    if not far and not land:
        source=out/'height_48' if name=='Bear' and plinth==16 else out
        bpy.ops.wm.save_as_mainfile(filepath=str(source/(name+'.blend')),compress=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    args=[a for a in args if a!='--original-height']
    if 'land' in args:               # -- land: Pine and Shrub for the landscape, into plants_land/ (godot/landscape.gd)
        for kind in ['Pine','Shrub']:
            build(kind,False,True)
            build(kind,False,True,True)
        sys.exit()
    for kind in args or ['Pine','Shrub','Bear']:
        build(kind,False)

"""Game-scale Massan timber buildings. Run from Blender in background mode.
House A at (328,472,0), --B for the long house at (584,520,0),
--C for the terrace house at (408,320,32), --D for the next one at (408,384,32).
--E for the back house of the eastern pair at (552,288,32).
--F for the front house at (552,360,32).
--G for the tower at (408,256,32). Local axes +X east, +Y north, +Z up.
The output contains the house alone. Preview props and actors are separate.
"""
from pathlib import Path
from math import sin, cos, pi, tau, sqrt
from random import Random
import os
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Vector as V

ASSETS = Path(os.environ.get("LANDSTALKER_REMAKE_ASSETS", Path.home()/".landstalker_remake/assets"))
NAME = "massan_homes"
VARIANT = next((letter for letter in 'ABCDEFG' if '--'+letter in sys.argv),'A')
LONG = VARIANT=='B'
SHORT = VARIANT in ('C','D','E','G')
TOWER = VARIANT=='G'
RAISE = 64 if TOWER else 0
LABEL = "Massan_"+VARIANT
# Offset from the 37-unit half span on the north-south axis.
EXTRA = -8 if SHORT else (16 if LONG else 0)
Z = V((0,0,1))
E = V((1,0,0))
S = V((0,-1,0))

# Paint a seamless swatch in the strand direction. No procedural shader
# dependencies at run time, no artwork sampled from the reference.
def pigment(key, colour, grain=None, rough=.78, metal=0):
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    c = np.array(list(bytes.fromhex(colour))) / 255
    m.diffuse_color = (*c**2.2, 1)
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = m.diffuse_color
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if not grain:
        return m
    size = 128 if far else 256
    v,u = np.mgrid[:size,:size]/size
    rng = np.random.default_rng(59 + sum(map(ord,key)))

    def noise(h,w, x=u, y=v):
        grid = rng.normal(size=(h,w))
        i,j = np.floor(y*h).astype(int),np.floor(x*w).astype(int)
        a,b = y*h-i,x*w-j
        a,b = a*a*(3-2*a), b*b*(3-2*b)
        return sum(grid[(i+di)%h,(j+dj)%w]*abs(1-di-a)*abs(1-dj-b)
                   for di in (0,1) for dj in (0,1))

    cloud = noise(6,5)*.032 + noise(23,21)*.017 + noise(size,size)*.012
    if grain=='straw':
        w = u + .003*noise(4,9) + .008*np.sin(tau*(2*v+u))
        n = cloud + noise(4,54,w)*.105 + noise(8,124,w)*.047 + noise(2,13,w)*.062
        n -= .09 * (np.sin(tau*(w*57+noise(3,13)*.32))>.87)
    elif grain=='cloth':
        n=cloud+.046*np.sin(78*tau*u)*np.cos(50*tau*v)+noise(84,84)*.031
    elif grain=='ring':
        r = np.hypot(u-.5,v-.5) + .014*noise(5,5)
        n = cloud + .065*np.sin(61*r) - .22*(np.cos(r*61)>.91)
    else:
        w = u + .025*noise(3,7) + .006*noise(6,14)
        n = cloud + noise(3,21,w)*.081 + noise(6,81,w)*.017
        n -= np.maximum(0,np.cos(tau*(w*11+.23*noise(3,8)))-.86)*noise(5,7).clip(0,1)*.92
        if grain=='bark':
            n += .063*noise(4,11) + .036*noise(16,28)
    pixels = np.ones((size,size,4),dtype='f')
    pixels[:,:,:3] = np.clip(c*(1+n[:,:,None]),0,1)
    image = bpy.data.images.new(key, size, size, alpha=False)
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    tex = m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    tex.location = (-560,200)
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return m


def palette():
    return [
        pigment("Pine green","527447","bark"),
        pigment("Faded spruce","638456","bark"),
        pigment("Cinnamon cedar","a75d33","wood"),
        pigment("Walnut","6a3825","wood"),
        pigment("Split oak","d29655","ring"),
        pigment("Honey reed","e3a23a","straw",.91),
        pigment("Winter straw","f0b547","straw",.91),
        pigment("Hemp","d6a165",None,.92),
        pigment("Recess","21191b"),
        pigment("Antler","f2dbb0"),
        pigment("Bronze","be8042",None,.45,.46),
        pigment("Under thatch","a0602b"),
    ] + ([
        pigment("Indigo weave","116099","cloth",.9),
        pigment("Sky thread","45bfd0",None,.84),
        pigment("Slate iron","58616a",None,.57,.23),
        pigment("Pewter","abb7b9",None,.47,.42),
    ] if TOWER else [])

BLUE, BORDER, IRON, PEWTER = range(12,16)
PINE, MOSS, OAK, DARK, CUT, REED, WHEAT, ROPE, SHADE, BONE, BRASS, RUSK = range(12)


class Surface:
    def __init__(self):
        self.v, self.f, self.uv, self.m, self.soft = [], [], [], [], []

    def row(self, points):
        start = len(self.v)
        self.v.extend(points)
        return list(range(start,len(self.v)))

    def face(self, ids, mat, uv=None, smooth=True):
        self.f.append(ids)
        self.m.append(mat)
        self.soft.append(smooth)
        self.uv.extend(uv if uv is not None else [(0,0)]*len(ids))

    def band(self, a, b, mat, y0, y1, width=1, shift=0, smooth=True):
        for i in range(len(a)):
            j=(i+1)%len(a)
            u=shift+width*i/len(a)
            v=shift+width*(i+1)/len(a)
            self.face((a[i],a[j],b[j],b[i]),mat,[(u,y0),(v,y0),(v,y1),(u,y1)],smooth)

    def cap(self, row, mat):
        self.face(row,mat,[(.5+.47*cos(tau*i/len(row)),.5+.47*sin(tau*i/len(row)))
                           for i in range(len(row))],False)

    def finish(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for mat in materials:
            me.materials.append(mat)
        for p,index,soft in zip(me.polygons,self.m,self.soft):
            p.material_index = index
            p.use_smooth = soft
        me.uv_layers.new().data.foreach_set("uv",np.array(self.uv,dtype='f').ravel())
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(me)
        bm.free()
        me.update()
        if me.validate(verbose=True):
            raise ValueError("Invalid house geometry")
        ob=bpy.data.objects.new(name,me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def lathe(p, axis, profile, mat, n=12, cap=None, scale=1, flatten=1):
    w=axis.normalized()
    u=w.orthogonal().normalized()
    v=w.cross(u)
    rings=[]
    for h,r in profile:
        rings.append(mesh.row([p+w*h+r*(u*cos(tau*i/n)+v*sin(tau*i/n)*flatten) for i in range(n)]))
    for k in range(1,len(profile)):
        mesh.band(rings[k-1],rings[k],mat,profile[k-1][0]/scale,profile[k][0]/scale)
    mesh.cap(rings[0],mat if cap is None else cap)
    mesh.cap(rings[-1],mat if cap is None else cap)


def pole(a,b,r,mat,cap=None,n=None):
    length=(b-a).length
    d=min(r*.19,length*.2)
    profile=[(0,r*.82),(d,r),(length-d,r*.98),(length,r*.83)]
    if far:
        profile=[(0,r),(length,r)]
    lathe(a,b-a,profile,mat,n or (8 if far else 12),cap,31)


def hoop(c,axis,r,t,mat,major=20,minor=6):
    w=axis.normalized()
    u=w.orthogonal().normalized()
    v=w.cross(u)
    rings=[]
    if far:
        major,minor=max(8,major//2),4
    for i in range(major):
        radial=u*cos(tau*i/major)+v*sin(tau*i/major)
        rings.append(mesh.row([c+radial*(r+t*cos(tau*j/minor))+w*(t*sin(tau*j/minor))
                               for j in range(minor)]))
    for i in range(major):
        mesh.band(rings[i-1],rings[i],mat,i/major,(i+1)/major)


def tie(c,axis,r):
    d=axis.normalized()
    if far:
        pole(c-d*.86,c+d*.86,r+.21,ROPE)
        return
    for i in (-1,0,1):
        hoop(c+d*.54*i,d,r,.305,ROPE,10,4)


def timber(normal, interval, z, mat, cutout=None, sill=None, head=None):
    # The section radius controls both the wall relief and the mitre.
    # Shared vertical samples keep the two corner contours identical.
    u=Z.cross(normal)
    rings=[]
    s=9 if not far else 6
    low=max(0,z-4) if sill is None else sill
    high=z+4 if head is None else head
    bottom,upper=max(0,z-4),z+4
    section=[]
    for i in range(s+1):
        angle=pi*(i/s-.5)
        height=low+(high-low)*(.5+.5*sin(angle))
        curve=sqrt(max(0,1-(2*(height-bottom)/(upper-bottom)-1)**2))
        section.append((34.75+2.25*curve,height))
    section.extend([(29,high),(29,low)])
    x0,x1=interval
    for side,x in enumerate((x0,x1)):
        pts=[]
        for dist,h in section:
            if x is None:
                f=dist if side else -dist
            elif cutout:
                cx,cz,r=cutout
                f=cx+(-1 if side else 1)*sqrt(max(0,r*r-(h-cz)**2))
            else:
                f=x
            if x is None:
                f+=(1 if side else -1)*abs(u.y)*EXTRA
            pts.append(u*f+normal*(dist+abs(normal.y)*EXTRA)+Z*h)
        rings.append(mesh.row(pts))
    a,b=rings
    shift=random.random()
    for i in range(len(a)):
        j=(i+1)%len(a)
        coords=[]
        for k in (a[i],a[j],b[j],b[i]):
            pt=mesh.v[k]
            coords.append((pt.z/21,shift+pt.dot(u)/39))
        mesh.face((a[i],a[j],b[j],b[i]),mat,coords,i<s)
    for row in rings:
        mesh.cap(row,DARK)

def skull():
    # Ivory trail marker. A tapered bridge, raised brows and recessed sockets.
    base=E*39.4+V((0,2,41.2))
    t=Z.cross(E)
    # Each half of the brow is an annulus around a deep, slanted eye socket.
    # Profiles from the jaw to the crown run around the outside of each orbit.
    outline=[(0,-1.85,3.8),(1.6,-1.85,3.53),(2.65,-1.4,2.4),(3.36,-.42,1.93),
             (3.62,.96,1.83),(3.28,2.4,1.99),(2.37,3.72,2.28),(0,4.14,2.72),
             (0,2.72,3.51),(0,1.12,3.81),(0,-.55,3.84)]
    orbit=[(.98,-.84,3.55),(1.63,-1.05,3.42),(2.53,-.85,3.12),(2.97,-.23,2.9),
           (3.03,.62,2.88),(2.76,1.33,3.05),(2.31,1.56,3.32),(1.63,1.29,3.63),
           (1.03,.92,3.78),(.76,.42,3.86),(.76,-.28,3.8)]
    for side in (-1,1):
        def vertex(y,z,x):
            return base+t*y*side+Z*z+E*x
        rings=[
            mesh.row([vertex(y*.85,z*.87,-.93) for y,z,x in outline]),
            mesh.row([vertex(y,z,x) for y,z,x in outline]),
            mesh.row([vertex(y,z,x) for y,z,x in orbit]),
            mesh.row([vertex(1.91+(y-1.91)*.83,z*.83,x-.49) for y,z,x in orbit]),
            mesh.row([vertex(1.91+(y-1.91)*.62,z*.63,x-1.56) for y,z,x in orbit])]
        mesh.cap(rings[0],BONE)
        for k in range(1,len(rings)):
            mesh.band(rings[k-1],rings[k],BONE if k<4 else SHADE,0,1)
        mesh.cap(rings[-1],SHADE)
        lathe(vertex(2.5,2.3,.96), t*side+Z*.78,
              [(0,1.08),(1.45,.87),(2.8,.26),(3.1,.07)],BONE,9)
        lathe(vertex(1.12,-4.41,3.01),-Z,[(0,.46),(.76,.39),(1.33,.08)],BONE,7)
    jaw=[(-5,1.31,1.06,2.84),(-4.4,1.54,1.29,2.81),(-3.35,1.31,1.38,2.66),
         (-2,1.73,1.42,2.31),(-1.38,2.29,1.42,1.92)]
    prev=None
    for z,w,d,x in jaw:
        ring=mesh.row([base+t*(w*cos(tau*j/14))+Z*z+E*(x+d*sin(tau*j/14)) for j in range(14)])
        if prev is None:
            mesh.cap(ring,BONE)
        else:
            mesh.band(prev,ring,BONE,0,1)
        prev=ring
    mesh.cap(prev,BONE)
    for side in (-1,1):
        lathe(base+E*3.93-Z*3.73+t*.46*side,E-Z*.18,[(-.35,.4),(.17,.31)],SHADE,8,flatten=1.57)


def shutter(pivot, rise, opening, width):
    # Three cedar boards suspended from a hinge and propped open at the foot.
    down=(S*opening-Z*rise).normalized()
    reach=rise/2
    unit=width/12
    normal=E.cross(down)
    def board(c,w,h,depth,mat):
        rings=[]
        for d,trim in ((-depth,.18),(-depth+.18,0),(depth-.18,0),(depth,.18)):
            rings.append(mesh.row([c+normal*d+E*(i*(w-trim))+down*(j*(h-trim))
                                   for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]))
        for i in range(3):
            mesh.band(rings[i],rings[i+1],mat,i/3,(i+1)/3,smooth=False)
        for r in (rings[0],rings[-1]):
            mesh.face(r,mat,[(0,0),(.33,0),(.33,.64),(0,.64)],False)
    board(pivot+down*reach+normal*1.65,5.95*unit,reach+.18,.32,SHADE)
    for i in (-1,0,1):
        board(pivot+E*i*4.04*unit+down*reach,1.98*unit,reach,.64,OAK)
    for h in (1,rise-1.4):
        board(pivot+down*h-normal*.9,6.14*unit,.65,.41,DARK)
        for i in (-4,4):
            p=pivot+down*h+E*i-normal*1.3
            pole(p,p-normal*.31,.33,BRASS,n=8)
    for i in (-4.65,4.65):
        p=pivot+E*i
        pole(p+down*(rise-1),p-Z*(rise-3)-S*6,.42,DARK)
        pole(p-E*.71,p+E*.71,.96,BRASS)


def recessed_window(normal, left, right, bottom, top):
    # Recessed back and a sill just below the span measured in the room.
    u=Z.cross(normal)
    wall=37+EXTRA*abs(normal.y)
    def slab(depth, back, low, high, mat):
        rings=[]
        for d in (back,depth):
            rings.append(mesh.row([normal*(wall+d)+u*x+Z*z for x,z in
                       ((left,low),(right,low),(right,high),(left,high))]))
        mesh.band(*rings,mat,0,1)
        for row in rings:
            mesh.face(row,mat,[(0,0),(0,1),(1,1),(1,0)],False)
    slab(-7.3,-8.4,bottom-.5,top+.5,SHADE)
    # 0.06 above the log head below it: the two tops were coplanar and flickered while the camera moved (user 2026-12-21)
    slab(.13,-7.5,bottom-.72,bottom+.06,DARK)
    pole(normal*(wall+.13)+u*left+Z*(bottom-.5),
         normal*(wall+.13)+u*right+Z*(bottom-.5),.49,OAK,CUT)


def tower_cloth():
    # A folded cloth crossing the sill, with a woven blue field and narrow selvedge.
    # The upper edge is tucked into the room. Keep both faces and the folded rim.
    count=10 if far else 22
    drops=[0,.16,.36,.55,.72,.90,.96,1] if far else [i/16 for i in range(16)]+[.962,.985,1]
    rows=[(-4,1.3),(-1,1.32),(.25,1.13),(.98,.6)]+[(None,v) for v in drops]
    grids=[]
    for back in (False,True):
        grid=[]
        for depth,v in rows:
            pts=[]
            for j in range(count+1):
                u=2*j/count-1
                belly=1-u*u
                fold=sin(u*3.1*pi+.28)*.36+cos(u*5*pi)*.17
                if depth is not None:
                    h=89.5+v+.18*fold
                    d=depth
                    width=7.8
                else:
                    width=7.83+.76*sin(v*pi*.64)
                    h=89.5-v*16.7-4.5*belly*(1-(1-v)**3)+.3*fold
                    d=1.15+.61*v+fold*v
                    d+=(.5+.55*belly)*sin(pi*v)*(1.27-cos(5.3*pi*v+.26*u))
                pts.append(V((37+d,-6+u*width,h)))
            grid.append(pts)
        if back:
            for i,strip in enumerate(grid):
                for pt in strip:
                    if i<4:
                        pt.z-=.21
                    else:
                        pt.x-=.21
        grids.append([mesh.row(pts) for pts in grid])
    for grid in grids:
        for i,(a,b) in enumerate(zip(grid,grid[1:])):
            v0=i/(len(grid)-1)
            v1=(i+1)/(len(grid)-1)
            for j in range(count):
                u0,u1=j/count,(j+1)/count
                mat=BLUE
                if i==len(grid)-3 or j in (0,count-1) or (not far and i==8):
                    mat=BORDER
                mesh.face((a[j],a[j+1],b[j+1],b[j]),mat,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    front,back=grids
    for j in (0,count):
        for i in range(len(rows)-1):
            mesh.face((front[i][j],front[i+1][j],back[i+1][j],back[i][j]),BORDER)
    for i in (0,-1):
        for j in range(count):
            mesh.face((front[i][j],front[i][j+1],back[i][j+1],back[i][j]),BORDER)


def tower_sign(entry):
    # The inn sign hangs from one nail above the doorway.
    centre=V((38.1,entry,52.25))
    tangent=Z.cross(E)
    last=None
    for x,w,h,mat in [(0,7.36,8.05,IRON),(.31,7.92,8.25,IRON),
                      (1.3,7.92,8.25,IRON),(1.54,7.52,7.93,PEWTER),
                      (1.54,6.65,7,PEWTER),(1.26,6.47,6.82,IRON)]:
        corners=[(-w+.87,-h),(w-.87,-h),(w,-h+.87),(w,h-.87),
                 (w-.87,h),(-w+.87,h),(-w,h-.87),(-w,-h+.87)]
        ring=mesh.row([centre+E*x+tangent*y+Z*z for y,z in corners])
        if last is None:
            mesh.cap(ring,IRON)
        else:
            mesh.band(last,ring,mat,0,1,smooth=False)
        last=ring
    mesh.cap(last,IRON)
    nail=centre+Z*13.4
    pole(nail-E*2.7,nail+E*1.72,.72,BRASS,n=8)
    for side in (-1,1):
        lug=centre+tangent*side*6.28
        pole(lug+Z*7.75,nail+E*.81,.27,DARK,n=7)
        for h in (-7.35,7.35):
            screw=lug+Z*h
            pole(screw+E*1.33,screw+E*1.88,.43,BRASS,n=8)
    # Stoneware tankard in low relief. Keep the handle open at both distances.
    left=-tangent  # left as seen from outside the east entrance
    cup=centre+E*1.56-left*1.30
    steps=10 if far else 16
    def pottery(profile,mat):
        last=None
        for z,r in profile:
            ring=mesh.row([cup+Z*z+tangent*(r*cos(tau*i/steps))+
                           E*(.38*r*sin(tau*i/steps)) for i in range(steps)])
            if last is None:
                mesh.cap(ring,mat)
            else:
                mesh.band(last,ring,mat,0,1)
            last=ring
        mesh.cap(last,mat)
    pottery([(-4.83,3.54),(-4.52,3.87),(-3.85,3.87),(-3.43,3.57),
             (3.53,3.34),(3.86,3.65),(4.36,3.65),(4.65,3.32)],BONE)
    for z,r in [(-3.3,3.73),(3.09,3.53)]:
        pottery([(z-.42,r-.14),(z-.33,r),(z+.33,r),(z+.42,r-.14)],BRASS)
    # The handle sits proud of the enamel, with enough space for its silhouette.
    prev=None
    n,m=(8,5) if far else (14,8)
    for i in range(n+1):
        angle=pi*i/n
        hoop_c=cup+left*(3.04+3.46*sin(angle))+Z*(2.61*cos(angle)+.12)
        radial=left*sin(angle)+Z*cos(angle)
        ring=mesh.row([hoop_c+.77*(E*cos(tau*j/m)+radial*sin(tau*j/m)) for j in range(m)])
        if prev is None:
            mesh.cap(ring,BONE)
        else:
            mesh.band(prev,ring,BONE,0,1)
        prev=ring
    mesh.cap(prev,BONE)


def walls():
    opening=None
    if TOWER:
        door,entry=E,-6
        win,wpos,wz=S,-7.5,59
        posts_by_wall=[(E,[entry+11.5,entry-11.5]),(S,[-29.5,18.5]),(-E,[-20,20]),(-S,[-27,20])]
        opening=(E,-14,2,89.5,100)
    elif VARIANT=='F':
        door,entry=E,2
        win,wpos,wz=None,0,0
        posts_by_wall=[(E,[13.5,-9.5,-25.5]),(S,[-29.5,-13.5,9.5,25.5]),
                       (-E,[-27,-20,20,27]),(-S,[])]
        opening=(S,-12,5,25,34.5)
    elif VARIANT=='D':
        door,entry=E,10
        win,wpos,wz=None,0,0
        posts_by_wall=[(E,[21.5,-1.5,-17.5]),(S,[-29.5,-22.5,18.5,25.5]),
                       (-E,[-20,20]),(-S,[])]
    elif VARIANT=='E':
        # The northern post is nine units farther from the door than on C.
        door,entry=E,-6
        win,wpos,wz=None,0,0
        posts_by_wall=[(E,[14.5,-17.5]),(S,[]),(-E,[-20,20]),(-S,[-27,-20,20,27])]
    elif SHORT:
        # The north and south walls meet the adjoining houses. No outside posts there.
        door,entry=E,-6
        win,wpos,wz=None,0,0
        posts_by_wall=[(E,[5.5,-17.5]),(S,[]),(-E,[-20,20]),(-S,[])]
    elif LONG:
        door,entry=S,14
        win,wpos,wz=E,-10,28
        posts_by_wall=[(S,[2.5,25.5]),(E,[-44,-37,37,44]),
                       (-S,[-28,-21,21,28]),(-E,[-44,-37])]
    else:
        door,entry=E,2
        win,wpos,wz=S,-6,26.5
        posts_by_wall=[(E,[-25.5,-9.5,13.5,22.5,29.5]),(S,[-29.5,-22.5,18.5,25.5]),
                       (-E,[-28,-21,21,28]),(-S,[-27,-20,20,27])]
    window_heights=(59,91) if TOWER else (wz,)
    for normal,posts in posts_by_wall:
        u=Z.cross(normal)
        for k in range(7+RAISE//8):
            z=-1.5+8*k
            mat=PINE if k in (0,1,3,6,8,11,13,14) else MOSS
            if normal==door and k<=5:
                if LONG and k in (3,4,5):
                    timber(normal,(None,-27),z,mat)
                    timber(normal,(-15,entry-8),z,mat)
                else:
                    timber(normal,(None,entry-8),z,mat)
                if k==5:
                    timber(normal,(entry-8,entry+8),z,mat,sill=35)
                timber(normal,(entry+8,None),z,mat)
            elif opening and normal==opening[0] and z+4>opening[3] and z-4<opening[4]:
                _,left,right,bottom,top=opening
                timber(normal,(None,left),z,mat)
                timber(normal,(right,None),z,mat)
                if z-4<bottom:
                    timber(normal,(left,right),z,mat,head=bottom)
                if z+4>top:
                    timber(normal,(left,right),z,mat,sill=top)
            elif VARIANT=='D' and normal==S and k in (3,4,5):
                timber(S,(None,-11),z,mat)
                timber(S,(0,None),z,mat)
            elif normal==win and any(abs(z-h)<12 for h in window_heights):
                gap=(wpos,min(window_heights,key=lambda h: abs(z-h)),8)
                timber(win,(None,wpos),z,mat,gap)
                timber(win,(wpos,None),z,mat,gap)
            else:
                timber(normal,(None,None),z,mat)
        for i,x in enumerate(posts):
            p=normal*(38.1+EXTRA*abs(normal.y))+u*x
            if TOWER and normal==S:
                p-=normal*.81  # clear C on the shared side
            jamb=normal==door and (abs(x-entry)==11.5 or VARIANT=='E')
            r=2.63 if jamb else 2.15
            pole(p,p+Z*(47.7+RAISE),r,OAK if (jamb or i%2==0) else DARK,CUT)
            if jamb or (i%2==0 and not far):
                tie(p+Z*(43.2+RAISE),Z,r*.98)
                tie(p+Z*5.2,Z,r)
            if not far:
                for h in (13.5,30.5):
                    a=p+Z*h+normal*(r-.19)
                    pole(a,a+normal*.36,.46,BRASS,n=8)
    if opening:
        recessed_window(*opening)
    if TOWER:
        tower_sign(entry)
        tower_cloth()
    for h in window_heights if win is not None else ():
        # A round opening behind a raised cedar rim.
        centre=win*(37+EXTRA*abs(win.y)-(.32 if TOWER else 0))+Z.cross(win)*wpos+Z*h
        lathe(centre,win,[(-6.5,8.35),(-2.1,8.35)],SHADE,24)
        hoop(centre-win*1.07,win,7.44,2.11,DARK,28,8)
        hoop(centre+win*.98,win,7.46,1.95,OAK,28,10)
        hoop(centre+win*2.65,win,6.67,.47,CUT,28,5)
        if not far:
            for i in range(4):
                p=centre+win*2.82+(Z.cross(win)*cos(i*pi/2)+Z*sin(i*pi/2))*7.92
                pole(p-win*.22,p+win*.23,.47,BRASS,n=8)
    # Recessed transition to the separate interior room.
    u=Z.cross(door)
    origin=door*(EXTRA*abs(door.y))+u*entry
    def point(x,y,z):
        return origin+door*x+u*y+Z*z

    for side in (-1,1):
        p=point(30,side*9.36,0)
        pole(p,p+Z*35,1.36,DARK)
    right=20.5 if VARIANT=='E' else 11.5
    for post in (-11.5,right):
        tie(point(38,post,38),u,3)
    pole(point(38,-14,38),point(38,right+2.5,38),3,OAK,CUT)

    def panel(x0,x1,y0,y1,z0,z1,mat):
        pts=[point(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        a,b=mesh.row(pts[:4]),mesh.row(pts[4:])
        mesh.band(a,b,mat,0,1,2)
        mesh.cap(a,mat)
        mesh.cap(b,mat)
    panel(19,20,-13,13,0,45,SHADE)
    panel(19,34,-12,-8,0,38,DARK)
    panel(19,34,8,12,0,38,DARK)
    panel(19,35,-12,12,35,38,DARK)
    panel(19,40,-9,9,0,.36,DARK)
    pole(point(40,-9,.32),point(40,9,.32),.32,OAK)
    if LONG:
        panel(28,29,-43,-27,18,44,SHADE)
        timber(S,(-27,-15),22.5,PINE,head=24)
        timber(S,(-27,-15),38.5,PINE,sill=38)
        shutter(V((-21,-54.4,38.2)),14,3,12)
    elif VARIANT=='D':
        # The south-facing awning projects six units from the hinge.
        timber(S,(-11,0),22.5,PINE,head=22)
        timber(S,(-11,0),38.5,PINE,sill=38)
        lathe(V((-5.5,-21,30)),S,[(0,10.3),(1.2,10.3)],SHADE,12)
        shutter(V((-5.5,-30.3,38.2)),16,6,11)
    elif VARIANT=='A':
        panel(35,39,-4,4,37,46,DARK)
        skull()


def long_ridge():
    # Three individual pairs of crossed spars set straight into the thatch.
    for y in (-16,0,16):
        for side in (-1,1):
            c=S*(y+side*1.41)+Z*77.1
            along=(E*side*.92+Z).normalized()
            a,b=c-along*12.7,c+along*6.35
            pole(a,b,1.58,OAK,CUT)
            tie(c+along*2.35,b-a,1.53)


def vent(x,y,h):
    c=V((x,y,h))
    for i in (-4.35,4.35):
        for j in (-4.35,4.35):
            p=c+E*i+S*j
            pole(p-Z*5,p+Z*3.48,.78,DARK)
    # A softly bevelled square reed cap around a dark smoke opening.
    def course(profile,mat):
        prev=None
        for r,z in profile:
            ring=mesh.row([c+Z*z+normal*r+Z.cross(normal)*q
                           for normal in (E,-S,-E,S) for q in (-.81*r,.81*r)])
            if prev is None:
                mesh.cap(ring,mat)
            else:
                mesh.band(prev,ring,mat,(last+1)/7,(z+1)/7,2)
            prev,last=ring,z
        mesh.cap(prev,mat)
    course([(3.7,-4),(3.7,3.8)],SHADE)
    course([(5.55,2.5),(6,2.84),(6,3.35),(5.4,3.6)],OAK)
    course([(5.92,3.3),(6.48,3.72),(6.38,4.64),(5.51,5.63),(2,6.21)],WHEAT)


def roof():
    # Overlapping hipped courses. Each skirt curls under at the eave.
    # A rounded square, sampled from all four sides with matching corners.
    span=34 if SHORT else 42
    def height(r):
        return 77-27*(min(span,r)/span)**1.25

    counts=[52,40,30,20] if not far else [14,12,10,8]
    limits=[34,27,19,11,1.2] if SHORT else [42,33,23,13,1.2]
    for layer,n in enumerate(counts):
        outside,inside=limits[layer:layer+2]
        fall=height(outside)
        roll=4.4 if layer==0 else 1.65
        lip=fall-roll
        rows=[(outside-4,lip+.46),(outside-1.55,lip),(outside,lip+1.23),
              (outside+.14,fall+.17),(outside-1,fall+1.52),
              (outside-3.1,height(outside-3.1)+.52),
              (inside-1.1,height(inside)-.51)]
        if far:
            rows=rows[1:3]+rows[4:5]+rows[-1:]
        prev=None
        phase=layer*.93
        for k,(r,h) in enumerate(rows):
            pts=[]
            for side in range(4):
                normal=(E,-S,-E,S)[side]
                t=Z.cross(normal)
                for j in range(n):
                    q=j/n
                    a=tau*(q+side)
                    scallop=cos((n//3)*a+phase)+.47*cos((n//4+.5)*a+phase)
                    ripple=sin(a*1.75)+.61*sin(a*3.25+phase)+.27*sin(a*5)
                    strength=min(1,r/10)*(.24 if k==len(rows)-1 else 1)
                    d=r+strength*(.37*scallop+.26*ripple)
                    b=q*2-1
                    # Curve the corner instead of leaving a sharp diagonal seam.
                    bevel=.085*abs(b)**8
                    v=normal*(1-bevel)+t*(b*(1-bevel))
                    pt=v*d+Z*(h+strength*(.36*scallop+.4*ripple))
                    if SHORT:
                        pt.x+=8*(normal.x+t.x*b)
                        # Shared 64-unit bay, including the straw lip.
                        if VARIANT in ('C','D'):
                            pt.y=min(31.98,pt.y)
                        if VARIANT in ('C','E','G'):
                            pt.y=max(-31.98,pt.y)
                    else:
                        pt.y+=EXTRA*(normal.y+t.y*b)
                        if VARIANT=='F':
                            pt.y=min(39.98,pt.y)   # shared edge with E at world y 320
                    pts.append(pt)
            row=mesh.row(pts)
            if prev is None:
                mesh.cap(row,RUSK)
            else:
                shade=RUSK if k==1 and not far else (REED if layer%2==0 else WHEAT)
                mesh.band(prev,row,shade,vy,(h-lip)/23,4*max(1,round(outside/17)),.21*layer)
            prev=row
            vy=(h-lip)/23
        mesh.cap(prev,REED)
    if LONG:
        long_ridge()
        for x,y in ((22,-15),(24,18)):
            vent(x,y,height(x))
        return
    if SHORT:
        if VARIANT=='C':
            vent(-2.5,-18,height(18))
        for x in (-4.5,11.5):
            ridge_poles(E*x, .85)
    else:
        if VARIANT=='F':
            vent(24,1,height(24))
        ridge_poles(V((0,0,0)),1)


def ridge_poles(offset,scale):
    # Each pole extends into the thatch itself. Only bind the exposed wood.
    for u in (E,S):
        for side in (-1,1):
            d=u*side*6.6*scale
            c=offset+Z*(76.1 if SHORT else 77.3)+Z.cross(u)*side*1.51
            a,b=c-d-Z*5.6,c+d+Z*5.6
            pole(a,b,1.56,OAK,CUT)
            tie(c+(b-c)*.47,b-a,1.51)


def build(is_far):
    global materials, mesh, far, random
    far=is_far
    random=Random(592)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials=palette()
    mesh=Surface()
    walls()
    start=len(mesh.v)
    roof()
    if TOWER:
        for i in range(start,len(mesh.v)):
            mesh.v[i].z+=RAISE
    ob=mesh.finish(LABEL)
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    level='far' if far else 'near'
    out=ASSETS/'game'/level/NAME
    out.mkdir(parents=True,exist_ok=True)
    path=out/(LABEL+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
                              export_apply=True,export_yup=True,export_image_format='JPEG',export_jpeg_quality=86)
    print(level, 'triangles',len(ob.data.loop_triangles),'bytes',path.stat().st_size,flush=True)
    if not far:
        master=ASSETS/NAME
        master.mkdir(exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(master/(LABEL+'.blend')),compress=True)
    return ob


if __name__=='__main__':
    build(False)

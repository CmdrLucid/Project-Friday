"""Friday, separate base study 02 for the Massan diorama. Blender 5.2.
Run from factory settings. Built in fifths of a game unit, facing -Y.
Use -- --preview to render the actual GLB. No dependency on the animated study.
"""
from pathlib import Path
import os
import sys
from math import sin, cos, pi, tau, sqrt, exp
import bpy
import bmesh
from mathutils import Vector as V, Euler

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import massan_animals as mesh

base = Path(os.getenv('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))
out = base/'friday/model02'
game = base/'game/near/friday/model02'
file = game/'Friday.glb'
X,Y,Z = V((1,0,0)),V((0,1,0)),V((0,0,1))
skin, rose, ear = 'ffcb96','ed9669','c3674e'
black, hair, plum, sheen = '22142c','302040','432b5c','694a88'
cloth, ink, jade, green, mint = '35243f','251b34','195047','34836b','58a579'
ivory, gold = 'fff4d2','e9ac51'
sides = (-1,1)


def start():
    mesh.coords,mesh.faces,mesh.weights,mesh.colors = [],[],[],[]


def part(name):
    data=bpy.data.meshes.new(name)
    data.from_pydata(mesh.coords,[],mesh.faces)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    mesh.paint(data)
    # Subdue the grain in the paint for small surfaces like her face.
    import numpy as np
    tex=next(n.image for n in data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    pixels=np.empty(tex.size[0]*tex.size[1]*4,dtype='f')
    tex.pixels.foreach_get(pixels)
    rows=pixels.reshape(tex.size[1],-1,64,4)
    rows[:]=.24*rows+.76*rows.mean(axis=2,keepdims=True)
    tex.pixels.foreach_set(pixels)
    tex.pack()
    for p in data.polygons:
        p.use_smooth=True
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    for v in data.vertices:
        v.co*=.2
    for group in dict.fromkeys(mesh.weights):
        obj.vertex_groups.new(name=group).add([i for i,w in enumerate(mesh.weights) if w==group],1,'REPLACE')
    obj.select_set(True)
    print(name,len(data.loop_triangles),'triangles',flush=True)
    start()


def vertex(p,c,gain=1):
    return mesh.vertex(V(p),group,mesh.rgb(c),gain)


def egg(c,loc,size,angles=(0,0,0),n=12,r=8):
    mesh.egg(group,c,loc,size,angles,n,r)


def spline(points,k):
    pts=[V(p) for p in points]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for t in range(k):
            u=t/k
            yield .5*(2*b+u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a))))
    yield pts[-1]


def line(c,points,axis=Y,n=8,k=2):
    # Generalised elliptical section. A pointed end is a single vertex.
    rows=list(spline([(*p,p[3]) if len(p)==4 else p for p in points],k))
    mesh.stroke(group,c,rows,n,axis)


def body(c,levels,n=24,adjust=None):
    rows=[]
    for i,(z,x,y,w,h) in enumerate(levels):
        row=[]
        for j in range(n if w else 1):
            t=tau*j/n
            p=V((x+w*sin(t),y-h*cos(t),z))
            gain=.97+.03*cos(t)
            if adjust:
                p,gain=adjust(i,t,p,gain)
            row.append(vertex(p,c,gain))
        rows.append(row)
    mesh.surface(rows)


def patch(c,grid,gain=lambda u,v:1):
    # Caps, eyelids and cloth use continuous patches lying on the parent surface.
    rings=[]
    for i,row in enumerate(grid):
        rings.append([vertex(p,c,gain(i/(len(grid)-1),j/(len(row)-1))) for j,p in enumerate(row)])
    for a,b in zip(rings,rings[1:]):
        for i in range(len(a)-1):
            mesh.faces.append((a[i],a[i+1],b[i+1],b[i]))


def head():
    global group
    group='Head'
    # Tapered jaw, rounded cheeks, a bridge and a short raised nose.
    skull=[(44.8,-1.30,0,0),(45,-1.2,.89,1.15),(45.48,-.77,1.96,2.17),
           (46.2,-.33,3.01,3.18),(47.05,-.08,3.72,3.76),(47.6,0,3.94,3.89),
           (48,0,4.02,3.89),(48.36,0,4.07,3.9),(48.78,0,4.1,3.91),
           (49.3,0,4.13,3.93),(50.05,0,4.15,3.99),(51.3,.09,4,4),
           (52.5,.1,3.69,3.76),(53.6,.18,2.83,2.84),(54.4,.25,1.4,1.49),(54.6,.29,0,0)]
    def shape(x,z):
        return (.65*exp(-(x/.5)**2-((z-48.02)/.39)**2)+
                .23*exp(-(x/.39)**2-((z-48.55)/.87)**2)+
                .16*exp(-((abs(x)-2.34)/1.07)**2-((z-47.65)/.81)**2)-
                .10*exp(-((abs(x)-1.65)/.83)**2-((z-49.2)/.71)**2))
    def face(x,z,d=0):
        for a,b in zip(skull,skull[1:]):
            if a[0]<=z<=b[0]:
                _,y,w,h=V(a).lerp(V(b),(z-a[0])/(b[0]-a[0]))
                return V((x,y-h*sqrt(max(.01,1-(x/w)**2))-shape(x,z)-d,z))
        raise ValueError(z)
    def adjust(i,t,p,gain):
        p.y-=shape(p.x,p.z)*max(0,cos(t))
        return p,gain
    body(skin,[(z,0,y,w,h) for z,y,w,h in skull],48,adjust)
    def mark(c,pts,n=7):
        line(c,[(*face(x,z,d),r) for x,z,d,r in pts],Y,n)
    for s in sides:
        # Long ears with turned helix and recessed warm inner plane.
        line(skin,[(s*3.1,.12,48.08,0),(s*4.05,.18,48.54,.51,.96),
             (s*5.42,.51,49.05,.47,1.13),(s*7.42,.83,50.16,.33,.74),
             (s*9.68,1.41,51.61,0)],Y,12,3)
        line(ear,[(s*4.27,-.23,48.65,0),(s*5.29,.047,49.15,.095,.64),
             (s*6.86,.34,50.02,.08,.42),(s*8.92,1.03,51.11,0)],Y,10)
        line(rose,[(s*4.58,-.34,48.11,0),(s*5.33,-.04,48.77,.101),
                   (s*6.71,.26,49.74,.083),(s*7.72,.63,50.4,0)])
        # Almond eyes follow the cheek. The irises are clipped by the lids.
        def eye(u,v,d=0):
            x=.55+2.42*u
            arch=max(.001,sin(pi*u))**.81
            mid=48.54+.71*u+.04*s
            low=mid-.78*arch
            high=mid+(.78+.09*s)*arch
            return face(s*x,low+(high-low)*v,.082+.23*arch*sin(pi*v)+d)
        patch('fff6df',[[eye(i/20,j/8) for j in range(9)] for i in range(21)])
        for c,r,h,depth in [('48232b',.282,.62,.029),('bd622a',.244,.54,.049),
                            ('f6b439',.205,.39,.066),('251727',.154,.371,.081)]:
            grid=[]
            for j in range(15):
                f=.999*sin((j/14-.5)*pi)
                u=.493+f*r-.032*s
                v=.57 if c!='f6b439' else .415
                span=h*sqrt(1-f*f)
                lo,hi=max(.018,v-span),min(.99,v+span)
                grid.append([eye(u,lo+(hi-lo)*i/8,depth) for i in range(9)])
            patch(c,grid)
        egg('fffbea',eye(.42-.08*s,.79,.126),(.135,.076,.146),n=8,r=6)
        egg(ivory,eye(.59,.3,.103),(.058,.046,.066),n=7,r=5)
        lash=[(*eye(u,1,.05),r) for u,r in [(0,.026),(.16,.095),(.42,.14),(.76,.165),(.98,.134)]]
        line('24152b',lash+[(3.24*s,-2.61,49.52,.092),(3.61*s,-2.23,49.97,0)])
        line(black,[(*eye(u,0,.03),r) for u,r in [(.04,0),(.33,.04),(.78,.059),(1,.11)]]+
             [(s*3.28,-2.58,49.2,0)])
        mark(black,[(s*.51,49.92,.109,0),(s*.9,50.025,.11,.15),
             (s*1.98,50.61+.28*s,.09,.158),(s*2.6,50.73+.26*s,.085,.087),(s*3.14,50.65+.22*s,.06,0)])
        mark('ce7958',[(s*.11,47.78,.09,0),(s*.23,47.79,.075,.047),(s*.36,47.87,.058,0)])
    # Crooked smile with one small canine.
    def mouth(u,v,d=0):
        t=max(.006,sin(pi*u))**.82
        return face(-1.16+2.62*u,46.94+.41*u-.49*t+.44*t*v,.075+d)
    patch('622236',[[mouth(i/18,j/5) for j in range(6)] for i in range(19)])
    patch('de7063',[[mouth(i/20,j/13,.035) for j in range(4)] for i in range(6,15)])
    line('5d2333',[(*mouth(i/10,1,.032),.019+.061*sin(pi*i/10)) for i in range(11)],Y,7,1)
    line(ivory,[(*mouth(.77,1,.09),0),(*mouth(.77,.90,.09),.136),(*mouth(.74,.04,.087),0)],Y,8)
    mark('a54136',[(1.36,47.19,.07,0),(1.45,47.35,.067,.042),(1.53,47.57,.056,0)])
    # Crown and layered, wind-swept locks.
    egg(hair,(0,1.6,50.2),(4.79,4.22,4.88),n=24,r=15)
    egg(hair,(0,.16,52.1),(4.41,4.18,2.87),n=22,r=12)
    def lock(c,pts,accent=False):
        line(c,pts,Y,10,3)
        if accent:
            line(sheen,[(x,y-r+.008,z,0 if i in (0,len(pts)-1) else .043)
                  for i,(x,y,z,r,w) in enumerate(pts)],Y,5)
    for s in sides:
        for i in range(5):
            a=.11+i*.32
            x,y=s*4.33*sin(a),1.01+4.09*cos(a)
            low=41.68+.72*((i+1)%3)+.29*s
            h=(.13*i+.34)*s
            lock(hair if i%2 else '38234e',[(.1*x,2.64,54.46,0,0),
                 (.68*x,.82*y+.37,52.66,1.13,1.48),
                 (x,y,49.05,1.41,1.86),(x+h,y+.94,low+3.7,1.19,1.52),
                 (x+2.22*h,y+1.78,low+1.45,.76,.93),
                 (x+3.91*h,y+2.36,low,0,0)])
        lock('372350',[(s*1.3,-.48,54.24,0,0),(s*3.56,-1.22,52.18,1.31,1.43),
             (s*4.1,-1.55,49.6,1.12,1.04),(s*3.88,-1.56,46.91,1,.93),
             (s*4.86,-1.31,45,.69,.66),(s*6.63,-1.77,44.66,0,0)],True)
        lock(hair,[(s*3,-1.42,52,0,0),(s*3.69,-2.12,49,.78,.62),
                   (s*3.45,-2.04,46.2,.69,.68),(s*3.63,-1.65,43.89,0,0)])
    for i in range(-2,3):
        x=i*1.31
        line('38244e' if i%2 else '402957',[(x*.37,2.04,54.97,0,0),
            (x*.91,4.87-.13*x*x,52.88,1.21,.86),
            (x+.26,5.57-.14*x*x,49.54,1.21,1),
            (x+.69,6.69-.12*x*x,46.94+.41*i,.74,.72),
            (x-.72,7.63-.15*x*x,43.72+.22*i,0,0)],X,9,3)
    lock(plum,[(-2.87,-.47,53,0,0),(-1.18,-2.18,54.13,1.35,1.02),
        (1.55,-2.5,53.66,1.42,1.57),(4.12,-2.06,53.27,.99,1.15),(5.5,-1.44,53.53,.39,.56),(6.37,-.81,54.66,0,0)],True)
    lock(hair,[(-2.76,-1.38,53.61,0,0),(-.98,-3.39,53.23,1.23,1.42),
         (1.09,-3.89,52.58,1.01,1.28),(2.81,-3.35,52.07,.6,.81),(4,-2.43,50.28,0,0)],True)
    lock('432965',[(-2.57,-1.66,53.67,0,0),(-1.74,-3.77,53.19,.92,1.01),
        (-.32,-4.04,51.96,.97,1.12),(.39,-4.29,50.83,.56,.67),(.39,-4.42,49.33,0,0)])
    lock(hair,[(-1.66,-2.3,53.48,0,0),(-3.19,-3.04,52.41,.94,1.03),
        (-3.81,-2.92,51.18,.66,.76),(-5.41,-2.52,50.22,0,0)])
    for s in sides:
        line(ivory,[(s*2.65,-2.61,51.62,0),(s*2.94,-3.26,52.05,.72),
            (s*3.33,-3.57,53.56,.54),(s*3.72,-3.4,55.37,.32),(s*4.35,-2.64,57.57,0)],Y,12,3)

def torso():
    global group
    group='Chest'
    body(skin,[(32,0,0,0,0),(35,0,0,3.55,2.24),(38,0,-.08,4.06,2.41),
         (39.51,0,0,4.58,2.29),(40.65,0,0,5.23,1.98),(41.53,0,.06,4.48,1.68),
         (42.12,0,.21,2.53,1.42),(42.76,0,.24,1.53,1.28),(43.61,0,.22,1.36,1.28),
         (45,0,.18,1.51,1.5),(46,0,.15,1.81,1.6),(47,0,0,0,0)])
    def neckline(i,t,p,light):
        if i>=6:
            p.z+=max(0,cos(t))*(1.68-2.85*abs(abs(sin(t))-.45))*(1 if i>=7 else .37)
        return p,light
    body(ink,[(29,0,0,0,0),(30,0,0,3.26,2.13),(33.5,0,0,3.26,2.32),
         (35.2,0,-.11,3.74,2.66),(36.55,0,-.19,4.08,2.91),(37.55,0,-.29,4.31,3.04),
         (38.37,0,-.28,4.65,3.13),(38.99,0,-.19,4.83,2.87),
         (39.16,0,-.18,4.86,2.78),(39.1,0,-.14,4.23,2.27),(38,0,0,0,0)],36,neckline)
    def folds(i,t,p,light):
        p.z+=.45*sin(t+.7*i)+.16*sin(t*2+.69*i)
        return p,light
    body(jade,[(29,0,0,0,0),(29.15,0,0,3.87,2.72),(29.47,0,0,3.97,2.74),
         (30.82,0,0,3.69,2.57),(32.4,0,0,3.58,2.51),(33.35,0,0,3.77,2.59),
         (33.54,0,0,3.66,2.54),(33.3,0,0,0,0)],28,folds)
    for i in range(3):
        z=29.52+i*1.35
        w=3.96-i*.14
        h=2.78-i*.075
        def ridge(j,t,p,light):
            p.z+=.51*sin(t+1.6*i)+.16*sin(t*2+.57*i)
            return p,light
        body(green,[(z,0,0,0,0),(z-.34,0,0,w-.21,h-.17),(z,0,0,w+.14,h+.11),
              (z+.32,0,0,w+.07,h+.08),(z+.74,0,0,w-.23,h-.19),(z+.59,0,0,0,0)],24,ridge)
    for s in sides:
        group='Arm'+str(s)
        elbow=V((s*8.15,.42,34.19))
        wrist=V((s*11.68,-2.61,30.11))
        line(skin,[(s*2.85,.05,40.23,0),(s*4.14,.08,40.1,1.59),(s*5.16,.1,39.58,1.56),
            (s*6.38,.19,37.81,1.34),(s*7.58,.33,35.18,1.02),(*elbow,1.04),
            (s*9.39,-.44,33,1.0),(s*10.88,-1.92,31,.81),(*wrist,.67),
            (s*12.23,-2.97,29.52,0)],Y,12)
        group='Hand'+str(s)
        A=V((s*.93,-.33,-.37)).normalized()
        B=V((s*.32,.94,-.065)).normalized()
        N=A.cross(B)*s
        def hand(a,b,h=0):
            return wrist+A*a+B*b+N*h
        line(skin,[(*hand(-.61,0),0),(*wrist,.69,.63),(*hand(.73,0),.94,.55),
            (*hand(1.46,0),.96,.47),(*hand(2,0),0)],B,10)
        for i,l in enumerate([1.62,1.87,1.66,1.29]):
            x=.48*(i-1.5)
            line(skin,[(*hand(.91,x*.71),0),(*hand(1.54,x),.242),
                 (*hand(1.44+l*.64,x*1.35,-.04),.19),
                 (*hand(1.44+l*.93,x*1.59,-.34),.141),(*hand(1.47+l,x*1.6,-.52),0)],B,7)
        line(skin,[(*hand(.1,-.31),0),(*hand(.63,-.69,-.21),.34),
             (*hand(1.01,-1.24,-.31),.28),(*hand(1.67,-1.63,-.41),.181),(*hand(1.81,-1.71,-.54),0)],Y,8)


def legs():
    global group
    group='Hips'
    # A flared, fluted hem with uneven triangular points and a turned inside.
    n=72
    lengths=[3.9,1.95,4.8,2.77,4.26,3.41,4.81,2.54,4.49,2.98,3.76,2.26]
    def skirt(i,t,p,gain):
        j=round(t*n/tau)
        u=j%6/6
        tooth=(1-abs(u*2-1))*lengths[j//6]
        curl=cos(t*12+.33)
        w=[0,0,.12,.33,.72,.92,1,1,.8,.42,0,0][i]
        p.z+=w*(.78*sin(t*3+.4)+.44*sin(t*2)-tooth)
        p.xy=V(p.xy)*(1+w*(.036*curl+.028*sin(3*t)+.024*tooth))
        p.x+=w*.27*tooth
        p.y+=w*.23*tooth
        return p,gain*(.95-.05*curl)
    body(cloth,[(30,0,0,0,0),(30.75,0,0,3.43,2.27),(29.1,0,0,3.96,2.83),
          (27.1,0,.12,4.93,3.48),(24.14,0,.38,5.99,4.11),(23.73,0,.38,6.19,4.23),
          (23.5,0,.38,6.34,4.46),(23.48,0,.38,6.14,4.23),(24.22,0,.31,5.73,3.92),
          (26.81,0,.1,4.68,3.39),(28.7,0,0,3.76,2.62),(29.68,0,0,0,0)],n,skirt)
    for s in sides:
        group='Thigh'+str(s)
        x=2.58*s
        line(skin,[(s*2,.17,28.5,0),(s*2.15,.1,26.35,2.1),(s*2.26,0,23.5,2.14),
            (x,-.36,19.5,1.78),(s*2.79,-.56,16.35,1.43),(s*2.87,-.57,15.2,1.42),
            (s*2.88,-.36,14.18,1.28),(s*2.84,-.14,12.67,1.35),(s*2.9,.05,11,0)],X,14)
        group='Shin'+str(s)
        def scrunch(i,t,p,gain):
            p.z+=.41*sin(t+i*.76+s*1.91)+.13*sin(2*t+i*.55)
            return p,gain
        levels=[(1.9,0),(2.14,1.58),(2.46,1.85),(3.1,1.68),(3.97,1.53),
            (4.39,1.75),(4.94,1.58),(6.1,1.39),(6.65,1.77),(7.13,1.75),(7.49,1.61),
            (8.34,1.98),(9.18,2.04),(9.79,1.83),(10.82,2.19),(11.77,2.08),
            (12.36,1.92),(12.97,2.38),(13.65,2.36),(13.72,2.09),(13,1.89),(12.45,1.25),(12.37,0)]
        body(green,[(z,s*(3.92-.084*z),.32-.49*cos(z*.47),r,r*1.04) for z,r in levels],16,scrunch)
        group='Foot'+str(s)
        a=s*3.71
        line(jade,[(a,.88,3.24,0),(a,.29,2.98,1.49,1.13),
           (a,-.62,2.33,1.61,1.21),(a+s*.16,-1.19,1.99,1.56,1.03),
           (a+s*.24,-1.59,1.67,1.41,.84),(a+s*.24,-1.8,1.63,0)],X,14)
        for j in range(5):
            u=(j-2)*.55
            p=V((a+s*(.16+u),-1.89+.065*j,1.26+.117*j))
            line(skin,[(*(p+Y*1.02+Z*.91),0),(*(p+Y*.29+Z*.38),.39-.03*j),(*p,.363-.025*j),
                (*(p-Y*.29-Z*.57),.269-.021*j),(*(p-Y*.42-Z*.77),0)],X,8)
            line(ivory,[(*(p-Y*.47-Z*.28),0),(*(p-Y*.49-Z*.45),.169-.012*j),
                (*(p-Y*.56-Z*(1.26-.056*j)),0)],X,7)

def wings():
    global group
    for s in sides:
        group='Wing'+str(s)
        def p(x,y,z):
            return V((s*x,y,z))
        wrist=p(14.2,4.35,53.42)
        root=p(2.24,1.44,40.5)
        # Ribs form the boundaries of each pair of curved sails.
        ribs=[
          [wrist,p(11.31,5.21,48.95),p(10.3,6.17,44.84),p(6.53,4.21,42.47),root],
          [wrist,p(13.13,4.61,50.31),p(12.32,5.18,46.19),p(11.78,5.41,41.71),p(11.81,5.77,38.67)],
          [wrist,p(16.0,4.62,51.58),p(18.86,5.08,49.17),p(21.83,6.33,46.63),p(23.07,7.23,43.53)],
          [wrist,p(18.96,4.46,55.66),p(25.15,5.63,57.13),p(31.67,7.91,57.74),p(36.8,11,57.51)]]
        for j,rib in enumerate(ribs):
            r=[.91,.54,.56,.82][j]
            widths=[.96,r,r*.79,r*.55,1.05 if j==0 else .015]
            line(hair,[(*pt,a) for pt,a in zip(rib,widths)],Y,10,3)
        curves=[list(spline(r,3)) for r in ribs]
        for j,(left,right) in enumerate(zip(curves,curves[1:])):
            # Concave trailing edge. Indigo back and an emerald inner surface.
            grid=[]
            for a in range(13):
                u=a/12
                row=[]
                for b in range(11):
                    v=b/10
                    pt=left[a].lerp(right[a],v)
                    pull=sin(v*pi)
                    pt=pt.lerp(wrist,[.19,.21,.255][j]*pull**.81*u**4)
                    pt.y+=pull*(.82+.24*j)*sin(u*pi*.93)
                    row.append(pt)
                grid.append(row)
            start_index=len(mesh.coords)
            for sign,c in [(-1,'418963'),(1,plum)]:
                patch(c,[[pt+sign*Y*.086 for pt in row] for row in grid[1:]],
                    lambda u,v:.49+.50*sin(pi*v)**.44*sin(pi*u*.84)**.72)
            # Close the edge of each membrane so both sides face out in Godot.
            rim=list(range(11))+list(range(21,132,11))+list(range(130,120,-1))+list(range(110,0,-11))
            for a,b in zip(rim,rim[1:]+rim[:1]):
                mesh.faces.append(tuple(start_index+i for i in (a,b,b+132,a+132)))
            line(hair,[(*pt,.12 if 0<i<10 else .02) for i,pt in enumerate(grid[-1])],Y,6,1)
        egg(hair,wrist,(1.22,1.11,1.18),n=14,r=9)
        line(ivory,[(*p(14.36,4.26,53.16),0),(*p(13.88,4.11,54.05),.78),
             (*p(13.23,3.8,54.99),.56),(*p(12.21,3.67,55.73),.31),
             (*p(10.96,3.81,56.17),0)],Y,10,3)


def tail():
    global group
    group='Tail'
    points=[(0,1.72,26.67,.88),(-3.64,4,23.26,.79),(-8.57,3.46,19.51,.71),
            (-11.64,1.31,15.16,.65),(-10.2,-2.86,12.34,.57),(-6.51,-4.71,12.1,.55),
            (1,-5.17,14.22,.49),(8.2,-3.95,15,.47),(13.28,-2.31,13.43,.44),
            (13.94,-2.43,10.36,.41),(11.81,-3.02,7.26,.372)]
    line('43284e',points,Y,10,4)
    d=(V(points[-1][:3])-V(points[-2][:3])).normalized()
    e=V(points[-1][:3])
    line(ink,[(*(e+d*x),r,h) for x,r,h in [(-1.22,0,0),(-.51,.51,.46),(0,1.55,.56),
         (.32,1.48,.57),(1.91,.88,.34),(4.44,0,0)]],d.cross(Y),10,1)
    for s in sides:
        b=d.cross(Y).normalized()*s
        line(ink,[(*(e+b*2.35-d*.76),0),(*(e+b*1.35+d*.27),.34,.57),
             (*(e+b*.79+d*.92),.39,.49),(*(e+d*2.69),0)],Y,8)

def render():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(file))
    sc.render.engine='CYCLES'
    sc.cycles.samples=5
    sc.cycles.use_denoising=True
    sc.render.resolution_percentage=100
    sc.render.use_persistent_data=True
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.52,.47,.54)
    bpy.ops.mesh.primitive_plane_add(size=540, location=(0,0,-1.23))
    bg=bpy.data.materials.new('Parchment')
    bg.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.51,.449,.392,1)
    bpy.context.object.data.materials.append(bg)
    lamps=[]
    for p,w,r,c in [((-8,-14,19),4100,10,(1,.84,.69)),((11,-9,10),2060,9,(.71,.8,1)),((4,7,17),4900,7,(1,.78,.62))]:
        bpy.ops.object.light_add(type='AREA',location=p)
        l=bpy.context.object
        lamps.append(l)
        l.data.energy=w
        l.data.size=r
        l.data.color=c
        l.rotation_euler=(V((0,0,6))-l.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    def shot(name,a,e,size,z,w,h):
        a*=pi/180
        e*=pi/180
        focus=V((0,0,z))
        cam.location=focus+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*35
        cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=size
        sc.render.resolution_x=w
        sc.render.resolution_y=h
        sc.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    shot('Blick',12,7,4.35,9.82,724,584)
    shot('Friday',14,10,16.3,5.9,1136,958)
    shot('Front',0,9,16,5.9,898,756)
    shot('Hinten',152,16,16,5.9,898,756)
    shot('Seite',74,11,15,6.43,676,800)


if __name__=='__main__':
    out.mkdir(exist_ok=True,parents=True)
    game.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    start()
    head()
    torso()
    part('Friday')
    legs()
    part('Friday legs')
    wings()
    part('Friday wings')
    tail()
    part('Friday tail')
    bpy.context.view_layer.objects.active=bpy.data.objects['Friday']
    bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,
        export_animations=False,export_vertex_color='NONE',export_image_format='AUTO')
    print(file,file.stat().st_size,'bytes',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Friday.blend'),compress=True)
    if '--preview' in sys.argv:
        render()


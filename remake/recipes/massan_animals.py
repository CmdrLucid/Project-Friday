"""Two original Massan animal sculpts, in-place motion and detailed game exports.
Blender 5.2. Stand and Walk loop at 30 fps. Front is -Y, feet at Z = 0.
"""
from pathlib import Path
from math import sin, cos, pi, tau, sqrt
import os
import bpy
import numpy as np
from mathutils import Matrix as M, Vector as V, Euler
from mathutils.bvhtree import BVHTree

BASE = Path(os.getenv('LANDSTALKER_REMAKE_ASSETS', Path.home()/'.landstalker_remake/assets'))
OUT = BASE/'massan_animals'
GAME = BASE/'game/near/massan_animals'
T = M.Translation
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
sides = ((1,'.L'),(-1,'.R'))


def rot(x=0,y=0,z=0):
    return Euler((x,y,z)).to_matrix().to_4x4()


def turn(p, r):
    return T(p) @ r @ T(-V(p))


def smooth(x):
    t = min(1,max(0,x))
    return t*t*(3-2*t)


def pulse(t, center, width):
    return smooth(1-abs(t-center)/width)


def bone(name, p, parent='Body'):
    bones[name] = (V(p), parent)
    return name


def rgb(code):
    c = np.array(list(bytes.fromhex(code)))/255
    return tuple(c**2.2)


def vertex(p, joint, tint, value):
    coords.append(p)
    weights.append(joint)
    colors.append((tint,value))
    return len(coords)-1


def surface(rows):
    for a,b in zip(rows,rows[1:]):
        n = max(len(a),len(b))
        for i in range(n):
            ids = (a[i%len(a)],a[(i+1)%len(a)],b[(i+1)%len(b)],b[i%len(b)])
            faces.append(tuple(dict.fromkeys(ids)))


def egg(joint, col, center, size, angles=(0,0,0), n=10, rings=7, taper=0):
    # A softly tapered volume, with the pole along local Z.
    origin = V(center)
    r = Euler(angles).to_matrix()
    tint = rgb(col)
    rows = []
    for i in range(rings+1):
        a = pi*i/rings
        z = -cos(a)
        w = sin(a)*(1-taper*z)
        row = []
        for j in range(1 if i in (0,rings) else n):
            b = tau*j/n
            p = r@V((size[0]*w*cos(b), size[1]*w*sin(b), size[2]*z))
            row.append(vertex(origin+p, joint, tint, .91+.09*z))
        rows.append(row)
    surface(rows)


def stroke(joint,col,points,n=9,axis=X):
    # Rings perpendicular to a curved centre line. Each point gives two
    # radii, allowing broad feathers, rounded toes and tapered fur locks.
    tint = rgb(col)
    pts = [V(p[:3]) for p in points]
    rows = []
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        v = d.cross(axis).normalized()
        u = v.cross(d)
        w,h = points[i][3:]
        row = []
        for j in range(n if w else 1):
            a = tau*j/n
            off = u*(w*cos(a))+v*(h*sin(a))
            row.append(vertex(p+off,joint,tint,.93+.07*off.normalized().z))
        rows.append(row)
    surface(rows)


def link(joint,col,p,q,r1,r2,n=9):
    u,v = V(p),V(q)
    d = (v-u).normalized()
    stroke(joint,col,[(*(u-d*r1),0,0),(*(u-d*.64*r1),r1*.77,r1*.77),
                      (*u,r1,r1),(*v,r2,r2),(*(v+d*.66*r2),r2*.75,r2*.75),
                      (*(v+d*r2),0,0)],n, X if abs(d.x)<.88 else Y)


def eye(head, center, normal, width, iris):
    p,d = V(center),V(normal).normalized()
    angle = Z.rotation_difference(d).to_euler()
    for col,dz,r,z in [('392127',0,1,.51),(iris,.14,.87,.45),('1a1215',.29,.68,.39)]:
        egg(head,col,p+d*(dz*width),(r*width,r*width,z*width),angle,12,7)
    glint = p + (d*.59 + Z*.29 - X*.14)*width
    egg(head,'fff6d8',glint,(width*.17,)*3,n=7,rings=4)


def hen():
    cream,ivory,shade = 'fff4da','fffbee','b1cdca'
    leg,warm = 'd88932','f8b745'
    body = bone('Body',(0,0,5.25),None)
    head = bone('Head',(0,-2.3,6.5))
    tail = bone('Tail',(0,2.4,6.45))
    egg(body,cream,(0,.05,5.45),(3.1,4.2,2.98),(.18,0,0),18,12)
    egg(body,'f5e8ce',(0,-2.04,5.68),(2.54,2.24,2.59),(.19,0,0),14,10)
    # Layered rising tail with cool blue-green feather edges.
    for s,k in sides:
        for i in range(3):
            c = (shade,'e3eee4',ivory)[i]
            egg(tail,c,(s*(1.15-.33*i),3.7+.17*i,6.64+.68*i),
                (.72,.70,2.24),(-1.07+.15*i,s*.18,s*.13),10,7,taper=.13)
        wing = bone('Wing'+k,(s*2.15,-1,6.2))
        egg(wing,shade,(s*2.33,.48,5.71),(.93,2.81,1.73),(.32,0,0),14,9)
        for i in range(4):
            egg(wing,('cadfda','e7ece1','fcf5e5',ivory)[i],(s*(2.84+.25*sin(pi*i/3)),1.44+.32*i,5.16+.51*i),
                (.48,.57,1.78),(-1.19+i*.045,s*.06,s*.11),10,7,taper=.17)
        egg(wing,ivory,(s*2.78,-.13,6.07),(.78,2.17,1.49),(.19,0,0),14,9)
        for i in range(3):
            egg(wing,cream,(s*(3.32-.04*i),-.86+.80*i,5.58+.21*i),(.31,.55,.85),(-.78,0,0),9,6,taper=.14)
    # Neck and overlapping hackles follow the skull as it dips.
    egg(head,cream,(0,-2.94,7.26),(2.04,1.95,2.67),(.35,0,0),16,10,taper=.18)
    for i in range(12):
        a = tau*i/12
        egg(head,ivory if i%2 else cream,(1.65*cos(a),-2.78+1.51*sin(a),6.60+.24*sin(a*3)),
            (.60,.38,1.09),(.22,.04,a-pi/2),8,6,taper=-.30)
    egg(head,ivory,(0,-3.68,8.72),(1.85,1.86,1.92),(.12,0,0),18,12)
    for s,k in sides:
        eye(head,(s*1.25,-4.91,8.91),(s*.74,-.70,.04),.41,'a95120')
        egg(head,'b72b26',(s*.36,-5.24,7.24),(.48,.45,.87),(-.14,s*.14,0),12,8,taper=.27)
    # Comb blade and three round lobes.
    egg(head,'c62527',(0,-3.88,10.36),(.44,1.63,.67),(.05,0,0),14,8)
    for i,(y,z,r) in enumerate([(-4.99,10.70,.69),(-3.98,10.99,.92),(-2.87,10.80,.75)]):
        egg(head,'ed4032',(0,y,z),(.47,.69,r),(-.33,.04,0),12,8,taper=-.11)
    stroke(head,'b3541d',[(0,-4.9,8.1,0,0),(0,-5.35,8.04,.72,.36),
                         (0,-6,7.98,.49,.25),(0,-6.59,8.04,0,0)],12)
    stroke(head,'ffb52c',[(0,-4.76,8.44,0,0),(0,-5.26,8.44,.85,.55),
                         (0,-5.97,8.39,.66,.42),(0,-6.61,8.21,.25,.19),(0,-6.79,8.08,0,0)],12)
    for s,k in sides:
        egg(head,'924422',(s*.515,-5.85,8.68),(.086,.145,.07),(.18,s*.45,0),8,5)
        H,K,A = V((s*1.32,-.17,4.82)),V((s*1.38,.55,2.39)),V((s*1.41,-.39,.38))
        leg_chain(k,H,K,A)
        egg('Upper'+k,cream,H.lerp(K,.32),(.98,1.18,1.37),(.26,0,0),12,8,taper=-.24)
        link('Upper'+k,leg,H.lerp(K,.54),K,.36,.25)
        link('Lower'+k,warm,K,A,.25,.22)
        foot = 'Foot'+k
        for j in (-1,0,1,2):
            end = (A.x+(.84*j if j!=2 else .06*s),A.y+(-1.67+.38*abs(j) if j!=2 else .71),.18)
            link(foot,leg if j==2 else warm,(A.x,A.y,.26),end,.245,.18,7)
            link(foot,'f6cf83',end,(end[0]+.09*j,end[1]+(.17 if j==2 else -.23),.13),.125,.064,6)

def dog():
    coat,white = 'f7edda','fff9e9'
    body = bone('Body',(0,0,7.36),None)
    head = bone('Head',(0,-4.76,9.69))
    tail = bone('Tail',(0,5.1,8.52))
    egg(body,coat,(0,0,7.22),(2.71,5.88,2.61),(-.04,0,0),20,12)
    egg(body,coat,(0,3.54,7.14),(2.9,2.68,2.77),n=14,rings=10)
    egg(body,white,(0,-3.36,7.74),(2.92,2.82,3.46),(.24,0,0),16,10)
    egg(body,coat,(0,-4.32,9.06),(2.59,2.56,3.08),(.44,0,0),14,9)
    for i in range(-2,3):
        x=i*.83
        stroke(body,white,[(x*.79,-5,9.6,0,0),(x,-5.22,8.4,.84,.74),
                           (x*1.08,-5.44+.18*abs(x),7.4,.69,.63),
                           (x*1.25,-5.52+.19*abs(x),5.58+.45*abs(i),0,0)])
    # Brush tail swept up from the rump, with a curled white tip.
    stroke(tail,white,[(0,4.62,7.96,0,0),(0,5.27,8.64,.72,.68),
        (0,6.17,9.22,.96,.93),(0,6.86,10.05,1.14,1.06),
        (0,7.12,11,1.17,1.10),(0,7,11.97,1.01,1.08),
        (0,6.54,12.85,.89,.86),(0,5.67,13.41,.63,.61),
        (0,4.82,13.58,.33,.31),(0,4.17,13.48,0,0)],12)
    for s,k in sides:
        stroke(tail,coat,[(s*.61,6.91,10.1,0,0),(s*.73,7.1,11.25,.38,.54),
                          (s*.67,6.85,12.22,.39,.61),(s*.48,5.04,13.42,0,0)])
    egg(head,coat,(0,-5.97,11.42),(3.36,3.03,3.21),(.14,0,0),20,13)
    for s,k in sides:
        # White brow, cheek and swept locks behind the jaw.
        for j in range(3):
            y = -6.68+.88*j
            z = 10.77+.37*j
            stroke(head,white if j<2 else coat,[(2.24*s,y-.85,z+.94,0,0),
                (2.53*s,y-.33,z,.91,.94),(2.87*s,y+.26,z-.49,.68,.71),
                ((3.37+.24*j)*s,y+1.36,z-1.42+.26*j,0,0)])
        eye(head,(s*1.73,-8.34,11.97),(s*.53,-.87,.1),.533,'714322')
        egg(head,white,(s*1.71,-8.09,12.67),(.89,.46,.39),(.02,s*.06,s*.39),11,7)
        ear=bone('Ear'+k,(s*2.08,-5.71,13.24),'Head')
        # Broad pointed ears turn out at a soft crease, with a warm inset.
        stroke(ear,white,[(s*1.52,-5.39,12.47,0,0),(s*2.11,-5.65,13.22,1.12,.85),
            (s*2.65,-5.8,14.18,1.26,.72),(s*3.32,-5.9,14.97,1.03,.54),
            (s*4.07,-6.12,15.46,.65,.42),(s*4.67,-6.54,15.39,.31,.23),
            (s*4.93,-6.88,15.05,0,0)],12,V((.74*s,0,-.67)))
        egg(ear,'dfa18a',(s*3.02,-6.48,14.43),(.68,.21,1.15),(.14,s*.76,0),12,8,taper=.32)
        egg(ear,'b66b57',(s*2.79,-6.59,14.12),(.42,.075,.68),(.18,s*.72,0),10,7,taper=.3)
    for j in (-1,0,1):
        stroke(head,white,[(j*.64,-6.38,13.32,0,0),(j*.66,-6.5,13.99,.64,.65),
            (j*.72+.16,-6.09,14.42,.5,.5),(j*.92+.45,-5.04,15.14-.21*abs(j),0,0)])
    # Upper jaw, dark lip, hinged lower jaw and tongue.
    jaw = bone('Jaw',(0,-7.03,10.09),'Head')
    egg(jaw,coat,(0,-8.37,9.56),(1.72,1.93,.75),(.15,0,0),14,8)
    egg(jaw,'49262a',(0,-8.61,9.85),(1.81,1.94,.76),(.16,0,0),14,9)
    stroke(jaw,'e27668',[(0,-9.41,9.71,0,0),(0,-9.86,9.51,.67,.23),
        (0,-10.51,9.37,.79,.27),(0,-10.91,9.13,.77,.25),
        (0,-11.05,8.71,.69,.22),(0,-11.04,8.38,.54,.16),
        (0,-10.99,8.21,.34,.12),(0,-10.95,8.13,0,0)],14)
    stroke(jaw,'b44d48',[(0,-10.79,9.53,0,0),(0,-11.11,9.30,.047,.044),
        (0,-11.26,8.97,.048,.045),(0,-11.27,8.63,0,0)],6)
    egg(head,white,(0,-8.39,11.02),(1.94,2.36,1.33),(.08,0,0),16,10)
    for s,k in sides:
        egg(head,white,(s*.81,-9.41,10.59),(1.27,1.37,.92),(.12,0,0),14,9)
        for x,y,z in [(1.37,-10.63,10.72),(1.67,-10.4,10.58),(1.39,-10.55,10.33)]:
            egg(head,'9b785e',(s*x,y,z),(.079,)*3,n=6,rings=4)
    egg(head,'312326',(0,-10.77,11.34),(1.05,.67,.68),(-.16,0,0),14,9,taper=-.24)
    for s,k in sides:
        egg(head,'150f12',(s*.46,-11.338,11.32),(.223,.09,.16),(-.1,s*.26,s*.24),9,6)
        for hind in (False,True):
            suffix = ('Rear' if hind else 'Front')+k
            h = V((s*1.86,3.26 if hind else -3.32,7.64))
            knee = V((s*1.92,1.98 if hind else -2.29,4.63))
            paw = V((s*1.91,3.94 if hind else -3.57,1.15))
            leg_chain(suffix,h,knee,paw)
            thigh,shin,foot = [n+suffix for n in ('Upper','Lower','Foot')]
            link(thigh,coat,h,knee,1.47 if hind else 1.28,1.13)
            if hind:
                egg(thigh,coat,h.lerp(knee,.28),(1.39,1.93,2.38),(-.29,0,0),13,9)
                hock = knee.lerp(paw,.55)+Y*.8
                link(shin,coat,knee,hock,1.08,.87)
                link(shin,coat,hock,paw,.86,.75)
            else:
                link(shin,white,knee,paw,1.04,.78)
            egg(foot,coat,paw+V((0,-.35,-.32)),(1.02,1.34,.83),n=12,rings=8)
            for j in range(-1,2):
                egg(foot,white,paw+V((j*.53,-1.11+.18*abs(j),-.59)),(.47,.68,.56),n=8,rings=6)


def leg_chain(k,h,knee,foot):
    bone('Upper'+k,h)
    bone('Lower'+k,knee,'Upper'+k)
    bone('Foot'+k,foot,'Lower'+k)
    legs[k] = (h,knee,foot)

def motion(u, walking, chicken):
    a = tau*u
    m = {}
    def local(key,r):
        return turn(bones[key][0],r)
    if chicken:
        peck = 0 if walking else pulse(u,.39,.148)+pulse(u,.562,.107)
        look = 0 if walking else .53*pulse(u,.82,.16)-.29*pulse(u,.125,.11)
        bounce = -.24+.15*sin(2*a-1.09) if walking else .07*sin(2*a)-.20*peck
        lean = .08+.045*sin(2*a) if walking else .57*peck
        sway = .26*sin(a) if walking else .08*sin(a)
        body = T((sway,0,bounce)) @ local('Body',rot(lean,.065*sin(a),.04*sin(a)))
        nod = .12*sin(2*a+.41) if walking else 1.17*peck+.048*sin(3*a)
        neck = V((0,-.34*cos(2*a-.22),.15*cos(2*a))) if walking else V((0,-.21*peck,0))
        m['Head'] = T(neck) @ body @ local('Head',rot(nod,-.11*sin(a),look))
        m['Tail'] = body @ local('Tail',rot(.079*sin(2*a-.6),0,.1*sin(a+.5)))
        for s,k in sides:
            v = .13+.14*sin(2*a+.28) if walking else .18*pulse(u,.64,.06)
            m['Wing'+k] = body @ local('Wing'+k,rot(-v*.52,-s*v,s*.04*sin(2*a)))
    else:
        tilt = 0 if walking else pulse(u,.38,.20)
        look = .05*sin(a) if walking else .57*tilt-.36*pulse(u,.79,.19)
        bounce = -.14-.23*cos(2*a-2.37) if walking else .084*sin(2*a)
        body = T((.13*sin(a),0,bounce)) @ local('Body',rot(.035*sin(2*a),.035*sin(a),.043*cos(a)))
        m['Head'] = body @ local('Head',rot(.078*sin(2*a-.6)-.16*tilt,-.225*tilt,look))
        m['Jaw'] = m['Head'] @ local('Jaw',rot(.093+.074*sin(a if walking else 7*a)))
        wag = a if walking else 5*a
        m['Tail'] = body @ local('Tail',rot(.10*sin(2*wag),(.41+.12*tilt)*sin(wag),-.21*sin(wag)))
        for s,k in sides:
            m['Ear'+k] = m['Head'] @ local('Ear'+k,rot(.08*sin(2*a),s*(.12*sin(2*a-.8) if walking else .25*pulse(u,.56+.12*s,.06))))
    m['Body'] = body
    for k,(H,K,A) in legs.items():
        s = 1 if k.endswith('.L') else -1
        # The dog trots on diagonal pairs. The hen plants alternating toes.
        hind = k.startswith('Rear')
        t = (u+(.5 if (s<0) != hind else 0))%1
        stride = 9.6 if chicken else 12.8
        support = .42
        extent = stride*support*.5
        dy = dz = pitch = 0
        if walking:
            if t <= support:
                dy = t*stride-extent
            else:
                q = (t-support)/(1-support)
                dy = extent*(1-2*smooth(q))+stride*(1-support)*q*(1-q)*(1-2*q)
                dz = (1.21 if chicken else 1.56)*sin(pi*q)**2
                pitch = (.49 if chicken else .32)*sin(tau*q)*sin(pi*q)
        r = rot(pitch)
        height = -min((r@p).z for p in soles[k])
        foot = V((A.x,A.y+dy,height+dz))
        hip = body@H
        hip.y += dy*.22
        axis = foot-hip
        top,low = (K-H).length,(A-K).length
        if axis.length > top+low-.06:
            hip += axis.normalized()*(axis.length-top-low+.06)
            axis = foot-hip
        length = (top*top-low*low+axis.length_squared)/(2*axis.length)
        direction = axis.normalized()
        pole = V((s*.083,-1 if hind else 1,0))
        bend = (pole-direction*direction.dot(pole)).normalized()
        knee = hip+direction*length+bend*sqrt(max(0,top*top-length*length))
        def aim(p,q,v,w):
            return T(v)@(q-p).rotation_difference(w-v).to_matrix().to_4x4()@T(-p)
        m['Upper'+k] = aim(H,K,hip,knee)
        m['Lower'+k] = aim(K,A,knee,foot)
        m['Foot'+k] = T(foot)@r@T(-A)
    return m


no_shade = ()                         # groups whose faces cast no contact shade (thin lines painted on the skin: they would darken the skin points under them, and long triangles carry that up as a smear)


def paint(me):
    # One painted strip per tint. Its vertical axis encodes the baked
    # shading, keeping even the small dark features independent of COLOR_0.
    rng = np.random.default_rng(592)
    palette = list(dict.fromkeys(tint for tint,weight in colors))
    width,height = 64,64
    columns = 8
    rows = (len(palette)+columns-1)//columns
    pixels = np.ones((height*rows,width*columns,4),dtype='f')
    gain = np.clip((np.arange(height)-5)/(height-11),0,1)
    for i,tint in enumerate(palette):
        x,y = i%columns*width, i//columns*height
        field = rng.standard_normal((height,width))
        brush = sum(np.roll(field,j,0) for j in range(-4,5))/3
        grain = np.clip(.982+.022*brush+.012*field,0,1)
        color = (np.array(tint)[None,:]*(.36+.64*gain[:,None]))**(1/2.2)
        pixels[y:y+height,x:x+width,:3] = color[:,None,:]*grain[:,:,None]
    im = bpy.data.images.new('Gouache',width*columns,height*rows,alpha=False)
    im.pixels.foreach_set(pixels.ravel())
    im.pack()
    mat = bpy.data.materials.new('Satin gouache')
    tree = mat.node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .77
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.image = im
    tex.location = (-430,200)
    tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    me.materials.append(mat)
    uv = me.uv_layers.new()
    mapping = []
    tree = BVHTree.FromPolygons(coords,[f for f in faces if weights[f[0]] not in no_shade] if no_shade else faces)
    directions = [V((sqrt(1-z*z)*cos(i*2.4),sqrt(1-z*z)*sin(i*2.4),z))
                  for i in range(24) for z in [(i+.5)/12-1]]
    for v in me.vertices:
        ao = 0
        for d in directions:
            weight = v.normal.dot(d)
            if weight <= .05:
                continue
            hit = tree.ray_cast(v.co+v.normal*.035,d,1.14)[3]
            if hit is not None:
                ao += weight*(1-hit/1.14)
        factor = max(.45,1-.13*ao)
        tint,light = colors[v.index]
        i = palette.index(tint)
        p = v.co
        k = (.5+.39*sin(.55*p.x+.38*p.y+.24*p.z))
        shade = max(0,min(1,(light*factor-.36)/.64))
        mapping.append(((i%columns+k)/columns,(i//columns+(5.5+(height-11)*shade)/height)/rows))
    for loop in me.loops:
        uv.data[loop.index].uv = mapping[loop.vertex_index]


def build(name):
    global bones, legs, coords, faces, colors, weights, soles
    bones,legs = {},{}
    coords,faces,colors,weights = [],[],[],[]
    chicken = name == 'Chicken'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    (hen if chicken else dog)()
    soles = {k:[v-A for v,w in zip(coords,weights) if w=='Foot'+k] for k,(_,_,A) in legs.items()}
    rig = bpy.data.objects.new(name,bpy.data.armatures.new(name))
    sc.collection.objects.link(rig)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for key,(p,parent) in bones.items():
        b = rig.data.edit_bones.new(key)
        b.head,b.tail = p,p+Z
        if parent:
            b.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    me = bpy.data.meshes.new(name)
    me.from_pydata(coords,[],faces)
    me.update()
    paint(me)
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    mesh = bpy.data.objects.new(name+' coat',me)
    sc.collection.objects.link(mesh)
    mesh.parent = rig
    for key in bones:
        mesh.vertex_groups.new(name=key).add([i for i,w in enumerate(weights) if w==key],1.,'REPLACE')
    mesh.modifiers.new('Pose','ARMATURE').object = rig
    sc.render.fps = 30
    sc.frame_start = 1
    for action,count in [('Stand',96),('Walk',16)]:
        if rig.animation_data:
            rig.animation_data.action = None
        lowest,highest = 1e6,-1e6
        for frame in range(count+1):
            pose = motion(frame/count,action=='Walk',chicken)
            if frame==0:
                start = pose
            if frame==count:
                for key,m in pose.items():
                    assert max(abs(x-y) for a,b in zip(start[key],m) for x,y in zip(a,b))<.0001
            for pb in rig.pose.bones:
                rest = pb.bone.matrix_local
                rel = pose[pb.name]
                if pb.parent:
                    rel = pose[pb.parent.name].inverted() @ rel
                local = rest.inverted() @ rel @ rest
                q = local.to_quaternion()
                if frame:
                    q.make_compatible(pb.rotation_quaternion)
                pb.rotation_quaternion = q
                pb.location = local.translation
                for prop in ('location','rotation_quaternion'):
                    pb.keyframe_insert(data_path=prop,frame=frame+1)
            z = [(pose[w]@p).z for p,w in zip(coords,weights)]
            lowest,highest = min(lowest,min(z)),max(highest,max(z))
            if frame == 0:
                print(name,action,'nominal height',round(max(z),3),flush=True)
        assert lowest > -.002, (name, action, lowest)
        print(name,action,'bounds',lowest,highest,flush=True)
        act = rig.animation_data.action
        act.name = action
        act.use_fake_user = True
    rig.animation_data.action = bpy.data.actions['Stand']
    sc.frame_end = 96
    sc.frame_set(1)
    mesh.select_set(True)
    path = GAME/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
        export_animations=True,export_anim_slide_to_zero=True,export_force_sampling=True,
        export_frame_range=False,export_vertex_color='NONE',export_image_format='AUTO')
    print(name,len(me.loop_triangles),'triangles',path.stat().st_size,'bytes',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(name+'.blend')),compress=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    GAME.mkdir(exist_ok=True,parents=True)
    for name in ('Chicken','Dog'):
        build(name)

"""Old man, the standard green townsperson. Static Blender 5.2 game mesh.
Build with factory startup. Add -- --preview for portraits of the exported GLB.
The skin and face are sculpted here. The other recipes supply geometry / paint helpers.
"""
import os
import sys
from pathlib import Path
from math import sin, cos, sqrt, pi, tau
import bpy
from mathutils import Vector as V, Euler

sys.path.insert(0,str(Path(__file__).resolve().parent))
from figure_height import target_height, verify_standing_height
from friday import model02 as sculpt
from friday.model02 import body, line, egg, X, Y, Z

base=Path(os.environ.get("LANDSTALKER_REMAKE_ASSETS",Path.home()/'.landstalker_remake/assets'))
out=base/'old_man'
game=base/'game/near/old_man'
file=game/'OldMan.glb'
sides=(-1,1)
skin, warm, shade, nostril='e7a36c','e99161','af5e42','64352d'
hair, white, silver, grey='e4e6d8','fff9e8','bccdca','94aaab'
pine, leaf, edge='16604b','257458','438365'
linen, brass='e7d2a7','e0a84a'
brown, tan, honey, sole='774025','ad5f26','c8843a','512d20'


def head():
    sculpt.group='Face'
    skull=[(19.72,0,-4.41,0,0),(19.96,0,-4.74,1.43,1.72),
           (20.47,0,-4.5,2.51,2.63),(21.64,0,-3.96,3.54,3.58),
           (22.68,0,-3.68,4.14,3.95),(23.73,0,-3.59,4.62,4.17),
           (24.65,0,-3.54,4.74,4.25),(25.64,0,-3.44,4.79,4.28),
           (26.5,0,-3.32,4.78,4.43),(27.67,0,-3.17,4.68,4.57),
           (28.61,0,-3.04,4.39,4.38),(29.51,0,-2.91,3.89,4.01),
           (30.4,0,-2.79,3.03,3.17),(31.03,0,-2.67,1.92,2.13),(31.37,0,-2.64,0,0)]
    body(skin,skull,36)
    def face(x,z):
        for a,b in zip(skull,skull[1:]):
            if a[0]<=z<=b[0]:
                u=(z-a[0])/(b[0]-a[0])
                y,w,h=V(a[2:]).lerp(V(b[2:]),u)
                return y-h*sqrt(max(.02,1-(x/w)**2))
        raise ValueError(z)
    # Broken creases across the forehead, tapered at both ends.
    for j in range(2):
        pts=[]
        for i in range(-5,6):
            x=i*(.47-.06*j)
            z=28.31+.46*j+.038*x*x+.057*sin(2*x+j)
            pts.append((x,face(x,z)-.009,z,.046*(1-(i/5)**2)))
        line('ca7d54',pts,Y,6,1)
    for s in sides:
        egg(skin,(s*4.74,-3.56,24.21),(1.13,.77,1.52),(-.22,s*.15,0),14,9)
        egg(warm,(s*4.98,-4.14,24.42),(.66,.27,1.03),(-.19,s*.15,0))
        line(shade,[(4.79*s,-4.47,24.86,0),(5.16*s,-4.46,25,.096),
                    (5.37*s,-4.35,24.58,.11),(4.94*s,-4.42,23.98,0)])
        egg(skin,(s*4.66,-4.21,23.51),(.46,.29,.43))
        # Eyeballs and pupils on the curved surface, under bushy white brows.
        x,z=1.94*s,25.37
        eye=V((x,-7.16,z))
        rot=Euler((0,-s*.09,s*.35)).to_matrix()
        def gaze(u,v,d=0):
            return eye+rot@V((1.29*u,-.665*sqrt(max(0,1-u*u-v*v))-d,1.207*v))
        # One continuous domed surface with crisp inlaid rings avoids
        # overlapping shells on the lower eyelid and the pupils.
        rows=[]
        last=None
        for r,c in [(1,'713928'),(.956,'713928'),(.897,'713928'),(.897,'fff3d9'),
                    (.786,'fff3d9'),(.67,'fff3d9'),(.644,'fff3d9'),(.644,'422622'),(.568,'422622'),
                    (.568,'8d5129'),(.449,'8d5129'),(.449,'281b1e'),(.25,'281b1e'),(0,'281b1e')]:
            ring=[]
            iris=r<.66
            for k in range(28 if r else 1):
                t=k*tau/28
                u,v=r*cos(t),r*sin(t)
                if iris:
                    u=u*.874-.095*s
                    v=v*1.065+.076
                ring.append(sculpt.vertex(gaze(u,v),c))
            if rows and r in (.897,.644,.568,.449) and last==r:
                sculpt.mesh.surface(rows)
                rows=[]
            rows.append(ring)
            last=r
        sculpt.mesh.surface(rows)
        egg('fffceb',gaze(-.19-.095*s,.367,.056),(.164,.084,.173),n=10,r=7)
        egg('f4cb84',gaze(.17-.095*s,-.255,.049),(.061,.047,.067),n=8,r=6)
        for j in range(2):
            line(shade,[(3.01*s,-6.87,25.01,0), (3.31*s,-6.66,25.1-j*.25,.055),
                        (3.82*s,-6.02,25.52-j*.66,0)],Y,6)
        line('cc7f54',[(.92*s,-7.76,24.39,0),(1.96*s,-7.49,23.91,.083),
                    (2.91*s,-6.98,24.12,.067),(3.36*s,-6.43,24.57,0)],Y,7)
        # A soft upper eyelid, sloping slightly towards the outer corner.
        lid=[]
        for i in range(-6,7):
            u=i*.153
            v=.79*sqrt(1-u*u)-s*u*.065
            lid.append((*gaze(u,v,.021),.133*(1-(i/6)**2)))
        line('76422b',lid,Y,8,1)
        lift=.155*s-.194
        line(hair,[(s*.13,-7.8,26.83,0),(s*.77,-8,27.15+lift,.61,.66),
              (s*1.72,-7.9,27.26+lift,.748,.78),(s*2.88,-7.33,26.79,.68,.74),
              (s*3.71,-6.61,26.48,.39,.54),(s*4.29,-6.03,26.84,0)],Y,11,3)
        for j in range(3):
            line(white,[(s*.57,-8.34,27.03+lift,0),
                (s*1.54,-8.56,26.91+.26*j+lift,.104,.18),
                (s*2.47,-8.19,26.62+.25*j,.173,.19),
                (s*3.24,-7.43,26.36+.32*j,.164,.158),
                (s*(4.15-.18*j),-6.57,26.17+.54*j,0)],Y,7)
    # Prominent hooked nose, a little warm at the tip.
    line(skin,[(0,-7.34,27.12,0),(0,-7.66,26.22,.61,.41),
        (0,-7.94,25.22,.747,.66),(0,-8.6,24,.96,.93),
        (0,-8.81,23.52,1.09,1.01),(0,-8.6,22.94,.76,.53),(0,-8.24,22.65,0)],X,15)
    egg(warm,(0,-9.17,23.45),(1.19,1.2,1.03),n=20,r=13)
    for s in sides:
        egg(warm,(s*.93,-8.42,23.26),(.541,.643,.45))
        egg(nostril,(s*.918,-8.994,23.13),(.23,.121,.135),(.4,0,s*.31),10,6)
    line(nostril,[(-1.59,-7.33,21.98,0),(-1,-7.52,21.65,.116),
         (0,-7.71,21.54,.166),(1,-7.51,21.77,.101),(1.67,-7.31,22.12,0)],Y,9)
    line(warm,[(-.95,-7.38,21.36,0),(0,-7.51,21.23,.154),(1.07,-7.34,21.49,0)])
    for s in sides:
        line(hair,[(0,-8.41,22.94,0),(s*.65,-8.37,22.59,.67,.67),
           (s*1.52,-8,22.32,.68,.66),(s*2.44,-7.57,22.41,.481,.485),
           (s*3.17,-7.12,22.92,.21,.23),(s*3.31,-6.78,23.51,0)],Y,11,3)
        for j in range(2):
            line(white,[(s*.19,-8.74,22.59,0),(s*1.08,-8.91,22.24+.31*j,.108,.142),
                (s*2.11,-8.3,22.17+.29*j,.14,.15),(s*3.11,-7.38,22.79+.16*j,0)],Y,7)
    sculpt.group='Hair'
    egg(grey,(0,-.52,26.07),(4.85,3.4,4.7),n=22,r=14)
    # Swept silver cap receding from the forehead into a fan at the nape.
    egg(silver,(0,-.55,26.66),(5.13,4.27,5.08),n=22,r=14)
    for s in sides:
        for i in range(5):
            x=.48+i*.84+.11*sin(2*i+1.6*s)
            y=-4.05-.34*i+.20*sin(i*2.7+.35*s)
            z=31.23-.16*i*i+.071*cos(i*2.2+s)
            end=21.14+.52*((i+1)%3)
            line(hair if i<4 else silver,
                [(s*(x-.18),y-.68,z-1.59,0),(s*x,y+.23,z,1.27,.785),
                 (s*(x+.34)+.56,-1.49,z+.24,1.44,.992),
                 (s*(x+.44)+.71,1.72-.11*i*i,29.52-.096*i*i,1.53,1.22),
                 (s*(x+.51)+.38,3.12-.114*i*i,26.12-.06*i*i,1.48,1.08),
                 (s*(x+.15),3.51-.103*i*i,end+1.33,1.16,.94),
                 (s*(x-.04),4.09-.124*i*i,end,0)],X,10)
        line(silver,[(3.64*s,-5.17,28.64,0),(4.21*s,-5.25,27.09,.86,.87),
             (4.28*s,-4.95,25.68,.78,.62),(4.1*s,-5.06,24.73,.54,.43),
             (4.06*s,-5.1,23.81,0)],X,10)
        for j in range(3):
            line(hair if j==0 else silver,[(s*(2.86+j*.41),-5.3,29.39-j*.73,0),
                (s*(3.52+j*.62),-4.94,29.94-j*.89,.72,.731),
                (s*(4.55+j*.53),-2.26,29.54-j*.98,.861,.87),
                (s*(4.95+j*.41),.29,27.73-j*.97,.76,.81),
                (s*(5.2+j*.21),1.97,25.42-j*.74,0)],X,11,3)

def clothing():
    sculpt.group='Tunic'
    body(pine,[(9.87,0,1.3,0,0),(10.17,0,1.36,4.76,3.8),(10.61,0,1.39,4.91,3.97),
         (11.64,0,1.38,4.42,3.56),(12.97,0,1.24,4.12,3.33),(13.36,0,1.24,4.59,3.6),
         (14.2,0,1,4.82,3.83),(15.77,0,.7,4.72,4.07),(17.42,0,.46,4.83,4.17),
         (18.9,0,.14,5.08,4.07),(20.22,0,-.17,4.74,3.97),(21.64,0,-.28,4.09,3.61),
         (22.81,0,-.13,3.01,2.52),(23.43,0,0,0,0)],28)
    body(edge,[(10.23,0,1.38,0,0),(10.28,0,1.38,4.93,4.03),
         (10.53,0,1.38,5.05,4.11),(10.86,0,1.38,4.91,3.98),(10.88,0,1.38,0,0)])
    for z,y in [(15.38,-3.29),(17.16,-3.72),(18.94,-4.01)]:
        egg(brass,(0,y,z),(.249,.172,.252),n=11,r=7)
    body(brown,[(11.87,0,1.28,0,0),(11.9,0,1.28,4.56,3.69),(12.17,0,1.27,4.61,3.74),
         (13.06,0,1.23,4.52,3.61),(13.31,0,1.21,4.46,3.57),(13.29,0,1.21,0,0)])
    for s in sides:
        line(brass,[(s*.86,-2.62,13.24,0),(s*.9,-2.61,13.08,.162),
            (s*.89,-2.64,12.06,.165),(s*.87,-2.65,11.86,0)],Y,8)
        line(brass,[(-1,-2.66,12.55+s*.54,0),(-.83,-2.67,12.55+s*.54,.144),
            (.83,-2.66,12.55+s*.54,.144),(1,-2.66,12.55+s*.54,0)],Y,8)
    egg(brass,(.46,-2.685,12.55),(.56,.134,.11))
    sculpt.group='Trousers'
    for s in sides:
        x=2.24*s
        line('344c4c',[(x,1.19,12,0),(x,1.21,10.48,2.18,2.53),(x,.81,8.48,2.03,2.29),
           (x,.12+.23*s,7.36,1.99,2.09),(x,.36+.42*s,5.98,1.71,1.87),(x,.48+.4*s,4.73,0)],X,14)

def boots():
    for s in sides:
        sculpt.group='Boot'+str(s)
        x=s*2.39
        y=.41+s*.48
        def deck(c,stack):
            body(c,[(z,x+s*dx,y+dy,w,h) for z,dx,dy,w,h in stack],20)
        deck(sole,[(0,.33,-1.38,0,0),(0,.33,-1.38,2.19,3.48),(.18,.33,-1.38,2.41,3.73),
             (.59,.33,-1.38,2.42,3.73),(.73,.33,-1.38,2.28,3.51),(.77,.33,-1.38,0,0)])
        deck(tan,[(.52,.32,-1.38,0,0),(.62,.32,-1.38,2.39,3.68),
              (.86,.32,-1.38,2.445,3.73),(1.54,.34,-1.34,2.39,3.65),(2.12,.33,-1.26,2.24,3.38),
              (2.66,.25,-.99,2.1,2.95),(3,.16,-.52,1.87,2.48),
              (3.4,.04,.02,1.82,2.09),(4.44,0,.13,1.94,2.14),(5.85,0,0,2.1,2.24),(6.1,0,0,0,0)])
        deck(honey,[(3.93,0,0,0,0),(4.03,0,0,2.05,2.26),(4.31,0,0,2.26,2.41),
              (5.4,0,0,2.32,2.56),(5.85,0,0,2.42,2.67),(6.12,0,0,2.34,2.6),
              (6.19,0,0,2.07,2.37),(5.78,0,0,1.86,2.24),(5.5,0,0,0,0)])
        seam=[(x+.32*s+2.42*sin(t),y-1.38-3.72*cos(t),.865,.068) for t in (tau*j/28 for j in range(29))]
        line('e9a658',seam,Z,6,1)
        for j in range(2):
            line(brown,[(x-1.53,y-1.06,3.19+j*.44,0),(x-.65,y-2,3.17+j*.44,.07),
                 (x+.34,y-2.04,3.08+j*.44,.093),(x+1.6,y-1.17,3.28+j*.44,0)],Y,6)

def fuse(first,face,cell=.075,rounds=5,triangles=3000):
    """Melt everything built since vertex `first` / face `face` (one colour, one group) into a single
    smooth skin, so no part shows an edge where it enters another."""
    m=sculpt.mesh
    tint=m.colors[first][0]
    me=bpy.data.meshes.new('fuse')
    me.from_pydata(m.coords[first:],[],[[i-first for i in f] for f in m.faces[face:]])
    ob=bpy.data.objects.new('fuse',me)
    bpy.context.collection.objects.link(ob)
    b=ob.modifiers.new('Skin','REMESH'); b.mode='VOXEL'; b.voxel_size=cell
    b=ob.modifiers.new('Soft','SMOOTH'); b.factor=.5; b.iterations=rounds
    b=ob.modifiers.new('Light','DECIMATE')
    dg=bpy.context.evaluated_depsgraph_get()
    b.ratio=1
    dg.update()
    done=ob.evaluated_get(dg).to_mesh()
    done.calc_loop_triangles()
    b.ratio=min(1,triangles/len(done.loop_triangles))
    dg.update()
    done=ob.evaluated_get(dg).to_mesh()
    del m.coords[first:],m.faces[face:],m.weights[first:],m.colors[first:]
    for v in done.vertices:
        m.vertex(v.co.copy(),sculpt.group,tint,.93+.07*v.normal.z)
    m.faces.extend(tuple(first+i for i in f.vertices) for f in done.polygons)
    bpy.data.objects.remove(ob)


def arms():
    for s in sides:
        sculpt.group='Sleeve'+str(s)
        back=s>0
        b=1 if back else -1
        line(leaf,[(3.23*s,.04,20.44,0),(4.53*s,.28,19.56,2.23),
             (5.21*s,.32+1.2*b,18.43,2.25),(5.65*s,.38+1.97*b,17.01,2.01),
             (5.74*s,.37+2.31*b,16.56,1.74),(5.79*s,.39+2.49*b,16.23,0)],X,14)
        line(linen,[(5.6*s,.36+1.74*b,17.49,0),(5.74*s,.4+2.19*b,16.79,2.242),
            (5.82*s,.39+2.51*b,16.37,2.18),(5.85*s,.37+2.79*b,15.95,1.94),
            (5.91*s,.34+3.03*b,15.55,0)],X,13)
    # His left hand rests behind the small of his back.
    sculpt.group='Arm.L'
    # Back of the hand on his back, palm outwards, thumb up (user 2026-12-22):
    # the relaxed fingers curl away from the body.
    first,face=len(sculpt.mesh.coords),len(sculpt.mesh.faces)
    # Forearm, wrist and palm are one surface, without a seam at the wrist.
    line(skin,[(5.62,2.87,16.81,0),(5.79,3.32,15.91,1.41),(5.51,4.04,14.62,1.34),
              (4.63,4.82,14.26,1.33),(3.27,5.36,14.36,1.16,1.12),(2.2,5.47,14.56,.98,.88),
              (1.35,5.5,14.76,1.12,.83),(.45,5.5,14.88,1.22,.76),(-.42,5.42,14.96,1.13,.6),
              (-.95,5.36,14.99,.75,.38),(-1.13,5.34,15,0)],Z,16,4)
    # Thumb, growing out of its ball on the palm side.
    line(skin,[(2.3,5.45,14.75,0),(1.75,5.52,14.95,.5),(1.1,5.68,15.35,.66),
          (.4,5.86,15.95,.52),(-.12,5.98,16.36,.44),(-.42,6.05,16.55,.31),(-.54,6.08,16.62,0)],Y,12,3)
    fuse(first,face,triangles=2000)
    # The fingers stay separate, melted ones lose their shape.
    for j in range(4):
        z=14.32+.51*j
        x=-1.98-.36*sin(j*.95)
        line(skin,[(.52,5.5,z-.29,0),(-.49,5.4,z-.14,.39),(-1.3,5.27,z,.365),
              (x,5.42,z+.02,.34),(x-.2,5.8,z,.315),(x-.16,6.04,z-.01,.235),(x-.12,6.13,z-.01,0)],Z,10,3)
    sculpt.group='Arm.R'
    line(skin,[(-5.71,-1.87,17.19,0),(-5.93,-2.42,15.93,1.42),(-6.19,-3.39,14.58,1.34),
             (-6.22,-4.53,14.62,1.38),(-6.24,-6,15.25,1.28),(-6.19,-7.42,16.06,1),
             (-6.18,-8.25,16.45,0)],X,13)
    # Grip wraps fully around the shaft. Distal joints close towards the palm.
    sculpt.group='Hand.R'
    egg(skin,(-6.82,-8.03,16.57),(1.09,1.35,1.52),(-.08,0,0))
    for j in range(4):
        z=15.46+j*.71
        dx=.1*sin(j*.87)
        line(skin,[(-7.23,-7.94,z,0),(-7.38,-8.6,z,.43),(-6.96,-9.27,z+.04,.421),
                (-6.05,-9.52,z,.411),(-5.43-dx,-9.18,z-.05,.373),
                (-5.29-dx,-8.59,z-.16,.273),(-5.48,-8.26,z-.22,0)],Z,9)
    line(skin,[(-6.83,-7.18,16.4,0),(-6.01,-7.55,17.16,.65),
         (-5.32,-8.05,17.61,.551),(-5.31,-8.92,17.76,.46),(-5.52,-9.58,17.57,0)],Z,10)
    egg('f1b689',(-5.16,-9.13,17.96),(.29,.335,.16),(-.11,.58,.23),9,6)

def staff():
    sculpt.group='Wood'
    # The walking stick is an independent object with a ground-level origin.
    line('80502a',[(-6.49,-7.52,.19,0),(-6.49,-7.52,.53,.382),
         (-6.37,-7.54,3.17,.411),(-6.54,-8.11,9.3,.449),(-6.06,-8.67,15,.53),
         (-6.06,-8.64,18.47,.56),(-6.21,-8.75,21.78,.53),(-6.08,-8.7,23.98,.6),
         (-5.93,-8.61,24.71,0)],X,12,3)
    body('60432c',[(0,-6.49,-7.52,0,0),(0,-6.49,-7.52,.405,.405),
         (.15,-6.49,-7.52,.449,.449),(1.21,-6.49,-7.51,.439,.439),
         (1.29,-6.49,-7.51,0,0)],14)
    for z,x,y,r in [(1.26,-6.49,-7.53,.47),(22.91,-6.14,-8.73,.67),(23.34,-6.1,-8.71,.69)]:
        body('c78a43',[(z-.13,x,y,0,0),(z-.117,x,y,r,r),(z+.086,x,y,r,r),(z+.1,x,y,0,0)],14)
    line('996333',[(-6.01,-8.7,23.26,0),(-6.08,-8.75,23.66,.637),(-6.17,-8.72,24.31,.86),
          (-6.28,-8.6,25.13,.934),(-6.44,-8.53,25.59,.738),(-6.54,-8.45,25.82,0)],X,13)
    line('bf8241',[(-6.19,-9.43,24.27,0),(-6.44,-9.52,24.71,.095),
         (-6.59,-9.39,25.17,.094),(-6.71,-9.14,25.44,0)],Y,6)

def finish(name,scale):
    # The shared sculpt helper uses fifths of a unit internally.
    sculpt.part(name)
    obj=bpy.data.objects[name]
    for v in obj.data.vertices:
        v.co*=5*scale
    obj.data.update()
    return obj


def preview():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(file))
    sc.render.engine='CYCLES'
    sc.cycles.samples=6
    sc.cycles.use_denoising=True
    sc.render.resolution_percentage=100
    sc.render.use_persistent_data=True
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.54,.48,.442)
    bpy.ops.mesh.primitive_plane_add(size=1700,location=(0,0,-.013))
    bg=bpy.data.materials.new('Limestone')
    bg.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.51,.449,.392,1)
    bpy.context.object.data.materials.append(bg)
    for p,w,r,c in [((-32,-45,60),39600,37,(1,.82,.67)),((39,-28,36),21300,31,(.68,.83,1)),((14,26,54),49700,24,(1,.88,.67))]:
        bpy.ops.object.light_add(type='AREA',location=p)
        l=bpy.context.object
        l.data.energy=w
        l.data.size=r
        l.data.color=c
        l.rotation_euler=(V((0,0,17))-l.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    def shot(name,a,e,size,focus,w,h):
        a*=pi/180
        e*=pi/180
        cam.location=V(focus)+V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*120
        cam.rotation_euler=(V(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=size
        sc.render.resolution_x=w
        sc.render.resolution_y=h
        sc.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
    shot('Dorfalter',34,16,39,(0,-2,15.3),737,870)
    shot('Ruecken',139,19,40,(0,-1.7,16),608,706)
    shot('Gesicht',12,9,19.5,(0,-4,25.08),804,638)
    shot('Seite',-75,13,39,(0,-2,15.8),602,712)
    shot('Editor',45,30,39,(-1,-2,15),584,668)


if __name__=='__main__':
    out.mkdir(exist_ok=True,parents=True)
    game.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpt.start()
    head()
    clothing()
    boots()
    arms()
    scale=target_height()/max(v.z for v in sculpt.mesh.coords)
    man=finish('Old man',scale)
    bpy.context.view_layer.objects.active=man
    verify_standing_height(man)
    staff()
    cane=finish('Walking stick',scale)
    assert abs(min(v.co.z for v in cane.data.vertices))<.0001
    bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',use_selection=True,
        export_animations=False,export_vertex_color='NONE',export_image_format='AUTO')
    print(file,file.stat().st_size,'bytes',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'OldMan.blend'),compress=True)
    if '--preview' in sys.argv:
        preview()


"""Room 592. Western ridge, cave mouth and the continuous plateau rim.
The local room grid runs east/south. A cell is 16 units, town square z=64.
Blender +Y is north. Keep placement relative to the same origin in both GLBs.
"""
from pathlib import Path
from math import sin,cos,tau,pi,sqrt
from random import Random
import os,json,sys
import bpy
import numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'lib')]
import roomdata as rd
import massan_homes as home
import massan_bank as bank
import massan_rock as rock

ORIGIN=V((256,-304,0))
WEST,EAST,NORTH,SOUTH=-64,480,32,592
OUT=home.ASSETS/'massan_square'
FLOOR=64


def load():
    global room,floors,groups,cells
    rom=os.path.expanduser(os.environ.get('R_ROM','~/Documents/NonSteamGames/landstalker/landstalker.md'))
    room=rd.classify(rd.load(rom,592))
    groups={p:g for g in room['groups'] for p in g['cells']}
    cells=room['cells']
    floors={}
    for p,c in cells.items():
        g=groups.get(p,{})
        if g.get('cls') in ('cliff','cave'):
            continue
        h=g['base'] if 'obj' in g or g.get('cls') in ('tower','house') else c['h']
        if p in room['statues']:
            h=min(cells[p[0]+i,p[1]+j]['h'] for i,j in rd.N4)
        floors[p]=FLOOR+16*h
    assert {(3,21),(3,22),(21,37),(22,37)}<=set(room['doors'])
    assert all(floors[x,y]==FLOOR for x in (21,22) for y in range(32,39))


def init(far):
    global mesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rock.far=far
    home.materials=[rock.paint(soil=True)]
    mesh=rock.mesh=home.Surface()
    rock.shades=[]
    rock.foliage=set()
    rock.caps=set()


def export(name):
    # Project each face along its dominant normal. An entire tile of stone
    # repeats in both directions, independently of the moss and soil atlas.
    from mathutils.geometry import normal
    stone=len(home.materials)
    home.materials.append(rock.paint(stone_only=True))
    start=0
    for i,face in enumerate(mesh.f):
        if mesh.m[i]==0 and i not in rock.foliage and i not in rock.caps:
            points=[mesh.v[k] for k in face]
            n=normal(points)
            axis=max(range(3),key=lambda j:abs(n[j]))
            a,b=((1,2),(0,2),(0,1))[axis]
            mesh.m[i]=stone
            mesh.uv[start:start+len(face)]=[(p[a]/62,p[b]/62) for p in points]
        start+=len(face)
    obj=rock.finish(name)
    obj.data.transform(Matrix.Translation(-ORIGIN))
    obj.data.update()
    rock.export(obj,name)


def turf():
    # Blend locally painted dirt and turf using the classified ground cells.
    n=512 if rock.far else 1024
    rng=np.random.default_rng(952)
    v,u=np.mgrid[:n,:n].astype('f')/n
    x,y=u*576-80,640-v*624
    def interp(field,x,y):
        a,b=np.floor(y).astype(int),np.floor(x).astype(int)
        h,w=field.shape
        i,j=y-a,x-b
        i,j=i*i*(3-2*i),j*j*(3-2*j)
        return sum(field[(a+r)%h,(b+s)%w]*abs(1-r-i)*abs(1-s-j)
                   for r in (0,1) for s in (0,1))
    def noise(h,w):
        return interp(rng.standard_normal((h,w),dtype='f'),u*w,v*h)
    field=np.zeros((42,40),dtype='f')
    for (i,j),c in cells.items():
        if (i,j) in floors:
            field[j,i]=float(c['kind']=='dirt')
    # Continue the four-cell approach to the two-cell exit.
    field[39:41,21:23]=1
    field[21:23,1:4]=1
    m=interp(field,x/16-.5,y/16-.5)
    grain=rng.standard_normal(x.shape,dtype='f')*.043
    brush=noise(64,68)*.059+noise(185,230)*.042+grain
    t=np.clip((m-.5+brush+.046*noise(440,473))/.26+.5,0,1)
    grass=(1+brush+noise(35,26)*.073+noise(266,377)*.071)*(.99+.072*np.sin(x*.068+y*.023))
    dirt=1+brush*.59+noise(37,69)*.049+noise(302,196)*.035+grain*.42
    pixels=np.ones((n,n,4),dtype='f')
    for i,(a,b) in enumerate(zip((.323,.498,.175),(.745,.505,.257))):
        pixels[:,:,i]=a*grass*(1-t)+b*dirt*t
    # Darken the actual floor into the recess, without a second ground plane.
    inside=np.clip((52-x)/30,0,1)*np.clip((21-np.abs(y-352))/4,0,1)
    pixels[:,:,:3]*=(1-.96*inside*inside*(3-2*inside))[:,:,None]
    mat=home.pigment('Village ground','ffffff',rough=.94)
    im=bpy.data.images.new('Village paths',n,n,alpha=False)
    im.pixels.foreach_set(pixels.clip(0,1).ravel())
    im.pack()
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.location=(-530,150)
    tree.links.new(tex.outputs['Color'],tree.nodes['Principled BSDF'].inputs['Base Color'])
    return mat


def ground(x,y):
    # Flat apron under the west ridge. Its visible front meets the room grid.
    if x>=21 and y==15:
        return (96,64)
    if x>=21 and y==16:
        return (64,64)
    h=floors.get((x,y),96 if y<13 else 80 if y<15 else 64)
    return (h,h)


def deck():
    cache={}
    def point(x,y,h):
        if y==SOUTH:
            y+=bank.extension(x-352)
        k=(x,y,h)
        if k not in cache:
            cache[k]=rock.loop([V((x,-y,h))],1)[0]
        return cache[k]
    def side(a,b,c,d):
        # The two sides of a height change may meet in a single corner.
        ids=list(dict.fromkeys((a,b,c,d)))
        if len(ids)>2:
            mesh.face(ids,0)
    tiles={}
    for j in range(2,37):
        for i in range(-4,30):
            h,l=ground(i,j)
            x,y=i*16,j*16
            a,b,c,d=point(x,y,h),point(x+16,y,h),point(x+16,y+16,l),point(x,y+16,l)
            tiles[i,j]=(a,b,c,d)
            if h!=l:
                mesh.face((a,d,c,b),0)
            else:
                mesh.face((a,d,c,b),1,[((mesh.v[k].x+80)/576,(640+mesh.v[k].y)/624) for k in (a,d,c,b)])
            if (i-1,j) in tiles:
                p=tiles[i-1,j]
                side(a,d,p[2],p[1])
            if (i,j-1) in tiles:
                p=tiles[i,j-1]
                side(a,b,p[2],p[3])
    return tiles


def rim(tiles):
    # An unbroken loop all the way around the town. Corners share vertices.
    edge=[]
    for i in range(-4,30):
        edge.append(tiles[i,2][0])
    for j in range(2,37):
        edge.append(tiles[29,j][1])
    for i in range(29,-5,-1):
        edge.append(tiles[i,36][2])
    for j in range(36,1,-1):
        edge.append(tiles[-4,j][3])
    contour=[]
    outer=[]
    for i,k in enumerate(edge):
        a,b=mesh.v[k],mesh.v[edge[(i+1)%len(edge)]]
        nx=-1 if a.x==WEST else 1 if a.x==EAST else 0
        ny=1 if a.y==-NORTH else -1 if a.y<=-SOUTH else 0
        count=2 if rock.far else 4
        for j in range(count):
            p=a.lerp(b,j/count)
            if not j:
                contour.append(k)
            else:
                contour.append(rock.loop([p],1)[0])
            outer.append(V((nx if not j or a.x==b.x else 0,
                            ny if not j or (a.y==b.y or p.y<=-SOUTH) else 0,0)))
    last=contour
    n=len(contour)
    for depth,reach,k,shade,layer in [
         (1.05,1.77,.31,1,(.905,.859)),(3.3,1.95,.72,.81,(.859,.806)),
         (4.6,.68,.77,.56,(.806,.766)),(7,.2,.91,.7,(.567,.59)),
         (13,2.4,1.49,.89,(.59,.639)),(19,3.8,2.55,.65,(.639,.681)),
         (23,5.9,2.8,.73,None),(43,13.4,3.5,.74,None),(64,bank.RUN,0,.54,None)]:
        pts=[]
        for j,idx in enumerate(contour):
            p=mesh.v[idx]
            t=p.x*.175-p.y*.117
            wave=sin(t)+.54*cos(2*t)+.3*sin(4*t)
            drop=depth+max(0,(depth-23)/41)*(p.z-FLOOR)
            r=reach+(drop-depth)*bank.RUN/64
            pts.append(p+outer[j]*r-V((0,0,drop-k*wave)))
        row=rock.loop(pts,shade)
        for j in range(n):
            l=(j+1)%n
            ids=(last[j],row[j],row[l],last[l])
            if layer:
                lo,hi=layer
                u,v=j*4/43,(j+1)*4/43
                rock.foliage.add(len(mesh.f))
                mesh.face(ids,0,[(u,lo),(u,hi),(v,hi),(v,lo)])
            else:
                mesh.face(ids,0)
        last=row
    mid=rock.loop([V((220,-300,0))],.53)[0]
    for j in range(n):
        mesh.face((mid,last[j-1],last[j]),0)

def spurs():
    # Keep these asymmetric, in particular on the long runs east of the village.
    start=len(mesh.v)
    bank.spurs()
    shift=V((352,-592,0))
    for i in range(start):
        mesh.v[i]-=shift
    bank.growth()
    for p in mesh.v:
        p+=shift
    rng=Random(601)
    def bed(x,y,h,w,d,lean,seed,green=False):
        rock.ledge(x,-y,0,h,w,d,lean,(-.12,.09),seed,.84,
                   (1.45,.88) if green else None)
    for i,x in enumerate(range(-48,220,32)):
        h=rng.uniform(29,53)
        bed(x,596,h,21,11,(0,h*.32),66+i,i in (2,6))
    for i,y in enumerate(range(47,592,33)):
        h=rng.uniform(33,54)+(29 if y<239 else 0)
        bed(484,y,h,12,23,(-h*.33,2),191+i,i%4==1)
        if i%3==0:
            bed(501,y+8,19,10,16,(-6,2),266+i,True)
    # Back and reverse sides are visible in a free orbit.
    for i,x in enumerate(range(-44,479,44)):
        bed(x,24,52+19*sin(.23*i+1),28,13,(0,-18),317+i,i%4==2)
    for i,y in enumerate(range(58,590,44)):
        bed(-69,y,45+13*cos(i),12,27,(16,0),377+i,i%4==0)
    # The short bank behind B drops one terrace before the row of pines.
    for i,x in enumerate((349,369,391,417,446,466)):
        rock.ledge(x,-241,62,90-i%3,14 if i else 9,5,(0,9),(.08,.14),82+i,.88,
                   (2,.76) if i in (0,3) else None)
    # Project small runners on each exposed side in local coordinates.
    for shift,angle,runners in [
            (V((64,-592,0)),0,[(26,62,8,2),(22,62,6,0),(89,62,9,1),(125,62,7,3)]),
            (V((480,-320,0)),pi/2,[(-192,62,9,1),(-189,62,5,0),(-70,62,7,2),
                                  (37,62,12,2),(40,62,6,3),(146,94,10,1)])]:
        runners_on_wall(shift,angle,runners)


def runners_on_wall(shift,angle,runners):
    rot=Matrix.Rotation(angle,3,'Z')
    inv=rot.transposed()
    vertices=mesh.v
    count=len(vertices)
    mesh.v=[inv@(p-shift) for p in vertices]
    rock.trailers(runners)
    vertices.extend([rot@p+shift for p in mesh.v[count:]])
    mesh.v=vertices


def ridge():
    # Keep the mountain against the irregular western boundary. Cross sections
    # use a vertical foot, an incline and a receding, fully modelled back.
    ys=sorted(set(range(32,593,16))|{320,328,336,344,352,360,368,376,384,592})
    shoulder=[(32,165),(152,170),(192,159),(208,64),(316,61),(336,48),
              (368,48),(392,62),(432,64),(464,77),(496,88),(512,109),(528,135),(592,144)]
    def at(y):
        return float(np.interp(y,*zip(*shoulder)))
    rows=[]
    for y in ys:
        # Keep the full mouth at floor height. No solid ever crosses the tunnel.
        x=at(y)
        cave=336<=y<=368
        ht=min(176,143+16*sin(y*.039)+8*cos(y*.083)+(18 if y<180 else 0))
        w=sin(y*.17)
        if y>=528:
            ht-=.52*(y-528)
        r=x-14 if not cave else 43
        rings=[(x,0),(x if cave else x-4,34),(r if not cave else 40,46),
               (x*.57,ht*.55),(-8+6*w,ht*.86),(-33+4*w,ht),
               (-54+3*w,ht*.85),(-62,ht*.48),(-62,0)]
        ids=rock.loop([V((u,-y,FLOOR+z)) for u,z in rings],.76)
        if rows:
            a=rows[-1]
            for i in range(len(ids)-1):
                if i==0 and 336<y<=368:
                    continue
                mesh.face((a[i],ids[i],ids[i+1],a[i+1]),0)
        if y in (32,592):
            mesh.face(ids,0)
        rows.append(ids)
    # The gap spans two door cells. A dark receding passage ends inside the
    # ridge. The arched stone lip is a continuous opening, clear at its centre.
    ends=[rows[ys.index(y)] for y in (336,344,352,360,368)]
    mouth=[ends[0][0]]+[r[1] for r in ends]+[ends[-1][0]]
    farrow=rock.loop([mesh.v[i]-V((32,0,0)) for i in mouth],.007)
    # Match the floor falloff in the walls. A tiny strip also works in
    # viewers where ambient light fills the whole tunnel.
    dark=len(home.materials)
    mat=home.pigment('Cave depths','ffffff',rough=1)
    home.materials.append(mat)
    curve=np.linspace(0,1,64,dtype='f')
    shade=.042+.36*curve*curve*(3-2*curve)
    strip=np.ones((4,64,4),dtype='f')
    strip[:,:,:3]=shade[None,:,None]*np.array([.99,.89,.82])
    im=bpy.data.images.new('Tunnel depth',64,4,alpha=False)
    im.pixels.foreach_set(strip.ravel())
    im.pack()
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tex.extension='EXTEND'
    tree.links.new(tex.outputs['Color'],tree.nodes['Principled BSDF'].inputs['Base Color'])
    for i in range(len(mouth)-1):
        ids=(mouth[i],mouth[i+1],farrow[i+1],farrow[i])
        mesh.face(ids,dark,[(.98,.2),(.98,.8),(.02,.8),(.02,.2)])
    mesh.face(farrow,dark,[(.02,.5)]*len(farrow))
    # Chiselled roof, darker inner bevel and irregular outer rim.
    arc=[(-16,0),(-16,19),(-14.6,28),(-10,33),(-4,35),(3,35.6),
         (10,33.1),(14.6,28),(16,19),(16,0)]
    previous=None
    for radius,x,tint in [(0,33,.11),(0,48,.46),(1,52,.71),(5,54,.96),(10,48,.82),(12,36,.58)]:
        pts=[]
        for i,(l,h) in enumerate(arc):
            f=radius*(1+.11*sin(i*8.34))
            pts.append(V((x+1.3*cos(4*i),-352-l-f*l/16,FLOOR+h+f*min(h/33,1))))
        row=rock.loop(pts,tint)
        if previous:
            for i in range(len(arc)-1):
                mesh.face((previous[i],previous[i+1],row[i+1],row[i]),0)
        previous=row


def mountain():
    ridge()
    # Broad masses interlock across the back ridge. Anchor the visible toes
    # behind the walkable boundary and vary the cut plane at each shoulder.
    def crag(x,y,h,w,d,dx,dy,seed,green=False,foot=-2):
        rock.ledge(x,-y,FLOOR+foot,FLOOR+h,w,d,(-dx,dy),
                   (-.12,.17*cos(seed)),seed,.82+.12*sin(seed),
                   (seed*.23,.91) if green else None)
    for i,y in enumerate(range(61,590,53)):
        h=156+18*cos(i*1.35)-(26 if y>528 else 0)
        crag(-26,y,h,31,34,-8 if y==379 else 8,1,289+i,i in (1,4,7,9))
    # High northwest shoulder above C, D and the tower.
    for i,y in enumerate((58,104,151,179)):
        crag(40,y,151-6*i,54,34,34,0,210+i,i in (1,3))
        crag(110,y,92+14*sin(i*2),28,29,25,0,43+i,i in (0,2))
    for i,x in enumerate((71,107,141)):
        crag(x,193,78-6*i,23,13,5,1,61+i,i!=1)
    # Faces beside the cave, plus the rock lintel over it.
    for i,y in enumerate((219,259,296,408,447,492)):
        crag(6,y,99+17*sin(i*1.6),28,28,21,0,93+i,i%2==0)
        crag(38 if y<440 else 53,y,53+14*cos(i*2),13,23,7,0,35+i,i%3!=0)
    crag(14,348,118,29,42,4,0,109,True,43)
    crag(32,354,70,15,28,5,0,133,True,43)
    for i,y in enumerate((317,388)):
        crag(42,y,52+i*7,15,14,0,0,68+i,True)
        crag(55,y,23,7,8,0,0,74+i)
    for i,y in enumerate((529,568)):
        crag(32,y,112-i*13,36,29,24,0,186+i,True)
        crag(79,y,75-i*11,25,23,14,1,151+i,i==0)
        crag(119,y,42-i*10,16,21,9,0,62+i,i==1)
    for i,(x,y) in enumerate([(58,275),(58,293),(56,308),(61,396),(62,403),
                              (64,456),(78,480),(130,535),(143,567)]):
        crag(x,y,7+2*sin(4*i),4,5,1,0,431+i)

    runners_on_wall(V((58,-352,FLOOR)),pi/2,
                    [(10,67,9,.5),(13,67,6,1.1),(16,67,4,1.7),
                     (-43,55,9,2),(-40,55,6,1),(57,50,8,2),(60,50,6,.5)])


def layout():
    # Keep the dressing separate. Anchors use the same local game units as
    # the terrain. The resulting room-derived file only lives in local assets.
    items=[]
    def place(name,x,y,z,yaw=0):
        items.append([name,round(x-256,3),round(y-304,3),round(z,3),yaw])
    for key,x,y,z in [('A',328,472,0),('B',584,520,0),('C',408,320,32),
                      ('D',408,384,32),('E',552,288,32),('F',552,360,32),('G',408,256,32)]:
        place('Massan_'+key,x-192,y-192,64+z)
    place('Bear',248,408,64)
    place('Nigel',112,356,64,-32)
    for (x,y),g in groups.items():
        p=x,y
        kind=g.get('obj',{}).get(p)
        if kind=='bush':
            place('Shrub',16*x+8,16*y+8,floors[p],90*((x+2*y)%4))
        elif kind=='pine' and (x+y)%2==0:
            place('Pine',16*x+8,16*y+8,floors[p],(x*171+y*47)%360)
    for x in range(11,30):
        kind={19:'FenceEndR',24:'FenceEndL',29:'FenceCorner'}.get(x,'FenceB' if x%2 else 'Fence')
        if x not in range(20,24):
            place(kind,x*16+8,520,64)
    for y in range(2,32):
        h=96 if y<=15 else 64
        place('FenceB' if y%2 else 'Fence',472,y*16+8,h,90)
    for x in range(12,29):
        if x not in range(16,20):
            place('FenceB' if x%2 else 'Fence',x*16+8,40,96,180)
    for x in range(350,469,22):
        place('Pine',x,263,64,x%90)
    tree=BVHTree.FromPolygons(mesh.v,mesh.f)
    for x,y in [(-24,117),(42,181),(15,259),(15,344),(-14,395),(41,525),(80,565),(117,572)]:
        hit=tree.ray_cast(V((x,-y,340)),V((0,0,-1)),310)[0]
        if hit:
            place('Pine',x,y,hit.z-1.6,(x+y)%360)
    (OUT/'MassanTerrain.json').write_text(json.dumps(items))


if __name__=='__main__':
    load()
    init(False)
    home.materials.append(turf())
    rim(deck())
    spurs()
    export('MassanPlateau')
    init(False)
    mountain()
    layout()
    export('MassanRidge')

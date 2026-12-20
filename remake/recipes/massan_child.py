"""Child proportions and costume details for the two village palettes.
The common bear recipe supplies materials, mesh builders, skinning and export.
"""
from math import sin, cos, pi


def sculpt_cub(ball, lock, lathe, sweep):
    # A full forehead with the eyes a little below the head's centre.
    lathe('russet', [
        (22.23,1.1,1.3,-1),(22.68,4.13,4.11,-1.23),
        (23.84,6.51,6.33,-1.35),(25.91,8.35,7.23,-1.24),
        (28.46,9.21,8.15,-1.14),(31.53,9.43,8.45,-1.01),
        (34.68,9.22,8.25,-.65),(37.36,8.13,7.51,-.33),
        (39.51,6.27,5.86,-.14),(40.71,4.33,4.13,0),
        (41.19,1.35,1.24,0)], 56)
    ball('mane',(0,2.77,31.72),(9.05,7.42,8.68),n=40,m=22)
    for s in (-1,1):
        # Rounded ears with a rolled rim. Slightly tilted outwards.
        for c,x,y,z,w,d,h in [
                ('mane',8.37,-.43,36.56,3.38,1.74,3.42),
                ('copper',8.63,-1.16,36.84,3.19,1.44,3.17),
                ('brow',8.98,-2.16,36.86,2.46,.86,2.42),
                ('ear',9.05,-2.39,36.71,2.19,.79,2.12)]:
            ball(c,(s*x,y,z),(w,d,h),(0,s*.27,s*.46),28,16)
        lock('sand',(s*7.82,-3.47,35.42),(s*9.52,-3.41,35.27),
             (s*10.36,-2.82,36.37),.81,.63)
        # Cheek patches meeting the muzzle. Keep the chin free of the adult ruff.
        ball('sand',(s*4.68,-6.45,27.68),(3.75,1.96,2.56),(.16,-s*.18,s*.69),28,16)
        lock('copper',(s*6.53,-5.27,31.01),(s*8.95,-5.34,29.24),
             (s*10.42,-2.53,29.44),1.54,.73,(s*.64,-1,0))
        lock('sand',(s*5.38,-6.42,28.46),(s*8.19,-5.39,26.8),
             (s*9.55,-3.6,27.24),1.45,.74,(s*.62,-1,0))
        # Round, chestnut eyes. Soft eyebrows and a single reflected light.
        for c,x,y,z,r in [
                ('brow',4.04,-8.56,31.32,(2.21,.66,2.35)),
                ('white',4.04,-8.72,31.27,(2.04,.78,2.19)),
                ('iris',3.91,-9.27,31.29,(1.54,.61,1.94)),
                ('eye',3.84,-9.61,31.35,(1.151,.48,1.59))]:
            ball(c,(s*x,y,z),r,(0,0,s*.415),28,18)
        ball('glint',(s*3.77-.28,-10.046,32.01),(.285,.138,.311),n=16,m=9)
        lock('brow',(s*1.94,-8.83,34.78+.17*s),(s*4.13,-9.44,36.11),
             (s*6.55,-6.44,34.29),.412,.66)
    ball('sand',(0,-7.08,26.5),(5.24,3.2,3.26),n=32,m=18)
    ball('cream',(0,-8.94,26.39),(4.18,2.38,2.05),n=36,m=18)
    ball('copper',(0,-9,29.46),(2.81,1.7,2.32))
    for s in (-1,1):
        ball('cream',(s*1.95,-9.61,28.02),(3.14,2.28,2.26),
             (0,-s*.081,s*.18),32,18)
        for i in range(3):
            ball('amber',(s*(2.45+.57*i),-11.91+.178*i,28.11-.49*(i%2)),
                 (.134,.116,.131),n=12,m=7)
    smile=[(x,-11.39+.079*x*x,25.69+.065*x*x) for x in (-4,-3.6,-2.9,-2,-1,0,1,2,2.9,3.6,4)]
    sweep('brow',smile,[.015,.145,.154,.152,.145,.134,.145,.152,.154,.145,.015],.96)
    lathe('nose',[(27.86,.24,.21,-11.51),(28.26,1.01,.81,-11.58),
                  (29.16,2.17,1.29,-11.32),(29.94,2.24,1.27,-11.21),
                  (30.35,1.69,1.08,-11.05),(30.54,.62,.56,-10.9)],32)
    for s in (-1,1):
        ball('eye',(s*1.18,-12.29,29.27),(.413,.232,.26),(.14,s*.43,s*.37))
    # Ragged cropped mane with staggered tips across the nape.
    for layer in (0,1):
        for i in range(-4,5):
            angle=(i+.28*layer)*pi/8.35
            x,y=sin(angle),cos(angle)
            z=4.36*layer+.67*sin(i*3.77)
            c=('russet','mane','copper','russet')[(i+2*layer)%4]
            sweep(c,[(x*r+y*offset,1.68+y*r-x*offset,h+z) for r,h,offset in [
                (3.17,36.11,-1),(6.33,34.96,-.76),(8.56,32.87,-.46),
                (9.13,30.25,.25),(9.04,28.11,1.11),(9.11,26.5,1.77),
                (9.37,25.61,1.95)]],
                [.14,1.86,2.42,2.43,1.71,.75,.03],.68,(x,y,0),16)
    # A tousled tuft swept away from the face.
    ball('russet',(0,.44,38.52),(6.14,6.29,3.11),n=28,m=14)
    lock('russet',(-3.18,-.78,39.16),(1.05,1.9,43.72),
         (5,5.7,38.85),2.87,.61,(0,0,1))
    lock('copper',(-3.75,-4.43,37.18),(-1.97,-7.67,43.53),
         (3.93,.89,43.7),3.14,.73,(0,-1,.52))
    lock('light',(-2.04,-5.82,37.67),(-.19,-7.83,42.51),
         (3.28,-2.12,42.09),1.81,.72,(0,-1,.4))
    lock('copper',(-1.07,-5.9,39.14),(-4.33,-8.37,39.84),
         (-6.2,-4.54,36.17),1.98,.61,(0,-1,.54))
    lock('russet',(-1.66,-6.43,38.76),(-3.18,-9.52,37.73),
         (-2.21,-8.54,35.91),1.46,.66)
    lock('copper',(1.43,-4.76,38.27),(5.04,-7.28,40.93),
         (7.55,-2.41,37.6),2.18,.66,(0,-1,.51))


def child_arm(p,region,arms):
    if not isinstance(region,str) or not region.startswith(('Upper.', 'Fore.', 'Paw.')):
        return p
    shoulder,elbow,paw=arms[region[-2:]]
    if region.startswith('Paw.'):
        return paw+(p-paw)*.88
    a,b=(shoulder,elbow) if region.startswith('Upper.') else (elbow,paw)
    axis=(b-a).normalized()
    delta=p-a
    return a+.855*delta+.145*axis.dot(delta)*axis


def belt(lathe,ball):
    # Plain woven band and a single small wooden toggle.
    lathe('sash',[(13,7.54,6.82,-.17),(13.17,7.97,7.13,-.17),
                  (13.39,8,7.17,-.17),(14.91,7.97,7.12,-.17),
                  (15.13,7.92,7.09,-.17),(15.26,7.51,6.81,-.17)],
          60,bands=['belt','belt','sash','belt','belt'])
    ball('belt',(0,-7.34,14.18),(1.54,.37,1.15))
    ball('amber',(0,-7.65,14.18),(1.19,.32,.82))
    for s in (-1,1):
        ball('flax',(s*.38,-7.957,14.18),(.135,.095,.152),n=12,m=8)

"""Sculpt for the two adult bear women. Use the mesh builders in massan_bear01."""
from math import sin, cos, pi


def sculpt_face(ball, lock, lathe, sweep):
    # The ears and skull are shared. Softer cheek fur, a short chin and a curved smile.
    for s in (-1, 1):
        ball('sand', (s*3.68, -5.42, 27.1), (2.86, 1.59, 1.86), (.11, -.23*s, s*.59), 32, 18)
        lock('cream', (s*2.35, -6.86, 26.65), (s*5.36, -6.72, 25.89),
             (s*6.66, -4.13, 26.45), 1.25, .75)
        lock('sand', (s*4.77, -4.85, 28.46), (s*6.84, -5.05, 27.41),
             (s*7.54, -3.27, 27.82), .96, .65)
        # A low arch above the eye, with a tapered, upswept outer corner.
        for c, x, y, z, r in (
                ('brow', 3.26, -6.98, 30.32, (1.73, .49, 1.52)),
                ('white', 3.27, -7.12, 30.24, (1.59, .54, 1.39)),
                ('iris', 3.15, -7.55, 30.25, (1.05, .39, 1.23)),
                ('eye', 3.14, -7.75, 30.31, (.74, .33, .95))):
            ball(c, (s*x, y, z), r, (0, -s*.12, s*.43), 28, 16)
        ball('glint', (s*3.03-.17, -8.047, 30.77), (.201, .12, .213), n=14, m=9)
        ball('glint', (s*3.12+.32, -8.008, 29.99), (.085, .06, .09), n=12, m=7)
        sweep('brow', [(s*x,y,z) for x,y,z in [
            (1.49,-7.33,32.43), (1.7,-7.36,32.63), (2.43,-7.25,33.01),
            (3.3,-6.93,33.22), (4.05,-6.46,33.19), (4.62,-5.95,33.05),
            (5.17,-5.48,32.73)]], [.035,.2,.3,.28,.21,.115,.01], .72)
        sweep('eye', [(s*x,y,z) for x,y,z in [
            (1.77,-7.62,30.77), (2.18,-7.67,31.29), (2.76,-7.54,31.63),
            (3.47,-7.25,31.76), (4.18,-6.97,31.65), (4.69,-6.67,31.31),
            (5.05,-6.36,31.32), (5.57,-5.98,31.7)]],
            [.025,.09,.16,.19,.23,.22,.14,.012], .83)
        lock('eye', (s*4.37,-6.81,30.96), (s*4.97,-6.62,30.85),
             (s*5.37,-6.17,31.13), .126, .88)
    ball('sand', (0,-6.06,25.39), (4.14,2.52,2.13), n=36)
    ball('cream', (0,-7.52,25.91), (3.66,2.02,1.56), n=36)
    ball('copper', (0,-7.38,28.28), (2.23,1.29,1.96))
    for s in (-1,1):
        ball('cream',(s*1.52,-8,27.28),(2.62,1.89,1.83),(0,-s*.12,s*.15),32,18)
        for i in range(3):
            ball('amber',(s*(1.97+.54*i), -9.858+.164*i, 27.23-.31*(i%2)),
                 (.099,.115,.104), n=10, m=6)
    points = [(x,-9.6+.087*x*x,25.61+.063*x*x) for x in (-3.46,-3,-2,-1,0,1,2,3,3.46)]
    sweep('brow', points, [.014,.107,.117,.123,.127,.123,.117,.107,.014], .94)
    lathe('nose', [(27.43,.17,.19,-9.71),(27.71,.89,.66,-9.76),(28.41,1.63,.98,-9.59),
                   (28.94,1.64,.98,-9.48),(29.27,1.29,.89,-9.37),(29.41,.63,.54,-9.29)],32)
    for s in (-1,1):
        ball('eye',(s*.91,-10.33,28.45),(.313,.16,.185),(.12,s*.46,s*.31))

    # Layered locks following the back of the head and curling in at the nape.
    for i in range(-4,5):
        a = i*pi/8.4
        x,y = sin(a),cos(a)
        tone = ('russet','copper','russet','mane')[i%4]
        sweep(tone, [(x*r+drift, 1.44+y*r,z) for r,drift,z in [
            (2,0,36.73),(4.5,-.05,36.32),(6.1,-.28,34.35),
            (7,-.36,31.63),(7.28,-.04,28.58),(7.12,.47,25.77),
            (6.91,.54,23.91+.28*abs(i)),(6.23,.14,22.07+.45*abs(i)),
            (5.49,-.53,21.52+.49*abs(i))]],
            [.1,1.26,1.83,2.04,2.02,1.81,1.42,.77,.03], .68,(x,y,0),18)
    # A shorter overlapping layer sweeps across the nape.
    for i in range(-3,4):
        a = i*.403
        x,y = sin(a),cos(a)
        shade = ('russet','copper','russet','copper')[i%4]
        tips = .64*cos(i*2.7)+.4*abs(i)
        sweep(shade,[(x*r+y*offset,1.3+y*r-x*offset,z) for r,offset,z in [
            (2,-1.3,38.04),(4,-1.26,37.88),(6.1,-.95,36.39),
            (7.53,-.42,34.03),(8.44,.26,31.72),(8.53,1.26,29.3+tips*.3),
            (8.11,2.1,27.23+tips*.8),(7.81,2.37,26.35+tips)]],
            [.13,1.28,1.76,2,2.09,1.53,.61,.03],.54,(x,y,0),18)
    for s in (-1,1):
        sweep('copper',[(s*x,y,z) for x,y,z in [
            (5.4,-3.18,33.56),(6.33,-3.34,32.16),(6.98,-3.48,30.65),
            (7.4,-3.32,28.95),(7.68,-2.81,27.18),(7.3,-2.23,25.65),
            (6.67,-2.66,24.42),(6.48,-3.11,24.29)]],
            [.16,.77,1.08,1.25,1.37,1.15,.42,.025],.65,(s*.75,-1,0),16)
    # Off-centre part and soft wave framing the forehead.
    ball('russet', (0,.58,35.28), (6.17,6.13,3.97), n=36, m=22)
    for c, shift, w in [('russet',1.64,1.29),('copper',.35,1.58),('light',-.85,1.08)]:
        sweep(c,[(x,y+shift,z+.36*shift) for x,y,z in [
            (3.27,-1.3,36.52),(2.63,-2.91,37.41),(1.24,-4.41,37.93),
            (-.63,-5.32,37.42),(-2.39,-5.77,36.14),(-4.16,-5.42,34.91),
            (-5.85,-4.14,34.1),(-6.87,-2.87,34.47)]],
            [w*f for f in (.1,.86,1.18,1.28,1.18,.82,.39,.01)],.79,(0,-1,.49),18)
    lock('copper',(1.83,-3.49,37.26),(5.07,-5.75,36.38),(6.65,-2.81,33.79),1.83,.77)
    lock('light',(1.85,-4.63,36.97),(3.61,-6.66,35.67),(5.89,-4.33,34.33),.92,.76)
    lock('copper',(-2.27,-.8,37.04),(-.28,-1.55,41.72),(3.74,2.53,39.65),1.91,.76,(0,-1,.5))
    lock('light',(-1.73,-1.51,37.7),(-1.32,-3,40.31),(1.46,-.38,40.14),.98,.65,(0,-1,.47))

def fit_woman(p, region, arms):
    """Fit the dress, its trim and the silhouette to the same proportions."""
    from mathutils import Vector
    x,y,z = p
    if region == 'Head':
        return Vector((x*(.933-.105*max(0,min(1,(29-z)/5))), y*.961, z))
    if region == 'Dress' or region in ('Chest','Hips'):
        profile = [(6,1.05,1.01),(9.7,1.027,1.019),(11,.99,.99),(13.28,.855,.886),
                   (14.98,.827,.875),(16.4,.849,.918),(18.66,.899,.996),
                   (20.36,.898,.982),(22.91,.891,.91),(29,.86,.87)]
        for (lo,x0,y0),(hi,x1,y1) in zip(profile,profile[1:]):
            if z<=hi:
                u = max(0,(z-lo)/(hi-lo))
                return Vector((x*(x0+(x1-x0)*u), y*(y0+(y1-y0)*u), z))
    if isinstance(region,str) and region.startswith(('Upper.', 'Fore.', 'Paw.')):
        shoulder, elbow, paw = arms[region[-2:]]
        a,b = (shoulder,elbow) if region.startswith('Upper.') else (elbow,paw)
        axis = (b-a).normalized()
        k = .822 if region.startswith('Upper.') else .813
        if region.startswith('Paw.'):
            return paw + (p-paw)*.819
        delta = p-a
        return a + delta*k + axis*((1-k)*delta.dot(axis))
    if isinstance(region,str) and region.startswith('Foot.'):
        return Vector((x*.935,y*.929,z))
    return p

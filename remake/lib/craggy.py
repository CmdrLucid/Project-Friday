"""craggy.py - the rock and the lava of the original, painted anew in high resolution (2027-01-02, user: "nichts davon kommt der Originaltextur nahe" -> "dieser Ansatz sieht schon deutlich besser aus").
Read on the unrolled walls of the ROM pictures (tools/room_compare/walls.py) and on an upscale of a sample by Codex / Astra (local, never in git): rough stone made of thousands of small chips that lie over one another, in lumps 12 to 18 units wide
that lean to the right, lit from the upper left, deep hollows between them, a few pale points on the crests.  All areas draw the same wall, only the four colours differ.  Nothing here is taken from a picture of the game: only numbers.
Only numpy: also runs outside Blender.  Everything joins itself on all sides, 128 x 128 units, y runs down."""
import numpy as np
S, PX = 128, 8; N = S * PX
def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blur(h, r): f = np.fft.fftfreq(N) * PX; return np.real(np.fft.ifft2(np.fft.fft2(h) * np.exp(-2 * (np.pi * r) ** 2 * (f[None] ** 2 + f[:, None] ** 2))))
def noise(r, seed): n = blur(np.random.default_rng(seed).standard_normal((N, N)), r); return n / n.std()
def lumps(seed,r0,r1,n,long=1.45,lean=1.05):
    """nodules thrown over each other, each longer along a line that leans to the right (up), joins itself on all sides; y runs down"""
    g=np.random.default_rng(seed); H=np.zeros((N,N))
    for _ in range(n):
        r=g.uniform(r0,r1)*PX; x,y=g.uniform(0,N,2); a=lean+g.normal(0,.28); e=g.uniform(1.1,long); R=int(r*e*1.1)+2; i=np.arange(int(x)-R,int(x)+R+1); j=np.arange(int(y)-R,int(y)+R+1); dx,dy=np.meshgrid((i-x)/r,(j-y)/r); u=(dx*np.cos(a)-dy*np.sin(a))/e; v=(dx*np.sin(a)+dy*np.cos(a))*e**.5
        h=g.uniform(.55,1)*np.clip(1-np.abs(u)**2.2-np.abs(v)**2.2,0,1)**.6; I=np.ix_(j%N,i%N); H[I]=np.maximum(H[I],h)
    return H
def grain(seed,along,across,lean=.90):      # noise drawn out along a line that leans to the right, y runs down
    f=np.fft.fftfreq(N)*PX; FX,FY=np.meshgrid(f,f); u=FX*np.cos(lean)-FY*np.sin(lean); v=FX*np.sin(lean)+FY*np.cos(lean); g=np.random.default_rng(seed).standard_normal((N,N)); h=np.real(np.fft.ifft2(np.fft.fft2(g)*np.exp(-2*np.pi**2*((along*u)**2+(across*v)**2)))); return h/h.std()
def rock():
    A=lumps(1,6.5,9.5,120,1.35,.95); A=blur(A,.7); A=(A-A.mean())/A.std()
    mass=.80*A+.55*grain(12,3.0,1.7)+.55*grain(13,1.5,.85); mass-=.8*blur(mass,9.0); mass/=mass.std()
    gx=np.gradient(blur(mass,1.1),axis=1)*PX; gy=np.gradient(blur(mass,1.1),axis=0)*PX; lit=(.8*gy+.5*gx); lit/=lit.std()      # the sides that look up and left
    g=np.random.default_rng(41); T=np.zeros((N,N)); H=np.zeros((N,N)); yy=mass+.42*lit
    for r0,r1,n,own in ((2.2,3.4,3200,.30),(1.2,2.0,9000,.42),(.65,1.05,16000,.50)):          # chips of stone, laid over one another from the great to the small ones
        for _ in range(n):
            r=g.uniform(r0,r1)*PX; x,y=g.uniform(0,N,2); cx,cy=int(x)%N,int(y)%N; a=.90+g.normal(0,.30); R=int(r*1.8)+2; i=np.arange(int(x)-R,int(x)+R+1); j=np.arange(int(y)-R,int(y)+R+1); dx,dy=np.meshgrid((i-x)/r,(j-y)/r); u=(dx*np.cos(a)-dy*np.sin(a))/1.65; v=dx*np.sin(a)+dy*np.cos(a)
            w=np.arctan2(v,u); d=np.hypot(u,v)*(1+.13*np.cos(3*w+x)+.08*np.cos(5*w+y)); k=.88*(1-sm(d,.50,1.0)); I=np.ix_(j%N,i%N)
            val=yy[cy,cx]+g.normal(0,own)-.40*(dy*.8+dx*.5); T[I]=T[I]*(1-k)+val*k; H[I]=H[I]*(1-k)+(r/PX*.45+.25*mass[cy,cx]-.3*(dy*.8+dx*.5))*k
    q=np.linspace(0,100,401); t=np.interp(T,np.percentile(T,q),q/100)
    spots=np.zeros((N,N)); c=0          # a few pale points on the lit crests
    while c<260:
        x,y=g.integers(0,N,2)
        if t[y,x]<.90 or g.random()>.8: continue
        r=g.uniform(.28,.62)*PX; R=int(r*2)+1; I=np.ix_(np.arange(y-R,y+R+1)%N,np.arange(x-R,x+R+1)%N); dy,dx=np.mgrid[-R:R+1,-R:R+1]; a=g.uniform(.4,1.3); u=(dx*np.cos(a)-dy*np.sin(a))/1.4; v=dx*np.sin(a)+dy*np.cos(a); spots[I]=np.maximum(spots[I],1-sm(np.hypot(u,v)/r,.6,1.05)); c+=1
    return t, spots, 2.2 * blur(mass, .45) + 1.3 * H
WALL = {"mine": ((4, 32, 32), (8, 70, 40), (106, 106, 42), (186, 182, 128)), "lava": ((58, 6, 3), (140, 38, 32), (206, 102, 38), (236, 186, 136)), "moss_rock": ((6, 32, 34), (38, 72, 42), (106, 106, 72), (186, 186, 158)), "well_rock": ((6, 32, 34), (68, 70, 40), (74, 140, 106), (178, 204, 184)),
        "olive_rock": ((32, 34, 4), (66, 72, 28), (140, 138, 14), (206, 204, 120))}      # hollows, middle, lumps, points: the colours of the drawing
def colour(R, p):
    t, s, _ = R; d, m, l, w = [np.array(c, float) for c in WALL[p]]; X = (0, .10, .34, .62, .88, 1); C = (d * .70, d * .92, .45 * d + .55 * m, m * 1.04, .22 * m + .78 * l, l * 1.02)
    c = np.stack([np.interp(t, X, [q[i] for q in C]) for i in range(3)], -1); k = .55 * s[..., None]; return np.clip(c * (1 - k) + w * k, 0, 255)
def lava():
    g=np.random.default_rng(7); flow=.8*noise(2.6,31)+.5*noise(6,32); fx=np.gradient(flow,axis=1); fy=np.gradient(flow,axis=0); L=np.hypot(fx,fy)+1e-9; fx,fy=-fy/L,fx/L; k=np.zeros((N,N)); s=np.zeros((N,N)); dense=noise(7,33)
    c=0
    while c<760:
        x,y=g.uniform(0,N,2)
        if dense[int(y),int(x)]<g.normal(-.1,.9): continue
        c+=1; n=int(g.choice((3,9,20,38),p=(.26,.28,.28,.18))); w=g.uniform(.38,.95)*(.7 if n<5 else 1); way=g.choice((-1,1)); e=g.uniform(.55,1); hot=g.random()<.16
        for i in range(n):
            a,b=int(y)%N,int(x)%N; r=w*(.25+.75*np.sin(np.pi*(i+.6)/(n+.2)))*PX; R=int(r+2); I=np.ix_(np.arange(a-R,a+R+1)%N,np.arange(b-R,b+R+1)%N); dy,dx=np.mgrid[-R:R+1,-R:R+1]; z=e*(1-sm(np.hypot(dx,dy)/r,.45,1.05)); k[I]=np.maximum(k[I],z)
            if hot and abs(i-n/2)<max(1,n*.16): s[I]=np.maximum(s[I],1-sm(np.hypot(dx,dy)/r,.15,.8))
            x+=fx[a,b]*way*2.2; y+=fy[a,b]*way*2.2
    return blur(k,.06),blur(s,.06)
def lava_map():      # for the shader (godot/cavern.gd LAVA): red = the curled streaks, green = their hot points, blue = slow broad light and dark
    k, s = lava(); b = .5 + .18 * noise(9, 35); return np.clip(np.stack((k, s, b), -1), 0, 1) * 255
def height_map(R):      # 0 hollow .. 1 crest, for the depth of the walls in the shader (godot/cavern.gd rough_at)
    h = blur(R[2], .10); a, b = np.percentile(h, (1.5, 98.5)); return np.repeat(np.clip((h - a) / (b - a), 0, 1)[..., None], 3, -1) * 255

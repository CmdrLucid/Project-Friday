"""SOUNDS of Nigel's three transformations, reckoned here (nothing recorded, nothing of the original): may lie in git.
    ~/Project-Friday-Test/hdvenv/bin/python remake/recipes/forms_sounds.py [name ..]      -> forms_sounds/<name>.wav (mono, 16 bit, 32 kHz); which picture of which clip plays what: godot/forms_fx.gd SOUNDS
Two tools: air() = noise under a picture of loudness over pitch and time (wind, fire, breath, blows); voice() = a throat: pulses with trembling pitch and rough undertones, through the hollows of a mouth that opens and shuts."""
import sys
from pathlib import Path
import numpy as np
from scipy.signal import stft,istft,butter,sosfiltfilt,fftconvolve
from scipy.io import wavfile
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tools'))
from face_shapes import A as ASSETS
SR=32000;OUT=Path(ASSETS)/'forms_sounds'
rng=np.random.default_rng(7)
T=lambda s:np.arange(int(SR*s))/SR
def line(t,*keys):                                                # value over time, soft between the keys
    k=np.array(keys,float);i=np.clip(np.searchsorted(k[:,0],t,side='right')-1,0,len(k)-2);u=np.clip((t-k[i,0])/(k[i+1,0]-k[i,0]),0,1);u=u*u*(3-2*u);return k[i,1]*(1-u)+k[i+1,1]*u
def mask(x,gain):                                                   # gain(f, t) laid over the spectrum
    f,t,Z=stft(x,SR,nperseg=1024,noverlap=768);F,TT=np.meshgrid(f,t,indexing='ij');_,y=istft(Z*gain(F,TT),SR,nperseg=1024,noverlap=768);return np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]
def air(sec,gain):return mask(rng.standard_normal(int(SR*sec)),gain)
bump=lambda f,c,w:np.exp(-(np.log2(np.maximum(f,20)/c)/w)**2)            # a hill round the pitch c, w octaves wide
def slow(n,hz,low=0.,high=1.):                                             # wandering between low and high
    k=max(4,int(n/SR*hz)+3);p=rng.uniform(low,high,k);return line(np.linspace(0,k-1.001,n),*[(i,v) for i,v in enumerate(p)])
def room(x,sec=.5,wet=.16,dark=2600):
    n=int(SR*sec);ir=rng.standard_normal(n)*np.exp(-6.5*np.arange(n)/n);ir=sosfiltfilt(butter(2,dark,'low',fs=SR,output='sos'),ir);ir/=np.sqrt((ir**2).sum());y=np.pad(x,(0,n));return y+wet*fftconvolve(y,ir)[:len(y)]
def drive(x,k):x=x/max(1e-9,np.abs(x).max());return np.tanh(x*k)/np.tanh(k)
def at(total,*parts):                                              # (second, loudness, sound) laid over each other
    y=np.zeros(int(SR*total))
    for s,v,x in parts:
        i=int(s*SR);x=x[:len(y)-i];y[i:i+len(x)]+=v*x
    return y
def unit(x):return x/max(1e-9,np.abs(x).max())
def throat(sec,pitch,hollows,loud,rough=.5,breath=.25,sub=.5,growl=38,push=2.5):
    """pitch, loud: keys over time; hollows: list of (keys of the middle in Hz, width in octaves, strength)"""
    t=T(sec);n=len(t);f0=line(t,*pitch)*(1+.016*(slow(n,17,-1,1))+.007*slow(n,70,-1,1));ph=np.cumsum(f0)/SR
    saw=sum(np.sin(2*np.pi*k*ph+.3*k)/k**.85 for k in range(1,26) if k*f0.max()<SR/2.2)
    under=1-sub*.5*(1+np.sin(np.pi*ph+.7*np.sin(2*np.pi*ph/3)))*slow(n,9,.5,1)                # every second pulse weaker: an animal, no horn
    shake=1-rough*.5*(1+np.sin(2*np.pi*np.cumsum(growl*(1+.25*slow(n,14,-1,1)))/SR))
    x=saw*under*shake/3+breath*rng.standard_normal(n)*(.35+.65*shake)
    x=drive(x,push);f=lambda F,TT:.03+sum(v*bump(F,line(TT,*c),w) for c,w,v in hollows)
    return unit(mask(x,f)*line(t,*loud))
def thump(sec,hi,lo,hard=.35):
    t=T(sec);f=lo+(hi-lo)*np.exp(-t*16);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*6.5/sec);return unit(x+hard*air(sec,lambda F,TT:bump(F,420,1.5)*np.exp(-TT*38)))
def crackle(sec,rate,band=(1200,9000),sharp=.0012):              # single snaps; rate = how many a second, over time
    t=T(sec);n=len(t);p=line(t,*rate)/SR;hits=np.where(rng.random(n)<p)[0];y=np.zeros(n)
    for h in hits:
        L=int(SR*rng.uniform(.5,5)*sharp*4);e=np.exp(-np.arange(L)/(SR*sharp*rng.uniform(.5,2)))*rng.standard_normal(L)*rng.pareto(2.2);e=e[:n-h];y[h:h+len(e)]+=e
    return unit(sosfiltfilt(butter(2,band,'band',fs=SR,output='sos'),np.clip(y,-4,4)))
def whoosh(sec,peak,c0,c1,wide=1.1):return unit(air(sec,lambda F,TT:bump(F,line(TT,(0,c0),(peak,c1),(sec,c0*.8)),wide)*line(TT,(0,0),(peak,1),(sec,0))**1.6))
def thunder(sec,crack=1.):
    t=T(sec);snap=crackle(.22,((0,2600),(.03,900),(.22,20)),(700,11000),.0016)*np.exp(-T(.22)*13);roll=air(sec,lambda F,TT:(F>25)*(bump(F,70,1.5)+.35*bump(F,260,1.2)*np.exp(-TT*3)))*np.exp(-t*2.6/sec*1.5)*slow(len(t),9,.35,1)*line(t,(0,1),(.6*sec,1),(sec,0))
    return room(at(sec,(0,1.5*crack,snap),(0,.8*crack,thump(.5,150,42,.9)),(.01,.95,unit(roll))),.8,.28,1500)
def flames(sec,loud,deep=95):
    n=int(SR*sec);x=air(sec,lambda F,TT:bump(F,deep,1.3)+.50*bump(F,420,1.4)+.20*bump(F,1900,1.5));x=unit(x)*(.55+.45*slow(n,11,0,1))*(.75+.25*slow(n,31,0,1));return unit((x+.16*crackle(sec,((0,90),(sec,60)),(900,7000)))*line(T(sec),*loud))
def shimmer(sec,notes,rise):                                       # light that gathers: glassy tones that slide up, ours for all three
    t=T(sec);y=np.zeros(len(t))
    for i,f in enumerate(notes):g=f*2**(rise*(line(t,(0,0),(.43,1),(sec,1))-1));y+=np.sin(2*np.pi*np.cumsum(g*(1+.004*np.sin(2*np.pi*(5+i)*t)))/SR+i)*(.6+.4*np.sin(2*np.pi*(7+1.7*i)*t+i))/(1+.35*i)
    return unit(y*line(t,(0,0),(.40,1),(.52,.55),(sec,0)))

roar_dragon=lambda s=1.25:at(s+.1,(0,.85,throat(s,((0,58),(.25*s,92),(.6*s,78),(s,46)),[(((0,120),(.3*s,170),(s,110)),.9,.95),(((0,300),(.3*s,620),(s,330)),.55,1.),(((0,800),(.3*s,1250),(s,760)),.45,.6),(((0,2300),(s,2000)),.5,.28)],((0,0),(.10*s,1),(.62*s,.85),(s,0)),.60,.17,.6,31,2.6)),
    (.02,.42,throat(s,((0,175),(.25*s,262),(.6*s,214),(s,120)),[(((0,900),(.3*s,1700),(s,1000)),.6,1.),(((0,2700),(s,2400)),.5,.5)],((0,0),(.14*s,1),(.55*s,.7),(s,0)),.7,.28,.4,47,2.6)))
roar_beast=lambda s=1.0:throat(s,((0,82),(.2*s,148),(.55*s,118),(s,62)),[(((0,150),(.28*s,230),(s,130)),.8,.8),(((0,380),(.28*s,760),(s,360)),.5,1.),(((0,1000),(.28*s,1500),(s,950)),.42,.65),(((0,2600),(s,2300)),.5,.25)],((0,0),(.09*s,1),(.55*s,.85),(s,0)),.58,.14,.45,43,2.5)
def cry(s=.75,hi=2950,lo=1750):                                   # a buzzard: high, hoarse, falling
    return throat(s,((0,hi*.72),(.10*s,hi),(.35*s,hi*.93),(s,lo)),[(((0,2700),(.2*s,3100),(s,2100)),.7,1.),(((0,5600),(s,4300)),.5,.45)],((0,0),(.07*s,1),(.6*s,.75),(s,0)),.42,.20,.25,73,2.)
def gust(s,force):
    x=whoosh(s,.32*s,210,620,1.3)+.45*whoosh(s,.30*s,900,2300,.9)*(.6+.4*slow(int(SR*s),26,0,1));return unit(x)*force+.0
flap=lambda s,low:unit(whoosh(s,.34*s,low,low*2.1,1.0)+.5*at(s,(.20*s,1,thump(.16,low*.8,low*.35,.5))))

SOUNDS={
 # light that gathers, then bursts at .43 s (picture 26)
 'bird_appear':lambda:room(at(1.5,(0,.30,shimmer(1.3,(1318,1760,2637,3520),.8)),(0,.35,whoosh(.55,.43,350,1500)),(.40,.95,gust(.95,1.))),.7,.25,5200),
 'dragon_appear':lambda:room(at(1.6,(0,.20,shimmer(1.1,(440,660,988,1320),.8)),(0,.45,flames(.6,((0,.1),(.43,1),(.6,.5)))),(.41,1.,thump(.5,130,40,.6)),(.41,.9,flames(1.1,((0,0),(.06,1),(1.1,0))))),.6,.18,2400),
 'beast_appear':lambda:room(at(1.7,(0,.20,shimmer(1.1,(880,1244,1760,2489),.8)),(0,.45,crackle(.5,((0,60),(.43,700),(.5,100)))),(.42,1.,thunder(1.2))),.5,.1,3000),
 'bird_cry':lambda:room(cry(),.9,.30,5200),'dragon_roar':lambda:room(roar_dragon(),.8,.22,2200),'beast_roar':lambda:room(roar_beast(),.7,.20,2600),
 # wind
 'bird_gust':lambda:room(gust(.95,1.),.4,.15,3500),'bird_flap':lambda:flap(.36,170),
 'bird_dive':lambda:unit(whoosh(.55,.46,420,2400,.7)+.5*whoosh(.55,.44,180,700)),
 'bird_land':lambda:room(at(1.3,(0,.55,thump(.25,140,60,.8)),(0,1.,gust(1.15,1.))),.5,.2,3500),
 'bird_peck':lambda:at(.45,(0,.55,whoosh(.16,.10,900,3200)),(.05,.9,unit(crackle(.04,((0,900),(.04,0)),(1500,6500),.002))),(.05,.5,thump(.10,420,190,.7)),(.02,.28,cry(.30,3300,2500))),
 'bird_hurt':lambda:room(cry(.38,3500,1900),.5,.2,5000),
 # fire
 'dragon_inhale':lambda:unit(air(.72,lambda F,TT:(bump(F,line(TT,(0,500),(.6,1500),(.72,900)),.9)+.35*bump(F,240,.8))*line(TT,(0,0),(.52,1),(.72,0)))),
 'dragon_fire':lambda:room(at(1.75,(0,.55,thump(.4,110,45,.5)),(0,1.,flames(1.6,((0,0),(.10,1),(.95,.95),(1.15,.45),(1.6,0)))),(0,.35,unit(air(1.2,lambda F,TT:bump(F,2600,1.1)*line(TT,(0,0),(.08,1),(.95,.8),(1.2,0)))))),.5,.14,2200),
 'dragon_flap':lambda:flap(.46,95),'dragon_swipe':lambda:at(.34,(0,.9,whoosh(.30,.15,420,1700)),(.05,.25,whoosh(.2,.10,2200,5200,.6))),
 'dragon_land':lambda:room(at(1.7,(0,1.,thump(.65,105,34,.9)),(.03,.85,flames(1.3,((0,0),(.07,1),(.4,.6),(1.3,0))))),.6,.2,1800),
 'dragon_hurt':lambda:room(roar_dragon(.48),.4,.15,2400),'dragon_step':lambda:thump(.24,82,40,.45),
 # lightning
 'beast_scrape':lambda:unit(air(.30,lambda F,TT:(bump(F,1500,.9)+.6*bump(F,3400,.7))*line(TT,(0,0),(.05,1),(.22,.6),(.30,0)))*(.35+.65*slow(int(SR*.30),60,0,1))),
 'beast_charge':lambda:unit(crackle(.85,((0,40),(.6,420),(.85,700)))*line(T(.85),(0,.3),(.8,1),(.85,.9))+.035*np.sign(np.sin(2*np.pi*100*T(.85)))*(.4+.6*slow(int(SR*.85),40,0,1))*line(T(.85),(0,.1),(.8,1),(.85,.5))),
 'beast_growl':lambda:throat(.62,((0,64),(.3,84),(.62,58)),[(((0,130),(.62,120)),.8,.9),(((0,300),(.62,380)),.55,1.),(((0,900),(.62,1000)),.45,.35)],((0,0),(.10,1),(.45,.8),(.62,0)),.75,.14,.6,27,2.2),
 'beast_ram':lambda:room(at(1.9,(0,1.,thunder(1.7)),(0,.6,thump(.3,170,55,1.))),.4,.1,2500),'beast_strike':lambda:room(at(2.4,(0,1.,thunder(2.2,1.15)),(.05,.5,crackle(.5,((0,500),(.5,10))))),.9,.28,1600),
 'beast_swipe':lambda:at(.34,(0,.9,whoosh(.28,.13,360,1500)),(.04,.25,whoosh(.2,.09,2000,4800,.6))),
 'beast_hurt':lambda:room(throat(.42,((0,210),(.08,330),(.42,150)),[(((0,800),(.1,1300),(.42,700)),.55,1.),(((0,2400),(.42,2000)),.5,.4)],((0,0),(.05,1),(.25,.7),(.42,0)),.45,.3,.35,52,2.4),.4,.15,3000),
 'beast_step':lambda:thump(.16,95,52,.55),
}
# loudness of the loudest tenth of a second against the sword stroke of the game: what is far off in the picture is soft
LEVEL={'step':.10,'flap':.20,'scrape':.16,'inhale':.16,'growl':.24,'charge':.20,'swipe':.22,'peck':.22,'dive':.22,'hurt':.30,'cry':.26,'gust':.32,'land':.36,'roar':.38,'fire':.36,'appear':.34,'ram':.42,'strike':.44}
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for name in sys.argv[1:] or SOUNDS:
        rng=np.random.default_rng(sum(map(ord,name)));x=SOUNDS[name]().astype(float);x-=x.mean();x=sosfiltfilt(butter(2,28,'high',fs=SR,output='sos'),x);n=int(.006*SR);x[:n]*=np.linspace(0,1,n);m=int(.03*SR);x[-m:]*=np.linspace(1,0,m)
        w=int(.1*SR);r=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same').max());x*=LEVEL[name.split('_')[1]]/r;p=np.abs(x).max()
        if p>.89:x=np.tanh(x/.89*1.0)*.89/np.tanh(max(1.,p/.89)) if p>1.6 else x*.89/p
        wavfile.write(OUT/(name+'.wav'),SR,(x*32767).astype('<i2'));print('%-14s %.2f s  peak %.2f  loud %.2f'%(name,len(x)/SR,np.abs(x).max(),np.sqrt(np.convolve(x*x,np.ones(w)/w,'same').max())),flush=True)

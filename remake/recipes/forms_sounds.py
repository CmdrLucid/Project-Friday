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

def tract(length,opening,sec,first=1.,n=7,width=.20,fall=.80,chest=.22):      # the hollows of a mouth and throat of that length (metres): a closed pipe, 1 3 5 .. times c / 4L; opening: how far the jaw is open over time lifts the lowest ones
    f=343/(4*length);out=[]
    for k in range(n):
        up=.50/(1+.8*k);out.append((tuple((a*sec,f*(2*k+1)*(1+up*o)) for a,o in opening),width*(1.15 if k==0 else 1),first if k==0 else fall**k))
    out.append((((0,f*.52),(sec,f*.52)),.75,chest));return out
def beast_voice(sec,pitch,hollows,loud,wild=.5,growl=30,hiss=.12,push=4.,rasp=.5):
    """a big throat at full force: the folds do not swing evenly any more.  They fall into half and a third of their pitch by turns, tear (noise in every pulse), and the whole is driven hard (user 2027-01-02: dragon 'zu zahm', beast 'mehr nach Loewen')"""
    t=T(sec);n=len(t);f0=line(t,*pitch)*(1+.022*slow(n,13,-1,1)+.012*slow(n,60,-1,1));ph=np.cumsum(f0)/SR
    u=ph%1.;pulse=np.exp(-u*7.)-np.exp(-((u-.62)/.07)**2)*.55                                       # slams shut, opens softly
    which=slow(n,5,0,1);half=.5+.5*np.cos(np.pi*np.floor(ph));third=.5+.5*np.cos(2*np.pi*np.floor(ph)/3);weak=1-wild*(np.clip(which*2-.4,0,1)*(1-half)+np.clip(1.2-which*2,0,1)*(1-third)*.9)
    beat=1-rasp*(.5+.5*np.sin(2*np.pi*np.cumsum(growl*(1+.35*slow(n,7,-1,1)))/SR))**1.5
    tear=rng.standard_normal(n)*(np.exp(-u*4)*.8+.2);x=(pulse*weak*(1+.35*slow(n,90,-1,1))+hiss*2.2*tear*(.4+.6*slow(n,18)))*beat
    x=x-x.mean();y=mask(x,lambda F,TT:.015+sum(v*bump(F,line(TT,*c),w) for c,w,v in hollows));y=unit(y)*line(t,*loud)
    return unit(np.tanh(push*y+.25)-np.tanh(.25))                                              # driven AFTER the mouth: the edge of a roar at full force
jaw=((0,.0),(.16,.9),(.55,1.),(.80,.5),(1,.0))
def roar_dragon(s=1.9):      # a throat of nearly a metre, an octave of iron below it, a scream above it
    loud=((0,0),(.05*s,.8),(.20*s,1),(.62*s,.95),(.80*s,.5),(s,0))
    low=beast_voice(s,((0,44),(.14*s,78),(.50*s,70),(.78*s,50),(s,34)),tract(.62,jaw,s,1.,9,.26,.88),loud,.65,24,.16,5.5,.60)
    twin=beast_voice(s,((0,62),(.16*s,113),(.48*s,101),(.78*s,70),(s,48)),tract(.50,jaw,s,.9,8,.24,.90),loud,.55,33,.20,5.,.50)
    scream=beast_voice(s,((0,240),(.13*s,520),(.40*s,455),(.70*s,300),(s,170)),[(((0,1100),(.15*s,1900),(.6*s,1600),(s,900)),.55,1.),(((0,2900),(s,2500)),.45,.7),(((0,4600),(s,3900)),.4,.35)],((0,0),(.10*s,1),(.45*s,.8),(.72*s,.25),(s,0)),.60,41,.45,4.,.55)
    sub=np.sin(2*np.pi*np.cumsum(line(T(s),(0,40),(.15*s,58),(.6*s,50),(s,30)))/SR)*line(T(s),*loud)
    return unit(np.tanh(1.5*at(s+.05,(0,1.,low),(.01,.62,twin),(.02,.30,scream),(0,.25,sub))))
def roar_beast(s=1.35,grunts=2):      # a lion: throat of .38 m (hollows near 225 675 1130 Hz), swells, breaks open, dies away in grunts
    def one(s,top,loud):return beast_voice(s,((0,.52*top),(.30*s,top),(.58*s,.90*top),(s,.45*top)),tract(.38,jaw,s,1.,7,.24,.84),loud,.50,27,.16,4.2,.50)
    parts=[(0,1.,one(s,172,((0,0),(.10*s,.45),(.28*s,1),(.60*s,.95),(.82*s,.45),(s,0)))),(0,.14,unit(np.sin(2*np.pi*np.cumsum(line(T(s),(0,52),(.3*s,88),(s,44)))/SR)*line(T(s),(0,0),(.25*s,1),(.6*s,.9),(s,0))))]
    for k in range(grunts):parts.append((s*.93+.36*k,.62-.20*k,one(.34,112-14*k,((0,0),(.05,1),(.20,.7),(.34,0)))))
    return unit(at(s+.38*grunts+.05,*parts))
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
 'bird_cry':lambda:room(cry(),.9,.30,5200),'dragon_roar':lambda:room(roar_dragon(),1.2,.24,1900),'beast_roar':lambda:room(roar_beast(),.9,.18,2400),'beast_snarl':lambda:room(roar_beast(.85,0),.7,.16,2600),
 # the staff: wood on the ground; light that climbs up through the wood (pictures 64 to 104 of StaffRaise)
 'staff_thud':lambda:room(at(.5,(0,1.,thump(.22,210,95,.8)),(0,.5,unit(air(.12,lambda F,TT:bump(F,780,.5)*np.exp(-TT*45)+.5*bump(F,1900,.4)*np.exp(-TT*70))))),.5,.2,2600),
 'staff_light':lambda:room(unit(shimmer(.95,(587,880,1174,1760,2349),1.)*line(T(.95),(0,.15),(.66,1),(.95,0))+.18*whoosh(.95,.66,500,2600,.8)),1.0,.35,6000),
 'staff_lift':lambda:whoosh(.42,.24,260,900),
 # wind
 'bird_gust':lambda:room(gust(.95,1.),.4,.15,3500),'bird_flap':lambda:flap(.36,170),
 'bird_dive':lambda:unit(whoosh(.55,.46,420,2400,.7)+.5*whoosh(.55,.44,180,700)),
 'bird_land':lambda:room(at(1.3,(0,.55,thump(.25,140,60,.8)),(0,1.,gust(1.15,1.))),.5,.2,3500),
 'bird_peck':lambda:at(.45,(0,.55,whoosh(.16,.10,900,3200)),(.05,.9,unit(crackle(.04,((0,900),(.04,0)),(1500,6500),.002))),(.05,.5,thump(.10,420,190,.7)),(.02,.28,cry(.30,3300,2500))),
 'bird_hurt':lambda:room(cry(.38,3500,1900),.5,.2,5000),
 # fire
 'dragon_inhale':lambda:unit(air(.72,lambda F,TT:(bump(F,line(TT,(0,500),(.6,1500),(.72,900)),.9)+.35*bump(F,240,.8))*line(TT,(0,0),(.52,1),(.72,0)))),
 'dragon_fire':lambda:room(at(1.75,(0,.70,thump(.4,110,40,.6)),(0,.60,beast_voice(1.3,((0,50),(.15,72),(.95,64),(1.3,38)),tract(.62,((0,.6),(1,.6)),1.3,1.,8,.28,.88),((0,0),(.08,1),(.95,.9),(1.3,0)),.6,25,.3,5.,.6)),(0,1.,flames(1.6,((0,0),(.10,1),(.95,.95),(1.15,.45),(1.6,0)))),(0,.35,unit(air(1.2,lambda F,TT:bump(F,2600,1.1)*line(TT,(0,0),(.08,1),(.95,.8),(1.2,0)))))),.5,.14,2200),
 'dragon_flap':lambda:flap(.46,95),'dragon_swipe':lambda:at(.34,(0,.9,whoosh(.30,.15,420,1700)),(.05,.25,whoosh(.2,.10,2200,5200,.6))),
 'dragon_land':lambda:room(at(1.7,(0,1.,thump(.65,105,34,.9)),(.03,.85,flames(1.3,((0,0),(.07,1),(.4,.6),(1.3,0))))),.6,.2,1800),
 'dragon_hurt':lambda:room(roar_dragon(.62),.6,.16,2200),'dragon_step':lambda:thump(.24,82,40,.45),
 # lightning
 'beast_scrape':lambda:unit(air(.30,lambda F,TT:(bump(F,1500,.9)+.6*bump(F,3400,.7))*line(TT,(0,0),(.05,1),(.22,.6),(.30,0)))*(.35+.65*slow(int(SR*.30),60,0,1))),
 'beast_charge':lambda:unit(crackle(.85,((0,40),(.6,420),(.85,700)))*line(T(.85),(0,.3),(.8,1),(.85,.9))+.035*np.sign(np.sin(2*np.pi*100*T(.85)))*(.4+.6*slow(int(SR*.85),40,0,1))*line(T(.85),(0,.1),(.8,1),(.85,.5))),
 'beast_growl':lambda:beast_voice(.95,((0,58),(.3,74),(.7,66),(.95,48)),tract(.38,((0,.1),(.5,.35),(1,.1)),.95,1.,6,.26,.78),((0,0),(.12,1),(.70,.85),(.95,0)),.7,23,.14,3.2,.85),
 'beast_ram':lambda:room(at(1.9,(0,1.,thunder(1.7)),(0,.6,thump(.3,170,55,1.))),.4,.1,2500),'beast_strike':lambda:room(at(2.4,(0,1.,thunder(2.2,1.15)),(.05,.5,crackle(.5,((0,500),(.5,10))))),.9,.28,1600),
 'beast_swipe':lambda:at(.34,(0,.9,whoosh(.28,.13,360,1500)),(.04,.25,whoosh(.2,.09,2000,4800,.6))),
 'beast_hurt':lambda:room(beast_voice(.46,((0,190),(.07,300),(.24,230),(.46,110)),tract(.38,((0,.5),(.2,1),(1,0)),.46,1.,7,.24,.86),((0,0),(.035,1),(.24,.75),(.46,0)),.45,36,.22,4.2,.40),.5,.15,2800),
 'beast_step':lambda:thump(.16,95,52,.55),
}
# loudness of the loudest tenth of a second against the sword stroke of the game: what is far off in the picture is soft
LEVEL={'thud':.24,'light':.22,'lift':.12,'step':.10,'flap':.20,'scrape':.16,'inhale':.16,'growl':.28,'charge':.20,'swipe':.22,'peck':.22,'dive':.22,'hurt':.32,'cry':.26,'gust':.32,'land':.36,'roar':.46,'snarl':.42,'fire':.36,'appear':.34,'ram':.42,'strike':.44}
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for name in sys.argv[1:] or SOUNDS:
        rng=np.random.default_rng(sum(map(ord,name)));x=SOUNDS[name]().astype(float);x-=x.mean();x=sosfiltfilt(butter(2,28,'high',fs=SR,output='sos'),x);n=int(.006*SR);x[:n]*=np.linspace(0,1,n);m=int(.03*SR);x[-m:]*=np.linspace(1,0,m)
        w=int(.1*SR);r=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same').max());x*=LEVEL[name.split('_')[1]]/r;p=np.abs(x).max()
        if p>.89:x=np.tanh(x/.89*1.0)*.89/np.tanh(max(1.,p/.89)) if p>1.6 else x*.89/p
        wavfile.write(OUT/(name+'.wav'),SR,(x*32767).astype('<i2'));print('%-14s %.2f s  peak %.2f  loud %.2f'%(name,len(x)/SR,np.abs(x).max(),np.sqrt(np.convolve(x*x,np.ones(w)/w,'same').max())),flush=True)

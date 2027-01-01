import numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rg=np.random.default_rng(4);mus=fx=vo=None;N=0
def start(D):
    global mus,fx,vo,N
    N=int(D*SR);mus=np.zeros((N+SR*5,2));fx=np.zeros_like(mus);vo=np.zeros_like(mus);return mus,fx,vo
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,f,k='low',o=2): return sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x)
def put(b,x,t,g=1,p=0):
    i=int(t*SR); 
    if i<0: x=x[-i:];i=0
    n=min(len(x),len(b)-i); x=x[:n]*g
    b[i:i+n,0]+=x*np.sqrt((1-p)/2)*1.41; b[i:i+n,1]+=x*np.sqrt((1+p)/2)*1.41
saw=lambda f,t,ph=0:2*((f*t+ph)%1)-1
def taiko(f=62,d=.9,h=1):
    t=T(d); s=np.sin(2*np.pi*(f*t+f*1.3*(1-np.exp(-t*28))/28*2))*np.exp(-t*5.5); n=filt(rg.normal(size=len(t)),900)*np.exp(-t*38)*1.8; return np.tanh((s*1.5+n)*h)
def boom(d=2.6): t=T(d); return np.tanh(2.2*np.sin(2*np.pi*(34*t+30*(1-np.exp(-t*5))/5*2.2))*np.exp(-t*1.7))+filt(rg.normal(size=len(t)),[60,1800],'band')*np.exp(-t*7)*1.3
def braam(f,d=2.4):
    t=T(d); x=sum(saw(f*m*(1+dt),t,rg.random()) for m in(1,1,1.5,2) for dt in(-.006,.005)); e=np.minimum(1,t/.05)*np.exp(-np.maximum(0,t-.35)*1.5); lo=filt(x,420); hi=filt(x,1700); m=np.exp(-t*2.2); return np.tanh((lo*(1-m)+hi*m)*.42)*e
def noise(d,f0,f1,sh='up'):
    t=T(d);n=rg.normal(size=len(t));out=np.zeros(len(t));B=16
    for i in range(B):
        a,b=i*len(t)//B,(i+1)*len(t)//B; f=f0*(f1/f0)**((i+.5)/B); w=np.zeros(len(t)); L=len(t)//B; idx=np.arange(len(t)); win=np.clip(1-np.abs(idx-(a+b)/2)/L,0,1); out+=filt(n,[f*.6,min(f*1.6,22000)],'band')*win
    e=(t/d)**2 if sh=='up' else np.sin(np.pi*np.clip(t/d,0,1))**2; return out*e*2
def bell(f,d=1.8): t=T(d); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,.6,2.6),(2.76,.3,4.5),(5.4,.15,8)))
def pad(fs,d,cut=900,a=.5,rl=.6):
    t=T(d);x=np.zeros(len(t))
    for f in fs:
        for dt in(-.004,0,.0045): x+=saw(f*(1+dt+.0015*np.sin(t*4.5+f)),t,rg.random())
    return filt(x,cut)/len(fs)*.5*np.minimum(1,t/a)*np.minimum(1,(d-t)/rl)
def stab(f,d=.16,c=2600): t=T(d); return filt(saw(f,t)+saw(f*1.006,t)+saw(f*.5,t),c)*np.exp(-t*13)*.5
def pluck(f,d=.35): t=T(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*13)
def thunder(d=2.2): t=T(d); n=rg.normal(size=len(t)); return np.tanh(filt(n,[2000,9000],'band')*np.exp(-t*16)*2.2+filt(n,220)*np.exp(-t*2)*6*(1+.5*np.sin(t*31)))
def zap(d=.3): t=T(d); return np.sign(np.sin(2*np.pi*(900*np.exp(-t*9)+120)*t+6*np.sin(t*400)))*np.exp(-t*11)*.4
Dm,Bb,F,Cc=[146.8,220,293.7,349.2],[116.5,174.6,233.1,293.7],[174.6,220,261.6,349.2],[130.8,196,261.6,329.6]
A=2**(1/12)
def drive(t0,t1,ch,g=1,bar=1.7):
    st=bar/12; n=int(round((t1-t0)/st))
    for i in range(n):
        t=t0+i*st; c=ch[int((t-t0+1e-6)//bar)%len(ch)]; k=i%12; put(mus,stab(c[[1,1,2,1,3,1,2,1,3,2,1,2][k]]),t,.26*g,-.25+.5*(i%2)); put(mus,stab(c[0]/2,.2,900),t,.30*g)
        if k in(0,3,6,8,10): put(mus,taiko(58),t,(.9 if k in(0,6) else .6)*g)
        if k in(4,9): put(mus,taiko(95,.5),t,.6*g); put(mus,filt(rg.normal(size=9600),1500,'high')*np.exp(-T(.2)*24),t,.28*g)
        put(mus,filt(rg.normal(size=2400),7000,'high')*np.exp(-T(.05)*80),t,(.13 if i%2==0 else .06)*g,.4)

def lead(notes,t0,st,g=.2):
    for i,f in enumerate(notes):
        if f: d=st*1.9; t=T(d); x=filt(saw(f,t)+saw(f*1.007,t)+saw(f*.995,t)+.6*saw(f*2,t),3400)*np.minimum(1,t/.015)*np.exp(-t*3.2); put(mus,x,t0+i*st,g,.15)

def clang(t0,g=.45,b=1.0):
    t=T(1.0); put(fx,sum(np.sin(2*np.pi*f*b*t+rg.random()*6)*np.exp(-t*k) for f,k in((1830,6),(2710,8),(3990,10),(5320,13),(7100,17)))*.5,t0,g); put(fx,filt(rg.normal(size=4800),3000,'high')*np.exp(-T(.1)*40),t0,g*1.3); put(fx,taiko(80,.4),t0,.7)

def fightd(t0,t1,roots,st=.125,g=1.05):
    n=int(round((t1-t0)/st))
    for i in range(n):
        t=t0+i*st; r_=roots[(i//8)%len(roots)]; put(mus,stab(r_*[1,1,1.5,1,2,1,1.5,1.19][i%8],.13,2900),t,.34*g,-.3+.6*(i%2)); put(mus,stab(r_/2,.16,1000),t,.36*g)
        if i%8 in(0,3,5): put(mus,taiko(56),t,.95*g)
        if i%8==4: put(mus,taiko(100,.45),t,.75*g); put(mus,filt(rg.normal(size=9600),1400,'high')*np.exp(-T(.2)*22),t,.34*g)
        if i%8 in(6,7): put(mus,taiko(80,.3),t,.5*g)
        put(mus,filt(rg.normal(size=2000),7500,'high')*np.exp(-T(2000/SR)*90),t,.13*g,.4)

def rev(x,d,g,cut=5000):
    n=int(d*SR);t=np.arange(n)/SR;out=np.zeros_like(x)
    for c in(0,1): ir=filt(rg.normal(size=n)*np.exp(-t*6.5/d),cut); ir/=np.sqrt((ir**2).sum()); out[:,c]=fftconvolve(x[:,c],ir)[:len(x)]
    return x+out*g


def th(t,g=.8,p=0): put(fx,thunder(),t,g,p)
def whoosh(t,g=.6,d=.45,p=0,lo=700,hi=6500): put(fx,noise(d,lo,hi,'x'),t-d/2,g,p)
def riser(t0,t1,g=.7): put(fx,noise(t1-t0,150,8500),t0,g)
def step(t,g=.3): put(fx,taiko(105,.18),t,g); put(fx,filt(rg.normal(size=3000),1800)*np.exp(-T(3000/SR)*70),t,g*.8)
def boing(t,g=.35):
    q=T(.42); put(fx,np.sin(2*np.pi*(260*q+520*q*q)+3*np.sin(q*70))*np.exp(-q*5),t,g)
def pop(t,f=520,g=.4): q=T(.09); put(fx,np.sin(2*np.pi*(f*q+f*4*q*q))*np.exp(-q*30),t,g)
def click(t,g=.6): put(fx,pluck(1200,.08),t,g)
def trumpet(t,g=.2):
    q=T(.75); tr=sum(np.sin(2*np.pi*(420*q+190*np.sin(q*5.5)/5.5)*m+.8*np.sin(q*170))/m for m in(1,2,3,4)); put(fx,filt(tr,3200)*np.sin(np.pi*q/.75)**.7,t,g)
def sparkle(t,g=.13,fs=(1175,1480,1760,2349),st=.07): [put(fx,bell(f,1.1),t+i*st,g,-.5+i*.3) for i,f in enumerate(fs)]
def heart(t,g=.7): put(mus,taiko(44,.7),t,g); put(mus,taiko(42,.6),t+.2,g*.7)
def crickets(t0,t1,g=.03):
    t=t0
    while t<t1:
        q=T(.32); put(fx,np.sin(2*np.pi*4300*q)*(np.sin(2*np.pi*24*q)>0)*np.sin(np.pi*q/.32),t,g,rg.uniform(-.8,.8)); t+=rg.uniform(.45,.8)
def drone(t0,t1,g=1.0,fs=(36.7,55,73.4,77.8),cut=420): put(mus,pad(fs,t1-t0,cut,.35,.35),t0,g)
def trem(t0,t1,fs,g=.5):
    d=t1-t0; x=pad(fs,d,2600,.25,.1); q=T(d)[:len(x)]; put(mus,x*(.55+.45*np.sin(2*np.pi*11*q)),t0,g)
def pizz(t0,t1,notes,st=.2,g=.3):
    i=0
    while t0+i*st<t1-.05:
        f=notes[i%len(notes)]
        if f: put(mus,pluck(f),t0+i*st,g,(-.3,.3)[i%2])
        if i%2==0 and f: put(mus,pluck(f/4,.3),t0+i*st,g*1.15)
        i+=1
def shatter(t,g=.6):
    for i in range(16): put(fx,bell(rg.uniform(1800,5200),.5),t+rg.uniform(0,.35),g*.16,rg.uniform(-.8,.8))
    put(fx,filt(rg.normal(size=int(.5*SR)),3500,'high')*np.exp(-T(.5)*9),t,g*.7)
def fall(t,d=.45,g=.2): q=T(d); put(fx,np.sin(2*np.pi*(1500*q-1050*q*q/d*.9)),t,g)
def hit(t,g=1): put(fx,boom(.8),t,.85*g); put(fx,taiko(90,.4),t,.7*g); put(fx,filt(rg.normal(size=9600),[1500,8000],'band')*np.exp(-T(.2)*18),t,.6*g)
def scare(t,g=.5): put(mus,pad([587,622,880,932],.9,4200,.01,.6),t,g); put(fx,boom(2),t,.7)
CHG={'chaya':(1.22,.34,2.2),'narr':(1.12,.08,1.2),'arjun':(1.12,.06,.9),'chinni':(1.05,.07,.9),'airu':(1.05,.06,.8),'pixira':(1.1,.06,.9),'robot':(1.0,.10,.7)}
def finish(ep,info,vg={}):
    global mus,fx,vo
    import json
    L=json.load(open(f'{ep}/lines.json')); m_=rev(mus,2.2,.28); f_=rev(fx,2.4,.24)
    for id,t0,d,who in info['say']:
        x,_=sf.read(f'{ep}/v/{id}.wav'); g,rv,dd=CHG[who]; g*=vg.get(id,1); b=np.zeros((len(x)+int(dd*SR),2)); put(b,x*g,0); b=rev(b,dd,rv,4000); i=int(t0*SR); n=min(len(b),len(vo)-i); vo[i:i+n]+=b[:n]
    env=np.abs(vo).max(1); k=int(.12*SR); env=np.convolve(env,np.ones(k)/k,'same'); duck=1-.68*np.clip(env/.10,0,1)
    m_=m_/np.percentile(np.abs(m_),99.5); f_=f_/np.percentile(np.abs(f_),99.7)
    bed=np.tanh((m_*.46+f_*.62)*1.15)*.95; m=(bed*duck[:,None]+vo*1.08)[:N]; f=int(.5*SR); m[-f:]*=np.linspace(1,0,f)[:,None]
    sf.write(f'{ep}/raw.wav',m,SR); sf.write(f'{ep}/vo.wav',vo[:N],SR); sf.write(f'{ep}/bed.wav',(bed*duck[:,None])[:N],SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{ep}/raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000',f'{ep}/mix.wav'],check=True)
    # voice against everything else while a line plays
    for id,t0,d,who in info['say']:
        a,b=int(t0*SR),int((t0+d)*SR); r=lambda z:20*np.log10(np.sqrt((z[a:b]**2).mean())+1e-6); print(id,round(r(vo[:N])-r((bed*duck[:,None])[:N]),1),'dB over bed')

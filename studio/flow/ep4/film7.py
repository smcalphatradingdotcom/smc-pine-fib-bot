"""Episode 4: native Flow sound by the cut list, music by emotion, effects -> mix.wav (src48.wav = sound of scene.mp4, 48 kHz stereo)"""
import subprocess as sp,json,numpy as np,soundfile as sf
from shots import *
from sndlib import *;import sndlib as SL
END=3.6;D=FILM+END+.7
SL.mus,SL.fx,SL.vo=SL.start(D);mus,fx=SL.mus,SL.fx;N=int(D*SR)
raw,_=sf.read('src48.wav');src=np.zeros((N,2))
# spoken lines: source start, end, wanted loudness (1 = normal)
SP=[(6.50,6.98,.72),(7.36,7.84,.78),(36.36,37.08,.8),(37.48,38.78,.85),(39.74,40.38,.9),(12.92,13.42,.85),(13.68,14.62,1),(15.24,15.72,.9),(16.14,16.6,.95),(16.84,18.12,1),(26.1,26.66,.8),(27.68,28.06,1.15),(28.34,29.84,1.1),(51.14,51.88,.68),(51.98,53.24,.68),(54.32,55.98,.72),(76.58,77.32,1),(77.52,78.38,.95),(79.3,79.96,.8),(80.28,80.7,.8),(95.34,96.1,1),(96.24,96.74,1),(98.32,99.18,.95),(103.64,104.44,1.4),(108.14,108.6,1.15),(108.9,109.34,1.0),(110.48,111.34,1.05),(115.6,116.44,.72),(116.56,117.34,.74),(118.36,119.0,.75),(124.48,124.98,.72),(125.32,126.46,.76)]
SFX=[(11.1,12.5,.45),(20.3,25.0,1.0),(30.1,31.4,.7),(41.3,45.9,.5),(73.5,76,.5),(128.9,131.4,.7)]
rms=lambda z:np.sqrt((z**2).mean()+1e-12)
g=np.full(len(raw),.3)
for a,b,k in SFX:g[int(a*SR):int(b*SR)]=k
lv=[rms(raw[int(a*SR):int(b*SR)]) for a,b,_ in SP];ref=.17
for (a,b,w),l in zip(SP,lv):g[int(a*SR):int(b*SR)]=np.clip(w*ref/l,.4,3.2);
print('gains',[round(float(np.clip(w*ref/l,.4,3.2)),2) for (a,b,w),l in zip(SP,lv)])
k=int(.05*SR);g=np.convolve(g,np.ones(k)/k,'same');raw=raw*g[:len(raw),None]
x=int(.03*SR)
for a,b,*r,kd,m,ln in SEG:
    if kd in('title','slow','black'):continue
    w=raw[int(a/24*SR):int(b/24*SR)].copy();w[:x]*=np.linspace(0,1,x)[:,None];w[-x:]*=np.linspace(1,0,x)[:,None];i=int(m/24*SR);src[i:i+len(w)]+=w[:N-i]
T1=START('title');TE=T1+5.8;BK=START('black');print('film',FILM,'black',BK)
def flute(f,d,g0=1):
    t=T(d);v=1+.006*np.sin(2*np.pi*5.2*t)*np.clip((t-.25)/.3,0,1);ph=2*np.pi*np.cumsum(f*v*(1-.02*np.exp(-t*22)))/SR
    s=np.sin(ph)+.28*np.sin(2*ph)+.12*np.sin(3*ph);b=filt(rg.normal(size=len(t)),[f*.9,min(f*2.6,9000)],'band')*.16
    return (s+b)*np.minimum(1,t/.07)*np.minimum(1,(d-t)/.16)*(.85+.15*np.sin(2*np.pi*5.2*t))*g0
def tune(t0,notes,g=.2):
    for f,d in notes:
        if f:put(fl,flute(f,d*1.12),t0,g,.12)
        t0+=d
fl=np.zeros_like(mus)
SAD=[(587,.7),(698,.7),(659,.45),(587,.45),(523,.55),(587,1.5)]
FATH=[(440,.6),(587,.9),(698,.6),(659,.5),(587,.5),(523,.6),(440,1.5)]
LOVE=[(587,.6),(740,.9),(659,.45),(587,.45),(494,.55),(587,.9),(880,1.0),(740,.5),(659,.5),(587,1.8)]
Dma=[146.8,220,293.7,370];Gma=[98,196,246.9,293.7];Bmi=[123.5,185,246.9,293.7];Am_=[110,220,277.2,329.6];Gmi=[98,196,233.1,293.7];Dmi=[146.8,220,293.7,349.2]
def bed(t0,t1,ch,g=.5,cut=1300,bar=3.0):
    t=t0;i=0
    while t<t1-.3:
        d=min(bar,t1-t);put(mus,pad(ch[i%len(ch)],d+.8,cut,.5,.8),t,g);t+=bar;i+=1

# 1 the promise: lone flute, one drum on the knot
PROM=[(587,.7),(740,.9),(659,.5),(587,1.3)]
tune(.4,PROM,.17);bed(1.2,M(8.8),[Dma,Gma,Bmi],.42,1100,2.8);put(fx,taiko(62,1.0),M(5.4),.5);tune(M(7.9),[(587,.35),(740,.7)],.13)
# 2 the lantern wakes, father flute two notes; the gate
c=M(33.4);sparkle(c+.15,.11);tune(c+.3,[(440,.6),(587,1.1)],.2);bed(c,M(39.6),[Gma,Dma],.4,1200,2.6)
sparkle(M(38.2),.15);bed(M(39.6),M(41.2),[Gma],.6,1700,1.6)
p0=M(41.2);put(fx,boom(3),p0,.9);bed(p0,T1,[Bmi,Gma,Dma],.85,2300,1.6);sparkle(p0+.1,.14);riser(T1-1.8,T1,.9);[put(fx,taiko(62,.8),T1-1.8+k*.3,.35+.07*k) for k in range(6)]
# title
ti=T1+(168-100)/24;put(fx,thunder(2.8),T1-.05,1.3);put(fx,boom(3.6),T1,1.3);put(mus,braam(36.7,3),T1,1);trem(T1+.4,ti,[293.7,370,440],.45);[put(fx,taiko(62,.8),T1+.4+k*.3,.45+.06*k) for k in range(8)];riser(ti-1.4,ti,.7)
put(fx,boom(4),ti,1.7);put(mus,braam(73.4,3.2),ti,1.1);put(mus,braam(110,3),ti+.05,.5);put(mus,pad([73.4,146.8,220,293.7,370,440,587],3.2,3200,.03,1.0),ti,1.1);sparkle(ti+.15,.16)
# 3 the city: synth hero theme over a wide hum
h0=M(10.0);HERO=[587,587,740,880,0,880,1175,0,1175,880,740,880]
put(mus,pad([73.4,146.8,220,293.7,440],9.6,1500,.5,1.2),h0,.8);lead(HERO,h0+.25,.27,.2);[put(mus,stab(f,.18,2400),h0+.25+i*.135,.14,-.5+.1*(i%11)) for i,f in enumerate([293.7,440,587,740]*6)]
whoosh(M(11.3),.6,1.4,0,300,4500);[put(fx,taiko(58,.9),h0+k*.54,.5) for k in range(6)];bed(M(13.4),M(19.9),[Gma,Dma,Bmi],.5,1400,2.2);[put(mus,bell(f,1.4),M(18.3)+i*.16,.07,-.4+.2*i) for i,f in enumerate((1175,1480,1760,2349,2960))]
# 4 the dog: pizzicato, dead stop at the bone, one pluck on the pat
pz=[293.7,0,440,370,0,293.7,247,0,220,0,293.7,330];BONE=24.0
pizz(M(20.2),M(BONE),pz,.2,.2);pop(M(22.1),760,.25);pop(M(22.25),980,.22);pop(M(BONE),300,.4);put(fx,taiko(150,.2),M(BONE)+.05,.45)
pizz(M(30.55),M(30.55)+.3,[440],.25,.26);pizz(M(31.5),M(32.2),[293.7,220,293.7],.18,.2)
# 5 the umbrella: LOVE flute over soft rain
r0,r1=M(46.0),M(58.25);rn=filt(rg.normal(size=int((r1-r0)*SR)),[1800,7000],'band')*.05;k_=np.linspace(0,1,len(rn));put(fx,rn*np.minimum(1,k_*9)*np.minimum(1,(1-k_)*9),r0,1)
t=r0+.3
while t<r1-.4:put(fx,bell(rg.uniform(1300,2600),.25),t,rg.uniform(.01,.03),rg.uniform(-.8,.8));t+=rg.uniform(.12,.4)
tune(r0+.5,LOVE[:6],.2);bed(r0+.2,r1,[Gma,Dma,Bmi],.46,1100,2.9);tune(M(56.0),[(587,.5),(740,.6),(880,1.0)],.15)
# 6 the game girl: 8-bit arpeggio, a click for every cube
chip=lambda f,d=.09:np.sign(np.sin(2*np.pi*f*T(d)))*np.exp(-T(d)*14)*.3
def arp(t0,t1,ch,st=.11,g=.3):
    i=0
    while t0+i*st<t1:put(mus,chip(ch[(i//16)%len(ch)][[0,1,2,3,2,1,3,2][i%8]]*2),t0+i*st,g,(-.35,.35)[i%2]);i+=1
put(mus,pad([110,220,329.6],1.4,900,.5,.4),M(72.3),.5)
for k in range(15):t=M(73.1)+k*.105;click(t,.16);put(fx,chip(600*2**(k/12)),t,.17,rg.uniform(-.6,.6))
A7=[[220,277.2,329.6,440],[293.7,370,440,587],[246.9,293.7,370,493.9]]
arp(M(74.6),M(81.4),A7);[put(mus,taiko(58,.5),M(74.7)+k*.44,.42) for k in range(15)];whoosh(M(75.6),.6,1.0,0,500,5000);put(fx,taiko(110,.2),M(76.3),.4)
# 7 level one: coin, then nothing but the city
bed(M(92.1),M(93.7),[Gma],.5,1800,1.7);sparkle(M(92.5),.12);put(fx,zap(.35),M(92.6),.18);whoosh(M(93.1),.35,.8,.3,900,6000)
COIN=M(93.75);put(fx,chip(988,.09),COIN,.9);put(fx,np.sign(np.sin(2*np.pi*1319*T(.5)))*np.exp(-T(.5)*7)*.3,COIN+.09,.9);put(fx,taiko(160,.15),COIN-.03,.5)
arp(M(94.3),M(96.72),A7,.11,.26);put(fx,chip(1319,.12),M(96.75),.5)
q0,q1=M(98.2),M(103.4);put(mus,pad([55,82.4,110],q1-q0,320,.5,.8),q0,.4);[heart(M(99.7)+k*.95,.42) for k in range(2)]
# 8 no lightning: the hero theme starts and falls apart
lead(HERO[:4],M(103.0),.17,.3);put(fx,taiko(62,.8),M(103.0),.5);put(fx,taiko(62,.8),M(103.34),.6);fall(M(104.5),.9,.1);[put(mus,chip(f,.16),M(104.5)+i*.2,.3) for i,f in enumerate((587,494,392,277))]
put(fx,filt(rg.normal(size=int(.35*SR)),900)*np.exp(-T(.35)*9),M(104.75),.8);put(fx,bell(2200,1.0),M(105.9),.1,-.3)
bed(M(109.0),M(111.85),[Gmi,Dma],.5,1200,1.7);tune(M(110.9),[(587,.4),(740,.9)],.17)
# 9 the lantern man
put(mus,pad([98,146.8,233.1],3.6,700,.9,.9),M(112.2),.5);tune(M(112.8),[(440,.7),(587,1.1)],.16);bed(M(115.5),M(121.5),[Gmi,Dmi,Gma],.45,1100,2.6);tune(M(119.1),[(440,.5),(587,1.3)],.17)
f0=M(122.3);put(fx,zap(.3),f0,.1);put(fx,noise(1.2,2500,600,'x'),f0,.08);bed(f0,M(127.6),[Gma,Dmi,Gmi],.5,1300,2.4);tune(f0+.1,[(a,b*.8) for a,b in FATH],.24)
[heart(M(126.7)+k*(.82-.05*k),.5+.04*k) for k in range(6)];trem(M(128.3),BK-.15,[146.8,220,233],.3);tune(M(127.9),[(440,.5),(587,.8),(698,.6),(880,1.4)],.2);riser(M(129.6),BK-.05,.75);put(fx,boom(2.4),M(129.0),.5);sparkle(M(129.0),.12)
put(fx,boom(3.8),FILM,1.5);put(mus,braam(98,3),FILM,.9);put(mus,pad([146.8,220,293.7,370,440,587],3.2,3000,.02,.8),FILM+.05,.8);sparkle(FILM+.5,.15)

# --- mix
m_=rev(mus,2.4,.3)/np.percentile(abs(mus),99.6);f_=rev(fx,2.4,.24)/np.percentile(abs(fx),99.8);l_=rev(fl,2.8,.4)/.2
q=np.tanh(m_*.5+f_*.5)[:N]+.13*l_[:N]
v_=src;sm=lambda e,s:np.convolve(e,np.ones(int(s*SR))/int(s*SR),'same')
act=np.zeros(N)
for a,b,_ in SP:
    try:act[int((M(a)-.12)*SR):int((M(b-.02)+.2)*SR)]=1
    except Exception as e:print('line cut?',a,b)
act=sm(act,.22);G=np.full(N,1.0)
for a,b,k in((0,M(8.8),1.3),(T1-.3,TE,1.2),(TE,M(13.5),1.2),(M(20),M(24),2.0),(M(24),M(31.9),1.8),(r0,r1,1.4),(M(98.2),M(102.9),1.5),(M(105.2),M(108.1),.35),(M(112.2),M(121.5),1.3),(f0,M(127.6),1.2),(FILM-.2,D,1.1)):G[int(a*SR):int(b*SR)]=k
G=sm(G,.35);q=q*(1-.55*act)[:,None]*G[:,None]*.13*4.4
q[int(BK*SR)+int(.25*SR):int((FILM-.02)*SR)]*=.08
mix=(v_+q)[:N];mix[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];sf.write('raw.wav',mix/max(1,abs(mix).max()),SR,subtype='FLOAT')
db=lambda z:round(20*np.log10(rms(z)),1)
for a,b,_ in SP:
    try:i,j=int(M(a)*SR),int(M(b-.02)*SR);print(round(i/SR,1),db(v_[i:j]),db(q[i:j]),end=' | ')
    except:pass
print()
for s in range(0,int(D),4):print(s,db(mix[s*SR:(s+4)*SR]),end=' ')
sp.run(['ffmpeg','-v','error','-y','-i','raw.wav','-af','volume=2dB,alimiter=limit=.84:level=false,loudnorm=I=-14:TP=-1.2:LRA=14,aresample=48000','mix.wav'],check=True)

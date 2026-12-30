"""Episode 3: native Flow sound by the cut list, Father + Chayasura voices, music by emotion, effects -> mix.wav"""
import subprocess as sp,json,numpy as np,soundfile as sf
from shots import *
from sndlib import *;import sndlib as SL
END=3.6;D=FILM+END+.7
SL.mus,SL.fx,SL.vo=SL.start(D);mus,fx=SL.mus,SL.fx;N=int(D*SR)
raw,_=sf.read('src48.wav');src=np.zeros((N,2))
# spoken lines: source start, end, wanted loudness (1 = normal)
SP=[(11.10,11.80,.8),(12.36,13.12,.85),(14.26,15.05,1),(15.32,17.15,1),(17.42,18.5,.7),(23.9,24.65,.95),(25.05,25.82,.8),(26.3,26.78,.65),(27.4,29.46,.8),(35.45,36.05,.8),(36.2,37.12,1),(37.45,38.25,.95),(38.3,39.4,.75),(54.3,55.34,.85),(56.45,58.1,.9),(58.5,59.25,.8),(63.1,63.85,.7),(65.25,65.88,.72),(72.45,73.3,1.45),(92.9,95.0,1.05),(95.05,95.62,.8),(96.1,97.5,.7),(102.5,103.26,.85),(104.2,105.33,1.15),(105.62,106.93,1),(114.0,114.4,.6)]
SFX=[(31.6,34.8,.75),(70.0,71.5,.6),(73.3,76,.7),(114.0,114.5,.5)]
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
CH="asetrate=48000*0.84,aresample=48000,atempo=1.22,equalizer=f=110:t=q:w=1:g=7,equalizer=f=2600:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=2:attack=12:release=160"
def voice(f,af):
    sp.run(['ffmpeg','-v','error','-y','-i',f,'-af','aresample=48000,'+af,'-ac','1','/tmp/v.wav'],check=True);y,_=sf.read('/tmp/v.wav');a=np.where(abs(y)>.02)[0];return y[a[0]:a[-1]+4000]
yv=np.zeros_like(src);SAY=[]
def say(nm,y,t,g,rt,wet):
    y=y/rms(y);z=np.zeros((len(y)+int(rt*SR),2));z[:len(y)]=y[:,None];z=rev(z,rt,wet);i=int(t*SR);m=min(len(z),N-i);yv[i:i+m]+=z[:m]*ref*g;SAY.append((nm,round(t,2),round(t+len(y)/SR,2)))
T1=START('title');TE=T1+5.8;SLO=START('slow');BK=START('black')
say('father',voice('v/f1.wav','equalizer=f=250:t=q:w=1:g=3'),M(99.35),.8,2.8,.5)
say('y1',voice('v/y1a.wav',CH),SLO+.75,1.0,2.6,.36)
for s in SAY:print(s)
print('film',FILM,'nanna',M(102.5),'black',BK)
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

LV=[(587,.6),(740,.9),(659,.45),(587,.45),(494,.55),(587,1.1)]
# 1 love -> wonder
bed(0,M(14.0),[Dma,Gma,Bmi],.6,1500,2.6);tune(.3,LV,.17);sparkle(M(10.5),.09)
sparkle(M(14.0),.14);boing(M(14.2),.22);pz=[293.7,0,440,370,0,293.7,247,0,220,0,293.7,330]
pizz(M(14.2),M(19.4),pz,.21,.18);[put(mus,bell(f,1.2),M(17.5)+i*.2,.08) for i,f in enumerate((880,1175,1480))]
# 2 the army, title
q0=M(20.0);put(fx,boom(3.4),q0,1.0);drone(q0,T1+.2,1.1);trem(q0+.7,T1,[146.8,155.6,220,233],.34);[scare(M(t),.16) for t in(21.3,)];[heart(q0+.4+k*.75,.55) for k in range(4)]
ti=T1+(168-100)/24;riser(T1-1.0,T1,.6);put(fx,thunder(2.8),T1-.05,1.4);put(fx,boom(3.6),T1,1.3);put(mus,braam(36.7,3),T1,1);trem(T1+.4,ti,[293.7,370,440],.45);[put(fx,taiko(62,.8),T1+.4+k*.3,.45+.06*k) for k in range(8)];riser(ti-1.4,ti,.7)
put(fx,boom(4),ti,1.7);put(mus,braam(73.4,3.2),ti,1.1);put(mus,braam(110,3),ti+.05,.5);put(mus,pad([73.4,146.8,220,293.7,370,440,587],3.2,3200,.03,1.0),ti,1.1);sparkle(ti+.15,.16)
drone(M(23.05),M(26.7),.8);[pizz(M(t),M(t)+.3,[f],.21,.22) for t,f in((24.0,293.7),(25.2,247),(26.35,196))]
pop(M(27.5),420,.35);[put(mus,bell(f,1.0),M(28.2)+i*.22,.07) for i,f in enumerate((587,494,440))]
# 3 the hero fails
bed(M(29.6),M(31.8),[Dma,Gma],.7,2600,1.2);[put(fx,taiko(62,.8),M(29.8)+k*.45,.35) for k in range(4)];sparkle(M(30.7),.14);whoosh(M(31.75),.7,1.0);boing(M(32.5),.4);put(fx,boom(1.6),M(32.75),.6)
[pop(M(34.0)+k*.2,600-60*k,.16) for k in range(3)]
pizz(M(35.3),M(39.4),pz,.21,.18)
# 4 the confession
c0=M(52.3);sparkle(M(51.95),.07);put(fx,thunder(2.6),M(53.8),.35);tune(M(52.9),SAD,.19);bed(c0,M(56.3),[Gmi,Dmi],.5,1000,2.6)
tune(M(55.75),[(440,.5),(523,.5),(587,.9)],.13);bed(M(56.3),M(59.9),[Gmi,Dma],.55,1300,2.4);tune(M(58.3),LV[:4],.18)
# 5 trust: heartbeat that slows down, no music
t=M(60.2)
for d in(.72,.8,.9,1.02,1.16,1.32,1.5):
    if t<M(68.6):heart(t,.62)
    t+=d
put(fx,thunder(2.2),M(61.9),.18);put(fx,noise(6,400,900,'n') if 0 else np.zeros(10),M(61),0)
# 6 triumph
sparkle(M(70.15),.14);put(mus,pad(Bmi,2.6,1800,.6,.5),M(69.9),.8);riser(M(70.9),M(72.5),1.0);[put(fx,taiko(62,.8),M(70.9)+k*.27,.4+.08*k) for k in range(6)]
v=M(72.5);put(fx,thunder(2.8),v,2.0);put(fx,thunder(2.6),v+.25,1.2);put(fx,boom(4),v,2.1);put(mus,braam(73.4,3.6),v,1.3);put(fx,zap(.5),v+.03,.6)
drive(v+.35,M(77.4),[Dma,Gma,Bmi,Am_],.85,1.5);bed(v+.1,M(78.7),[Dma,Gma,Bmi,Am_],1.0,3000,1.5);lead([587,587,740,880,0,880,1175,0,1175,880,740,880],v+.4,.38,.24);whoosh(M(73.6),1.3,1.2,0,300,5000)
[put(mus,bell(f,1.4),M(75.2)+i*.21,.07,-.6+.12*i) for i,f in enumerate((1175,1480,1760,1480,1175,1480,1760,2349,1760,1480,1175))]
# 7 joy that freezes: the pizzicato loses its notes
w0=M(89.1);bed(w0,M(95.3),[Dma,Gma],.6,2000,2.0);pizz(w0,M(95.0),pz,.2,.22);pop(M(95.1),700,.4);sparkle(M(95.2),.1);pizz(M(95.6),M(96.9),[293.7,0,440,0,0,370],.24,.18);[pizz(M(t),M(t)+.3,[f],.24,.15) for t,f in((97.3,293.7),(98.1,220))]
put(fx,noise(1.2,5000,400,'x') if 0 else np.zeros(10),0,0);put(mus,pad([146.8,155.6],2.2,700,.8,.8),M(97.4),.5)
# 8 the voice
put(mus,pad([146.8,220,293.7,440],4.4,1500,1.4,1.4),M(98.9),.8);tune(M(99.0),FATH,.2);[heart(M(103.7)+k*.6,.55) for k in range(5)]
bed(M(102.4),M(107.5),[Gma,Dma],.75,2000,2.6);tune(M(103.3),[(440,.5),(587,.7),(740,.6),(880,1.2)],.16);trem(M(104.1),M(106.6),[293.7,440],.2)
put(mus,pad([293.7,440,587,740,880],2.6,3400,.7,1.0),M(105.9),.9);sparkle(M(106.6),.14)
# 9 loss: three seconds of nothing, one lone flute
put(fx,boom(3.4),M(108.35),.55);tune(M(111.4),[(440,.8),(587,1.0),(523,.7),(440,1.7)],.2);[heart(M(112.9)+k*1.05,.42) for k in range(3)]
drone(M(114.9),BK,1.0);put(mus,braam(36.7,4),SLO+.2,.9);trem(SLO+.3,BK-.3,[146.8,155.6],.18);put(fx,noise(.5,1800,200,'x'),BK-.3,.6)
put(fx,boom(3.8),FILM,1.5);put(mus,braam(98,3),FILM,.9);put(mus,pad([146.8,220,293.7,370,440,587],3.2,3000,.02,.8),FILM+.05,.8);sparkle(FILM+.5,.15)
# --- mix
m_=rev(mus,2.4,.3)/np.percentile(abs(mus),99.6);f_=rev(fx,2.4,.24)/np.percentile(abs(fx),99.8);l_=rev(fl,2.8,.4)/.2
q=np.tanh(m_*.5+f_*.5)[:N]+.13*l_[:N]
v_=src+yv;sm=lambda e,s:np.convolve(e,np.ones(int(s*SR))/int(s*SR),'same')
act=np.zeros(N)
for a,b,_ in SP:
    try:act[int((M(a)-.12)*SR):int((M(b-.02)+.2)*SR)]=1
    except Exception as e:print('line cut?',a,b)
for _,a,b in SAY:act[int((a-.1)*SR):int((b+.15)*SR)]=1
act=sm(act,.22);G=np.full(N,1.0)
for a,b,k in((M(14.1),M(19.4),2.6),(T1-.3,TE,1.2),(TE,M(29.5),1.3),(M(29.6),M(39.4),2.3),(M(52),M(59.9),1.3),(v-.1,M(78.6),1.3),(w0,M(97),1.6),(M(98.9),M(107.5),1.2),(FILM-.2,D,1.1)):G[int(a*SR):int(b*SR)]=k
G=sm(G,.35);q=q*(1-.55*act)[:,None]*G[:,None]*.13*4.4
q[int(BK*SR)+int(.25*SR):int((FILM-.02)*SR)]*=.08
mix=(v_+q)[:N];mix[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];sf.write('raw.wav',mix/max(1,abs(mix).max()),SR,subtype='FLOAT')
db=lambda z:round(20*np.log10(rms(z)),1)
for a,b,_ in SP:
    try:i,j=int(M(a)*SR),int(M(b-.02)*SR);print(round(i/SR,1),db(v_[i:j]),db(q[i:j]),end=' | ')
    except:pass
print()
for n_,a,b in SAY:a,b=int(a*SR),int(b*SR);print(n_,db(v_[a:b]),db(q[a:b]),end=' | ')
print()
for s in range(0,int(D),4):print(s,db(mix[s*SR:(s+4)*SR]),end=' ')
sp.run(['ffmpeg','-v','error','-y','-i','raw.wav','-af','volume=2dB,alimiter=limit=.84:level=false,loudnorm=I=-14:TP=-1.2:LRA=14,aresample=48000','mix.wav'],check=True)

"""Episode 2, new story: native Flow sound by the cut list, Chayasura voices, music by emotion, effects -> mix.wav"""
import subprocess as sp,json,numpy as np,soundfile as sf
from shots import *
from sndlib import *;import sndlib as SL
END=3.6;D=FILM+END+.7
SL.mus,SL.fx,SL.vo=SL.start(D);mus,fx=SL.mus,SL.fx;N=int(D*SR)
raw,_=sf.read('src48.wav');src=np.zeros((N,2))
# spoken lines (source seconds)
SP=[(3.66,4.15),(4.78,5.55),(6.15,6.45),(7.1,7.8),(8.05,8.92),(13.5,14.85),(15.18,16.05),(17.55,18.8),(23.8,24.25),(24.98,26.5),(26.85,28.35),(32.2,33.7),(34.2,35.15),(35.45,36.8),(37.45,38.6),(39.0,40.35),(41.05,42.3),(67.35,69.4),(79.75,82.2),(88.05,90.05),(91.95,92.9),(98.6,99.92),(100.55,103.02),(103.35,104.05),(117.7,119.05),(119.6,120.08),(120.45,122.85)]
SFX=[(20.3,23.8,.8),(104.05,109.5,.8),(115.6,117.4,.8)]
rms=lambda z:np.sqrt((z**2).mean()+1e-12)
g=np.full(len(raw),.34)
for a,b,k in SFX:g[int(a*SR):int(b*SR)]=k
lv=[rms(raw[int(a*SR):int(b*SR)]) for a,b in SP];ref=np.median(lv)
for (a,b),l in zip(SP,lv):g[int(a*SR):int(b*SR)]=np.clip((ref/l)**.75,.62,1.7)
k=int(.05*SR);g=np.convolve(g,np.ones(k)/k,'same');raw=raw[:,:]*g[:len(raw),None]
x=int(.03*SR)
for a,b,*r,m in SEG:
    if r[-1] in('title','mem'):continue
    w=raw[int(a/24*SR):int(b/24*SR)].copy();w[:x]*=np.linspace(0,1,x)[:,None];w[-x:]*=np.linspace(1,0,x)[:,None];i=int(m/24*SR);src[i:i+len(w)]+=w[:N-i]
# --- added voices
CH="asetrate=48000*0.84,aresample=48000,atempo=1.22,equalizer=f=110:t=q:w=1:g=7,equalizer=f=2600:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=2:attack=12:release=160"
def voice(f,af):
    sp.run(['ffmpeg','-v','error','-y','-i',f,'-af','aresample=48000,'+af,'-ac','1','/tmp/v.wav'],check=True);y,_=sf.read('/tmp/v.wav');a=np.where(abs(y)>.02)[0];return y[a[0]:a[-1]+4000]
yv=np.zeros_like(src);SAY=[]
def say(nm,y,t,g,rt,wet):
    y=y/rms(y);z=np.zeros((len(y)+int(rt*SR),2));z[:len(y)]=y[:,None];z=rev(z,rt,wet);i=int(t*SR);m=min(len(z),N-i);yv[i:i+m]+=z[:m]*ref*g;SAY.append((nm,round(t,2),round(t+len(y)/SR,2)))
T1=START('title');ME=START('mem')
n=raw[int(79.79*SR):int(80.1*SR)].mean(1);n=n*np.minimum(1,np.arange(len(n))[::-1]/(.05*SR));sf.write('/tmp/n.wav',n,SR)
say('naanna',voice('/tmp/n.wav','atempo=0.8'),ME+.28,.85,2.6,.55)
say('y1',voice('v/y1.wav',CH),M(59.7),1.0,2.2,.3)
y1e=SAY[-1][2];say('y0',voice('v/y0.wav',CH),y1e+.6,1.0,2.2,.3)
say('y2',voice('v/y2.wav',CH),M(69.75),1.05,2.2,.3)
say('y3',voice('v/y3.wav',CH),max(SAY[-1][2]+.45,M(73.6)),1.05,2.2,.3)
say('y4',voice('v/y4.wav',CH),M(82.55),1.1,2.6,.36)
say('y5',voice('v/y5.wav',CH),M(123.95),1.15,3.0,.42)
for s in SAY:print(s)
print('Arjun name line',M(67.42),'naanne',M(79.82),'chinni call',M(88.1),'film',FILM)
# --- instruments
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
# 1 wonder
bed(0,9.2,[Dma,Gma,Bmi],.55);sparkle(.5,.12);sparkle(3.0,.08)
for i,f in enumerate((587,740,880,740,659,587,740,494,587,740,880,1175)):put(mus,bell(f,1.3),1.0+i*.62,.1,-.4+.07*i)
sparkle(M(8.9),.1)
# 2 fear, memory of Father
th(M(11.3),.9,.3);put(fx,boom(2.6),M(11.3),.7);drone(M(10.6),T1-.2,.75);[heart(M(11.6)+k*.92,.62) for k in range(6)]
th(M(13.6),.5,.4);put(mus,pad([146.8,220,293.7,349.2],3.6,1800,.4,1.2),ME-.3,.85);tune(ME-.05,FATH[:3],.17)
tune(M(16.05),SAD,.2);bed(M(16.0),T1,[Gmi,Dmi],.5,1100)
# title
ti=T1+ (168-100)/24;riser(T1-1.0,T1,.5);put(fx,thunder(2.8),T1-.05,1.5);put(fx,boom(3.6),T1,1.3);put(mus,braam(36.7,3),T1,1);trem(T1+.4,ti,[293.7,370,440],.45);[put(fx,taiko(62,.8),T1+.4+k*.3,.45+.06*k) for k in range(8)];riser(ti-1.4,ti,.7)
put(fx,boom(4),ti,1.7);put(mus,braam(73.4,3.2),ti,1.1);put(mus,braam(110,3),ti+.05,.5);put(mus,pad([73.4,146.8,220,293.7,370,440,587],3.6,3200,.03,1.2),ti,1.1);sparkle(ti+.15,.16)
# 3-4 comedy, then his confession
whoosh(M(20.6),.6,.7);sparkle(M(21.0),.13);boing(M(22.3),.3);pop(M(23.95),700,.5);[pop(M(23.95)+.12*k,520+90*k,.3) for k in range(1,4)]
pz=[293.7,0,440,370,0,293.7,247,0,220,0,293.7,330]
pizz(M(21.4),M(36.9),pz,.21,.22) if 0 else [pizz(a,b,pz,.21,.2) for a,b in((M(21.6),M(28.6)),(M(31.95),M(36.9)))]
sparkle(M(32.0),.1);tune(M(37.3)-.1,SAD,.15);bed(M(37.1),M(43.6),[Gmi,Dmi],.5,1100);tune(M(41.05),[(587,.6),(740,.8),(659,.5),(587,1.2)],.15)
# 5 time stops
f0=M(43.7);put(fx,boom(4),f0,1.4);put(mus,braam(36.7,3.4),f0,.9);put(fx,noise(1.0,6000,300,'x'),f0-.6,.5);drone(f0+.2,M(67.2),1.0);[heart(f0+1.6+k*1.25,.5) for k in range(15)]
[put(fx,bell(f,2.6),f0+1.2+i*2.3,.07,p) for i,(f,p) in enumerate(((1245,-.5),(1175,.5),(1245,.2),(1109,-.3)))]
put(mus,braam(41.2,3),M(49.95),.8);[step(M(57.5)+k*.62,.32) for k in range(4)];put(fx,boom(3),M(61.6),.8)
trem(M(64.3),M(67.2),[146.8,155.6,220],.25)
# 6 the offer: Father in the lantern
put(fx,boom(2.6),M(69.6),.6);drone(M(67.4),M(78.2),.7);sparkle(M(74.0),.1,(587,740,880,1175))
put(mus,pad([146.8,220,293.7,370,440],5.2,1700,1.0,1.4),M(73.8),.75);tune(M(74.6),FATH,.19)
# 7 the choice
bed(M(78.4),M(82.5),[Gma,Dma],.55,1400);tune(M(78.3),[(440,.5),(587,.9)],.14)
h=M(82.5);put(mus,braam(36.7,3.4),h,1.1);put(fx,boom(3.4),h,1.0);trem(h+.4,h+4,[146.8,155.6,220],.35);whoosh(M(86.0),.8,1.6,-.4,200,3000)
# 8 the shadows
s8=M(87.0);drone(s8,M(96.2),1.0);[scare(M(t),.22) for t in(87.6,)];[heart(s8+k*.62,.55+.02*k) for k in range(14)];trem(s8+.8,M(91.8),[146.8,155.6,220,233],.36);[whoosh(M(t),.4,.9,p,200,2200) for t,p in((89.4,-.7),(90.4,.7))]
b8=M(92.9);put(fx,boom(3),b8,1.0);put(mus,braam(73.4,3),b8,.8);bed(b8,M(96.2),[Bmi],.6,1800);[put(fx,zap(.25),M(94.2)+k*.5,.18) for k in range(4)];riser(M(94.4),M(96.2),.5)
# 9 the birth of Vajran
bed(M(98.3),M(103.2),[Bmi,Gma],.5,1500);[put(fx,taiko(62,.8),M(98.3)+k*.55,.3+.045*k) for k in range(9)];trem(M(100.6),M(103.3),[220,293.7,370],.35);riser(M(101.6),M(103.35),1.0)
v=M(103.95);put(fx,thunder(2.8),v,1.9);put(fx,thunder(2.6),v+.3,1.2);put(fx,boom(4),v,2.0);put(mus,braam(73.4,3.6),v,1.2);put(fx,zap(.5),v+.05,.7);riser(M(105.2),M(107.5),.9);trem(v+.6,M(107.5),[293.7,370,440,587],.45);[put(fx,taiko(60,.8),v+.8+k*.3,.5+.05*k) for k in range(9)]
V=M(107.55);put(fx,boom(4),V,2.0);put(fx,thunder(2.8),V+.02,1.3);put(mus,braam(73.4,3.6),V,1.3)
drive(V+.3,M(114.6),[Dma,Gma,Bmi,Am_],.85,1.7);bed(V,M(115.5),[Dma,Gma,Bmi,Am_],1.0,3000,1.7)
lead([587,587,740,880,0,880,740,659,587,0,494,587,740,740,659,587,880,0,1175,1175],V+.3,.34,.24)
put(fx,boom(3.6),M(115.6),1.5);whoosh(M(115.7),1.0,1.2,0,300,5000);put(mus,braam(73.4,3),M(115.6),.8);[whoosh(M(116.1)+k*.25,.35,.6,-.7+k*.45,400,3500) for k in range(4)]
# 10 love, then the threat
bed(M(116.6),M(123.9),[Dma,Gma,Bmi],.65,1500,2.6);tune(M(116.9),LOVE,.19);[put(mus,bell(f,1.6),M(119.5)+i*.45,.09) for i,f in enumerate((587,740,880,1175,880,740,587,740))]
z=M(123.75);put(fx,thunder(2.8),z,1.3);put(mus,braam(36.7,3.6),z+.05,1.2);drone(z,FILM+1.2,1.0);put(fx,boom(3.8),FILM,1.5);put(mus,braam(98,3),FILM,.9);put(mus,pad([146.8,220,293.7,370,440,587],3.2,3000,.02,.8),FILM+.1,.8);sparkle(FILM+.5,.15)
# --- mix
m_=rev(mus,2.4,.3)/np.percentile(abs(mus),99.6);f_=rev(fx,2.4,.24)/np.percentile(abs(fx),99.8);l_=rev(fl,2.8,.4)/.2
q=np.tanh(m_*.5+f_*.5)[:N]+.13*l_[:N]
v_=src+yv;sm=lambda e,s:np.convolve(e,np.ones(int(s*SR))/int(s*SR),'same')
act=np.zeros(N)
for a,b in SP:
    try:act[int((M(a)-.12)*SR):int((M(b)+.18)*SR)]=1
    except Exception as e:print('line cut?',a,b)
for _,a,b in SAY:act[int((a-.1)*SR):int((b+.15)*SR)]=1
act=sm(act,.22);G=np.full(N,1.0)
for a,b,k in((T1-.3,T1+5.8,1.2),(M(21),M(36.95),2.2),(M(37.1),M(43.5),1.35),(M(43.6),M(67),.95),(v-.1,M(115.4),1.25),(M(116.6),FILM,.95),(FILM-.6,D,1.1)):G[int(a*SR):int(b*SR)]=k
G=sm(G,.35);q=q*(1-.55*act)[:,None]*G[:,None]*ref*4.6
mix=(v_+q)[:N];mix[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None];sf.write('raw.wav',mix/max(1,abs(mix).max()),SR)
db=lambda z:round(20*np.log10(rms(z)),1)
for a,b in SP:
    a,b=int(M(a)*SR),int(M(b)*SR);print(round(a/SR,1),'line',db(v_[a:b]),'bed',db(q[a:b]),end=' | ')
print()
for n_,a,b in SAY:a,b=int(a*SR),int(b*SR);print(n_,db(v_[a:b]),db(q[a:b]),end=' | ')
print()
for s in range(0,int(D),4):print(s,db(mix[s*SR:(s+4)*SR]),end=' ')
sp.run(['ffmpeg','-v','error','-y','-i','raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000','mix.wav'],check=True)
json.dump(dict(say=SAY,film=FILM,D=D),open('snd.json','w'))

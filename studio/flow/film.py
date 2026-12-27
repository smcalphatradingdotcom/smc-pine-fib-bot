import subprocess as sp,sys,json,numpy as np,soundfile as sf,cv2
from sndlib import *;import sndlib as S
R='/home/claude/smc-pine-fib-bot/ai/flow/ep1/';FPS=24
def small(p,a,b):
    c=cv2.VideoCapture(p);c.set(1,a);o=[]
    for _ in range(b-a):
        k,i=c.read()
        if not k:break
        o.append(cv2.resize(i,(90,160)).astype(int))
    return o
nf=lambda p:int(cv2.VideoCapture(p).get(7))
P=[R+f'm{i}.mp4' for i in(1,2,3)];n=[nf(p) for p in P]
# joins: the first frame of a piece is somewhere near the end of the piece before; cut 14 frames before that piece's end
seg=[];st=0
for i in(0,1):
    B=small(P[i+1],0,1)[0];A=small(P[i],n[i]-260,n[i]);d=[abs(x-B).mean() for x in A];off=n[i]-260+int(np.argmin(d));cut=n[i]-14
    a=small(P[i],cut,cut+1)[0];C=small(P[i+1],cut-off-6,cut-off+7);e=[abs(a-x).mean() for x in C];j=cut-off-6+int(np.argmin(e))
    print('join',i,'offset',off,round(min(d),2),'cut',cut,'->',j,round(min(e),2));seg.append((i,st,cut));st=j
seg.append((2,st,n[2]));print(seg,n)
t0=[0];[t0.append(t0[-1]+(b-a)/FPS) for _,a,b in seg];FILM=t0[-1];END=3.6;D=FILM+END
G=lambda i,t:t0[i]+t-seg[i][1]/FPS   # time in piece i -> film time
json.dump(dict(seg=seg,t0=t0),open('info.json','w'));print('film',FILM,t0)
# dialogue and effects that Flow made
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2)
src=np.zeros((int(D*SR)+SR,2));x=int(.03*SR)
for k,(i,a,b) in enumerate(seg):
    w=rd(P[i])[max(0,int(a/FPS*SR)-(x if k else 0)):int(b/FPS*SR)+x].copy();s=int(t0[k]*SR)-(x if k else 0)
    if k:w[:2*x]*=np.linspace(0,1,2*x)[:,None]
    w[-2*x:]*=np.linspace(1,0,2*x)[:,None];src[s:s+len(w)]+=w
# music and extra weight
S.mus,S.fx,S.vo=S.start(D);mus,fx,vo=S.mus,S.fx,S.vo
Dm=[146.8,220,293.7,370];Gm=[196,246.9,293.7,392];Bm=[123.5,185,246.9,293.7];A_=[110,220,277.2,329.6]
def bed(a,b,c,g,cut=1100,step=2.6):
    t=a;k=0
    while t<b-.2: d=min(step,b-t);put(mus,pad(c[k%len(c)],d+.8,cut,.6,.8),t,g);t+=step;k+=1
def arp(a,b,notes,st,g):
    t=a;k=0
    while t<b: put(mus,pluck(notes[k%len(notes)],.9),t,g,(-.35,.35)[k%2]);t+=st;k+=1
gl=G(0,24.3);cr=G(0,26.6);bu=G(0,29.6);dn=G(0,33.2)
bed(0,11,[Dm,Gm],.5);arp(.4,10.6,(587,740,880,740,659,587,740,494),.62,.17)
pizz(12.2,gl-.3,[587,0,698,587,0,784,698,0,494,0,587,494,0,440,0,0],.24,.15)
riser(gl-.4,cr,.5);drone(gl,cr+.4,.7);sparkle(gl+.2,.1);put(fx,boom(2.8),cr,1.0);put(mus,braam(73.4,2.6),cr,.8);trem(cr+.6,bu,[293.7,349,440],.35)
put(fx,boom(3.4),bu,1.3);put(mus,braam(98,2.8),bu,.8);bed(bu,G(1,9.5),[Gm,Dm,A_,Bm],.95,2400,2.4);[whoosh(bu+.2+i*.22,.45,.6,-.8+i*.27) for i in range(7)]
bed(G(1,9.5),G(1,19.4),[Dm,Gm],.6,1500);arp(G(1,11),G(1,19),(880,1175,1480,1175,988,1480),.5,.1)
bt=G(1,23.65);riser(G(1,20.5),bt,.8);trem(G(1,20.5),bt,[293.7,370,440],.45);put(fx,boom(3.6),bt,1.5);put(mus,braam(73.4,2.6),bt,.8);bed(bt,G(1,29.6),[Dm,A_,Bm],1.0,2800,2.2);sparkle(bt+.5,.16)
pt=G(1,30.3);riser(pt-.5,pt+.8,.5);ld=G(1,32.6);put(fx,boom(1.0),ld,.7);boing(ld-.7,.3);pizz(ld+.4,G(2,14.2),[523,659,784,659,880,784,659,523],.2,.16)
vi=G(2,14.4);fc=G(2,17.0);drone(vi,G(2,23.3),1.2);riser(vi,fc,.8);put(fx,boom(3.8),fc,1.4);put(mus,braam(36.7,3),fc,1.2);[heart(fc+1+i*.75,.55) for i in range(5)]
ask=G(2,24.6);trem(ask-1,FILM-.4,[293.7,311,440],.35);[heart(ask+i*.7,.5) for i in range(int((FILM-ask)/.7))]
put(fx,boom(3.4),FILM,1.4);put(mus,braam(73.4,3),FILM,1);put(mus,pad([146.8,220,293.7,370,440,587],3.2,3000,.02,.8),FILM,.9);sparkle(FILM+.5,.16)
# Chayasura: "Dorikavu, Arjun!"
y,_=sf.read('/home/claude/v3d/tr/ep/ep01/v_old/y1.wav');y=y if y.ndim==1 else y.mean(1);yt=G(2,18.3);yv=np.zeros_like(src);i=int(yt*SR);y=y/np.sqrt((y**2).mean());yy=np.zeros((len(y)+SR*2,2));yy[:len(y)]+=y[:,None];yy=rev(yy,2.0,.3)
lvl=lambda z:np.sqrt((z**2).mean());ref=lvl(src[int(1*SR):int(9*SR)]);m=min(len(yy),len(yv)-i);yv[i:i+m]=yy[:m]*ref*1.7
print('chaya at',round(yt,2),'len',round(len(y)/SR,2))
m_=rev(mus,2.2,.28);f_=rev(fx,2.4,.24);q=np.tanh((m_/np.percentile(abs(m_),99.6)*.5+f_/np.percentile(abs(f_),99.8)*.5))
talk=json.load(open('talk.json')) if len(sys.argv)>1 and sys.argv[1]=='t' else []
v=src+yv;env=np.abs(v).max(1);k=int(.25*SR);env=np.convolve(env,np.ones(k)/k,'same');duck=1-.6*np.clip(env/(ref*1.2),0,1)
L=len(v);g=np.full(L,5.0);g[int(FILM*SR):]=11;g=np.convolve(g,np.ones(2400)/2400,"same");q=q[:L]*duck[:L,None]*ref*g[:,None];mix=(v+q)[:int(D*SR)];mix[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
sf.write('raw.wav',mix/max(1,abs(mix).max()),SR)
db=lambda z:round(20*np.log10(lvl(z)+1e-6),1)
for s in range(0,int(D),4):a,b=s*SR,(s+4)*SR;print(s,'film',db(v[a:b]),'music',db(q[a:b]),end=' | ')
print()
sp.run(['ffmpeg','-v','error','-y','-i','raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000','mix.wav'],check=True)

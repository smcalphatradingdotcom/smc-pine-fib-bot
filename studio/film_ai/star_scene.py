import subprocess as sp,json,numpy as np,soundfile as sf,sys
sys.path.insert(0,'.')
from sndlib import *;import sndlib as S
R='/home/claude/smc-pine-fib-bot/'
C=[('video2/p01','c1',5.1,1.0),('stars/p01b','a1',3.95,1.0),('stars/p02','a2',3.7,1.35),('stars/p03','c2',5.1,1.05),('stars/p04','a3',6.4,1.0)]
i=[];f='';t=0;st=[]
for n,(v,a,d,g) in enumerate(C):
    d=round(d*24)/24;i+=['-i',f'{R}ai/out/{v}.mp4'];f+=f'[{n}:v]trim=0:{d},setpts=PTS-STARTPTS,fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:.35,setsar=1[v{n}];';st.append((t,d));t+=d
D=t;S.mus,S.fx,S.vo=S.start(D);mus,fx,vo=S.mus,S.fx,S.vo
A,B,K,L,E=[s for s,_ in st]
crickets(0,K);crickets(L,D)
put(mus,pad([146.8,220,293.7,370],K+.2,900,.8,.3),0,.45);[put(mus,pluck(q,.9),.3+j*.62,.2,(-.3,.3)[j%2]) for j,q in enumerate((587,740,880,740,659,587,740,494,587,740,880,988,880,740))]
import cv2
cap=cv2.VideoCapture(R+'ai/out/stars/p02.mp4');br=[]
while 1:
    o,im=cap.read()
    if not o:break
    br.append(cv2.resize(im,(32,56)).mean())
br=np.array(br);print([(j/24,round(x)) for j,x in enumerate(br) if j%3==0])
fl=[j for j in range(1,len(br)) if br[j]-br[j-1]>12 and br[j]>np.median(br)+12];ev=[]
for j in fl:
    if not ev or j/24-ev[-1]>.6: ev.append(j/24)
print('flashes',ev)
th(K+.02,1.3);put(fx,boom(2),K+.02,.8)
for e in ev:
    if e>.6: th(K+e,1.2);put(fx,boom(1.8),K+e,.7)
[heart(K+1.2+j*.6,.5) for j in range(3)]
pizz(L+.1,L+5,[587,0,698,587,0,784,698,0],.24,.17);pizz(E,E+6,[494,0,587,494,0,440,0,0],.24,.16)
th(E+5.2,.35)
for (s,d),(v,a,_,g) in zip(st,C):
    x,_r=sf.read(f'{R}ai/snd/ep1/{a}.wav');put(vo,x*g,s)
env=np.abs(vo).max(1);k=int(.12*SR);env=np.convolve(env,np.ones(k)/k,'same');duck=1-.62*np.clip(env/.08,0,1)
m_=rev(mus,2.2,.28);f_=rev(fx,2.4,.24);bed=np.tanh((m_/np.percentile(abs(m_),99.5)*.3+f_/np.percentile(abs(f_),99.7)*.42)*1.1)
w=bed*duck[:,None];m=(w+rev(vo,1.2,.07)*1.6)[:int(D*SR)];m[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))[:,None]
for (s,d),c in zip(st,C):
    q=slice(int((s+.4)*SR),int((s+d-.6)*SR));r=lambda z:20*np.log10(np.sqrt((z[q]**2).mean())+1e-6);print(c[1],round(r(vo*1.6)-r(w),1),'dB')
sf.write('raw.wav',m,SR)
f+=''.join(f'[v{n}]' for n in range(5))+'concat=n=5:v=1[v]'
o='/home/claude/v3d/out/vajraverse-ep1-star-scene.mp4'
sp.run(['ffmpeg','-v','error','-y',*i,'-i','raw.wav','-filter_complex',f,'-map','[v]','-map','5:a','-af','loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',o],check=True);print(D)

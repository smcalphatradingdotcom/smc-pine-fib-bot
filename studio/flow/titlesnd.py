import numpy as np,soundfile as sf,subprocess as sp
from sndlib import *;import sndlib as S
D=11.6;S.mus,S.fx,S.vo=S.start(D);mus,fx,vo=S.mus,S.fx,S.vo
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2)
s=rd('/home/claude/smc-pine-fib-bot/ai/flow/title.mp4');s=s[:10*SR].copy();s[-SR:]*=np.linspace(1,0,SR)[:,None]
drone(0,4.4,1.1);[heart(.5+k*.9,.6) for k in range(4)];trem(1.6,4.2,[146.8,220,233],.35);riser(2.2,4.4,.9);sparkle(1.1,.12)
put(fx,boom(4),4.5,1.7);put(mus,braam(36.7,3),4.5,1.1);[put(fx,taiko(62,.8),5.0+k*.24,.4+.05*k) for k in range(8)]
trem(5,6.95,[293.7,370,440],.5);riser(5.6,6.95,.7)
put(fx,boom(4),7.0,1.8);put(mus,braam(73.4,3.6),7.0,1.2);put(mus,braam(110,3),7.05,.6)
put(mus,pad([73.4,146.8,220,293.7,370,440,587],4.6,3200,.03,1.6),7.0,1.3);sparkle(7.15,.17);sparkle(8.9,.12)
m=rev(mus,2.8,.32);f=rev(fx,2.6,.26);q=np.tanh(m/np.percentile(abs(m),99.6)*.6+f/np.percentile(abs(f),99.8)*.6)
n=int(D*SR);v=np.zeros((n,2));v[:len(s)]=s;rm=lambda z:np.sqrt((z**2).mean());x=q[:n]/rm(q[:n])+v/rm(v)*.75
x[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))[:,None];sf.write('/tmp/t.wav',x/abs(x).max(),SR)
sp.run('ffmpeg -v error -y -i /tmp/t.wav -af loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000 title.wav',shell=True,check=True)

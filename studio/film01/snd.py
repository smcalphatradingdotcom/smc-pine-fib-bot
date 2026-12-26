import sys,json;sys.path.insert(0,'.')
from sndlib import *;import sndlib as S
info=json.load(open('film01/info.json'));c={n:t for n,t,d in info['cuts']};S.mus,S.fx,S.vo=S.start(info['dur']);mus,fx,vo=S.mus,S.fx,S.vo
D_=[146.8,220,293.7,370]
k=0;put(fx,boom(2.4),k,.9);put(mus,braam(73.4,2),k,.8);trem(k,k+2,[293.7,440,587],.6);[put(fx,zap(.25),k+.1+i*.22,.2,rg.uniform(-.6,.6)) for i in range(8)];riser(.6,2.0,.9)
k=c['title'];put(fx,boom(3),k,1);put(mus,pad([146.8,220,293.7,370,440,587],1.9,3000,.02,.3),k,.9);[put(mus,bell(f,2),k+.3+i*.09,.18) for i,f in enumerate((587,740,880,1175))]
k=c['stars'];crickets(k,c['hush']+.2);put(mus,pad(D_,5.6,900,.8,.4),k,.5);[put(mus,pluck(f,.9),k+.3+i*.62,.22,(-.3,.3)[i%2]) for i,f in enumerate((587,740,880,740,659,587,740,494))]
k=c['thunder'];th(k+.05,1.4);put(fx,boom(1.6),k+.05,.8);step(k+.75,.5)
pizz(c['tease'],c['tease']+2.9,[587,0,698,587,0,784,698,0],.24,.2);pizz(c['deny'],c['deny']+3.2,[494,0,587,494,0,440,0,0],.24,.2)
k=c['hush'];put(fx,noise(1.7,120,900,'x'),k,.6);[heart(k+.3+i*.7,.4) for i in range(2)]
k=c['crack'];put(fx,boom(3.4),k,1.3);th(k,1.2);shatter(k,1);put(mus,braam(36.7,3),k,1);drone(k,c['seven'],1.1);trem(k+.8,c['seven'],[293.7,311],.35)
k=c['seven'];put(fx,boom(2.2),k,.8);put(mus,pad([233,349,466,587],3.5,2600,.1,.2),k,1);put(mus,pad([146.8,174.6,220],3.5,1400,.1,.2),k,.9);[whoosh(k+.4+i*.3,.6,.7,-.8+i*.28,500,5200) for i in range(7)];[put(fx,bell(f,1.4),k+.2+i*.3,.18) for i,f in enumerate((1175,1397,1568,1760,2093,2349))]
k=c['fall1'];put(fx,noise(1.6,300,7500),k,1);[put(mus,taiko(58,.6),k+i*.4,.7) for i in range(4)]
k=c['go'];trem(k,c['fear'],[293.7,349,440],.5);[put(mus,taiko(56,.5),k+i*.42,.6) for i in range(11)]
k=c['fear'];[heart(k+.1+i*.62,.95) for i in range(4)];put(fx,noise(2.4,100,500,'x'),k,.4)
k=c['call'];drone(k,k+3.3,.5);[heart(k+.2+i*.55,.6) for i in range(5)]
k=c['run1'];hit(k,.7);fightd(k,c['catch'],[146.8,174.6],.125,1);[step(k+i*.2,.45) for i in range(7)];riser(k,c['catch'],1)
k=c['catch'];put(fx,boom(3.8),k,1.6);th(k,1.4);put(mus,braam(73.4,2.4),k,1.1);[put(fx,zap(.3),k+.1+i*.12,.3*np.exp(-i*.15),rg.uniform(-.7,.7)) for i in range(12)]
k=c['still'];put(mus,pad(D_,6.8,1500,1.2,.4),k,.8);[put(mus,bell([1175,1480,1760,2349,1760,1480][i%6],2),k+.9+i*.5,.12,(-.5,.5)[i%2]) for i in range(11)]
k=c['po1'];sparkle(k,.12);fall(k+.3,.5,.2);k=c['po3'];put(fx,boom(1.2),k,.9);boing(k+.02,.4);put(fx,bell(1568,1.4),k+.06,.3);trumpet(k+.45,.13)
pizz(c['airu']+.1,c['warn']+2.4,[523,659,784,659,880,784,659,523],.2,.22)
k=c['warn']+2.6;drone(k,c['ask2']+2.4,1.3);put(fx,taiko(50,1),k,.9);[heart(k+.3+i*.72,.6) for i in range(5)]
k=c['dark'];click(k+.25);put(fx,np.sin(2*np.pi*(420*T(.5)-380*T(.5)**2))*np.exp(-T(.5)*4),k+.3,.35);riser(k,k+1.7,1);th(k+.7,.6)
k=c['eyes'];put(fx,boom(3),k+.1,1.1);put(mus,braam(36.7,2.6),k+.1,1.1);put(fx,boom(2),k+1.7,.9)
k=c['ask2'];heart(k+.05,.8);k=c['end'];put(fx,boom(3),k,1.4);put(mus,braam(73.4,3),k,1);put(mus,braam(38.9,3),k,.9);sparkle(k+1.6,.15)
S.finish('film01',info,{'c1':1.0,'a1':1.0,'a2':1.75,'c2':1.05,'a3':1.05,'c3':1.45,'a4':1.35,'a5':1.8,'c4':1.5,'c5':1.8,'a6':1.95,'c6':.82,'a7':.9,'e1':1.25,'c7':1.35,'e2':1.55,'a8':1.75,'y1':1.2,'a9':1.4})

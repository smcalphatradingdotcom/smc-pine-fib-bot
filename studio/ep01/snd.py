import sys,ast;sys.path.insert(0,'.')
from sndlib import *;import sndlib as S
info=ast.literal_eval(open('ep01/info.txt').read());c={n:t for n,t,d in info['cuts']};S.mus,S.fx,S.vo=S.start(info['dur']);mus,fx,vo=S.mus,S.fx,S.vo;st=S
Dmaj=[146.8,220,293.7,370];G_=[98,196,246.9,293.7];A_=[110,220,277.2,329.6]
# hook
drone(0,3,1.1);[heart(.2+i*.62,.75) for i in range(4)];th(.22,1.0,-.3);th(1.52,1.0,.3);riser(1.7,2.95,.7)
b=c['hookB'];put(fx,boom(2.6),b,1.0);put(mus,braam(73.4,2),b,.9);put(mus,pad([x*2 for x in Dm],2.1,2600,.05,.05),b,.9);trem(b,b+2.05,[293.7,440,587],.6);[put(fx,zap(.25),b+.2+i*.23,.22,rg.uniform(-.6,.6)) for i in range(8)];riser(b+.8,5.0,.9)
t=c['title'];put(fx,boom(3.2),t,1.1);put(mus,braam(73.4,2.4),t,1.0);put(mus,pad([146.8,220,293.7,370,440,587],2.0,3000,.02,.3),t,.9);whoosh(t+.12,.6);put(fx,taiko(80,.4),t+.22,.9);[put(mus,bell(f,2),t+.34+i*.09,.18,-.5+i*.2) for i,f in enumerate((587,740,880,1175,1480))]
# yard: fun and night air
j=c['jump'];crickets(j,j+10.4);pizz(j,j+.72,[587,698,880,698],.18,.3);th(j+.74,1.0);boing(j+.86,.3);step(j+1.2,.4);put(fx,noise(.3,900,4200,'x'),j+.8,.5)
pizz(j+1.35,c['deny']+3.9,[587,0,698,587,880,0,784,698,587,0,523,587,698,0,659,587],.2,.27)
sparkle(c['ask']+.05,.07,(2093,2637));pop(c['ask']+1.0,600,.25)
k=c['deny'];step(k+.3,.35);pop(k+1.55,480,.3);[put(fx,filt(rg.normal(size=1600),3000,'high')*np.exp(-T(1600/SR)*60),k+2.35+i*.075,.12) for i in range(16)]
k=c['boo'];th(k+.08,1.35);put(fx,boom(1.6),k+.1,.8);boing(k+.16,.34);step(k+.66,.5);[pop(k+.75+i*.13,700+i*60,.14) for i in range(3)]
# the sky breaks
k=c['crackW']+.45;put(fx,boom(3.4),k,1.3);th(k,1.2);shatter(k,1.0);put(mus,braam(73.4,3),k,1.1);put(mus,braam(36.7,3),k,.9);[put(fx,zap(.3),k+.3+i*.21,.2,rg.uniform(-.7,.7)) for i in range(7)]
drone(k,c['seven']+.2,1.3);trem(k+.6,c['seven'],[293.7,311,440],.45);th(c['crackF']+1.3,.5,-.5);[heart(c['crackF']+.3+i*.8,.5) for i in range(4)]
k=c['seven'];put(fx,boom(2.2),k,.9);put(mus,pad([x*2 for x in Bb],3.0,2600,.05,.2),k,.9);put(mus,pad(Dm,3.0,1400,.05,.2),k,.8)
for i in range(6): whoosh(k+.4+i*.12,.6,.7,-.8+i*.32,500,5200);put(fx,bell([1175,1397,1568,1760,2093,2349][i],1.4),k+.2+i*.12,.2,-.7+i*.28)
[put(mus,taiko(60,.6),k+x,.7) for x in(0,.6,1.2,1.5,2.0,2.3,2.6)]
k=c['aim'];put(fx,noise(1.2,300,7500),k,1.0);put(fx,boom(1.6),k+1.15,.9);trem(k+1.1,k+2.7,[440,466,587,622],.75);[heart(k+1.2+i*.42,.8) for i in range(4)];riser(k+1.3,k+2.7,.8)
# run and catch
k=c['shout'];fightd(k,k+4.75,[146.8,146.8,174.6,138.6],.125,1.0);hit(k,.8);whoosh(k+.05,.6)
k=c['leap'];[step(k+i*.215,.42) for i in range(8)];whoosh(k+1.8,.9,.7);put(mus,pad([293.7,440,587,698],1.6,3000,.4,.05),k+1.7,.9);riser(k+1.6,k+3.3,1.0)
k=c['catch']+.34;put(fx,boom(3.8),k,1.6);th(k,1.4);put(mus,braam(73.4,3),k,1.2);put(mus,braam(36.7,3),k,1.0);clang(k,.4,.8);[put(fx,zap(.3),k+.15+i*.12,.32*np.exp(-i*.15),rg.uniform(-.7,.7)) for i in range(12)];put(fx,filt(rg.normal(size=int(1.4*SR)),[90,1500],'band')*np.exp(-T(1.4)*2.4),k,1.0)
# wonder
k=c['glowhand'];put(mus,pad(Dmaj,3.4,1500,.4,.3),k,.9);put(mus,pad([587,740,880],3.4,2600,.8,.4),k,.4);[put(mus,bell([1175,1480,1760,2349,1760,1480][i%6],2),k+.3+i*.42,.13,(-.5,.5)[i%2]) for i in range(7)];q=T(3.2);put(fx,np.sin(2*np.pi*110*q)*(.6+.4*np.sin(2*np.pi*9*q))*np.minimum(1,(3.2-q)*3),k,.10)
# Airu
k=c['fall'];q=T(1.0);put(fx,filt(rg.normal(size=len(q)),[400,2400],'band')*np.sin(np.pi*q)*(1+.6*np.sin(q*40)),k,.6);sparkle(k,.12);fall(k+.33,.45,.2);put(fx,boom(1.2),k+.78,.9);boing(k+.8,.42);put(fx,bell(1568,1.4),k+.84,.3);step(k+1.13,.5)
k=c['hello'];trumpet(k-.12,.13);pizz(k,c['panic'],[523,659,784,659,880,784,659,523,587,698,880,698,988,880,784,1047],.186,.28)
pizz(c['panic'],c['panic']+2.1,[659,784,988,784,1047,988,784,659],.13,.3);[put(fx,bell(1568,.4),c['panic']+.1+i*.2,.06) for i in range(10)]
k=c['panic']+2.1;drone(k,c['eyes']+.2,1.3);put(fx,taiko(50,1),k,.9);[heart(k+.4+i*.72,.7) for i in range(4)]
k=c['dark'];q=T(.5);[click(k+x,.5) for x in(.28,.44)];put(fx,np.sin(2*np.pi*(420*q-380*q*q))*np.exp(-q*4),k+.44,.35);riser(k+.2,k+1.5,1.0);shatter(k+.4,.4);th(k+.7,.6)
k=c['eyes'];put(fx,boom(3),k+.35,1.1);put(mus,braam(36.7,2.6),k+.35,1.2);put(mus,braam(38.9,2.4),k+.4,.9);drone(k,k+3,1.5);[put(fx,bell(415+i*37,1.6)[::-1]*np.linspace(0,1,int(1.6*SR)),k-.9+i*.12,.09,rg.uniform(-.7,.7)) for i in range(6)];put(fx,boom(2),k+1.8,1.0)
k=c['stun'];scare(k,.75);heart(k+.35,.9)
# close
k=c['end'];put(fx,boom(2),k,.8);drive(k,k+5.1,[Dm,Bb,F],.8,1.7);[hit(k+.1+i*.12,.35) for i in range(2)];whoosh(k+2.25,.6);put(fx,taiko(80,.4),k+2.3,.8);pop(k+2.72,420,.5);click(k+4.25,.7);sparkle(k+4.28,.24)
S.finish('ep01',info,{'a2':1.2,'a3':1.55,'n3':1.45,'n2':1.2,'a6':1.35,'y1':1.2,'n4b':1.15,'e2':1.15})

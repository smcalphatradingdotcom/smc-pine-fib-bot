import sys,ast;sys.path.insert(0,'.')
from sndlib import *;import sndlib as S
info=ast.literal_eval(open('ep02/info.txt').read());c={n:t for n,t,d in info['cuts']};S.mus,S.fx,S.vo=S.start(info['dur']);mus,fx,vo=S.mus,S.fx,S.vo
Dmaj=[146.8,220,293.7,370];G_=[98,196,246.9,293.7];A_=[110,220,277.2,329.6]
put(fx,boom(3),.02,1.1);th(.05,1.0);put(mus,braam(36.7,2.6),.02,1.2);put(mus,braam(73.4,2),.02,.8);drone(0,4.4,1.5);[heart(.3+i*.7,.6) for i in range(6)]
k=c['rise']
for i,d in enumerate((.15,.45,.8,1.05)): put(fx,filt(rg.normal(size=int(.9*SR)),[70,700],'band')*np.sin(np.pi*T(.9)/.9),k+d,1.0,(-.7,.7)[i%2]);put(mus,taiko(48,.9),k+d+.25,.8);put(fx,bell(415+i*50,1)[::-1],k+d-.2,.10)
riser(k+1.6,c['title'],.8)
t=c['title'];put(fx,boom(3.2),t,1.1);put(mus,braam(73.4,2.4),t,1.0);put(mus,pad([146.8,220,293.7,370,440,587],1.9,3000,.02,.3),t,.9);whoosh(t+.12,.6);put(fx,taiko(80,.4),t+.22,.9);[put(mus,bell(f,2),t+.34+i*.09,.18,-.5+i*.2) for i,f in enumerate((587,740,880,1175,1480))]
k=c['ask'];drone(k,c['name'],.9);pizz(k,c['name'],[293.7,349.2,440,349.2],.15,.3)
k=c['name'];pizz(k,c['try1'],[523,659,784,659,880,784,659,523,587,698,880,698,988,880,784,1047],.186,.27);boing(k+1.0,.26);sparkle(k+1.95,.16)
k=c['try1'];[put(mus,taiko(100,.12),k+.25+i*.055,.16+.012*i) for i in range(20)];put(fx,zap(.12),k+1.5,.3);pop(k+1.55,260,.45);q=T(.7);put(fx,np.sin(2*np.pi*(520*q-300*q*q))*np.exp(-q*3)*(1+.4*np.sin(q*50)),k+1.62,.2);put(fx,filt(rg.normal(size=int(.6*SR)),[1500,6000],'band')*np.exp(-T(.6)*6),k+1.55,.25)
k=c['mosq'];pizz(k,k+2.4,[659,0,784,659,587,0,523,0,440,466,440,0],.2,.3);q=T(1.0);put(fx,(((520*q+18*np.sin(q*9))%1)-.5)*np.sin(np.pi*q),k+1.15,.09,.4);boing(k+1.15,.22)
k=c['grab'];scare(k,.6);hit(k+.1,.8);fightd(k,c['must'],[146.8,138.6],.125,.75);drone(k,k+2.1,1.1)
k=c['must'];trem(k,k+2.4,[293.7,349.2,440],.5);[put(mus,taiko(56),k+i*.5,.7) for i in range(5)];th(k+1.45,1.0,.3);th(k+.1,.5,-.5)
# the brave moment: everything drops away, then builds
k=c['fear'];put(mus,pad([146.8,220,293.7],4.8,700,.6,.1),k,.7);[heart(k+.15+i*.78,.75) for i in range(5)];th(k+1.22,.8)
for i,f in enumerate((587,698,880,784,880,1047,1175)): put(mus,bell(f,2.2),k+1.35+i*.45,.16,(-.4,.4)[i%2])
put(mus,pad([293.7,440,587],2.1,2200,1.4,.05),k+2.65,.9);[put(mus,taiko(58+i*2,.4),k+3.0+i*.21,.25+.09*i) for i in range(8)];riser(k+2.9,c['cry'],.9)
k=c['cry'];hit(k,.8);put(mus,braam(73.4,1.4),k,.9);trem(k,k+1.45,[293.7,440,587,698],.7);[put(fx,zap(.25),k+.15+i*.13,.28,rg.uniform(-.7,.7)) for i in range(9)];riser(k+.4,k+1.45,1.1)
k=c['strike']+.3;put(fx,boom(3.8),k,1.7);th(k,1.6);th(k+.3,1.2,-.5);th(k+.55,1.1,.5);put(mus,braam(73.4,3),k,1.2);[put(fx,zap(.3),k+.05+i*.09,.35,rg.uniform(-.8,.8)) for i in range(10)]
k=c['born'];put(mus,pad([x*2 for x in Dmaj],3.2,2800,.1,.1),k,.9);put(mus,pad(Dmaj,3.2,1600,.1,.1),k,.9);[whoosh(k+.2+i*.28,.5,.5,(-.7,.7)[i%2]) for i in range(5)];put(fx,boom(2.4),k+.8,1.1);step(k+.8,.8);[put(mus,taiko(60 if i%4==0 else 95,.4),k+.8+i*.2,.8 if i%4==0 else .5) for i in range(12)]
lead([587,0,740,880,0,1175],k+1.05,.17,.24);put(mus,braam(73.4,2),k+1.05,1.0);sparkle(k+1.05,.15,(1175,1480,1760,2349,2960),.06);riser(k+2.4,k+3.2,.6)
k=c['dash'];fightd(k,c['hero']-.05,[146.8,174.6,130.8,146.8,116.5,130.8],.125,1.05);lead([587,0,698,880,0,784,698,587,698,932,880,0,1047,0,880,784],k+.05,.2,.18);[step(k+i*.21,.4) for i in range(9)];[put(fx,zap(.2),k+i*.2,.14,rg.uniform(-.6,.6)) for i in range(9)];whoosh(k,.7)
for n,hs in(('h1',(.28,)),('h2',(.3,.52)),('h3',(.34,.5,.56))):
    k=c[n];whoosh(k+.02,.7,.32,(-.6,.6)[n=='h2']);[(hit(k+h,1.0),clang(k+h,.2,.9+.2*i),shatter(k+h,.35)) for i,h in enumerate(hs)]
put(fx,zap(.4),c['h3']+.3,.5);th(c['h3']+.34,.9)
k=c['slam'];fall(k,.5,.14);put(fx,noise(.5,300,5200,'x'),k,.9);k+=.5;put(fx,boom(3.8),k,1.7);th(k,1.5);put(mus,braam(73.4,2.4),k,1.2);put(mus,braam(36.7,2.6),k,1.0);clang(k,.35,.7);shatter(k+.12,.8);[put(fx,taiko(rg.uniform(90,170),.25),k+.35+i*.09,.3*np.exp(-i*.2),rg.uniform(-.7,.7)) for i in range(8)]
k=c['hero'];put(mus,pad([x*2 for x in Dmaj],2.4,2200,.15,.15),k,.8);pizz(k,k+2.4,[587,740,880,740,1175,880,740,587],.15,.3);[put(mus,taiko(60 if i%4==0 else 100,.35),k+i*.3,.55 if i%4==0 else .35) for i in range(8)];sparkle(k+.6,.12)
k=c['okay'];pizz(k,k+2.0,[494,587,784,587,659,587,494,392],.2,.27);sparkle(k+2.0,.08,(1568,1976));drone(k+1.3,c['turn']+2.3,.9);put(fx,noise(1.4,120,1100,'x'),k+1.3,.6,-.5);put(fx,bell(622,1.4)[::-1]*np.linspace(0,1,int(1.4*SR)),k+1.3,.10,-.5)
k=c['turn'];[heart(k+1.2+i*.5,.7) for i in range(2)];put(mus,pad([293.7,311],1.2,1800,.4,.2),k+1.1,.6)
k=c['bow'];q=T(.55);put(fx,filt(rg.normal(size=len(q)),[500,2500],'band')*np.sin(np.pi*q/.55),k,.25);put(fx,bell(1318,2.2),k+.55,.35);put(fx,bell(1245,2),k+.78,.16);put(mus,pad([220,261.6,329.6],1.8,900,.3,.4),k+.5,.8);put(fx,boom(1.6),k+.95,.5)
k=c['deal'];put(fx,boom(3),k,1.0);put(mus,braam(36.7,2.6),k,1.1);drone(k,k+4.3,1.5);put(mus,braam(38.9,2.4),k+2.1,.9);[heart(k+.5+i*.8,.6) for i in range(5)];put(fx,boom(1.8),k+3.4,.9);riser(k+3.2,k+4.2,.7)
k=c['scream'];th(k+.3,1.3);put(fx,boom(2.8),k+.3,1.1);put(mus,pad([146.8,174.6,220,293.7,349.2],2.2,2400,.1,.5),k+.25,1.2);[put(mus,taiko(56,.8),k+.3+i*.35,.8) for i in range(4)]
k=c['end'];put(fx,boom(2),k,.8);drive(k,k+6.8,[Dm,Bb,F,Cc],.8,1.7);[whoosh(k+.1+i*.09,.25,.3,-.7+i*.28) for i in range(6)];hit(k+2.5,.4);whoosh(k+3.6,.6);put(fx,taiko(80,.4),k+3.65,.8);pop(k+4.07,420,.5);click(k+5.85,.7);sparkle(k+5.88,.24)
S.finish('ep02',info,{'y1':1.2,'a4l':1.5,'a5':1.5,'c1':1.35,'n1':1.35,'a7l':1.5,'y2':1.15,'e3':1.15,'n2b':1.15,'a3':1.1})

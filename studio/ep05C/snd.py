import sys,ast;sys.path.insert(0,'.')
from sndlib import *;import sndlib as S
info=ast.literal_eval(open('ep05C/info.txt').read());c={n:t for n,t,d in info['cuts']};D={n:d for n,t,d in info['cuts']};V={i:(t,d) for i,t,d,w in info['say']};S.mus,S.fx,S.vo=S.start(info['dur']);mus,fx,vo=S.mus,S.fx,S.vo
Dma,Gma,Bmi,Ama=[146.8,220,293.7,370],[98,196,246.9,293.7],[123.5,185,246.9,293.7],[110,220,277.2,329.6]
HERO=[587,587,740,880,0,880,1175,0,1175,880,740,880]
def flute(f,d):
    t=T(d);v=1+.006*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.35);x=np.sin(2*np.pi*np.cumsum(f*v)/SR)+.28*np.sin(4*np.pi*np.cumsum(f*v)/SR)+.08*np.sin(6*np.pi*np.cumsum(f*v)/SR);x+=filt(rg.normal(size=len(t)),[f*.9,f*2.2],'band')*.10;return x*np.minimum(1,t/.07)*np.minimum(1,(d-t)/.16)*.6
def tune(t,N_,g=.2):
    for f,d in N_:
        if f:put(mus,flute(f,d*1.12),t,g,-.1)
        t+=d
chip=lambda f,d=.09:np.sign(np.sin(2*np.pi*f*T(d)))*np.exp(-T(d)*13)*.3
def arp(t0,t1,ch,st=.1,g=.28):
    i=0
    while t0+i*st<t1:put(mus,chip(ch[(i//16)%len(ch)][[0,1,2,3,2,1,3,2][i%8]]*2),t0+i*st,g,(-.4,.4)[i%2]);i+=1
def wind(t0,t1,g=.35,lo=300,hi=2600):q=T(t1-t0);put(fx,filt(rg.normal(size=len(q)),[lo,hi],'band')*(.7+.3*np.sin(q*5))*np.minimum(1,q/.1)*np.minimum(1,(t1-t0-q)/.12),t0,g)
def engine(t0,t1,g=.13,f=92):q=T(t1-t0);x=(saw(f,q)+.6*saw(f*1.5,q))*(.55+.45*np.sign(np.sin(2*np.pi*23*q)));put(fx,filt(x,900)*np.minimum(1,q/.1)*np.minimum(1,(t1-t0-q)/.15),t0,g)
def horn(t,g=.3):
    for k,o in enumerate((0,.17)):q=T(.13);put(fx,filt(saw(392,q)+saw(494,q),2600)*np.sin(np.pi*q/.13)**.4*.5,t+o,g)
def rain_(t0,t1):pass
# 0 terrace
k=c['open'];put(mus,pad([73.4,146.8,220,293.7],5.6,1100,1.2,.8),k,.8);put(fx,filt(rg.normal(size=int(5.5*SR)),[150,900],'band')*.05,k,1);[put(mus,bell(f,2.2),k+.6+i*.55,.10,-.5+.15*i) for i,f in enumerate((1175,880,1480,1175,1760,1480,2349))];put(fx,boom(2.4),k+.05,.5)
k=c['dad'];put(mus,pad([98,196,293.7],D['dad']+.4,900,.5,.8),k,.6);tune(k+.1,[(440,.55),(587,1.0),(698,.55),(659,1.6)],.19);sparkle(k+.1,.07)
k=c['snatch'];[put(fx,chip(1319,.09),k+.56+i*.242,.7) for i in range(10)];put(fx,zap(.25),k+.55,.4);drone(k+.55,k+D['snatch'],.8);heart(k+.9,.5);heart(k+1.8,.6);riser(k+D['snatch']-.9,c['leave']+.35,.7)
k=c['leave'];whoosh(k+.4,1.0,.7);put(fx,boom(1.4),k+.38,.7);arp(k+.35,k+2.3,[[293.7,349.2,440,587]],.085,.3);[step(k+.5+i*.15,.25) for i in range(7)];[put(mus,taiko(62,.6),k+.35+i*.34,.5) for i in range(6)]
k=c['alone'];put(mus,pad(Bmi,2.6,800,.4,.4),k,.6);h=k+D['alone']*.55;put(mus,pad(Dma,c['title']-h,1900,.6,.1),h,.8);[put(mus,taiko(58+2*i,.5),h+i*.24,.3+.08*i) for i in range(int((c['title']-h)/.24))]
k=c['arrive'];horn(k+.1,.4);engine(k,k+2.1,.13,86);whoosh(k+.6,.9,.8,.6);put(fx,taiko(70,.5),k+1.0,.8);boing(k+1.05,.25)
# 1 the chase, full speed from the first frame
k=c['chase'];put(fx,noise(.9,300,7000,'x'),k-.25,1.0);put(fx,boom(2),k+.02,.8);drive(k,k+D['chase'],[Dm,Bb],1.05,1.36);engine(k,k+D['chase']);wind(k,k+D['chase'],.35);horn(k+.25,.3);whoosh(k+.45,.7,.5,.5);riser(c['title']-1.1,c['title'],.8)
t=c['title'];put(fx,boom(3.2),t,1.1);put(mus,braam(73.4,2.4),t,1.0);put(mus,pad([146.8,220,293.7,370,440,587],1.9,3000,.02,.3),t,.9);put(fx,taiko(80,.4),t+.22,.9);[put(mus,chip(f*2,.22),t+.42+i*.08,.5,-.5+i*.2) for i,f in enumerate((587,740,880,1175,1480))];arp(t+.9,t+1.85,[[293.7,370,440,587]],.08,.3)
# 2 Pixira's theme: 8-bit + drums
k=c['board'];e=k+D['board'];drive(k,e,[Dm,Cc],.75,1.36);arp(k,e,[[293.7,349.2,440,587],[261.6,329.6,392,523]],.085,.34);wind(k,e,.25);whoosh(k+.05,.6);whoosh(e-.35,.9,.5,-.4);sparkle(e-.5,.12);[put(fx,chip(900+i*120,.05),e-.55+i*.06,.4) for i in range(8)]
# 3 the robot driver: everything stops, one clock
k=c['toll'];e=k+D['toll'];horn(k+.02,.35);engine(k,e,.10,70);[click(k+.35+i*.2,.35) for i in range(2)];pizz(V['r1'][0]-.02,V['r1'][0]+V['r1'][1],[293.7,0,220,0,246.9,0,220,0],.19,.22)
put(fx,chip(988,.09),e-.5,1);put(fx,np.sign(np.sin(2*np.pi*1319*T(.5)))*np.exp(-T(.5)*7)*.3,e-.41,1);click(e-.5,1)
k=c['what'];put(fx,taiko(90,.3),k,.6);boing(k+.05,.3);pizz(k+.1,k+D['what'],[587,523,494,440,392,0,370,0],.17,.26);engine(k,k+D['what'],.08,70)
k=c['swoop'];e=k+D['swoop'];lead(HERO,k,.155,.28);drive(k,e+D['dive']*.0,[Dm,Bb],1.0,1.36);arp(k,e,[[293.7,349.2,440,587]],.085,.2);whoosh(k+.1,1.0,.7,-.6);whoosh(k+1.1,1.0,.7,.6);wind(k,e,.4);engine(k,e,.1,110)
k=c['swoop']+1.9;lead([1175,0,1480,1175,880,0,1175,1480,1760,0,1480,1175],k,.155,.26)
k=c['joy'];e=k+D['joy'];wind(k,e,.25);put(mus,pad([x*2 for x in Dma],D['joy']*.66,2400,.05,.9),k,.8);lead(HERO,k,.155,.2);[put(mus,taiko(60 if i%4==0 else 95,.4),k+i*.2,.6 if i%4==0 else .35) for i in range(int(D['joy']*.6/.2))];tune(k+D['joy']*.66,[(587,.5),(740,.5),(880,1.3)],.16)
k=c['dive'];e=k+D['dive'];fall(k,.9,.14);wind(k,e,.55,400,5000);trumpet(k+.02,.16);pizz(k+.1,e,[880,831,784,740,698,659,622,587],.12,.26);[put(mus,taiko(70,.3),k+i*.24,.5) for i in range(int(D['dive']/.24))];trumpet(e-.5,.14)
# 4 the lights go out
k=c['dark'];e=k+D['dark'];st=(D['dark']-1.0)/6*.72;arp(k,k+.55,[[293.7,349.2,440,587]],.085,.3)
for i in range(6):t=k+.55+i*st;put(fx,zap(.2),t,.4,(-.6,.6)[i%2]);put(fx,taiko(52,.9),t+.12,.8);q=T(.5);put(fx,np.sin(2*np.pi*(700*q-620*q*q)/(1+i*.2))*np.exp(-q*5),t+.1,.22)
drone(k+.6,e,1.0);heart(k+1.3,.5);heart(k+2.2,.6);riser(e-1.0,e-.48,.6);scare(e-.48,.5)
k=c['fall'];fall(k-.2,1.2,.28);wind(k-.2,k+1.0,.7,500,6000);trem(k,k+1,[293.7,311,440],.6);[put(mus,taiko(60+i*5,.3),k+i*.125,.6) for i in range(8)]
k=c['reach'];e=k+D['reach'];fightd(k,e,[146.8,174.6,130.8],.125,.95);wind(k,e,.6,400,5000);engine(k,e,.14,130);riser(e-1.0,e+.34,.9);whoosh(k+.2,.7)
k=c['grab']+.34;put(fx,boom(2.6),k,1.3);hit(k,.9);put(mus,pad([146.8,220,293.7,370,440,587],2.4,2600,.02,1.2),k,1.0);sparkle(k+.05,.14)
# 5 why / sister: quiet, flute
k=c['why'];e=c['drop'];put(mus,pad(Gma,4.6,900,.6,.8),k,.55);put(mus,pad(Dma,3.6,900,.6,.5),k+4.2,.55);tune(k+.05,[(587,.3)],.12);tune(V['a4'][0]-.45,[(587,.5),(740,.5),(880,1.1),(740,.7)],.15);wind(k,e,.07,200,900)
# 6 the auto dies
k=c['drop'];[put(fx,zap(.15),k+i*.09,.4) for i in range(4)];put(fx,taiko(50,1),k+.32,1.0);fall(k+.34,1.7,.22);wind(k+.3,k+D['drop'],.6,400,5000);fightd(k+.35,c['give'],[138.6,146.8],.125,.8);[put(fx,bell(880,.4),k+.5+i*.28,.16) for i in range(6)]
k=c['give'];e=k+D['give'];wind(k,e,.35,400,4000);trem(k,e,[220,293.7,349.2],.4);sparkle(k+.2,.14);q=e-.75;[put(fx,bell(f,1.2),q+i*.06,.15,-.6+i*.13) for i,f in enumerate((880,988,1175,1318,1480,1760,1976,2349,2637,2960))];put(fx,boom(1.4),e-.13,.7)
k=c['vajram']+.5;heart(c['vajram']+.05,.9);riser(k-.5,k,.8);th(k,1.4);put(fx,boom(3),k,1.4);put(mus,braam(73.4,2.0),k,1.1);[put(fx,zap(.28),k+i*.13,.32,rg.uniform(-.7,.7)) for i in range(9)];trem(k,c['born'],[293.7,440,587,698],.6);riser(c['born']-.8,c['born'],1.0)
k=c['born'];put(fx,boom(3.8),k,1.6);th(k,1.3);put(mus,braam(73.4,2.6),k,1.1);put(mus,pad([x*2 for x in Dma],3.0,2800,.1,.2),k,.9);o=k+.95;[put(mus,taiko(60 if i%4==0 else 95,.4),k+i*.2,.8 if i%4==0 else .5) for i in range(14)];put(fx,boom(3),o,1.3);[put(fx,bell(440*2**(i/6),1.2),o+i*.1,.2,(-.5,.5)[i%2]) for i in range(7)];lead(HERO,o,.155,.28);sparkle(o,.16)
k=c['lit'];drive(k,k+1.6,[Dma,Gma],1.0,1.6);lead([1175,880,740,880,1175,0,1480,0,1175],k,.17,.26);whoosh(k+.4,.9,.7);wind(k,k+1.6,.25)
# 7 player 2: music box, then a level-up
k=c['giant'];[put(mus,bell(f,2.6),k+1.6+i*.5,.12,-.4+.2*i) for i,f in enumerate((294,277,220,208,147))]
k=c['roomw'];put(mus,pad(Gma,D['roomw']+.3,1200,.5,.6),k,.6);[put(mus,bell(f*2,1.4),k+.1+i*.3,.13,(-.4,.4)[i%2]) for i,f in enumerate((587,740,880,1175,880,740,587,740,988,1175,988,740,880))];[click(k+i*.5,.25) for i in range(int(D['roomw']/.5))]
k=c['player'];e=k+D['player'];[put(mus,bell(f*2,1.3),k+.1+i*.36,.15,(-.3,.3)[i%2]) for i,f in enumerate((587,440,370,440,494,392,330,294,370,294))];put(mus,pad(Bmi,D['player'],800,.4,.5),k,.5)
k=c['came'];e=k+D['came'];put(fx,taiko(85,.35),k+.64,.7);put(fx,filt(rg.normal(size=int(.25*SR)),900)*np.exp(-T(.25)*12),k+.64,.8);put(mus,pad(Gma,1.7,1200,.2,.3),k,.6);h=k+D['came']*.5;put(mus,pad(Dma,e-h+.3,2200,.05,.4),h,.8);[put(mus,chip(f,.14),h+i*.085,.55) for i,f in enumerate((587,740,880,1175,1480,1760))];pizz(h+.5,e,[587,740,880,740],.15,.28)
k=c['tell'];put(mus,pad([73.4,110,146.8,220],D['tell']+.3,700,.5,.6),k,.8);tune(k+.1,[(440,.5),(587,.9),(698,.5),(659,.9),(880,1.3)],.15);put(fx,bell(220,2.6),k+1.1,.25);sparkle(k+1.8,.10)
k=c['bell'];[put(fx,bell(1760,.5),k+.05+i*.15,.2,(-.3,.3)[i%2]) for i in range(5)];[put(fx,bell(1318,.9),k+.8+i*.45,.14) for i in range(4)];put(mus,pad([220,293.7,370],D['bell'],1800,.2,.3),k,.5);pizz(k+.6,k+D['bell'],[587,740,880,1175],.15,.2)
k=c['rise'];put(mus,pad(Dma,2.0,2200,.5,.3),k,.9);[put(mus,taiko(58,.7),k+.1+i*.5,.6) for i in range(3)];riser(k+.5,c['door'],.5)
# 8 the door
k=c['door'];put(mus,pad([73.4,146.8,220,293.7],1.9,700,.3,.4),k,.8);[step(k+.1+i*.45,.28) for i in range(4)];put(fx,bell(220,2.6),k+.3,.3);[put(fx,bell(1760,.4),k+.9+i*.11,.10) for i in range(4)]
k=c['print'];tune(k+.05,[(440,.45),(587,.9),(698,.5),(880,1.4)],.17);put(mus,pad([73.4,146.8,220,293.7],D['print']+.4,800,.4,.6),k,.8)
k=c['hand'];e=k+D['hand'];wind(k,e,.05,200,800);tune(k+.2,[(440,.45),(587,.85),(698,.45),(659,1.4)],.17);put(fx,taiko(170,.12),k+1.0,.25);put(fx,bell(294,2.5),k+1.02,.18);b=e-.55;put(fx,boom(3),b,1.5);put(mus,taiko(40,1.2),b,1.5)
# 9 not a door
k=c['nodoor'];e=k+D['nodoor'];drone(k,e,1.4);put(fx,filt(rg.normal(size=int(D['nodoor']*SR)),[40,420],'band')*1.2,k,.9);[put(fx,taiko(rg.uniform(90,170),.2),k+.2+i*.21,.35,rg.uniform(-.7,.7)) for i in range(11)];[heart(k+.2+i*.62,.7) for i in range(4)];trem(k+.5,e,[220,233,311],.35)
k=c['giant'];e=k+D['giant'];put(fx,filt(rg.normal(size=int(D['giant']*SR)),[35,500],'band')*1.5,k,1.0);put(mus,braam(36.7,3.6),k+.1,1.3);put(mus,braam(55,3),k+1.2,1.0);w=k+D['giant']*.58;put(mus,braam(73.4,2.6),w,1.3);put(fx,boom(3.6),w,1.5);put(mus,pad([146.8,174.6,220,293.7,311],1.9,1800,.05,.4),w,.9);[put(fx,noise(.25,900,3500,'x'),k+1.5+i*.12,.22,rg.uniform(-.8,.8)) for i in range(12)];[put(mus,taiko(46,1),k+.3+i*.55,1.0) for i in range(6)]
k=c['eyes'];put(fx,zap(.4),k+.1,.5);put(mus,braam(38.9,2.2),k+.1,1.3);put(fx,boom(2.4),k+.28,1.2);put(fx,bell(311,1.4)[::-1],k,.2)
k=c['bowl'];drone(k,k+D['bowl'],1.0);put(fx,bell(622,1.5)[::-1],k+.1,.16);put(fx,bell(932,2),k+1.0,.14);heart(k+.5,.7)
k=c['last'];e=k+D['last'];drone(k,e,1.1);[heart(k+.1+i*.5,.7+.05*i) for i in range(6)];trem(k,e,[146.8,220,233,293.7],.45);riser(e-1.3,e,.9)
k=c['end'];put(fx,boom(3.4),k,1.3);put(mus,braam(98,2.6),k,.8);drive(k+.1,k+D['end']-.2,[Dm,Bb,F,Cc],.7,1.5);whoosh(k+.3,.6);put(fx,taiko(80,.4),k+.4,.8);pop(k+.82,420,.5);ck=V['n4'][0]+.9;click(ck,.7);sparkle(ck+.03,.22)
k=c['tz1'];put(mus,braam(55,3),k,1.1);put(fx,boom(3),k,1.0);drone(k,c['end'],1.0);[heart(k+.5+i*.85,.6) for i in range(int((c['end']-k-.5)/.85))];put(fx,bell(294,3)[::-1][:int(1.6*SR)],k+.3,.12)
k=c['tz2'];put(mus,braam(38.9,2.4),k+.1,1.2);put(fx,zap(.35),k+.08,.4);trem(k+.2,c['end'],[146.8,220,233],.35);riser(c['end']-1.1,c['end'],.7)
i0=int(c['black']*SR);i1=int((c['tz1']-.02)*SR)
for b in(mus,fx):b[i0:i1]=0
S.finish('ep05C',info,{**{k:1.25 for k in V if k[0] in 'nm'},'a9':1.0,'p8':1.35,'e3':1.25,'a10':1.35,'a11':1.15,'a12':1.0,'a13':1.1,'p9':1.1,'p10':1.1,'p11':1.6,'n1':1.3,'n2':1.35,'n3':1.45,'n4':1.5,'p1':1.4,'a1':1.5,'e1':1.25,'a3b':1.5,'e2':1.5,'a5':1.8,'p7':2.2,'p2':1.9,'a8':1.45,'p4':1.15,'a7':1.05})

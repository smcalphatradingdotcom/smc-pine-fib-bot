"""sound of Episode 6"""
import sys,ast;sys.path.insert(0,'.')
src=open('ep05C/snd.py').read().split('# 0 terrace')[0].replace('ep05C','ep06');exec(src)
LULL=[(440,.5),(587,.9),(698,.45),(659,1.3)]          # the lullaby
def gears(t0,t1,st=.25,g=.35):
    i=0
    while t0+i*st<t1:click(t0+i*st,g*(1 if i%2 else .6));i+=1
def stone(t0,d,g=1):put(fx,filt(rg.normal(size=int(d*SR)),[35,500],'band')*1.4*np.minimum(1,T(d)/.2)*np.minimum(1,(d-T(d))/.2),t0,g)
def hum(t0,t1,g=.5):q=T(t1-t0);put(fx,(np.sin(2*np.pi*73.4*q)+.5*np.sin(2*np.pi*110*q))*(.7+.3*np.sin(2*np.pi*1.5*q))*.12*np.minimum(1,q/.5)*np.minimum(1,(t1-t0-q)/.4),t0,g)
voice_raw=lambda i:(lambda x:x if x.ndim==1 else x.mean(1))(S.sf.read(f'ep06/v/{i}.wav')[0])*.8
class Small:                                              # Chinni speaks out of the small speaker of the game box
    def __init__(s,m):s.m=m
    def __getattr__(s,k):return getattr(s.m,k)
    def read(s,f):
        x,r=s.m.read(f)
        if '/c' in f.split('/v')[-1]:
            a=np.abs(x).max();y=filt(x,[420,3300],'band');y=np.tanh(y/np.abs(y).max()*2.2);n=len(y);g=np.ones(n)
            for q in(.31,.64):i=int(n*q);g[i:i+int(.045*r)]=.12
            x=y*g/np.abs(y*g).max()*a
        return x,r
S.sf=Small(S.sf)
# 1 the hand
k=c['lower'];e=k+D['lower'];stone(k,D['lower']-.7,1.1);drone(k,e,1.0);put(mus,braam(36.7,3.4),k+.05,1.3);[put(mus,taiko(46,1),k+.3+i*.6,.9) for i in range(6)];b=e-.85;put(fx,boom(3.2),b,1.5);put(fx,taiko(40,1.1),b,1.3);wind(k+.3,b,.35,150,1500);[put(fx,noise(.2,900,3500,'x'),b+.1+i*.1,.18,rg.uniform(-.7,.7)) for i in range(7)]
k=c['palm'];e=k+D['palm'];drone(k,e,.45);trem(k,V['p1'][0],[146.8,220,293.7],.3);heart(k+.1,.4);p=V['p1'][0];pizz(p+.1,V['e1'][0],[294,0,349,0,330,0,294,0],.2,.2);boing(V['e1'][0]-.1,.25);pizz(V['e1'][0]+.2,e-.3,[587,523,494,440],.24,.2);riser(e-.9,e,.7)
t=c['title'];put(fx,boom(3.2),t,1.1);put(mus,braam(73.4,2.4),t,1.0);put(mus,pad([146.8,220,293.7,370,440,587],2.0,3000,.02,.3),t,.9);put(fx,taiko(80,.4),t+.22,.9);[put(mus,chip(f*2,.22),t+.42+i*.08,.5,-.5+i*.2) for i,f in enumerate((587,740,880,1175,1480))];arp(t+.9,t+1.95,[[293.7,370,440,587]],.08,.3)
k=c['rise'];e=k+D['rise'];stone(k,D['rise'],.7);wind(k,e,.5,300,4000);put(mus,pad(Dma,D['rise']+.4,2200,.8,.5),k,.9);[put(mus,taiko(52+2*i,.7),k+.3+i*.42,.45+.06*i) for i in range(8)];lead([587,0,740,0,880,0,1175,0],k+1.2,.28,.2);riser(k+1.5,e,.5)
k=c['face'];e=k+D['face'];drone(k,e,.8);wind(k,e,.10,200,900);[heart(k+.2+i*.85,.6) for i in range(5)];stone(k+.3,1.4,.6);put(fx,bell(311,1.6)[::-1],k+.25,.14);put(fx,bell(294,2.6),k+1.75,.16)
k=c['sad'];e=k+D['sad'];put(mus,pad(Bmi,D['sad']+.5,900,.5,.8),k,.7);tune(k+.5,LULL,.15);o=k+D['sad']*.78;q=T(.9);put(fx,np.sin(2*np.pi*(330*q-150*q*q))*np.exp(-q*3),o-.1,.25);put(mus,braam(36.7,1.6),k+1.3,.5)
k=c['opens'];e=k+D['opens'];put(fx,taiko(70,.5),k+.3,.9);gears(k+.35,k+1.3,.11,.5);stone(k+.35,1.1,.8);put(mus,pad(Dma,2.9,3000,.5,.3),k+.5,1.0);sparkle(k+1.0,.16);[step(k+1.0+i*.17,.28) for i in range(10)];[put(mus,bell(f*2,1.6),k+1.1+i*.16,.14,(-.5,.5)[i%2]) for i,f in enumerate((587,740,880,1175,1480))]
# 2 the heart hall
k=c['hall'];e=k+D['hall'];[step(k+.05+i*.16,.5) for i in range(7)];hum(k,c['towel'],.45);v=V['a3'][0]
for j,(dl,gg) in enumerate(((.34,.34),(.68,.20),(1.05,.11))):put(fx,voice_raw('a3'),v+dl,gg,(-.5,.5,0)[j])
k=c['hallw'];put(mus,pad([73.4,146.8,220],D['hallw']+.5,700,.8,.8),k,.6);tune(k+.5,[(440,.6),(587,1.1),(698,.5),(659,1.2)],.13);put(fx,bell(147,3),k+.2,.16)
k=c['light'];e=k+D['light'];put(mus,pad(Gma,D['light']+.3,1300,.6,.6),k,.6);r=k+D['light']*.58;put(fx,bell(1760,2),r,.2);put(fx,bell(2637,2),r+.12,.16);sparkle(r,.14)
k=c['towel'];put(mus,pad(Dma,D['towel']+.3,1000,.5,.5),k,.55);put(fx,noise(.35,1200,6000,'x'),k+.55,.16);put(fx,noise(.6,2500,9000,'x'),k+1.2,.14);tune(k+.9,[(587,.45),(740,.45),(880,1.0)],.15)
k=c['draw'];e=c['embers'];put(mus,pad(Gma,3.2,1100,.3,.4),k,.65);tune(k+.1,LULL,.2);[put(mus,bell(f*2,1.6),k+.1+i*.45,.10,(-.4,.4)[i%2]) for i,f in enumerate((587,740,880,740,587,494))]
k=c['yest'];put(mus,pad(Bmi,D['yest']+.3,900,.5,.5),k,.5);tune(V['a4'][0]+V['a4'][1],[(587,.4),(740,.9)],.13)
k=c['kala'];put(mus,pad(Gma,D['kala']+.4,1300,.4,.5),k,.5);[put(mus,bell(f*2,1.3),k+.2+i*.42,.08,(-.4,.4)[i%2]) for i,f in enumerate((587,988,784,1175,988,1480,1175,988,784,988,1175,1480,988,784)) if k+.2+i*.42<c['embers']-.3];[click(k+i*.5,.16) for i in range(int(D['kala']/.5))]
k=c['embers'];e=k+D['embers'];drone(k+.9,e,.9);put(fx,filt(rg.normal(size=int((D['embers']-.8)*SR)),[90,900],'band')*.35,k+.8,.8);[put(fx,noise(.05,2000,8000,'x'),k+1+rg.uniform(0,1.8),.25,rg.uniform(-.5,.5)) for i in range(16)];put(mus,braam(41,2.2),k+1.1,.8);put(fx,bell(311,1.5)[::-1],k+.8,.14)
# 3 the itch
k=c['itch1'];trumpet(k+.1,.07);put(fx,taiko(95,.25),k+.66,.9);click(k+.62,1);[put(fx,noise(.07,1500,6000,'x'),k+1.1+i*.209,.35) for i in range(7)];pizz(k+.1,c['itch2'],[294,0,370,0,440,0,370,0],.17,.3)
k=c['itch2'];[put(fx,filt(rg.normal(size=int(.2*SR)),[120,1400],'band')*1.4*np.exp(-T(.2)*9),k+i*.209,1.1) for i in range(7)];put(mus,braam(55,1.8),k+.02,.9);pizz(k+.05,k+1.9,[147,0,185,0,220,0,185,0],.17,.4)
k=c['itch3'];stone(k+.3,1.2,.9);put(fx,np.sin(2*np.pi*np.cumsum(70+30*np.sin(T(1.2)*3))/SR)*.2,k+.4,1);fall(k+.5,.9,.1);boing(k+1.0,.3);put(fx,boom(2),k+1.45,1.1);trumpet(V['e5'][0]-.28,.18);pizz(V['e5'][0],c['itch4'],[587,740,880,740],.17,.2)
k=c['itch4'];click(k+.3,1);put(fx,taiko(120,.2),k+.38,.8);pizz(k+.5,k+D['itch4']-.3,[440,0,392,0,370,0,0,0],.2,.16)
# 4 the price
k=c['lift'];e=k+D['lift'];put(mus,pad(Dma,1.4,2200,.3,.3),k+.2,.8);sparkle(k+.5,.13);riser(k+.3,k+1.2,.35);drone(k+1.2,e,1.1)
for i in range(5):put(fx,zap(.16),k+1.25+i*.3,.35,(-.5,.5)[i%2]);q=T(.5);put(fx,np.sin(2*np.pi*(600*q-500*q*q)/(1+i*.22))*np.exp(-q*5),k+1.3+i*.3,.22)
heart(k+1.9,.7);heart(k+2.7,.7)
k=c['umb'];e=k+D['umb'];put(fx,zap(.2),k+.7,.35);q=T(1.2);put(fx,np.sin(2*np.pi*(440*q-130*q*q))*np.exp(-q*2.6),k+.72,.22);wind(k+.6,e-.5,.16,200,1200);put(mus,pad([110,130.8,164.8,220],D['umb'],700,.5,.4),k,.7);put(mus,bell(1175,2),e-.68,.2);put(mus,bell(1760,2),e-.56,.16)
k=c['back'];put(mus,pad(Bmi,D['back']+.3,800,.4,.5),k,.5);heart(k+.3,.4);tune(V['a6'][0]+V['a6'][1]-.1,[(587,.4),(494,.8)],.11)
k=c['price'];put(mus,pad([98,146.8,233,293.7],D['price']+.4,800,.5,.6),k,.5);put(fx,bell(294,2.5),V['p6'][0]+V['p6'][1]+.15,.16)
k=c['quiet'];tune(k+.2,[(440,.5),(587,.85),(698,1.1)],.13);wind(k,k+D['quiet'],.04,200,800)
k=c['flame'];e=k+D['flame'];j=k+1.5;put(mus,pad(Gma,2.0,1000,.5,.4),k,.5);put(fx,noise(.4,800,5000,'x')[::-1],j-.1,.22);whoosh(j,.5,.35,.3);f=k+2.0;put(mus,pad(Dma,e-f+.4,2600,.08,.5),f,.9);put(fx,boom(1.4),f,.5);sparkle(f,.2);[put(mus,bell(x,1.8),f+i*.09,.16,(-.5,.5)[i%2]) for i,x in enumerate((880,1175,1480,1760,2349))];tune(V['a7'][0]+V['a7'][1]*.45,[(587,.4),(740,.4),(880,.4),(1175,1.4)],.11)
k=c['kiss'];[put(mus,bell(f*2,1.3),k+.05+i*.36,.15,(-.3,.3)[i%2]) for i,f in enumerate((587,440,370,440,494,587,740))];put(mus,pad(Gma,D['kiss']+.3,900,.4,.5),k,.5);put(fx,chip(1319,.06),k+1.45,.35)
k=c['heart'];e=k+D['heart'];put(fx,taiko(150,.15),k+.78,.6);click(k+.78,.8);[put(mus,chip(f,.14),k+.85+i*.085,.45) for i,f in enumerate((587,740,880,1175,1480,1760))];put(mus,pad(Dma,D['heart']+.2,1800,.5,.3),k,.6);riser(e-.9,e+.2,.5)
# 5 VAJRAM
k=c['vaj'];e=k+D['vaj'];heart(k+.1,.9);heart(k+.75,.9);wind(k+.3,e,.3);[whoosh(k+.3+i*.5,.6,.5,(-.6,.6)[i%2]) for i in range(4)];riser(k+.2,e,1.0);trem(k+.3,e,[293.7,440,587],.45)
k=c['burst'];put(fx,boom(3.8),k,1.5);th(k,1.2);put(mus,braam(73.4,2.6),k,1.1);put(mus,pad([x*2 for x in Dma],3.1,2800,.05,.2),k,.9);lead(HERO,k+.1,.155,.28);lead([1175,0,1480,1175,880,0],k+1.96,.155,.26);[put(mus,taiko(60 if i%4==0 else 95,.4),k+i*.2,.8 if i%4==0 else .5) for i in range(15)]
for i,x in enumerate((.5,.9,1.2,1.45,1.65,1.82,1.97,2.1,2.22,2.34,2.46,2.58,2.7,2.82,2.94)):click(k+x,.5)
put(fx,bell(1175,1.5),k+1.4,.25);sparkle(k+1.4,.18)
k=c['wakeup'];e=k+D['wakeup'];stone(k,2.2,1.0);put(mus,braam(55,3.2),k+.05,1.3);put(fx,boom(3),k+.3,1.2);drive(k+1.5,e-.2,[Dma,Gma],1.05,1.6);lead(HERO,k+1.5,.17,.28);lead([1175,880,740,880,1175,0,1480,0],k+1.5+2.04,.17,.26);[(put(fx,taiko(60,.5),k+1.5+i*.28,.7),put(fx,bell(587*2**(i*2/12),1.4),k+1.5+i*.28,.18,(-.6,.6)[i%2])) for i in range(9)];put(mus,pad([x*2 for x in Dma],3.3,3000,.1,.6),k+1.5,.8);trumpet(k+2.9,.12)
k=c['umb2'];[put(mus,bell(f,1.6),k+.15+i*.13,.17,(-.5,.5)[i%2]) for i,f in enumerate((587,740,880,988,1175,1480))];put(fx,bell(1760,2),k+1.0,.2);sparkle(k+1.0,.18);put(mus,pad([x*2 for x in Dma],3.1,2400,.2,.5),k,.8);lead([1175,880,740,880,1175,0,1480,0,1175,880],k+.95,.17,.22);[boing(k+1.25+i*.45,.12) for i in range(3)]
k=c['spark'];e=k+D['spark'];gears(k,c['black']-.1,.25,.14);hum(k,c['black'],.5);sparkle(k+1.1,.18);put(mus,pad(Dma,D['spark']+.3,2000,.3,.5),k,.6);put(fx,noise(.14,700,6000,'x'),k+1.98,.8);put(fx,taiko(140,.15),k+1.98,.7);pizz(k+2.2,e,[587,740,880,1175],.15,.24)
# 6 the message
k=c['beep'];[(put(fx,chip(1319,.13),k+i*.5,1.0),put(fx,chip(1976,.10),k+.08+i*.5,.6)) for i in range(3)];put(mus,pad([110,146.8,220],D['beep'],700,.8,.4),k+.3,.5)
k=c['holob'];put(fx,zap(.35),k+.12,.35);put(fx,bell(1175,2.4),k+.2,.2);[put(mus,bell(f*2,1.8),k+.45+i*.4,.13,(-.3,.3)[i%2]) for i,f in enumerate((587,698,659,440))];put(mus,pad(Gma,D['holob']+.3,1300,.3,.4),k,.5)
k=c['listen'];e=k+D['listen'];x=V['c2'][0]+V['c2'][1]
for s in('c1','c2'):q=T(V[s][1]+.5);put(fx,filt(rg.normal(size=len(q)),[1500,5000],'band')*.05*np.minimum(1,q/.05)*np.minimum(1,(q[-1]-q)/.1),V[s][0]-.25,.9);put(fx,zap(.12),V[s][0]-.25,.2)
put(mus,pad([110,146.8,220],V['c2'][0]-k,700,.5,.5),k,.4);tune(V['a9'][0]+V['a9'][1]-.1,[(440,.4),(587,.7)],.10);put(mus,braam(38.9,2.6),x+.15,1.1);drone(x,e,1.2);heart(x+.3,.8);heart(x+1.0,.9);riser(e-1.2,e,.9)
k=c['end'];put(fx,boom(3.4),k,1.3);put(mus,braam(98,2.6),k,.8);drive(k+.1,k+D['end']-.2,[Dm,Bb,F,Cc],.7,1.5);whoosh(k+.3,.6);put(fx,taiko(80,.4),k+.4,.8);pop(k+.82,420,.5);ck=V['n4'][0]+.9;click(ck,.7);sparkle(ck+.03,.22)
k=c['tz1'];put(mus,braam(55,3),k,1.1);put(fx,boom(3),k,1.0);drone(k,c['end'],1.0);[heart(k+.5+i*.85,.6) for i in range(int((c['end']-k-.5)/.85))];put(fx,bell(294,3)[::-1][:int(1.6*SR)],k+.3,.12)
k=c['tz2'];put(mus,braam(38.9,2.4),k+.1,1.2);put(fx,zap(.35),k+.08,.4);trem(k+.2,c['end'],[146.8,220,233],.35);riser(c['end']-1.1,c['end'],.7)
i0=int(c['black']*SR);i1=int((c['tz1']-.02)*SR)
for b in(mus,fx):b[i0:i1]=0
GAIN={**{k:1.3 for k in V},'n1':1.3,'n2':1.35,'n3':1.45,'n4':1.5}
GAIN.update(ast.literal_eval(open('ep06/gain.txt').read()) if __import__('os').path.exists('ep06/gain.txt') else {})
S.finish('ep06',info,GAIN)

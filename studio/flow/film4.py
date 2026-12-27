"""Episode 1 with the intro: m0 (intro 30 s) + m1 + m2 up to the open portal"""
import subprocess as sp,json,numpy as np,soundfile as sf,cv2,re
exec(open('film.py').read().split('# joins')[0].replace("(1,2,3)","(0,1,2)").replace("n=[nf","n=[nf").replace("n=[nf(p) for p in P]","P=[R+'m0_7.mp4',R+'../title.mp4',R+'n2.mp4'];n=[nf(p) for p in P]"))
N=json.load(open('n2.json'))
seg=[];st=0
# m0 -> m1: best pair among the last second of the intro and the first second of the village piece
A=small(P[0],n[0]-40,n[0]-8);B=small(P[2],0,20);d=np.array([[abs(a-b).mean() for b in B] for a in A]);i,j=np.unravel_index(d.argmin(),d.shape);print('m0-m1',n[0]-40+i,j,round(d.min(),2),d.mean())
CUT=503;seg.append((0,0,CUT));seg.append((1,72,231));seg.append((0,CUT-6,int(n[0]-40+i)));st=int(j)
seg+= [(2,st,n[2])]
t0=[0];[t0.append(t0[-1]+(b-a)/FPS) for _,a,b in seg];FILM=t0[-1];END=3.6;D=FILM+END
Z=t0[3]-seg[3][1]/FPS;G=lambda i,t:Z+t;E=lambda t:Z+N['e']+t;VS=Z+N['v']
TT=lambda t:t0[1]+t-3.0
json.dump(dict(seg=seg,t0=t0,names=['m0_7','../title','n2'],title=[TT(6.8),t0[2]+.1]),open('info.json','w'));print('film',FILM,t0)
s0=open('film.py').read()
exec(s0[s0.index('# dialogue and effects'):s0.index('gl=G(0,24.3)')].split('bed(0,11')[0])
gl=G(0,24.3);cr=G(0,26.6);bu=G(0,29.6)
# ---- intro
drone(0,13.6,.9);bed(0,7,[Dm,Bm],.55,1300);arp(.3,6.6,(1175,1480,1760,1480,1175,880,1175,988),.55,.12);sparkle(.4,.12);sparkle(4.2,.1)
riser(5.4,7.2,.45);put(fx,boom(3),7.2,1.0);put(mus,braam(36.7,3),7.2,1.0);[heart(8.6+k*.8,.5) for k in range(6)]
put(mus,braam(41.2,2.6),10.6,.9);trem(11.2,13.9,[146.8,155.6,220],.4);riser(12.0,13.9,.85)
bl=13.95;put(fx,boom(3.8),bl,1.6);put(mus,braam(73.4,2.6),bl,.9);sparkle(bl+.15,.16)
bed(bl+.3,20.9,[Dm,Bm,Gm,A_],1.05,3000,1.65)
H=[73.4,73.4,61.7,49,55,73.4]
for k in range(13):put(fx,taiko(62,.8),bl+.6+k*.5,.55+.03*k)
[th(t,.8,p) for t,p in((16.7,-.3),(19.95,.3))];riser(19.2,20.85,.45)
put(fx,boom(3),20.85,1.2)
bo=TT(4.5);put(fx,boom(4),bo,1.7);put(mus,braam(36.7,3),bo,1.1);trem(bo+.4,TT(6.95),[293.7,370,440],.5);riser(TT(5.6),TT(6.95),.7);[put(fx,taiko(62,.8),bo+.5+k*.24,.4+.05*k) for k in range(8)]
ti=TT(7.0);put(fx,boom(4),ti,1.8);put(mus,braam(73.4,3.4),ti,1.2);put(mus,braam(110,3),ti+.05,.6);put(mus,pad([73.4,146.8,220,293.7,370,440,587],4.2,3200,.03,1.6),ti,1.2);sparkle(ti+.15,.17)
bed(TT(10.6),G(0,11),[Dm,Gm],.5);arp(TT(11),G(0,10.6),(587,740,880,740,659,587,740,494),.62,.17)
s1=s0[s0.index("pizz(12.2,gl-.3"):s0.index("pt=G(1,30.3)")].replace('pizz(12.2,gl-.3','pizz(G(0,12.2),E(-.9)');exec(s1[:s1.index('riser(gl-.4')])
# ---- the storm: no melody, only dread, then a magic hum
f0=E(0);put(fx,thunder(2.8),f0-.1,1.7);put(fx,boom(3.6),f0-.05,1.5);put(mus,braam(36.7,3),f0,1.1);drone(f0,E(19),1.3);put(fx,noise(19,220,1100),f0,.2)
trem(E(1.2),E(4.4),[146.8,155.6,220],.3);riser(E(3.2),E(4.45),.7)
CR=E(4.45);shatter(CR,.8);put(fx,boom(3.4),CR,1.4);put(mus,braam(41.2,3),CR,1.2);shatter(CR+1.5,.6);th(CR+2.2,.7,-.4);th(CR+4,.7,.4);[heart(CR+.6+k*.8,.7) for k in range(7)]
trem(CR+.6,E(10.8),[146.8,155.6,220,233],.42);riser(E(9.2),E(10.85),1.0)
BU=E(10.9);put(fx,boom(4),BU,1.8);put(mus,braam(73.4,3),BU,1.2);[whoosh(BU+.2+k*.13,.5,.55,-.8+k*.27) for k in range(7)]
trem(BU+1.6,E(17.8),[220,233,293.7,311],.36);[put(fx,taiko(60,.8),E(13)+k*.5,.5+.05*k) for k in range(9)];whoosh(E(14.3),.6,1.0,-.3);riser(E(16.2),E(17.85),1.1)
ST=E(17.95);[put(fx,thunder(2.8),ST+d,g) for d,g in((0,2.0),(.09,1.2),(.5,.9))];put(fx,boom(4),ST,2.2);put(mus,braam(73.4,3.4),ST+.03,1.3);put(fx,zap(.5),ST+.05,.8)
sparkle(E(19.3),.13);drone(E(19),E(28.4),.8,(73.4,110,146.8),700);put(mus,pad([293.7,440,587],8.6,1500,1.6,.8),E(19.6),.38);[heart(E(20.2)+k*.95,.6+.03*k) for k in range(8)];th(E(20.4),.35,.5);th(E(23.6),.35,-.5);sparkle(E(26.4),.09)
riser(VS-1.7,VS-.05,1.1);put(fx,boom(4),VS,2.0);put(fx,thunder(2.6),VS+.02,1.4);put(mus,braam(73.4,3.6),VS,1.3);put(mus,pad([146.8,220,293.7,370,440],3.2,2800,.05,.9),VS+.1,1.0);[put(fx,taiko(62,.8),VS+.5+k*.5,.7) for k in range(4)]
put(fx,boom(3.4),FILM,1.5);put(mus,braam(98,3),FILM,1);put(mus,pad([146.8,220,293.7,370,440,587],3.2,3000,.02,.8),FILM,.9);sparkle(FILM+.5,.16)
# ---- voices added by us
R0='/home/claude/smc-pine-fib-bot/'
CH="asetrate=48000*0.84,aresample=48000,atempo=1.22,equalizer=f=110:t=q:w=1:g=7,equalizer=f=2600:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=2:attack=12:release=160"
def voice(f,af,ss=0,to=99):
    sp.run(['ffmpeg','-v','error','-y','-i',R0+f,'-af',f'aresample=48000,atrim={ss}:{to},asetpts=PTS-STARTPTS,'+af,'-ac','1','/tmp/v.wav'],check=True);y,_=sf.read('/tmp/v.wav');a=np.where(abs(y)>.02)[0];return y[a[0]:a[-1]+4000]
FE="highpass=f=110,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3:attack=6:release=120";VJ="atempo=1.15,highpass=f=120,equalizer=f=3000:t=q:w=1:g=3"
yv=np.zeros_like(src);lvl=lambda z:np.sqrt((z**2).mean());a=int(G(0,1)*SR);ref=lvl(src[a:a+8*SR]);talk=[]
for nm,y,t,g,rt,wet in[('y1',voice('intro1/y1.wav',CH),7.35,1.9,2.2,.32),('y2',voice('intro1/y2.wav',CH),11.2,2.0,2.2,.32),
  ('v1',voice('ai/out/intro1/v_Gacrux.wav',VJ,0,4.95),14.35,1.8,3.0,.42),('v2',voice('ai/out/intro1/v_Gacrux.wav',VJ,4.95),18.6,2.7,1.6,.22),('v3',voice('ai/out/intro1/v_Gacrux.wav',VJ,4.95),VS+.25,3.0,2.4,.34),('y3',voice('intro1/y3.wav',CH),TT(3.6),2.9,1.6,.25)]:
    y=y/np.sqrt((y**2).mean());z=np.zeros((len(y)+int(rt*SR),2));z[:len(y)]=y[:,None];z=rev(z,rt,wet);i=int(t*SR);m=min(len(z),len(yv)-i);yv[i:i+m]+=z[:m]*ref*g*.62;print(nm,t,round(t+len(y)/SR,2))
SP=((.7,3.3),(6.0,7.6),(13.3,15.1),(20.5,22.5),(23.6,24.4))
qq=np.ones(len(src))
for a,b in SP:qq[int(E(a)*SR):int(E(b)*SR)]=1.45
src=src*np.convolve(qq,np.ones(4800)/4800,'same')[:,None]
s2=s0[s0.index('m_=rev(mus'):];src[:int(29*SR)]*=1.0
s2=s2.replace("talk=json.load(open('talk.json')) if len(sys.argv)>1 and sys.argv[1]=='t' else []",'').replace('g=np.full(L,5.0)','g=np.full(L,5.0);g[:int(TT(12)*SR)]=15;g[int(18.4*SR):int(TT(4.1)*SR)]=7')
s2=s2.replace("sf.write('raw.wav'","e=int(TT(12)*SR);mix[:e]*=.66;mix[e:e+3*SR]*=np.linspace(.66,1,3*SR)[:,None];a,b=int((E(0)-.2)*SR),int(E(19)*SR);w=np.convolve(np.r_[np.zeros(a),np.ones(b-a),np.zeros(len(mix)-b)],np.ones(24000)/24000,'same');mix*=(1-.18*w)[:,None];sf.write('raw.wav'")
s2=s2.replace("q=q[:L]*duck","g[int(E(-.2)*SR):int(E(19)*SR)]=13;g[int(E(19)*SR):int((VS-2)*SR)]=9;g[int((VS-2)*SR):int(FILM*SR)]=11;[g.__setitem__(slice(int(E(a)*SR),int(E(b)*SR)),4.5) for a,b in SP];g=np.convolve(g,np.ones(9600)/9600,'same');q=q[:L]*duck")
exec(s2)

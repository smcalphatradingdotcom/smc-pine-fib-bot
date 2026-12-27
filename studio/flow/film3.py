"""Episode 1 with the intro: m0 (intro 30 s) + m1 + m2 up to the open portal"""
import subprocess as sp,json,numpy as np,soundfile as sf,cv2,re
exec(open('film.py').read().split('# joins')[0].replace("(1,2,3)","(0,1,2)").replace("n=[nf(p) for p in P]","P=[P[0],R+'../title.mp4',R+'n1.mp4'];n=[nf(p) for p in P]"))
N=json.load(open('n1.json'))
seg=[];st=0
# m0 -> m1: best pair among the last second of the intro and the first second of the village piece
A=small(P[0],n[0]-40,n[0]-8);B=small(P[2],0,20);d=np.array([[abs(a-b).mean() for b in B] for a in A]);i,j=np.unravel_index(d.argmin(),d.shape);print('m0-m1',n[0]-40+i,j,round(d.min(),2),d.mean())
CUT=503;seg.append((0,0,CUT));seg.append((1,72,231));seg.append((0,CUT-6,int(n[0]-40+i)));st=int(j)
seg+= [(2,st,n[2])]
t0=[0];[t0.append(t0[-1]+(b-a)/FPS) for _,a,b in seg];FILM=t0[-1];END=3.6;D=FILM+END
Z=t0[3]-seg[3][1]/FPS;G=lambda i,t:Z+(t if i==0 else t+N['m2']);CR,BU,ST=[Z+N[k] for k in('crack','burst','strike')]
TT=lambda t:t0[1]+t-3.0
json.dump(dict(seg=seg,t0=t0,names=['m0','../title','n1'],title=[TT(6.8),t0[2]+.1]),open('info.json','w'));print('film',FILM,t0)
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
s1=s0[s0.index("pizz(12.2,gl-.3"):s0.index("pt=G(1,30.3)")].replace('pizz(12.2,','pizz(G(0,12.2),')
s1=s1[:s1.index('riser(gl-.4')]+s1[s1.index('bed(G(1,9.5)'):].replace('bed(G(1,9.5)','bed(ST+3.2').replace('arp(G(1,11)','arp(ST+4.2')
exec(s1)
# ---- the sky breaks: no melody, only dread
riser(gl-.3,CR,.7);drone(gl,ST+2.6,1.4);put(fx,boom(3.4),CR,1.4);put(mus,braam(36.7,3),CR,1.2);shatter(CR,.7);shatter(CR+2.2,.5)
trem(CR+.5,BU,[146.8,155.6,220,233],.45);trem(CR+3,ST,[293.7,311,440,466],.4);[heart(CR+.4+k*.72,.75) for k in range(8)]
for k,(a,g) in enumerate(((1.0,.7),(2.2,.8),(3.3,.7),(4.1,1.0),(4.8,1.0),(5.4,1.2))):th(CR+a+.12,g,(-.5,.5)[k%2])
put(fx,noise(ST-CR,250,1400),CR,.30);riser(CR+3.6,BU,1.0)
put(fx,boom(4),BU+.25,1.8);put(mus,braam(41.2,3),BU+.25,1.3);[whoosh(BU+.4+i*.2,.5,.6,-.8+i*.27) for i in range(7)];th(BU+1.35,.9,-.4);th(BU+2.3,1.0,.4);th(BU+2.85,1.1,0)
riser(ST-1.6,ST-.2,1.0);[put(fx,thunder(2.6),ST-.2+d,g) for d,g in((0,2.0),(.09,1.2))];put(fx,boom(4),ST-.15,2.2);put(mus,braam(73.4,3.4),ST-.1,1.3);put(fx,zap(.5),ST,.8);sparkle(ST+.8,.16);drone(ST,ST+4,.8)
pt=G(1,29.3);riser(pt-.4,FILM,.9);trem(pt,FILM,[293.7,370,440],.45)
put(fx,boom(3.4),FILM,1.4);put(mus,braam(73.4,3),FILM,1);put(mus,pad([146.8,220,293.7,370,440,587],3.2,3000,.02,.8),FILM,.9);sparkle(FILM+.5,.16)
# ---- voices added by us
R0='/home/claude/smc-pine-fib-bot/'
CH="asetrate=48000*0.84,aresample=48000,atempo=1.22,equalizer=f=110:t=q:w=1:g=7,equalizer=f=2600:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=2:attack=12:release=160"
def voice(f,af,ss=0,to=99):
    sp.run(['ffmpeg','-v','error','-y','-i',R0+f,'-af',f'aresample=48000,atrim={ss}:{to},asetpts=PTS-STARTPTS,'+af,'-ac','1','/tmp/v.wav'],check=True);y,_=sf.read('/tmp/v.wav');a=np.where(abs(y)>.02)[0];return y[a[0]:a[-1]+4000]
FE="highpass=f=110,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-22dB:ratio=3:attack=6:release=120";VJ="atempo=1.15,highpass=f=120,equalizer=f=3000:t=q:w=1:g=3"
yv=np.zeros_like(src);lvl=lambda z:np.sqrt((z**2).mean());a=int(G(0,1)*SR);ref=lvl(src[a:a+8*SR]);talk=[]
for nm,y,t,g,rt,wet in[('y1',voice('intro1/y1.wav',CH),7.35,1.9,2.2,.32),('y2',voice('intro1/y2.wav',CH),11.2,2.0,2.2,.32),
  ('v1',voice('ai/out/intro1/v_Gacrux.wav',VJ,0,4.95),14.35,1.8,3.0,.42),('v2',voice('ai/out/intro1/v_Gacrux.wav',VJ,4.95),18.6,2.7,1.6,.22),('c',voice('ai/out/fear1/c3.wav',FE),CR+1.3,3.1,1.2,.13),('a',voice('ai/out/fear1/a1.wav',FE),BU+1.2,3.6,1.2,.13),('y3',voice('intro1/y3.wav',CH),TT(3.6),2.9,1.6,.25)]:
    y=y/np.sqrt((y**2).mean());z=np.zeros((len(y)+int(rt*SR),2));z[:len(y)]=y[:,None];z=rev(z,rt,wet);i=int(t*SR);m=min(len(z),len(yv)-i);yv[i:i+m]+=z[:m]*ref*g*.62;print(nm,t,round(t+len(y)/SR,2))
s2=s0[s0.index('m_=rev(mus'):];src[:int(29*SR)]*=1.0
s2=s2.replace("talk=json.load(open('talk.json')) if len(sys.argv)>1 and sys.argv[1]=='t' else []",'').replace('g=np.full(L,5.0)','g=np.full(L,5.0);g[:int(TT(12)*SR)]=15;g[int(18.4*SR):int(TT(4.1)*SR)]=7')
s2=s2.replace("sf.write('raw.wav'","E=int(TT(12)*SR);mix[:E]*=.66;mix[E:E+3*SR]*=np.linspace(.66,1,3*SR)[:,None];a,b=int(CR*SR),int((ST+3)*SR);w=np.convolve(np.r_[np.zeros(a),np.ones(b-a),np.zeros(len(mix)-b)],np.ones(24000)/24000,'same');mix*=(1-.30*w)[:,None];sf.write('raw.wav'")
s2=s2.replace("q=q[:L]*duck","a,b=int(CR*SR),int((ST+2.5)*SR);g[a:b]=16;g[int((CR+1.3)*SR):int((CR+5.95)*SR)]=7;g[int((BU+1.0)*SR):int((BU+3.0)*SR)]=7;g=np.convolve(g,np.ones(9600)/9600,'same');q=q[:L]*duck")
exec(s2)

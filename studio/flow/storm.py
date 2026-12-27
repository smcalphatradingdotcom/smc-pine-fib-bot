"""storm.py: rebuilds the sky-breaks scene as one frightening storm: slow crack, shaking, lightning, comets, one huge strike that brings the Vajram. Writes n1.mp4 (pieces m1 + m2) and n1.json with the times"""
import cv2,numpy as np,subprocess as sp,json,math
F='/home/claude/smc-pine-fib-bot/ai/flow/ep1/';W,H=720,1280;rg=np.random.default_rng(5)
SEG=[(F+'m1.mp4',0,628),('/tmp/slow.mp4',0,139),(F+'m1.mp4',698,785),('/tmp/slow2.mp4',0,66),(F+'m2.mp4',293,731)]
S=[0];[S.append(S[-1]+b-a) for _,a,b in SEG];C0,BU,ST,END=S[1],S[2],S[3],S[5];print('crack',C0/24,'burst',BU/24,'strike',ST/24,'end',END/24)
json.dump(dict(crack=C0/24,burst=BU/24,strike=ST/24,end=END/24,m2=S[4]/24-293/24),open('n1.json','w'))
def path(a,b,rough,r):
    P=[np.array(a,float),np.array(b,float)];d=np.linalg.norm(P[1]-P[0])*rough
    for _ in range(7):
        Q=[P[0]]
        for u,v in zip(P,P[1:]): n=np.array([-(v-u)[1],(v-u)[0]]);n/=np.linalg.norm(n)+1e-6;Q+=[(u+v)/2+n*r.normal()*d,v]
        P=Q;d*=.55
    return np.array(P)
def bolt(a,b,seed,th=3,br=5,col=(255,190,150),rough=.10):
    r=np.random.default_rng(seed);L=np.zeros((H,W,3),'uint8');sh=lambda p:[np.round(p*8).astype(np.int32)]
    m=path(a,b,rough,r);cv2.polylines(L,sh(m),False,(255,255,255),th,cv2.LINE_AA,3)
    for k in range(br):
        i=int(r.uniform(.12,.8)*len(m));v=np.array(b,float)-a;an=r.choice([-1,1])*r.uniform(.4,.95);R=np.array([[math.cos(an),-math.sin(an)],[math.sin(an),math.cos(an)]])
        cv2.polylines(L,sh(path(m[i],m[i]+R@v*r.uniform(.2,.42),.13,r)),False,(235,235,235),max(1,th-2),cv2.LINE_AA,3)
    s=cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA).astype('f4');g=cv2.GaussianBlur(s,(0,0),2.2)*2.6+cv2.GaussianBlur(s,(0,0),9)*5
    g=cv2.resize(g,(W,H))*(np.array(col,'f4')/255);return np.clip(L.astype('f4')+g,0,255).astype('uint8')
VI=(255,120,190);CY=(255,225,120)
# frame -> list of (bolt layer, strength), and flash (strength, colour)
bolts={};flash=np.zeros((END+40,3),'f4')
def ev(f,a,b,seed,th=3,col=VI,pw=.5,life=7,br=5):
    for v in range(2):
        L=bolt(a,b,seed+v*100,th,br,col)
        for k in range(life):
            if (k//2)%2==v: bolts.setdefault(f+k,[]).append((L,(1,.75,.95,.5,.7,.35,.2,.15,.1,.05)[k]))
    for k in range(life+5): flash[f+k]+=np.array(col)/255.*pw*(1,.35,.8,.45,.3,.2,.14,.1,.07,.05,.03,.02,.01,0,0)[k]
sec=lambda s:C0+int(s*24)
ev(sec(1.0),(90,-20),(40,430),11,3,pw=.35);ev(sec(2.2),(640,-20),(560,560),12,3,pw=.45);ev(sec(3.3),(200,-20),(300,640),13,3,pw=.4)
ev(sec(4.1),(690,-20),(600,700),14,4,pw=.55);ev(sec(4.8),(60,-20),(180,760),15,4,pw=.6);ev(sec(5.4),(420,-20),(520,820),16,4,pw=.7)
ev(BU+30,(120,-20),(60,560),17,3,pw=.4);ev(BU+52,(600,-20),(640,480),18,3,CY,pw=.45);ev(BU+66,(200,-20),(330,420),19,4,CY,pw=.5)
X=(378,268);ev(ST-5,(300,-30),X,30,6,CY,pw=.9,life=5,br=8);ev(ST,(330,-30),X,31,8,CY,pw=0,life=9,br=9)
for k in range(30): flash[ST+k]+=np.array(CY)/255.*1.15*math.exp(-k/6.5)
fl=lambda f:0 if f<C0 else min(1,(f-C0)/60.) if f<ST else math.exp(-(f-ST)/20.)
enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate','24','-i','-','-c:v','libx264','-preset','fast','-crf','9','-pix_fmt','yuv420p','/tmp/n1v.mp4'],stdin=sp.PIPE)
n=0;yy=np.linspace(1,.25,H,dtype='f4')[:,None,None]
for p,a,b in SEG:
    c=cv2.VideoCapture(p);c.set(1,a)
    for f in range(a,b):
        ok,i=c.read();assert ok,(p,f)
        if C0<=n<ST+80:
            d=fl(n)   # stormy: darker, colder, shaking
            if n<ST+60: i=cv2.convertScaleAbs(i,alpha=1-.16*d);i=cv2.addWeighted(i,1-.25*d,cv2.cvtColor(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR),.25*d,0)
            am=(1.2+4.5*max(0,(n-C0)/(BU-C0))**2) if n<BU else 2.5+7*math.exp(-(n-BU)/9) if n<ST else 13*math.exp(-(n-ST)/9);am*=min(1,(n-C0)/24) if n<ST else 1
            z=1+.03*(min(1,(n-C0)/24) if n<ST+50 else max(0,1-(n-ST-50)/30));t=n/24
            dx=am*(math.sin(t*47)+.6*math.sin(t*71+1));dy=am*(math.sin(t*53+2)+.6*math.sin(t*83));lim=(z-1)*W/2;dx=max(-lim,min(lim,dx));dy=max(-lim,min(lim,dy))
            i=cv2.warpAffine(i,np.float32([[z,0,(1-z)*W/2+dx],[0,z,(1-z)*H/2+dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            if flash[n].max()>.01:
                q=i.astype('f4');q=q*(1+flash[n]*1.5)+flash[n]*110*yy*min(1,flash[n].max()*1.3)
                if flash[n].max()>.6: q+=(flash[n].max()-.6)*300
                i=np.clip(q,0,255).astype('uint8')
            for L,s in bolts.get(n,[]): i=cv2.add(i,cv2.convertScaleAbs(L,alpha=s))
        enc.stdin.write(i.tobytes());n+=1
enc.stdin.close();enc.wait();assert n==END,(n,END)
# sound of the pieces: talk stays until the crack; the old cheerful line is gone
SR=48000;rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2)
A,B=rd(F+'m1.mp4'),rd(F+'m2.mp4');out=np.zeros((int(END/24*SR),2));x=int(.05*SR)
def lay(w,a,b,t):
    k=w[int(a*SR):int(b*SR)].copy();k[:x]*=np.linspace(0,1,x)[:,None];k[-x:]*=np.linspace(1,0,x)[:,None];i=int(t*SR);m=min(len(k),len(out)-i);out[i:i+m]+=k[:m]
lay(A,0,26.2,0);lay(A,26.2,29.1,C0/24);lay(A,26.2,29.1,C0/24+2.9);lay(A,29.1,32.7,BU/24);lay(B,10.75,12.2,ST/24);lay(B,10.75,12.05,ST/24+1.4);lay(B,293/24,731/24,S[4]/24)
import soundfile as sf;sf.write('/tmp/n1.wav',out,SR,subtype='FLOAT')
sp.run('ffmpeg -v error -y -i /tmp/n1v.mp4 -i /tmp/n1.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k /home/claude/smc-pine-fib-bot/ai/flow/ep1/n1.mp4',shell=True,check=True)

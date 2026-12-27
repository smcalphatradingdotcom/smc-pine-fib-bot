"""storm2.py: m1 (village talk) + E (new storm take) + the hero vision from the intro -> n2.mp4, n2.json"""
import cv2,numpy as np,subprocess as sp,json,math,soundfile as sf
F='/home/claude/smc-pine-fib-bot/ai/flow/ep1/';W,H=720,1280;SR=48000
nf=lambda p:int(cv2.VideoCapture(p).get(7))
NE=nf(F+'e1.mp4');SEG=[(F+'m1.mp4',0,554),(F+'e1.mp4',0,NE-1),(F+'m0.mp4',432,497)]
S=[0];[S.append(S[-1]+b-a) for _,a,b in SEG];E0,V0,END=S[1],S[2],S[3]
json.dump(dict(e=E0/24,v=V0/24,end=END/24),open('n2.json','w'));print(S)
enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate','24','-i','-','-c:v','libx264','-preset','fast','-crf','12','-pix_fmt','yuv420p','/tmp/n2v.mp4'],stdin=sp.PIPE)
VI=np.array((255,170,205),'f4');CY=np.array((255,250,225),'f4');n=0
for p,a,b in SEG:
    c=cv2.VideoCapture(p);c.set(1,a)
    for f in range(a,b):
        ok,i=c.read();assert ok,(p,f)
        if E0-3<=n<E0+16:            # thunder flash: the mood turns
            k=(n-E0);w=(.45,.8,1)[k+3] if k<0 else (1 if k<2 else math.exp(-(k-1)/3.6)*(1.25 if 6<k<9 else 1));u=min(1,w)*.93;i=np.clip(i*(1-u)+VI*u,0,255).astype('uint8')
        if V0-13<=n<V0: w=((n-V0+14)/13)**1.7;i=np.clip(i*(1-w)+CY*w,0,255).astype('uint8')
        if V0<=n<V0+16: w=math.exp(-(n-V0)/4.5);i=np.clip(i*(1-w)+CY*w,0,255).astype('uint8')
        if n>=END-12: w=(n-END+13)/12;i=np.clip(i*(1-w),0,255).astype('uint8')
        enc.stdin.write(i.tobytes());n+=1
enc.stdin.close();enc.wait()
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2)
out=np.zeros((int(END/24*SR)+SR,2));x=int(.04*SR)
for k,(p,a,b) in enumerate(SEG):
    w=rd(p)[int(a/24*SR):int(b/24*SR)].copy();w[:x]*=np.linspace(0,1,x)[:,None];w[-x:]*=np.linspace(1,0,x)[:,None];i=int(S[k]/24*SR);out[i:i+len(w)]+=w*(1 if k<2 else .5)
out=out[:int(END/24*SR)];sf.write('/tmp/n2.wav',out,SR,subtype='FLOAT')
sp.run(f'ffmpeg -v error -y -i /tmp/n2v.mp4 -i /tmp/n2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k {F}n2.mp4',shell=True,check=True)

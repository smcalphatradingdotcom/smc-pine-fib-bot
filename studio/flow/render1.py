"""render.py OUT [seconds]: joins the pieces (8-frame blend at each join), title, end card, cover, sound mix.wav"""
import cv2,json,sys,subprocess as sp,numpy as np
R=sys.argv[3] if len(sys.argv)>3 else '/home/claude/smc-pine-fib-bot/ai/flow/ep1/'
I=json.load(open('info.json'));seg=I['seg'];lim=float(sys.argv[2]) if len(sys.argv)>2 else None;pre=lim is not None
def rgba(f): i=cv2.imread(f,-1);a=i[...,3:].astype('f4')/255;return i[...,:3].astype('f4')*a,1-a
ti,ta=rgba('title.png');ei,ea=rgba('end.png')
W,H=1080,1920;enc=['-c:v','libx264','-preset','veryfast','-b:v','4600k','-maxrate','5000k','-bufsize','9000k'] if not pre else ['-c:v','libx264','-preset','veryfast','-crf','20']
total=(lim if pre else I['t0'][-1]+3.6+.6)
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate','24','-i','-','-i','mix.wav','-af',f'apad,afade=t=out:st={total-.6:.2f}:d=0.6' if pre else 'apad','-t',str(total),*enc,'-g','48','-pix_fmt','yuv420p','-color_range','tv','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',sys.argv[1]],stdin=sp.PIPE)
up=lambda i:cv2.resize(i,(W,H),interpolation=cv2.INTER_LANCZOS4)
n=0;prev=None;stop=False
for s,(i,a,b) in enumerate(seg):
    c=cv2.VideoCapture(f'{R}{I["names"][i]}.mp4');c.set(1,a);nx=None
    tail=[]
    if s: tail=prev
    k=0
    for f in range(a,b):
        ok,im=c.read()
        if not ok:break
        if k<len(tail): w=(k+1)/(len(tail)+1);im=cv2.addWeighted(tail[k],1-w,im,w,0)
        im=up(im);t=n/24
        T0,T1=I.get('title',[.15,3.3])
        if T0<=t<T1:
            o=np.clip(min((t-T0)/.25,(T1-t)/.5),0,1)
            if o>0: im=np.clip(im*(1-o*(1-ta))+ti*o,0,255).astype('uint8')
        p.stdin.write(im.tobytes());last=im;n+=1;k+=1
        if pre and n/24>=lim: stop=True;break
    if stop:break
    prev=[]
    for _ in range(8):
        ok,im=c.read()
        if ok:prev.append(im)
if not pre:
    bl=cv2.resize(cv2.GaussianBlur(cv2.resize(last,(270,480)),(0,0),7),(W,H)).astype('f4')*.38
    for f in range(round(3.6*24)):
        o=min(1,f/10);o2=np.clip((f-5)/9,0,1);im=last*(1-o)+bl*o;im=im*(1-o2*(1-ea))+ei*o2;p.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
    cv=cv2.imread('cover_final.png')
    for f in range(16):p.stdin.write(cv.tobytes())
p.stdin.close();p.wait();print('frames',n)

"""render7.py OUT [low]: cut list -> 1080x1920 from hi/<part>.mp4 (1440x2560, made by runup.py); "low" = quick look from scene.mp4"""
import cv2,sys,subprocess as sp,numpy as np,math
from shots import *
from hair import fix
LOW=len(sys.argv)>2
s=open('render4.py').read();exec(s[s.index('def rgba'):s.index('TB=cv2')])
TB=cv2.imread('tl.png');TB=cv2.resize(TB,(W,H),interpolation=cv2.INTER_LANCZOS4)
total=FILM+3.6+.6
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate','24','-i','-','-i','mix.wav','-af','apad','-t',str(total),'-c:v','libx264','-preset','medium','-b:v','5200k','-maxrate','6500k','-bufsize','11000k','-g','48','-pix_fmt','yuv420p','-color_range','tv','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',sys.argv[1]],stdin=sp.PIPE)
HI={} if LOW else {n_:cv2.VideoCapture(f'../hi/{n_}.mp4') for n_,_,_ in PARTS};scn=cv2.VideoCapture('../scene.mp4');tv=cv2.VideoCapture('title.mp4');n=0;last=None
VI=np.array((255,190,215),'f4')
ease=lambda u:u*u*(3-2*u)
for a,b,cx,cy,z0,z1,kind,m,ln in SEG:
    if kind=='title':v,f0=tv,a
    elif kind=='black' or LOW:v,f0=scn,a
    else:n_,t0=part((a+.01)/24);v,f0=HI[n_],a-round(t0*24)
    v.set(1,f0);buf=None
    if kind=="slow":buf=[v.read()[1] for _ in range(b-a+1)]
    for f in range(ln):
        if kind=='black':
            o=(last*max(0,1-(f+1)/5)).astype('uint8');p.stdin.write(o.tobytes());n+=1;continue
        if buf:
            u=ease(f/(ln-1))*.35+.65*f/(ln-1);u*=len(buf)-1;j=min(int(u),len(buf)-2);w=u-j;i=cv2.addWeighted(buf[j],1-w,buf[j+1],w,0)
        else:
            ok,i=v.read();assert ok,(kind,a,f)
        z=z0+(z1-z0)*ease(f/max(1,ln-1));s_=i.shape[1]/720;k=1.5*z/s_
        if kind!='title':i=fix(i,(a+f)/24)
        x=min(max(cx-360/z,0),720-720/z);y=min(max(cy-640/z,0),1280-1280/z)
        M_=np.float32([[k,0,-x*k*s_],[0,k,-y*k*s_]]);o=cv2.warpAffine(i,M_,(W,H),flags=cv2.INTER_LANCZOS4 if k>.95 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        o=sharp(o)
        if kind!='title':o=grade(o)
        if kind=='in' and f<9:w=math.exp(-f/3);o=np.clip(o*(1-w)+VI*w,0,255).astype('uint8')
        if kind=='flash' and f>=ln-5:w=((f-ln+6)/5)**1.5;o=np.clip(o*(1-w)+VI*w,0,255).astype('uint8')
        if kind=='title':
            if f<10:w=math.exp(-f/3);o=np.clip(o*(1-w)+VI*w,0,255).astype('uint8')
            q=np.clip(min((f-72)/12,(ln-f)/6),0,1)
            if q>0:o=np.clip(o*(1-q*(1-ta))+ti*q,0,255).astype('uint8')
        if m==0 and f<8:o=(o*((f+1)/8)).astype('uint8')
        p.stdin.write(o.tobytes());last=o;n+=1
bl=TB.astype('f4')
for f in range(round(3.6*24)):
    o=min(1,f/10);o2=np.clip((f-5)/9,0,1);im=bl*o;im=im*(1-o2*(1-ea))+ei*o2;p.stdin.write(np.clip(im,0,255).astype('uint8').tobytes())
cv=cv2.resize(cv2.imread('cover2.png'),(W,H))
for f in range(16):p.stdin.write(cv.tobytes())
p.stdin.close();print('frames',n,'exit',p.wait())

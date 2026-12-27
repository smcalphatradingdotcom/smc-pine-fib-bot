"""seven.py: takes the eighth world (right middle) out of the intro -> m0_7.mp4"""
import cv2,numpy as np,subprocess as sp
F='/home/claude/smc-pine-fib-bot/ai/flow/ep1/';c=cv2.VideoCapture(F+'m0.mp4');I=[]
while 1:
    ok,i=c.read()
    if not ok:break
    I.append(i)
K=[(0,650,584,100),(24,668,582,110),(48,712,585,124),(72,765,588,140),(96,830,590,158),(120,900,590,170)]
T=I[0][925:1125,480:565].astype('f4');T=np.hstack([T,T[:,::-1],T,T[:,::-1]]);T=np.vstack([T,T[::-1],T]);T-=cv2.GaussianBlur(T,(0,0),14)   # stars only
yy,xx=np.mgrid[0:1280,0:720].astype('f4')
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-framerate','24','-i','-','-i',F+'m0.mp4','-map','0:v','-map','1:a','-c:v','libx264','-crf','8','-preset','fast','-pix_fmt','yuv420p','-c:a','copy',F+'m0_7.mp4'],stdin=sp.PIPE)
for k,i in enumerate(I):
    if k<120:
        x,y,r=[np.interp(k,[q[0] for q in K],[q[j] for q in K]) for j in(1,2,3)];z=r/100
        d=np.hypot(xx-x,yy-y)/r;hole=(d<1.04).astype('uint8')
        s=cv2.resize(i,(90,160),interpolation=cv2.INTER_AREA).astype('f4');h=cv2.resize(cv2.dilate(hole,np.ones((9,9))),(90,160),interpolation=cv2.INTER_NEAREST)>0
        if h.any():
            f=s.copy();f[h]=s[(~h)&cv2.dilate(h.astype('uint8'),np.ones((5,5))).astype(bool)].mean(0)
            for _ in range(400): f[h]=cv2.blur(f,(3,3),borderType=cv2.BORDER_REPLICATE)[h]
            f=cv2.resize(f,(720,1280),interpolation=cv2.INTER_CUBIC)
            st=cv2.warpAffine(T,np.float32([[z,0,x-170*z],[0,z,y-300*z]]),(720,1280),borderMode=cv2.BORDER_REFLECT)
            m=np.clip((1.12-d)/.1,0,1)[...,None];i=np.clip(i*(1-m)+(f+st)*m,0,255).astype('uint8')
    p.stdin.write(i.tobytes())
p.stdin.close();p.wait()

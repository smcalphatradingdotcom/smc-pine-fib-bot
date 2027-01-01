import cv2,torch,numpy as np,subprocess as sp,os,time
from up import load
torch.set_num_threads(2);n=load('realesr-animevideov3.pth').to(memory_format=torch.channels_last)
c=cv2.VideoCapture('scene.mp4')
os.makedirs('hi',exist_ok=True)
for nm,a,b in [('p1',0,10),('p2',33,46.3),('p3',10,20.1),('p4',20,33.1),('p5',46,59.1),('p6',72,82.2),('p7',92,102.1),('p8',102,112.1),('p9a',112,122.1),('p9b',122,132.05)]:
    f=f'hi/{nm}.mp4'
    if os.path.exists(f):continue
    a,b=round(a*24),min(round(b*24),3170);c.set(1,a)
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1440x2560','-framerate','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p',f+'.tmp.mp4'],stdin=sp.PIPE);t=time.time()
    for k in range(a,b):
        ok,i=c.read()
        if not ok:break
        x=torch.from_numpy(i[...,::-1].copy()).permute(2,0,1)[None].float().div(255).contiguous(memory_format=torch.channels_last)
        with torch.inference_mode():y=n(x)
        p.stdin.write((y[0].clamp(0,1).permute(1,2,0).numpy()[...,::-1]*255+.5).astype('uint8').tobytes())
        if (k-a)%48==0:print(nm,k-a,b-a,round(time.time()-t),flush=True)
    p.stdin.close();p.wait();os.rename(f+'.tmp.mp4',f)
print('ALL DONE')

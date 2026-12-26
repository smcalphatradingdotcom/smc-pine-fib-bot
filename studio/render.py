import sys,base64,subprocess,os,time
from film import *
ep,a,b,port=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); serve(port); D=f'{ep}/seg'; os.makedirs(D,exist_ok=True)
with sync_playwright() as p:
    pg=page(p,port,1,ep+'r.html'); S=60; t0=time.time(); b=min(b,round(pg.evaluate('DUR')*30))
    for k in range(a,b,S):
        f=f'{D}/{k:05d}.mp4'
        if os.path.exists(f): continue
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-g','30','-threads','2',f'{D}/tmp_{k}.mp4'],stdin=subprocess.PIPE)
        for i in range(k,min(k+S,b)): ff.stdin.write(base64.b64decode(pg.evaluate(f'grab({i/30+.0005},.95)')))
        ff.stdin.close(); assert ff.wait()==0; os.rename(f'{D}/tmp_{k}.mp4',f); print(k,round(time.time()-t0),flush=True)

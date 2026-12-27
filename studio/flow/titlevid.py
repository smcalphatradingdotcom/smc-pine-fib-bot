import cv2,subprocess as sp,sys
T=sys.argv[1];c=cv2.VideoCapture(T);D=11.6;W,H=1080,1920
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-framerate','24','-i','-','-i','title.wav','-c:v','libx264','-preset','slow','-crf','15','-maxrate','14M','-bufsize','24M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-ar','48000','-t',str(D),'-movflags','+faststart',sys.argv[2]],stdin=sp.PIPE)
n=round(D*24);la=None
for k in range(n):
    ok,i=c.read()
    if ok:la=i
    i=la;z=1+.05*max(0,(k-180)/(n-180))**1.2        # slow push-in over the finished title, goes on through the hold
    M=cv2.getRotationMatrix2D((360,640),0,z*1.5);M[0,2]+=180;M[1,2]+=320
    o=cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE);b=cv2.GaussianBlur(o,(0,0),1.4);o=cv2.addWeighted(o,1.35,b,-.35,0)
    p.stdin.write(cv2.cvtColor(o,cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close();p.wait()

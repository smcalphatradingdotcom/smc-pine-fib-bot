"""Part 7: the girl took his lightning, so the cyan lock Flow kept drawing turns dark.
Keys: second, lock centre (x,y in 180x320). Only the cyan patch sitting on that centre is changed, never the towers behind."""
import cv2,numpy as np
K=np.array([(93.3,42,107),(93.7,41,107),(94.3,36,107),(95.0,44,103),(95.4,49,102),(95.9,48,95),(96.3,46,94),(96.85,46,94),(98.1,51,111),(98.25,52,112),(98.5,63,119),(98.7,66,119),(99.0,54,108),(99.2,50,107),(99.7,49,109),(100.3,48,115),(100.8,42,120),(101.3,41,121),(101.9,40,119)])
def fix(i,t):
    if not 93.3<=t<=102:return i
    h,w=i.shape[:2];s=w/180;cx,cy=np.interp(t,K[:,0],K[:,1]),np.interp(t,K[:,0],K[:,2])
    q=cv2.resize(i,(360,640),interpolation=cv2.INTER_AREA).astype('f4');c=np.minimum(q[...,0],q[...,1])-q[...,2]
    yy,xx=np.mgrid[:640,:360];d=np.hypot((xx/2-cx)/21,(yy/2-cy)/15)
    n,lb,st,ce=cv2.connectedComponentsWithStats(((c>14)&(d<1)).astype('u1'),connectivity=4)
    keep=np.zeros((640,360),'u1')
    for k in range(1,n):
        e=np.hypot((ce[k][0]/2-cx)/21,(ce[k][1]/2-cy)/15)
        if st[k][4]>=4 and e<.55:keep[lb==k]=1
    if not keep.any():return i
    keep=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype('f4')
    m=cv2.resize(cv2.GaussianBlur(keep,(0,0),1.2),(w,h),interpolation=cv2.INTER_LINEAR)
    y0,y1,x0,x1=[int(v*s) for v in(max(cy-24,0),cy+24,max(cx-32,0),cx+32)]
    p=i[y0:y1,x0:x1].astype('f4');b,g,r=p[...,0],p[...,1],p[...,2]
    a=(np.clip((np.minimum(b,g)-r+2)/12,0,1)*m[y0:y1,x0:x1]*min(1,(t-93.3)/.5))[...,None]
    a=cv2.GaussianBlur(a[...,0],(0,0),max(.5,s*.25))[...,None]
    L=.45*g+.25*b+.3*r;dark=np.stack([12+L*.15,11+L*.13,11+L*.125],-1)
    o=i.copy();o[y0:y1,x0:x1]=np.clip(p*(1-a)+dark*a,0,255);return o
if __name__=='__main__':
    v=cv2.VideoCapture('../scene.mp4');R=[]
    for t in(93.5,93.8,94.1,94.4,94.7,95,95.2,95.5,95.7,95.9,96.1,96.3,96.5,96.75,98.25,98.4,98.5,98.6,98.7,98.8,98.9,99.0,99.2,99.7,100.1,100.5,100.9,101.3,101.6,101.8):
        v.set(1,round(t*24));_,i=v.read();a=fix(i,t)[120:310,0:190];cv2.putText(a,str(t),(3,18),0,.5,(255,255,255));R.append(a)
    cv2.imwrite('hair.jpg',np.vstack([np.hstack(R[k:k+10]) for k in(0,10,20)]))

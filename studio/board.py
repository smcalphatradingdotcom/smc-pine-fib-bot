from film import *
import cv2,numpy as np,subprocess,json,sys
import soundfile as sf
sys.path.insert(0,'.')
T0={'hookA':0,'hookB':2.95,'title':5,'jump':7,'ask':9.1,'deny':12.3,'boo':16.25,'crackW':17.5,'crackF':19.6,'seven':23.35,'aim':26.3,'shout':29,'leap':30.55,'catch':33.85,'glowhand':35.55,'fall':38.85,'hello':40.4,'what':42.75,'panic':44.9,'who':48.35,'dark':49.8,'eyes':51.3,'stun':54.15,'end':55}
# name, seconds, still, zoom from->to, lines
B=[('cold',2.0,('hookB',1.3),(1,1.12),[('a6',.45)]),('title',1.9,('title',1.2),(1,1.05),[]),
('stars',5.4,('jump',.3),(1.0,1.14),[('c1',.7),('a1',3.3)]),('thunder',1.7,('jump',1.05),(1.06,1.0),[('a2',.4)]),('tease',3.0,('ask',2.0),(1,1.08),[('c2',.15)]),('deny',3.7,('deny',3.2),(1,1.09),[('a3',.35)]),
('hush',1.7,('crackW',.2),(1.0,1.05),[]),('crack',2.0,('crackW',1.8),(1.0,1.1),[]),('look',1.9,('crackF',1.9),(1,1.06),[('c3',.1)]),('sky',2.2,('crackF',3.3),(1.08,1.16),[('a4',.2)]),
('seven',3.4,('seven',2.0),(1,1.14),[]),('fall1',1.6,('aim',.7),(1,1.2),[]),('go',2.3,('shout',.6),(1,1.08),[('a5',.1)]),('stuck',2.7,('aim',1.8),(1,1.06),[('c4',.15)]),
('fear',2.6,('hookA',1.0),(1,1.16),[]),('call',1.2,('aim',2.6),(1.05,1.15),[('c5',.12)]),('run1',.8,('leap',.7),(1,1.06),[]),('run2',.7,('leap',1.7),(1,1.06),[]),('jump2',1.3,('leap',2.9),(1,1.12),[('a6',0.0)]),('catch',1.9,('catch',.8),(1.1,1.0),[]),
('still',1.8,('glowhand',.9),(1,1.06),[]),('see',2.2,('what',1.3),(1,1.05),[('c6',.15)]),('mine',2.6,('glowhand',2.7),(1.05,1.14),[('a7',.2)]),
('po1',.5,('fall',.3),(1,1.03),[]),('po2',.35,('fall',.72),(1,1.03),[]),('po3',.8,('fall',1.2),(1.03,1.0),[]),('airu',3.5,('hello',1.5),(1,1.07),[('e1',.35)]),('talk',2.9,('what',1.0),(1.05,1.12),[('c7',.1)]),('warn',4.7,('panic',2.6),(1,1.12),[('e2',.1)]),
('who',1.3,('who',1.0),(1,1.05),[('a8',.35)]),('dark',1.7,('dark',1.2),(1,1.1),[]),('eyes',3.0,('eyes',2.2),(1,1.12),[('y1',.8)]),('ask2',2.6,('stun',.7),(1,1.14),[('a9',.45)]),('end',4.2,('end',5.0),(1,1.0),[])]
t=0;cuts=[];say=[];L=json.load(open('film01/lines.json'));D_=lambda i:sf.info(f'film01/v/{i}.wav').duration
TAIL=dict(deny=.45,sky=.4,call=.15,cold=.15,ask2=.9,eyes=.35,see=.35,mine=.6)
N=[]
for n,d,s,z,l in B:
    e=0;l2=[]
    for i,q in l:
        q=max(q,e+.3 if e else q); l2.append((i,q)); e=q+D_(i)
    N.append((n,max(d if not l else 0,e+TAIL.get(n,.2)) if l else d,s,z,l2))
B=N
for n,d,s,z,l in B:
    cuts.append([n,t,d]); say+=[[i,t+q,sf.info(f'film01/v/{i}.wav').duration,L[i]['who'] if i in L else 'chaya'] for i,q in l]; t+=d
json.dump(dict(dur=t,cuts=cuts,say=say),open('film01/info.json','w')); print('dur',t)
from PIL import Image,ImageDraw,ImageFont
serve(8477); f=ImageFont.truetype('fonts/bowlby-one-latin-400-normal.ttf',34)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','film01/pic.mp4'],stdin=subprocess.PIPE)
with sync_playwright() as p:
    pg=page(p,8477,1,'ep01s.html'); k0=0;acc=0
    for n,d,(sh,st),(a,b),l in B:
        im=cv2.imdecode(np.frombuffer(base64.b64decode(pg.evaluate(f'grab({T0[sh]+st})')),np.uint8),1); h,w=im.shape[:2]; acc+=d; k1=round(acc*30)
        for i in range(k0,k1):
            z=a+(b-a)*(i-k0)/max(1,k1-k0); M=np.float32([[720/w*z,0,360*(1-z)],[0,1280/h*z,560*(1-z)]]); fr=cv2.warpAffine(im,M,(720,1280),flags=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR)
            cv2.rectangle(fr,(20,24),(330,72),(60,20,10),-1); cv2.putText(fr,'STORYBOARD',(36,60),cv2.FONT_HERSHEY_DUPLEX,1.15,(255,255,255),2,cv2.LINE_AA); ff.stdin.write(fr.tobytes())
        k0=k1
ff.stdin.close();ff.wait()

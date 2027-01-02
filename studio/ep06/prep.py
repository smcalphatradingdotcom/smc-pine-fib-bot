"""Every character is recorded in ONE take (one request with all lines), so the voice never changes from line to line.
The lines are cut out here; pauses inside a line longer than .34 s are shortened."""
import json,subprocess,pathlib,numpy as np,soundfile as sf
D=pathlib.Path('/tmp/v6');D.mkdir(exist_ok=True);t={}
TAKE={'a':'s7b/all_a2','p':'s7a/all_p','e':'s7a/all_e','c':'s7a/all_c'}
CUT={'a1':(.9,1.68),'a2':(2.86,7.55),'a3':(8.39,9.3),'a4':(10.14,13.5),'a6':(14.62,17.32),'a7':(18.25,23.3),'a9':(23.92,24.85),
 'p1':(0,1.9),'p3':(2.68,4.45),'p5':(5.38,5.9),'p6':(6.65,8.66),'p7':(9.44,11.1),'p8':(11.9,13.1),'p9':(13.78,14.72),
 'e1':(0,3.45),'e4':(4.21,11.0),'e5':(11.68,14.86),'c1':(0,2.14),'c2':(2.88,4.81)}
import sys
L={k:v['lines'][0][1] for n in('s6a','s6b') for k,v in json.load(open(f'../ai/lines/{n}.json')).items()}
for k,(a,b) in CUT.items():
    x,r=sf.read(f'../ai/out/{TAKE[k[0]]}.wav');x=x if x.ndim==1 else x.mean(1);full=np.abs(x).max();x=x[int(a*r):int(b*r)];h=r//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));E_=full*.3
    q=e<E_*.03;o=[];i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]:j+=1
        s=x[i*h:j*h]
        if q[i] and 0<i and j<len(q) and j-i>34:s=np.concatenate([s[:17*h],s[-17*h:]])
        o.append(s);i=j
    y=np.concatenate(o);f=int(.006*r);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);sf.write(D/f'{k}.wav',y,r);t[k]=[0,L[k]]
subprocess.run(['cp','ep05C/v/a5.wav',D/'a8.wav']);t['a8']=[0,L['a8']]   # the same 'వజ్రం!' shout as in Episode 5
N=json.load(open('../part06e/takes.json'))
for k in N:t[k]=N[k];subprocess.run(['cp',f'../part06e/{k}.wav',D/f'{k}.wav'])
json.dump(t,open(D/'takes.json','w'),ensure_ascii=False)

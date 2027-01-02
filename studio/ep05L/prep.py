import json,subprocess,os,pathlib
T=json.load(open('ep05L/takes_src.json'));N=json.load(open('../part05n/takes.json'));D=pathlib.Path('/tmp/v5L');D.mkdir(exist_ok=True);t={}
T.update({'a3b':[0,'నా చెయ్యి పట్టుకో!']});J=json.load(open('../ai/lines/ep5s3.json'));T.update({k:[0,v['lines'][0][1]] for k,v in J.items()})
for k in T:
    for d in('ep5s3','ep5s2','ep5s'):
        f=f'../ai/out/{d}/{k}.wav'
        if os.path.exists(f):t[k]=T[k];subprocess.run(['cp',f,D/f'{k}.wav']);break
    else:print('no',k)
import soundfile as sf,numpy as np
for k,src,b,e in(('a9','a7',1.30,2.0),('p8','p2',0,.46)):   # free voice quota was used up: same actor, same word from another take
    if k not in t:
        x,sr=sf.read(f'../ai/out/ep5s/{src}.wav');x=x[int(b*sr):int(e*sr)];x[-960:]*=np.linspace(1,0,960);sf.write(D/f'{k}.wav',x,sr);t[k]=[0,{'a9':'నాన్నా!','p8':'అయ్యో!'}[k]]
for k,v in N.items():
    if os.path.exists(f'../part05n/{k}.wav'):t[k]=v;subprocess.run(['cp',f'../part05n/{k}.wav',D/f'{k}.wav'])
json.dump(t,open(D/'takes.json','w'),ensure_ascii=False)

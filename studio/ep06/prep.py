import json,subprocess,os,pathlib
PICK={'c1':'c1x','c2':'c2x','p5':'p5z'}
CUTS={'a2':10.12,'a4':9.12,'e4':8.68,'e5':7.76,'p5':9.92}   # these takes read the stage direction aloud first
D=pathlib.Path('/tmp/v6');D.mkdir(exist_ok=True);t={}
for n in('s6a','s6b'):
    f=f'../ai/lines/{n}.json'
    if not os.path.exists(f):continue
    for k,v in json.load(open(f)).items():
        w=f'../ai/out/{n}/{k}.wav'
        if os.path.exists(w):t[k]=[0,v['lines'][0][1]];subprocess.run(['ffmpeg','-v','error','-y','-ss',str(CUTS.get(k,0)),'-i',w,D/f'{k}.wav'])
        elif k not in t:print('missing',n,k)
for k,f in PICK.items():
    w=f'../ai/out/s6c/{f}.wav'
    if os.path.exists(w):t[k]=[0,json.load(open('../ai/lines/s6c.json'))[f]['lines'][0][1]];subprocess.run(['cp',w,D/f'{k}.wav'])
N=json.load(open('../part06e/takes.json'))
for k in N:
    if os.path.exists(f'../part06e/{k}.wav'):t[k]=N[k];subprocess.run(['cp',f'../part06e/{k}.wav',D/f'{k}.wav'])
subprocess.run(['cp','ep05C/v/a5.wav',D/'a8.wav'])   # the same 'వజ్రం!' shout as in Episode 5
json.dump(t,open(D/'takes.json','w'),ensure_ascii=False)

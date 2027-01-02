import json,subprocess,os,pathlib
D=pathlib.Path('/tmp/v6');D.mkdir(exist_ok=True);t={}
for n in('s6a','s6b','s6c'):
    f=f'../ai/lines/{n}.json'
    if not os.path.exists(f):continue
    for k,v in json.load(open(f)).items():
        w=f'../ai/out/{n}/{k}.wav'
        if os.path.exists(w):t[k]=[0,v['lines'][0][1]];subprocess.run(['cp',w,D/f'{k}.wav'])
        elif k not in t:print('missing',n,k)
N=json.load(open('../part06e/takes.json'))
for k in N:
    if os.path.exists(f'../part06e/{k}.wav'):t[k]=N[k];subprocess.run(['cp',f'../part06e/{k}.wav',D/f'{k}.wav'])
json.dump(t,open(D/'takes.json','w'),ensure_ascii=False)

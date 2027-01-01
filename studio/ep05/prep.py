import json,subprocess,os,pathlib
T=json.load(open('../part05/takes.json'));j=json.load(open('../ai/lines/ep5s.json'));D=pathlib.Path('/tmp/v5');t={}
for k in T:
    f=f'../ai/out/ep5s/{k}.wav'
    if os.path.exists(f):t[k]=T[k];subprocess.run(['cp',f,D/f'{k}.wav'])
for k,tx in(('a3b','నా చెయ్యి పట్టుకో!'),('a6',T['a6'][1]),('a8',T['a8'][1])):
    f=f'../ai/out/ep5s2/{k}.wav'
    if os.path.exists(f):t[k]=[0,tx];subprocess.run(['cp',f,D/f'{k}.wav'])
json.dump(t,open(D/'takes.json','w'),ensure_ascii=False)

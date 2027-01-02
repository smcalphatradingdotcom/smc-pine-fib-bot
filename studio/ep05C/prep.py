import json,subprocess,os,pathlib
T=json.load(open('ep05C/takes_src.json'));D=pathlib.Path('/tmp/v5C');D.mkdir(exist_ok=True);t={}
T['a3b']=[0,'నా చెయ్యి పట్టుకో!'];A=json.load(open('../ai/lines/c5a.json'));PICK=dict(a10='c5a',a11='c5b',a12='c5a',a13='c5a',a9='c5b',e3='c5a',p8='c5b',p9='c5b',p10='c5b',p11='c5b')
for k in T:
    for d in('ep5s2','ep5s'):
        f=f'../ai/out/{d}/{k}.wav'
        if os.path.exists(f):t[k]=T[k];subprocess.run(['cp',f,D/f'{k}.wav']);break
for k,d in PICK.items():t[k]=[0,A[k]['lines'][0][1]];subprocess.run(['cp',f'../ai/out/{d}/{k}.wav',D/f'{k}.wav'])
N=json.load(open('../part05e/takes.json'))
for k in('n1','n2','n3','n4'):t[k]=N[k];subprocess.run(['cp',f'../part05e/{k}.wav',D/f'{k}.wav'])
json.dump(t,open(D/'takes.json','w'),ensure_ascii=False)

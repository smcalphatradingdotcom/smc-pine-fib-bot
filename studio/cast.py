"""Pick the take with the most feeling per line: pitch movement + the energy the scene asks for, only if the words survived."""
import json,glob,os,sys,difflib,re,numpy as np,parselmouth as pm
UP=set('film01:a2 c3 a5 c4 c5 a6 c7 e2 film02:a1 c1 a4 a5 a7 c2'.split()) # not used directly
HOT={'film01':'a2 c3 a4 a5 c4 c5 a6 c7 e2 e1 c2'.split(),'film02':'a1 e1 c1 e3 a4 a5 a7 c2'.split()}
def f(p):
    s=pm.Sound(p); q=s.to_pitch_ac(time_step=.01,pitch_floor=90,pitch_ceiling=650).selected_array['frequency']; v=q[q>0]
    if len(v)<8: return None
    st=12*np.log2(v/100); i=s.to_intensity().values[0]; i=i[i>i.max()-35]
    return dict(med=float(np.median(st)),sd=float(st.std()),rng=float(np.percentile(st,95)-np.percentile(st,5)),dyn=float(i.std()),d=s.duration)
cl=lambda t:re.sub(r'[^\u0c00-\u0c7f]','',t or '')
out={}
for film,dirs in (('film01',['act01','emo01']),('film02',['act02'])):
    base=json.load(open(film+'/takes.json'))
    for k in base:
        b=f(f'{film}/{k}.wav'); C=[]
        for d in dirs:
            if not os.path.exists(d): continue
            T=json.load(open(d+'/takes.json'));S=json.load(open(d+'/stt.json'))
            for n,t in T.items():
                if n.split('_')[0]!=k or not os.path.exists(f'{d}/{n}.wav'): continue
                x=f(f'{d}/{n}.wav'); 
                if not x: continue
                x['ok']=difflib.SequenceMatcher(None,cl(t[1]),cl(S.get(n))).ratio(); x['id']=f'{d}/{n}'; x['t']=t[1]; hot=k in HOT[film]
                x['score']=x['sd']*1.0+x['rng']*.35+x['dyn']*.15+(.45*max(-3,min(8,x['med']-(b['med'] if b else x['med']))) if hot else 0)-(4 if x['ok']<.72 else 0)-(1.5 if t[3]>.15 else 0)
                C.append(x)
        C.sort(key=lambda x:-x['score']); w=C[0]; out[f'{film}/{k}']=dict(id=w['id'],text=w['t'])
        print(film,k,'| before range %.1f med %.1f'%(b['rng'],b['med']) if b else k,'| now range %.1f med %.1f ok %.2f'%(w['rng'],w['med'],w['ok']),w['id'],w['t'])
json.dump(out,open('studio/cast.json','w'),ensure_ascii=False,indent=1)

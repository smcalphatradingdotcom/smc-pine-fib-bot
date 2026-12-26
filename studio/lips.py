"""lips.py <episode folder>: finishes each voice take (trim, tone, level) and works out mouth shapes from the words and the sound."""
import sys,json,subprocess,pathlib,re,numpy as np,soundfile as sf
from scipy.ndimage import gaussian_filter1d
SR=48000
WHO={'n':'narr','a':'arjun','c':'chinni','e':'airu','y':'chaya'}
CMP='acompressor=threshold=-20dB:ratio=3:attack=5:release=80'
FX={'narr':'highpass=f=70,equalizer=f=140:t=q:w=1:g=4,equalizer=f=3200:t=q:w=1:g=3,'+CMP,
 'arjun':'highpass=f=90,equalizer=f=3200:t=q:w=1:g=3,'+CMP,
 'chinni':'asetrate=48000*1.07,aresample=48000,atempo=.97,highpass=f=150,equalizer=f=3400:t=q:w=1:g=2,'+CMP,
 'airu':'asetrate=48000*1.12,aresample=48000,atempo=1.0,highpass=f=160,equalizer=f=3000:t=q:w=1:g=3,'+CMP,
 'chaya':'asetrate=48000*0.84,aresample=48000,atempo=1.22,equalizer=f=110:t=q:w=1:g=7,equalizer=f=2600:t=q:w=1:g=3,'+CMP}
SG={'ా':'A','ి':'i','ీ':'I','ు':'u','ూ':'U','ె':'e','ే':'E','ొ':'o','ో':'O','ై':'Y','ౌ':'W','ృ':'u'};IV={'అ':'a','ఆ':'A','ఇ':'i','ఈ':'I','ఉ':'u','ఊ':'U','ఎ':'e','ఏ':'E','ఒ':'o','ఓ':'O','ఐ':'Y','ఔ':'W'}
SH={'a':(.62,.55),'A':(1,.6),'i':(.32,.95),'I':(.36,1),'u':(.34,.08),'U':(.40,0),'e':(.52,.85),'E':(.56,.9),'o':(.58,.2),'O':(.68,.12),'Y':(.75,.7),'W':(.7,.3)}
LAB=set('పఫబభమ')
def units(tx):
    tx=tx.replace('హ్మ్','హుం')
    U=[];i=0
    while i<len(tx):
        c=tx[i]
        if c in IV: U.append([IV[c],False,0,False]);i+=1
        elif 'క'<=c<='హ':
            lab=c in LAB;n=1;i+=1
            while i+1<len(tx) and tx[i]=='్' and 'క'<=tx[i+1]<='హ': lab|=tx[i+1] in LAB;i+=2;n+=1
            if i<len(tx) and tx[i]=='్':  # bare consonant ends the syllable before it
                i+=1; U and U[-1].__setitem__(2,U[-1][2]+.5); continue
            v='a'
            if i<len(tx) and tx[i] in SG: v=SG[tx[i]];i+=1
            U.append([v,lab,(n-1)*.4,False])
        elif c=='ం':
            if U: U[-1][2]+=.45;U[-1][3]=True
            i+=1
        elif c in '.!?,;': 
            if U and U[-1]!='P':U.append('P')
            i+=1
        else:i+=1
    while U and U[-1]=='P':U.pop()
    return U
def align(U,e):
    F=len(e);w=np.array([.5 if u=='P' else (1.5 if u[0] in 'AIUEOYW' else 1)+u[2] for u in U]);v=(e>.28).sum();S=w[[u!='P' for u in U]].sum();x=v/S
    M=len(U);cum=np.concatenate([[0],np.cumsum(e)]);INF=1e9;C=np.full((M+1,F+1),INF);B=np.zeros((M+1,F+1),int);C[0,0]=0
    for m,u in enumerate(U):
        P=u=='P'; ex=w[m]*x
        lens=np.arange(0 if P else 4,min(F,int(110 if P else ex*3+12)))
        for L in lens:
            a=C[m,:F+1-L]; s=cum[L:]-cum[:F+1-L]
            c=a+(s*.9+(0 if L else 1.2) if P else (L-s)*.45+3.2*((L-ex)/ex)**2)
            if not P and u[1]: c=c+2.0*np.append(e,0)[:F+1-L]
            t=C[m+1,L:]; k=c<t; t[k]=c[k]; B[m+1,L:][k]=L
    f=F;o=[]
    for m in range(M,0,-1): L=B[m,f];o.append((f-L,f));f-=L
    return o[::-1]
def lip(x,tx):
    h=SR//100;n=len(x)//h;r=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)+1e-9);e=np.clip((20*np.log10(r/np.percentile(r,95))+32)/32,0,1);e=gaussian_filter1d(e,1.2)
    U=units(tx);seg=align(U,e);O=np.zeros(n);W=np.full(n,.5)
    for u,(a,b) in zip(U,seg):
        if u=='P': continue
        o,w=SH[u[0]];L=b-a;q=a+max(2,int(L*.32));O[a:q]=0 if u[1] else o*.45;O[q:b]=o;W[a:b]=w
        if u[3]: O[b-max(2,int(L*.25)):b]*=.15
        if u[1]: O[max(0,a-1):a+3]=-.35
    O=gaussian_filter1d(O,2.0)*np.clip(e*1.35,0,1);W=gaussian_filter1d(W,3)
    i=np.clip((np.arange(int(n*.3)+1)/30*100+3).astype(int),0,n-1)
    st=[seg[0][0]/100]+[seg[j][1]/100 for j,u in enumerate(U) if u=='P']
    ch=[c.strip() for c in re.findall(r'[^.!?,;]+[.!?,;]*',tx) if re.search('[క-హఅ-ఔ]',c)]
    ch=[[round(a,2),b] for a,b in zip(st,ch)]; j=0
    while j+1<len(ch):
        if ch[j+1][0]-ch[j][0]<.62 or len(ch[j][1]+ch[j+1][1])<15: ch[j][1]+=' '+ch[j+1][1]; ch.pop(j+1)
        else: j+=1
    return [[round(float(max(0,O[k])),3),round(float(W[k]),3)] for k in i],U,seg,ch
if __name__=='__main__':
    D=pathlib.Path(sys.argv[1]);S=pathlib.Path(sys.argv[2]);(D/'v').mkdir(parents=True,exist_ok=True);T=json.load(open(S/'takes.json'));out={}
    pace=json.load(open(D/'pace.json')) if (D/'pace.json').exists() else {}
    for k,t in T.items():
        if not (S/f'{k}.wav').exists(): print('missing',k);continue
        who=WHO[k[0]];subprocess.run(['ffmpeg','-v','error','-y','-i',S/f'{k}.wav','-af',FX[who]+f',atempo={pace.get(k,1)},aresample=48000','-ac','1','/tmp/t.wav'],check=True);x,_=sf.read('/tmp/t.wav')
        E=np.convolve(np.abs(x),np.ones(1200)/1200,'same');i=np.where(E>.025*E.max())[0];x=x[max(0,i[0]-1200):i[-1]+2400];a=np.abs(x);r=np.sqrt((x[a>.05*a.max()]**2).mean());x=np.tanh(x/r*.24)/1.2;x[-1200:]*=np.linspace(1,0,1200)
        sf.write(D/'v'/f'{k}.wav',x,SR);l,U,seg,ch=lip(x,t[1]);out[k]=dict(ch=ch,who=who,d=round(len(x)/SR,3),text=t[1],lip=l);print(k,who,out[k]['d'],ch if len(sys.argv)>3 else '',' '.join('|' if u=='P' else u[0]+('m' if u[1] else '')+f'{s[0]/100:.2f}' for u,s in zip(U,seg)))
    json.dump(out,open(D/'lines.json','w'),ensure_ascii=False)

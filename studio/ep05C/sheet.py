import json,re,sys,subprocess
C=json.loads(re.search(r'/\*CUT\*/(.*?);\n',open('ep05C.scene.js').read(),re.S).group(1));t=0;T=[];a,b=int(sys.argv[2]),int(sys.argv[3]);n=int(sys.argv[4])
for i,c in enumerate(C):
    if a<=i<b:T+=[str(round(t+c[1]*(k+.5)/n,3)) for k in range(n)]
    t+=c[1]
print(subprocess.run(['python3','film.py','ep05C.html','.24',sys.argv[1],sys.argv[5] if len(sys.argv)>5 else '8']+T,capture_output=True,text=True).stdout[-800:])

"""long version -> cinema version without narrator: same scenes, soft fades between chapters"""
s=open('ep05L.scene.js').read()
def R(a,b):
    global s
    assert a in s,a[:80];s=s.replace(a,b,1)
R("const EP='ep05L'","const EP='ep05C'")
R("const TX={","const dip=(q,d=.6)=>{if(q<d){X.fillStyle=`rgba(0,0,0,${1-cl(q/d)})`;X.fillRect(0,0,W,H)}};\nconst TX={roomw:t=>dip(t),lit:(t,D)=>dip(D-t,.5),rise:(t,D)=>dip(D-t,.45),door:t=>dip(t,.7),alone:t=>dip(t,.35),")
R("S.black=()=>",open('ep05C.add.js').read()+"S.black=()=>")
i=s.index(" end:t=>{endEyes(t)");j=s.index("};\nfunction endEyes",i)
s=s[:i]+" end:(t,D)=>{const l=SAY.find(z=>z.id==='n4');endCard(t,{q:['ఆ కళ్ళు','ఎవరివి?'],at:.35,next:'EPISODE 6 · త్వరలో',name:['రెండో ముక్క'],tap:NOW-t>0&&l?l.t-(NOW-t)+.55:4})}"+s[j:]
R("i>0&&t>3.5","i>0&&t>.3");R("(t-3.5-i","(t-.3-i")
open('ep05C.scene.js','w').write(s)

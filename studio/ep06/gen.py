"""Episode 6 = the tools and sets of Episode 5 (ep05C.scene.js) + ep06.add1/2.js"""
import re
s=open('ep05C.scene.js').read()
def R(a,b):
    global s
    assert a in s,a[:80];s=s.replace(a,b,1)
R("const EP='ep05C',MODELS='arjun airu3 vajran3 pixira vajra'","const EP='ep06',MODELS='arjun airu3 vajran3 pixira vajra chinni'")
i=s.index("S.black=()=>");s=s[:i]+open('ep06.add1.js').read()+open('ep06.add2.js').read()+s[i:]
i=s.index("const dip=");j=s.index("function endEyes")
s=s[:i]+"""const dip=(q,d=.6)=>{if(q<d){X.fillStyle=`rgba(0,0,0,${1-cl(q/d)})`;X.fillRect(0,0,W,H)}};
const TX={title:(t,D)=>titleCard(t,D,6,['','రెండో ముక్క'],'#ffc861'),
 lower:t=>dip(t,.5),hall:t=>dip(t,.5),opens:(t,D)=>{const k=cl((t-D+.5)/.45);if(k>0){X.fillStyle=`rgba(255,226,160,${k})`;X.fillRect(0,0,W,H)}},embers:(t,D)=>dip(D-t,.35),itch1:t=>dip(t,.35),itch4:(t,D)=>dip(D-t,.3),lift:t=>dip(t,.45),
 listen:(t,D)=>{const z=SAY.find(z=>z.id==='c1');if(z&&NOW-z.t<.1&&NOW-z.t>-1.2)T('PLAYER 3',330,80,'Pix','#ff8ac4',{a:sin(t*12)>-.3?1:.25,w:400,st:'#3a0a30',lw:20})},
 beep:(t,D)=>{const q=t-.5;q>0&&T('PLAYER 3 ?',330,76,'Pix','#ff8ac4',{a:cl(q/.1)*(sin(t*12.5)>-.4?1:.25),w:400,st:'#3a0a30',lw:18})},
 black:()=>{X.fillStyle='#000';X.fillRect(0,0,W,H)},tz1:t=>dip(t,.5),
 end:(t,D)=>{const l=SAY.find(z=>z.id==='n4');endCard(t,{q:['చిన్ని పక్కన','ఎవరు?'],at:.35,next:'EPISODE 7 · త్వరలో',name:['చిన్ని సందేశం'],tap:l?l.t-(NOW-t)+.55:4})}};
"""+s[j:]
open('ep06.scene.js','w').write(s)

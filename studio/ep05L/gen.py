"""short version (ep05.scene.js) + the added scenes -> long version"""
s=open('ep05.scene.js').read();rd=lambda i:open(f'ep05L.add{i}.js').read()
def R(a,b):
    global s
    assert a in s,a[:80];s=s.replace(a,b,1)
R("const EP='ep05'","const EP='ep05L'");R("let PZ=null;",rd(1)+rd(2)+"let PZ=null;")
i=s.index("S.player=C_(");j=s.index("// ---- the silent square");s=s[:i]+s[j:]
i=s.index("S.tell=P_(");j=s.index("S.hand=P_(");s=s[:i]+rd(3)+s[j:]
R("endCard(t,{q:t<1.4?","endCard(t,{q:t<2.0?");R("at:2.7,next","at:3.6,next");R("if(t>2.72)return","if(t>3.62)return");R("cl((2.7-t)/.15)","cl((3.6-t)/.15)");R("i>0&&t>2.6","i>0&&t>3.5");R("(t-2.6-i","(t-3.5-i")
R("const C=city();return{s:C.s,up(t,D){C.reset(t,v);f(C,t,D,t/D)}}","const C=city();return{s:C.s,up(t,D){C.reset(t,v);TR&&TR.off();C.A.g.add(C.arj,C.air,C.px);f(C,t,D,t/D)}}")
R(" board:t=>"," open:(t,D)=>{const q=t-.9;q>0&&q<2.6&&T('హైదరాబాద్ · 2090',1690,84,TE,'#25e6d8',{a:cl(q/.3)*cl((2.6-q)/.3),lw:18})},\n board:t=>")
open('ep05L.scene.js','w').write(s)

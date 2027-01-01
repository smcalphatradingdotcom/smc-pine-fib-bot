"""mk.py: cut list from the real voice lengths -> ep05.scene.js (CUT)."""
import json,re,os
L=json.load(open('ep05/lines.json'));d=lambda k:L[k]['d'] if k in L else 2.2
def s(n,pre,ids,post,gap=.15):
    t=pre;o=[]
    for i in ids:o.append([i,round(t,2)]);t+=d(i)+gap
    return [n,round(t-(gap if ids else 0)+post,2),o]
a3='a3b'
C=[s('chase',.55,['a1'],.3),['title',1.9,[]],s('board',.15,['p1'],.75),s('toll',.75,['r1'],.55),s('what',.1,['a2'],.3),['swoop',2.0,[]],s('dive',.1,['e1'],.1),s('dark',1.0,['p2'],-.25),['fall',1.0,[]],s('reach',.25,[a3],.15),['grab',1.3,[]],s('why',.3,['p3'],.25),s('sis',.45,['a4'],.45),s('drop',.5,['e2'],.05),s('give',.15,['p4'],.75),s('vajram',.5,['a5'],.1),['born',2.9,[]],['lit',1.6,[]],s('player',.25,['p5'],.45),s('came',.2,['a6'],.9),['door',1.7,[]],s('tell',.15,['p6'],.35),s('hand',1.5,['a7'],.85),s('nodoor',.4,['p7'],.15),['giant',3.6,[]],['eyes',1.3,[]],s('last',.3,['a8'],.35),['black',.7,[]],['end',6.4,[]]]
p='ep05.scene.js';t=open(p).read();t=re.sub(r'/\*CUT\*/.*?;\n',lambda m:'/*CUT*/'+json.dumps(C)+';\n',t,1,re.S);open(p,'w').write(t);print(round(sum(c[1] for c in C),1),'s')

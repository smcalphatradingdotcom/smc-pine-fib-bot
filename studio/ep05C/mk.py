"""cut list of the long (cinema) version from the real voice lengths"""
import json,re
L=json.load(open('ep05C/lines.json'));d=lambda k:L[k]['d'] if k in L else 2.2
def s(n,pre,ids,post,gap=.25):
    t=pre;o=[]
    for i in ids:o.append([i,round(t,2)]);t+=d(i)+gap
    return [n,round(t-(gap if ids else 0)+post,2),o]
C=[['open',4.6,[]],s('dad',1.5,['a9'],1.6),s('snatch',.7,['p8'],.35),['leave',2.3,[]],s('alone',2.0,['a11'],.7),['title',2.0,[]],['arrive',2.1,[]],s('toll',.9,['r1'],.75),s('what',.15,['a2'],.55),
s('chase',.75,['a1'],.35),s('board',.2,['p1'],.85),['swoop',3.3,[]],s('joy',.1,['a10','a12'],1.0,1.0),s('dive',.15,['e1'],.3),
s('dark',1.1,['p2'],-.25),['fall',1.2,[]],s('reach',.3,['a3b'],.25),['grab',1.7,[]],s('why',.6,['p3'],.5),s('sis',.6,['a4'],1.1),s('drop',.5,['e2'],.15),s('give',.25,['p4'],.95),s('vajram',.6,['a5'],.1),s('born',1.35,['p11'],.6),['lit',2.6,[]],
s('roomw',1.5,['p9'],.9),s('player',.4,['p5'],1.0),s('came',.75,['a6'],1.6),s('tell',.5,['p6'],1.4),s('bell',.7,['e3'],.3),['rise',1.9,[]],
s('door',.9,['p10'],.4),s('print',.7,['a13'],.5),s('hand',1.7,['a7'],1.4),s('nodoor',.5,['p7'],.3),['giant',4.2,[]],['eyes',1.8,[]],['bowl',2.0,[]],s('last',.5,['a8'],.7),['black',1.0,[]],s('tz1',.35,['n1'],.2),s('tz2',.3,['n2'],.55),s('end',.35,['n3','n4'],1.0,.3)]
for c in C:
    if c[0]=='giant':
        for l in c[2]:l.append({'y':1690})
    if c[0]=='end':
        for l in c[2]:l.append({'hide':1})
p='ep05C.scene.js';t=open(p).read();t=re.sub(r'/\*CUT\*/.*?;\n',lambda m:'/*CUT*/'+json.dumps(C)+';\n',t,count=1,flags=re.S);open(p,'w').write(t);print(round(sum(c[1] for c in C),1),'s')

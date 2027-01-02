"""cut list of the long (cinema) version from the real voice lengths"""
import json,re
L=json.load(open('ep05L/lines.json'));d=lambda k:L[k]['d'] if k in L else 2.2
def s(n,pre,ids,post,gap=.25):
    t=pre;o=[]
    for i in ids:o.append([i,round(t,2)]);t+=d(i)+gap
    return [n,round(t-(gap if ids else 0)+post,2),o]
C=[s('open',.5,['m1'],.5),s('dad',1.5,['a9'],1.5),s('snatch',.75,['p8'],.5),['leave',2.3,[]],s('alone',.5,['m2'],.5),['title',2.0,[]],['arrive',2.1,[]],s('toll',.9,['r1'],.75),s('what',.15,['a2'],.55),
s('chase',.75,['a1'],.35),s('board',.2,['p1'],.85),s('swoop',.3,['m3'],.4),s('joy',*( (.15,['a10','m4'],.8,.35) if 'a10' in L else (1.5,['m4'],1.1))),s('dive',.15,['e1'],.3),
s('dark',.55,['n3','p2'],-.25,.15),['fall',1.2,[]],s('reach',.3,['a3b'],.25),['grab',1.6,[]],s('why',.6,['p3'],.5),s('sis',.6,['a4'],1.0),s('drop',.5,['e2'],.15),s('give',.25,['p4'],.95),s('vajram',.6,['a5'],.1),s('born',1.15,['n4'],.6),['lit',2.3,[]],
s('roomw',.5,['m5'],.6),s('player',.4,['p5'],.9),s('came',.75,['a6'],1.5),s('tell',.5,['p6'],1.2),s('bell',.7,['e3'],.3),['rise',1.7,[]],
s('door',.5,['n5'],.3),['print',2.2,[]],s('hand',1.7,['a7'],1.3),s('nodoor',.5,['p7'],.3),s('giant',1.5,['n6'],.6),['eyes',1.7,[]],['bowl',1.9,[]],s('last',.5,['a8'],.6),['black',.9,[]],s('end',.3,['n7'],.5)]
for c in C:
    if c[0]=='giant':
        for l in c[2]:l.append({'y':1690})
    if c[0]=='end':
        for l in c[2]:l.append({'hide':1})
p='ep05L.scene.js';t=open(p).read();t=re.sub(r'/\*CUT\*/.*?;\n',lambda m:'/*CUT*/'+json.dumps(C)+';\n',t,count=1,flags=re.S);open(p,'w').write(t);print(round(sum(c[1] for c in C),1),'s')

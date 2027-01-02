"""cut list of Episode 6 from the real voice lengths"""
import json,re
L=json.load(open('ep06/lines.json'));d=lambda k:L[k]['d'] if k in L else 2.2
def s(n,pre,ids,post,gap=.25):
    t=pre;o=[]
    for i in ids:o.append([i,round(t,2)]);t+=d(i)+gap
    return [n,round(t-(gap if ids else 0)+post,2),o]
C=[['lower',4.4,[]],s('palm',.5,['a1','p1','e1'],.5,.4),['title',2.0,[]],['rise',3.6,[]],s('face',1.9,['a2'],.9),['sad',3.6,[]],['opens',3.0,[]],
s('hall',1.3,['a3'],.7),['hallw',3.4,[]],s('light',.9,['p3'],1.2),['towel',3.0,[]],['draw',3.0,[]],s('yest',.9,['a4'],1.1),s('kala',.4,['e4'],.7),['embers',3.0,[]],
['itch1',2.9,[]],['itch2',2.0,[]],s('itch3',1.9,['e5'],.25),s('itch4',.75,['p5'],.7),
['lift',3.4,[]],['umb',3.5,[]],s('back',.6,['a6'],.6),s('price',.5,['p6'],1.0),['quiet',2.6,[]],s('flame',2.7,['a7'],.7),['kiss',2.7,[]],s('heart',1.1,['p7'],.8),
s('vaj',1.5,['a8'],.1),['burst',3.1,[]],['wakeup',4.6,[]],['umb2',2.9,[]],s('spark',.5,['p8'],1.0),s('beep',1.7,['p9'],.5),['holob',2.2,[]],s('listen',.9,['c1','a9','c2'],1.9,1.1),['black',1.0,[]],
s('tz1',.4,['n1'],.25),s('tz2',.35,['n2'],.5),s('end',.35,['n3','n4'],1.0,.3)]
for c in C:
    if c[0]=='end':
        for l in c[2]:l.append({'hide':1})
p='ep06.scene.js';t=open(p).read();t=re.sub(r'/\*CUT\*/.*?;\n',lambda m:'/*CUT*/'+json.dumps(C)+';\n',t,count=1,flags=re.S);open(p,'w').write(t);print(round(sum(c[1] for c in C),1),'s')

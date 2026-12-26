"""Episode models: talking faces (mouth is drawn in the film), bending arms, eyelids and brows as own parts."""
from chars2 import *
import lib,chars2
def eyeset(b,iris,sk,z=HZ,sz=1,brow='#1D1410',lash=0,bw=1):
    for q in(-1,1):
        n='L' if q<0 else 'R'; x=q*.30; y=hit(b,x,z); T=M.Translation((x,y+.10,z))@M.Rotation(x*.75,4,'Z')
        PART('head'); ball((0,0,0),(.205*sz,.15,.235*sz),mat('#FBFBFF',.15,coat=1),T=T)
        PART('iris'+n)
        ball((-q*.02,-.075,-.005),(.125*sz,.085,.145*sz),mat(iris,.2,coat=1),T=T); ball((-q*.02,-.112,-.005),(.075*sz,.056,.088*sz),mat('#0B0B14',.1,coat=1),T=T)
        ball((-q*.02+.05,-.155,.06),(.036,.018,.040),mat('#FFFFFF',.1,em=2),T=T); ball((-q*.02-.045,-.15,-.06),(.018,.014,.020),mat('#FFFFFF',.1,em=1.5),T=T)
        # eyelid: half shell, opens by turning about the eye centre
        PART('lid'+n)
        sheet(lambda u,v:((.226*sz)*math.sin(pi*(v-.5))*math.cos((u-.5)*0),-.178*math.cos(pi*(v-.5))*math.sin(pi*u),.258*sz*math.cos(pi*(v-.5))*math.cos(pi*u)),sk,nu=20,nv=20,th=.012,T=T)
        PART('head')
        tube([(-q*.125*sz,-.12,.192*sz),(-q*.06*sz,-.148,.222*sz),(q*.03*sz,-.155,.232*sz),(q*.13*sz,-.125,.187*sz),(q*.20*sz,-.07,.085*sz)],[.004,.013,.020,.021,.008],mat('#15101A',.5),n=10,T=T)
        if lash:
            for k in(0,1): tube([(q*.17*sz,-.09,.13+.05*k),(q*.29*sz,-.10,.20+.07*k)],[.02,.004],mat('#15101A',.5),n=8,T=T)
        PART('brow'+n); line([(q*.14,z+.37),(q*.30,z+.425),(q*.48,z+.37)],b,[.036*bw,.048*bw,.018],mat(brow,.7),off=.03)
    PART('head')
def hand(p,ax,face,m,s=1,q=1):
    """open hand: local z = fingers"""
    T=frame(p,ax,face)@M.Diagonal((s,s,s,1)); ball((0,0,.02),(.15,.085,.17),m,T=T)
    for i in range(4):
        x=-.105+.07*i; L=.21-.03*abs(i-1.6); tube([(x,0,.12),(x*1.15,-.02,.2+L*.5),(x*1.25,-.05,.17+L)],[.045,.045,.036],m,n=12,seg=4,T=T)
    tube([(-q*.10,-.01,-.02),(-q*.20,-.05,.08),(-q*.22,-.09,.17)],[.052,.05,.038],m,n=12,seg=4,T=T)
def arm(q,sk,sl,cuff=None,r=1,open_=True,slen=.62):
    n='L' if q<0 else 'R'; S=(q*.68,.02,3.70);E=(q*.98,.05,3.08);W=(q*1.06,-.10,2.48)
    PART('arm'+n); limb([S,E],[.19*r,.155*r],sk); ball(E,(.155*r,)*3,sk)
    e=tuple(S[i]+(E[i]-S[i])*slen for i in range(3)); limb([tuple(S[i]-(E[i]-S[i])*.05 for i in range(3)),e],[.27*r,.255*r],sl); ball(S,(.27*r,.27*r,.24*r),sl)
    if cuff: torus((0,0,0),.245*r,.035,cuff,ax='z',T=frame(e,tuple(E[i]-S[i] for i in range(3))))
    PART('fore'+n); limb([E,W],[.155*r,.115*r],sk); d=tuple(W[i]-E[i] for i in range(3))
    hand((W[0]+d[0]*.10,W[1]+d[1]*.10,W[2]-.07),d,(-q*.25,-1,0),sk,1.12*r,q)
    if n=='R': pass
def hairset(H,hr,L):
    shell(H,.06,[((0,-.66,HZ+.53),(0,-.9,-.8)),((0,0,HZ-.5),(0,0,-1))],hr,th=.05)
    for (x,y,dz,dx,dy,dd,l,r) in L: hairlock((x,y,HZ+dz),(dx,dy,dd),l,r,hr,bend=(0,-.05,.06))
BOYHAIR=[(-.62,-.35,.45,-.9,-.35,.55,.62,.26),(-.35,-.52,.62,-.45,-.5,1,.72,.27),(.36,-.52,.62,.5,-.5,1,.72,.27),(.62,-.35,.45,.95,-.35,.6,.62,.26),(-.6,.2,.55,-1,.2,.8,.65,.3),(.6,.2,.55,1,.2,.8,.65,.3),(-.25,.1,.82,-.3,.1,1,.75,.32),(.28,.1,.82,.4,.1,1,.75,.32),(0,.45,.7,0,.8,.8,.7,.34),(-.5,.5,.2,-.8,.8,.1,.55,.3),(.5,.5,.2,.8,.8,.1,.55,.3),(0,.62,.1,0,1,-.2,.6,.36),(-.3,.62,-.25,-.3,.8,-.7,.5,.3),(.3,.62,-.25,.3,.8,-.7,.5,.3),(-.3,.62,.35,-.3,1,.3,.6,.33),(.3,.62,.35,.3,1,.3,.6,.33),(0,-.2,.85,-.05,-.1,1,.6,.28),(-.45,-.1,.72,-.6,0,1,.68,.28),(.48,-.1,.72,.65,0,1,.68,.28),(-.74,.1,.12,-.8,.1,-.5,.35,.17),(.74,.1,.12,.8,.1,-.5,.35,.17)]
def arjun():
    sk=mat('#A5623A',.5,sss=.25); tee=mat('#E8622A',.8,fab=.5); tr_=mat('#F3E3C0',.8,fab=.4); hr=mat('#1C1622',.45,coat=.2); sn=mat('#3A2A20',.7); wh=mat('#FFF4DC',.8,fab=.3)
    for q in(-1,1): shoe(q*.40,sk,sn,h=1.0)
    for q in(-1,1): loft([(.98,.29,.30,q*.36,0,.02),(1.1,.31,.32,q*.36,0,.03),(1.7,.33,.35,q*.33,0,.03),(2.2,.33,.36,q*.25,0,.02),(2.55,.28,.33,q*.18,0,0),(2.66,.24,.31,q*.17,0,0)],mat('#2E5A8A',.8,fab=.5),rip=(q,8))
    o=loft([(2.38,.55,.42),(2.42,.58,.44),(2.8,.57,.42),(3.3,.62,.42),(3.68,.68,.40),(3.92,.56,.34),(4.06,.33,.26)],tee,ex=.92); b=bvh(o)
    for zz,w in((3.02,.055),(2.84,.055)): tube([(.605*math.cos(a)*(1.0),.435*math.sin(a),zz) for a in np.linspace(0,2*pi,28,endpoint=False)],w,wh,closed=True,up=(0,0,1),flat=(.35,1),n=12)
    torus((0,.02,4.03),.29,.05,wh,ax='z'); neck(sk)
    for q in(-1,1): arm(q,sk,tee,wh)
    PART('head'); H,b=head(sk); eyeset(b,'#5A3418',sk,sz=1.1)
    hairset(H,hr,BOYHAIR)
    PART('streak'); hairlock((0,-.45,HZ+.72),(.02,-.55,1),.98,.24,mat('#9BEBFF',.3,em=.8),bend=(.12,-.1,0))
    PART('tuft'); hairlock((0,-.45,HZ+.72),(.02,-.55,1),.80,.24,hr,bend=(.12,-.1,0))
def chinni():
    sk=mat('#B0693E',.5,sss=.25); fr=mat('#F9C22E',.8,fab=.5); pk=mat('#E8386E',.7,fab=.4); hr=mat('#1C1622',.45,coat=.2); g=GOLD()
    for q in(-1,1): shoe(q*.36,sk,pk,h=1.0,r=.21); torus((q*.36,.02,.66),.235,.035,g,ax='z')
    legs(sk,r=.20,z0=.98)
    loft([(2.5,.46,.36),(2.9,.50,.37),(3.4,.55,.38),(3.72,.60,.36),(3.92,.50,.31),(4.06,.31,.25)],fr,ex=.92)
    PART('skirt'); 
    def f(u,v):
        a=2*pi*v; r=.48+.62*u**.8; w=1+.07*u*math.cos(11*a); return (r*w*math.cos(a),r*w*.86*math.sin(a),2.72-1.35*u)
    sheet(f,fr,nu=18,nv=110,th=.03); tube([f(.93,i/110) for i in range(110)],.05,pk,closed=True,n=10,seg=1,up=(0,0,1))
    PART('body'); loft([(2.56,.50,.40),(2.62,.52,.42),(2.76,.52,.42),(2.82,.50,.40)],pk,seg=3); torus((0,.02,4.03),.28,.05,pk,ax='z'); neck(sk)
    for q in(-1,1): arm(q,sk,fr,pk,.86,slen=.45)
    PART('head'); H,b=head(sk); eyeset(b,'#4A2A12',sk,sz=1.22,lash=1,bw=.75)
    ball((0,hit(b,0,HZ+.36)-.01,HZ+.36),(.05,.02,.05),mat('#C0143C',.5))
    shell(H,.07,[((0,-.62,HZ+.56),(0,-.9,-.9)),((0,0,HZ-.5),(0,.35,-1))],hr,th=.06)
    for (x0,x1) in((.0,-.80),(.0,.80)): tube([(x0,-.52,HZ+.80),((x0+x1)/2,-.64,HZ+.68),(x1,-.48,HZ+.30),(x1*1.06,-.12,HZ-.05)],[.09,.17,.15,.03],hr,n=16,flat=(1,.6))
    for q in(-1,1):
        P=cat([(q*.80,.18,HZ+.22),(q*1.12,.16,HZ+.18),(q*1.30,.08,HZ-.25),(q*1.26,-.02,HZ-.72)],5)
        PART('braid'+('L' if q<0 else 'R'))
        for i,p in enumerate(P[2:]):
            for k in(-1,1): ball((p[0]+k*.06*math.cos(i*pi),p[1]-.02*k,p[2]),(.155,.155,.14),hr,rot=(0,k*.6,0),n=16,k=10)
        torus(tuple(P[2]),.15,.055,pk,ax='x')
        for k in(-1,1): ball((q*1.0,-.02,HZ+.34+k*.17),(.10,.07,.17),pk,rot=(0,k*.5,0))
        torus(tuple(P[-1]),.13,.05,pk,ax='z'); hairlock(tuple(P[-1]),(0,-.1,-1),.32,.12,hr)
        PART('head'); ball((q*.84,-.02,HZ-.28),(.05,.05,.07),g)
def nosmile(fn):
    s=chars2.smile; chars2.smile=lambda *a,**k:None
    try: fn()
    finally: chars2.smile=s
def vajran3(): nosmile(chars2.vajran)
def airu3():
    """trunk becomes its own part so it can swing while he talks"""
    t=chars2.tube
    import types
    def tb(P,R,m,**a):
        if a.get('n')==28 and a.get('seg')==2: PART('trunk'); o=t(P,R,m,**a); return o
        return t(P,R,m,**a)
    bl=chars2.ball
    def b2(c,s,m,**a):
        o=bl(c,s,m,**a)
        if lib.PARTN=='trunk': PART('head')
        return o
    chars2.tube=tb; chars2.ball=b2
    try: chars2.airu()
    finally: chars2.tube=t; chars2.ball=bl
def chaya3():
    """no stitched line: the glowing mouth is drawn in the film"""
    l=chars2.line
    def ln(P,b,r,m,**a):
        if r in(.016,.013): return None
        return l(P,b,r,m,**a)
    chars2.line=ln
    try: chars2.chayasura()
    finally: chars2.line=l

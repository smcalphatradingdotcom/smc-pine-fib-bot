src=open('exp.py').read(); exec(src[:src.index("for n in [")])
import chars3
for n,f in(('arjun',chars3.arjun),('chinni',chars3.chinni),('vajran3',chars3.vajran3),('airu3',chars3.airu3),('chaya3',chars3.chaya3)):
    if len(sys.argv)>1 and n not in sys.argv[1:]: continue
    reset(); lib.PARTN='body'; f(); export(n)

import sys,itertools
from collections import Counter
n,w=int(sys.argv[1]),int(sys.argv[2])
allgood=len(sys.argv)>3; V=list(itertools.combinations(range(n),w)); lex=V; colex=sorted(V,key=lambda s:s[::-1])
for f in sys.argv[3:]:
    t=''.join(open(f).read().split())
    if len(t)!=len(V): print(f,'length',len(t),'expected',len(V)); allgood=False; continue
    for nm,o in (('lex',lex),('colex',colex),('lex reversed',lex[::-1])):
        c={frozenset(s):x for s,x in zip(o,t)}; bad=0
        for s in V:
            S=set(s)
            for a in s:
                for b in range(n):
                    if b not in S and c[frozenset(S-{a}|{b})]==c[frozenset(s)]: bad+=1
        if bad==0: print(f,'order',nm,'PROPER, colours',len(set(t)),sorted(Counter(t).values(),reverse=True)); break
    else: print(f,'colours',len(set(t)),'not proper in the orders tried, last count',bad//2); allgood=False
sys.exit(0 if allgood else 1)

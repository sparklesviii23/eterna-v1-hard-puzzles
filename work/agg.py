import ast,collections,sys
for f in sys.argv[1:]:
    agg=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0]))
    for l in open(f):
        p=l.split(" ",2)
        if len(p)<3 or p[0] not in ("m","p","sa","ref"): continue
        k,i,rest=p
        if k=='ref': agg[int(i)]['ref']=rest.strip(); continue
        d=ast.literal_eval(rest.strip()); a=agg[int(i)][k]; a[0]+=d['mfe']; a[1]+=d['n']
    for i in sorted(agg): print(f,i, dict(agg[i]))

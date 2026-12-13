import json,subprocess,sys,os
sys.path.insert(0,'../tools')
from v1lib import rnainverse, solve_stats
from concurrent.futures import ThreadPoolExecutor
out=sys.argv[1]; files=sys.argv[2:]
done={json.loads(l)['target'] for l in open(out)} if os.path.exists(out) else set()
C=[json.loads(l) for f in files for l in open(f)]
C=[c for c in C if c['status']=='candidate' and c['target'] not in done]
def run(c):
    fp=solve_stats(c['target'], rnainverse(c['target'],10,'p',2,seed=hash(c['target'])%100000,timeout=6*3600))
    c['fp10']=fp['mfe']; c['fp_n']=fp['n']
    if c['fp10']<=0:
        o=subprocess.run(['../tools/v1tool','sa',c['target'],'31337','20000','10','base'],capture_output=True,text=True).stdout
        c['sa10']=sum(1 for l in o.split('\n') if l and not l.startswith('FAIL'))
    else: c['sa10']=-1
    return c
with ThreadPoolExecutor(3) as ex, open(out,'a') as fh:
    for c in ex.map(run,C):
        fh.write(json.dumps(c)+'\n'); fh.flush(); print(c['fp10'],c['sa10'],len(c['target']),c['cat'],c.get('family'),flush=True)

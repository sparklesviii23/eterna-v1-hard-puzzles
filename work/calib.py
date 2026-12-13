import sys; sys.path.insert(0,'../tools')
from v1lib import *
from multiprocessing import Pool
import csv, time
rows=list(csv.DictReader(open(os.path.join(os.environ.get('ETERNA_OPEN', str(ROOT.parent / 'eterna-open')), 'data/eterna100_puzzles.tsv')),delimiter='\t'))
T=[(r['Puzzle #'],r['Secondary Structure V1']) for r in rows if len(r['Secondary Structure V1'])<=180]
def job(x):
    pid,t=x; t0=time.time()
    inv=rnainverse(t,4,'m',2,seed=int(pid),timeout=240)
    si=solve_stats(t,inv)
    try: s=sa(t,int(pid),4000,3,'base',timeout=240)
    except Exception: s=[]
    ns=sum(r[0]!='FAIL' for r in s)
    return pid,len(t),si['n'],si['mfe'],si['uniq'],len(s),ns,round(time.time()-t0)
if __name__=='__main__':
  with Pool(11) as p:
    for r in p.imap_unordered(job,T): print(*r,flush=True)

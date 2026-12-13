import sys; sys.path.insert(0,'../tools')
from v1lib import *
from multiprocessing import Pool
import csv, time
rows=list(csv.DictReader(open(os.path.join(os.environ.get('ETERNA_OPEN', str(ROOT.parent / 'eterna-open')), 'data/eterna100_puzzles.tsv')),delimiter='\t'))
T=[(r['Puzzle #'],r['Secondary Structure V1']) for r in rows if len(r['Secondary Structure V1'])<=180 and int(r['Puzzle #'])>=29]
def job(x):
    pid,t=x; t0=time.time()
    try: s=sa(t,int(pid),5000,3,'base',timeout=900)
    except Exception: s=[]
    ns=sum(r[0]!='FAIL' for r in s)
    return pid,len(t),len(s),ns,round(time.time()-t0),t
if __name__=='__main__':
  with Pool(8) as p:
    for r in p.imap_unordered(job,T): print(*r,flush=True)

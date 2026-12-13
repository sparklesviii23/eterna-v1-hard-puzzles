import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
files=sys.argv[2:]; out=sys.argv[1]
done={json.loads(l)['target'] for l in open(out)} if __import__('os').path.exists(out) else set()
C=[json.loads(l) for f in files for l in open(f)]
C=[c for c in C if c['status']=='candidate' and c['target'] not in done]
def run(c):
    o=subprocess.run(['../tools/v1tool','sa',c['target'],'31337','20000','10','base'],capture_output=True,text=True).stdout
    c['sa10']=sum(1 for l in o.split('\n') if l and not l.startswith('FAIL'))
    return c
with ThreadPoolExecutor(2) as ex, open(out,'a') as fh:
    for c in ex.map(run,C):
        fh.write(json.dumps(c)+'\n'); fh.flush(); print(c['sa10'],len(c['target']),c['cat'],c.get('family'),flush=True)

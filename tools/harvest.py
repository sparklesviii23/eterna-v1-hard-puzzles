"""Harvest solved modules of a sweep family (heavy search only, no screen). usage: harvest.py FAM N SEED OUT workers"""
import json, os, random, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from v1lib import valid_target
from sweep import FAM
from grid import heavy_pf


def job(a):
    c, f, t, seed = a
    t0 = time.time()
    b = heavy_pf(t, seed, 40000, 2)
    r = dict(cat=c, family=f, target=t, status='module' if b else 'unsolved', secs=round(time.time() - t0))
    if b:
        r['witness'], r['ev'] = b
    return r


if __name__ == '__main__':
    fam, n, seed, out, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    rng = random.Random(seed); jobs = []; seen = set()
    while len(jobs) < n:
        c, f, t = FAM[fam](rng)
        if 30 <= len(t) <= 90 and valid_target(t) and t not in seen:
            seen.add(t); jobs.append((c, f, t, seed * 1000 + len(jobs)))
    with Pool(w) as p, open(out, 'a') as fh:
        for r in p.imap_unordered(job, jobs):
            fh.write(json.dumps(r) + '\n'); fh.flush(); print(r['status'], len(r['target']), r['secs'], flush=True)

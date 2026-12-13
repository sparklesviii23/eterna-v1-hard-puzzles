"""Grid over a parametrised lone-pair-loop family: heavy witness search first, then hardness screen.

usage: grid.py OUT.jsonl workers
"""
import itertools, json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from v1lib import *
from search import screen, good_witness


def target(h, a, s, l, b, tail):
    return '.' * h + '(' + '.' * a + '(' * s + '.' * l + ')' * s + '.' * b + ')' + '.' * tail


def heavy_pf(t, seed, it=100000, r=2):
    os.environ['V1_PF'] = '1'
    res = sa(t, seed, it, r, 'heavy', gcap=0.3, timeout=7200)
    best = None
    for st, seq in res:
        if st == 'SOLVED_UNIQUE':
            ok, ev = good_witness(seq, t)
            if ok and (best is None or ev['gap_d2'] > best[1]['gap_d2']):
                best = (seq, ev)
    return best


def job(a):
    params, seed = a
    t = target(*params)
    t0 = time.time()
    best = heavy_pf(t, seed)
    if not best:
        return dict(cat='a', family='Lgrid', params=params, target=t, status='unsolved', secs=round(time.time() - t0))
    hard, sc = screen(t, seed)
    return dict(cat='a', family='Lgrid', params=params, target=t, status='candidate' if hard else 'easy', witness=best[0],
                ev=best[1], screen=sc, secs=round(time.time() - t0))


if __name__ == '__main__':
    out, workers = sys.argv[1], int(sys.argv[2])
    grid = []
    for s, l, a, b in itertools.product([4, 5], [4, 5, 6], [7, 8, 9, 10], [7, 8, 9, 10]):
        if (s, l, a, b) == (4, 5, 9, 9):
            continue  # Eterna100 #67 itself
        grid.append((6, a, s, l, b, 22))
    jobs = [(g, 7000 + i) for i, g in enumerate(grid)]
    with Pool(workers) as p, open(out, 'a') as fh:
        for r in p.imap_unordered(job, jobs):
            fh.write(json.dumps(r) + '\n'); fh.flush()
            print(r['status'], r['params'], len(r['target']), r.get('screen'), r.get('secs'), flush=True)

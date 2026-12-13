"""Candidate pipeline: cheap hardness screen -> heavy witness search -> (optional) target drift.

usage: search.py CATS N_PER_CAT SEED OUT.jsonl [workers]
Each output line: {cat, family, target, origin, witness, ev, screen}
"""
import json, os, random, sys, time
from multiprocessing import Pool
sys.path.insert(0, __import__('os').path.dirname(__file__))
from v1lib import *
from gen_targets import sample, sample2

SCREEN_INV, SCREEN_SA, SCREEN_IT = 3, 4, 20000
GEN2 = True
HEAVY_R, HEAVY_IT = 6, 60000


def bpd(a, b):
    pa, pb = ptable(a), ptable(b)
    return sum(1 for i in range(len(a)) if pa[i] != pb[i] and (pa[i] > i or pb[i] > i))


def screen(t, seed):
    try:
        s = sa(t, seed, SCREEN_IT, SCREEN_SA, 'base', timeout=7200)
    except Exception:
        return False, dict(sa='timeout')
    ns = sum(r[0] != 'FAIL' for r in s)
    if ns or len(s) < SCREEN_SA:
        return False, dict(sa=f'{ns}/{len(s)}')
    inv = rnainverse(t, SCREEN_INV, 'm', 2, seed=seed, timeout=600)
    st = solve_stats(t, inv)
    return st['mfe'] == 0, dict(inv=st, sa=f'{ns}/{len(s)}')


def good_witness(seq, t):
    ev = evaluate([(seq, t)])[0]
    return (ev['match_d2'] == 1 and ev['mult_d2'] == 1 and ev['uniq_d1'] == 1), ev


def heavy(t, seed):
    res = []
    for pf, (r, it) in ((1, (2, int(os.environ.get('PF_IT', 30000)))), (0, (2, int(os.environ.get('MFE_IT', HEAVY_IT))))):
        os.environ['V1_PF'] = str(pf)
        try:
            res += sa(t, seed + pf, it, r, 'heavy', gcap=0.3, timeout=4000)
        except Exception:
            pass
    os.environ['V1_PF'] = '0'
    best = None
    for st, seq in res:
        if st == 'SOLVED_UNIQUE':
            ok, ev = good_witness(seq, t)
            if ok and (best is None or ev['gap_d2'] > best[1]['gap_d2']):
                best = (seq, ev)
    return best if best else (None, [r[1] for r in res])


def drift(t, seed):
    out = subprocess.run([str(TOOL), 'drift', t, str(seed), str(HEAVY_IT), '3', 'heavy'], capture_output=True,
                         text=True, timeout=3000).stdout
    cands = []
    for l in out.strip().split('\n'):
        if not l:
            continue
        seq, m, e, d = l.split('\t')
        if m == t or not valid_target(m):
            continue
        if bpd(m, t) > max(4, 0.12 * t.count('(') * 2):
            continue
        ok, ev = good_witness(seq, m)
        if ok:
            cands.append((seq, m, ev))
    return cands


def job(arg):
    cat, fam, t, seed = arg
    t0 = time.time()
    out = []
    hard, sc = screen(t, seed)
    if not hard:
        return [dict(cat=cat, family=fam, target=t, status='easy', screen=sc, secs=round(time.time() - t0))]
    w, ev = heavy(t, seed)
    if w:
        out.append(dict(cat=cat, family=fam, target=t, origin='direct', status='candidate', witness=w, ev=ev, screen=sc))
    elif os.environ.get('NO_DRIFT'):
        out.append(dict(cat=cat, family=fam, target=t, status='hard_unsolved', screen=sc))
    else:
        for seq, m, ev2 in drift(t, seed + 7):
            h2, sc2 = screen(m, seed + 11)
            out.append(dict(cat=cat, family=fam, target=m, origin='drift:' + t, status='candidate' if h2 else 'easy',
                            witness=seq, ev=ev2, screen=sc2))
        if not out:
            out.append(dict(cat=cat, family=fam, target=t, status='hard_unsolved', screen=sc))
    for o in out:
        o['secs'] = round(time.time() - t0)
    return out


if __name__ == '__main__':
    cats, n, seed, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    GEN2 = True
    rng = random.Random(seed)
    jobs = []
    for i in range(n):
        for c in cats:
            cc, f, t = (sample2 if GEN2 else sample)(c, rng, 30, int(os.environ.get('MAXLEN', 180)))
            jobs.append((cc, f, t, seed * 100000 + len(jobs)))
    with Pool(workers) as p, open(path, 'a') as fh:
        for res in p.imap_unordered(job, jobs):
            for r in res:
                fh.write(json.dumps(r) + '\n'); fh.flush()
                print(r['cat'], r['status'], len(r['target']), r.get('screen'), r.get('secs'), flush=True)

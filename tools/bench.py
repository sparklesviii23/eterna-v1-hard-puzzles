"""Full hardness benchmark + Vienna 2 cross-check for selected (target, witness) pairs.

usage: bench.py SELECTED.jsonl OUT.jsonl [n_fm n_fp n_sa sa_iters workers]
Every task (one RNAinverse batch / one SA batch) is a separate pool job, so puzzles run in parallel.
"""
import json, subprocess, sys, tempfile, os
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from v1lib import *

V2 = Path(os.path.join(os.environ.get('ETERNA_OPEN', str(ROOT.parent / 'eterna-open')), 'third_party/vienna-2.6.4/bin'))
REFUTER = Path(os.path.join(os.environ.get('ETERNA_OPEN', str(ROOT.parent / 'eterna-open')), 'methods/joint_motif_refuter/joint_motif_refuter'))


def v2_check(seq, t):
    with tempfile.TemporaryDirectory() as tmp:
        f = subprocess.run([str(V2 / 'RNAfold'), '-d2', '--noPS'], input=seq + '\n', capture_output=True, text=True, cwd=tmp).stdout.split('\n')[1]
        st, e = f.split(' ', 1)
        so = subprocess.run([str(V2 / 'RNAsubopt'), '-d2', '-e', '0'], input=seq + '\n', capture_output=True, text=True, cwd=tmp).stdout.split('\n')[1:]
        so = [l.split()[0] for l in so if l.strip()]
    return dict(v2_mfe=st, v2_energy=float(e.strip('() ')), v2_match=st == t, v2_mult=len(so), v2_unique=(st == t and len(so) == 1))


def v2_refute(t, timeout=1800):
    with tempfile.TemporaryDirectory() as tmp:
        try:
            out = subprocess.run([str(REFUTER), t, '-o', tmp + '/o', '-t', '1'], capture_output=True, text=True, timeout=timeout).stdout
        except subprocess.TimeoutExpired:
            return 'timeout'
    if '1 of 1 targets refuted' in out:
        return 'refuted'
    return 'not_refuted'


def task(a):
    kind, idx, t, n, it, seed = a
    if kind in ('m', 'p'):
        seqs = rnainverse(t, n, kind, 2, seed=seed, timeout=6 * 3600)
        st = solve_stats(t, seqs)
        st['requested'] = n
        return kind, idx, st
    if kind == 'sa':
        res = sa(t, seed, it, n, 'base', timeout=6 * 3600)
        mfe = sum(r[0] != 'FAIL' for r in res)
        uniq = sum(r[0] == 'SOLVED_UNIQUE' for r in res)
        return kind, idx, dict(n=len(res), mfe=mfe, uniq=uniq, iters=it)
    if kind == 'ref':
        return kind, idx, v2_refute(t)


if __name__ == '__main__':
    sel = [json.loads(l) for l in open(sys.argv[1])]
    out = sys.argv[2]
    n_fm, n_fp, n_sa, it, workers = (list(map(int, sys.argv[3:8])) + [50, 50, 50, 20000, 8][len(sys.argv[3:8]):])[:5]
    jobs = []
    for i, r in enumerate(sel):
        t = r['target']
        # split RNAinverse / SA into chunks of 10 for parallelism
        for k, n in (('m', n_fm), ('p', n_fp), ('sa', n_sa)):
            for c in range(0, n, 10):
                jobs.append((k, i, t, min(10, n - c), it, 1000 * i + c + (7 if k == 'p' else 0) + (3 if k == 'sa' else 0)))
        jobs.append(('ref', i, t, 0, 0, 0))
    agg = {i: {} for i in range(len(sel))}
    with Pool(workers) as p:
        for kind, i, st in p.imap_unordered(task, jobs):
            if kind == 'ref':
                agg[i]['v2_refuter'] = st
            else:
                a = agg[i].setdefault(kind, dict(n=0, mfe=0, uniq=0))
                for k in ('n', 'mfe', 'uniq'):
                    a[k] += st[k]
            print(kind, i, st, flush=True)
    with open(out, 'w') as fh:
        for i, r in enumerate(sel):
            r = dict(r)
            r['bench'] = agg[i]
            r['v2'] = v2_check(r['witness'], r['target'])
            r['ev_final'] = evaluate([(r['witness'], r['target'])])[0]
            fh.write(json.dumps(r) + '\n')

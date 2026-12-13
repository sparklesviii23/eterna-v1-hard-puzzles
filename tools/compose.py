"""Motif composition with warm starts.

Library: closed domains (substructures enclosed by one pair) of Eterna100-V1 targets that defeat the
baseline annealer, each with the matching fragment of a public player solution (V1/Vienna1 sample).
New targets are compositions of 2..5 domains; the witness search starts from the concatenated fragments.

usage: compose.py CATS N SEED OUT.jsonl [workers]
"""
import csv, json, os, random, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from v1lib import *
from search import screen, good_witness

SA_HARD = {'50', '57', '60', '61', '64', '66', '67', '71', '72', '75', '77', '79', '87', '88', '89', '92'}
E100 = os.path.join(os.environ.get('ETERNA_OPEN', str(ROOT.parent / 'eterna-open')), 'data/eterna100_puzzles.tsv')


def interesting(d):
    p = ptable(d)
    helices = sum(1 for i, j in enumerate(p) if j > i and not (i > 0 and p[i - 1] == j + 1))
    lone = any(j > i and not (i > 0 and p[i - 1] == j + 1) and not (p[i + 1] == j - 1) for i, j in enumerate(p))
    return lone or helices >= 3


def domains(t, s):
    p = ptable(t)
    out = []
    for i, j in enumerate(p):
        if j > i:
            # keep domains whose closing pair is the outermost pair of its helix
            if i > 0 and j < len(t) - 1 and p[i - 1] == j + 1:
                continue
            L = j - i + 1
            if 12 <= L <= 90 and interesting(t[i:j + 1]):
                out.append((t[i:j + 1], s[i:j + 1]))
    return out


def library():
    lib = {}
    for r in csv.DictReader(open(E100), delimiter='\t'):
        if r['Puzzle #'] not in SA_HARD:
            continue
        t, s = r['Secondary Structure V1'], r['Sample Solution (V1/Vienna1)'].strip()
        if len(s) != len(t):
            continue
        for d in domains(t, s):
            lib.setdefault(d[0], (d[1], r['Puzzle #']))
    return [(k, v[0], v[1]) for k, v in lib.items()]


def mutate_domain(rng, t, s):
    """novelty: change one unpaired run length by +-1 (insert A / delete a base)."""
    runs = [i for i in range(1, len(t) - 1) if t[i] == '.']
    if not runs or rng.random() < 0.4:
        return t, s
    i = rng.choice(runs)
    if rng.random() < 0.5:
        t2, s2 = t[:i] + '.' + t[i:], s[:i] + 'A' + s[i:]
    else:
        t2, s2 = t[:i] + t[i + 1:], s[:i] + s[i + 1:]
    return (t2, s2) if valid_target(t2) else (t, s)


def spacer(rng, n):
    return '.' * n, ''.join(rng.choice('AAAC') for _ in range(n))


def compose(cat, rng, lib):
    def pick(k):
        return [mutate_domain(rng, d[0], d[1]) for d in rng.sample(lib, k)]
    if cat == 'c':  # symmetry: one module repeated
        d = pick(1)[0]
        n = rng.choice([2, 3, 4])
        mods = [d] * n
    elif cat == 'e':
        mods = pick(rng.choice([3, 4, 5]))
    else:
        mods = pick(rng.choice([2, 3]))
    gaps = [spacer(rng, rng.randint(1, 5)) for _ in range(len(mods) + 1)]
    if cat == 'd' or (cat == 'c' and rng.random() < .5):  # wrap into a multiloop with a short closing stem
        k = rng.choice([2, 3])
        cl5 = ''.join(rng.choice('GC') for _ in range(k))
        cl3 = ''.join({'G': 'C', 'C': 'G'}[c] for c in reversed(cl5))
        gaps = [spacer(rng, rng.choice([0, 1, 1, 2])) for _ in range(len(mods) + 1)]
        t = '(' * k + ''.join(g[0] + m[0] for g, m in zip(gaps, mods)) + gaps[-1][0] + ')' * k
        s = cl5 + ''.join(g[1] + m[1] for g, m in zip(gaps, mods)) + gaps[-1][1] + cl3
        e5, e3 = spacer(rng, rng.randint(2, 5)), spacer(rng, rng.randint(2, 12))
        return e5[0] + t + e3[0], e5[1] + s + e3[1]
    t = ''.join(g[0] + m[0] for g, m in zip(gaps, mods)) + gaps[-1][0]
    s = ''.join(g[1] + m[1] for g, m in zip(gaps, mods)) + gaps[-1][1]
    tail = spacer(rng, rng.randint(0, 15))
    return t + tail[0], s + tail[1]


def job(a):
    cat, t, seed_seq, seed = a
    t0 = time.time()
    best = None
    for pf in (0, 1):
        os.environ['V1_PF'] = str(pf)
        try:
            res = sa(t, seed + pf, 20000 if pf else 40000, 2, 'heavy', start=seed_seq, gcap=0.3, timeout=5000)
        except Exception:
            res = []
        for st, seq in res:
            if st == 'SOLVED_UNIQUE':
                ok, ev = good_witness(seq, t)
                if ok and (best is None or ev['gap_d2'] > best[1]['gap_d2']):
                    best = (seq, ev)
        if best:
            break
    if not best:
        return dict(cat=cat, target=t, status='unsolved', secs=round(time.time() - t0))
    hard, sc = screen(t, seed)
    return dict(cat=cat, target=t, status='candidate' if hard else 'easy', witness=best[0], ev=best[1], screen=sc,
                origin='compose', secs=round(time.time() - t0))


if __name__ == '__main__':
    cats, n, seed, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 9
    rng = random.Random(seed)
    lib = library()
    print('library domains', len(lib), flush=True)
    jobs = []
    while len(jobs) < n * len(cats):
        for c in cats:
            t, s = compose(c, rng, lib)
            if 30 <= len(t) <= 180 and valid_target(t):
                jobs.append((c, t, s, seed * 100000 + len(jobs)))
    with Pool(workers) as p, open(path, 'a') as fh:
        for r in p.imap_unordered(job, jobs):
            fh.write(json.dumps(r) + '\n'); fh.flush()
            print(r['cat'], r['status'], len(r['target']), r.get('screen'), r.get('secs'), flush=True)

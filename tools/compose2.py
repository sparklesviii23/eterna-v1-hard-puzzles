"""Second-level composition from our own verified (target, witness) modules.

usage: compose2.py MODE N SEED OUT.jsonl workers LIB1.jsonl [LIB2.jsonl ...]
MODE: sym   k identical copies of one module (register-shift trap)               -> cat c
      crowd 3..5 different modules, 120..180 nt                                     -> cat e
      ml    2..4 modules as arms of a multiloop with a 2-3 bp closing stem           -> cat d
Modules: 'candidate' records; leading/trailing unpaired runs are trimmed to <= 3 nt.
"""
import json, os, random, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from v1lib import *
from search import screen, good_witness


def trim(t, s, keep=3):
    i = len(t) - len(t.lstrip('.'))
    j = len(t.rstrip('.'))
    a, b = max(0, i - keep), min(len(t), j + keep)
    return t[a:b], s[a:b]


def core(t, s):
    i = len(t) - len(t.lstrip('.'))
    j = len(t.rstrip('.'))
    return t[i:j], s[i:j]


def has_ml(t):
    p = ptable(t)
    for i, j in enumerate(p):
        if j > i:
            k, br = i + 1, 0
            while k < j:
                if p[k] > k:
                    br += 1; k = p[k] + 1
                else:
                    k += 1
            if br >= 2:
                return True
    return False


def load(paths):
    mods = []
    for p in paths:
        for l in open(p):
            r = json.loads(l)
            if r.get('witness') and r['status'] in ('candidate', 'easy', 'module'):
                mods.append(r)
    return mods


def build(mode, rng, mods):
    sp = lambda n: ('.' * n, ''.join(rng.choice('AAAC') for _ in range(n)))
    if mode == 'sym':
        m = rng.choice(mods)
        t, s = trim(m['target'], m['witness'])
        k = max(3, min(5, 170 // (len(t) + 3)))
        g = sp(rng.randint(1, 4))
        T = g[0].join([t] * k); S = g[1].join([s] * k)
        e = sp(rng.randint(2, 12))
        return T + e[0], S + e[1], [m['target']] * k
    if mode == 'crowd':
        while True:
            ms = rng.sample(mods, min(len(mods), rng.choice([4, 5, 6])))
            parts = [trim(m['target'], m['witness']) for m in ms]
            L = sum(len(p[0]) for p in parts)
            if 130 <= L <= 172:
                break
        T, S = '', ''
        for t, s in parts:
            g = sp(rng.randint(0, 2)); T += t + g[0]; S += s + g[1]
        return T, S, [m['target'] for m in ms]
    if mode == 'sym2':  # period-2 repeat A B A B (translational symmetry, register-shift trap)
        while True:
            ms = rng.sample(mods, 2)
            if ms[0]['target'] != ms[1]['target']:
                break
        (ta, sa_), (tb, sb) = [trim(m['target'], m['witness'], 2) for m in ms]
        g = sp(rng.randint(1, 3))
        unit_t, unit_s = ta + g[0] + tb + g[0], sa_ + g[1] + sb + g[1]
        k = 2 if 2 * len(unit_t) <= 175 else 1
        e = sp(rng.randint(2, 8))
        return unit_t * k + e[0], unit_s * k + e[1], [m['target'] for m in ms] * k
    if mode == 'ladder':  # near-identical lone-pair modules, loop sizes shifted by 1-2 nt (register-shift trap)
        import re
        lm = [m for m in mods if m.get('family') == 'Lgrid']
        def sig(t):
            c = trim(t, t, 0)[0]
            st = len(re.search(r'\(+', c[1:]).group(0)); hp = len(re.search(r'\(\.+\)', c).group(0)) - 2
            return st, hp
        while True:
            m0 = rng.choice(lm); g0 = sig(m0['target'])
            same = [m for m in lm if sig(m['target']) == g0]
            if len(same) >= 3:
                break
        ms = rng.sample(same, min(len(same), rng.choice([3, 4])))
        while sum(len(trim(m['target'], m['witness'], 2)[0]) for m in ms) > 176:
            ms = ms[:-1]
        T, S = '', ''
        for t, s_ in [trim(m['target'], m['witness'], 2) for m in ms]:
            g = sp(rng.randint(0, 2)); T += t + g[0]; S += s_ + g[1]
        e = sp(rng.randint(2, 8))
        return T + e[0], S + e[1], [m['target'] for m in ms]
    if mode == 'razor4':  # 4 distinct razor-edge lone-pair modules
        lm = [m for m in mods if m.get('family') == 'Lgrid' and m['status'] == 'candidate']
        while True:
            ms = rng.sample(lm, rng.choice([4, 5]))
            parts = [trim(m['target'], m['witness'], 2) for m in ms]
            if sum(len(p[0]) for p in parts) <= 176:
                break
        T, S = '', ''
        for t, s_ in parts:
            g = sp(rng.randint(0, 2)); T += t + g[0]; S += s_ + g[1]
        e = sp(rng.randint(2, 6))
        return T + e[0], S + e[1], [m['target'] for m in ms]
    if mode == 'v2z':  # zigzag (V2-refuted motif 2655 family) + razor lone-pair module(s)
        zm = [m for m in mods if m.get('family') == 'Z']
        lm = [m for m in mods if m.get('family') == 'Lgrid' and m['status'] == 'candidate']
        ms = rng.sample(zm, rng.choice([1, 2])) + rng.sample(lm, 3)
        rng.shuffle(ms)
        T, S = '', ''
        for t, s_ in [trim(m['target'], m['witness'], 2) for m in ms]:
            g = sp(rng.randint(1, 3)); T += t + g[0]; S += s_ + g[1]
        e = sp(rng.randint(3, 12))
        return T + e[0], S + e[1], [m['target'] for m in ms]
    if mode == 'junc':  # 2-3 short-stem multiloop modules side by side
        jm = [m for m in mods if has_ml(m['target'])]
        lm = [m for m in mods if not has_ml(m['target']) and m.get('family') == 'Lgrid' and m['status'] == 'candidate']
        while True:
            ms = rng.sample(jm, 2) + rng.sample(lm, rng.choice([2, 3]))
            rng.shuffle(ms)
            parts = [trim(m['target'], m['witness'], 2) for m in ms]
            if 120 <= sum(len(p[0]) for p in parts) <= 176 and len({m['target'] for m in ms}) == len(ms):
                break
        T, S = '', ''
        for t, s_ in parts:
            g = sp(rng.randint(1, 3)); T += t + g[0]; S += s_ + g[1]
        e = sp(rng.randint(2, 8))
        return T + e[0], S + e[1], [m['target'] for m in ms]
    if mode == 'duo':  # two different razor-edge modules
        while True:
            ms = rng.sample(mods, 2)
            if ms[0]['target'] != ms[1]['target']:
                break
        parts = [trim(m['target'], m['witness']) for m in ms]
        g = sp(rng.randint(1, 4)); e = sp(rng.randint(5, 18))
        return parts[0][0] + g[0] + parts[1][0] + e[0], parts[0][1] + g[1] + parts[1][1] + e[1], [m['target'] for m in ms]
    if mode == 'ml':
        while True:
            ms = rng.sample(mods, min(len(mods), rng.choice([3, 4, 5])))
            parts = [core(m['target'], m['witness']) for m in ms]
            if 90 <= sum(len(p[0]) for p in parts) <= 165:
                break
        k = rng.choice([2, 3])
        c5 = ''.join(rng.choice('GC') for _ in range(k)); c3 = ''.join({'G': 'C', 'C': 'G'}[c] for c in reversed(c5))
        T, S = '(' * k, c5
        for t, s in parts:
            g = sp(rng.choice([0, 1, 1, 2, 3])); T += g[0] + t; S += g[1] + s
        g = sp(rng.choice([0, 1, 2])); T += g[0] + ')' * k; S += g[1] + c3
        e5, e3 = sp(rng.randint(2, 4)), sp(rng.randint(2, 10))
        return e5[0] + T + e3[0], e5[1] + S + e3[1], [m['target'] for m in ms]


def job(a):
    mode, t, s0, src, seed = a
    t0 = time.time()
    best = None
    os.environ['V1_T0'] = '0.3'
    ok, ev0 = good_witness(s0, t)
    if ok:
        best = (s0, ev0)
    for pf, it in (() if best else ((0, 8000), (0, 60000), (1, 40000))):
        os.environ['V1_PF'] = str(pf)
        try:
            res = sa(t, seed + pf, it, 2, 'heavy', start=s0, gcap=0.3, timeout=7200)
        except Exception:
            res = []
        for st, seq in res:
            if st == 'SOLVED_UNIQUE':
                ok, ev = good_witness(seq, t)
                if ok and (best is None or ev['gap_d2'] > best[1]['gap_d2']):
                    best = (seq, ev)
        if best:
            break
    cat = {'ladder': 'c', 'razor4': 'a', 'v2z': 'b', 'junc': 'd', 'sym2': 'c', 'sym': 'c', 'crowd': 'e', 'ml': 'd', 'duo': 'a'}[mode]
    if not best:
        return dict(cat=cat, family=mode, target=t, sources=src, status='unsolved', secs=round(time.time() - t0))
    hard, sc = screen(t, seed)
    return dict(cat=cat, family=mode, target=t, sources=src, status='candidate' if hard else 'easy', witness=best[0],
                ev=best[1], screen=sc, origin='compose2', secs=round(time.time() - t0))


if __name__ == '__main__':
    mode, n, seed, out, workers = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
    mods = load(sys.argv[6:])
    print('modules', len(mods), flush=True)
    rng = random.Random(seed)
    jobs, seen = [], set()
    tries = 0
    while len(jobs) < n and tries < 1000:
        tries += 1
        t, s, src = build(mode, rng, mods)
        if 30 <= len(t) <= 180 and valid_target(t) and t not in seen:
            seen.add(t); jobs.append((mode, t, s, src, seed * 1000 + len(jobs)))
    with Pool(workers) as p, open(out, 'a') as fh:
        for r in p.imap_unordered(job, jobs):
            fh.write(json.dumps(r) + '\n'); fh.flush()
            print(r['cat'], r['family'], r['status'], len(r['target']), r.get('screen'), r.get('secs'), flush=True)

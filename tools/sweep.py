"""Parameter sweep across the designability boundary of fixed motif families.

usage: sweep.py FAMILIES N SEED OUT.jsonl [workers]       FAMILIES subset of 'LDTMZ'
Runs search.job (screen -> heavy) on each generated target.
"""
import json, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from v1lib import valid_target
from search import job


def H(n, inner):
    return '(' * n + inner + ')' * n


def lp(r, s=None, l=None, a=None, b=None):
    s = s or r.choice([4, 4, 5, 5, 6]); l = l or r.choice([4, 5, 6]); a = a or r.randint(6, 11); b = b or r.randint(6, 11)
    return H(1, '.' * a + H(s, '.' * l) + '.' * b)


def fam_L(r):   # lone pair closing a large internal loop, long single-stranded ends  (cat a / b)
    return 'a', 'L', '.' * r.randint(3, 8) + lp(r) + '.' * r.randint(10, 25)


def fam_D(r):   # two nested lone pairs                                              (cat a / b)
    inner = lp(r, a=r.randint(4, 8), b=r.randint(4, 8))
    return 'a', 'D', '.' * r.randint(3, 6) + H(1, '.' * r.randint(4, 8) + inner + '.' * r.randint(4, 8)) + '.' * r.randint(6, 20)


def fam_T(r):   # identical lone-pair modules side by side: register-shift trap        (cat c)
    m = lp(r)
    k = r.choice([2, 2, 3])
    sp = '.' * r.randint(2, 6)
    return 'c', 'T', '.' * r.randint(2, 5) + sp.join([m] * k) + '.' * r.randint(4, 15)


def fam_M(r):   # short-stem multiloop: 2-bp closing stem, 2-3 bp arms, lone-pair arm  (cat d)
    arms = []
    for _ in range(r.choice([3, 4])):
        x = r.random()
        arms.append(H(2, '....') if x < .4 else H(3, '.' * r.choice([3, 4])) if x < .7 else lp(r, s=4, a=r.randint(3, 6), b=r.randint(3, 6)))
    link = [r.choice([0, 1, 2, 3, 5]) for _ in range(len(arms) + 1)]
    inner = link[0] * '.' + ''.join(a + '.' * l for a, l in zip(arms, link[1:]))
    return 'd', 'M', '..' + H(r.choice([2, 3]), inner) + '.' * r.randint(2, 12)


def fam_Z(r):   # zigzag of 1-nt bulges with 2-3 bp steps                              (cat b, V2-refuted motif family)
    inner = H(r.choice([3, 4]), '.' * r.choice([4, 5]))
    for k in range(r.choice([2, 3, 4])):
        st = r.choice([2, 2, 3])
        inner = H(st, inner + '.') if k % 2 == 0 else H(st, '.' + inner)
    return 'b', 'Z', '.' * r.randint(2, 5) + H(r.choice([2, 3, 4]), inner) + '.' * r.randint(2, 10)


FAM = dict(L=fam_L, D=fam_D, T=fam_T, M=fam_M, Z=fam_Z)

if __name__ == '__main__':
    fams, n, seed, path = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 9
    r = random.Random(seed)
    jobs, seen = [], set()
    while len(jobs) < n * len(fams):
        for f in fams:
            c, fa, t = FAM[f](r)
            if 30 <= len(t) <= 180 and valid_target(t) and t not in seen:
                seen.add(t)
                jobs.append((c, fa, t, seed * 100000 + len(jobs)))
    with Pool(workers) as p, open(path, 'a') as fh:
        for res in p.imap_unordered(job, jobs):
            for x in res:
                fh.write(json.dumps(x) + '\n'); fh.flush()
                print(x['cat'], x['family'], x['status'], len(x['target']), x.get('screen'), x.get('secs'), flush=True)

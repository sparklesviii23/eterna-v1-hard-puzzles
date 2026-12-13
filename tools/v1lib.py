"""Shared helpers: Vienna 1.8.5 binaries, RNAinverse benchmark, SA baseline, heavy search."""
import os, random, re, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V1 = ROOT / 'third_party/ViennaRNA-1.8.5/Progs'
TOOL = ROOT / 'tools/v1tool'
PAIRS = {'AU', 'UA', 'GC', 'CG', 'GU', 'UG'}


def ptable(s):
    st, p = [], [-1] * len(s)
    for i, c in enumerate(s):
        if c == '(':
            st.append(i)
        elif c == ')':
            j = st.pop(); p[i] = j; p[j] = i
    assert not st
    return p


def valid_target(t, min_hp=3):
    try:
        p = ptable(t)
    except Exception:
        return False
    for i, j in enumerate(p):
        if j > i and j - i - 1 < min_hp:
            return False
    return '(' in t


def evaluate(pairs):
    """pairs: list of (seq, target). Returns list of dicts from v1tool eval."""
    if not pairs:
        return []
    inp = ''.join(f'{s} {t}\n' for s, t in pairs)
    out = subprocess.run([str(TOOL), 'eval'], input=inp, capture_output=True, text=True, check=True).stdout
    lines = out.strip().split('\n')
    hdr = lines[0].split('\t')
    res = []
    for l in lines[1:]:
        d = dict(zip(hdr, l.split('\t')))
        for k in d:
            if k not in ('seq', 'target'):
                d[k] = float(d[k])
        res.append(d)
    return res


def fold(seqs, d=2):
    with tempfile.TemporaryDirectory() as tmp:
        out = subprocess.run([str(V1 / 'RNAfold'), f'-d{d}', '-noPS'], input='\n'.join(seqs) + '\n',
                             capture_output=True, text=True, cwd=tmp, check=True).stdout.split('\n')
    return [out[2 * i + 1].split()[0] for i in range(len(seqs))]


def rnainverse(target, n, mode='m', dangles=2, seed=0, timeout=3600):
    """Run stock RNAinverse 1.8.5 n times with independent random starts (one record each).
    mode 'm' = default MFE adaptive walk (-Fm), 'p' = partition-function mode (-Fp).
    Returns list of output sequences (None for timeouts)."""
    rng = random.Random(seed)
    L = len(target)
    recs = ''.join(f'{target}\n{"".join(rng.choice("ACGU") for _ in range(L))}\n' for _ in range(n))
    with tempfile.TemporaryDirectory() as tmp:
        try:
            out = subprocess.run([str(V1 / 'RNAinverse'), f'-F{mode}', f'-d{dangles}'], input=recs + '@\n',
                                 capture_output=True, text=True, cwd=tmp, timeout=timeout).stdout
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else (e.stdout or '')
    seqs = [l.split()[0] for l in out.split('\n') if l and re.match(r'^[ACGU]+\s', l)]
    return seqs


def solve_stats(target, seqs):
    """count MFE-match (d2), unique (d2), unique (d2 & d1)."""
    if not seqs:
        return dict(n=0, mfe=0, uniq=0, uniq_both=0)
    ev = evaluate([(s, target) for s in seqs])
    return dict(n=len(seqs), mfe=sum(int(e['match_d2']) for e in ev),
                uniq=sum(int(e['match_d2'] and e['mult_d2'] == 1) for e in ev),
                uniq_both=sum(int(e['match_d2'] and e['mult_d2'] == 1 and e['uniq_d1'] == 1) for e in ev))


def sa(target, seed, iters, restarts=1, mode='base', start=None, gcap=0.5, timeout=None):
    args = [str(TOOL), 'sa', target, str(seed), str(iters), str(restarts), mode]
    if start or gcap != 0.5:
        args += [start or '-', str(gcap)]
    env = dict(os.environ, V1_TETRA='1' if mode == 'heavy' else '0')
    out = subprocess.run(args, capture_output=True, text=True, timeout=timeout, env=env).stdout
    res = []
    for l in out.strip().split('\n'):
        if not l:
            continue
        f = l.split('\t')
        res.append((f[0], f[1]))
    return res

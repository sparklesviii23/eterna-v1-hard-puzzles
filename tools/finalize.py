"""Assemble the final 10 puzzles: solver totals over every logged run, Vienna 1 metrics, Vienna 2 checks.

Writes work/final.jsonl (consumed by make_deliverables.py).
"""
import ast, collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from v1lib import evaluate
from bench import v2_check, v2_refute

W = os.path.join(os.path.dirname(__file__), '..', 'work')

# (id, sel file, index in sel, bench log, category, title, blurb)
PICK = [
    (1, 'sel3', 1, 'bench3', 'a', 'Knife Edge I',
     'Four single base pairs, each closing a large internal loop around a short helix. Every loop geometry sits one step inside the region where such a lone pair can still be the MFE in Vienna 1. Most sequences lose the lone pair to an open loop.'),
    (2, 'sel3', 2, 'bench3', 'a', 'Knife Edge II',
     'A second set of four lone-pair loops with different stem and hairpin sizes. Small changes to the loop sequences decide whether each lone pair survives.'),
    (3, 'sel5', 0, 'bench5', 'b', 'Vienna 1 Only: Zigzag',
     'Three lone-pair loops and a helix interrupted by alternating single-nucleotide bulges. Both motifs are certified impossible in Vienna 2, so this target can only be solved in Vienna 1.'),
    (4, 'sel2', 1, 'bench2', 'b', 'Vienna 1 Only: Four Rings',
     'Four lone-pair loops in a row. Each one is a motif that no sequence can stabilise in Vienna 2 (Turner 2004), yet the whole chain has a unique MFE solution in Vienna 1.'),
    (5, 'sel6', 0, 'bench6', 'c', 'Register Shift I',
     'Three nearly identical lone-pair modules whose loops differ by one or two nucleotides. Copies of a good module like to pair with the wrong neighbour, so the symmetry must be broken.'),
    (6, 'sel6', 1, 'bench6', 'c', 'Register Shift II',
     'Another three-module ladder built from near-copies of the same loop motif. Solvers that reuse one module design for all three fall into shifted pairings.'),
    (7, 'sel4', 0, 'bench4', 'd', 'Short-Stem Junctions I',
     'Two multiloops closed by two- and three-pair stems, with short arms, next to two lone-pair loops. The junctions only stay closed with the right closing pairs and terminal mismatches.'),
    (8, 'sel5', 1, 'bench5', 'd', 'Short-Stem Junctions II',
     'Two compact multiloops at either end with lone-pair loops between them. Each junction has stems of two to three pairs and almost no unpaired linker.'),
    (9, 'sel1', 0, 'bench1', 'e', 'Crowded House I',
     'A junction module packed between two lone-pair loops. Many rival folds lie within a fraction of a kcal/mol, and greedy fixes for one module break another.'),
    (10, 'sel2', 0, 'bench2', 'e', 'Crowded House II',
     'Three lone-pair loops and a short-stem junction over 170 nucleotides. The energy landscape is crowded with near-degenerate alternatives.'),
]


def bench_counts(log, idx):
    agg = collections.defaultdict(lambda: [0, 0]); ref = None
    for l in open(os.path.join(W, log + '.log')):
        p = l.split(' ', 2)
        if len(p) < 3 or p[0] not in ('m', 'p', 'sa', 'ref') or int(p[1]) != idx:
            continue
        if p[0] == 'ref':
            ref = p[2].strip(); continue
        d = ast.literal_eval(p[2].strip())
        agg[p[0]][0] += d['mfe']; agg[p[0]][1] += d['n']
    return agg, ref


def prior_counts(target):
    """screen (search/compose) + rescreen runs; only runs at the 20,000-step SA budget are counted."""
    fm, fp, sa = [0, 0], [0, 0], [0, 0]
    for f in os.listdir(W):
        if not f.endswith('.jsonl') or not f.startswith('comp'):
            continue
        for l in open(os.path.join(W, f)):
            r = json.loads(l)
            if r['target'] != target or 'screen' not in r:
                continue
            sc = r['screen']
            if 'inv' in sc:
                fm[0] += sc['inv']['mfe']; fm[1] += sc['inv']['n']
            if '/' in str(sc.get('sa', '')) and int(re.match(r'comp(\d+)', f).group(1)) >= 3:      # comp3+ screens ran 20,000 steps
                k, n = map(int, sc['sa'].split('/')); sa[0] += k; sa[1] += n
    for f, has_fp in (('rescreen.jsonl', False), ('rescreen_fp.jsonl', True)):
        for l in open(os.path.join(W, f)):
            r = json.loads(l)
            if r['target'] != target:
                continue
            if has_fp:
                fp[0] += r['fp10']; fp[1] += r.get('fp_n', 10)
            if r.get('sa10', -1) >= 0:
                sa[0] += r['sa10']; sa[1] += 10
    return fm, fp, sa


out = []
for pid, sel, k, log, cat, title, blurb in PICK:
    r = [json.loads(l) for l in open(os.path.join(W, sel + '.jsonl'))][k]
    agg, ref = bench_counts(log, k)
    fm, fp, sa = prior_counts(r['target'])
    tot = {'m': [agg['m'][0] + fm[0], agg['m'][1] + fm[1]],
           'p': [agg['p'][0] + fp[0], agg['p'][1] + fp[1]],
           'sa': [agg['sa'][0] + sa[0], agg['sa'][1] + sa[1]]}
    if ref is None:
        ref = v2_refute(r['target'], 900)
    ev = evaluate([(r['witness'], r['target'])])[0]
    rec = dict(id=pid, cat=cat, title=title, blurb=blurb, target=r['target'], witness=r['witness'],
               bench={'m': dict(mfe=tot['m'][0], n=tot['m'][1]), 'p': dict(mfe=tot['p'][0], n=tot['p'][1]),
                      'sa': dict(mfe=tot['sa'][0], n=tot['sa'][1]), 'v2_refuter': ref},
               v2=v2_check(r['witness'], r['target']), ev_final=ev)
    out.append(rec)
    print(pid, cat, len(r['target']), tot, ref, ev['gap_d2'], flush=True)
with open(os.path.join(W, 'final.jsonl'), 'w') as fh:
    for r in out:
        fh.write(json.dumps(r) + '\n')

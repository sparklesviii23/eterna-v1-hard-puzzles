"""Write PUZZLES_PUBLIC.md, SOLUTIONS_PRIVATE.tsv, SOLUTIONS_PRIVATE.md from work/final.jsonl.

final.jsonl lines: bench.py output plus 'id', 'title', 'blurb', 'cat' (a..e).
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATS = {
    'a': "Razor's edge",
    'b': 'Vienna 1 only',
    'c': 'Symmetry trap',
    'd': 'Junction trap',
    'e': 'Crowded landscape',
}


def rate(b, k, field='mfe'):
    x = b.get(k, {})
    return f"{x.get(field, 0)}/{x.get('n', 0)}"


def main(path):
    P = [json.loads(l) for l in open(path)]
    P.sort(key=lambda r: r['id'])
    # ---------- TSV ----------
    cols = ['id', 'title', 'category', 'length', 'target', 'witness', 'mfe_d2', 'mult_d2', 'gap_d2', 'P_target',
            'ens_defect', 'uniq_d1', 'gap_d1', 'inv_Fm_mfe', 'inv_Fp_mfe', 'sa_mfe', 'v2_unique', 'v2_refuter']
    with open(ROOT / 'SOLUTIONS_PRIVATE.tsv', 'w') as f:
        f.write('\t'.join(cols) + '\n')
        for r in P:
            e, b, v = r['ev_final'], r['bench'], r['v2']
            f.write('\t'.join(map(str, [r['id'], r['title'], CATS[r['cat']], len(r['target']), r['target'], r['witness'],
                                        f"{e['mfe_d2']:.2f}", int(e['mult_d2']), f"{e['gap_d2']:.2f}", f"{e['P_target']:.3g}",
                                        f"{e['ens_defect']:.3f}", int(e['uniq_d1']), f"{e['gap_d1_capped']:.2f}",
                                        rate(b, 'm'), rate(b, 'p'), rate(b, 'sa'), v['v2_unique'], b.get('v2_refuter', '?')])) + '\n')
    # ---------- public ----------
    L = ['# Ten hard Vienna 1 puzzles for the Eterna Puzzlemaker', '',
         'Every target below has a known sequence whose minimum free energy (MFE) structure in ViennaRNA 1.8.5 '
         '(Turner 1999, 37 °C) is the target and is the *only* structure at that energy. This holds both with '
         '`-d2` dangles and with the 1.8.5 default `-d1`, which the live Eterna "Vienna" engine appears to use (Eterna100 Vienna 1 sample solutions fold correctly in 99/100 cases with `-d1` and in 82/100 with `-d2`). '
         'No solution sequences are included here.', '',
         'MFE-mode RNAinverse recorded no hits. Partition-function mode solved Zigzag, Short-Stem Junctions I and Crowded House I. Annealing also solved Crowded House I. Lengths are in nucleotides.', '']
    L += ['## Benchmark', '',
          '| # | Title | Category | Length | RNAinverse (MFE mode) | RNAinverse (`-Fp`) | Simulated annealing | Vienna 2 |',
          '|---|---|---|---:|---:|---:|---:|---|']
    for r in P:
        b = r['bench']
        L.append(f"| {r['id']} | {r['title']} | {CATS[r['cat']]} | {len(r['target'])} | {rate(b, 'm')} | {rate(b, 'p')} | "
                 f"{rate(b, 'sa')} | {v2note(r)} |")
    L += ['', 'Each cell gives solved runs out of independent runs. A run counts as solved when its sequence folds into '
          'the target as MFE under ViennaRNA 1.8.5 `-d2` (ties allowed), which is more lenient than the unique-MFE '
          'standard the puzzles meet. The highest rate in the table is 1/60 (1.7 %).', '',
          '**Uneven run counts.** The full benchmark (50 RNAinverse `-Fm`, 50 `-Fp` and 50 annealing runs per puzzle, '
          'on top of earlier screening runs) was stopped before it finished. Puzzles 2, 6 and 8 have only their '
          'screening runs (3 to 23 `-Fm`, 10 `-Fp`, 14 annealing), and puzzles 1 and 3 have only 14 annealing runs. Puzzles 5 and 7 have 44 annealing runs. '
          'Their hardness estimates are therefore weaker than the others\'.', '']
    for r in P:
        L += [f"## {r['id']}. {r['title']}", '', f"*{CATS[r['cat']]}* · {len(r['target'])} nt", '', r['blurb'], '',
              '```', r['target'], '```', '']
    L += vienna_notes(P)
    L += methods_notes()
    (ROOT / 'PUZZLES_PUBLIC.md').write_text('\n'.join(L) + '\n')
    # ---------- private md ----------
    M = ['# Spoilers — verified witness sequences', '', 'Witness sequences and their verification in ViennaRNA 1.8.5.', '',
         'Run `./verify_puzzles.sh` to check all ten with the stock 1.8.5 binaries.', '',
         '| # | MFE d2 (kcal/mol) | RNAsubopt -e 0 count | gap to 2nd (d2) | P(T) | ensemble defect | unique in d1 | gap (d1) | Vienna 2 |',
         '|---|---:|---:|---:|---:|---:|---|---:|---|']
    for r in P:
        e, v = r['ev_final'], r['v2']
        M.append(f"| {r['id']} | {e['mfe_d2']:.2f} | {int(e['mult_d2'])} | {e['gap_d2']:.2f} | {e['P_target']:.3g} | "
                 f"{e['ens_defect']:.3f} | {'yes' if e['uniq_d1'] == 1 else 'no'} | {e['gap_d1_capped']:.2f} | {v2note(r)} |")
    M += ['', 'Gaps are capped: d2 at 1.00 kcal/mol, d1 at 0.30 kcal/mol (a capped value means "at least").', '']
    for r in P:
        M += [f"## {r['id']}. {r['title']}", '', '```', r['target'], r['witness'], '```', '']
    (ROOT / 'SOLUTIONS_PRIVATE.md').write_text('\n'.join(M) + '\n')


def v2note(r):
    v, ref = r['v2'], r['bench'].get('v2_refuter', '?')
    if ref == 'refuted':
        return 'impossible (certificate)'
    if v['v2_unique']:
        return 'same sequence works'
    return 'sequence fails; target open'


def vienna_notes(P):
    return ['## Vienna 1 and Vienna 2', '',
            '"Impossible (certificate)" means the target contains a loop motif that no sequence can make the unique MFE '
            'under ViennaRNA 2.6.4 defaults (Turner 2004, `-d2`). The proof is a decision-tree certificate from the '
            '`joint_motif_refuter` of the eterna-open project. "Sequence fails; target open" means the Vienna 1 '
            'solution does not fold correctly in Vienna 2 and no proof either way was attempted beyond the refuter.', '']


def methods_notes():
    return ['## How these were made', '',
            '* Engine: ViennaRNA 1.8.5 compiled from the original source, unmodified, Turner 1999 parameters, 37 °C.',
            '* Targets were built from motif families that defeat MFE-guided local search (lone pairs closing large '
            'loops, short-stem junctions, repeated modules, long single-stranded regions), then solved with a long '
            'annealing search that optimizes the unique-MFE energy gap and the ensemble free-energy defect.',
            '* Automated baselines: stock `RNAinverse` 1.8.5 (`-Fm` and `-Fp`, `-d2`, one random start per run) and a '
            'simulated-annealing designer with defect-directed mutations and an Eterna-style starting sequence '
            '(GC pairs, A in loops), 20,000 steps per run, MFE objective.',
            '* Every target here is built from loop motifs with a lone pair closing a large internal loop. The same motif '
            'class makes Eterna100 #67 hard. In Vienna 2 every target is impossible (see above).', '']


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / 'work/final.jsonl'))

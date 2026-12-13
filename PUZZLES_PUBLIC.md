# Ten hard Vienna 1 puzzles for the Eterna Puzzlemaker

Every target below has a known sequence whose minimum free energy (MFE) structure in ViennaRNA 1.8.5 (Turner 1999, 37 °C) is the target and is the *only* structure at that energy. This holds both with `-d2` dangles and with the 1.8.5 default `-d1`, which the live Eterna "Vienna" engine appears to use (Eterna100 Vienna 1 sample solutions fold correctly in 99/100 cases with `-d1` and in 82/100 with `-d2`). No solution sequences are included here.

MFE-mode RNAinverse recorded no hits. Partition-function mode solved Zigzag, Short-Stem Junctions I and Crowded House I. Annealing also solved Crowded House I. Lengths are in nucleotides.

## Benchmark

| # | Title | Category | Length | RNAinverse (MFE mode) | RNAinverse (`-Fp`) | Simulated annealing | Vienna 2 |
|---|---|---|---:|---:|---:|---:|---|
| 1 | Knife Edge I | Razor's edge | 157 | 0/53 | 0/60 | 0/14 | impossible (certificate) |
| 2 | Knife Edge II | Razor's edge | 162 | 0/3 | 0/10 | 0/14 | impossible (certificate) |
| 3 | Vienna 1 Only: Zigzag | Vienna 1 only | 161 | 0/53 | 1/60 | 0/14 | impossible (certificate) |
| 4 | Vienna 1 Only: Four Rings | Vienna 1 only | 160 | 0/53 | 0/60 | 0/54 | impossible (certificate) |
| 5 | Register Shift I | Symmetry trap | 118 | 0/53 | 0/60 | 0/44 | impossible (certificate) |
| 6 | Register Shift II | Symmetry trap | 115 | 0/23 | 0/10 | 0/14 | impossible (certificate) |
| 7 | Short-Stem Junctions I | Junction trap | 180 | 0/53 | 1/60 | 0/44 | impossible (certificate) |
| 8 | Short-Stem Junctions II | Junction trap | 178 | 0/3 | 0/10 | 0/14 | impossible (certificate) |
| 9 | Crowded House I | Crowded landscape | 134 | 0/53 | 1/60 | 1/70 | impossible (certificate) |
| 10 | Crowded House II | Crowded landscape | 170 | 0/53 | 0/60 | 0/70 | impossible (certificate) |

Each cell gives solved runs out of independent runs. A run counts as solved when its sequence folds into the target as MFE under ViennaRNA 1.8.5 `-d2` (ties allowed), which is more lenient than the unique-MFE standard the puzzles meet. The highest rate in the table is 1/60 (1.7 %).

**Uneven run counts.** The full benchmark (50 RNAinverse `-Fm`, 50 `-Fp` and 50 annealing runs per puzzle, on top of earlier screening runs) was stopped before it finished. Puzzles 2, 6 and 8 have only their screening runs (3 to 23 `-Fm`, 10 `-Fp`, 14 annealing), and puzzles 1 and 3 have only 14 annealing runs. Puzzles 5 and 7 have 44 annealing runs. Their hardness estimates are therefore weaker than the others'.

## 1. Knife Edge I

*Razor's edge* · 157 nt

Four single base pairs, each closing a large internal loop around a short helix. Every loop geometry sits one step inside the region where such a lone pair can still be the MFE in Vienna 1. Most sequences lose the lone pair to an open loop.

```
..(.........(((((.....))))).........).....(........((((.....))))........).....(........(((((....)))))........).....(.........(((((......))))).........)......
```

## 2. Knife Edge II

*Razor's edge* · 162 nt

A second set of four lone-pair loops with different stem and hairpin sizes. Small changes to the loop sequences decide whether each lone pair survives.

```
..(.........(((((.....))))).........).....(.........(((((......))))).........)......(.........((((....)))).........)......(........((((.....))))........).........
```

## 3. Vienna 1 Only: Zigzag

*Vienna 1 only* · 161 nt

Three lone-pair loops and a helix interrupted by alternating single-nucleotide bulges. Both motifs are certified impossible in Vienna 2, so this target can only be solved in Vienna 1.

```
...(.........(((((......))))).........)........(.......(((((.....))))).......).......(((((((.(((((.....))).)))))))))......(.........(((((.....))))).........)....
```

## 4. Vienna 1 Only: Four Rings

*Vienna 1 only* · 160 nt

Four lone-pair loops in a row. Each one is a motif that no sequence can stabilise in Vienna 2 (Turner 2004), yet the whole chain has a unique MFE solution in Vienna 1.

```
...(..........((((....))))..........).......(.......(((((......))))).......)........(.......(((((....))))).......).......(.........(((((....))))).........).....
```

## 5. Register Shift I

*Symmetry trap* · 118 nt

Three nearly identical lone-pair modules whose loops differ by one or two nucleotides. Copies of a good module like to pair with the wrong neighbour, so the symmetry must be broken.

```
..(..........((((....))))..........)......(.........((((....)))).........).....(.......((((....)))).......)...........
```

## 6. Register Shift II

*Symmetry trap* · 115 nt

Another three-module ladder built from near-copies of the same loop motif. Solvers that reuse one module design for all three fall into shifted pairings.

```
..(..........(((((....)))))..........)....(.........(((((....))))).........)....(.......(((((....))))).......).....
```

## 7. Short-Stem Junctions I

*Junction trap* · 180 nt

Two multiloops closed by two- and three-pair stems, with short arms, next to two lone-pair loops. The junctions only stay closed with the right closing pairs and terminal mismatches.

```
..(((.....(((....))).((....))...((....)).))).......(.........(((((.....))))).........)......((.....((....)).((....))(((....))).....)).......(........((((....))))........)..........
```

## 8. Short-Stem Junctions II

*Junction trap* · 178 nt

Two compact multiloops at either end with lone-pair loops between them. Each junction has stems of two to three pairs and almost no unpaired linker.

```
..((((((...)))...((....))(((....))).))).......(........((((....))))........)......(.........(((((.....))))).........)......((.((....))..((....)).(((...)))..((....)).....)).......
```

## 9. Crowded House I

*Crowded landscape* · 134 nt

A junction module packed between two lone-pair loops. Many rival folds lie within a fraction of a kcal/mol, and greedy fixes for one module break another.

```
...(.......((((....)))).......)......((...((....))..(......((((....)))).....).....((....)).))......(........((((....))))........).....
```

## 10. Crowded House II

*Crowded landscape* · 170 nt

Three lone-pair loops and a short-stem junction over 170 nucleotides. The energy landscape is crowded with near-degenerate alternatives.

```
...(.......((((.....)))).......)........(.......((((......)))).......)......((...((....))..(......((((....)))).....).....((....)).))......(.......((((....)))).......)....
```

## Vienna 1 and Vienna 2

"Impossible (certificate)" means the target contains a loop motif that no sequence can make the unique MFE under ViennaRNA 2.6.4 defaults (Turner 2004, `-d2`). The proof is a decision-tree certificate from the `joint_motif_refuter` of the eterna-open project. "Sequence fails; target open" means the Vienna 1 solution does not fold correctly in Vienna 2 and no proof either way was attempted beyond the refuter.

## How these were made

* Engine: ViennaRNA 1.8.5 compiled from the original source, unmodified, Turner 1999 parameters, 37 °C.
* Targets were built from motif families that defeat MFE-guided local search (lone pairs closing large loops, short-stem junctions, repeated modules, long single-stranded regions), then solved with a long annealing search that optimizes the unique-MFE energy gap and the ensemble free-energy defect.
* Automated baselines: stock `RNAinverse` 1.8.5 (`-Fm` and `-Fp`, `-d2`, one random start per run) and a simulated-annealing designer with defect-directed mutations and an Eterna-style starting sequence (GC pairs, A in loops), 20,000 steps per run, MFE objective.
* Every target here is built from loop motifs with a lone pair closing a large internal loop. The same motif class makes Eterna100 #67 hard. In Vienna 2 every target is impossible (see above).

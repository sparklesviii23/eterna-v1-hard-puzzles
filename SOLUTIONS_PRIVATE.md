# Spoilers — verified witness sequences

Witness sequences and their verification in ViennaRNA 1.8.5.

Run `./verify_puzzles.sh` to check all ten with the stock 1.8.5 binaries.

| # | MFE d2 (kcal/mol) | RNAsubopt -e 0 count | gap to 2nd (d2) | P(T) | ensemble defect | unique in d1 | gap (d1) | Vienna 2 |
|---|---:|---:|---:|---:|---:|---|---:|---|
| 1 | -29.12 | 1 | 0.07 | 7.69e-05 | 0.157 | yes | 0.07 | impossible (certificate) |
| 2 | -22.70 | 1 | 0.07 | 3.98e-05 | 0.167 | yes | 0.07 | impossible (certificate) |
| 3 | -32.58 | 1 | 0.07 | 0.000201 | 0.153 | yes | 0.07 | impossible (certificate) |
| 4 | -32.90 | 1 | 0.05 | 0.000169 | 0.104 | yes | 0.05 | impossible (certificate) |
| 5 | -20.76 | 1 | 0.05 | 0.000381 | 0.135 | yes | 0.05 | impossible (certificate) |
| 6 | -32.06 | 1 | 0.05 | 0.00369 | 0.136 | yes | 0.05 | impossible (certificate) |
| 7 | -45.36 | 1 | 0.17 | 0.000744 | 0.142 | yes | 0.10 | impossible (certificate) |
| 8 | -38.06 | 1 | 0.17 | 0.00106 | 0.154 | yes | 0.17 | impossible (certificate) |
| 9 | -32.83 | 1 | 0.14 | 0.000809 | 0.140 | yes | 0.14 | impossible (certificate) |
| 10 | -35.32 | 1 | 0.04 | 0.0027 | 0.103 | yes | 0.04 | impossible (certificate) |

Gaps are capped: d2 at 1.00 kcal/mol, d1 at 0.30 kcal/mol (a capped value means "at least").

## 1. Knife Edge I

```
..(.........(((((.....))))).........).....(........((((.....))))........).....(........(((((....)))))........).....(.........(((((......))))).........)......
CAGAACAAGACUACGGGGACAGCCCGUUAAAAACAGCAAGCAGGAAGACAUACCCAUCGAGGGUUACAGAUACACAAAGGAGAACAUGGGCCGCAAGGCCUUCAAACAACAAAUAGGAAGGAAAUAGGCUAUGAUAGGCCUUAACAAGAACAACACA
```

## 2. Knife Edge II

```
..(.........(((((.....))))).........).....(.........(((((......))))).........)......(.........((((....)))).........)......(........((((.....))))........).........
UAGGAUAAAGAUGGGUGUAGAACACCUUAAACAAAACAAGAAGGAGGAAGAUAGCAUAAACAGAUGCUUAAGAGAUACAGGAGAGGAUAAUAAUACCCGAAAGGGUUUGCAAUUACAGAAAACGAAUACAUGCGCGGAGAGCGUUACAAGAAGGAUACAGUU
```

## 3. Vienna 1 Only: Zigzag

```
...(.........(((((......))))).........)........(.......(((((.....))))).......).......(((((((.(((((.....))).)))))))))......(.........(((((.....))))).........)....
UAAGGACAAAGAUAGAUCAAGAGCGAUCUUUAUACAUACAUUUAAAAGGAAUAAUACCCGACCAUCGGGUUAACGAACAGGAAUACCAUAUCAGGGCAGAAUGUGCACCGGUAUGGAUACUAGACAUAAAAUAGCGGACAUCCCGCUUUACUACAGCAAAC
```

## 4. Vienna 1 Only: Four Rings

```
...(..........((((....))))..........).......(.......(((((......))))).......)........(.......(((((....))))).......).......(.........(((((....))))).........).....
CACGACAGAACGAUAGCCGAAAGGUUUACAAAUACGCAGAACGAGAUAAAAUCCCACAUAAACGUGGGUACACAGCAAAGAAGAGGAAAAAUAGGCCGUGAGGCCUUUACACACAGAAAAAGGAAGAAAAUAUGCCGCAAGGUAUUAAAAACAACACACU
```

## 5. Register Shift I

```
..(..........((((....))))..........)......(.........((((....)))).........).....(.......((((....)))).......)...........
ACGAACAGAAAAUAGGCGUAAGCCUUGACAUACAGCAAAAGAGGACAUACAUGGGUGAGAGCCUUUAACAACACACACACAACACAUAGCCUUCGGGCUUAGAUAGGGGAGGAAGAAA
```

## 6. Register Shift II

```
..(..........(((((....)))))..........)....(.........(((((....))))).........)....(.......(((((....))))).......).....
ACGAAAUAACAAUACCGGGUGACCGGUUCAUACUACGCAAAAGAAAAUGAAUACACGGGGACGUGUUUAAAUAAGCACAAGGAUCUCUCCCCCGAGAGGGGGUACUAUACAAACA
```

## 7. Short-Stem Junctions I

```
..(((.....(((....))).((....))...((....)).))).......(.........(((((.....))))).........)......((.....((....)).((....))(((....))).....)).......(........((((....))))........)..........
AACGCGAAAGGAGGUGACUCGGGGAAACCAGGCCGUGAGGAGCGAAAGAACGAGAAAGAUUGUGCGUUGAACGCAUUGAGAAAAGCAACAAAGGAUAAACAGAAAUGACGGUGACGGCCGGAAGGCAAGGACCAUAAGAAGGGAGAAAUACUGGAGACGGUUAUAAACACAUGAAACAGA
```

## 8. Short-Stem Junctions II

```
..((((((...)))...((....))(((....))).))).......(........((((....))))........)......(.........(((((.....))))).........)......((.((....))..((....)).(((...)))..((....)).....)).......
ACCCGGCCAUUGGCAUAGCGAAAGCCGCGAAAGUGACGGACUACGAGAUCUAAAUACCCAGAAGGGUUACAACAGCAAAAACGAACAAAUAUAGUGUGAAAAACACUUAAACAAAGCAGCACAGGACAGAAAUGAAGGGCAACCAGGGCACCCCACCGGAGACGACAUACCACUAUUC
```

## 9. Crowded House I

```
...(.......((((....)))).......)......((...((....))..(......((((....)))).....).....((....)).))......(........((((....))))........).....
UACGGAGGAGAACGGGGGACCGUGACAUUACAAAGACGGACACCGAAAGGACGAAAAGUGCCCUAACGGGUUUAAGCAGCAAGGGAGACCACCAGAAAAGGAGAGGAUACAGGAGACUGUUAAGGAUACAAAGG
```

## 10. Crowded House II

```
...(.......((((.....)))).......)........(.......((((......)))).......)......((...((....))..(......((((....)))).....).....((....)).))......(.......((((....)))).......)....
GACGGAAAGAGGCCCGACAAGGGUAGAAAUACAAGACAGAGGAAAGAAACGCAAGACAGCGUGAAGAGACAUAGAAGCAUAGGGGAACCGAGGAACAUGUCCGAGAGGAUUAAAACAAACAGCGGAAGCAGCAAGAAAGGAGAAAUGCCGGGGACGGUUAGAGAACAAGC
```

# Ten hard Vienna 1 RNA inverse-folding benchmarks

**Pomirleanu Vlad-Andrei** · [Public puzzles](PUZZLES_PUBLIC.md) · [Manuscript](paper/main.pdf)

Each target has a unique minimum free energy (MFE) witness in ViennaRNA 1.8.5 under both `-d1` and `-d2`. Under ViennaRNA 2.6.4 with Turner 2004 and `-d2`, a motif certificate excludes a unique minimum for every sequence. These are computational results for the stated models.

Start with [the spoiler-free target sheet](PUZZLES_PUBLIC.md). Its table reports hits over trials, including ties. Screening and later batches have unequal sizes. No trials were discarded to balance the table.

## Spoilers and evidence

The historical filenames contain PRIVATE. The files are public and reveal solutions.

- [Witnesses and metrics](SOLUTIONS_PRIVATE.md) and [machine-readable TSV](SOLUTIONS_PRIVATE.tsv)
- [Recorded trials and search data](work/) including [final records](work/final.jsonl)
- [Decision trees, motif tables and independent checks](work/certificates/) organized by puzzle ID

## Replay the stock checks

Use Bash, make, a C compiler and standard Unix utilities. From a fresh checkout on macOS, compare the output of `shasum -a 256 third_party/dl/ViennaRNA-1.8.5.tar.gz` with the digest below.
ViennaRNA 1.8.5 is built from the original source (`third_party/dl/ViennaRNA-1.8.5.tar.gz`, SHA-256
`f4e2d94beaf77165e8321758e4ab0ad1c5d49879cefa12e48b07d09ed2d0ecf9`) without changes. On a current macOS compiler:

```
cd third_party && tar xzf dl/ViennaRNA-1.8.5.tar.gz && cd ViennaRNA-1.8.5
./configure --without-perl --without-forester --without-kinfold --without-svm --disable-openmp \
  CFLAGS="-O2 -std=gnu89 -Wno-implicit-function-declaration -Wno-int-conversion -Wno-return-type -Wno-error"
make
cd ../..
bash verify_puzzles.sh
```

The expected result is `puzzles: 10  failed: 0` and exit status 0. For a separate build, set `V1BIN` to the repository-relative directory containing RNAfold, RNAsubopt and RNAeval. To check a different table, pass its repository-relative path as the first argument.

The verifier tests the fold and uniqueness with double dangles. It then enumerates all possible single-dangle rivals and scores them again. The manuscript gives the proof. The search-only capped routine is never linked into these executables.

## Replay the Vienna 2 certificates

Use [eterna-open](https://doi.org/10.5281/zenodo.24992959) and a Python environment with ViennaRNA 2.6.4. This DOI identifies the external proof software and study. It does not identify this collection. Set `ETERNA_OPEN` to the absolute path of that checkout.

```sh
bash tools/check_trees.sh
```

The script recreates each target input from the TSV and refreshes the checker outputs. Each directory maps a target to local motif IDs in `structures.tsv`. Find each tree under `certs/` and the corresponding maximum energy difference in `check.tsv`. Generation used `joint_motif_refuter TARGET -o OUTDIR -t 1` with each dot-bracket string in place of TARGET.

## Construction and manuscript

The Python scripts in [tools](tools/) document search, screening and aggregation. To build the optional search executable after the stock build, run

```sh
D=third_party/ViennaRNA-1.8.5
cc -I"$D" -I"$D/H" -I"$D/lib" -O2 tools/v1tool.c tools/subopt_capped.c "$D/lib/libRNA.a" -lm -o tools/v1tool
```

The benchmark scripts use the external checkout for the refuter, Eterna100 data and Vienna 2 executables. Historical search logs are included for audit. Random starts and timing can change in a new search.

Run `python3 tools/provenance.py` from the repository root to check the manuscript against the records. Build the PDF with `(cd paper && tectonic main.tex)`.

## Citation

> Pomirleanu Vlad-Andrei. Ten Hard Vienna 1 RNA Inverse-Folding Benchmarks: Unique-MFE Witnesses Under Turner 1999 With Certified Turner 2004 Impossibility. https://github.com/sparklesviii23/eterna-v1-hard-puzzles

See [CITATION.cff](CITATION.cff) for citation metadata. Original code is MIT licensed. The manuscript and puzzle data use CC BY 4.0. ViennaRNA and the derived search routine retain [separate terms](third_party/COPYING). See [LICENSE](LICENSE).

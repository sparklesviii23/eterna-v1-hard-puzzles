"""Audit printed numeric literals and compare complete records in puzzle order."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

if not __debug__:
    sys.exit("Run without -O to enable all checks.")

root = Path(__file__).resolve().parents[1]
tex = (root / "paper/main.tex").read_text()
sources = [root / p for p in ("PUZZLES_PUBLIC.md", "SOLUTIONS_PRIVATE.md",
           "SOLUTIONS_PRIVATE.tsv", "README.md", "verify_puzzles.sh",
           "work/verification.log", "work/final.jsonl")]
sources.append(root / "work/release.log")
sources += sorted((root / "work/certificates").glob("*/check.tsv"))
# Keep signed energies, run fractions, versions, identifiers and hashes intact.
number = re.compile(r"[a-f0-9]{64}|10\.5281/zenodo\.\d+|\d+/\d+|\d{1,3}(?:,\d{3})+|(?<![A-Za-z])-?\d+(?:\.\d+)*(?:e[+-]?\d+)?|\d+")
index = {}
for path in sources:
    for line, text in enumerate(path.read_text().splitlines(), 1):
        for value in number.findall(text):
            index.setdefault(value, f"{path.relative_to(root)}:{line}")
count = 0
for line, text in enumerate(tex.splitlines(), 1):
    if text.startswith(r"\gapplot{"):
        text = text.replace("/", " ").replace(",", " ")
    for value in number.findall(text):
        assert value in index, (line, value)
        if "--verbose" in sys.argv:
            print(f"main.tex:{line} {value} <- {index[value]}")
        count += 1

archive = root / "third_party/dl/ViennaRNA-1.8.5.tar.gz"
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
assert digest in tex and digest in sources[3].read_text()
rows = list(csv.DictReader(sources[2].read_text().splitlines(), delimiter="\t"))
records = list(map(json.loads, sources[6].read_text().splitlines()))
checks = sources[5].read_text().splitlines()[1:-1]
targets = re.findall(r"^([().]+)\\\\\n([().]+)\\par", tex, re.M)
assert len(rows) == len(records) == len(checks) == len(targets) == 10
gaps = []
for n, (r, log, check, target) in enumerate(zip(rows, records, checks, targets), 1):
    i = str(n)
    assert r["id"] == i == str(log["id"])
    assert r["title"] == log["title"]
    assert r["target"] == log["target"] == "".join(target)
    assert r["target"] in sources[0].read_text()
    assert r["witness"] == log["witness"] and r["witness"] in sources[1].read_text()
    assert len(r["target"]) == len(r["witness"]) == int(r["length"])
    assert r["witness"] not in tex + sources[0].read_text()
    assert r"\target{%s}{%s}{%s}" % (i, r["title"], r["length"]) in tex
    hits = []
    for field, mode in zip(("inv_Fm_mfe", "inv_Fp_mfe", "sa_mfe"), ("m", "p", "sa")):
        b = log["bench"][mode]
        assert r[field] == f"{b['mfe']}/{b['n']}"
        hits.append(r[field])
    assert " & ".join([i, r["title"], r["length"], *hits, "Excluded"]) in tex
    assert " | ".join([i, r["title"], r["category"], r["length"], *hits]) in sources[0].read_text()
    d1 = check.split()[5]
    assert check.split() == [i, r["length"], r["mfe_d2"], "yes", "1", d1, "yes", "PASS"]
    assert float(d1) == log["ev_final"]["E_target_d1"]
    values = [i, r["mfe_d2"], d1, r["gap_d2"], r["gap_d1"], r["P_target"], r["ens_defect"]]
    cells = [r"\texttt{%s}" % v if "e" in v else f"${v}$" for v in values]
    assert " & ".join(cells) in tex, i
    gaps.append("/".join([i, r["gap_d2"], r["gap_d1"]]))
    assert log["bench"]["v2_refuter"] == r["v2_refuter"] == "refuted"
    folder = root / "work/certificates" / i
    assert (folder / "target.txt").read_text().split() == ["target", r["target"]]
    assert (folder / "check.log").read_text().endswith("ALL VALID\n")
    motifs = (folder / "structures.tsv").read_text().splitlines()[1].split()[3].split(",")
    results = list(csv.DictReader((folder / "check.tsv").read_text().splitlines(), delimiter="\t"))
    assert motifs and set(motifs) == {x["motif"] for x in results}
    best = min(results, key=lambda x: int(x["largest_value"]))
    fields = [i, best["motif"], best["leaves"], best["rivals"], "$" + best["largest_value"] + "$"]
    assert " & ".join(fields) in tex and int(best["largest_value"]) < 0
    for x in results:
        assert x["result"] == "ok" and int(x["largest_value"]) <= 0
        assert (folder / "certs" / (x["motif"] + ".tree")).is_file()
        if i == "1" and x["motif"] == "8":
            assert x["largest_value"] == "-20" and x["leaves"] == "1"
    if i in ("1", "5"):
        stack, arcs = [], []
        for pos, c in enumerate(r["target"], 1):
            if c == "(":
                stack.append(pos)
            elif c == ")":
                arcs.append(f"{stack.pop()}/{pos}")
        assert not stack
        assert "{"+r["title"]+"}{"+",".join(arcs)+"}" in (root / "paper/figures.sty").read_text()
assert r"\gapplot{" + ",".join(gaps) + "}" in tex
print(f"Verified {count} numeric literals, archive digest and {len(rows)} complete puzzle records.")

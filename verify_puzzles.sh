#!/usr/bin/env bash
# Verify all witnesses in SOLUTIONS_PRIVATE.tsv with stock, unmodified ViennaRNA 1.8.5
# (Turner 1999, 37 C).  Exit 0 only if every puzzle passes every check.
#
# Checks per puzzle
#   1. RNAfold -d2  MFE structure == target                          (spec: Vienna 1, -d2)
#   2. RNAsubopt -d2 -e 0: exactly one structure, and it is the target  (strict uniqueness)
#   3. RNAfold (default = -d1, what live Eterna "Vienna1" runs) MFE structure == target
#   4. -d1 uniqueness: every structure S with E_d1(S) <= E_d1(T) is enumerated by
#      RNAsubopt -d2 -e (E_d1(T) - MFE_d2 + 0.01), because all Turner 1999 dangles are <= 0 and
#      therefore E_d1(S) >= E_d2(S) for every S.  Each is re-scored with RNAeval -d1; no structure
#      other than the target may reach E_d1(T).
#
# ViennaRNA 1.8.5 binaries: $V1BIN, default third_party/ViennaRNA-1.8.5/Progs (build: see README).
set -u
cd "$(dirname "$0")"
V1BIN="${V1BIN:-third_party/ViennaRNA-1.8.5/Progs}"
TSV="${1:-SOLUTIONS_PRIVATE.tsv}"
for b in RNAfold RNAsubopt RNAeval; do
  [ -x "$V1BIN/$b" ] || { echo "missing $V1BIN/$b"; exit 2; }
done
"$V1BIN/RNAfold" -d2 -noPS < /dev/null > /dev/null 2>&1 || true
ver=$(strings "$V1BIN/RNAfold" | grep -m1 -E '^1\.8\.5$' || true)
[ "$ver" = "1.8.5" ] || echo "warning: could not confirm version string 1.8.5 in $V1BIN/RNAfold"

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
fail=0; n=0
printf '%-4s %-4s %-9s %-9s %-6s %-9s %-6s %s\n' id len E_d2 match_d2 mult E_d1 uniq_d1 result
while IFS=$'\t' read -r id title cat len target seq rest; do
  [ "$id" = "id" ] && continue
  n=$((n+1))
  ok=1
  [ "${#seq}" = "${#target}" ] || ok=0
  out=$(echo "$seq" | "$OLDPWD/$V1BIN/RNAfold" -d2 -noPS | tail -1)
  s2=${out%% *}; e2=$(echo "$out" | sed -E 's/.*\( *(-?[0-9.]+)\)$/\1/')
  [ "$s2" = "$target" ] && m2=yes || { m2=no; ok=0; }
  sub=$(echo "$seq" | "$OLDPWD/$V1BIN/RNAsubopt" -d2 -e 0 | tail -n +2)
  mult=$(echo "$sub" | grep -c '[().]')
  first=$(echo "$sub" | head -1 | awk '{print $1}')
  { [ "$mult" = 1 ] && [ "$first" = "$target" ]; } || ok=0
  out1=$(echo "$seq" | "$OLDPWD/$V1BIN/RNAfold" -noPS | tail -1)
  s1=${out1%% *}; e1=$(echo "$out1" | sed -E 's/.*\( *(-?[0-9.]+)\)$/\1/')
  u1=no
  if [ "$s1" = "$target" ]; then
    win=$(awk -v a="$e1" -v b="$e2" 'BEGIN{printf "%.2f", a-b+0.01}')
    echo "$seq" | "$OLDPWD/$V1BIN/RNAsubopt" -d2 -e "$win" | tail -n +2 | awk '{print $1}' > subs.txt
    awk -v s="$seq" '{print s; print $1}' subs.txt | "$OLDPWD/$V1BIN/RNAeval" -d1 > ev.txt
    rivals=$(paste - - < ev.txt | awk -v t="$target" -v e="$e1" '{st=$2; en=$NF; gsub(/[()]/,"",en); if (st!=t && en+0 <= e+0.005) c++} END{print c+0}')
    [ "$rivals" = 0 ] && u1=yes
  fi
  [ "$u1" = yes ] || ok=0
  [ $ok = 1 ] && r=PASS || { r=FAIL; fail=$((fail+1)); }
  printf '%-4s %-4s %-9s %-9s %-6s %-9s %-6s %s\n' "$id" "${#seq}" "$e2" "$m2" "$mult" "$e1" "$u1" "$r"
done < "$OLDPWD/$TSV"
echo "puzzles: $n  failed: $fail"
[ "$n" -eq 10 ] && [ "$fail" -eq 0 ]

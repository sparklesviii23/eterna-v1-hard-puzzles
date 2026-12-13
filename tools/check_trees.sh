#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
: "${ETERNA_OPEN:?Set ETERNA_OPEN to the absolute path of the eterna-open checkout}"
python3 -c 'import RNA; assert RNA.__version__ == "2.6.4", RNA.__version__'
while read -r id target; do
  dir="work/certificates/$id"
  printf 'target %s\n' "$target" > "$dir/target.txt"
  python3 -B "$ETERNA_OPEN/methods/joint_motif_refuter/check_certificates.py" \
      "$dir" "$dir/target.txt" -j 1 > "$dir/check.log"
  echo "$id $(tail -1 "$dir/check.log")"
  grep -qx 'ALL VALID' "$dir/check.log"
done < <(tail -n +2 SOLUTIONS_PRIVATE.tsv | cut -f1,5)

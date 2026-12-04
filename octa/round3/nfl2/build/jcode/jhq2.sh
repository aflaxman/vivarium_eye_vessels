#!/bin/bash
# The harness of the macula study (octa/macula/harness, unchanged; quick mode: AngioVue 3 mm, form VL, one acquisition, the
# network part) on the delivered refined prototype ("before"), on my builds with the bed by rule 3.6 ("now") and on a PROBE,
# no model: my build with no bed of the nerve fibre layer ("nobed"). One process at a time through the judge's lock; what is
# there is passed over. Everything is written under judge/work/harness.      jhq.sh SEED [SEED ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
H=$S/macula/harness
OUT=$J/work/harness
mkdir -p "$OUT"
for seed in "$@"; do
  for what in before now nobed; do
    case $what in
      before) prefix=$S/round3/combined/networks/eye${seed}_3mm_fovea;;
      now) prefix=$J/nets/nfl/${seed}_fovea3;;
      nobed) prefix=$J/nets/probe_no_bed0/${seed}_fovea3;;
    esac
    name=${what}_${seed}_s2
    if [ -f "$OUT/$name.md" ] || [ ! -f "${prefix}_segments.parquet" ]; then continue; fi
    waitload
    (cd "$H" && flock "$J/work/.lock" ./py.sh measure.py "$prefix" --quick --seeds 2 --out "$OUT" --name "$name") >> "$J/work/jhq.log" 2>&1
    echo "$(date -u +%H:%M:%S) exit $? $name load $(cut -d' ' -f1 /proc/loadavg)" >> "$J/work/jhq.log"
  done
done
echo "$(date -u +%H:%M:%S) harness queue (second acquisition, noise seed 2) done: $*" >> "$J/work/jhq.log"

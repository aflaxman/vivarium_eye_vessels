#!/bin/bash
# Q14: the harness of the macula study (octa/macula/harness, unchanged; quick mode: AngioVue 3 mm, the network part) on the mended
# bed (delivered bytes), eyes 6001 to 6004, noise seeds 1 and 2; and once on the first rebuild's network of eye 6001, to hold against
# the first judge's file of the same run. Its real values are numbers of the ROSE-1 training folders; no ROSE picture is opened here.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
H=$S/macula/harness
OUT=$J/work/harness
LOG=$J/work/q14.log
mkdir -p "$OUT"
one() { # name prefix [extra args]
  local name=$1 prefix=$2; shift 2
  if [ -f "$OUT/$name.md" ]; then return 0; fi
  waitload
  ( ulimit -v 3500000; cd "$H" && flock "$J/work/.lock" timeout 1200 ./py.sh measure.py "$prefix" --quick "$@" --out "$OUT" --name "$name" ) >> "$LOG" 2>&1
  echo "$(date -u +%H:%M:%S) exit $? $name load $(cut -d' ' -f1 /proc/loadavg)" >> "$LOG"
}
for e in 6001 6002 6003 6004; do
  one mended_$e $S/round3/nfl2/build/networks/eye${e}_3mm_fovea
  one mended_${e}_s2 $S/round3/nfl2/build/networks/eye${e}_3mm_fovea --seeds 2
done
one first_6001 $S/round3/nfl/build/networks/eye6001_3mm_fovea
echo "$(date -u +%H:%M:%S) Q14 done" >> "$LOG"

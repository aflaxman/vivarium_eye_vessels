#!/bin/bash
# q3.sh : experiments on the loops of the two deeper beds (eye 6001 dense, 6006 sparse; 4 mm about (0.5, 0); judge's part nasal), then the variant of v1 with longer strands through the renderer
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
say() { echo "$(date -u +%H:%M:%S) $*"; }
E0='{}'
E1='{"grow": {"icp": {"far": 0.95, "third": 0.55}, "dcp": {"far": 0.95}}}'
E2='{"grow": {"icp": {"far": 0.85, "third": 0.55, "branch_mean": 7.0, "drive": 0.50}, "dcp": {"far": 0.90, "third": 0.40, "drive": 0.39}}}'
for s in 6001 6006; do
  for v in 0 1 2; do
    eval P=\$E$v
    echo "== eye $s variant E$v $P"
    ./work/ex.sh $s e${v}_${s}m4 "$P" nasal 4.0 0.5 0.0
    ./py.sh work/show2.py work/r/e${v}_${s}m4.m.json | cut -c1-420
  done
done
say "EXPERIMENTS DONE"
./py.sh work/lookr.py render variant variant_longer_strands/networks/eye6001_3mm_fovea variant_longer_strands/networks/eye6002_3mm_fovea
./py.sh work/lookr.py measure variant
say "Q3 DONE"

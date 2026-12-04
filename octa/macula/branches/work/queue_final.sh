#!/bin/bash
# The closing queue of the design "branches": one process at a time, every step skipped when its result is there.
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/branches
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
B="./py.sh build_field.py $M/proto {seed} {cx} {cy} {side} {prefix}"
cd $H
say() { echo "$(date -u +%H:%M:%S) $*"; }
say "eye 6001: the full table with two acquisitions and the rule test"
[ -f $M/work/out/final_6001.json ] || ./py.sh measure.py $M/networks/eye6001_3mm_fovea --final --keep-pictures --name final_6001 --out $M/work/out --rules-builder "$B" 2>&1 | tail -3
for s in 6002 6003 6004; do
  say "eye $s: field and quick table"
  [ -f $M/networks/eye${s}_3mm_fovea_segments.parquet ] || ./py.sh build_field.py $M/proto $s 0 0 3 $M/networks/eye${s}_3mm_fovea 2>&1 | tail -1 | cut -c150-330
  [ -f $M/work/out/quick_$s.json ] || ./py.sh measure.py $M/networks/eye${s}_3mm_fovea --quick --name quick_$s --out $M/work/out 2>&1 | tail -1 | cut -c1-80
done
for s in 6101 6102; do
  say "eye $s (not tuned on): field, quick table, rule test"
  [ -f $M/work/nets/eye${s}_3mm_segments.parquet ] || ./py.sh build_field.py $M/proto $s 0 0 3 $M/work/nets/eye${s}_3mm 2>&1 | tail -1 | cut -c150-330
  [ -f $M/work/out/quick_$s.json ] || ./py.sh measure.py $M/work/nets/eye${s}_3mm --quick --name quick_$s --out $M/work/out 2>&1 | tail -1 | cut -c1-80
  [ -f $M/work/out/rules_$s.json ] || ./py.sh rules.py --builder "$B" --seed $s --work $M/work/rules_work --out $M/work/out/rules_$s.json 2>&1 | tail -9
done
say "eye 6001 as a 6 mm field, against the 3 mm field"
[ -f $M/work/nets/eye6001_6mm_segments.parquet ] || PYTHONHASHSEED=77 ./py.sh build_field.py $M/proto 6001 0 0 6 $M/work/nets/eye6001_6mm 2>&1 | tail -1 | cut -c150-330
[ -f $M/work/out/rules_6001_6mm.json ] || ./py.sh $M/work/code/compare_fields.py $M/networks/eye6001_3mm_fovea $M/work/nets/eye6001_6mm $M/work/out/rules_6001_6mm.json 2>&1 | tail -6
say "done"

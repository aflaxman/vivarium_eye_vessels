#!/bin/bash
# The delivered design (the defaults of proto/dissolve.py): networks, the harness's full table for eye 6001 with
# the rule test, quick tables with flow for eyes 6002 to 6004, the rule test on two eyes that no parameter was
# chosen on (6101, 6102), eye 6001 as a 6 mm field against its 3 mm field. One process at a time; a step whose
# result exists is not done again.
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
D=$O/macula/dissolve; H=$O/macula/harness
B="$D/py.sh $D/proto/build.py {seed} {cx} {cy} {side} {prefix}"
cd $D; mkdir -p networks final
say() { echo "$(date -u +%H:%M:%S) $*"; }
for seed in 6001 6002 6003 6004; do
  [ -f networks/eye${seed}_3mm_segments.parquet ] || { say "build $seed"; ./py.sh proto/build.py $seed 0 0 3 networks/eye${seed}_3mm > final/build_$seed.log 2>&1 || { say "build $seed failed"; exit 1; }; }
done
say "full table of eye 6001 (two acquisitions, both devices, VL and VLB, network, flow, rule test)"
[ -f final/dissolve_6001.json ] && grep -q '"rules"' final/dissolve_6001.json || (cd $H && ./py.sh measure.py $D/networks/eye6001_3mm --final --keep-pictures --name dissolve_6001 --out $D/final --rules-builder "$B") > final/dissolve_6001.log 2>&1 || say "full table failed"
for seed in 6002 6003 6004; do
  say "quick table with flow of eye $seed"
  [ -f final/dissolve_$seed.json ] || (cd $H && ./py.sh measure.py $D/networks/eye${seed}_3mm --devices angiovue_3mm --forms VL --name dissolve_$seed --out $D/final) > final/dissolve_$seed.log 2>&1 || say "table $seed failed"
done
for seed in 6101 6102; do
  say "rule test on eye $seed"
  [ -f final/rules_$seed.json ] || (cd $H && ./py.sh rules.py --builder "$B" --seed $seed --work $D/work/rules_work --out $D/final/rules_$seed.json) > final/rules_$seed.log 2>&1 || say "rule test $seed: a piece differs or the test failed (see final/rules_$seed.log)"
done
say "eye 6001 as a 6 mm field"
if [ ! -f final/six_mm_6001.json ]; then
  ./py.sh proto/build.py 6001 0 0 6 work/nets/eye6001_6mm > final/build_6001_6mm.log 2>&1 || say "6 mm build failed"
  cp work/nets/eye6001_6mm.build.json final/build_6001_6mm.json
  (cd $H && ./py.sh $D/work/compare_fields.py $D/networks/eye6001_3mm $D/work/nets/eye6001_6mm $D/final/six_mm_6001.json) > final/six_mm_6001.log 2>&1 || say "comparison failed"
  (cd $H && ./py.sh measure.py $D/work/nets/eye6001_6mm --no-pictures --no-flow --name dissolve_6001_6mm_network --out $D/final) >> final/six_mm_6001.log 2>&1
  rm -f work/nets/eye6001_6mm_nodes.parquet work/nets/eye6001_6mm_segments.parquet work/nets/eye6001_6mm.json work/nets/eye6001_6mm_layers.npz
fi
say "final finished"

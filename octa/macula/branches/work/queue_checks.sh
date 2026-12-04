#!/bin/bash
# After the closing queue: the picture of the network as specified for the sheet, the checks of the plan of six eyes, the sheets.
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/branches
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
while pgrep -f queue_final.sh > /dev/null; do sleep 5; done
say() { echo "$(date -u +%H:%M:%S) $*"; }
cd $H
say "the network as specified under the Triton preset (for the sheet)"
[ -f $M/work/out/spec_6001_triton.json ] || ./py.sh measure.py $M/work/nets/spec_eye6001_3mm --devices triton_3mm --forms VL --no-network --no-flow --keep-pictures --name spec_6001_triton --out $M/work/out 2>&1 | tail -1 | cut -c1-80
cd $M
for s in 6001 6002 6003 6004 6101 6102; do
  say "plan of eye $s"
  [ -f work/out/check_plan_$s.json ] || ./py.sh work/code/check_plan.py $s work/out/check_plan_$s.json sheets/plan_eye$s.png > work/out/check_plan_$s.log 2>&1
  tail -1 work/out/check_plan_$s.log
done
say "sheets"
PIC=work/out/pictures
./py.sh work/code/sheet.py sheets/final_eye6001.png "the network as specified (bed generator), eye 6001 (chain, Triton, VL)=$PIC/spec_eye6001_3mm__as_it_is__triton_3mm__VL__cv0.35__b0.5__s1.png" "design 'branches', final, eye 6001 (chain, Triton, VL)=$PIC/eye6001_3mm_fovea__as_it_is__triton_3mm__VL__cv0.35__b0.5__s1.png"
say "done"

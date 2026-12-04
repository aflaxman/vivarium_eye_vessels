#!/bin/bash
# Round 3: what do the stems do to the picture (probes), and shorter stems. Starts when q3 has finished.
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
D=$O/macula/dissolve; H=$O/macula/harness
cd $D
while ! grep -q "q3 finished" work/q3.log; do sleep 5; done
for probe in drawnlt20 drawnlt15; do
  echo "$(date -u +%H:%M:%S) probe $probe on r3_A_6001"
  [ -f work/out/r3_A_6001__$probe.json ] || (cd $H && ./py.sh measure.py $D/work/nets/r3_A_6001 --quick --probe $probe --name r3_A_6001__$probe --out $D/work/out) > work/out/r3_A_6001__$probe.log 2>&1
done
work/variant.sh r4_short 6001 --set cut_um=20 --set cut_inner_um=20 --set give_per_mm=2.4
work/variant.sh r4_tip07 6001 --set cut_um=20 --set cut_inner_um=20 --set tip_share=0.7
work/variant.sh r4_short_6002 6002 --set cut_um=20 --set cut_inner_um=20 --set give_per_mm=2.4
echo "$(date -u +%H:%M:%S) q4 finished"

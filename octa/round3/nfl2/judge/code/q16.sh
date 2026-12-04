#!/bin/bash
# Q16: (a) what rule 2.2 asks of the judging eyes (jm_expect.py, the first judge's, with the mended prototype's layer model);
# (b) the builder's claim about his step "wall in space alone" (build/work/steps/proto_2a_wall_in_space, copied to build/step2a):
#     two 3 mm fields against the bytes of the FIRST rebuild's delivered networks, and one disc field through jm_head.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q16.log
PROTO=nfl2 run $W/expect/expect_judging.json jm_expect.py $W/expect/expect_judging.json 6101 6102 6103 6104 6701 6702 6801 6802 6803 6804
F=$S/round3/nfl/build/networks
for e in 6001 6005; do
  if [ ! -s $W/step2a_bytes_$e.txt ]; then
    bld step2a $((e+11)) $e 3.0 ${e}_fovea3
    for s in _nodes.parquet _segments.parquet _layers.npz; do
      echo "$e $s mine $(md5sum < $N/step2a/${e}_fovea3$s | cut -d' ' -f1) first_rebuild_delivered $(md5sum < $F/eye${e}_3mm_fovea$s | cut -d' ' -f1)" >> $W/step2a_bytes_$e.txt
    done
    drop step2a/${e}_fovea3
  fi
done
if [ ! -s $W/head/step2a_6002_disc45.json ]; then
  bld step2a 4711 6002 4.5 6002_disc45 --centre 4.583872236645949 0.6728996794113589
  PROTO=step2a run $W/head/step2a_6002_disc45.json jm_head.py $N/step2a/6002_disc45 $W/head/step2a_6002_disc45.json
  drop step2a/6002_disc45
fi
echo "$(date -u +%H:%M:%S) Q16 done" >> $LOG

#!/bin/bash
# Queue 4: the final file of the engine copy. Self-test of my measures; the development eyes under the six final
# variants; off = pinned on three eyes; whole runs in fresh processes with another hash seed on two eyes.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
V="U S S0 Bm B0 Bs"
for seed in 6001 6002 6003 6004 6005 6006 6007 6008; do
  ./py.sh code/grow.py $seed $V --force > work/logs/queue4_grow_$seed.log 2>&1
  ./py.sh code/measure.py $seed $V --force > work/logs/queue4_measure_$seed.log 2>&1
  echo $seed done
done
./py.sh code/selftest.py > work/logs/selftest.log 2>&1; tail -1 work/logs/selftest.log
for seed in 6001 6002 11; do ./py.sh code/digest_eye.py $seed off; done
for seed in 6001 6005; do for v in S S0 Bm B0 Bs; do PYTHONHASHSEED=101 ./py.sh code/digest_eye.py $seed $v h101; done; done
./py.sh code/compare.py 6001__pin 6001__off 6002__pin 6002__off 11__pin 11__off 6001__study_ref40_f15_tm1_nt_hold 6001__S__h101 6002__study_ref40_f15_tm1_nt_hold 6002__S__snap   6001__S__snap 6001__S__h101 6001__S0__snap 6001__S0__h101 6001__Bm__snap 6001__Bm__h101 6001__B0__snap 6001__B0__h101 6001__Bs__snap 6001__Bs__h101   6005__S__snap 6005__S__h101 6005__S0__snap 6005__S0__h101 6005__Bm__snap 6005__Bm__h101 6005__B0__snap 6005__B0__h101 6005__Bs__snap 6005__Bs__h101 > work/identity_final.txt 2>&1
date -u

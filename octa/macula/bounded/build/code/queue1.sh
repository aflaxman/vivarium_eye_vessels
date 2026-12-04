#!/bin/bash
# Queue 1: the pinned engine on three eyes, and the study's copy with its best variant on one eye. One process at a time.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
for seed in 6001 6002 11; do ./pyp.sh code/digest_eye.py $seed pin; done
./pys.sh code/digest_eye.py 6001 study:ref40_f15_tm1_nt_hold
./pys.sh code/digest_eye.py 6002 study:ref40_f15_tm1_nt_hold
date -u

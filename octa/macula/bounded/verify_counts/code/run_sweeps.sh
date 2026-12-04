#!/bin/bash
# the per-sweep check of the bound on two eyes under the three bounded variants, one process after the other
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts
for s in 3002 2001; do for v in Bm B0 Bs; do PYTHONHASHSEED=1 nice -n 15 /opt/vev/bin/python code/vsweeps.py $s $v > /dev/null || echo "FAILED $s $v"; done; done
nice -n 15 /opt/vev/bin/python code/vterritories.py > work/territories.out 2>&1 || echo "territories FAILED"

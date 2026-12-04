#!/bin/bash
# Queue 5: THE JUDGING EYES, once, with the final rule: grown, closed under the six variants, measured; tables.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
V="U S S0 Bm B0 Bs"
for seed in 2001 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 101 102 103 104 105 106 107 108 0 7; do
  ./py.sh code/grow.py $seed $V --snap > work/logs/queue5_grow_$seed.log 2>&1
  ./py.sh code/measure.py $seed $V > work/logs/queue5_measure_$seed.log 2>&1
  echo $seed done $(date -u +%H:%M:%S)
done
./py.sh code/tables.py dev $V > work/logs/tables_dev.log 2>&1
./py.sh code/tables.py judge $V > work/logs/tables_judge.log 2>&1
./py.sh code/summary.py dev $V > tables/dev_summary.txt 2>&1
./py.sh code/summary.py judge $V > tables/judge_summary.txt 2>&1
date -u

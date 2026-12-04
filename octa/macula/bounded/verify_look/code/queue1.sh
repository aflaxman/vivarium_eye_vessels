#!/bin/bash
# Queue 1: grow the eyes (one process at a time).
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_look
cd $V; mkdir -p work/logs
say() { echo "$(date -u +%H:%M:%S) $*" >> work/logs/queue1.log; }
say "queue 1 starts (pid $$)"
for seed in 2004 3001 2002 2008 2009 2011 104 3002 3003 3004 3005 3006; do
  if [ $seed = 3001 ] || [ $seed = 3002 ]; then ./py.sh code/grow.py $seed --octa U,Bs >> work/logs/queue1.log 2>&1; else ./py.sh code/grow.py $seed >> work/logs/queue1.log 2>&1; fi
  say "grown $seed"
done
for seed in 101 102 103; do ./py.sh code/grow.py $seed U Bs >> work/logs/queue1.log 2>&1; say "grown $seed (U, Bs)"; done
./py.sh code/grow.py 2001 U Bs --octa U,Bs >> work/logs/queue1.log 2>&1; say "grown 2001 (U, Bs)"
say "queue 1 ended"

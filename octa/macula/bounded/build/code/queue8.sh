#!/bin/bash
# Queue 8: the same eye in two processes: a whole run of every eye under every bounded variant (and of the
# judging eyes under S and S0) in a fresh process with PYTHONHASHSEED 101, against the digest that the
# copy-and-close of code/grow.py wrote (another process, another hash seed).
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
gate() { while [ -f /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build/work/PAUSE ]; do sleep 2; done; }  # the queue waits here while work/PAUSE exists, so that one short process of mine can run between two of its own
for seed in 2001 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 101 102 103 104 105 106 107 108 0 7 6002 6003 6004 6006 6007 6008; do
  for v in Bm B0 Bs; do
    [ -f work/digests/${seed}__${v}__h101.json ] || { gate; PYTHONHASHSEED=101 ./py.sh code/digest_eye.py $seed $v h101 >> work/logs/queue8.log 2>&1; }
  done
done
echo "bounded done $(date -u +%H:%M:%S)"
for seed in 2001 2002 2003 2004 2005 2006 2007 2008 2009 2010 2011 2012 101 102 103 104 105 106 107 108 0 7; do
  for v in S S0; do
    [ -f work/digests/${seed}__${v}__h101.json ] || { gate; PYTHONHASHSEED=101 ./py.sh code/digest_eye.py $seed $v h101 >> work/logs/queue8.log 2>&1; }
  done
done
date -u

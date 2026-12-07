#!/bin/bash
# one process at a time, nice 15, two threads, memory limit, timeout per eye
A=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
cd /tmp
for e in 6006 6007 6008 6001 6002 6003 6004 6005; do
  ( ulimit -v 6000000; OMP_NUM_THREADS=2 PYTHONPATH=$A/three_d/exp1/src_octa/src timeout 300 nice -n 15 /opt/vev/bin/python -B $A/three_d/exp1/protocol/attack/truth_arrays.py $A/octa/round3/combined/networks/eye${e}_3mm_fovea $A/three_d/exp1/protocol/attack/truth_eye${e}.npz ) > $A/three_d/exp1/protocol/attack/truth_eye${e}.log 2>&1
  echo "eye $e exit $? $(date -u +%H:%M:%S)"
done

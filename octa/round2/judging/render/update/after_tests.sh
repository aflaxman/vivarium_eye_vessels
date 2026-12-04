#!/bin/bash
# After the last test of after_measures.sh: the cost of the forms in processor time (one process at a time).
cd "$(dirname "$0")"
while [ ! -e logs/test_update_final.done ]; do sleep 10; done
WAIT_MINUTES=2 ./run.sh cost_cpu cost_cpu.py

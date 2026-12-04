#!/bin/bash
# After the cost in processor time: the coordinator's test of 18:16 (the form "v"), one device after the other.
cd "$(dirname "$0")"
while [ ! -e logs/cost_cpu.done ]; do sleep 10; done
WAIT_MINUTES=2 ./run.sh v_form_angiovue_3mm test_v_form.py angiovue_3mm
WAIT_MINUTES=2 ./run.sh v_form_triton_3mm test_v_form.py triton_3mm
WAIT_MINUTES=1 ./run.sh v_form_table test_v_form.py table

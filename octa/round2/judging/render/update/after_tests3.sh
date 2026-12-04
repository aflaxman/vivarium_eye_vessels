#!/bin/bash
# After the pixel comparison: the coordinator's test of 18:16 (the form "v") on two eyes first, its table,
# the cost in processor time, then the other two eyes and the table again. One process at a time.
cd "$(dirname "$0")"
while [ ! -e logs/test_update_final.done ]; do sleep 10; done
WAIT_MINUTES=1 ./run.sh v_form_angiovue_3mm test_v_form.py angiovue_3mm eyes=6001,6002
WAIT_MINUTES=1 ./run.sh v_form_triton_3mm test_v_form.py triton_3mm eyes=6001,6002
WAIT_MINUTES=1 ./run.sh v_form_table test_v_form.py table
WAIT_MINUTES=1 ./run.sh cost_cpu cost_cpu.py
WAIT_MINUTES=1 ./run.sh v_form_angiovue_3mm test_v_form.py angiovue_3mm eyes=6003,6004
WAIT_MINUTES=1 ./run.sh v_form_triton_3mm test_v_form.py triton_3mm eyes=6003,6004
WAIT_MINUTES=1 ./run.sh v_form_table2 test_v_form.py table

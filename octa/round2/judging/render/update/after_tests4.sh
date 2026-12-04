#!/bin/bash
# The rest of the queue, reordered at 21:27: the course rule on the module in place, the form "v" on the Triton
# (two eyes), its table, the cost in processor time, then the other two eyes and the table again.
cd "$(dirname "$0")"
while [ -e logs/RUNNING ] && kill -0 "$(cat logs/RUNNING 2>/dev/null)" 2>/dev/null; do sleep 5; done
WAIT_MINUTES=1 ./run.sh test_course_rule test_course_rule.py
WAIT_MINUTES=1 ./run.sh v_form_triton_3mm test_v_form.py triton_3mm eyes=6001,6002
WAIT_MINUTES=1 ./run.sh v_form_table test_v_form.py table
WAIT_MINUTES=1 ./run.sh cost_cpu cost_cpu.py
WAIT_MINUTES=1 ./run.sh v_form_angiovue_3mm test_v_form.py angiovue_3mm eyes=6003,6004
WAIT_MINUTES=1 ./run.sh v_form_triton_3mm test_v_form.py triton_3mm eyes=6003,6004
WAIT_MINUTES=1 ./run.sh v_form_table2 test_v_form.py table

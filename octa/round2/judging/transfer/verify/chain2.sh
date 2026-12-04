#!/bin/bash
# Second chain, one process after the other: the error analysis again (faster neighbourhood test), the tables again
# (threshold tolerance stated in logits), a second training from scratch (the unsteady set), its comparison.
OCTA=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
V=$OCTA/round2/judging/transfer/verify
PY="nice -n 5 $OCTA/eval/venv/bin/python -I"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd $V
step() { echo "==== $(date -u +%H:%M:%S) start $1" >> logs/chain.log; shift; "$@"; echo "==== $(date -u +%H:%M:%S) exit $?" >> logs/chain.log; }
step "v8_wrong (second start)" $PY v8_wrong.py > logs/v8_wrong.log 2>&1
step "v1_tables (again)"  $PY v1_tables.py  > logs/v1_tables.log 2>&1
step "v7_summary (again)" $PY v7_summary.py > logs/v7_summary.log 2>&1
step "retrain lobules svc s0" $OCTA/eval/venv/bin/python -I retrain.py r2_lobules_loss_svc:octa500_3m:0 > logs/retrain2.out 2>&1
step "v3_compare" $PY v3_compare_retrained.py > logs/v3_compare.log 2>&1
echo "==== $(date -u +%H:%M:%S) chain 2 ended" >> logs/chain.log

#!/bin/bash
# Second queue of the verification (shadow copy only; one process at a time, one thread; every step skips what has a record):
#  A  one row of the null set trained again, from the set as made again by its script, and one of its few-label runs
#  B  the development mode run once on the earlier simulator's set under a new tag (kverify)
#  C  the described sequence with that set in the development tables
#  D  the test mode for the same tag: saved networks scored, not trained
#  E  the few-label step for the same tag on Giarratano
#  F  the described sequence again, and the pair kverify / nullcurves
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
V="$E/verify"; S="$V/shadow/eval"; PY="$E/venv/bin/python"; M="$PY -I $V/measured.py"
export OCTA_EVAL_ROOT="$V/shadow" OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$V/out/queue2"; L="$V/out/queue2"
cd /
while pgrep -f "verify/queue1.sh" > /dev/null; do sleep 5; done
echo "== $(date +%H:%M:%S) A: null row again (load $(cut -d' ' -f1 /proc/loadavg))"
if [ ! -f "$L/A.started" ]; then
  touch "$L/A.started"
  rm -f "$S/runs/sim__nullcurves__giarratano__unet__s0.json" "$S/weights/nullcurves__giarratano__unet__s0.pt" \
        "$S/runs/few__giarratano__unet__k1__d0__nullcurves.json" "$S/runs/few__giarratano__unet__k5__d2__nullcurves.json"
  if [ -f "$V/null_again/null_curves/meta.json" ]; then rm "$S/simsets/null_curves"; ln -s "$V/null_again/null_curves" "$S/simsets/null_curves"; fi
fi
ls -la "$S/simsets/" | grep null
$M "$L/A_run_all.log" $PY -I "$E/code/run_all.py" --only sim_null,few_null --budget-hours 0.5
echo "== $(date +%H:%M:%S) B: development mode on the earlier simulator's set, tag kverify"
$M "$L/B1_dev_giarratano.log" $PY -I "$E/code/evaluate_simulated.py" --set "$S/simsets/kreitner2024" --tag kverify --nets unet --dev --seeds 0,1 --tests giarratano
$M "$L/B2_dev_others.log" $PY -I "$E/code/evaluate_simulated.py" --set "$S/simsets/kreitner2024" --tag kverify --nets unet --dev --seeds 0 --tests rose1_svc,octa500_3m,rose1_dvc
echo "== $(date +%H:%M:%S) C: sequence with the new set in the development tables"
"$V/sequence.sh" shadow after_dev
echo "== $(date +%H:%M:%S) D: test mode for the same tag (saved networks)"
$M "$L/D_test_from_saved.log" $PY -I "$E/code/evaluate_simulated.py" --set "$S/simsets/kreitner2024" --tag kverify --nets unet --seeds 0 --tests giarratano,rose1_svc,octa500_3m,rose1_dvc
echo "== $(date +%H:%M:%S) E: few labels for the same tag, Giarratano"
$M "$L/E_few_labels.log" $PY -I "$E/code/evaluate_simulated.py" --set "$S/simsets/kreitner2024" --tag kverify --nets unet --few-labels --tests giarratano
echo "== $(date +%H:%M:%S) F: sequence again, with the pair"
$M "$L/F_report_pair.log" $PY -I "$E/code/report.py" --pair kverify nullcurves
"$V/sequence.sh" shadow after_test
echo "== $(date +%H:%M:%S) end of queue 2 (load $(cut -d' ' -f1 /proc/loadavg))"

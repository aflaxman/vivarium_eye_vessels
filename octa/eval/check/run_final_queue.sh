#!/bin/bash
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
PY=$S/venv/bin/python
cd /
export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
echo "== $(date +%H:%M:%S) regression after the fix of simset.py: the stored simulated-only run on Giarratano once more (seed 0, 2,000 steps)"
$PY -I $S/check/sim_seed_and_steps.py seed giarratano 0 2>&1 | grep -v "^[0-9:]* audit__"
$PY -I - <<PYEOF
import json
a=json.load(open("$S/check/out/extra_runs/audit__sim__kreitner__giarratano__unet__s0__steps2000.json")); b=json.load(open("$S/runs/sim__kreitner__giarratano__unet__s0.json"))
da={r["sid"]:r["dice"] for r in a["per_image"]}; db={r["sid"]:r["dice"] for r in b["per_image"]}
print("REGRESSION identical per image:", all(da[k]==db[k] for k in db), "threshold", a["threshold"], b["threshold"])
PYEOF
echo "== $(date +%H:%M:%S) ROSE-1 superficial: icon pixels and threshold"
$PY -I $S/check/rose_icon_effect.py 2>&1 | grep "AUDIT"
echo "== $(date +%H:%M:%S) FINAL QUEUE DONE"

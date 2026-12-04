#!/bin/bash
# After the fix of the line labels: meta.json, then every measure that reads labels/thin again, one
# process after the other. The measurements of before the fix are kept under out/before_fix/.
cd "$(dirname "$0")"
EVAL_PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
: > logs/chain_c.log
step() { echo "$(date +%T) $1 exit $2" >> logs/chain_c.log; }
/opt/vev/bin/python -I -B 13_update_meta.py > logs/13_update_meta.log 2>&1; step 13 $?
/opt/vev/bin/python -I -B 01_format.py > logs/01_format_after_fix.log 2>&1; step 01 $?
./02_harness_check.sh > logs/02_harness_check_after_fix.log 2>&1; step 02 $?
rm -f out/policies.json out/visibility.json out/look.json sheets/overlay_*.png
$EVAL_PY -I -B 04_policies.py > logs/04_policies_after_fix.log 2>&1; step 04 $?
$EVAL_PY -I -B 04b_ring_cover.py > logs/04b_ring_cover_after_fix.log 2>&1; step 04b $?
/opt/vev/bin/python -I -B 06_overlays.py > logs/06_overlays_after_fix.log 2>&1; step 06 $?
$EVAL_PY -I -B 10_sheets_beside_real.py > logs/10_sheets_after_fix.log 2>&1; step 10 $?
$EVAL_PY -I -B 09_look.py > logs/09_look_after_fix.log 2>&1; step 09 $?
$EVAL_PY -I -B 08_visibility.py > logs/08_visibility_after_fix.log 2>&1; step 08 $?
rm -f out/registration/mesh_physics_svc.json out/registration/units_export_svc.json out/registration/mesh_export_dvc.json out/registration/growth_physics_dvc.json
/opt/vev/bin/python -I -B 03_registration.py mesh_physics_svc units_export_svc mesh_export_dvc growth_physics_dvc > logs/03_registration_after_fix.log 2>&1; step 03 $?
/opt/vev/bin/python -I -B 03b_registration_table.py > logs/03b_after_fix.log 2>&1; step 03b $?

#!/bin/bash
# After fit_core.py (the look's CV and the overlap constant of the new forms): the numbers into the module, the
# white, the floor and the deep slab fitted again under them, the numbers into the module, then the measures,
# cost and tests (measure_all.sh, which ends with after_measures.sh). One process at a time.
cd "$(dirname "$0")"
PY="/opt/vev/bin/python -I -B"
$PY apply_fit.py > logs/apply_core.txt 2>&1 && $PY build_module.py >> logs/apply_core.txt 2>&1 || exit 1
for d in angiovue_3mm triton_3mm plex_3mm; do [ -e out/fit_vl_$d.json ] && mv out/fit_vl_$d.json out/fit_vl_${d}_third_at_start_values.json; done
./fit_all.sh
$PY apply_fit.py > logs/apply_fit.txt 2>&1 && $PY build_module.py >> logs/apply_fit.txt 2>&1 || exit 1
WAIT_MINUTES=3 ./run.sh test_v2_quick_final test_v2.py quick
./measure_all.sh

#!/bin/bash
# build, compare, measure, draw: one process after the other
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/lobules
cd $R/proto
echo "== $(date +%H:%M:%S) networks"
$R/py.sh make_networks.py $R/networks $R/work/n
echo "== $(date +%H:%M:%S) same place"
$R/py.sh same_place.py $R/networks/6001_fovea3mm $R/networks/6001_fovea6mm $R/work/same_6001.json
echo "== $(date +%H:%M:%S) measures"
$R/work/run_measures.sh
echo "== $(date +%H:%M:%S) reach"
$R/work/reach.sh
echo "== $(date +%H:%M:%S) sheets"
$R/py.sh make_sheets.py slabs $R/networks $R/sheets
$R/py.sh make_sheets.py lines $R/networks $R/sheets
$R/py.sh make_sheets.py rounds $R/work/look $R/networks/6001_fovea3mm $R/sheets/rounds_of_looking_6001.png
$R/py.sh measure_trace.py sheet $R/sheets/regions_6001_beside_tracings.png $R/networks/6001_fovea3mm
$R/py.sh measure_trace.py sheet $R/sheets/regions_6001_after_loss_beside_tracings.png $R/networks/6001_fovea3mm loss
echo "== $(date +%H:%M:%S) all done"

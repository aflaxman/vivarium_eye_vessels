#!/bin/bash
# after the coordinator's notes of 07:30 and 07:40: tracings of the development part only; the Triton cut; no motion lines
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/lobules
W=$R/work; N=$R/networks; U=$R/units_ref/networks
cd $R/units_ref
for s in 6002 6003 6004; do [ -f $U/${s}_fovea3mm.json ] || ./run.sh make_one.py $s 3.0 $U/${s}_fovea3mm > $W/units_${s}.txt 2>&1; done
cd $R/proto
echo "== $(date +%H:%M:%S) trace"
$R/py.sh measure_trace.py real $W/trace_real.json > $W/trace_real.txt 2>&1
$R/py.sh measure_trace.py network $W/trace_mine.json $N/6001_fovea3mm $N/6002_fovea3mm $N/6003_fovea3mm $N/6004_fovea3mm $N/6005_fovea3mm $N/6006_fovea3mm $N/6007_fovea3mm $N/6008_fovea3mm > $W/trace_mine.txt 2>&1
$R/py.sh measure_trace.py network $W/trace_units.json $U/6001_fovea3mm $U/6002_fovea3mm $U/6003_fovea3mm $U/6004_fovea3mm > $W/trace_units.txt 2>&1
echo "== $(date +%H:%M:%S) deep"
$R/py.sh measure_deep.py network $W/deep_mine.json $N/6001_fovea3mm $N/6002_fovea3mm $N/6003_fovea3mm $N/6004_fovea3mm $N/6005_fovea3mm $N/6006_fovea3mm $N/6007_fovea3mm $N/6008_fovea3mm > $W/deep_mine.txt 2>&1
$R/py.sh measure_deep.py network $W/deep_units.json $U/6001_fovea3mm $U/6002_fovea3mm $U/6003_fovea3mm $U/6004_fovea3mm > $W/deep_units.txt 2>&1
echo "== $(date +%H:%M:%S) sheets"
rm -f $R/sheets/slabs_*.png $R/sheets/rounds_of_looking_6001.png $R/sheets/regions_*.png
$R/py.sh make_sheets.py slabs $N $R/sheets
$R/py.sh make_sheets.py rounds $W/look $N/6001_fovea3mm $R/sheets/rounds_of_looking_6001.png
$R/py.sh measure_trace.py sheet $R/sheets/regions_6001_beside_tracings.png $N/6001_fovea3mm
$R/py.sh measure_trace.py sheet $R/sheets/regions_6001_after_loss_beside_tracings.png $N/6001_fovea3mm loss
$R/py.sh write_measured.py $W $N $U $R/measured.json > $W/table.txt 2>&1
echo "== $(date +%H:%M:%S) redo done"

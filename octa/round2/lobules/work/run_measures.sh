#!/bin/bash
# every measurement of the design, one process after the other; a result that is there is not made again
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/lobules
W=$R/work; N=$R/networks; U=$R/units_ref/networks
cd $R/proto
step() { echo "== $(date +%H:%M:%S) $1"; }
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  [ -f $W/m_${s}_m4.json ] || { step "graph $s"; $R/py.sh measure_graph.py $W/n/${s}_m4 $W/m_${s}_m4.json lobules > $W/m_${s}_m4.txt 2>&1; }
  [ -f $W/m_${s}_fovea.json ] || { step "graph fovea $s"; $R/py.sh measure_graph.py $N/${s}_fovea3mm $W/m_${s}_fovea.json lobules > $W/m_${s}_fovea.txt 2>&1; }
done
# round 1 units of the same eyes
cd $R/units_ref
for s in 6001 6002 6003 6004; do
  [ -f $U/${s}_fovea3mm.json ] || { step "units build $s"; ./run.sh make_one.py $s 3.0 $U/${s}_fovea3mm > $W/units_${s}.txt 2>&1; }
done
[ -f $U/6001_m4.json ] || { step "units build m4"; ./run.sh make_one.py 6001 4.0 $U/6001_m4 0.5 0.0 > $W/units_6001_m4.txt 2>&1; }
cd $R/proto
[ -f $W/m_units_6001_m4.json ] || { step "graph units"; $R/py.sh measure_graph.py $U/6001_m4 $W/m_units_6001_m4.json units > $W/m_units_6001_m4.txt 2>&1; }
[ -f $W/m_units_6001_fovea.json ] || { step "graph units fovea"; $R/py.sh measure_graph.py $U/6001_fovea3mm $W/m_units_6001_fovea.json units > $W/m_units_6001_fovea.txt 2>&1; }
# tracings
[ -f $W/trace_real.json ] || { step "trace real"; $R/py.sh measure_trace.py real $W/trace_real.json > $W/trace_real.txt 2>&1; }
[ -f $W/trace_mine.json ] || { step "trace mine"; $R/py.sh measure_trace.py network $W/trace_mine.json $N/6001_fovea3mm $N/6002_fovea3mm $N/6003_fovea3mm $N/6004_fovea3mm $N/6005_fovea3mm $N/6006_fovea3mm $N/6007_fovea3mm $N/6008_fovea3mm > $W/trace_mine.txt 2>&1; }
[ -f $W/trace_units.json ] || { step "trace units"; $R/py.sh measure_trace.py network $W/trace_units.json $U/6001_fovea3mm $U/6002_fovea3mm $U/6003_fovea3mm $U/6004_fovea3mm > $W/trace_units.txt 2>&1; }
# deep slabs
[ -f $W/deep_real.json ] || { step "deep real"; $R/py.sh measure_deep.py real $W/deep_real.json > $W/deep_real.txt 2>&1; }
[ -f $W/deep_mine.json ] || { step "deep mine"; $R/py.sh measure_deep.py network $W/deep_mine.json $N/6001_fovea3mm $N/6002_fovea3mm $N/6003_fovea3mm $N/6004_fovea3mm $N/6005_fovea3mm $N/6006_fovea3mm $N/6007_fovea3mm $N/6008_fovea3mm > $W/deep_mine.txt 2>&1; }
[ -f $W/deep_units.json ] || { step "deep units"; $R/py.sh measure_deep.py network $W/deep_units.json $U/6001_fovea3mm $U/6002_fovea3mm $U/6003_fovea3mm $U/6004_fovea3mm > $W/deep_units.txt 2>&1; }
step done

#!/bin/bash
# one device after the other, one process at a time; a device whose result file is complete is skipped by calibrate.py
cd "$(dirname "$0")/.."
for d in angiovue_3mm triton_3mm plex_3mm; do
  MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python -I -B calibrate.py $d >> work/calibrate_$d.log 2>&1 || echo "FAILED $d" >> work/calibration.failed
done
echo finished > work/calibration.done

#!/bin/bash
# every measurement of the part, one process after the other (resumable: finished pictures are skipped)
cd "$(dirname "$0")"
for job in "real giarratano" "rendered angiovue_3mm" "real triton_3mm" "rendered triton_3mm" "real plex_3mm" "rendered plex_3mm" "real rose1" "real cardiff"; do
  ./py.sh run_measure.py $job || echo "FAILED: $job"
done

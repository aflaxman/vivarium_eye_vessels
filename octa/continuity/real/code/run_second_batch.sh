#!/bin/bash
# beading of every measured picture, then the pairs, then the floor experiment; one process after the other
cd "$(dirname "$0")"
./py.sh test_cont_measures.py ../out/test_cont_measures.json | tail -1
for job in "real giarratano" "real triton_3mm" "real plex_3mm" "real rose1" "real cardiff" "rendered triton_3mm" "rendered plex_3mm" "rendered angiovue_3mm"; do
  ./py.sh run_beads.py $job || echo "FAILED beads: $job"
done
for job in "octagon" "cardiff" "rendered triton_3mm" "rendered plex_3mm" "rendered angiovue_3mm"; do
  ./py.sh run_pairs.py $job || echo "FAILED pairs: $job"
done
for device in triton_3mm plex_3mm angiovue_3mm; do
  ./py.sh floor_experiment.py fit $device && ./py.sh floor_experiment.py apply $device || echo "FAILED floor: $device"
done
./py.sh run_pairs.py aroma || echo "FAILED pairs: aroma"

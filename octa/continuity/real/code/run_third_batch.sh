#!/bin/bash
# after the second batch: the spread of the brightness of the lines (spread.py) for every measured picture,
# whole stretches with the error of registration taken out (pairs_local.py), floors and speckles of stated
# size on the chain's slabs (floor_experiment.py grid), the chain's counterparts of the real pairs
# (run_pairs_extra.py); one process after the other, the most needed first
cd "$(dirname "$0")"
./py.sh test_spread.py ../out/test_spread.json | tail -1
for job in "real giarratano" "real triton_3mm" "real plex_3mm" "real rose1" "real cardiff" "rendered triton_3mm" "rendered plex_3mm" "rendered angiovue_3mm"; do
  ./py.sh run_beads.py $job spread || echo "FAILED spread: $job"
done
./py.sh test_pairs_local.py ../out/test_pairs_local.json | tail -1
for job in "rendered triton_3mm" "cardiff" "octagon"; do
  ./py.sh run_pairs_local.py $job || echo "FAILED pairs local: $job"
done
./py.sh floor_experiment.py grid triton_3mm || echo "FAILED floor grid: triton_3mm"
./py.sh run_pairs_extra.py triton_3mm || echo "FAILED pairs extra: triton_3mm"
./py.sh floor_experiment.py grid angiovue_3mm || echo "FAILED floor grid: angiovue_3mm"
for job in "rendered plex_3mm" "aroma"; do
  ./py.sh run_pairs_local.py $job || echo "FAILED pairs local: $job"
done
./py.sh run_pairs_extra.py plex_3mm || echo "FAILED pairs extra: plex_3mm"

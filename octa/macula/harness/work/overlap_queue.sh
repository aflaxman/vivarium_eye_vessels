#!/bin/bash
# The AngioVue rows (form VL) at an overlap constant a quarter below and a quarter above the chain's start
# value 0.32: which rows hang on the number that the verification asks to be fitted again. A sensitivity, no
# fit. One process at a time; a step that is done is skipped by measure.py.
# Start it again after a cut:  work/overlap_queue.sh >> work/overlap_queue.log 2>&1
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
O=$H/../..
cd "$H" || exit 1
SPROUTS=$O/round2/sprouts/networks/eye6001_3mm_fovea
BED=$H/out/nets/bed_generator_eye6001_3mm
[ -f "${BED}_segments.parquet" ] || ./py.sh build_field.py work/bed_proto/proto 6001 0 0 3 "$BED"
for b in 0.24 0.40; do
  echo "$(date -u +%H:%M:%S) queue: sprouts 6001, AngioVue, overlap constant $b"
  ./py.sh measure.py "$SPROUTS" --final --devices angiovue_3mm --forms VL --overlap angiovue_3mm=$b --no-network --no-flow --name sprouts_6001__angiovue_overlap_$b
  echo "$(date -u +%H:%M:%S) queue: the bed generator 6001, AngioVue, overlap constant $b"
  ./py.sh measure.py "$BED" --final --devices angiovue_3mm --forms VL --overlap angiovue_3mm=$b --no-network --no-flow --name bed_generator_6001__angiovue_overlap_$b
done
echo "$(date -u +%H:%M:%S) queue: done"

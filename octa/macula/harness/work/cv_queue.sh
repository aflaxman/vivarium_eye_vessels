#!/bin/bash
# The Triton rows at two other coefficients of variation of a look than the experiment's 0.35: the
# verification of the continuity experiment derives 0.41 (four bands, three pairs that share scans) and
# about 0.86 (no split spectrum) and asks for a fit. One process at a time; a step that is done is skipped
# by measure.py. Start it again after a cut:  work/cv_queue.sh >> work/cv_queue.log 2>&1
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
O=$H/../..
cd "$H" || exit 1
SPROUTS=$O/round2/sprouts/networks/eye6001_3mm_fovea
BED=$H/out/nets/bed_generator_eye6001_3mm
[ -f "${BED}_segments.parquet" ] || ./py.sh build_field.py work/bed_proto/proto 6001 0 0 3 "$BED"
for cv in 0.41 0.86; do
  echo "$(date -u +%H:%M:%S) queue: sprouts 6001, Triton, CV of a look $cv"
  ./py.sh measure.py "$SPROUTS" --final --devices triton_3mm --cv triton_3mm=$cv --no-network --no-flow --name sprouts_6001__triton_cv_$cv
  echo "$(date -u +%H:%M:%S) queue: the bed generator 6001, Triton, CV of a look $cv"
  ./py.sh measure.py "$BED" --final --devices triton_3mm --cv triton_3mm=$cv --no-network --no-flow --name bed_generator_6001__triton_cv_$cv
done
echo "$(date -u +%H:%M:%S) queue: done"

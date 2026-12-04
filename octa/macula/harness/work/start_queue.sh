#!/bin/bash
# The queue of the start table: one process at a time, every step taken up where it stopped (measure.py
# skips the parts that are in its result file). Start it again after a cut:  work/start_queue.sh >> work/start_queue.log 2>&1
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
O=$H/../..
cd "$H" || exit 1
SPROUTS=$O/round2/sprouts/networks/eye6001_3mm_fovea
BED=$H/out/nets/bed_generator_eye6001_3mm
[ -f "${BED}_segments.parquet" ] || ./py.sh build_field.py work/bed_proto/proto 6001 0 0 3 "$BED"
echo "$(date -u +%H:%M:%S) queue: sprouts 6001 as delivered"
./py.sh measure.py "$SPROUTS" --final --name sprouts_6001 --rules-builder "./py.sh build_field.py $O/round2/sprouts/proto {seed} {cx} {cy} {side} {prefix}"
echo "$(date -u +%H:%M:%S) queue: sprouts 6001, the probe"
./py.sh measure.py "$SPROUTS" --final --probe no_nfl+drawnlt15 --name sprouts_6001__probe
echo "$(date -u +%H:%M:%S) queue: the bed generator, eye 6001"
./py.sh measure.py "$BED" --final --name bed_generator_6001 --rules-builder "./py.sh build_field.py work/bed_proto/proto {seed} {cx} {cy} {side} {prefix}"
echo "$(date -u +%H:%M:%S) queue: the bed generator, eye 6001, the probe"
./py.sh measure.py "$BED" --final --probe no_nfl+drawnlt15 --name bed_generator_6001__probe
echo "$(date -u +%H:%M:%S) queue: done"

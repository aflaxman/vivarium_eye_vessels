#!/bin/bash
# What follows the main queue: fix-ups of the three designs, flow again (deep bed added), then the whole
# pipeline on the design "fitted", which was delivered at 09:37 while this judge was at work.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
until grep -q "measures done: lobules sprouts units" "$J/work/queue_measures.out"; do sleep 20; done
"$HERE/queue_fixups.sh" lobules sprouts units
for d in lobules sprouts units; do
  prefix=$("$PY" "$HERE/manifest.py" "$d" | awk -F'\t' '$2=="6001_fovea3"{print $3}')
  "$HERE/run1.sh" "$HERE/flow_solve.py" "$d" 6001_fovea3 "$prefix" "$J/work/flow/${d}_6001_fovea3.json" --eye-cache "$J/build/cache_shared" --save-flow "$J/work/flow/${d}_6001_fovea3_flow.npz" > "$J/work/flow/${d}_6001_fovea3.out" 2>&1
done
echo "$(date -u +%H:%M:%S) three designs complete"
# ---- fitted
D=fitted
SRC=$S/round2/$D
if [ -f "$SRC/design.md" ] && [ ! -d "$J/build/$D/proto" ]; then
  (cd "$SRC" && find networks proto -type f -not -path '*/__pycache__/*' | sort | xargs md5sum) > "$J/work/md5_delivered_$D.txt"
  mkdir -p "$J/build/$D" && cp -r "$SRC/proto" "$J/build/$D/proto" && ln -sfn "$J/build/cache_shared" "$J/build/$D/cache"
  find "$J/build/$D/proto" -name __pycache__ -type d -exec rm -r {} + 2>/dev/null
fi
if [ -d "$J/build/$D/proto" ]; then
  "$HERE/queue_builds.sh" $D
  "$HERE/build.sh" $D 6102 6.0 6102_fovea6
  "$HERE/queue_measures.sh" $D
  prefix=$("$PY" "$HERE/manifest.py" "$D" | awk -F'\t' '$2=="6001_fovea3"{print $3}')
  "$HERE/run1.sh" "$HERE/flow_solve.py" "$D" 6001_fovea3 "$prefix" "$J/work/flow/${D}_6001_fovea3.json" --eye-cache "$J/build/cache_shared" --save-flow "$J/work/flow/${D}_6001_fovea3_flow.npz" > "$J/work/flow/${D}_6001_fovea3.out" 2>&1
  "$HERE/queue_rules.sh" $D
fi
echo "$(date -u +%H:%M:%S) after_main done"

#!/bin/bash
# Round 3, judge B: C3. The unseen eye 6102 built with flow=True (the prototype writes flow, speed and pressure of
# its own solve of the field) against the build without: no piece, lumen or label may differ. Then the cost in
# processor seconds (qb_cost.sh).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined; N=$J/nets/$D; R=$J/work/rules
until grep -q "qb_more done" "$J/work/qb_more.out"; do sleep 5; done
HASHSEED=77 "$HERE/build.sh" $D 6102 3.0 6102_fovea3_flowtrue --flow
"$HERE/run1.sh" "$HERE/same_tissue.py" "$N/6102_fovea3_flowtrue" "$N/6102_fovea3" "$R/flowtrue_${D}_6102_saved.json" --region saved > "$R/flowtrue_${D}_6102_saved.out" 2>&1
"$PY" - "$N" <<'PYEOF'
import sys, numpy as np, pandas as pd
n = sys.argv[1]
a, b = pd.read_parquet(f"{n}/6102_fovea3_flowtrue_segments.parquet"), pd.read_parquet(f"{n}/6102_fovea3_segments.parquet")
print("rows", len(a), len(b), "radius identical", bool(np.array_equal(a["radius"].to_numpy(), b["radius"].to_numpy())), "ends identical", bool(np.array_equal(a["a"].to_numpy(), b["a"].to_numpy()) and np.array_equal(a["b"].to_numpy(), b["b"].to_numpy())),
      "flow written for", int(np.isfinite(a["flow"]).sum()), "of", len(a), "| without flow=True:", int(np.isfinite(b["flow"]).sum()))
PYEOF
for suffix in _nodes.parquet _segments.parquet _layers.npz; do rm -f "$N/6102_fovea3_flowtrue$suffix"; done
"$HERE/qb_cost.sh"
echo "$(date -u +%H:%M:%S) qb_c3 done"

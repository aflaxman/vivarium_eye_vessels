#!/bin/bash
# the order of the judge's queues after phase A (one process at a time throughout)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
while pgrep -f "code/qA.sh" > /dev/null; do sleep 15; done
"$HERE/qC1.sh"
"$HERE/qB.sh" 6701 6801 6803 6702 6802 6804
ZONES=$($PY - <<'PYEOF'
import json, glob
rows = []
for p in glob.glob("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/dead/judge/rec/build/after_e*_f3.json"):
    r = json.load(open(p))
    rows.append((sum(r["zone_outline_radius_mm"]) / 2, r["seed"]))
rows.sort()
print(rows[-1][1], rows[0][1])
PYEOF
)
PATCHES="6801,0.448,-2.07 6803,1.52,2.0" EYES_ZONE="$ZONES" EYES_EDGE="6802" EYES_TILES="6803" "$HERE/qC2.sh"
"$HERE/qB.sh" 6921 6922
"$HERE/qBlite.sh" 6923 6924 6925 6926 6927 6928
"$HERE/qC3.sh"

#!/bin/bash
# What this run changed under eval/ and in the sets: checksums now against the lists taken before the first run.
# Expected: new files only (records dev__sim__pilot_*, weights pilot_*), the development tables rewritten by the
# harness, and nothing else: no old record or weight, no line of code, no file of a set.
set -u
. "$(dirname "$0")/env.sh"
L=$WORK/logs
( cd $OCTA/eval && find runs runs_dev weights -type f | sort | xargs md5sum ) > $L/eval_md5_after.txt
( cd $OCTA/eval && md5sum code/*.py results.md results.json results_dev.md results_dev.json protocol.md splits.json ) > $L/eval_code_md5_after.txt
( cd $OCTA/pilot/sets && find . -type f | sort | xargs sha256sum ) > $L/sets_sha256_after.txt
"$PY" -I - <<PYEOF
import json
from pathlib import Path
L = Path("$L")
def table(name):
    return {line.split(None, 1)[1].strip(): line.split()[0] for line in (L / name).read_text().splitlines() if line.strip()}
b, a = table("eval_md5_before.txt"), table("eval_md5_after.txt")
cb, ca = table("eval_code_md5_before.txt"), table("eval_code_md5_after.txt")
sb, sa = table("sets_sha256_before.txt"), table("sets_sha256_after.txt")
new = sorted(set(a) - set(b))
out = {
    "old_files_of_runs_runs_dev_weights": len(b), "of_them_changed": sorted(k for k in b if k in a and a[k] != b[k]), "of_them_gone": sorted(set(b) - set(a)),
    "new_files": len(new), "new_files_not_of_the_pilot": [k for k in new if "pilot_" not in k],
    "new_records": len([k for k in new if k.startswith("runs_dev/dev__sim__pilot_")]), "new_weights": len([k for k in new if k.startswith("weights/pilot_")]),
    "code_and_tables_changed": sorted(k for k in cb if ca.get(k) != cb[k]), "code_files": len([k for k in cb if k.startswith("code/")]),
    "set_files": len(sb), "set_files_changed": sorted(k for k in sb if sa.get(k) != sb[k]) + sorted(set(sa) - set(sb)),
}
(L / "eval_untouched.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
PYEOF

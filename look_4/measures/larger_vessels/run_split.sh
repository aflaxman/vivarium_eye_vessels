#!/bin/bash
# run_split.sh VARIANTS.json OUT EYES : every variant and eye by one of four workers (one variant each)
cd /dev/shm/look2; N=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
/opt/vev/bin/python - "$1" "$2" <<'PY'
import json,sys
v=json.load(open(sys.argv[1])); [json.dump({k:x},open(f"/dev/shm/look2/{sys.argv[2]}_{k}.json","w")) for k,x in v.items()]; print(" ".join(v))
PY
for k in $(/opt/vev/bin/python -c "import json,sys; print(' '.join(json.load(open(sys.argv[1]))))" $1); do KEEP=1 OMP_NUM_THREADS=1 PYTHONPATH=$N/wt/whole/src setsid nohup /opt/vev/bin/python -B by_variant2.py $2_$k.json $2 $3 0 1 > $2_$k.log 2>&1 < /dev/null & done

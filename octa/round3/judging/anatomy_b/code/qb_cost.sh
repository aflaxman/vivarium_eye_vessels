#!/bin/bash
# Round 3, judge B: cost of a field in processor seconds (user + system) beside the wall seconds, because nine
# processes share four cores while this judge works. One fresh process per field; the files are deleted.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined; N=$J/nets/$D
export PYTHONPATH=$ENGINE:$KIT:$J/build/$D/proto
for job in "6001 3.0" "6104 3.0" "6001 6.0"; do
  set -- $job
  name=cost_$1_$2
  flock "$J/work/.lock" nice -n 15 "$PY" - "$J/build/$D/proto" $1 $2 "$N/$name" <<'PYEOF' >> "$J/work/cost_cpu.jsonl" 2>> "$J/work/cost_cpu.err"
import json, os, resource, subprocess, sys, time
proto, seed, side, prefix = sys.argv[1:5]
here = os.path.join(os.path.dirname(proto), "..", "..", "code")
t = time.time()
subprocess.run([sys.executable, os.path.join(here, "build_one.py"), proto, seed, side, prefix], stdout=subprocess.DEVNULL, check=True)
wall = time.time() - t
r = resource.getrusage(resource.RUSAGE_CHILDREN)
rec = json.load(open(prefix + ".build.json"))
print(json.dumps({"seed": int(seed), "side": float(side), "wall_process_s": round(wall, 1), "cpu_user_plus_system_process_s": round(r.ru_utime + r.ru_stime, 1), "seconds_make_wall": rec["seconds_make"],
                  "peak_mb": round(r.ru_maxrss / 1024), "load": open("/proc/loadavg").read().split()[0]}))
PYEOF
  for suffix in _nodes.parquet _segments.parquet _layers.npz .json .build.json; do rm -f "$N/$name$suffix"; done
  echo "$(date -u +%H:%M:%S) cost $job: $(tail -1 "$J/work/cost_cpu.jsonl")"
done

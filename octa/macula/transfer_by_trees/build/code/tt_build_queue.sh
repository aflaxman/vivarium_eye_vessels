#!/bin/bash
# The build queue: every eye under the three kinds of trees, ONE process at a time, nice 15, one thread, resumable.
#   setsid nohup code/tt_build_queue.sh >> work/logs/build_queue.out 2>&1 < /dev/null &
# Per eye: tt_eyes.py (the eye grown once, closed under U, S and B*), then for each root the network (tt_network.py),
# the pictures and labels (tt_render.py); the network (10 MB) and the eye in the cache (12 MB) are deleted as soon as
# the pictures and labels of that root are written. An eye and root whose record work/records/ROOT/labels_e<seed>.json
# exists is not made again. While work/PAUSE exists the queue waits before its next process (code/gated.sh uses it for a
# single command of mine). A step that fails is logged and the queue goes on with the next eye; started again, the
# queue tries it again.
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build
BB=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
LOG=$T/work/logs/build_queue.log
mkdir -p $T/work/logs
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a $LOG; }
gate() { while [ -f $T/work/PAUSE ]; do sleep 2; done; }
if [ -f $T/work/build_queue.pid ] && kill -0 "$(cat $T/work/build_queue.pid)" 2>/dev/null; then echo "another copy of the build queue is running"; exit 2; fi
echo $$ > $T/work/build_queue.pid
SEEDS=${SEEDS:-"6501 6502 6503 6504 6505 6506 6507 6508 6509 6510 6511 6512 6513 6514 6515 6516 6517 6518 6519 6520 6521 6522 6523 6524"}
ROOTS=${ROOTS:-"U S Bs"}
say "build queue started (pid $$): eyes $SEEDS; roots $ROOTS; load average $(cut -d' ' -f1 /proc/loadavg)"
one_root() {  # ROOT SEED: network, pictures and labels of one eye on the trees of one root
  local root=$1 seed=$2
  [ -f $T/work/records/$root/labels_e$seed.json ] && return 0
  gate; $BB/py.sh -B $T/code/tt_network.py $root $seed >> $T/work/logs/network.log 2>&1 || { say "FAILED network $root $seed (work/logs/network.log)"; return 1; }
  gate; nice -n 15 /opt/vev/bin/python -I -B $T/code/tt_render.py $root $seed >> $T/work/logs/render.log 2>&1 || { say "FAILED render $root $seed (work/logs/render.log)"; return 1; }
  [ -f $T/work/records/$root/labels_e$seed.json ] || { say "FAILED $root $seed: no record"; return 1; }
  rm -f $T/work/networks/$root/units/e${seed}_nodes.parquet $T/work/networks/$root/units/e${seed}_segments.parquet $T/work/networks/$root/units/e${seed}_layers.npz $T/work/networks/$root/units/e${seed}.json
  rm -f $T/work/eyes/$root/eye$seed.pkl
  return 0
}
for seed in $SEEDS; do
  [ -f $T/work/STOP ] && { say "the file work/STOP lies there: the queue ends"; break; }
  need=""
  for root in $ROOTS; do [ -f $T/work/records/$root/labels_e$seed.json ] || need="$need $root"; done
  [ -z "$need" ] && continue
  t0=$(date +%s)
  missing=""
  for root in $need; do [ -f $T/work/eyes/$root/eye$seed.pkl ] && [ -f $T/work/digests/${seed}__$root.json ] || missing="$missing $root"; done
  if [ -n "$missing" ]; then
    gate; $BB/py.sh -B $T/code/tt_eyes.py $seed $missing >> $T/work/logs/eyes.log 2>&1 || { say "FAILED eyes $seed$missing (work/logs/eyes.log)"; continue; }
  fi
  ok=""
  for root in $need; do one_root $root $seed && ok="$ok $root"; done
  say "eye $seed: done$ok in $(( $(date +%s) - t0 )) s; load average $(cut -d' ' -f1 /proc/loadavg)"
done
left=0
for seed in $SEEDS; do for root in $ROOTS; do [ -f $T/work/records/$root/labels_e$seed.json ] || left=$((left + 1)); done; done
say "build queue ended: $left eye-and-root jobs without a record"
rm -f $T/work/build_queue.pid

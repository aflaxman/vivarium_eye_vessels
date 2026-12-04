#!/bin/bash
# The checker's rebuild: for each eye of the list, each variant grown as a WHOLE RUN on the patched copy (v_grow.py, one
# fresh process per eye and variant), then the network and the pictures and labels by COPIES of the builder's scripts
# (verify/code/bcopy: tt_network.py, tt_render.py unchanged, tt_paths.py with its HOME moved under verify/work/rebuild).
# One process at a time, nice 15, one thread, resumable (an eye and root whose labels record exists is not made again).
# The network (10 MB) and the eye in the cache (12 MB) are deleted when the pictures of that root are written.
#   setsid nohup verify/code/v_rebuild.sh >> verify/work/rebuild.out 2>&1 < /dev/null &
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
V=$S/octa/macula/transfer_by_trees/verify
BB=$S/octa/macula/bounded/build
R=$V/work/rebuild
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
SEEDS=${SEEDS:-"6514 6519 6509 6524"}
ROOTS=${ROOTS:-"U S Bs"}
PINNED=${PINNED:-"6514 6519"}
mkdir -p $R/work/logs $V/work/grown
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a $V/work/rebuild.log; }
say "rebuild started (pid $$): eyes $SEEDS; roots $ROOTS; pinned runs of $PINNED; load average $(cut -d' ' -f1 /proc/loadavg)"
for seed in $SEEDS; do
  [ -f $V/work/STOP ] && { say "the file work/STOP lies there: ending"; break; }
  for root in $ROOTS; do
    [ -f $R/work/records/$root/labels_e$seed.json ] && continue
    t0=$(date +%s)
    ( ulimit -v 4000000; $BB/py.sh -B $V/code/v_grow.py $seed $root patched ) >> $R/work/logs/grow.log 2>&1 || { say "FAILED grow $seed $root"; continue; }
    ( ulimit -v 4000000; $BB/py.sh -B $V/code/bcopy/tt_network.py $root $seed ) >> $R/work/logs/network.log 2>&1 || { say "FAILED network $root $seed"; continue; }
    ( ulimit -v 4000000; nice -n 15 /opt/vev/bin/python -I -B $V/code/bcopy/tt_render.py $root $seed ) >> $R/work/logs/render.log 2>&1 || { say "FAILED render $root $seed"; continue; }
    [ -f $R/work/records/$root/labels_e$seed.json ] || { say "FAILED $root $seed: no record"; continue; }
    rm -f $R/work/networks/$root/units/e${seed}_nodes.parquet $R/work/networks/$root/units/e${seed}_segments.parquet $R/work/networks/$root/units/e${seed}_layers.npz $R/work/networks/$root/units/e${seed}.json
    rm -f $R/work/eyes/$root/eye$seed.pkl
    say "eye $seed root $root: grown as a whole run, network, pictures and labels in $(( $(date +%s) - t0 )) s; load average $(cut -d' ' -f1 /proc/loadavg)"
  done
done
for seed in $PINNED; do
  [ -f $V/work/grown/${seed}__U__pinned.json ] && continue
  ( ulimit -v 4000000; $BB/pyp.sh -B $V/code/v_grow.py $seed U pinned ) >> $R/work/logs/grow.log 2>&1 && say "eye $seed: whole run of the pinned engine" || say "FAILED pinned $seed"
done
say "rebuild ended"

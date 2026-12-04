#!/bin/bash
# The NULL set U': the 24 eyes of the experiment under U (the engine as it is), the same bed generator, renderer, device,
# form and label rules, OTHER ACQUISITIONS (5 to 8 in the place of 0 to 3: other noise seeds). Nothing of the trees
# differs from the builder's U set. Each eye grown by me as a whole run of the patched copy (v_grow.py), then network,
# pictures and labels by copies of the builder's scripts (verify/code/bnull: tt_paths.py with two marked changes).
# One process at a time, nice 15, one thread, resumable; waits until v_rebuild.sh has ended.
#   setsid nohup verify/code/v_null.sh >> verify/work/null.out 2>&1 < /dev/null &
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
V=$S/octa/macula/transfer_by_trees/verify
BB=$S/octa/macula/bounded/build
R=$V/work/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
mkdir -p $R/work/logs
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a $V/work/null.log; }
while pgrep -f "code/v_rebuild.sh" > /dev/null; do sleep 3; done
say "null build started (pid $$); load average $(cut -d' ' -f1 /proc/loadavg)"
root=U
for seed in $(seq 6501 6524); do
  [ -f $V/work/STOP ] && { say "the file work/STOP lies there: ending"; break; }
  [ -f $R/work/records/$root/labels_e$seed.json ] && continue
  t0=$(date +%s)
  ( ulimit -v 4000000; $BB/py.sh -B $V/code/v_grow.py $seed $root patched null ) >> $R/work/logs/grow.log 2>&1 || { say "FAILED grow $seed"; continue; }
  ( ulimit -v 4000000; $BB/py.sh -B $V/code/bnull/tt_network.py $root $seed ) >> $R/work/logs/network.log 2>&1 || { say "FAILED network $seed"; continue; }
  ( ulimit -v 4000000; nice -n 15 /opt/vev/bin/python -I -B $V/code/bnull/tt_render.py $root $seed ) >> $R/work/logs/render.log 2>&1 || { say "FAILED render $seed"; continue; }
  [ -f $R/work/records/$root/labels_e$seed.json ] || { say "FAILED $seed: no record"; continue; }
  rm -f $R/work/networks/$root/units/e${seed}_nodes.parquet $R/work/networks/$root/units/e${seed}_segments.parquet $R/work/networks/$root/units/e${seed}_layers.npz $R/work/networks/$root/units/e${seed}.json
  rm -f $R/work/eyes/$root/eye$seed.pkl
  say "eye $seed: whole run under U, network, pictures and labels (acquisitions 5 to 9) in $(( $(date +%s) - t0 )) s; load average $(cut -d' ' -f1 /proc/loadavg)"
done
left=0; for seed in $(seq 6501 6524); do [ -f $R/work/records/$root/labels_e$seed.json ] || left=$((left + 1)); done
say "null build ended: $left eyes without a record"

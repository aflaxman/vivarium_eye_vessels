#!/bin/bash
# The NULL set (U''): THE SAME TREES AS U, ANOTHER DRAW OF THE CAPILLARY BED AND OF THE NOISE. The 24 eyes of the
# experiment are grown under U.json as whole runs (v_grow.py; their digests are the builder's U digests) and laid into
# the bed generator's cache under the numbers 8501 to 8524 (A SECOND DRAW of the null; the first is v_null2.sh). The bed generator ("units") keys every draw and the traits
# it adds to an eye by that number, so it builds another bed on the trees, landmarks and avascular zone of the U eye;
# the noise seed (10 x number + acquisition) is another too. Renderer, device, form, label rules, pictures per eye
# and layout: the builder's, by copies of its scripts (verify/code/bnull2; tt_paths.py with two marked changes).
# One process at a time, nice 15, one thread, resumable.
#   setsid nohup verify/code/v_null2.sh >> verify/work/null2.out 2>&1 < /dev/null &
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
V=$S/octa/macula/transfer_by_trees/verify
BB=$S/octa/macula/bounded/build
R=$V/work/null3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
mkdir -p $R/work/logs
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a $V/work/null3.log; }
while pgrep -f "code/v_rebuild.sh|code/v_null.sh|code/v_null2.sh" > /dev/null; do sleep 3; done
say "null build (same trees, another bed) started (pid $$); load average $(cut -d' ' -f1 /proc/loadavg)"
root=U
for seed in $(seq 6501 6524); do
  as=$((seed + 2000))
  [ -f $V/work/STOP_BUILD ] && { say "the file work/STOP_BUILD lies there: ending"; break; }
  [ -f $R/work/records/$root/labels_e$as.json ] && continue
  t0=$(date +%s)
  ( ulimit -v 4000000; $BB/py.sh -B $V/code/v_grow.py $seed $root patched null3 $as ) >> $R/work/logs/grow.log 2>&1 || { say "FAILED grow $seed"; continue; }
  ( ulimit -v 4000000; $BB/py.sh -B $V/code/bnull3/tt_network.py $root $as ) >> $R/work/logs/network.log 2>&1 || { say "FAILED network $as"; continue; }
  ( ulimit -v 4000000; nice -n 15 /opt/vev/bin/python -I -B $V/code/bnull3/tt_render.py $root $as ) >> $R/work/logs/render.log 2>&1 || { say "FAILED render $as"; continue; }
  [ -f $R/work/records/$root/labels_e$as.json ] || { say "FAILED $as: no record"; continue; }
  rm -f $R/work/networks/$root/units/e${as}_nodes.parquet $R/work/networks/$root/units/e${as}_segments.parquet $R/work/networks/$root/units/e${as}_layers.npz $R/work/networks/$root/units/e${as}.json
  rm -f $R/work/eyes/$root/eye$as.pkl
  say "eye $seed as $as: whole run under U, another bed, pictures and labels in $(( $(date +%s) - t0 )) s; load average $(cut -d' ' -f1 /proc/loadavg)"
done
left=0; for seed in $(seq 8501 8524); do [ -f $R/work/records/$root/labels_e$seed.json ] || left=$((left + 1)); done
say "null build ended: $left eyes without a record"

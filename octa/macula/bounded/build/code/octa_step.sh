#!/bin/bash
# OCTA scale (item j): 3 mm networks at the fovea by the study's copy of the bed generator on the trees of each
# variant, measured by the harness in quick mode (AngioVue 3 mm, form VL, one acquisition, the network part).
#   code/octa_step.sh "6001 6002 2001 101" U S Bm Bs
# One process at a time. A result that is there is not made again. The network of a field (9 MB) is deleted
# when it has been measured.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
H=$S/octa/macula/harness
gate() { while [ -f /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build/work/PAUSE ]; do sleep 2; done; }  # the queue waits here while work/PAUSE exists, so that one short process of mine can run between two of its own
SEEDS=$1
shift
mkdir -p $B/work/octa/nets $B/work/octa/out
gate; (cd $B && [ -f work/held_rows.json ] || ./py.sh code/held_rows.py > work/logs/held_rows.log 2>&1)
# the sheets of 2001 and 2004 again with all five variants (the pole sheets had overwritten them with four)
gate; (cd $B && [ -f work/logs/draw_again.log ] || ./py.sh code/draw.py 2001 2004 --variants U,S,Bm,B0,Bs --looking > work/logs/draw_again.log 2>&1)
for seed in $SEEDS; do
  for v in "$@"; do
    if [ ! -f $B/work/octa/out/${v}_${seed}.json ]; then
      cd $B
      gate; ./py.sh code/octa_eye.py $v $seed >> work/logs/octa_step.log 2>&1
      gate; (cd code && ../py.sh octa_field.py $v $seed $B/work/octa/nets/${v}_eye${seed}_3mm) >> work/logs/octa_step.log 2>&1
      gate; (cd $H && ./py.sh measure.py $B/work/octa/nets/${v}_eye${seed}_3mm --quick --out $B/work/octa/out --name ${v}_${seed}) >> $B/work/logs/octa_step.log 2>&1
      rm -f $B/work/octa/nets/${v}_eye${seed}_3mm_nodes.parquet $B/work/octa/nets/${v}_eye${seed}_3mm_segments.parquet $B/work/octa/nets/${v}_eye${seed}_3mm_layers.npz
      rm -f $B/work/octa/eyes/$v/eye$seed.pkl
    fi
    echo "done $v $seed $(date -u +%H:%M:%S)"
  done
done

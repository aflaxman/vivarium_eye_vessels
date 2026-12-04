#!/bin/bash
# The gain at OCTA scale: 3 mm networks of two eyes by the study's copy of the bed generator on the trees of
# each named variant, measured by the harness's quick table (AngioVue, form VL, one acquisition; network part).
#   code/octa_step.sh "6001 6002" base VARIANT [VARIANT ...]
# One process at a time. Resumable: a network or a result that is there is not made again. The networks
# (about 9 MB each) are kept under work/nets until the tables are read.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
E=$S/octa/macula/engine
H=$S/octa/macula/harness
SEEDS=$1
shift
mkdir -p $E/work/nets $E/work/harness_out
for seed in $SEEDS; do
  for v in "$@"; do
    if [ ! -f $E/work/harness_out/${v}_${seed}.json ]; then
      $E/py.sh $E/code/keep_eye.py $v $seed
      [ -f $E/work/nets/${v}_eye${seed}_3mm.json ] || $E/py.sh $E/code/build_field.py $v $seed 0 0 3 $E/work/nets/${v}_eye${seed}_3mm
      (cd $H && ./py.sh measure.py $E/work/nets/${v}_eye${seed}_3mm --quick --out $E/work/harness_out --name ${v}_${seed})
    fi
    echo "done $v $seed $(date -u +%H:%M:%S)"
  done
done

#!/bin/bash
# OCTA scale: the 3 mm network at the fovea by the study's copy of the bed generator on the trees of a variant,
# measured by the harness in quick mode (AngioVue 3 mm, form VL, one acquisition, the network part), the
# harness's own picture of that acquisition kept.     code/octa_step.sh VARIANT SEED [ACQUISITION_SEED]
# One process at a time (the runner). The network (9 MB) is deleted when it has been measured.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
V=$S/octa/macula/bounded/verify_look
H=$S/octa/macula/harness
v=$1; seed=$2; acq=${3:-1}
name=${v}_${seed}; [ "$acq" != 1 ] && name=${v}_${seed}_acq${acq}
mkdir -p $V/work/octa/nets $V/work/octa/out
[ -f $V/work/octa/out/$name.json ] && { echo "$name there"; exit 0; }
cd $V
[ -f work/octa/eyes/$v/eye$seed.pkl ] || { echo "no eye $v $seed"; exit 1; }
[ -f work/octa/nets/${v}_eye${seed}_3mm.json ] && [ -f work/octa/nets/${v}_eye${seed}_3mm_nodes.parquet ] || ./py.sh code_octa/build_field.py $v $seed $V/work/octa/nets/${v}_eye${seed}_3mm || exit 1
if [ "$acq" = 1 ]; then
  (cd $H && ./py.sh measure.py $V/work/octa/nets/${v}_eye${seed}_3mm --quick --keep-pictures --out $V/work/octa/out --name $name) || exit 1
else
  (cd $H && ./py.sh measure.py $V/work/octa/nets/${v}_eye${seed}_3mm --quick --seeds $acq --no-network --out $V/work/octa/out --name $name) || exit 1
fi
echo "done $name $(date -u +%H:%M:%S)"

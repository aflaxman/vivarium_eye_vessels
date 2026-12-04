#!/bin/bash
# OCTA scale (step 7): 3 mm networks at the fovea of two eyes that the study did not use (7001, 7005), by the
# bed generator's snapshot on the trees of the unchanged engine and of the best variant, measured by the
# harness in quick mode (AngioVue 3 mm, form VL, one acquisition, the network part). One process at a time.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
V=$S/octa/macula/engine_verify
H=$S/octa/macula/harness
say() { echo "$(date -u +%H:%M:%S) $*" >> $V/work/octa_step.log; }
mkdir -p $V/work/octa/nets $V/work/octa/out
say "octa step starts (pid $$)"
for seed in 7001 7005; do
  for v in base best; do
    if [ ! -f $V/work/octa/out/${v}_${seed}.json ]; then
      cd $V
      [ -f work/octa/eyes/$v/eye$seed.pkl ] || ./pyk.sh code/octa_eye.py $v $seed >> work/octa_step.log 2>&1
      [ -f work/octa/nets/${v}_eye${seed}_3mm.json ] || ./pyk.sh code/octa_field.py $v $seed $V/work/octa/nets/${v}_eye${seed}_3mm >> work/octa_step.log 2>&1
      (cd $H && ./py.sh measure.py $V/work/octa/nets/${v}_eye${seed}_3mm --quick --out $V/work/octa/out --name ${v}_${seed}) >> $V/work/octa_step.log 2>&1
    fi
    say "done $v $seed"
  done
done
say "octa step ended"

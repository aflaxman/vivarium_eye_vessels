#!/bin/bash
# The length target of the superficial bed that would hold the capillary length of the slab in the mean of the six eyes:
# fields built with 24.4 mm/mm2 (a change of beds.PARAMS given to assemble.make; no file of the prototype is changed),
# the network part of the harness only, the fields deleted afterwards.
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/branches
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
for s in 6001 6002 6003 6004 6101 6102; do
  [ -f $M/work/out/svp244_$s.json ] && continue
  cd $M
  ./py.sh -c "import grow, pathlib; grow.CACHE = pathlib.Path('work/eyes'); import assemble as A; A.make($s, (0.0, 0.0), 3.0, 0.4, prefix='work/nets/svp244_eye$s', params={'length': {'svp': 24.4}})" > /dev/null 2>&1
  cd $H
  ./py.sh measure.py $M/work/nets/svp244_eye$s --no-pictures --no-flow --name svp244_$s --out $M/work/out 2>&1 | tail -1 | cut -c1-60
  rm -f $M/work/nets/svp244_eye${s}*
done
echo "$(date -u +%H:%M:%S) done"

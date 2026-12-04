#!/bin/bash
# Round 3, judge A: does what is saved change with the box? The removal of vessels on no way (wire.prune_dead)
# reads the whole built graph, so the prototype states no reach for it. Here small fields (1 mm, saved with the
# default margin of 0.4 mm, built with the default halo of 1.0 mm) are laid at nine centres over the 3 mm field of
# an eye, so that the edges of their built boxes fall at many other places than the edges of the 3 mm build, and
# each is compared piece by piece with the 3 mm field at the fovea of the same eye over what both save.
# Eyes: 6001, 6102 (the smallest zone of the unseen eyes), 6104 (the largest zone; the eye in which round 2's
# sprouts had the most vessels on no way).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D
cmp() { [ -f "$R/$1.json" ] && return 0; "$HERE/run1.sh" "$HERE/same_tissue.py" "$2" "$3" "$R/$1.json" --region "$4" > "$R/$1.out" 2>&1; }
drop() { for suffix in _nodes.parquet _segments.parquet _layers.npz; do   # the description NAME.json stays (it holds the record of the removal)
  [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done; }
for seed in ${SEEDS:-6001 6102 6104}; do
  HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3
  k=0
  for cx in -0.937 0.041 0.913; do for cy in -0.889 0.067 0.951; do
    k=$((k+1)); name=${seed}_small${k}
    if [ ! -f "$R/box_${D}_${name}_saved.json" ]; then
      HASHSEED=$((500 + k)) $B $D $seed 1.0 $name --centre $cx $cy
      cmp box_${D}_${name}_saved "$N/$name" "$N/${seed}_fovea3" saved
      cmp box_${D}_${name}_field "$N/$name" "$N/${seed}_fovea3" field
      [ -f "$R/box_${D}_${name}_saved.json" ] && [ -f "$R/box_${D}_${name}_field.json" ] && drop $name
    fi
    echo "$(date -u +%H:%M:%S) $name at ($cx, $cy): $(head -c 330 "$R/box_${D}_${name}_saved.out" | tr '\n' ' ')"
  done; done
done
echo "$(date -u +%H:%M:%S) q3_box done"

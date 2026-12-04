#!/bin/bash
# The other beds against the delivered networks of the refined combined prototype, piece by piece (same_tissue.py of the judge).
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
B=$S/octa/round3/nfl/build; C=$S/octa/round3/combined/networks
cd "$B" || exit 1
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  flock work/.lock ./py.sh work/cmp.py networks/eye${s}_3mm_fovea $C/eye${s}_3mm_fovea work/same/delivered_${s}_saved.json saved
done
flock work/.lock ./py.sh work/cmp.py networks/eye6001_6mm_fovea $C/eye6001_6mm_fovea work/same/delivered_6001_6mm_saved.json saved
echo "$(date -u +%H:%M:%S) queue_delivered finished"

#!/bin/bash
# 'revive' on where nothing is flagged: the same bytes as with revive off? (eye 6931, 3 mm, order A)
. $(dirname $0)/qlib.sh
plain A_6931_3_revive_on 511 6931 0 0 3 '{"nfl": {"revive": true}}'; drop A_6931_3_revive_on
echo "q_rv done $(date -u +%H:%M:%S)" >> $C/rec/build.out

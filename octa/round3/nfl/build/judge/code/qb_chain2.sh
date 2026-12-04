#!/bin/bash
# the order of this judge's anatomy queue after the rule tests (one process at a time through the lock)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
while pgrep -f "$HERE/qb_rules.sh" > /dev/null; do sleep 5; done
"$HERE/qb_measures.sh" eight_eyes_3mm nasal_window
"$HERE/qb_third.sh"
"$HERE/qb_flow.sh" 6001 6102
"$HERE/qb_measures.sh" unseen_3mm wide_6mm
"$HERE/qb_third.sh"
"$HERE/qb_reach.sh" 0.8 6007 6003 6101 6104 6001 6102 6103 6006
"$HERE/qb_reach.sh" 1.5 6101 6104 6007 6003
"$HERE/qb_reach.sh" 0.6 6001 6101
"$HERE/qb_reach.sh" 0.3 6001
"$HERE/qb_reach.sh" 0.0 6001
echo "$(date -u +%H:%M:%S) chain done"

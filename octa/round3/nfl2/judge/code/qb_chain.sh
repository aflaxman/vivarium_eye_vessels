#!/bin/bash
# the order of this judge's anatomy queue after the rule tests (one process at a time through the lock)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
while pgrep -f "$HERE/qb_rules.sh" > /dev/null; do sleep 5; done
"$HERE/qb_measures.sh" eight_eyes_3mm nasal_window
"$HERE/qb_reach.sh" 0.8 6001 6002 6003 6004 6005 6006 6007 6008 6101 6102 6103 6104
"$HERE/qb_third.sh"
"$HERE/qb_flow.sh" 6001 6102
"$HERE/qb_measures.sh" unseen_3mm
"$HERE/qb_reach.sh" 0.9 6001 6002 6003 6004 6005 6006 6007 6008 6101 6102 6103 6104
"$HERE/qb_reach.sh" 1.5 6101 6102 6103 6104 6007 6003
"$HERE/qb_measures.sh" wide_6mm
"$HERE/qb_reach.sh" 0.6 6001 6101 6104
"$HERE/qb_reach.sh" 0.3 6001 6101
"$HERE/qb_reach.sh" 0.0 6001
echo "$(date -u +%H:%M:%S) chain done"

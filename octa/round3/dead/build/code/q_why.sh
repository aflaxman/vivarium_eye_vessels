#!/bin/bash
# task 2: the fields of the census in which a branch wider than 0.5 mm is left standing in what is saved, built again with the records open
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
one() {  # one EYE CX CY SIDE TAG [more]
  [ -e $B/why/e$1_$5.json ] && return
  local t0=$(date +%s)
  run1 proto0 $B/code/why.py $1 $2 $3 $4 $B/why --tag $5 "${@:6}" > $B/work/why_e$1_$5.out 2>&1
  echo "$(date -u +%H:%M:%S) why e$1_$5 rc=$? $(( $(date +%s) - t0 )) s" >> $B/work/why.log
}
one 6911 0.5 0 4 m4 --only-saved
one 6912 0 0 3 f3 --only-saved
one 6002 0 0 3 f3 --only-saved
one 6906 0.5 0 4 m4 --only-saved
one 6904 0 0 6 f6 --only-saved
one 6004 0 0 6 f6 --only-saved
one 6005 0 0 6 f6 --only-saved
one 6906 0 0 6 f6 --only-saved
echo "$(date -u +%H:%M:%S) why queue done" >> $B/work/why.log

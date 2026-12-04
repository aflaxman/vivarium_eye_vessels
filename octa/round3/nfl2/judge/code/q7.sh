#!/bin/bash
# Q7: cost and peak memory beside the refined prototype, pairs built one after the other (before, now) so that each pair has one load;
# the load at the end of every build is in the log line. The tables go at once (the record keeps seconds, memory and md5).
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q7.log
pair() { # tag seed side [options]
  local tag=$1 e=$2 side=$3; shift 3
  echo "$(date -u +%H:%M:%S) pair $tag, load before $(cut -d' ' -f1-3 /proc/loadavg)" >> $LOG
  bld before 41 $e $side ${tag}_cost "$@"; drop before/${tag}_cost
  bld nfl2 42 $e $side ${tag}_cost "$@"; drop nfl2/${tag}_cost
  bld nfl2 43 $e $side ${tag}_cost2 "$@"; drop nfl2/${tag}_cost2
  bld before 44 $e $side ${tag}_cost2 "$@"; drop before/${tag}_cost2
}
pair 6001_fovea3 6001 3.0
pair 6004_fovea3 6004 3.0
pair 6007_fovea3 6007 3.0
pair 6001_fovea6 6001 6.0
pair 6001_disc45 6001 4.5 --centre 4.379850336481855 0.5168442525091866
pair 6003_disc45 6003 4.5 --centre 4.499662133820238 0.1583319890965607
echo "$(date -u +%H:%M:%S) Q7 done" >> $LOG

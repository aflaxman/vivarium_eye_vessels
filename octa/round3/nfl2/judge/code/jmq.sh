#!/bin/bash
# jmq.sh LIST LOG : measuring queue. A line of LIST: OUTFILE|ENV|command line for jrun.sh (script and arguments).
# A line whose OUTFILE exists is skipped; ENV is e.g. "PROTO=nfl" or "-".
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
list=$1; log=$2
while IFS='|' read -r out envs cmd; do
  [ -z "$out" ] && continue
  case "$out" in \#*) continue;; esac
  if [ -f "$out" ]; then continue; fi
  mkdir -p "$(dirname "$out")"
  if [ "$envs" = "-" ]; then "$HERE/jrun.sh" $cmd >> "$log" 2>&1; else env $envs "$HERE/jrun.sh" $cmd >> "$log" 2>&1; fi
  echo "$(date -u +%H:%M:%S) exit $? $(basename "$out") load $(cut -d' ' -f1 /proc/loadavg)" >> "$log"
done < "$list"
echo "$(date -u +%H:%M:%S) list $list done" >> "$log"

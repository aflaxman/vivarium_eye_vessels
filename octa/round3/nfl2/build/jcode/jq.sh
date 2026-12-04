#!/bin/bash
# jq.sh LIST LOG : run the builds of LIST one after the other through build.sh (one process at a time, nice 15, a fresh
# process per field). A line of LIST: HASHSEED DESIGN SEED SIDE NAME [build_one options]. What is there is skipped.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
list=$1; log=$2
while read -r hs design seed side name rest; do
  [ -z "$hs" ] && continue
  case "$hs" in \#*) continue;; esac
  HASHSEED=$hs "$HERE/build.sh" "$design" "$seed" "$side" "$name" $rest >> "$log" 2>&1
done < "$list"
echo "$(date -u +%H:%M:%S) list $list done" >> "$log"

#!/bin/bash
# the one runner of this judging: runs the queue scripts named in work/master.list one after the other, in the order of the
# lines; lines can be added while it runs; a line END stops it. Started again, it goes on after the last line it finished.
cd "$(dirname "${BASH_SOURCE[0]}")"
L=../work/master.list; D=../work/master.done
touch $L $D
while true; do
  n=$(wc -l < $D)
  line=$(sed -n "$((n+1))p" $L)
  if [ -z "$line" ]; then sleep 10; continue; fi
  if [ "$line" = END ]; then echo "$(date -u +%H:%M:%S) END" >> $D; break; fi
  ./$line > ../work/${line%.sh}.out 2>&1
  echo "$(date -u +%H:%M:%S) $line" >> $D
done

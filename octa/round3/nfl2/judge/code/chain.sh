#!/bin/bash
# run the queues given one after the other, after any queue that is running now has ended
cd "$(dirname "${BASH_SOURCE[0]}")"
for q in "$@"; do
  while pgrep -f "code/q[0-9a-z]*\.sh" > /dev/null || pgrep -f "\./q[0-9a-z]*\.sh" > /dev/null; do sleep 5; done
  ./$q > ../work/${q%.sh}.out 2>&1
done

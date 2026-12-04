#!/bin/bash
# Phase B, short form: 6 mm at the fovea and 4.5 mm about the nerve head, before and after (order A): rows, my count,
# what was taken and added, blood; the same tissue of the 3 mm field and of the nerve-head field in the 6 mm field.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
for eye in "$@"; do
  stop_asked && { say "stop asked"; exit 0; }
  [ -f "$J/rec/done/B_e$eye" ] || [ -f "$J/rec/done/Blite_e$eye" ] && continue
  say "Blite eye $eye begins, load $(cut -d' ' -f1 /proc/loadavg)"
  pair "$eye" f6 --centre 0 0 --side 6.0
  drop before "$eye" f6
  pair "$eye" d45 --at-disc --side 4.5
  drop before "$eye" d45
  same after "$eye" d45 f6
  drop after "$eye" d45
  build after "$eye" f3 --centre 0 0 --side 3.0 && same after "$eye" f3 f6
  drop after "$eye" f3; drop after "$eye" f6
  mkdir -p "$J/rec/done"; date -u > "$J/rec/done/Blite_e$eye"
  say "Blite eye $eye done"
done
say "phase B lite queue ends"

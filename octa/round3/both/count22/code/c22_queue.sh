#!/bin/bash
# count22: per eye the 6 mm field at the fovea in the states D, A, G (one build at a time), cn_take.py, the list of parts, then drop.
# The steps are those of the outside checker's q_eye.sh, less its 3 mm field, its holes and its blood; qlib.sh is its file with
# my folder and the limits of my task (6000000 kB, 300 s per build). Resumable: every record is skipped when it is there.
source "$(dirname "$0")/qlib.sh"
N=$M/work/nets
K=$M/keep
mrun() { waitmem; ( ulimit -v 4000000; PROTO=$M/code flock "$M/work/.lock" timeout 900 "$M/py.sh" "$@" ); }   # q_eye.sh's line, unchanged
TAILS="_nodes.parquet _segments.parquet _layers.npz .json"
keep_links() { local st t; for st in D A G; do for t in $TAILS; do ln -f "$N/${st}_e${1}_f6$t" "$K/${st}_e${1}_f6$t"; done; done; }
unkeep() { local st t; for st in D A G; do for t in $TAILS; do rm -f "$K/${st}_e${1}_f6$t"; done; done; }
for eye in "$@"; do
  [ -f "$M/work/STOP" ] && { say "STOP found"; break; }
  free=$(df -BM --output=avail "$M" | tail -1 | tr -dc 0-9)
  say "eye $eye (free disk ${free} MB, memory available $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) MB)"
  if [ "$free" -lt 8150 ]; then say "less than 8150 MB of disk free: the queue stops before eye $eye"; break; fi
  if [ ! -f $M/rec/take/e${eye}_f6.json ] || [ ! -f $M/rec/parts/e${eye}_f6.json ]; then
    ok=1
    for st in D A G; do build $st $eye f6 || ok=0; done
    if [ $ok = 1 ]; then
      [ -f $M/rec/take/e${eye}_f6.json ] || mrun $M/code/cn_take.py $M/rec/take/e${eye}_f6.json D=$N/D_e${eye}_f6 A=$N/A_e${eye}_f6 G=$N/G_e${eye}_f6 >> "$LOG" 2>> "$ERR" || { say "FAILED take $eye f6"; rm -f $M/rec/take/e${eye}_f6.json; }
      [ -f $M/rec/parts/e${eye}_f6.json ] || mrun $M/code/c22_parts.py $M/rec/parts/e${eye}_f6.json D=$N/D_e${eye}_f6 A=$N/A_e${eye}_f6 G=$N/G_e${eye}_f6 >> "$LOG" 2>> "$ERR" || { say "FAILED parts $eye f6"; rm -f $M/rec/parts/e${eye}_f6.json; }
    fi
  fi
  if [ -f $M/rec/take/e${eye}_f6.json ] && [ -f $M/rec/parts/e${eye}_f6.json ] && [ -f "$N/A_e${eye}_f6_segments.parquet" ] && [ ! -f "$K/A_e${eye}_f6_segments.parquet" ]; then
    read w1 near w15 < $M/rec/parts/e${eye}_f6.json.verdict
    if [ "$eye" = "6930" ]; then
      keep_links $eye; echo "$eye $w1 $near $w15" > $K/SLOT_eye_6930; say "kept: eye $eye (asked for)"
    elif [ ! -f $K/SLOT_nothing_within_1.5mm ] && awk "BEGIN{exit !($w15 == 0)}"; then
      keep_links $eye; echo "$eye $w1 $near $w15" > $K/SLOT_nothing_within_1.5mm; say "kept: eye $eye (nothing taken within 1.5 mm, against G or D)"
    else
      better=0; ceye=""
      if [ ! -f $K/SLOT_choice ]; then better=1
      else read ceye cw1 cnear cw15 < $K/SLOT_choice; awk "BEGIN{exit !(($w1 > $cw1) || ($w1 == $cw1 && $near < $cnear))}" && better=1; fi
      if [ $better = 1 ]; then
        if [ -n "$ceye" ]; then unkeep $ceye; for st in D A G; do drop $st $ceye f6; done; say "no longer kept: eye $ceye"; fi
        keep_links $eye; echo "$eye $w1 $near $w15" > $K/SLOT_choice; say "kept for now: eye $eye (within 1 mm: $w1 mm, nearest $near mm)"
      else
        for st in D A G; do drop $st $eye f6; done
      fi
    fi
  fi
  say "eye $eye done"
done
say "queue ended"

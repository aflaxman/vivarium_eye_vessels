#!/bin/bash
# The builds and the piece-by-piece comparisons of this stage, one process at a time (build.sh and the lock), resumable:
# a build that is there and a comparison whose file is there are skipped. Test networks go to work/q and are deleted
# (drop_net.py) once compared; the comparisons to work/same.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build
cd "$B" || exit 1
N=$B/networks; W=$B/work/q; R=$B/work/same; mkdir -p "$N" "$W" "$R"
PYX=/opt/vev/bin/python
say() { echo "$(date -u +%H:%M:%S) $*"; }
cmp() { flock work/.lock ./py.sh work/cmp.py "$@" || say "FAILED cmp $*"; }
drop() { $PYX work/drop_net.py "$W/$1"; }
sums() { grep -o '"_nodes.parquet": "[0-9a-f]*", "_segments.parquet": "[0-9a-f]*", "_layers.npz": "[0-9a-f]*"' "$1"; }
# 1. what is delivered: eyes 6001 to 6008 at 3 mm, 6001 at 6 mm, three fields of 4.5 mm about the nerve head
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do OUT=$N HASHSEED=$s work/build.sh eye${s}_3mm_fovea $s 3.0 0 0; done
OUT=$N HASHSEED=1 work/build.sh eye6001_6mm_fovea 6001 6.0 0 0
for s in 6001 6002 6003; do
  c=$(./py.sh work/disc_centre.py $s); OUT=$N HASHSEED=$s work/build.sh eye${s}_4p5mm_disc $s 4.5 $c
done
say "delivered networks built"
# 2. same bytes from a second fresh process with another PYTHONHASHSEED
if [ ! -f $R/bytes.txt ]; then
  : > $R/bytes.new
  for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
    OUT=$W HASHSEED=$((s + 1000)) work/build.sh ${s}_f3_h2 $s 3.0 0 0
    a=$(sums $N/eye${s}_3mm_fovea.out); b=$(sums $W/${s}_f3_h2.out)
    if [ -n "$a" ] && [ "$a" = "$b" ]; then echo "$s 3mm same bytes (hash seeds $s and $((s + 1000))): $a" >> $R/bytes.new; else echo "$s 3mm DIFFERENT BYTES: $a / $b" >> $R/bytes.new; fi
    drop ${s}_f3_h2
  done
  c=$(./py.sh work/disc_centre.py 6001); OUT=$W HASHSEED=77 work/build.sh 6001_disc_h2 6001 4.5 $c
  a=$(sums $N/eye6001_4p5mm_disc.out); b=$(sums $W/6001_disc_h2.out)
  if [ -n "$a" ] && [ "$a" = "$b" ]; then echo "6001 disc same bytes (hash seeds 6001 and 77): $a" >> $R/bytes.new; else echo "6001 disc DIFFERENT BYTES: $a / $b" >> $R/bytes.new; fi
  drop 6001_disc_h2
  mv $R/bytes.new $R/bytes.txt
fi
say "same bytes: $(grep -c 'same bytes' $R/bytes.txt) of $(wc -l < $R/bytes.txt)"
# 3. the same tissue in every field (the judge's same_tissue.py), eyes 6001 to 6008 and the unseen 6101, 6102
for s in 6001 6002 6003 6004 6005 6006 6007 6008 6101 6102; do
  if [ $s -lt 6100 ]; then f3=$N/eye${s}_3mm_fovea; else OUT=$W HASHSEED=$s work/build.sh ${s}_f3 $s 3.0 0 0; f3=$W/${s}_f3; fi
  OUT=$W HASHSEED=$((s + 1)) work/build.sh ${s}_m4 $s 4.0 0.5 0
  for r in field saved; do cmp $f3 $W/${s}_m4 $R/shift_${s}_$r.json $r; done
  if [ ! -f $R/odd_${s}_saved.json ] || [ ! -f $R/six_${s}_saved.json ]; then
    OUT=$W HASHSEED=$((s + 2)) work/build.sh ${s}_odd3 $s 3.0 0.137 -0.291
    if [ $s = 6001 ]; then f6=$N/eye6001_6mm_fovea; else OUT=$W HASHSEED=$((s + 3)) work/build.sh ${s}_f6 $s 6.0 0 0; f6=$W/${s}_f6; fi
    for r in field saved; do cmp $f3 $f6 $R/six_${s}_$r.json $r; cmp $W/${s}_odd3 $f6 $R/odd_${s}_$r.json $r; done
    [ $s = 6001 ] || drop ${s}_f6
    drop ${s}_odd3
  fi
  say "same tissue: eye $s done"
done
# the nerve head in two fields: 3 mm about a point 0.2, 0.1 mm off the disc centre against the 4.5 mm field
c=$(./py.sh work/disc_centre.py 6001 0.2 0.1); OUT=$W HASHSEED=5 work/build.sh 6001_disc3s 6001 3.0 $c
for r in field saved; do cmp $W/6001_disc3s $N/eye6001_4p5mm_disc $R/disc_6001_$r.json $r; done
# 4. the reach: smaller halos against the default, three eyes
for s in 6001 6004 6007; do for h in 0.6 0.8 0.9; do
  if [ ! -f $R/halo${h}_${s}_reach.json ]; then
    OUT=$W HASHSEED=$((s + 9)) work/build.sh ${s}_f3_halo$h $s 3.0 0 0 --halo $h
    for r in field saved; do cmp $W/${s}_f3_halo$h $N/eye${s}_3mm_fovea $R/halo${h}_${s}_$r.json $r; done
    flock work/.lock ./py.sh judge/code/r3reach_depth.py $W/${s}_f3_halo$h $N/eye${s}_3mm_fovea $R/halo${h}_${s}_reach.json > $R/halo${h}_${s}_reach.out 2>&1 || say "FAILED reach $s $h"
    drop ${s}_f3_halo$h
  fi
done; done
say "reach done"
# 5. flow: two eyes built with flow=True
for s in 6001 6005; do OUT=$W HASHSEED=3 work/build.sh ${s}_f3_flow $s 3.0 0 0 --flow; done
say "queue_all finished"

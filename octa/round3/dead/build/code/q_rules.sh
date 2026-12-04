#!/bin/bash
# task 4, the rules that need builds of their own: the copy against the delivered prototype (its two switches back), A2 (bytes from two processes),
# A5 (cost beside the prototype's, alternating), A3 (smaller and larger halos), the disc fields, and the judge's rows of the pattern on the 4 mm fields.
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
R=$B/rules; T=$B/tmpnet; mkdir -p $R $T
log() { echo "$(date -u +%H:%M:%S) $*" >> $B/work/rules.log; }
same() {  # same A B OUT  (the judge's same_tissue.py, what the smaller saves and its field proper)
  for region in saved field; do
    [ -e $3.$region.json ] || PYTHONPATH=$ENGINE:$KIT flock $B/work/.lock nice -n 15 $PY $JB/same_tissue.py $1 $2 $3.$region.json --region $region >> $R/same.out 2>&1
  done
}
# ---- 1. the copy with its two switches back builds the delivered networks
for f in "6001 0 0 3 eye6001_3mm_fovea" "6002 0 0 3 eye6002_3mm_fovea" "6001 0 0 6 eye6001_6mm_fovea"; do
  set -- $f
  [ -e $R/delivered_$5.txt ] && continue
  run1 proto $B/code/cand.py $1 $2 $3 $4 $R/delivered_$5.json --params '{"bed0":"before","dead_wide":"leave"}' --no-judge --keep $T/dl > $R/delivered_$5.out 2>&1
  run1 proto $B/code/same_bytes.py $T/dl $S/octa/round3/combined/networks/$5 > $R/delivered_$5.txt 2>&1
  rm -f $T/dl*
done
log "copy against delivered done"
# ---- 2. A2: the same bytes from two fresh processes with different PYTHONHASHSEED
for f in "6001 0 0 3 f3" "6911 0.5 0 4 m4" "6003 0 0 3 f3"; do
  set -- $f
  [ -e $R/bytes_e$1_$5.txt ] && continue
  for h in 1 4242; do
    PYTHONHASHSEED=$h run1 proto $B/code/cand.py $1 $2 $3 $4 $R/bytes_e$1_$5_h$h.json --no-judge --keep $T/by_$h > /dev/null 2>&1
    (cd $T && md5sum by_${h}_nodes.parquet by_${h}_segments.parquet by_${h}_layers.npz | sed "s/by_${h}_//") > $R/bytes_e$1_$5_h$h.md5
    $PY -c "
import json,hashlib
m=json.load(open('$T/by_$h.json')); m.pop('seconds',None); m.pop('peak_memory_mb',None); m['growth']['wiring'].pop('seconds',None)
print(hashlib.md5(json.dumps(m,sort_keys=True).encode()).hexdigest(), ' description without its clock and memory')" >> $R/bytes_e$1_$5_h$h.md5
    rm -f $T/by_$h*
  done
  (diff $R/bytes_e$1_$5_h1.md5 $R/bytes_e$1_$5_h4242.md5 && echo "SAME BYTES: nodes, segments, layers, description (but its clock and memory), PYTHONHASHSEED 1 and 4242"; cat $R/bytes_e$1_$5_h1.md5) > $R/bytes_e$1_$5.txt
done
log "A2 done"
# ---- 3. A5: cost, the prototype as delivered and the mended copy in turn (each in a process of its own)
for f in "6001 0 0 3 f3" "6002 0 0 3 f3" "6911 0 0 3 f3" "6001 0 0 6 f6" "6911 0 0 6 f6"; do
  set -- $f
  for rep in 1 2; do
    [ -e $R/cost_e$1_$5_proto0_$rep.json ] || run1 proto0 $B/code/cand.py $1 $2 $3 $4 $R/cost_e$1_$5_proto0_$rep.json --no-judge > /dev/null 2>&1
    [ -e $R/cost_e$1_$5_proto_$rep.json ] || run1 proto $B/code/cand.py $1 $2 $3 $4 $R/cost_e$1_$5_proto_$rep.json --no-judge > /dev/null 2>&1
  done
done
log "A5 done"
# ---- 4. A3: the field built with less and with more tissue round it, against the default build
for f in "6911 0.5 0 4 m4" "6912 0 0 3 f3" "6001 0 0 3 f3" "6007 0 0 3 f3" "6002 0 0 3 f3" "6904 3.33 -0.82 3 c3" "6003 3.86 -0.94 3 c3"; do
  set -- $f
  [ -e $R/halo_e$1_$5_1.5.field.json ] && continue
  run1 proto $B/code/cand.py $1 $2 $3 $4 $R/halo_e$1_$5_1.0.json --no-judge --keep $T/h10 > /dev/null 2>&1
  for h in 0.6 0.8 1.5; do
    run1 proto $B/code/cand.py $1 $2 $3 $4 $R/halo_e$1_$5_$h.build.json --no-judge --halo $h --keep $T/hx > /dev/null 2>&1
    same $T/hx $T/h10 $R/halo_e$1_$5_$h
    rm -f $T/hx*
  done
  rm -f $T/h10*
done
log "A3 done"
# ---- 5. the disc fields with the mended copy
for s in 6003 6904 6005 6001 6002 6004 6006 6007 6008 6901 6902 6903 6905 6906 6907 6908 6909 6910 6911 6912 6913 6914 6915 6916; do
  [ -e $R/disc_e$s.json ] || run1 proto $B/code/cand.py $s 0 0 4.5 $R/disc_e$s.json --disc --flow > $R/disc_e$s.out 2>&1
done
log "disc fields done"
echo "$(date -u +%H:%M:%S) rules queue done" >> $B/work/rules.log

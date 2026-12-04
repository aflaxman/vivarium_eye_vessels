#!/bin/bash
# Task 4, one eye: the three fields of the census built with the mended copy as it is frozen (its defaults), the judge's wiring rows and solve
# on each, and rule A1 by the judge's same_tissue.py on the concentric pair (3 mm in 6 mm), the shifted pairs (3 mm in 4 mm, 4 mm in 6 mm) and an
# odd field (3 mm about (0.137, -0.291) in 6 mm). Resumable: what is there is not done again. The networks go when they are measured,
# unless KEEP names a folder for the 3 mm and the 6 mm field.
#   full_eye.sh EYE [KEEP_DIR]
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
eye=$1; keep=$2
out=$B/full; net=$B/tmpnet/full_$eye
mkdir -p $out $B/tmpnet
build() {  # build NAME CX CY SIDE
  [ -e $out/e${eye}_$1.json ] && [ -e ${net}_$1_segments.parquet -o -e $out/e${eye}_done ] && return
  run1 proto $B/code/cand.py $eye $2 $3 $4 $out/e${eye}_$1.json --flow --keep ${net}_$1 > $out/e${eye}_$1.out 2>&1
}
same() {  # same A B: the pieces of field A in field B and the reverse, over what the smaller saves and over its field proper
  for region in saved; do  # (what the smaller field saves holds its field proper; the field proper alone was compared for eyes 6001 and 6002)
    o=$out/e${eye}_same_$1_in_$2.$region.json
    [ -e $o ] && continue
    PYTHONPATH=$ENGINE:$KIT flock $B/work/.lock nice -n 15 $PY $JB/same_tissue.py ${net}_$1 ${net}_$2 $o --region $region >> $out/e${eye}_same.out 2>&1
  done
}
[ -e $out/e${eye}_done ] && exit 0
build f3 0 0 3
build m4 0.5 0 4
build f6 0 0 6
same f3 m4
same f3 f6
same m4 f6
case $eye in 6001|6002|6003|6004|6005|6006|6007|6008|6911|6904)  # the odd field: the development eyes and the two eyes with the largest dead parts
  build odd3 0.137 -0.291 3
  same odd3 f6 ;;
esac
# (10:58, after the coordinator's note of 10:35) the gaps of the beds before and after the mend, on the 6 mm field, with the network that is here
mkdir -p $B/gaps
[ -e $B/gaps/e${eye}.json ] || run1 proto $B/code/gaps.py $eye 0 0 6 $B/gaps/e${eye}.json --after ${net}_f6 --draw $B/gaps > $B/gaps/e${eye}.out 2>&1
if [ -n "$keep" ]; then
  mkdir -p $keep
  for f in ${net}_f3* ; do cp $f $keep/eye${eye}_3mm_fovea${f#${net}_f3}; done
  for f in ${net}_f6* ; do cp $f $keep/eye${eye}_6mm_fovea${f#${net}_f6}; done
fi
rm -f ${net}_*
touch $out/e${eye}_done
echo "$(date -u +%H:%M:%S) full eye $eye done" >> $B/work/full.log

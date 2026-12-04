#!/bin/bash
# q_dev.sh TAG [NFL_JSON]: the development fields with the prototype as it stands (or with parameters of the bed changed: a probe),
# into work/nets/TAG: eyes 6001 to 6008 at 3 mm, 6001 and 6005 at 6 mm, 6001 to 6004 at 4.5 mm about the nerve head.
# FIELDS="f3 f6 disc" chooses; what is there is skipped.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
tag=$1; nfl=$2; D=$B/work/nets/$tag; mkdir -p $D
one() {  # name seed side extra...
  name=$1; seed=$2; side=$3; shift 3
  if [ -f "$D/$name.build.json" ] && [ -f "$D/${name}_segments.parquet" ]; then return; fi
  if [ -n "$nfl" ]; then HASHSEED=$seed $B/work/run.sh $B/work/make.py $D/$name $seed $side "$@" --nfl "$nfl" --print > $D/$name.out 2> $D/$name.err
  else HASHSEED=$seed $B/work/run.sh $B/work/make.py $D/$name $seed $side "$@" --print > $D/$name.out 2> $D/$name.err; fi
  echo "$(date -u +%H:%M:%S) $tag $name exit $? load $(cut -d' ' -f1 /proc/loadavg) $(head -1 $D/$name.out | grep -o '"seconds_make[^,]*,[^,]*,[^,]*')"
}
F=${FIELDS:-f3 disc f6}
for f in $F; do
  case $f in
    f3) for e in ${EYES:-6001 6002 6003 6004 6005 6006 6007 6008}; do one eye${e}_3mm_fovea $e 3.0; done;;
    disc) for e in ${DISC_EYES:-6001 6002 6003 6004}; do one eye${e}_4p5mm_disc $e 4.5 --disc; done;;
    f6) for e in ${F6_EYES:-6001 6005}; do one eye${e}_6mm_fovea $e 6.0; done;;
    f4) for e in ${EYES:-6001 6002 6003 6004 6005 6006 6007 6008}; do one eye${e}_4mm_nasal $e 4.0 --centre 0.5 0.0; done;;
  esac
done
echo "$(date -u +%H:%M:%S) q_dev $tag done"

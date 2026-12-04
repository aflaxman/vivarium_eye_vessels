#!/bin/bash
# final2.sh : everything that is delivered or reported by the second stage, with the prototype as it stands. Resumable: a step whose record is
# there is skipped. One process at a time. Order: networks, rules (A), wiring and anatomy (B), third dimension, flow (C), then the pictures.
# Every measurement is by the round 3 anatomy judge's code (octa/round3/judging/anatomy_a/code, read only, through work/ja.sh).
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
cd $R; N=networks; O=rules; F=measured; M=measured/judge; T=work/tf2
mkdir -p $N $O $F $M $T
say() { echo "$(date -u +%H:%M:%S) $*"; }
b() { local name=$1 hs=$2; shift 2; [ -f $T/$name.json ] || PYTHONHASHSEED=$hs ./py.sh work/b.py "$@" > $T/$name.build.txt 2>&1 || { say "BUILD FAILED $name"; tail -3 $T/$name.build.txt; }; }
gone() { rm -f $T/$1.json $T/$1_nodes.parquet $T/$1_segments.parquet $T/$1_layers.npz; }
st() { # small large stem
  for region in field saved; do
    [ -f "$3_$region.json" ] || ./work/ja.sh same_tissue.py "$1" "$2" "$3_$region.json" --region $region > "$3_$region.out" 2>&1
    echo "$(basename $3) [$region] $(cut -c1-300 "$3_$region.out" | tr '\n' ' ')"
  done; }
mq() { ./work/ja.sh measure_net.py combined "$4" "$1" "$2" --parts "$3"; }
# ---- 1 the networks
PYTHONHASHSEED=0 ./py.sh proto/make_networks.py $N > work/final2_networks.out 2>&1; say "networks: $(ls $N/*_segments.parquet | wc -l) fields"
# ---- 2 rules on eye 6001: 3 mm in 6 mm, an odd centre, bytes from a second process, smaller halos
st $N/eye6001_3mm_fovea $N/eye6001_6mm_fovea $O/in6_6001
b 6001_odd 7 6001 3.0 $T/6001_odd 0.137 -0.291; st $T/6001_odd $N/eye6001_6mm_fovea $O/odd_6001; gone 6001_odd
if [ ! -f $O/bytes_6001.txt ]; then b 6001_f3h 4242 6001 3.0 $T/6001_f3h
  echo "bytes 6001 (PYTHONHASHSEED 0 delivered, 4242 second process): segments $(md5sum < $N/eye6001_3mm_fovea_segments.parquet | cut -c1-32) $(md5sum < $T/6001_f3h_segments.parquet | cut -c1-32) nodes $(md5sum < $N/eye6001_3mm_fovea_nodes.parquet | cut -c1-32) $(md5sum < $T/6001_f3h_nodes.parquet | cut -c1-32) layers $(md5sum < $N/eye6001_3mm_fovea_layers.npz | cut -c1-32) $(md5sum < $T/6001_f3h_layers.npz | cut -c1-32)" | tee $O/bytes_6001.txt; gone 6001_f3h; fi
for h in 0.6 0.3; do
  b 6001_halo$h 0 6001 3.0 $T/6001_halo$h --halo $h; st $T/6001_halo$h $N/eye6001_3mm_fovea $O/halo${h}_6001; gone 6001_halo$h
done
say "rules of eye 6001 done"
# ---- 3 another centre for the eight eyes (4 mm about (0.5, 0)): same tissue, then the nasal window and the planes, then the field goes
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  if [ ! -f $O/shift_${s}_saved.json ] || [ ! -f $M/${s}_m4.json ]; then
    b ${s}_m4 4242 $s 4.0 $T/${s}_m4 0.5 0.0
    st $N/eye${s}_3mm_fovea $T/${s}_m4 $O/shift_${s}
    [ -f $M/${s}_m4.json ] || mq $T/${s}_m4 $M/${s}_m4.json nasal,strands ${s}_m4 > $M/${s}_m4.log 2>&1
    [ -f $M/${s}_m4.planes.json ] || ./work/ja.sh r3planes.py combined ${s}_m4 $T/${s}_m4 $M/${s}_m4.planes.json > $M/${s}_m4.planes.log 2>&1
    [ -f $M/${s}_m4.third.json ] || ./work/ja.sh r3third.py combined ${s}_m4 $T/${s}_m4 $M/${s}_m4.third.json > $M/${s}_m4.third.log 2>&1
    cp $T/${s}_m4.build.txt $O/build_${s}_m4.txt 2>/dev/null; gone ${s}_m4
  fi
done
say "other centre and nasal windows done"
# ---- 4 wiring first: the judge's parts basic, wiring, zone of the eight eyes
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  mq $N/eye${s}_3mm_fovea $M/${s}_fovea3.json basic,wiring,zone ${s}_fovea3 > $M/${s}_fovea3.log 2>&1
done
say "eight eyes: basic, wiring, zone done"
# ---- 5 eyes that were not tuned on (6101 to 6104) and two more (6201, 6202): same tissue at another centre; wiring and zone
for s in 6101 6102 6103 6104 6201 6202; do
  if [ ! -f $O/shift_${s}_saved.json ] || [ ! -f $M/${s}_fovea3.json ]; then
    b ${s}_f3 0 $s 3.0 $T/${s}_f3
    b ${s}_m4 4242 $s 4.0 $T/${s}_m4 0.5 0.0
    st $T/${s}_f3 $T/${s}_m4 $O/shift_${s}
    [ -f $M/${s}_fovea3.json ] || mq $T/${s}_f3 $M/${s}_fovea3.json basic,wiring,zone,strands ${s}_fovea3 > $M/${s}_fovea3.log 2>&1
    cp $T/${s}_f3.build.txt $O/build_${s}_f3.txt 2>/dev/null; cp $T/${s}_m4.build.txt $O/build_${s}_m4.txt 2>/dev/null
    if [ $s = 6101 ] || [ $s = 6201 ]; then  # an odd centre and a smaller halo for an unseen eye too
      b ${s}_odd 7 $s 3.0 $T/${s}_odd 0.137 -0.291; st $T/${s}_odd $T/${s}_m4 $O/oddm4_${s}; gone ${s}_odd
      b ${s}_halo0.6 0 $s 3.0 $T/${s}_halo0.6 --halo 0.6; st $T/${s}_halo0.6 $T/${s}_f3 $O/halo0.6_${s}; gone ${s}_halo0.6
    fi
    gone ${s}_m4; gone ${s}_f3
  fi
done
say "unseen eyes done"
# ---- 6 flow of every eye, third dimension, the other parts
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  [ -f $F/flow_${s}.json ] || ./work/ja.sh flow_solve.py combined ${s}_fovea3 $N/eye${s}_3mm_fovea $F/flow_${s}.json --eye-cache $R/cache > $F/flow_${s}.log 2>&1
  [ -f $M/${s}_fovea3.third.json ] || ./work/ja.sh r3third.py combined ${s}_fovea3 $N/eye${s}_3mm_fovea $M/${s}_fovea3.third.json > $M/${s}_fovea3.third.log 2>&1
done
say "flow and third dimension done"
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  mq $N/eye${s}_3mm_fovea $M/${s}_fovea3.json free,strands,directions,deep ${s}_fovea3 >> $M/${s}_fovea3.log 2>&1
done
say "eight eyes: free, strands, directions, deep done"
[ -f $M/6001_fovea6.json ] || mq $N/eye6001_6mm_fovea $M/6001_fovea6.json basic,free 6001_fovea6 > $M/6001_fovea6.log 2>&1
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  mq $N/eye${s}_3mm_fovea $M/${s}_fovea3.json loops ${s}_fovea3 >> $M/${s}_fovea3.log 2>&1
done
say "FINAL2 MEASURES DONE"

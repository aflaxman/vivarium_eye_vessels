#!/bin/bash
# final.sh : everything that is delivered or reported, with the prototype as it stands. Resumable: a step whose record is there is skipped.
# One process at a time. Stages in the order of what matters most: networks, rules (A), wiring and anatomy (B), flow (C).
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
SUF=${SUF:-}
cd $R; mkdir -p measured$SUF rules$SUF work/tf$SUF networks$SUF judge/work/m$SUF/combined judge/work/flow$SUF
T=work/tf$SUF; M=judge/work/m$SUF/combined; O=rules$SUF; F=measured$SUF
say() { echo "$(date -u +%H:%M:%S) $*"; }
b() { local name=$1 hs=$2; shift 2; [ -f $T/$name.json ] || PYTHONHASHSEED=$hs ./py.sh work/b.py "$@" > $T/$name.build.txt 2>&1 || { say "BUILD FAILED $name"; tail -3 $T/$name.build.txt; }; }
gone() { rm -f $T/$1.json $T/$1_nodes.parquet $T/$1_segments.parquet $T/$1_layers.npz; }
N=networks$SUF
# ---- 1 the networks
PYTHONHASHSEED=0 ./py.sh proto/make_networks.py $N > work/final_networks$SUF.out 2>&1; say "networks: $(ls $N/*.json | wc -l) files"
# ---- 2 rules on eye 6001: 3 mm in 6 mm, an odd centre, bytes from a second process, smaller halos
[ -f $O/in6_6001_saved.json ] || ./work/st.sh $N/eye6001_3mm_fovea $N/eye6001_6mm_fovea $O/in6_6001
b 6001_odd 7 6001 3.0 $T/6001_odd 0.137 -0.291
[ -f $O/odd_6001_saved.json ] || ./work/st.sh $T/6001_odd $N/eye6001_6mm_fovea $O/odd_6001; gone 6001_odd
if [ ! -f $O/bytes_6001.txt ]; then b 6001_f3h 4242 6001 3.0 $T/6001_f3h
  echo "bytes 6001 (PYTHONHASHSEED 0 delivered, 4242 second process): segments $(md5sum < $N/eye6001_3mm_fovea_segments.parquet | cut -c1-32) $(md5sum < $T/6001_f3h_segments.parquet | cut -c1-32) nodes $(md5sum < $N/eye6001_3mm_fovea_nodes.parquet | cut -c1-32) $(md5sum < $T/6001_f3h_nodes.parquet | cut -c1-32) layers $(md5sum < $N/eye6001_3mm_fovea_layers.npz | cut -c1-32) $(md5sum < $T/6001_f3h_layers.npz | cut -c1-32)" | tee $O/bytes_6001.txt; gone 6001_f3h; fi
for h in 0.6 0.3; do
  b 6001_halo$h 0 6001 3.0 $T/6001_halo$h --halo $h
  [ -f $O/halo${h}_6001_saved.json ] || ./work/st.sh $T/6001_halo$h $N/eye6001_3mm_fovea $O/halo${h}_6001; gone 6001_halo$h
done
say "rules of eye 6001 done"
# ---- 3 the judge's parts of eye 6001, its flow, its nasal window
[ -f $M/6001_fovea3.json ] && grep -q '"wiring"' $M/6001_fovea3.json || ./work/mq.sh $N/eye6001_3mm_fovea $M/6001_fovea3.json basic,wiring,zone,free,strands,directions,loops,deep 6001_fovea3 > $M/6001_fovea3.log 2>&1
[ -f judge/work/flow$SUF/combined_6001_fovea3.json ] || ./work/flow.sh $N/eye6001_3mm_fovea judge/work/flow$SUF/combined_6001_fovea3.json 6001_fovea3 > judge/work/flow$SUF/combined_6001_fovea3.out 2>&1
say "eye 6001 measured"
# ---- 4 another centre for the eight eyes (4 mm about (0.5, 0)): same tissue, then the nasal window, then the field goes
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  if [ ! -f $O/shift_${s}_saved.json ] || [ ! -f $M/${s}_m4.json ]; then
    b ${s}_m4 4242 $s 4.0 $T/${s}_m4 0.5 0.0
    [ -f $O/shift_${s}_saved.json ] || ./work/st.sh $N/eye${s}_3mm_fovea $T/${s}_m4 $O/shift_${s}
    [ -f $M/${s}_m4.json ] || ./work/mq.sh $T/${s}_m4 $M/${s}_m4.json nasal,strands ${s}_m4 > $M/${s}_m4.log 2>&1
    cp $T/${s}_m4.build.txt $O/build_${s}_m4.txt 2>/dev/null; gone ${s}_m4
  fi
done
say "other centre and nasal windows done"
# ---- 5 eyes that were not tuned on (6101 to 6104) and two that nobody has built (6201, 6202): same tissue at another centre; wiring and zone
for s in 6101 6102 6103 6104 6201 6202; do
  if [ ! -f $O/shift_${s}_saved.json ] || [ ! -f $M/${s}_fovea3.json ]; then
    b ${s}_f3 0 $s 3.0 $T/${s}_f3
    b ${s}_m4 4242 $s 4.0 $T/${s}_m4 0.5 0.0
    [ -f $O/shift_${s}_saved.json ] || ./work/st.sh $T/${s}_f3 $T/${s}_m4 $O/shift_${s}
    [ -f $M/${s}_fovea3.json ] || ./work/mq.sh $T/${s}_f3 $M/${s}_fovea3.json basic,wiring,zone,strands ${s}_fovea3 > $M/${s}_fovea3.log 2>&1
    cp $T/${s}_f3.build.txt $O/build_${s}_f3.txt 2>/dev/null; cp $T/${s}_m4.build.txt $O/build_${s}_m4.txt 2>/dev/null
    if [ $s = 6101 ] || [ $s = 6201 ]; then  # an odd centre and a smaller halo for an unseen eye too
      b ${s}_odd 7 $s 3.0 $T/${s}_odd 0.137 -0.291
      [ -f $O/oddm4_${s}_saved.json ] || ./work/st.sh $T/${s}_odd $T/${s}_m4 $O/oddm4_${s}; gone ${s}_odd
      b ${s}_halo0.6 0 $s 3.0 $T/${s}_halo0.6 --halo 0.6
      [ -f $O/halo0.6_${s}_saved.json ] || ./work/st.sh $T/${s}_halo0.6 $T/${s}_f3 $O/halo0.6_${s}; gone ${s}_halo0.6
    fi
    gone ${s}_m4; gone ${s}_f3
  fi
done
say "unseen eyes done"
# ---- 6 the judge's parts of the other seven eyes, wiring first; flow of every eye
for s in 6002 6003 6004 6005 6006 6007 6008; do
  ./work/mq.sh $N/eye${s}_3mm_fovea $M/${s}_fovea3.json basic,wiring,zone,free,strands,directions ${s}_fovea3 > $M/${s}_fovea3.log 2>&1
  [ -f $F/flow_${s}.json ] || ./work/flow.sh $N/eye${s}_3mm_fovea $F/flow_${s}.json ${s}_fovea3 > $F/flow_${s}.log 2>&1
done
say "seven eyes: wiring, zone, free, strands, directions, flow done"
[ -f $M/6001_fovea6.json ] || ./work/mq.sh $N/eye6001_6mm_fovea $M/6001_fovea6.json basic,nasal,free 6001_fovea6 > $M/6001_fovea6.log 2>&1
for s in 6002 6003 6004 6005 6006 6007 6008; do
  ./work/mq.sh $N/eye${s}_3mm_fovea $M/${s}_fovea3.json loops,deep ${s}_fovea3 >> $M/${s}_fovea3.log 2>&1
done
say "all done"

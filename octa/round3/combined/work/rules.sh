#!/bin/bash
# rules.sh SEED [more] : rule tests of one eye with the present prototype (resumable: what has its record is not done again)
#   3 mm at the fovea (hash seed 0) against 4 mm about (0.5, 0) (hash seed 4242); with "more": the 6 mm field, the odd field,
#   a second process with another hash seed (bytes), halo 0.6 and 0.3
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
cd $R; T=work/t; O=work/rules; s=$1
b() { # name hashseed args...
  local name=$1 hs=$2; shift 2
  [ -f $T/$name.json ] || PYTHONHASHSEED=$hs ./py.sh work/b.py "$@" > $T/$name.build.txt 2>&1 || { echo "BUILD FAILED $name"; tail -3 $T/$name.build.txt; }
}
b ${s}_f3 0 $s 3.0 $T/${s}_f3
b ${s}_m4 4242 $s 4.0 $T/${s}_m4 0.5 0.0
[ -f $O/shift_${s}_saved.json ] || ./work/st.sh $T/${s}_f3 $T/${s}_m4 $O/shift_${s}
if [ "$2" = more ]; then
  b ${s}_f6 0 $s 6.0 $T/${s}_f6
  [ -f $O/in6_${s}_saved.json ] || ./work/st.sh $T/${s}_f3 $T/${s}_f6 $O/in6_${s}
  b ${s}_odd 7 $s 3.0 $T/${s}_odd 0.137 -0.291
  [ -f $O/odd_${s}_saved.json ] || ./work/st.sh $T/${s}_odd $T/${s}_f6 $O/odd_${s}
  b ${s}_f3h 4242 $s 3.0 $T/${s}_f3h
  echo "bytes $s: $(md5sum < $T/${s}_f3_segments.parquet | cut -c1-12) $(md5sum < $T/${s}_f3h_segments.parquet | cut -c1-12) nodes $(md5sum < $T/${s}_f3_nodes.parquet | cut -c1-12) $(md5sum < $T/${s}_f3h_nodes.parquet | cut -c1-12) layers $(md5sum < $T/${s}_f3_layers.npz | cut -c1-12) $(md5sum < $T/${s}_f3h_layers.npz | cut -c1-12)" | tee $O/bytes_$s.txt
  for h in 0.6 0.3; do
    b ${s}_halo$h 0 $s 3.0 $T/${s}_halo$h --halo $h
    [ -f $O/halo${h}_${s}_saved.json ] || ./work/st.sh $T/${s}_halo$h $T/${s}_f3 $O/halo${h}_${s}
  done
fi
echo "$(date -u +%H:%M:%S) rules $s done"

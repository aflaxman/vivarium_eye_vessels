#!/bin/bash
# q_final.sh [STAGE ...]: everything that is delivered or held as a rule, with the frozen copy $PROTO (default work/steps/proto_final).
# Resumable: what is there is skipped; tables built for a test are deleted when it is measured (the records stay).
#   nets     the fourteen delivered networks into build/networks, and the judges' rows on them
#   nasal    the 4 mm fields about (0.5, 0) of the eight eyes: the window at 2 mm nasal; the same tissue as the 3 mm field
#   bytes    every delivered field a second time from a fresh process with another PYTHONHASHSEED
#   six      the twelve 6 mm fields that the judge built: judge B's wiring rows, field proper and what is saved
#   same     the same tissue: 3 mm in 6 mm, an odd field, fields on and across the nerve head
#   halo     the reach: halos of 0.2 to 1.5 mm against the default 1.0
#   nobed    PROBE without the bed: the other beds piece for piece
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=${PROTO:-$B/work/steps/proto_final2}
W=$B/work/nets; M=$B/work/m/fin; mkdir -p $M $B/networks
[ -e $W/fin ] || ln -s $B/networks $W/fin
one() { $B/work/one.sh "$@"; }
built() {  # name seed side extra...: a delivered network of this freeze, written over what stands under its name
  name=$1; seed=$2; side=$3; shift 3
  [ -f $B/networks/$name.of_this_freeze ] && return
  HASHSEED=$seed $B/work/run.sh $B/work/make.py $B/networks/$name $seed $side "$@" --print > $B/networks/$name.out 2> $B/networks/$name.err && touch $B/networks/$name.of_this_freeze
  echo "$(date -u +%H:%M:%S) networks $name exit $? load $(cut -d' ' -f1 /proc/loadavg) $(head -1 $B/networks/$name.out | grep -o '"seconds_make[^,]*,[^,]*,[^,]*')"
}
run() { out=$1; shift; [ -f "$out" ] && return; MEM_KB=3500000 $B/work/run.sh "$@" > "${out%.json}.out" 2>&1; echo "$(date -u +%H:%M:%S) $(basename $out) exit $?"; }
same() { for region in field saved; do run $M/same_$1_$region.json jcode/same_tissue.py $2 $3 $M/same_$1_$region.json --region $region; done; }
other() { run $M/other_$1.json jcode/jm_other.py $2 $3 $M/other_$1.json; }
drop() { rm -f $1_nodes.parquet $1_segments.parquet $1_layers.npz; touch $1.measured; }
disc() { case $1 in 6001) echo "4.379850336481855 0.5168442525091866";; 6002) echo "4.583872236645949 0.6728996794113589";; 6003) echo "4.499662133820238 0.1583319890965607";; 6004) echo "5.151671635863851 1.02";; esac; }
shifted() { /opt/vev/bin/python -c "import sys; print(float(sys.argv[1]) + float(sys.argv[3]), float(sys.argv[2]) + float(sys.argv[4]))" $(disc $1) $2 $3; }
for stage in ${@:-nets nasal bytes six same halo nobed}; do
case $stage in
nets)
  # (the fourteen names are built over whatever stands under them: a marker says that a network is of this freeze)
  for e in 6001 6002 6003 6004 6005 6006 6007 6008; do built eye${e}_3mm_fovea $e 3.0; done
  for e in 6001 6002 6003 6004; do built eye${e}_4p5mm_disc $e 4.5 --disc; done
  for e in 6001 6005; do built eye${e}_6mm_fovea $e 6.0; done
  ./work/q_measure.sh fin wiring saved through head bed ends basic flow;;
nasal)
  for e in 6001 6002 6003 6004 6005 6006 6007 6008; do
    one $W/fin4 eye${e}_4mm_nasal $e 4.0 --centre 0.5 0.0
    [ -f $W/fin4/eye${e}_4mm_nasal_segments.parquet ] || continue
    NETS=eye${e}_4mm_nasal ./work/q_measure.sh fin4 nasal > /dev/null
    same ${e}_3in4 networks/eye${e}_3mm_fovea $W/fin4/eye${e}_4mm_nasal
    drop $W/fin4/eye${e}_4mm_nasal
  done;;
bytes)
  for n in $(cd networks && ls *.build.json | sed 's/.build.json$//'); do
    e=${n:3:4}
    case $n in *3mm_fovea) a="3.0";; *6mm_fovea) a="6.0";; *disc) a="4.5 --disc";; esac
    HASHSEED=$((e * 7 + 13)) one $W/fin_b $n $e $a
    [ -f $W/fin_b/$n.build.json ] && drop $W/fin_b/$n   # (its md5 sums are in the record)
  done
  MEM_KB=3500000 ./work/run.sh work/cmp_bytes.py networks $W/fin_b > $M/bytes.txt 2>&1
  tail -1 $M/bytes.txt;;
six)
  for e in 6002 6003 6004 6006 6007 6008 6101 6102 6701 6702; do
    one $W/fin_six eye${e}_6mm_fovea $e 6.0
    [ -f $W/fin_six/eye${e}_6mm_fovea_segments.parquet ] || continue
    NETS=eye${e}_6mm_fovea ./work/q_measure.sh fin_six wiring saved > /dev/null
    drop $W/fin_six/eye${e}_6mm_fovea
  done;;
same)
  for e in 6001 6005; do
    same ${e}_3in6 networks/eye${e}_3mm_fovea networks/eye${e}_6mm_fovea
    one $W/fin_odd eye${e}_3mm_odd $e 3.0 --centre 0.137 -0.291
    same ${e}_oddin6 $W/fin_odd/eye${e}_3mm_odd networks/eye${e}_6mm_fovea
    drop $W/fin_odd/eye${e}_3mm_odd
  done
  for e in 6001 6003; do
    one $W/fin_head eye${e}_3mm_on_the_head $e 3.0 --centre $(shifted $e 0.5 -0.4)
    same ${e}_head_in_disc $W/fin_head/eye${e}_3mm_on_the_head networks/eye${e}_4p5mm_disc
    one $W/fin_head eye${e}_6mm_by_the_head $e 6.0 --centre $(shifted $e -1.0 0.0)
    same ${e}_head_in_6 $W/fin_head/eye${e}_3mm_on_the_head $W/fin_head/eye${e}_6mm_by_the_head
    one $W/fin_head eye${e}_3mm_cut_a $e 3.0 --centre $(shifted $e -1.7 0.3)
    same ${e}_cut_a_in_6 $W/fin_head/eye${e}_3mm_cut_a $W/fin_head/eye${e}_6mm_by_the_head
    one $W/fin_head eye${e}_3mm_cut_b $e 3.0 --centre $(shifted $e 0.4 1.2)
    same ${e}_cut_b_in_6 $W/fin_head/eye${e}_3mm_cut_b $W/fin_head/eye${e}_6mm_by_the_head
    NETS="eye${e}_3mm_cut_a eye${e}_3mm_cut_b eye${e}_6mm_by_the_head" ./work/q_measure.sh fin_head wiring > /dev/null
    for n in 3mm_on_the_head 6mm_by_the_head 3mm_cut_a 3mm_cut_b; do drop $W/fin_head/eye${e}_$n; done
  done;;
halo)
  for e in 6001 6003 6007; do for h in 0.2 0.4 0.6 0.8 1.5; do
    one $W/fin_halo eye${e}_3mm_fovea_h$h $e 3.0 --halo $h
    [ -f $W/fin_halo/eye${e}_3mm_fovea_h${h}_segments.parquet ] || continue
    same halo_${e}_fovea_h$h $W/fin_halo/eye${e}_3mm_fovea_h$h networks/eye${e}_3mm_fovea
    other halo_${e}_fovea_h$h $W/fin_halo/eye${e}_3mm_fovea_h$h networks/eye${e}_3mm_fovea
    drop $W/fin_halo/eye${e}_3mm_fovea_h$h
  done; done
  for e in 6001 6002; do
    one $W/fin_halo eye${e}_3mm_dense $e 3.0 --centre 1.45 0.45
    for h in 0.4 0.6 0.8 1.5; do
      one $W/fin_halo eye${e}_3mm_dense_h$h $e 3.0 --centre 1.45 0.45 --halo $h
      [ -f $W/fin_halo/eye${e}_3mm_dense_h${h}_segments.parquet ] || continue
      same halo_${e}_dense_h$h $W/fin_halo/eye${e}_3mm_dense_h$h $W/fin_halo/eye${e}_3mm_dense
      other halo_${e}_dense_h$h $W/fin_halo/eye${e}_3mm_dense_h$h $W/fin_halo/eye${e}_3mm_dense
      drop $W/fin_halo/eye${e}_3mm_dense_h$h
    done
    NETS=eye${e}_3mm_dense ./work/q_measure.sh fin_halo wiring > /dev/null
    drop $W/fin_halo/eye${e}_3mm_dense
  done
  for h in 0.6 1.5; do
    one $W/fin_halo eye6001_4p5mm_disc_h$h 6001 4.5 --disc --halo $h
    [ -f $W/fin_halo/eye6001_4p5mm_disc_h${h}_segments.parquet ] || continue
    same halo_6001_disc_h$h $W/fin_halo/eye6001_4p5mm_disc_h$h networks/eye6001_4p5mm_disc
    other halo_6001_disc_h$h $W/fin_halo/eye6001_4p5mm_disc_h$h networks/eye6001_4p5mm_disc
    drop $W/fin_halo/eye6001_4p5mm_disc_h$h
  done;;
nobed)
  for n in eye6001_3mm_fovea eye6003_3mm_fovea eye6005_3mm_fovea eye6007_3mm_fovea eye6001_4p5mm_disc eye6003_4p5mm_disc eye6005_6mm_fovea; do
    e=${n:3:4}
    case $n in *3mm_fovea) a="3.0";; *6mm_fovea) a="6.0";; *disc) a="4.5 --disc";; esac
    one $W/fin_nobed $n $e $a --nfl '{"length": 0.0}'
    [ -f $W/fin_nobed/${n}_segments.parquet ] || continue
    other nobed_$n networks/$n $W/fin_nobed/$n
    drop $W/fin_nobed/$n
  done;;
esac
echo "$(date -u +%H:%M:%S) q_final $stage done"
done

#!/bin/bash
# reach1.sh : more builds with less tissue round the field, so that the measured reach rests on more eyes: a halo of 0.6 mm for the
# delivered eyes 6002 to 6008 and of 0.8 mm for eyes 6001, 6003 and 6007, each against the delivered build of the same field (halo 1.0 mm).
# The judge's same_tissue.py, field proper and what is saved. One process at a time.
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
cd $R; N=networks; O=rules; T=work/tr1
mkdir -p $T
say() { echo "$(date -u +%H:%M:%S) $*"; }
b() { local name=$1 hs=$2; shift 2; [ -f $T/$name.json ] || PYTHONHASHSEED=$hs ./py.sh work/b.py "$@" > $T/$name.build.txt 2>&1 || { say "BUILD FAILED $name"; tail -3 $T/$name.build.txt; }; }
gone() { rm -f $T/$1.json $T/$1_nodes.parquet $T/$1_segments.parquet $T/$1_layers.npz; }
st() { for region in field saved; do
    [ -f "$3_$region.json" ] || ./work/ja.sh same_tissue.py "$1" "$2" "$3_$region.json" --region $region > "$3_$region.out" 2>&1
    echo "$(basename $3) [$region] $(cut -c1-200 "$3_$region.out" | tr '\n' ' ')"
  done; }
for s in 6001 6003 6007; do
  b ${s}_halo0.8 0 $s 3.0 $T/${s}_halo0.8 --halo 0.8; st $T/${s}_halo0.8 $N/eye${s}_3mm_fovea $O/halo0.8_${s}; gone ${s}_halo0.8
done
say "halo 0.8 done"
for s in 6002 6003 6004 6005 6006 6007 6008; do
  b ${s}_halo0.6 0 $s 3.0 $T/${s}_halo0.6 --halo 0.6; st $T/${s}_halo0.6 $N/eye${s}_3mm_fovea $O/halo0.6_${s}; gone ${s}_halo0.6
done
say "REACH1 DONE"

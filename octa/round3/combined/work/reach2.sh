#!/bin/bash
# reach2.sh : the other side of the reach: a build with MORE tissue round the field (halo 1.2 mm) against the delivered build (1.0 mm), for
# the eyes in which the builds with less tissue found the farthest changes (6007, 6003), then for the other six delivered 3 mm fields. If the delivered halo is enough,
# nothing of what is saved differs. The judge's same_tissue.py. One process at a time.
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
cd $R; N=networks; O=rules; T=work/tr2
mkdir -p $T
say() { echo "$(date -u +%H:%M:%S) $*"; }
b() { local name=$1 hs=$2; shift 2; [ -f $T/$name.json ] || PYTHONHASHSEED=$hs ./py.sh work/b.py "$@" > $T/$name.build.txt 2>&1 || { say "BUILD FAILED $name"; tail -3 $T/$name.build.txt; }; }
gone() { rm -f $T/$1.json $T/$1_nodes.parquet $T/$1_segments.parquet $T/$1_layers.npz; }
st() { for region in field saved; do
    [ -f "$3_$region.json" ] || ./work/ja.sh same_tissue.py "$1" "$2" "$3_$region.json" --region $region > "$3_$region.out" 2>&1
    echo "$(basename $3) [$region] $(cut -c1-200 "$3_$region.out" | tr '\n' ' ')"
  done; }
for s in 6007 6003 6001 6002 6004 6005 6006 6008; do
  b ${s}_more1.2 0 $s 3.0 $T/${s}_more1.2 --halo 1.2; st $N/eye${s}_3mm_fovea $T/${s}_more1.2 $O/more1.2_${s}; grep -o '"seconds": [0-9.]*\|"peak_mb": [0-9]*' $T/${s}_more1.2.build.txt | tr '\n' ' '; echo; gone ${s}_more1.2
done
say "REACH2 DONE"

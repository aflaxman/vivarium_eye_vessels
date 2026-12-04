# check_copy: one build at a time, resumable (a build whose record exists is not made again)
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
C=$S/octa/round3/both/check_copy
# build NAME HASHSEED SEED CX CY SIDE PARAMS [HALO]   -> nets/NAME_*  (record nets/NAME.cc.json)
build() {
  local name=$1 hs=$2; shift 2
  if [ -f $C/nets/$name.cc.json ]; then echo "have $name"; return 0; fi
  ( ulimit -v 4000000; PYTHONHASHSEED=$hs flock $C/rec/.lock timeout 900 $C/py.sh $C/code/cc_build.py $1 $2 $3 $4 $C/nets/$name "$5" $6 ) >> $C/rec/build.out 2>> $C/rec/build.err || echo "FAILED $name rc=$?" | tee -a $C/rec/build.out
}
# probe NAME HASHSEED SEED CX CY SIDE PARAMS [HALO] [FLAGS]  -> the same with my hooks (record of point 1, and the built box's pieces as NAME.int.npz)
probe() {
  local name=$1 hs=$2; shift 2
  if [ -f $C/nets/$name.cc.json ]; then echo "have $name"; return 0; fi
  ( ulimit -v 4000000; PYTHONHASHSEED=$hs flock $C/rec/.lock timeout 900 $C/py.sh $C/code/cc_probe.py $1 $2 $3 $4 $C/nets/$name "$5" $6 $7 ) >> $C/rec/build.out 2>> $C/rec/build.err || echo "FAILED $name rc=$?" | tee -a $C/rec/build.out
}
# a4 NAME [--solve]: my counters on a build -> rec/a4_NAME.json (not made again when it exists)
a4() {
  if [ -s $C/rec/a4_$1.json ]; then return 0; fi
  ( ulimit -v 4000000; flock $C/rec/.lock timeout 900 $C/py.sh $C/code/cc_a4.py $C/nets/$1 $2 ) > $C/rec/a4_$1.json 2>> $C/rec/a4.err || echo "FAILED a4 $1" | tee -a $C/rec/build.out
}
# drop NAME: delete the network and the dump of a build (the records stay)
drop() { rm -f $C/nets/$1_nodes.parquet $C/nets/$1_segments.parquet $C/nets/$1_layers.npz $C/nets/$1.json $C/nets/$1.int.npz; }
dropdump() { rm -f $C/nets/$1.int.npz $C/nets/$1_layers.npz; }
# same NAME1 NAME2 -> rec/same_NAME1__NAME2.json
same() {
  if [ -s $C/rec/same_$1__$2.json ]; then return 0; fi
  ( ulimit -v 4000000; flock $C/rec/.lock timeout 600 $C/py.sh $C/code/cc_same_tissue.py $C/nets/$1 $C/nets/$2 ) > $C/rec/same_$1__$2.json 2>> $C/rec/a4.err || echo "FAILED same $1 $2" | tee -a $C/rec/build.out
}
# plain NAME HASHSEED ... : the same build without hooks (cc_build.py)
plain() { build "$@"; }
waitfor() { while ! grep -q "$1" $C/rec/build.out; do sleep 4; done; }

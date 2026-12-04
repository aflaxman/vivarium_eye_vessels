# rules on eye 6001: fields built in fresh processes with other hash seeds; compared piece for piece (and byte for byte)
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
R=work/rules; mkdir -p $R
b() { # proto name hashseed cx cy side [extra]
  local proto=$1 name=$2 hs=$3; shift 3
  [ -e $R/${proto}_$name.json ] || PYTHONHASHSEED=$hs harness/py.sh code/build_any.py protos/$proto 6001 "$@" 2>&1 | tail -1
}
c() { harness/py.sh code/compare_fields.py out/rules_6001.json "$@"; }
for proto in dissolve branches spec; do
  b $proto A 0 0 0 3 $R/${proto}_A
  b $proto B 4242 0.5 0 4 $R/${proto}_B
  b $proto C 11 0.137 -0.291 3 $R/${proto}_C
  b $proto E 5 0 0 3 $R/${proto}_E --halo 0.5
  b $proto G 8 0 0 3 $R/${proto}_G --halo 0.25
  b $proto F 6 0 0 3 $R/${proto}_F --flow
  c "$proto: same field, two fresh processes (hash seed random and 0)" networks/${proto}_eye6001 $R/${proto}_A --bytes
  c "$proto: 3 mm at the fovea in 4 mm about (0.5, 0)" $R/${proto}_A $R/${proto}_B
  c "$proto: 3 mm about (0.137, -0.291) in 4 mm about (0.5, 0)" $R/${proto}_C $R/${proto}_B
  c "$proto: 3 mm about (0.137, -0.291) and 3 mm at the fovea" $R/${proto}_C $R/${proto}_A
  c "$proto: halo 0.5 mm against 1.0 mm" $R/${proto}_E $R/${proto}_A --bytes
  c "$proto: halo 0.25 mm against 1.0 mm" $R/${proto}_G $R/${proto}_A --bytes
  c "$proto: built with its own flow solve against without" $R/${proto}_F $R/${proto}_A --bytes
  rm -f $R/${proto}_B* $R/${proto}_E* $R/${proto}_G* $R/${proto}_F_nodes.parquet $R/${proto}_F_segments.parquet $R/${proto}_F_layers.npz
done

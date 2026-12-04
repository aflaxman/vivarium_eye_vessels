# the builder of branches reports 4 pieces of the nerve fibre bed that differ in one margin of eye 6101: the three fields of that eye again
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
harness/py.sh -c "import sys; sys.path.insert(0,'harness'); import mh_net as N; N.grown(6101)"
R=work/rules; mkdir -p $R
for proto in branches spec; do
  PYTHONHASHSEED=0 harness/py.sh code/build_any.py protos/$proto 6101 0 0 3 $R/${proto}_6101_A 2>&1 | tail -1
  PYTHONHASHSEED=4242 harness/py.sh code/build_any.py protos/$proto 6101 0.5 0 4 $R/${proto}_6101_B 2>&1 | tail -1
  PYTHONHASHSEED=11 harness/py.sh code/build_any.py protos/$proto 6101 0.137 -0.291 3 $R/${proto}_6101_C 2>&1 | tail -1
  harness/py.sh code/compare_fields.py out/rules_6101.json "$proto: 3 mm at the fovea in 4 mm about (0.5, 0)" $R/${proto}_6101_A $R/${proto}_6101_B
  harness/py.sh code/compare_fields.py out/rules_6101.json "$proto: 3 mm about (0.137, -0.291) in 4 mm about (0.5, 0)" $R/${proto}_6101_C $R/${proto}_6101_B
  harness/py.sh code/compare_fields.py out/rules_6101.json "$proto: 3 mm about (0.137, -0.291) and 3 mm at the fovea" $R/${proto}_6101_C $R/${proto}_6101_A
  rm -f $R/${proto}_6101_*
done

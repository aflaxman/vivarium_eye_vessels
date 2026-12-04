# rules on an eye that neither builder used (6103): three fields in fresh processes with other hash seeds
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
R=work/rules; mkdir -p $R
for proto in dissolve branches; do
  PYTHONHASHSEED=3 harness/py.sh code/build_any.py protos/$proto 6103 0 0 3 $R/${proto}_6103_A 2>&1 | tail -1
  PYTHONHASHSEED=97 harness/py.sh code/build_any.py protos/$proto 6103 0.5 0 4 $R/${proto}_6103_B 2>&1 | tail -1
  PYTHONHASHSEED=1234 harness/py.sh code/build_any.py protos/$proto 6103 0.137 -0.291 3 $R/${proto}_6103_C 2>&1 | tail -1
  harness/py.sh code/compare_fields.py out/rules_6103.json "$proto: same field, two fresh processes (hash seed random and 3)" networks/${proto}_eye6103 $R/${proto}_6103_A --bytes
  harness/py.sh code/compare_fields.py out/rules_6103.json "$proto: 3 mm at the fovea in 4 mm about (0.5, 0)" $R/${proto}_6103_A $R/${proto}_6103_B
  harness/py.sh code/compare_fields.py out/rules_6103.json "$proto: 3 mm about (0.137, -0.291) in 4 mm about (0.5, 0)" $R/${proto}_6103_C $R/${proto}_6103_B
  harness/py.sh code/compare_fields.py out/rules_6103.json "$proto: 3 mm about (0.137, -0.291) and 3 mm at the fovea" $R/${proto}_6103_C $R/${proto}_6103_A
  rm -f $R/${proto}_6103_*
done

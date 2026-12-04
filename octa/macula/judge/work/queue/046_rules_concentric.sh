# concentric: 3 mm at the fovea and 3 mm at the odd centre inside 6 mm at the fovea (eye 6001)
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
R=work/rules
for proto in dissolve branches; do
  [ -e $R/${proto}_D.json ] || PYTHONHASHSEED=77 harness/py.sh code/build_any.py protos/$proto 6001 0 0 6 $R/${proto}_D 2>&1 | tail -1
  harness/py.sh code/compare_fields.py out/rules_6001.json "$proto: 3 mm at the fovea in 6 mm at the fovea" $R/${proto}_A $R/${proto}_D
  harness/py.sh code/compare_fields.py out/rules_6001.json "$proto: 3 mm about (0.137, -0.291) in 6 mm at the fovea" $R/${proto}_C $R/${proto}_D
done

# the fundus rows in the 6 mm fields of eye 6001 (the networks of the concentric test), then those networks are deleted
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
for proto in dissolve branches; do
  harness/py.sh code/fundus.py prefix work/rules/${proto}_D 6001
  rm -f work/rules/${proto}_D* work/rules/${proto}_A* work/rules/${proto}_C* work/rules/${proto}_F*
done
rm -f work/rules/spec_*
ls work/rules | wc -l

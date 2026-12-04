# the other five eyes
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
for seed in 6002 6003 6004 6103 6104; do
[ -e networks/spec_eye$seed.json ] || harness/py.sh harness/build_field.py protos/spec $seed 0 0 3 networks/spec_eye$seed
[ -e networks/dissolve_eye$seed.json ] || protos/py_dissolve.sh protos/dissolve/build.py $seed 0 0 3 networks/dissolve_eye$seed
[ -e networks/branches_eye$seed.json ] || harness/py.sh harness/build_field.py protos/branches $seed 0 0 3 networks/branches_eye$seed
done
ls -la networks | wc -l

# the three networks of eye 6001, 3 mm at the fovea
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
[ -e networks/spec_eye6001.json ] || harness/py.sh harness/build_field.py protos/spec 6001 0 0 3 networks/spec_eye6001
[ -e networks/dissolve_eye6001.json ] || protos/py_dissolve.sh protos/dissolve/build.py 6001 0 0 3 networks/dissolve_eye6001
[ -e networks/branches_eye6001.json ] || harness/py.sh harness/build_field.py protos/branches 6001 0 0 3 networks/branches_eye6001
ls -la networks | head -30

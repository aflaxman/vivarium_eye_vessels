# the fundus picture: plans of the whole eye and the written networks, eye 6001; the sheet at fundus scale
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
protos/py_dissolve.sh code/fundus.py plan dissolve 6001
protos/py_branches.sh code/fundus.py plan branches 6001
harness/py.sh code/fundus.py network spec_6001 dissolve_6001 branches_6001
harness/py.sh code/fundus.py sheet 6001

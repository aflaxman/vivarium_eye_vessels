# the judge's own rows (flow rows with capillaries by role; closed share at the cut itself) and the fundus checks for every eye
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
harness/py.sh code/own_checks.py out/own_checks.json $(for s in 6002 6003 6004 6103 6104; do for d in spec dissolve branches; do echo ${d}_$s; done; done)
protos/py_dissolve.sh code/fundus.py plan dissolve 6002 6003 6004 6103 6104 > work/queue/log/fundus_plan_dissolve.txt
protos/py_branches.sh code/fundus.py plan branches 6002 6003 6004 6103 6104 > work/queue/log/fundus_plan_branches.txt
harness/py.sh code/fundus.py network $(for s in 6002 6003 6004 6103 6104; do for d in dissolve branches; do echo ${d}_$s; done; done) > work/queue/log/fundus_networks.txt
harness/py.sh code/instrument.py rendered $(for s in 6001 6002 6003 6004 6103 6104; do for d in spec dissolve branches; do echo ${d}_$s; done; done) > work/queue/log/widths_rendered.txt

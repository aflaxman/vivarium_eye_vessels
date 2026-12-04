# crossings within a kind (the judge's own count) and the lengths of stems
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
harness/py.sh code/own_extra.py crossings $(for s in 6001 6002 6003 6004 6103 6104; do for d in spec dissolve branches; do echo ${d}_$s; done; done)
protos/py_dissolve.sh code/own_extra.py stems 6001 6002 6103

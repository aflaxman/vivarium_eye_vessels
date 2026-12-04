# a lattice in the ends of the branches? and the reach of the plan of branches on an eye its builder did not use
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
harness/py.sh code/lattice.py spec_6001 dissolve_6001 branches_6001 spec_6103 dissolve_6103 branches_6103 branches_6002 branches_6104
protos/py_branches.sh code/reach_branches.py 6103 7.5 work/reach_6103_75.npz
protos/py_branches.sh code/reach_branches.py 6103 5.0 work/reach_6103_50.npz
protos/py_branches.sh code/reach_branches.py compare work/reach_6103_50.npz work/reach_6103_75.npz
rm -f work/reach_6103_75.npz work/reach_6103_50.npz

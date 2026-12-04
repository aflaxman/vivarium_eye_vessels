# eye 6001, AngioVue, two acquisitions: each candidate without its own pieces; every network with only the drawn rows of 23.5 um and more and without the nerve fibre bed
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
for d in dissolve branches; do
  harness/py.sh code/probe_own.py ${d}_6001 no_own --devices angiovue_3mm
done
for d in spec dissolve branches; do
  harness/py.sh code/probe_own.py ${d}_6001 kept23+no_nfl --devices angiovue_3mm
done

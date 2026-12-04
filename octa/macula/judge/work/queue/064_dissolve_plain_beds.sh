# dissolve without its own changes to the parameters of the beds (build.py --plain-beds): what the drawn table alone does to pictures, network and flow; eyes 6001 and 6103; AngioVue, two acquisitions
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
for s in 6001 6103; do
  [ -e networks/dissolveplain_eye$s.json ] || protos/py_dissolve.sh protos/dissolve/build.py $s 0 0 3 networks/dissolveplain_eye$s --plain-beds
  (cd harness && ./py.sh measure.py /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/networks/dissolveplain_eye$s --out /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/out --name dissolveplain_$s --devices angiovue_3mm --forms VL --seeds 1,2)
done
harness/py.sh code/own_checks.py out/own_checks_plain.json dissolveplain_6001 dissolveplain_6103
# the same two acquisitions of eye 6103 for the three networks, so that the columns can be held against each other there
for d in spec dissolve branches; do
  (cd harness && ./py.sh measure.py /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/networks/${d}_eye6103 --out /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/out --name ${d}_6103__two --devices angiovue_3mm --forms VL --seeds 1,2 --no-network --no-flow)
done

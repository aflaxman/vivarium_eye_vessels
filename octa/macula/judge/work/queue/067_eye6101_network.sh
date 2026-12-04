# eye 6101 (where the builder of dissolve found more capillary in the slab than as specified): the three networks, network part only
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
for d in spec dissolve branches; do
  if [ ! -e networks/${d}_eye6101.json ]; then
    if [ $d = dissolve ]; then protos/py_dissolve.sh protos/dissolve/build.py 6101 0 0 3 networks/dissolve_eye6101; else harness/py.sh harness/build_field.py protos/$d 6101 0 0 3 networks/${d}_eye6101; fi
  fi
  (cd harness && ./py.sh measure.py /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/networks/${d}_eye6101 --out /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/out --name ${d}_6101 --no-pictures --no-flow)
done

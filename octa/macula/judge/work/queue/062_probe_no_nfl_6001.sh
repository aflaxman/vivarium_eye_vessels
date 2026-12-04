# eye 6001 drawn without the generator's bed of the nerve fibre layer (a probe of the drawing: every vessel still carries its blood); AngioVue, VL, two acquisitions
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/harness
for d in spec dissolve branches; do
  ./py.sh measure.py /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/networks/${d}_eye6001 --out /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/out --name ${d}_6001__probe_no_nfl --probe no_nfl --devices angiovue_3mm --forms VL --seeds 1,2
done

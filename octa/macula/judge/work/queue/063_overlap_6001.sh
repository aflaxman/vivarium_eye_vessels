# eye 6001 under another overlap constant of the AngioVue (0.24 and 0.40 for 0.32), one acquisition each: does the order of the designs hang on how bright a thin vessel is drawn?
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/harness
for d in spec dissolve branches; do
for b in 0.24 0.40; do
  ./py.sh measure.py /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/networks/${d}_eye6001 --out /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/out --name ${d}_6001__overlap_$b --devices angiovue_3mm --forms VL --seeds 1,2 --overlap angiovue_3mm=$b --no-network --no-flow
done; done

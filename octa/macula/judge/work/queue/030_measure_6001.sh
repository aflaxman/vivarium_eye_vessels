# eye 6001: two devices, forms VL and VLB, two acquisitions, network, flow; pictures of the first acquisition kept
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/harness
for d in spec dissolve branches; do
  ./py.sh measure.py /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/networks/${d}_eye6001 --out /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/out --name ${d}_6001 --final --keep-pictures
done

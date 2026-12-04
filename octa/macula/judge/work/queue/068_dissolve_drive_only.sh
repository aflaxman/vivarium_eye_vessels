# dissolve with the generator's own entries to the beds and only the lower drive of the superficial bed (1.04): which of the builder's changes holds the length, which the pressure, which makes the loops; eyes 6001 and 6103; network and flow, no pictures
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
for s in 6001 6103; do
  [ -e networks/dissolvedrive_eye$s.json ] || protos/py_dissolve.sh protos/dissolve/build.py $s 0 0 3 networks/dissolvedrive_eye$s --plain-beds --bed 'grow={"svp": {"drive": 1.04}}'
  (cd harness && ./py.sh measure.py /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/networks/dissolvedrive_eye$s --out /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge/out --name dissolvedrive_$s --no-pictures)
done
harness/py.sh code/own_checks.py out/own_checks_drive.json dissolvedrive_6001 dissolvedrive_6103

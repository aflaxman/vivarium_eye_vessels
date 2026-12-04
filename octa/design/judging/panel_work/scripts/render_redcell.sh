#!/bin/bash
# The twelve design renders with the speed of the red cells, one process after the other.
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/panel_work
KIT=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit
cd /tmp
for preset in triton_3mm plex_3mm; do
  for net in mesh2001 mesh57 growth2001 growth57 units2001 units57; do
    if [ -f "$W/renders_redcell/${net}__${preset}/render.json" ]; then echo "have ${net} ${preset} redcell"; else
      PYTHONPATH=$KIT PYTHONDONTWRITEBYTECODE=1 nice -n 5 /opt/vev/bin/python $W/scripts/render_one.py $net $preset redcell || echo "FAILED $net $preset"; fi
  done
done
echo ALL_DONE

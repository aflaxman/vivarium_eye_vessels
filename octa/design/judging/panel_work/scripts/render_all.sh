#!/bin/bash
# All renders, one process after the other (the machine is shared: no parallel work).
# First the sixteen of the panel, then the twelve design renders with the speeds ignored.
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/panel_work
KIT=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit
cd /tmp
run() {
  PYTHONPATH=$KIT PYTHONDONTWRITEBYTECODE=1 nice -n 5 /opt/vev/bin/python $W/scripts/render_one.py "$@" || echo "FAILED $*"
}
for preset in triton_3mm plex_3mm; do
  for net in standin2001 standin2003 mesh2001 mesh57 growth2001 growth57 units2001 units57; do
    if [ -f "$W/renders/${net}__${preset}/render.json" ]; then echo "have ${net} ${preset}"; else run $net $preset; fi
  done
done
echo PANEL_DONE
for preset in triton_3mm plex_3mm; do
  for net in mesh2001 mesh57 growth2001 growth57 units2001 units57; do
    if [ -f "$W/renders_saturated/${net}__${preset}/render.json" ]; then echo "have ${net} ${preset} saturated"; else run $net $preset saturated; fi
  done
done
echo ALL_DONE

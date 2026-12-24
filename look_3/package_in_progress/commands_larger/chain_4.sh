#!/bin/bash
# the scripts of the end, tried once without writing: the pin of the small field, the numbers of the eddies of eleven eyes, and what is measured on the preset, on four eyes
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work
while pgrep -f "larger/work/chain_3.sh" > /dev/null; do sleep 3; done
(date -u; $W/run.sh wt $W/d/measure_pins.py field; date -u) > $W/out/try_pins.txt 2>&1
(date -u; $W/run.sh wt $W/d/numbers_of_documents.py --only drawn; date -u) > $W/out/try_drawn.txt 2>&1
EYES="11 12 2001 6001" $W/e/measure_all.sh > $W/out/try_measure_all.txt 2>&1

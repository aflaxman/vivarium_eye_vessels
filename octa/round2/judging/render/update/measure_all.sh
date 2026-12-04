#!/bin/bash
# The measures of the update, one process after the other (resumable: a variant that is in the file is skipped).
# Order: eye 6001 of units and of the three designs on the three devices first, then the other three units eyes;
# then cost, tests and the experiments' tables (after_measures.sh).
cd "$(dirname "$0")"
for device in angiovue_3mm triton_3mm plex_3mm; do WAIT_MINUTES=3 ./run.sh measure_$device measure_update.py $device units_6001 lobules_6001 sprouts_6001 fitted_6001; done
for device in angiovue_3mm triton_3mm plex_3mm; do WAIT_MINUTES=3 ./run.sh measure_$device measure_update.py $device units_6002 units_6003 units_6004 variants=all,loss,vl,vlb,vl_fd15,vlb_fd15; done
./after_measures.sh

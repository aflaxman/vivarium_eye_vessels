#!/bin/bash
# The fits of the three devices, one after the other (each resumable: a step in its file is skipped).
cd "$(dirname "$0")"
for device in angiovue_3mm triton_3mm plex_3mm; do WAIT_MINUTES=3 ./run.sh fit_$device fit_vl.py $device; done

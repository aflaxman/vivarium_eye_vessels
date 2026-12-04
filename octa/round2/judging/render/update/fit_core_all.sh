#!/bin/bash
# The joint fit of the look's CV and the overlap constant of the new forms, one device after the other.
cd "$(dirname "$0")"
for device in angiovue_3mm triton_3mm plex_3mm; do WAIT_MINUTES=3 ./run.sh fit_core_$device fit_core.py $device; done
